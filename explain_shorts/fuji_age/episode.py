"""ふしぎな科学 富士山は、何歳の火山？

根拠（検索結果の抜粋で確認。ページ本体は未確認）:
- 約10万年前、小御岳火山と愛鷹火山の活動が終わったころ、古富士火山が噴火を始めた（山梨県の資料）
- 新富士火山の開始は資料で差（約2万年前／約1万7千年前から溶岩流出／約1万1千年前）
- 最後の噴火は1707年（宝永噴火。内閣府の災害教訓の報告書）
計算: 100,000÷80＝1,250倍（寿命80年の自分の計算）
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
FUJI = _P("fuji.jpg")
CR_P = "写真: Ed Stuurman / CC BY 4.0 / Wikimedia Commons"
A = _px(35.36, 138.73)


def BG():
    return D.sky_bg((22, 28, 44), (8, 10, 18))


def _ph(z0, z1, label=None):
    def f(t, lt, dur):
        lay = R.photo(FUJI, lt, dur, cy=1250, z0=z0, z1=z1, h_max=1000, focus=0.6)
        if label:
            D.label(ImageDraw.Draw(lay), (540, 1790), label, 44, YEL)
        R.credit(lay, CR_P)
        return lay
    return f


def where(t, lt, dur):
    lay, tr = R.map_view(RELIEF, A, 3.4, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=4.2)
    d = ImageDraw.Draw(lay)
    x, y = tr(*A)
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (x + 40, y - 30), "富士山", 56, (255, 255, 255), anchor="lm")
    R.credit(lay, CR_M)
    return lay


def start(t, lt, dur):
    lay = R.photo(FUJI, lt, dur, cy=1380, z0=1.0, z1=1.12, h_max=760, focus=0.6)
    k = D.ease(lt / 1.6)
    R.num(lay, (540, 790), f"約{max(1, int(10 * k))}万年前", 190, "古富士火山の噴火が始まる", 140)
    R.credit(lay, CR_P)
    return lay


def life(t, lt, dur):
    lay = R.photo(FUJI, lt, dur, cy=1380, z0=1.12, z1=1.0, h_max=760, focus=0.6)
    k = D.ease(lt / 1.8)
    R.num(lay, (540, 790), f"約{max(1, int(1250 * k)):,}倍", 190, "人の一生（80年）と比べると", 140)
    R.credit(lay, CR_P)
    return lay


def last(t, lt, dur):
    lay = R.photo(FUJI, lt, dur, cy=1380, z0=1.0, z1=1.1, h_max=760, focus=0.6)
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 790), f"{max(1, int(1707 * k))}年", 190, "最後の噴火（宝永噴火）", 140)
    R.credit(lay, CR_P)
    return lay


DRAW = {"hook": _ph(1.0, 1.12), "where": where, "start": start, "before": _ph(1.1, 1.0, "先に小御岳・愛鷹という火山があった"),
        "new": _ph(1.0, 1.12, "今の姿に近い「新富士火山」"), "life": life,
        "grow": _ph(1.1, 1.0, "噴火のたびに、溶岩や火山灰が積もる"), "last": last, "fin": _ph(1.12, 1.0, "火山の情報は気象庁で確認できます")}

SCENES = [
    dict(chunks=["富士山は、", "何歳の", "火山だろう？"], read="ふじさんは、なんさいの、かざんだろう。", draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["静岡県と", "山梨県にまたがる。"], read="しずおかけんと、やまなしけんに、またがる。", draw="where"),
    dict(chunks=["噴火が始まったのは、", "約10万年前。"], read="ふんかが、はじまったのは、やく、じゅうまんねんまえ。", draw="start", sfx=[(1, "ding")]),
    dict(chunks=["その前から、", "小御岳と愛鷹という", "火山があった。"], read="そのまえから、こみたけと、あしたかという、かざんが、あった。", draw="before"),
    dict(chunks=["人の一生の、", "約1,250倍。"], read="ひとの、いっしょうの、やく、せんにひゃくごじゅうばい。", draw="life"),
    dict(chunks=["噴火のたびに、", "溶岩や火山灰が", "積もって育つ。"], read="ふんかの、たびに、ようがんや、かざんばいが、つもって、そだつ。", draw="grow"),
    dict(chunks=["今の姿に近いのは、", "約1万〜2万年前から。"], read="いまの、すがたに、ちかいのは、やく、いちまん、から、にまんねんまえから。", draw="new"),
    dict(chunks=["最後の噴火は、", "1707年。"], read="さいごの、ふんかは、せんななひゃくななねん。", draw="last", sfx=[(1, "rumble")]),
    dict(chunks=["火山は、観測中。", "備えは日ごろから。"], read="かざんは、いまも、かんそく、されて、いる。そなえは、ひごろから。", draw="fin"),
]

THUMB = dict(photo="photos/fuji.jpg", focus=0.6, dark=0.25, top=["富士山は"], big=["約10万年前", "からの火山"],
             bottom=["噴火の歴史としくみ"], credit="写真: Ed Stuurman / CC BY 4.0 / Wikimedia Commons")

PHOTOS = [dict(artist="Ed Stuurman", license="CC BY 4.0", page="https://commons.wikimedia.org/wiki/File:Fuji_Through_the_Pines_-_Mount_Fuji_from_Fuji_Five_Lakes_-_Ed_Stuurman.jpg"),
          dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")]

META = dict(
    title="富士山は何歳の火山？約10万年の歴史としくみ #shorts #科学 #防災",
    alt_titles=["富士山の年齢と、火山が育つしくみ #shorts #地学", "富士山はいつからある？ #shorts #科学"],
    lead="富士山では、約10万年前に古富士火山の噴火が始まりました。人の一生の約1,250倍の長い時間をかけて育った火山です。",
    points=["約10万年前、小御岳火山・愛鷹火山の活動が終わったころ、古富士火山が噴火を始めた（山梨県の資料）",
            "今の姿に近い新富士火山の始まりは、資料で約2万年前〜約1万1千年前と差がある",
            "最後の噴火は1707年の宝永噴火（内閣府の災害教訓の報告書）",
            "100,000÷80＝1,250倍（寿命80年での自分の計算）"],
    principle=("火山は、マグマが地表に出る場所に、溶岩や火山灰が噴火のたびに積み重なって高くなります。"
               "同じ場所で何度も噴火が続くと、数万年という長い時間をかけて大きな山に育ちます。"
               "古い火山のうえに新しい火山が重なって育つこともあります。"),
    sources=[("山梨県 富士山の成り立ち（資料）", "https://www.pref.yamanashi.jp/documents/53471/006-014.pdf"),
             ("産総研 地質調査総合センター 研究資料集 no.606", "https://www.gsj.jp/data/openfile/no0606/openfile-606.pdf"),
             ("気象庁 富士山", "https://www.data.jma.go.jp/vois/data/tokyo/314_Fujisan/314_index.html"),
             ("内閣府 1707 宝永噴火 報告書", "https://www.bousai.go.jp/kyoiku/kyokun/kyoukunnokeishou/rep/1707_houei_fujisan_funka/pdf/1707-houei-fujisanFUNKA_05_chap1.pdf"),
             ("写真: Fuji Through the Pines / Ed Stuurman / CC BY 4.0", "https://commons.wikimedia.org/wiki/File:Fuji_Through_the_Pines_-_Mount_Fuji_from_Fuji_Five_Lakes_-_Ed_Stuurman.jpg"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")],
    tags=["富士山", "火山", "古富士火山", "新富士火山", "宝永噴火", "防災", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#富士山", "#防災", "#shorts"],
    pinned="火山の最新の情報は、気象庁のウェブサイトで確認できます。",
    notes=["約10万年前は山梨県の資料の抜粋による。新富士火山の開始は資料で約2万年前／約1万7千年前（溶岩流出期）／約1万1千年前と差があり、動画では「約1万〜2万年前から」と幅で言った。区分の基準は研究者で異なると産総研の資料にある。",
           "1707年（宝永噴火）は内閣府の報告書の題名・検索結果による。噴火の詳細は動画で言っていない。",
           "1,250倍は100,000÷80の自分の計算。",
           "「噴火のたびに積もって育つ」は一般的な説明で、抜粋では確認していない。",
           "写真は雪の富士山を松越しに写したもの。山の高さや形の説明には使っていない。",
           "災害の話なので落ち着いた言葉で、防災の一言で締めた。"],
)
