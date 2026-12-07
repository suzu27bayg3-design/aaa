"""ふしぎな科学 人が掘ったいちばん深い穴は、どれくらい深い？

事実の根拠:
- コラ半島超深度掘削坑（ロシア）SG-3は1989年に深さ12,262mに達し、今も人が掘った最も深い地点（直径23cm）
- 地下の温度は予想の約100℃を大きく上回り、底で約180℃に達した
- エベレストの標高は8848.86m（中国・ネパール発表 2020年）、東京スカイツリーは634m、地球の平均半径は6371km（NASA）
計算（説明欄にも書く）:
- 12262 ÷ 634 ≒ 19.3倍 → 約19倍
- 12.262km ÷ 6371km ≒ 0.19% → 約0.2%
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
KOLA = Image.open(os.path.join(_H, "photos", "kola1.jpg")).convert("RGB")
YEL, SOIL = (255, 214, 60), (92, 66, 50)


def BG():
    return D.sky_bg((34, 46, 72), (12, 16, 28))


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


def hook(t, lt, dur):
    """数字の場面1：深さが 0→12,262m にカウントアップ。穴が下に伸びる"""
    lay, d = _layer()
    k = D.ease(lt / 2.0)
    _num(lay, (540, 880), f"{int(12262 * k):,}", 250, "メートル", 190)
    d = ImageDraw.Draw(lay)
    d.rectangle((0, 1130, SW, SH), fill=SOIL)
    d.rectangle((0, 1120, SW, 1142), fill=(70, 130, 80))
    for i in range(6):
        d.rectangle((0, 1250 + i * 130, SW, 1250 + i * 130 + 60), fill=(80, 58, 44))
    d.rectangle((520, 1142, 560, 1142 + 700 * k), fill=(15, 12, 10))
    d.polygon([(500, 1142 + 700 * k), (580, 1142 + 700 * k), (540, 1142 + 700 * k + 50)], fill=(15, 12, 10))
    return lay


def compare(t, lt, dur):
    """エベレストとスカイツリーとくらべる（1px=22m）"""
    lay, d = _layer()
    sc = 0.045
    g = 1150
    k = D.ease(lt / 1.6)
    d.rectangle((0, g, SW, SH), fill=SOIL)
    d.rectangle((0, g - 10, SW, g + 12), fill=(70, 130, 80))
    # エベレスト
    h = 8849 * sc * k
    d.polygon([(40, g - 10), (240, g - 10 - h), (440, g - 10)], fill=(120, 140, 175))
    D.label(d, (240, g + 50), "エベレスト", 40, (220, 235, 255))
    D.label(d, (240, g + 100), "8,849m", 44, (220, 235, 255))
    # スカイツリー
    sh = 634 * sc * k
    d.polygon([(560, g - 10), (572, g - 10 - sh), (584, g - 10)], fill=(235, 240, 250))
    D.label(d, (572, g + 50), "スカイツリー", 36, (220, 235, 255))
    D.label(d, (572, g + 100), "634m", 40, (220, 235, 255))
    # 穴
    d.rectangle((800, g, 830, g + 12262 * sc * k), fill=(15, 12, 10))
    D.label(d, (815, g + 12262 * sc * k + 55), "12,262m", 52, YEL)
    D.label(d, (815, g + 12262 * sc * k + 115), "約19倍", 44, (255, 220, 190))
    return lay


def earth(t, lt, dur):
    """数字の場面2：地球の半径の約0.2%"""
    lay, d = _layer()
    k = D.ease(lt / 1.6)
    _num(lay, (540, 880), f"{0.2 * k:.1f}%", 300)
    d = ImageDraw.Draw(lay)
    c, r = (540, 1480), 300
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=(70, 110, 190))
    d.ellipse((c[0] - r * 0.55, c[1] - r * 0.55, c[0] + r * 0.55, c[1] + r * 0.55), fill=(230, 140, 60))
    d.ellipse((c[0] - r * 0.2, c[1] - r * 0.2, c[0] + r * 0.2, c[1] + r * 0.2), fill=(255, 210, 120))
    d.line((c[0], c[1], c[0], c[1] - r), fill=(255, 255, 255, 200), width=4)  # 半径
    d.rectangle((c[0] - 5, c[1] - r, c[0] + 5, c[1] - r + 8), fill=(255, 70, 60))  # 穴
    D.label(d, (c[0] + 190, c[1] - r - 20), "穴（12km）", 44, (255, 150, 140))
    D.label(d, (c[0] + 180, c[1] - r * 0.5), "半径 6,371km", 44, (230, 240, 255), anchor="lm")
    return lay


def width(t, lt, dur):
    """穴の幅は約23cm（大きめのお皿くらい）"""
    lay, d = _layer()
    k = D.pop(lt / 0.5)
    r = 230 * k
    c = (540, 1280)
    d.ellipse((c[0] - r - 18, c[1] - r - 18, c[0] + r + 18, c[1] + r + 18), fill=(235, 238, 245))
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=(15, 12, 10))
    if k > 0.9:
        d.line((c[0] - 230, c[1] + 330, c[0] + 230, c[1] + 330), fill=YEL, width=8)
        D.label(d, (540, c[1] + 400), "直径 約23cm", 70, YEL)
        D.label(d, (540, c[1] + 480), "大きめのお皿くらい", 46, (230, 235, 245))
    return lay


def how(t, lt, dur):
    """どう掘ったか：泥水の流れで先端の刃だけを回す／軽いアルミの管"""
    lay, d = _layer()
    g = 1000
    d.rectangle((0, g, SW, SH), fill=SOIL)
    d.rectangle((0, g - 10, SW, g + 12), fill=(70, 130, 80))
    d.polygon([(440, g - 10), (540, g - 260), (640, g - 10)], outline=(220, 225, 235), width=10)  # やぐら
    k = D.ease(lt / 1.2)
    yb = g + 40 + 700 * k
    d.rectangle((505, g, 575, yb), fill=(15, 12, 10))             # 穴
    d.rectangle((530, g - 200, 550, yb), fill=(190, 195, 205))    # 管（アルミ）
    # 泥水：管の中を下へ、外側を上へ
    for i in range(4):
        ph = (t * 0.9 + i * 0.25) % 1
        y = g + 60 + ph * (yb - g - 120)
        d.polygon([(535, y + 26), (545, y + 26), (540, y + 44)], fill=(90, 175, 255))
        y2 = yb - 40 - ph * (yb - g - 120)
        for x in (517, 563):
            d.polygon([(x - 6, y2 + 14), (x + 6, y2 + 14), (x, y2 - 8)], fill=(170, 130, 90))
    # 先端の刃（回る）
    c = (540, yb + 30)
    for i in range(6):
        a = t * 8 + i * math.pi / 3
        d.line((c[0], c[1], c[0] + 40 * math.cos(a), c[1] + 40 * math.sin(a)), fill=YEL, width=10)
    if lt > 1.0:
        D.label(d, (265, g + 240), "泥水の流れで", 50, (140, 200, 255))
        D.label(d, (265, g + 305), "先端の刃だけ回す", 50, YEL)
        D.label(d, (840, g + 420), "軽いアルミの管", 50, (220, 225, 235))
        D.label(d, (265, g + 640), "石油用の装置を使った", 44, (230, 235, 245))
    return lay


def center(t, lt, dur):
    """地球の中心までは、まだ約6,360km"""
    lay, d = _layer()
    k = D.ease(lt / 1.6)
    _num(lay, (540, 880), f"{int(6360 * k):,}", 250, "キロメートル", 190)
    d = ImageDraw.Draw(lay)
    c, r = (540, 1480), 300
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=(70, 110, 190))
    d.ellipse((c[0] - r * 0.55, c[1] - r * 0.55, c[0] + r * 0.55, c[1] + r * 0.55), fill=(230, 140, 60))
    d.ellipse((c[0] - r * 0.2, c[1] - r * 0.2, c[0] + r * 0.2, c[1] + r * 0.2), fill=(255, 210, 120))
    d.line((c[0], c[1] - r, c[0], c[1] - r + r * k), fill=(255, 255, 255), width=8)
    return lay


def heat(t, lt, dur):
    """数字の場面3：温度計 0→180℃、予想は100℃"""
    lay, d = _layer()
    k = D.ease(lt / 1.6)
    _num(lay, (540, 880), f"{int(180 * k)}℃", 280)
    d = ImageDraw.Draw(lay)
    x0, x1, yb, yt = 440, 640, 1750, 1130
    d.rounded_rectangle((x0, yt, x1, yb), 60, fill=(255, 255, 255, 60))
    top = min(yb - 14, yb - (yb - yt) * (180 * k / 200))
    d.rounded_rectangle((x0 + 20, top, x1 - 20, yb - 12), 40, fill=(235, 80, 60))
    y100 = yb - (yb - yt) * (100 / 200)
    d.line((x0 - 60, y100, x1 + 60, y100), fill=YEL, width=6)
    D.label(d, (x1 + 70, y100), "予想 約100℃", 44, YEL, anchor="lm")
    return lay


def end(t, lt, dur):
    lay, d = _layer()
    D.window(lay, KOLA, (540, 1180), 340, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1580), "ふたをされた穴（深さ 12262m と刻まれている）", 40, YEL)
    D.label(d, (540, SH - 60), "写真: Alexander Novikov / CC BY-SA 4.0 / Wikimedia Commons", 24, (230, 230, 230), stroke=3)
    return lay


DRAW = {"how": how, "width": width, "center": center, "hook": hook, "compare": compare, "earth": earth, "heat": heat, "end": end}

SCENES = [
    dict(chunks=["人が掘った", "いちばん深い穴は", "12,262メートル。"],
         read="ひとが、ほった、いちばん、ふかい、あなは、いちまんにせんにひゃくろくじゅうにメートル。", draw="hook", sfx=[(2, "ding")]),
    dict(chunks=["しかも", "穴の幅は", "たった23センチ。"],
         read="しかも、あなの、はばは、たった、にじゅうさんセンチ。", draw="width"),
    dict(chunks=["石油用の装置で、", "泥水の流れで", "先端の刃を回して", "掘ったという。"],
         read="せきゆようの、そうちで、どろみずの、ながれで、せんたんの、はを、まわして、ほったという。", draw="how", sfx=[(2, "pop")]),
    dict(chunks=["エベレストより", "深く、", "スカイツリーの", "約19倍。"],
         read="エベレストより、ふかく、スカイツリーの、やく、じゅうきゅうばい。", draw="compare", sfx=[(3, "ding")]),
    dict(chunks=["でも地球の", "半径の", "わずか約0.2%。"],
         read="でも、ちきゅうの、はんけいの、わずか、やく、れいてんにパーセント。", draw="earth", sfx=[(2, "ding")]),
    dict(chunks=["地球の中心までは、", "まだ", "約6,360キロもある。"],
         read="ちきゅうの、ちゅうしんまでは、まだ、やく、ろくせんさんびゃくろくじゅうキロも、ある。", draw="center", sfx=[(2, "ding")]),
    dict(chunks=["地下は", "深いほど熱く、", "底は約180度。"],
         read="ちかは、ふかいほど、あつく、そこは、やく、ひゃくはちじゅうど。", draw="heat", sfx=[(2, "ding")]),
    dict(chunks=["予想を超える", "高温も、", "大きな壁に", "なったという。"],
         read="よそうを、こえる、こうおんも、おおきな、かべに、なったという。", draw="end"),
]

THUMB = dict(photo="photos/kola1.jpg", dark=0.25, top=["人が掘った一番深い穴"], big=["12,262m", "でも地球の0.2%"],
             bottom=["エベレストより深い"], credit="写真: Alexander Novikov / CC BY-SA 4.0 / Wikimedia Commons")

PHOTOS = [dict(artist="Alexander Novikov", license="CC BY-SA 4.0",
               page="https://commons.wikimedia.org/wiki/File:Kolskaya-sverhglubokaya-001.jpg")]

META = dict(
    title="人が掘った一番深い穴は12,262m！でも地球の0.2% #shorts #科学 #地学",
    alt_titles=["人類最深の穴はエベレストより深い #shorts #科学", "地底12kmで何があった？ #shorts #雑学"],
    lead="ロシアのコラ半島の穴は、深さ12,262m。エベレストより深いのに、地球の半径の約0.2%にすぎません。",
    points=["コラ半島超深度掘削坑（SG-3）は1989年に12,262mに達し、今も人が掘った最も深い地点。穴の直径は約23cm",
            "エベレスト（8,849m）より深く、東京スカイツリー（634m）の約19倍",
            "地球の半径は約6,371kmなので、12.262km÷6,371km≒0.19%。ほんの表面",
            "地下の温度は予想の約100℃を大きく上回り、底で約180℃。高温は深く掘る大きな壁になったとされる",
            "掘り方：石油井戸用の掘削装置（ウラルマシュ4E）で1970年に開始。泥水の流れで先端の刃だけを回し、軽いアルミの管で吊り下げて掘ったとされる"],
    principle=("地球の内部は、深くなるほど温度と圧力が上がります。地下の温度は、一般に1km深くなるごとに20〜30℃ほど上がるとされ、"
               "深さ12kmでは100℃を大きく超えます。さらに高温になると、ドリルの金属や岩の性質が変わって、掘り進めるのが難しくなります。"
               "人類が掘れた深さは、地球の半径のごく一部にすぎず、地球の中心は約6,371km先にあります。"),
    sources=[("Alaska Science Forum「World's deepest hole」（泥水の流れで刃だけを回す方法）", "https://www.gi.alaska.edu/alaska-science-forum/worlds-deepest-hole"),
             ("Kola Superdeep Borehole（英語版ウィキペディア：深さ・直径・温度）", "https://en.wikipedia.org/wiki/Kola_Superdeep_Borehole"),
             ("NASA Earth Fact Sheet（地球の平均半径 6371km）", "https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html"),
             ("エベレストの標高は8848.86メートル、中国とネパールが共同発表（CNN）", "https://www.cnn.co.jp/fringe/35163548.html"),
             ("東京スカイツリー公式（高さ634m）", "https://www.tokyo-skytree.jp/"),
             ("写真: Kolskaya-sverhglubokaya-001.jpg / Alexander Novikov / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Kolskaya-sverhglubokaya-001.jpg")],
    tags=["コラ半島", "超深度掘削坑", "地球", "地下", "エベレスト", "スカイツリー", "科学", "雑学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#雑学", "#shorts"],
    pinned="じゃあ、地球の中心まで掘ったら、何が待っている？答えがわかる人はコメントで！",
    notes=["深さ12,262m・直径23cm・底の温度約180℃（予想約100℃）は、英語版ウィキペディアの記述。学術論文での裏づけはまだ取っていない。",
           "掘削を止めた理由・時期は資料でばらつく（1992〜1995年など）。動画では「高温も大きな壁になったという」とだけ言い、年は言っていない。",
           "計算：12262÷634≒19.3倍→約19倍。12.262÷6371≒0.19%→約0.2%。",
           "「1kmで20〜30℃」は一般的な地温勾配の目安。場所によって差が大きい。",
           "掘り方は Alaska Science Forum と英語版ウィキペディアの記述（泥水の流れで刃だけを回す、軽いアルミ管、ウラルマシュ4E）。ターボドリルという正式名や刃の太さは確認できていないので言っていない。",
           "写真の蓋には「12262」と刻まれている。"],
)
