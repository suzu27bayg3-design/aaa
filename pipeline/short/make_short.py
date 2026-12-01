#!/usr/bin/env python3
"""make_short.py — scenes_*.json から、縦型(1080×1920)のショート動画 MP4 を作る。

手順: ①render_short.js で各場面の画像を描画 → ②各場面のナレーションを音声合成(VOICEVOX。既定はずんだもん/ノーマル/標準設定)
      → ③場面ごとの長さ(音声+前後の間)で画像を並べ、音声を連結して MP4 に書き出し → ④SRT と一覧を出力。

使い方:
  python3 make_short.py scenes_hamamatsu_6965.json --out build [--engine voicevox] [--voice-credit "VOICEVOX:ずんだもん"]
    --skip-render   描画済みの画像を使う
    --speed X       話速(VOICEVOX の speedScale。既定 1.0=標準)
前提: VOICEVOX ENGINE が起動していること(既定 http://127.0.0.1:50021)。メモリ節約のため、合成が終わったらエンジンを止めてから
      ffmpeg を走らせる運用を推奨(この環境では同時だと ffmpeg がメモリ不足で停止した。--no-ffmpeg で合成だけ行い、後で --skip-tts)。
依存: numpy scipy ffmpeg node+playwright。tts.py(../video/)の正規化・VOICEVOX クライアントを再利用する。
音声を自前録音にする場合: <out>/audio_override/<scene id>.wav を置く(あれば合成より優先)。
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "video"))
import tts  # noqa: E402  (Normalizer, VoicevoxClient, trim, loudness_match, write_wav, SR)

FPS = 24
SR = tts.SR


def run(cmd, **kw):
    print("[run]", " ".join(str(c) for c in cmd)[:200], flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def make_sfx(kind: str) -> np.ndarray:
    """控えめな効果音を合成する(ナレーションの邪魔にならないよう小さめ)。pop=弾む音、slam=叩きつける音、whoosh=場面切り替え。"""
    rng = np.random.default_rng(7)
    if kind == "pop":
        x = np.arange(int(0.14 * SR)) / SR
        f = 300 + 700 * np.exp(-x * 14)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 26) * 0.30
    if kind == "slam":
        x = np.arange(int(0.34 * SR)) / SR
        low = np.sin(2 * np.pi * np.cumsum(55 + 90 * np.exp(-x * 22)) / SR) * np.exp(-x * 11)
        click = rng.standard_normal(len(x)) * np.exp(-x * 70) * 0.35
        return (low * 0.5 + click) * 0.8
    from scipy.signal import butter, sosfilt
    n = int(0.36 * SR)
    noise = rng.standard_normal(n)
    y = sosfilt(butter(2, [600, 5500], btype="band", fs=SR, output="sos"), noise)
    env = np.sin(np.pi * np.arange(n) / n) ** 2
    return y * env * 0.10


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenes")
    ap.add_argument("--out", default=str(HERE / "build"))
    ap.add_argument("--engine", choices=["voicevox", "openjtalk"], default="voicevox")
    ap.add_argument("--voicevox-url", default="http://127.0.0.1:50021")
    ap.add_argument("--speaker", type=int, default=None)
    ap.add_argument("--speaker-name", default="ずんだもん")
    ap.add_argument("--style", default="ノーマル")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--readings", default=str(HERE.parent / "video" / "readings.json"))
    ap.add_argument("--crf", type=int, default=22)
    ap.add_argument("--skip-render", action="store_true")
    ap.add_argument("--skip-tts", action="store_true")
    ap.add_argument("--anim", action="store_true", help="動きのある版(字幕なし・30fps・効果音つき)。scenes は *_anim.json を使う")
    ap.add_argument("--no-sfx", action="store_true", help="効果音を入れない")
    ap.add_argument("--no-ffmpeg", action="store_true", help="音声合成までで止める(エンジンを止めてから --skip-tts で再実行)")
    a = ap.parse_args()

    meta = json.loads(Path(a.scenes).read_text(encoding="utf-8"))
    out = Path(a.out)
    frames, audio_dir = out / "frames", out / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    pre, post = float(meta.get("pre", 0.15)), float(meta.get("post", 0.35))

    if not a.skip_render:
        run(["node", HERE / "render_short.js", a.scenes, frames])

    # ---- 音声
    dpath = out / "durations.json"
    if not a.skip_tts:
        if a.engine == "voicevox":
            vv = tts.VoicevoxClient(a.voicevox_url, a.speaker, a.speaker_name, a.style)
            vv.resolve_speaker()
            norm = tts.Normalizer(Path(a.readings), kana_numbers=False, text_user_dict=True)
            print(f"[tts] VOICEVOX {a.speaker_name}/{a.style} → id {vv.speaker}", flush=True)
        else:
            import pyopenjtalk
            norm = tts.Normalizer(Path(a.readings))
            tts.install_user_dict(norm.cfg, out)
        dur = {}
        for sc in meta["scenes"]:
            sid, text = sc["id"], sc["narration"]
            ov = out / "audio_override" / f"{sid}.wav"
            wav_path = audio_dir / f"{sid}.wav"
            if ov.exists():
                secs = tts.convert_override(ov, wav_path)
                dur[sid] = {"seconds": secs, "source": "override", "text": text}
                continue
            n = norm.normalize(text)
            if a.engine == "voicevox":
                w, kana = vv.synthesize(n, a.speed, 0.0, 1.0, 1.0)
            else:
                w, _ = pyopenjtalk.tts(n, speed=a.speed)
                w, kana = tts.to_float(w), ""
            w = tts.loudness_match(tts.trim(w))
            tts.write_wav(wav_path, w)
            dur[sid] = {"seconds": round(len(w) / SR, 3), "source": a.engine, "text": text, "chars": len(text), "kana": kana}
            print(f"[tts] {sid}: {len(w)/SR:.2f}s  {n}", flush=True)
        dpath.write_text(json.dumps(dur, ensure_ascii=False, indent=1), encoding="utf-8")
    dur = json.loads(dpath.read_text(encoding="utf-8"))
    if a.no_ffmpeg:
        print("[make_short] 音声合成まで完了(--no-ffmpeg)")
        return

    # ---- タイムライン(場面の長さは 1/fps 秒の整数倍にそろえ、音声は無音で同じ長さに埋める)
    fps = 30 if a.anim else FPS
    t = 0.0
    nfs = []
    parts, concat, srt, timeline = [], [], [], []
    for i, sc in enumerate(meta["scenes"], 1):
        sid = sc["id"]
        sr_, w = wavfile.read(str(audio_dir / f"{sid}.wav"))
        w = w.astype(np.float64) / 32768.0
        assert sr_ == SR, sr_
        need = pre + len(w) / SR + post
        nframes = math.ceil(need * fps)
        dur_s = nframes / fps
        nfs.append(nframes)
        pad_tail = int(round(dur_s * SR)) - int(round(pre * SR)) - len(w)
        parts += [np.zeros(int(round(pre * SR))), w, np.zeros(max(pad_tail, 0))]
        concat.append(f"file '{(frames / (sid + '.png')).resolve()}'\nduration {dur_s:.6f}")
        srt.append(f"{i}\n{srt_time(t + pre)} --> {srt_time(t + pre + len(w) / SR)}\n{sc['narration']}\n")
        timeline.append({"id": sid, "start": round(t, 3), "end": round(t + dur_s, 3)})
        t += dur_s
    concat.append(f"file '{(frames / (meta['scenes'][-1]['id'] + '.png')).resolve()}'")  # concat の最終行の仕様
    full = np.concatenate(parts)
    tts.write_wav(out / "narration_full.wav", full)
    (out / "frames_concat.txt").write_text("\n".join(concat) + "\n", encoding="utf-8")
    (out / f"{meta['slug']}.srt").write_text("\n".join(srt), encoding="utf-8")
    (out / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1), encoding="utf-8")

    mp4 = out / f"{meta['slug']}.mp4"
    if a.anim:
        tl = {"fps": fps, "scenes": [{"id": x["id"], "start": x["start"], "dur": round(x["end"] - x["start"], 6), "frames": nfs[j]}
                                      for j, x in enumerate(timeline)]}
        (out / "timeline_anim.json").write_text(json.dumps(tl, ensure_ascii=False), encoding="utf-8")
        silent, fxp = out / "silent.mp4", out / "fx.json"
        run(["node", HERE / "render_short_anim.js", a.scenes, out / "timeline_anim.json", silent, fxp])
        mix = full.copy()
        if not a.no_sfx:
            for e in json.loads(fxp.read_text(encoding="utf-8"))["events"]:
                s_ = make_sfx(e["type"])
                i0 = int(round(e["t"] * SR))
                seg = mix[i0:i0 + len(s_)]
                mix[i0:i0 + len(seg)] = seg + s_[:len(seg)]
        tts.write_wav(out / "narration_mix.wav", mix)
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "warning", "-i", silent, "-i", out / "narration_mix.wav",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "1", "-shortest", "-movflags", "+faststart", mp4])
        total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                                     capture_output=True, text=True, check=True).stdout.strip())
        print(f"[make_short] {mp4}  {total:.2f}s  ({mp4.stat().st_size/1e6:.1f}MB)  fps={fps} 字幕なし・効果音{'なし' if a.no_sfx else 'あり'}")
        return
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "warning", "-f", "concat", "-safe", "0",
         "-i", out / "frames_concat.txt", "-i", out / "narration_full.wav",
         "-vf", f"fps={fps},scale=1080:1920:flags=lanczos,format=yuv420p",
         "-c:v", "libx264", "-preset", "medium", "-tune", "stillimage", "-crf", str(a.crf), "-g", "240", "-r", str(fps),
         "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "1", "-movflags", "+faststart",
         "-frames:v", str(int(round(t * fps))), mp4])
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                                 capture_output=True, text=True, check=True).stdout.strip())
    print(f"[make_short] {mp4}  {total:.2f}s  ({mp4.stat().st_size/1e6:.1f}MB)  計算上の長さ {t:.2f}s")
    if total > 60:
        print("[make_short] 注意: 60秒を超えています。ショートの上限(60秒。最大3分に拡大との報道があるが公式の原文は未確認)を確認するか、--speed を上げてください")


if __name__ == "__main__":
    main()
