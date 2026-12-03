"""ふしぎな科学 日本列島は動いている（解説ショート・地質）

事実の根拠:
- 太平洋プレートとフィリピン海プレートは、陸のプレートに向かって1年あたり数cmの速度で動き、その下に沈み込んでいる … 気象庁
- 太平洋プレートは千島海溝・日本海溝で北米プレートの下に沈み込んでいる … 岩手大学
- 2011年東北地方太平洋沖地震で、電子基準点「牡鹿」（宮城県石巻市）が東南東へ約5.3m動き、約1.2m沈下した … 国土地理院
  （のちの測量成果の改定では、水平は女川町の三角点で最大5.85m、上下は「牡鹿」付属標で1.14m沈降）
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import explain_draw as D  # noqa: E402
import longform as L  # noqa: E402

SW, SH = 1080, 1920
SPEAKER = "M"
_H = os.path.dirname(os.path.abspath(__file__))
MAP = Image.open(os.path.join(L.ROOT, "assets", "maps", "japan.png")).convert("RGBA")
MAPI = dict(left=127.5, right=146.5, top=46.0, bottom=30.5)
CORS = Image.open(os.path.join(_H, "photos", "CORS_Noshiro.jpg")).convert("RGB")
OSHIKA = (38.29, 141.50)
YEL, RED, SEA, OCEAN, LAND, LAND2, MANT = (255, 214, 60), (240, 70, 60), (40, 110, 170), (40, 60, 110), (120, 170, 90), (150, 110, 70), (120, 50, 30)


def BG():
    return D.sky_bg((20, 40, 64), (8, 16, 28))


def _map(center=(540, 1080), w=900, zoom=1.0, focus=None):
    """日本地図を置く。zoom>1 で focus（緯度, 経度）に寄る。地図上の位置を返す関数もいっしょに返す"""
    W = int(w * zoom)
    s = W / MAP.width
    im = MAP.resize((W, int(MAP.height * s)), Image.LANCZOS)

    def xy(lat, lon):
        return ((lon - MAPI["left"]) / (MAPI["right"] - MAPI["left"]) * im.width,
                (MAPI["top"] - lat) / (MAPI["top"] - MAPI["bottom"]) * im.height)
    fx, fy = xy(*focus) if focus else (im.width / 2, im.height / 2)
    ox, oy = center[0] - fx, center[1] - fy
    return im, (ox, oy), (lambda lat, lon: (ox + xy(lat, lon)[0], oy + xy(lat, lon)[1]))


def _layer():
    lay = Image.new("RGBA", (SW, SH))
    return lay, ImageDraw.Draw(lay)


def japan(t, lt, dur):
    lay, d = _layer()
    im, (ox, oy), xy = _map(center=(540, 1180), w=820)
    jit = 6 * math.sin(t * 9) * max(0, 1 - lt / 1.5)  # 少しゆれる
    lay.alpha_composite(im, (int(ox + jit), int(oy)))
    d = ImageDraw.Draw(lay)
    for i in range(3):  # 太平洋側から押す矢印
        y = 1020 + i * 160
        ph = (t * 0.8 + i * 0.25) % 1
        D.arrow(d, (1040 - 60 * ph, y + 40), (900 - 60 * ph, y), (255, 120, 90), 22)
    D.label(d, (540, 1780), "？", 140, YEL)
    return lay


def _section(d, t, bend=0.0, snap=0.0):
    """プレートの断面。右から海のプレートが左下へもぐりこむ。bend で陸のプレートの先が下に引きずられる"""
    top = 1230
    d.rectangle((0, 1500, SW, 1700), fill=MANT)  # マントル
    d.rectangle((560, top - 80, SW, top), fill=SEA)  # 海
    # 海のプレート（右から左下へ）
    poly = [(SW, top), (SW, top + 120), (620, top + 140), (330, 1700), (190, 1700), (520, top + 10)]
    d.polygon(poly, fill=OCEAN)
    for i in range(6):  # 動いている縞
        u = ((t * 0.12 + i / 6) % 1)
        x = SW - u * (SW - 560)
        d.line((x, top + 15, x - 10, top + 105), fill=(80, 110, 170), width=8)
    # 陸のプレート（先が引きずられて下がる）
    tipy = top + 70 * bend - 60 * snap
    d.polygon([(0, top - 120), (560, top - 110 + 40 * bend - 30 * snap), (640, tipy), (500, top + 120), (0, top + 160)], fill=LAND2)
    d.rectangle((0, top - 150, 560, top - 115), fill=LAND)
    D.arrow(d, (1000, top + 60), (760, top + 70), (255, 140, 100), 24)
    D.label(d, (820, top + 210), "太平洋プレート", 52, (200, 220, 255))
    D.label(d, (240, top - 220), "日本列島", 56, (220, 255, 200))


def plates(t, lt, dur):
    lay, d = _layer()
    _section(d, t)
    D.label(d, (540, 1810), "年に数センチ", 72, YEL)
    return lay


def strain(t, lt, dur):
    lay, d = _layer()
    k = D.ease(lt / dur)
    _section(d, t, bend=k)
    for i in range(int(6 * k)):  # ひずみの印
        x = 300 + i * 50
        d.arc((x, 1090, x + 40, 1130), 200, 340, fill=YEL, width=5)
    D.label(d, (540, 1810), "ひずみがたまる", 72, YEL)
    return lay


def snap(t, lt, dur):
    lay, d = _layer()
    k = D.ease(lt / 0.4)
    _section(d, t, bend=1 - k, snap=k * math.exp(-lt * 2) * (1 + 0.5 * math.sin(lt * 30)))
    if lt < 2.5:  # ゆれの線
        for r in (80, 140, 200):
            rr = r + 60 * ((lt * 2) % 1)
            d.arc((600 - rr, 1210 - rr, 600 + rr, 1210 + rr), 200, 340, fill=(255, 255, 255), width=6)
    D.label(d, (540, 1810), "巨大地震", 96, RED)
    return lay


def oshika(t, lt, dur):
    lay, d = _layer()
    z = 1 + 1.6 * D.ease(lt / 1.2)
    im, _, xy = _map(center=(470, 1200), zoom=z, focus=OSHIKA)
    lay.alpha_composite(im, (int(xy(MAPI["top"], MAPI["left"])[0]), int(xy(MAPI["top"], MAPI["left"])[1])))
    d = ImageDraw.Draw(lay)
    p = xy(*OSHIKA)
    k = D.ease((lt - 1.0) / 1.2)
    if k > 0:
        D.arrow(d, p, (p[0] + 380 * k, p[1] + 60 * k), RED, 30)
        D.label(d, (p[0] + 230, p[1] - 120), f"約{5.3 * k:.1f}m", 110, YEL)
    d.ellipse((p[0] - 16, p[1] - 16, p[0] + 16, p[1] + 16), fill=RED)
    D.label(d, (p[0] - 20, p[1] + 90), "牡鹿半島", 56, (255, 255, 255))
    return lay


def sink(t, lt, dur):
    lay, d = _layer()
    k = D.ease(lt / 1.2)
    gy = 1250 + 150 * k  # 地面が下がる
    d.rectangle((140, 1250, 940, 1280), fill=(255, 255, 255, 70))
    d.rectangle((140, gy, 940, gy + 300), fill=LAND2)
    d.rectangle((140, gy - 18, 940, gy), fill=LAND)
    D.arrow(d, (540, 1000), (540, 1000 + 200 * k + 10), RED, 30)
    D.ruler(d, 980, 1250, gy, "", YEL)
    D.label(d, (540, 1700), f"約{1.2 * k:.1f}m しずんだ", 96, YEL)
    return lay


def end(t, lt, dur):
    lay, d = _layer()
    D.window(lay, CORS, (540, 1200), 330, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1620), "電子基準点", 80, YEL)
    D.label(d, (540, SH - 60), "写真: 掬茶 / CC BY-SA 4.0 / Wikimedia Commons　地図: GSHHG (LGPL)", 24, (230, 230, 230), stroke=3)
    return lay


def cars(t, lt, dur):
    """約5.3m は、車（約4.5m）1台分より長い。矢印が伸び、車と並べて比べる"""
    lay, d = _layer()
    k = D.ease(lt / 1.2)
    y = 1250
    x0 = 120
    L = 840  # 5.3m を 840px に
    d.rectangle((60, y + 60, SW - 60, y + 80), fill=(90, 100, 120))
    D.car(d, x0, y + 50, L * 4.5 / 5.3, (240, 90, 80))
    D.label(d, (x0 + L * 4.5 / 5.3 / 2, y + 140), "車 約4.5m", 52, (230, 235, 255))
    arr = Image.new("RGBA", (SW, SH))
    D.arrow(ImageDraw.Draw(arr), (x0, y - 230), (x0 + L * k, y - 230), YEL, 30)
    lay.alpha_composite(D.glow(arr, 12))
    d = ImageDraw.Draw(lay)
    D.label(d, (540, y - 360), f"約{5.3 * k:.1f}m", 140, YEL)
    D.label(d, (540, 1650), "一瞬で 車1台分より長く", 64, (255, 255, 255))
    return lay


DRAW = {"cars": cars, "japan": japan, "plates": plates, "strain": strain, "snap": snap, "oshika": oshika, "sink": sink, "end": end}

SCENES = [
    dict(chunks=["日本列島って", "じつは", "今も", "動いてるって", "知ってた？"], draw="japan", sfx=[(0, "rumble"), (4, "pop")]),
    dict(chunks=["海の底の", "太平洋プレートが", "年に数センチずつ", "日本の下に", "もぐりこんでいる。"], draw="plates", sfx=[(2, "ding")]),
    dict(chunks=["そのせいで", "陸のプレートは", "引きずりこまれて", "少しずつ", "ひずんでいく。"], draw="strain", sfx=[(0, "rise")]),
    dict(chunks=["たえきれなくなると", "一気に", "はね返る。", "これが", "巨大地震だ。"], draw="snap", sfx=[(1, "boom"), (1, "rumble")]),
    dict(chunks=["2011年の地震では", "宮城県の", "牡鹿半島が", "東へ約5.3メートルも", "動いた。"], sfx=[(3, "ding")],
         read="にせんじゅういちねんの、じしんでは、みやぎけんの、おしかはんとうが、ひがしへ、やく、ごてんさんメートルも、うごいた。",
         draw="oshika"),
    dict(chunks=["一瞬で", "車1台分より", "長い距離だ。"], read="いっしゅんで、くるま、いちだいぶんより、ながい、きょりだ。", draw="cars", sfx=[(1, "ding")]),
    dict(chunks=["さらに", "約1.2メートル", "しずんだんだ。"], read="さらに、やく、いってんにメートル、しずんだんだ。", draw="sink", sfx=[(1, "ding")]),
    dict(chunks=["日本列島の動きは", "全国の", "電子基準点で", "いつも", "はかられているんだ。"], sfx=[(0, "pop")],
         read="にほんれっとうの、うごきは、ぜんこくの、でんしきじゅんてんで、いつも、はかられているんだ。", draw="end"),
]

PHOTOS = [dict(artist="掬茶", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:CORS_Noshiro.jpg")]

META = dict(
    title="日本列島は今も動いている！？地震で5m動いた半島 #shorts #科学 #地震",
    alt_titles=["日本列島が5.3m動いた日 #shorts #科学", "日本は年に数cmずつ押されている #shorts #雑学 #地学"],
    lead="日本列島は止まっていません。海のプレートに押され続け、2011年の地震では宮城県の牡鹿半島が一気に約5.3mも動きました。",
    points=["太平洋プレートなどの海のプレートは、1年に数cmずつ日本の下へ沈み込んでいる",
            "陸のプレートは引きずりこまれてひずみがたまり、たえきれなくなると一気にはね返る。これが海溝型の巨大地震",
            "2011年東北地方太平洋沖地震では、電子基準点「牡鹿」が東南東へ約5.3m動き、約1.2m沈下した（国土地理院）",
            "日本列島の動きは、全国の電子基準点（GNSS 連続観測）で測られている"],
    principle=("地球の表面は、何枚もの「プレート」という岩の板でおおわれていて、ゆっくり動いています。日本の東の海では、"
               "海のプレートが陸のプレートの下へ沈み込んでいます。沈み込むとき、陸のプレートの先も一緒に引きずりこまれ、"
               "ばねを押し縮めたように、ひずみ（たまった力）がたまります。ひずみが岩の強さをこえると、陸のプレートが一気にはね返り、"
               "巨大地震になります。そのとき地面も大きく動くので、2011年の地震では宮城県の半島が数mも動きました。"),
    sources=[("気象庁「地震発生のしくみ」", "https://www.jma.go.jp/jma/kishou/know/jishin/jishin/about_eq.html"),
             ("気象庁「千島海溝地震、日本海溝地震とは」", "https://www.jma.go.jp/jma/kishou/know/jishin/nceq/nihonchishima.html"),
             ("国土地理院「東北地方太平洋沖地震に伴う地殻変動について（牡鹿半島）」", "https://www.gsi.go.jp/chibankansi/chikakukansi_tohoku2.html"),
             ("国土地理院「三角点及び水準点の測量成果の改定値」", "https://www.gsi.go.jp/sokuchikijun/sokuchikijun60011.html"),
             ("国土地理院「東北地方太平洋沖地震から10年」", "https://www.gsi.go.jp/kanshi/h23touhoku_10years.html")],
    tags=["日本列島", "プレート", "太平洋プレート", "地震", "東日本大震災", "牡鹿半島", "電子基準点", "GNSS", "地殻変動",
          "地学", "科学", "雑学", "ふしぎな科学", "shorts"],
    hashtags=["#科学", "#地震", "#雑学", "#地学", "#shorts"],
    pinned="ハワイは日本に少しずつ近づいているって聞いたことある？本当かどうか、コメントで予想してね！",
    notes=["約5.3m・約1.2mは国土地理院の2011年3月の発表（電子基準点「牡鹿」）。のちの改定では最大5.85m（女川町の三角点）、1.14m沈降。",
           "プレートの速さは、気象庁の「1年あたり数cm」に合わせ、具体的な数字は言っていない。",
           "プレートの断面図は、しくみを説明するための模式的なイラスト（大きさの比は正確ではない）。",
           "地図は GSHHG 海岸線データ（LGPL）から作った日本地図。",
           "震災の被害の映像は使っていない。",
           "車の長さ約4.5mは一般的な乗用車の目安（比べるためのたとえ）。"],
)
