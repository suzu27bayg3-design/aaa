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

import numpy as np
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import explain_draw as D  # noqa: E402

SW, SH = 1080, 1920
SPEAKER = "M"
_H = os.path.dirname(os.path.abspath(__file__))
EARTH = Image.open(os.path.join(_H, "photos", "earth.jpg")).convert("RGB")
C = (540, 1250)
R = 430
CRUST, MANTLE, OUTER, INNER, YEL, RED = (110, 160, 90), (200, 90, 40), (250, 160, 50), (255, 235, 150), (255, 214, 60), (240, 70, 60)


def BG():
    return D.space_bg()


def _layer():
    lay = Image.new("RGBA", (SW, SH))
    return lay, ImageDraw.Draw(lay)


def _disc(img, r):
    """img を半径 r の円に切り抜く"""
    m = Image.new("L", (2 * r, 2 * r))
    ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    out = img.resize((2 * r, 2 * r), Image.LANCZOS).convert("RGBA")
    out.putalpha(m)
    return out


_GLOBE = None
_CUT = {}


def _globe(r):
    """宇宙から見た地球の写真を丸く切り抜き、左上から光が当たるように陰をつける"""
    global _GLOBE
    if _GLOBE is None or _GLOBE.width != 2 * r:
        w, h = EARTH.size
        s = int(min(w, h) * 0.9)
        g = _disc(EARTH.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)), r)
        yy, xx = np.mgrid[0:2 * r, 0:2 * r]
        sh = np.clip(np.hypot(xx - r * 0.7, yy - r * 0.7) / (r * 1.6), 0, 1)
        a = np.array(g).astype(float)
        a[..., :3] *= (1 - 0.6 * sh ** 2)[..., None]
        _GLOBE = Image.fromarray(a.astype(np.uint8), "RGBA")
    return _GLOBE


def _cutaway(r, open_k=1.0):
    """地球の右下4分の1を切り取って、中の層（地殻・マントル・外核・内核）を見せる。質感とグラデーションつき"""
    key = (r, round(open_k, 2))
    if key in _CUT:
        return _CUT[key]
    S2 = 2 * r
    inside = Image.new("RGBA", (S2, S2))
    for rr, inner, outer, seed in ((r, (200, 80, 30), (120, 30, 15), 1), (int(r * 0.55), (255, 190, 70), (230, 110, 30), 2),
                                   (int(r * 0.19), (255, 255, 230), (255, 220, 120), 3)):
        tex = D.noise_tex((2 * rr, 2 * rr), (0, 0, 0), amp=14, scale=5, seed=seed)
        grad = D.radial((2 * rr, 2 * rr), inner, outer, 1.4)
        arr = np.clip(np.array(grad).astype(float) + np.array(tex).astype(float)[..., :3].mean(2, keepdims=True).repeat(4, 2) * 0, 0, 255)
        layer = Image.fromarray(arr.astype(np.uint8), "RGBA")
        n = np.array(tex).astype(float)[..., 0] - 0
        layer_arr = np.array(layer).astype(float)
        layer_arr[..., :3] = np.clip(layer_arr[..., :3] + (n[..., None] - n.mean()) * 1.0, 0, 255)
        layer = Image.fromarray(layer_arr.astype(np.uint8), "RGBA")
        inside.alpha_composite(_disc(layer, rr), (r - rr, r - rr))
    # 地殻のうすい線
    ImageDraw.Draw(inside).ellipse((4, 4, S2 - 4, S2 - 4), outline=(90, 130, 80), width=10)
    # 切り口のマスク（右下の扇形）
    m = Image.new("L", (S2, S2))
    ImageDraw.Draw(m).pieslice((0, 0, S2 - 1, S2 - 1), 0, 90 * open_k, fill=255)
    out = _globe(r).copy()
    cut = inside.copy()
    cut.putalpha(Image.fromarray(np.minimum(np.array(cut)[..., 3], np.array(m))))
    out.alpha_composite(cut)
    # 切り口のふちに明るい線
    d = ImageDraw.Draw(out)
    if open_k > 0:
        d.line((r, r, S2, r), fill=(255, 230, 190), width=3)
        a = math.radians(90 * open_k)
        d.line((r, r, r + r * math.cos(a), r + r * math.sin(a)), fill=(255, 230, 190), width=3)
    _CUT[key] = out
    return out


def _place_earth(lay, open_k=1.0, glow=0.0):
    e = _cutaway(R, open_k)
    halo = D.radial((2 * R + 160, 2 * R + 160), (90, 160, 255, 90), (90, 160, 255, 0), 1.0)
    lay.alpha_composite(halo, (C[0] - R - 80, C[1] - R - 80))
    lay.alpha_composite(e, (C[0] - R, C[1] - R))
    if glow:
        g = D.radial((int(R * 0.9), int(R * 0.9)), (255, 250, 200, int(130 + 60 * math.sin(glow * 4))), (255, 200, 80, 0), 1.0)
        lay.alpha_composite(g, (C[0] - g.width // 2, C[1] - g.height // 2))


def _earth(d, glow=0.0, cut=1.0):
    pass


def hook(t, lt, dur):
    lay, d = _layer()
    _place_earth(lay, open_k=D.ease(lt / 1.2), glow=t)
    d = ImageDraw.Draw(lay)
    D.label(d, (C[0] + R * 0.38, C[1] + R * 0.38), "？℃", 110, (255, 255, 255), stroke=10, edge=(120, 40, 10))
    return lay


def answer(t, lt, dur):
    lay, d = _layer()
    _place_earth(lay, glow=t)
    k = D.ease(lt / 1.6)
    # 太陽（右上）：まぶしい光の輪と、ざらっとした表面
    sx, sy, sr = 880, 820, 110
    lay.alpha_composite(D.radial((sr * 5, sr * 5), (255, 200, 80, 170), (255, 120, 20, 0), 0.8), (sx - sr * 5 // 2, sy - sr * 5 // 2))
    sun = D.radial((2 * sr, 2 * sr), (255, 250, 210), (255, 150, 40), 1.6)
    tex = D.noise_tex((2 * sr, 2 * sr), (0, 0, 0), amp=10, scale=4, seed=9)
    sa = np.array(sun).astype(float)
    sa[..., :3] = np.clip(sa[..., :3] + (np.array(tex)[..., :1].astype(float) - 128) * 0.5, 0, 255)
    lay.alpha_composite(_disc(Image.fromarray(sa.astype(np.uint8), "RGBA"), sr), (sx - sr, sy - sr))
    d = ImageDraw.Draw(lay)
    D.label(d, (sx, sy + 170), "太陽の表面", 52, (255, 230, 160))
    D.label(d, (C[0] + R * 0.4, C[1] + R * 0.42), f"約{int(6000 * k)}℃", 92, (255, 255, 255), stroke=10, edge=(140, 50, 10))
    return lay


def hole(t, lt, dur):
    lay, d = _layer()
    _place_earth(lay)
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.5)
    # 12km の穴は、半径6400kmの地球だと ほんの点
    depth = R * 12 / 6400
    d.line((C[0], C[1] - R, C[0], C[1] - R + max(2, depth) ), fill=(255, 255, 255), width=6)
    zx, zy = C[0], C[1] - R
    # 拡大の丸
    D.label(d, (C[0], C[1] + R + 70), f"いちばん深い穴 約{12 * k:.0f}km", 64, YEL)
    D.label(d, (C[0], C[1] + R + 150), "中心までは 約6400km", 60)
    D.arrow(d, (zx + 160, zy + 120), (zx + 12, zy + 8), YEL, 14)
    return lay


def quake(t, lt, dur):
    """切り口の中を、地震の波（光る線）が曲がりながら進む"""
    lay, d = _layer()
    _place_earth(lay)
    wave = Image.new("RGBA", (SW, SH))
    w = ImageDraw.Draw(wave)
    a0 = math.radians(8)
    ex, ey = C[0] + R * math.cos(a0), C[1] + R * math.sin(a0)  # 震源（切り口の右端の地表）
    for j, a1 in enumerate((40, 55, 70, 84)):
        a1 = math.radians(a1)
        tx, ty = C[0] + R * math.cos(a1) * 0.98, C[1] + R * math.sin(a1) * 0.98
        mx, my = (ex + tx) / 2, (ey + ty) / 2
        bx, by = C[0] + (mx - C[0]) * (0.55 - 0.05 * j), C[1] + (my - C[1]) * (0.55 - 0.05 * j)  # 内側へふくらむ
        pts = [((1 - u) ** 2 * ex + 2 * (1 - u) * u * bx + u * u * tx, (1 - u) ** 2 * ey + 2 * (1 - u) * u * by + u * u * ty) for u in np.linspace(0, 1, 60)]
        w.line(pts, fill=(255, 255, 255, 70), width=4)
        head = ((lt * 0.6 + j * 0.12) % 1.0) * 59
        i0 = int(head)
        seg = pts[max(0, i0 - 10):i0 + 1]
        if len(seg) > 1:
            w.line(seg, fill=(180, 230, 255, 255), width=10)
    lay.alpha_composite(D.glow(wave, 10))
    d = ImageDraw.Draw(lay)
    for k2 in range(3):
        rr = 18 + 40 * ((lt * 1.5 + k2 / 3) % 1)
        d.ellipse((ex - rr, ey - rr, ex + rr, ey + rr), outline=(255, 90, 70), width=5)
    d.ellipse((ex - 14, ey - 14, ex + 14, ey + 14), fill=RED)
    D.label(d, (C[0], C[1] + R + 110), "地震の波で調べる", 64, YEL)
    return lay


def iron(t, lt, dur):
    lay, d = _layer()
    _place_earth(lay, glow=t)
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.0)
    for i in range(12):  # 外から内へ押す矢印（圧力）
        a = 2 * math.pi * i / 12
        r0, r1 = R * 0.5, R * (0.5 - 0.22 * k)
        D.arrow(d, (C[0] + r0 * math.cos(a), C[1] + r0 * math.sin(a)), (C[0] + r1 * math.cos(a), C[1] + r1 * math.sin(a)), (255, 240, 200), 12)
    D.label(d, (C[0], C[1] + R + 110), "ものすごい圧力で 固体の鉄", 60, YEL)
    return lay


def pressure(t, lt, dur):
    """中心の圧力：数字が 0 → 約360万気圧 と上がり、1cm角の上に大きな重りがのしかかる"""
    lay, d = _layer()
    _place_earth(lay, glow=t)
    lay.alpha_composite(Image.new("RGBA", (SW, SH), (0, 0, 0, 120)))
    k = D.ease(lt / 1.8)
    # 数字（ふちが光る大きな文字）
    num = Image.new("RGBA", (SW, SH))
    D.label(ImageDraw.Draw(num), (540, 1500), f"約{int(360 * k)}万気圧", 130, (255, 240, 200), stroke=12, edge=(150, 60, 10))
    lay.alpha_composite(D.glow(num, 14))
    # 圧力計（ゲージ）
    d = ImageDraw.Draw(lay)
    gx, gy, gr = 540, 1180, 220
    d.arc((gx - gr, gy - gr, gx + gr, gy + gr), 150, 390, fill=(255, 255, 255, 90), width=30)
    d.arc((gx - gr, gy - gr, gx + gr, gy + gr), 150, 150 + 240 * k, fill=(255, 120, 60), width=30)
    a = math.radians(150 + 240 * k)
    d.line((gx, gy, gx + (gr - 50) * math.cos(a), gy + (gr - 50) * math.sin(a)), fill=(255, 255, 255), width=12)
    d.ellipse((gx - 14, gy - 14, gx + 14, gy + 14), fill=(255, 255, 255))
    return lay


def finger(t, lt, dur):
    """1cm角（指先くらい）に 約3700トン。大きな重りが上から落ちてきて、指先の四角にのしかかる"""
    lay, d = _layer()
    k = D.ease(lt / 0.9)
    fy = 1600
    d.rounded_rectangle((490, fy, 590, fy + 70), 14, fill=(255, 210, 160), outline=(255, 255, 255), width=4)
    D.label(d, (540, fy + 140), "1cm²（指先くらい）", 56, (230, 235, 255))
    bot = 900 + (fy - 900) * k  # 重りの下はし
    blk = Image.new("RGBA", (SW, SH))
    b = ImageDraw.Draw(blk)
    tex = D.noise_tex((560, 380), (80, 86, 100), amp=12, scale=6, seed=2)
    m = Image.new("L", (560, 380))
    ImageDraw.Draw(m).polygon([(0, 80), (560, 80), (490, 380), (70, 380)], fill=255)
    ImageDraw.Draw(m).rectangle((200, 0, 360, 80), fill=255)
    tex.putalpha(m)
    blk.alpha_composite(tex, (260, int(bot - 380)))
    D.label(b, (540, bot - 140), "約3700トン", 96, (255, 214, 60), stroke=10, edge=(20, 20, 30))
    lay.alpha_composite(D.shadow(blk, 12, 24, 20, 160))
    if k >= 0.99:
        d = ImageDraw.Draw(lay)
        q = min(1, (lt - 0.9) * 3)
        for i in range(8):
            a = math.pi * (0.05 + 0.13 * i)
            r0, r1 = 60, 60 + 140 * q
            d.line((540 + r0 * math.cos(a) * 2.4, fy + 30 - r0 * math.sin(a) * 0.4, 540 + r1 * math.cos(a) * 2.4, fy + 30 - r1 * math.sin(a) * 0.4),
                   fill=(255, 255, 255), width=7)
    return lay


def end(t, lt, dur):
    lay, d = _layer()
    D.window(lay, EARTH, (540, 1150), 380, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1620), "足の下 6400km は 太陽の表面なみ", 56, YEL)
    D.label(d, (540, SH - 60), "写真: NASA / Apollo 17 / Public domain / Wikimedia Commons", 22, (230, 230, 230), stroke=3)
    return lay


DRAW = {"pressure": pressure, "finger": finger, "hook": hook, "answer": answer, "hole": hole, "quake": quake, "iron": iron, "end": end}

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
    dict(chunks=["その圧力は", "約360万気圧。"], read="その、あつりょくは、やく、さんびゃくろくじゅうまんきあつ。", draw="pressure", sfx=[(1, "ding")]),
    dict(chunks=["指先ほどの広さに", "約3700トンが", "のしかかる", "重さなんだ。"], read="ゆびさきほどの、ひろさに、やく、さんぜんななひゃくトンが、のしかかる、おもさなんだ。",
         draw="finger", sfx=[(1, "boom")]),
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
            "中心の内核は固体の鉄。とても高い圧力のため、熱くても固まっている",
            "中心の圧力は約360万気圧（約364GPa）。1cm²あたり約3700トンの重さがかかるのと同じ"],
    principle=("物は、圧力が高いほど、とけにくくなります。地球の中心には、上にある岩や鉄の重さで、地上の数百万倍の圧力がかかって"
               "いるため、約6000℃でも鉄は固体のままです。その外側の外核は、圧力が少し低いので液体になっています。"
               "地震の波には、液体を通れない種類の波（S波）があり、その波が地球の反対側に届かない場所があることなどから、"
               "地球の中に液体の層があることがわかりました。"),
    sources=[("Anzellini et al. (2013) Melting of Iron at Earth's Inner Core Boundary, Science 340", "https://doi.org/10.1126/science.1233514"),
             ("ESRF「Earth's center is 1000 degrees hotter than previously thought」", "https://www.esrf.fr/news/general/Earth-Center-Hotter"),
             ("JAMSTEC（地球中心の超高圧・超高温の再現実験、364万気圧）", "https://www.jamstec.go.jp/e/about/press_release/archive/2010/20100405.pdf"),
             ("ScienceDaily（2013年4月25日）", "https://sciencedaily.com/releases/2013/04/130425142355.htm"),
             ("Guinness World Records「Deepest penetration into the Earth's crust」", "https://www.guinnessworldrecords.com/world-records/66177-deepest-penetration-into-the-earths-crust")],
    tags=["地球の中心", "内核", "地球の内部", "温度", "太陽", "地震波", "コラ半島", "地学", "科学", "雑学", "ふしぎな科学", "shorts"],
    hashtags=["#科学", "#雑学", "#地学", "#地球", "#shorts"],
    pinned="こんなに熱いのに、なぜ地面の上は熱くないんだろう？考えてコメントしてね！",
    notes=["約6000℃は内核と外核の境界の温度（2013年の実験）。中心そのものの温度は研究で幅がある。",
           "太陽の表面は約5500℃（約5800K）。「ほぼ同じ」と言った。",
           "最深の穴は 12,262m（資料により 12,261m）。",
           "断面図は模式的なイラスト（層の厚さの比はおおまか）。",
           "中心の圧力は JAMSTEC の再現実験の値（364万気圧＝364GPa）。内核の境界は約330GPa。",
           "1cm²に約3700トンは、364GPa×1cm²を重さに直した計算（364×10⁹Pa×10⁻⁴m²÷9.8≒3.7×10⁶kg）。"],
)
