"""ふしぎな科学 震源までの距離は、どうやって分かる？（P波とS波の時間差）

事実の根拠（検索結果の抜粋で確認。防災科研・気象庁の資料。ページ本体は未確認）:
- 固い岩盤で、P波はおよそ秒速5〜7km、S波は秒速3〜4km
- 初期微動継続時間（P波とS波の到着の差）τ と震央距離の比（大森公式）は、気象庁の古い論文で平均約7.4km/秒。教科書では約8km/秒と書かれることが多い
計算（説明欄にも書く）:
- P波6km/s、S波3.5km/s とすると、1秒の差あたり 1/(1/3.5−1/6) ＝ 約8.4km
- 新幹線（時速約300km＝秒速約0.083km）に対し、6÷0.083 ＝ 約72倍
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
SEIS, RELIEF = _P("seis.jpg"), _P("relief.jpg")
YEL = (255, 214, 60)
CR_S = "写真: Z22 / CC BY-SA 3.0 / Wikimedia Commons（地震計の記録紙）"
CR_M = "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons"


def _px(lat, lon):
    return 135 + (lon - 125) * 43.1, 132 + (45 - lat) * 51.9


EPI = _px(36.0, 138.0)   # 震源（例）


def BG():
    return D.sky_bg((18, 34, 60), (8, 12, 24))


def hook(t, lt, dur):
    lay = R.photo(SEIS, lt, dur, cy=1250, z0=1.0, z1=1.1, h_max=1000, focus=0.5)
    R.credit(lay, CR_S)
    return lay


def waves(t, lt, dur):
    """P波（速い・小さい）とS波（遅い・大きい）が広がる。比は 6 : 3.5"""
    lay, tr = R.map_view(RELIEF, EPI, 1.5, cy=1250, h=1000, lt=lt, dur=dur)
    d = ImageDraw.Draw(lay)
    x, y = tr(*EPI)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    cyc = 5.0
    ph = (lt % cyc) / cyc
    rp, rs = 700 * ph, 700 * ph * 3.5 / 6
    d.ellipse((x - rp, y - rp, x + rp, y + rp), outline=(80, 170, 255, 255), width=8)
    d.ellipse((x - rs, y - rs, x + rs, y + rs), outline=(255, 90, 60, 255), width=12)
    D.label(d, (540, 830), "青：P波（先）　赤：S波（後）", 52, (255, 255, 255))
    R.credit(lay, CR_M)
    return lay


def speed(t, lt, dur):
    lay = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.2)
    R.num(lay, (540, 700), "秒速3〜7km", 150, "岩盤を伝わる地震波の速さ", 120)
    for i, (nm, v, col, y) in enumerate([("P波", "秒速 5〜7km", (80, 170, 255), 1180), ("S波", "秒速 3〜4km", (255, 90, 60), 1360)]):
        a = D.ease((lt - 0.5 * i) / 0.8)
        if a <= 0:
            continue
        d.rounded_rectangle((100, y - 70, 980, y + 70), 28, fill=(255, 255, 255, int(40 * a)))
        D.label(d, (150, y), nm, 60, col, anchor="lm")
        D.label(d, (940, y), v, 56, (255, 255, 255), anchor="rm")
    D.label(d, (540, 1620), "新幹線（時速約300km）の約70倍（P波6km/sとして）", 38, YEL)
    return lay


def gap(t, lt, dur):
    lay, tr = R.map_view(RELIEF, EPI, 1.5, cy=1250, h=1000, lt=lt, dur=dur)
    d = ImageDraw.Draw(lay)
    x, y = tr(*EPI)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    for r, tx in [(180, "近い：差は小さい"), (420, "遠い：差が大きい")]:
        d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, 220), width=5)
    D.label(d, (x, y + 215), "近い：差が小さい", 40, (255, 255, 255))
    D.label(d, (x, y + 455), "遠い：差が大きい", 40, (255, 255, 255))
    D.label(d, (540, 830), "遠いほど、到着の差が開く", 58, YEL)
    R.credit(lay, CR_M)
    return lay


def eight(t, lt, dur):
    lay, tr = R.map_view(RELIEF, EPI, 1.5, cy=1250, h=1000, lt=lt, dur=dur)
    d = ImageDraw.Draw(lay)
    x, y = tr(*EPI)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    k = D.ease(lt / 1.4)
    r = 8.0 * 3.1 * 1.5 * 43.1 / 111 * 1.0   # 約8kmぶんの輪（画面上の目安）
    R.num(lay, (540, 790), f"1秒で約{int(8 * k)}km", 170, "初期微動が1秒長いと、遠い（目安）", 130)
    R.credit(lay, CR_M)
    return lay


def ten(t, lt, dur):
    lay, tr = R.map_view(RELIEF, EPI, 1.5, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.3)
    d = ImageDraw.Draw(lay)
    x, y = tr(*EPI)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 790), f"10秒で約{int(75 * k)}km", 150, "（70〜80kmの目安）", 120)
    R.credit(lay, CR_M)
    return lay


def fin(t, lt, dur):
    lay, tr = R.map_view(RELIEF, _px(36.5, 138.5), 1.0, cy=1250, h=1050, lt=lt, dur=dur, zoom_to=1.1)
    d = ImageDraw.Draw(lay)
    for la, lo in [(38.3, 141.0), (36.0, 137.0), (34.7, 135.5), (35.7, 140.0), (37.5, 138.9)]:
        px, py = tr(*_px(la, lo))
        d.polygon([(px, py - 18), (px - 16, py + 12), (px + 16, py + 12)], fill=(255, 214, 60), outline=(255, 255, 255))
    D.label(d, (540, 830), "複数の観測点で、場所を決める", 56, YEL)
    R.credit(lay, CR_M)
    return lay


def seismo(t, lt, dur):
    """地震計の波形（説明用の合成波形）。P波は小さく、S波は大きい"""
    import math
    import random
    lay = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(lay)
    x0, x1, yc = 70, 1010, 1180
    d.rounded_rectangle((40, 780, 1040, 1580), 30, fill=(18, 22, 30, 235), outline=(255, 255, 255, 120), width=3)
    for gx in range(x0, x1 + 1, 94):
        d.line((gx, 840, gx, 1520), fill=(255, 255, 255, 40), width=2)
    d.line((x0, yc, x1, yc), fill=(255, 255, 255, 90), width=2)
    tp, ts = 0.28, 0.58          # P波・S波の到着（横幅に対する割合）
    rnd = random.Random(3)
    noise = [rnd.uniform(-1, 1) for _ in range(2000)]
    k = D.ease(lt / 3.0)
    n = int((x1 - x0) * k)
    pts = []
    for i in range(n):
        f = i / (x1 - x0)
        a = 4 * noise[i % 2000]
        if f > tp:
            a += 34 * math.sin((f - tp) * 140) * math.exp(-(f - tp) * 1.6) + 10 * noise[(i * 3) % 2000]
        if f > ts:
            a += 150 * math.sin((f - ts) * 95) * math.exp(-(f - ts) * 2.2) + 40 * noise[(i * 7) % 2000]
        pts.append((x0 + i, yc - a))
    if len(pts) > 1:
        d.line(pts, fill=(255, 235, 190, 255), width=5)
    px, sx = x0 + (x1 - x0) * tp, x0 + (x1 - x0) * ts
    if k > tp + 0.02:
        d.line((px, 840, px, 1520), fill=(80, 170, 255, 255), width=5)
        D.label(d, (px, 810), "P波", 46, (80, 170, 255))
    if k > ts + 0.02:
        d.line((sx, 840, sx, 1520), fill=(255, 90, 60, 255), width=5)
        D.label(d, (sx, 810), "S波", 46, (255, 90, 60))
        d.line((px, 1470, sx, 1470), fill=(255, 214, 60, 255), width=6)
        d.line((px, 1455, px, 1485), fill=(255, 214, 60, 255), width=6)
        d.line((sx, 1455, sx, 1485), fill=(255, 214, 60, 255), width=6)
        D.label(d, ((px + sx) / 2, 1545), "初期微動の時間（P−S時間）", 40, YEL)
    D.label(d, (540, 700), "地震計の記録（説明用のイメージ）", 48, (255, 255, 255))
    D.label(d, (540, 1650), "横軸：時間　縦軸：ゆれの大きさ", 36, (230, 235, 245))
    return lay


DRAW = {"seismo": seismo, "hook": hook, "waves": waves, "speed": speed, "gap": gap, "eight": eight, "ten": ten, "fin": fin}

SCENES = [
    dict(chunks=["震源までの距離は、", "どう分かる？", "答えは地震計の記録。"], read="しんげんまでの、きょりは、どう、わかる。こたえは、じしんけいの、きろく。", draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["ゆれは2種類の波で", "届く。先にP波、", "あとにS波。"], read="ゆれは、にしゅるいの、なみで、とどく。さきに、ピーは、あとに、エスは。", draw="waves"),
    dict(chunks=["地震計の記録では、", "小さなゆれのあとに、", "大きなゆれが来る。"], read="じしんけいの、きろくでは、ちいさな、ゆれの、あとに、おおきな、ゆれが、くる。", draw="seismo", sfx=[(1, "ding")]),
    dict(chunks=["P波のほうが速い。", "秒速5〜7kmと", "3〜4km。"], read="ピーはの、ほうが、はやい。びょうそく、ごから、ななキロと、さんから、よんキロ。", draw="speed", sfx=[(1, "ding")]),
    dict(chunks=["遠いほど、", "到着の差が", "開く。"], read="とおいほど、とうちゃくの、さが、ひらく。", draw="gap"),
    dict(chunks=["差が1秒長いと、", "約8km遠い。"], read="さが、いちびょう、ながいと、やく、はちキロ、とおい。", draw="eight", sfx=[(1, "ding")]),
    dict(chunks=["差が10秒なら、", "約70〜80km。"], read="さが、じゅうびょうなら、やく、ななじゅうから、はちじゅうキロ。", draw="ten", sfx=[(1, "ding")]),
    dict(chunks=["複数の観測点で、", "震源の場所を", "決めている。"], read="ふくすうの、かんそくてんで、しんげんの、ばしょを、きめて、いる。", draw="fin"),
    dict(chunks=["ゆれを先に知る", "仕組みも、", "この差を使う。"], read="ゆれを、さきに、しる、しくみも、この、さを、つかう。", draw="fin"),
    dict(chunks=["備えは、", "日ごろから。"], read="そなえは、ひごろから。", draw="fin"),
]

THUMB = dict(photo="photos/seis.jpg", focus=0.5, dark=0.35, top=["地震の波は2種類"], big=["震源までの距離は", "時間差で分かる"],
             bottom=["P波とS波のしくみ"], credit="写真: Z22 / CC BY-SA 3.0 / Wikimedia Commons")

PHOTOS = [dict(artist="Z22", license="CC BY-SA 3.0", page="https://commons.wikimedia.org/wiki/File:A_seismogram_of_2011_T%C5%8Dhoku_earthquake_and_tsunami.jpg"),
          dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")]

META = dict(
    title="震源までの距離はどう分かる？P波とS波の時間差のしくみ #shorts #科学 #防災",
    alt_titles=["P波とS波のちがいと、震源の求め方 #shorts #地学", "初期微動の長さで分かること #shorts #防災"],
    lead="地震のゆれは、速いP波と遅いS波の2種類で届きます。その到着の差が長いほど、震源は遠く、1秒あたり約8km（目安）です。",
    points=["固い岩盤で、P波は秒速およそ5〜7km、S波は秒速3〜4km",
            "P波が先に着き、S波が後に着く。その差が初期微動継続時間",
            "P波6km/s・S波3.5km/s とすると、1秒の差あたり約8.4km（自分の計算）。大森公式の係数は気象庁の古い論文で約7.4、教科書では約8km/秒とされる",
            "差が10秒なら、およそ70〜80km（目安）",
            "複数の観測点で、震源の位置と深さを決める。この差を利用して、大きなゆれの前に知らせる仕組みもある"],
    principle=("P波は岩盤を押し引きして伝わる波、S波は岩盤をずらすように伝わる波で、P波のほうが速く進みます。"
               "同じ距離を進むのに、P波は短く、S波は長くかかります。距離が長いほど、その差は大きくなります。"
               "だから、P波とS波の到着の差を測れば、震源までの距離が分かります。"),
    sources=[("防災科学技術研究所 地震ハザードステーション「地震波速度」", "https://jishin.go.jp/resource/terms/tm_seismic_wave_velocity/"),
             ("気象庁 験震時報（大森公式を含む論文）", "https://www.jma.go.jp/jma/kishou/books/kenshin/vol6p065.pdf"),
             ("大阪教育大学附属高校 地学（P-S時間と震源距離の実習）", "https://f.osaka-kyoiku.ac.jp/tennoji-h/wp-content/uploads/sites/5/2022/02/地学r03.pdf"),
             ("写真: A seismogram of 2011 Tōhoku earthquake and tsunami / Z22 / CC BY-SA 3.0", "https://commons.wikimedia.org/wiki/File:A_seismogram_of_2011_T%C5%8Dhoku_earthquake_and_tsunami.jpg"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")],
    tags=["P波", "S波", "初期微動", "大森公式", "震源", "地震", "防災", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#防災", "#shorts"],
    pinned="お住まいの地域の揺れやすさは、自治体のハザードマップで確認できます。一度見ておきましょう。",
    notes=["P波・S波の速さは防災科研の解説（検索結果の抜粋）による範囲。ページ本体は、この環境から開けなかった。",
           "「約8km/秒」は、気象庁の古い論文の約7.4km/秒と、教科書で使われる約8km/秒の間の目安。震源の深さや地域で変わるので「目安」と言った。",
           "「約70倍（新幹線）」は6÷0.083（時速300km＝秒速0.083km）の自分の計算。",
           "地図の震源の印は、説明のための例（中部地方）で、実際の地震ではない。波の輪の大きさは、速さの比（6:3.5）を表すイメージ。",
           "冒頭の写真は地震計の記録紙（2011年の地震の記録）。途中の波形は、P波は小さく・S波は大きく、の説明用に作った合成の波形で、実際の記録ではない（画面にも「イメージ」と表示）。",
           "災害の話なので、落ち着いた言葉にした。緊急地震速報は eew_speed で詳しく扱った。"],
)
