"""ふしぎな科学 琵琶湖は、何年前からあるの？（引っ越してきた湖）

事実の根拠（滋賀県の資料）:
- 琵琶湖は日本最古の湖で、約400万年の歴史がある
- 最初の湖は、いまの三重県伊賀市付近にできた浅くて狭い湖（大山田湖）
- その後、断層運動で地盤が陥没する影響と、土砂が窪地を埋める影響を受けながら、形を変えて移動し、現在に至る
- 現在の位置にあるのは、少なくとも約40万年
- 10万年以上の歴史をもち固有種がいる古代湖は、世界で約20、日本では琵琶湖だけ
- 古琵琶湖層群は約440万年前〜35万年前の淡水の堆積物。最古の地層は三重県伊賀市の約440万年前
"""
import math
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
RELIEF, DRONE, AERIAL = _P("relief.jpg"), _P("drone.jpg"), _P("aerial.jpg")
YEL = (255, 214, 60)
CR_D = "写真: Benlisquare / CC BY-SA 4.0 / Wikimedia Commons"
CR_M = "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons"


def _px(lat, lon):
    return 135 + (lon - 125) * 43.1, 132 + (45 - lat) * 51.9


IGA = _px(34.77, 136.13)      # 約400万年前の最初の湖（いまの三重県伊賀市付近）
BIWA = _px(35.30, 136.05)     # 現在の琵琶湖


def BG():
    return D.sky_bg((26, 44, 74), (8, 14, 28))


def hook(t, lt, dur):
    lay = R.photo(DRONE, lt, dur, cy=1300, h_max=860)
    k = D.ease(lt / 1.5)
    R.num(lay, (540, 800), f"約{int(400 * k)}万年", 210, "琵琶湖の歴史", 165)
    R.credit(lay, CR_D)
    return lay


def ancient(t, lt, dur):
    lay = R.photo(AERIAL, lt, dur, cy=1300, h_max=860)
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 800), f"約{int(20 * k)}", 230, "世界の古代湖の数", 175)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1780), "日本の古代湖は、琵琶湖だけ", 50, YEL)
    R.credit(lay, "写真: Oita trip / CC BY-SA 3.0 / Wikimedia Commons")
    return lay


def first(t, lt, dur):
    lay, tr = R.map_view(RELIEF, ((IGA[0] + BIWA[0]) / 2, (IGA[1] + BIWA[1]) / 2 - 8), 3.4, cy=1300, h=1000, lt=lt, dur=dur, zoom_to=4.2)
    d = ImageDraw.Draw(lay)
    x, y = tr(*IGA)
    ph = (t * 0.9) % 1
    rr = 26 + 60 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 90, 60, int(230 * (1 - ph))), width=6)
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (x + 40, y + 10), "約400万年前の湖", 46, (255, 255, 255), anchor="lm")
    D.label(d, (x + 40, y + 62), "（三重県伊賀市付近）", 40, YEL, anchor="lm")
    R.credit(lay, CR_M)
    return lay


def move(t, lt, dur):
    lay, tr = R.map_view(RELIEF, ((IGA[0] + BIWA[0]) / 2, (IGA[1] + BIWA[1]) / 2 - 8), 4.2, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=3.6)
    d = ImageDraw.Draw(lay)
    (ax, ay), (bx, by) = tr(*IGA), tr(*BIWA)
    p = D.ease(lt / 2.0)
    D.arrow(d, (ax, ay), (ax + (bx - ax) * p, ay + (by - ay) * p + 0), YEL, 16)
    d.ellipse((ax - 12, ay - 12, ax + 12, ay + 12), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (ax + 40, ay + 10), "最初の湖", 44, (255, 255, 255), anchor="lm")
    D.label(d, (bx + 60, by - 90), "いまの琵琶湖", 44, (255, 255, 255), anchor="lm")
    R.credit(lay, CR_M)
    return lay


def strata(t, lt, dur):
    """湖があった証拠は、古琵琶湖層群（約440万〜35万年前の湖の地層）として残っている"""
    lay = R.photo(AERIAL, lt, dur, cy=1280, h_max=800, z0=1.1, z1=1.0)
    d = ImageDraw.Draw(lay)
    x0, x1, y = 90, 990, 1000
    d.rounded_rectangle((x0, y, x1, y + 70), 20, fill=(255, 255, 255, 90))
    k = D.ease(lt / 1.6)
    a, b = x0 + (x1 - x0) * (1 - 4.4 / 4.4), x0 + (x1 - x0) * (1 - 0.35 / 4.4)
    d.rounded_rectangle((x0, y, x0 + (b - x0) * k, y + 70), 20, fill=YEL)
    D.label(d, (x0, y + 120), "440万年前", 42, (255, 255, 255), anchor="lm")
    D.label(d, (x1, y + 120), "35万年前", 42, (255, 255, 255), anchor="rm")
    D.label(d, (540, y - 60), "古琵琶湖層群（湖の地層）", 50, YEL)
    R.credit(lay, "写真: Oita trip / CC BY-SA 3.0 / Wikimedia Commons")
    return lay


def now(t, lt, dur):
    """数字の場面：いまの場所になって、少なくとも約40万年"""
    lay, tr = R.map_view(RELIEF, (BIWA[0], BIWA[1] + 14), 3.2, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=3.6)
    d = ImageDraw.Draw(lay)
    x, y = tr(*BIWA)
    ph = (t * 0.9) % 1
    rr = 30 + 70 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 214, 60, int(230 * (1 - ph))), width=6)
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 790), f"約{int(40 * k)}万年", 200, "いまの場所での年数（少なくとも）", 165)
    R.credit(lay, CR_M)
    return lay


def fin(t, lt, dur):
    lay = R.photo(DRONE, lt, dur, cy=1230, h_max=860, z0=1.1, z1=1.0)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1730), "400万年かけて、少しずつ北へ", 52, YEL)
    R.credit(lay, CR_D)
    return lay


DRAW = {"hook": hook, "ancient": ancient, "first": first, "move": move, "strata": strata, "now": now, "fin": fin}

SCENES = [
    dict(chunks=["琵琶湖は、", "約400万年前から", "続く日本最古の湖。"], read="びわこは、やく、よんひゃくまんねんまえから、つづく、にほんさいこの、みずうみ。", draw="hook", sfx=[(1, "ding")]),
    dict(chunks=["10万年以上続く", "古代湖は", "世界で約20。", "日本では1つだけ。"], read="じゅうまんねんいじょう、つづく、こだいこは、せかいで、やく、にじゅう。にほんでは、ひとつだけ。", draw="ancient", sfx=[(2, "ding")]),
    dict(chunks=["最初の湖は、", "いまの三重県", "伊賀市のあたり。", "大山田湖と呼ばれる。"], read="さいしょの、みずうみは、いまの、みえけん、いがしの、あたり。おおやまだこ、と、よばれる。", draw="first"),
    dict(chunks=["断層で地面が沈み、", "湖は少しずつ", "北へ移動した。"], read="だんそうで、じめんが、しずみ、みずうみは、すこしずつ、きたへ、いどうした。", draw="move", sfx=[(2, "rise")]),
    dict(chunks=["湖があった証拠は、", "地層に残っている。"], read="みずうみが、あった、しょうこは、ちそうに、のこっている。", draw="strata"),
    dict(chunks=["いまの場所に", "なって、少なくとも", "約40万年。"], read="いまの、ばしょに、なって、すくなくとも、やく、よんじゅうまんねん。", draw="now", sfx=[(2, "ding")]),
    dict(chunks=["琵琶湖は、", "400万年かけて", "引っ越してきた", "湖なんだ。"], read="びわこは、よんひゃくまんねんかけて、ひっこして、きた、みずうみなんだ。", draw="fin"),
]

THUMB = dict(photo="photos/drone.jpg", focus=0.4, dark=0.25, top=["琵琶湖は"], big=["約400万年", "引っ越してきた湖"],
             bottom=["最初は三重県にあった"], credit="写真: Benlisquare / CC BY-SA 4.0 / Wikimedia Commons")

PHOTOS = [dict(artist="Benlisquare", license="CC BY-SA 4.0 / GFDL", page="https://commons.wikimedia.org/wiki/File:Drone_shot_of_Otsu_and_Lake_Biwa.jpg"),
          dict(artist="Oita trip", license="CC BY-SA 3.0", page="https://commons.wikimedia.org/wiki/File:Aerial_view_of_the_Lake_Biwa.jpg"),
          dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")]

META = dict(
    title="琵琶湖は約400万年前から｜引っ越してきた日本最古の湖 #shorts #科学 #地学",
    alt_titles=["琵琶湖はいつからある？最初は三重県にあった #shorts #科学", "琵琶湖が少しずつ北へ動いた理由 #shorts #地学"],
    lead="琵琶湖は約400万年の歴史がある日本最古の湖です。最初の湖は、いまの三重県伊賀市のあたりにありました。",
    points=["琵琶湖は約400万年の歴史をもつ日本最古の湖（滋賀県）",
            "最初の湖は、いまの三重県伊賀市付近にできた浅くて狭い湖（大山田湖）",
            "断層運動で地盤が沈み、土砂が窪地を埋めるのを繰り返しながら、湖は形を変えて北へ移動し、いまの場所に至った",
            "いまの場所にあるのは、少なくとも約40万年",
            "10万年以上の歴史があり固有種がいる古代湖は、世界で約20。日本では琵琶湖だけ"],
    principle=("湖は、地面のくぼみに水がたまってできます。ふつうの湖は、まわりから流れこむ土砂でくぼみが埋まり、数千年〜1万年ほどで消えてしまいます。"
               "琵琶湖の周りでは、断層が動いて地面がくぼみ続けるため、湖が埋まりきらず、くぼみの場所が少しずつ北へ移りながら、湖が約400万年続いてきました。"
               "このため、湖のあとにたまった地層（古琵琶湖層群）が、三重県から滋賀県にかけて古い順に並んでいます。"),
    sources=[("滋賀県「琵琶湖の概要」", "https://www.pref.shiga.lg.jp/de51/2878.html"),
             ("滋賀県 琵琶湖の概要（ページ2）", "https://www.pref.shiga.lg.jp/ippan/kankyoshizen/biwako/gaiyou.html"),
             ("滋賀県 資料（琵琶湖の成り立ち）", "https://www.pref.shiga.lg.jp/file/attachment/5526720.pdf"),
             ("琵琶湖博物館研究調査報告", "https://www.jstage.jst.go.jp/article/rrlbm/38/0/38_4/_article/-char/ja"),
             ("写真: Drone shot of Otsu and Lake Biwa.jpg / Benlisquare / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Drone_shot_of_Otsu_and_Lake_Biwa.jpg"),
             ("写真: Aerial view of the Lake Biwa.jpg / Oita trip / CC BY-SA 3.0", "https://commons.wikimedia.org/wiki/File:Aerial_view_of_the_Lake_Biwa.jpg"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")],
    tags=["琵琶湖", "古代湖", "大山田湖", "断層", "日本最古の湖", "滋賀", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#琵琶湖", "#shorts"],
    pinned="あなたの町のそばに、昔あった湖のあとはありますか？地層や地名から調べてみてください。",
    notes=["年代は滋賀県の説明（約400万年）。古琵琶湖層群の最古の地層は約440万年前とされ、資料により「約400万年」「約440万年」と書き分けがある。動画では滋賀県の「約400万年」を使った。",
           "「北へ移動」は、最初の湖（伊賀市付近）が現在の琵琶湖より南にあることからの表現。滋賀県の資料は「形状を変えて移動し」と述べている。移動の途中の経路や湖の位置は、動画では示していない（矢印は大まかな向きの図示）。",
           "「しくみ（湖が埋まりきらない理由）」の説明は一般的な説明。滋賀県の資料が書いているのは、断層による陥没と土砂による埋め立ての影響を受けて移動した、という部分まで。",
           "伊賀市付近の印は市の中心付近の座標で、大山田湖の正確な位置ではない。",
           "滋賀県のページ本体は検索結果の抜粋で確認した。"],
)
