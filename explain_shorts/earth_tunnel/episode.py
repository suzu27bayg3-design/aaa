"""ふしぎな科学 地球をつらぬく穴に飛びこむと、反対側まで何分？

事実の根拠（Klotz, Am. J. Phys. 83, 231 (2015) "The Gravity Tunnel in a Non-Uniform Earth"）:
- 地震波から求めた実際の地球の密度（PREM）では、中心を通る穴を落ちて反対側に着くまで 38分11秒
- 密度が一様な地球と仮定した昔からの計算では 42分12秒
- 中心を通るときの速さは秒速約8km
- 空気抵抗なし・真空・地球は回転しない、という理想の条件
計算（説明欄にも書く）:
- 秒速8km × 3600 ＝ 時速約28,800km（約2.9万km）
- 東京〜大阪は直線で約400km → 400÷8 ＝ 約50秒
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
YEL = (255, 214, 60)
C, R = (540, 1480), 320


def BG():
    return D.space_bg()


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


def _earth(d, hole=True):
    d.ellipse((C[0] - R, C[1] - R, C[0] + R, C[1] + R), fill=(70, 110, 190))
    d.ellipse((C[0] - R * 0.55, C[1] - R * 0.55, C[0] + R * 0.55, C[1] + R * 0.55), fill=(230, 140, 60))
    d.ellipse((C[0] - R * 0.2, C[1] - R * 0.2, C[0] + R * 0.2, C[1] + R * 0.2), fill=(255, 210, 120))
    if hole:
        d.line((C[0], C[1] - R, C[0], C[1] + R), fill=(10, 10, 14), width=14)


def _dot(d, p, trail=True):
    """p=0〜1：上→下。単振動（上端で止まり、中心で最速）"""
    y = C[1] - R * math.cos(math.pi * p)
    if trail:
        v = abs(math.sin(math.pi * p))
        for i in range(8):
            yy = y - (R * 0.08 * i * v) * (1 if p < 0.5 else -1) * -1
            d.ellipse((C[0] - 26 + i, yy - 26 + i, C[0] + 26 - i, yy + 26 - i), fill=(255, 255, 255, int(60 * v * (1 - i / 8))))
    d.ellipse((C[0] - 30, y - 30, C[0] + 30, y + 30), fill=(255, 90, 70), outline=(255, 255, 255), width=5)


def hook(t, lt, dur):
    lay, d = _layer()
    k = D.ease(lt / 1.3)
    _num(lay, (540, 800), f"{int(round(38 * k))}", 330, "分", 200)
    d = ImageDraw.Draw(lay)
    _earth(d)
    _dot(d, min(1.0, lt / dur), False)
    return lay


def _fall(p0, p1, label, color=YEL):
    def draw(t, lt, dur):
        lay, d = _layer()
        _earth(d)
        p = p0 + (p1 - p0) * D.ease(min(1.0, lt / max(0.1, dur - 0.2)))
        _dot(d, p)
        D.label(d, (540, 1020), label, 60, color)
        return lay
    return draw


def speed(t, lt, dur):
    """数字の場面：中心で秒速約8km"""
    lay, d = _layer()
    k = D.ease(lt / 1.6)
    D.meter(lay, (540, 1050), 320, 0.8 * k, f"{8 * k:.0f}", "km/秒", (255, 120, 60))
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1500), f"時速 約{int(2.9 * k * 10) / 10}万km", 64, YEL)
    D.label(d, (540, 1600), "東京〜大阪を 約50秒", 54, (230, 240, 255))
    return lay


def grav(t, lt, dur):
    """数字の場面：重力は深くなっても弱まらない（地表9.8→深さ約2,900kmで10.7 m/s²）"""
    lay, d = _layer()
    k = D.ease(lt / 1.5)
    base, top = 1750, 960
    for x, v, name, col in ((300, 9.82, "地表", (90, 175, 255)), (760, 10.68, "深さ約2,900km", (255, 150, 60))):
        h = (base - top) * (v / 12) * k
        d.rounded_rectangle((x - 110, base - h, x + 110, base), 18, fill=col)
        D.label(d, (x, base - h - 70), f"{v * k:.1f}", 90, (255, 240, 200), stroke=10, edge=(150, 60, 10))
        D.label(d, (x, base + 50), name, 44, (230, 240, 255))
    D.label(d, (540, 900), "重力（m/秒²）", 50, YEL)
    return lay


def cmp38(t, lt, dur):
    """数字の場面：一様な地球の42分 vs 実際の地球の38分"""
    lay, d = _layer()
    k = D.ease(lt / 1.4)
    for y, v, name, col in ((1200, 42.2, "密度が一様な地球（昔の計算）", (160, 170, 200)), (1560, 38.2, "実際の地球（地震波のデータ）", (255, 150, 60))):
        w = 820 * (v / 45) * k
        d.rounded_rectangle((100, y, 100 + w, y + 110), 20, fill=col)
        D.label(d, (100, y - 55), name, 44, (230, 240, 255), anchor="lm")
        D.label(d, (100 + w - 20, y + 55), f"{v * k:.0f}分", 70, (255, 255, 255), anchor="rm", stroke=8)
    return lay


def real(t, lt, dur):
    """現実：人が掘れたのは深さ12kmまで"""
    lay, d = _layer()
    d.ellipse((C[0] - R, C[1] - R, C[0] + R, C[1] + R), fill=(70, 110, 190))
    d.ellipse((C[0] - R * 0.55, C[1] - R * 0.55, C[0] + R * 0.55, C[1] + R * 0.55), fill=(230, 140, 60))
    d.ellipse((C[0] - R * 0.2, C[1] - R * 0.2, C[0] + R * 0.2, C[1] + R * 0.2), fill=(255, 210, 120))
    k = D.ease(lt / 1.2)
    d.rectangle((C[0] - 5, C[1] - R, C[0] + 5, C[1] - R + 12 * k), fill=(255, 70, 60))
    D.label(d, (540, 900), "12km", 200, (255, 240, 200), stroke=14, edge=(150, 60, 10))
    D.label(d, (540, 1040), "人が掘れた最深（半径6,371kmのうち）", 46, YEL)
    return lay


def end(t, lt, dur):
    lay, d = _layer()
    D.window(lay, EARTH, (540, 1150), 340, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1560), "空気がない真空の穴・地球は回らない、という理想の話", 38, YEL)
    D.label(d, (540, SH - 60), "写真: NASA / Apollo 17 / パブリックドメイン / Wikimedia Commons", 24, (230, 230, 230), stroke=3)
    return lay


DRAW = {"grav": grav, "cmp38": cmp38, "real": real, "hook": hook, "fall1": _fall(0.0, 0.5, "落ちるほど 速くなる"), "speed": speed,
        "fall2": _fall(0.5, 0.85, "中心を過ぎると 遅くなる"), "fall3": _fall(0.85, 1.0, "反対側で ぴたっと止まる"), "end": end}

SCENES = [
    dict(chunks=["地球をつらぬく穴に", "落ちると、", "反対側まで", "約38分。"],
         read="ちきゅうを、つらぬく、あなに、おちると、はんたいがわまで、やく、さんじゅうはっぷん。", draw="hook", sfx=[(3, "ding")]),
    dict(chunks=["落ちるほど", "どんどん", "速くなる。"], read="おちるほど、どんどん、はやくなる。", draw="fall1", sfx=[(2, "rise")]),
    dict(chunks=["中心では", "秒速約8キロ。", "東京から大阪まで", "約50秒の速さ。"],
         read="ちゅうしんでは、びょうそく、やく、はっキロ。とうきょうから、おおさかまで、やく、ごじゅうびょうの、はやさ。",
         draw="speed", sfx=[(1, "ding"), (3, "ding")]),
    dict(chunks=["中心を過ぎると、", "今度は", "遅くなる。"], read="ちゅうしんを、すぎると、こんどは、おそくなる。", draw="fall2"),
    dict(chunks=["反対側に着くと、", "ぴたっと", "止まる。"], read="はんたいがわに、つくと、ぴたっと、とまる。", draw="fall3", sfx=[(2, "pop")]),
    dict(chunks=["実は、", "地下へ入っても", "重力は弱まらず、", "むしろ少し強くなる。"],
         read="じつは、ちかへ、はいっても、じゅうりょくは、よわまらず、むしろ、すこし、つよくなる。", draw="grav", sfx=[(3, "ding")]),
    dict(chunks=["だから、", "昔の計算の", "約42分より", "速くなる。"], read="だから、むかしの、けいさんの、やく、よんじゅうにふんより、はやくなる。", draw="cmp38", sfx=[(3, "ding")]),
    dict(chunks=["でも現実に", "人が掘れたのは、", "深さ12キロまで。"], read="でも、げんじつに、ひとが、ほれたのは、ふかさ、じゅうにキロまで。", draw="real"),
    dict(chunks=["空気がなく、", "地球も回らない", "理想の話だよ。"], read="くうきが、なく、ちきゅうも、まわらない、りそうの、はなしだよ。", draw="end"),
]

THUMB = dict(photo="photos/earth.jpg", dark=0.2, top=["地球をつらぬく穴に落ちると"], big=["反対側まで", "約38分"],
             bottom=["中心では秒速約8km"], credit="写真: NASA / Apollo 17 / パブリックドメイン / Wikimedia Commons")

PHOTOS = [dict(artist="NASA/Apollo 17 crew", license="Public domain",
               page="https://commons.wikimedia.org/wiki/File:The_Earth_seen_from_Apollo_17.jpg")]

META = dict(
    title="地球をつらぬく穴に落ちると、反対側まで約38分｜中心では秒速8km #shorts #科学 #地学",
    alt_titles=["地球の裏側まで落ちると何分？ #shorts #科学", "地球トンネルを落ちるとどうなる？ #shorts #地学"],
    lead="地球の中心を通る穴に落ちると、反対側まで約38分。中心では秒速約8kmにもなります。",
    points=["実際の地球の密度（地震波から求めたPREMモデル）で計算すると、反対側までの時間は38分11秒（Klotz 2015）",
            "密度が一様な地球と仮定した昔からの計算では約42分",
            "中心を通るときの速さは秒速約8km（時速約2.9万km）。東京〜大阪（直線で約400km）を約50秒で進む速さ",
            "深くなっても重力は弱まらない。PREMでは地表が約9.8m/s²、深さ約2,900km（核との境）で約10.7m/s²。中心ほど密度が高いので、一様な地球より速く落ちる",
            "現実に人が掘れた最深は約12km（コラ半島）で、地球の半径6,371kmのごく一部",
            "空気抵抗がなく、穴は真空で、地球は回転しない、という理想の条件での話"],
    principle=("穴の中の物体は、地球の中心に向かって引かれます。落ちるにつれて速くなり、中心で最速になります。"
               "中心を過ぎると、今度は中心へ引き戻されて遅くなり、反対側の入口でちょうど止まります。"
               "これは、ばねにつないだおもりや振り子の「単振動」と同じ動きで、行って戻るまでを繰り返します。"
               "実際の地球は、中心ほど密度が高く、一様ではありません。地震波から求めた密度で計算すると、片道は約38分になります。"),
    sources=[("PREMモデルの重力（地表9.82・核との境10.68 m/s²）A&A 論文の表", "https://www.aanda.org/articles/aa/full_html/2022/05/aa42781-21/T1.html"),
             ("PREMの重力・密度の分布（arXiv）", "https://arxiv.org/pdf/2203.01065"),
             ("Klotz「The Gravity Tunnel in a Non-Uniform Earth」（Am. J. Phys. 2015、arXiv）", "https://arxiv.org/abs/1308.1342"),
             ("Phys.org「New way to calculate how long it would take to fall through a hole in the Earth」", "https://phys.org/news/2015-03-fall-hole-earth.amp"),
             ("Live Science「How Long Would It Take to Fall Through the Earth?」", "https://www.livescience.com/50312-how-long-to-fall-through-earth.html"),
             ("写真: The Earth seen from Apollo 17.jpg / NASA / パブリックドメイン", "https://commons.wikimedia.org/wiki/File:The_Earth_seen_from_Apollo_17.jpg")],
    tags=["地球", "重力", "トンネル", "地球の裏側", "単振動", "地学", "科学", "雑学", "ふしぎな科学", "shorts"],
    hashtags=["#科学", "#地学", "#雑学", "#shorts"],
    pinned="じゃあ、日本の真裏はどこの国か知ってる？答えがわかる人はコメントで！",
    notes=["重力の値は PREM（標準地球モデル）の表による。重力は核との境（深さ約2,900km）まで増え、そこから中心へ向かって0まで減る。",
           "往復（1周期）は約76分（片道38分×2）。動画では言っていない。",
           "38分11秒・42分12秒・中心で秒速約8kmは Klotz 2015（arXiv版）の値。",
           "実際には、地球の内部は高温・高圧で、穴を掘ること自体ができない。動画では理想の条件の話だと言っている。",
           "計算：8km/秒×3600＝28,800km/時（約2.9万km）。東京〜大阪は直線で約400kmとして 400÷8＝50秒。",
           "地球の中心を通らない弦の場合は、時間が42分と38分の間で変わる（Klotz）。動画では扱っていない。"],
)
