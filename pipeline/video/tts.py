#!/usr/bin/env python3
"""tts.py — 各スライドの <aside>(ナレーション)を読み上げ用に正規化し、OpenJTalk(pyopenjtalk)で音声にする。

使い方:
  python tts.py --deck <project/deck.json|project dir> --out <作業ディレクトリ>
                [--speed 1.0] [--half-tone 0] [--sentence-gap 0.35] [--readings readings.json]
                [--override-dir <dir>] [--ids a,b] [--dump-kana] [--force]

出力(<out> の下):
  audio/<id>.wav       48kHz モノラル 16bit
  durations.json       各スライドの長さ(秒)、音源(tts/override)、文ごとの開始・終了時刻
  readings_check.txt   各文の「元の文 / 正規化後 / カナ読み」(誤読の目視確認用)

録音への差し替え: <override-dir>/<id>.wav(既定: このスクリプトの隣の audio_override/)があれば、
そのファイルを 48kHz モノラルに変換して使う(合成しない)。.mp3/.m4a/.flac も可。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import deck as deckmod  # noqa: E402

SR = 48000

# ---------------------------------------------------------------- 正規化


class Normalizer:
    def __init__(self, readings_path: Path):
        self.cfg = json.loads(Path(readings_path).read_text(encoding="utf-8"))
        self.replace = sorted(self.cfg.get("replace", {}).items(), key=lambda kv: -len(kv[0]))
        self.acronyms = self.cfg.get("acronyms", {})
        self.symbols = self.cfg.get("symbols", {})
        self.digit = self.cfg.get("digit_kana", {})
        self._pj = None

    @property
    def pj(self):
        if self._pj is None:
            import pyopenjtalk
            self._pj = pyopenjtalk
        return self._pj

    def int_kana(self, s: str) -> str:
        if len(s) == 1 and s in self.digit:  # 2.0=ニーテンゼロ、5.6=ゴーテンロク
            k = self.digit[s]
        else:
            k = self.pj.g2p(s, kana=True)
        # 小数点の前の促音化(1.7=イッテン、8.6=ハッテン、10.5=ジュッテン)
        for a, b in (("イチ", "イッ"), ("ハチ", "ハッ"), ("ジュー", "ジュッ")):
            if k.endswith(a):
                return k[: -len(a)] + b
        return k

    def decimal(self, m: re.Match) -> str:
        ip, fp = m.group(1), m.group(2)
        return self.int_kana(ip) + "テン" + "".join(self.digit.get(c, c) for c in fp)

    def normalize(self, text: str) -> str:
        t = unicodedata.normalize("NFKC", text)
        # 全角記号の揺れ: NFKC 後も残るマイナス記号(U+2212)、ダッシュ類
        t = t.replace("−", "−").replace("–", "−").replace("—", "ー")
        # 数字のカンマ区切りを外す
        t = re.sub(r"(?<=\d),(?=\d{3})", "", t)
        # 符号: 数字の前の − / - / + (語中のハイフンは対象外)
        t = re.sub(r"(?:(?<=^)|(?<=[^\w]))[−\-](?=\d)", "マイナス", t)
        t = re.sub(r"(?:(?<=^)|(?<=[^\w]))\+(?=\d)", "プラス", t)
        # 辞書の置換(長い表記から)
        for a, b in self.replace:
            t = t.replace(a, b)
        # 小数(29.5 → ニジューキューテンゴー)
        t = re.sub(r"(\d+)\.(\d+)", self.decimal, t)
        # 記号
        t = t.replace("%", "パーセント")
        for a, b in self.symbols.items():
            t = t.replace(a, b)
        # 略語(英字の連続)。辞書にあれば置換、無ければ1文字ずつ(OpenJTalk は英字1文字は読める)
        def acr(m):
            w = m.group(0)
            if w in self.acronyms:
                return self.acronyms[w]
            if w.upper() in self.acronyms:
                return self.acronyms[w.upper()]
            if w.isupper():
                return "".join(self.acronyms.get(c, c) for c in w)
            return w
        keys = sorted(self.acronyms, key=len, reverse=True)
        if keys:
            t = re.sub("|".join(re.escape(k) for k in keys) + r"|[A-Za-z]+", acr, t)
        return t

    def kana(self, text: str) -> str:
        return self.pj.g2p(text, kana=True)


def install_user_dict(cfg: dict, workdir: Path) -> None:
    entries = cfg.get("user_dict", [])
    if not entries:
        return
    import pyopenjtalk
    csv = workdir / "user_dict.csv"
    lines = []
    for e in entries:
        lines.append(
            f"{e['surface']},,,1,名詞,一般,*,*,*,*,{e['surface']},{e['reading']},{e.get('pron', e['reading'])},{e.get('accent', '0/' + str(len(e['reading'])))},*"
        )
    csv.write_text("\n".join(lines) + "\n", encoding="utf-8")
    dic = workdir / "user.dic"
    pyopenjtalk.mecab_dict_index(str(csv), str(dic))
    pyopenjtalk.update_global_jtalk_with_user_dict(str(dic))


# ---------------------------------------------------------------- 音声


def to_float(w: np.ndarray) -> np.ndarray:
    w = np.asarray(w, dtype=np.float64)
    if np.abs(w).max() > 2.0:  # pyopenjtalk は int16 相当のスケールの float64 を返す
        w = w / 32768.0
    return w


def silence(sec: float) -> np.ndarray:
    return np.zeros(int(round(sec * SR)), dtype=np.float64)


def loudness_match(w: np.ndarray, target_rms_db: float = -20.0, peak_db: float = -1.0) -> np.ndarray:
    voiced = w[np.abs(w) > 1e-3]
    if voiced.size == 0:
        return w
    rms = np.sqrt(np.mean(voiced ** 2))
    g = 10 ** (target_rms_db / 20) / max(rms, 1e-9)
    peak = np.abs(w).max() * g
    lim = 10 ** (peak_db / 20)
    if peak > lim:
        g *= lim / peak
    return w * g


def write_wav(path: Path, w: np.ndarray) -> None:
    w = np.clip(w, -1.0, 1.0)
    wavfile.write(str(path), SR, (w * 32767).astype(np.int16))


def trim(w: np.ndarray, thr: float = 2e-3, pad: float = 0.03) -> np.ndarray:
    idx = np.where(np.abs(w) > thr)[0]
    if idx.size == 0:
        return w
    a = max(0, idx[0] - int(pad * SR))
    b = min(len(w), idx[-1] + int(pad * SR))
    return w[a:b]


def ffprobe_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


def convert_override(src: Path, dst: Path) -> float:
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", str(dst)],
        check=True,
    )
    return ffprobe_duration(dst)


def find_override(override_dir: Path, sid: str) -> Path | None:
    for ext in (".wav", ".flac", ".mp3", ".m4a", ".aac", ".ogg"):
        p = override_dir / f"{sid}{ext}"
        if p.exists():
            return p
    return None


# ---------------------------------------------------------------- main


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--deck", required=True)
    ap.add_argument("--out", required=True, help="作業ディレクトリ(audio/ と durations.json を作る)")
    ap.add_argument("--readings", default=str(HERE / "readings.json"))
    ap.add_argument("--override-dir", default=str(HERE / "audio_override"))
    ap.add_argument("--speed", type=float, default=1.08, help="話速(1.0=OpenJTalk既定。大きいほど速い。1.08で約335字/分)")
    ap.add_argument("--half-tone", type=float, default=0.0, help="ピッチ(半音単位。+で高く)")
    ap.add_argument("--sentence-gap", type=float, default=0.40, help="文と文の間の無音(秒)")
    ap.add_argument("--ids", default="")
    ap.add_argument("--force", action="store_true", help="キャッシュを無視して合成し直す")
    ap.add_argument("--dump-kana", action="store_true", help="合成せず、正規化とカナ読みだけを出力")
    a = ap.parse_args(argv)

    d = deckmod.load_deck(a.deck)
    out = Path(a.out)
    audio_dir = out / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    override_dir = Path(a.override_dir)

    norm = Normalizer(Path(a.readings))
    install_user_dict(norm.cfg, out)

    ids = [s for s in a.ids.split(",") if s] or d["order"]
    dur_path = out / "durations.json"
    durations = json.loads(dur_path.read_text(encoding="utf-8")) if dur_path.exists() else {}
    durations = {k: v for k, v in durations.items() if k in d["order"]}
    check_lines = []
    settings_key = json.dumps([a.speed, a.half_tone, a.sentence_gap, norm.cfg], ensure_ascii=False, sort_keys=True)

    import pyopenjtalk

    for sid in ids:
        text = deckmod.narration(d["project_dir"], sid)
        sents = deckmod.split_sentences(text)
        wav_path = audio_dir / f"{sid}.wav"
        check_lines.append(f"## {sid}")
        entry = {"text": text, "chars": len(text)}

        ov = find_override(override_dir, sid)
        if ov is not None and not a.dump_kana:
            secs = convert_override(ov, wav_path)
            entry.update(seconds=round(secs, 3), source="override", override=str(ov), sentences=None)
            durations[sid] = entry
            print(f"[tts] {sid}: override {ov.name} {secs:.2f}s", flush=True)
            check_lines.append(f"(録音に差し替え: {ov})")
            continue

        h = hashlib.sha1((settings_key + text).encode()).hexdigest()[:12]
        prev = durations.get(sid)
        normed = [norm.normalize(s) for s in sents]
        for s, n in zip(sents, normed):
            check_lines.append(f"元: {s}\n正規化: {n}\n読み: {norm.kana(n)}")
        if a.dump_kana:
            continue
        if (not a.force and prev and prev.get("hash") == h and prev.get("source") == "tts" and wav_path.exists()):
            print(f"[tts] {sid}: cached {prev['seconds']:.2f}s", flush=True)
            continue

        parts, sent_times, t = [], [], 0.0
        for i, (s, n) in enumerate(zip(sents, normed)):
            w, sr = pyopenjtalk.tts(n, speed=a.speed, half_tone=a.half_tone)
            if sr != SR:
                raise RuntimeError(f"unexpected sample rate {sr}")
            w = trim(to_float(w))
            if i > 0:
                g = silence(a.sentence_gap)
                parts.append(g)
                t += len(g) / SR
            start = t
            parts.append(w)
            t += len(w) / SR
            sent_times.append({"text": s, "start": round(start, 3), "end": round(t, 3)})
        wav = loudness_match(np.concatenate(parts) if parts else silence(0.5))
        write_wav(wav_path, wav)
        secs = len(wav) / SR
        entry.update(seconds=round(secs, 3), source="tts", hash=h, sentences=sent_times,
                     cpm=round(len(text) / secs * 60, 1) if secs else None)
        durations[sid] = entry
        print(f"[tts] {sid}: {secs:.2f}s ({entry['cpm']} 字/分)", flush=True)

    (out / "readings_check.txt").write_text("\n".join(check_lines) + "\n", encoding="utf-8")
    if a.dump_kana:
        print(f"[tts] wrote {out / 'readings_check.txt'}")
        return
    ordered = {sid: durations[sid] for sid in d["order"] if sid in durations}
    dur_path.write_text(json.dumps(ordered, ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(v["seconds"] for v in ordered.values())
    chars = sum(v["chars"] for v in ordered.values())
    print(f"[tts] total narration {total:.1f}s ({total/60:.2f} min), {chars} chars, {chars/total*60:.0f} 字/分")


if __name__ == "__main__":
    main()
