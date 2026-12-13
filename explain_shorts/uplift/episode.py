"""ふしぎな科学 日本の山は、今も高くなっている？（南アルプスの隆起）

事実の根拠（国土交通省の資料。検索結果の抜粋で確認。資料本体は環境の都合で開けず）:
- 南アルプスの隆起は年3〜4mm。日本の山岳地帯の中で最も速い
- 約100万年前、東と西からの地殻変動で、海底から押し上げられた
- 国土地理院の別の調査では、最大でも約4mm/年程度（JR東海資料が引用）
計算（説明欄にも書く）:
- 年3.5mm × 100万年 ＝ 3,500m（削られないと仮定した単純計算）
- 1円玉の厚さ 1.5mm（造幣局の規格）→ 3〜4mmは約2〜3枚ぶん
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
_P = lambda n: Image.open(os.path.join(_H, "photos", n)).convert("RGB")  # noqa: E731
ALPS, RELIEF = _P("alps.jpg"), _P("relief.jpg")
YEL = (255, 214, 60)
CR_A = "写真: Alpsdake / CC0 / Wikimedia Commons（山名の文字入り）"
CR_M = "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons"


def _px(lat, lon):
    return 135 + (lon - 125) * 43.1, 132 + (45 - lat) * 51.9


MA = _px(35.7, 138.2)   # 南アルプス（赤石山脈）付近


def BG():
    return D.sky_bg((18, 34, 60), (8, 12, 24))


def hook(t, lt, dur):
    lay = R.photo(ALPS, lt, dur, cy=1230, z0=1.35, z1=1.6, h_max=1000, focus=0.5)
    R.credit(lay, CR_A)
    return lay


def where(t, lt, dur):
    lay, tr = R.map_view(RELIEF, MA, 1.8, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=2.1)
    d = ImageDraw.Draw(lay)
    x, y = tr(*MA)
    ph = (t * 0.9) % 1
    rr = 24 + 70 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 214, 60, int(230 * (1 - ph))), width=6)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (x + 40, y), "南アルプス", 54, (255, 255, 255), anchor="lm")
    R.credit(lay, CR_M)
    return lay


def rate(t, lt, dur):
    lay, tr = R.map_view(RELIEF, MA, 2.1, cy=1250, h=1000, lt=lt, dur=dur)
    d = ImageDraw.Draw(lay)
    x, y = tr(*MA)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 790), f"年{3 * k:.0f}〜{4 * k:.0f}mm", 190, "高くなっている", 140)
    R.credit(lay, CR_M)
    return lay


def coin(t, lt, dur):
    """身近な置きかえ：1円玉（厚さ1.5mm）2〜3枚ぶん"""
    lay = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.2)
    n = 1 + int(2 * k)
    for i in range(n):
        y = 1500 - i * 36
        d.rounded_rectangle((300, y - 18, 780, y + 18), 18, fill=(205, 210, 220, 255), outline=(120, 125, 135, 255), width=4)
    D.label(d, (540, 1640), "1円玉（厚さ1.5mm）", 46, (230, 235, 245))
    R.num(lay, (540, 800), "2〜3枚ぶん", 200, "1年で増える高さ", 150)
    return lay


def million(t, lt, dur):
    lay = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 2.0)
    h = 3500 * k
    R.num(lay, (540, 790), f"約{int(round(h, -1)):,}m", 220, "（削られないとしたら）", 160)
    base = 1760
    top = base - 700 * k
    d.polygon([(190, base), (540, top), (890, base)], fill=(110, 120, 135, 255), outline=(235, 240, 250, 255))
    D.label(d, (540, 1820), "100万年", 48, (255, 255, 255))
    return lay


def push(t, lt, dur):
    lay, tr = R.map_view(RELIEF, MA, 1.6, cy=1250, h=1000, lt=lt, dur=dur)
    d = ImageDraw.Draw(lay)
    x, y = tr(*MA)
    k = D.ease(lt / 1.4)
    D.arrow(d, (x - 330 * k - 20, y), (x - 70, y), YEL, 18)
    D.arrow(d, (x + 330 * k + 20, y), (x + 70, y), YEL, 18)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (540, 830), "東西から押されて持ち上がる", 56, YEL)
    R.credit(lay, CR_M)
    return lay


def erode(t, lt, dur):
    lay = R.photo(ALPS, lt, dur, cy=1230, z0=1.12, z1=1.0, h_max=1000, focus=0.5)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1790), "同時に、雨や雪、川が山を削っている", 46, YEL)
    R.credit(lay, CR_A)
    return lay


def measure(t, lt, dur):
    lay = R.photo(ALPS, lt, dur, cy=1230, z0=1.2, z1=1.0, h_max=1000, focus=0.5)
    D.label(ImageDraw.Draw(lay), (540, 1790), "測量で、わずかな高さの変化を調べる", 46, YEL)
    R.credit(lay, CR_A)
    return lay


def balance(t, lt, dur):
    lay, tr = R.map_view(RELIEF, MA, 1.9, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.5)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 830), "山の高さ ＝ 隆起 − 侵食", 66, YEL)
    R.credit(lay, CR_M)
    return lay


DRAW = {"measure": measure, "balance": balance, "hook": hook, "where": where, "rate": rate, "coin": coin, "million": million, "push": push, "erode": erode}

SCENES = [
    dict(chunks=["日本の山は、", "今も高くなって", "いる？", "南アルプスの話。"], read="にほんの、やまは、いまも、たかく、なって、いる。みなみアルプスの、はなし。", draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["南アルプスは", "日本の山で、", "上がり方が最速。"], read="みなみアルプスは、にほんの、やまで、あがりかたが、さいそく。", draw="where"),
    dict(chunks=["1年に", "約3〜4mm", "高くなる。"], read="いちねんに、やく、さんから、よんミリ、たかく、なる。", draw="rate", sfx=[(2, "ding")]),
    dict(chunks=["1円玉", "2〜3枚ぶん", "の高さ。"], read="いちえんだま、にから、さんまい、ぶんの、たかさ。", draw="coin"),
    dict(chunks=["測量で、わずかな", "変化を調べている。"], read="そくりょうで、わずかな、へんかを、しらべて、いる。", draw="measure"),
    dict(chunks=["100万年続けば、", "約3,500m。"], read="ひゃくまんねん、つづけば、やく、さんぜんごひゃくメートル。", draw="million", sfx=[(1, "ding")]),
    dict(chunks=["東西から押されて、", "地面が", "持ち上がる。"], read="とうざいから、おされて、じめんが、もちあがる。", draw="push"),
    dict(chunks=["同時に、雨や雪、", "川が", "削っている。"], read="どうじに、あめや、ゆき、かわが、けずって、いる。", draw="erode"),
    dict(chunks=["山の高さは、", "隆起と侵食の", "差し引きで決まる。", "どちらもゆっくり。"], read="やまの、たかさは、りゅうきと、しんしょくの、さしひきで、きまる。どちらも、ゆっくり。", draw="balance"),
]

THUMB = dict(photo="photos/alps.jpg", focus=0.5, dark=0.25, top=["日本の山は"], big=["今も", "高くなっている"],
             bottom=["南アルプスは年3〜4mm"], credit="写真: Alpsdake / CC0 / Wikimedia Commons")

PHOTOS = [dict(artist="Alpsdake", license="CC0", page="https://commons.wikimedia.org/wiki/File:Akaishi_Mountains_and_Ina_Valley_from_Mount_Ena_2010-12-12.JPG"),
          dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")]

META = dict(
    title="日本の山は今も高くなっている？南アルプスは年3〜4mm #shorts #科学 #地学",
    alt_titles=["山が高くなるしくみ（隆起と侵食） #shorts #地学", "南アルプスの隆起はなぜ速い？ #shorts #科学"],
    lead="南アルプスは、年に約3〜4mmの速さで隆起している（日本の山岳で最も速い）とされます。1円玉2〜3枚ぶんです。",
    points=["南アルプスの隆起は年3〜4mm。日本の山岳地帯で最も速い（国土交通省の資料）",
            "約100万年前、東と西からの地殻変動で、海底から押し上げられた（同）",
            "1年で3〜4mmは、1円玉（厚さ1.5mm）2〜3枚ぶん",
            "年3.5mmが100万年続くと約3,500m。ただし実際は雨・雪・川の侵食で削られるので、そのまま高くはならない"],
    principle=("山の高さは、「押し上げる力（隆起）」と「削る力（侵食）」の差し引きで決まります。南アルプスは、"
               "東西から地殻が押される力で持ち上がっていますが、同時に雨・雪・川や氷が山を削っています。"
               "どちらもゆっくりですが、何十万年、何百万年と続くと、大きな山の形ができます。"),
    sources=[("国土交通省「南アルプスの地形と地質」", "https://www.mlit.go.jp/tagengo-db/common/001925663.docx"),
             ("国土交通省 南アルプスの資料", "https://www.mlit.go.jp/tagengo-db/common/001927666.pdf"),
             ("国土地理院「日本アルプスでのGNSS観測」", "https://www.gsi.go.jp/chikakuhendo/chikakuhendo61000.html"),
             ("国土地理院 時報「北アルプス穂高連峰の隆起に関する測地学的検証」", "https://www.gsi.go.jp/REPORT/JIHO/vol124-abst-14.html"),
             ("写真: Alpsdake / CC0（Akaishi Mountains and Ina Valley from Mount Ena）", "https://commons.wikimedia.org/wiki/File:Akaishi_Mountains_and_Ina_Valley_from_Mount_Ena_2010-12-12.JPG"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")],
    tags=["南アルプス", "隆起", "侵食", "日本アルプス", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#南アルプス", "#shorts"],
    pinned="山の高さは「持ち上がる力」と「削る力」の差し引き。次に山を見るときに思い出してみてください。",
    notes=["「年3〜4mm」「日本の山岳で最速」は国土交通省の資料の記述（検索結果の抜粋で確認）。資料本体は、この環境から開けなかった。",
           "JR東海の資料が引くデータでは最大で約4mm/年。測量法や期間で値は変わるため「約3〜4mm」と幅を持たせた。",
           "北アルプス（穂高岳）の測量は、値にばらつきがあるため使っていない（国土地理院の資料も確定値とは言っていない）。",
           "「約3,500m」は 3.5mm×100万年 の単純計算で、侵食を無視した仮定。画面にも「削られないとしたら」と書いた。",
           "写真は、南アルプス（赤石山脈）を伊那谷側から見たもの。写真内の山名は英語表記。1円玉の厚さ1.5mmは造幣局の規格値。"],
)
