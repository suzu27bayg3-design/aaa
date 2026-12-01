"""ふしぎな絶景の科学 摩周湖（30秒・全画面型の作り直し版・立体地形）

事実の根拠:
- 火山の噴火でできたくぼ地（カルデラ）にできた湖 … 世界湖沼データベース（ILEC）
- 1931年8月の測定で透明度41.6m。当時、世界一といわれた（同じころのバイカル湖は40.5m） … 北海道大学の論文 / ILEC
- 目立った流れこむ川がなく、流れ出る川もない（水は湖の底からしみ出ていると考えられている） … ILEC
- 1950年代以降の透明度は20〜30mほど … 北海道大学の論文 / ILEC
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import terrain3d as T3  # noqa: E402

FULL = True
PHOTO_FULL = True  # 全画面型の作り直し版
TITLE = "ふしぎな絶景の科学"
ACCENT = (120, 190, 255)
PLACE = dict(name="摩周湖", pref="北海道", lat=43.584, lon=144.535)
MAP_CREDITS = ["立体地形: 出典 国土地理院（標高タイル・航空写真を加工して作成。高さを1.5倍に強調）"]

SW, SH = 1080, 1920
_M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps")
_DEM = np.load(os.path.join(_M, "dem_z13.npy"))
_TEX = np.array(Image.open(os.path.join(_M, "photo_z13.jpg")).convert("RGB"))
_MPP = 156543.03 * math.cos(math.radians(43.58)) / 2 ** 13
C = (1016, 1012)  # 湖の中心
_LAKE = np.load(os.path.join(_M, "lake.npy"))  # 湖面（標高約351mの平らな所）


def _r(tex, az, el, dist):
    return T3.render(_DEM, tex, _MPP, C, az=az, el=el, dist=dist, exag=1.5, size=(540, 960), fill_gaps=True).resize((SW, SH), Image.BICUBIC)


def orbit(t, lt):
    """カルデラの崖にかこまれた湖を、ゆっくり回りこむ"""
    return _r(_TEX, az=180 + 6 * lt, el=27, dist=12000 - 250 * lt)


def rim(t, lt):
    """湖をかこむ崖（カルデラのふち）を金色に光らせる。川の出入り口がないことを見せる"""
    k = min(1.0, lt / 2.0)
    g = np.gradient(_DEM)
    slope = np.hypot(*g)
    _yy, _xx = np.ogrid[:_DEM.shape[0], :_DEM.shape[1]]
    near = (_xx - C[0]) ** 2 + (_yy - C[1]) ** 2 < 270 ** 2
    m = ((slope > 8) & near & ~_LAKE).astype(float)[..., None] * (0.45 + 0.1 * math.sin(t * 3)) * k
    tex = (_TEX * (1 - m) + np.array([255, 210, 110.]) * m).astype(np.uint8)
    return _r(tex, az=200, el=30, dist=10000)


FIGS = {"orbit": orbit, "rim": rim}

SCENES = [
    dict(spk="Z", ex="panic", say="昔、世界一すんでいた湖があるのだ！？",
         read="むかし、せかいいち、すんでいた、みずうみが、あるのだ！？",
         head="世界一\nすんだ湖！？", show=("photo", "Lake_Mashū_20200222-3.jpg", "in"), head_y=560),
    dict(spk="M", say="北海道の摩周湖。1931年の調査で、41.6メートル先まで見えたの。",
         read="ほっかいどうの、ましゅうこ。せんきゅうひゃくさんじゅういちねんの、ちょうさで、よんじゅういってんろくメートル、さきまで、みえたの。",
         head="透明度\n41.6m", show=("fig", "orbit")),
    dict(spk="M", say="火山のくぼ地にできた湖で、大きな川が流れこまないから、にごりのもとが入りにくいのよ。",
         read="かざんの、くぼちに、できた、みずうみで、おおきな、かわが、ながれこまないから、にごりの、もとが、はいりにくいのよ。",
         head="大きな川が\n流れこまない", show=("fig", "rim")),
    dict(spk="M", say="流れ出る川もなくて、水は湖の底から、しみ出ていると考えられているの。",
         read="ながれでる、かわも、なくて、みずは、みずうみの、そこから、しみでていると、かんがえられているの。",
         head="水は底から\nしみ出る", show=("photo", "Mashu_Lake__52357155626_.jpg", "right")),
    dict(spk="M", say="摩周湖は、火山の大噴火でできた大きなくぼ地、カルデラに水がたまった湖なの。",
         head="カルデラ湖", show=("fig", "orbit")),
    dict(spk="M", say="透明度は、白い円板を沈めて、見えなくなる深さで測るの。今も20メートルをこえることがあるわ。",
         head="白い円板で測る", show=("photo", "Lake_Mashu_in_Summer_2025.jpg", "in")),
    dict(spk="Z", say="川のない湖だから、すんでいるのだ！",
         read="かわの、ない、みずうみだから、すんでいるのだ！",
         head="川がないから\nすんでいる！", show=("photo", "2017-Japan_Lake_Masshu.jpg", "out")),
]

META = dict(
    title="昔、世界一すんでいた湖！摩周湖 #shorts #絶景 #科学",
    alt_titles=["41.6m先まで見えた湖 #shorts #摩周湖", "川がないのにすんでいる湖のひみつ #shorts #科学 #北海道"],
    lead="北海道の摩周湖は、1931年の調査で透明度41.6mを記録し、当時「世界一すんだ湖」といわれました。",
    points=["透明度は白い円板を沈めて見えなくなる深さで測る。1950年代以降も20〜30mほど",
            "火山の噴火でできたくぼ地（カルデラ）にできた湖",
            "1931年8月の調査で透明度41.6m。同じころのバイカル湖（40.5m）を上回り、当時世界一といわれた",
            "目立った川が流れこまず、流れ出る川もない。水は湖の底からしみ出ていると考えられている",
            "1950年代以降の透明度は20〜30mほど"],
    principle=("湖の水がにごるのは、川が運んでくる泥や、水の中で増えるプランクトンのためです。摩周湖はまわりを高い崖にかこまれた"
               "火山のくぼ地で、大きな川が流れこまないため、泥や栄養分が入りにくく、プランクトンも増えにくいので、水がとてもすんでいます。"
               "「透明度」は、白い円板を水に沈めて、見えなくなる深さで測ります。"),
    sources=[("世界湖沼データベース ILEC（摩周湖）", "https://wldb.ilec.or.jp/Lake/ASI-22"),
             ("北海道大学 学術成果コレクション（摩周湖の透明度に関する論文）", "https://eprints.lib.hokudai.ac.jp/repo/huscap/all/14175/49_p281-289.pdf")],
    tags=["摩周湖", "ましゅうこ", "透明度", "世界一", "カルデラ湖", "阿寒摩周国立公園", "弟子屈", "北海道", "道東",
          "絶景", "ふしぎな絶景", "湖", "地学", "科学", "航空写真", "shorts"],
    hashtags=["#絶景", "#科学", "#摩周湖", "#北海道", "#shorts"],
    pinned="霧が多くて「霧の摩周湖」とも呼ばれます。晴れた日に見られたらラッキー！次はどこのふしぎな絶景が見たい？",
    notes=["「世界一」は1931年当時の記録としての表現。今どの湖が最も透明かは確定していないので、「昔、世界一」と言った。",
           "流れこむ川は「目立ったものがない」（小さな流れが2本あるとする資料もある）。動画では「大きな川が流れこまない」と言った。",
           "金色に光らせた崖は、標高データの傾きが大きい所（カルデラのふち）を目安に色づけしたもの。",
           "全画面型の作り直し版。前の版と同じ事実・出典で、写真を画面いっぱいにし、立体地形を使った。"],
)
