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


# ---------------------------------------------------------------- 1 導入
cover_fr, _ = fridge(1400, 150, 1.0)
S.append(('cover', f'''<section id="cover" class="s-dark" data-transition="fade" style="justify-content:flex-start">
<svg class="pin fade" style="left:1000px; top:150px; width:792px; height:700px" width="792" height="700" viewBox="0 0 792 700" aria-label="上から下へ段が小さくなる、金色の冷凍機のイラスト。一番下に小さなチップがある" xmlns="http://www.w3.org/2000/svg">
{fridge(396, 20, 1.1, (300, 250, 200, 150, 100), 90)[0]}
<rect x="366" y="560" width="60" height="44" rx="6" fill="#111B2E" stroke="#A9B4C4" stroke-width="3"/>
<circle cx="396" cy="582" r="52" fill="none" stroke="#F2A93B" stroke-width="4" stroke-dasharray="8 6"/>
</svg>
<p class="eyebrow enter">解説・2026年12月時点</p>
<h1 class="display enter d1">量子コンピュータを<br>冷やす技術</h1>
<p class="lead t-muted enter d2">なぜ・何度まで・どうやって</p>
<p class="chip-outline enter d3">学習用の解説/企業や製品を勧めるものではありません</p>
<p class="footer">数値の出典: 各スライド下部と概要欄(論文・公的機関・各社の発表)</p>
<p class="note pin" style="right:128px; bottom:64px; width:520px; line-height:24px; white-space:nowrap; text-align:right">イラストは一般的な構造のイメージ</p>
<aside>M: 前回は、シリコンの中の電子1個のスピンで量子ビットを作る話だったわね。
Z: 今回はその続きなのだ。量子コンピュータを「どうやって冷やすか」の話なのだ。</aside>
</section>
'''))

fr2, _ = fridge(300, 20, 1.0, (260, 220, 180, 140, 100), 70)
slide('chandelier', '01 導入', '金色のシャンデリアの正体',
      '<div class="row items-center" style="gap:48px; justify-content:center">'
      + svg(600, 560, fr2 + '<rect x="270" y="440" width="60" height="40" rx="6" fill="#111B2E"/>'
            '<circle cx="300" cy="460" r="54" fill="none" stroke="#1F5FA8" stroke-width="5"/>'
            + txt(300, 540, '本体はここだけ', 28, BLUE, 'middle', 700)
            + txt(420, 330, '冷凍機と配線', 28, INK, 'start', 700),
            '冷凍機のイラスト。一番下のチップだけが本体で、上の大部分は冷凍機と配線')
      + '<div class="col" style="gap:24px; width:760px">'
      + card('計算するチップ', '一番下の小さな部分。ここが量子コンピュータの本体', 'd1')
      + card('上の大部分', 'チップを冷やすための冷凍機と、信号を送る配線', 'd2') + '</div></div>',
      '図は一般的な構造のイメージ(実物の写真ではありません)',
      '''M: 量子コンピュータの写真って、金色のシャンデリアみたいなものが多いわよね。あれが本体?
Z: 計算するチップは一番下の小さな部分なのだ。上の大部分は、チップを冷やすための冷凍機と配線なのだ。''')

slide('three-questions', '01 導入', '今日の3つの問い',
      '<div class="grid-3" style="width:1664px">'
      + ''.join(f'<div class="card enter d{i}" style="align-items:center; gap:16px"><p class="step-num" style="font-size:48px">{n}</p><p class="card-title-lg" style="text-align:center">{t}</p></div>'
                for i, (n, t) in enumerate([(1, 'なぜ冷やす?'), (2, '何度まで?'), (3, 'どうやって?')]))
      + '</div><div class="card-dash enter d4" style="width:1664px; padding:18px 32px"><p class="card-title">おまけ: 冷やすのに欠かせないヘリウムの話</p></div>',
      '前回の「シリコンスピン量子ビット」の回の続きです',
      '''M: なんでそこまでして冷やすの?
Z: 今日は「なぜ」「何度まで」「どうやって」の順に説明するのだ。最後に、冷やすのに欠かせないヘリウムの話もするのだ。''')

# ---------------------------------------------------------------- 2 温度のものさし
slide('kelvin', '02 温度のものさし', 'ケルビンという単位',
      '<div class="row items-center" style="gap:48px; justify-content:center; width:1664px">'
      + card('絶対零度', '<span class="bignum" style="font-size:80px">0 K</span><br>= −273.15 ℃<br>これ以上は冷えない底', 'd1', 'flex:1')
      + '<p class="lead b700">▶</p>'
      + card('0 ℃', '<span class="bignum" style="font-size:80px">273.15 K</span><br>= 0 ℃<br>目盛りの幅は℃と同じ', 'd2', 'flex:1') + '</div>',
      '単位の定義: 絶対零度を0とした温度(目盛りの幅は摂氏と同じ)',
      '''Z: まず単位なのだ。理科で使う「ケルビン」は、絶対零度をゼロにした温度なのだ。0ケルビンはマイナス273.15度なのだ。
M: これ以上は冷えない、という底をゼロにしたのね。''')

ladder = [('室温', 300, '300 K', INK), ('液体窒素', 77, '77 K', BAR), ('液体ヘリウム', 4.2, '4.2 K', BAR),
          ('宇宙背景放射', 2.725, '約2.7 K', BAR), ('量子コンピュータのチップ', 0.01, '約0.01 K(10 mK)', BLUE)]
import math
rows = ''
for i, (n, t, lab, c) in enumerate(ladder):
    L = (math.log10(t) + 2.5) * 170
    y = 30 + i * 100
    rows += txt(0, y + 36, n, 28, INK, 'start', 700) + f'<rect x="360" y="{y}" width="{L}" height="52" rx="6" fill="{c}"/>' + txt(360 + L + 16, y + 38, lab, 30, c if c != BAR else INK, 'start', 700)
slide('ladder', '02 温度のものさし', '温度のはしご',
      svg(1664, 540, rows, '温度の比較。室温300K、液体窒素77K、液体ヘリウム4.2K、宇宙背景放射約2.7K、量子コンピュータのチップ約0.01K。棒は対数目盛り')
      + '<p class="note">棒の長さは対数目盛り(1目盛り増えるごとに10倍)。1 mK = 1 Kの1000分の1</p>',
      '室温・液体窒素・液体ヘリウムは代表的な値',
      '''Z: 室温は約300ケルビン、液体窒素は77ケルビン、液体ヘリウムは4.2ケルビンなのだ。量子コンピュータのチップは、さらに下の0.01ケルビン、つまり10ミリケルビンくらいなのだ。
M: ミリって、1000分の1のミリ?
Z: そうなのだ。1ケルビンの1000分の1が1ミリケルビンなのだ。''')

slide('colder-than-space', '02 温度のものさし', '宇宙より冷たい',
      '<div class="row items-center" style="gap:32px; justify-content:center; width:1664px">'
      + card('宇宙全体の電波の名残', '<span class="bignum" style="font-size:80px">約2.725 K</span><br>宇宙マイクロ波背景放射', 'd1', 'flex:1')
      + '<div class="col items-center" style="gap:8px"><p class="lead b700">約270分の1</p><p class="lead">▶</p></div>'
      + card('量子コンピュータの中', '<span class="bignum t-up" style="font-size:80px">約0.01 K</span><br>10 mK', 'd2', 'flex:1') + '</div>',
      '出典: NASA WMAP概要(宇宙マイクロ波背景放射 約2.725 K)。270倍は2.725 K ÷ 0.01 K からの計算',
      '''M: 宇宙の温度って、たしか3ケルビンくらいよね?
Z: 宇宙全体を満たしている電波の名残、「宇宙マイクロ波背景放射」の温度は約2.725ケルビンなのだ。量子コンピュータの中は、その約270分の1の温度なのだ。''')

# ---------------------------------------------------------------- 3 なぜ冷やす
stairs = ('<path d="M60 360 H360 V260 H660 V160" fill="none" stroke="#111B2E" stroke-width="8"/>'
          '<circle cx="210" cy="320" r="30" fill="#1F5FA8"/>' + txt(210, 400, '下の段 = 0', 30, BLUE, 'middle', 700)
          + txt(510, 240, '上の段 = 1', 30, INK, 'middle', 700)
          + '<path d="M250 300 Q330 200 470 190" fill="none" stroke="#C8611E" stroke-width="6" stroke-dasharray="10 8"/>'
          '<path d="M456 170 L486 188 L458 212" fill="none" stroke="#C8611E" stroke-width="6"/>'
          + '<path d="M90 120 q20 -30 40 0 t40 0 t40 0 t40 0" fill="none" stroke="#C8611E" stroke-width="5"/>'
          + txt(90, 80, '熱の揺さぶり', 28, DOWN, 'start', 700))
slide('stairs', '03 なぜ冷やすのか', '階段と揺さぶり',
      '<div class="row items-center" style="gap:48px; justify-content:center; width:1664px">'
      + svg(720, 440, stairs, '2段の階段。下の段の玉が0、上の段が1。熱の揺さぶりで玉が勝手に上の段へ飛び移る')
      + '<div class="col" style="gap:24px; width:820px">'
      + card('量子ビット', 'エネルギーの低い状態を0、高い状態を1として使う', 'd1')
      + card('熱があると', '周りの小さな揺さぶりで、玉が勝手に上の段へ飛び移ってしまう', 'd2') + '</div></div>',
      '図は考え方を示すイメージ',
      '''M: で、なんでそんなに冷やすの?
Z: 量子ビットは、エネルギーの低い状態を0、高い状態を1として使うのだ。階段の下の段と上の段だと思ってほしいのだ。
Z: 熱があると、周りから小さな揺さぶりが来て、玉が勝手に上の段へ飛び移ってしまうのだ。''')

slide('step-vs-shake', '03 なぜ冷やすのか', '段差と揺さぶりを比べる',
      '<div class="row" style="gap:32px; width:1664px">'
      + card('段差の大きさ', '<span class="bignum" style="font-size:64px">h × f</span><br>プランク定数 × 周波数<br>超伝導量子ビットは5 GHzほどが多い', 'd1', 'flex:1')
      + card('揺さぶりの大きさ', '<span class="bignum" style="font-size:64px">k × T</span><br>ボルツマン定数 × 温度', 'd2', 'flex:1') + '</div>'
      + '<div class="row" style="gap:32px; width:1664px">'
      + card('5 GHzの段差を温度に直すと', '<span class="bignum t-up" style="font-size:64px">約0.24 K</span>分', 'd3', 'flex:1')
      + card('室温(300 K)では', '揺さぶりが段差の<span class="bignum t-down" style="font-size:64px">1000倍以上</span>', 'd4', 'flex:1') + '</div>',
      '出典: Krantz et al. 2019, arXiv:1904.06560(量子ビット周波数 約5 GHz)。0.24 Kは h×5 GHz÷k からの計算',
      '''Z: 段差の大きさは、プランク定数かける周波数で表せるのだ。超伝導の量子ビットは5ギガヘルツくらいに設計されることが多いのだ。
Z: 熱の揺さぶりの大きさは、ボルツマン定数かける温度なのだ。5ギガヘルツの段差を温度に直すと、約0.24ケルビン分なのだ。
M: 室温の300ケルビンだと、揺さぶりのほうが1000倍以上大きいのね。''')

pr = [('4 K', '約50%', 0.3), ('1 K', '約44%', 0.36), ('20 mK', '約16万分の1', 5.2), ('10 mK', '約260億分の1', 10.4)]
rows = txt(0, 30, '温度', 24, INK, 'start', 700) + txt(220, 30, '勝手に1になる割合', 24, INK, 'start', 700) + txt(600, 30, '小さいほど長い棒(桁数)', 24, INK, 'start', 700)
for i, (t, p, d) in enumerate(pr):
    y = 56 + i * 96
    rows += txt(0, y + 42, t, 36, INK, 'start', 700) + txt(220, y + 42, p, 32, INK, 'start', 700)
    rows += f'<rect x="600" y="{y}" width="{max(d*92, 6)}" height="56" rx="6" fill="{BLUE if d > 5 else DOWN}"/>'
slide('thermal-rate', '03 なぜ冷やすのか', '勝手に1になる割合',
      '<div class="row items-center" style="gap:40px; width:1664px">'
      + svg(1240, 450, rows, '温度ごとの、勝手に1になる割合。4Kで約50%、1Kで約44%、20mKで約16万分の1、10mKで約260億分の1')
      + '<div class="card enter d2" style="padding:24px 28px; gap:8px; width:380px"><p class="label">ほぼ決まる式</p><p class="num" style="font-size:36px">exp(−hf/kT)</p><p class="note">段差が揺さぶりより大きいほど、指数関数的に小さくなる</p></div></div>',
      '出典: Krantz et al. 2019, arXiv:1904.06560 の式。割合は5 GHz・熱平衡の式からの計算',
      '''Z: 勝手に上の段にいる割合は、イーのマイナス、エイチエフ割るケーティー乗、という式でほぼ決まるのだ。
Z: 4ケルビンだと、ほぼ半分が勝手に1になってしまうのだ。20ミリケルビンなら約16万分の1、10ミリケルビンなら約260億分の1まで下がるのだ。
M: 冷やすのは、0と1をきちんと区別するためなのね。''')

# ---------------------------------------------------------------- 4 4K冷凍機
temps = [('室温', '約300 K', 360), ('', '約50 K', 300), ('', '約4 K', 240), ('スチル', '約1 K', 180), ('コールドプレート', '約0.1 K', 130), ('混合室', '約0.01 K', 80)]
sv = ''
for i, (n, t, w) in enumerate(temps):
    y = 20 + i * 92
    sv += f'<rect x="{420-w/2}" y="{y}" width="{w}" height="22" rx="4" fill="#E0B25A" stroke="#8A6A22" stroke-width="2"/>'
    if i:
        sv += f'<line x1="{420-min(w,temps[i-1][2])*0.35}" y1="{y-70}" x2="{420-min(w,temps[i-1][2])*0.35}" y2="{y}" stroke="#8A6A22" stroke-width="5"/><line x1="{420+min(w,temps[i-1][2])*0.35}" y1="{y-70}" x2="{420+min(w,temps[i-1][2])*0.35}" y2="{y}" stroke="#8A6A22" stroke-width="5"/>'
    sv += txt(650, y + 20, t, 32, BLUE if i == 5 else INK, 'start', 700) + (txt(0, y + 20, n, 24, '#4F5A6B') if n else '')
slide('fridge-stages', '04 ガスで冷やす:4K冷凍機', '冷凍機は段を重ねる',
      '<div class="row items-center" style="gap:48px; justify-content:center; width:1664px">'
      + svg(900, 560, sv, '縦の断面図。上から室温、約50K、約4K、約1K(スチル)、約0.1K(コールドプレート)、約0.01K(混合室)の板が並び、下ほど小さい')
      + '<div class="col" style="width:620px; gap:24px">' + card('一気には冷やさない', '段を重ねて、少しずつ冷やしていく', 'd1')
      + card('寒い部屋の入れ子', '寒い部屋の中に、もっと寒い部屋が入っている', 'd2') + '</div></div>',
      '出典: Krinner et al. 2019, arXiv:1806.07862(段ごとの温度)。図は模式図',
      '''Z: 冷凍機は一気に冷やすのではなく、段を重ねて少しずつ冷やすのだ。上から約50ケルビン、4ケルビン、1ケルビン、0.1ケルビン、0.01ケルビンの板が並んでいるのだ。
M: 寒い部屋の中に、もっと寒い部屋が入れ子になっている感じね。''')

pump = ('<rect x="60" y="150" width="60" height="230" rx="8" fill="none" stroke="#111B2E" stroke-width="6"/><rect x="48" y="210" width="84" height="20" fill="#111B2E"/>'
        '<line x1="90" y1="100" x2="90" y2="210" stroke="#111B2E" stroke-width="8"/><line x1="50" y1="100" x2="130" y2="100" stroke="#111B2E" stroke-width="10"/>'
        '<rect x="62" y="232" width="56" height="146" rx="4" fill="#C8611E" opacity=".35"/>' + txt(190, 300, '筒が熱くなる', 28, DOWN, 'start', 700)
        + '<rect x="560" y="150" width="90" height="230" rx="14" fill="none" stroke="#111B2E" stroke-width="6"/><rect x="590" y="110" width="30" height="44" fill="#111B2E"/>'
        '<g stroke="#1F5FA8" stroke-width="5" fill="none"><path d="M650 120 l50 -20"/><path d="M650 140 l60 0"/><path d="M650 160 l50 20"/></g>'
        '<rect x="564" y="190" width="82" height="186" rx="8" fill="#1F5FA8" opacity=".3"/>' + txt(700, 300, '缶が冷える', 28, BLUE, 'start', 700))
slide('compress-expand', '04 ガスで冷やす:4K冷凍機', '縮めると熱く、広げると冷たい',
      '<div class="row items-center" style="gap:32px; justify-content:center; width:1664px">'
      + svg(860, 420, pump, '左は自転車の空気入れ。空気を押し縮めると筒が熱くなる。右はスプレー缶。吹き続けると缶が冷える')
      + '<div class="col" style="gap:24px; width:720px">' + card('押し縮める', 'ガスは熱を出す(空気入れの筒が熱くなる)', 'd1')
      + card('広げる', 'ガスは周りから熱を奪う(スプレー缶が冷える)', 'd2') + '</div></div>',
      '上の2段は「ガスの圧縮と膨張」で冷やす(理科の基本原理)',
      '''Z: 上の2段は「ガスを押し縮めて、広げる」で冷やすのだ。空気入れで空気を押し縮めると、筒が熱くなるのだ。
Z: 逆に、スプレーを吹き続けると缶が冷たくなるのだ。
M: 縮めると熱が出て、広がるときに熱を奪うのね。''')

gm = ('<g>' + txt(210, 40, 'GM型', 36, INK, 'middle', 700)
      + '<rect x="150" y="70" width="120" height="260" rx="10" fill="none" stroke="#111B2E" stroke-width="6"/>'
      '<rect x="168" y="200" width="84" height="110" fill="#6F7F96" opacity=".5"/>' + txt(210, 270, '蓄冷器', 24, INK, 'middle', 700)
      + '<rect x="178" y="250" width="64" height="40" rx="6" fill="#C8611E"/>' + txt(210, 380, '冷たい側で部品が往復', 26, DOWN, 'middle', 700) + '</g>'
      '<g>' + txt(710, 40, 'パルス管', 36, INK, 'middle', 700)
      + '<rect x="650" y="70" width="120" height="260" rx="10" fill="none" stroke="#111B2E" stroke-width="6"/>'
      '<rect x="668" y="200" width="84" height="110" fill="#6F7F96" opacity=".5"/>' + txt(710, 270, '蓄冷器', 24, INK, 'middle', 700)
      + txt(710, 380, '冷たい側は空の管だけ', 26, BLUE, 'middle', 700) + '</g>')
slide('regenerator', '04 ガスで冷やす:4K冷凍機', '蓄冷器とパルス管',
      '<div class="row items-center" style="gap:32px; justify-content:center; width:1664px">'
      + svg(920, 420, gm, '2つの冷凍機の比較。GM型は冷たい側で部品が往復する。パルス管は冷たい側が空の管だけ。どちらも金属の詰め物の蓄冷器がある')
      + '<div class="col" style="gap:20px; width:700px">' + card('蓄冷器', '細かい金属の詰め物。行きのガスの熱を預かり、帰りのガスに返す', 'd1')
      + card('パルス管', '動く部品をなくし、ガスの圧力の波とタイミングだけで同じ働きをさせる', 'd2') + '</div></div>',
      '出典: Radebaugh (NIST) "Pulse Tube Cryocoolers" 2003(蓄冷器の働き、冷たい側に動く部品がない)',
      '''Z: ヘリウムガスを圧縮機で押し縮めて熱を捨て、冷たい側で広げて熱を奪うのだ。間にある「蓄冷器」という金属の詰め物が、行きのガスの熱を預かって、帰りのガスに返すのだ。
Z: 昔からあるジーエムがたは、冷たい側で部品が往復してガスを動かすのだ。パルス管冷凍機は、その動く部品をなくして、ガスの圧力の波とタイミングだけで同じ働きをさせるのだ。''')

slide('pulse-tube-merit', '04 ガスで冷やす:4K冷凍機', 'パルス管のよいところ',
      '<div class="grid-3" style="width:1664px">'
      + card('振動', '<span class="bignum" style="font-size:64px">約1桁</span> 小さい(約10分の1)', 'd1')
      + card('寿命', '冷たい側に動く部品がなく、壊れにくい', 'd2')
      + card('使い方', 'まず約3 Kまで下げて、次の段へ渡す', 'd3') + '</div>'
      + '<div class="card-dash enter d4" style="width:1664px; padding:18px 32px"><p class="card-title">量子ビットは振動も嫌うので、パルス管と相性がいい</p></div>',
      '出典: Radebaugh (NIST) 2003(振動が約1桁小さい)、冷凍機メーカーの解説(パルス管でまず約3 K)',
      '''M: 動く部品がないと、何がいいの?
Z: 振動がおよそ10分の1になり、壊れにくいのだ。量子ビットは振動も嫌うので相性がいいのだ。
Z: 冷凍機メーカーの解説では、このパルス管冷凍機でまず約3ケルビンまで下げてから、次の段に渡すのだ。''')

# ---------------------------------------------------------------- 5 希釈冷凍機
def atom(cx, cy, p, n, label):
    out = ''
    pts = [(-16, -16), (16, -16), (-16, 16), (16, 16)][:p + n]
    kinds = ['p'] * p + ['n'] * n
    for (dx, dy), k in zip(pts, kinds):
        out += f'<circle cx="{cx+dx}" cy="{cy+dy}" r="18" fill="{DOWN if k == "p" else BAR}" stroke="#111B2E" stroke-width="2"/>'
    out += f'<circle cx="{cx+90}" cy="{cy}" r="8" fill="{BLUE}"/><circle cx="{cx-90}" cy="{cy}" r="8" fill="{BLUE}"/>'
    out += f'<ellipse cx="{cx}" cy="{cy}" rx="90" ry="60" fill="none" stroke="{BLUE}" stroke-width="2" stroke-dasharray="6 6"/>'
    out += txt(cx, cy + 110, label, 30, INK, 'middle', 700)
    return out
slide('two-helium', '05 希釈冷凍機の原理', '主役の交代:2種類のヘリウム',
      '<div class="row items-center" style="gap:48px; justify-content:center; width:1664px">'
      + svg(860, 340, atom(230, 130, 2, 2, 'ヘリウム4(陽子2・中性子2)') + atom(650, 130, 2, 1, 'ヘリウム3(陽子2・中性子1)'),
            '原子の模型。ヘリウム4は陽子2個と中性子2個、ヘリウム3は陽子2個と中性子1個')
      + '<div class="col" style="gap:20px; width:680px">' + card('ここから先は', 'ガスを広げるだけでは届かない', 'd1')
      + card('希釈冷凍機', '2つの液体を混ぜるときの吸熱で冷やす', 'd2') + '</div></div>'
      + '<p class="note">橙=陽子、灰=中性子、青=電子(模型)</p>',
      '出典: JST用語解説(希釈冷凍機: 液体ヘリウム4と3を混合するときの吸熱で冷やす)',
      '''M: じゃあ、4ケルビンから先はどうするの?
Z: ここで主役が交代なのだ。ヘリウムには、ふつうのヘリウムフォーと、中性子が1個少ないヘリウムスリーがあるのだ。
Z: この2つの液体を混ぜるときの吸熱で冷やすのが「希釈冷凍機」なのだ。''')

bk = ('<path d="M120 60 V340 Q120 400 180 400 H520 Q580 400 580 340 V60" fill="none" stroke="#111B2E" stroke-width="6"/>'
      '<path d="M126 200 V340 Q126 394 180 394 H520 Q574 394 574 340 V200 Z" fill="#1F5FA8" opacity=".45"/>'
      '<path d="M126 110 V200 H574 V110 Z" fill="#F2A93B" opacity=".55"/>'
      '<line x1="126" y1="200" x2="574" y2="200" stroke="#111B2E" stroke-width="4" stroke-dasharray="10 6"/>'
      + txt(350, 160, 'ヘリウム3が濃い層', 28, INK, 'middle', 700) + txt(350, 310, 'ヘリウム3が薄い層', 28, INK, 'middle', 700)
      + txt(620, 210, '0.87 K', 30, DOWN, 'start', 700) + txt(620, 244, 'より冷やすと', 24, DOWN, 'start'))
slide('phase-separation', '05 希釈冷凍機の原理', '混ぜたのに2層に分かれる',
      '<div class="row items-center" style="gap:48px; justify-content:center; width:1664px">'
      + svg(820, 440, bk, 'ビーカーの中で液が上下2層に分かれる。上はヘリウム3が濃い層、下はヘリウム3が薄い層。約0.87ケルビンより冷やすと分かれる')
      + '<div class="col" style="gap:20px; width:700px">' + card('約0.87 Kより冷やすと', '水と油のように2つの層に分かれる', 'd1')
      + card('上の層', 'ヘリウム3がほとんど', 'd2') + card('下の層', 'ヘリウム4が多く、ヘリウム3が薄い', 'd3') + '</div></div>',
      '出典: Bluefors "How does a dilution refrigerator work?"(0.87 K以下で相分離)',
      '''Z: ヘリウム3と4が混ざった液を約0.87ケルビンより冷やすと、水と油のように2つの層に分かれるのだ。
Z: 上はヘリウム3がほとんどの層、下はヘリウム4が多くてヘリウム3が薄い層なのだ。
M: 混ぜたのに、分かれちゃうの?''')

dots = ''
import random
random.seed(3)
for r in range(10):
    for c in range(20):
        k = (r * 20 + c) % 15 == 7  # about 6.6% ~ 13/200
        dots += f'<circle cx="{40+c*30}" cy="{50+r*30}" r="11" fill="{DOWN if k else BAR}" opacity="{1 if k else .55}"/>'
slide('six-point-six', '05 希釈冷凍機の原理', '約6.6%の「空き」',
      '<div class="row items-center" style="gap:48px; justify-content:center; width:1664px">'
      + svg(660, 360, dots, '下の層の拡大。ヘリウム4の粒の中に、ヘリウム3の粒が少し混ざっている')
      + '<div class="col" style="gap:20px; width:820px">'
      + '<div class="card enter d1" style="padding:24px 32px"><p class="label">絶対零度の近くまで冷やしても</p><p class="bignum t-down" style="font-size:96px">約6.6%</p><p class="text">下の層にヘリウム3が溶けたまま残る(ゼロにはならない)</p></div></div></div>'
      + '<p class="note">橙=ヘリウム3、灰=ヘリウム4(割合は模式的)</p>',
      '出典: Bluefors "How does a dilution refrigerator work?"(約6.6%)',
      '''Z: ここが不思議なところなのだ。絶対零度近くまで冷やしても、下の層にはヘリウムスリーが約6.6パーセント溶けたまま残るのだ。
M: ゼロにはならないのね。''')

dsv = ('<rect x="60" y="150" width="170" height="130" rx="10" fill="#F2A93B" opacity=".6" stroke="#111B2E" stroke-width="4"/>' + txt(145, 225, '濃い層', 30, INK, 'middle', 700)
       + '<rect x="60" y="300" width="170" height="130" rx="10" fill="#1F5FA8" opacity=".45" stroke="#111B2E" stroke-width="4"/>' + txt(145, 375, '薄い層', 30, INK, 'middle', 700)
       + '<path d="M145 150 V120" stroke="none"/><path d="M270 215 Q330 260 270 345" fill="none" stroke="#C8611E" stroke-width="7"/><path d="M290 328 L268 350 L250 322" fill="none" stroke="#C8611E" stroke-width="7"/>'
       + txt(330, 255, '溶け出す', 30, DOWN, 'start', 700) + txt(330, 295, '= 熱を奪う', 30, DOWN, 'start', 700))
slide('absorb-heat', '05 希釈冷凍機の原理', '溶け出すときに熱を奪う',
      '<div class="row items-center" style="gap:48px; justify-content:center; width:1664px">'
      + '<div class="col" style="width:620px; gap:20px">' + card('たとえると', '汗が蒸発するとき、体から熱を奪って涼しくなるのと似ている', 'd1')
      + card('ちがうところ', '蒸発ではなく、薄い層へ「溶け出す」ときに冷える', 'd2') + '</div>'
      + svg(640, 460, dsv, 'ヘリウム3が濃い層から薄い層へ溶け出すときに、周りから熱を奪う')
      + '<div class="col" style="width:340px"><p class="lead b700">ほかの方法では届きにくい温度まで行ける</p></div></div>',
      '出典: Bluefors "How does a dilution refrigerator work?"。汗の例えは直感のための例',
      '''Z: ヘリウムスリーは、濃い層から薄い層へ移るときに、周りから熱を奪うのだ。汗が蒸発するとき体から熱を奪うのと似ているのだ。
Z: ただし、蒸発するのではなく、薄い層へ「溶け出す」ときに冷えるのだ。
M: 絶対零度近くでも6.6パーセント分は溶け込めるから、冷やし続けられるのね。
Z: そうなのだ。だから、ほかの方法では届きにくい温度まで行けるのだ。''')

mc = ('<rect x="200" y="30" width="300" height="90" rx="14" fill="#F2A93B" opacity=".55" stroke="#111B2E" stroke-width="4"/>' + txt(350, 85, 'スチル', 34, INK, 'middle', 700)
      + '<g stroke="#8A6A22" stroke-width="7"><path d="M300 120 V300"/><path d="M400 120 V300"/></g>'
      + '<rect x="200" y="300" width="300" height="100" rx="14" fill="#1F5FA8" opacity=".5" stroke="#111B2E" stroke-width="4"/>' + txt(350, 340, '混合室', 34, INK, 'middle', 700)
      + txt(350, 380, '(2層の境目)', 24, INK, 'middle')
      + txt(530, 360, '10 mK未満', 36, BLUE, 'start', 700) + txt(530, 90, '少し温める', 28, DOWN, 'start', 700))
slide('mixing-still', '05 希釈冷凍機の原理', '混合室とスチル',
      '<div class="row items-center" style="gap:48px; justify-content:center; width:1664px">'
      + svg(820, 430, mc, '希釈冷凍機の断面。一番下が混合室で2層の境目がある。管でつながった上の部屋がスチル')
      + '<div class="col" style="gap:20px; width:720px">' + card('混合室', '2層の境目がある部屋。一番冷たく、10ミリケルビン未満に届く', 'd1')
      + card('スチル', '下の層と管でつながった、上にある部屋', 'd2') + '</div></div>',
      '出典: Bluefors "How does a dilution refrigerator work?"(混合室10 mK未満)。図は模式図',
      '''Z: この境目がある部屋を「混合室」と呼ぶのだ。ここが一番冷たい場所で、10ミリケルビン未満に届くのだ。
Z: 下の層は管で、上にある「スチル」という部屋につながっているのだ。''')

lp = ('<rect x="90" y="40" width="240" height="90" rx="12" fill="#F2A93B" opacity=".55" stroke="#111B2E" stroke-width="4"/>' + txt(210, 98, 'スチル', 32, INK, 'middle', 700)
      + '<rect x="460" y="40" width="240" height="90" rx="12" fill="#E8E4DB" stroke="#111B2E" stroke-width="4"/>' + txt(580, 98, 'ポンプ(室温)', 30, INK, 'middle', 700)
      + '<rect x="460" y="300" width="240" height="90" rx="12" fill="#E8E4DB" stroke="#111B2E" stroke-width="4"/>' + txt(580, 358, 'きれいにする', 30, INK, 'middle', 700)
      + '<rect x="90" y="300" width="240" height="90" rx="12" fill="#1F5FA8" opacity=".5" stroke="#111B2E" stroke-width="4"/>' + txt(210, 358, '混合室', 32, INK, 'middle', 700)
      + '<g fill="none" stroke="#C8611E" stroke-width="7"><path d="M330 85 H455"/><path d="M580 130 V295"/><path d="M455 345 H335"/><path d="M210 295 V135"/></g>'
      + '<g fill="#C8611E"><path d="M455 70 l22 15 l-22 15z"/><path d="M565 290 l15 22 l15 -22z"/><path d="M335 330 l-22 15 l22 15z"/><path d="M195 140 l15 -22 l15 22z"/></g>'
      + txt(350, 20, '蒸気の約9割がヘリウム3', 26, DOWN, 'start', 700))
slide('circulation', '05 希釈冷凍機の原理', 'ヘリウム3だけを蒸発させて回す',
      '<div class="row items-center" style="gap:48px; justify-content:center; width:1664px">'
      + svg(790, 410, lp, 'ヘリウム3のループ。スチルから蒸気が上がり、ポンプで室温へ吸い出され、きれいにされて混合室へ戻る')
      + '<div class="col" style="gap:20px; width:760px">' + card('出ていく蒸気', 'スチルを少し温めると、蒸発しやすいヘリウム3が先に出る(約9割)', 'd1')
      + card('ぐるぐる回す', '下の層のヘリウム3が減ると、上の層からまた溶け出す。だから冷やし続けられる', 'd2') + '</div></div>',
      '出典: Bluefors "How does a dilution refrigerator work?"(スチル蒸気の約9割がヘリウム3)。図は模式図',
      '''Z: スチルを少し温めると、蒸発しやすいヘリウムスリーが先に出ていくのだ。出ていく蒸気の約9割はヘリウムスリーなのだ。
Z: それをポンプで吸い出し、きれいにしてから、また冷凍機に戻すのだ。
M: 下の層のヘリウムスリーが減ると、上の層からまた溶け出してくる。だから、ぐるぐる回して冷やし続けられるのね。''')

hx = ('<g fill="none" stroke-width="8"><path d="M60 100 H460" stroke="#C8611E"/><path d="M460 190 H60" stroke="#1F5FA8"/></g>'
      '<path d="M440 82 l24 18 l-24 18z" fill="#C8611E"/><path d="M80 172 l-24 18 l24 18z" fill="#1F5FA8"/>'
      + txt(60, 60, '戻ってくる温かいヘリウム3', 26, DOWN, 'start', 700) + txt(60, 250, '出ていく冷たいヘリウム3', 26, BLUE, 'start', 700)
      + txt(260, 150, '熱を交換', 28, INK, 'middle', 700))
slide('heat-exchanger', '05 希釈冷凍機の原理', '熱交換器と、国産の希釈冷凍機',
      '<div class="row items-center" style="gap:40px; justify-content:center; width:1664px">'
      + '<div class="col" style="gap:20px; width:560px">' + svg(520, 290, hx, '戻ってくる温かいヘリウム3と、出ていく冷たい液がすれ違い、熱を交換する')
      + '<p class="text" style="font-size:28px; line-height:1.5">戻るヘリウム3はパルス管で約3 Kまで冷やされ、さらに冷たい液と熱を交換してから混合室へ入る。冷やす力は、ヘリウム3を回す速さで決まる</p></div>'
      + '<div class="col" style="gap:20px; width:1000px">'
      + card('日本でも(2025年4月)', 'アルバックなどが約10 mKの国産希釈冷凍機を作り、大阪大学へ設置', 'd1')
      + card('2025年7月', '主要な部品からソフトまで日本製の超伝導量子コンピュータが稼働(理化学研究所の発表)', 'd2') + '</div></div>',
      '出典: Bluefors解説、アルバック発表(2025年4月)、理化学研究所 発表(2025年7月28日)',
      '''Z: 戻ってくるヘリウムスリーは、パルス管で約3ケルビンまで冷やされ、さらに出ていく冷たい液と熱を交換してから混合室に入るのだ。
Z: 冷やす力は、ヘリウムスリーをどれだけ速く回せるかで決まるのだ。
M: 日本でも作っているの?
Z: アルバックなどが約10ミリケルビンの国産希釈冷凍機を作り、2025年4月に大阪大学へ設置したのだ。7月には、主要な部品からソフトまで日本製の超伝導量子コンピュータとして稼働を始めたのだ。''')

# ---------------------------------------------------------------- 6 冷やす力と配線の壁
cp = [('50 K段', 30, '30 W'), ('4 K段', 1.5, '1.5 W'), ('スチル(1.2 K)', 0.04, '40 mW'), ('コールドプレート(140 mK)', 200e-6, '200 µW'), ('混合室(20 mK)', 19e-6, '19 µW')]
rows = ''
for i, (n, w, lab) in enumerate(cp):
    L = (math.log10(w) + 5.5) * 150
    y = 14 + i * 92
    c = BLUE if i == 4 else (DOWN if i == 2 else BAR)
    rows += txt(0, y + 36, n, 26, INK, 'start', 700) + f'<rect x="400" y="{y}" width="{L}" height="52" rx="6" fill="{c}"/>' + txt(400 + L + 16, y + 38, lab, 32, INK, 'start', 700)
slide('cooling-power', '06 冷やす力と配線の壁', '下の段ほど、冷やす力が小さい',
      svg(1664, 480, rows, 'ある大型希釈冷凍機の例の、段ごとの冷却能力。50K段30ワット、4K段1.5ワット、スチル40ミリワット、コールドプレート200マイクロワット、混合室19マイクロワット。対数目盛り')
      + '<p class="note">ある大型機の1台の例(機種で異なります)。棒は対数目盛り。4 K段と混合室の差は約8万倍</p>',
      '出典: Krinner et al. 2019, arXiv:1806.07862(1台の例)。約8万倍は1.5 W ÷ 19 µW からの計算',
      '''M: 10ミリケルビンまで行けるなら、もう完璧じゃない?
Z: 問題は冷やす力なのだ。ある大型の希釈冷凍機の例では、4ケルビンの段は1.5ワット冷やせるのに、20ミリケルビンの混合室は19マイクロワットしかないのだ。
Z: およそ8万分の1なのだ。''')

slide('heat-pump', '06 冷やす力と配線の壁', '熱を汲み上げるポンプ',
      '<div class="row" style="gap:32px; width:1664px">'
      + card('冷凍機とは', '熱を、冷たい所から温かい所へ汲み上げるポンプ。温度差が大きいほど、たくさんの仕事が要る', 'd1', 'flex:1')
      + card('理想的な冷凍機でも', '<span class="num" style="font-size:34px">必要な仕事 ≧ 熱 ×(T高 − T低)÷ T低</span>', 'd2', 'flex:1') + '</div>'
      + '<div class="card-ink enter d3" style="padding:24px 40px; width:1664px; box-sizing:border-box"><p class="label" style="color:#A9B4C4">20 mKから室温(300 K)へ 1 µW を汲み出すと</p><p class="bignum" style="font-size:80px; color:#F2A93B">最低 約15 mW の仕事</p></div>',
      '1 µW × (300 − 0.02) ÷ 0.02 ≒ 15 mW(理想的な冷凍機の下限。台本の計算)',
      '''M: どうして、そんなに小さいの?
Z: 冷凍機は、熱を冷たい所から温かい所へ汲み上げるポンプなのだ。温度差が大きいほど、汲み上げにたくさんの仕事が要るのだ。
Z: 理想的な冷凍機でも、20ミリケルビンから室温へ1マイクロワットを汲み出すには、最低で約15ミリワットの仕事が要る計算なのだ。''')

wires = ''
for i in range(5):
    y = 40 + i * 90
    wires += f'<rect x="130" y="{y}" width="{520-i*70}" height="18" rx="4" fill="#E0B25A" stroke="#8A6A22" stroke-width="2"/>'
for dx in (300, 340, 380):
    wires += f'<path d="M{dx} 40 V400" stroke="#C8611E" stroke-width="5" fill="none"/>'
for i in range(1, 5):
    y = 40 + i * 90
    wires += f'<rect x="290" y="{y-8}" width="110" height="34" rx="6" fill="#111B2E"/>' + txt(420, y + 18, '熱を落とす', 24, DOWN, 'start', 700)
wires += txt(120, 30, '室温', 24, INK, 'end', 700)
slide('wiring-heat', '06 冷やす力と配線の壁', '配線は熱の通り道',
      '<div class="row items-center" style="gap:48px; justify-content:center; width:1664px">'
      + svg(780, 440, wires, '室温から各段を通って下りる配線の束。各段で熱を落とす')
      + '<div class="col" style="gap:20px; width:800px">' + card('信号の線', '室温から量子ビットまで、たくさん下りてくる。線は電気だけでなく熱も伝える', 'd1')
      + card('対策', '熱を伝えにくいステンレスや超伝導の細い線を使い、各段で熱を落としながら下ろす', 'd2')
      + card('増やすと', '量子ビットが増えるほど、線も入ってくる熱も増える', 'd3') + '</div></div>',
      '出典: Krinner et al. 2019, arXiv:1806.07862(配線の熱の落とし方)。図は模式図',
      '''Z: そこへ、量子ビットを動かす信号の線が、室温からたくさん下りてくるのだ。線は電気だけでなく熱も伝えてしまうのだ。
Z: だから、熱を伝えにくいステンレスや超伝導の細い線を使い、各段で熱を落としながら下ろすのだ。
M: 量子ビットが増えるほど線も増えて、入ってくる熱も増えるのね。''')

cells = ''.join(f'<rect x="{500+i*110}" y="150" width="96" height="120" rx="10" fill="#E8E4DB" stroke="#111B2E" stroke-width="4"/>' for i in range(3))
cells += ''.join(f'<path d="M{596+i*110} 210 H{610+i*110}" stroke="#C8611E" stroke-width="6"/>' for i in range(2))
slide('scale-up', '06 冷やす力と配線の壁', '増やすための工夫',
      '<div class="row" style="gap:32px; width:1664px">'
      + '<div class="card enter d1" style="flex:1; padding:28px 32px; gap:12px"><p class="label">2019年(スイス・チューリッヒ工科大学)</p><p class="bignum" style="font-size:64px">約50量子ビット</p><p class="text" style="font-size:30px">を14 mKで動かせる設計を示した(線の選び方と熱の落とし方の工夫)</p></div>'
      + '<div class="card enter d2" style="flex:1; padding:28px 32px; gap:12px"><p class="label">2026年8月(IBM)</p>'
      + svg(600, 150, '<g>' + ''.join(f'<rect x="{20+i*130}" y="20" width="110" height="110" rx="10" fill="#E8E4DB" stroke="#111B2E" stroke-width="4"/>' for i in range(4)) + ''.join(f'<path d="M{130+i*130} 75 H{150+i*130}" stroke="#C8611E" stroke-width="7"/>' for i in range(3)) + '</g>', '箱型のセルを横につなぐ図')
      + '<p class="text" style="font-size:28px">箱型の「セル」を横につなぐ方式。1セルは家庭用冷蔵庫の約3倍</p></div></div>'
      + '<div class="card-dash enter d3" style="width:1664px; padding:18px 32px"><p class="card-title">大きな冷凍機を1台作るより、つないで増やす発想</p></div>',
      '出典: Krinner et al. 2019, arXiv:1806.07862、IBM Quantum ブログ(2026年8月19日)',
      '''Z: スイスのチューリッヒ工科大学の研究では、線の選び方と熱の落とし方を工夫して、約50量子ビットを14ミリケルビンで動かせる設計を示したのだ。
Z: アイビーエムは2026年8月、冷凍機を箱型の「セル」にして横につなぐ方式を発表したのだ。1つのセルは家庭用冷蔵庫の約3倍の大きさなのだ。
M: 大きな冷凍機を1台作るより、つないで増やす発想ね。''')

# ---------------------------------------------------------------- 7 ヘリウム3と4
chain = ['三重水素(トリチウム)', '時間とともにヘリウム3に変わる', '米国の施設で回収', '政府が配分']
slide('he3-supply', '07 ヘリウム3とヘリウム4', 'ヘリウム3はどこから来るか',
      '<div class="chain" style="width:1664px; gap:16px">' + '<p class="lead b700 center" style="align-self:center">▶</p>'.join(
          f'<div class="card enter d{i}" style="flex:1; align-items:center; justify-content:center; padding:24px 20px"><p class="card-title" style="text-align:center">{t}</p></div>' for i, t in enumerate(chain)) + '</div>'
      + '<div class="card enter d4" style="width:1664px; box-sizing:border-box; padding:24px 32px; flex-direction:row; align-items:center; gap:32px"><p class="bignum" style="font-size:64px">2008年</p><p class="text">中性子を検出する装置の需要が増え、需要が年7万リットルに。政府が配分を管理するようになった</p></div>',
      '出典: 米エネルギー省 同位体プログラム「ヘリウム3の需給」(Supply and Demand of Helium-3)',
      '''M: その希釈冷凍機に使うヘリウムスリーって、どこで手に入るの?
Z: アメリカでは、核兵器に使う三重水素が時間とともにヘリウムスリーに変わったものを、サウスカロライナ州の施設で回収しているのだ。
Z: 中性子を検出する装置の需要が増えた2008年には、需要が年7万リットルまで膨らみ、政府が配分を管理するようになったのだ。''')

moon = ('<circle cx="560" cy="330" r="150" fill="#E8E4DB" stroke="#111B2E" stroke-width="5"/>'
        '<circle cx="520" cy="290" r="26" fill="#D3CDC1"/><circle cx="610" cy="360" r="34" fill="#D3CDC1"/><circle cx="500" cy="380" r="18" fill="#D3CDC1"/>'
        '<circle cx="70" cy="90" r="50" fill="#F2A93B"/>' + txt(70, 170, '太陽', 28, INK, 'middle', 700)
        + ''.join(f'<path d="M{140} {70+i*30} L{440+i*10} {200+i*28}" stroke="#C8611E" stroke-width="5" fill="none" stroke-dasharray="14 10"/>' for i in range(4))
        + txt(280, 70, '太陽風', 30, DOWN, 'start', 700) + txt(560, 540, '月面にヘリウム3がたまっている', 28, INK, 'middle', 700))
slide('moon-he3', '07 ヘリウム3とヘリウム4', '冷媒が月から来る?',
      '<div class="row items-center" style="gap:48px; justify-content:center; width:1664px">'
      + svg(760, 560, moon, '太陽から吹きつける太陽風が月面にヘリウム3を運ぶ')
      + '<div class="col" style="gap:20px; width:820px">' + card('2025年9月', '冷凍機メーカーのBlueforsが、月面のヘリウム3を狙う米国の新興企業Interluneと購入契約', 'd1')
      + '<div class="card enter d2" style="padding:24px 32px"><p class="label">契約の内容</p><p class="bignum" style="font-size:56px">2028〜2037年</p><p class="text" style="font-size:30px">年に最大1万リットルを買う</p></div></div></div>',
      '出典: Bluefors発表(2025年9月16日)。月面のヘリウム3は太陽風由来。契約の内容は発表のとおり',
      '''M: 冷凍機の材料が足りないなんて意外ね。
Z: そこで月なのだ。月面には、太陽風が運んできたヘリウムスリーがたまっているのだ。
Z: 冷凍機メーカーのブルーフォースは2025年9月、月面のヘリウムスリーを狙う米国の新興企業インターリューンと、2028年から2037年に年最大1万リットルを買う契約を結んだのだ。
M: 冷蔵庫の冷媒が月から来るかもしれないのね。''')

slide('he4-supply', '07 ヘリウム3とヘリウム4', 'ふつうのヘリウム4も大事',
      '<div class="chain" style="width:1664px; gap:12px">' + '<p class="lead b700 center" style="align-self:center">▶</p>'.join(
          f'<div class="card enter d{min(i,4)}" style="flex:1; align-items:center; justify-content:center; padding:20px 14px"><p class="card-title" style="text-align:center; font-size:28px">{t}</p></div>'
          for i, t in enumerate(['天然ガス田', 'ガス処理の副産物としてヘリウムを分離', '液化', '病院のMRI・研究・冷凍機'])) + '</div>'
      + '<div class="row" style="gap:32px; width:1664px">'
      + card('2026年3月(報道)', 'カタールの液化天然ガス施設が止まり、世界のヘリウム供給の約3分の1が失われたとされる', 'd3', 'flex:1')
      + card('日本(報道)', '液体ヘリウムの約7割が病院のMRIに使われていると報じられている', 'd4', 'flex:1') + '</div>',
      '出典: USGS 2026、EE Times Japan 2026-04-09、共同通信 2026-04-04(カタール・MRIの数字は報道)',
      '''Z: ふつうのヘリウムフォーも大事なのだ。希釈冷凍機の混合液にもヘリウムフォーが入っているのだ。
Z: ヘリウムは、天然ガスを処理するときの副産物として採れるのだ。報道によると、2026年3月にカタールの液化天然ガス施設が止まり、世界のヘリウム供給の約3分の1が失われたとされているのだ。
Z: 日本では、液体ヘリウムの約7割が病院のエムアールアイに使われていると報じられているのだ。
M: 量子コンピュータだけの問題じゃないのね。''')

# ---------------------------------------------------------------- 8 新しい道
def dip(cx, cy, up, r=22):
    d = -1 if up else 1
    return f'<path d="M{cx} {cy+d*(-r)*-1} V{cy-d*r}" stroke="#111B2E" stroke-width="6" fill="none"/><path d="M{cx-9} {cy-d*r+d*14} L{cx} {cy-d*r} L{cx+9} {cy-d*r+d*14}" fill="none" stroke="#111B2E" stroke-width="6"/>'
def dipoles(order):
    s = ''
    for i in range(6):
        import random as _r
        if order == 'random':
            up = [1, 0, 0, 1, 0, 1][i]; ang = [0, 40, -30, 70, -60, 20][i]
            s += f'<g transform="rotate({ang} {50+i*60} 70)">{dip(50+i*60, 70, up)}</g>'
        else:
            s += dip(50 + i * 60, 70, 1)
    return s
panels = [('①', '小さな磁石がばらばら', dipoles('random')), ('②', '強い磁場で向きがそろう(出た熱を逃がす)', dipoles('aligned')),
          ('③', '外との熱のつながりを切る', dipoles('aligned') + '<path d="M0 130 H420" stroke="#C8611E" stroke-width="5" stroke-dasharray="6 8"/><text x="210" y="125" font-size="24" fill="#A8441A" text-anchor="middle" font-family="Noto Sans JP">熱を通さない</text>'),
          ('④', '磁場を弱めると、ばらばらに戻りながら熱を奪って冷える', dipoles('random'))]
slide('adiabatic', '08 冷やし方の新しい道', '断熱消磁:磁石で冷やす',
      '<div class="grid-2" style="width:1664px; gap:24px">' + ''.join(
          f'<div class="card enter d{i}" style="padding:16px 24px; gap:4px"><p class="card-title">{n} {t}</p>{svg(400,150,s,"小さな磁石の向きを表す図")}</div>' for i, (n, t, s) in enumerate(panels)) + '</div>',
      '出典: 断熱消磁の一般的な原理(CORDIS: kiutra (C)ADRプロジェクトの解説と矛盾しない範囲の模式図)',
      '''M: ヘリウムスリーを使わずに冷やす方法はないの?
Z: 「断熱消磁」という方法があるのだ。磁石の性質をもつ塩に強い磁場をかけると、中の小さな磁石が向きをそろえるのだ。
Z: そのとき出た熱を逃がしてから、外とのつながりを切って磁場を弱めると、小さな磁石がばらばらに戻るときに熱を奪って冷えるのだ。''')

un = ''
for k in range(3):
    y = 30 + k * 110
    un += txt(0, y + 40, f'ユニット{"ABC"[k]}', 28, INK, 'start', 700)
    for j in range(6):
        on = (j + k) % 3 == 0
        un += f'<rect x="{200+j*140}" y="{y}" width="130" height="56" rx="8" fill="{BLUE if on else "#E8E4DB"}" stroke="#111B2E" stroke-width="2"/>'
        if on:
            un += txt(265 + j * 140, y + 38, '冷やす', 24, '#F4F2ED', 'middle', 700)
slide('continuous-adr', '08 冷やし方の新しい道', '連続で冷やす断熱消磁',
      '<div class="row items-center" style="gap:40px; justify-content:center; width:1664px">'
      + svg(1060, 360, un, '複数の断熱消磁ユニットが交代で冷やし、全体として温度が一定に保たれるイメージ')
      + '<div class="col" style="gap:20px; width:560px">' + card('弱点', '1回ごとに止まってしまう', 'd1') + card('工夫', '複数のユニットを交代で動かし、連続で冷やす。ドイツの企業kiutraが欧州の研究開発支援を受けて開発', 'd2')
      + card('主張', 'ヘリウム3を使う方式より、運転費を下げられる', 'd3') + '</div></div>',
      '出典: CORDIS「kiutra (C)ADR プロジェクト」(運転費についてはプロジェクト側の主張)。図はイメージ',
      '''Z: 1回ごとに止まってしまうのが弱点だったけど、複数のユニットを交代で動かして連続で冷やす装置を、ドイツの企業キウトラが欧州の研究開発支援を受けて開発したのだ。
Z: ヘリウムスリーを使う方式より運転費を下げられる、としているのだ。''')

slide('si-link', '08 冷やし方の新しい道', '前回のシリコン量子ビットにつながる話',
      '<div class="row items-center" style="gap:40px; justify-content:center; width:1664px">'
      + '<div class="card enter d1" style="width:600px; flex:none; padding:28px 32px; gap:12px"><p class="label">2020年(ニューサウスウェールズ大学など)</p><p class="bignum" style="font-size:72px">約1.5 K</p><p class="text" style="font-size:30px">でシリコンの量子ビット素子が動いた</p></div>'
      + '<div class="card enter d2" style="width:900px; flex:none; padding:28px 32px; gap:12px"><p class="label">冷やせる量(前の大型機の例)</p>'
      + '<div class="row items-center" style="gap:24px"><p class="card-title" style="width:300px; white-space:nowrap">スチル(1 K付近)</p><p class="bignum t-down" style="font-size:56px">40 mW</p></div>'
      + '<div class="row items-center" style="gap:24px"><p class="card-title" style="width:300px; white-space:nowrap">混合室(20 mK)</p><p class="bignum" style="font-size:56px">19 µW</p></div>'
      + '<p class="text" style="font-size:30px">1 K付近の方が約2000倍。制御回路を近くに置ける可能性</p></div></div>',
      '出典: Yang et al., Nature 2020(1.5 Kで動作)、Krinner et al. 2019(冷却能力の例)。2000倍は40 mW ÷ 19 µW からの計算',
      '''M: 前回のシリコンの量子ビットはどうなの?
Z: いい質問なのだ。2020年、オーストラリアのニューサウスウェールズ大学などのグループが、シリコンの量子ビットを約1.5ケルビンで動かしたのだ。
Z: 1ケルビン付近なら、ミリケルビンより桁違いに大きな冷やす力が使えるので、制御の回路をすぐそばに置ける可能性があるのだ。
M: さっきのグラフだと、1ケルビン付近のスチルは40ミリワットで、混合室の約2000倍ね。''')

# ---------------------------------------------------------------- 9 まとめ
def ic(n):
    return f'<p class="step-num" style="font-size:48px">{n}</p>'
S.append(('summary', '''<section id="summary" class="s-content" data-transition="fade">
<div class="head">
<p class="eyebrow">09 まとめ</p>
<h2 class="title">まとめ</h2>
</div>
<div class="body body-center" style="gap:24px">
<div class="card enter" style="flex-direction:row; align-items:center; gap:32px; padding:24px 40px">''' + ic(1) + '''<div class="col" style="gap:6px"><p class="card-title">段差を揺さぶりより十分大きくするため、10 mK前後まで冷やす</p><p class="small t-muted">熱の揺さぶり(kT)と量子ビットのエネルギー(hf)の比で決まる</p></div></div>
<div class="card enter d1" style="flex-direction:row; align-items:center; gap:32px; padding:24px 40px">''' + ic(2) + '''<div class="col" style="gap:6px"><p class="card-title">4 Kまでは気体の圧縮・膨張、その先はヘリウム3の溶け出しで冷やす</p><p class="small t-muted">パルス管冷凍機 → 希釈冷凍機</p></div></div>
<div class="card enter d2" style="flex-direction:row; align-items:center; gap:32px; padding:24px 40px">''' + ic(3) + '''<div class="col" style="gap:6px"><p class="card-title">最下段の冷やす力は数十µW。配線の熱とヘリウム3の確保が壁</p><p class="small t-muted">モジュール化・断熱消磁・高い温度で動く量子ビットが対策の方向</p></div></div>
</div>
<p class="footer">VOICEVOX:ずんだもん / VOICEVOX:四国めたん ・ 学習用の解説で、企業や製品を勧めるものではありません</p>
<aside>Z: まとめなのだ。1つ目、量子ビットの段差を熱の揺さぶりより十分大きくするために、10ミリケルビン前後まで冷やすのだ。
Z: 2つ目、4ケルビンまではガスの圧縮と膨張、その先はヘリウムスリーが薄い層へ溶け出すときの吸熱で冷やすのだ。
Z: 3つ目、一番下の冷やす力は数十マイクロワットしかなく、配線の熱とヘリウムスリーの確保が、量子ビットを増やすときの壁になっているのだ。
M: 冷蔵庫ひとつに、物理と資源の話が全部つまっていたのね。
Z: ご視聴ありがとうなのだ。</aside>
</section>
'''))

# ---------------------------------------------------------------- 書き出し
order = [sid for sid, _ in S]
assert len(order) == 31, len(order)
for sid, html in S:
    open(os.path.join(OUT, 'slides', sid + '.html'), 'w').write(html)
sections = {
    's1': ('前回からのつながり、今日の問い', 'cover'), 's2': ('温度のものさし', 'kelvin'), 's3': ('なぜ冷やすのか', 'stairs'),
    's4': ('ガスで冷やす 4K冷凍機', 'fridge-stages'), 's5': ('希釈冷凍機の原理', 'two-helium'), 's6': ('冷やす力と配線の壁', 'cooling-power'),
    's7': ('ヘリウム3とヘリウム4', 'he3-supply'), 's8': ('冷やし方の新しい道', 'adiabatic'), 's9': ('まとめ', 'summary')}
deck = {'v': 5, 'createdOnFiles': {'v': 1, 'at': '2026-12-12T00:00:00Z'}, 'lists': 'css', 'format': {'v': 1, 'shared': ['project/deck.css']},
        'title': '量子コンピュータを冷やす技術', 'cover': 'cover', 'order': order,
        'sections': {k: {'description': v[0], 'start': v[1]} for k, v in sections.items()},
        'faces': {'noto-sans-jp': {'family': 'Noto Sans JP', 'href': 'https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700&display=swap'},
                  'inter': {'family': 'Inter', 'href': 'https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap'}}, 'designSystems': []}
json.dump(deck, open(os.path.join(OUT, 'deck.json'), 'w'), ensure_ascii=False, indent=2)
print(len(order), 'slides')
