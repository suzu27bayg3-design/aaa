"""ふしぎな科学 日本列島は、いつ大陸から離れた？（日本海の拡大）

事実の根拠（検索結果の抜粋で確認。産総研 地質ニュース、解説記事ほか。ページ本体は未確認）:
- 約2,000万年前にユーラシア大陸の縁が引き裂かれ、日本列島が大陸から離れ始めた。日本海の拡大は約1,500万年前ごろに終わった
- 終了時期は研究者により約1,200万〜1,500万年前と幅がある
- 西南日本は時計回り、東北日本は反時計回りに回転しながら離れたと考えられる（観音開き）。東北日本の回転は研究が進んでいない
計算:
- 2,000万 − 1,500万 ＝ 約500万年かけて開いた（自分の計算）
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import explain_draw as D  # noqa: E402
import explain_real as R  # noqa: E402

SW, SH = 1080, 1920
SPEAKER = "M"
_H = os.path.dirname(os.path.abspath(__file__))
RELIEF = Image.open(os.path.join(_H, "photos", "relief.jpg")).convert("RGB")
YEL = (255, 214, 60)
CR_M = "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons"


def _px(lat, lon):
    return 135 + (lon - 125) * 43.1, 132 + (45 - lat) * 51.9


SEA = _px(39.5, 134.0)   # 日本海の中央付近
CEN = _px(37.5, 134.5)


def BG():
    return D.sky_bg((16, 30, 56), (8, 12, 24))


def _tint(lay, tr, col=(60, 140, 255), a=70):
    """日本海を青く強調"""
    tmp = Image.new("RGBA", lay.size)
    d = ImageDraw.Draw(tmp)
    cx, cy = tr(*SEA)
    z = abs(tr(*_px(39.5, 135.0))[0] - tr(*_px(39.5, 134.0))[0])  # 経度1度の画面上の長さ
    d.ellipse((cx - 6.5 * z, cy - 5.2 * z * 0.85, cx + 6.5 * z, cy + 5.2 * z * 0.85), fill=col + (a,))
    tmp = tmp.filter(ImageFilter.GaussianBlur(16))
    lay.alpha_composite(tmp)


def hook(t, lt, dur):
    lay, tr = R.map_view(RELIEF, CEN, 1.25, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.4)
    _tint(lay, tr)
    d = ImageDraw.Draw(lay)
    x, y = tr(*SEA)
    D.label(d, (x, y), "日本海", 66, (255, 255, 255))
    R.credit(lay, CR_M)
    return lay


def when(t, lt, dur):
    lay, tr = R.map_view(RELIEF, CEN, 1.4, cy=1250, h=1000, lt=lt, dur=dur)
    _tint(lay, tr, a=int(70 * D.ease(lt / 1.5)))
    k = D.ease(lt / 1.6)
    R.num(lay, (540, 790), f"約{int(2000 * k):,}万年前", 140, "日本海が開き始めた", 130)
    R.credit(lay, CR_M)
    return lay


def span(t, lt, dur):
    lay, tr = R.map_view(RELIEF, CEN, 1.4, cy=1250, h=1000, lt=lt, dur=dur)
    _tint(lay, tr, a=int(110 * D.ease(lt / 1.2)))
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 790), f"約{int(500 * k)}万年", 200, "2,000万年前 → 1,500万年前ごろ", 150)
    R.credit(lay, CR_M)
    return lay


def rift(t, lt, dur):
    lay, tr = R.map_view(RELIEF, CEN, 1.4, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.5)
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.6)
    x, y = tr(*_px(38.0, 133.0))
    D.arrow(d, (x + 60, y), (x + 60 + 180 * k, y + 30 * k), YEL, 20)
    D.label(d, (540, 830), "大陸の縁が引き裂かれ、海ができた", 54, YEL)
    R.credit(lay, CR_M)
    return lay


def rotate(t, lt, dur):
    lay, tr = R.map_view(RELIEF, CEN, 1.3, cy=1250, h=1000, lt=lt, dur=dur)
    _tint(lay, tr, a=80)
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.4)
    (ax, ay), (bx, by) = tr(*_px(35.0, 133.5)), tr(*_px(40.0, 140.5))
    D.arrow(d, (ax - 120, ay - 80), (ax - 120 + 60 * k, ay - 80 + 130 * k), (255, 120, 80), 20)
    D.arrow(d, (bx - 120, by + 40), (bx - 120 - 20 * k, by + 40 - 120 * k), (255, 120, 80), 20)
    D.label(d, (ax - 40, ay + 110), "西南日本：時計回り", 40, (255, 255, 255), anchor="lm")
    D.label(d, (bx - 150, by - 150), "東北日本：反時計回り", 40, (255, 255, 255), anchor="rm")
    D.label(d, (540, 830), "観音開きのように回って離れた（とされる）", 46, YEL)
    R.credit(lay, CR_M)
    return lay


def proof(t, lt, dur):
    lay, tr = R.map_view(RELIEF, SEA, 1.7, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.9)
    _tint(lay, tr, a=100)
    d = ImageDraw.Draw(lay)
    x, y = tr(*SEA)
    D.label(d, (x, y), "海底の岩石の年代", 56, (255, 255, 255))
    D.label(d, (540, 830), "海底の岩石や地磁気の記録が手がかり", 50, YEL)
    R.credit(lay, CR_M)
    return lay


def endv(t, lt, dur):
    lay, tr = R.map_view(RELIEF, CEN, 1.4, cy=1250, h=1000, lt=lt, dur=dur)
    _tint(lay, tr, a=110)
    k = D.ease(lt / 1.4)
    R.num(lay, (540, 790), f"約{1500 + int(500 * (1 - k)):,}万年前", 140, "拡大が終わったとされる時期", 120)
    R.credit(lay, CR_M)
    return lay


def gap(t, lt, dur):
    lay, tr = R.map_view(RELIEF, CEN, 1.4, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=1.3)
    _tint(lay, tr, a=100)
    D.label(ImageDraw.Draw(lay), (540, 830), "終わりの時期は、研究者で1,200万〜1,500万年前と幅がある", 36, YEL)
    R.credit(lay, CR_M)
    return lay


DRAW = {"end": endv, "gap": gap, "hook": hook, "when": when, "span": span, "rift": rift, "rotate": rotate, "proof": proof}

SCENES = [
    dict(chunks=["日本列島は、", "昔は大陸の", "一部だった。"], read="にほんれっとうは、むかしは、たいりくの、いちぶ、だった。", draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["約2,000万年前、", "日本海が", "開き始めた。"], read="やく、にせんまんねんまえ、にほんかいが、ひらきはじめた。", draw="when", sfx=[(2, "ding")]),
    dict(chunks=["開いたのは、", "約500万年の間。"], read="ひらいたのは、やく、ごひゃくまんねんの、あいだ。", draw="span", sfx=[(1, "ding")]),
    dict(chunks=["拡大が終わったのは、", "約1,500万年前ごろ。"], read="かくだいが、おわったのは、やく、せんごひゃくまんねんまえ、ごろ。", draw="end", sfx=[(1, "ding")]),
    dict(chunks=["終わりの時期は、", "研究者で", "少し違う。"], read="おわりの、じきは、けんきゅうしゃで、すこし、ちがう。", draw="gap"),
    dict(chunks=["大陸の縁が", "引き裂かれ、", "海ができた。"], read="たいりくの、ふちが、ひきさかれ、うみが、できた。", draw="rift"),
    dict(chunks=["西は時計回り、", "東は反時計回りに", "回ったとされる。"], read="にしは、とけいまわり、ひがしは、はんとけいまわりに、まわったと、される。", draw="rotate"),
    dict(chunks=["海底の岩石の", "年代が、", "手がかりになる。"], read="かいていの、がんせきの、ねんだいが、てがかりに、なる。", draw="proof"),
    dict(chunks=["日本列島は、", "動きながら", "今の形になった。"], read="にほんれっとうは、うごきながら、いまの、かたちに、なった。", draw="hook"),
]

THUMB = dict(photo="photos/relief.jpg", focus=0.35, dark=0.25, top=["日本列島は"], big=["昔は大陸の", "一部だった"],
             bottom=["日本海が開いたのは約2,000万年前"], credit="地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons")

PHOTOS = [dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")]

META = dict(
    title="日本列島は昔は大陸の一部？日本海が開いたしくみ #shorts #科学 #地学",
    alt_titles=["日本海はいつ、どうやってできた？ #shorts #地学", "日本列島が大陸から離れたのは約2,000万年前 #shorts #科学"],
    lead="日本列島は、約2,000万年前に大陸の縁が引き裂かれて、離れ始めたとされます。約500万年ほどで日本海が開きました。",
    points=["約2,000万年前にユーラシア大陸の縁が引き裂かれ、日本列島が離れ始めた。約1,500万年前ごろに拡大が終わったとされる",
            "終了時期は研究者により約1,200万〜1,500万年前と幅がある",
            "2,000万年前〜1,500万年前は約500万年（自分の計算）",
            "西南日本は時計回り、東北日本は反時計回りに回転しながら離れたと考えられる（観音開き）。ただし東北日本の回転は研究が進んでいない",
            "海底の岩石の年代や、岩石に残る地磁気の記録が手がかり"],
    principle=("大陸の縁を横に引っぱる力がはたらくと、地殻が割れて薄くなり、そこが沈んで海になります。"
               "割れた側の陸地が大陸から遠ざかっていくので、そのあいだに海が広がります。"
               "いつ・どれくらい動いたかは、海底の岩石の年代や、岩石が固まった時に残る地磁気の向きから推定します。"),
    sources=[("産総研 地質ニュース（日本海拡大）", "https://www.gsj.jp/data/gcn/gsj_cn_vol6.no4_p113-120.pdf"),
             ("産総研 地質ニュース", "https://www.gsj.jp/data/gcn/gsj_cn_vol6.no7_p229-236.pdf"),
             ("産総研 地質ニュース（日本海の形成）", "https://www.gsj.jp/data/gcn/gsj_cn_vol12.no9_p251-254.pdf"),
             ("日本海がどうしてできたか（解説記事）", "https://gendai.media/articles/-/56023"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")],
    tags=["日本海", "日本列島", "大陸", "プレート", "地質", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#日本海", "#shorts"],
    pinned="日本海の海底は、日本列島が動いた長い歴史の記録です。学説には幅があります。",
    notes=["時期（約2,000万〜1,500万年前）は、検索結果の抜粋（解説記事・産総研の地質ニュース）で確認。各PDF本体は、この環境から開けなかった。",
           "終了時期は研究者で1,200万〜1,500万年前と幅がある。「とされる」「ごろ」と言い、断定しなかった。",
           "回転の向き（西南日本は時計回り、東北日本は反時計回り）は有力な説。東北日本は特にデータが少なく、研究が進んでいない。",
           "「約500万年」は、2,000万−1,500万の自分の計算。",
           "地図の青い楕円は日本海のおおよその範囲、矢印は動きの向きのイメージで、移動量を表すものではない。",
           "過去の日本列島の位置を示す古地理図は、自由ライセンスで使えるものを確認できなかったので、使っていない。"],
)
