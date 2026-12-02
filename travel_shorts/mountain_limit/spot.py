"""ふしぎな科学 山の高さに限界はある？（30秒・全画面型・問い→数字→しくみ）

事実の根拠:
- エベレストの標高は8848.86m（2020年 中国・ネパール共同発表） … CNN ほか
- 富士山の標高は3776m … 国土地理院
- 多くの高い山脈で、山の最高点の高さは雪線（氷河ができる高さ）と強く関係し、氷河が山頂をけずって高さをおさえる
  （「氷河が山の高さを制限する」） … Egholm et al., Nature 460, 884 (2009)
- 山の高さは、重力と岩の強さに制約される（高い山ほどふもとの岩にかかる重さが大きい） … 一般向け科学解説
- 火星のオリンポス山は高さ約21.9km（MOLA の測定）。火星ではプレートが動かず、同じ場所で溶岩が出続けた … 一般向け科学解説
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import terrain3d as T3  # noqa: E402

FULL = True
PHOTO_FULL = True
TITLE = "ふしぎな科学"
ACCENT = (255, 210, 120)
PLACE = dict(name="富士山", pref="静岡県・山梨県", lat=35.3606, lon=138.7274)
MAP_CREDITS = ["立体地形: 出典 国土地理院（標高タイル・航空写真を加工して作成）"]

SW, SH = 1080, 1920
_M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hoei", "maps")
_DEM = np.load(os.path.join(_M, "dem_z13.npy"))
_DEM = np.where(np.isnan(_DEM), np.nanmin(_DEM), _DEM)
_TEX = np.array(Image.open(os.path.join(_M, "photo_z13.jpg")).convert("RGB"))
_MPP = 156543.03 * math.cos(math.radians(35.35)) / 2 ** 13
SUMMIT = (977.7, 971.3)


def _r(hscale=1.0, az=200, el=14, dist=13000):
    return T3.render(_DEM, _TEX, _MPP, SUMMIT, az=az, el=el, dist=dist, hscale=hscale, exag=1.0, size=(540, 960),
                     fill_gaps=True).resize((SW, SH), Image.BICUBIC)


def hook(t, lt):
    return _r(az=190 + 5 * lt, dist=14000 - 200 * lt)


def grow(t, lt):
    """平らな地面から山が盛り上がっていく（演出）"""
    k = min(1.0, lt / 4.5)
    return _r(hscale=0.05 + 0.95 * (0.5 - 0.5 * math.cos(math.pi * k)))


def press(t, lt):
    """山を少しずつ押しつぶすように低くしていく（重さでふもとの岩がつぶれる演出）"""
    k = min(1.0, lt / 4.0)
    return _r(hscale=1.0 - 0.25 * (0.5 - 0.5 * math.cos(math.pi * k)), az=210)


FIGS = {"hook": hook, "grow": grow, "press": press}

SCENES = [
    dict(spk="Z", ex="panic", say="山って、どこまでも高くなれるのだ？",
         read="やまって、どこまでも、たかく、なれるのだ？",
         head="山の高さに\n限界はある？", show=("fig", "hook"), head_y=560),
    dict(spk="M", say="日本一の富士山は3776メートル。世界一のエベレストは8848メートルよ。",
         read="にっぽんいちの、ふじさんは、さんぜんななひゃくななじゅうろくメートル。せかいいちの、エベレストは、はっせんはっぴゃくよんじゅうはちメートルよ。",
         head="富士山 3776m\nエベレスト 8848m", show=("photo", "Everest_from_Ngozumpa_tse.jpg", "in")),
    dict(spk="M", say="山は、地下から押し上げられたり、噴火で積み重なったりして高くなるの。",
         read="やまは、ちかから、おしあげられたり、ふんかで、つみかさなったり、して、たかく、なるの。",
         head="押し上げられて\n高くなる", show=("fig", "grow")),
    dict(spk="M", say="でも高くなるほど山は重くなって、ふもとの岩に、ものすごい重さがかかるの。",
         read="でも、たかく、なるほど、やまは、おもく、なって、ふもとの、いわに、ものすごい、おもさが、かかるの。",
         head="高いほど\nふもとが重い", show=("fig", "press")),
    dict(spk="M", say="さらに高い所では、氷河が山のてっぺんをけずるから、高さがおさえられるという研究もあるのよ。",
         read="さらに、たかい、ところでは、ひょうがが、やまの、てっぺんを、けずるから、たかさが、おさえられると、いう、けんきゅうも、あるのよ。",
         head="氷河が\nてっぺんをけずる", show=("photo", "Everest_panorama_from_Kala_Patthar.jpg", "left", "card"), head_y=1230),
    dict(spk="M", say="プレートが動かない火星には、高さ20キロをこえる火山まであるの。",
         read="プレートが、うごかない、かせいには、たかさ、にじゅっキロを、こえる、かざんまで、あるの。",
         head="火星の山は\n20km超え", show=("photo", "Color_Mosaic_of_Olympus_Mons_on_Mars.jpg", "in")),
    dict(spk="Z", say="重さとけずる力で、山の高さは決まるのだ！",
         read="おもさと、けずる、ちからで、やまの、たかさは、きまるのだ！",
         head="重さとけずる力で\n決まる！", show=("photo", "Mount_Fuji_20120203_a.jpg", "out")),
]

META = dict(
    title="山の高さに限界はある？エベレストが1万mにならないワケ #shorts #科学 #富士山",
    alt_titles=["山はどこまで高くなれる？ #shorts #科学", "火星には20kmの山！？山の高さの限界 #shorts #地学"],
    lead="富士山は3776m、エベレストは8848.86m。山はどこまでも高くなれるのでしょうか？",
    points=["山は、プレートの押し合いで押し上げられたり、噴火で積み重なったりして高くなる",
            "高くなるほど山は重くなり、ふもとの岩に大きな重さがかかる。重力と岩の強さが、山の高さの上限を決める一つの理由",
            "高い所では氷河が山頂をけずり、山の高さが雪線（氷河ができる高さ）の近くにおさえられるという研究がある（Nature, 2009）",
            "プレートが動かない火星では、同じ場所で溶岩が出続け、オリンポス山は高さ約21.9kmにもなった"],
    principle=("山の高さは、「高くする力」と「低くする力」のつり合いで決まります。高くする力は、プレートどうしの押し合いや、"
               "火山の噴火で溶岩や火山灰が積み重なることです。低くする力の一つは重さです。山が高くなるほど、ふもとの岩には"
               "上の岩の重さがかかり、ある所で岩がゆっくりつぶれたり横に広がったりして、それ以上高くなりにくくなります。"
               "もう一つはけずる力で、高い所では氷河や雨風が山頂をけずり続けます。重力が小さく、プレートが動かず同じ場所で"
               "噴火が続いた火星では、地球よりずっと高い山ができました。"),
    sources=[("CNN「エベレストの標高は8848.86メートル、中国とネパールが共同発表」", "https://www.cnn.co.jp/fringe/35163548.html"),
             ("Egholm et al. (2009) Glacial effects limiting mountain height, Nature 460", "https://doi.org/10.1038/nature08263"),
             ("Space.com「Olympus Mons: The largest volcano in the solar system」", "https://space.com/20133-olympus-mons-giant-mountain-of-mars.html"),
             ("Astronomy.com「Olympus Mons: Mars' mega volcano」", "https://www.astronomy.com/science/olympus-mons-mars-mega-volcano-height-formation/")],
    tags=["山の高さ", "限界", "エベレスト", "富士山", "オリンポス山", "火星", "氷河", "重力", "地学", "科学",
          "ふしぎな科学", "雑学", "shorts"],
    hashtags=["#科学", "#雑学", "#富士山", "#エベレスト", "#shorts"],
    pinned="もし重力が今の半分だったら、山はどこまで高くなると思う？コメントで予想してね！",
    notes=["新しい型（問い→数字→しくみ）の1本目。参考動画（ゆっくり数学系）の構成を参考にした。",
           "「地球の山は1万mくらいが限界」という数字は、学術的な出典を確認できなかったため言っていない。",
           "氷河が高さをおさえる説（Nature 2009）には反対する研究もあるため、「という研究もある」と言った。",
           "オリンポス山の高さは測り方により約22〜25kmと差があるため、「20キロをこえる」と言った。",
           "立体の富士山が盛り上がる・つぶれる場面は、高さを変えて見せた演出。",
           "富士山の標高3776mは国土地理院の値。"],
)
