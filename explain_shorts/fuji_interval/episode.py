"""ふしぎな科学 富士山は、最後の噴火から何年？（活火山のものさし）

事実の根拠:
- 富士山の最後の噴火は、1707年12月16日に始まった宝永噴火（気象庁の有史以降の火山活動／静岡県の資料：翌年1月1日まで16日間）
- 活火山＝「概ね過去1万年以内に噴火した火山、および現在活発な噴気活動のある火山」（気象庁）
- 宝永噴火の灰は偏西風にのって江戸にも降った（内閣府の報告書。fuji_ash の動画で確認済みの記述）
- 数千年休止したあとに噴火を再開した例が知られている（気象庁・活火山の定義の説明）
計算（説明欄にも書く）:
- 2026 − 1707 ＝ 319年（2026年に作成）
- 1万年を1年（365日）にたとえると、319年は 319 ÷ 10000 × 365 ＝ 約11.6日 ≒ 約12日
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
FUJI, HOEI, ISS, RELIEF = _P("Mount_Fuji_20120203_a.jpg"), _P("FujiHoei2078.jpg"), _P("ISS-46_Mount_Fuji__Japan.jpg"), _P("relief.jpg")
YEL = (255, 214, 60)
FUJI_PX = (727, 632)      # 地形図上の富士山（東経138.73°・北緯35.36°）の画素位置


def BG():
    return D.sky_bg((30, 40, 60), (12, 14, 24))


def hook(t, lt, dur):
    lay = R.photo(FUJI, lt, dur, cy=1300, h_max=860)
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 800), f"約{int(319 * k)}年", 230, "最後の噴火から", 190)
    R.credit(lay, "写真: Batholith / パブリックドメイン / Wikimedia Commons")
    return lay


def hoei(t, lt, dur):
    lay = R.photo(HOEI, lt, dur, cy=1240, h_max=860)
    d = ImageDraw.Draw(lay)
    p = D.ease(lt / 0.8)
    # 宝永噴火でできた山（山頂の右がわのこぶ）を指す
    D.arrow(d, (820, 1020), (690, 1100), YEL, 14)
    D.label(d, (830, 960), "宝永山", 56, YEL)
    D.label(d, (540, 1750), "1707年12月16日　約16日間", 56, (255, 255, 255))
    R.credit(lay, "写真: パブリックドメイン / Wikimedia Commons")
    return lay


TOKYO_PX = (769, 615)     # 地形図上の東京（東経139.7°・北緯35.7°）


def edo(t, lt, dur):
    """宝永噴火の灰は、西風にのって江戸にも降った（地図で、富士山から東京へ）"""
    lay, tr = R.map_view(RELIEF, (748, 624), 2.8, cy=1180, h=1100, lt=lt, dur=dur, zoom_to=3.1)
    d = ImageDraw.Draw(lay)
    (fx, fy), (tx, ty) = tr(*FUJI_PX), tr(*TOKYO_PX)
    k = D.ease(lt / 1.4)
    ex, ey = fx + (tx - fx) * k, fy + (ty - fy) * k
    D.arrow(d, (fx, fy), (ex, ey), (255, 214, 60), 16)
    d.ellipse((fx - 14, fy - 14, fx + 14, fy + 14), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    d.ellipse((tx - 14, ty - 14, tx + 14, ty + 14), fill=(80, 170, 255), outline=(255, 255, 255), width=4)
    D.label(d, (fx - 20, fy + 70), "富士山", 52, (255, 255, 255), anchor="rm")
    D.label(d, (tx + 30, ty - 60), "江戸（いまの東京）", 52, (255, 255, 255), anchor="lm")
    R.credit(lay, "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons")
    return lay


def defn(t, lt, dur):
    lay = R.photo(ISS, lt, dur, cy=1230, h_max=700)
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.2)
    x0, x1, y = 90, 990, 1640
    d.rounded_rectangle((x0, y, x1, y + 70), 20, fill=(255, 255, 255, 70))
    d.rounded_rectangle((x0, y, x0 + (x1 - x0) * k, y + 70), 20, fill=YEL)
    D.label(d, (x0, y + 120), "1万年前", 46, (235, 240, 250), anchor="lm")
    D.label(d, (x1, y + 120), "いま", 46, (235, 240, 250), anchor="rm")
    D.label(d, (540, y - 60), "この間に噴火 ＝ 活火山", 54, YEL)
    R.credit(lay, "写真: NASA / Scott Kelly / パブリックドメイン / Wikimedia Commons")
    return lay


def days(t, lt, dur):
    """数字の場面：1万年を1年にたとえると、319年は約12日"""
    lay = R._blur_bg(ISS)
    k = D.ease(lt / 1.6)
    R.num(lay, (540, 800), f"約{int(12 * k)}日", 250)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1000), "1万年を1年にしたときの、319年", 50, (255, 240, 200))
    x0, x1, y = 90, 990, 1260
    d.rounded_rectangle((x0, y, x1, y + 90), 22, fill=(255, 255, 255, 80))
    d.rounded_rectangle((x0, y, x0 + max(10, (x1 - x0) * 12 / 365 * k), y + 90), 12, fill=YEL)
    for m in range(1, 12):
        xm = x0 + (x1 - x0) * m / 12
        d.line((xm, y, xm, y + 90), fill=(20, 24, 40, 255), width=3)
    D.label(d, (x0, y + 150), "1月1日", 44, (235, 240, 250), anchor="lm")
    D.label(d, (x1, y + 150), "12月31日", 44, (235, 240, 250), anchor="rm")
    D.label(d, (540, 1560), "最後の噴火は、1年のうちのはじめの約12日前", 44, YEL) if False else None
    return lay


def restart(t, lt, dur):
    lay = R.photo(HOEI, lt, dur, cy=1240, h_max=860, z0=1.1, z1=1.0)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1750), "数千年の休みのあと、噴火を再開した例がある", 44, (255, 255, 255))
    R.credit(lay, "写真: パブリックドメイン / Wikimedia Commons")
    return lay


def finale(t, lt, dur):
    lay, tr = R.map_view(RELIEF, FUJI_PX, 1.1, cy=1180, h=1100, lt=lt, dur=dur, zoom_to=2.6)
    d = ImageDraw.Draw(lay)
    x, y = tr(*FUJI_PX)
    ph = (t * 0.9) % 1
    rr = 26 + 60 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 90, 60, int(230 * (1 - ph))), width=6)
    d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(255, 70, 50), outline=(255, 255, 255), width=5)
    D.label(d, (x + 20, y - 70), "富士山（活火山）", 52, (255, 255, 255))
    R.credit(lay, "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons")
    return lay


DRAW = {"hook": hook, "hoei": hoei, "edo": edo, "defn": defn, "days": days, "restart": restart, "finale": finale}

SCENES = [
    dict(chunks=["富士山が最後に", "噴火して、", "いま約319年。"], read="ふじさんが、さいごに、ふんかして、いま、やく、さんびゃくじゅうきゅうねん。", draw="hook", sfx=[(1, "ding")]),
    dict(chunks=["最後は、1707年の", "宝永噴火。", "16日間続いた。"], read="さいごは、せんななひゃくななねんの、ほうえいふんか。じゅうろくにちかん、つづいた。", draw="hoei", sfx=[(1, "rumble")]),
    dict(chunks=["このとき灰は、", "西風にのって", "江戸にも降った。"], read="このとき、はいは、にしかぜに、のって、えどにも、ふった。", draw="edo"),
    dict(chunks=["過去およそ", "1万年以内に", "噴火した火山が、", "活火山。"], read="かざんは、かこ、およそ、いちまんねんいないに、ふんかしていれば、かっかざんと、よばれる。", draw="defn"),
    dict(chunks=["1万年を1年に", "たとえると、", "319年は約12日。"], read="いちまんねんを、いちねんに、たとえると、さんびゃくじゅうきゅうねんは、やく、じゅうににち。", draw="days", sfx=[(2, "ding")]),
    dict(chunks=["数千年休んだ後に、", "噴火を再開した", "火山もある。"], read="すうせんねん、やすんだあとに、ふんかを、さいかいした、かざんも、しられている。", draw="restart"),
    dict(chunks=["いまも活火山。", "ハザードマップで", "備えを確認。"], read="ふじさんは、いまも、かっかざん。ハザードマップで、そなえを、たしかめよう。", draw="finale"),
]

THUMB = dict(photo="photos/FujiHoei2078.jpg", focus=0.3, dark=0.3, top=["富士山の最後の噴火は"], big=["1707年", "から約319年"],
             bottom=["火山の「活火山」とは？"], credit="写真: パブリックドメイン / Wikimedia Commons")

PHOTOS = [dict(artist="パブリックドメイン（宝永山が見える富士山）", license="Public domain", page="https://commons.wikimedia.org/wiki/File:FujiHoei2078.jpg"),
          dict(artist="Batholith", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Mount_Fuji_20120203_a.jpg"),
          dict(artist="NASA/Scott Kelly", license="Public domain", page="https://commons.wikimedia.org/wiki/File:ISS-46_Mount_Fuji,_Japan.jpg"),
          dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")]

META = dict(
    title="富士山の最後の噴火は1707年｜活火山とは何かを、1万年のものさしで見る #shorts #科学 #火山",
    alt_titles=["富士山は最後の噴火から約319年 活火山のものさし #shorts #科学", "「活火山」ってなに？富士山を例に #shorts #火山"],
    lead="富士山の最後の噴火は、1707年12月16日に始まった宝永噴火です。それから約319年がたっています。火山の時間は、人の時間とは長さがちがいます。",
    points=["富士山の最後の噴火は、1707年12月16日に始まった宝永噴火。約16日間続いた",
            "活火山は、概ね過去1万年以内に噴火した火山、および現在活発な噴気活動のある火山（気象庁）",
            "1万年を1年にたとえると、宝永噴火からの約319年は約12日（319÷10000×365≒11.6日）",
            "数千年休んだあとに噴火を再開した例が知られていて、休んでいる年数だけでは安全とは言えない",
            "自分の地域の影響は、富士山ハザードマップなどで確かめておく"],
    principle=("火山は、地下のマグマがたまって地表に出てくると噴火します。たまるのに数十年〜数千年かかるため、噴火の間隔は火山ごとに大きくちがい、"
               "数百年の静けさは火山にとってはごく短い時間です。そのため気象庁は、人の感覚ではなく、概ね過去1万年という長いものさしで「活火山」を決めています"
               "（以前は「休火山」「死火山」という分け方もありましたが、休んだ火山が再び噴火した例があり、現在は使われていません）。"),
    sources=[("気象庁「活火山とは」", "https://www.jma.go.jp/jma/kishou/know/kazan/katsukazan_toha/katsukazan_toha.html"),
             ("気象庁 火山登山者向けの情報・有史以降の火山活動（富士山）", "https://www.data.jma.go.jp/vois/data/tokyo/314_Fujisan/314_history.html"),
             ("静岡県 資料（宝永噴火：1707年12月16日〜翌年1月1日）", "https://www.pref.shizuoka.jp/_res/projects/default_project/_page_/001/029/997/mailmagazine22.pdf"),
             ("内閣府 災害教訓の継承に関する専門調査会 報告書「1707 宝永噴火」", "https://www.bousai.go.jp/kyoiku/kyokun/kyoukunnokeishou/rep/1707_houei_fujisan_funka/"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg"),
             ("写真: ISS-46 Mount Fuji, Japan.jpg / NASA / パブリックドメイン", "https://commons.wikimedia.org/wiki/File:ISS-46_Mount_Fuji,_Japan.jpg")],
    tags=["富士山", "宝永噴火", "活火山", "噴火", "火山", "科学", "ふしぎな科学", "防災", "地学", "shorts"],
    hashtags=["#科学", "#火山", "#防災", "#shorts"],
    pinned="お住まいの地域は、富士山の噴火でどんな影響が想定されているか、ハザードマップで確かめたことはありますか？",
    notes=["「1707年12月16日」「約16日間」は検索で見えた気象庁・静岡県の記述による。気象庁・内閣府のページ本体は、この環境のネットワークでは直接開けなかった（確認は検索結果の抜粋）。",
           "「約319年」は2026年から1707年を引いた値（2026年中に公開した場合）。",
           "「過去5600年に約180回噴火」「平均30年に1回」は一般向け記事の数字で、一次資料で確認できなかったため動画では使っていない。",
           "画像の「宝永山」は、写真ファイル名（FujiHoei）と山頂右側のこぶの位置からの判断。公開前に、写真の説明ページで確かめることをすすめる。",
           "富士山の今後の噴火の時期や確率は動画では言っていない。災害の話なので落ち着いた表現にし、ハザードマップの確認で締めた。"],
)
