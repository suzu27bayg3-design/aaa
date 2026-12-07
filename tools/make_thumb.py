"""解説ショート用のサムネ（1080x1920）。写真＋大きな字。
explain_short.py が書き出しのたびに自動で呼ぶ（台本に THUMB があるとき）。
THUMB = dict(photo="photos/xxx.jpg", focus=0.5, dark=0.3,
             top=["上の小さい字"], big=["黄色の大きな字", "2行目"], bottom=["下の字"], credit="写真: ○○ / ライセンス / Wikimedia Commons")
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import explain_draw as D  # noqa: E402

W, H = 1080, 1920
Y, WH = (255, 214, 60), (255, 255, 255)


def _base(photo, focus=0.5, dark=0.0):
    im = Image.open(photo).convert("RGB")
    s = H / im.height
    im = im.resize((int(im.width * s), H), Image.LANCZOS)
    x = int((im.width - W) * focus)
    im = im.crop((x, 0, x + W, H)).convert("RGBA")
    g = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(g)
    for y in range(H):  # 上下を暗くして字を読みやすく
        a = int(200 * max(0, 1 - y / 750) ** 1.2 + 190 * max(0, (y - 1250) / 670) ** 1.2 + 255 * dark)
        gd.line((0, y, W, y), fill=(8, 12, 24, min(a, 235)))
    im.alpha_composite(g)
    return im


def _fit(lines, size, maxw=960):
    """いちばん長い行が maxw に収まるよう、字の大きさを下げる"""
    longest = max(len(t) for t in lines)
    return min(size, int(maxw / max(1, longest) * 1.0))


def make(cfg, here, out=None):
    im = _base(os.path.join(here, cfg["photo"]), cfg.get("focus", 0.5), cfg.get("dark", 0.0))
    d = ImageDraw.Draw(im)
    top, big, bottom = cfg.get("top", []), cfg["big"], cfg.get("bottom", [])
    ts = _fit(top, 90) if top else 0
    for i, t in enumerate(top):
        D.label(d, (W // 2, 330 + i * 110), t, ts, WH, stroke=14, edge=(70, 20, 10))
    bs = _fit(big, 190)
    y0 = 540 + (len(top) > 0) * 40
    for i, t in enumerate(big):
        D.label(d, (W // 2, y0 + i * int(bs * 1.18)), t, bs, Y, stroke=16, edge=(70, 20, 10))
    bt = _fit(bottom, 84) if bottom else 0
    for i, t in enumerate(bottom):
        D.label(d, (W // 2, 1560 + i * 120), t, bt, WH, stroke=14, edge=(70, 20, 10))
    if cfg.get("credit"):
        D.label(d, (W // 2, H - 50), cfg["credit"], 26, (230, 230, 230), stroke=3)
    path = out or os.path.join(here, "thumb.png")
    im.convert("RGB").save(path)
    return path
