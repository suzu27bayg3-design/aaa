"""ふしぎな科学 ハワイは日本に近づいている？（解説ショート・地質）

事実の根拠（USGS 米国地質調査所）:
- 太平洋プレートは今、北西へ年に約10cmの速さで動いている
- ハワイの島々は、動かない「ホットスポット」の上をプレートが動いていくことで、一列に並んでできた（ハワイ天皇海山列）。
  ハワイ島がいちばん新しく、北西へ行くほど古い
- 太平洋プレートは日本の東の海溝（千島海溝・日本海溝）で陸のプレートの下に沈み込んでいる … 気象庁・岩手大学
"""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import explain_draw as D  # noqa: E402

SW, SH = 1080, 1920
SPEAKER = "M"
_H = os.path.dirname(os.path.abspath(__file__))
LAVA = Image.open(os.path.join(_H, "photos", "pahoehoe.jpg")).convert("RGB")
OCEAN, OCEAN2, LAND, ISLE, RED, YEL, MAG = (30, 80, 140), (24, 60, 110), (120, 170, 90), (110, 150, 80), (240, 70, 60), (255, 214, 60), (255, 120, 40)
JP = (230, 820)   # 地図上の日本
HI = (880, 1450)  # 地図上のハワイ
TRENCH = [(330, 700), (360, 820), (380, 960), (370, 1060)]


def BG():
    return D.sea_bg()


def _layer():
    lay = Image.new("RGBA", (SW, SH))
    return lay, ImageDraw.Draw(lay)


import numpy as np  # noqa: E402
import longform as L  # noqa: E402

JPMAP = Image.open(os.path.join(L.ROOT, "assets", "maps", "japan.png")).convert("RGBA")
PANEL = (60, 600, 1020, 1640)  # 地図の枠
_BASE = None


def _base():
    """海底を上から見た地図：深さのグラデーション＋ざらっとした質感＋海溝の暗い帯＋日本（GSHHG の海岸線）"""
    global _BASE
    if _BASE is not None:
        return _BASE
    w, h = PANEL[2] - PANEL[0], PANEL[3] - PANEL[1]
    yy, xx = np.mgrid[0:h, 0:w]
    depth = 0.55 + 0.45 * (xx / w)  # 東ほど深い青
    col = np.array([20, 70, 130.]) * (1 - depth[..., None] * 0.4) + np.array([10, 30, 70.]) * depth[..., None] * 0.4
    tex = np.array(D.noise_tex((w, h), (0, 0, 0), amp=10, scale=8, seed=3))[..., 0].astype(float)
    col += (tex - tex.mean())[..., None] * 0.6
    # 海溝：日本の東の暗い帯（曲線からの距離で暗くする）
    tx = 300 + 40 * np.sin((yy / h) * 2.2)
    dist = np.abs(xx - tx)
    col *= (1 - 0.55 * np.exp(-(dist / 22) ** 2))[..., None]
    img = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).convert("RGBA")
    # 日本（地図画像から陸だけを取り出して左上へ）
    jp = JPMAP.copy()
    arr = np.array(jp).astype(int)
    land = (arr[..., 1] > arr[..., 2] + 20) & (arr[..., 3] > 0)
    a = np.zeros(arr.shape, np.uint8)
    a[land] = (110, 175, 90, 255)
    jl = Image.fromarray(a, "RGBA").crop((300, 0, 1400, 1300)).resize((380, 450), Image.LANCZOS)
    img.alpha_composite(D.shadow(jl, 6, 8, 8, 120), (-60, 0))
    m = Image.new("L", (w, h))
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 40, fill=255)
    img.putalpha(m)
    frame = Image.new("RGBA", (SW, SH))
    frame.alpha_composite(D.shadow(img, 0, 16, 24, 160), (PANEL[0], PANEL[1]))
    ImageDraw.Draw(frame).rounded_rectangle(PANEL, 40, outline=(180, 220, 255, 120), width=4)
    _BASE = frame
    return frame


def _isles(lay, shift=0.0, glow_k=0.0):
    """ハワイの島々（右下ほど新しく大きい）。立体感のある島と、北西へ続く海山"""
    isl = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(isl)
    for i in range(7):
        x = HI[0] - 75 * i - shift
        y = HI[1] - 60 * i - shift * 0.8
        r = 34 - i * 3.5
        if x < 330:
            continue
        if i < 4:
            g = D.radial((int(2 * r), int(1.4 * r)), (170, 210, 120), (70, 120, 60), 1.3)
            isl.alpha_composite(g, (int(x - r), int(y - 0.7 * r)))
            d.ellipse((x - r - 6, y - 0.7 * r - 6, x + r + 6, y + 0.7 * r + 6), outline=(200, 240, 230, 160), width=3)
        else:
            d.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), outline=(140, 190, 230, 200), width=4)
    lay.alpha_composite(D.shadow(isl, 4, 6, 6, 120))
    if glow_k:
        h = D.radial((260, 260), (255, 140, 60, int(160 * glow_k)), (255, 90, 30, 0), 1.0)
        lay.alpha_composite(h, (HI[0] - 130, HI[1] - 130))


def hook(t, lt, dur):
    lay, d = _layer()
    lay.alpha_composite(_base())
    _isles(lay, glow_k=0.6 + 0.4 * math.sin(t * 3))
    k = D.ease(lt / 1.5)
    arr = Image.new("RGBA", (SW, SH))
    D.arrow(ImageDraw.Draw(arr), (HI[0] - 70, HI[1] - 60), (HI[0] - 70 - 330 * k, HI[1] - 60 - 270 * k), RED, 26)
    lay.alpha_composite(D.glow(arr, 12))
    d = ImageDraw.Draw(lay)
    D.label(d, (HI[0], HI[1] + 110), "ハワイ", 60)
    D.label(d, (210, 1120), "日本", 56)
    return lay


def plate(t, lt, dur):
    lay, d = _layer()
    lay.alpha_composite(_base())
    fl = Image.new("RGBA", (SW, SH))
    f = ImageDraw.Draw(fl)
    for i in range(14):  # プレートの動き（光る粒が北西へ流れる）
        u = (t * 0.12 + i / 14) % 1
        x0, y0 = 1000 - 640 * u + 40 * math.sin(i), 1600 - 560 * u + 30 * math.cos(i * 2)
        f.line((x0, y0, x0 - 40, y0 - 34), fill=(170, 220, 255, int(220 * math.sin(math.pi * u))), width=6)
    lay.alpha_composite(D.glow(fl, 8))
    _isles(lay, shift=15 * math.sin(t))
    d = ImageDraw.Draw(lay)
    D.label(d, (720, 1290), "太平洋プレート", 52, (200, 230, 255))
    D.label(d, (330, 1180), f"年に約{min(10, int(10 * D.ease(lt / 1.5)) + 1)}cm", 110, YEL)
    return lay


def phone(t, lt, dur):
    lay, d = D.hires()
    k = D.pop(lt / 0.6)
    S = D.SS
    cx, cy, h, w = 540 * S, 1150 * S, 330 * k * S, 165 * S
    if h > 10:
        body = Image.new("RGBA", lay.size)
        b = ImageDraw.Draw(body)
        b.rounded_rectangle((cx - w, cy - h, cx + w, cy + h), 70, fill=(30, 36, 50), outline=(210, 220, 235), width=10)
        b.rounded_rectangle((cx - w + 22, cy - h + 70, cx + w - 22, cy + h - 70), 36, fill=(60, 120, 190))
        scr = D.radial((int(2 * w), int(2 * h)), (130, 200, 255), (40, 90, 160), 1.0)
        b.rounded_rectangle((cx - w + 22, cy - h + 70, cx + w - 22, cy + h - 70), 36, fill=None)
        body.alpha_composite(scr.resize((int(2 * w - 44), int(2 * h - 140))), (int(cx - w + 22), int(cy - h + 70)))
        lay.alpha_composite(D.shadow(body, 20, 30, 30, 160))
    lay = D.down(lay)
    d = ImageDraw.Draw(lay)
    y0 = 1150 + 330 * k
    y1 = y0 - 440 * D.ease((lt - 0.4) / 1.2)
    D.ruler(d, 300, y1, y0, "10cm")
    D.label(d, (540, 1610), "スマホ（約15cm）", 52, (220, 235, 255))
    return lay


_SEC = None


def field(t, lt, dur):
    """1000年で約100m＝サッカー場の長さくらい。年数のカウンターと、ピッチの上を島が進む"""
    lay, d = _layer()
    k = D.ease(lt / 2.0)
    fx0, fx1, fy0, fy1 = 90, 990, 1150, 1600
    pitch = Image.new("RGBA", (SW, SH))
    p = ImageDraw.Draw(pitch)
    for i in range(10):
        p.rectangle((fx0 + i * 90, fy0, fx0 + i * 90 + 90, fy1), fill=(60, 140, 70) if i % 2 else (70, 155, 80))
    p.rectangle((fx0, fy0, fx1, fy1), outline=(240, 250, 240), width=6)
    p.line((540, fy0, 540, fy1), fill=(240, 250, 240), width=5)
    p.ellipse((540 - 70, 1375 - 70, 540 + 70, 1375 + 70), outline=(240, 250, 240), width=5)
    lay.alpha_composite(D.shadow(pitch, 0, 16, 20, 150))
    d = ImageDraw.Draw(lay)
    ix = fx1 - (fx1 - fx0) * k
    g = D.radial((120, 84), (170, 210, 120), (70, 120, 60), 1.3)
    lay.alpha_composite(g, (int(ix - 60), 1375 - 42))
    D.label(d, (540, 1000), f"{int(1000 * k)}年で 約{int(100 * k)}m", 110, YEL)
    D.label(d, (540, 1700), "サッカー場の長さ（約105m）くらい", 56, (230, 235, 255))
    return lay


def _section():
    """断面の静止部分：海・プレート（岩の質感）・マントル（赤いグラデーション）"""
    global _SEC
    if _SEC is not None:
        return _SEC
    img = Image.new("RGBA", (SW, SH))
    sea = D.radial((SW * 2, 400), (40, 120, 190, 220), (20, 60, 120, 220), 1.0).crop((SW // 2, 200, SW // 2 + SW, 400))
    img.alpha_composite(sea, (0, 1000))
    plate = D.noise_tex((SW, 110), (90, 80, 70), amp=16, scale=6, seed=4)
    img.alpha_composite(plate, (0, 1200))
    a = np.linspace(0, 1, 420)[:, None, None]
    mant = (np.array([170, 70, 30.]) * (1 - a) + np.array([90, 25, 15.]) * a).repeat(SW, 1)
    tex = np.array(D.noise_tex((SW, 420), (0, 0, 0), amp=12, scale=10, seed=6))[..., :1].astype(float)
    mant = np.clip(mant + (tex - tex.mean()), 0, 255)
    img.alpha_composite(Image.fromarray(mant.astype(np.uint8)).convert("RGBA"), (0, 1310))
    _SEC = img
    return img


def hotspot(t, lt, dur):
    lay, d = _layer()
    lay.alpha_composite(_section())
    hx = 760
    plume = Image.new("RGBA", (SW, SH))
    p = ImageDraw.Draw(plume)
    for k2 in range(6):
        y = 1700 - k2 * 70 - (t * 60) % 70
        r = 70 - k2 * 6
        p.ellipse((hx - r, y - r, hx + r, y + r), fill=(255, 150, 50, 160))
    p.rectangle((hx - 18, 1300, hx + 18, 1700), fill=(255, 170, 70, 230))
    lay.alpha_composite(D.glow(plume, 26))
    shift = (lt / dur) * 300
    vol = Image.new("RGBA", (SW, SH))
    v = ImageDraw.Draw(vol)
    for i in range(5):
        x = hx - i * 170 - shift % 170
        hgt = max(30, 230 - i * 50)
        col = (110, 150, 80) if i < 3 else (80, 100, 90)
        v.polygon([(x - 110, 1200), (x - 20, 1200 - hgt), (x + 20, 1200 - hgt), (x + 110, 1200)], fill=col)
        v.polygon([(x - 20, 1200 - hgt), (x + 20, 1200 - hgt), (x + 110, 1200), (x + 40, 1200)], fill=tuple(int(c * 0.75) for c in col))
        if i == 0:
            v.ellipse((x - 18, 1200 - hgt - 10, x + 18, 1200 - hgt + 10), fill=(255, 140, 50))
    lay.alpha_composite(D.shadow(vol, 6, 8, 8, 110))
    arr = Image.new("RGBA", (SW, SH))
    D.arrow(ImageDraw.Draw(arr), (980, 1255), (640, 1255), (255, 255, 255), 16)
    lay.alpha_composite(D.glow(arr, 8))
    d = ImageDraw.Draw(lay)
    D.label(d, (hx, 1790), "ホットスポット（動かない）", 54, (255, 190, 110))
    D.label(d, (300, 1255), "プレート", 48, (240, 240, 240))
    return lay


def trench(t, lt, dur):
    lay, d = _layer()
    lay.alpha_composite(_base())
    k = D.ease(lt / dur)
    _isles(lay, shift=360 * k)
    d = ImageDraw.Draw(lay)
    D.label(d, (470, 1260), "海溝", 60, (200, 230, 255))
    arr = Image.new("RGBA", (SW, SH))
    D.arrow(ImageDraw.Draw(arr), (660, 1000), (420, 880), RED, 26)
    lay.alpha_composite(D.glow(arr, 12))
    D.label(d, (210, 1120), "日本", 56)
    return lay


def end(t, lt, dur):
    lay, d = _layer()
    D.window(lay, LAVA, (540, 1100), 380, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1580), "6000km ÷ 10cm/年 ＝ 約6000万年", 54, YEL)
    D.label(d, (540, SH - 60), "写真: USGS Hawaiian Volcano Observatory / Public domain / Wikimedia Commons", 22, (230, 230, 230), stroke=3)
    return lay


def _down(f, dy=230):
    """地図の場面は字幕と重ならないよう、絵全体を下へずらす"""
    def g(t, lt, dur):
        lay = f(t, lt, dur)
        out = Image.new("RGBA", (SW, SH))
        out.alpha_composite(lay.crop((0, 0, SW, SH - dy)), (0, dy))
        return out
    return g


hook, plate, trench = _down(hook), _down(plate, 270), _down(trench)

DRAW = {"field": field, "hook": hook, "plate": plate, "phone": phone, "hotspot": hotspot, "trench": trench, "end": end}

SCENES = [
    dict(chunks=["ハワイって", "じつは日本に", "近づいてるって", "知ってた？"], draw="hook", sfx=[(3, "pop")]),
    dict(chunks=["ハワイは", "太平洋プレートに", "のって、", "年に約10センチ", "北西へ動いている。"],
         read="ハワイは、たいへいようプレートに、のって、ねんに、やく、じゅっセンチ、ほくせいへ、うごいている。",
         draw="plate", sfx=[(3, "ding")]),
    dict(chunks=["1年で", "スマホの長さより", "少し短いくらい。"], draw="phone", sfx=[(1, "pop")]),
    dict(chunks=["1000年なら", "約100メートル。", "サッカー場の", "長さくらいだ。"],
         read="せんねんなら、やく、ひゃくメートル。サッカーじょうの、ながさくらいだ。", draw="field", sfx=[(1, "ding")]),
    dict(chunks=["島が一列なのは、", "マグマのわき口の上を", "プレートが", "動いた跡。"], draw="hotspot",
         sfx=[(2, "rumble")]),
    dict(chunks=["でも", "日本に着く前に", "海溝で", "地球の中へ", "沈んでいく。"], draw="trench", sfx=[(2, "boom")]),
    dict(chunks=["もし", "6000キロ", "進むとしたら", "約6000万年", "かかる計算だ。"],
         read="もし、ろくせんキロ、すすむと、したら、やく、ろくせんまんねん、かかる、けいさんだ。", draw="end", sfx=[(3, "ding")]),
]

PHOTOS = [dict(artist="USGS Hawaiian Volcano Observatory", license="Public domain",
               page="https://commons.wikimedia.org/wiki/File:Pahoehoe_toe.jpg")]

META = dict(
    title="ハワイは日本に近づいている！？年に10cm動く島 #shorts #科学 #地学",
    alt_titles=["ハワイが日本に着くのは何年後？ #shorts #雑学", "ハワイの島が一列に並ぶワケ #shorts #科学"],
    lead="ハワイは太平洋プレートにのって、年に約10cmずつ北西、つまり日本の方へ動いています。",
    points=["太平洋プレートは今、北西へ年に約10cmの速さで動いている（USGS）",
            "ハワイの島々は、動かない「ホットスポット」の上をプレートが動いていくことで、一列に並んでできた",
            "太平洋プレートは日本の東の海溝で沈み込むため、ハワイの島がそのまま日本に着くことはない",
            "距離約6000kmを年10cmで割ると、約6000万年（単純な計算）"],
    principle=("地球の表面は「プレート」という岩の板でおおわれていて、ゆっくり動いています。ハワイの下には、マントルの深い所から"
               "熱いマグマがわき上がってくる「ホットスポット」があり、これはほとんど動きません。その上をプレートが動いていくので、"
               "火山ができては運ばれ、また新しい火山ができる、をくり返して、島が一列に並びました。プレートは日本の東の海溝で"
               "地球の内部へ沈み込むため、ハワイの島々も、いつかは海溝に運ばれて沈んでいくことになります。"),
    sources=[("USGS「Hawaiian-Emperor Chain」（This Dynamic Earth）", "https://pubs.usgs.gov/gip/dynamic/Hawaiian.html"),
             ("USGS「Hotspots」", "https://pubs.usgs.gov/gip/dynamic/hotspots.html"),
             ("USGS Volcano Watch「Island of Hawai‘i sits at end of long, old chain of 125 volcanoes」", "https://www.usgs.gov/news/volcano-watch-island-hawaii-sits-end-long-old-chain-125-volcanoes"),
             ("気象庁「千島海溝地震、日本海溝地震とは」", "https://www.jma.go.jp/jma/kishou/know/jishin/nceq/nihonchishima.html")],
    tags=["ハワイ", "プレート", "太平洋プレート", "ホットスポット", "火山", "海溝", "地学", "科学", "雑学", "ふしぎな科学", "shorts"],
    hashtags=["#科学", "#雑学", "#地学", "#ハワイ", "#shorts"],
    pinned="ハワイの島が一列に並んでいるのを地図で見てみてね。いちばん新しい島はどれだと思う？",
    notes=["速さは USGS の「年に約10cm」。資料により約7〜10cmなどの幅がある。",
           "「スマホの長さより少し短い」は約10cmのたとえ（一般的なスマホは約15cm）。",
           "6000万年は、ハワイ〜日本の距離約6000kmを年10cmで割った単純な計算。実際には海溝で沈み込むので日本には着かない。",
           "地図と断面は模式的なイラスト（位置や大きさは正確ではない）。",
           "1000年で約100mは 10cm×1000 の計算。サッカー場の長さは国際試合で約105m。"],
)
