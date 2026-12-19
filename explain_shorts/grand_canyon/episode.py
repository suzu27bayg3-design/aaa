"""ふしぎな科学 グランドキャニオンは、どうやってできた？

根拠（検索結果の抜粋。NPS・USGSのページ本体は未確認）:
- 長さ277マイル、幅は最大18マイル（NPS）。km換算は自分の計算（277×1.609≒446km、18×1.609≒29km）
- 深さは約1マイル（NPS）。約1.6km
- 最も古い岩は18億年前（NPS）。露出する地層は約2億〜約20億年前（Wikipedia）
- コロラド川が約500万〜600万年前から削っている（NPS、LiveScience）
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
MILE, RED, STS, VISH = P("gc_mile.jpg"), P("gc_red.jpg"), P("gc_sts.jpg"), P("gc_vish.jpg")
C_MILE = "写真: Don Graham / CC BY-SA 2.0 / Wikimedia Commons"
C_RED = "写真: National Park Service / パブリックドメイン / Wikimedia Commons"
C_STS = "写真: NASA / パブリックドメイン / Wikimedia Commons"
C_VISH = "写真: Erin Whittaker, National Park Service / CC BY 2.0 / Wikimedia Commons"


WORLD = P("world.jpg")
C_W = "地図: NASA / パブリックドメイン / Wikimedia Commons"


def where(t, lt, dur):
    W, H = WORLD.size
    pos = (((-112.1) + 180) / 360 * W, (90 - (36.1)) / 180 * H)
    lay, tr = R.map_view(WORLD, pos, 2.0, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=3.6)
    d = ImageDraw.Draw(lay)
    x, y = tr(*pos)
    ph = (lt % 1.2) / 1.2
    rr = 22 + 70 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 214, 60, int(230 * (1 - ph))), width=6)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (x, y - 60), "グランドキャニオン", 52, (255, 255, 255))
    D.label(d, (540, 1790), "アメリカ合衆国・アリゾナ州", 44, YEL)
    R.credit(lay, C_W)
    return lay


DRAW = {"where": where,
    "hook": ph(MILE, C_MILE),
    "length": numscene(STS, C_STS, lambda k: f"約{max(1, int(446 * k))}km", 190, "長さ（幅は最大で約29km）", 120),
    "layers": ph(RED, C_RED, 1.0, 1.1, "岩が横に何層も重なっている"),
    "depth": numscene(MILE, C_MILE, lambda k: f"約{max(1, int(16 * k)) / 10:.1f}km", 190, "深さ（約1マイル）", 120),
    "vish": ph(VISH, C_VISH, 1.0, 1.1, "谷の底にある、いちばん古い岩"),
    "age": numscene(VISH, C_VISH, lambda k: f"約{max(1, int(18 * k))}億年前", 170, "いちばん古い岩ができた時期", 120),
    "river": ph(STS, C_STS, 1.1, 1.0, "約500万〜600万年前から、川が削り続けている"),
    "width": ph(MILE, C_MILE, 1.12, 1.0, "幅は、最大で約29km"),
    "water": ph(STS, C_STS, 1.0, 1.1, "流れる水が、岩や砂を運び去る"),
    "span": ph(RED, C_RED, 1.1, 1.0, "地層の年代は、約2億〜約20億年前"),
    "fin": ph(RED, C_RED, 1.12, 1.0, "谷の壁は、地球の歴史のページ"),
}

SCENES = [
    dict(chunks=["グランドキャニオンは、", "どうやってできた？"], read="グランドキャニオンは、どうやって、できた。", draw="hook", sfx=[(1, "pop")]),
    dict(chunks=["場所は、アメリカ", "アリゾナ州。"], read="ばしょは、アメリカ、アリゾナしゅう。", draw="where"),
    dict(chunks=["長さは、", "約446km。"], read="ながさは、やく、よんひゃくよんじゅうろくキロ。", draw="length", sfx=[(1, "ding")]),
    dict(chunks=["幅は、最大で", "約29km。"], read="はばは、さいだいで、やく、にじゅうきゅうキロ。", draw="width"),
    dict(chunks=["谷の壁には、", "岩の層が", "重なっている。"], read="たにの、かべには、いわの、そうが、かさなって、いる。", draw="layers"),
    dict(chunks=["深さは、", "約1.6km。"], read="ふかさは、やく、いってんろくキロ。", draw="depth", sfx=[(1, "ding")]),
    dict(chunks=["層は、下にいくほど", "古い。"], read="そうは、したに、いくほど、ふるい。", draw="vish"),
    dict(chunks=["谷の底の岩は、", "約18億年前。"], read="たにの、そこの、いわは、やく、じゅうはちおくねんまえ。", draw="age", sfx=[(1, "ding")]),
    dict(chunks=["コロラド川が、", "約500万〜600万年前から", "削り続けている。"], read="コロラドがわが、やく、ごひゃくまん、から、ろっぴゃくまんねんまえから、けずりつづけて、いる。", draw="river"),
    dict(chunks=["流れる水が、", "岩や砂を", "運び去るから。"], read="ながれる、みずが、いわや、すなを、はこびさるから。", draw="water"),
    dict(chunks=["川が削るほど、", "古い層が", "むき出しになる。"], read="かわが、けずるほど、ふるい、そうが、むきだしに、なる。", draw="fin"),
]

THUMB = dict(photo="photos/gc_mile.jpg", focus=0.6, dark=0.25, top=["グランドキャニオンは"], big=["長さ約446km", "深さ約1.6km"],
             bottom=["できかたと岩の年齢"], credit=C_MILE)

PHOTOS = [dict(artist="Don Graham", license="CC BY-SA 2.0", page="https://commons.wikimedia.org/wiki/File:A_Mile_Deep_and_Still_Carving,_Grand_Canyon,_AZ_2015_(27562972103).jpg"),
          dict(artist="National Park Service", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Redwall,_Temple_Butte_and_Muav_formations_in_Grand_Canyon.jpg"),
          dict(artist="NASA", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Grand_Canyon_autumn_STS61A-48-91.jpg"),
          dict(artist="Erin Whittaker, National Park Service", license="CC BY 2.0", page="https://commons.wikimedia.org/wiki/File:Grand_Canyon_Trail_of_Time_-_Folded_Vishnu_basement_rock.jpg")]

META = dict(
    title="グランドキャニオンはどうやってできた？長さ・深さ・岩の年齢 #shorts #科学 #地学",
    alt_titles=["グランドキャニオンの岩は何億年前？ #shorts #地学", "コロラド川が削った谷のしくみ #shorts #科学"],
    lead="グランドキャニオンは、長さ約446km、深さ約1.6km。谷の底の岩は約18億年前のもので、コロラド川が約500万〜600万年前から削り続けています。",
    points=["長さ277マイル（約446km）、幅は最大18マイル（約29km）（NPS。km換算は自分の計算）",
            "深さは約1マイル（約1.6km）（NPS）",
            "最も古い岩は約18億年前（NPS）",
            "コロラド川が約500万〜600万年前から削り続けている（NPS）"],
    principle=("川は流れる水の力で、底や岸の岩を削ります。大地がゆっくり持ち上がる土地では、川が持ち上がる速さに負けずに"
               "深く削り込み、谷になります。岩は、泥や砂が水平に積み重なってできるので、下の層ほど古くなります。"
               "谷の壁の縞模様は、その古い順の記録です。"),
    sources=[("USGS グランドキャニオンの地質", "https://www.usgs.gov/geology-and-ecology-of-national-parks/geology-grand-canyon-national-park"),
             ("NPS Geologic Formations", "https://home.nps.gov/grca/learn/nature/geologicformations.htm"),
             ("NPS Fly-through（長さと幅）", "https://home.nps.gov/grca/learn/photosmultimedia/fly-through.htm"),
             ("Live Science グランドキャニオンの事実", "https://www.livescience.com/31903-amazing-grand-canyon-facts.html"),
             ("地図: Whole world - land and oceans（NASA、パブリックドメイン）", "https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg"),
             ("写真: A Mile Deep and Still Carving / Don Graham / CC BY-SA 2.0", "https://commons.wikimedia.org/wiki/File:A_Mile_Deep_and_Still_Carving,_Grand_Canyon,_AZ_2015_(27562972103).jpg"),
             ("写真: 地層（NPS、パブリックドメイン）", "https://commons.wikimedia.org/wiki/File:Redwall,_Temple_Butte_and_Muav_formations_in_Grand_Canyon.jpg"),
             ("写真: 衛星からの写真（NASA、パブリックドメイン）", "https://commons.wikimedia.org/wiki/File:Grand_Canyon_autumn_STS61A-48-91.jpg"),
             ("写真: 谷の底の古い岩（NPS、CC BY 2.0）", "https://commons.wikimedia.org/wiki/File:Grand_Canyon_Trail_of_Time_-_Folded_Vishnu_basement_rock.jpg")],
    tags=["グランドキャニオン", "コロラド川", "地層", "世界遺産", "地学", "雑学", "科学", "ふしぎな科学", "shorts"],
    hashtags=["#科学", "#地学", "#グランドキャニオン", "#雑学", "#shorts"],
    pinned="地層は、下ほど古い。谷の壁は、その記録です。",
    notes=["長さ・幅・古い岩の年代・削り始めの時期は、検索結果に出たNPSなどの抜粋で確認した。ページ本体は、この環境から開けなかった。",
           "kmへの換算は自分の計算。深さは「約1マイル」（NPS）をkmにして約1.6kmと言った。最大深度の別の数値は確認できなかったので使っていない。",
           "「いちばん古い岩」は、NPSの「谷でいちばん古い岩は18億年前」による。",
           "谷の底の岩の写真は、記念碑に飾られた展示の岩（折りたたまれたビシュヌ基盤岩）で、谷の底そのものの写真ではない。",
           "川が削り始めた時期は研究者で意見が違う（約500万〜600万年前は、NPSなどが示す通説）。「とされる」の意味で言った。",
           "「持ち上がる土地で川が深く削る」は一般的な説明で、今回の抜粋には含まれない。"],
)
