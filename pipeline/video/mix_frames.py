#!/usr/bin/env python3
"""mix_frames.py — render_motion.js の撮影フレームをつなぎ、スライドの境目をクロスフェード(αブレンド)して通し番号の連番にする。
使い方: python mix_frames.py --timeline timeline.json --cap <render_motion の出力> --out <連番ディレクトリ> [--fps 24] [--fade 8]
境目の前後 fade/2 フレームずつ(既定 8枚 = 0.33秒)で、前のスライドから次のスライドへ滑らかに(smoothstep)切り替える。
フェードの外のフレームはハードリンク(コピーしない)。音声の長さは変わらないので、音とのずれは出ない。"""
import argparse, json, os
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--timeline", required=True); ap.add_argument("--cap", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--fps", type=int, default=24); ap.add_argument("--fade", type=int, default=8)
a = ap.parse_args()
tl = json.load(open(a.timeline))["slides"]
os.makedirs(a.out, exist_ok=True)
for f in os.listdir(a.out):
    os.remove(os.path.join(a.out, f))
half = a.fade // 2
bounds = [round(s["start"] * a.fps) for s in tl[1:]]  # 境目のフレーム番号
total = round(tl[-1]["end"] * a.fps)
fp = lambda i, k: os.path.join(a.cap, tl[i]["id"], f"{k:06d}.png")
n_blend = 0
for i, s in enumerate(tl):
    k0, k1 = round(s["start"] * a.fps), round(s["end"] * a.fps)
    lo = k0 + (half if i > 0 else 0)
    hi = k1 - (half if i < len(tl) - 1 else 0)
    for k in range(lo, hi):
        os.link(fp(i, k), os.path.join(a.out, f"{k:06d}.png"))
    if i < len(tl) - 1:
        b = k1
        for j, k in enumerate(range(b - half, b + half)):
            x = (j + 0.5) / a.fade
            w = x * x * (3 - 2 * x)  # smoothstep
            A = np.asarray(Image.open(fp(i, k)).convert("RGB"), dtype=np.float32)
            B = np.asarray(Image.open(fp(i + 1, k)).convert("RGB"), dtype=np.float32)
            Image.fromarray(np.rint(A * (1 - w) + B * w).astype(np.uint8)).save(os.path.join(a.out, f"{k:06d}.png"), compress_level=1)
            n_blend += 1
n = len(os.listdir(a.out))
print(f"[mix] frames={n} (expected {total}) blended={n_blend}")
assert n == total
