"""ふしぎな科学 標高0mはどこ？ 水準原点は地震で変わった

事実の根拠（国土地理院・国土交通省。検索結果の抜粋で確認。ページ本体は環境の都合で開けず）:
- 日本の標高は、東京湾の平均海面を基準（0m）にしている
- 日本水準原点は東京・永田町。1891年に、東京湾平均海面を基準に標高24.5000mと決められた
- 関東地震（1923年）後の1928年に24.4140m、東北地方太平洋沖地震後の2011年10月に24.3900mへ改定
- 24.5000 − 24.3900 ＝ 0.11m（約11cm）は自分の計算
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
BENCH, RELIEF = _P("bench.jpg"), _P("relief.jpg")
YEL = (255, 214, 60)
CR_B = "写真: Kugel / CC BY-SA 4.0 / Wikimedia Commons（久高島の水準点）"
CR_M = "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons"


def _px(lat, lon):
    return 135 + (lon - 125) * 43.1, 132 + (45 - lat) * 51.9


BAY = _px(35.55, 139.95)      # 東京湾
GENTEN = _px(35.675, 139.745)  # 日本水準原点（永田町）


def BG():
    return D.sky_bg((18, 34, 60), (8, 12, 24))


def hook(t, lt, dur):
    lay = R.photo(BENCH, lt, dur, cy=1280, z0=1.0, z1=1.12, h_max=1000, focus=0.45)
    R.credit(lay, CR_B)
    return lay


def bay(t, lt, dur):
    lay, tr = R.map_view(RELIEF, BAY, 3.2, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=3.6)
    d = ImageDraw.Draw(lay)
    x, y = tr(*BAY)
    ph = (t * 0.9) % 1
    rr = 24 + 60 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(80, 170, 255, int(230 * (1 - ph))), width=6)
    D.label(d, (x + 20, y + 60), "東京湾", 62, (255, 255, 255), anchor="lm")
    D.label(d, (540, 830), "基準は、東京湾の平均海面", 58, YEL)
    R.credit(lay, CR_M)
    return lay


def origin(t, lt, dur):
    lay, tr = R.map_view(RELIEF, GENTEN, 3.4, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=3.8)
    d = ImageDraw.Draw(lay)
    x, y = tr(*GENTEN)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (x - 30, y - 50), "水準原点", 56, (255, 255, 255), anchor="rm")
    D.label(d, (540, 830), "高さの出発点は、東京の一点", 58, YEL)
    R.credit(lay, CR_M)
    return lay


def value(t, lt, dur):
    """数字の場面：24.5000m → 24.3900m"""
    lay, tr = R.map_view(RELIEF, GENTEN, 3.8, cy=1250, h=1000, lt=lt, dur=dur)
    d = ImageDraw.Draw(lay)
    x, y = tr(*GENTEN)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    k = D.ease(lt / 1.8)
    v = 24.5 - 0.11 * k
    R.num(lay, (540, 790), f"{v:.4f}m", 200, "水準原点の標高", 150)
    R.credit(lay, CR_M)
    return lay


def diff(t, lt, dur, hold=False):
    lay, tr = R.map_view(RELIEF, GENTEN, 3.8, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=3.2)
    k = 1.0 if hold else D.ease(lt / 1.4)
    R.num(lay, (540, 790), f"約{int(11 * k)}cm", 230, "24.5000m → 24.3900m", 160)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1780), "大きな地震の地殻変動で、値が改定された", 40, YEL)
    R.credit(lay, CR_M)
    return lay


def geoid(t, lt, dur):
    lay, tr = R.map_view(RELIEF, _px(35.5, 138.5), 1.1, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.0)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 830), "標高0m ＝ 海面を陸の下までのばした面", 52, YEL)
    R.credit(lay, CR_M)
    return lay


def fin(t, lt, dur):
    lay = R.photo(BENCH, lt, dur, cy=1280, z0=1.12, z1=1.0, h_max=1000, focus=0.45)
    D.label(ImageDraw.Draw(lay), (540, 1790), "水準点が全国で、高さをつないでいる", 46, YEL)
    R.credit(lay, CR_B)
    return lay


DRAW = {"hook": hook, "bay": bay, "origin": origin, "value": value, "diff": diff, "diff2": lambda t, lt, dur: diff(t, lt, dur, True), "geoid": geoid, "fin": fin}

SCENES = [
    dict(chunks=["標高0mは、", "どこの高さの", "ことだろう？"], read="ひょうこう、ゼロメートルは、どこの、たかさの、ことだろう。", draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["基準は、", "東京湾の", "平均の海面。", "潮の満ち引きを", "ならした高さ。"], read="きじゅんは、とうきょうわんの、へいきんの、かいめん。しおの、みちひきを、ならした、たかさ。", draw="bay"),
    dict(chunks=["高さの出発点は、", "東京の", "水準原点。"], read="たかさの、しゅっぱつてんは、とうきょうの、すいじゅんげんてん。", draw="origin"),
    dict(chunks=["その標高は、", "今は24.3900m。"], read="その、ひょうこうは、いまは、にじゅうよんてん、さんきゅうゼロゼロ、メートル。", draw="value", sfx=[(1, "ding")]),
    dict(chunks=["最初の値より、", "約11cm低い。"], read="さいしょの、あたいより、やく、じゅういち、センチ、ひくい。", draw="diff", sfx=[(1, "ding")]),
    dict(chunks=["関東と東北の", "大地震で、", "値が改定された。"], read="かんとうと、とうほくの、おおじしんで、あたいが、かいていされた。", draw="diff2"),
    dict(chunks=["標高0mは、", "海面を陸まで", "のばした面。"], read="ひょうこう、ゼロメートルは、かいめんを、りくまで、のばした、めん。", draw="geoid"),
    dict(chunks=["全国の水準点が、", "高さをつなぐ。"], read="ぜんこくの、すいじゅんてんが、たかさを、つなぐ。", draw="fin"),
]

THUMB = dict(photo="photos/bench.jpg", focus=0.5, dark=0.25, top=["標高0mは"], big=["どこの高さ？", "基準は東京湾"],
             bottom=["水準原点 24.3900m"], credit="写真: Kugel / CC BY-SA 4.0 / Wikimedia Commons")

PHOTOS = [dict(artist="Kugel", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Bench_mark_on_Kudaka_Island_202401.jpg"),
          dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")]

META = dict(
    title="標高0mはどこの高さ？日本水準原点と東京湾平均海面 #shorts #科学 #地学",
    alt_titles=["標高の基準はどう決まる？ #shorts #地学", "水準原点は地震で11cm低くなった？標高の改定 #shorts #科学"],
    lead="日本の標高は、東京湾の平均海面を0mとして数えます。その出発点が、東京・永田町の日本水準原点（標高24.3900m）です。",
    points=["標高は、東京湾の平均海面（ジオイド）を基準の0mとして数える（国土地理院）",
            "日本水準原点（東京・永田町）の標高は、1891年に24.5000mと決められた",
            "関東地震（1923年）後の1928年に24.4140m、東北地方太平洋沖地震後の2011年10月に24.3900mへ改定された",
            "24.5000−24.3900＝0.11m。約11cm低い値になった（自分の計算）",
            "全国の水準点が、水準測量でこの高さをつないでいる"],
    principle=("標高は、「海面を陸の下までのばした面（ジオイド）」からの高さです。日本ではその面を東京湾の平均海面に合わせ、"
               "東京の水準原点に高さを刻み、そこから水準測量（目盛りの棒を水平な視線で読み比べる測量）で全国へ高さをつないできました。"
               "大地震で地面が動くと基準点の高さの値も変わるので、国土地理院は値を改定します。"),
    sources=[("国土地理院「日本水準原点」", "https://www.gsi.go.jp/sokuchikijun/suijun-genten.html"),
             ("国土地理院「験潮場・日本水準原点」", "https://www.gsi.go.jp/kanshi/tide_presen.html"),
             ("国土地理院「ジオイド・モデルの概要」", "https://www.gsi.go.jp/buturisokuchi/grageo_geoidmodeling.html"),
             ("国土地理院「標高の改定（2024）」", "https://www.gsi.go.jp/sokuchikijun/hyoko2024rev.html"),
             ("写真: Bench mark on Kudaka Island / Kugel / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Bench_mark_on_Kudaka_Island_202401.jpg"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")],
    tags=["標高", "水準原点", "東京湾平均海面", "ジオイド", "水準測量", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#標高", "#shorts"],
    pinned="近くの水準点（標識のある小さな金属標）を探してみてください。国土地理院の地図で場所を確認できます。",
    notes=["水準原点の値（24.5000m→24.4140m→24.3900m）は国土地理院・国土交通省の説明として検索結果の抜粋で確認。ページ本体は、この環境から開けなかった。",
           "「約11cm」は24.5000−24.3900の自分の計算。原点自体の地面が11cm沈んだ、とまでは断定せず、「地殻変動で値が改定された」と書いた。",
           "水準原点の場所は、東京都の資料に「永田町一丁目 憲政記念公園内」とあり、国土地理院は創設時を「旧陸地測量部内」と記すなど表記に違いがある。動画では「東京・永田町」とだけ言った。",
           "地図の赤い点は、水準原点の位置の目安。写真は沖縄・久高島の水準点（東京の原点ではない）。画面にもそう書いた。",
           "離島の一部は独自の平均海面を標高の基準にしている。動画では扱っていない。",
           "東北地方太平洋沖地震（災害）に触れるが、数字は値の改定だけで、落ち着いた言葉にした。"],
)
