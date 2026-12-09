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
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import explain_draw as D  # noqa: E402

SW, SH = 1080, 1920
SPEAKER = "M"
_H = os.path.dirname(os.path.abspath(__file__))
MUSEUM = Image.open(os.path.join(_H, "photos", "museum.jpg")).convert("RGB")
GNEISS = Image.open(os.path.join(_H, "photos", "gneiss.jpg")).convert("RGB")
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


# ---------- 実写写真を大きく使う部品 ----------
@lru_cache(maxsize=16)
def _blur_bg(key):
    im = {"gneiss": GNEISS, "hisui": HISUI, "museum": MUSEUM}[key]
    s = max(SW / im.width, SH / im.height)
    b = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x, y = (b.width - SW) // 2, (b.height - SH) // 2
    b = b.crop((x, y, x + SW, y + SH)).filter(ImageFilter.GaussianBlur(28))
    return Image.eval(b, lambda v: int(v * 0.35)).convert("RGBA")


def _photo(key, lt, dur, cy=1180, z0=1.0, z1=1.1, h_max=980):
    """写真を横幅いっぱいに置く（ゆっくりズーム）。後ろは同じ写真をぼかして暗くしたもの"""
    im = {"gneiss": GNEISS, "hisui": HISUI, "museum": MUSEUM}[key]
    lay = _blur_bg(key).copy()
    z = z0 + (z1 - z0) * min(1, lt / max(dur, 0.1))
    w = SW
    h = int(w * im.height / im.width)
    h = min(h, h_max)
    src = im
    if int(SW * im.height / im.width) > h_max:      # 縦に長い写真は上下を切る
        ch = int(im.width * h_max / SW)
        top = (im.height - ch) // 2
        src = im.crop((0, top, im.width, top + ch))
    zw, zh = int(w * z), int(h * z)
    big = src.resize((zw, zh), Image.LANCZOS)
    x0, y0 = (zw - w) // 2, (zh - h) // 2
    fg = big.crop((x0, y0, x0 + w, y0 + h)).convert("RGBA")
    lay.alpha_composite(fg, (0, cy - h // 2))
    return lay


def _credit(lay, text):
    d = ImageDraw.Draw(lay)
    D.label(d, (540, SH - 60), text, 24, (230, 230, 230), stroke=3)


@lru_cache(maxsize=64)
def _tex(base, seed, amp, scale):
    return D.noise_tex((SW, SH), base, amp, scale, seed).convert("RGBA")


def _poly_tex(lay, pts, base, seed, amp=14, scale=5):
    """質感つきの多角形（岩・地層）。ふちに明るい線を引いて立体感を出す"""
    m = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.5))
    lay.paste(_tex(base, seed, amp, scale), (0, 0), m)


@lru_cache(maxsize=16)
def _stone_img(r):
    """写真（片麻岩）を丸い石の形に切り抜いたもの"""
    S = 4 * r
    w, h = GNEISS.size
    c = GNEISS.crop((w // 2 - 300, h // 2 - 300, w // 2 + 300, h // 2 + 300)).resize((S, S), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (S, S), 0)
    pts = [(S / 2 + S * 0.46 * math.cos(a) * (0.9 + 0.1 * math.sin(3 * a + 1)),
            S / 2 + S * 0.38 * math.sin(a) * (0.9 + 0.1 * math.cos(2 * a))) for a in [i * math.pi / 12 for i in range(24)]]
    ImageDraw.Draw(m).polygon(pts, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(2))
    c.putalpha(m)
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.putalpha(m.point(lambda v: v * 0.5))
    return c, sh.filter(ImageFilter.GaussianBlur(r * 0.25))


def _stone(lay, cx, cy, r):
    c, sh = _stone_img(r)
    S = c.width
    lay.alpha_composite(sh, (int(cx - S / 2 + r * 0.2), int(cy - S / 2 + r * 0.35)))
    lay.alpha_composite(c, (int(cx - S / 2), int(cy - S / 2)))


def _water(lay, y0, t):
    """海水：深さで暗くなるグラデーションと、ゆれる光の筋"""
    g = Image.new("RGBA", (SW, SH - y0))
    arr = np.zeros((SH - y0, SW, 4), np.uint8)
    f = np.linspace(0, 1, SH - y0)[:, None]
    arr[..., 0] = (30 - 22 * f)
    arr[..., 1] = (110 - 85 * f)
    arr[..., 2] = (170 - 110 * f)
    arr[..., 3] = 235
    g = Image.fromarray(arr, "RGBA")
    lay.alpha_composite(g, (0, y0))
    rays = Image.new("RGBA", (SW, SH))
    rd = ImageDraw.Draw(rays)
    for i in range(9):
        x = 60 + i * 130 + 25 * math.sin(t * 0.9 + i)
        rd.polygon([(x, y0), (x + 50, y0), (x + 150, y0 + 460), (x + 60, y0 + 460)], fill=(200, 235, 255, 22))
    lay.alpha_composite(rays.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(lay).line((0, y0, SW, y0), fill=(220, 240, 255, 255), width=3)


def hook(t, lt, dur):
    """数字の場面1：20億年が最初からカウントアップ（背景は片麻岩の実写）"""
    lay = _photo("gneiss", lt, dur, cy=1300, h_max=900)
    k = D.ease(lt / 1.5)
    _num(lay, (540, 840), f"{20 * k:.0f}億年", 240)
    _credit(lay, "参考: カナダ産の片麻岩 / Mike Beauregard / CC BY 2.0 / Wikimedia Commons")
    return lay


def river(t, lt, dur):
    lay = _photo("hisui", lt, dur, cy=1210, h_max=900)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1720), "岐阜県・飛騨川（飛水峡）", 54, YEL)
    D.label(d, (540, 1790), "1970年、川底で見つかった", 46, (240, 244, 250))
    _credit(lay, "写真: そらみみ / CC BY-SA 3.0 / Wikimedia Commons")
    return lay


def travel(t, lt, dur):
    """大陸の岩が削られた石が、川から海へ運ばれていく"""
    lay, d = _layer()
    # 大陸（右上がり）と川、海
    _water(lay, 1330, t)
    _poly_tex(lay, [(0, 1050), (360, 1050), (470, 1330), (560, 1420), (0, 1420)], (118, 96, 78), 2, 16, 5)
    _poly_tex(lay, [(0, 1050), (360, 1050), (372, 1070), (0, 1070)], (92, 120, 70), 3, 12, 5)   # 草地
    _poly_tex(lay, [(300, 1700), (1080, 1560), (1080, 1920), (0, 1920), (0, 1760)], (150, 128, 98), 5, 16, 4)   # 海底の堆積物
    d = ImageDraw.Draw(lay)
    D.label(d, (160, 990), "大陸", 56, (255, 255, 255))
    p = D.ease(lt / (dur * 0.92))
    pts = [(250, 1050), (420, 1260), (520, 1480), (760, 1630), (900, 1640)]
    seg = p * (len(pts) - 1)
    i = min(int(seg), len(pts) - 2)
    f = seg - i
    x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f
    y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f
    _stone(lay, x, y - 10, 42)
    return lay


def plate(t, lt, dur):
    """海のプレートが大陸の下へ沈みこみ、海底の石や泥がはがされて付け加わる（付加）"""
    lay, d = _layer()
    k = D.ease(lt / (dur * 0.85))
    _water(lay, 1250, t)
    _poly_tex(lay, [(520, 1560), (1080, 1840), (1080, 1180), (640, 1180)], (112, 92, 76), 7, 16, 5)   # 大陸
    _poly_tex(lay, [(0, 1560), (520, 1560), (1080, 1840), (1080, 1920), (520, 1660), (0, 1660)], (66, 68, 92), 8, 12, 4)  # 海のプレート
    _poly_tex(lay, [(0, 1560), (520, 1560), (520, 1540), (0, 1540)], (160, 138, 104), 9, 18, 4)   # 海底の堆積物
    wedge = [(520, 1560), (520 - 230 * k, 1560), (520 - 110 * k, 1560 - 80 * k), (520, 1560 - 140 * k)]
    _poly_tex(lay, wedge, (170, 146, 108), 10, 20, 4)
    for i in range(3):
        px = 60 + 440 * ((k * 1.6 + i / 3) % 1)
        _stone(lay, px, 1522, 24)
    d = ImageDraw.Draw(lay)
    D.arrow(d, (120, 1760), (440, 1760), (255, 255, 255), 18)
    D.label(d, (260, 1820), "海のプレート", 44, (235, 240, 250))
    D.label(d, (870, 1400), "大陸", 56, (255, 255, 255))
    D.label(d, (270, 1380), "石や泥が", 46, YEL)
    D.label(d, (270, 1436), "付け加わる", 46, YEL)
    return lay


@lru_cache(maxsize=8)
def _sphere(col):
    s = 96
    im = D.radial((s, s), tuple(min(255, c + 90) for c in col) + (255,), tuple(int(c * 0.45) for c in col) + (255,), 0.9)
    m = Image.new("L", (s, s), 0)
    ImageDraw.Draw(m).ellipse((2, 2, s - 3, s - 3), fill=255)
    out = im.convert("RGBA")
    out.putalpha(m.filter(ImageFilter.GaussianBlur(1)))
    return out


def halflife(t, lt, dur):
    """数字の場面：ウラン238の半減期は約45億年（原子を球で表現）"""
    lay, d = _layer()
    k = D.ease(lt / 1.5)
    _num(lay, (540, 860), f"約{45 * k:.0f}億年", 220)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1040), "ウラン238が半分になる時間", 52, (255, 240, 200))
    ch = lt > 1.5
    for i in range(20):
        x, y = 150 + (i % 10) * 85, 1280 + (i // 10) * 95
        sp = _sphere((255, 150, 60) if (ch and i % 2 == 1) else (70, 150, 255))
        lay.alpha_composite(sp.resize((70, 70), Image.LANCZOS), (x - 35, y - 35))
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
    """放射性同位体が一定の割合で変わっていく（球で表現）"""
    lay, d = _layer()
    r = random.Random(11)
    n = 50
    pts = [(r.uniform(170, 910), r.uniform(1010, 1590), r.random()) for _ in range(n)]
    k = D.ease(lt / (dur * 0.9))
    for x, y, v in pts:
        changed = v < 0.5 * k * 2
        sp = _sphere((255, 150, 60) if changed else (70, 150, 255))
        lay.alpha_composite(sp.resize((56, 56), Image.LANCZOS), (int(x - 28), int(y - 28)))
    d = ImageDraw.Draw(lay)
    D.label(d, (300, 1700), "もとの原子", 46, (90, 175, 255))
    D.label(d, (780, 1700), "変わった原子", 46, (255, 150, 60))
    return lay


def end(t, lt, dur):
    lay = _photo("museum", lt, dur, cy=1200, h_max=900)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1720), "岐阜県七宗町の「日本最古の石博物館」", 48, YEL)
    _credit(lay, "写真: そらみみ / CC BY-SA 4.0 / Wikimedia Commons")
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

PHOTOS = [dict(artist="Mike Beauregard（参考：カナダのAcasta片麻岩）", license="CC BY 2.0",
               page="https://commons.wikimedia.org/wiki/File:4,030,000,000_Years_Acasta_Gneiss.jpg"),
          dict(artist="そらみみ", license="CC BY-SA 3.0",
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
