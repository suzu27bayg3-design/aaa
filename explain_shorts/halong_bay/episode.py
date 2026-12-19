"""ふしぎな科学 ハロン湾の島々は、どうやってできた？

根拠（検索結果の抜粋。NASA Earth Observatory・UNESCO・Wikipediaのページ本体は未確認）:
- 面積約1,553km²、島は1,969（Wikipedia）／約1,600（IUCN）／1,960（大学ページ）と資料で差
- 石灰岩は約3億9千万〜2億6千万年前に海底で堆積。約4千万年前に断層運動で隆起し、侵食で急な島に（NASA Earth Observatory）
- 沈水したカルスト地形（UNESCO）。海の後退と前進を繰り返してできた（IUCN）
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

H1, H12, H20, SAT = P("ha1.jpg"), P("ha12.jpg"), P("ha20.jpg"), P("ha_sat.jpg")
C_H = "写真: Balon Greyjoy / CC0 / Wikimedia Commons"
C_S = "衛星画像: NASA Earth Observatory / パブリックドメイン（隣のバイトゥロン湾）"

DRAW = {
    "hook": ph(H1, C_H),
    "where": where(20.9, 107.1, "ハロン湾", "ベトナム北部・トンキン湾"),
    "count": numscene(H12, C_H, lambda k: f"{max(1, int(1969 * k)):,}島", 190, "島の数（資料で約1,600〜1,969）", 120),
    "area": ph(H20, C_H, 1.0, 1.1, "面積は約1,553km²"),
    "age": numscene(H1, C_H, lambda k: f"約{max(1, int(39 * k)) / 10:.1f}億年前", 150, "石灰岩が海底に積もった（〜約2.6億年前）", 100),
    "up": ph(H12, C_H, 1.1, 1.0, "約4,000万年前、断層で隆起した"),
    "karst": ph(H20, C_H, 1.12, 1.0, "雨水が石灰岩を溶かし、尖った塔になった"),
    "sea": ph(SAT, C_S, 1.0, 1.1, "谷が海に沈み、塔が島として残った"),
    "fin": ph(H1, C_H, 1.12, 1.0, "海に沈んだカルスト地形"),
}

SCENES = [
    dict(chunks=["ハロン湾の島々は、", "どうやってできた？"], read="ハロンわんの、しまじまは、どうやって、できた。", draw="hook", sfx=[(1, "pop")]),
    dict(chunks=["場所は、", "ベトナム北部。"], read="ばしょは、ベトナム、ほくぶ。", draw="where"),
    dict(chunks=["島の数は、", "約1,600〜1,969。"], read="しまの、かずは、しりょうで、やく、せんろっぴゃく、から、せんきゅうひゃくろくじゅうきゅう。", draw="count", sfx=[(1, "ding")]),
    dict(chunks=["面積は、", "約1,553km²。"], read="めんせきは、やく、せんごひゃくごじゅうさん、へいほうキロメートル。", draw="area"),
    dict(chunks=["石灰岩は、約3.9億〜", "2.6億年前に", "海底で積もった。"], read="しまの、いわは、せっかいがん。やく、さんてんきゅうおく、から、にてんろくおくねんまえに、かいていで、つもった。", draw="age", sfx=[(0, "ding")]),
    dict(chunks=["約4,000万年前、", "断層の動きで", "持ち上がった。"], read="やく、よんせんまんねんまえ、だんそうの、うごきで、もちあがった。", draw="up"),
    dict(chunks=["雨水が石灰岩を", "溶かし、尖った塔に", "なった。"], read="あまみずが、せっかいがんを、とかし、とがった、とうに、なった。", draw="karst"),
    dict(chunks=["海面が上がって、", "谷が海に沈んだ。"], read="かいめんが、あがって、たにが、うみに、しずんだ。", draw="sea"),
    dict(chunks=["沈んだ塔が、", "島として残った。"], read="しずんだ、とうが、しまとして、のこった。", draw="fin"),
]

THUMB = dict(photo="photos/ha1.jpg", focus=0.5, dark=0.25, top=["ハロン湾は"], big=["石灰岩の島", "約1,600〜1,969"],
             bottom=["海に沈んだ地形"], credit=C_H)

PHOTOS = [dict(artist="Balon Greyjoy", license="CC0", page="https://commons.wikimedia.org/wiki/Category:Ha_Long_Bay"),
          dict(artist="NASA Earth Observatory（Joshua Stevens）", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Bai_Tu_Long_Bay.jpeg"),
          dict(artist="NASA", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg")]

META = dict(
    title="ハロン湾の島々はどうやってできた？石灰岩と海面のしくみ #shorts #科学 #地学",
    alt_titles=["ハロン湾はなぜ尖った島だらけ？ #shorts #雑学", "沈んだカルスト地形、ハロン湾 #shorts #地学"],
    lead="ハロン湾の島々は、約3.9億〜2.6億年前に海底で積もった石灰岩が、隆起と溶食を経て、海に沈んでできた地形です。",
    points=["面積は約1,553km²。島の数は資料で約1,600〜1,969と差がある",
            "石灰岩は約3.9億〜2.6億年前に海底で堆積（NASA Earth Observatory）",
            "約4,000万年前に断層運動で隆起し、侵食で急な島になった（NASA Earth Observatory）",
            "UNESCOは「沈水したカルスト地形」と説明している"],
    principle=("石灰岩は、貝やサンゴの殻（炭酸カルシウム）が海底に積もってできた岩です。炭酸を含む雨水にゆっくり溶けるため、"
               "雨の多い気候では尖った塔のような地形（カルスト）になります。その谷の部分に海面の上昇で海水が入り、"
               "残った塔が島として見えるのがハロン湾です。"),
    sources=[("NASA Earth Observatory The Emerald Isles of Ha Long Bay", "https://earthobservatory.nasa.gov/images/149803/the-emerald-isles-of-ha-long-bay"),
             ("UNESCO Ha Long Bay", "https://en.unesco.org/silkroad/silk-road-themes/biosphere-reserve/ha-long-bay"),
             ("IUCN World Heritage Outlook", "https://worldheritageoutlook.iucn.org/node/1128"),
             ("Wikipedia Hạ Long Bay", "https://en.wikipedia.org/wiki/H%E1%BA%A1_Long_Bay"),
             ("写真: Ha Long Bay / Balon Greyjoy / CC0", "https://commons.wikimedia.org/wiki/Category:Ha_Long_Bay"),
             ("衛星画像: Bai Tu Long Bay / NASA Earth Observatory / PD", "https://commons.wikimedia.org/wiki/File:Bai_Tu_Long_Bay.jpeg"),
             ("地図: Whole world - land and oceans / NASA / PD", "https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg")],
    tags=["ハロン湾", "ベトナム", "世界遺産", "石灰岩", "カルスト", "地学", "雑学", "科学", "ふしぎな科学", "shorts"],
    hashtags=["#科学", "#地学", "#ハロン湾", "#雑学", "#shorts"],
    pinned="石灰岩は雨水に溶ける岩。尖った塔の地形（カルスト）になります。",
    notes=["島の数は資料で差がある（Wikipedia 1,969／IUCN 約1,600／大学ページ 1,960）。動画では幅で言った。",
           "年代と隆起はNASA Earth Observatoryの抜粋による。Wikipediaは石灰岩が約5億年かけて形成と述べ、食い違う。NASAの方が具体的なので採用した。",
           "衛星画像は隣のバイトゥロン湾（同じカルスト地形）で、ハロン湾そのものではない。画面に明記した。",
           "「海面上昇で谷が沈んだ」はUNESCOの「沈水カルスト」の説明による。海面上昇の時期や量は動画で言っていない。",
           "「雨水が石灰岩を溶かす」は一般的な説明で、今回の抜粋では確認していない。"],
)
