"""ふしぎな科学 日本の真裏は、どこ？（ブラジルじゃない）

事実の根拠:
- 対蹠点（真裏）は、緯度の北と南を入れかえ、経度を180度ずらした場所
- 東京（北緯約35.7度、東経約139.7度）の対蹠点は 南緯約35.7度、西経約40.3度＝南大西洋の海の上
- 日本の対蹠域の大部分は海（南大西洋）で、陸地はほとんどない
計算（説明欄にも書く）:
- 地球の半周 ＝ π×6371km ＝ 約20,015km
- 20,000km ÷ 時速900km ＝ 約22時間、÷ 時速300km ＝ 約67時間
- 東経139.7度＋180度＝319.7度＝西経40.3度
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
_W = Image.open(os.path.join(_H, "photos", "world.png")).convert("RGBA")
YEL = (255, 214, 60)

# ロビンソン図法（BlankMap-World.svg）の位置あわせ
_X = [1.0, 0.9986, 0.9954, 0.99, 0.9822, 0.973, 0.96, 0.9427, 0.9216, 0.8962, 0.8679, 0.835, 0.7986, 0.7597, 0.7186, 0.6732, 0.6213, 0.5722, 0.5322]
_Y = [0.0, 0.062, 0.124, 0.186, 0.248, 0.31, 0.372, 0.434, 0.4958, 0.5571, 0.6176, 0.6769, 0.7346, 0.7903, 0.8435, 0.8936, 0.9394, 0.9761, 1.0]
MAPW = 1020                                  # 画面上の地図の幅
MAPH = int(MAPW * _W.height / _W.width)
MAPX0, MAPY0 = (SW - MAPW) // 2, 1000       # 地図の左上
_MAP = _W.resize((MAPW, MAPH), Image.LANCZOS)


def _interp(tab, lat):
    a = min(abs(lat), 90) / 5
    i = min(17, int(a))
    return tab[i] + (tab[i + 1] - tab[i]) * (a - i)


def pos(lat, lon):
    """緯度・経度 → 画面の座標"""
    x = MAPX0 + MAPW / 2 + (lon / 180) * (MAPW / 2) * _interp(_X, lat)
    y = MAPY0 + MAPH / 2 - math.copysign(_interp(_Y, lat), lat) * (MAPH / 2)
    return x, y


TOKYO = (35.7, 139.7)
ANTI = (-35.7, -40.3)
COAST = (-33.7, -53.4)   # ブラジル南端付近の海岸（概算）


def BG():
    return D.sky_bg((26, 44, 74), (10, 16, 30))


def _layer(map_on=True, dim=0):
    lay = Image.new("RGBA", (SW, SH))
    if map_on:
        panel = Image.new("RGBA", (MAPW + 20, MAPH + 20), (190, 215, 245, 255))
        lay.alpha_composite(panel, (MAPX0 - 10, MAPY0 - 10))
        lay.alpha_composite(_MAP, (MAPX0, MAPY0))
    return lay, ImageDraw.Draw(lay)


def _pin(d, p, col, r=18, ring=0.0, label=None, ly=-70):
    x, y = p
    if ring > 0:
        rr = r + 36 * ring
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=col + (int(220 * (1 - ring)),), width=6)
    d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=(255, 255, 255), width=5)
    if label:
        D.label(d, (x, y + ly), label, 44, (255, 255, 255))


def hook(t, lt, dur):
    lay, d = _layer()
    ph = (t * 1.2) % 1
    _pin(d, pos(*TOKYO), (235, 70, 60), 18, ph, "東京", -60)
    bx, by = pos(-10, -52)   # ブラジルのあたり
    D.label(d, (bx, by), "？", 120, (255, 255, 255))
    D.label(d, (540, 1750), "ブラジル…？", 70, YEL)
    return lay


def lat(t, lt, dur):
    """緯度の北と南を入れかえる（数字：35.7→-35.7）"""
    lay, d = _layer()
    k = D.ease(lt / 1.6)
    la = 35.7 - 71.4 * k
    x0, y0 = pos(0, -180)
    x1, _ = pos(0, 180)
    d.line((x0, y0, x1, y0), fill=(255, 255, 255, 140), width=4)
    D.label(d, (SW - 90, y0 - 28), "赤道", 32, (255, 255, 255))
    _pin(d, pos(la, TOKYO[1]), (235, 70, 60), 18)
    _pin(d, pos(35.7, TOKYO[1]), (235, 70, 60), 10) if k > 0.05 else None
    num = f"北緯{la:.0f}度" if la >= 0 else f"南緯{-la:.0f}度"
    D.label(d, (540, 800), num, 130, (255, 240, 200), stroke=12, edge=(150, 60, 10))
    return lay


def lon(t, lt, dur):
    """経度を180度ずらす（数字の場面：0→180度）"""
    lay, d = _layer()
    k = D.ease(lt / 1.8)
    lo = 139.7 + 180 * k
    lo = lo - 360 if lo > 180 else lo
    _pin(d, pos(35.7, TOKYO[1]), (235, 70, 60), 10)
    _pin(d, pos(-35.7, lo), (255, 200, 40), 18)
    num = Image.new("RGBA", (SW, SH))
    nd = ImageDraw.Draw(num)
    D.label(nd, (540, 760), f"{int(180 * k)}度", 230, (255, 240, 200), stroke=14, edge=(150, 60, 10))
    lay.alpha_composite(D.glow(num, 12))
    return lay


def result(t, lt, dur):
    lay, d = _layer()
    ph = (t * 1.2) % 1
    p0, p1 = pos(*TOKYO), pos(*ANTI)
    d.line((p0[0], p0[1], p1[0], p1[1]), fill=(255, 255, 255, 110), width=4)
    _pin(d, p0, (235, 70, 60), 12)
    _pin(d, p1, (255, 200, 40), 22, ph, "東京の真裏", -70)
    D.label(d, (540, 790), "南大西洋の海の上", 84, YEL)
    return lay


def near(t, lt, dur):
    """いちばん近い陸地（ブラジル南端の海岸）まで約1,200km（数字の場面）"""
    lay, d = _layer()
    k = D.ease(lt / 1.6)
    ph = (t * 1.2) % 1
    pa, pc = pos(*ANTI), pos(*COAST)
    d.line((pa[0], pa[1], pc[0], pc[1]), fill=(255, 255, 255, 200), width=5)
    _pin(d, pc, (120, 220, 160), 12, 0, "ブラジル南端", -60)
    _pin(d, pa, (255, 200, 40), 20, ph, None)
    D.label(d, (pa[0] + 150, pa[1] + 40), "真裏", 44, (255, 255, 255))
    num = Image.new("RGBA", (SW, SH))
    nd = ImageDraw.Draw(num)
    D.label(nd, (540, 740), f"約{int(1200 * k):,}", 220, (255, 240, 200), stroke=14, edge=(150, 60, 10))
    D.label(nd, (540, 880), "キロメートル沖", 56, (255, 240, 200), stroke=10, edge=(150, 60, 10))
    lay.alpha_composite(D.glow(num, 12))
    return lay


def ratio(t, lt, dur):
    """陸地のうち、真裏も陸地なのは約15%（数字の場面）"""
    lay, d = _layer(False)
    k = D.ease(lt / 1.6)
    num = Image.new("RGBA", (SW, SH))
    nd = ImageDraw.Draw(num)
    D.label(nd, (540, 840), f"約{int(15 * k)}％", 250, (255, 240, 200), stroke=14, edge=(150, 60, 10))
    D.label(nd, (540, 1050), "陸地のうち、真裏も陸地", 56, (255, 240, 200), stroke=10, edge=(150, 60, 10))
    lay.alpha_composite(D.glow(num, 12))
    d = ImageDraw.Draw(lay)
    x0, x1, y = 90, 990, 1300
    d.rounded_rectangle((x0, y, x1, y + 120), 24, fill=(70, 130, 220))
    d.rounded_rectangle((x0, y, x0 + (x1 - x0) * 0.15 * k, y + 120), 24, fill=(255, 200, 40))
    D.label(d, (x0, y + 190), "黄：真裏も陸地", 48, (255, 214, 60), anchor="lm")
    D.label(d, (x0, y + 270), "青：真裏は海（約85％）", 48, (160, 200, 255), anchor="lm")
    return lay


def dist(t, lt, dur, hold=False):
    """数字の場面：地球の半周は約2万km。飛行機22時間、新幹線67時間"""
    lay, d = _layer(False)
    k = 1.0 if hold else D.ease(lt / 1.8)
    num = Image.new("RGBA", (SW, SH))
    nd = ImageDraw.Draw(num)
    D.label(nd, (540, 840), f"{int(20000 * k):,}", 250, (255, 240, 200), stroke=14, edge=(150, 60, 10))
    D.label(nd, (540, 1090), "キロメートル（地球の半周）", 56, (255, 240, 200), stroke=10, edge=(150, 60, 10))
    lay.alpha_composite(D.glow(num, 12))
    d = ImageDraw.Draw(lay)
    for y, name, v, col in ((1340, "飛行機（時速900km）", 22, (120, 190, 255)), (1620, "新幹線（時速300km）", 67, (120, 220, 160))):
        w = 820 * (v / 70) * k
        d.rounded_rectangle((100, y, 100 + max(w, 330), y + 100), 20, fill=col)
        D.label(d, (100, y - 50), name, 44, (230, 240, 255), anchor="lm")
        D.label(d, (100 + max(w, 330) - 20, y + 50), f"約{int(v * k)}時間", 60, (20, 30, 50), anchor="rm", stroke=0)
    return lay


def end(t, lt, dur):
    lay, d = _layer(False)
    D.window(lay, EARTH, (540, 1150), 340, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1560), "日本の真裏は、ほとんどが海", 54, YEL)
    D.label(d, (540, SH - 60), "写真: NASA/Apollo 17（PD） 地図: BlankMap-World.svg（PD） / Wikimedia Commons", 24, (230, 230, 230), stroke=3)
    return lay


DRAW = {"dist2": lambda t, lt, dur: dist(t, lt, dur, True), "hook": hook, "lat": lat, "lon": lon, "result": result, "dist": dist, "near": near, "ratio": ratio, "end": end}

SCENES = [
    dict(chunks=["日本の真裏は、", "ブラジルだと", "思われがち。"], read="にほんの、まうらは、ブラジルだと、おもわれがち。", draw="hook"),
    dict(chunks=["真裏の求め方は、", "緯度の北と南を", "入れかえる。"], read="まうらの、もとめかたは、いどの、きたと、みなみを、いれかえる。", draw="lat", sfx=[(2, "pop")]),
    dict(chunks=["経度は、", "180度ずらす。"], read="けいどは、ひゃくはちじゅうど、ずらす。", draw="lon", sfx=[(1, "ding")]),
    dict(chunks=["たどり着くのは、", "南大西洋の", "海の上。"], read="たどりつくのは、みなみたいせいようの、うみの、うえ。", draw="result", sfx=[(2, "ding")]),
    dict(chunks=["いちばん近い陸地は、", "ブラジル南部の海岸。", "そこから約1200キロ沖。"], read="いちばん、ちかい、りくちは、ブラジルなんぶの、かいがん。そこから、やく、せんにひゃくキロ、おき。", draw="near", sfx=[(2, "ding")]),
    dict(chunks=["距離は、", "地球の半周で", "約2万キロ。"], read="きょりは、ちきゅうの、はんしゅうで、やく、にまんキロ。", draw="dist", sfx=[(2, "ding")]),
    dict(chunks=["飛行機で約22時間、", "新幹線なら", "約67時間。"], read="ひこうきで、やく、にじゅうにじかん、しんかんせんなら、やく、ろくじゅうななじかん。", draw="dist2"),
    dict(chunks=["世界の陸地のうち、", "真裏も陸地なのは、", "約15％だけ。"], read="せかいの、りくちのうち、まうらも、りくちなのは、やく、じゅうごパーセント、だけ。", draw="ratio", sfx=[(2, "ding")]),
    dict(chunks=["日本の真裏は、", "ほとんどが", "海なんだ。"], read="にほんの、まうらは、ほとんどが、うみなんだ。", draw="end"),
]

THUMB = dict(photo="photos/earth.jpg", dark=0.2, top=["日本の真裏は"], big=["ブラジル", "じゃない"],
             bottom=["東京の真裏は南大西洋の海"], credit="写真: NASA / Apollo 17 / パブリックドメイン / Wikimedia Commons")

PHOTOS = [dict(artist="NASA/Apollo 17 crew", license="Public domain",
               page="https://commons.wikimedia.org/wiki/File:The_Earth_seen_from_Apollo_17.jpg"),
          dict(artist="Wikimedia Commons（BlankMap-World.svg）", license="Public domain",
               page="https://commons.wikimedia.org/wiki/File:BlankMap-World.svg")]

META = dict(
    title="日本の真裏はブラジルじゃない？東京の裏側は南大西洋の海 #shorts #科学 #地学",
    alt_titles=["日本の真裏はどこ？地球の反対側の求め方 #shorts #科学", "東京の真裏は海！？対蹠点のしくみ #shorts #地学"],
    lead="「日本の裏側はブラジル」とよく言われますが、東京の真裏は、南大西洋の海の上です。",
    points=["真裏（対蹠点）の最も近い陸地は、ブラジル南部の海岸から約1,200km沖（概算）",
            "陸地のうち、真裏も陸地なのは約15％（資料により幅あり）",
            "真裏（対蹠点）は、緯度の北と南を入れかえ、経度を180度ずらした場所",
            "東京（北緯約35.7度、東経約139.7度）の対蹠点は、南緯約35.7度、西経約40.3度の南大西洋の海上",
            "日本の対蹠域は、大部分が南大西洋の海。陸地はブラジルやパラグアイのごく一部にかかる程度",
            "地球の半周は約2万km。時速900kmの飛行機で約22時間、時速300kmの新幹線なら約67時間"],
    principle=("地球は球なので、ある地点から地球の中心を通って反対側へ抜けた点（対蹠点）は、緯度の符号が逆（北緯→南緯）で、"
               "経度は180度ずれた（東経→西経）場所になります。たとえば東経139.7度に180度を足すと319.7度、つまり西経40.3度です。"
               "地球の陸地は、北半球の中緯度に偏っているため、ほとんどの陸地の真裏は海になります。"
               "「日本の裏側がブラジル」というのは、地図上で南米が日本の反対側にあるように見えるための思いこみで、"
               "実際は南米より東の南大西洋にあたります。"),
    sources=[("Antipodes（Wikipedia）の「陸地の約15％が対蹠点も陸地」", "https://en.wikipedia.org/wiki/Antipodes"),
             ("WorldAtlas「What Is An Antipode In Geography?」", "https://worldatlas.com/articles/what-is-an-antipode-in-geography.html"),
             ("Antipodal location of continents and oceans（Geological Magazine）", "https://cambridge.org/core/journals/geological-magazine/article/antipodal-location-of-continents-and-oceans/C4FD89FB9F557CD468D0B406FEAB21D4"),
             ("Antipodes of Japan（日本の対蹠点）", "https://www.geodatos.net/en/antipodes/japan"),
             ("Gizmodo Japan「地球の裏側はブラジルだと思ってません？ 対蹠地MAPでチェック」", "https://www.gizmodo.jp/article/post_665412/"),
             ("Antipodes（Wikipedia）", "https://en.wikipedia.org/wiki/Antipodes"),
             ("写真: The Earth seen from Apollo 17.jpg / NASA / パブリックドメイン", "https://commons.wikimedia.org/wiki/File:The_Earth_seen_from_Apollo_17.jpg"),
             ("地図: BlankMap-World.svg（パブリックドメイン）", "https://commons.wikimedia.org/wiki/File:BlankMap-World.svg")],
    tags=["日本の真裏", "地球の裏側", "対蹠点", "ブラジル", "南大西洋", "緯度経度", "地球", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#地球", "#shorts"],
    pinned="じゃあ、日本でいちばん古い石は、何億年前のものか知ってる？答えがわかる人はコメントで！",
    notes=["「最も近い陸地は約1,200km」は、対蹠点（南緯35.7度・西経40.3度）からブラジル南端の海岸（南緯約33.7度・西経約53.4度）までを自分で計算した概算。出典のある数値ではない。",
           "「陸地の約15％だけ」は Wikipedia と WorldAtlas の記述（約15％、地球表面の約4.4％）。3％とする推計もあり、資料により幅がある。",
           "東京の座標は北緯35.7度・東経139.7度とした。国土地理院の資料は見つからず、確認は民間サイトによる（座標の計算は自分でも確かめた）。",
           "日本の北の端・南の端では真裏の場所が変わる。動画では「東京の真裏」と言っている（動画の最後は「日本の真裏はほとんど海」）。",
           "計算：π×6371km＝約20,015km。÷900＝約22時間、÷300＝約67時間（休みなし・直線の目安）。",
           "地図はロビンソン図法の白地図（BlankMap-World.svg）に、緯度経度から位置を計算して印をつけた。"],
)
