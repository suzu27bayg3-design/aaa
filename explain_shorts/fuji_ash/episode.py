"""ふしぎな科学 富士山が噴火したら、東京まで灰は来る？

事実の根拠:
- 1707年の宝永噴火は16日間続き、噴出物は偏西風にのって江戸（東京）にも降った（内閣府 災害教訓の継承に関する専門調査会報告書）
- 内閣府は、宝永噴火と同じ規模の噴火を想定して、首都圏の降灰の影響を検討している（広域降灰対策）
- 降灰の厚さと影響の目安（内閣府・気象庁の資料）:
  0.5mm 鉄道が止まる / 3mm 停電の可能性 / 3cm 自動車が通行できない / 30cm 木造家屋がたおれる可能性
- 富士山〜東京都心は約100km
計算（説明欄にも書く）:
- コピー用紙1枚は約0.1mm → 0.5mm は約5枚分
- 1707年は 2026年から約320年前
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
HOEI = Image.open(os.path.join(_H, "photos", "hoei.jpg")).convert("RGB")
GRAY, YEL, AIR = (190, 190, 200), (255, 214, 60), (200, 225, 255)
FUJI, TOKYO = (200, 1500), (880, 1500)
_R = random.Random(5)
_ASH = [(_R.uniform(0, 1), _R.uniform(0, 1), _R.uniform(0.6, 1.5)) for _ in range(90)]


def BG():
    return D.sky_bg((38, 44, 66), (14, 16, 28))


def _layer():
    lay = Image.new("RGBA", (SW, SH))
    return lay, ImageDraw.Draw(lay)


def _fuji(d, c, s=1.0, ash=0.0):
    x, y = c
    d.polygon([(x - 190 * s, y), (x - 40 * s, y - 210 * s), (x + 40 * s, y - 210 * s), (x + 190 * s, y)], fill=(90, 110, 150))
    d.polygon([(x - 62 * s, y - 160 * s), (x - 40 * s, y - 210 * s), (x + 40 * s, y - 210 * s), (x + 62 * s, y - 160 * s)], fill=(240, 245, 250))
    d.rectangle((x - 300 * s, y, x + 300 * s, y + 24 * s), fill=(70, 100, 70))


def _tokyo(d, c, s=1.0, dx=0):
    x, y = c
    for i, (w, h, col) in enumerate(((50, 120, (120, 140, 175)), (60, 190, (140, 160, 195)), (46, 100, (110, 130, 165)), (56, 150, (130, 150, 185)))):
        xx = x - 110 * s + i * 66 * s
        d.rectangle((xx, y - h * s, xx + w * s, y), fill=col)
        for j in range(int(h / 30)):
            d.rectangle((xx + 10 * s, y - h * s + 12 * s + j * 30 * s, xx + 18 * s, y - h * s + 20 * s + j * 30 * s), fill=(255, 230, 150))
    d.rectangle((x - 140 * s, y, x + 140 * s, y + 22 * s), fill=(70, 80, 100))


def _plume(d, t, k, base, tip, rise=260, a=170):
    """噴煙：富士山の火口から東へたなびく灰の雲（k=0→1で東へ伸びる）"""
    x0, y0 = base
    for i in range(46):
        f = i / 45
        if f > k:
            break
        x = x0 + (tip[0] - x0) * f
        y = y0 - rise * math.sin(min(1, f * 1.6) * math.pi / 2) + (tip[1] - y0 + rise) * f ** 2
        r = 36 + 52 * f + 6 * math.sin(t * 3 + i)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 140, 135, int(a * (1 - 0.4 * f))))


def hook(t, lt, dur):
    lay, d = _layer()
    _fuji(d, FUJI, 1.2)
    _tokyo(d, TOKYO, 1.0)
    d.line((FUJI[0] + 30, FUJI[1] + 90, TOKYO[0] - 20, TOKYO[1] + 90), fill=(255, 255, 255, 160), width=6)
    D.label(d, (540, FUJI[1] + 150), "約100km", 54, (230, 240, 255))
    D.label(d, (FUJI[0], FUJI[1] + 55), "富士山", 44, AIR, stroke=5)
    D.label(d, (TOKYO[0], TOKYO[1] + 55), "東京", 44, AIR, stroke=5)
    _plume(d, t, 0.45 * D.ease(lt / 1.5), (FUJI[0], FUJI[1] - 250), (540, FUJI[1] - 300), 120)
    D.label(d, (TOKYO[0], FUJI[1] - 330), "？", 150, (255, 255, 255))
    return lay


def history(t, lt, dur):
    """数字の場面1：約320年前の宝永噴火"""
    lay, d = _layer()
    _fuji(d, FUJI, 1.2)
    _tokyo(d, TOKYO, 1.0)
    _plume(d, t, D.ease(lt / 1.8), (FUJI[0], FUJI[1] - 250), (TOKYO[0], TOKYO[1] - 330), 230)
    num = Image.new("RGBA", (SW, SH))
    nd = ImageDraw.Draw(num)
    k = D.ease(lt / 1.4)
    D.label(nd, (540, 1000), f"{int(round(1707 * k))}年", 190, (255, 240, 200), stroke=12, edge=(150, 60, 10))
    D.label(nd, (540, 1160), f"（約{int(round(320 * k))}年前）", 64, (255, 240, 200), stroke=8, edge=(150, 60, 10))
    lay.alpha_composite(D.glow(num, 10))
    d = ImageDraw.Draw(lay)
    D.label(d, (TOKYO[0], TOKYO[1] + 55), "江戸", 44, AIR, stroke=5)
    return lay


def wind(t, lt, dur):
    lay, d = _layer()
    _fuji(d, FUJI, 1.2)
    _tokyo(d, TOKYO, 1.0)
    _plume(d, t, 1.0, (FUJI[0], FUJI[1] - 250), (TOKYO[0], TOKYO[1] - 330), 230, 150)
    for i, y in enumerate((900, 1020, 1140)):
        ph = (t * 0.5 + i * 0.3) % 1
        x0 = 100 + 700 * ph
        D.arrow(d, (x0, y), (x0 + 220, y), AIR, 20)
    D.label(d, (540, 820), "上空の強い西風", 56, AIR)
    D.label(d, (540, FUJI[1] + 150), "（偏西風）", 48, AIR)
    return lay


def spread(t, lt, dur):
    """首都圏に灰が広がる"""
    lay, d = _layer()
    k = D.ease(lt / 1.8)
    # 地図：富士山から東へ扇形に広がる灰
    fan = Image.new("RGBA", (SW, SH))
    fd = ImageDraw.Draw(fan)
    for i in range(30):
        f = i / 29
        if f > k:
            break
        x = FUJI[0] + (TOKYO[0] + 60 - FUJI[0]) * f
        r = 60 + 330 * f
        fd.ellipse((x - r, 1500 - r * 0.8, x + r, 1500 + r * 0.8), fill=(170, 160, 150, 26))
    lay.alpha_composite(fan)
    d = ImageDraw.Draw(lay)
    _fuji(d, FUJI, 1.2)
    _tokyo(d, TOKYO, 1.0)
    for sx, sy, sp in _ASH[:60]:
        xx = FUJI[0] + (sx * 0.9 + t * 0.15 * sp) % 1.0 * 900
        yy = 1000 + sy * 700 + 40 * math.sin(t + sx * 9)
        if xx < FUJI[0] + (TOKYO[0] - FUJI[0]) * k + 120:
            d.ellipse((xx - 4, yy - 4, xx + 4, yy + 4), fill=(210, 205, 200, 190))
    D.label(d, (540, 900), "広い範囲に灰が降る", 56, (230, 225, 220))
    return lay


def paper(t, lt, dur):
    """数字の場面2：0.5ミリ＝紙5枚。電車が止まる"""
    lay, d = _layer()
    k = D.ease(lt / 1.4)
    num = Image.new("RGBA", (SW, SH))
    nd = ImageDraw.Draw(num)
    D.label(nd, (540, 900), f"{0.5 * k:.1f}", 280, (255, 240, 200), stroke=14, edge=(150, 60, 10))
    D.label(nd, (540, 1100), "ミリ", 90, (255, 240, 200), stroke=10, edge=(150, 60, 10))
    lay.alpha_composite(D.glow(num, 12))
    d = ImageDraw.Draw(lay)
    # コピー用紙5枚（約0.1mm×5）
    n = int(5 * k + 0.001)
    for i in range(n):
        y = 1380 - i * 16
        d.rounded_rectangle((300, y, 780, y + 10), 3, fill=(250, 250, 245))
    D.label(d, (540, 1470), "コピー用紙 約5枚ぶん", 52, (230, 240, 255))
    # 線路と電車
    d.line((60, 1690, 1020, 1690), fill=(180, 180, 190), width=8)
    d.line((60, 1720, 1020, 1720), fill=(180, 180, 190), width=8)
    x = 90 + 520 * D.ease(lt / 1.2)
    d.rounded_rectangle((x, 1610, x + 360, 1690), 24, fill=(235, 240, 245))
    d.rectangle((x + 10, 1645, x + 350, 1660), fill=(60, 120, 200))
    if lt > 1.2:
        D.xmark(d, (x + 180, 1650), 60, (lt - 1.2) / 0.4)
    return lay


def ladder(t, lt, dur):
    """数字の場面3：厚さと影響のはしご"""
    lay, d = _layer()
    rows = [("0.5ミリ", "電車が止まる", 0.03), ("3ミリ", "停電のおそれ", 0.10), ("3センチ", "車が走れない", 0.38), ("30センチ", "木造の家がたおれることも", 1.0)]
    base = 1760
    for i, (th, txt, hf) in enumerate(rows):
        y0 = 1000 + i * 190
        kk = D.ease((lt - 0.2 - i * 0.55) / 0.5)
        if kk <= 0:
            continue
        w = 110 + 700 * hf
        d.rounded_rectangle((70, y0 + 40, 70 + w * kk, y0 + 110), 18, fill=(170, 160, 150))
        D.label(d, (70, y0), th, 60, YEL, anchor="lm")
        D.label(d, (360, y0), txt, 48, (235, 240, 250), anchor="lm")
    return lay


def end(t, lt, dur):
    lay, d = _layer()
    D.window(lay, HOEI, (540, 1180), 340, lt / 0.6)
    d = ImageDraw.Draw(lay)
    D.label(d, (540, 1580), "宝永噴火で積もった火山れき（宝永火口）", 46, YEL)
    D.label(d, (540, 1670), "灰への備えが大切", 52, (230, 235, 245))
    D.label(d, (540, SH - 60), "写真: Alpsdake / CC BY-SA 4.0 / Wikimedia Commons", 24, (230, 230, 230), stroke=3)
    return lay


DRAW = {"hook": hook, "history": history, "wind": wind, "spread": spread, "paper": paper, "ladder": ladder, "end": end}

SCENES = [
    dict(chunks=["富士山が", "噴火したら、", "東京まで", "灰は来るの？"], draw="hook"),
    dict(chunks=["1707年の", "宝永噴火では、", "江戸にも", "灰が降った。"],
         read="せんななひゃくななねんの、ほうえいふんかでは、えどにも、はいが、ふった。", draw="history", sfx=[(0, "ding")]),
    dict(chunks=["上空の", "強い西風が、", "灰を", "東へ運ぶから。"],
         read="じょうくうの、つよい、にしかぜが、はいを、ひがしへ、はこぶから。", draw="wind"),
    dict(chunks=["同じ規模の", "噴火が起きれば、", "首都圏でも", "広く灰が降ると", "想定されている。"],
         read="おなじ、きぼの、ふんかが、おきれば、しゅとけんでも、ひろく、はいが、ふると、そうていされている。", draw="spread"),
    dict(chunks=["たった", "0.5ミリで、", "電車が止まる。"],
         read="たった、れいてんごミリで、でんしゃが、とまる。", draw="paper", sfx=[(1, "ding"), (2, "boom")]),
    dict(chunks=["3センチで", "車が走れず、", "30センチで", "木造の家が", "たおれることも。"],
         read="さんセンチで、くるまが、はしれず、さんじゅうセンチで、もくぞうの、いえが、たおれることも。", draw="ladder", sfx=[(0, "pop"), (2, "boom")]),
    dict(chunks=["遠くの", "火山でも、", "灰の備えが", "必要なんだ。"],
         read="とおくの、かざんでも、はいの、そなえが、ひつようなんだ。", draw="end"),
]

THUMB = dict(photo="photos/Mount_Fuji_20120203_a.jpg", focus=0.42, top=["富士山が噴火したら"], big=["0.5ミリで", "電車が止まる"],
             bottom=["東京まで灰は来る？"], credit="写真: Batholith / パブリックドメイン / Wikimedia Commons")

PHOTOS = [dict(artist="Alpsdake", license="CC BY-SA 4.0",
               page="https://commons.wikimedia.org/wiki/File:Hoei_Crater_s4_-_cropped.jpg")]

META = dict(
    title="富士山が噴火したら東京にも灰が降る！？0.5mmで電車が止まる #shorts #科学 #火山",
    alt_titles=["富士山の灰は東京までどう届く？ #shorts #科学", "灰が0.5mm積もると電車が止まる？ #shorts #雑学"],
    lead="富士山から東京までは約100km。でも、上空の西風にのって、灰は東京まで届きます。",
    points=["1707年の宝永噴火は16日間続き、噴出物は偏西風にのって江戸にも降った（内閣府の報告書）",
            "内閣府は宝永噴火と同じ規模の噴火を想定して、首都圏の広域降灰の影響を検討している",
            "降灰の厚さと影響の目安：0.5mmで鉄道が止まる、3mmで停電のおそれ、3cmで自動車が通行できない、30cmで木造家屋がたおれる可能性",
            "0.5mmは、コピー用紙（約0.1mm）で約5枚ぶん"],
    principle=("富士山のような大きな火山が爆発的に噴火すると、火山灰（細かくくだけたガラスや岩のかけら）が噴煙として空高くふき上がります。"
               "日本の上空には、1年を通して西から東へ強い風（偏西風）が吹いているため、灰は風下の東、つまり関東の方へ流されます。"
               "軽い灰は遠くまで運ばれ、薄く広く積もります。灰は雨にぬれると重くなり、電気を通すため、"
               "わずかな厚さでも電車の信号や送電に支障が出ます。"),
    sources=[("内閣府 防災情報「1707 富士山宝永噴火」報告書（災害教訓の継承に関する専門調査会）", "https://www.bousai.go.jp/kyoiku/kyokun/kyoukunnokeishou/rep/1707_houei_fujisan_funka/index.html"),
             ("内閣府「大規模噴火時の広域降灰対策検討WG」資料（降灰厚と影響の目安）", "https://www.bousai.go.jp/kazan/kouhaikyougikai/kyougikai1kai/pdf/shiryo3.pdf"),
             ("気象庁「降灰に関する検討会」資料", "https://www.jma.go.jp/jma/kishou/shingikai/kentoukai/2025kouhai/01/02-1.pdf"),
             ("写真: Hoei Crater s4 - cropped.jpg / Alpsdake / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Hoei_Crater_s4_-_cropped.jpg")],
    tags=["富士山", "噴火", "降灰", "火山灰", "宝永噴火", "偏西風", "東京", "科学", "雑学", "ふしぎな科学", "防災", "shorts"],
    hashtags=["#科学", "#富士山", "#火山", "#shorts"],
    pinned="じゃあ、火山灰って、そもそも何でできているの？答えがわかる人はコメントで！",
    notes=["江戸にも灰が降ったことは内閣府報告書の災害概略で確認。江戸での厚さの数字は確認できていないので動画では言っていない。",
           "動画では「首都圏でも広く灰が降る」までにとどめ、東京の具体的な厚さ（cm）は資料の本文を確認できなかったため言っていない。",
           "0.5mm=コピー用紙約5枚は、紙1枚を約0.1mmとした目安の計算。",
           "1707年→2026年で約320年前（2026−1707=319）。",
           "厚さと影響の目安（0.5mm鉄道、3mm停電、3cm自動車、30cm木造家屋）は内閣府・自治体の資料の記載。"],
)
