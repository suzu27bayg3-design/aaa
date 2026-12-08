"""ふしぎな科学 福井の湖の底に、7万年ぶんの「年表」がある？（水月湖の年縞）

事実の根拠（福井県年縞博物館ほか）:
- 福井県の水月湖の湖底には、1年に1組ずつできた縞模様の地層（年縞）が7万年ぶん、約45mにわたって連続している
- 明るい層と暗い層の1組が1年分。季節ごとに沈むものが違うため
- 厚さは平均で1年約0.7mm（古い層ほど重みで少し薄い）。観光・解説サイトの値で、公式資料での確認は要
- 年代測定（放射性炭素）の世界標準のものさしに使われている
計算（説明欄にも書く）:
- 45m ÷ 7万年 ＝ 約0.64mm/年（平均0.7mmと整合）
- ビル1階を約3mとして、45m ÷ 3m ＝ 約15階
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
VARVE = Image.open(os.path.join(_H, "photos", "v2.jpg")).convert("RGB")
YEL = (255, 214, 60)
LIGHT, DARK = (225, 205, 160), (92, 70, 48)


def BG():
    return D.sky_bg((38, 52, 78), (12, 16, 28))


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


def _strata(d, x0, x1, y0, n, k, h=26):
    """明暗の縞を上から n*k 本ぶん描く"""
    m = int(n * k)
    for i in range(m):
        y = y0 + i * h
        d.rectangle((x0, y, x1, y + h // 2), fill=LIGHT)
        d.rectangle((x0, y + h // 2, x1, y + h), fill=DARK)


def hook(t, lt, dur):
    """数字の場面1：7万年（縞が積もっていく）"""
    lay, d = _layer()
    k = D.ease(lt / 1.5)
    _num(lay, (540, 880), f"{7 * k:.0f}万年", 230)
    d = ImageDraw.Draw(lay)
    d.rectangle((120, 1120, 960, 1160), fill=(60, 120, 190))   # 湖の水
    _strata(d, 120, 960, 1160, 24, k, 26)
    return lay


def season(t, lt, dur):
    """季節ごとにちがうものが沈む"""
    lay, d = _layer()
    d.rectangle((120, 1100, 960, 1140), fill=(60, 120, 190))
    _strata(d, 120, 960, 1140, 20, 1.0, 26)
    for i in range(8):
        x = 180 + i * 100
        y = 1000 + ((t * 120 + i * 37) % 130)
        col = LIGHT if i % 2 else DARK
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col + (230,))
    D.label(d, (300, 1700), "明るい層", 54, LIGHT)
    D.label(d, (780, 1700), "暗い層", 54, (160, 130, 95))
    return lay


def onepair(t, lt, dur):
    """明暗1組で1年"""
    lay, d = _layer()
    h = 100
    _strata(d, 220, 700, 1000, 6, 1.0, h)
    n = min(6, int(lt / 0.5) + 1)
    d.rectangle((190, 1000, 210, 1000 + h * n), fill=YEL)
    D.label(d, (850, 1000 + h * n / 2), "1年", 60, YEL)
    D.label(d, (850, 1000 + h * n / 2 + 70), f"{n}組＝{n}年", 40, (230, 235, 245))
    return lay


def thick(t, lt, dur):
    """数字の場面2：1年で約0.7mm（シャープペンの芯の太さ）"""
    lay, d = _layer()
    k = D.ease(lt / 1.3)
    _num(lay, (540, 900), f"{0.7 * k:.1f}", 280, "ミリ（1年ぶん）", 210)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((200, 1380, 880, 1380 + 70 * k), 6, fill=LIGHT)   # 0.7mm を100倍に拡大
    d.rounded_rectangle((200, 1380 + 70 * k, 880, 1380 + 140 * k), 6, fill=DARK)
    D.label(d, (540, 1650), "シャープペンの芯と同じ太さ", 54, YEL)
    return lay


def tall(t, lt, dur):
    """数字の場面3：7万年ぶんで約45m＝ビル15階"""
    lay, d = _layer()
    k = D.ease(lt / 1.6)
    _num(lay, (540, 880), f"{int(45 * k)}", 260, "メートル", 200)
    d = ImageDraw.Draw(lay)
    g = 1780
    H = 600 * k
    d.rectangle((380, g - H, 700, g), fill=(110, 130, 170))
    for i in range(int(15 * k)):
        y = g - 40 - i * 40
        d.rectangle((410, y - 24, 440, y), fill=(255, 230, 150))
        d.rectangle((520, y - 24, 550, y), fill=(255, 230, 150))
        d.rectangle((630, y - 24, 660, y), fill=(255, 230, 150))
    D.label(d, (850, g - H / 2), "ビル15階", 50, YEL)
    return lay


def end(t, lt, dur):
    lay, d = _layer()
    D.window(lay, VARVE, (540, 1150), 340, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1560), "年代をはかる 世界のものさし", 54, YEL)
    D.label(d, (540, SH - 60), "写真: Yasunorihayashi / CC BY-SA 4.0 / Wikimedia Commons（福井県年縞博物館）", 24, (230, 230, 230), stroke=3)
    return lay


DRAW = {"hook": hook, "season": season, "onepair": onepair, "thick": thick, "tall": tall, "end": end}

SCENES = [
    dict(chunks=["湖の底に、", "7万年ぶんの", "年表がある。"], read="みずうみの、そこに、ななまんねんぶんの、ねんぴょうが、ある。", draw="hook", sfx=[(1, "ding")]),
    dict(chunks=["季節ごとに", "ちがうものが沈み、", "明暗の縞ができる。"],
         read="きせつごとに、ちがうものが、しずみ、めいあんの、しまが、できる。", draw="season"),
    dict(chunks=["明るい層と", "暗い層の", "1組で、1年。"], read="あかるいそうと、くらいそうの、ひとくみで、いちねん。", draw="onepair", sfx=[(2, "pop")]),
    dict(chunks=["厚さは", "1年で約0.7ミリ。", "シャープペンの", "芯くらい。"],
         read="あつさは、いちねんで、やく、れいてんななミリ。シャープペンの、しんくらい。", draw="thick", sfx=[(1, "ding")]),
    dict(chunks=["7万年ぶんで", "約45メートル。", "ビル15階の", "高さになる。"],
         read="ななまんねんぶんで、やく、よんじゅうごメートル。ビル、じゅうごかいの、たかさになる。", draw="tall", sfx=[(1, "ding")]),
    dict(chunks=["この縞は、", "年代をはかる", "世界のものさし。"], read="このしまは、ねんだいを、はかる、せかいの、ものさし。", draw="end"),
]

THUMB = dict(photo="photos/v2.jpg", focus=0.45, dark=0.3, top=["福井の湖の底に"], big=["7万年ぶんの", "年表"],
             bottom=["1年で約0.7mmの縞"], credit="写真: Yasunorihayashi / CC BY-SA 4.0 / Wikimedia Commons")

PHOTOS = [dict(artist="Yasunorihayashi", license="CC BY-SA 4.0",
               page="https://commons.wikimedia.org/wiki/File:Fukui_Prefectural_Varve_Museum_Varve_sample_magnification.jpg")]

META = dict(
    title="福井の湖の底に7万年ぶんの年表｜水月湖の年縞 #shorts #科学 #地学",
    alt_titles=["1年で0.7mm、7万年で45m。湖が刻んだ年表 #shorts #科学", "年縞とは？世界の年代測定のものさし #shorts #地学"],
    lead="福井県の水月湖の底には、1年に1組ずつ積もった縞が7万年ぶん、約45mも続いています。",
    points=["水月湖（福井県）の湖底には、縞模様の地層「年縞」が7万年ぶん、約45mにわたって連続している（福井県年縞博物館）",
            "明るい層と暗い層の1組が1年分。季節ごとに沈むものが違うため",
            "厚さは1年で平均約0.7mm（シャープペンの芯くらい）。古い層ほど重みで少し薄い",
            "年代測定（放射性炭素）の世界標準のものさしとして使われている"],
    principle=("湖には、季節ごとにちがうものが沈みます。たとえば、夏にふえるプランクトンの死がいや、冬に多い鉱物・黄砂などです。"
               "その結果、湖底に明るい層と暗い層が交互に積もり、1組がおよそ1年になります。"
               "ふつうの湖底は、生き物や水の流れでかきまぜられて縞が消えますが、水月湖は水深が約34mで周りを山に囲まれ、"
               "湖底が風や波の影響を受けにくいため、縞がそのまま残りました。縞の数を数えれば年数が分かり、"
               "縞の中の植物の葉などの炭素を調べれば、年代測定の精度をたしかめられます。"),
    sources=[("福井県「年縞（水月湖）」解説パネル", "https://www.pref.fukui.lg.jp/doc/shizen/nennkou/nennkoukaisetup_d/fil/kaisetupaneru.pdf"),
             ("福井県年縞博物館 年報", "https://varve-museum.pref.fukui.lg.jp/files/uploads/book_annual-report_no05.pdf"),
             ("7万年の歴史を刻む奇跡の湖、水月湖の「年縞」とは（解説記事）", "https://tabi-mag.jp/suigetsuko-nenkou/"),
             ("写真: Fukui Prefectural Varve Museum Varve sample magnification.jpg / Yasunorihayashi / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Fukui_Prefectural_Varve_Museum_Varve_sample_magnification.jpg")],
    tags=["年縞", "水月湖", "福井", "年縞博物館", "地層", "年代測定", "放射性炭素", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#福井", "#shorts"],
    pinned="じゃあ、日本でいちばん古い地層は、何億年前のものか知ってる？答えがわかる人はコメントで！",
    notes=["7万年・約45m・明暗1組が1年は、福井県の資料・年縞博物館の案内で確認。",
           "1年あたり平均0.7mmは解説記事（観光・情報サイト）の値。公式資料の本文では確認できていないので、「約」と言っている。",
           "計算：45m÷7万年＝約0.64mm/年。ビル1階を3mとして45÷3＝15階。",
           "明暗の成因（夏のプランクトン・冬の鉱物や黄砂）は解説サイトの説明。動画では「季節ごとにちがうものが沈む」とだけ言っている。",
           "放射性炭素年代の「世界標準のものさし」は福井県年縞博物館の案内に基づく。"],
)
