"""ふしぎな科学 地震のゆれは、どれくらいの速さで伝わる？

事実の根拠（気象庁「緊急地震速報のしくみ」ほか）:
- P波は秒速約7km、S波は秒速約4km（地殻の中。場所で多少ちがう）
- 大きなゆれはS波。震源近くでP波をとらえ、震源・規模を素早く計算して、S波が来る前に知らせる
- 電波は光と同じ速さ（秒速約30万km）なので、ゆれより先に届く
- 震源に近い所では、計算・伝達の数秒が間に合わず、ゆれのほうが先になることがある
計算（説明欄にも書く）:
- 100km ÷ 4km/s = 25秒（S波の目安）
- 新幹線 時速300km = 83.3m/s。4000 ÷ 83.3 ≒ 48倍 → 約50倍（P波なら 7000÷83.3 ≒ 84倍）
"""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import explain_draw as D  # noqa: E402

SW, SH = 1080, 1920
SPEAKER = "M"
_H = os.path.dirname(os.path.abspath(__file__))
SEIS = Image.open(os.path.join(_H, "photos", "seis.jpg")).convert("RGB")
PCOL, SCOL, YEL = (90, 175, 255), (255, 150, 60), (255, 214, 60)
EPI = (200, 1500)       # 断面図の震源
TOWN = (900, 1030)      # 断面図の町（地表）
GY0, GY1 = 1030, 1780   # 地面の上下


def BG():
    return D.sky_bg((20, 36, 62), (8, 14, 26))


def _layer():
    lay = Image.new("RGBA", (SW, SH))
    return lay, ImageDraw.Draw(lay)


def _ground(lay):
    """地面の断面（茶色の層）"""
    d = ImageDraw.Draw(lay)
    d.rectangle((0, GY0, SW, GY1), fill=(74, 52, 40))
    for i, col in enumerate(((92, 64, 48), (66, 46, 36), (54, 38, 30))):
        d.rectangle((0, GY0 + 40 + i * 180, SW, GY0 + 40 + i * 180 + 90), fill=col)
    d.rectangle((0, GY0 - 14, SW, GY0 + 8), fill=(70, 130, 80))


def _house(d, x, y, s=1.0, dx=0):
    x += dx
    d.rectangle((x - 50 * s, y - 70 * s, x + 50 * s, y), fill=(235, 225, 205))
    d.polygon([(x - 66 * s, y - 70 * s), (x, y - 128 * s), (x + 66 * s, y - 70 * s)], fill=(200, 80, 70))
    d.rectangle((x - 14 * s, y - 44 * s, x + 14 * s, y), fill=(120, 90, 70))


def _rings(lay, t, col, sp, n=4, w=14, gap=260, origin=EPI):
    """震源から広がる輪（地面の中だけに描く）"""
    ring = Image.new("RGBA", (SW, SH))
    rd = ImageDraw.Draw(ring)
    for i in range(n):
        r = (t * sp + i * gap) % (gap * n)
        a = int(230 * (1 - r / (gap * n)))
        rd.ellipse((origin[0] - r, origin[1] - r, origin[0] + r, origin[1] + r), outline=col + (a,), width=w)
    mask = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(mask).rectangle((0, GY0, SW, GY1), fill=255)
    lay.paste(ring, (0, 0), Image.composite(ring.split()[3], Image.new("L", (SW, SH), 0), mask))


def _star(d, c, r, col=(255, 70, 60)):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    d.polygon(pts, fill=col)


def hook(t, lt, dur):
    lay, d = _layer()
    _ground(lay)
    _rings(lay, t, (255, 255, 255), 260, 3, 12)
    d = ImageDraw.Draw(lay)
    _star(d, EPI, 46 + 6 * math.sin(t * 6))
    shake = 7 * math.sin(t * 40) * min(1, max(0, (lt - 1.6) / 0.6))
    _house(d, TOWN[0], GY0 - 14, 1.5, shake)
    D.label(d, (EPI[0], EPI[1] + 90), "震源", 54, (255, 150, 140))
    D.label(d, (540, 1860), "？", 90, (255, 255, 255))
    return lay


def two(t, lt, dur):
    lay, d = _layer()
    _ground(lay)
    _rings(lay, t, PCOL, 520, 3, 14, 300)
    _rings(lay, t, SCOL, 300, 4, 16, 260)
    d = ImageDraw.Draw(lay)
    _star(d, EPI, 46)
    _house(d, TOWN[0], GY0 - 14, 1.5)
    k = D.pop((lt - 0.3) / 0.4)
    D.label(d, (300, 820), "P波", int(110 * k) + 1, PCOL)
    D.label(d, (300, 920), "先に来る", 50, (200, 225, 255))
    k2 = D.pop((lt - 1.5) / 0.4)
    D.label(d, (760, 820), "S波", int(110 * k2) + 1, SCOL)
    D.label(d, (760, 920), "あとから来る", 50, (255, 220, 190))
    return lay


def speed(t, lt, dur):
    """数字の場面1：P波とS波の速さ（メーターが 0→7 と 0→4）"""
    lay, d = _layer()
    k = D.ease(lt / 1.7)
    D.meter(lay, (290, 1000), 230, 0.875 * k, f"{7 * k:.0f}", "km/秒", PCOL)
    D.meter(lay, (790, 1000), 230, 0.5 * k, f"{4 * k:.0f}", "km/秒", SCOL)
    d = ImageDraw.Draw(lay)
    D.label(d, (290, 690), "P波", 80, PCOL)
    D.label(d, (790, 690), "S波", 80, SCOL)
    D.label(d, (540, 1380), "どちらも 1秒で数km進む", 56, (230, 240, 255))
    return lay


def _train(d, x, y, w):
    h = w * 0.16
    d.rounded_rectangle((x, y - h, x + w, y), int(h * 0.45), fill=(245, 248, 252))
    d.rectangle((x + 6, y - h * 0.42, x + w - 6, y - h * 0.3), fill=(30, 90, 190))
    d.pieslice((x + w - h * 1.3, y - h, x + w + h * 0.1, y + h * 0.2), -90, 20, fill=(245, 248, 252))
    for i in range(7):
        wx = x + w * (0.08 + i * 0.125)
        d.rounded_rectangle((wx, y - h * 0.86, wx + w * 0.07, y - h * 0.58), 6, fill=(80, 120, 170))


def shin(t, lt, dur):
    """数字の場面2：新幹線の約50倍（S波）"""
    lay, d = _layer()
    k = D.ease(lt / 1.6)
    num = Image.new("RGBA", (SW, SH))
    nd = ImageDraw.Draw(num)
    D.label(nd, (540, 1000), "約", 90, (255, 240, 200), stroke=10, edge=(150, 60, 10))
    D.label(nd, (540, 1150), f"{int(round(50 * k))}倍", 260, (255, 240, 200), stroke=14, edge=(150, 60, 10))
    lay.alpha_composite(D.glow(num, 12))
    d = ImageDraw.Draw(lay)
    # 上のレーン：新幹線（ゆっくり）
    D.label(d, (230, 1380), "新幹線（時速300km）", 44, (230, 240, 255))
    d.line((40, 1500, 1040, 1500), fill=(255, 255, 255, 90), width=6)
    _train(d, 40 + (lt * 70) % 520, 1496, 420)
    # 下のレーン：S波（すぐ走り抜ける）
    D.label(d, (200, 1600), "S波（秒速約4km）", 44, SCOL)
    d.line((40, 1720, 1040, 1720), fill=(255, 255, 255, 90), width=6)
    x = 40 + ((lt * 2.6) % 1.0) * 1000
    for i in range(6):
        d.ellipse((x - 30 - i * 40, 1690 + i * 3, x + 30 - i * 40, 1750 - i * 3), fill=SCOL + (int(255 * (1 - i / 6)),))
    return lay


def timer(t, lt, dur):
    """数字の場面3：震源から100km先で約25秒"""
    lay, d = _layer()
    k = D.ease(lt / 2.0)
    num = Image.new("RGBA", (SW, SH))
    nd = ImageDraw.Draw(num)
    D.label(nd, (540, 900), f"{int(round(25 * k))}", 330, (255, 240, 200), stroke=14, edge=(150, 60, 10))
    D.label(nd, (540, 1110), "秒", 90, (255, 240, 200), stroke=10, edge=(150, 60, 10))
    lay.alpha_composite(D.glow(num, 12))
    d = ImageDraw.Draw(lay)
    # 震源—町の線
    y = 1460
    d.line((200, y, 880, y), fill=(255, 255, 255, 130), width=8)
    _star(d, (200, y), 44)
    _house(d, 880, y + 10, 1.1)
    xw = 200 + 680 * k
    d.ellipse((xw - 24, y - 24, xw + 24, y + 24), fill=SCOL)
    D.label(d, (540, y + 90), "震源から100km", 52, (230, 240, 255))
    D.label(d, (540, y + 170), "100km ÷ 秒速4km ＝ 約25秒", 46, (200, 215, 235))
    return lay


def alert(t, lt, dur):
    """電波は一瞬／ゆれはあとから"""
    lay, d = _layer()
    y = 1450
    d.line((200, y, 880, y), fill=(255, 255, 255, 130), width=8)
    _star(d, (200, y), 44)
    # 電波：一瞬で町へ
    kr = min(1.0, lt / 0.35)
    xr = 200 + 680 * kr
    d.line((200, y - 40, xr, y - 40), fill=YEL + (230,), width=10)
    d.ellipse((xr - 20, y - 60, xr + 20, y - 20), fill=YEL)
    # S波：ゆっくり
    ks = min(1.0, max(0.0, lt / (dur - 0.1)))
    xs = 200 + 680 * ks
    d.ellipse((xs - 24, y + 14, xs + 24, y + 62), fill=SCOL)
    shake = 8 * math.sin(t * 40) if ks > 0.97 else 0
    _house(d, 880, y + 10, 1.1, shake)
    # スマホの警報
    if kr >= 1.0:
        pk = D.pop((lt - 0.4) / 0.4)
        w, h = 360 * pk, 220 * pk
        d.rounded_rectangle((540 - w / 2, 1020 - h / 2, 540 + w / 2, 1020 + h / 2), 30, fill=(255, 245, 230), outline=(230, 60, 50), width=10)
        if pk > 0.9:
            D.label(d, (540, 985), "緊急地震速報", 52, (200, 40, 30), stroke=0)
            D.label(d, (540, 1060), "強いゆれに警戒", 40, (60, 60, 60), stroke=0)
    D.label(d, (540, y + 150), "電波は光と同じ速さ（ほぼ一瞬）", 48, YEL)
    D.label(d, (540, y + 220), "ゆれ（S波）は あとから", 48, SCOL)
    return lay


def end(t, lt, dur):
    lay, d = _layer()
    D.window(lay, SEIS, (540, 1180), 340, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1580), "地震計が先にとらえて 知らせる", 56, YEL)
    D.label(d, (540, 1670), "震源に近い所は 間に合わないことも", 44, (230, 235, 245))
    D.label(d, (540, SH - 60), "写真: Alexdarek / CC BY-SA 4.0 / Wikimedia Commons", 24, (230, 230, 230), stroke=3)
    return lay


DRAW = {"hook": hook, "two": two, "speed": speed, "shin": shin, "timer": timer, "alert": alert, "end": end}

SCENES = [
    dict(chunks=["地震のゆれは", "どれくらいの", "速さで", "伝わるの？"], draw="hook"),
    dict(chunks=["ゆれには", "先に来るP波と、", "あとから来る", "S波がある。"],
         read="ゆれには、さきにくる、ピーハと、あとからくる、エスハが、ある。", draw="two"),
    dict(chunks=["P波は", "秒速約7キロ。", "S波は", "秒速約4キロ。"],
         read="ピーハは、びょうそく、やく、ななキロ。エスハは、びょうそく、やく、よんキロ。", draw="speed", sfx=[(1, "ding"), (3, "ding")]),
    dict(chunks=["S波でも", "新幹線の", "約50倍の", "速さだ。"],
         read="エスハ、でも、しんかんせんの、やく、ごじゅうばいの、はやさだ。", draw="shin", sfx=[(2, "ding")]),
    dict(chunks=["震源から", "100キロ先なら、", "大きなゆれまで", "約25秒。"],
         read="しんげんから、ひゃっキロさきなら、おおきなゆれまで、やく、にじゅうごびょう。", draw="timer", sfx=[(3, "ding")]),
    dict(chunks=["でも電波は", "光と同じ速さ。", "だから", "緊急地震速報は", "ゆれより先に届く。"],
         read="でも、でんぱは、ひかりと、おなじ、はやさ。だから、きんきゅうじしんそくほうは、ゆれより、さきに、とどく。",
         draw="alert", sfx=[(2, "pop")]),
    dict(chunks=["震源近くのゆれを", "先にとらえて", "知らせる", "しくみなんだ。"],
         read="しんげんちかくの、ゆれを、さきに、とらえて、しらせる、しくみなんだ。", draw="end"),
]

THUMB = dict(photo="photos/seis.jpg", dark=0.35, top=["地震のゆれは"], big=["新幹線の", "約50倍！？"],
             bottom=["緊急地震速報は", "なぜ先に届く？"], credit="写真: Alexdarek / CC BY-SA 4.0 / Wikimedia Commons")

PHOTOS = [dict(artist="Alexdarek", license="CC BY-SA 4.0",
               page="https://commons.wikimedia.org/wiki/File:Seismograph_sensor.jpg")]

META = dict(
    title="地震のゆれは新幹線の約50倍の速さで伝わる！？ #shorts #科学 #地震",
    alt_titles=["緊急地震速報はなぜゆれより先に届くの？ #shorts #科学", "地震のゆれの速さ、知ってる？ #shorts #雑学"],
    lead="地震のゆれは、秒速約4〜7km。でも電波はもっと速いから、ゆれが来る前に知らせることができます。",
    points=["先に来る小さなゆれ（P波）は秒速約7km、あとから来る大きなゆれ（S波）は秒速約4km（気象庁）",
            "S波は新幹線（時速300km＝秒速約83m）の約50倍の速さ",
            "震源から100km離れた場所なら、S波が着くまで約25秒（100km÷4km/s）",
            "緊急地震速報は、震源近くで先にP波をとらえ、電波でS波より先に知らせるしくみ",
            "ただし震源に近い場所では、計算と伝達の時間が間に合わず、ゆれのほうが先に来ることがある"],
    principle=("地震が起きると、岩盤の中を2種類の波が伝わります。先に着くP波は、岩石を縦に押し縮めながら進むので速く、"
               "あとから着くS波は、岩石を横にずらしながら進むので遅く、そのかわり大きく横にゆれます。"
               "この速さの差と、電波（光と同じ秒速約30万km）の圧倒的な速さを利用して、"
               "震源に近い地震計がP波をとらえたら、震源の位置と規模を素早く計算し、S波が来る前に電波で知らせます。"
               "これが緊急地震速報のしくみです。"),
    sources=[("気象庁「緊急地震速報のしくみ」", "https://www.jma.go.jp/jma/kishou/know/jishin/eew/shikumi/shikumi.html"),
             ("内閣府防災「緊急地震速報」", "https://www.bousai.go.jp/kyoiku/keigen/torikumi/ssh19001.html"),
             ("写真: Seismograph sensor.jpg / Alexdarek / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Seismograph_sensor.jpg")],
    tags=["地震", "緊急地震速報", "P波", "S波", "地震波", "新幹線", "科学", "雑学", "ふしぎな科学", "防災", "shorts"],
    hashtags=["#科学", "#地震", "#雑学", "#shorts"],
    pinned="じゃあ、富士山が噴火したら、東京には灰がどれくらい積もるの？答えがわかる人はコメントで！",
    notes=["P波7km/s・S波4km/s は気象庁の説明にある目安の値。場所（地下の構造）で多少変わる。",
           "新幹線は時速300km=83.3m/sとして計算。S波 4000÷83.3≒48倍→約50倍、P波は約84倍。",
           "100kmで約25秒は、S波が地表を直線で4km/sで進むとした単純計算。実際は震源の深さなどで前後する。",
           "緊急地震速報は、最大震度5弱以上が予想されたときに発表される（気象庁）。近い場所では間に合わないことがある。"],
)
