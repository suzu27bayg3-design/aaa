"""ふしぎな科学 阿蘇の大きなくぼ地は、どうやってできた？（阿蘇カルデラ）

事実の根拠（検索結果の抜粋で確認。熊本県の資料、産総研、科研費報告書ほか。ページ本体は未確認）:
- 阿蘇カルデラは東西約18km・南北約25km（熊本県の資料。気象庁の資料は東西17km、南北25km）
- カルデラ内に、およそ4〜5万人が暮らす（国土交通省の資料は約5万人、三菱電機の特集は約4万人）
- 約27万〜9万年前に4回の巨大噴火（阿蘇1〜4）。最後の阿蘇4（約9万年前）が最大級
- 阿蘇4の火砕流堆積物は、阿蘇カルデラから約170km離れた山口市徳地まで見つかっている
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
ASO, RELIEF = _P("aso.jpg"), _P("relief.jpg")
YEL = (255, 214, 60)
CR_A = "画像: Batholith / NASA SRTM / パブリックドメイン / Wikimedia Commons"
CR_M = "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons"


def _px(lat, lon):
    return 135 + (lon - 125) * 43.1, 132 + (45 - lat) * 51.9


A = _px(32.88, 131.05)   # 阿蘇カルデラ
Y = _px(34.15, 131.75)   # 山口市徳地（おおよその位置）


def BG():
    return D.sky_bg((22, 28, 44), (8, 10, 18))


def hook(t, lt, dur):
    lay = R.photo(ASO, lt, dur, cy=1250, z0=1.0, z1=1.12, h_max=1000, focus=0.5)
    R.credit(lay, CR_A)
    return lay


def size(t, lt, dur):
    lay, tr = R.map_view(RELIEF, A, 4.5, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=5.2)
    d = ImageDraw.Draw(lay)
    x, y = tr(*A)
    d.ellipse((x - 40, y - 55, x + 40, y + 55), outline=(255, 214, 60, 255), width=5)
    D.label(d, (x + 60, y - 70), "阿蘇カルデラ", 50, (255, 255, 255), anchor="lm")
    k = D.ease(lt / 1.6)
    R.num(lay, (540, 790), f"{int(18 * k)}km×{int(25 * k)}km", 150, "東西×南北（約）", 110)
    R.credit(lay, CR_M)
    return lay


def people(t, lt, dur):
    lay = R.photo(ASO, lt, dur, cy=1380, z0=1.12, z1=1.0, h_max=760, focus=0.5)
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 790), f"約4〜{max(4, int(5 * k))}万人", 170, "カルデラの中で暮らす人（資料で差あり）", 130)
    R.credit(lay, CR_A)
    return lay


def aso4(t, lt, dur):
    lay, tr = R.map_view(RELIEF, A, 2.2, cy=1250, h=1000, lt=lt, dur=dur)
    d = ImageDraw.Draw(lay)
    x, y = tr(*A)
    ph = (lt % 2.4) / 2.4
    rr = 30 + 220 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 90, 60, int(240 * (1 - ph))), width=8)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    k = D.ease(lt / 1.6)
    R.num(lay, (540, 790), f"約{max(1, int(9 * k))}万年前", 190, "最後で最大級の巨大噴火（阿蘇4）", 140)
    R.credit(lay, CR_M)
    return lay


def reach(t, lt, dur):
    lay, tr = R.map_view(RELIEF, ((A[0] + Y[0]) / 2, (A[1] + Y[1]) / 2), 2.6, cy=1250, h=1000, lt=lt, dur=dur)
    d = ImageDraw.Draw(lay)
    (ax, ay), (bx, by) = tr(*A), tr(*Y)
    k = D.ease(lt / 1.6)
    D.arrow(d, (ax, ay), (ax + (bx - ax) * k, ay + (by - ay) * k), (255, 90, 60), 18)
    d.ellipse((ax - 13, ay - 13, ax + 13, ay + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    d.ellipse((bx - 13, by - 13, bx + 13, by + 13), fill=(80, 170, 255), outline=(255, 255, 255), width=4)
    D.label(d, (bx + 30, by - 10), "山口市徳地", 46, (255, 255, 255), anchor="lm")
    R.num(lay, (540, 790), f"約{max(1, int(170 * k))}km", 190, "火砕流の堆積物が見つかった距離", 140)
    R.credit(lay, CR_M)
    return lay


def four(t, lt, dur):
    lay = R.photo(ASO, lt, dur, cy=1380, z0=1.0, z1=1.1, h_max=760, focus=0.5)
    k = D.ease(lt / 1.2)
    R.num(lay, (540, 790), f"{max(1, int(4 * k))}回", 190, "約27万〜9万年前の巨大噴火", 140)
    R.credit(lay, CR_A)
    return lay


def what(t, lt, dur):
    lay = R.photo(ASO, lt, dur, cy=1250, z0=1.1, z1=1.0, h_max=1000, focus=0.5)
    D.label(ImageDraw.Draw(lay), (540, 1790), "カルデラ＝噴火でできた大きなくぼ地", 44, YEL)
    R.credit(lay, CR_A)
    return lay


def why(t, lt, dur):
    lay = R.photo(ASO, lt, dur, cy=1250, z0=1.0, z1=1.12, h_max=1000, focus=0.5)
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.6)
    D.arrow(d, (540, 800), (540, 800 + 170 * k), (255, 90, 60), 22)
    D.label(d, (540, 1790), "マグマが出たあとの空洞へ、地面が陥没した", 44, YEL)
    R.credit(lay, CR_A)
    return lay


def fin(t, lt, dur):
    lay, tr = R.map_view(RELIEF, A, 1.6, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.9)
    d = ImageDraw.Draw(lay)
    x, y = tr(*A)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (540, 830), "最新の情報は気象庁で確認", 52, YEL)
    R.credit(lay, CR_M)
    return lay


DRAW = {"hook": hook, "size": size, "people": people, "four": four, "what": what, "aso4": aso4, "reach": reach, "why": why, "fin": fin}

SCENES = [
    dict(chunks=["阿蘇の大きな", "くぼ地は、", "どうできた？"], read="あその、おおきな、くぼちは、どう、できた。", draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["大きさは、", "東西約18km、", "南北約25km。"], read="おおきさは、とうざい、やく、じゅうはちキロ、なんぼく、やく、にじゅうごキロ。", draw="size", sfx=[(2, "ding")]),
    dict(chunks=["火山の噴火で", "できた大きなくぼ地を", "カルデラと呼ぶ。"], read="かざんの、ふんかで、できた、おおきな、くぼちを、カルデラと、よぶ。", draw="what"),
    dict(chunks=["中には、", "約4〜5万人が", "暮らしている。"], read="なかには、やく、よんから、ごまんにんが、くらして、いる。", draw="people"),
    dict(chunks=["約27万〜9万年前に、", "巨大噴火が", "4回あった。"], read="やく、にじゅうななまん、から、きゅうまんねんまえに、きょだい、ふんかが、よんかい、あった。", draw="four", sfx=[(2, "ding")]),
    dict(chunks=["最後の噴火は", "約9万年前。"], read="さいごの、ふんかは、やく、きゅうまんねんまえ。", draw="aso4", sfx=[(0, "rumble")]),
    dict(chunks=["火砕流の跡が、", "約170km先の", "山口市でも見つかる。"], read="かさいりゅうの、あとが、やく、ひゃくななじゅうキロ、さきの、やまぐちしでも、みつかる。", draw="reach", sfx=[(2, "ding")]),
    dict(chunks=["マグマが大量に出て、", "空いた空洞へ", "地面がしずんだ。"], read="マグマが、たいりょうに、でて、あいた、くうどうへ、じめんが、しずんだ。", draw="why"),
    dict(chunks=["火山は、観測中。", "備えは日ごろから。"], read="かざんは、かんそく、されて、いる。そなえは、ひごろから。", draw="fin"),
]

THUMB = dict(photo="photos/aso.jpg", focus=0.5, dark=0.25, top=["阿蘇の大きなくぼ地"], big=["カルデラは", "東西約18km"],
             bottom=["約9万年前の巨大噴火"], credit="画像: Batholith / NASA SRTM / パブリックドメイン")

PHOTOS = [dict(artist="Batholith（NASA SRTM）", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Aso_Caldera,_Central_Cone.jpg"),
          dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")]

META = dict(
    title="阿蘇のカルデラは、どうやってできた？大きさと巨大噴火のしくみ #shorts #科学 #防災",
    alt_titles=["阿蘇カルデラの大きさと、約9万年前の噴火 #shorts #地学", "カルデラができるしくみ #shorts #科学"],
    lead="阿蘇カルデラは東西約18km・南北約25kmの巨大なくぼ地で、中に約4〜5万人が暮らしています。約9万年前の巨大噴火が最後で、最大級でした。",
    points=["阿蘇カルデラは東西約18km、南北約25km（熊本県の資料。気象庁の資料は東西17km、南北25km）",
            "カルデラ内に約4〜5万人が暮らす（資料で約4万〜約5万人と差がある）",
            "約27万〜9万年前に4回の巨大噴火（阿蘇1〜4）。約9万年前の阿蘇4が最大級",
            "阿蘇4の火砕流堆積物は、約170km離れた山口市徳地でも見つかっている",
            "備えは日ごろから。火山の情報は気象庁が発表している"],
    principle=("地下のマグマだまりから、マグマが大量に噴き出すと、地下に大きな空洞ができ、その上の地面が支えを失って陥没します。"
               "この陥没でできた大きなくぼ地がカルデラです。噴き出したマグマは火砕流となり、高温の火山灰や軽石が"
               "地面をはうように遠くまで広がります。"),
    sources=[("熊本県 阿蘇カルデラの資料", "https://www.pref.kumamoto.jp/uploaded/attachment/24429.pdf"),
             ("産総研 地質調査総合センター「阿蘇4火砕流」", "https://gbank.gsj.jp/volcano/lvi/aso4/text/exp-6.html"),
             ("気象庁 阿蘇山（火山総覧）", "https://www.data.jma.go.jp/vois/data/tokyo/STOCK/souran/main/84_Asosan.pdf"),
             ("科研費報告書（山口市徳地のAso-4火砕流堆積物）", "https://kaken.nii.ac.jp/ja/report/KAKENHI-PROJECT-22K03781/22K037812022hokoku"),
             ("熊本県博物館ネットワークセンター 紀要", "https://kumamoto-museum.net/kmnc/wp-content/uploads/sites/2/2024/03/R6-kiyou-04.pdf"),
             ("画像: Aso Caldera, Central Cone.jpg / Batholith / NASA SRTM", "https://commons.wikimedia.org/wiki/File:Aso_Caldera,_Central_Cone.jpg"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")],
    tags=["阿蘇", "阿蘇カルデラ", "カルデラ", "火砕流", "巨大噴火", "火山", "防災", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#火山", "#防災", "#shorts"],
    pinned="火山の最新の情報は、気象庁のウェブサイトで確認できます。",
    notes=["寸法は熊本県の資料の記述（検索結果の抜粋で確認）。気象庁の資料は東西17kmとあり、資料で数値が少し違う。「約」を付けた。ページ本体は、この環境から開けなかった。",
           "人口は国土交通省（約5万人）と三菱電機の特集（約4万人）で差があるため「約4〜5万人」と言った。",
           "約170kmは、山口市徳地の堆積物の報告（科研費の発表題目）の距離。地図上の山口市の点はおおよその位置で、直線距離とは少し違って見える。",
           "「噴火のたびに今の形に近づいた」「マグマが出て地面が陥没した」は一般的な成因の説明。今回の検索結果の抜粋には含まれなかった。",
           "画像は NASA SRTM の標高を色分けしたもの（中岳などの山とカルデラが見える）。縮尺の表示はない。",
           "災害の話なので、落ち着いた言葉で、防災の一言で締めた。"],
)
