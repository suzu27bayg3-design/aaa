"""ふしぎな科学 いちばん高い山は、エベレスト？（高さのものさし）

事実の根拠:
- エベレスト：海抜 約8,849m（2020年の中国・ネパールの共同発表 8,848.86m。USGSは8,848m）
- マウナケア：海抜 約4,205〜4,207m。海底から山頂までは 約10,200m（USGSは約10,211m、NOAA・ギネスは約10,205〜10,210m）。約6,000mが海面の下
- マウナケアは、海底から溶岩が積み重なってできた火山（USGS）
計算（説明欄にも書く）:
- 10,200 − 8,849 ＝ 約1,350m（10,205〜10,211mなら約1,356〜1,362m）
- 10,200 ÷ 634m（東京スカイツリー）＝ 約16本
- 海面の下 約6,000m ÷ 全体 約10,200m ＝ 約59％（約6割）
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import explain_draw as D  # noqa: E402
import explain_real as R  # noqa: E402

SW, SH = 1080, 1920
SPEAKER = "M"
_H = os.path.dirname(os.path.abspath(__file__))
_P = lambda n: Image.open(os.path.join(_H, "photos", n)).convert("RGB")  # noqa: E731
EVEREST, MK, WORLD = _P("everest.jpg"), _P("maunakea.jpg"), _P("world.jpg")
YEL = (255, 214, 60)
CRED = ["写真: haithanh / CC BY 2.0　Richard Wainscoat・NSF NOIRLab / CC BY 4.0", "Wikimedia Commons"]


def BG():
    return D.sky_bg((24, 40, 70), (8, 12, 26))


def hook(t, lt, dur):
    lay = R.photo(EVEREST, lt, dur, cy=1310, h_max=800, focus=0.3)
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 800), f"約{int(8849 * k):,}m", 200, "海面からの高さ", 160)
    R.credit(lay, "写真: haithanh / CC BY 2.0 / Wikimedia Commons")
    return lay


def mk(t, lt, dur):
    lay = R.photo(MK, lt, dur, cy=1250, h_max=860)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1730), "ハワイ島・マウナケア", 56, YEL)
    R.credit(lay, "写真: Richard Wainscoat・NSF NOIRLab / CC BY 4.0 / Wikimedia Commons")
    return lay


def _cover(im, w, h, fx=0.5, fy=0.5):
    """写真を w×h にぴったり切り出す（比率を保つ）"""
    s = max(w / im.width, h / im.height)
    b = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x, y = int((b.width - w) * fx), int((b.height - h) * fy)
    return b.crop((x, y, x + w, y + h)).convert("RGBA")


def _rock(w, h):
    arr = np.zeros((h, w, 4), np.uint8)
    f = np.linspace(0, 1, h)[:, None]
    n = np.random.default_rng(3).normal(0, 7, (h, w))
    arr[..., 0] = np.clip(78 - 44 * f + n, 0, 255)
    arr[..., 1] = np.clip(68 - 38 * f + n, 0, 255)
    arr[..., 2] = np.clip(74 - 30 * f + n, 0, 255)
    arr[..., 3] = 255
    return Image.fromarray(arr, "RGBA")


def cols(t, lt, dur):
    """数字の場面：マウナケアは海面から4,207m、海底から約10,200m。エベレスト8,849mと並べる"""
    lay = R._blur_bg(MK)
    k = D.ease(lt / 2.2)
    s, y0 = 0.058, 1440
    # 海（柱の後ろ）
    sea = np.zeros((SH - y0, SW, 4), np.uint8)
    f = np.linspace(0, 1, SH - y0)[:, None]
    sea[..., 0] = 40 - 30 * f
    sea[..., 1] = 120 - 85 * f
    sea[..., 2] = 185 - 100 * f
    sea[..., 3] = 215
    lay.alpha_composite(Image.fromarray(sea, "RGBA"), (0, y0))
    d = ImageDraw.Draw(lay)
    d.line((0, y0, SW, y0), fill=(230, 245, 255, 255), width=4)
    D.label(d, (16, y0 - 28), "海面0m", 34, (255, 255, 255), anchor="lm")
    # エベレスト
    eh = int(8849 * s * k)
    ex0, ex1 = 200, 440
    if eh > 4:
        lay.alpha_composite(_cover(EVEREST, ex1 - ex0, eh, 0.55, 0.15), (ex0, y0 - eh))
    # マウナケア：海面より上
    mx0, mx1 = 520, 760
    ah = int(4207 * s * k)
    bh = int(6003 * s * k)
    if bh > 4:
        lay.alpha_composite(_rock(mx1 - mx0, bh), (mx0, y0))
    if ah > 4:
        lay.alpha_composite(_cover(MK, mx1 - mx0, ah, 0.7, 0.5), (mx0, y0 - ah))
    d = ImageDraw.Draw(lay)
    for x0, x1, top, bot in ((ex0, ex1, y0 - eh, y0), (mx0, mx1, y0 - ah, y0 + bh)):
        d.rectangle((x0, top, x1, bot), outline=(255, 255, 255, 220), width=3)
    D.label(d, ((ex0 + ex1) // 2, y0 - eh - 100), "エベレスト", 44, (255, 255, 255))
    D.label(d, ((ex0 + ex1) // 2, y0 - eh - 45), f"{int(8849 * k):,}m", 56, YEL)
    D.label(d, ((mx0 + mx1) // 2, y0 - ah - 100), "マウナケア", 44, (255, 255, 255))
    D.label(d, ((mx0 + mx1) // 2, y0 - ah - 45), f"海面から {int(4207 * k):,}m", 44, YEL)
    # 海底からの高さ（右の目盛り）
    bx = 800
    top, bot = y0 - ah, y0 + bh
    d.line((bx, top, bx, bot), fill=YEL + (255,), width=6)
    d.line((bx - 18, top, bx + 18, top), fill=YEL + (255,), width=6)
    d.line((bx - 18, bot, bx + 18, bot), fill=YEL + (255,), width=6)
    D.label(d, (bx + 30, (top + bot) // 2 - 36), "海底から", 40, (255, 255, 255), anchor="lm")
    D.label(d, (bx + 36, (top + bot) // 2 + 20), f"約{int(10200 * k // 10 * 10):,}m", 46, YEL, anchor="lm")
    R.credit(lay, CRED)
    return lay


def diff(t, lt, dur):
    lay = R.photo(MK, lt, dur, cy=1330, h_max=700, z0=1.1, z1=1.0)
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 790), f"約{int(1350 * k):,}m", 210, "マウナケアのほうが高い", 165)
    d = ImageDraw.Draw(lay)
    R.credit(lay, "写真: Richard Wainscoat・NSF NOIRLab / CC BY 4.0 / Wikimedia Commons")
    return lay


def sky(t, lt, dur):
    """数字の場面：山全体の高さは東京スカイツリー（634m）約16本分"""
    lay = R.photo(MK, lt, dur, cy=1330, h_max=700, z0=1.0, z1=1.1)
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 790), f"約{int(16 * k)}本分", 220, "東京スカイツリー（634m）", 170)
    R.credit(lay, "写真: Richard Wainscoat・NSF NOIRLab / CC BY 4.0 / Wikimedia Commons")
    return lay


# ハワイ島（西経155.5度・北緯19.6度）の、NASA衛星画像上の位置
def _wpx(lat, lon):
    return (lon + 180) / 360 * WORLD.width, (90 - lat) / 180 * WORLD.height


def why(t, lt, dur):
    lay, tr = R.map_view(WORLD, _wpx(24, -148), 2.2, cy=1230, h=1000, lt=lt, dur=dur, zoom_to=3.2)
    d = ImageDraw.Draw(lay)
    x, y = tr(*_wpx(19.8, -155.5))
    ph = (t * 0.9) % 1
    rr = 22 + 50 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 90, 60, int(230 * (1 - ph))), width=6)
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (x + 30, y - 60), "ハワイ島", 52, (255, 255, 255), anchor="lm")
    D.label(d, (540, 1770), "海底から溶岩が積み重なってできた火山", 44, YEL)
    R.credit(lay, "地図: NASA Visible Earth / パブリックドメイン / Wikimedia Commons")
    return lay


def fin(t, lt, dur):
    lay = R.photo(EVEREST, lt, dur, cy=1000, h_max=620, z0=1.0, z1=1.08, focus=0.3)
    lay.alpha_composite(R.photo(MK, lt, dur, cy=1660, h_max=620, z0=1.0, z1=1.08), (0, 0)) if False else None
    d = ImageDraw.Draw(lay)
    lay2 = R.photo(MK, lt, dur, cy=1590, h_max=620)
    # 下半分にマウナケア
    lay.alpha_composite(lay2.crop((0, 1280, SW, 1900)), (0, 1280))
    D.label(d, (540, 1330), "基準が「海面」なら　エベレスト", 50, YEL)
    D.label(d, (540, 1740), "基準が「海底」なら　マウナケア", 50, YEL)
    R.credit(lay, CRED)
    return lay


DRAW = {"hook": hook, "mk": mk, "cols": cols, "diff": diff, "sky": sky, "why": why, "fin": fin}

SCENES = [
    dict(chunks=["世界一高い山は", "エベレスト。", "本当に？"], read="せかいいち、たかい、やまは、エベレスト。ほんとうに。", draw="hook", sfx=[(1, "ding")]),
    dict(chunks=["ふもとから測ると", "勝つのは、ハワイの", "マウナケア。"], read="ふもとから、はかると、かつのは、ハワイの、マウナケア。", draw="mk"),
    dict(chunks=["マウナケアは、", "海面から約4,200m。", "海の底からは", "約1万メートル。"], read="マウナケアは、かいめんから、やく、よんせんにひゃくメートル。うみの、そこからは、やく、いちまんメートル。", draw="cols", sfx=[(3, "ding")]),
    dict(chunks=["エベレストは", "約8,849メートル。", "差は約1,350m。"], read="エベレストは、やく、はっせんはっぴゃくよんじゅうきゅうメートル。さは、やく、せんさんびゃくごじゅうメートル。", draw="diff", sfx=[(2, "ding")]),
    dict(chunks=["山全体の高さは、", "スカイツリー", "約16本分。"], read="やまぜんたいの、たかさは、スカイツリー、やく、じゅうろっぽんぶん。", draw="sky", sfx=[(2, "ding")]),
    dict(chunks=["海の底から溶岩が", "積み重なってできた", "火山だから。"], read="うみの、そこから、ようがんが、つみかさなって、できた、かざんだから。", draw="why"),
    dict(chunks=["高さは、", "基準しだい。", "約6割は海の中。"], read="たかさは、きじゅんしだい。やく、ろくわりは、うみの、なか。", draw="fin"),
]

THUMB = dict(photo="photos/maunakea.jpg", focus=0.5, dark=0.3, top=["世界一高い山は"], big=["エベレスト？", "それとも"],
             bottom=["海の底から測ると…"], credit="写真: Richard Wainscoat・NSF NOIRLab / CC BY 4.0 / Wikimedia Commons")

PHOTOS = [dict(artist="haithanh", license="CC BY 2.0", page="https://commons.wikimedia.org/wiki/File:Everest_mountain.jpg"),
          dict(artist="Richard Wainscoat / International Gemini Observatory / AURA / NSF", license="CC BY 4.0",
               page="https://commons.wikimedia.org/wiki/File:Aerial_view_of_Mauna_Kea_(noao-02837).jpg"),
          dict(artist="NASA Earth Observatory（Visible Earth）", license="Public domain",
               page="https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg")]

META = dict(
    title="いちばん高い山は？海の底から測ると、エベレストよりマウナケアが高い #shorts #科学 #地学",
    alt_titles=["山の高さは何を基準にするかで変わる｜エベレストとマウナケア #shorts #科学", "マウナケアは海の底から約1万メートル #shorts #地学"],
    lead="山の高さは、どこを基準にするかで決まります。海面からならエベレスト、ふもと（海底）からならハワイのマウナケアです。",
    points=["エベレストは海抜約8,849m（2020年の中国・ネパールの共同測定で8,848.86m）",
            "マウナケアは海抜約4,205〜4,207m。海底からだと約10,200m（USGSは約10,211m）で、約6,000mが海面の下",
            "差は約1,350m（10,200−8,849）。マウナケア全体は東京スカイツリー（634m）の約16本分",
            "マウナケアは、海底から溶岩が積み重なってできた火山（USGS）",
            "山の約6割（約6,000m÷約10,200m）は海の中"],
    principle=("「山の高さ」には決まった定義が1つあるわけではなく、基準で変わります。ふつうの標高は海面（平均海面）からの高さです。"
               "ハワイ島のマウナケアは、海底から溶岩が何度も流れ出て積み重なってできた火山で、山の下の部分が海の中にあります。"
               "海面から測ると約4,200mですが、ふもとの海底から測ると約1万メートルあり、エベレストより約1,350m高くなります。"),
    sources=[("USGS「How big are Hawaiian volcanoes?」", "https://www.usgs.gov/faqs/how-big-are-hawaiian-volcanoes"),
             ("Guinness World Records「Tallest mountain」", "https://www.guinnessworldrecords.com/world-records/tallest-mountain.html"),
             ("Mauna Kea（Wikipedia）", "https://en.wikipedia.org/wiki/Mauna_Kea"),
             ("写真: Everest mountain.jpg / haithanh / CC BY 2.0", "https://commons.wikimedia.org/wiki/File:Everest_mountain.jpg"),
             ("写真: Aerial view of Mauna Kea (noao-02837).jpg / Richard Wainscoat・NSF NOIRLab / CC BY 4.0", "https://commons.wikimedia.org/wiki/File:Aerial_view_of_Mauna_Kea_(noao-02837).jpg"),
             ("地図: Whole world - land and oceans.jpg / NASA Visible Earth / パブリックドメイン", "https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg")],
    tags=["マウナケア", "エベレスト", "世界一高い山", "海底から", "ハワイ", "火山", "標高", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#マウナケア", "#shorts"],
    pinned="富士山（3,776m）は、海面から何メートルの山でしょう？基準を変えて考えてみてください。",
    notes=["高さは資料により少しずつ異なる（マウナケアの海底からの高さ：USGS約10,211m、Guinness約10,205m、NOAA約10,210m。海抜：USGS約4,205m、Wikipedia約4,207m）。動画では約4,200m・約1万メートル・差は約1,350mと丸めた。",
           "エベレストは2020年の中国・ネパールの共同発表（8,848.86m）。USGSは8,848m。動画は約8,849mと表示。",
           "「約6割が海の中」は 約6,000m÷約10,200m＝約59% の計算。",
           "東京スカイツリー634mとの比較（約16本分）は自分の計算。634mは公式の高さだが、公式ページ本体はこの環境では確認していない。",
           "エベレストの写真は北側（チベット側）から撮影された1枚。マウナケアの写真は山頂部の空撮で、山全体（海底から）の写真ではない。",
           "海底から測る「山の高さ」には公式な順位表はない。動画では「基準しだい」と言っている。"],
)
