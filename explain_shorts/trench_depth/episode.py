"""ふしぎな科学 日本の近くの海は、富士山が2つ沈むほど深い？（日本海溝）

事実の根拠:
- 日本海溝の最深部は 約8,020m（資料により8,058mとするものもある）。環境省：海溝は水深6,000m以上の細長い凹地で、プレートの沈み込みに伴う地形
- マリアナ海溝の最深は 10,920m±10m（海上保安庁の測量船「拓洋」の調査）
- 富士山の標高は 3,776m
計算（説明欄にも書く）:
- 3,776 + 8,020 ＝ 11,796m（約1万2,000m）
- 8,020 ÷ 3,776 ＝ 約2.1倍（富士山が2つ入る）
- 10,920 − 8,849 ＝ 2,071m（エベレストを沈めても、山頂はまだ海面の下約2,000m）
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import explain_draw as D  # noqa: E402
import explain_real as R  # noqa: E402

SW, SH = 1080, 1920
SPEAKER = "M"
_H = os.path.dirname(os.path.abspath(__file__))
_P = lambda n: Image.open(os.path.join(_H, "photos", n)).convert("RGB")  # noqa: E731
RELIEF, FUJI, EVEREST, WORLD = _P("relief.jpg"), _P("fuji.jpg"), _P("everest.jpg"), _P("world.jpg")
YEL = (255, 214, 60)


def _px(lat, lon):
    """日本の地形図上の画素（東経125°=135px、1°=43.1px／北緯45°=132px、1°=51.9px）"""
    return 135 + (lon - 125) * 43.1, 132 + (45 - lat) * 51.9


TRENCH = _px(38, 143.7)     # 日本海溝（東北沖）
JT_S = _px(34.5, 142.5)


def BG():
    return D.sky_bg((16, 34, 64), (6, 10, 24))


def _water(h, top=0.0):
    arr = np.zeros((h, SW, 4), np.uint8)
    f = np.linspace(0, 1, h)[:, None]
    arr[..., 0] = 40 - 30 * f
    arr[..., 1] = 130 - 100 * f
    arr[..., 2] = 195 - 120 * f
    arr[..., 3] = 235
    return Image.fromarray(arr, "RGBA")


def hook(t, lt, dur):
    lay, tr = R.map_view(RELIEF, TRENCH, 1.5, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=2.2)
    d = ImageDraw.Draw(lay)
    x, y = tr(*TRENCH)
    ph = (t * 0.9) % 1
    rr = 28 + 70 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 214, 60, int(230 * (1 - ph))), width=6)
    D.label(d, (x - 40, y - 80), "日本海溝", 56, (255, 255, 255), anchor="rm")
    k = D.ease(lt / 1.5)
    R.num(lay, (540, 790), f"約{int(8000 * k):,}m", 200, "日本海溝の深さ", 150)
    R.credit(lay, "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons")
    return lay


def fuji2(t, lt, dur):
    """富士山を2つ重ねて海に沈めると、日本海溝の深さにほぼ入る（数字の場面）"""
    lay = R._blur_bg(FUJI)
    s, y0 = 0.07, 1000
    k = D.ease(lt / 1.8)
    depth = int(8020 * s)
    lay.alpha_composite(_water(depth), (0, y0))
    d = ImageDraw.Draw(lay)
    d.line((0, y0, SW, y0), fill=(230, 245, 255, 255), width=4)
    D.label(d, (24, y0 - 30), "海面", 40, (255, 255, 255), anchor="lm")
    bot = y0 + depth
    fh = int(3776 * s)
    for i in range(2):
        top = bot - fh * (i + 1)
        vis = int(fh * min(1, max(0, 2 * k - i)))
        if vis > 4:
            tex = R.photo(FUJI, 0, 1, cy=0, h_max=fh)       # 写真を山の柱の質感に使う
            ph = FUJI.resize((300, fh), Image.LANCZOS).convert("RGBA").crop((0, fh - vis, 300, fh))
            lay.alpha_composite(ph, (170, bot - fh * i - vis))
            d.rectangle((170, bot - fh * i - vis, 470, bot - fh * i), outline=(255, 255, 255, 230), width=3)
            if vis == fh:
                D.label(d, (320, bot - fh * i - fh // 2), "富士山 3,776m", 40, (255, 255, 255))
    d.line((560, y0, 560, bot), fill=YEL + (255,), width=6)
    d.line((542, y0, 578, y0), fill=YEL + (255,), width=6)
    d.line((542, bot, 578, bot), fill=YEL + (255,), width=6)
    D.label(d, (600, (y0 + bot) // 2 - 40), "約8,020m", 66, YEL, anchor="lm")
    D.label(d, (600, (y0 + bot) // 2 + 30), "富士山の約2.1倍", 44, (255, 255, 255), anchor="lm")
    R.credit(lay, "写真: Batholith / パブリックドメイン / Wikimedia Commons")
    return lay


def why(t, lt, dur):
    """海のプレートが日本列島の下へ沈みこむ場所が、海溝になる（地図の上で矢印）"""
    lay, tr = R.map_view(RELIEF, _px(37, 141), 1.5, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.9)
    d = ImageDraw.Draw(lay)
    p = D.ease(lt / 1.6)
    ax, ay = tr(*_px(37.5, 148))
    bx, by = tr(*_px(37.0, 143.2))
    D.arrow(d, (ax, ay), (ax + (bx - ax) * p, ay + (by - ay) * p), YEL, 18)
    D.label(d, (ax + 10, ay - 56), "海のプレート", 48, (255, 255, 255), anchor="mm")
    lx, ly = tr(*_px(38.5, 139.5))
    D.label(d, (lx, ly), "日本列島", 48, (255, 255, 255))
    R.credit(lay, "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons")
    return lay


def defn(t, lt, dur):
    """水深6,000m以上の細長い谷を海溝と呼ぶ（地形図の上で、日本の東の海溝をなぞる）"""
    lay, tr = R.map_view(RELIEF, _px(36, 143), 1.15, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.35)
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.5)
    pts = [_px(43, 147.5), _px(40, 144.5), _px(37, 143.7), _px(34, 142.5), _px(32.5, 142.2)]
    sc = [tr(*p) for p in pts]
    n = max(1, int(len(sc) * k))
    for a, b in zip(sc[:n], sc[1:n + 1]):
        d.line((a[0], a[1], b[0], b[1]), fill=(255, 214, 60, 255), width=10)
    R.num(lay, (540, 800), "6,000m以上", 150)
    R.credit(lay, "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons")
    return lay


def total(t, lt, dur):
    """数字の場面：富士山の頂上から日本海溝の底までは、約1万2,000m"""
    lay = R._blur_bg(FUJI)
    k = D.ease(lt / 1.8)
    s, ytop, y0 = 0.07, 880, 880 + int(3776 * 0.07)
    bot = y0 + int(8020 * s)
    lay.alpha_composite(_water(bot - y0), (0, y0))
    fh = int(3776 * s)
    lay.alpha_composite(FUJI.resize((300, fh), Image.LANCZOS).convert("RGBA"), (170, ytop))
    d0 = ImageDraw.Draw(lay)
    d0.rectangle((170, ytop, 470, ytop + fh), outline=(255, 255, 255, 230), width=3)
    d = ImageDraw.Draw(lay)
    d.line((0, y0, SW, y0), fill=(230, 245, 255, 255), width=4)
    D.label(d, (24, y0 - 28), "海面", 40, (255, 255, 255), anchor="lm")
    ex = int(ytop + (bot - ytop) * k)
    d.line((560, ytop, 560, ex), fill=YEL + (255,), width=6)
    d.line((542, ytop, 578, ytop), fill=YEL + (255,), width=6)
    D.label(d, (600, (ytop + bot) // 2 - 30), f"約{int(round(11796 * k / 100)) * 100:,}m", 70, YEL, anchor="lm")
    D.label(d, (600, (ytop + bot) // 2 + 40), "頂上から海溝の底まで", 38, (255, 255, 255), anchor="lm")
    R.credit(lay, "写真: Batholith / パブリックドメイン / Wikimedia Commons")
    return lay


def mariana(t, lt, dur, hold=False):
    """数字の場面：マリアナ海溝は約10,920m。エベレストを沈めても山頂は海面の下"""
    lay = R._blur_bg(EVEREST)
    s, y0 = 0.062, 1000
    k = 1.0 if hold else D.ease(lt / 2.0)
    d10 = int(10920 * s * k)
    lay.alpha_composite(_water(int(10920 * s)), (0, y0))
    d = ImageDraw.Draw(lay)
    d.line((0, y0, SW, y0), fill=(230, 245, 255, 255), width=4)
    D.label(d, (24, y0 - 30), "海面", 40, (255, 255, 255), anchor="lm")
    bot = y0 + int(10920 * s)
    eh = int(8849 * s)
    ev = EVEREST.resize((300, eh), Image.LANCZOS).convert("RGBA")
    vis = int(eh * min(1, k * 1.2))
    if vis > 4:
        lay.alpha_composite(ev.crop((0, eh - vis, 300, eh)), (170, bot - vis))
        d.rectangle((170, bot - vis, 470, bot), outline=(255, 255, 255, 230), width=3)
    D.label(d, (320, bot - eh // 2), "エベレスト", 40, (255, 255, 255)) if k > 0.9 else None
    d.line((560, y0, 560, bot * 0 + y0 + d10), fill=YEL + (255,), width=6)
    D.label(d, (600, y0 + 140), f"約{int(10920 * k):,}m", 66, YEL, anchor="lm")
    D.label(d, (600, y0 + 210), "マリアナ海溝（世界最深）", 40, (255, 255, 255), anchor="lm")
    if k > 0.95:
        D.label(d, (600, y0 + 330), "エベレストを沈めても", 40, (255, 255, 255), anchor="lm")
        D.label(d, (600, y0 + 385), "山頂はまだ", 40, YEL, anchor="lm")
        D.label(d, (600, y0 + 440), "海面の約2,000m下", 40, YEL, anchor="lm")
    R.credit(lay, "写真: haithanh / CC BY 2.0 / Wikimedia Commons")
    return lay


def fin(t, lt, dur):
    lay, tr = R.map_view(RELIEF, _px(33, 140), 0.95, cy=1180, h=1100, lt=lt, dur=dur, zoom_to=1.15)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1790), "海の中にも、山より深い谷がある", 48, YEL)
    R.credit(lay, "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons")
    return lay


DRAW = {"mariana2": lambda t, lt, dur: mariana(t, lt, dur, True), "hook": hook, "fuji2": fuji2, "defn": defn, "total": total, "why": why, "mariana": mariana, "fin": fin}

SCENES = [
    dict(chunks=["日本の沖には、", "深さ約8,000mの", "海がある。"], read="にほんの、おきには、ふかさ、やく、はっせんメートルの、うみが、ある。", draw="hook", sfx=[(2, "ding")]),
    dict(chunks=["富士山を沈めると、", "2つ入る深さ。"], read="ふじさんを、しずめると、ふたつ、はいる、ふかさ。", draw="fuji2", sfx=[(1, "ding")]),
    dict(chunks=["水深6,000m以上の", "細長い谷を、", "海溝と呼ぶ。"], read="すいしん、ろくせんメートルいじょうの、ほそながい、たにを、かいこうと、よぶ。", draw="defn"),
    dict(chunks=["海のプレートが、", "日本列島の下へ", "沈みこむ場所だから。"], read="うみの、プレートが、にほんれっとうの、したへ、しずみこむ、ばしょだから。", draw="why", sfx=[(2, "rise")]),
    dict(chunks=["富士山の頂上から", "海溝の底までは、", "約1万2,000メートル。"], read="ふじさんの、ちょうじょうから、かいこうの、そこまでは、やく、いちまん、にせんメートル。", draw="total", sfx=[(2, "ding")]),
    dict(chunks=["世界一深い", "マリアナ海溝は", "約1万920メートル。"], read="せかいいち、ふかい、マリアナかいこうは、やく、いちまん、きゅうひゃくにじゅうメートル。", draw="mariana", sfx=[(2, "ding")]),
    dict(chunks=["エベレストを", "沈めても、", "まだ海の中。"], read="エベレストを、しずめても、まだ、うみの、なか。", draw="mariana2"),
    dict(chunks=["海の中にも、", "山より深い谷が", "ある。"], read="うみの、なかにも、やまより、ふかい、たにが、ある。", draw="fin"),
]

THUMB = dict(photo="photos/fuji.jpg", focus=0.4, dark=0.35, top=["日本の沖の海は"], big=["約8,000m", "富士山が2つ入る"],
             bottom=["日本海溝の深さ"], credit="写真: Batholith / パブリックドメイン / Wikimedia Commons")

PHOTOS = [dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg"),
          dict(artist="Batholith", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Mount_Fuji_20120203_a.jpg"),
          dict(artist="haithanh", license="CC BY 2.0", page="https://commons.wikimedia.org/wiki/File:Everest_mountain.jpg")]

META = dict(
    title="日本の沖の海は、富士山が2つ入る深さ｜日本海溝としくみ #shorts #科学 #地学",
    alt_titles=["日本海溝は約8,000m 海のプレートが沈む場所 #shorts #科学", "マリアナ海溝はエベレストより深い #shorts #地学"],
    lead="日本の東の沖には、深さ約8,000mの日本海溝があります。富士山（3,776m）を2つ重ねて沈められる深さです。",
    points=["日本海溝の最深部は約8,020m（資料により8,058m）。富士山の約2.1倍の深さ",
            "海溝は、水深6,000m以上の細長い凹地で、プレートの沈みこみにともなってできる地形（環境省）",
            "富士山の頂上から日本海溝の底までは約11,800m（3,776＋8,020）",
            "世界一深いマリアナ海溝は約10,920m（±10m）。エベレスト（約8,849m）を沈めても山頂は海面の約2,000m下",
            "日本の東の沖では、海の太平洋プレートが、日本列島ののる陸側のプレートの下へ沈みこんでいる"],
    principle=("地球の表面は、何枚ものプレートでおおわれています。海のプレートは重くて、陸のプレートとぶつかる場所で、その下へ沈みこみます。"
               "沈みこむところは、海底が引きずりこまれてV字の深い谷になり、これが海溝です。日本の東の沖では、太平洋プレートが日本列島の下へ沈みこんでいるため、"
               "深い日本海溝ができています。"),
    sources=[("環境省「生物多様性の観点から重要度の高い海域」（海溝の定義：水深6,000m以上）", "https://www.env.go.jp/nature/biodic/kaiyo-hozen/kaiiki/kaitei/313.html"),
             ("日本海溝（Wikipedia）", "https://ja.wikipedia.org/wiki/%E6%97%A5%E6%9C%AC%E6%B5%B7%E6%BA%9D"),
             ("日本海溝（コトバンク）", "https://kotobank.jp/word/%E6%97%A5%E6%9C%AC%E6%B5%B7%E6%BA%9D-110095"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg"),
             ("写真: Mount Fuji 20120203 a.jpg / Batholith / パブリックドメイン", "https://commons.wikimedia.org/wiki/File:Mount_Fuji_20120203_a.jpg"),
             ("写真: Everest mountain.jpg / haithanh / CC BY 2.0", "https://commons.wikimedia.org/wiki/File:Everest_mountain.jpg")],
    tags=["日本海溝", "マリアナ海溝", "海溝", "プレート", "富士山", "エベレスト", "海の深さ", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#日本海溝", "#shorts"],
    pinned="富士山は3,776m、日本海溝は約8,020m。では、日本でいちばん高い山と、いちばん深い海の差は何メートルでしょう？",
    notes=["日本海溝の最深部は資料により約8,020m（Wikipedia）〜8,058m（コトバンク）。動画は「約8,000m」と丸め、説明欄に8,020mと書いた。海上保安庁・JAMSTECの原典は確認できていない。",
           "マリアナ海溝の10,920m（±10m）は、検索結果にあった測量船「拓洋」の調査値。近年の測定で値が変わっている可能性がある。",
           "富士山の3,776mは広く知られた値だが、国土地理院のページ本体はこの環境では確認していない。",
           "「エベレストを沈めても山頂は約2,000m下」は 10,920−8,849＝2,071m の計算。",
           "地図は、日本の海底地形つきの地形図（Eric Gaba）の上に、緯度経度から位置を計算して印をつけた。矢印は大まかな向きの図示。"],
)
