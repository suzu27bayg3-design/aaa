"""ふしぎな科学 自然にできた世界一深い洞窟は、どれくらい深い？

事実の根拠（検索結果の抜粋で確認。Wikipedia、National Geographic、Discover Wildlife）:
- ヴェリョフキナ洞窟（コーカサス西部アラビカ山塊）は、深さ2,223mで、現在知られている世界最深の洞窟とされる
- 2番目はクルーベラ洞窟（約2,197〜2,199m。出典により異なる）
- 石灰岩の洞窟
計算:
- 2,223 ÷ 634（東京スカイツリー） ＝ 約3.5本ぶん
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
_P = lambda n: Image.open(os.path.join(_H, "photos", n)).convert("RGB")  # noqa: E731
PIT, CAMP, WORLD, RELIEF = _P("pit.jpg"), _P("camp.jpg"), _P("world.jpg"), _P("relief.jpg")
YEL = (255, 214, 60)
CR_P = "写真: Petr Lyubimov / CC BY-SA 4.0 / Wikimedia Commons"
CR_N = "地図: NASA / パブリックドメイン / Wikimedia Commons"
CR_M = "地図: Eric Gaba / CC BY-SA 4.0 / Wikimedia Commons"


def _w(lat, lon):
    W, H = WORLD.size
    return (lon + 180) / 360 * W, (90 - lat) / 180 * H


def _px(lat, lon):
    return 135 + (lon - 125) * 43.1, 132 + (45 - lat) * 51.9


VER = _w(43.4, 40.4)


def BG():
    return D.sky_bg((14, 18, 26), (6, 8, 12))


def hook(t, lt, dur):
    lay = R.photo(PIT, lt, dur, cy=1280, z0=1.0, z1=1.12, h_max=1000, focus=0.5)
    R.credit(lay, CR_P)
    return lay


def where(t, lt, dur):
    lay, tr = R.map_view(WORLD, VER, 2.2, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=2.6)
    d = ImageDraw.Draw(lay)
    x, y = tr(*VER)
    ph = (t * 0.9) % 1
    rr = 22 + 60 * ph
    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 214, 60, int(230 * (1 - ph))), width=6)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (x - 40, y - 50), "コーカサスの山中", 50, (255, 255, 255), anchor="rm")
    R.credit(lay, CR_N)
    return lay


def depth(t, lt, dur):
    lay = R.photo(PIT, lt, dur, cy=1380, z0=1.1, z1=1.0, h_max=760, focus=0.5)
    k = D.ease(lt / 1.8)
    R.num(lay, (540, 790), f"約{int(2223 * k):,}m", 230, "ヴェリョフキナ洞窟の深さ", 160)
    R.credit(lay, CR_P)
    return lay


def tree(t, lt, dur):
    lay = Image.new("RGBA", (SW, SH))
    d = ImageDraw.Draw(lay)
    k = D.ease(lt / 1.6)
    base = 1760
    sc = 1000 / 2223        # 2,223m を 1,000px に
    d.rectangle((180, base, 420, base + 6), fill=(255, 255, 255, 255))
    d.rectangle((560, base - 2223 * sc * k, 760, base), fill=(90, 70, 60, 255), outline=(255, 255, 255))
    for i in range(3):
        d.rectangle((200 + i * 0, base - 634 * sc * (i + 1) * k, 400, base - 634 * sc * i * k), outline=(255, 214, 60, 255), width=4)
    D.label(d, (300, base + 50), "スカイツリー 634m", 36, (255, 255, 255))
    D.label(d, (660, base + 50), "洞窟 2,223m", 36, (255, 255, 255))
    R.num(lay, (540, 700), "約3.5本ぶん", 190, "スカイツリー（634m）で数えると", 150)
    return lay


def why(t, lt, dur):
    lay = R.photo(CAMP, lt, dur, cy=1280, z0=1.0, z1=1.1, h_max=1000, focus=0.5)
    D.label(ImageDraw.Draw(lay), (540, 1790), "石灰岩が、雨水に少しずつ溶けてできる", 44, YEL)
    R.credit(lay, "写真: Petr Lyubimov / CC BY-SA 4.0 / Wikimedia Commons")
    return lay


def japan(t, lt, dur):
    pos = _px(34.23, 131.30)
    lay, tr = R.map_view(RELIEF, pos, 2.2, cy=1250, h=1000, lt=lt, dur=dur, zoom_to=2.5)
    d = ImageDraw.Draw(lay)
    x, y = tr(*pos)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (x + 30, y - 40), "秋吉台（山口県）", 50, (255, 255, 255), anchor="lm")
    D.label(d, (540, 830), "日本にも、石灰岩の洞窟がある", 52, YEL)
    R.credit(lay, CR_M)
    return lay


def second(t, lt, dur):
    lay, tr = R.map_view(WORLD, VER, 2.4, cy=1250, h=1000, lt=lt, dur=dur)
    d = ImageDraw.Draw(lay)
    x, y = tr(*VER)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 70, 50), outline=(255, 255, 255), width=4)
    D.label(d, (540, 830), "2位のクルーベラ洞窟も、同じ山塊", 54, YEL)
    R.credit(lay, CR_N)
    return lay


def update(t, lt, dur):
    lay = R.photo(CAMP, lt, dur, cy=1280, z0=1.1, z1=1.0, h_max=1000, focus=0.5)
    D.label(ImageDraw.Draw(lay), (540, 1790), "深さの記録は、探検で更新される", 46, YEL)
    R.credit(lay, "写真: Petr Lyubimov / CC BY-SA 4.0 / Wikimedia Commons")
    return lay


DRAW = {"second": second, "update": update, "hook": hook, "where": where, "depth": depth, "tree": tree, "why": why, "japan": japan}

SCENES = [
    dict(chunks=["自然にできた穴は、", "どこまで", "深くなる？"], read="しぜんに、できた、あなは、どこまで、ふかく、なる。", draw="hook", sfx=[(2, "pop")]),
    dict(chunks=["コーカサスの山の", "地下に、世界最深の", "洞窟がある。"], read="コーカサスの、やまの、ちかに、せかいさいしんの、どうくつが、ある。", draw="where"),
    dict(chunks=["深さは", "約2,223m。"], read="ふかさは、やく、にせんにひゃくにじゅうさんメートル。", draw="depth", sfx=[(1, "ding")]),
    dict(chunks=["スカイツリーを", "約3.5本", "積んだ深さ。"], read="スカイツリーを、やく、さんてんご、ほん、つんだ、ふかさ。", draw="tree"),
    dict(chunks=["2位のクルーベラ洞窟も、", "同じ山塊にある。", "深さは約2,200m。"], read="にいの、クルーベラどうくつも、おなじ、さんかいに、ある。ふかさは、やく、にせんにひゃくメートル。", draw="second"),
    dict(chunks=["石灰岩が、", "雨水に少しずつ", "溶けてできる。"], read="せっかいがんが、あまみずに、すこしずつ、とけて、できる。", draw="why"),
    dict(chunks=["日本にも、", "石灰岩の洞窟が", "ある。"], read="にほんにも、せっかいがんの、どうくつが、ある。", draw="japan"),
    dict(chunks=["水が長い時間で、", "深い穴を", "つくった。"], read="みずが、ながい、じかんで、ふかい、あなを、つくった。", draw="hook"),
    dict(chunks=["深さの記録は、", "探検で", "更新される。"], read="ふかさの、きろくは、たんけんで、こうしん、される。", draw="update"),
]

THUMB = dict(photo="photos/pit.jpg", focus=0.5, dark=0.35, top=["自然にできた"], big=["世界でいちばん", "深い洞窟 約2,223m"],
             bottom=["スカイツリー約3.5本ぶん"], credit="写真: Petr Lyubimov / CC BY-SA 4.0 / Wikimedia Commons")

PHOTOS = [dict(artist="Petr Lyubimov", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Veryovkina_cave._Babatunda_pit.jpg"),
          dict(artist="Petr Lyubimov", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Cave_Veryovkina._Below_the_-1350_camp.jpg"),
          dict(artist="NASA", license="Public domain", page="https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg"),
          dict(artist="Eric Gaba（Sting）", license="CC BY-SA 4.0", page="https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")]

META = dict(
    title="自然にできた世界一深い洞窟は？ヴェリョフキナ洞窟と石灰岩のしくみ #shorts #科学 #地学",
    alt_titles=["洞窟はなぜできる？石灰岩が溶けるしくみ #shorts #地学", "スカイツリー3.5本ぶんの洞窟 #shorts #科学"],
    lead="コーカサスのヴェリョフキナ洞窟は、深さ約2,223mで、現在知られている世界最深の洞窟とされます。スカイツリー（634m）約3.5本ぶんです。",
    points=["ヴェリョフキナ洞窟（コーカサス西部アラビカ山塊）は深さ2,223mで、知られている中で世界最深",
            "2番目はクルーベラ洞窟（約2,197〜2,199m。出典により値が違う）",
            "2,223÷634（スカイツリー）＝約3.5本ぶん（自分の計算）",
            "石灰岩でできた洞窟。雨水が岩を少しずつ溶かして穴をつくる",
            "日本の秋吉台も石灰岩の台地で、洞窟（秋芳洞など）がある"],
    principle=("雨水は空気や土の二酸化炭素を含み、ごく弱い酸性になります。石灰岩（炭酸カルシウム）はその水に少しずつ溶けるので、"
               "割れ目に水が通ると穴が広がり、何万年、何十万年もかけて大きな洞窟になります。縦に深い洞窟は、水が地下へ流れ落ちる道筋です。"),
    sources=[("Veryovkina Cave（Wikipedia）", "https://en.wikipedia.org/wiki/Veryovkina_Cave"),
             ("Krubera Cave（Wikipedia）", "https://en.wikipedia.org/wiki/Krubera_Cave"),
             ("National Geographic「Deepest cave」", "https://www.nationalgeographic.com/science/article/deepest-cave"),
             ("Discover Wildlife「Veryovkina cave」", "https://www.discoverwildlife.com/environment/veryovkina-cave-georgia"),
             ("写真: Veryovkina cave. Babatunda pit / Petr Lyubimov / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Veryovkina_cave._Babatunda_pit.jpg"),
             ("写真: Cave Veryovkina. Below the -1350 camp / Petr Lyubimov / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Cave_Veryovkina._Below_the_-1350_camp.jpg"),
             ("地図: Whole world - land and oceans / NASA / パブリックドメイン", "https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg"),
             ("地図: Japan relief location map.jpg / Eric Gaba / CC BY-SA 4.0", "https://commons.wikimedia.org/wiki/File:Japan_relief_location_map.jpg")],
    tags=["洞窟", "ヴェリョフキナ洞窟", "石灰岩", "溶食", "カルスト", "秋吉台", "科学", "ふしぎな科学", "地学", "shorts"],
    hashtags=["#科学", "#地学", "#洞窟", "#shorts"],
    pinned="洞窟の深さは、新しい探検で更新されることがあります。この動画は2026年12月時点の記録です。",
    notes=["前日の案では「クルーベラ洞窟（約2,200m）」としたが、調べると現在の最深は同じ山塊のヴェリョフキナ洞窟（2,223m）で、クルーベラは2位だった。動画はヴェリョフキナに直した。",
           "深さは検索結果の抜粋（Wikipedia、National Geographic ほか）で確認。一次の探検記録は確認していない。記録は更新されうる。",
           "洞窟の所属国は、地域の政治的な事情があるため、動画では「コーカサス」とだけ言い、国名は使っていない。位置の印はおおよそ。",
           "石灰岩が雨水に溶けるしくみは一般的な説明で、今回の検索結果の抜粋には含まれなかった。秋吉台が石灰岩の台地であることも同様。",
           "スカイツリー約3.5本ぶん（634m基準）は自分の計算。画面の図は縮尺を合わせたイメージ。",
           "洞窟の写真は、ヴェリョフキナ洞窟内の写真（作者 Petr Lyubimov）。"],
)
