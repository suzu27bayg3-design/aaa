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


# ---------- 質を上げるための部品（なめらかな線・立体感・奥行きのある背景） ----------

SS = 2  # なめらかに描くため、2倍の大きさで描いて縮める


def hires():
    """2倍の大きさのキャンバス。描いたあと down() で縮めると、ふちがなめらかになる"""
    lay = Image.new("RGBA", (SW * SS, SH * SS))
    return lay, ImageDraw.Draw(lay)


def down(lay):
    return lay.resize((SW, SH), Image.LANCZOS)


def radial(size, inner, outer, power=1.0):
    """丸いグラデーション（中心 inner → ふち outer）。RGBA"""
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.clip(np.hypot(xx - w / 2, yy - h / 2) / (min(w, h) / 2), 0, 1) ** power
    a = np.array(inner, float)
    b = np.array(outer, float)
    if len(a) == 3:
        a = np.append(a, 255)
    if len(b) == 3:
        b = np.append(b, 255)
    arr = a * (1 - r[..., None]) + b * r[..., None]
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def noise_tex(size, base, amp=18, scale=6, seed=0):
    """ざらっとした質感（岩・溶岩など）"""
    w, h = size
    rng = np.random.default_rng(seed)
    n = rng.standard_normal((h // scale + 2, w // scale + 2))
    n = np.array(Image.fromarray(((n + 3) / 6 * 255).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(float) / 255 - 0.5
    arr = np.clip(np.array(base, float)[None, None, :3] + n[..., None] * amp * 2, 0, 255)
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


def glow(lay, blur=30, strength=1.0):
    """光っているように見せる（ぼかしを足し合わせる）"""
    g = lay.filter(ImageFilter.GaussianBlur(blur))
    if strength != 1.0:
        a = np.array(g).astype(float)
        a[..., 3] = np.clip(a[..., 3] * strength, 0, 255)
        g = Image.fromarray(a.astype(np.uint8), "RGBA")
    out = Image.new("RGBA", lay.size)
    out.alpha_composite(g)
    out.alpha_composite(lay)
    return out


def shadow(lay, dx=12, dy=18, blur=18, alpha=140):
    """下に落ちる影"""
    a = np.array(lay)[..., 3]
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    sh.putalpha(Image.fromarray((a.astype(float) * alpha / 255).astype(np.uint8)))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", lay.size)
    out.alpha_composite(sh, (dx, dy))
    out.alpha_composite(lay)
    return out


def space_bg(seed=4):
    """宇宙の背景：深い青紫のグラデーション＋星雲のもや＋星（大小・明るさちがい）"""
    a = np.linspace(0, 1, SH)[:, None, None]
    top, bot = np.array([10, 14, 40.]), np.array([4, 4, 14.])
    img = Image.fromarray((top * (1 - a) + bot * a).repeat(SW, 1).astype(np.uint8)).convert("RGBA")
    neb = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(neb)
    r = random.Random(seed)
    for c in ((90, 60, 160, 50), (40, 90, 170, 45), (150, 60, 120, 30)):
        for _ in range(3):
            x, y, w = r.uniform(0, SW), r.uniform(200, SH - 300), r.uniform(250, 520)
            d.ellipse((x - w, y - w * 0.6, x + w, y + w * 0.6), fill=c)
    img.alpha_composite(neb.filter(ImageFilter.GaussianBlur(90)))
    st = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(st)
    for _ in range(420):
        x, y = r.uniform(0, SW), r.uniform(0, SH)
        s = r.choice((1, 1, 1, 1.5, 2, 3))
        v = r.randint(120, 255)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(v, v, min(255, v + 20), 255))
    img.alpha_composite(glow(st, 3))
    vig = radial((SW, SH), (0, 0, 0, 0), (0, 0, 0, 150), 2.2)
    img.alpha_composite(vig)
    return img


def sea_bg(seed=5):
    """海の中の背景：上から光がさしこむ青のグラデーション＋光の筋＋手前の海底のシルエット"""
    a = np.linspace(0, 1, SH)[:, None, None]
    top, bot = np.array([30, 110, 170.]), np.array([4, 20, 48.])
    img = Image.fromarray((top * (1 - a) ** 1.3 + bot * (1 - (1 - a) ** 1.3)).repeat(SW, 1).astype(np.uint8)).convert("RGBA")
    rays = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(rays)
    r = random.Random(seed)
    for _ in range(9):
        x = r.uniform(-200, SW + 200)
        w = r.uniform(40, 140)
        d.polygon([(x, -10), (x + w, -10), (x + w * 3 + 300, SH), (x + 300, SH)], fill=(200, 240, 255, r.randint(14, 30)))
    img.alpha_composite(rays.filter(ImageFilter.GaussianBlur(20)))
    for layer, (col, base, amp) in enumerate((((12, 40, 70, 255), 1560, 90), ((6, 24, 44, 255), 1700, 70))):
        pts = [(0, SH)]
        for x in range(0, SW + 60, 60):
            pts.append((x, base - amp * (0.5 + 0.5 * math.sin(x / 140 + layer * 2 + r.random())) - r.uniform(0, 30)))
        pts.append((SW, SH))
        ImageDraw.Draw(img).polygon(pts, fill=col)
    img.alpha_composite(radial((SW, SH), (0, 0, 0, 0), (0, 0, 0, 120), 2.2))
    return img


def meter(lay, c, r, k, value_text, unit, color=(255, 120, 60)):
    """メーター：k（0→1）で針が回り、真ん中に大きな数字。数字の場面で使う"""
    d = ImageDraw.Draw(lay)
    x, y = c
    d.arc((x - r, y - r, x + r, y + r), 150, 390, fill=(255, 255, 255, 80), width=int(r * 0.14))
    d.arc((x - r, y - r, x + r, y + r), 150, 150 + 240 * k, fill=color, width=int(r * 0.14))
    for i in range(9):
        a = math.radians(150 + 30 * i)
        d.line((x + r * 0.78 * math.cos(a), y + r * 0.78 * math.sin(a), x + r * 0.9 * math.cos(a), y + r * 0.9 * math.sin(a)),
               fill=(255, 255, 255, 160), width=5)
    a = math.radians(150 + 240 * k)
    d.line((x, y, x + r * 0.72 * math.cos(a), y + r * 0.72 * math.sin(a)), fill=(255, 255, 255), width=10)
    d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(255, 255, 255))
    num = Image.new("RGBA", lay.size)
    label(ImageDraw.Draw(num), (x, y + r * 0.62), value_text, int(r * 0.42), (255, 240, 200), stroke=10, edge=(150, 60, 10))
    label(ImageDraw.Draw(num), (x, y + r * 0.95), unit, int(r * 0.2), (230, 235, 255), stroke=6)
    lay.alpha_composite(glow(num, 10))


def car(d, x, y, w, color=(230, 80, 70)):
    """横向きの車（長さ w）"""
    h = w * 0.32
    d.rounded_rectangle((x, y - h * 0.55, x + w, y), int(h * 0.2), fill=color)
    d.polygon([(x + w * 0.2, y - h * 0.55), (x + w * 0.33, y - h), (x + w * 0.68, y - h), (x + w * 0.82, y - h * 0.55)], fill=color)
    d.polygon([(x + w * 0.27, y - h * 0.58), (x + w * 0.36, y - h * 0.92), (x + w * 0.49, y - h * 0.92), (x + w * 0.49, y - h * 0.58)], fill=(170, 210, 240))
    d.polygon([(x + w * 0.53, y - h * 0.58), (x + w * 0.53, y - h * 0.92), (x + w * 0.65, y - h * 0.92), (x + w * 0.75, y - h * 0.58)], fill=(170, 210, 240))
    for wx in (0.22, 0.78):
        d.ellipse((x + w * wx - h * 0.25, y - h * 0.25, x + w * wx + h * 0.25, y + h * 0.25), fill=(30, 30, 36))
        d.ellipse((x + w * wx - h * 0.11, y - h * 0.11, x + w * wx + h * 0.11, y + h * 0.11), fill=(180, 180, 190))
