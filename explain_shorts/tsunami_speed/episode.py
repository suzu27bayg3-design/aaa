"""ふしぎな科学 津波は、沖ではどれくらいの速さで進む？

事実の根拠（気象庁「津波発生と伝播のしくみ」「津波から命をまもるために」ほか）:
- 津波の速さは √(重力加速度 g × 水深 h)。深い海ほど速い
- 水深5000mで時速約800km、500mで約250km、100mで約110km、10mで約36km
- 沖ではジェット機に匹敵する速さ。浅くなると遅くなり、そのぶん波が高くなる
計算（説明欄にも書く）:
- √(9.8×5000)=221m/秒=約796km/時 → 約800km/時
- √(9.8×10)=9.9m/秒=約35.6km/時 → 約36km/時
- 800÷300（新幹線）≒2.7倍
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
SIGN = Image.open(os.path.join(_H, "photos", "sign.jpg")).convert("RGB")
SEA, SEA2, YEL, WAVE = (40, 110, 190), (22, 70, 140), (255, 214, 60), (130, 205, 255)


def BG():
    return D.sky_bg((30, 50, 90), (10, 18, 36))


def _layer():
    lay = Image.new("RGBA", (SW, SH))
    return lay, ImageDraw.Draw(lay)


def _num(lay, xy, text, size, unit=None, uy=0):
    num = Image.new("RGBA", (SW, SH))
    nd = ImageDraw.Draw(num)
    D.label(nd, xy, text, size, (255, 240, 200), stroke=14, edge=(150, 60, 10))
    if unit:
        D.label(nd, (xy[0], xy[1] + uy), unit, int(size * 0.32), (255, 240, 200), stroke=10, edge=(150, 60, 10))
    lay.alpha_composite(D.glow(num, 12))


def _train(d, x, y, w):
    h = w * 0.16
    d.rounded_rectangle((x, y - h, x + w, y), int(h * 0.45), fill=(245, 248, 252))
    d.rectangle((x + 6, y - h * 0.42, x + w - 6, y - h * 0.3), fill=(30, 90, 190))
    d.pieslice((x + w - h * 1.3, y - h, x + w + h * 0.1, y + h * 0.2), -90, 20, fill=(245, 248, 252))


def _bed(x):
    """海底の深さ（左が深く、右が浅い）"""
    return 1720 - 520 * (x / 1000) ** 1.6 if x < 1000 else 1200


def _sea(lay, surf):
    """surf(x) で海面の形を指定して、海と海底を描く"""
    d = ImageDraw.Draw(lay)
    top = [(x, surf(x)) for x in range(0, SW + 1, 12)]
    d.polygon(top + [(SW, SH), (0, SH)], fill=SEA)
    d.polygon([(x, _bed(x)) for x in range(0, SW + 1, 12)] + [(SW, SH), (0, SH)], fill=(92, 70, 52))
    for i in range(len(top) - 1):
        d.line((top[i], top[i + 1]), fill=(190, 235, 255), width=6)


def hook(t, lt, dur):
    """数字の場面1：最初から0→800km/h"""
    lay, d = _layer()
    k = D.ease(lt / 1.3)
    D.meter(lay, (540, 1100), 330, k, f"{int(800 * k)}", "km/h", (90, 175, 255))
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1560), "沖を進む津波の速さ（水深5000m）", 48, (210, 230, 255))
    return lay


def jet(t, lt, dur):
    lay, d = _layer()
    _num(lay, (540, 1000), "約2.7倍", 230)
    d = ImageDraw.Draw(lay)
    D.label(d, (260, 1330), "新幹線（時速300km）", 44, (230, 240, 255))
    d.line((40, 1440, 1040, 1440), fill=(255, 255, 255, 90), width=6)
    _train(d, 40 + (lt * 120) % 520, 1436, 400)
    D.label(d, (230, 1560), "津波（時速800km）", 44, WAVE)
    d.line((40, 1680, 1040, 1680), fill=(255, 255, 255, 90), width=6)
    x = 40 + ((lt * 0.8) % 1.0) * 1000
    for i in range(6):
        d.ellipse((x - 34 - i * 44, 1646 + i * 3, x + 34 - i * 44, 1714 - i * 3), fill=WAVE + (int(255 * (1 - i / 6)),))
    return lay


def column(t, lt, dur):
    """津波は海底から海面まで水ぜんぶが動く"""
    lay, d = _layer()
    _sea(lay, lambda x: 1150 - 30 * math.sin(x / 150 - t * 3))
    d = ImageDraw.Draw(lay)
    for i, x in enumerate((220, 540, 860)):
        sh = 14 * math.sin(t * 3 + i)
        for y in range(1240, 1660, 140):
            D.arrow(d, (x - 70 + sh, y), (x + 70 + sh, y), (255, 255, 255), 22)
    D.label(d, (540, 1020), "水ぜんぶが 動く", 60, YEL)
    D.label(d, (540, 1790), "ふつうの波は 海面だけ", 46, (200, 215, 235))
    return lay


def deep(t, lt, dur):
    """海が深いほど速い"""
    lay, d = _layer()
    xb = (t * 0.9) % 1.0 * 900 + 60
    _sea(lay, lambda x: 1150 - 40 * math.exp(-((x - xb) / 110) ** 2))
    d = ImageDraw.Draw(lay)
    for x, y, txt, n in ((120, 1000, "水深5000m 時速約800km", 5), (700, 1070, "水深500m 時速約250km", 2)):
        pass
    D.label(d, (300, 1020), "深い：速い", 54, YEL)
    D.label(d, (800, 1020), "浅い：遅い", 54, (200, 215, 235))
    D.arrow(d, (60, 1260), (380, 1260), (255, 255, 255), 24)
    D.arrow(d, (640, 1300), (760, 1300), (255, 255, 255), 24)
    D.label(d, (540, 1860), "速さ ＝ √（重力加速度 × 水深）", 46, (230, 240, 255))
    return lay


def shallow(t, lt, dur):
    """浅くなると、遅くなって高くなる"""
    lay, d = _layer()
    p = D.ease(lt / (dur * 0.9))
    xb = 90 + 820 * p
    amp = 25 + 210 * (xb / 1000) ** 2

    def surf(x):
        return 1150 - amp * math.exp(-((x - xb) / (110 + 30 * (1 - p))) ** 2)

    _sea(lay, surf)
    d = ImageDraw.Draw(lay)
    # 海岸の家
    d.rectangle((960, 1090, 1040, 1160), fill=(235, 225, 205))
    d.polygon([(945, 1090), (1000, 1040), (1055, 1090)], fill=(200, 80, 70))
    D.label(d, (540, 1000), "浅くなると 遅く 高く", 56, YEL)
    return lay


def car(t, lt, dur):
    """数字の場面2：水深10mで時速36km"""
    lay, d = _layer()
    k = D.ease(lt / 1.4)
    D.meter(lay, (540, 1050), 300, 0.36 * k * 1.0, f"{int(36 * k)}", "km/h（水深10m）", (90, 175, 255))
    d = ImageDraw.Draw(lay)
    x = -420 + ((lt * 520) % (SW + 520))
    D.car(d, x, 1640, 380)
    D.label(d, (540, 1760), "町を走る車くらい", 50, (230, 240, 255))
    return lay


def end(t, lt, dur):
    lay, d = _layer()
    D.window(lay, SIGN, (540, 1180), 340, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1580), "強いゆれ・長いゆれ・警報で すぐ高い所へ", 44, YEL)
    D.label(d, (540, SH - 60), "写真: Karl Baron / CC BY 2.0 / Wikimedia Commons", 24, (230, 230, 230), stroke=3)
    return lay


DRAW = {"column": column, "hook": hook, "jet": jet, "deep": deep, "shallow": shallow, "car": car, "end": end}

SCENES = [
    dict(chunks=["津波は沖で、", "時速800キロ。"], read="つなみは、おきで、じそく、はっぴゃくキロ。", draw="hook", sfx=[(1, "ding")]),
    dict(chunks=["新幹線の", "約2.7倍、", "ジェット機", "並みの速さ。"],
         read="しんかんせんの、やく、にてんななばい、ジェットき、なみの、はやさ。", draw="jet", sfx=[(1, "ding")]),
    dict(chunks=["津波は", "海の底から海面まで、", "水ぜんぶが動く波。"],
         read="つなみは、うみのそこから、かいめんまで、みずぜんぶが、うごく、なみ。", draw="column"),
    dict(chunks=["海が", "深いほど、", "津波は速い。"], read="うみが、ふかいほど、つなみは、はやい。", draw="deep"),
    dict(chunks=["浅くなると", "遅くなり、", "そのぶん", "波は高くなる。"],
         read="あさくなると、おそくなり、そのぶん、なみは、たかくなる。", draw="shallow", sfx=[(3, "rumble")]),
    dict(chunks=["水深10メートルでは", "時速36キロ。", "車くらいの", "速さ。"],
         read="すいしん、じゅうメートルでは、じそく、さんじゅうろくキロ。くるまくらいの、はやさ。", draw="car", sfx=[(1, "ding")]),
    dict(chunks=["だから、", "警報が出たら", "すぐ", "高い所へ。"], read="だから、けいほうが、でたら、すぐ、たかいところへ。", draw="end"),
]

THUMB = dict(photo="photos/sign.jpg", dark=0.3, top=["津波の速さは"], big=["沖では", "時速800km"],
             bottom=["水深で決まる", "警報が出たらすぐ高台へ"], credit="写真: Karl Baron / CC BY 2.0 / Wikimedia Commons")

PHOTOS = [dict(artist="Karl Baron", license="CC BY 2.0",
               page="https://commons.wikimedia.org/wiki/File:Tsunami_escape_route_to_Zuiganji_in_Japan.jpg")]

META = dict(
    title="津波の速さは水深で決まる｜沖では時速800km #shorts #防災 #科学",
    alt_titles=["津波は沖でどれくらいの速さ？避難が大切な理由 #shorts #防災", "津波の速さのしくみ｜水深と速さの関係 #shorts #科学"],
    lead="津波の速さは水深で決まります。水深5000mの沖では時速約800km、浅くなると遅くなり、そのぶん波が高くなります。",
    points=["津波の速さは √（重力加速度×水深）。深い海ほど速い",
            "水深5000mで時速約800km、500mで約250km、100mで約110km、10mで約36km（気象庁）",
            "時速800kmは新幹線（時速300km）の約2.7倍。沖ではジェット機に匹敵する（気象庁）",
            "浅くなると遅くなり、そのぶん波が高くなる。強いゆれや警報が出たら、すぐ高い所へ避難する"],
    principle=("津波は、海の底から海面までの水全体が動く、とても波長の長い波（長波）です。"
               "こうした波の速さは、重力加速度gと水深hから √(g×h) で決まり、深いほど速く進みます。"
               "例えば水深5000mなら √(9.8×5000)≒221m/秒＝時速約796km、水深10mなら √(9.8×10)≒9.9m/秒＝時速約36kmです。"
               "岸に近づいて浅くなると前の部分が遅くなり、あとから来る水が追いついて重なるため、波が高くなります。"),
    sources=[("気象庁「津波発生と伝播のしくみ」", "https://www.jma.go.jp/jma/kishou/know/jishin/tsunami/generation.html"),
             ("気象庁 津波フラッグ リーフレット（水深ごとの速さ）", "https://www.jma.go.jp/jma/kishou/books/tsunami_flag/leaflet_tsunami_flag.pdf"),
             ("静岡県「津波の速さ」（計算式の例）", "https://www.pref.shizuoka.jp/bosaikinkyu/sonae/1040807/1030065.html"),
             ("写真: Tsunami escape route to Zuiganji in Japan.jpg / Karl Baron / CC BY 2.0", "https://commons.wikimedia.org/wiki/File:Tsunami_escape_route_to_Zuiganji_in_Japan.jpg")],
    tags=["津波", "津波の速さ", "水深", "ジェット機", "新幹線", "防災", "科学", "ふしぎな科学", "地震", "避難", "shorts"],
    hashtags=["#防災", "#津波", "#科学", "#shorts"],
    pinned="津波警報が出たら、すぐ高い所へ避難しましょう。次回は、人が掘った一番深い穴の話です。",
    notes=["タイトルは災害の話なので、驚きをあおる「！？」や「雑学」を使わず、防災の言い方にした。","数字は気象庁の資料にある値。気象庁のはれるんライブラリーは太平洋を通る津波を「時速約720km」としており、水深で値が変わるので動画では水深を明示した。",
           "計算：√(9.8×5000)=221m/秒=約796km/時→約800km/時。√(9.8×10)=9.9m/秒=約35.6km/時→約36km/時。800÷300≒2.7倍。",
           "「ジェット機に匹敵」は気象庁の説明。",
           "写真は日本の津波避難の標識（宮城・瑞巌寺への避難路）。"],
)
