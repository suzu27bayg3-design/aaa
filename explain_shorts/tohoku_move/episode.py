"""ふしぎな科学 2011年の地震で、陸の地面はどれだけ動いた？（地殻変動）

事実の根拠（国土地理院。検索結果の抜粋で確認。ページ本体は環境の都合で開けず）:
- 牡鹿半島で水平方向に5mを超える地殻変動、1mを超える沈降が観測された（2021年・2022年の解説）
- 2011年3月の発表値（電子基準点「牡鹿」）：東南東へ約5.3m、約1.2m沈下
- 2011年10月の測量成果改定では、上下の最大が石巻市鮎川浜「牡鹿」の1.14m沈降、水平の最大は女川町の三角点で5.85m
計算:
- 動画では、いずれの資料とも矛盾しない「5mを超える」「1mを超える」と言う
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
OSHIKA, RELIEF = _P("oshika.jpg"), _P("relief.jpg")
YEL = (255, 214, 60)
CR_S = "画像: NASA SRTM / パブリックドメイン / Wikimedia Commons"
CR_M = "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons"


def _px(lat, lon):
    return 135 + (lon - 125) * 43.1, 132 + (45 - lat) * 51.9


OSK = _px(38.3, 141.5)    # 牡鹿半島


def BG():
    return D.sky_bg((18, 34, 60), (8, 12, 24))


def hook(t, lt, dur):
    lay = R.photo(OSHIKA, lt, dur, cy=1230, z0=1.0, z1=1.12, h_max=1100, focus=0.5)
    R.credit(lay, CR_S)
    return lay


def where(t, lt, dur):
    lay, tr = R.map_view(RELIEF, OSK, 2.2, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=2.6)
    d = ImageDraw.Draw(lay)
    x, y = tr(*OSK)
    ph = (t * 0.9) % 1
    rr = 24 + 60 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 214, 60, int(230 * (1 - ph))), width=6)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (x - 40, y - 50), "牡鹿半島（宮城県）", 52, (255, 255, 255), anchor="rm")
    R.credit(lay, CR_M)
    return lay


def east(t, lt, dur):
    lay, tr = R.map_view(RELIEF, OSK, 2.2, cy=1250, h=1000, lt=lt, dur=dur)
    d = ImageDraw.Draw(lay)
    x, y = tr(*OSK)
    k = D.ease(lt / 1.4)
    D.arrow(d, (x, y), (x + 230 * k, y + 90 * k), (255, 90, 60), 18)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    R.num(lay, (540, 790), f"{round(5.0 * k, 1):g}m超", 210, "東南東へ動いた", 150)
    R.credit(lay, CR_M)
    return lay


def tatami(t, lt, dur):
    """身近な置きかえ：畳（長い辺 約1.8m）で約3枚ぶん"""
    lay = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.2)
    n = 1 + int(2 * k)
    for i in range(n):
        x = 90 + i * 300
        d.rectangle((x, 1380, x + 290, 1520), fill=(190, 200, 120, 255), outline=(90, 100, 50, 255), width=5)
    D.label(d, (540, 1620), "畳（長いほうの辺 約1.8m）", 46, (230, 235, 245))
    R.num(lay, (540, 800), "畳 約3枚ぶん", 140, "5mの長さ", 120)
    return lay


def down(t, lt, dur):
    lay = R.photo(OSHIKA, lt, dur, cy=1230, z0=1.12, z1=1.0, h_max=1100, focus=0.5)
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.2)
    D.arrow(d, (540, 900), (540, 900 + 160 * k), (255, 90, 60), 22)
    R.num(lay, (540, 700), f"{round(1.0 * k, 1):g}m超", 200, "沈んだ", 150)
    R.credit(lay, CR_S)
    return lay


def how(t, lt, dur):
    lay, tr = R.map_view(RELIEF, _px(37, 138), 1.1, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.0)
    d = ImageDraw.Draw(lay)
    import random
    rnd = random.Random(7)
    for i in range(70):
        la, lo = rnd.uniform(31.5, 43), rnd.uniform(129.5, 144)
        x, y = tr(*_px(la, lo))
        if 0 < x < SW:
            a = D.ease((lt - i * 0.02) / 0.6)
            if a > 0:
                d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 214, 60, int(255 * a)))
    D.label(d, (540, 830), "全国の電子基準点が、位置を測り続ける", 50, YEL)
    R.credit(lay, CR_M)
    return lay


def fin(t, lt, dur):
    lay, tr = R.map_view(RELIEF, _px(37, 139.5), 0.95, cy=1250, h=1050, lt=lt, dur=dur, zoom_to=1.1)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 830), "備えは、日ごろから", 64, YEL)
    R.credit(lay, CR_M)
    return lay


def why(t, lt, dur):
    lay, tr = R.map_view(RELIEF, _px(38, 141), 1.5, cy=1250, h=1000, lt=lt, dur=dur)
    d = ImageDraw.Draw(lay)
    x, y = tr(*OSK)
    k = D.ease(lt / 1.4)
    D.arrow(d, (x + 330, y + 40), (x + 90, y + 40 * (1 - k) + 5), (255, 214, 60), 18)
    D.label(d, (x + 330, y + 120), "海のプレート", 44, (255, 255, 255), anchor="rm")
    D.label(d, (540, 830), "押されていた陸が、一気に跳ね返った", 52, YEL)
    R.credit(lay, CR_M)
    return lay


def rebound(t, lt, dur):
    lay, tr = R.map_view(RELIEF, OSK, 2.0, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.8)
    d = ImageDraw.Draw(lay)
    x, y = tr(*OSK)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (540, 830), "地震の前から、測り続けていた", 56, YEL)
    R.credit(lay, CR_M)
    return lay


DRAW = {"why": why, "rebound": rebound, "hook": hook, "where": where, "east": east, "tatami": tatami, "down": down, "how": how, "fin": fin}

SCENES = [
    dict(chunks=["2011年の地震で、", "陸の地面も", "動いた。"], read="にせんじゅういちねんの、じしんで、りくの、じめんも、うごいた。", draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["宮城県の", "牡鹿半島では、"], read="みやぎけんの、おしかはんとうでは、", draw="where"),
    dict(chunks=["東南東へ、", "5mを超えて", "動いた。"], read="とうなんとうへ、ごメートルを、こえて、うごいた。", draw="east", sfx=[(2, "ding")]),
    dict(chunks=["畳で", "約3枚ぶんの", "長さ。"], read="たたみで、やく、さんまい、ぶんの、ながさ。", draw="tatami"),
    dict(chunks=["同時に、", "1mを超えて", "沈んだ。"], read="どうじに、いちメートルを、こえて、しずんだ。", draw="down", sfx=[(2, "ding")]),
    dict(chunks=["海のプレートに", "押されていた陸が、", "一気に跳ね返った。"], read="うみの、プレートに、おされて、いた、りくが、いっきに、はねかえった。", draw="why"),
    dict(chunks=["全国の電子基準点が、", "衛星の電波で", "位置を測っている。"], read="ぜんこくの、でんしきじゅんてんが、えいせいの、でんぱで、いちを、はかって、いる。", draw="how"),
    dict(chunks=["地震の前後の", "位置を比べると、", "動きが分かる。"], read="じしんの、ぜんごの、いちを、くらべると、うごきが、わかる。", draw="rebound"),
    dict(chunks=["地面はゆっくり", "動いている。", "備えは日ごろから。"], read="じめんは、ゆっくり、うごいて、いる。そなえは、ひごろから。", draw="fin"),
]

THUMB = dict(photo="photos/oshika.jpg", focus=0.5, dark=0.3, top=["2011年の地震で"], big=["牡鹿半島は", "東へ5m超"],
             bottom=["地殻変動のはなし"], credit="画像: NASA SRTM / パブリックドメイン / Wikimedia Commons")

PHOTOS = [dict(artist="NASA（SRTM）", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Ojika_Peninsula_Miyagi_Japan_SRTM.jpg"),
          dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")]

META = dict(
    title="2011年の地震で、陸の地面はどれだけ動いたか｜牡鹿半島の地殻変動 #shorts #地学 #防災",
    alt_titles=["牡鹿半島は5m動いた｜電子基準点が測るしくみ #shorts #地学", "地面が動いたことを、どう測る？ #shorts #防災"],
    lead="2011年の東北地方太平洋沖地震で、宮城県の牡鹿半島は水平に5mを超えて動き、1mを超えて沈みました。衛星で測る電子基準点で分かりました。",
    points=["牡鹿半島では、水平方向に5mを超える地殻変動、1mを超える沈降が観測された（国土地理院）",
            "2011年3月の速報では、東南東へ約5.3m、約1.2m沈下（電子基準点「牡鹿」）。後の改定では、上下は鮎川浜「牡鹿」で1.14m沈降、水平の最大は女川町の三角点で5.85m",
            "全国の電子基準点が、GNSS（衛星測位）で位置を測り続けている",
            "備えは日ごろから。お住まいの地域のハザードマップを確認しておきましょう"],
    principle=("陸の下のプレートの境目が一気にずれると、押されて縮んでいた陸側の地面が、海のほうへ跳ね返るように動きます。"
               "その動きは、衛星の電波で位置を測る電子基準点が、ふだんから全国で連続して測っているので、数cm〜数mの単位で分かります。"),
    sources=[("国土地理院「東北地方太平洋沖地震に伴う地殻変動（牡鹿半島での変動）」", "https://www.gsi.go.jp/chibankansi/chikakukansi_tohoku2.html"),
             ("国土地理院「東北地方太平洋沖地震から10年」", "https://www.gsi.go.jp/kanshi/h23touhoku_10years.html"),
             ("国土地理院「三角点及び水準点の測量成果の改定値」", "https://www.gsi.go.jp/sokuchikijun/sokuchikijun60011.html"),
             ("国土地理院「電子基準点の地殻変動」", "https://www.gsi.go.jp/chibankansi/chikakukansi40005.html"),
             ("画像: Ojika Peninsula Miyagi Japan SRTM.jpg / NASA / パブリックドメイン", "https://commons.wikimedia.org/wiki/File:Ojika_Peninsula_Miyagi_Japan_SRTM.jpg"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")],
    tags=["東北地方太平洋沖地震", "地殻変動", "牡鹿半島", "電子基準点", "GNSS", "防災", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#防災", "#shorts"],
    pinned="お住まいの地域の揺れやすさは、自治体のハザードマップで確認できます。一度見ておきましょう。",
    notes=["国土地理院のページ本体は、この環境から開けず、検索結果の抜粋で確認。値は発表時期と計算の基準で異なるため、動画では「5mを超える」「1mを超える」と控えめに言った。",
           "速報の約5.3m・約1.2mは、電子基準点「三隅」が動かないと仮定した計算（2011年3月の発表）。",
           "「畳3枚ぶん」は畳の長い辺を約1.8mとした目安（5÷1.8≒2.8）。",
           "画面の矢印は東南東の向きの目安で、縮尺どおりの移動量ではない。黄色い点は電子基準点の位置のイメージで、実際の配置ではない。",
           "災害の話なので、落ち着いた言葉で、防災の一言で締めた。"],
)
