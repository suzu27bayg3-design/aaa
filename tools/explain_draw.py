"""解説ショート用の、平らなイラストの部品（PIL で描く）。どの関数も 1080x1920 の RGBA レイヤーに描き足す。

  ease(x)                         0→1 のなめらかな変化
  label(d, xy, text, size, color) ふちどり文字
  arrow(d, p0, p1, color, w)      矢印
  xmark(d, c, r, k)               ×印（k=0→1 で描かれていく）
  ruler(d, x, y0, y1, text)       高さの目盛り線
  window(lay, im, c, r, k)        写真や絵を丸窓でのぞく（k で開く）
  sky_bg(top, bot)                背景（グラデーション＋遠くの雲のシルエット）
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import longform as L

SW, SH = 1080, 1920
WHITE = (255, 255, 255)


def ease(x):
    x = min(1.0, max(0.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def pop(x):
    """少し行きすぎてもどる（出てくるときの弾み）"""
    x = min(1.0, max(0.0, x))
    return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2


def label(d, xy, text, size=60, color=WHITE, anchor="mm", stroke=8, edge=(10, 20, 30)):
    d.text(xy, text, font=L.jp(size), fill=color, anchor=anchor, stroke_width=stroke, stroke_fill=edge)


def arrow(d, p0, p1, color=(90, 170, 255), w=26):
    x0, y0 = p0
    x1, y1 = p1
    L_ = math.hypot(x1 - x0, y1 - y0)
    if L_ < 2:
        return
    ux, uy = (x1 - x0) / L_, (y1 - y0) / L_
    head = min(w * 2.2, L_ * 0.6)
    bx, by = x1 - ux * head, y1 - uy * head
    d.line((x0, y0, bx, by), fill=color, width=w)
    nx, ny = -uy, ux
    d.polygon([(x1, y1), (bx + nx * w * 1.3, by + ny * w * 1.3), (bx - nx * w * 1.3, by - ny * w * 1.3)], fill=color)


def xmark(d, c, r=90, k=1.0, color=(235, 60, 50), w=26):
    x, y = c
    k1, k2 = min(1, k * 2), max(0, k * 2 - 1)
    if k1 > 0:
        d.line((x - r, y - r, x - r + 2 * r * k1, y - r + 2 * r * k1), fill=color, width=w)
    if k2 > 0:
        d.line((x + r, y - r, x + r - 2 * r * k2, y - r + 2 * r * k2), fill=color, width=w)


def ruler(d, x, y0, y1, text, color=(255, 214, 60), size=64, side="left"):
    d.line((x, y0, x, y1), fill=color, width=6)
    for y in (y0, y1):
        d.line((x - 22, y, x + 22, y), fill=color, width=6)
    tx = x - 30 if side == "left" else x + 30
    label(d, (tx, (y0 + y1) / 2), text, size, color, anchor="rm" if side == "left" else "lm")


def window(lay, im, c, r, k=1.0, ring=(255, 255, 255)):
    """丸窓：im（PIL画像）を丸く切り抜いて c に置く。k=0→1 で広がる"""
    rr = int(r * pop(k))
    if rr < 4:
        return
    src = im.convert("RGB")
    s = max(2 * rr / src.width, 2 * rr / src.height)
    src = src.resize((int(src.width * s) + 1, int(src.height * s) + 1), Image.LANCZOS)
    x0, y0 = (src.width - 2 * rr) // 2, (src.height - 2 * rr) // 2
    src = src.crop((x0, y0, x0 + 2 * rr, y0 + 2 * rr))
    m = Image.new("L", (2 * rr, 2 * rr))
    ImageDraw.Draw(m).ellipse((0, 0, 2 * rr - 1, 2 * rr - 1), fill=255)
    lay.paste(src, (int(c[0] - rr), int(c[1] - rr)), m)
    ImageDraw.Draw(lay).ellipse((c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr), outline=ring, width=10)


def sky_bg(top=(22, 44, 66), bot=(10, 20, 32), seed=2):
    a = np.linspace(0, 1, SH)[:, None, None]
    img = Image.fromarray((np.array(top, float) * (1 - a) + np.array(bot, float) * a).repeat(SW, 1).astype(np.uint8)).convert("RGBA")
    lay = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(lay)
    r = random.Random(seed)
    for _ in range(14):  # 遠くの雲のシルエット
        x, y, w = r.uniform(-100, SW + 100), r.uniform(80, 700), r.uniform(220, 520)
        d.ellipse((x - w, y - w * 0.32, x + w, y + w * 0.32), fill=(255, 255, 255, 14))
    d.rectangle((0, SH - 260, SW, SH), fill=(6, 14, 22, 255))  # 地面
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(18)))
    return img
