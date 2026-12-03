"""ふしぎな科学 雨つぶはなぜ大きくならない？（解説ショートの新しい型・1本目）

事実の根拠（USGS 米国地質調査所 Water Science School「Raindrops are Different Shapes」ほか）:
- 雨つぶはしずく型ではない。半径1mmより小さい雨つぶはほぼ球
- 大きくなると、落ちるときの空気の抵抗で下がつぶれ、ハンバーガーのパンのような形になる
- 半径約4.5mmより大きくなると、パラシュートのような形にゆがみ、ちぎれて小さな雨つぶに分かれる
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import explain_draw as D  # noqa: E402

SW, SH = 1080, 1920
SPEAKER = "M"
_H = os.path.dirname(os.path.abspath(__file__))
RAIN = Image.open(os.path.join(_H, "photos", "rain.jpg")).convert("RGB")
BLUE, LIGHT, AIR = (90, 175, 255), (170, 220, 255), (220, 240, 255)
C = (540, 1080)
_R = random.Random(3)
_STREAK = [(_R.uniform(0, SW), _R.uniform(0, SH), _R.uniform(0.7, 1.4)) for _ in range(70)]


def BG():
    return D.sky_bg((24, 46, 70), (10, 20, 34))


def _rain(d, t, a=70):
    for x, y, sp in _STREAK:
        yy = (y + t * 900 * sp) % (SH + 200) - 100
        d.line((x - 6, yy, x, yy + 46 * sp), fill=(180, 210, 240, a), width=3)


def _shape(cx, cy, R, kind, k=1.0):
    """雨つぶの形の点列。kind: sphere / bun / chute。k で sphere から変形していく"""
    pts = []
    for i in range(72):
        th = 2 * math.pi * i / 72
        x, y = math.cos(th), -math.sin(th)  # 上が -y
        if kind == "bun":
            x *= 1 + 0.25 * k
            if y > 0:  # 下半分を平らに
                y *= 1 - 0.75 * k
            else:
                y *= 1 - 0.1 * k
        elif kind == "chute":
            x *= 1.25 + 0.1 * k
            if y > 0:  # ハンバーガー型（下が平ら）から、下がへこんで上へ食いこむ
                y = y * 0.25 * (1 - k) - y * 0.3 * k
        pts.append((cx + R * x, cy + R * y))
    return pts


def _drop(d, cx, cy, R, kind="sphere", k=1.0):
    d.polygon(_shape(cx, cy, R, kind, k), fill=BLUE)
    d.ellipse((cx - R * 0.45, cy - R * 0.6, cx - R * 0.15, cy - R * 0.3), fill=(230, 245, 255))  # 光のつや


def _tear(d, cx, cy, R):
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=BLUE)
    d.polygon([(cx - R * 0.72, cy - R * 0.7), (cx, cy - R * 2.3), (cx + R * 0.72, cy - R * 0.7)], fill=BLUE)
    d.ellipse((cx - R * 0.45, cy - R * 0.5, cx - R * 0.15, cy - R * 0.2), fill=(230, 245, 255))


def _layer():
    lay = Image.new("RGBA", (SW, SH))
    return lay, ImageDraw.Draw(lay)


def hook(t, lt, dur):
    lay, d = _layer()
    _rain(d, t)
    R = 220 + 25 * math.sin(t * 3)
    _drop(d, *C, R)
    D.label(d, (C[0], C[1]), "？", 160, (255, 255, 255))
    D.ruler(d, 860, C[1] - 260, C[1] + 260, "？mm", side="right")
    return lay


def tear(t, lt, dur):
    lay, d = _layer()
    _rain(d, t, 40)
    _tear(d, C[0], C[1] + 160, 230 * D.pop(lt / 0.5))
    D.xmark(d, (C[0], C[1]), 230, (lt - 1.2) / 0.6)
    return lay


def sphere(t, lt, dur):
    lay, d = _layer()
    R = 160 * D.pop(lt / 0.5)
    _drop(d, *C, R)
    D.label(d, (C[0], C[1] + 260), "半径1mm未満", 72, (255, 214, 60))
    D.label(d, (C[0], C[1] + 350), "ほぼ まん丸", 64)
    return lay


def push(t, lt, dur):
    lay, d = _layer()
    k = D.ease(lt / dur)
    R = 170 + 110 * k
    _drop(d, C[0], C[1] - 60, R, "bun", 0.5 * k)
    for i, x in enumerate((-180, 0, 180)):  # 下からの空気の矢印
        ph = (t * 1.2 + i * 0.3) % 1
        y0 = C[1] + 470 - 80 * ph
        D.arrow(d, (C[0] + x, y0), (C[0] + x, y0 - 160), AIR, 22)
    D.label(d, (C[0], C[1] + 560), "空気の抵抗", 64, AIR)
    return lay


def bun(t, lt, dur):
    lay, d = _layer()
    k = 0.5 + 0.5 * D.ease(lt / 1.5)
    _drop(d, C[0], C[1] - 60, 280, "bun", k)
    for i, x in enumerate((-180, 0, 180)):
        ph = (t * 1.2 + i * 0.3) % 1
        y0 = C[1] + 470 - 80 * ph
        D.arrow(d, (C[0] + x, y0), (C[0] + x, y0 - 160), AIR, 22)
    D.label(d, (C[0], C[1] + 560), "ハンバーガーのパン型", 64, (255, 214, 60))
    return lay


def grow(t, lt, dur):
    lay, d = _layer()
    k = D.ease(lt / dur)
    R = 280 + 60 * k
    _drop(d, C[0], C[1] - 40, R, "bun", 1.0)
    D.label(d, (C[0], C[1] + 330), f"半径 {1 + 3.5 * k:.1f}mm", 96, (255, 214, 60))
    return lay


def chute(t, lt, dur):
    lay, d = _layer()
    k = D.ease(lt / 1.4)
    _drop(d, C[0], C[1], 300, "chute", k)
    d.ellipse((C[0] - 400, C[1] - 40, C[0] - 330, C[1] + 30), fill=BLUE)  # ふちの水の輪
    d.ellipse((C[0] + 330, C[1] - 40, C[0] + 400, C[1] + 30), fill=BLUE)
    for x in (-160, 0, 160):
        D.arrow(d, (C[0] + x, C[1] + 420), (C[0] + x, C[1] + 220), AIR, 22)
    D.label(d, (C[0], C[1] + 520), "パラシュート型", 64, (255, 214, 60))
    return lay


def split(t, lt, dur):
    lay, d = _layer()
    k = D.ease(lt / 1.2)
    r = random.Random(9)
    for _ in range(14):
        a = r.uniform(0, 2 * math.pi)
        dist = 60 + r.uniform(150, 380) * k
        rr = r.uniform(36, 80) * (0.6 + 0.4 * k)
        x, y = C[0] + math.cos(a) * dist, C[1] + math.sin(a) * dist * 0.8 + 120 * k * lt / dur
        _drop(d, x, y, rr)
    if k < 0.6:
        _drop(d, *C, 240 * (1 - k), "chute", 1.0)
    D.label(d, (C[0], C[1] + 560), "小さな雨つぶに分かれる", 60, AIR)
    return lay


def end(t, lt, dur):
    lay, d = _layer()
    _rain(d, t, 60)
    D.window(lay, RAIN, (C[0], C[1] - 40), 360, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (C[0], C[1] + 430), "大きくなっても 半径4.5mmほどまで", 52, (255, 214, 60))
    D.label(d, (C[0], SH - 60), "写真: Famartin / CC BY-SA 4.0 / Wikimedia Commons", 24, (230, 230, 230), stroke=3)
    return lay


def speed(t, lt, dur):
    """いちばん大きな雨つぶの落ちる速さ：メーターが 0→時速36km、横を車が走る"""
    lay, d = _layer()
    _rain(d, t, 110)
    k = D.ease(lt / 1.6)
    D.meter(lay, (540, 1060), 300, k, f"{int(36 * k)}", "km/h（秒速約10m）", (90, 175, 255))
    d = ImageDraw.Draw(lay)
    x = -420 + ((lt * 520) % (SW + 520))
    D.car(d, x, 1640, 380)
    for i in range(4):
        d.line((x - 30 - 40 * i, 1560 + 20 * i, x - 120 - 40 * i, 1560 + 20 * i), fill=(255, 255, 255, 140), width=5)
    return lay


DRAW = {"speed": speed, "hook": hook, "tear": tear, "sphere": sphere, "push": push, "bun": bun, "grow": grow,
        "chute": chute, "split": split, "end": end}

SCENES = [
    dict(chunks=["どうして", "雨つぶは", "ある大きさより", "大きく", "ならないの？"], draw="hook"),
    dict(chunks=["雨つぶって", "しずくの形を", "想像しがち", "だけど、"], draw="tear"),
    dict(chunks=["じつは", "小さな雨つぶは", "ほぼ", "まん丸。"], draw="sphere"),
    dict(chunks=["大きくなると", "落ちるときに", "下から", "空気に押されて、"], draw="push"),
    dict(chunks=["大きな雨つぶは", "秒速約10メートル。", "町を走る車くらいの", "速さで落ちてくる。"],
         read="おおきな、あまつぶは、びょうそく、やく、じゅうメートル。まちを、はしる、くるまくらいの、はやさで、おちてくる。",
         draw="speed", sfx=[(1, "ding")]),
    dict(chunks=["だから", "ハンバーガーの", "パンのような形に", "つぶれるんだ。"], draw="bun"),
    dict(chunks=["さらに", "半径4.5ミリを", "こえると、"], read="さらに、はんけい、よんてんごミリを、こえると、", draw="grow"),
    dict(chunks=["パラシュートの", "ように", "ふくらんで、"], draw="chute"),
    dict(chunks=["バラバラに", "ちぎれて", "しまう。"], draw="split"),
    dict(chunks=["だから雨つぶは", "大きくなりすぎない", "というわけ。"], draw="end"),
]

PHOTOS = [dict(artist="Famartin", license="CC BY-SA 4.0",
               page="https://commons.wikimedia.org/wiki/File:2017-08-03_18_01_02_Falling_raindrops_and_a_rainbow_near_the_end_of_a_thunderstorm_at_the_National_Weather_Service%27s_Baltimore-Washington_Weather_Forecast_Office_in_the_Dulles_section_of_Sterling,_Loudoun_County,_Virginia.jpg")]

META = dict(
    title="どうして雨つぶは大きくならないの？ #shorts #科学 #雑学",
    alt_titles=["雨つぶはしずく型じゃない！？ #shorts #科学", "雨つぶの大きさの限界 #shorts #雑学"],
    lead="雨つぶは、しずくの形ではありません。そして、ある大きさをこえると、自分でちぎれてしまいます。",
    points=["半径1mmより小さい雨つぶは、ほぼまん丸",
            "大きな雨つぶは秒速約10m（時速約36km）で落ちる。町を走る車くらいの速さ（NASA GPM）",
            "大きくなると、落ちるときの空気の抵抗で下がつぶれ、ハンバーガーのパンのような形になる",
            "半径約4.5mmをこえると、パラシュートのような形にゆがみ、ちぎれて小さな雨つぶに分かれる"],
    principle=("水には、表面をできるだけ小さくしようとする力（表面張力）があり、小さな雨つぶはこの力で球になります。"
               "雨つぶが大きくなると、落ちる速さが上がり、下から受ける空気の抵抗が強くなって、下の面が平らにつぶれます。"
               "さらに大きくなると、空気の力が表面張力に勝ち、下からへこんでパラシュートのような形になり、ちぎれてしまいます。"
               "そのため、雨つぶの大きさには上限があります。"),
    sources=[("USGS Water Science School「Raindrops are Different Shapes」", "https://www.usgs.gov/water-science-school/science/are-raindrops-shaped-teardrops"),
             ("USGS「Raindrop shape determined by drop size and air resistance」", "https://www.usgs.gov/media/images/raindrop-shape-determined-drop-size-and-air-resistance"),
             ("NASA GPM「How fast do raindrops fall?」", "https://gpm.nasa.gov/resources/faq/how-fast-do-raindrops-fall"),
             ("NASA GPM「The Shape of a Raindrop」", "https://gpm.nasa.gov/resources/students-and-educators/the-shape-of-a-raindrop")],
    tags=["雨つぶ", "雨粒", "雨", "表面張力", "空気抵抗", "しずく", "科学", "雑学", "ふしぎな科学", "気象", "shorts"],
    hashtags=["#科学", "#雑学", "#雨", "#shorts"],
    pinned="じゃあ、ひょう（雹）はなぜ大きくなれるの？答えがわかる人はコメントで！",
    notes=["新しい解説ショートの型（参考：ゆっくり数学系の解説ショート）の1本目。イラストはコードで描いた平らな絵。",
           "4.5mmは USGS の値で、直径ではなく半径。NASA は「4mm以上で分かれる」としており、直径の値と考えられる。",
           "表面張力の話は説明欄の原理だけで述べた。",
           "落ちる速さは NASA GPM の「いちばん大きな雨つぶで秒速約10m」。時速36kmは 10m/s×3.6 の計算。"],
)
