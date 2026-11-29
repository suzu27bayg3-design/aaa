"""ふしぎな絶景の科学 青島の鬼の洗濯板（30秒・全画面型）

事実の根拠:
- 青島から南の油津にいたる日南海岸に「鬼の洗濯板」と呼ばれる波食台が発達する。宮崎層群の地層が傾きながら隆起し、浅い海での
  波の侵食でけずられて海面にあらわれた。出っぱりはかたい砂岩、へこみはやわらかい泥岩。国の天然記念物（1934年指定）
  … 文化庁 文化遺産オンライン「青島の隆起海床と奇形波蝕痕」
- 砂岩と泥岩の組み合わせは、海底の巨大地震で起きた流れで積もったと考えられ、少なくとも数百回の大地震があったことになる
  … 文化庁 文化遺産オンライン
- 波に洗われるうちに、やわらかい泥岩がかたい砂岩より速くけずられ、筋ができた。約8kmにわたって見られる … 国土交通省 観光庁 多言語解説
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from aerial_full import Aerial  # noqa: E402

FULL = True
PHOTO_FULL = True
TITLE = "ふしぎな絶景の科学"
ACCENT = (120, 220, 255)
PLACE = dict(name="青島", pref="宮崎県宮崎市", lat=31.8046, lon=131.4747)
MAP_CREDITS = ["航空写真: 出典 国土地理院（地理院タイルを加工して作成）"]

_M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maps")
A17 = Aerial(os.path.join(_M, "photo_z17.jpg"), base_w=560)
A18 = Aerial(os.path.join(_M, "photo_z18.jpg"), base_w=560)
ISLE = (720, 540)
# 島の北西の岩だなの筋（北東から南西へ平行に走る）
STRIPES = [[(400 + 55 * i, 300 + 10 * i), (280 + 55 * i, 640 + 10 * i)] for i in range(5)]
WAVE = [(150, 300), (300, 420), (420, 520), (520, 600)]


def island(t, lt):
    k = min(1.0, lt / 4.0)
    return A17.ring(lt, t, (640 + 80 * k, 600 - 60 * k), at=ISLE, scale=1.3 - 0.4 * k, color=(150, 230, 255), size=200)


def stripes(t, lt):
    """岩だなの筋にそって光の粒（かたい砂岩の層）"""
    from PIL import Image
    im = None
    for p in STRIPES:
        f = A18.flow(lt, t, (480, 560), p, scale=1.0, color=(220, 200, 140), speed=50, spread=2, dark=0.95, size=4)
        im = f if im is None else Image.fromarray(__import__("numpy").maximum(__import__("numpy").array(im), __import__("numpy").array(f)))
    return im


def waves(t, lt):
    """沖から打ち寄せる波（光の粒）"""
    return A18.flow(lt, t, (500, 560), WAVE, scale=1.0, color=(190, 235, 255), speed=120, spread=60, dark=0.9, size=5)


FIGS = {"island": island, "stripes": stripes, "waves": waves}

DRONE = "2021-01-07_Aoshima_Island__Miyazaki_Aerial_photography________DJI_0246__2___.jpg"
SCENES = [
    dict(spk="Z", ex="panic", say="海の中に、巨大な洗濯板があるのだ！",
         read="うみの、なかに、きょだいな、せんたくいたが、あるのだ！",
         head="海に巨大な\n洗濯板！？", show=("photo", DRONE, "left"), head_y=560),
    dict(spk="M", say="宮崎県の青島。島のまわりの岩が、洗濯板みたいにでこぼこしているの。",
         read="みやざきけんの、あおしま。しまの、まわりの、いわが、せんたくいたみたいに、でこぼこしているの。",
         head="鬼の洗濯板", show=("fig", "island")),
    dict(spk="M", say="この岩は、かたい砂岩とやわらかい泥岩が、交互に重なった地層なの。",
         read="この、いわは、かたい、さがんと、やわらかい、でいがんが、こうごに、かさなった、ちそうなの。",
         head="かたい砂岩と\nやわらかい泥岩", show=("photo", "Ogre_s_Washboards_of_Aoshima_Island_20.jpg", "in")),
    dict(spk="M", say="海の底で積もった地層が、ななめにかたむいて持ち上がったのよ。",
         read="うみの、そこで、つもった、ちそうが、ななめに、かたむいて、もちあがったのよ。",
         head="ななめに\n持ち上がった", show=("fig", "stripes")),
    dict(spk="M", say="波に洗われると、やわらかい泥岩だけが早くけずられて、かたい砂岩が筋のように残ったの。",
         read="なみに、あらわれると、やわらかい、でいがんだけが、はやく、けずられて、かたい、さがんが、すじのように、のこったの。",
         head="泥岩だけ\nけずられた", show=("fig", "waves")),
    dict(spk="M", say="この地層は、海の底の大地震のたびに積もったと考えられているのよ。",
         read="この、ちそうは、うみの、そこの、おおじしんの、たびに、つもったと、かんがえられているのよ。",
         head="大地震のたびに\n積もった", show=("photo", "Ogre_s_Washboards_and_torii_of_Aoshima_Shrine.jpg", "right")),
    dict(spk="Z", say="波と地震が作った洗濯板だったのだ！",
         read="なみと、じしんが、つくった、せんたくいただったのだ！",
         head="波と地震が\n作った！", show=("photo", "Ogre_s_Washboards_of_Aoshima_Island_10.jpg", "out")),
]

META = dict(
    title="海に巨大な洗濯板！？青島の鬼の洗濯板は波がけずった #shorts #宮崎 #科学",
    alt_titles=["鬼の洗濯板のでき方 #shorts #青島", "大地震のたびに積もった地層！？ #shorts #科学 #宮崎"],
    lead="宮崎県宮崎市の青島のまわりには、洗濯板のような岩の筋が並ぶ「鬼の洗濯板」があります。国の天然記念物です。",
    points=["出っぱりはかたい砂岩、へこみはやわらかい泥岩。交互に重なった宮崎層群の地層",
            "地層がかたむきながら持ち上がり、浅い海で波にけずられて海面にあらわれた",
            "やわらかい泥岩が速くけずられ、かたい砂岩が筋のように残った（差別侵食）",
            "砂岩と泥岩の組み合わせは、海底の巨大地震で起きた流れで積もったと考えられている（少なくとも数百回）",
            "青島から南へ約8kmの海岸で見られる。「青島の隆起海床と奇形波蝕痕」として1934年に国の天然記念物"],
    principle=("岩は、かたさによってけずられる速さがちがいます。波は、やわらかい泥岩を早くけずり、かたい砂岩はなかなかけずれません。"
               "そのため、砂岩と泥岩がしまのように重なった地層が海面の高さでけずられると、砂岩だけが出っぱって筋になります（差別侵食）。"
               "青島では地層がななめにかたむいているので、表面に出た層が平行な筋として何本も並び、洗濯板のような形になりました。"),
    sources=[("文化庁 文化遺産オンライン「青島の隆起海床と奇形波蝕痕」", "https://online.bunka.go.jp/db/heritages/detail/206793"),
             ("国土交通省 観光庁 多言語解説（鬼の洗濯板）", "https://www.mlit.go.jp/tagengo-db/common/001558187.pdf")],
    tags=["鬼の洗濯板", "青島", "宮崎", "宮崎市", "日南海岸", "宮崎層群", "砂岩", "泥岩", "差別侵食", "波食台",
          "天然記念物", "地層", "絶景", "ふしぎな絶景", "地学", "科学", "shorts"],
    hashtags=["#宮崎", "#絶景", "#科学", "#鬼の洗濯板", "#shorts"],
    pinned="潮が引くと、岩の上を歩いて筋を間近で見られます。次はどこのふしぎな絶景が見たい？",
    notes=["地層の年代は資料によって大きくちがう（約240万〜20万年前、数百万年前など）ため、動画では言っていない。",
           "光の粒の筋は、航空写真で見える岩の筋の向きに合わせた演出で、1本1本の層の位置を正確に表したものではない。",
           "「大地震のたびに積もった」は、文化遺産オンラインの「巨大地震による流れで積もったと考えられる」にもとづき、「考えられている」と言った。"],
)
