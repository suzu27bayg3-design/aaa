"""実写写真・地図を主役にする場面の部品（explain_short の episode.py から使う）

  photo(im, lt, dur, cy, ...)   写真を横幅いっぱいに置き、後ろに同じ写真をぼかして暗くしたものを敷く。ゆっくりズーム
  map_view(im, center, zoom, cy, h, lt, dur)   地図画像の一部を、ゆっくりズームしながら切り出して置く
  credit(lay, text)             画面下の写真クレジット
  num(lay, xy, text, size, unit, uy)  大きな数字（光る）
"""
import math

from PIL import Image, ImageDraw, ImageFilter

import explain_draw as D

SW, SH = 1080, 1920
_bg_cache = {}


def _blur_bg(im):
    k = id(im)
    if k not in _bg_cache:
        s = max(SW / im.width, SH / im.height)
        b = im.convert("RGB").resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
        x, y = (b.width - SW) // 2, (b.height - SH) // 2
        b = b.crop((x, y, x + SW, y + SH)).filter(ImageFilter.GaussianBlur(28))
        _bg_cache[k] = Image.eval(b, lambda v: int(v * 0.35)).convert("RGBA")
    return _bg_cache[k].copy()


def photo(im, lt, dur, cy=1180, z0=1.0, z1=1.1, h_max=980, focus=0.5):
    lay = _blur_bg(im)
    h = min(int(SW * im.height / im.width), h_max)
    src = im
    if int(SW * im.height / im.width) > h_max:
        ch = int(im.width * h_max / SW)
        top = int((im.height - ch) * focus)
        src = im.crop((0, top, im.width, top + ch))
    z = z0 + (z1 - z0) * min(1, lt / max(dur, 0.1))
    zw, zh = int(SW * z), int(h * z)
    big = src.convert("RGB").resize((zw, zh), Image.LANCZOS)
    x0, y0 = (zw - SW) // 2, (zh - h) // 2
    lay.alpha_composite(big.crop((x0, y0, x0 + SW, y0 + h)).convert("RGBA"), (0, cy - h // 2))
    return lay


def map_view(im, center, zoom, cy=1180, h=980, lt=0, dur=1, zoom_to=None, panel=True):
    """地図 im の中心 center=(x,y)（元画像の画素）を、zoom 倍（画面の画素/元画素）で表示。zoom_to があれば、ゆっくりそこへ"""
    lay = Image.new("RGBA", (SW, SH))
    z = zoom if zoom_to is None else zoom + (zoom_to - zoom) * D.ease(min(1, lt / max(dur, 0.1)))
    cw, ch = SW / z, h / z
    cx, cyy = center
    cx = min(max(cx, cw / 2), im.width - cw / 2)
    cyy = min(max(cyy, ch / 2), im.height - ch / 2)
    box = (cx - cw / 2, cyy - ch / 2, cx + cw / 2, cyy + ch / 2)
    crop = im.convert("RGB").resize((SW, h), Image.BICUBIC, box=box)
    lay.alpha_composite(crop.convert("RGBA"), (0, cy - h // 2))
    return lay, (lambda px, py: ((px - box[0]) * z, (py - box[1]) * z + cy - h // 2))


def credit(lay, text):
    """text は文字列、または複数行のリスト（長いとき）"""
    d = ImageDraw.Draw(lay)
    lines = [text] if isinstance(text, str) else list(text)
    for i, tx in enumerate(lines):
        D.label(d, (540, SH - 60 - 34 * (len(lines) - 1 - i)), tx, 24, (230, 230, 230), stroke=3)


def num(lay, xy, text, size, unit=None, uy=0):
    n = Image.new("RGBA", (SW, SH))
    nd = ImageDraw.Draw(n)
    D.label(nd, xy, text, size, (255, 240, 200), stroke=14, edge=(150, 60, 10))
    if unit:
        D.label(nd, (xy[0], xy[1] + uy), unit, int(size * 0.32), (255, 240, 200), stroke=10, edge=(150, 60, 10))
    lay.alpha_composite(D.glow(n, 12))
