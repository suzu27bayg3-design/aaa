"""ふしぎな科学 水に浮く石がある？（軽石）

事実の根拠:
- 軽石は小さな気泡を大量に含み、全体の見かけ密度が水（1.0 g/cm3）より小さいため浮く（産総研ほか）
- 2021年福徳岡ノ場の噴火の浮遊軽石は、大半が孤立した空隙を30体積％以上含む（研究報告）
- 2021年8月に小笠原の福徳岡ノ場が噴火。軽石は海を流れ、沖縄県には10月中旬ごろに漂着が確認された（千葉県の研究報告ほか）
計算（説明欄にも書く）:
- 福徳岡ノ場（北緯24.29度・東経141.48度）〜沖縄本島（北緯26.2度・東経127.7度）は 球面上で約1,400km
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
RELIEF, STONE, HAND = _P("relief.jpg"), _P("stone.jpg"), _P("hand.jpg")
YEL = (255, 214, 60)
CR_S = "写真: Ebiojo / CC BY-SA 4.0 / Wikimedia Commons"
CR_M = "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons"


def _px(lat, lon):
    return 135 + (lon - 125) * 43.1, 132 + (45 - lat) * 51.9


FUKU = _px(24.285, 141.481)    # 福徳岡ノ場
OKI = _px(26.2, 127.7)         # 沖縄本島


def BG():
    return D.sky_bg((20, 36, 62), (8, 12, 26))


def hook(t, lt, dur):
    lay = R.photo(STONE, lt, dur, cy=1280, h_max=1000, focus=0.45)
    d = ImageDraw.Draw(lay)
    R.credit(lay, CR_S)
    return lay


def bubble(t, lt, dur):
    lay = R.photo(HAND, lt, dur, cy=1250, h_max=860)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1720), "小さな気泡が、石の中にたくさんある", 46, YEL)
    R.credit(lay, "写真: Achim Engel / パブリックドメイン / Wikimedia Commons")
    return lay


def thirty(t, lt, dur):
    """数字の場面：浮く軽石の多くは、体積の30%以上が閉じた空洞"""
    lay = R.photo(STONE, lt, dur, cy=1380, h_max=700, z0=1.15, z1=1.0, focus=0.3)
    k = D.ease(lt / 1.5)
    R.num(lay, (540, 790), f"{int(30 * k)}％以上", 220, "体積のうち、閉じた空洞", 165)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1740), "（2021年 福徳岡ノ場の軽石の研究より）", 38, (240, 244, 250))
    R.credit(lay, CR_S)
    return lay


def float_(t, lt, dur):
    lay = R.photo(HAND, lt, dur, cy=1250, h_max=860, z0=1.1, z1=1.0)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1720), "全体の重さ（密度）が、水より小さくなる", 46, YEL)
    R.credit(lay, "写真: Achim Engel / パブリックドメイン / Wikimedia Commons")
    return lay


def erupt(t, lt, dur):
    lay, tr = R.map_view(RELIEF, (FUKU[0] - 250, FUKU[1] - 40), 1.2, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.5)
    d = ImageDraw.Draw(lay)
    x, y = tr(*FUKU)
    ph = (t * 0.9) % 1
    rr = 22 + 70 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 90, 60, int(230 * (1 - ph))), width=6)
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (x - 40, y - 60), "福徳岡ノ場", 50, (255, 255, 255), anchor="rm")
    D.label(d, (x - 40, y - 5), "（小笠原の海底火山）", 38, YEL, anchor="rm")
    R.credit(lay, CR_M)
    return lay


def drift(t, lt, dur):
    lay, tr = R.map_view(RELIEF, ((FUKU[0] + OKI[0]) / 2, (FUKU[1] + OKI[1]) / 2), 1.15, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.25)
    d = ImageDraw.Draw(lay)
    (ax, ay), (bx, by) = tr(*FUKU), tr(*OKI)
    p = D.ease(lt / 2.6)
    D.arrow(d, (ax, ay), (ax + (bx - ax) * p, ay + (by - ay) * p), YEL, 16)
    d.ellipse((ax - 12, ay - 12, ax + 12, ay + 12), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    d.ellipse((bx - 12, by - 12, bx + 12, by + 12), fill=(80, 170, 255), outline=(255, 255, 255), width=4)
    D.label(d, (ax - 30, ay + 40), "福徳岡ノ場", 42, (255, 255, 255), anchor="rm")
    D.label(d, (bx + 30, by - 50), "沖縄", 46, (255, 255, 255), anchor="lm")
    D.label(d, (540, 830), "2021年8月 → 10月中旬ごろ", 52, YEL) if p > 0.7 else None
    R.credit(lay, CR_M)
    return lay


def dist(t, lt, dur):
    """数字の場面：福徳岡ノ場から沖縄まで約1,400km"""
    lay, tr = R.map_view(RELIEF, ((FUKU[0] + OKI[0]) / 2, (FUKU[1] + OKI[1]) / 2), 1.25, cy=1300, h=900, lt=lt, dur=dur)
    d = ImageDraw.Draw(lay)
    (ax, ay), (bx, by) = tr(*FUKU), tr(*OKI)
    D.arrow(d, (ax, ay), (bx, by), YEL, 16)
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 790), f"約{int(1400 * k):,}km", 160)
    R.credit(lay, CR_M)
    return lay


def current(t, lt, dur):
    lay, tr = R.map_view(RELIEF, ((FUKU[0] + OKI[0]) / 2, (FUKU[1] + OKI[1]) / 2 - 20), 1.1, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.2)
    d = ImageDraw.Draw(lay)
    (ax, ay), (bx, by) = tr(*FUKU), tr(*OKI)
    for i in range(14):
        ph = ((t * 0.12) + i / 14) % 1
        x, y = ax + (bx - ax) * ph, ay + (by - ay) * ph + 30 * math.sin(i * 2 + t * 2)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(235, 225, 190, int(255 * min(1, ph * 6, (1 - ph) * 6))))
    D.label(d, (540, 830), "海に浮かび、海流に流される", 58, YEL)
    R.credit(lay, CR_M)
    return lay


DRAW = {"current": current, "hook": hook, "bubble": bubble, "thirty": thirty, "float": float_, "erupt": erupt, "drift": drift, "dist": dist}

SCENES = [
    dict(chunks=["石なのに、", "水に浮く石が", "ある。"], read="いしなのに、みずに、うく、いしが、ある。", draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["小さな気泡が", "たくさん入った", "石だから。"], read="ちいさな、きほうが、たくさん、はいった、いしだから。", draw="bubble"),
    dict(chunks=["浮く軽石の多くは、", "体積の30％以上が", "閉じた空洞。"], read="うく、かるいしの、おおくは、たいせきの、さんじゅっパーセントいじょうが、とじた、くうどう。", draw="thirty", sfx=[(2, "ding")]),
    dict(chunks=["あわの分だけ", "全体が軽くなり、", "水に浮く。"], read="あわの、ぶんだけ、ぜんたいが、かるくなり、みずに、うく。", draw="float"),
    dict(chunks=["2021年8月、", "小笠原の海底火山が", "噴火した。"], read="にせんにじゅういちねん、はちがつ、おがさわらの、かいていかざんが、ふんかした。", draw="erupt", sfx=[(2, "rumble")]),
    dict(chunks=["軽石は海を流れ、", "約2か月後に", "沖縄へ着いた。"], read="かるいしは、うみを、ながれ、やく、にかげつごに、おきなわへ、ついた。", draw="drift", sfx=[(2, "ding")]),
    dict(chunks=["海に浮かんだ軽石は、", "海流と風に乗って", "運ばれていく。"], read="うみに、うかんだ、かるいしは、かいりゅうと、かぜに、のって、はこばれて、いく。", draw="current"),
    dict(chunks=["小笠原から沖縄、", "その距離は、", "約1,400キロ。"], read="おがさわらから、おきなわ、その、きょりは、やく、せんよんひゃくキロ。", draw="dist", sfx=[(1, "ding")]),
]

THUMB = dict(photo="photos/stone.jpg", focus=0.45, dark=0.3, top=["石なのに"], big=["水に浮く", "軽石のひみつ"],
             bottom=["小笠原から沖縄まで約1,400km"], credit="写真: Ebiojo / CC BY-SA 4.0 / Wikimedia Commons")

PHOTOS = [dict(artist="Ebiojo", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:A_pumice_stone.jpg"),
          dict(artist="Achim Engel", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Bims_hell%26dunkel.JPG"),
          dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")]

META = dict(
    title="水に浮く石がある？軽石のひみつと、小笠原から沖縄までの旅 #shorts #科学 #火山",
    alt_titles=["軽石はなぜ水に浮くの？ #shorts #科学", "2021年の軽石は約1,400km流れた #shorts #火山"],
    lead="軽石は石なのに水に浮きます。小さな気泡がたくさん入っていて、全体の重さ（密度）が水より小さいからです。",
    points=["軽石は、小さな気泡を大量に含み、全体の見かけ密度が水（1.0 g/cm3）より小さいので浮く",
            "2021年の福徳岡ノ場の浮遊軽石は、大半が孤立した空洞を30体積％以上含むと報告されている",
            "2021年8月に小笠原の福徳岡ノ場が噴火。軽石は海流にのって、沖縄県には2021年10月中旬ごろに漂着が確認された",
            "福徳岡ノ場から沖縄本島まで、球面上の距離は約1,400km（計算）"],
    principle=("岩石そのものは水より重いのですが、軽石は、マグマの中のガスが泡になった状態で固まったため、内部が小さな穴だらけです。"
               "穴の中に空気やガスが入っていると、石全体の質量は少なく体積は大きいままなので、見かけの密度が水より小さくなって浮きます。"
               "浮いた軽石は海流や風に流されて、遠くまで運ばれます。"),
    sources=[("産総研 火山噴火予知連絡会資料（福徳岡ノ場2021年噴火の軽石）", "https://www.gsj.jp/hazards/volcano/kazan-bukai/yochiren/fukutokuokanoba_211227_2.pdf"),
             ("産総研 地質調査総合センター（軽石の観察）", "https://www.gsj.jp/data/gcn/gsj_cn_vol11.no3_p63-64.pdf"),
             ("千葉県 研究報告（沖縄での漂着軽石の記載）", "https://www.pref.chiba.lg.jp/wit/nenpou/documents/009ar2021chishitsu001.pdf"),
             ("東京理科大学（軽石が浮く理由）", "https://www.tus.ac.jp/info/setubi/naruhodo/blog/2021/blog_220127.html"),
             ("写真: A pumice stone.jpg / Ebiojo / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:A_pumice_stone.jpg"),
             ("写真: Bims hell&dunkel.JPG / Achim Engel / パブリックドメイン", "https://commons.wikimedia.org/wiki/File:Bims_hell%26dunkel.JPG"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")],
    tags=["軽石", "福徳岡ノ場", "水に浮く石", "火山", "沖縄", "小笠原", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#火山", "#軽石", "#shorts"],
    pinned="身のまわりに、水に浮くものと沈むものを探してみてください。密度の差がわかります。",
    notes=["「30％以上」は、2021年福徳岡ノ場の浮遊軽石についての研究報告の記述（検索結果の抜粋で確認）。すべての軽石の値ではない。",
           "沖縄への漂着は「10月中旬ごろ」（千葉県の研究報告）。噴火は2021年8月。約2か月は、その間隔からの目安。",
           "約1,400kmは、福徳岡ノ場と沖縄本島の座標から球面で計算した直線距離。実際に漂流した経路の長さではない。",
           "軽石の一般的な密度の数値は、出典を確認できなかったため使っていない。",
           "写真の軽石は福徳岡ノ場のものではない（一般の軽石）。画面に「2021年 福徳岡ノ場の軽石の研究より」と、研究の出所を書いた。"],
)
