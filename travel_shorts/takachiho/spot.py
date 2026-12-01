"""ふしぎな絶景の科学 高千穂峡（30秒・全画面型・立体地形）

事実の根拠:
- 柱状節理のそそり立つ渓谷は、火砕流が急に冷えてできたもので、長い時間をかけて今のV字型の崖にけずられた … 国土交通省 観光庁 多言語解説
- 阿蘇の火山活動の火砕流が五ヶ瀬川へ流れ出て急に冷え、長い年月をかけて侵食されてできたV字峡谷 … 観光案内（たびよみ ほか）
- 1934年11月10日に国の名勝・天然記念物に指定 … 国土交通省 観光庁 多言語解説
- 真名井の滝は高さ約17m … 国土交通省 観光庁 多言語解説
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import terrain3d as T3  # noqa: E402

FULL = True
PHOTO_FULL = True
TITLE = "ふしぎな絶景の科学"
ACCENT = (140, 230, 200)
PLACE = dict(name="高千穂峡", pref="宮崎県高千穂町", lat=32.7022, lon=131.3035)
MAP_CREDITS = ["立体地形: 出典 国土地理院（標高タイル・航空写真を加工して作成。高さを2倍に強調）"]

SW, SH = 1080, 1920
_M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps")
_DEM = np.load(os.path.join(_M, "dem_z11.npy"))
_TEX = np.array(Image.open(os.path.join(_M, "photo_z11.jpg")).convert("RGB"))
_MPP = 156543.03 * math.cos(math.radians(32.8)) / 2 ** 11
TAKA, ASO = (1017, 1011), (726, 696)
C = (870, 850)
ARGS = dict(az=-45, el=22, dist=70000)
yy, xx = np.ogrid[:_TEX.shape[0], :_TEX.shape[1]]


def _mark(p, r=10):
    m = np.zeros_like(_TEX)
    m[(xx - p[0]) ** 2 + (yy - p[1]) ** 2 < r ** 2] = 255
    return m


_ZERO = np.zeros_like(_TEX)


def _r(tex, target=C, **kw):
    a = dict(ARGS)
    a.update(kw)
    return T3.render(_DEM, tex, _MPP, target, exag=2.0, size=(540, 960), fill_gaps=True, **a).resize((SW, SH), Image.BICUBIC)


def _scr(p, target=C, r=10, **kw):
    m = np.array(_r(_mark(p, r), target, **kw).convert("L")).astype(int) - np.array(_r(_ZERO, target, **kw).convert("L")).astype(int)
    ys, xs = np.nonzero(m > 100)
    return (xs.mean(), ys.mean()) if len(xs) else None


_BASE = _r(_TEX)
_PT = {"taka": _scr(TAKA), "aso": _scr(ASO, r=30)}
_R = random.Random(4)
_P = [(_R.random(), _R.gauss(0, 1), _R.uniform(0.7, 1.3)) for _ in range(160)]
GOLD, LAVA = (170, 255, 220), (255, 140, 60)


def _rings(im, p, color, size=140, k=1.0, t=0.0):
    lay = Image.new("RGB", (SW, SH))
    d = ImageDraw.Draw(lay)
    for i in range(3):
        ph = (t * 0.7 + i / 3) % 1
        r = 20 + size * ph
        d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), outline=tuple(int(v * (1 - ph) * k) for v in color), width=7)
    return ImageChops.add(ImageChops.add(im, lay.filter(ImageFilter.GaussianBlur(8))), lay)


def place(t, lt):
    """阿蘇の外輪山の東、高千穂峡に光の輪"""
    k = min(1.0, lt / 1.5)
    return _rings(_BASE.copy(), _PT["taka"], GOLD, k=k, t=t)


def flow(t, lt):
    """阿蘇から火砕流が広がって、高千穂まで流れてくる（光の粒の演出）"""
    a, b = _PT["aso"], _PT["taka"]
    lay = Image.new("RGB", (SW, SH))
    d = ImageDraw.Draw(lay)
    dx, dy = b[0] - a[0], b[1] - a[1]
    nx, ny = -dy, dx
    nl = math.hypot(nx, ny)
    for u, off, sp in _P:
        f = (u + t * 0.18 * sp) % 1
        x = a[0] + dx * f + nx / nl * off * 45 * (0.3 + f)
        y = a[1] + dy * f + ny / nl * off * 45 * (0.3 + f)
        r = 4 + 6 * f
        c = 1 - 0.5 * f
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(v * c) for v in LAVA))
    im = ImageChops.add(_BASE, lay.filter(ImageFilter.GaussianBlur(6)))
    return _rings(ImageChops.add(im, lay), a, LAVA, size=120, t=t)


FIGS = {"place": place, "flow": flow}

V = "Takachiho_Gorge_-_01.jpg"
SCENES = [
    dict(spk="Z", ex="panic", say="谷の両側が、石の柱でできた崖なのだ！",
         read="たにの、りょうがわが、いしの、はしらで、できた、がけなのだ！",
         head="崖が\n石の柱！？", show=("photo", V, "in"), head_y=560),
    dict(spk="M", say="宮崎県の高千穂峡。じつはこの岩、阿蘇山の噴火と関係があるの。",
         read="みやざきけんの、たかちほきょう。じつは、この、いわ、あそさんの、ふんかと、かんけいが、あるの。",
         head="高千穂峡", show=("fig", "place")),
    dict(spk="M", say="阿蘇の大噴火で、高温の火砕流がここまで流れてきて、川の谷を埋めたの。",
         read="あその、だいふんかで、こうおんの、かさいりゅうが、ここまで、ながれてきて、かわの、たにを、うめたの。",
         head="阿蘇の火砕流が\n流れてきた", show=("fig", "flow")),
    dict(spk="M", say="それが急に冷えて固まるとき、縮んで柱の形に割れたのよ。",
         read="それが、きゅうに、ひえて、かたまるとき、ちぢんで、はしらの、かたちに、われたのよ。",
         head="冷えて縮み\n柱に割れた", show=("photo", "Takachiho_Gorge__52133213631_.jpg", "in")),
    dict(spk="M", say="その岩を、五ヶ瀬川が長い時間をかけてけずり、深いV字の谷になったの。",
         read="その、いわを、ごかせがわが、ながい、じかんを、かけて、けずり、ふかい、ブイじの、たにに、なったの。",
         head="川がけずって\nV字の谷に", show=("photo", "Manai_Falls_at_Takachiho_Gorge.jpg", "right")),
    dict(spk="M", say="真ん中に真名井の滝があるの。国の名勝と天然記念物になっているのよ。",
         read="まんなかに、まないのたきが、あるの。くにの、めいしょうと、てんねんきねんぶつに、なっているのよ。",
         head="真名井の滝", show=("photo", "Takachiho_Gorge__52133238863_.jpg", "in")),
    dict(spk="Z", say="火山と川が作った、柱の谷だったのだ！",
         read="かざんと、かわが、つくった、はしらの、たにだったのだ！",
         head="火山と川が\n作った谷！", show=("photo", "Takachiho_Gorge__52132194587_.jpg", "out")),
]

META = dict(
    title="崖が石の柱！？高千穂峡は阿蘇の噴火と川が作った #shorts #宮崎 #科学",
    alt_titles=["高千穂峡の柱の崖のひみつ #shorts #高千穂峡", "阿蘇の火砕流が作った谷！？ #shorts #科学 #宮崎"],
    lead="宮崎県高千穂町の高千穂峡は、柱のような岩の崖が続く深い谷です。もとは阿蘇山の大噴火で流れてきた火砕流でした。",
    points=["阿蘇の火山活動の火砕流が五ヶ瀬川の谷へ流れこみ、急に冷えて固まった",
            "冷えて固まるときに縮み、柱の形に割れた（柱状節理）",
            "その岩を五ヶ瀬川が長い時間をかけてけずり、V字の深い谷になった",
            "高さ約17mの真名井の滝がある。1934年に国の名勝・天然記念物"],
    principle=("火砕流は、火山灰や軽石、火山ガスが混ざった高温の流れです。厚く積もった火砕流は、自分の熱で火山灰どうしがくっつき、"
               "かたい岩（溶結凝灰岩）になります。冷えて固まるときに体積が縮むので、表面から下へ向かって割れ目が入り、"
               "柱の形に割れます（柱状節理）。その後、川が割れ目にそって岩を少しずつけずり取るため、垂直な崖が続く深い谷ができました。"),
    sources=[("国土交通省 観光庁 多言語解説（高千穂峡）", "https://www.mlit.go.jp/tagengo-db/common/001552883.pdf"),
             ("国土交通省 観光庁 多言語解説（高千穂峡 真名井の滝と三つの橋）", "https://www.mlit.go.jp/tagengo-db/common/001539177.docx"),
             ("国土交通省 観光庁 多言語解説（高千穂 Overview）", "https://www.mlit.go.jp/tagengo-db/en/H30-01356.html"),
             ("たびよみ（高千穂峡の成り立ち）", "https://tabi-mag.jp/mz0068/")],
    tags=["高千穂峡", "高千穂", "真名井の滝", "五ヶ瀬川", "阿蘇山", "火砕流", "柱状節理", "溶結凝灰岩", "V字谷", "宮崎県",
          "名勝", "天然記念物", "絶景", "ふしぎな絶景", "地学", "科学", "shorts"],
    hashtags=["#宮崎", "#絶景", "#科学", "#高千穂峡", "#shorts"],
    pinned="ボートで真名井の滝の近くまで行けます。次はどこのふしぎな絶景が見たい？",
    notes=["火砕流の年代は資料により約12万年前・9万年前などがあり、観光案内の記述しか見つからなかったため、動画では言っていない。",
           "光の粒は阿蘇から高千穂へ火砕流が流れたことを表した演出で、実際の流れた道すじそのものではない。",
           "立体地形は高さを2倍に強調している。",
           "産総研の地質図は、作成時にサーバーが応答しなかったため使っていない。",
           "「溶結凝灰岩」は説明欄の原理だけで述べた。"],
)
