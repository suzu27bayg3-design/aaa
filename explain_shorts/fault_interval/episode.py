"""ふしぎな科学 活断層は、何年に1回動く？（野島断層の例）

根拠（検索結果の抜粋で確認。ページ本体は未確認）:
- 淡路島西岸区間（野島断層を含む）の平均活動間隔は約1,800〜2,500年（地震本部。2026年改訂版では未確認）
- 1995年兵庫県南部地震（M7.3）で野島断層に地表のずれ（地震本部・気象台）
- 地表のずれは1〜2.5m（広島大学のページ）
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
YEL = (255, 214, 60)
CR_M = "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons"


def _px(lat, lon):
    return 135 + (lon - 125) * 43.1, 132 + (45 - lat) * 51.9

RELIEF = _P("relief.jpg")
N1, N2, N3 = _P("noj1.jpg"), _P("noj2.jpg"), _P("noj3.jpg")
CR_P = "写真: 明芳 松岡 / CC BY-SA 4.0 / Wikimedia Commons"
A = _px(34.6, 135.0)


def BG():
    return D.sky_bg((24, 24, 30), (8, 8, 12))


def _ph(im, z0, z1, label=None):
    def f(t, lt, dur):
        lay = R.photo(im, lt, dur, cy=1250, z0=z0, z1=z1, h_max=1000, focus=0.5)
        if label:
            D.label(ImageDraw.Draw(lay), (540, 1790), label, 44, YEL)
        R.credit(lay, CR_P)
        return lay
    return f


def quake(t, lt, dur):
    lay, tr = R.map_view(RELIEF, A, 3.6, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=4.4)
    d = ImageDraw.Draw(lay)
    x, y = tr(*A)
    ph = (lt % 2.4) / 2.4
    rr = 20 + 130 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 90, 60, int(240 * (1 - ph))), width=7)
    d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (x + 40, y - 40), "淡路島（野島断層）", 44, (255, 255, 255), anchor="lm")
    R.num(lay, (540, 790), "1995年", 190, "兵庫県南部地震（M7.3）", 140)
    R.credit(lay, CR_M)
    return lay


def slip(t, lt, dur):
    lay = R.photo(N3, lt, dur, cy=1380, z0=1.0, z1=1.12, h_max=760, focus=0.5)
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 790), f"約{max(1, int(2 * k))}m", 190, "地表に出たずれ（1〜2.5m）", 140)
    R.credit(lay, CR_P)
    return lay


def interval(t, lt, dur):
    lay = R.photo(N2, lt, dur, cy=1380, z0=1.12, z1=1.0, h_max=760, focus=0.5)
    k = D.ease(lt / 1.8)
    R.num(lay, (540, 790), f"{max(1, int(1800 * k)):,}〜{max(1, int(2500 * k)):,}年", 120, "動く間隔の目安（平均）", 120)
    R.credit(lay, CR_P)
    return lay


def life(t, lt, dur):
    lay = R.photo(N1, lt, dur, cy=1380, z0=1.0, z1=1.1, h_max=760, focus=0.5)
    k = D.ease(lt / 1.6)
    R.num(lay, (540, 790), f"約{max(1, int(22 * k))}〜{max(1, int(31 * k))}倍", 170, "人の一生（80年）と比べると", 130)
    R.credit(lay, CR_P)
    return lay


def why(t, lt, dur):
    lay = R.photo(N2, lt, dur, cy=1250, z0=1.0, z1=1.1, h_max=1000, focus=0.5)
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.6)
    D.arrow(d, (300, 900), (300 + 150 * k, 900), (255, 150, 80), 20)
    D.arrow(d, (780, 1000), (780 - 150 * k, 1000), (255, 150, 80), 20)
    D.label(d, (540, 1790), "岩にひずみがたまり、限界で一気にずれる", 44, YEL)
    R.credit(lay, CR_P)
    return lay


DRAW = {"hook": _ph(N1, 1.0, 1.12), "what": _ph(N2, 1.1, 1.0, "活断層＝今後も動くと考えられる断層"), "quake": quake,
        "slip": slip, "interval": interval, "life": life, "why": why, "fin": _ph(N3, 1.12, 1.0, "同じ断層が動くまで、千年単位")}

SCENES = [
    dict(chunks=["活断層は、", "何年に1回", "動くのだろう？"], read="かつだんそうは、なんねんに、いっかい、うごくのだろう。", draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["活断層とは、", "今後も動くと", "考えられる断層。"], read="かつだんそうとは、こんごも、うごくと、かんがえられる、だんそう。", draw="what"),
    dict(chunks=["1995年、", "淡路島の断層が", "地震で動いた。"], read="せんきゅうひゃくきゅうじゅうごねん、あわじしまの、だんそうが、じしんで、うごいた。", draw="quake", sfx=[(0, "rumble")]),
    dict(chunks=["地表のずれは、", "1〜2.5m。"], read="ちひょうの、ずれは、いち、から、にてんごメートル。", draw="slip", sfx=[(1, "ding")]),
    dict(chunks=["ずれ方は、", "横にずれる", "「右横ずれ」。"], read="ずれかたは、よこに、ずれる、みぎよこずれ。", draw="hook"),
    dict(chunks=["次に動くまでの", "平均は、約1,800〜", "2,500年とされる。"], read="つぎに、うごくまでの、へいきんは、やく、せんはっぴゃく、から、にせんごひゃくねんと、される。", draw="interval", sfx=[(1, "ding")]),
    dict(chunks=["プレートの力で", "岩にひずみがたまり、", "一気にずれる。"], read="プレートの、ちからで、いわに、ひずみが、たまり、いっきに、ずれる。", draw="why"),
    dict(chunks=["同じ断層が動くまで、", "千年単位の時間がかかる。"], read="おなじ、だんそうが、うごくまで、せんねんたんいの、じかんが、かかる。", draw="fin"),
]

THUMB = dict(photo="photos/noj1.jpg", focus=0.5, dark=0.3, top=["活断層は"], big=["何年に1回", "動く？"],
             bottom=["野島断層の例"], credit="写真: 明芳 松岡 / CC BY-SA 4.0 / Wikimedia Commons")

PHOTOS = [dict(artist="明芳 松岡", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/Category:Nojima_Fault"),
          dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")]

META = dict(
    title="活断層は何年に1回動く？野島断層の例としくみ #shorts #科学 #防災",
    alt_titles=["活断層の動く間隔と、ずれのしくみ #shorts #地学", "野島断層から考える、活断層の間隔 #shorts #科学"],
    lead="活断層は、今後も動くと考えられる断層です。野島断層を含む区間の平均活動間隔は、約1,800〜2,500年とされています。",
    points=["1995年兵庫県南部地震（M7.3）で、淡路島北部の野島断層に地表のずれが現れた",
            "地表のずれは1〜2.5m（広島大学のページ）",
            "淡路島西岸区間（野島断層を含む）の平均活動間隔は約1,800〜2,500年（地震本部）",
            "野島断層は右横ずれ（IUGS Geoheritageの紹介ページ）"],
    principle=("プレートが動き続けるため、地下の岩には少しずつ力（ひずみ）がたまります。岩が耐えられる限界を超えると、"
               "断層に沿って一気にずれて地震になります。ひずみがたまるには時間がかかるので、同じ断層が動く間隔は"
               "千年単位と長く、これを平均活動間隔といいます。"),
    sources=[("地震本部 六甲・淡路島断層帯の長期評価", "https://jishin.go.jp/main/chousa/katsudansou_pdf/79_rokko_awaji.pdf"),
             ("地震本部 六甲・淡路島断層帯", "https://jishin.go.jp/regional_seismicity/rs_katsudanso/f079_rokko_awaji/"),
             ("神戸地方気象台 兵庫県の地震活動と活断層", "https://www.data.jma.go.jp/kobe-c/bousai/higaijishin/fault.html"),
             ("広島大学 1995年兵庫県南部地震と野島断層", "https://home.hiroshima-u.ac.jp/kojiok/nojimaeq.htm"),
             ("IUGS Geoheritage Nojima Fault", "https://iugs-geoheritage.org/?p=3371"),
             ("写真: Category:Nojima Fault / 明芳 松岡 / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/Category:Nojima_Fault"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")],
    tags=["活断層", "野島断層", "地震", "防災", "断層", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#活断層", "#防災", "#shorts"],
    pinned="活断層の情報は、地震本部のウェブサイトで確認できます。",
    notes=["活動間隔は地震本部ページの抜粋（淡路島西岸区間 1千8百〜2千5百年程度）。2026年8月改訂版では本文を確認できていない。「とされる」と言った。",
           "地表のずれ1〜2.5mは広島大学のページの記述（検索結果の抜粋）。",
           "「活断層とは今後も動くと考えられる断層」は一般的な定義で、抜粋では確認していない。",
           "写真は野島断層保存館（地震の跡を保存した施設）内の展示。撮影日は2026年5月。",
           "「次の地震はいつか」は誰にも分からないため、予測めいたことは言っていない。",
           "災害の話なので落ち着いた言葉で話した。"],
)
