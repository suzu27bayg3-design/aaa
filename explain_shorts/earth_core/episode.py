"""ふしぎな科学 地球の中心は何℃？（解説ショート・地質）

事実の根拠:
- 内核の境界の温度は約6000℃（±500℃）。高い圧力の下で鉄がとける温度を実験で測り、そこから求めた
  … Anzellini et al., Science 340 (2013)（ESRF の発表）。太陽の表面とほぼ同じくらい
- 内核は固体の鉄。とても高い圧力のために、熱くても固まっている。外核は液体で、地球の磁場を作る
- 人が掘った最も深い穴はロシアのコラ半島の約12km（12,262m、1989年） … Guinness World Records ほか
- 地球の半径は約6400km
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
EARTH = Image.open(os.path.join(_H, "photos", "earth.jpg")).convert("RGB")
C = (540, 1320)
R = 360
CRUST, MANTLE, OUTER, INNER, YEL, RED = (110, 160, 90), (200, 90, 40), (250, 160, 50), (255, 235, 150), (255, 214, 60), (240, 70, 60)


def BG():
    return D.sky_bg((16, 22, 44), (6, 8, 18))


def _layer():
    lay = Image.new("RGBA", (SW, SH))
    return lay, ImageDraw.Draw(lay)


def _earth(d, glow=0.0, cut=1.0):
    """地球の断面（右下4分の1を切り取った絵）"""
    for r, c in ((R, CRUST), (R * 0.97, MANTLE), (R * 0.55, OUTER), (R * 0.19, INNER)):
        d.ellipse((C[0] - r, C[1] - r, C[0] + r, C[1] + r), fill=c)
    if glow:
        for k in range(4):
            rr = R * 0.19 * (1.2 + 0.25 * k + 0.1 * math.sin(glow * 5))
            d.ellipse((C[0] - rr, C[1] - rr, C[0] + rr, C[1] + rr), outline=(255, 250, 200), width=max(2, 6 - k))


def hook(t, lt, dur):
    lay, d = _layer()
    _earth(d, glow=t)
    D.label(d, C, "？℃", 120, (60, 30, 10), stroke=0)
    return lay


def answer(t, lt, dur):
    lay, d = _layer()
    _earth(d, glow=t)
    k = D.ease(lt / 1.6)
    D.label(d, C, f"約{int(6000 * k)}℃", 96, (60, 30, 10), stroke=0)
    # 太陽（右上）
    sx, sy = 900, 860
    for rr, a in ((150, 50), (120, 90), (95, 255)):
        d.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), fill=(255, 190, 60, a))
    D.label(d, (sx, sy + 200), "太陽の表面", 52, (255, 220, 140))
    return lay


def hole(t, lt, dur):
    lay, d = _layer()
    _earth(d)
    k = D.ease(lt / 1.5)
    # 12km の穴は、半径6400kmの地球だと ほんの点
    depth = R * 12 / 6400
    d.line((C[0], C[1] - R, C[0], C[1] - R + max(2, depth) ), fill=(255, 255, 255), width=6)
    zx, zy = C[0], C[1] - R
    # 拡大の丸
    D.label(d, (C[0], C[1] + R + 90), f"いちばん深い穴 約{12 * k:.0f}km", 64, YEL)
    D.label(d, (C[0], C[1] + R + 180), "中心までは 約6400km", 60)
    D.arrow(d, (zx + 160, zy + 120), (zx + 12, zy + 8), YEL, 14)
    return lay


def quake(t, lt, dur):
    lay, d = _layer()
    _earth(d)
    sx, sy = C[0] - R * 0.7, C[1] - R * 0.7  # 震源
    for i in range(4):
        ph = ((lt * 0.5) + i / 4) % 1
        rr = 40 + ph * R * 1.5
        d.arc((sx - rr, sy - rr, sx + rr, sy + rr), 0, 90, fill=(255, 255, 255, int(255 * (1 - ph))), width=8)
    d.ellipse((sx - 18, sy - 18, sx + 18, sy + 18), fill=RED)
    D.label(d, (C[0], C[1] + R + 110), "地震の波で調べる", 64, YEL)
    return lay


def iron(t, lt, dur):
    lay, d = _layer()
    _earth(d, glow=t)
    k = D.ease(lt / 1.0)
    for i in range(12):  # 外から内へ押す矢印（圧力）
        a = 2 * math.pi * i / 12
        r0, r1 = R * 0.5, R * (0.5 - 0.22 * k)
        D.arrow(d, (C[0] + r0 * math.cos(a), C[1] + r0 * math.sin(a)), (C[0] + r1 * math.cos(a), C[1] + r1 * math.sin(a)), (255, 255, 255), 10)
    D.label(d, (C[0], C[1] + R + 110), "ものすごい圧力で 固体の鉄", 60, YEL)
    return lay


def end(t, lt, dur):
    lay, d = _layer()
    D.window(lay, EARTH, (540, 1150), 380, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1620), "足の下 6400km は 太陽の表面なみ", 56, YEL)
    D.label(d, (540, SH - 60), "写真: NASA / Apollo 17 / Public domain / Wikimedia Commons", 22, (230, 230, 230), stroke=3)
    return lay


DRAW = {"hook": hook, "answer": answer, "hole": hole, "quake": quake, "iron": iron, "end": end}

SCENES = [
    dict(chunks=["地球の中心って", "何度か", "知ってる？"], draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["答えは", "約6000℃。", "太陽の表面と", "ほぼ同じなんだ。"], read="こたえは、やく、ろくせんど。たいようの、ひょうめんと、ほぼ、おなじなんだ。",
         draw="answer", sfx=[(1, "ding")]),
    dict(chunks=["でも", "だれも行ったことはない。", "いちばん深い穴でも", "約12キロだ。"],
         read="でも、だれも、いったことは、ない。いちばん、ふかい、あなでも、やく、じゅうにキロだ。", draw="hole",
         sfx=[(3, "ding")]),
    dict(chunks=["どうやって調べたの？", "答えは", "地震の波。", "伝わり方で", "中がわかるんだ。"], draw="quake",
         sfx=[(2, "rumble")]),
    dict(chunks=["中心は鉄。", "ものすごい圧力で", "熱いのに", "固まっている。"], draw="iron", sfx=[(2, "boom")]),
    dict(chunks=["ぼくらの", "足の下は、", "太陽の表面なみに", "熱いってこと。"], draw="end", sfx=[(0, "pop")]),
]

PHOTOS = [dict(artist="NASA / Apollo 17", license="Public domain",
               page="https://commons.wikimedia.org/wiki/File:The_Earth_seen_from_Apollo_17.jpg")]

META = dict(
    title="地球の中心は何℃？答えは太陽の表面なみ #shorts #科学 #地学",
    alt_titles=["地球の中心は約6000℃！？ #shorts #雑学", "誰も行けない地球の中心をどう調べた？ #shorts #科学"],
    lead="地球の中心の温度は約6000℃。太陽の表面とほぼ同じ熱さです。でも、だれも行ったことはありません。",
    points=["内核の境界の温度は約6000℃（±500℃）。高い圧力の下で鉄がとける温度を実験で測って求めた（2013年の研究）",
            "人が掘った最も深い穴は、ロシアのコラ半島の約12km。地球の中心まではおよそ6400km",
            "地球の内部は、地震の波の伝わり方（速さや曲がり方）から調べている",
            "中心の内核は固体の鉄。とても高い圧力のため、熱くても固まっている"],
    principle=("物は、圧力が高いほど、とけにくくなります。地球の中心には、上にある岩や鉄の重さで、地上の数百万倍の圧力がかかって"
               "いるため、約6000℃でも鉄は固体のままです。その外側の外核は、圧力が少し低いので液体になっています。"
               "地震の波には、液体を通れない種類の波（S波）があり、その波が地球の反対側に届かない場所があることなどから、"
               "地球の中に液体の層があることがわかりました。"),
    sources=[("Anzellini et al. (2013) Melting of Iron at Earth's Inner Core Boundary, Science 340", "https://doi.org/10.1126/science.1233514"),
             ("ESRF「Earth's center is 1000 degrees hotter than previously thought」", "https://www.esrf.fr/news/general/Earth-Center-Hotter"),
             ("ScienceDaily（2013年4月25日）", "https://sciencedaily.com/releases/2013/04/130425142355.htm"),
             ("Guinness World Records「Deepest penetration into the Earth's crust」", "https://www.guinnessworldrecords.com/world-records/66177-deepest-penetration-into-the-earths-crust")],
    tags=["地球の中心", "内核", "地球の内部", "温度", "太陽", "地震波", "コラ半島", "地学", "科学", "雑学", "ふしぎな科学", "shorts"],
    hashtags=["#科学", "#雑学", "#地学", "#地球", "#shorts"],
    pinned="こんなに熱いのに、なぜ地面の上は熱くないんだろう？考えてコメントしてね！",
    notes=["約6000℃は内核と外核の境界の温度（2013年の実験）。中心そのものの温度は研究で幅がある。",
           "太陽の表面は約5500℃（約5800K）。「ほぼ同じ」と言った。",
           "最深の穴は 12,262m（資料により 12,261m）。",
           "断面図は模式的なイラスト（層の厚さの比はおおまか）。"],
)
