"""ふしぎな科学 マグニチュードが1ちがうと、地震のエネルギーは何倍？

事実の根拠（気象庁）:
- マグニチュードは地震の規模を表す数値。1大きいとエネルギーは約32倍、2大きいと約1,000倍
- 震度は場所ごとのゆれの強さ。マグニチュードは地震1つに値が1つ
- 兵庫県南部地震（1995年）M7.3、東北地方太平洋沖地震（2011年）M9.0（気象庁マグニチュード）
計算（説明欄にも書く）:
- 1増えるとエネルギーは 10^1.5 ＝ 約31.6倍、2増えると 10^3 ＝ 1,000倍
- M9.0 と M7.3 の差は 1.7 → 10^(1.5×1.7) ＝ 10^2.55 ＝ 約355倍（約350倍）
"""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import explain_draw as D  # noqa: E402
import explain_real as R  # noqa: E402

SW, SH = 1080, 1920
SPEAKER = "M"
_H = os.path.dirname(os.path.abspath(__file__))
RELIEF = Image.open(os.path.join(_H, "photos", "relief.jpg")).convert("RGB")
YEL = (255, 214, 60)
CR = "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons"


def _px(lat, lon):
    return 135 + (lon - 125) * 43.1, 132 + (45 - lat) * 51.9


TOHOKU = _px(38.1, 142.86)     # 東北地方太平洋沖地震の震源（2011年、M9.0）
HYOGO = _px(34.6, 135.04)      # 兵庫県南部地震の震源（1995年、M7.3）


def BG():
    return D.sky_bg((14, 24, 44), (6, 8, 18))


def _pin(d, p, col, label, dx=40, dy=0, anchor="lm"):
    x, y = p
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=col, outline=(255, 255, 255), width=4)
    D.label(d, (x + dx, y + dy), label, 46, (255, 255, 255), anchor=anchor)


def hook(t, lt, dur):
    lay, tr = R.map_view(RELIEF, TOHOKU, 1.6, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.9)
    d = ImageDraw.Draw(lay)
    x, y = tr(*TOHOKU)
    ph = (t * 0.9) % 1
    rr = 26 + 80 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 90, 60, int(230 * (1 - ph))), width=6)
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    k = D.ease(lt / 1.2)
    R.num(lay, (540, 790), f"M{9.0 * k:.1f}", 220, "マグニチュード", 160)
    D.label(d, (x - 40, y - 70), "2011年 東北沖", 44, (255, 255, 255), anchor="rm")
    R.credit(lay, CR)
    return lay


def _energy(lay, cx, cy, r, col=(255, 150, 50)):
    """エネルギーの大きさを、面積で表す光る円"""
    s = int(2 * r)
    if s < 6:
        return
    im = D.radial((s, s), (255, 240, 200, 255), col + (255,), 0.8)
    m = Image.new("L", (s, s), 0)
    ImageDraw.Draw(m).ellipse((0, 0, s - 1, s - 1), fill=255)
    out = im.convert("RGBA")
    out.putalpha(m)
    lay.alpha_composite(D.glow(out, 10) if r < 150 else out, (int(cx - s / 2), int(cy - s / 2)))


R7, R8, R9 = 14, 14 * math.sqrt(31.6), 14 * 31.6   # 面積がエネルギーに比例（M7 → M8 は約32倍、M7 → M9 は1,000倍）


def one(t, lt, dur):
    """数字の場面：1大きくなると約32倍"""
    lay = Image.new("RGBA", (SW, SH))
    k = D.ease(lt / 1.4)
    cy = 1400
    _energy(lay, 300, cy, R7 + 1)
    _energy(lay, 720, cy, R7 + (R8 - R7) * k)
    d = ImageDraw.Draw(lay)
    D.label(d, (300, cy + 140), "M7", 56, (255, 255, 255))
    D.label(d, (720, cy + 140), "M8", 56, (255, 255, 255))
    R.num(lay, (540, 800), f"約{int(32 * k)}倍", 230)
    D.label(d, (540, 1760), "円の面積が、エネルギーの大きさ", 40, (230, 235, 245))
    return lay


def two(t, lt, dur):
    """数字の場面：2大きくなると約1,000倍"""
    lay = Image.new("RGBA", (SW, SH))
    k = D.ease(lt / 1.8)
    cy = 1380
    _energy(lay, 140, cy, R7 + 1)
    _energy(lay, 540, cy + 40, R7 + (R9 - R7) * k)
    d = ImageDraw.Draw(lay)
    D.label(d, (140, cy + 110), "M7", 50, (255, 255, 255))
    D.label(d, (540, 1790), "M9", 56, (255, 255, 255)) if k > 0.9 else None
    R.num(lay, (540, 800), f"約{int(1000 * k):,}倍", 230)
    return lay


def why(t, lt, dur):
    """しくみ：1増えると 10の1.5乗＝約32倍、2増えると 10の3乗＝1,000倍"""
    lay = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.2)
    rows = [("1", "10の1.5乗", "約32倍", 1130), ("2", "10の3乗", "1,000倍", 1380)]
    for i, (n, f, v, y) in enumerate(rows):
        a = D.ease((lt - 0.4 * i) / 0.8)
        if a <= 0:
            continue
        d.rounded_rectangle((90, y - 90, 990, y + 90), 30, fill=(255, 255, 255, int(40 * a)))
        D.label(d, (130, y), f"M +{n}", 62, (255, 240, 200), anchor="lm")
        D.label(d, (480, y), f, 52, (230, 235, 245), anchor="lm")
        D.label(d, (950, y), v, 66, YEL, anchor="rm")
    return lay


def compare(t, lt, dur):
    """実際の地震：兵庫県南部地震（M7.3）と東北地方太平洋沖地震（M9.0）。差は約350倍"""
    lay, tr = R.map_view(RELIEF, _px(36.5, 139), 1.15, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.3)
    d = ImageDraw.Draw(lay)
    _pin(d, tr(*HYOGO), (80, 170, 255), "1995年 M7.3", -30, 50, "rm")
    _pin(d, tr(*TOHOKU), (255, 70, 50), "2011年 M9.0", -30, -50, "rm")
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 790), f"約{int(350 * k)}倍", 200, "エネルギーの差", 150)
    R.credit(lay, CR)
    return lay


def fin(t, lt, dur):
    lay, tr = R.map_view(RELIEF, _px(35.5, 137.5), 0.95, cy=1180, h=1100, lt=lt, dur=dur, zoom_to=1.1)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1790), "マグニチュード＝地震の大きさ　震度＝その場所のゆれ", 36, YEL)
    R.credit(lay, CR)
    return lay


def kind(t, lt, dur):
    """マグニチュード（1つ）と震度（場所ごと）のちがい"""
    lay, tr = R.map_view(RELIEF, _px(36.5, 139), 1.15, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.25)
    d = ImageDraw.Draw(lay)
    x, y = tr(*TOHOKU)
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (x - 30, y - 60), "M9.0（1つだけ）", 48, (255, 255, 255), anchor="rm")
    for name, ll, col in [("仙台", (38.27, 140.87), (255, 150, 60)), ("東京", (35.68, 139.77), (255, 214, 60)), ("大阪", (34.69, 135.5), (140, 210, 140))]:
        a = D.ease((lt - 0.6) / 0.8)
        if a <= 0:
            break
        px, py = tr(*_px(*ll))
        d.ellipse((px - 11, py - 11, px + 11, py + 11), fill=col, outline=(255, 255, 255), width=3)
        D.label(d, (px + 24, py), name, 40, (255, 255, 255), anchor="lm")
    D.label(d, (540, 800), "震度は場所ごとにちがう", 64, YEL)
    R.credit(lay, CR)
    return lay


DRAW = {"kind": kind, "hook": hook, "one": one, "two": two, "why": why, "compare": compare, "fin": fin}

SCENES = [
    dict(chunks=["マグニチュードは、", "地震の大きさを", "表す数字。"], read="マグニチュードは、じしんの、おおきさを、あらわす、すうじ。", draw="hook", sfx=[(2, "ding")]),
    dict(chunks=["1大きくなると、", "エネルギーは", "約32倍。"], read="いち、おおきくなると、エネルギーは、やく、さんじゅうにばい。", draw="one", sfx=[(2, "ding")]),
    dict(chunks=["2大きくなると、", "約1,000倍。"], read="に、おおきくなると、やく、せんばい。", draw="two", sfx=[(1, "ding")]),
    dict(chunks=["数字が1増えると、", "10の1.5乗倍になる。"], read="すうじが、いち、ふえると、じゅうの、いちてんごじょうばいに、なる。", draw="why"),
    dict(chunks=["1995年はM7.3、", "2011年はM9.0。", "差は約350倍。"], read="せんきゅうひゃくきゅうじゅうごねんは、エムななてんさん、にせんじゅういちねんは、エムきゅうてんぜろ。さは、やく、さんびゃくごじゅうばい。", draw="compare", sfx=[(2, "ding")]),
    dict(chunks=["マグニチュードは", "地震1つに1つ。", "場所ごとは震度。"], read="マグニチュードは、じしん、ひとつに、ひとつ。ばしょで、かわるのは、しんど。", draw="kind"),
    dict(chunks=["ゆれの強さは震度。", "地震への備えは、", "日ごろから。"], read="ゆれの、つよさは、しんど。じしんへの、そなえは、ひごろから。", draw="fin"),
]

THUMB = dict(photo="photos/relief.jpg", focus=0.45, dark=0.2, top=["マグニチュードが"], big=["1ちがうと", "エネルギーは約32倍"],
             bottom=["2ちがうと約1,000倍"], credit="地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons")

PHOTOS = [dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")]

META = dict(
    title="マグニチュードが1ちがうと、エネルギーは約32倍｜しくみと計算 #shorts #科学 #地学",
    alt_titles=["マグニチュードと震度のちがい #shorts #科学", "マグニチュード2のちがいは約1,000倍 #shorts #地学"],
    lead="マグニチュードは地震そのものの大きさを表す数字で、1大きくなるとエネルギーは約32倍、2大きくなると約1,000倍になります。",
    points=["マグニチュードが1大きいと、地震のエネルギーは約32倍。2大きいと約1,000倍（気象庁）",
            "数字が1増えるとエネルギーは10の1.5乗（約31.6）倍になる。2増えると10の3乗＝1,000倍",
            "兵庫県南部地震（1995年）はM7.3、東北地方太平洋沖地震（2011年）はM9.0。差1.7 → 10の2.55乗＝約355倍（約350倍）",
            "震度は「その場所のゆれの強さ」、マグニチュードは「地震そのものの大きさ」で、地震1つにマグニチュードは1つ",
            "備えは日ごろから。住んでいる場所の揺れやすさは、自治体のハザードマップで確認できる"],
    principle=("地震の大きさは、断層がずれて放出されたエネルギーで測ります。エネルギーは幅がとても広いため、桁のちがいを数字の差で表せるように、"
               "マグニチュードは対数（10のべき乗）の形になっています。マグニチュードが1増えるとエネルギーは10の1.5乗（約32倍）、"
               "2増えると10の3乗（1,000倍）になります。"),
    sources=[("気象庁「マグニチュードについて」（防災情報の解説・地震）", "https://www.data.jma.go.jp/nagoya/shosai/info/mini-jishin/magunitude.html"),
             ("気象庁「地震情報等に用いるマグニチュードについて」", "https://www.jma.go.jp/jma/kishou/know/jishin/joho/info_magnitude.html"),
             ("気象庁 仙台管区気象台「地震の大きさ（教育資料）」", "https://www.data.jma.go.jp/sendai/knowledge/kyouiku/eqvol/i_m.pdf"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")],
    tags=["マグニチュード", "震度", "地震", "エネルギー", "対数", "防災", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#防災", "#shorts"],
    pinned="お住まいの地域の揺れやすさは、自治体のハザードマップで確認できます。一度見ておきましょう。",
    notes=["「1で約32倍・2で約1,000倍」は気象庁の説明（検索結果の抜粋で確認）。気象庁ページ本体は、この環境では直接開けなかった。",
           "兵庫県南部地震M7.3・東北地方太平洋沖地震M9.0は広く知られた値（気象庁マグニチュード）だが、気象庁の該当ページ本体は確認していない。",
           "「約350倍」は 10^(1.5×1.7)＝約355倍 の自分の計算。気象庁が公表した比較ではない。",
           "円の面積がエネルギーに比例するように描いている（M7→M8は面積が約32倍）。地震の「震源域の広さ」ではない。",
           "震源の印は、震源の緯度経度から地形図に位置を計算して置いた。災害の話なので、落ち着いた言葉で防災の一言で締めた。"],
)
