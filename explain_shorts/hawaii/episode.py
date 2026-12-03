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
HI = (860, 1330)  # 地図上のハワイ
TRENCH = [(330, 700), (360, 820), (380, 960), (370, 1060)]


def BG():
    return D.sky_bg((18, 40, 66), (8, 16, 28))


def _layer():
    lay = Image.new("RGBA", (SW, SH))
    return lay, ImageDraw.Draw(lay)


def _ocean(d):
    d.rounded_rectangle((60, 560, 1020, 1580), 40, fill=OCEAN)
    # 日本（ゆるい弓形）
    d.line([(200, 640), (240, 720), (250, 820), (230, 920), (190, 1000), (150, 1060)], fill=LAND, width=46, joint="curve")
    d.line(TRENCH, fill=OCEAN2, width=20, joint="curve")
    D.label(d, (250, 1130), "日本", 56)


def _isle(d, p, r=26):
    d.ellipse((p[0] - r, p[1] - r * 0.7, p[0] + r, p[1] + r * 0.7), fill=ISLE)


def _chain(d, shift=0.0):
    """ハワイの島々と、その北西に続く古い島（海山）"""
    for i in range(7):
        x = HI[0] - 70 * i - shift
        y = HI[1] - 55 * i - shift * 0.8
        r = 30 - i * 3
        if x > 300:
            if i < 4:
                _isle(d, (x, y), r)
            else:
                d.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), outline=(120, 170, 210), width=4)


def hook(t, lt, dur):
    lay, d = _layer()
    _ocean(d)
    _chain(d)
    k = D.ease(lt / 1.5)
    D.arrow(d, (HI[0] - 60, HI[1] - 50), (HI[0] - 60 - 320 * k, HI[1] - 50 - 260 * k), RED, 26)
    D.label(d, (HI[0] + 20, HI[1] + 110), "ハワイ", 60)
    return lay


def plate(t, lt, dur):
    lay, d = _layer()
    _ocean(d)
    for i in range(8):  # プレートの動き（流れる縞）
        u = (t * 0.15 + i / 8) % 1
        x0, y0 = 1000 - 620 * u, 1600 - 520 * u
        d.line((x0, y0, x0 - 60, y0 - 50), fill=(70, 120, 180), width=10)
    _chain(d, shift=20 * math.sin(t))
    D.label(d, (540, 1470), "太平洋プレート", 60, (200, 225, 255))
    D.label(d, (540, 1590), f"年に約{min(10, int(10 * D.ease(lt / 1.5)) + 1)}cm", 96, YEL)
    return lay


def phone(t, lt, dur):
    lay, d = _layer()
    k = D.pop(lt / 0.6)
    h = 300 * k  # スマホの絵（長さ約15cm と 10cm の目盛り）
    d.rounded_rectangle((420, 1100 - h, 660, 1100 + h), 40, fill=(40, 50, 70), outline=(220, 230, 240), width=8)
    d.rounded_rectangle((440, 1100 - h + 40, 640, 1100 + h - 40), 20, fill=(70, 120, 180))
    y0, y1 = 1100 + h, 1100 + h - 400 * D.ease((lt - 0.4) / 1.2)
    D.ruler(d, 330, y1, y0, "10cm")
    return lay


def hotspot(t, lt, dur):
    lay, d = _layer()
    # 断面：下にホットスポット（動かない）、上をプレートが左へ動き、島が順にできる
    d.rectangle((0, 1150, SW, 1240), fill=OCEAN2)
    d.rectangle((0, 1240, SW, 1700), fill=(110, 50, 30))
    hx = 760
    for r, a in ((140, 60), (90, 110), (50, 200)):
        d.ellipse((hx - r, 1620 - r, hx + r, 1620 + r), fill=(255, 120, 40, a))
    d.line((hx, 1600, hx, 1240), fill=MAG, width=18)
    shift = (lt / dur) * 300
    for i in range(5):
        x = hx - i * 170 - shift % 170
        hgt = max(20, 200 - i * 45)
        d.polygon([(x - 90, 1150), (x, 1150 - hgt), (x + 90, 1150)], fill=ISLE if i < 3 else (90, 120, 100))
    D.arrow(d, (900, 1200), (620, 1200), (255, 255, 255), 18)
    D.label(d, (hx, 1760), "ホットスポット", 60, MAG)
    return lay


def trench(t, lt, dur):
    lay, d = _layer()
    _ocean(d)
    k = D.ease(lt / dur)
    _chain(d, shift=360 * k)
    d.line(TRENCH, fill=(10, 25, 50), width=30, joint="curve")
    D.label(d, (450, 1220), "海溝", 60, (200, 225, 255))
    D.arrow(d, (640, 980), (430, 860), RED, 26)
    return lay


def end(t, lt, dur):
    lay, d = _layer()
    D.window(lay, LAVA, (540, 1100), 360, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1560), "6000km ÷ 10cm/年 ＝ 約6000万年", 54, YEL)
    D.label(d, (540, SH - 60), "写真: USGS Hawaiian Volcano Observatory / Public domain / Wikimedia Commons", 22, (230, 230, 230), stroke=3)
    return lay


def _down(f, dy=200):
    """地図の場面は字幕と重ならないよう、絵全体を下へずらす"""
    def g(t, lt, dur):
        lay = f(t, lt, dur)
        out = Image.new("RGBA", (SW, SH))
        out.alpha_composite(lay.crop((0, 0, SW, SH - dy)), (0, dy))
        return out
    return g


hook, plate, trench = _down(hook), _down(plate, 240), _down(trench)

DRAW = {"hook": hook, "plate": plate, "phone": phone, "hotspot": hotspot, "trench": trench, "end": end}

SCENES = [
    dict(chunks=["ハワイって", "じつは日本に", "近づいてるって", "知ってた？"], draw="hook", sfx=[(3, "pop")]),
    dict(chunks=["ハワイは", "太平洋プレートに", "のって、", "年に約10センチ", "北西へ動いている。"],
         read="ハワイは、たいへいようプレートに、のって、ねんに、やく、じゅっセンチ、ほくせいへ、うごいている。",
         draw="plate", sfx=[(3, "ding")]),
    dict(chunks=["1年で", "スマホの長さより", "少し短いくらい。"], draw="phone", sfx=[(1, "pop")]),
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
           "地図と断面は模式的なイラスト（位置や大きさは正確ではない）。"],
)
