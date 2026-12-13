"""ふしぎな科学 地面を掘ると、1kmで何℃上がる？（地温勾配）

事実の根拠（検索結果の抜粋で確認。産総研ほか）:
- 地下30kmまでの平均的な地下増温率は、100mにつき2〜3℃
- 地温勾配＝深さとともに地中の温度が上がる割合
計算（説明欄にも書く）:
- 100mで2〜3℃ → 1kmで20〜30℃（中央の約25℃）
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
ONSEN, JIGOKU, RELIEF = _P("onsen.jpg"), _P("jigoku.jpg"), _P("relief.jpg")
YEL = (255, 214, 60)
CR_O = "写真: Markmark28 / CC BY-SA 3.0 / Wikimedia Commons"
CR_J = "写真: 663highland / CC BY-SA 3.0 / Wikimedia Commons"
CR_M = "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons"


def BG():
    return D.sky_bg((40, 24, 20), (12, 8, 8))


def hook(t, lt, dur):
    lay = R.photo(JIGOKU, lt, dur, cy=1280, h_max=1000, focus=0.45)
    R.credit(lay, CR_J)
    return lay


def _col(lay, x0, x1, top, bot, depth_frac, labels):
    """地下の断面：上が冷たく（青）下が熱い（赤）"""
    d = ImageDraw.Draw(lay)
    h = bot - top
    for i in range(h):
        f = i / h
        c = (int(70 + 185 * f), int(80 + 40 * (1 - abs(f - 0.4))), int(120 - 90 * f))
        d.line((x0, top + i, x1, top + i), fill=c + (255,))
    d.rectangle((x0, top, x1, bot), outline=(255, 255, 255, 200), width=4)
    return d


def hundred(t, lt, dur):
    """数字の場面：100m深くなるごとに2〜3℃"""
    lay = Image.new("RGBA", (SW, SH))
    _col(lay, 160, 420, 1000, 1760, 1, None)
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.6)
    for i in range(1, 6):
        y = 1000 + i * 760 / 6
        if k * 6 >= i - 0.2:
            d.line((420, y, 520, y), fill=(255, 255, 255, 230), width=4)
            D.label(d, (540, y), f"{i * 100}m　＋{i * 2}〜{i * 3}℃", 44, (255, 255, 255), anchor="lm")
    D.label(d, (290, 960), "地表", 44, (255, 255, 255))
    R.num(lay, (540, 790), "100mで＋2〜3℃", 120)
    return lay


def one(t, lt, dur):
    """数字の場面：1kmで約25℃（20〜30℃）"""
    lay = Image.new("RGBA", (SW, SH))
    _col(lay, 160, 420, 1000, 1760, 1, None)
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.6)
    D.label(d, (290, 960), "地表", 44, (255, 255, 255))
    y = 1760
    d.line((420, y, 520, y), fill=(255, 255, 255, 230), width=4)
    D.label(d, (540, y), "深さ1km", 52, (255, 255, 255), anchor="lm")
    R.num(lay, (540, 790), f"約{int(25 * k)}℃", 230, "上がる（20〜30℃）", 185)
    return lay


def why(t, lt, dur):
    lay = R.photo(ONSEN, lt, dur, cy=1280, h_max=1000, focus=0.4)
    d = ImageDraw.Draw(lay)
    for i in range(5):
        x = 200 + i * 170
        ph = (t * 0.5 + i * 0.2) % 1
        y = 1700 - ph * 500
        D.arrow(d, (x, y + 90), (x, y), (255, 150, 60, int(230 * min(1, ph * 5, (1 - ph) * 5))), 14)
    D.label(d, (540, 1790), "地下の熱が、ゆっくり地表へ伝わってくる", 42, YEL)
    R.credit(lay, CR_O)
    return lay


def onsen(t, lt, dur):
    lay = R.photo(ONSEN, lt, dur, cy=1280, h_max=1000, z0=1.0, z1=1.1, focus=0.5)
    R.credit(lay, CR_O)
    return lay


def fin(t, lt, dur):
    lay, tr = R.map_view(RELIEF, (135 + 18 * 43.1, 132 + 11 * 51.9), 1.0, cy=1250, h=1050, lt=lt, dur=dur, zoom_to=1.15)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 800), "足の下は、深いほど熱い", 64, YEL)
    R.credit(lay, CR_M)
    return lay


def three(t, lt, dur):
    """数字の場面：深さ3kmでは、約75℃高い（25℃×3の単純計算）"""
    lay = Image.new("RGBA", (SW, SH))
    _col(lay, 160, 420, 1000, 1760, 1, None)
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.6)
    D.label(d, (290, 960), "地表", 44, (255, 255, 255))
    d.line((420, 1760, 520, 1760), fill=(255, 255, 255, 230), width=4)
    D.label(d, (540, 1760), "深さ3km", 52, (255, 255, 255), anchor="lm")
    R.num(lay, (540, 790), f"約{int(75 * k)}℃", 230, "上がる（25℃×3の計算）", 185)
    return lay


def where_(t, lt, dur):
    lay = R.photo(JIGOKU, lt, dur, cy=1280, h_max=1000, z0=1.1, z1=1.0, focus=0.45)
    D.label(ImageDraw.Draw(lay), (540, 1790), "火山の近くは、増え方がもっと急", 46, YEL)
    R.credit(lay, CR_J)
    return lay


DRAW = {"three": three, "where": where_, "hook": hook, "hundred": hundred, "one": one, "why": why, "onsen": onsen, "fin": fin}

SCENES = [
    dict(chunks=["地面を掘ると、", "何℃ずつ", "熱くなる？"], read="じめんを、ふかく、ほると、なんどずつ、あつく、なる。", draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["100m深くなると、", "約2〜3℃上がる。", "これを地温勾配という。"], read="ひゃくメートル、ふかくなると、やく、に、から、さんど、あがる。これを、ちおんこうばいと、いう。", draw="hundred", sfx=[(2, "ding")]),
    dict(chunks=["深さ1kmなら、", "約25℃", "高くなる。"], read="ふかさ、いちキロなら、やく、にじゅうごど、たかく、なる。", draw="one", sfx=[(2, "ding")]),
    dict(chunks=["深さ3kmなら、", "約75℃高くなる。"], read="ふかさ、さんキロなら、やく、ななじゅうごど、たかく、なる。", draw="three", sfx=[(1, "ding")]),
    dict(chunks=["地球の内側の熱が、", "地表へ向かって", "伝わるから。"], read="ちきゅうの、うちがわの、ねつが、ちひょうへ、むかって、つたわるから。", draw="why"),
    dict(chunks=["ただし場所で", "大きく違い、", "火山の近くは急。"], read="ただし、ばしょで、おおきく、ちがい、かざんの、ちかくは、きゅう。", draw="where"),
    dict(chunks=["温泉は、", "熱せられた地下水が", "湧いたもの。"], read="おんせんは、ねっせられた、ちかすいが、わいた、もの。", draw="onsen", sfx=[(0, "pop")]),
    dict(chunks=["足の下は、", "深いほど熱い。", "地球の熱が、", "今も伝わっている。"], read="あしの、したは、ふかいほど、あつい。ちきゅうの、ねつが、いまも、つたわって、いる。", draw="fin"),
]

THUMB = dict(photo="photos/jigoku.jpg", focus=0.5, dark=0.3, top=["地面を掘ると"], big=["1kmで", "約25℃上がる"],
             bottom=["地温勾配のしくみ"], credit="写真: 663highland / CC BY-SA 3.0 / Wikimedia Commons")

PHOTOS = [dict(artist="Markmark28", license="CC BY-SA 3.0", page="https://commons.wikimedia.org/wiki/File:Tsurunoyu_onsen_rotenburo2.JPG"),
          dict(artist="663highland", license="GFDL / CC BY-SA 3.0 / CC BY 2.5", page="https://commons.wikimedia.org/wiki/File:Beppu_Shiraike-jigoku02n4272.jpg"),
          dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")]

META = dict(
    title="地面を掘ると、1kmで何℃上がる？地温勾配と温泉のしくみ #shorts #科学 #地学",
    alt_titles=["温泉はなぜ熱い？地下の温度のはなし #shorts #地学", "地面の下は深いほど熱い理由 #shorts #科学"],
    lead="地面は深くなるほど温度が上がります。平均で100mにつき2〜3℃、1kmなら約20〜30℃です。",
    points=["地中の温度が深さとともに上がる割合を地温勾配という",
            "地下30kmまでの平均的な増温率は、100mにつき2〜3℃（検索結果の抜粋で確認）",
            "これを1kmに直すと20〜30℃（動画では中央の約25℃）。場所によって大きく違う",
            "温泉は、地下で熱せられた水がわき出したもの"],
    principle=("地球の内部には、地球ができた時の熱や、岩石に含まれる放射性元素が壊れる時に出る熱があります。"
               "この熱が内側から外側へゆっくり伝わるので、地表に近いほど冷たく、深いほど熱くなります。"
               "火山の近くなど、熱の通り道がある場所では増え方がずっと急になります。"),
    sources=[("産総研 AIST Today（地熱・地温勾配）", "https://www.gsj.jp/data/aisttoday/vol04_10_p33.pdf"),
             ("北海道大学 学術成果（地温勾配の解説）", "https://eprints.lib.hokudai.ac.jp/repo/huscap/all/38141/01_Ehara.pdf"),
             ("Geothermal gradient（Wikipedia）", "https://en.wikipedia.org/wiki/Geothermal_gradient"),
             ("写真: Tsurunoyu onsen rotenburo2.JPG / Markmark28 / CC BY-SA 3.0", "https://commons.wikimedia.org/wiki/File:Tsurunoyu_onsen_rotenburo2.JPG"),
             ("写真: Beppu Shiraike-jigoku02n4272.jpg / 663highland / CC BY-SA 3.0", "https://commons.wikimedia.org/wiki/File:Beppu_Shiraike-jigoku02n4272.jpg"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")],
    tags=["地温勾配", "温泉", "地熱", "地球内部", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#温泉", "#shorts"],
    pinned="温泉の温度は、場所によってまったく違います。近くの温泉の源泉温度を調べてみてください。",
    notes=["「100mにつき2〜3℃」は産総研などの資料の記述として検索結果の抜粋で確認。このPDF本体は、この環境から開けなかった。",
           "「1kmで約25℃」は、2〜3℃から求めた自分の計算（20〜30℃の中央値）。場所により大きく変わる。",
           "「温泉は熱せられた地下水がわき出したもの」は一般的な説明。温泉の種類（火山性・非火山性）による違いは動画では扱っていない。",
           "写真は別府・鶴の湯の温泉。画面の図は地温勾配のイメージ図で、実測値ではない。",
           "地球の中心の温度は earth_core、コラ半島の深い穴は kola_hole で扱い済み。この動画は「掘るとどれくらいずつ熱くなるか」だけに絞った。"],
)
