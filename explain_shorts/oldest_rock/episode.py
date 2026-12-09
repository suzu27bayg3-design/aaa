"""ふしぎな科学 日本でいちばん古い石は、何億年前？

事実の根拠（産総研 地質ニュース・岐阜県観光ほか）:
- 1970年、岐阜県七宗町の飛騨川の河床で見つかった「上麻生礫岩」の中の片麻岩の礫が、放射年代で約20億年前（資料により約20.5億年）。日本最古の石とされる
- この石は大陸の岩が削られた礫で、川・海底の谷を通って海溝付近までたまり、のちに日本列島に付け加わったと考えられている
- 地球の年齢は約46億年（約45.4億年）
計算（説明欄にも書く）:
- 地球の46億年を1年（365日）にたとえると、20億年前は (46−20)÷46×365 ≒ 206日目 ≒ 7月25日ごろ
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import explain_draw as D  # noqa: E402

SW, SH = 1080, 1920
SPEAKER = "M"
_H = os.path.dirname(os.path.abspath(__file__))
MUSEUM = Image.open(os.path.join(_H, "photos", "museum.jpg")).convert("RGB")
HISUI = Image.open(os.path.join(_H, "photos", "hisui.jpg")).convert("RGB")
YEL = (255, 214, 60)
ROCK = (150, 130, 120)


def BG():
    return D.sky_bg((40, 40, 62), (14, 14, 26))


def _layer():
    lay = Image.new("RGBA", (SW, SH))
    return lay, ImageDraw.Draw(lay)


def _num(lay, xy, text, size, unit=None, uy=0):
    num = Image.new("RGBA", (SW, SH))
    nd = ImageDraw.Draw(num)
    D.label(nd, xy, text, size, (255, 240, 200), stroke=14, edge=(150, 60, 10))
    if unit:
        D.label(nd, (xy[0], xy[1] + uy), unit, int(size * 0.32), (255, 240, 200), stroke=10, edge=(150, 60, 10))
    lay.alpha_composite(D.glow(num, 12))


def _stone(d, c, r, col=ROCK):
    x, y = c
    pts = [(x + r * math.cos(a) * (0.85 + 0.15 * math.sin(3 * a + 1)), y + r * math.sin(a) * (0.7 + 0.12 * math.cos(2 * a)))
           for a in [i * math.pi / 8 for i in range(16)]]
    d.polygon(pts, fill=col, outline=(235, 225, 215))
    for dx, dy in ((-0.3, -0.2), (0.25, 0.1), (-0.1, 0.3)):
        d.line((x + r * dx - 12, y + r * dy, x + r * dx + 14, y + r * dy - 4), fill=(110, 95, 90), width=5)


def hook(t, lt, dur):
    """数字の場面1：20億年が最初からカウントアップ"""
    lay, d = _layer()
    k = D.ease(lt / 1.5)
    _num(lay, (540, 880), f"{20 * k:.0f}億年", 240)
    d = ImageDraw.Draw(lay)
    _stone(d, (540, 1400), 280 + 10 * math.sin(t * 2))
    return lay


def river(t, lt, dur):
    lay, d = _layer()
    D.window(lay, HISUI, (540, 1180), 360, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1600), "岐阜県・飛騨川（飛水峡）", 52, YEL)
    D.label(d, (540, 1680), "1970年、川底で見つかった", 44, (230, 235, 245))
    D.label(d, (540, SH - 60), "写真: そらみみ / CC BY-SA 3.0 / Wikimedia Commons", 24, (230, 230, 230), stroke=3)
    return lay


def travel(t, lt, dur):
    """大陸で生まれた岩が、川と海底の谷で運ばれ、海溝のそばで日本に付け加わる"""
    lay, d = _layer()
    d.rectangle((0, 1300, SW, SH), fill=(40, 90, 160))                        # 海
    d.polygon([(0, 1300), (0, 1000), (340, 1000), (480, 1300)], fill=(120, 100, 80))   # 大陸
    d.polygon([(780, 1300), (1080, 1300), (1080, 1180), (900, 1180)], fill=(150, 130, 100))  # 日本列島（付加体）
    D.label(d, (160, 940), "大陸", 52, (255, 255, 255))
    D.label(d, (930, 1120), "日本列島", 52, (255, 255, 255))
    D.label(d, (640, 1790), "海溝", 44, (200, 215, 235))
    p = D.ease(lt / (dur * 0.9))
    x = 250 + 560 * p
    y = 1090 + 120 * min(1, p * 1.5) + (440 * max(0, p - 0.6) / 0.4 if p > 0.6 else 0) * 0.55
    _stone(d, (x, y), 52)
    D.arrow(d, (300, 1560), (700, 1560), (255, 255, 255), 20)
    return lay


def plate(t, lt, dur):
    """海のプレートが沈みこむとき、海底の石や泥がはがされて大陸のふちに付け加わる（付加）"""
    lay, d = _layer()
    k = D.ease(lt / (dur * 0.85))
    d.rectangle((0, 1250, SW, SH), fill=(40, 90, 160))
    d.polygon([(0, 1540), (520, 1540), (1080, 1830), (1080, 1920), (520, 1650), (0, 1650)], fill=(70, 70, 95))
    d.polygon([(520, 1540), (1080, 1830), (1080, 1250), (640, 1250)], fill=(120, 100, 80))
    d.polygon([(520, 1540), (520 - 220 * k, 1540), (520, 1540 - 130 * k)], fill=(155, 135, 105))
    for i in range(3):
        px = (60 + 460 * ((k * 1.6 + i / 3) % 1))
        _stone(d, (px, 1508), 26)
    D.arrow(d, (120, 1730), (440, 1730), (255, 255, 255), 18)
    D.label(d, (260, 1790), "海のプレート", 44, (230, 235, 245))
    D.label(d, (860, 1420), "大陸", 52, (255, 255, 255))
    D.label(d, (300, 1350), "石や泥が", 44, YEL)
    D.label(d, (300, 1405), "付け加わる", 44, YEL)
    return lay


def halflife(t, lt, dur):
    """数字の場面：ウラン238の半減期は約45億年"""
    lay, d = _layer()
    k = D.ease(lt / 1.5)
    _num(lay, (540, 860), f"約{45 * k:.0f}億年", 220)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1040), "ウラン238が半分になる時間", 52, (255, 240, 200))
    ch = lt > 1.5
    for i in range(20):
        x, y = 150 + (i % 10) * 85, 1280 + (i // 10) * 95
        d.ellipse((x - 32, y - 32, x + 32, y + 32), fill=(255, 150, 60) if (ch and i % 2 == 1) else (90, 175, 255))
    D.label(d, (540, 1560), "もとの原子が、半分に", 48, YEL)
    return lay


def calendar(t, lt, dur):
    """数字の場面2：地球の歴史を1年にたとえると、20億年前は7月下旬（206日目）"""
    lay, d = _layer()
    k = D.ease(lt / 1.6)
    _num(lay, (540, 880), f"{int(206 * k)}日目", 220)
    d = ImageDraw.Draw(lay)
    x0, x1, y = 90, 990, 1380
    d.rounded_rectangle((x0, y, x1, y + 70), 20, fill=(255, 255, 255, 60))
    d.rounded_rectangle((x0, y, x0 + (x1 - x0) * (206 / 365) * k, y + 70), 20, fill=YEL)
    for m in range(12):
        xm = x0 + (x1 - x0) * m / 12
        d.line((xm, y, xm, y + 70), fill=(20, 20, 40), width=3)
        D.label(d, (xm + (x1 - x0) / 24, y + 110), f"{m + 1}", 40, (230, 240, 255))
    D.label(d, (540, y + 200), "月", 40, (230, 240, 255))
    D.label(d, (540, 1650), "地球の46億年を1年にすると…", 50, YEL)
    return lay


def decay(t, lt, dur):
    """放射性同位体が一定の割合で変わっていく"""
    lay, d = _layer()
    r = random.Random(11)
    n = 60
    pts = [(r.uniform(160, 920), r.uniform(1000, 1600), r.random()) for _ in range(n)]
    k = D.ease(lt / (dur * 0.9))
    for x, y, v in pts:
        changed = v < 0.5 * k * 2
        col = (255, 150, 60) if changed else (90, 175, 255)
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=col)
    D.label(d, (300, 1700), "もとの原子", 46, (90, 175, 255))
    D.label(d, (780, 1700), "変わった原子", 46, (255, 150, 60))
    return lay


def end(t, lt, dur):
    lay, d = _layer()
    D.window(lay, MUSEUM, (540, 1180), 360, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1600), "岐阜県七宗町の「日本最古の石博物館」", 46, YEL)
    D.label(d, (540, SH - 60), "写真: そらみみ / CC BY-SA 4.0 / Wikimedia Commons", 24, (230, 230, 230), stroke=3)
    return lay


DRAW = {"hook": hook, "river": river, "travel": travel, "plate": plate, "halflife": halflife, "calendar": calendar, "decay": decay, "end": end}

SCENES = [
    dict(chunks=["日本でいちばん", "古い石は、", "約20億年前。"], read="にほんで、いちばん、ふるい、いしは、やく、にじゅうおくねんまえ。", draw="hook", sfx=[(2, "ding")]),
    dict(chunks=["岐阜県の", "飛騨川の底で", "見つかった。"], read="ぎふけんの、ひだがわの、そこで、みつかった。", draw="river"),
    dict(chunks=["でもこの石は、", "大陸で生まれ、", "川で運ばれてきた。"], read="でも、この、いしは、たいりくで、うまれ、かわで、はこばれて、きた。", draw="travel", sfx=[(2, "rise")]),
    dict(chunks=["海のプレートが沈むとき、", "海底の石や泥が", "日本に押し付けられた。"], read="うみの、プレートが、しずむとき、かいていの、いしや、どろが、にほんに、おしつけられた。", draw="plate"),
    dict(chunks=["地球の歴史を", "1年にたとえると、", "7月の下旬ごろ。"], read="ちきゅうの、れきしを、いちねんに、たとえると、しちがつの、げじゅんごろ。",
         draw="calendar", sfx=[(2, "ding")]),
    dict(chunks=["年代は、", "放射性同位体が", "一定の割合で", "変わることで測る。"], read="ねんだいは、ほうしゃせい、どういたいが、いっていの、わりあいで、かわることで、はかる。", draw="decay"),
    dict(chunks=["たとえばウラン238は、", "約45億年で", "半分になる。"], read="たとえば、ウラン、にひゃくさんじゅうはち、は、やく、よんじゅうごおくねんで、はんぶんに、なる。", draw="halflife", sfx=[(1, "ding")]),
    dict(chunks=["その石は、", "七宗町の博物館で", "見られる。"], read="その、いしは、ひちそうちょうの、はくぶつかんで、みられる。", draw="end"),
]

THUMB = dict(photo="photos/hisui.jpg", dark=0.3, top=["日本でいちばん古い石は"], big=["約20億年前", "岐阜の川底で発見"],
             bottom=["でも生まれは日本じゃない"], credit="写真: そらみみ / CC BY-SA 3.0 / Wikimedia Commons")

PHOTOS = [dict(artist="そらみみ", license="CC BY-SA 3.0",
               page="https://commons.wikimedia.org/wiki/File:Hisuikyo_Valley_near_Hichiso_Precambrian_Museum_1.jpg"),
          dict(artist="そらみみ", license="CC BY-SA 4.0",
               page="https://commons.wikimedia.org/wiki/File:Entrance_of_Hichiso_Precambrian_Museum.jpg")]

META = dict(
    title="日本でいちばん古い石は約20億年前｜岐阜の川底で見つかった #shorts #科学 #地学",
    alt_titles=["日本最古の石は何億年前？生まれは日本じゃない #shorts #科学", "地球の歴史を1年にすると、日本最古の石は7月 #shorts #地学"],
    lead="日本最古とされる石は、約20億年前のもの。岐阜県の飛騨川の川底で見つかりました。でも、この石が生まれたのは日本列島ではありません。",
    points=["1970年、岐阜県七宗町の飛騨川の河床で見つかった礫岩に、約20億年前（資料により約20.5億年）の片麻岩の礫が含まれていた",
            "この礫は大陸の岩が削られたもので、川や海底の谷を通って海溝付近までたまり、のちに日本列島に付け加わったと考えられている",
            "地球の46億年を1年にたとえると、20億年前は7月下旬ごろ（(46−20)÷46×365≒206日目）",
            "岩石の年代は、放射性同位体が一定の割合で別の元素に変わることを使ってはかる"],
    principle=("岩石の中には、ウランなどの放射性同位体が含まれています。放射性同位体は、時間とともに一定の割合で別の原子に変わるため、"
               "もとの原子と変わった原子の比を測れば、岩石ができてからの時間が分かります（放射年代測定）。"
               "日本列島は、海のプレートが大陸の下へ沈みこむ場所にあり、大陸から運ばれた岩や海底の堆積物が、"
               "海溝のそばで次々と押し付けられて（付加して）できました。そのため、古い大陸の岩のかけらが混ざっています。"),
    sources=[("環境省「放射線による健康影響等に関する統一的な基礎資料」（ウラン238の半減期は約45億年）", "https://www.env.go.jp/chemi/rhm/current/01-02-08.html"),
             ("産総研 地質調査総合センター「地質ニュース」（日本最古の石）", "https://www.gsj.jp/data/chishitsunews/00_02_03.pdf"),
             ("岐阜県観光公式「20億年前の石発見地」", "https://www.kankou-gifu.jp/spot/detail_4251.html"),
             ("USGS「Age of the Earth」（地球の年齢）", "https://pubs.usgs.gov/gip/geotime/age.html"),
             ("写真: Hisuikyo Valley near Hichiso Precambrian Museum 1.jpg / そらみみ / CC BY-SA 3.0", "https://commons.wikimedia.org/wiki/File:Hisuikyo_Valley_near_Hichiso_Precambrian_Museum_1.jpg"),
             ("写真: Entrance of Hichiso Precambrian Museum.jpg / そらみみ / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Entrance_of_Hichiso_Precambrian_Museum.jpg")],
    tags=["日本最古の石", "20億年", "岐阜", "七宗町", "飛騨川", "上麻生礫岩", "放射年代", "地球の歴史", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#岐阜", "#shorts"],
    pinned="じゃあ、地球でいちばん古い石は、何億年前のものか知ってる？答えがわかる人はコメントで！",
    notes=["ウラン238の半減期は約45億年（環境省資料。44.7億年とする資料もある）。動画では「約45億年」と丸めた。",
           "「海のプレートが沈むとき石や泥が付け加わる（付加）」は一般的な付加体の説明。この石がどの大陸から来たかは分かっていない。",
           "「日本最古」は、現在確認されている中で、という意味。年代は資料で約20億年〜約20.5億年とばらつくので「約20億年」と言っている。",
           "石を含む礫岩そのものの年代は資料で食いちがう（約2.7億年前、ジュラ紀など）。動画では言っていない。",
           "計算：(46−20)÷46×365≒206日目＝7月25日ごろ。地球の年齢は約46億年（USGSでは約45.4億年）としている。",
           "写真は見つかった場所に近い飛水峡と、日本最古の石博物館の入口。石そのものの写真は自由ライセンスのものが見つからなかった。"],
)
