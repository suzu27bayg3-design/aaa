"""ふしぎな科学 ウルルは、なぜ砂漠にぽつんとある？

根拠（検索結果の抜粋。Parks Australia・Wikipedia・IUGSのページ本体は未確認）:
- ウルルとカタ・ジュタは約5億5千万年前に形成が始まった（Parks Australia）。岩の種類はアーコース（長石を多く含む砂岩）
- 標高863m、周りの平地からの高さ348m、大部分は地下にある（Wikipedia）
- 地層はほぼ垂直に傾いている（IUGS Geoheritage）
- 赤い色は表面の鉄の酸化。新鮮な岩は灰色（Wikipedia・旅行記事）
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
YEL = (255, 214, 60)


def P(n):
    return Image.open(os.path.join(_H, "photos", n)).convert("RGB")


def ph(im, credit, z0=1.0, z1=1.12, label=None):
    def f(t, lt, dur):
        lay = R.photo(im, lt, dur, cy=1250, z0=z0, z1=z1, h_max=1000, focus=0.5)
        if label:
            D.label(ImageDraw.Draw(lay), (540, 1790), label, 44, YEL)
        R.credit(lay, credit)
        return lay
    return f


def numscene(im, credit, fn, size, unit, uy=130, z0=1.0, z1=1.1):
    def f(t, lt, dur):
        lay = R.photo(im, lt, dur, cy=1380, z0=z0, z1=z1, h_max=760, focus=0.5)
        k = D.ease(lt / 1.6)
        R.num(lay, (540, 790), fn(k), size, unit, uy)
        R.credit(lay, credit)
        return lay
    return f


def BG():
    return D.sky_bg((30, 22, 20), (10, 8, 8))
HELI, ISS, TOP, ARK = P("ul_heli.jpg"), P("ul_iss.jpg"), P("ul_2003.jpg"), P("ul_ark.jpg")
C_HELI = "写真: Marc Feipel / パブリックドメイン / Wikimedia Commons"
C_ISS = "写真: NASA / パブリックドメイン / Wikimedia Commons"
C_TOP = "写真: Maurus Blank / パブリックドメイン / Wikimedia Commons"
C_ARK = "写真: James St. John / CC BY 2.0 / Wikimedia Commons（アーコースの標本）"


WORLD = P("world.jpg")
C_W = "地図: NASA / パブリックドメイン / Wikimedia Commons"


def where(t, lt, dur):
    W, H = WORLD.size
    pos = (((131.04) + 180) / 360 * W, (90 - (-25.35)) / 180 * H)
    lay, tr = R.map_view(WORLD, pos, 2.0, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=3.6)
    d = ImageDraw.Draw(lay)
    x, y = tr(*pos)
    ph = (lt % 1.2) / 1.2
    rr = 22 + 70 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 214, 60, int(230 * (1 - ph))), width=6)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (x, y - 60), "ウルル", 52, (255, 255, 255))
    D.label(d, (540, 1790), "オーストラリア大陸の、ほぼ中央", 44, YEL)
    R.credit(lay, C_W)
    return lay


DRAW = {"where": where,
    "hook": ph(HELI, C_HELI),
    "height": numscene(HELI, C_HELI, lambda k: f"高さ{max(1, int(348 * k))}m", 170, "周りの平らな土地から（標高863m）", 120),
    "age": numscene(TOP, C_TOP, lambda k: f"約{max(1, int(55 * k)) / 10:.1f}億年前", 170, "できはじめた時期", 120),
    "rock": ph(ARK, C_ARK, 1.0, 1.1, "アーコース＝長石を多く含む砂岩"),
    "tilt": ph(ISS, C_ISS, 1.0, 1.1, "地層は、ほぼ垂直に傾いている"),
    "red": ph(TOP, C_TOP, 1.1, 1.0, "赤いのは、表面の鉄がさびた色"),
    "under": ph(HELI, C_HELI, 1.12, 1.0, "岩の大部分は、地下にある"),
    "elev": ph(HELI, C_HELI, 1.0, 1.1, "標高は863m"),
    "gray": ph(ARK, C_ARK, 1.1, 1.0, "新鮮な岩の色は、灰色"),
    "insel": ph(ISS, C_ISS, 1.0, 1.1, "こうした地形を「インゼルベルク」という"),
    "fin": ph(ISS, C_ISS, 1.12, 1.0, "硬い岩だけが、削られずに残った"),
}

SCENES = [
    dict(chunks=["ウルルは、なぜ", "砂漠にぽつんと", "あるのだろう？"], read="ウルルは、なぜ、さばくに、ぽつんと、あるのだろう。", draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["場所は、", "オーストラリア中央。"], read="ばしょは、オーストラリア、たいりくの、ほぼ、ちゅうおう。", draw="where"),
    dict(chunks=["高さは、", "周りから348m。"], read="たかさは、まわりから、さんびゃくよんじゅうはちメートル。", draw="height", sfx=[(1, "ding")]),
    dict(chunks=["できはじめたのは、", "約5億5千万年前。"], read="できはじめたのは、やく、ごおく、ごせんまんねんまえ。", draw="age", sfx=[(1, "ding")]),
    dict(chunks=["岩は、アーコース。", "長石を多く含む", "砂岩の一種。"], read="いわは、アーコース。ちょうせきを、おおく、ふくむ、さがんの、いっしゅ。", draw="rock"),
    dict(chunks=["もとは水平だった", "地層が、ほぼ", "垂直に傾いている。"], read="もとは、すいへいだった、ちそうが、ほぼ、すいちょくに、かたむいて、いる。", draw="tilt"),
    dict(chunks=["赤いのは、", "表面の鉄が", "さびた色。"], read="あかいのは、ひょうめんの、てつが、さびた、いろ。", draw="red"),
    dict(chunks=["表面をけずった色は、", "本来は灰色。"], read="ひょうめんを、けずった、いろは、ほんらいは、はいいろ。", draw="gray"),
    dict(chunks=["岩の大部分は、", "地下にある。"], read="いわの、だいぶぶんは、ちかに、ある。", draw="under"),
    dict(chunks=["こうした地形を、", "インゼルベルクと", "呼ぶ。"], read="こうした、ちけいを、インゼルベルクと、よぶ。", draw="insel"),
    dict(chunks=["周りがけずられ、", "硬い岩だけが", "残った。"], read="まわりが、けずられ、かたい、いわだけが、のこった。", draw="fin"),
]

THUMB = dict(photo="photos/ul_heli.jpg", focus=0.5, dark=0.25, top=["ウルルは"], big=["高さ348m", "約5.5億年前"],
             bottom=["なぜ砂漠に一つだけ？"], credit=C_HELI)

PHOTOS = [dict(artist="Marc Feipel", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Uluru_(Helicopter_view).jpg"),
          dict(artist="NASA", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Uluru_from_above_Iss049e010638_lrg.jpg"),
          dict(artist="Maurus Blank", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Uluru1_2003-11-21.jpg"),
          dict(artist="James St. John", license="CC BY 2.0", page="https://commons.wikimedia.org/wiki/File:Arkose_with_K-feldspar_(pinkish-orangish)_and_quartz_(gray)_grains.jpg")]

META = dict(
    title="ウルルはなぜ砂漠に一つだけ？高さ348m・約5億年前のしくみ #shorts #科学 #地学",
    alt_titles=["ウルルの岩はなぜ赤い？ #shorts #地学", "ウルルは地下にも続いている #shorts #雑学"],
    lead="ウルルは、周りの平地から348mの岩。約5億5千万年前にできはじめた砂岩で、地層はほぼ垂直に傾き、大部分は地下にあります。",
    points=["約5億5千万年前に形成が始まった。岩の種類はアーコース（Parks Australia）",
            "標高863m、周りの平地からの高さ348m、大部分は地下にある（Wikipedia）",
            "地層はほぼ垂直に傾いている（IUGS Geoheritage）",
            "赤い色は表面の鉄の酸化。新鮮な岩は灰色（Wikipedia・旅行記事）"],
    principle=("砂が積もって固まった岩は、水平な層になります。ウルルの層は、その後の大きな地殻変動で、ほぼ垂直に起こされました。"
               "そのあと、周りのやわらかい岩が風や雨で削られ、硬い岩だけが島のように残った地形を「インゼルベルク」といいます。"
               "岩の赤さは、表面に含まれる鉄がさびた色です。"),
    sources=[("Parks Australia ウルルの地質", "https://parksaustralia.gov.au/uluru/discover/nature/geology"),
             ("Parks Australia 地質のファクトシート", "https://parksaustralia.gov.au/uluru/pub/FS-Geology.pdf"),
             ("IUGS Geoheritage Uluru inselberg", "https://iugs-geoheritage.org/?p=3388"),
             ("Wikipedia Uluru", "https://en.wikipedia.org/wiki/Uluru"),
             ("地図: Whole world - land and oceans（NASA、パブリックドメイン）", "https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg"),
             ("写真: Uluru (Helicopter view) / Marc Feipel / PD", "https://commons.wikimedia.org/wiki/File:Uluru_(Helicopter_view).jpg"),
             ("写真: ISSからのウルル / NASA / PD", "https://commons.wikimedia.org/wiki/File:Uluru_from_above_Iss049e010638_lrg.jpg"),
             ("写真: Uluru1 2003 / Maurus Blank / PD", "https://commons.wikimedia.org/wiki/File:Uluru1_2003-11-21.jpg"),
             ("写真: アーコースの標本 / James St. John / CC BY 2.0", "https://commons.wikimedia.org/wiki/File:Arkose_with_K-feldspar_(pinkish-orangish)_and_quartz_(gray)_grains.jpg")],
    tags=["ウルル", "エアーズロック", "オーストラリア", "世界遺産", "砂岩", "地学", "雑学", "科学", "ふしぎな科学", "shorts"],
    hashtags=["#科学", "#地学", "#ウルル", "#雑学", "#shorts"],
    pinned="ウルルの岩の大部分は、地下にあります。",
    notes=["約5億5千万年前と岩の種類は、検索結果に出たParks Australiaの抜粋による。ページ本体は、この環境から開けなかった。",
           "高さ348mは、周りの平地からの高さ（標高863m）。Wikipediaの記述で、公式ページでは確認できなかった。",
           "「地層は、ほぼ垂直」はIUGS Geoheritageの抜粋による。Parks Australiaの資料は、水平な層が造山運動で傾いたと説明している（抜粋は途中まで）。",
           "「周りが削られ、硬い岩だけが残った」は、インゼルベルクの一般的な説明で、今回の抜粋では確認していない。",
           "岩の標本の写真は別の場所のアーコースで、ウルルの岩そのものではない（「アーコースとは」の説明用）。",
           "ウルルは先住民アナングの聖地。登山は2019年に禁止されている。動画ではふれていない。"],
)
