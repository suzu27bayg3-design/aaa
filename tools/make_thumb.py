"""解説ショート用のサムネ（1080x1920）。写真＋大きな字。使い方: python3 tools/make_thumb.py"""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import explain_draw as D

W, H = 1080, 1920
Y, WH = (255, 214, 60), (255, 255, 255)


def base(photo, focus=0.5, dark=0.0):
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


def text(im, lines, y0, step, size, col, edge=(70, 20, 10), stroke=16):
    d = ImageDraw.Draw(im)
    for i, t in enumerate(lines):
        D.label(d, (W // 2, y0 + i * step), t, size, col, stroke=stroke, edge=edge)


def credit(im, s):
    D.label(ImageDraw.Draw(im), (W // 2, H - 50), s, 26, (230, 230, 230), stroke=3)


def a():
    im = base("explain_shorts/eew_speed/photos/seis.jpg", 0.5, 0.35)
    text(im, ["地震のゆれは"], 330, 0, 96, WH)
    text(im, ["新幹線の", "約50倍！？"], 580, 200, 170, Y)
    text(im, ["緊急地震速報は", "なぜ先に届く？"], 1560, 120, 84, WH)
    credit(im, "写真: Alexdarek / CC BY-SA 4.0 / Wikimedia Commons")
    im.convert("RGB").save("explain_shorts/eew_speed/thumb.png")


def b():
    im = base("explain_shorts/fuji_ash/photos/Mount_Fuji_20120203_a.jpg", 0.42)
    text(im, ["富士山が噴火したら"], 300, 0, 84, WH)
    text(im, ["0.5ミリで", "電車が止まる！"], 560, 200, 140, Y)
    text(im, ["東京まで灰は来る？"], 1620, 0, 84, WH)
    credit(im, "写真: Batholith / パブリックドメイン / Wikimedia Commons")
    im.convert("RGB").save("explain_shorts/fuji_ash/thumb.png")


a(); b()
