"""ふしぎな科学 パムッカレの白い棚は、どうやってできた？

根拠（検索結果の抜粋。Wikipedia・EGUブログ・IUCNのページ本体は未確認）:
- 地下で熱せられた水が石灰岩から炭酸カルシウムを溶かし、地表で二酸化炭素が抜けて沈殿（Wikipedia）。沈殿直後はゼリー状で、時間とともに固まる
- 段丘は長さ約2,700m、幅約600m、高さ約160m（Wikipedia）。約40万年前から形成（EGUブログ）
- 水源の水温は35〜60℃（EGUブログ）。Wikipediaは泉により35〜100℃
- 1988年に世界遺産登録（Wikipedia）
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
OVER, Y67, TRAV = P("pa_over.jpg"), P("pa_1967.jpg"), P("pa_trav.jpg")
C_O = "写真: shankar s. / CC BY 2.0 / Wikimedia Commons"
C_Y = "写真: Lorenz King / CC BY-SA 4.0 / Wikimedia Commons"
C_T = "写真: Irdelix / CC BY-SA 4.0 / Wikimedia Commons"

DRAW = {
    "hook": ph(TRAV, C_T),
    "where": where(37.92, 29.12, "パムッカレ", "トルコ南西部", 4.4),
    "size": numscene(OVER, C_O, lambda k: f"長さ約{max(1, int(2700 * k)):,}m", 150, "白い段丘の大きさ（幅約600m・高さ約160m）", 100),
    "water": ph(TRAV, C_T, 1.0, 1.1, "温泉の水温は、水源で約35〜60℃"),
    "age": numscene(Y67, C_Y, lambda k: f"約{max(1, int(40 * k))}万年前", 170, "から、白い棚が育ってきた", 120),
    "co2": ph(OVER, C_O, 1.1, 1.0, "地表で二酸化炭素が抜け、石灰が沈む"),
    "co2x": ph(OVER, C_O, 1.0, 1.1, "石灰岩の成分＝炭酸カルシウム"),
    "hard": ph(Y67, C_Y, 1.0, 1.1, "最初はゼリー状。やがて固まる"),
    "fin": ph(TRAV, C_T, 1.12, 1.0, "1988年に世界遺産に登録"),
}

SCENES = [
    dict(chunks=["パムッカレの白い棚は、", "どうやってできた？"], read="パムッカレの、しろい、たなは、どうやって、できた。", draw="hook", sfx=[(1, "pop")]),
    dict(chunks=["場所は、", "トルコ南西部。"], read="ばしょは、トルコ、なんせいぶ。", draw="where"),
    dict(chunks=["白い段丘は、", "長さ約2,700m。"], read="しろい、だんきゅうは、ながさ、やく、にせんななひゃくメートル。", draw="size", sfx=[(1, "ding")]),
    dict(chunks=["湧く温泉の水温は、", "約35〜60℃。"], read="わく、おんせんの、すいおんは、やく、さんじゅうご、から、ろくじゅうど。", draw="water"),
    dict(chunks=["約40万年前から、", "棚が育ってきた。"], read="やく、よんじゅうまんねんまえから、たなが、そだって、きた。", draw="age", sfx=[(1, "ding")]),
    dict(chunks=["湧き水は、", "石灰岩の成分を", "溶かしている。"], read="わきみずは、せっかいがんから、たんさんカルシウムを、とかして、いる。", draw="co2x"),
    dict(chunks=["地表で二酸化炭素が", "抜けると、", "石灰が沈む。"], read="ちひょうで、にさんかたんそが、ぬけると、せっかいが、しずむ。", draw="co2"),
    dict(chunks=["沈んだ石灰は、", "最初はゼリー状。", "やがて固まる。"], read="しずんだ、せっかいは、さいしょは、ゼリーじょう。やがて、かたまる。", draw="hard"),
    dict(chunks=["1988年に、", "世界遺産になった。"], read="せんきゅうひゃくはちじゅうはちねんに、せかいいさんに、なった。", draw="fin"),
]

THUMB = dict(photo="photos/pa_trav.jpg", focus=0.5, dark=0.2, top=["パムッカレは"], big=["長さ約2,700m", "約40万年前から"],
             bottom=["白い棚ができるしくみ"], credit=C_T)

PHOTOS = [dict(artist="Irdelix", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Denizli-pamukkale-travertine.jpg"),
          dict(artist="shankar s.", license="CC BY 2.0", page="https://commons.wikimedia.org/wiki/File:Broad_overview_of_the_calcium_pools_(16309668022).jpg"),
          dict(artist="Lorenz King", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:1967_Pamukkale_terraces.jpg"),
          dict(artist="NASA", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg")]

META = dict(
    title="パムッカレの白い棚はどうやってできた？温泉と石灰のしくみ #shorts #科学 #地学",
    alt_titles=["パムッカレはなぜ白い？ #shorts #雑学", "温泉が作る白い段丘 #shorts #地学"],
    lead="パムッカレの白い段丘は、温泉水に溶けていた炭酸カルシウムが、地表で沈んで固まったものです。長さ約2,700m、約40万年かけて育ちました。",
    points=["段丘は長さ約2,700m、幅約600m、高さ約160m（Wikipedia）",
            "約40万年前から形成（EGUブログ）",
            "水源の水温は約35〜60℃（EGUブログ）。泉により35〜100℃とする資料もある",
            "1988年に世界遺産に登録"],
    principle=("雨水が地下で温められ、石灰岩から炭酸カルシウムを溶かし込みます。この温泉水が地表に出ると、水に溶けていた"
               "二酸化炭素が空気中へ抜けて、溶けきれなくなった炭酸カルシウムが沈みます。炭酸の抜けた炭酸水に似ていて、"
               "沈んだものが何万年も積み重なって、白い棚になります。"),
    sources=[("Wikipedia Pamukkale", "https://en.wikipedia.org/wiki/Pamukkale"),
             ("EGU Blog（形成と水温）", "https://blogs.egu.eu/geolog/?p=10165"),
             ("NASA Earth Observatory Turkey's Cotton Castle", "https://earthobservatory.nasa.gov/images/149127/turkeys-cotton-castle"),
             ("IUCN World Heritage Outlook Hierapolis-Pamukkale", "https://worldheritageoutlook.iucn.org/node/1111"),
             ("写真: Denizli-pamukkale-travertine / Irdelix / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Denizli-pamukkale-travertine.jpg"),
             ("写真: Broad overview of the calcium pools / shankar s. / CC BY 2.0", "https://commons.wikimedia.org/wiki/File:Broad_overview_of_the_calcium_pools_(16309668022).jpg"),
             ("写真: 1967 Pamukkale terraces / Lorenz King / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:1967_Pamukkale_terraces.jpg"),
             ("地図: Whole world - land and oceans / NASA / PD", "https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg")],
    tags=["パムッカレ", "トルコ", "世界遺産", "石灰華", "温泉", "地学", "雑学", "科学", "ふしぎな科学", "shorts"],
    hashtags=["#科学", "#地学", "#パムッカレ", "#雑学", "#shorts"],
    pinned="パムッカレは「綿の城」という意味のトルコ語です。",
    notes=["水温は資料で差がある（水源で35〜60℃／泉により35〜100℃）。動画では「水源で約35〜60℃」と言った。",
           "「約40万年前から」はEGUブログの抜粋による。段丘の大きさ（長さ2,700m・幅600m・高さ160m）はWikipediaの記述。ページ本体は開けなかった。",
           "「炭酸の抜けた炭酸水に似ている」は一般的なたとえで、抜粋の記述ではない。",
           "「綿の城」の意味は一般に知られた説明で、今回確認していない。動画では言っていない。",
           "写真は温泉が染め出した白い棚。1967年の写真は、昔の姿の記録。",
           "ピンの位置は緯度経度から置いたおおよその位置。"],
)
