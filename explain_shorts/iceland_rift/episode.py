"""ふしぎな科学 アイスランドは、なぜ地面が裂けている？

根拠（検索結果の抜粋。Penn State・USGS・AGUブログのページ本体は未確認）:
- アイスランドは大西洋中央海嶺をまたぎ、西は北アメリカプレート、東はユーラシアプレート。相対速度は約2cm/年（Penn State教材）、約2.5cm/年（旅行解説サイト）
- シンクヴェトリルの裂け目は、海嶺が陸上に出た場所（USGSの写真の説明）
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import explain_draw as D  # noqa: E402
import explain_real as R  # noqa: E402

SW, SH = 1080, 1920
SPEAKER = "M"
_H = os.path.dirname(os.path.abspath(__file__))
YEL = (255, 214, 60)


def P(n):
    return Image.open(os.path.join(_H, "photos", n)).convert("RGB")


def ph(im, credit, z0=1.0, z1=1.12, label=None):
    def f(t, lt, dur):
        lay = R.photo(im, lt, dur, cy=1250, z0=z0, z1=z1, h_max=1000, focus=0.5)
        if label:
            D.label(ImageDraw.Draw(lay), (540, 1790), label, 44, YEL)
        R.credit(lay, credit)
        return lay
    return f


def numscene(im, credit, fn, size, unit, uy=130, z0=1.0, z1=1.1):
    def f(t, lt, dur):
        lay = R.photo(im, lt, dur, cy=1380, z0=z0, z1=z1, h_max=760, focus=0.5)
        k = D.ease(lt / 1.6)
        R.num(lay, (540, 790), fn(k), size, unit, uy)
        R.credit(lay, credit)
        return lay
    return f


def BG():
    return D.sky_bg((30, 22, 20), (10, 8, 8))

WORLD = P("world.jpg")
C_W = "地図: NASA / パブリックドメイン / Wikimedia Commons"


def where(lat, lon, name, sub, z1=3.6):
    def f(t, lt, dur):
        W, H = WORLD.size
        pos = ((lon + 180) / 360 * W, (90 - lat) / 180 * H)
        lay, tr = R.map_view(WORLD, pos, 2.0, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=z1)
        d = ImageDraw.Draw(lay)
        x, y = tr(*pos)
        ph = (lt % 1.2) / 1.2
        rr = 22 + 70 * ph
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 214, 60, int(230 * (1 - ph))), width=6)
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
        D.label(d, (x, y - 60), name, 52, (255, 255, 255))
        D.label(d, (540, 1790), sub, 44, YEL)
        R.credit(lay, C_W)
        return lay
    return f

PL, LA, AL, RIFT = P("ic_plates.jpg"), P("ic_land.jpg"), P("ic_alm.jpg"), P("ic_rift.png")
C_PL = "写真: Delahanty / CC BY 4.0 / Wikimedia Commons"
C_AL = "写真: Jerzystrzelecki / CC BY 3.0 / Wikimedia Commons"
C_RI = "地図: Snaebjorn / パブリックドメイン / Wikimedia Commons"

DRAW = {
    "hook": ph(PL, C_PL),
    "where": where(64.9, -18.6, "アイスランド", "北大西洋の島国", 4.2),
    "rift": ph(RIFT, C_RI, 1.0, 1.1, "島を南西から北東へ横切る、割れ目の帯"),
    "plates": ph(LA, C_PL, 1.0, 1.1, "西は北アメリカ、東はユーラシアプレート"),
    "speed": numscene(AL, C_AL, lambda k: (f"年約{max(1, int(20 * k)) / 10:.1f}cm" if k < 0.98 else "年約2〜2.5cm"), 170, "2つのプレートが離れる速さ（約2〜2.5cm）", 100),
    "magma": ph(PL, C_PL, 1.1, 1.0, "離れたすき間を、マグマが埋めていく"),
    "ridge": ph(AL, C_AL, 1.12, 1.0, "海の底の海嶺が、陸上に見える場所"),
    "park": ph(LA, C_PL, 1.0, 1.1, "シンクヴェトリル国立公園の裂け目の谷"),
    "plate": ph(PL, C_PL, 1.0, 1.1, "プレート＝地球の表面をおおう岩の板"),
    "fin": ph(LA, C_PL, 1.12, 1.0, "地球が広がっている、その現場"),
}

SCENES = [
    dict(chunks=["アイスランドの地面は、", "なぜ裂けているのか？"], read="アイスランドの、じめんは、なぜ、さけて、いるのか。", draw="hook", sfx=[(1, "pop")]),
    dict(chunks=["場所は、", "北大西洋の島国。"], read="ばしょは、きたたいせいようの、しまぐに。", draw="where"),
    dict(chunks=["プレートとは、", "地球の表面をおおう", "岩の板。"], read="プレートとは、ちきゅうの、ひょうめんを、おおう、いわの、いた。", draw="plate"),
    dict(chunks=["島を、割れ目の帯が", "横切っている。"], read="しまを、われめの、おびが、よこぎって、いる。", draw="rift"),
    dict(chunks=["西は北アメリカ、", "東はユーラシア", "プレートの上。"], read="にしは、きたアメリカ、ひがしは、ユーラシア、プレートの、うえ。", draw="plates"),
    dict(chunks=["2つのプレートは、", "年に約2〜2.5cm", "離れている。"], read="ふたつの、プレートは、ねんに、やく、に、から、にてんごセンチ、はなれて、いる。", draw="speed", sfx=[(1, "ding")]),
    dict(chunks=["割れ目の谷は、", "シンクヴェトリル", "国立公園にある。"], read="われめの、たには、シンクヴェトリル、こくりつこうえんに、ある。", draw="park"),
    dict(chunks=["離れたすき間を、", "マグマが", "埋めていく。"], read="はなれた、すきまを、マグマが、うめて、いく。", draw="magma"),
    dict(chunks=["大西洋中央海嶺が、", "陸上に出ている。"], read="たいせいよう、ちゅうおう、かいれいが、りくじょうに、でて、いる。", draw="ridge"),
    dict(chunks=["地球が広がる現場を、", "歩いて見られる。"], read="ちきゅうが、ひろがる、げんばを、あるいて、みられる。", draw="fin"),
]

THUMB = dict(photo="photos/ic_plates.jpg", focus=0.5, dark=0.3, top=["アイスランドは"], big=["年約2〜2.5cm", "広がっている"],
             bottom=["プレートの境目が陸上に"], credit=C_PL)

PHOTOS = [dict(artist="Delahanty", license="CC BY 4.0", page="https://commons.wikimedia.org/wiki/File:Silfra_tectonic_plates_landscape.jpg"),
          dict(artist="Jerzystrzelecki", license="CC BY 3.0", page="https://commons.wikimedia.org/wiki/File:Allmanagj%C3%A101(js).jpg"),
          dict(artist="Snaebjorn", license="Public domain", page="https://commons.wikimedia.org/wiki/File:IcelandicRiftZones.png"),
          dict(artist="NASA", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg")]

META = dict(
    title="アイスランドはなぜ地面が裂けている？プレートが年2cm離れるしくみ #shorts #科学 #地学",
    alt_titles=["アイスランドは大西洋中央海嶺の上 #shorts #雑学", "プレートの境目を歩ける国 #shorts #地学"],
    lead="アイスランドは、北アメリカプレートとユーラシアプレートの境目にあり、2つは年に約2〜2.5cmずつ離れています。海の底の海嶺が、陸上に現れている場所です。",
    points=["西は北アメリカプレート、東はユーラシアプレート（Penn State教材）",
            "相対速度は約2cm/年（Penn State）、約2.5cm/年（旅行解説サイト）と資料で差がある",
            "シンクヴェトリルの裂け目は、大西洋中央海嶺が陸上に出た場所（USGSの写真説明）"],
    principle=("地球の表面は何枚かのプレートに分かれていて、海嶺ではプレート同士が離れていきます。離れてできたすき間を、"
               "地下から上がってきたマグマが埋めて、新しい地面ができます。アイスランドは、海の底にある海嶺の一部が"
               "陸の上に現れている、とても珍しい場所です。"),
    sources=[("USGS Thingvellir（写真の説明）", "https://pubs.usgs.gov/gip/dynamic/Thingvellir.html"),
             ("Penn State 教材（プレートの相対運動）", "https://www.e-education.psu.edu/rocco/print/book/export/html/1987"),
             ("シンクヴェトリル国立公園 Tectonic movements", "https://www.thingvellir.is/en/education/nature/tectonic-movements/"),
             ("Live Science Iceland tectonic plates", "https://www.livescience.com/31566-iceland-tectonic-plates-meet.html"),
             ("写真: Silfra tectonic plates landscape / Delahanty / CC BY 4.0", "https://commons.wikimedia.org/wiki/File:Silfra_tectonic_plates_landscape.jpg"),
             ("写真: Allmanagjá01 / Jerzystrzelecki / CC BY 3.0", "https://commons.wikimedia.org/wiki/File:Allmanagj%C3%A101(js).jpg"),
             ("地図: Icelandic Rift Zones / Snaebjorn / PD", "https://commons.wikimedia.org/wiki/File:IcelandicRiftZones.png"),
             ("地図: Whole world - land and oceans / NASA / PD", "https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg")],
    tags=["アイスランド", "シンクヴェトリル", "プレート", "大西洋中央海嶺", "地学", "雑学", "科学", "ふしぎな科学", "shorts"],
    hashtags=["#科学", "#地学", "#アイスランド", "#雑学", "#shorts"],
    pinned="プレートの動く速さは、爪の伸びる速さと同じくらいと言われます。",
    notes=["速さは資料で差がある（約2cm／約2.5cm）。「約2〜2.5cm」と幅で言った。USGSの記述では確認できなかった。",
           "写真は、シンクヴェトリル国立公園（裂け目の谷）周辺。",
           "地図の赤い帯は現在のリフト帯（割れ目の帯）。作者の凡例に基づく。",
           "「離れたすき間をマグマが埋める」は海嶺の一般的な説明で、今回の抜粋では確認していない。",
           "ピンの位置は緯度経度（北緯約64.9度、西経約18.6度）から置いたおおよその位置。"],
)
