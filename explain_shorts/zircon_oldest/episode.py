"""ふしぎな科学 地球で見つかった最古の鉱物は、何年前のもの？（ジルコン）

事実の根拠（検索結果の抜粋で確認。NPR・National Geographic・英語版Wikipediaなど。一次論文は未確認）:
- 西オーストラリアのジャックヒルズのジルコンに、約44億年前（4.40〜4.37億年前）にできたものがある。地球上で年代が測られた最古の物質とされる
- ジルコンは丈夫で、数十億年たっても元の組成を保つ
- 地球の年齢は約46億年（広く知られた値）
計算:
- 46億年 − 44億年 ＝ 約2億年（地球ができて約2億年後）
"""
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
ZIRC, LANDSAT, WORLD = _P("zirc.jpg"), _P("landsat.jpg"), _P("world.jpg")
YEL = (255, 214, 60)
CR_L = "画像: Gretarsson / CC BY 4.0 / Wikimedia Commons（ジャックヒルズ）"
CR_Z = "画像: A. Cavosie, J. Valley / NASA / パブリックドメイン（ジャックヒルズのジルコン粒子）"
CR_N = "地図: NASA / パブリックドメイン / Wikimedia Commons"


def _w(lat, lon):
    W, H = WORLD.size
    return (lon + 180) / 360 * W, (90 - lat) / 180 * H


JH = _w(-26.0, 117.1)   # ジャックヒルズ（おおよその位置）


def BG():
    return D.sky_bg((26, 20, 18), (10, 8, 8))


def hook(t, lt, dur):
    lay = R.photo(LANDSAT, lt, dur, cy=1250, z0=1.0, z1=1.12, h_max=1000, focus=0.5)
    R.credit(lay, CR_L)
    return lay


def where(t, lt, dur):
    lay, tr = R.map_view(WORLD, JH, 1.5, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.9)
    d = ImageDraw.Draw(lay)
    x, y = tr(*JH)
    ph = (t * 0.9) % 1
    rr = 22 + 60 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 214, 60, int(230 * (1 - ph))), width=6)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (x - 40, y - 50), "ジャックヒルズ", 52, (255, 255, 255), anchor="rm")
    D.label(d, (x - 40, y + 5), "（西オーストラリア）", 40, YEL, anchor="rm")
    R.credit(lay, CR_N)
    return lay


def age(t, lt, dur):
    lay = R.photo(LANDSAT, lt, dur, cy=1380, z0=1.12, z1=1.0, h_max=760, focus=0.5)
    k = D.ease(lt / 1.8)
    R.num(lay, (540, 790), f"約{int(44 * k)}億年前", 190, "このジルコンができた時代", 150)
    R.credit(lay, CR_L)
    return lay


def earth(t, lt, dur):
    """地球ができたのは約46億年前。差は約2億年"""
    lay = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.6)
    x0, x1 = 120, 960
    y = 1320
    d.rounded_rectangle((x0, y - 30, x1, y + 30), 30, fill=(90, 80, 78, 255))
    xe = x0 + (x1 - x0) * 46 / 46
    xz = x0 + (x1 - x0) * (46 - 44) / 46
    d.rounded_rectangle((x0, y - 30, x0 + (xz - x0) * k + 1, y + 30), 30, fill=(255, 150, 60, 255))
    D.label(d, (x0, y + 90), "地球誕生 約46億年前", 44, (255, 255, 255), anchor="lm")
    D.label(d, (x1, y - 100), "現在", 44, (255, 255, 255), anchor="rm")
    D.label(d, (x0, y + 160), "ジルコン 約44億年前", 44, YEL, anchor="lm")
    R.num(lay, (540, 790), "約2億年後", 200, "地球ができてから", 150)
    return lay


def size(t, lt, dur):
    lay = R.photo(ZIRC, lt, dur, cy=1260, z0=1.0, z1=1.1, h_max=1000, focus=0.3)
    D.label(ImageDraw.Draw(lay), (540, 1790), "大きさは、1mmより小さい（目盛り100μm）", 40, YEL)
    R.credit(lay, CR_Z)
    return lay


def how(t, lt, dur):
    lay = R.photo(ZIRC, lt, dur, cy=1260, z0=1.1, z1=1.0, h_max=1000, focus=0.7)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1790), "ウラン → 鉛 に変わる割合で、年代が分かる", 42, YEL)
    R.credit(lay, CR_Z)
    return lay


def crust(t, lt, dur):
    lay = R.photo(LANDSAT, lt, dur, cy=1250, z0=1.0, z1=1.1, h_max=1000, focus=0.3)
    D.label(ImageDraw.Draw(lay), (540, 1790), "初期の地殻は、ほとんど失われた", 46, YEL)
    R.credit(lay, CR_L)
    return lay


DRAW = {"crust": crust, "hook": hook, "where": where, "age": age, "earth": earth, "size": size, "how": how}

SCENES = [
    dict(chunks=["地球で見つかった", "最古の鉱物は、", "いつのもの？"], read="ちきゅうで、みつかった、さいこの、こうぶつは、いつの、もの。", draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["西オーストラリアの", "ジャックヒルズで", "見つかった。"], read="にし、オーストラリアの、ジャックヒルズで、みつかった。", draw="where"),
    dict(chunks=["ジルコンの粒に、", "約44億年前の", "ものがある。"], read="ジルコンの、つぶに、やく、よんじゅうよんおくねんまえの、ものが、ある。", draw="age", sfx=[(2, "ding")]),
    dict(chunks=["地球ができて", "約2億年後に", "できた粒。"], read="ちきゅうが、できて、やく、におくねんごに、できた、つぶ。", draw="earth", sfx=[(0, "ding")]),
    dict(chunks=["初期の地殻は、", "ほとんど", "残っていない。"], read="しょきの、ちかくは、ほとんど、のこって、いない。", draw="crust"),
    dict(chunks=["大きさは、", "1mmより小さい。"], read="おおきさは、いちミリより、ちいさい。", draw="size"),
    dict(chunks=["ウランは決まった速さで", "鉛に変わる。", "その割合から、", "年代が分かる。"], read="ウランは、きまった、はやさで、なまりに、かわる。その、わりあいから、ねんだいが、わかる。", draw="how"),
    dict(chunks=["ジルコンは丈夫で、", "数十億年たっても", "残ってきた。", "初期の地球を知る", "手がかりになる。"], read="ジルコンは、じょうぶで、すうじゅうおくねん、たっても、のこって、きた。しょきの、ちきゅうを、しる、てがかりに、なる。", draw="size"),
]

THUMB = dict(photo="photos/zirc.jpg", focus=0.3, dark=0.35, top=["地球で見つかった"], big=["最古の鉱物は", "約44億年前"],
             bottom=["ジルコンのひみつ"], credit="画像: A. Cavosie, J. Valley / NASA / パブリックドメイン")

PHOTOS = [dict(artist="Gretarsson", license="CC BY 4.0", page="https://commons.wikimedia.org/wiki/File:Jack_Hills,_Western_Australia_(Landsat_5_TM,_2009-07-14,_detail).jpg"),
          dict(artist="Aaron Cavosie, John Valley（NASA）", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Jack_Hills_detrital_zircons_BSE_micrographs.jpg"),
          dict(artist="NASA", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg")]

META = dict(
    title="地球で見つかった最古の鉱物は何年前？ジルコンのひみつ #shorts #科学 #地学",
    alt_titles=["最古の鉱物ジルコンと、年代のはかり方 #shorts #地学", "約44億年前の小さな結晶 #shorts #科学"],
    lead="西オーストラリアのジャックヒルズで見つかったジルコンの粒には、約44億年前にできたものがあります。地球ができてから約2億年後です。",
    points=["ジャックヒルズのジルコンに、約44億年前（4.40〜4.37億年前）にできたものがある。年代が測られた最古の物質とされる",
            "地球ができたのは約46億年前なので、その約2億年後（自分の計算）",
            "ジルコンはウランを含み、ウランが鉛に変わる割合で年代が分かる",
            "ジルコンはとても丈夫で、数十億年たっても元の成分を保ちやすい"],
    principle=("ウランは一定の速さで鉛に変わっていきます（半減期）。鉱物ができた時にはウランだけがあり、鉛はほぼありません。"
               "だから、今そこにある鉛とウランの割合を測れば、できてからの時間が分かります。ジルコンは丈夫で、ウランを結晶に取り込み、"
               "鉛はほとんど取り込まないため、この方法に向いています。"),
    sources=[("NPR「At 4.4 Billion Years Old, Oz Crystals Confirmed As World's Oldest」", "https://www.npr.org/2014/02/24/280888059/at-4-4-billion-years-old-oz-crystals-confirmed-as-worlds-oldest"),
             ("National Geographic「Searching for the oldest pieces of Earth」", "https://www.nationalgeographic.com/science/article/searching-for-the-oldest-pieces-of-earth"),
             ("Jack Hills（Wikipedia）", "https://en.wikipedia.org/wiki/Jack_Hills"),
             ("画像: Jack Hills (Landsat 5) / Gretarsson / CC BY 4.0", "https://commons.wikimedia.org/wiki/File:Jack_Hills,_Western_Australia_(Landsat_5_TM,_2009-07-14,_detail).jpg"),
             ("画像: Jack Hills detrital zircons BSE micrographs / NASA / パブリックドメイン", "https://commons.wikimedia.org/wiki/File:Jack_Hills_detrital_zircons_BSE_micrographs.jpg"),
             ("地図: Whole world - land and oceans / NASA / パブリックドメイン", "https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg")],
    tags=["ジルコン", "最古の鉱物", "ジャックヒルズ", "年代測定", "ウラン鉛法", "地球の年齢", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#鉱物", "#shorts"],
    pinned="粒の大きさは0.1mmほど。顕微鏡や電子顕微鏡で見ないと分からない小さな結晶です。",
    notes=["約44億年は報道・解説記事（NPR、National Geographic、Wikipedia）の検索結果の抜粋で確認。一次論文（Wilde et al. 2001、Valley et al. 2014）は、この環境では確認していない。",
           "最古の値は研究により4.40〜4.37億年前など幅がある。「約44億年前」と言った。",
           "地球の年齢約46億年は広く知られた値。出典の確認はしていない。「約2億年後」は46−44の自分の計算。",
           "ウラン鉛法の説明は一般的な原理の説明で、今回の検索結果の抜粋には含まれなかった。",
           "画面のジルコン写真は、ジャックヒルズ由来の粒子の電子顕微鏡像（NASA公開）。44億年のその粒そのものではない。大きさは画像の目盛り（100μm）から1mmより小さいと判断した。",
           "ジャックヒルズの位置は、地図上ではおおよその印。"],
)
