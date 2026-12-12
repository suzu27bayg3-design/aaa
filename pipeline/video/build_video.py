#!/usr/bin/env python3
"""build_video.py — 静止画(frames/<id>.png)と音声(audio/<id>.wav)を連結して MP4・SRT・チャプターを作る。

使い方:
  python build_video.py --deck <deck.json|project dir> --work <作業ディレクトリ> --out <出力ディレクトリ> --slug <slug>
                        [--lead 0.3] [--tail 0.5] [--cover-lead 1.0] [--cover-tail 1.2] [--last-tail 3.0]
                        [--fps 24] [--crf 24] [--srt-timing auto|ratio]

各スライドの表示時間 = 先頭の間 + 音声の長さ + 末尾の間(表紙と最後は長め)を、1フレーム(1/fps 秒)単位に切り上げる。
音声も同じ長さに無音で埋めてから連結するので、映像と音声は1サンプル単位で一致し、ずれが積み上がらない。

出力:
  <out>/<slug>.mp4        H.264(yuv420p, CRF) + AAC。チャプターをMP4のメタデータにも埋め込む
  <out>/<slug>.srt        字幕(焼き込みなし)。文ごとの合成時刻(auto)または文字数比(ratio)で時刻を割り当てる
  <out>/chapters.txt      YouTube のチャプター形式(00:00 タイトル)。章名は --config の chapter_titles、無ければ sections の description の「:」より前
  <out>/timeline.json     スライドごとの開始・終了・音声の長さ
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import deck as deckmod  # noqa: E402

SR = 48000


def fmt_srt(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def fmt_chapter(t: float, long: bool) -> str:
    s = int(t)  # 切り捨て(YouTube は秒単位。早めに出る方が自然)
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    return f"{h}:{m:02d}:{s:02d}" if long else f"{m:02d}:{s:02d}"


def read_wav(path: Path) -> np.ndarray:
    sr, w = wavfile.read(str(path))
    if sr != SR:
        raise RuntimeError(f"{path}: sample rate {sr} (expected {SR}; tts.py で変換される)")
    if w.ndim > 1:
        w = w.mean(axis=1).astype(np.int16)
    return w.astype(np.int16)


# ------------------------------------------------------------------ 字幕


def wrap_line(s: str, width: int) -> str:
    """1行 width 字を目安に、読点・助詞の後ろで2行に折る。"""
    if len(s) <= width:
        return s
    best = None
    for i in range(len(s) // 2 - 8, len(s) // 2 + 9):
        if 0 < i < len(s) and s[i - 1] in "、,」』)":
            if best is None or abs(i - len(s) / 2) < abs(best - len(s) / 2):
                best = i
    if best is None:
        best = (len(s) + 1) // 2
    return s[:best] + "\n" + s[best:]


def chunk_sentence(s: str, max_chars: int) -> list[str]:
    """長い文は読点で区切って、1枚の字幕が max_chars 字程度に収まるようにする。"""
    if len(s) <= max_chars:
        return [s]
    pieces = re.findall(r"[^、]+、?", s)
    out, cur = [], ""
    for p in pieces:
        if cur and len(cur) + len(p) > max_chars:
            out.append(cur)
            cur = p
        else:
            cur += p
    if cur:
        out.append(cur)
    # 極端に短い末尾は前に寄せる
    if len(out) >= 2 and len(out[-1]) < 8:
        out[-2] += out.pop()
    return out


def subtitle_events(entry: dict, offset: float, mode: str, max_chars: int) -> list[tuple[float, float, str]]:
    text = entry.get("text", "")
    sents = entry.get("sentences") if mode == "auto" else None
    if not sents:
        # 文字数比: 音声の全長を文字数で配る
        parts = deckmod.split_sentences(text)
        total = sum(len(p) for p in parts) or 1
        t, sents = 0.0, []
        for p in parts:
            d = entry["seconds"] * len(p) / total
            sents.append({"text": p, "start": t, "end": t + d})
            t += d
    ev = []
    for s in sents:
        chunks = chunk_sentence(s["text"], max_chars)
        tot = sum(len(c) for c in chunks)
        t0 = s["start"]
        for c in chunks:
            d = (s["end"] - s["start"]) * len(c) / tot
            ev.append((offset + t0, offset + t0 + d, c))
            t0 += d
    return ev


# ------------------------------------------------------------------ main


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--deck", required=True)
    ap.add_argument("--work", required=True, help="frames/ audio/ durations.json があるディレクトリ")
    ap.add_argument("--out", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--lead", type=float, default=0.3)
    ap.add_argument("--tail", type=float, default=0.5)
    ap.add_argument("--cover-lead", type=float, default=1.0)
    ap.add_argument("--cover-tail", type=float, default=1.2)
    ap.add_argument("--last-tail", type=float, default=3.0)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--crf", type=int, default=24)
    ap.add_argument("--preset", default="medium")
    ap.add_argument("--audio-bitrate", default="128k")
    ap.add_argument("--srt-timing", choices=["auto", "ratio"], default="auto",
                    help="auto=合成時の文ごとの時刻を使う(録音差し替えのスライドは文字数比)。ratio=常に文字数比")
    ap.add_argument("--srt-max-chars", type=int, default=44, help="字幕1枚の最大字数の目安(2行)")
    ap.add_argument("--srt-line-width", type=int, default=24)
    ap.add_argument("--min-chapter", type=float, default=10.0)
    ap.add_argument("--config", default="", help="chapter_titles({section名: 章名})を持つ JSON(任意)")
    ap.add_argument("--frame-seq", default="", help="連番PNG(%%06d.png、--fps で再生)を映像に使う。省略時は frames/<id>.png の静止画")
    ap.add_argument("--tune", default="stillimage", help="x264 の -tune。動きのある映像では none")
    ap.add_argument("--loudnorm", action="store_true", help="音声を loudnorm 2パス(I=-14 LUFS, TP=-1 dBTP)でそろえる")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--tp", type=float, default=-1.0)
    ap.add_argument("--gap-turn", type=float, default=None, help="スライドの境目で話者が替わるときの、前の音声の終わりから次の音声の始まりまでの無音(秒)。省略時は --lead/--tail のまま")
    ap.add_argument("--gap-same", type=float, default=None, help="境目で同じ話者が続くときの無音(秒)。--gap-turn と一緒に指定する")
    ap.add_argument("--lead-share", type=float, default=0.6, help="境目の無音のうち、次のスライド側(先頭)に割り当てる割合")
    ap.add_argument("--lra", type=float, default=11.0)
    ap.add_argument("--ln-trim", type=float, default=0.0, help="loudnorm の後に足すゲイン(dB)。loudnorm が線形に合わせきれず目標より小さく出るとき用。足した後は alimiter で -TP に抑える")
    ap.add_argument("--channels", type=int, default=1)
    ap.add_argument("--no-video", action="store_true", help="SRT・チャプターだけ作る")
    a = ap.parse_args(argv)

    d = deckmod.load_deck(a.deck)
    work, out = Path(a.work), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    durations = json.loads((work / "durations.json").read_text(encoding="utf-8"))
    order = d["order"]
    missing = [s for s in order if s not in durations or not (work / "frames" / f"{s}.png").exists()]
    if missing:
        sys.exit(f"missing frames/audio for: {missing}")

    spf = SR // a.fps if SR % a.fps == 0 else None
    if spf is None:
        sys.exit(f"fps {a.fps} must divide {SR}")

    # ---- タイムライン(フレーム単位に揃える)
    def edge_spk(sid, last):
        ss = durations[sid].get("sentences") or []
        return (ss[-1] if last else ss[0]).get("spk") if ss else None
    timeline, audio_parts, t_frames = [], [], 0
    for i, sid in enumerate(order):
        w = read_wav(work / "audio" / f"{sid}.wav")
        lead = a.cover_lead if i == 0 else a.lead
        tail = a.last_tail if i == len(order) - 1 else (a.cover_tail if i == 0 else a.tail)
        if a.gap_turn is not None and a.gap_same is not None:
            if i > 0:
                p, q = edge_spk(order[i - 1], True), edge_spk(sid, False)
                if p and q:
                    lead = (a.gap_turn if p != q else a.gap_same) * a.lead_share
            if i < len(order) - 1:
                p, q = edge_spk(sid, True), edge_spk(order[i + 1], False)
                if p and q:
                    tail = (a.gap_turn if p != q else a.gap_same) * (1 - a.lead_share)
        lead_n = int(round(lead * SR))
        need = lead_n + len(w) + int(round(tail * SR))
        frames = -(-need // spf)  # 切り上げ
        seg_n = frames * spf
        seg = np.zeros(seg_n, dtype=np.int16)
        seg[lead_n:lead_n + len(w)] = w
        audio_parts.append(seg)
        start = t_frames * spf / SR
        timeline.append({"id": sid, "start": round(start, 3), "end": round((t_frames + frames) * spf / SR, 3),
                         "frames": frames, "audio": round(len(w) / SR, 3), "lead": lead,
                         "speech_start": round(start + lead, 3), "source": durations[sid].get("source")})
        t_frames += frames
    total = t_frames * spf / SR
    full = np.concatenate(audio_parts)
    narr = work / "narration_full.wav"
    wavfile.write(str(narr), SR, full)
    (out / "timeline.json").write_text(json.dumps({"total": round(total, 3), "fps": a.fps, "slides": timeline},
                                                  ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- 字幕
    events = []
    for tl in timeline:
        events += subtitle_events(durations[tl["id"]], tl["speech_start"], a.srt_timing, a.srt_max_chars)
    with open(out / f"{a.slug}.srt", "w", encoding="utf-8") as f:
        for n, (s, e, txt) in enumerate(events, 1):
            f.write(f"{n}\n{fmt_srt(s)} --> {fmt_srt(e)}\n{wrap_line(txt, a.srt_line_width)}\n\n")

    # ---- チャプター
    start_of = {tl["id"]: tl["start"] for tl in timeline}
    titles = {}
    if a.config and Path(a.config).exists():
        titles = json.loads(Path(a.config).read_text(encoding="utf-8")).get("chapter_titles", {})
    chapters = []
    for key, sec in d["sections"].items():
        sid = sec.get("start")
        if sid not in start_of:
            continue
        desc = sec.get("description", key)
        name = titles.get(key) or re.split(r"[::]", desc, maxsplit=1)[0].strip() or key
        chapters.append([start_of[sid], name])
    chapters.sort()
    if not chapters or chapters[0][0] > 0:
        chapters.insert(0, [0.0, "はじめに"])
    chapters[0][0] = 0.0
    # 10秒未満の章は次の章とまとめる(YouTube の条件)
    merged = []
    for i, (t, name) in enumerate(chapters):
        nxt = chapters[i + 1][0] if i + 1 < len(chapters) else total
        if merged and (nxt - t) < a.min_chapter:
            merged[-1][1] += "・" + name
            continue
        if merged and (t - merged[-1][0]) < a.min_chapter:
            merged[-1][1] += "・" + name
            continue
        merged.append([t, name])
    long = total >= 3600
    lines = [f"{fmt_chapter(t, long)} {name}" for t, name in merged]
    (out / "chapters.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # ---- MP4
    if not a.no_video:
        concat = work / "frames_concat.txt"
        with open(concat, "w", encoding="utf-8") as f:
            for tl in timeline:
                p = (work / "frames" / f"{tl['id']}.png").resolve()
                f.write(f"file '{p}'\nduration {tl['frames'] / a.fps:.6f}\n")
            f.write(f"file '{(work / 'frames' / (timeline[-1]['id'] + '.png')).resolve()}'\n")
        meta = work / "chapters.ffmeta"
        with open(meta, "w", encoding="utf-8") as f:
            f.write(";FFMETADATA1\n")
            f.write(f"title={d['title']}\n")
            for i, (t, name) in enumerate(merged):
                end = merged[i + 1][0] if i + 1 < len(merged) else total
                f.write(f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(t * 1000)}\nEND={int(end * 1000)}\ntitle={name}\n")
        mp4 = out / f"{a.slug}.mp4"
        af = []
        if a.loudnorm:
            base = f"loudnorm=I={a.lufs}:TP={a.tp}:LRA={a.lra}"
            r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(narr), "-af", base + ":print_format=json", "-f", "null", "-"],
                               capture_output=True, text=True, check=True)
            m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
            print("[build] loudnorm pass1:", m, flush=True)
            af = ["-af", f"{base}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
                  + (f",volume={a.ln_trim}dB,alimiter=limit={10 ** (a.tp / 20):.3f}:level=disabled" if a.ln_trim else "") + f",aresample={SR}"]
        vin = (["-framerate", str(a.fps), "-i", str(Path(a.frame_seq) / "%06d.png")] if a.frame_seq
               else ["-f", "concat", "-safe", "0", "-i", str(concat)])
        tune = [] if a.tune in ("", "none") else ["-tune", a.tune]
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "warning", "-stats",
            *vin,
            "-i", str(narr),
            "-i", str(meta),
            "-map", "0:v", "-map", "1:a", "-map_metadata", "2", "-map_chapters", "2",
            "-vf", f"fps={a.fps},scale=1920:1080:flags=lanczos,format=yuv420p",
            "-c:v", "libx264", "-preset", a.preset, *tune, "-crf", str(a.crf),
            "-g", str(a.fps * 10), "-r", str(a.fps),
            *af, "-c:a", "aac", "-b:a", a.audio_bitrate, "-ar", str(SR), "-ac", str(a.channels),
            "-frames:v", str(t_frames),
            "-movflags", "+faststart",
            str(mp4),
        ]
        print("[build]", " ".join(cmd), flush=True)
        subprocess.run(cmd, check=True)

    print(f"[build] slides={len(order)} total={total:.2f}s ({total/60:.2f} min) srt_events={len(events)}")
    print("[build] chapters:\n" + "\n".join(lines))


if __name__ == "__main__":
    main()
