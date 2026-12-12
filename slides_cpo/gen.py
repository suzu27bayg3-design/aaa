#!/usr/bin/env python3
"""台本(Claude Doc「量子コンピュータを冷やす技術」)からスライドHTMLとdeck.jsonを作る。
ナレーションは台本の掛け合いを読み上げ用に整えたもの(出典の[S番号]は画面の下と概要欄へ)。"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'project')
S = []  # (id, html)


def slide(sid, eyebrow, title, body, footer, aside, cls='s-content'):
    html = f'<section id="{sid}" class="{cls}" data-transition="fade">\n'
    html += f'<div class="head">\n<p class="eyebrow">{eyebrow}</p>\n<h2 class="title">{title}</h2>\n</div>\n'
    html += f'<div class="body body-center" style="gap:24px">\n{body}\n</div>\n'
    html += f'<p class="footer">{footer}</p>\n<aside>{aside.strip()}</aside>\n</section>\n'
    S.append((sid, html))


def card(label, text, cls='', style=''):
    return (f'<div class="card enter {cls}" style="padding:24px 32px; gap:8px; {style}">'
            f'<p class="label">{label}</p><p class="text" style="font-size:30px; line-height:1.5">{text}</p></div>')


def svg(w, h, inner, label, style=''):
    return (f'<svg class="fade" width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="flex:none; {style}" '
            f'aria-label="{label}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>')


INK, BLUE, AMBER, DOWN, BAR, LINE = '#111B2E', '#1F5FA8', '#F2A93B', '#C8611E', '#6F7F96', '#D3CDC1'


def txt(x, y, s, size=26, fill=INK, anchor='start', weight=400):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" font-family="Noto Sans JP, sans-serif">{s}</text>')


def fridge(x, y, scale=1.0, widths=(300, 240, 190, 140, 90), gap=84, plate=18):
    """段の板が下に行くほど小さくなる冷凍機のイラスト。(x,y)は中心上端。"""
    out = ''
    cx = x
    yy = y
    prev = None
    for i, w in enumerate(widths):
        w = w * scale
        out += f'<rect x="{cx - w/2}" y="{yy}" width="{w}" height="{plate}" rx="4" fill="#E0B25A" stroke="#8A6A22" stroke-width="2"/>'
        if prev is not None:
            pw, py = prev
            for dx in (-0.35, 0.35):
                out += f'<line x1="{cx + dx*min(pw, w)}" y1="{py+plate}" x2="{cx + dx*min(pw, w)}" y2="{yy}" stroke="#8A6A22" stroke-width="5"/>'
        prev = (w, yy)
        yy += plate + gap * scale
    return out, yy


# ---------------------------------------------------------------- 本編(光電融合 CPO)
import re as _re
SPOKEN = [('PEC-1', 'ピーイーシーワン'), ('PEC-2', 'ピーイーシーツー'), ('PEC-3', 'ピーイーシースリー'), ('PEC-4', 'ピーイーシーフォー'),
          ('IOWN', 'アイオン'), ('NTT', 'エヌティーティー'), ('CPO', 'シーピーオー'), ('GPU', 'ジーピーユー'), ('SerDes', 'サーデス'),
          ('Broadcom', 'ブロードコム'), ('NVIDIA', 'エヌビディア'), ('Accton', 'アクトン'), ('DFB', 'ディーエフビー'), ('ECOC', 'イーシーオーシー'),
          ('TSMC', 'ティーエスエムシー'), ('Coherent', 'コヒレント'), ('Lumentum', 'ルメンタム'), ('Corning', 'コーニング'),
          ('LightCounting', 'ライトカウンティング'), ('TechInsights', 'テックインサイツ'), ('NEDO', 'ネド')]


def spoken(t):
    for a, b in SPOKEN:
        t = t.replace(a, b)
    return t


_slide = slide


def slide(sid, eyebrow, title, body, footer, aside, cls='s-content'):
    _slide(sid, eyebrow, title, body, footer, spoken(aside), cls)


W = 1664
def row(*items, gap=32, extra=''):
    return f'<div class="row items-center" style="gap:{gap}px; justify-content:center; width:{W}px; {extra}">' + ''.join(items) + '</div>'
def colw(w, *items, gap=20):
    return f'<div class="col" style="gap:{gap}px; width:{w}px">' + ''.join(items) + '</div>'
def dash(t):
    return f'<div class="card-dash enter d4" style="width:{W}px; padding:18px 32px"><p class="card-title">{t}</p></div>'
def big(label, val, sub='', cls='', style='', size=64):
    return (f'<div class="card enter {cls}" style="padding:24px 32px; gap:8px; {style}"><p class="label">{label}</p>'
            f'<p class="bignum" style="font-size:{size}px">{val}</p>' + (f'<p class="text" style="font-size:28px; line-height:1.45">{sub}</p>' if sub else '') + '</div>')
def chain(items, cls_extra=''):
    return (f'<div class="chain" style="width:{W}px; gap:16px">' + '<p class="lead b700 center" style="align-self:center">▶</p>'.join(
        f'<div class="card enter d{min(i,4)}" style="flex:1; align-items:center; justify-content:center; padding:24px 16px"><p class="card-title" style="text-align:center; font-size:28px">{t}</p></div>' for i, t in enumerate(items)) + '</div>')

GRAY = '#E8E4DB'
LGOLD = '#F2A93B'

# ---- 1 導入
chip_svg = ('<rect x="296" y="250" width="200" height="200" rx="18" fill="#2A3B57" stroke="#A9B4C4" stroke-width="3"/>'
            '<rect x="336" y="290" width="120" height="120" rx="10" fill="#6F7F96"/>'
            + txt(396, 365, 'チップ', 30, '#F4F2ED', 'middle', 700)
            + ''.join(f'<path d="M{396+dx} {cy} Q{396+dx*1.6} {cy+sg*120} {396+dx*2.2} {cy+sg*170}" fill="none" stroke="#F2A93B" stroke-width="6" stroke-linecap="round"/>'
                      for dx, cy, sg in [(-90, 250, -1), (0, 250, -1), (90, 250, -1), (-90, 450, 1), (0, 450, 1), (90, 450, 1)])
            + '<circle cx="396" cy="350" r="190" fill="none" stroke="#F2A93B" stroke-width="3" stroke-dasharray="10 12" opacity=".6"/>')
S.append(('cover', f'''<section id="cover" class="s-dark" data-transition="fade" style="justify-content:flex-start">
<svg class="pin fade" style="left:1000px; top:190px; width:792px; height:700px" width="792" height="700" viewBox="0 0 792 700" aria-label="チップの周りを光の線が囲むイラスト" xmlns="http://www.w3.org/2000/svg">{chip_svg}</svg>
<p class="eyebrow enter">解説・2026年12月時点</p>
<h1 class="display enter d1">光電融合(CPO)</h1>
<p class="lead enter d2" style="font-size:56px; line-height:1.3">AIの配線を光に変える技術</p>
<p class="chip-outline enter d3">学習用の解説/企業や製品への投資を勧めるものではありません</p>
<p class="footer">数値の出典: 各スライド下部と概要欄(論文・各社の発表・報道)</p>
<p class="note pin" style="right:128px; bottom:64px; width:520px; line-height:24px; white-space:nowrap; text-align:right">イラストは一般的な構造のイメージ</p>
<aside>{spoken("""M: 前回までは量子コンピュータの話だったわね。今回は?
Z: 今回はAIのデータセンターの「配線」の話なのだ。電気の配線を光に置き換える「光電融合」を説明するのだ。""")}</aside>
</section>
'''))

racks = ''
for r in range(2):
    for c in range(4):
        x = 20 + c * 190
        y = 30 + r * 150
        racks += f'<rect x="{x}" y="{y}" width="160" height="100" rx="10" fill="#E8E4DB" stroke="#111B2E" stroke-width="3"/>' + txt(x + 80, y + 60, 'GPU', 30, INK, 'middle', 700)
racks += '<rect x="240" y="340" width="300" height="70" rx="10" fill="#1F5FA8"/>' + txt(390, 387, 'スイッチ', 32, '#F4F2ED', 'middle', 700)
for c in range(4):
    for r in range(2):
        racks += f'<path d="M{100+c*190} {130+r*150 if r==1 else 130} L{390 + (c-1.5)*50} 340" stroke="#C8611E" stroke-width="3" fill="none" opacity=".7"/>'
slide('gpu-network', '01 導入', 'GPUをつなぐ配線',
      row(svg(780, 440, racks, 'GPUが並ぶラックと、その間を結ぶ多数のケーブルとスイッチ'),
          colw(780, big('最新スイッチ1台で毎秒', '102.4 Tbps', '(テラビット)を流す', 'd1', '', 64),
               big('調査会社の見積もり(2030年)', '2.5 GW超', '今の差し込み式の光部品のままだと、データセンターの光部品だけでこの電力', 'd2', '', 64)), gap=40),
      '出典: Broadcom発表(2025年10月8日)、TechInsights(2026年8月21日)。2.5 GWは調査会社の見積もり',
      '''M: AIの計算ってGPUがやるんでしょ? 配線が主役なの?
Z: 大きなAIは、たくさんのGPUがデータをやり取りしながら計算するのだ。最新のスイッチは1台で毎秒102.4テラビットを流すのだ。
Z: ある調査会社は、今の差し込み式の光部品のままだと、2030年にはデータセンターの光部品だけで2.5ギガワットを超える電力を使うと見積もっているのだ。''')

slide('three-questions', '01 導入', '今日の3つの問い',
      '<div class="grid-3" style="width:1664px">' + ''.join(
          f'<div class="card enter d{i}" style="align-items:center; gap:16px"><p class="step-num" style="font-size:48px">{n}</p><p class="card-title-lg" style="text-align:center; font-size:40px">{t}</p></div>'
          for i, (n, t) in enumerate([(1, 'なぜ電気の配線は苦しい?'), (2, '光にすると何がよい?'), (3, '光をチップの<br>すぐ横に置くとは?')]))
      + '</div>' + dash('おまけ: 関わる企業'),
      '本題は「速さ」より「電力」',
      '''M: 光にすれば速くなる、ってこと?
Z: 実は、速さより「電力」が本題なのだ。今日はこの3つの順に説明するのだ。''')

# ---- 2 電気の配線
wave = 'M20 140 H20 V80 H120 V140 H200 V80 H260 V140 H380 V80 H440 V140 H560 V80 H600'
wave = ('<path d="M20 150 V70 H120 V150 H200 V70 H260 V150 H380 V70 H440 V150 H540 V70 H620 V150" fill="none" stroke="#1F5FA8" stroke-width="7"/>'
        + txt(20, 40, '電圧 高 = 1', 26, BLUE, 'start', 700) + txt(20, 200, '電圧 低 = 0', 26, INK, 'start', 700))
slide('signal', '02 電気の配線はなぜ苦しいか', '信号は電圧の上げ下げ',
      row(svg(660, 230, wave, '0と1を表す矩形の波形。電圧を上げ下げして0と1を送る'),
          colw(800, big('1本の通り道で', '200 Gbps', '= 1秒に2000億ビット', 'd1'),
               card('ここが苦しさの始まり', '速く切り替えるほど、信号に高い周波数の成分が増える', 'd2')), gap=40),
      '出典: Broadcom発表(2025年10月8日)(1本200 Gbps)',
      '''Z: 電気の配線は、電圧を上げ下げして0と1を送っているのだ。最新のスイッチでは、1本の通り道で毎秒200ギガビットを送るのだ。
M: 1秒に2000億個も0と1を送るの?
Z: そうなのだ。速く切り替えるほど、信号には高い周波数の成分が増えるのだ。ここが苦しさの始まりなのだ。''')

skin = ('<circle cx="170" cy="190" r="130" fill="#C8611E"/>' + txt(170, 370, '低い周波数(50 Hz)', 26, INK, 'middle', 700) + txt(170, 410, '断面全体を流れる', 24, INK, 'middle')
        + '<circle cx="560" cy="190" r="130" fill="#E8E4DB" stroke="#111B2E" stroke-width="2"/><circle cx="560" cy="190" r="130" fill="none" stroke="#C8611E" stroke-width="14"/>'
        + txt(560, 370, '高い周波数(1 GHz)', 26, INK, 'middle', 700) + txt(560, 410, '表面の薄い皮だけ', 24, INK, 'middle'))
slide('skin-effect', '02 電気の配線はなぜ苦しいか', '表皮効果:電流は表面しか通れない',
      row(svg(740, 430, skin, '銅線の断面。低い周波数では全体、高い周波数では表面の薄い皮だけに電流が流れる'),
          colw(820, big('銅の皮の厚さ(50 Hz)', '約9 mm', '', 'd1'), big('銅の皮の厚さ(1 GHz)', '約2 µm', '', 'd2', 'color:#A8441A'),
               '<p class="text enter d3" style="font-size:28px">広い道路なのに、端の細い1車線しか使えないようなもの</p>'), gap=40),
      '出典: 種村拓夫(東京大学)「電気磁気学I 補足資料」2019。図は模式図',
      '''Z: 高い周波数の電流は、銅線の表面の薄い皮だけを流れるようになるのだ。これを「表皮効果」というのだ。
Z: 銅だと、その皮の厚さは50ヘルツで約9ミリなのに、1ギガヘルツでは約2マイクロメートルしかないのだ。
M: 広い道路なのに、端の細い1車線しか使えないようなものね。''')

xs = [(i, 40 + i * 70) for i in range(10)]
g = ('<path d="M60 40 V380 H700" fill="none" stroke="#111B2E" stroke-width="3"/>' + txt(380, 425, '周波数 →', 26, INK, 'middle', 700) + txt(14, 26, '損失 ↑', 26, INK, 'start', 700)
     + '<path d="M60 340 Q200 280 330 240 T690 170" fill="none" stroke="#1F5FA8" stroke-width="7"/>' + txt(420, 300, '導体の損失', 26, BLUE, 'start', 700)
     + '<path d="M60 360 Q300 355 450 300 T690 60" fill="none" stroke="#C8611E" stroke-width="7"/>' + txt(240, 120, '誘電損失', 26, DOWN, 'start', 700))
slide('loss-vs-freq', '02 電気の配線はなぜ苦しいか', '周波数と距離で信号が弱まる',
      row(svg(740, 440, g, '横軸が周波数、縦軸が損失のグラフ。導体の損失は周波数の平方根で増え、絶縁材の損失は高い周波数で急に大きくなる(模式図)'),
          colw(820, card('導体の損失', '通れる皮が薄くなるほど抵抗が増え、周波数の平方根に比例して増える', 'd1'),
               card('絶縁材の損失', '高い周波数では、周りの絶縁材が信号のエネルギーを熱に変える', 'd2'),
               card('どちらも', '線1メートルあたりの損失。長い線ほど積み重なる', 'd3')), gap=32),
      '出典: アナログ・デバイセズ「ケーブル損失の影響」2009。グラフは傾向を示す模式図(数値ではありません)',
      '''Z: 通れる皮が薄くなるほど抵抗が増えるので、銅の損失は周波数の平方根に比例して増えるのだ。
Z: さらに高い周波数では、線の周りの絶縁材が信号のエネルギーを熱に変える「誘電損失」が大きくなるのだ。どちらも線1メートルあたりの損失なので、長い線ほど積み重なるのだ。
M: 速く、遠くへ送るほど、信号が弱っていくのね。''')

sd = ('<path d="M10 120 q18 -60 36 0 t36 0 t36 0" fill="none" stroke="#C8611E" stroke-width="5"/>' + txt(10, 200, '弱って崩れた波形', 24, DOWN, 'start', 700)
      + '<rect x="230" y="60" width="240" height="120" rx="14" fill="#1F5FA8"/>' + txt(350, 112, 'SerDes', 38, '#F4F2ED', 'middle', 700) + txt(350, 152, '(送受信回路)', 26, '#F4F2ED', 'middle')
      + '<path d="M620 150 V90 H650 V150 H680 V90 H710 V150" fill="none" stroke="#1F5FA8" stroke-width="6"/>' + txt(620, 200, 'きれいな形', 24, BLUE, 'start', 700)
      + '<path d="M180 120 H225" stroke="#111B2E" stroke-width="5"/><path d="M475 120 H610" stroke="#111B2E" stroke-width="5"/>')
slide('serdes', '02 電気の配線はなぜ苦しいか', '補正する回路が電気を食う',
      row(svg(740, 240, sd, '弱って崩れた波形が、SerDesを通るときれいな形に戻る'),
          colw(820, card('長い距離', '長距離用は大がかりな補正が要り、電気を食う', 'd1'),
               card('光をチップに近づけると', '省電力な超短距離用の回路で済み、補正用の別のチップも省ける', 'd2')), gap=32)
      + '<p class="note">たとえ: 遠くの人に大声で叫ぶより、すぐ横でささやくほうが楽</p>',
      '出典: Razdan et al.(Cisco), Co-Packaged Optics Integration for Hyperscale Networking(IEEE EPS)',
      '''Z: 弱った信号を読み取るため、チップの出入口には「サーデス」という送受信回路があって、波形を強めたり整え直したりしているのだ。
Z: 線が長いほど強力な補正が要るのだ。光の部品をチップに近づけると、長距離用の回路の代わりに省電力な超短距離用の回路で済み、補正用の別のチップも省けるのだ。
M: 遠くの人に大声で叫ぶより、すぐ横でささやくほうが楽、ってことね。''')

# ---- 3 光で運ぶ
fib = ('<circle cx="230" cy="220" r="190" fill="#E8E4DB" stroke="#111B2E" stroke-width="4"/><circle cx="230" cy="220" r="60" fill="#F2A93B"/>'
       + txt(230, 225, '芯', 30, INK, 'middle', 700) + txt(230, 330, '周り(クラッド)', 26, INK, 'middle', 700))
slide('fiber', '03 光で運ぶ', '光ファイバはほとんど弱まらない',
      row(svg(460, 440, fib, '光ファイバの断面。ガラスの細い芯に光を閉じ込めて送る'),
          colw(900, big('波長1550 nmで', '0.18 dB/km 以下', '代表的な通信用ファイバの値', 'd1', '', 56),
               big('1 km進んでも', '約4%', 'しか弱まらない計算', 'd2', '', 72)), gap=40),
      '出典: Corning SMF-28 Ultra 製品情報(1550 nmで最大0.18 dB/km)。約4%は 10^(−0.018) からの計算',
      '''Z: 光ファイバは、ガラスの細い芯に光を閉じ込めて送るのだ。代表的な通信用ファイバは、波長1550ナノメートルで1キロあたり0.18デシベル以下しか弱まらないのだ。
Z: 1キロ進んでも、光の強さは約4%しか減らない計算なのだ。
M: 表面の皮しか使えない銅線とは、ずいぶん違うのね。''')

slide('three-parts', '03 光で運ぶ', '電気→光→電気に必要な3つの部品',
      chain(['光源(レーザー)', '変調器<br>電気の0と1で光を明暗にする', 'ファイバ', '受光器<br>光を電気に戻す']) + dash('この変換にも電力がかかる。どこで光に変えるかが大事'),
      '図は構成の模式図',
      '''M: でも、チップは電気で動くんでしょ?
Z: そうなのだ。だから送る側で電気の0と1を光の明暗に変え、受ける側で光を電気に戻すのだ。
Z: 必要なのは「光源」「変調器」「受光器」の3つなのだ。この変換にも電力がかかるので、どこで光に変えるかが大事になるのだ。''')

slide('pj-per-bit', '03 光で運ぶ', 'pJ/bitという物差し',
      '<div class="row" style="gap:32px; width:1664px">' + card('pJ/bit とは', '1ビットを送るのに使うエネルギー。ピコジュール(1兆分の1ジュール)', 'd1', 'flex:1')
      + card('配線の省エネを比べる物差し', '小さいほど、同じ量を少ない電力で送れる', 'd2', 'flex:1') + '</div>'
      + '<div class="card-ink enter d3" style="padding:28px 40px; width:1664px; box-sizing:border-box"><p class="label" style="color:#A9B4C4">1 pJ/bit のとき、毎秒102.4テラビットを流すと</p><p class="bignum" style="font-size:80px; color:#F2A93B">約100 W</p></div>',
      '1 pJ/bit × 102.4 Tbps = 約102 W(物理量の計算)',
      '''Z: 配線の省エネを比べる物差しが「ピコジュール毎ビット」なのだ。1ビットを送るのに使うエネルギーのことなのだ。
Z: 1ピコジュール毎ビットでも、毎秒102.4テラビットを流せば約100ワットになるのだ。
M: 1ビットあたりはほんの少しでも、数が多いから大きくなるのね。''')

# ---- 4 シリコンフォトニクス
wg = ('<path d="M20 260 H260 Q340 260 340 180 Q340 100 420 100 H700" fill="none" stroke="#6F7F96" stroke-width="40" stroke-linecap="round"/>'
      '<path d="M20 260 H260 Q340 260 340 180 Q340 100 420 100 H700" fill="none" stroke="#F2A93B" stroke-width="12" stroke-linecap="round" stroke-dasharray="30 18"/>'
      + txt(360, 330, 'シリコンの細い線(光導波路)', 28, INK, 'middle', 700))
slide('si-waveguide', '04 シリコンフォトニクス', 'シリコンで光の回路を作る',
      row(svg(720, 360, wg, 'シリコンの細い線の中を、光が曲がりながら進む図'),
          colw(840, card('シリコンフォトニクス', '光の部品を、電子回路と同じシリコンで作る技術', 'd1'),
               card('基本の部品: 光導波路', 'シリコンの細い線に光を閉じ込めて通す。ファイバを小さくして、チップの上に描いたもの', 'd2')), gap=40),
      '図は模式図',
      '''Z: 光の部品を、電子回路と同じシリコンで作る技術が「シリコンフォトニクス」なのだ。
Z: 基本は、シリコンの細い線に光を閉じ込めて通す「光導波路」なのだ。ファイバを小さくしてチップの上に描いたものだと思ってほしいのだ。
M: 半導体の作り方で、光の回路も作れるのね。''')

mz = ('<path d="M20 160 H120" stroke="#F2A93B" stroke-width="10"/><path d="M120 160 Q170 160 200 90 H400 Q430 160 480 160" fill="none" stroke="#F2A93B" stroke-width="10"/>'
      '<path d="M120 160 Q170 160 200 230 H400 Q430 160 480 160" fill="none" stroke="#F2A93B" stroke-width="10"/><path d="M480 160 H620" stroke="#F2A93B" stroke-width="10"/>'
      '<rect x="240" y="60" width="120" height="60" rx="8" fill="#1F5FA8"/>' + txt(300, 100, '電圧', 28, '#F4F2ED', 'middle', 700)
      + txt(70, 130, '光', 24, INK, 'middle', 700) + txt(300, 275, '片方の速さを変えて合流', 26, INK, 'middle', 700)
      + txt(640, 316, '山+山=明るい / 山+谷=暗い', 24, BLUE, 'end', 700))
slide('mzm', '04 シリコンフォトニクス', '変調器(1):光の波を重ねて明暗を作る',
      row(svg(660, 340, mz, '光を2本に分け、片方の速さを変えて合流させると、波が強め合って明るく、打ち消し合って暗くなる'),
          colw(900, card('①屈折率を変える', '導波路に電圧をかけて中の電子の数を変えると、光の進む速さ(屈折率)が少し変わる', 'd1'),
               card('②重ねて明暗にする', '2本に分けて片方だけ変え、合流。山がそろえば明るく、山と谷なら打ち消して暗い(マッハツェンダー変調器)', 'd2')), gap=32)
      + '<p class="note">たとえ: 池の波が重なって大きくなったり、消えたりするのと同じ</p>',
      '出典: Reed et al., Recent breakthroughs in carrier depletion based silicon optical modulators(Southampton大学)',
      '''Z: シリコンの導波路に電圧をかけて中の電子の数を変えると、光の進む速さ、つまり屈折率が少し変わるのだ。
Z: 光を2本の道に分け、片方の速さを変えてから合流させると、波の山がそろえば明るく、山と谷が重なれば打ち消して暗くなるのだ。これが「マッハツェンダー変調器」なのだ。
M: 池の波が重なって大きくなったり、消えたりするのと同じね。''')

rg = ('<path d="M20 250 H640" stroke="#F2A93B" stroke-width="12"/><circle cx="330" cy="150" r="70" fill="none" stroke="#1F5FA8" stroke-width="12"/>'
      + txt(330, 155, 'リング', 26, BLUE, 'middle', 700) + txt(330, 50, '特定の波長の光だけが輪の中を回る', 24, INK, 'middle', 700)
      + txt(330, 310, '電圧で波長をずらすと、通る光が明るく/暗くなる', 24, INK, 'middle', 700))
slide('ring-mod', '04 シリコンフォトニクス', '変調器(2):小さな輪のリング変調器',
      row(svg(660, 340, rg, '直線の導波路の横に小さな輪。輪の中を特定の波長の光だけが回る'),
          colw(900, card('しくみ', '輪の中では特定の波長の光だけが回る。電圧でその波長をずらし、光を通したり止めたりする', 'd1'),
               card('長所', '小さくて省エネ', 'd2'), card('課題', '温度などで波長がずれやすい', 'd3')), gap=32)
      + '<p class="note">小さいぶん、扱いが繊細</p>',
      '出典: Reed et al.(Southampton大学)、Tan et al. 2023(Frontiers of Optoelectronics)',
      '''Z: もう1つは、小さな輪の形の「リング変調器」なのだ。輪の中では特定の波長の光だけがぐるぐる回るので、その波長を電圧でずらして、光を通したり止めたりするのだ。
Z: 小さくて省エネなのが長所で、温度などで波長がずれやすいのが課題なのだ。
M: 小さいぶん、扱いが繊細なのね。''')

ge = ('<path d="M20 260 H620" stroke="#6F7F96" stroke-width="40"/><rect x="250" y="190" width="160" height="50" rx="8" fill="#C8611E"/>' + txt(330, 175, 'ゲルマニウム', 28, DOWN, 'middle', 700)
      + '<path d="M330 20 V160" stroke="#F2A93B" stroke-width="10" stroke-dasharray="14 8"/><path d="M310 130 L330 160 L350 130" fill="none" stroke="#F2A93B" stroke-width="8"/>'
      + txt(380, 60, '光', 28, INK, 'start', 700) + txt(440, 225, '→ 電流に', 28, BLUE, 'start', 700))
slide('germanium', '04 シリコンフォトニクス', '受光器はゲルマニウム',
      row(svg(700, 320, ge, 'シリコン導波路の上のゲルマニウムの小片に光が当たると、電子が動き出して電流になる'),
          colw(860, card('受光器の働き', '光を電流に変える。光が当たると電子が動き出し、電流が流れる', 'd1'),
               card('ゲルマニウム', 'シリコンと一緒に作りやすく、シリコンフォトニクスでいちばん大事な受光材料', 'd2')), gap=40)
      + '<p class="note">たとえ: 太陽電池が光で電気を起こすのと似ている</p>',
      '出典: 木村忠正・一色秀夫「シリコン発光デバイス―現状と展望」(光学 37巻1号、2008年)',
      '''Z: 受ける側は、光を電流に変える「受光器」なのだ。光が当たると電子が動き出して、電流が流れるのだ。
Z: シリコンフォトニクスでは、シリコンと一緒に作りやすいゲルマニウムが、いちばん大事な受光材料なのだ。
M: 太陽電池が光で電気を起こすのと似ているわね。''')

band = ('<g>' + txt(180, 30, '直接遷移(光りやすい)', 26, BLUE, 'middle', 700)
        + '<path d="M40 230 Q180 280 320 230" fill="none" stroke="#111B2E" stroke-width="5"/><path d="M40 90 Q180 40 320 90" fill="none" stroke="#111B2E" stroke-width="5"/>'
        '<circle cx="180" cy="62" r="12" fill="#1F5FA8"/><circle cx="180" cy="258" r="12" fill="none" stroke="#C8611E" stroke-width="5"/>'
        '<path d="M180 80 V240" stroke="#F2A93B" stroke-width="6" stroke-dasharray="10 8"/>' + txt(180, 320, '運動量がそろい、すぐ出会う', 24, INK, 'middle') + '</g>'
        '<g>' + txt(560, 30, '間接遷移(シリコン)', 26, DOWN, 'middle', 700)
        + '<path d="M420 230 Q560 280 700 230" fill="none" stroke="#111B2E" stroke-width="5"/><path d="M420 100 Q440 70 480 70 Q520 70 560 110 Q600 80 700 90" fill="none" stroke="#111B2E" stroke-width="5"/>'
        '<circle cx="490" cy="62" r="12" fill="#1F5FA8"/><circle cx="560" cy="258" r="12" fill="none" stroke="#C8611E" stroke-width="5"/>'
        '<path d="M500 80 L548 240" stroke="#6F7F96" stroke-width="5" stroke-dasharray="6 10"/>' + txt(560, 320, '運動量がずれて出会いにくい', 24, INK, 'middle') + '</g>')
slide('indirect-gap', '04 シリコンフォトニクス', 'シリコンは光らない、だから光源は外から',
      row(svg(740, 340, band, '左は直接遷移で電子と正孔がまっすぐ出会って光る。右は間接遷移で運動量がずれていて出会いにくい'),
          colw(840, card('弱点', 'シリコンは「間接遷移型」。電子と正孔が出会って光るとき運動量がそろわず、光る効率がとても低い', 'd1'),
               card('光源', 'レーザーは化合物半導体(III-V族)で作り、外から入れるか、チップに組み込む。外部光源は壊れたとき交換しやすい', 'd2')), gap=32),
      '出典: 大津元一・川添忠(光学 43巻8号、2014年)、木村・一色(2008年)、Tan et al.(2023)。図は模式図',
      '''M: じゃあ、光源のレーザーもシリコンで作れるの?
Z: そこが弱点なのだ。シリコンは「間接遷移型」で、電子と正孔が出会って光るときに運動量がそろわないので、光る効率がとても低いのだ。
Z: だから光源は、化合物半導体のレーザーを外から入れるか、チップに組み込むのだ。外から入れる「外部光源」は、壊れたときに交換しやすいのが利点なのだ。''')

# ---- 5 プラガブルからCPOへ
plug = ('<rect x="20" y="30" width="700" height="300" rx="14" fill="#E8E4DB" stroke="#111B2E" stroke-width="4"/>'
        '<rect x="300" y="130" width="140" height="100" rx="10" fill="#1F5FA8"/>' + txt(370, 190, 'チップ', 28, '#F4F2ED', 'middle', 700)
        + '<path d="M300 180 H70" stroke="#C8611E" stroke-width="7"/>'
        + ''.join(f'<rect x="20" y="{70+i*60}" width="60" height="40" rx="6" fill="#111B2E"/>' for i in range(4))
        + txt(190, 165, '長い電気の配線', 24, DOWN, 'middle', 700) + txt(50, 360, '前面の差し込み口(光モジュール)', 24, INK, 'start', 700))
slide('pluggable', '05 プラガブルからCPOへ', '今の主流:差し込み式(プラガブル)',
      row(svg(740, 390, plug, 'スイッチの前面パネルに光モジュールを差し込む。中央のチップから前面まで長い電気の配線が走る'),
          colw(840, card('プラガブル(差し込み式)', 'スイッチの前面に「光モジュール」を差し込んで使うのが主流', 'd1'),
               card('長所', '壊れたら抜いて差し替えられる', 'd2'),
               card('弱点', '真ん中のチップから前面まで電気で走るので、その距離が長い', 'd3')), gap=32),
      '図は構成の模式図',
      '''M: 今のデータセンターでは、光はどこで使われているの?
Z: スイッチの前面に「光モジュール」を差し込んで使うのが主流なのだ。これを「プラガブル」、差し込み式というのだ。
Z: 壊れたら抜いて差し替えられるのが長所なのだ。でも、真ん中のチップから前面までは電気で走るので、その距離が長いのだ。''')

slide('distance', '05 プラガブルからCPOへ', '電気の距離を10分の1に',
      '<div class="col" style="gap:20px; width:1664px">'
      + '<div class="card enter d1" style="padding:20px 32px; gap:10px"><p class="label">プラガブル: チップ → 基板の上 → モジュール</p><div class="row items-center" style="gap:24px"><div style="width:880px; height:48px; background:#C8611E; border-radius:6px"></div><p class="bignum" style="font-size:56px">約30 cm</p></div></div>'
      + '<div class="card enter d2" style="padding:20px 32px; gap:10px"><p class="label">CPO: チップのすぐ横に光エンジン</p><div class="row items-center" style="gap:24px"><div style="width:100px; height:48px; background:#1F5FA8; border-radius:6px"></div><p class="bignum" style="font-size:56px">約3 cm</p></div></div></div>'
      + '<p class="note">第2章の「遠くで叫ぶ」を「すぐ横でささやく」に変える。長さは棒の比(NTTの光電融合スイッチの例)</p>',
      '出典: EE Times Japan(2026年11月18日)NTT R&D FORUM 2026(電気の距離 約30 cm → 約3 cm)',
      '''Z: そこで、光に変える部品「光エンジン」を、チップのすぐ横に載せるのが「シーピーオー」、コー・パッケージド・オプティクスなのだ。
Z: エヌティーティーの光電融合スイッチでは、電気が走る距離が約30センチから約3センチに縮むのだ。
M: 第2章の「遠くで叫ぶ」を「すぐ横でささやく」に変えるわけね。''')

slide('savings', '05 プラガブルからCPOへ', 'どれくらい省エネになるか',
      '<div class="row" style="gap:32px; width:1664px">'
      + '<div class="card enter d1" style="flex:1; padding:28px 36px; gap:10px"><p class="label">Broadcom(2025年10月発表)</p><p class="bignum" style="font-size:72px">電力 70%減</p><p class="text" style="font-size:30px">光の配線の電力を、差し込み式の3.5分の1以下に</p></div>'
      + '<div class="card enter d2" style="flex:1; padding:28px 36px; gap:10px"><p class="label">NVIDIA(2025年3月発表)</p><p class="bignum" style="font-size:72px">電力効率 3.5倍</p><p class="text" style="font-size:30px">レーザーの数は4分の1</p></div></div>'
      + dash('どちらも各社自身の発表値。比べる条件は会社ごとに違うので「各社の説明」として見る'),
      '出典: Broadcom発表(2025年10月8日)、NVIDIA発表(2025年3月18日)。各社の発表値',
      '''Z: ブロードコムは2025年10月、シーピーオーのスイッチで光の配線の電力を70%減らし、差し込み式の3.5分の1以下にしたと発表したのだ。
Z: エヌビディアも2025年3月、シーピーオーのスイッチで電力効率3.5倍、レーザーの数4分の1をうたっているのだ。
M: どちらも会社自身の発表なのね。
Z: そうなのだ。比べる条件は会社ごとに違うので、「各社の説明」として見てほしいのだ。''')

slide('replace', '05 プラガブルからCPOへ', '弱点は交換のしにくさ',
      '<div class="row" style="gap:32px; width:1664px">'
      + card('プラガブル', '抜き差しで交換できる', 'd1', 'flex:1') + card('CPO', 'チップと一体なので、交換しにくい', 'd2', 'flex:1')
      + card('工夫', 'レーザーだけを外に出し、前から差し替えられるモジュールにする', 'd3', 'flex:1') + '</div>'
      + dash('第4章の「外部光源」がここで効いてくる。Broadcomのスイッチも、レーザーは現場で交換できるモジュール'),
      '出典: Tan et al. 2023(外部光源は保守しやすい)、Broadcom発表(2025年10月8日)',
      '''M: でも、チップと一体にしたら、壊れたとき困らない?
Z: そこが課題なのだ。そこで、レーザーだけを外に出して、前から差し替えられるモジュールにする設計が使われているのだ。
Z: ブロードコムのスイッチも、レーザーは現場で交換できるモジュールにしているのだ。第4章の「外部光源」がここで効いてくるのだ。''')

slide('flow', '05 プラガブルからCPOへ', '光がチップに近づいていく流れ',
      chain(['データセンター間', 'ボード間', 'パッケージ間', 'チップの中'])
      + '<p class="lead b700 center enter d4">プラガブル → CPO → チップ間の光配線 → チップ内の光配線</p>',
      '出典: EE Times Japan(2026年11月18日)、INTERNET Watch(2025年10月9日)',
      '''Z: 大きく見ると、光に変える場所が、だんだんチップに近づいてきているのだ。
Z: データセンターどうしをつなぐ光から、ボードどうし、パッケージどうし、最後はチップの中まで光にする流れなのだ。次の章のエヌティーティーの計画が、ちょうどこの順番なのだ。''')

# ---- 6 IOWN
steps = [('IOWN 1', 'データセンター間', 'PEC-1', '商用サービス中'), ('IOWN 2', 'サーバ間', 'PEC-2', ''), ('IOWN 3', 'チップ間', 'PEC-3', ''), ('IOWN 4', 'チップ内', 'PEC-4', '')]
st = ''
for i, (a, b, c, d) in enumerate(steps):
    x = 20 + i * 410
    y = 250 - i * 70
    st += f'<rect x="{x}" y="{y}" width="390" height="{440 - y}" rx="10" fill="{BLUE if i == 0 else "#E8E4DB"}" stroke="#111B2E" stroke-width="3"/>'
    col = '#F4F2ED' if i == 0 else INK
    st += txt(x + 195, y + 50, a, 34, col, 'middle', 700) + txt(x + 195, y + 92, b, 28, col, 'middle') + txt(x + 195, y + 132, c, 26, col, 'middle', 700)
    if d:
        st += txt(x + 195, y + 172, d, 26, '#F2A93B', 'middle', 700)
slide('iown', '06 NTTのIOWNと国の支援', 'IOWNの4段階',
      svg(1664, 450, st, 'IOWNの4段階。IOWN 1はデータセンター間で商用サービス中。IOWN 2はサーバ間、IOWN 3はチップ間、IOWN 4はチップ内。光電融合デバイスPEC-1からPEC-4')
      + '<p class="note">PEC = 光電融合デバイス。今は2段階目に入るところ</p>',
      '出典: EE Times Japan(2026年11月18日)NTT R&D FORUM 2026',
      '''Z: エヌティーティーは「アイオン」という構想で、光の通信をデータセンター間からチップの中まで、4段階で広げる計画なのだ。
Z: 最初の段階のデータセンター間の光回線は、すでに商用サービスが始まっているのだ。
M: 今は2段階目に入るところなのね。''')

slide('pec2', '06 NTTのIOWNと国の支援', 'PEC-2:光電融合スイッチ',
      '<div class="row" style="gap:32px; width:1664px">'
      + big('通信容量', '102.4 Tbps', '', 'd1', 'flex:1', 56) + big('スイッチ単体の消費電力(NTTの説明)', '50%削減', '', 'd2', 'flex:1', 56) + big('商用化予定', '2026年度末', '', 'd3', 'flex:1', 56) + '</div>'
      + '<div class="card enter d4" style="width:1664px; box-sizing:border-box; padding:20px 32px; gap:8px"><p class="label">協力企業(発表されている担当)</p><p class="text" style="font-size:28px; line-height:1.5">Broadcom: スイッチのチップ / Accton: 筐体 / 新光電気工業: 基板とCPOモジュールの組み立て / NTTイノベーティブデバイス: 光エンジン</p></div>',
      '出典: EE Times Japan(2026年11月18日)、INTERNET Watch(2025年10月9日)。商用化時期は新しい報道に合わせた',
      '''Z: 2段階目の「ピーイーシーツー」が、さっきの30センチを3センチにするスイッチなのだ。容量は毎秒102.4テラビットで、ブロードコムのチップを使うのだ。
Z: エヌティーティーはスイッチ単体で消費電力を50%減らせると説明していて、2026年度末の商用化を計画しているのだ。
M: 日本の会社も組み立てに入っているのね。
Z: 基板とCPOモジュールの組み立ては新光電気工業、光エンジンはエヌティーティーイノベーティブデバイスが担当すると発表されているのだ。''')

slide('pec3-nedo', '06 NTTのIOWNと国の支援', 'その先の計画と国の支援',
      '<div class="grid-3" style="width:1664px; gap:24px">'
      + big('PEC-3(研究段階)', '0.75 pJ/bit', '毎秒64ギガビットを送った', 'd1', '', 56)
      + big('NEDO支援(2026年10月)', '160億円', '総事業費240億円。量産技術の支援', 'd2', '', 56)
      + big('NTTの生産目標', '2033年 100万台', '2031年に10万台、世界シェア3割', 'd3', '', 48) + '</div>'
      + '<div class="card-dash enter d4" style="width:1664px; padding:18px 32px"><p class="card-title">国の研究目標(経産省・NEDO): 光チップレットで 1 mmあたり1 Tbps、2 pJ/bit</p></div>',
      '出典: EE Times Japan(2026年11月18日)、経済産業省 ポスト5G「光チップレット実装技術の研究開発」',
      '''Z: チップどうしをつなぐ次の「ピーイーシースリー」は、研究段階で毎秒64ギガビットを0.75ピコジュール毎ビットで送ったのだ。
Z: 2026年10月にはネドが量産技術に160億円の支援を決め、エヌティーティーは2033年に100万台、世界シェア3割を目標にしているのだ。
M: 国も目標を立てているの?
Z: 経済産業省とネドの事業では、光のチップレットで1ミリあたり毎秒1テラビット、2ピコジュール毎ビットという目標を掲げているのだ。''')

# ---- 7 市場
def bars(items, maxv, w=700, h=300):
    s = ''
    n = len(items)
    bw = 120
    for i, (lab, v, c, t) in enumerate(items):
        hh = v / maxv * (h - 70)
        x = 40 + i * 190
        s += f'<rect x="{x}" y="{h-hh-20}" width="{bw}" height="{hh}" rx="6" fill="{c}"/>' + txt(x + bw / 2, h - hh - 30, t, 28, INK, 'middle', 700) + txt(x + bw / 2, h + 14, lab, 24, INK, 'middle')
    return s
lc = bars([('2025年', 80, BAR, '約80億'), ('2030年', 200, BLUE, '約200億')], 200, h=330)
ti = bars([('2025年', 97, BAR, '97億'), ('2030年', 843, BLUE, '843億超')], 843, h=330) + f'<rect x="230" y="{330-299/843*260-20}" width="120" height="{299/843*260}" rx="6" fill="{DOWN}"/>' + txt(290, 330 - 299 / 843 * 260 + 20, 'CPO', 24, '#F4F2ED', 'middle', 700) + txt(380, 260, '← うちCPO 約299億', 26, DOWN, 'start', 700)
slide('market', '07 市場の数字', '市場予測を2つ並べる',
      '<div class="row" style="gap:32px; width:1664px">'
      + f'<div class="card enter d1" style="flex:1; padding:20px 28px; gap:8px"><p class="label">LightCounting: AIクラスター向けの光トランシーバとCPO(億ドル)</p>{svg(520, 370, lc, "LightCountingの予測。2025年約80億ドル、2030年約200億ドル")}</div>'
      + f'<div class="card enter d2" style="flex:1; padding:20px 28px; gap:8px"><p class="label">TechInsights: 光トランシーバ市場全体(億ドル)</p>{svg(700, 370, ti, "TechInsightsの予測。2025年97億ドル、2030年843億ドル超、うちCPO約299億ドル")}</div></div>',
      '出典: Lightwave(2026年3月10日)LightCounting予測、TechInsights(2026年8月21日)。調査会社の予測で、数える範囲が異なる',
      '''M: で、どれくらいの市場になるの?
Z: 調査会社ライトカウンティングは、AIクラスター向けの光部品とシーピーオーで、2025年の約80億ドルが2030年に約200億ドルになると予測しているのだ。
Z: 別の調査会社テックインサイツは、光トランシーバ市場が2025年の97億ドルから2030年に843億ドルを超え、そのうちシーピーオーが約299億ドルとしているのだ。''')

slide('range', '07 市場の数字', '予測に4倍の差がある理由',
      '<div class="row" style="gap:32px; width:1664px">' + card('① 数える範囲が違う', '片方はAIクラスター向けの光部品、もう片方は光トランシーバ全体', 'd1', 'flex:1')
      + card('② CPOがいつ広がるかの見方が違う', 'LightCounting自身も、CPOの普及は予測を上回る可能性があると書いている', 'd2', 'flex:1') + '</div>'
      + '<div class="card-ink enter d3" style="padding:28px 40px; width:1664px; box-sizing:border-box"><p class="bignum" style="font-size:64px; color:#F2A93B">予測には大きな幅がある</p></div>',
      '出典: Lightwave(2026年3月10日)、TechInsights(2026年8月21日)。4倍は 843 ÷ 200 からの概算',
      '''M: 2030年の数字が4倍以上違うじゃない。
Z: 数える範囲がそもそも違うのだ。片方はAIクラスター向けの光部品、もう片方は光トランシーバ全体なのだ。
Z: ライトカウンティング自身も、シーピーオーの普及は予測を上回る可能性があると書いているのだ。予測には大きな幅がある、と覚えておいてほしいのだ。''')

# ---- 8 関連企業
role = [('スイッチのチップ', 'Broadcom、NVIDIA'), ('光エンジン・デバイス', 'NTT、TSMC'), ('レーザー', '古河電工、Coherent、Lumentum'), ('コネクタ・ファイバ', '古河電工、フジクラ、住友電工、Corning')]
slide('roles', '08 関連企業', '誰が何を受け持っているか',
      '<div class="grid-2" style="width:1664px; gap:24px">' + ''.join(card(a, b, f'd{i}', 'padding:28px 36px') for i, (a, b) in enumerate(role)) + '</div>'
      + dash('投資をすすめる話ではなく、どこを受け持っているかの整理(投資の推奨ではありません)'),
      '出典: NVIDIA発表(2025年3月18日)、Broadcom発表、EE Times Japan、古河電工発表ほか。役割は発表内容の整理',
      '''Z: ここからは関わる企業なのだ。投資をすすめる話ではなく、どこを受け持っているかの整理なのだ。
Z: スイッチのチップ、光エンジン、レーザー、それにコネクタやファイバ、と役割が分かれているのだ。''')

slide('fujikura', '08 関連企業', 'フジクラ:データセンター向けで伸びた',
      '<div class="grid-3" style="width:1664px; gap:24px">'
      + big('売上高(2026年3月期)', '1兆1,824億円', '前期比 +20.7%', 'd1', '', 44) + big('営業利益', '1,887億円', '前期比 +39.2%', 'd2', '', 52) + big('情報通信事業の売上高', '6,530億円', '前期比 +44.7%', 'd3', '', 52) + '</div>'
      + '<div class="row" style="gap:32px; width:1664px">' + card('2027年3月期の予想', '売上高 1兆2,430億円、営業利益 2,110億円', 'd4', 'flex:1')
      + card('注意', 'CPOだけの売上ではない。CPO向けだけを分けた数字は、今回の調査では見つけていない', 'd4', 'flex:1') + '</div>',
      '出典: 電波新聞(2026年5月21日)フジクラ2026年3月期決算。生成AI向けデータセンターの需要が伸びを支えたと報じられている',
      '''Z: 電線大手のフジクラは、2026年3月期に売上高1兆1824億円、営業利益1887億円だったのだ。
Z: 光ファイバなどの情報通信事業は44.7%増の6530億円で、生成AI向けデータセンターの需要が伸びを支えたと報じられているのだ。
M: ただ、これはCPOだけの売上ではないのね。
Z: そうなのだ。CPO向けだけを分けた数字は、今回の調査では見つけていないのだ。''')

slide('furukawa', '08 関連企業', '古河電工:レーザーとコネクタ',
      '<div class="row" style="gap:32px; width:1664px">'
      + '<div class="card enter d1" style="flex:1; padding:28px 36px; gap:10px"><p class="label">2025年12月発表: DFBレーザーチップ</p><p class="bignum" style="font-size:64px">380億円を投資</p><p class="text" style="font-size:30px">生産能力を2028年に2025年度の5倍以上に。CPOの外部光源にも使われる見込み</p></div>'
      + '<div class="card enter d2" style="flex:1; padding:28px 36px; gap:10px"><p class="label">CPO向けの小型多心光コネクタ</p><p class="bignum" style="font-size:64px">320本を一括接続</p><p class="text" style="font-size:30px">2026年9月の欧州の光通信の展示会 ECOC 2026で賞を受けた</p></div></div>'
      + dash('光源と、つなぐ部分の両方'),
      '出典: EE Times Japan(2025年12月23日)、古河電工発表(AFPBB掲載、2026年10月30日)',
      '''Z: 古河電工は2025年12月、光源に使うディーエフビーレーザーチップに380億円を投資し、2028年に生産能力を2025年度の5倍以上にすると発表したのだ。シーピーオーの外部光源にも使われる見込みなのだ。
Z: シーピーオー向けの小型コネクタも作っていて、320本のファイバを一度につなぐ技術を発表し、2026年9月の欧州の光通信の展示会で賞を受けたのだ。
M: 光源と、つなぐ部分の両方なのね。''')

slide('sumitomo-ntt', '08 関連企業', '住友電工・NTT・新光電気工業',
      '<div class="grid-3" style="width:1664px; gap:24px">'
      + card('住友電工(5802)', 'NVIDIAがCPOスイッチを発表したときの協業先の一覧に名を連ねる', 'd1')
      + card('NTT(9432)', 'IOWN・光電融合デバイスの開発元', 'd2')
      + card('新光電気工業', 'PEC-2の基板とCPOモジュールの組み立てを担当', 'd3') + '</div>'
      + '<p class="note">日本の会社も、それぞれ持ち場がある</p>',
      '出典: NVIDIA発表(2025年3月18日)、INTERNET Watch(2025年10月9日)。新光電気工業の証券コードは未確認のため非掲載',
      '''Z: 住友電工は、エヌビディアがシーピーオースイッチを発表したときの協業先の一覧に名前があるのだ。
Z: エヌティーティーは光電融合デバイスそのものの開発元で、新光電気工業はピーイーシーツーの基板とモジュールの組み立てを担当するのだ。
M: 日本の会社も、それぞれ持ち場があるのね。''')

slide('overseas', '08 関連企業', '海外の主な企業',
      '<div class="grid-3" style="width:1664px; gap:24px">'
      + card('CPOスイッチ', 'NVIDIA、Broadcom', 'd1') + card('シリコンフォトニクスの製造', 'TSMC', 'd2') + card('光部品', 'Coherent、Lumentum', 'd3')
      + card('光ファイバ', 'Corning', 'd3') + '</div>'
      + dash('1つのスイッチに、世界中の会社の部品が集まっている'),
      '出典: NVIDIA発表(2025年3月18日)、Broadcom発表(2025年10月8日)',
      '''Z: 海外では、シーピーオーのスイッチを出しているエヌビディアとブロードコムが中心なのだ。
Z: エヌビディアの協業先には、製造のティーエスエムシー、光部品のコヒレントとルメンタム、ファイバのコーニングなどが並んでいるのだ。
M: 1つのスイッチに、世界中の会社の部品が集まっているのね。''')

# ---- 9 まとめ
def ic(n):
    return f'<p class="step-num" style="font-size:48px">{n}</p>'
S.append(('summary', '''<section id="summary" class="s-content" data-transition="fade">
<div class="head">
<p class="eyebrow">09 まとめ</p>
<h2 class="title">まとめ</h2>
</div>
<div class="body body-center" style="gap:24px">
<div class="card enter" style="flex-direction:row; align-items:center; gap:32px; padding:24px 40px">''' + ic(1) + '''<div class="col" style="gap:6px"><p class="card-title">銅線は表皮効果と誘電損失で、速く遠くへ送るほど弱まる</p><p class="small t-muted">弱まった信号を直す補正の回路が電気を食う</p></div></div>
<div class="card enter d1" style="flex-direction:row; align-items:center; gap:32px; padding:24px 40px">''' + ic(2) + '''<div class="col" style="gap:6px"><p class="card-title">光ファイバはほとんど弱まらない。チップのすぐ横で光に変えるのがCPO</p><p class="small t-muted">シリコンの変調器と受光器、外からのレーザーを使う</p></div></div>
<div class="card enter d2" style="flex-direction:row; align-items:center; gap:32px; padding:24px 40px">''' + ic(3) + '''<div class="col" style="gap:6px"><p class="card-title">各社は光の配線の電力を大きく減らせると発表している</p><p class="small t-muted">NTTや日本の電線・部品メーカーも、それぞれの持ち場で関わる</p></div></div>
</div>
<p class="footer">VOICEVOX:ずんだもん / VOICEVOX:四国めたん ・ 学習用の解説で、企業や製品への投資を勧めるものではありません</p>
<aside>''' + spoken('''Z: まとめなのだ。1つ目、銅線は表皮効果と誘電損失で、速く遠くへ送るほど信号が弱まり、補正の回路が電気を食うのだ。
Z: 2つ目、光ファイバはほとんど弱まらないのだ。シリコンの変調器と受光器、外からのレーザーを使い、チップのすぐ横で光に変えるのがCPOなのだ。
Z: 3つ目、各社は光の配線の電力を大きく減らせると発表していて、NTTや日本の電線・部品メーカーもそれぞれの持ち場で関わっているのだ。
M: 光にする理由は、速さより電力だったのね。
Z: ご視聴ありがとうなのだ。''') + '''</aside>
</section>
'''))
# ---------------------------------------------------------------- 書き出し
order = [sid for sid, _ in S]
assert len(order) == 31, len(order)
for sid, html in S:
    open(os.path.join(OUT, 'slides', sid + '.html'), 'w').write(html)
sections = {
    's1': ('導入', 'cover'), 's2': ('電気の配線はなぜ苦しいか', 'signal'), 's3': ('光で運ぶ', 'fiber'), 's4': ('シリコンフォトニクス', 'si-waveguide'),
    's5': ('プラガブルからCPOへ', 'pluggable'), 's6': ('NTTのIOWNと国の支援', 'iown'), 's7': ('市場の数字', 'market'),
    's8': ('関連企業', 'roles'), 's9': ('まとめ', 'summary')}
deck = {'v': 5, 'createdOnFiles': {'v': 1, 'at': '2026-12-12T00:00:00Z'}, 'lists': 'css', 'format': {'v': 1, 'shared': ['project/deck.css']},
        'title': '光電融合(CPO):AIの配線を光に変える技術', 'cover': 'cover', 'order': order,
        'sections': {k: {'description': v[0], 'start': v[1]} for k, v in sections.items()},
        'faces': {'noto-sans-jp': {'family': 'Noto Sans JP', 'href': 'https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700&display=swap'},
                  'inter': {'family': 'Inter', 'href': 'https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap'}}, 'designSystems': []}
json.dump(deck, open(os.path.join(OUT, 'deck.json'), 'w'), ensure_ascii=False, indent=2)
print(len(order), 'slides')
