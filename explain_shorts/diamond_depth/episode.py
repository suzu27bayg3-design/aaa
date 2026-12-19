"""ふしぎな科学 ダイヤモンドは、地下どれくらいの深さでできる？

事実の根拠（検索結果の抜粋で確認。日本語の大学・学会資料ほか。ページ本体は未確認）:
- ダイヤモンドは、マントルの深さ約150km以深の高圧下で形成され、主にキンバーライトという火山岩で地表に運ばれる
- 高圧実験で、ダイヤモンドの安定領域ではキンバーライトの融液からダイヤモンドが成長し、より低圧のグラファイト安定領域では種結晶が融けた
- 人工の最深の穴は、コラ半島の12,262m（kola_hole で扱い済み）
計算:
- 150km ÷ 12.262km ＝ 約12倍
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
ROUGH, KIMB = _P("rough.jpg"), _P("kimb.jpg")
YEL = (255, 214, 60)
CR_R = "写真: James St. John / CC BY 2.0 / Wikimedia Commons"


def BG():
    return D.sky_bg((26, 22, 30), (10, 8, 12))


def hook(t, lt, dur):
    lay = R.photo(ROUGH, lt, dur, cy=1280, z0=1.0, z1=1.12, h_max=1000, focus=0.5)
    R.credit(lay, CR_R)
    return lay


def depth(t, lt, dur):
    lay = R.photo(ROUGH, lt, dur, cy=1380, z0=1.12, z1=1.0, h_max=760, focus=0.5)
    k = D.ease(lt / 1.6)
    R.num(lay, (540, 790), f"約{max(1, int(150 * k))}km以深", 150, "ダイヤモンドができる深さ", 150)
    R.credit(lay, CR_R)
    return lay


def pressure(t, lt, dur):
    lay = R.photo(ROUGH, lt, dur, cy=1380, z0=1.0, z1=1.1, h_max=760, focus=0.5)
    k = D.ease(lt / 1.6)
    R.num(lay, (540, 790), f"約{max(1, int(5 * k))}万気圧", 170, "4〜6.5GPa（ギガパスカル）", 120)
    R.credit(lay, CR_R)
    return lay


def temp(t, lt, dur):
    lay = R.photo(KIMB, lt, dur, cy=1380, z0=1.1, z1=1.0, h_max=760, focus=0.5)
    k = D.ease(lt / 1.6)
    R.num(lay, (540, 790), f"{max(1, int(900 + 500 * k)):,}℃", 190, "温度は約900〜1,400℃", 120)
    R.credit(lay, "写真: James St. John / CC BY 2.0 / Wikimedia Commons（シベリア産）")
    return lay


def chart(t, lt, dur):
    """圧力-温度の模式図（説明用）。境界線の位置は目安"""
    lay = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(lay)
    x0, x1, y0, y1 = 200, 960, 1000, 1700      # 温度 0〜1600℃, 圧力 0〜8GPa
    X = lambda T: x0 + (x1 - x0) * T / 1600
    Y = lambda P: y1 - (y1 - y0) * P / 8
    d.line((x0, y1, x1, y1), fill=(255, 255, 255, 230), width=4)
    d.line((x0, y1, x0, y0), fill=(255, 255, 255, 230), width=4)
    D.label(d, (x1, y1 + 50), "温度（℃）", 34, (255, 255, 255), anchor="rm")
    D.label(d, (x0 + 10, y0 - 40), "圧力（GPa）", 34, (255, 255, 255), anchor="lm")
    for T in (0, 800, 1600):
        D.label(d, (X(T), y1 + 90), f"{T:,}", 30, (200, 200, 200))
    for P in (0, 4, 8):
        D.label(d, (x0 - 20, Y(P)), str(P), 30, (200, 200, 200), anchor="rm")
    k = D.ease(lt / 1.5)
    pts = [(X(T), Y(0.71 + 0.0027 * (T + 273))) for T in (0, 400, 800, 1200, 1600)]
    n = max(2, int(len(pts) * k))
    d.line(pts[:n], fill=(255, 214, 60, 255), width=8)
    D.label(d, (X(300), Y(6.3)), "ダイヤモンド", 44, (120, 200, 255))
    D.label(d, (X(1100), Y(2.0)), "黒鉛", 44, (200, 200, 200))
    if lt > 1.2:
        a = min(1, (lt - 1.2) / 0.6)
        bl = lambda T: 0.71 + 0.0027 * (T + 273)
        poly = [(X(900), Y(bl(900))), (X(900), Y(6.5)), (X(1400), Y(6.5)), (X(1400), Y(bl(1400)))]
        d.polygon(poly, fill=(255, 120, 80, int(90 * a)), outline=(255, 120, 80, int(255 * a)))
        D.label(d, (X(1150), Y(6.5) - 40), "天然ダイヤの生成条件", 36, (255, 150, 100))
    D.label(d, (540, 1830), "模式図：境界線の位置は目安です", 34, YEL)
    return lay


def compare(t, lt, dur):
    """150km と 12km（コラ半島）の比較。縮尺どおりの棒"""
    lay = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.6)
    top, base = 1000, 1800
    sc = (base - top) / 150
    d.rectangle((200, top, 880, top + 4), fill=(255, 255, 255, 200))
    D.label(d, (120, top), "地表", 36, (255, 255, 255), anchor="rm")
    d.rectangle((300, top, 440, top + 12.262 * sc * k), fill=(120, 190, 255, 255))
    d.rectangle((620, top, 760, top + 150 * sc * k), fill=(255, 150, 80, 255))
    D.label(d, (370, 1835), "人の穴12km", 34, (255, 255, 255))
    D.label(d, (690, 1835), "ダイヤ150km", 34, (255, 255, 255))
    R.num(lay, (540, 700), "約12倍以上", 200, "コラ半島の穴（12km）と比べると", 150)
    return lay


def why(t, lt, dur):
    lay = R.photo(ROUGH, lt, dur, cy=1280, z0=1.0, z1=1.1, h_max=1000, focus=0.5)
    D.label(ImageDraw.Draw(lay), (540, 1790), "炭素が、高い圧力でダイヤモンドになる", 44, YEL)
    R.credit(lay, CR_R)
    return lay


def pencil(t, lt, dur):
    lay = R.photo(ROUGH, lt, dur, cy=1280, z0=1.1, z1=1.0, h_max=1000, focus=0.5)
    D.label(ImageDraw.Draw(lay), (540, 1790), "鉛筆の芯（黒鉛）も、同じ炭素", 46, YEL)
    R.credit(lay, CR_R)
    return lay


def press(t, lt, dur):
    lay = R.photo(ROUGH, lt, dur, cy=1280, z0=1.0, z1=1.1, h_max=1000, focus=0.5)
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.6)
    D.arrow(d, (540, 760), (540, 760 + 200 * k), (255, 150, 80), 22)
    D.label(d, (540, 1790), "深いほど、圧力は高い", 46, YEL)
    R.credit(lay, CR_R)
    return lay


def carry(t, lt, dur):
    lay = R.photo(KIMB, lt, dur, cy=1280, z0=1.0, z1=1.12, h_max=1000, focus=0.5)
    D.label(ImageDraw.Draw(lay), (540, 1790), "キンバーライト（火山岩）の中のダイヤモンド", 42, YEL)
    R.credit(lay, "写真: James St. John / CC BY 2.0 / Wikimedia Commons（シベリア産）")
    return lay


DRAW = {"hook": hook, "depth": depth, "compare": compare, "why": why, "pencil": pencil, "press": press, "pressure": pressure, "temp": temp, "chart": chart, "carry": carry}

SCENES = [
    dict(chunks=["宝石のダイヤモンドは、", "地下のどこで", "できるのだろう？"], read="ほうせきの、ダイヤモンドは、ちかの、どこで、できるのだろう。", draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["深さは、", "約150km以深。"], read="ふかさは、やく、ひゃくごじゅうキロ、いしん。", draw="depth", sfx=[(1, "ding")]),
    dict(chunks=["地下は、深いほど", "上の岩の重みで", "圧力が高くなる。"], read="ちかは、ふかいほど、うえの、いわの、おもみで、あつりょくが、たかく、なる。", draw="press"),
    dict(chunks=["圧力は、", "約5万気圧。"], read="あつりょくは、やく、ごまんきあつ。", draw="pressure", sfx=[(1, "ding")]),
    dict(chunks=["温度は、", "約900〜1,400℃。"], read="おんどは、やく、きゅうひゃく、から、せんよんひゃくど。", draw="temp", sfx=[(1, "ding")]),
    dict(chunks=["この圧力と温度が", "そろう深さで、", "ダイヤになる。"], read="この、あつりょくと、おんどが、そろう、ふかさで、ダイヤに、なる。", draw="chart"),
    dict(chunks=["ダイヤモンドも、", "鉛筆の芯も、", "同じ炭素。"], read="ダイヤモンドも、えんぴつの、しんも、おなじ、たんそ。", draw="pencil"),
    dict(chunks=["高い圧力で、", "原子が詰まって", "ダイヤになる。"], read="たかい、あつりょくで、げんしが、つまって、ダイヤに、なる。", draw="why"),
    dict(chunks=["火山岩の噴火で、", "地表まで", "運ばれてくる。"], read="かざんがんの、ふんかで、ちひょうまで、はこばれて、くる。", draw="carry", sfx=[(0, "rumble")]),
    dict(chunks=["ダイヤモンドは、", "地球の内側から", "届いた石。"], read="ダイヤモンドは、ちきゅうの、うちがわから、とどいた、いし。", draw="hook"),
]

THUMB = dict(photo="photos/rough.jpg", focus=0.5, dark=0.3, top=["ダイヤモンドは"], big=["地下約150km", "以深でできる"],
             bottom=["炭素と圧力のしくみ"], credit="写真: James St. John / CC BY 2.0 / Wikimedia Commons")

PHOTOS = [dict(artist="James St. John", license="CC BY 2.0", page="https://commons.wikimedia.org/wiki/File:Diamonds_-_cubic_%26_octahedral_-_Africa_(8457822945).jpg"),
          dict(artist="James St. John", license="CC BY 2.0", page="https://commons.wikimedia.org/wiki/File:Diamond_in_kimberlite_(Mir_Kimberlite_Pipe,_Malo-Botuoba_Kimberlite_Field,_~354-360_Ma;_Mir_Diamond_Mine,_Siberia,_Russia)_(17440851983).jpg")]

META = dict(
    title="ダイヤモンドは地下どれくらいの深さでできる？炭素と圧力のしくみ #shorts #科学 #地学",
    alt_titles=["ダイヤモンドはどこで生まれる？ #shorts #地学", "キンバーライトが運ぶ石 #shorts #科学"],
    lead="ダイヤモンドは、地下およそ150km以深の高い圧力のもとで、炭素が結晶になってできるとされます。圧力は約5万気圧、温度は約900〜1,400℃とされます。",
    points=["ダイヤモンドは、マントルの深さ約150km以深の高圧下で形成される（日本語の資料。検索結果の抜粋で確認）",
            "主にキンバーライトという火山岩によって、地表へ運ばれる",
            "高圧実験では、ダイヤモンドが安定な圧力でだけ成長し、低圧（グラファイトが安定）では融けた",
            "天然ダイヤモンドは約4〜6.5GPa・約900〜1,400℃で生成したと考えられる（JST報告書の抜粋）。1GPa≒約1万気圧なので約5万気圧（愛媛大の資料も5万気圧＝深さ150kmと記述）"],
    principle=("ダイヤモンドも鉛筆の芯（黒鉛）も、同じ炭素だけでできています。炭素の原子は、圧力が低いと黒鉛の形に、"
               "非常に高い圧力と温度のもとでは、原子がぎゅっと詰まったダイヤモンドの形になります。"
               "その条件が整うのが、地下およそ150km以深で、そこでできた結晶が、火山の噴火で一気に地表へ運ばれます。"),
    sources=[("Nature Asia（ダイヤモンドの形成と運搬）", "https://www.natureasia.com/ja-jp/nature/466/7304/nature09216/%E6%A0%B8%26ndash%3B%E3%83%9E%E3%83%B3%E3%83%88%E3%83%AB%E5%A2%83%E7%95%8C%E3%81%A7%E7%94%9F%E6%88%90%E3%81%95%E3%82%8C%E3%81%9F%E3%83%97%E3%83%AA%E3%83%A5%E3%83%BC%E3%83%A0%E3%81%AB%E3%82%88%E3%81%A3%E3%81%A6%E6%8A%BD%E5%87%BA%E3%81%95%E3%82%8C%E3%81%9F%E3%83%80%E3%82%A4%E3%83%A4%E3%83%A2%E3%83%B3%E3%83%89"),
             ("科研費 研究成果（ダイヤモンド安定領域での成長実験）", "https://kaken.nii.ac.jp/ja/grant/KAKENHI-PROJECT-05231216"),
             ("日本化学会 化学教育（ダイヤモンドと黒鉛）", "https://edu.csj.jp/chemedu/colorimage/65/65_k42.pdf"),
             ("愛媛大学 超高圧実験で探る地球の深部", "https://www.grc.ehime-u.ac.jp/wp-content/uploads/2025/05/P2超高圧実験で探る地球の深部ss.pdf"),
             ("JST 報告書（天然ダイヤの生成条件）", "https://sherry1.jst.go.jp/report/JST/1111004/JST_1111004_7700003588_2002_赤石_PEE.pdf"),
             ("GIA Gems & Gemology（ダイヤモンドの形成）", "https://www.gia.edu/jp/gems-gemology/winter-2018-how-do-diamonds-form-in-the-deep-earth"),
             ("写真: Diamonds - cubic & octahedral - Africa / James St. John / CC BY 2.0", "https://commons.wikimedia.org/wiki/File:Diamonds_-_cubic_%26_octahedral_-_Africa_(8457822945).jpg"),
             ("写真: Diamond in kimberlite (Mir pipe) / James St. John / CC BY 2.0", "https://commons.wikimedia.org/wiki/File:Diamond_in_kimberlite_(Mir_Kimberlite_Pipe,_Malo-Botuoba_Kimberlite_Field,_~354-360_Ma;_Mir_Diamond_Mine,_Siberia,_Russia)_(17440851983).jpg")],
    tags=["ダイヤモンド", "キンバーライト", "マントル", "炭素", "黒鉛", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#ダイヤモンド", "#shorts"],
    pinned="ダイヤモンドと鉛筆の芯は、どちらも炭素。原子の並び方だけが違います。",
    notes=["「約150km以深」は日本語の資料（検索結果の抜粋）の記述で、「〜とされる」と言った。ページ本体は、この環境から開けなかった。ごく深いところ（数百km）でできるダイヤモンドもある、とされるが、動画では触れていない。",
           "圧力・温度は日本のJST報告書の抜粋（4〜6.5GPa・900〜1,400℃）。別資料は950〜1,400℃・4GPa以上、900〜1,000℃以下と述べ、幅がある。動画は幅で言った。",
           "圧力-温度の図は説明用の模式図。黒鉛とダイヤモンドの境界線は目安で、実際の位置は資料で少し違う。",
           "ダイヤモンドと黒鉛の違いと、圧力による安定領域の違いは、高圧実験の報告（科研費）と一般的な説明による。",
           "写真は、アフリカ産などの原石と、シベリア（ミール鉱山）のキンバーライト中のダイヤモンド。動画の「150km以深」の場所そのものを撮ったものではない。",
           "スカイツリーなどの身近な比較は、ご要望で入れていない。"],
)
