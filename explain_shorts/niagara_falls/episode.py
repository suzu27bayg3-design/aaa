"""ふしぎな科学 ナイアガラの滝は、どうやってできた？そして動いている？

根拠（検索結果の抜粋。USGS・NY州博物館・大学ページ本体は未確認）:
- 滝の上は硬いロックポート苦灰岩（ドロマイト）、その下はやわらかい頁岩や砂岩。下がえぐられて上が崩れ落ち、滝が後退する
- 滝は約12,000〜12,500年前から後退し、長さ11.4kmのナイアガラ峡谷ができた
- 後退速度は資料で差：最も速い歴史時代は年1m超、現在は流量調整の結果、年0.3m未満（大学の資料）。NY州博物館は500年以上は年3〜5フィート、現在は約1フィート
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

WORLD = P("world.jpg")
C_W = "地図: NASA / パブリックドメイン / Wikimedia Commons"


def where(lat, lon, name, sub, z1=3.6):
    def f(t, lt, dur):
        W, H = WORLD.size
        pos = ((lon + 180) / 360 * W, (90 - lat) / 180 * H)
        lay, tr = R.map_view(WORLD, pos, 2.0, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=z1)
        d = ImageDraw.Draw(lay)
        x, y = tr(*pos)
        ph = (lt % 1.2) / 1.2
        rr = 22 + 70 * ph
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 214, 60, int(230 * (1 - ph))), width=6)
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
        D.label(d, (x, y - 60), name, 52, (255, 255, 255))
        D.label(d, (540, 1790), sub, 44, YEL)
        R.credit(lay, C_W)
        return lay
    return f
GEO, ISS, NARA = P("ni_geo.jpg"), P("ni_iss.jpg"), P("ni_nara.jpg")
C_G = "写真: Gogerr / CC BY-SA 4.0 / Wikimedia Commons"
C_I = "写真: NASA / パブリックドメイン / Wikimedia Commons"
C_N = "写真: George Burns / 米国政府（パブリックドメイン） / Wikimedia Commons"

DRAW = {
    "hook": ph(NARA, C_N),
    "where": where(43.08, -79.07, "ナイアガラの滝", "アメリカとカナダの国境", 4.4),
    "gorge": numscene(ISS, C_I, lambda k: f"長さ{max(1, int(114 * k)) / 10:.1f}km", 170, "滝の下流にできた峡谷", 120),
    "time": ph(NARA, C_N, 1.0, 1.1, "約1万2千年前から、滝は後退している"),
    "rock": ph(GEO, C_G, 1.0, 1.1, "上は硬い苦灰岩、下はやわらかい頁岩"),
    "under": ph(NARA, C_N, 1.12, 1.0, "下がえぐられ、上の岩が崩れ落ちる"),
    "speed": numscene(ISS, C_I, lambda k: "年0.3m未満", 170, "いまの後退の速さ（昔は年1m超）", 120, 1.1, 1.0),
    "start": ph(ISS, C_I, 1.0, 1.1, "氷河が溶け、湖の水が崖から流れ落ちはじめた"),
    "past": ph(GEO, C_G, 1.1, 1.0, "昔の後退は、年1m以上の速さだった"),
    "fin": ph(NARA, C_N, 1.0, 1.12, "滝は、上流へ動き続けている"),
}

SCENES = [
    dict(chunks=["ナイアガラの滝は、", "どうやってできた？"], read="ナイアガラの、たきは、どうやって、できた。", draw="hook", sfx=[(1, "pop")]),
    dict(chunks=["場所は、", "アメリカとカナダの", "国境。"], read="ばしょは、アメリカと、カナダの、こっきょう。", draw="where"),
    dict(chunks=["氷河が溶けたあと、", "湖の水が崖から", "流れ落ちはじめた。"], read="ひょうがが、とけた、あと、みずうみの、みずが、がけから、ながれおちはじめた。", draw="start"),
    dict(chunks=["滝の下流には、", "峡谷が続く。"], read="たきの、かりゅうには、きょうこくが、つづく。", draw="gorge", sfx=[(1, "ding")]),
    dict(chunks=["約1万2千年前から、", "滝は上流へ", "動いてきた。"], read="たきは、やく、いちまんにせんねんまえから、じょうりゅうへ、うごいて、きた。", draw="time"),
    dict(chunks=["上は硬い苦灰岩、", "下はやわらかい", "頁岩。"], read="うえは、かたい、くかいがん、したは、やわらかい、けつがん。", draw="rock"),
    dict(chunks=["下がえぐられて、", "上の岩が", "崩れ落ちる。"], read="したが、えぐられて、うえの、いわが、くずれおちる。", draw="under", sfx=[(2, "rumble")]),
    dict(chunks=["昔の後退は、", "年に1m以上だった。"], read="むかしの、こうたいは、ねんに、いちメートル、いじょう、だった。", draw="past"),
    dict(chunks=["いまの後退は、", "年0.3m未満。"], read="いまの、こうたいは、ねんに、れいてんさんメートル、みまんと、される。", draw="speed", sfx=[(1, "ding")]),
    dict(chunks=["滝は、いまも", "少しずつ動いている。"], read="たきは、いまも、すこしずつ、うごいて、いる。", draw="fin"),
]

THUMB = dict(photo="photos/ni_nara.jpg", focus=0.5, dark=0.25, top=["ナイアガラの滝は"], big=["約1万2千年で", "峡谷11.4km"],
             bottom=["滝が動くしくみ"], credit=C_N)

PHOTOS = [dict(artist="George Burns", license="Public domain (US government)", page="https://commons.wikimedia.org/wiki/File:AERIAL_VIEW_OF_NIAGARA_FALLS_SHOWING_THE_AMERICAN_FALLS_(UPPER_LEFT)_AND_THE_CANADIAN_OR_HORSESHOE_FALLS-_(CENTER)_-_NARA_-_549473_02.jpg"),
          dict(artist="NASA", license="Public domain", page="https://commons.wikimedia.org/wiki/File:ISS064-E-53177_-_View_of_Earth.jpg"),
          dict(artist="Gogerr", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Geology_of_the_Niagara_Gorge.jpg"),
          dict(artist="NASA", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg")]

META = dict(
    title="ナイアガラの滝はどうやってできた？動き続けるしくみ #shorts #科学 #地学",
    alt_titles=["ナイアガラの滝は上流へ動いている #shorts #雑学", "滝の下にできた長さ11.4kmの峡谷 #shorts #地学"],
    lead="ナイアガラの滝は、約1万2千年前から上流へ後退し、長さ約11.4kmの峡谷をつくりました。硬い岩の下のやわらかい岩が削られるためです。",
    points=["滝は約12,000〜12,500年前から後退し、長さ11.4kmの峡谷ができた",
            "上は硬いロックポート苦灰岩、下はやわらかい頁岩と砂岩",
            "後退速度は資料で差：歴史上は年1m超、現在は流量調整のため年0.3m未満（大学の資料）"],
    principle=("川の水は、やわらかい岩のほうが早く削ります。滝のうえに硬い岩、下にやわらかい岩があると、下だけが削られて"
               "えぐれ、張り出した硬い岩が崩れ落ちます。これを繰り返して、滝の位置は少しずつ上流へ動きます。"),
    sources=[("Wikipedia Niagara Escarpment", "https://en.wikipedia.com/wiki/Niagara_limestone"),
             ("ニューヨーク州立博物館 Niagara Falls", "https://nysm.nysed.gov/node/23585"),
             ("SERC Carleton Niagara Falls vignette", "https://serc.carleton.edu/vignettes/collection/25474.html"),
             ("USGS Bulletin 306（ナイアガラの後退速度）", "https://pubs.usgs.gov/bul/0306/report.pdf"),
             ("写真: 滝の空撮 / NARA / PD", "https://commons.wikimedia.org/wiki/File:AERIAL_VIEW_OF_NIAGARA_FALLS_SHOWING_THE_AMERICAN_FALLS_(UPPER_LEFT)_AND_THE_CANADIAN_OR_HORSESHOE_FALLS-_(CENTER)_-_NARA_-_549473_02.jpg"),
             ("写真: ISSからのナイアガラ / NASA / PD", "https://commons.wikimedia.org/wiki/File:ISS064-E-53177_-_View_of_Earth.jpg"),
             ("写真: Geology of the Niagara Gorge / Gogerr / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Geology_of_the_Niagara_Gorge.jpg"),
             ("地図: Whole world - land and oceans / NASA / PD", "https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg")],
    tags=["ナイアガラの滝", "滝", "峡谷", "地学", "雑学", "科学", "ふしぎな科学", "shorts"],
    hashtags=["#科学", "#地学", "#ナイアガラ", "#雑学", "#shorts"],
    pinned="滝の位置は、いまもほんの少しずつ上流へ動いています。",
    notes=["後退速度は資料で大きく異なる（歴史上 年1m超／NY州博物館 500年以上は年3〜5フィート・現在は約1フィート／大学 年0.3m未満）。動画では「いまは年0.3m未満とされる」と言った。",
           "約1万2千年前は資料で12,000〜12,500年前。峡谷の長さ11.4kmもその抜粋による。ページ本体は開けなかった。",
           "「苦灰岩」はロックポート・ドロマイト（硬い層）の訳。",
           "峡谷の写真（ISS）は、滝とナイアガラ川の流れを上から写したもの。峡谷の長さを示す縮尺はない。",
           "ピンの位置は緯度経度から置いたおおよその位置。",
           "「氷河が溶けたあと、湖の水が崖から流れ落ちはじめた」は、滝がトナワンダ湖の排水路として始まったという抜粋の説明を簡単にしたもの。",
           "「昔は年1m以上」は、最も速かった歴史時代の値（大学の資料）。"],
)
