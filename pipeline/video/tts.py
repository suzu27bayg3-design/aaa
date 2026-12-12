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
    """kana_numbers=True: OpenJTalk 用(小数・促音を pyopenjtalk のカナ読みで整える)。
    kana_numbers=False: VOICEVOX 用(数字はエンジンに任せる。pyopenjtalk 不要)。
    text_user_dict=True: user_dict の語を、その読み(カナ)に置換する(VOICEVOX 用。OpenJTalk は辞書を登録する)。
    """

    def __init__(self, readings_path: Path, kana_numbers: bool = True, text_user_dict: bool = False):
        self.cfg = json.loads(Path(readings_path).read_text(encoding="utf-8"))
        self.replace = sorted(self.cfg.get("replace", {}).items(), key=lambda kv: -len(kv[0]))
        self.acronyms = self.cfg.get("acronyms", {})
        self.symbols = self.cfg.get("symbols", {})
        self.digit = self.cfg.get("digit_kana", {})
        self.kana_numbers = kana_numbers
        self.udict = []
        if text_user_dict:
            self.udict = sorted(
                ((e["surface"], e.get("pron", e["reading"])) for e in self.cfg.get("user_dict", [])),
                key=lambda kv: -len(kv[0]),
            )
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
        # ユーザー辞書の語を読み(カナ)に置換(VOICEVOX 用)
        for surface, reading in self.udict:
            t = t.replace(surface, reading)
        # 小数(29.5 → ニジューキューテンゴー)。VOICEVOX ではエンジンに任せる
        if self.kana_numbers:
            t = re.sub(r"(\d+)\.(\d+)", self.decimal, t)
        else:
            # VOICEVOX: 整数部はエンジンに任せ、小数部だけ1桁ずつカナにする(67.94円 が『ヨエン』と読まれるのを防ぐ)
            t = re.sub(r"(\d+)\.(\d+)",
                       lambda m: m.group(1) + "テン" + "".join(self.digit.get(c, c) for c in m.group(2)), t)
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
        if not self.kana_numbers:  # VOICEVOX: 読みはエンジン側。VoicevoxClient.kana() で確認する
            return "(VOICEVOX エンジンの読みは audio_query で確認)"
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


# ---------------------------------------------------------------- VOICEVOX


class VoicevoxClient:
    """VOICEVOX ENGINE の HTTP API(既定 http://127.0.0.1:50021)を標準ライブラリだけで呼ぶ。

    手順: POST /audio_query?text=...&speaker=ID → JSON(話速等を調整) → POST /synthesis?speaker=ID → WAV。
    仕様: https://github.com/VOICEVOX/voicevox_engine (エンジン起動中は <url>/docs でも確認できる)
    ※ この環境からは VOICEVOX を取得・起動できないため、このクラスは「未検証」(利用者のPCで確認する)。
    """

    def __init__(self, base_url: str, speaker: int | None, speaker_name: str, style: str):
        self.base = base_url.rstrip("/")
        self.speaker = speaker
        self.speaker_name = speaker_name
        self.style = style

    def _req(self, path: str, params: dict | None = None, body: bytes | None = None,
             method: str = "GET", ctype: str | None = None) -> bytes:
        import urllib.error
        import urllib.parse
        import urllib.request
        url = self.base + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, data=body, method=method)
        if ctype:
            req.add_header("Content-Type", ctype)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.URLError as e:
            raise SystemExit(
                f"VOICEVOX エンジンに接続できません({url}): {e}\n"
                "→ VOICEVOX アプリ(またはエンジン)を起動してから、もう一度実行してください。"
                " 既定のアドレスは http://127.0.0.1:50021 です(--voicevox-url で変更)。"
            )

    def speakers(self) -> list:
        return json.loads(self._req("/speakers").decode("utf-8"))

    def resolve_speaker(self) -> int:
        """--speaker が無ければ、/speakers から 名前+スタイル で ID を引く(IDを決め打ちしない)。"""
        if self.speaker is not None:
            return self.speaker
        for sp in self.speakers():
            if sp.get("name") == self.speaker_name:
                for st in sp.get("styles", []):
                    if st.get("name") == self.style:
                        self.speaker = int(st["id"])
                        return self.speaker
        names = [f"{sp['name']}:{[s['name'] for s in sp.get('styles', [])]}" for sp in self.speakers()]
        raise SystemExit(f"話者『{self.speaker_name}』スタイル『{self.style}』が見つかりません。--list-speakers で確認してください。\n" + "\n".join(names))

    def list_speakers(self) -> None:
        for sp in self.speakers():
            for st in sp.get("styles", []):
                print(f"{st['id']:>4}  {sp['name']} / {st['name']}")

    def query(self, text: str) -> dict:
        sid = self.resolve_speaker()
        raw = self._req("/audio_query", {"text": text, "speaker": sid}, body=b"", method="POST")
        return json.loads(raw.decode("utf-8"))

    @staticmethod
    def kana(query: dict) -> str:
        out = []
        for ap in query.get("accent_phrases", []):
            out.append("".join(m.get("text", "") for m in ap.get("moras", [])))
            if ap.get("pause_mora"):
                out.append("、")
        return "".join(out)

    def synthesize(self, text: str, speed: float, pitch: float, intonation: float, volume: float,
                   pre_pause: float = 0.0, post_pause: float = 0.0) -> tuple[np.ndarray, str]:
        import io
        q = self.query(text)
        q["speedScale"] = speed
        q["pitchScale"] = pitch
        q["intonationScale"] = intonation
        q["volumeScale"] = volume
        q["prePhonemeLength"] = pre_pause
        q["postPhonemeLength"] = post_pause
        q["outputSamplingRate"] = SR
        q["outputStereo"] = False
        raw = self._req("/synthesis", {"speaker": self.resolve_speaker()},
                        body=json.dumps(q, ensure_ascii=False).encode("utf-8"),
                        method="POST", ctype="application/json")
        sr, w = wavfile.read(io.BytesIO(raw))
        w = to_float(w) if w.dtype.kind == "f" else w.astype(np.float64) / 32768.0
        if w.ndim > 1:
            w = w.mean(axis=1)
        if sr != SR:  # エンジンが指定のサンプリングレートで返さなかった場合
            from scipy.signal import resample_poly
            from math import gcd
            g = gcd(SR, sr)
            w = resample_poly(w, SR // g, sr // g)
        return w, self.kana(q)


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
    ap.add_argument("--engine", choices=["openjtalk", "voicevox"], default="openjtalk",
                    help="音声合成の方式。voicevox は VOICEVOX ENGINE(ずんだもん等)を HTTP で呼ぶ(要:エンジン起動)")
    ap.add_argument("--speed", type=float, default=None,
                    help="話速。openjtalk 既定1.08(約335字/分)、voicevox は speedScale で既定1.0(VOICEVOX の標準。結果の字/分を見て調整)")
    ap.add_argument("--half-tone", type=float, default=0.0, help="ピッチ。openjtalk は半音単位、voicevox は pitchScale(0.0が標準。±0.15程度)")
    ap.add_argument("--sentence-gap", type=float, default=0.40, help="文と文の間の無音(秒)")
    ap.add_argument("--turn-gap", type=float, default=None,
                    help="--dialogue で話者が替わるところだけの無音(秒)。省略時は --sentence-gap と同じ。会話の交代の間は日本語で約0.1秒(Stivers et al., PNAS 2009)")
    ap.add_argument("--voicevox-url", default="http://127.0.0.1:50021", help="VOICEVOX ENGINE のアドレス")
    ap.add_argument("--speaker", type=int, default=None, help="VOICEVOX の話者(スタイル)ID。省略時は --speaker-name/--style から /speakers で引く")
    ap.add_argument("--speaker-name", default="ずんだもん", help="VOICEVOX の話者名(既定: ずんだもん)")
    ap.add_argument("--style", default="ノーマル", help="VOICEVOX のスタイル名(既定: ノーマル)")
    ap.add_argument("--intonation", type=float, default=1.0, help="VOICEVOX の抑揚(intonationScale。1.0が標準)")
    ap.add_argument("--volume", type=float, default=1.0, help="VOICEVOX の音量(volumeScale)")
    ap.add_argument("--dialogue", action="store_true",
                    help="aside が 'M: ...'/'Z: ...' の掛け合いのとき、行頭の記号で声を切り替える(voicevox のみ)。Z=--speaker-name、M=--speaker-name-m")
    ap.add_argument("--speaker-name-m", default="四国めたん", help="--dialogue の M の話者名")
    ap.add_argument("--style-m", default="ノーマル", help="--dialogue の M のスタイル名")
    ap.add_argument("--list-speakers", action="store_true", help="VOICEVOX の話者とIDの一覧を出して終了")
    ap.add_argument("--ids", default="")
    ap.add_argument("--force", action="store_true", help="キャッシュを無視して合成し直す")
    ap.add_argument("--dump-kana", action="store_true", help="合成せず、正規化とカナ読みだけを出力")
    a = ap.parse_args(argv)

    vv = None
    vvm = None
    if a.engine == "voicevox":
        vv = VoicevoxClient(a.voicevox_url, a.speaker, a.speaker_name, a.style)
        if a.list_speakers:
            vv.list_speakers()
            return
        if a.speed is None:
            a.speed = 1.0
    elif a.speed is None:
        a.speed = 1.08

    d = deckmod.load_deck(a.deck)
    out = Path(a.out)
    audio_dir = out / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    override_dir = Path(a.override_dir)

    if vv is None:
        norm = Normalizer(Path(a.readings))
        install_user_dict(norm.cfg, out)
    else:
        norm = Normalizer(Path(a.readings), kana_numbers=False, text_user_dict=True)
        vvm = None
        if a.dialogue:
            vvm = VoicevoxClient(a.voicevox_url, None, a.speaker_name_m, a.style_m)
            vvm.resolve_speaker()
            print(f"[tts] dialogue: M={a.speaker_name_m}/{a.style_m} → {vvm.speaker}", flush=True)
        vv.resolve_speaker()  # 話者が見つからない/接続できない場合は、ここで止まる
        print(f"[tts] VOICEVOX: {a.speaker_name}/{a.style} → speaker id {vv.speaker}", flush=True)

    ids = [s for s in a.ids.split(",") if s] or d["order"]
    dur_path = out / "durations.json"
    durations = json.loads(dur_path.read_text(encoding="utf-8")) if dur_path.exists() else {}
    durations = {k: v for k, v in durations.items() if k in d["order"]}
    check_lines = []
    settings_key = json.dumps(
        [a.engine, a.speed, a.half_tone, a.sentence_gap, norm.cfg,
         (vv.speaker, a.intonation, a.volume, vvm.speaker if vvm else None) if vv else None]
        + ([a.turn_gap] if a.turn_gap is not None else []),
        ensure_ascii=False, sort_keys=True)

    pyopenjtalk = None
    if vv is None:
        import pyopenjtalk

    for sid in ids:
        spks: list[str] = []
        if vvm is not None:
            sents = []
            for spk, utt in deckmod.utterances(d["project_dir"], sid):
                for s in deckmod.split_sentences(utt):
                    sents.append(s)
                    spks.append(spk)
            text = "".join(sents)
        else:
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
            if vv is not None and a.dump_kana:  # VOICEVOX の読みはエンジンに聞く(audio_query)
                reading = vv.kana(vv.query(n))
            else:
                reading = norm.kana(n)
            check_lines.append(f"元: {s}\n正規化: {n}\n読み: {reading}")
        if a.dump_kana:
            continue
        if (not a.force and prev and prev.get("hash") == h and prev.get("source") == "tts" and wav_path.exists()):
            print(f"[tts] {sid}: cached {prev['seconds']:.2f}s", flush=True)
            continue

        parts, sent_times, t = [], [], 0.0
        for i, (s, n) in enumerate(zip(sents, normed)):
            if vv is not None:
                cl = vvm if (vvm is not None and spks[i] == "M") else vv
                w, kana_read = cl.synthesize(n, a.speed, a.half_tone, a.intonation, a.volume)
                check_lines.append(f"VOICEVOXの読み: {kana_read}")
                w = trim(w)
            else:
                w, sr = pyopenjtalk.tts(n, speed=a.speed, half_tone=a.half_tone)
                if sr != SR:
                    raise RuntimeError(f"unexpected sample rate {sr}")
                w = trim(to_float(w))
            if i > 0:
                turn = a.turn_gap is not None and spks and spks[i] != spks[i - 1]
                g = silence(a.turn_gap if turn else a.sentence_gap)
                parts.append(g)
                t += len(g) / SR
            start = t
            parts.append(w)
            t += len(w) / SR
            sent_times.append({"text": s, "start": round(start, 3), "end": round(t, 3), **({"spk": spks[i]} if spks else {})})
        wav = loudness_match(np.concatenate(parts) if parts else silence(0.5))
        write_wav(wav_path, wav)
        secs = len(wav) / SR
        entry.update(seconds=round(secs, 3), source="tts", hash=h, sentences=sent_times,
                     cpm=round(len(text) / secs * 60, 1) if secs else None,
                     engine=a.engine, voice=(f"VOICEVOX:{a.speaker_name}" if vv else "Open JTalk"))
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
