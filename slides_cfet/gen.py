#!/usr/bin/env python3
"""台本(Claude Doc「GAAからCFETへ:動画台本」)からスライドHTMLとdeck.jsonを作る。"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from slides_lib import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'project')
set_spoken([('Applied Materials', 'アプライドマテリアルズ'), ('KOKUSAI ELECTRIC', 'コクサイエレクトリック'), ('ASM International', 'エーエスエムインターナショナル'),
            ('Intel 18A', 'インテルじゅうはちエー'), ('Intel 3', 'インテルスリー'), ('Intel', 'インテル'), ('TSMC', 'ティーエスエムシー'), ('Rapidus', 'ラピダス'),
            ('FinFET', 'フィンフェット'), ('CFET', 'シーフェット'), ('GAA', 'ジーエーエー'), ('nMOS', 'エヌモス'), ('pMOS', 'ピーモス'), ('ALD', 'エーエルディー'),
            ('imec', 'アイメック'), ('PowerVia', 'パワービア'), ('IIM-1', 'アイアイエムワン'), ('N2', 'エヌツー'), ('A14', 'エーじゅうよん'), ('A10', 'エーじゅう'), ('A7', 'エーセブン'),
            ('A3', 'エースリー'), ('nとp', 'エヌとピー'), ('2nm', '2ナノメートル'), ('SiGe', 'シリコンゲルマニウム'), ('2,351億', '2351億'), ('2,800億', '2800億'),
            ('2兆4,435億', '2兆4435億'), ('6,249億', '6249億'), ('〜', 'から')])

# --- 断面図の部品(幅340・高さ300の枠に描く)
SI, GATE, OX = '#6F7F96', '#C8611E', '#F2A93B'
def planar(x=0, y=0):
    return (f'<g transform="translate({x},{y})"><rect x="0" y="190" width="300" height="90" fill="{SI}"/><rect x="70" y="150" width="160" height="40" rx="6" fill="{GATE}"/>'
            f'<rect x="0" y="185" width="70" height="12" fill="{OX}"/><rect x="230" y="185" width="70" height="12" fill="{OX}"/>' + txt(150, 140, 'ゲート(上の1面だけ)', 24, DOWN, 'middle', 700) + txt(150, 310, 'チャネルは上面だけ囲まれる', 24, INK, 'middle', 700) + '</g>')
def finfet(x=0, y=0):
    return (f'<g transform="translate({x},{y})"><rect x="0" y="230" width="300" height="50" fill="{SI}"/><rect x="115" y="90" width="70" height="150" rx="6" fill="{SI}"/>'
            f'<path d="M95 240 V70 H205 V240" fill="none" stroke="{GATE}" stroke-width="22" stroke-linejoin="round"/>' + txt(150, 50, '上と左右の3面', 24, DOWN, 'middle', 700) + txt(150, 310, 'フィン(薄い板)を立てる', 24, INK, 'middle', 700) + '</g>')
def gaa(x=0, y=0, n=3, label=True):
    s = f'<g transform="translate({x},{y})"><rect x="0" y="250" width="300" height="30" fill="{SI}"/>'
    for i in range(n):
        yy = 60 + i * 62
        s += f'<rect x="70" y="{yy}" width="160" height="26" rx="6" fill="{SI}"/><rect x="58" y="{yy-12}" width="184" height="50" rx="14" fill="none" stroke="{GATE}" stroke-width="10"/>'
    if label:
        s += txt(150, 32, '上下左右の4面', 24, DOWN, 'middle', 700) + txt(150, 310, 'ナノシートを横に寝かせて重ねる', 24, INK, 'middle', 700)
    return s + '</g>'
def cfet(x=0, y=0):
    s = f'<g transform="translate({x},{y})"><rect x="0" y="250" width="300" height="30" fill="{SI}"/>'
    for i, (c, lab) in enumerate([('#1F5FA8', 'p'), ('#C8611E', 'n')]):
        for k in range(2):
            yy = 60 + i * 110 + k * 46
            s += f'<rect x="70" y="{yy}" width="160" height="22" rx="5" fill="{SI}"/><rect x="60" y="{yy-8}" width="180" height="38" rx="12" fill="none" stroke="{c}" stroke-width="8"/>'
        s += txt(262, 100 + i * 110, lab + 'MOS', 24, c, 'start', 700)
    return s + txt(150, 32, 'nMOSの上にpMOSを積む', 24, INK, 'middle', 700) + '</g>'

# 1 表紙
cv = (planar(20, 0).replace('ゲート(上の1面だけ)', '').replace('チャネルは上面だけ囲まれる', '')
      + finfet(380, 0).replace('上と左右の3面', '').replace('フィン(薄い板)を立てる', '')
      + gaa(20, 340, 3, False) + cfet(380, 340).replace('nMOSの上にpMOSを積む', ''))
cv = cv.replace(INK, '#F4F2ED')
cover('GAAからCFETへ', 'トランジスタは<br>なぜ立体になるのか', '''M: 前に3Dの動画で、GAAとかCFETっていう形を見たわよね。
Z: 今回は、どうしてトランジスタがあんな形に変わってきたのか、その理由を説明するのだ。''', '数値の出典: 各スライド下部と概要欄(各社の発表・報道・決算資料)', cv.replace('<g transform="translate(20,0)">', '<g transform="translate(20,40)">').replace('<g transform="translate(380,0)">', '<g transform="translate(400,40)">'))

slide('questions', '01 今日の問い', '今日の3つの問い',
      '<div class="grid-3" style="width:1664px">' + ''.join(
          f'<div class="card enter d{i}" style="align-items:center; gap:16px"><p class="step-num" style="font-size:48px">{n}</p><p class="card-title-lg" style="text-align:center; font-size:38px">{t}</p></div>'
          for i, (n, t) in enumerate([(1, 'トランジスタは<br>何をしている?'), (2, 'なぜ形を<br>変える必要がある?'), (3, '作るのは<br>何が難しい?')])) + '</div>'
      + dash('ひとことで言うと、小さくしても電気が漏れないようにするため'),
      '学習用の解説です', '''M: 形が変わると、何がうれしいの?
Z: ひとことで言うと、小さくしても電気が漏れないようにするためなのだ。順に見ていくのだ。''')

# 2 基礎
fq = ('<rect x="40" y="200" width="620" height="60" rx="10" fill="#6F7F96"/>'
      '<rect x="260" y="130" width="180" height="70" rx="8" fill="#C8611E"/>' + txt(350, 175, 'ゲート', 30, '#F4F2ED', 'middle', 700) + txt(350, 105, 'ハンドル(電圧)', 26, DOWN, 'middle', 700)
      + txt(150, 300, 'ソース(入口)', 26, INK, 'middle', 700) + txt(560, 300, 'ドレイン(出口)', 26, INK, 'middle', 700)
      + '<rect x="240" y="200" width="220" height="14" fill="#F2A93B"/>' + txt(350, 345, 'チャネル(通り道)', 26, INK, 'middle', 700)
      + '<path d="M60 232 H640" stroke="#1F5FA8" stroke-width="6" stroke-dasharray="14 8"/>')
slide('faucet', '02 トランジスタの基礎', 'トランジスタは電気の蛇口',
      row(svg(700, 380, fq, 'ゲート(ハンドル)に電圧をかけると、ソースからドレインへ通るチャネルが開く図'),
          colw(860, card('開ける', 'ゲートに電圧をかけると、チャネルという通り道が開いて電流が流れる', 'd1'),
               card('閉じる', '電圧をなくすと閉じて止まる。この開け閉めで0と1を表す', 'd2')), gap=40),
      '図は模式図。原理は教科書的な内容', '''Z: トランジスタは電気の蛇口なのだ。ゲートという電極に電圧をかけると、チャネルという通り道が開いて電流が流れるのだ。
Z: 電圧をなくすと閉じて止まる。この開け閉めで0と1を表すのだ。''')

lk = ''
for i, (w, th) in enumerate([(300, 4), (200, 10), (110, 20)]):
    x0 = 40 + i * 240
    lk += f'<rect x="{x0}" y="170" width="{w*0.6:.0f}" height="30" fill="#C8611E"/><rect x="{x0-30}" y="200" width="{w*0.6+60:.0f}" height="70" fill="#6F7F96"/>' + \
          f'<path d="M{x0+w*0.3:.0f} 215 V300" stroke="#1F5FA8" stroke-width="{th}" opacity=".8"/>' + txt(x0 + w * 0.3, 335, ['大きい', '小さい', 'もっと小さい'][i], 24, INK, 'middle', 700)
lk += txt(380, 60, 'ゲートを短くするほど、閉じているのに漏れが増える', 26, DOWN, 'middle', 700)
slide('leakage', '02 トランジスタの基礎', '小さくすると漏れる',
      row(svg(780, 360, lk, '図。ゲートが短くなるにつれ、閉じているのに電流が漏れる矢印が太くなる'),
          colw(820, card('小さくすると', 'ゲートの下の通り道も短くなる', 'd1'),
               card('短チャネル効果', 'ゲートで閉めたつもりでも、ソースとドレインが近すぎて電流が漏れる', 'd2'),
               '<p class="note enter d3">閉めても水がぽたぽた漏れる蛇口みたい</p>'), gap=28),
      '図は模式図。原理は教科書的な内容', '''Z: たくさん詰め込むためにトランジスタを小さくすると、ゲートの下の通り道も短くなるのだ。
Z: すると、ゲートで閉めたつもりでも、ソースとドレインが近すぎて電流が漏れてしまうのだ。これを短チャネル効果と呼ぶのだ。
M: 閉めても水がぽたぽた漏れる蛇口みたいね。''')

sr = ('<g><rect x="40" y="170" width="260" height="110" fill="#6F7F96"/><rect x="40" y="140" width="260" height="30" fill="#C8611E"/>' + txt(170, 110, '上から1面だけ押さえる', 26, INK, 'middle', 700) + '</g>'
      + '<g transform="translate(380,0)"><rect x="40" y="170" width="260" height="110" fill="#E8E4DB" stroke="#111B2E" stroke-width="2"/><rect x="100" y="190" width="140" height="70" fill="#6F7F96"/>'
      '<rect x="88" y="178" width="164" height="94" rx="16" fill="none" stroke="#C8611E" stroke-width="12"/>' + txt(170, 110, 'まわりから囲んで押さえる', 26, INK, 'middle', 700) + '</g>')
slide('surround', '02 トランジスタの基礎', '解決策は「囲む」',
      row(svg(740, 330, sr, '通り道を上から1面だけ押さえる図と、まわりから囲んで押さえる図の比較'),
          colw(860, card('漏れを止めるには', 'ゲートで通り道をしっかり囲む。囲む面が多いほど、ゲートが通り道の状態を強く決められる', 'd1'),
               card('形の歴史は', '「どれだけ囲むか」の歴史', 'd2')), gap=40),
      '図は模式図。原理は教科書的な内容', '''Z: 漏れを止めるには、ゲートで通り道をしっかり囲めばいいのだ。囲む面が多いほど、通り道の状態をゲートが強く決められるのだ。
Z: トランジスタの形の歴史は、この「どれだけ囲むか」の歴史なのだ。''')

# 3 平面→FinFET
slide('planar', '03 平面からFinFETへ', '平面型は1面だけ',
      row(svg(380, 330, planar(40, 0), '平面型トランジスタの断面。ゲートはチャネルの上面だけに接している'),
          colw(1000, card('平面型', 'ゲートは通り道の上の面にしか触れていない', 'd1'),
               card('小さくなるほど', '下のほうの電流を、ゲートが押さえきれなくなった', 'd2')), gap=40),
      '図は模式図', '''Z: 昔の平面型では、ゲートは通り道の上の面にしか触れていなかったのだ。
Z: 小さくなるほど、下のほうの電流をゲートが押さえきれなくなったのだ。''')

slide('finfet', '03 平面からFinFETへ', 'FinFETは3面',
      row(svg(380, 330, finfet(40, 0), 'フィンのように立てた薄い板を、ゲートが上と左右の3面からまたぐ図'),
          colw(1000, big('2011年', 'Intelが導入', '通り道を薄い板(フィン)のように立て、ゲートで上と左右の3面からまたぐ', 'd1', '', 64),
               '<p class="note enter d2">魚のひれ(フィン)の形だからFinFET。ここから10年以上、この形が主役だった</p>'), gap=40),
      '出典: Intel 18A テクノロジー・ブリーフ(FinFET導入2011年)。図は模式図', '''Z: そこで、通り道を薄い板のように立てて、ゲートで上と左右の3面からまたぐ形にしたのがフィンフェットなのだ。インテルが2011年に導入したのだ。
M: 魚のひれ、フィンの形だからフィンフェットなのね。
Z: そうなのだ。ここから10年以上、この形が主役だったのだ。''')

# 4 GAA
slide('gaa', '04 GAA', 'GAAは4面すべて',
      row(svg(380, 330, gaa(40, 0), '薄い板を横に寝かせて3枚重ね、それぞれをゲートが上下左右の4面から包む断面図'),
          colw(1000, card('FinFETでも', '板の下側は囲めていない', 'd1'),
               card('ゲート・オール・アラウンド(GAA)', '薄い板(ナノシート)を横に寝かせて何枚も重ね、1枚ずつ上下左右の4面をゲートで包む', 'd2'),
               '<p class="note enter d3">完全に囲んでしまう</p>'), gap=40),
      '図は模式図。原理は教科書的な内容', '''Z: フィンフェットでも板の下側は囲めていなかったのだ。そこで、薄い板を横に寝かせて何枚も重ね、1枚ずつ上下左右の4面をゲートで包むのが、ゲート・オール・アラウンド、ジーエーエーなのだ。
M: 完全に囲んじゃうのね。''')

wd = ('<rect x="40" y="90" width="300" height="34" rx="8" fill="#6F7F96"/><rect x="40" y="140" width="300" height="34" rx="8" fill="#6F7F96"/>' + txt(190, 70, '幅が広い = たくさん流せる', 26, INK, 'middle', 700)
      + '<rect x="440" y="90" width="120" height="34" rx="8" fill="#6F7F96"/><rect x="440" y="140" width="120" height="34" rx="8" fill="#6F7F96"/>' + txt(500, 70, '幅が狭い = 省電力', 26, INK, 'middle', 700)
      + txt(190, 250, '(上から見た板の幅)', 24, '#6F7F96', 'middle'))
slide('width', '04 GAA', '板の幅を変えられる',
      row(svg(620, 280, wd, '幅の広いナノシートと狭いナノシートの比較。広いとたくさん流せ、狭いと省電力'),
          colw(980, card('FinFET', '流せる電流を増やすには、フィンの本数を増やすしかなかった', 'd1'),
               card('GAA', '板の幅を変えられるので、速さ重視の部分と省電力重視の部分を作り分けやすい', 'd2')), gap=40),
      '図は模式図。原理は教科書的な内容', '''Z: フィンフェットでは、流せる電流を増やすにはフィンの本数を増やすしかなかったのだ。
Z: ジーエーエーでは板の幅を変えられるので、速さ重視の部分と省電力重視の部分を作り分けやすいのだ。''')

stk = ''
for i in range(6):
    stk += f'<rect x="40" y="{60+i*46}" width="300" height="38" rx="6" fill="{"#6F7F96" if i%2==0 else "#F2A93B"}"/>' + txt(190, 87 + i * 46, 'シリコン(Si)' if i % 2 == 0 else 'シリコンゲルマニウム(SiGe)', 24, '#F4F2ED' if i % 2 == 0 else INK, 'middle', 700)
slide('stack', '04 GAA', 'どうやって宙に浮いた板を作る?',
      row(svg(380, 360, stk, 'シリコンとシリコンゲルマニウムを交互に何層も積んだ層のイラスト'),
          colw(1000, card('宙に浮いた板を、何枚も重ねるには?', '最初に、シリコンとシリコンゲルマニウムを交互に何層も積む', 'd1'), '<p class="note enter d2">ここまでは普通の重ね塗り</p>'), gap=40),
      '図は模式図。原理は教科書的な内容', '''M: でも、宙に浮いた板を何枚も重ねるなんて、どうやって作るの?
Z: 最初に、シリコンとシリコンゲルマニウムを交互に何層も積むのだ。ここまでは普通の重ね塗りなのだ。''')

rl = ''
for i in range(3):
    rl += f'<rect x="60" y="{80+i*70}" width="260" height="30" rx="6" fill="#6F7F96"/>'
rl += '<rect x="30" y="60" width="30" height="230" fill="#E8E4DB"/><rect x="320" y="60" width="30" height="230" fill="#E8E4DB"/>' + txt(190, 40, 'SiGeだけ溶かして抜く', 26, INK, 'middle', 700)
rl += '<path d="M390 170 H470" stroke="#111B2E" stroke-width="5"/><path d="M455 152 L475 170 L455 188" fill="none" stroke="#111B2E" stroke-width="5"/>'
rl += '<g transform="translate(450,0)"><rect x="60" y="80" width="260" height="30" rx="6" fill="#6F7F96"/><rect x="60" y="150" width="260" height="30" rx="6" fill="#6F7F96"/><rect x="60" y="220" width="260" height="30" rx="6" fill="#6F7F96"/>' \
      '<rect x="40" y="62" width="300" height="66" rx="16" fill="none" stroke="#C8611E" stroke-width="8"/><rect x="40" y="132" width="300" height="66" rx="16" fill="none" stroke="#C8611E" stroke-width="8"/><rect x="40" y="202" width="300" height="66" rx="16" fill="none" stroke="#C8611E" stroke-width="8"/>' + txt(190, 40, 'すき間にゲート材料を入れる', 26, DOWN, 'middle', 700) + '</g>'
slide('release', '04 GAA', '間の層だけを溶かす',
      row(svg(840, 320, rl, 'SiGe層だけを抜き取るとSiの板が橋のように残り、そのすき間にゲート材料を入れる図'),
          colw(800, card('次に', 'シリコンゲルマニウムだけを溶かす薬品やガスで、間の層を抜き取る。シリコンの板だけが橋のように残る', 'd1'),
               card('最後に', 'できたすき間の奥までゲートの材料を均一に入れる。ここがとても難しい', 'd2')), gap=32),
      '図は模式図。原理は教科書的な内容', '''Z: 次に、シリコンゲルマニウムだけを溶かす薬品やガスで、間の層を抜き取るのだ。するとシリコンの板だけが橋のように残るのだ。
Z: 最後に、できたすき間の奥までゲートの材料を均一に入れるのだ。この「すき間の奥まで均一に」がとても難しいのだ。''')

# 5 ALD
steps = [('①', 'ガスAを流す', '表面に1層だけくっつく'), ('②', '余分を流し出す', ''), ('③', 'ガスBを流す', 'Aと反応して膜になる'), ('④', '余分を流し出す', '')]
slide('ald', '05 原子1層ずつ積む', 'ALDの4ステップ',
      '<div class="grid-3" style="width:1664px; grid-template-columns:repeat(4,1fr)">' + ''.join(
          f'<div class="card enter d{i}" style="align-items:center; gap:10px"><p class="step-num" style="font-size:44px">{a}</p><p class="card-title" style="text-align:center; font-size:32px">{b}</p><p class="text" style="font-size:26px; text-align:center">{c}</p></div>'
          for i, (a, b, c) in enumerate(steps)) + '</div>'
      + dash('くり返すたびに、原子1層ぶんずつ膜が育つ(表面が埋まったら自然に止まる)'),
      '出典: ALD(原子層堆積)の説明は教科書的な内容。図は模式図', '''Z: そこで使うのが、エーエルディー、原子層堆積という方法なのだ。原料ガスを流すと、表面が埋まったところで自然に止まり、1層だけくっつくのだ。
Z: 余分を流し出して、別のガスで反応させて、また流し出す。この4ステップをくり返すたびに、原子1層ぶんずつ膜が育つのだ。
M: 表面が埋まったら勝手に止まるから、奥まで同じ厚さになるのね。''')

ct = ('<g><rect x="30" y="40" width="300" height="260" rx="8" fill="#E8E4DB"/><rect x="130" y="40" width="100" height="200" fill="#F4F2ED" stroke="#111B2E" stroke-width="3"/><rect x="140" y="50" width="80" height="20" fill="#A9B4C4"/>'
      '<rect x="145" y="70" width="70" height="165" fill="#6F7F96"/>' + txt(180, 330, 'バリア層+金属', 24, INK, 'middle', 700) + txt(180, 25, '従来', 24, INK, 'middle', 700) + '</g>'
      '<g transform="translate(380,0)"><rect x="30" y="40" width="300" height="260" rx="8" fill="#E8E4DB"/><rect x="130" y="40" width="100" height="200" fill="#F4F2ED" stroke="#111B2E" stroke-width="3"/>'
      '<rect x="140" y="50" width="80" height="185" fill="#1F5FA8"/>' + txt(180, 330, 'モリブデンを直接', 24, BLUE, 'middle', 700) + txt(180, 25, 'ALDで埋める', 24, BLUE, 'middle', 700) + '</g>')
slide('contact', '05 原子1層ずつ積む', '接点の材料も変わる',
      row(svg(740, 350, ct, '配線とトランジスタをつなぐ小さな穴(コンタクト)。従来のバリア層と金属、モリブデンを直接埋める図の比較'),
          colw(860, card('小さくなると', '配線とつなぐ小さな穴も細くなり、電気が通りにくくなる', 'd1'),
               big('Applied Materials(装置メーカーの説明)', '抵抗 10〜15%低減', 'モリブデンをALDで埋める装置で、接点の抵抗を下げられる', 'd2', '', 56)), gap=32),
      '出典: MONOist(Applied MaterialsのGAA向け装置)。数値は装置メーカー自身の説明。図は模式図', '''Z: トランジスタが小さくなると、配線とつなぐ小さな穴も細くなって、電気が通りにくくなるのだ。
Z: アプライドマテリアルズは、モリブデンをエーエルディーで埋める装置で接点の抵抗を10から15パーセント下げられると説明しているのだ。''')

slide('ald-claim', '05 原子1層ずつ積む', '装置メーカーの見立て',
      row(big('密度', '約20%向上', 'GAAはFinFETに比べて(装置メーカーの説明)', 'd1', 'flex:1', 72), big('電力効率', '約30%向上', 'GAAはFinFETに比べて(装置メーカーの説明)', 'd2', 'flex:1', 72), gap=40)
      + '<p class="note">装置メーカー自身の説明なので、少し割り引いて聞く</p>',
      '出典: MONOist(Applied MaterialsのGAA向け装置)。装置メーカー自身の説明', '''Z: 同じ会社は、ジーエーエーはフィンフェットに比べて密度が約20パーセント、電力効率が約30パーセントよくなると説明しているのだ。
M: 装置メーカー自身の説明だから、少し割り引いて聞いたほうがいいわね。''')

# 6 裏面電源
pc = ''
for i, c in enumerate(['#A9B4C4', '#D3CDC1', '#A9B4C4', '#D3CDC1']):
    pc += f'<rect x="40" y="{60+i*38}" width="640" height="26" rx="5" fill="{c}"/>'
pc += '<rect x="40" y="230" width="640" height="40" rx="6" fill="#6F7F96"/>' + txt(360, 258, 'トランジスタ', 26, '#F4F2ED', 'middle', 700) + txt(360, 40, '信号と電源の配線が何層も重なる(表側)', 24, INK, 'middle', 700)
pc += '<path d="M700 70 V225" stroke="#C8611E" stroke-width="10"/>' + txt(690, 320, '電源の通り道が長いと、途中で電圧が下がる', 24, DOWN, 'end', 700)
slide('power-congest', '06 裏面電源', '電源の配線が混雑する',
      row(svg(740, 340, pc, 'トランジスタの上に信号と電源の配線が何層も重なり、電源の通り道で電圧が下がる断面図(模式図)'),
          colw(860, card('チップの表側は', '信号を送る配線と、電気を届ける電源の配線が何層も重なっている', 'd1'),
               card('電源の配線が長く細いと', '途中で電圧が下がる。ホースが長いと先の水の勢いが弱くなるのと同じ', 'd2')), gap=32),
      '図は模式図。原理は教科書的な内容', '''Z: トランジスタの上には、信号を送る配線と電気を届ける電源の配線が、何層も重なっているのだ。
Z: 電源の配線が長く細くなると、途中で電圧が下がってしまうのだ。ホースが長いと先の水の勢いが弱くなるのと同じなのだ。''')

bs = ('<rect x="40" y="130" width="640" height="40" rx="6" fill="#6F7F96"/>' + txt(360, 158, 'トランジスタ', 26, '#F4F2ED', 'middle', 700)
      + ''.join(f'<rect x="40" y="{60-i*0}" width="640" height="24" rx="5" fill="#A9B4C4"/>' for i in range(1)) + txt(360, 45, '表: 信号の配線だけ', 26, BLUE, 'middle', 700)
      + '<rect x="40" y="190" width="640" height="30" rx="5" fill="#C8611E"/>' + txt(360, 255, '裏: 電源の配線を回す', 26, DOWN, 'middle', 700))
slide('backside', '06 裏面電源', '裏から電気を届ける',
      row(svg(740, 290, bs, '電源の配線だけをチップの裏側に移した図'),
          colw(860, card('裏面電源', '電源の配線だけをチップの裏側に回す。表は信号、裏は電源で、すみ分ける', 'd1'),
               big('Intel PowerVia(Intelの説明)', '電圧降下 約10分の1', '最も悪いときの電圧の落ち込み', 'd2', '', 56)), gap=32),
      '出典: Intel 18A テクノロジー・ブリーフ(PowerViaで最悪時の電圧降下約10分の1)。図は模式図', '''Z: そこで、電源の配線だけをチップの裏側に回すのが裏面電源なのだ。
Z: インテルは、パワービアという裏面電源で、最も悪いときの電圧の落ち込みを約10分の1にできたと説明しているのだ。
M: 表は信号、裏は電源で、すみ分けるのね。''')

# 7 各社
def tl(items, w=1664):
    n = len(items); s = f'<path d="M60 150 H{w-60}" stroke="#111B2E" stroke-width="6"/>'
    for i, (y, a, b) in enumerate(items):
        x = 60 + (w - 120) * (i / (n - 1) if n > 1 else 0.5)
        anchor = 'start' if i == 0 else ('end' if i == n - 1 else 'middle')
        s += f'<circle cx="{x}" cy="150" r="16" fill="#C8611E"/>' + txt(x, 100, y, 40, INK, anchor, 700) + txt(x, 205, a, 28, INK, anchor, 700) + txt(x, 245, b, 24, '#6F7F96', anchor)
    return s
slide('tsmc', '07 各社の現状', 'TSMC',
      svg(1664, 300, tl([('2025年10〜12月期', 'N2(2nm世代・GAA)', '量産開始と発表')]), 'TSMCのN2が2025年10〜12月期に量産開始のタイムライン') + dash('台湾のTSMC: GAAを使ったN2という世代'),
      '出典: TechSpot(TSMCの2nm(N2)が量産入り)。報道による(TSMCの発表資料そのものは未確認)', '''Z: 台湾のティーエスエムシーは、ジーエーエーを使ったエヌツーという世代を、2025年10から12月期に量産開始したと発表しているのだ。''')

slide('intel', '07 各社の現状', 'Intel 18A',
      row(big('Intel 3と比べて', '性能/電力 18%向上', '同じ電力での性能', 'd1', 'flex:1', 56), big('Intel 3と比べて', '密度 1.3倍', 'GAAと裏面電源を両方使う(Intelの説明)', 'd2', 'flex:1', 56), gap=40)
      + dash('歩留まり(良品の割合)が業界水準に届くのは2027年になるという報道もある'),
      '出典: Intel 18A テクノロジー・ブリーフ、Tom\'s Hardware(Intel 18Aの歩留まり)。歩留まりは報道', '''Z: インテルの18エーは、ジーエーエーと裏面電源を両方使っているのだ。前の世代のインテルスリーと比べて、同じ電力での性能が18パーセント、密度が1.3倍になると説明しているのだ。
Z: ただ、良品の割合、歩留まりが業界水準に届くのは2027年になるという報道もあるのだ。''')

slide('rapidus', '07 各社の現状', 'Rapidus',
      svg(1664, 300, tl([('2025年4月', 'パイロットライン', '立ち上げ開始(北海道千歳市)'), ('2025年7月', 'GAAトランジスタ', '動作確認に成功'), ('2027年度後半', '2nm世代の量産開始', '予定')]), 'Rapidusの2025年4月パイロットライン、2025年7月GAA動作確認、2027年度後半に量産予定のタイムライン')
      + '<p class="note">日本でも最先端の形に挑戦している</p>',
      '出典: EE Times Japan(2026年10月20日)', '''Z: 日本のラピダスは、北海道千歳市で2025年4月にパイロットラインを立ち上げ始め、7月にジーエーエートランジスタの動作確認に成功したのだ。
Z: 2ナノメートル世代の量産開始は2027年度後半の予定なのだ。
M: 日本でも最先端の形に挑戦しているのね。''')

# 8 CFET
slide('cfet', '08 CFET', 'nとpを縦に積む',
      row(svg(380, 330, gaa(40, 0, 2, False) + txt(190, 310, 'GAA: 横に並ぶ', 24, INK, 'middle', 700), 'GAAではnMOSとpMOSが横に並ぶ(模式図)'),
          svg(380, 330, cfet(40, 0) + txt(190, 310, 'CFET: 縦に積む', 24, BLUE, 'middle', 700), 'CFETではnMOSの上にpMOSを重ねる'),
          colw(780, card('論理回路は', 'nMOSとpMOSという2種類のトランジスタを組にして作る', 'd1'), card('CFET', '2つを縦に積む。同じ床面積で、より多く詰め込める(床面積が約半分)', 'd2')), gap=28)
      + '<p class="note">マンションみたいに上に積む</p>',
      '出典: CFETの構造は教科書的な内容。図は模式図', '''Z: 論理回路は、エヌモスとピーモスという2種類のトランジスタを組にして作るのだ。ジーエーエーではこの2つが横に並んでいるのだ。
Z: シーフェットは、この2つを縦に積み重ねる形なのだ。同じ床面積で、より多く詰め込めるのだ。
M: マンションみたいに上に積むのね。''')

slide('roadmap', '08 CFET', 'いつ来るのか、と世代名の注意',
      svg(1664, 300, tl([('A14', '2028年', ''), ('A10', '2030〜31年', ''), ('A7', '2033年ごろ', 'CFETが使われ始める'), ('A3', '2038年ごろ', '')]), 'imecのロードマップ。A14は2028年、A10は2030〜31年、A7は2033年ごろでCFET、A3は2038年ごろ')
      + dash('「2nm」「A7」などの数字は、実際の寸法ではない。世代を区別する呼び名'),
      '出典: Tom\'s Hardware(imecの2026年ロードマップ)。研究機関の見通しで、各社の実際の量産時期とは異なる可能性', '''Z: ベルギーの研究機関アイメックのロードマップでは、シーフェットが使われ始めるのは2033年ごろのエーセブン世代とされているのだ。
Z: 注意してほしいのは、「2ナノメートル」や「エーセブン」という名前は、どこかの寸法が本当にその長さという意味ではないことなのだ。世代を区別するための呼び名なのだ。
M: 数字が小さいほど新しい、くらいに受け取ればいいのね。''')

# 9 関連企業
slide('equipment', '09 関連企業', '成膜の装置',
      '<div class="grid-3" style="width:1664px; grid-template-columns:repeat(2,1fr)">'
      + f'<div class="card enter d1" style="gap:6px"><p class="label">KOKUSAI ELECTRIC(2026年3月期)</p><p class="bignum" style="font-size:46px">売上2,351億円</p><p class="text" style="font-size:28px">営業利益418億円。今期は売上2,800億円、営業利益545億円を見込む。GAA向けの成膜工程で採用を得たと説明</p></div>'
      + f'<div class="card enter d2" style="gap:6px"><p class="label">東京エレクトロン(2026年3月期)</p><p class="bignum" style="font-size:46px">売上2兆4,435億円</p><p class="text" style="font-size:28px">前期並み。営業利益は6,249億円で10%ほど減った</p></div>'
      + f'<div class="card enter d3" style="gap:6px"><p class="label">ASM International</p><p class="card-title" style="font-size:36px">ALDの大手</p><p class="text" style="font-size:28px">(数字は使いません)</p></div>'
      + f'<div class="card enter d4" style="gap:6px"><p class="label">Applied Materials</p><p class="card-title" style="font-size:36px">GAA向けの装置群</p><p class="text" style="font-size:28px">(数字は使いません)</p></div></div>'
      + '<p class="note">GAAで成膜の工程が増えると、成膜装置のメーカーに追い風</p>',
      '出典: KOKUSAI ELECTRIC決算資料、東京エレクトロン決算(共同通信)、ASM決算。投資の推奨ではありません', '''Z: ジーエーエーで成膜の工程が増えると、成膜装置のメーカーに追い風になるのだ。
Z: コクサイエレクトリックは、2026年3月期の売上が2351億円、営業利益が418億円で、今期は売上2800億円、営業利益545億円を見込んでいるのだ。
Z: 同社は、ジーエーエー向けの成膜工程で採用を得たとも説明しているのだ。
Z: 東京エレクトロンは、2026年3月期の売上が2兆4435億円で前期並み、営業利益は6249億円で10パーセントほど減ったのだ。''')

vial = ('<rect x="280" y="100" width="140" height="200" rx="20" fill="#E8E4DB" stroke="#111B2E" stroke-width="4"/><rect x="310" y="60" width="80" height="50" rx="8" fill="#6F7F96"/>'
        '<rect x="290" y="190" width="120" height="100" rx="14" fill="#F2A93B"/>' + txt(350, 250, '前駆体', 30, INK, 'middle', 700) + txt(350, 340, 'ALDの原料ガスのもと', 26, INK, 'middle', 700))
slide('materials', '09 関連企業', '材料',
      row(svg(700, 370, vial, 'ALDの原料(前駆体)の小瓶のイラスト'),
          colw(900, card('前駆体', 'ALDで使う原料ガスのもと。この材料のメーカーも関わる', 'd1'),
               big('トリケミカル研究所(2026年1月期)', '売上 238億円', '26%増。営業利益は59億円で12%増', 'd2', '', 56),
               '<p class="note enter d3">装置だけでなく、材料にもつながっている</p>'), gap=32),
      '出典: トリケミカル研究所 決算短信。投資の推奨ではありません。図は模式図', '''Z: エーエルディーで使う原料ガスのもと、前駆体と呼ばれる材料のメーカーも関わるのだ。
Z: トリケミカル研究所は、2026年1月期の売上が238億円で26パーセント増え、営業利益は59億円で12パーセント増えたのだ。
M: 装置だけでなく、材料にもつながっているのね。''')

# 10 まとめ
slide('summary', '10 まとめ', '3つの要点',
      '<div class="grid-3" style="width:1664px">' + ''.join(
          f'<div class="card enter d{i}" style="gap:12px"><p class="step-num" style="font-size:48px">{n}</p><p class="text" style="font-size:32px; line-height:1.5">{t}</p></div>'
          for i, (n, t) in enumerate([(1, 'トランジスタは小さくすると電気が漏れる。ゲートで囲む面を1面→3面→4面と増やしてきた'),
                                      (2, 'GAAは「積んで抜いて埋める」作り方。原子1層ずつ膜を積むALDや裏面電源が欠かせない'),
                                      (3, '次はnとpを縦に積むCFET。2033年ごろからとみられている')])) + '</div>',
      '学習用の解説です。特定の銘柄の売買をすすめるものではありません。音声: VOICEVOX:ずんだもん / VOICEVOX:四国めたん',
      '''Z: まとめなのだ。1つ目、トランジスタは小さくすると電気が漏れるので、ゲートで囲む面を1面、3面、4面と増やしてきたのだ。
Z: 2つ目、ジーエーエーは積んで抜いて埋めるという作り方で、原子1層ずつ膜を積むエーエルディーや裏面電源が欠かせないのだ。
Z: 3つ目、次はエヌとピーを縦に積むシーフェットで、2033年ごろからとみられているのだ。ご視聴ありがとうなのだ。
M: 次は、こういう工場を支えるガスの話もしてみたいわね。''')

write(OUT, 'GAAからCFETへ', {
    's1': ('今日の問い', 'cover'), 's2': ('トランジスタは電気の蛇口', 'faucet'), 's3': ('平面からFinFETへ', 'planar'), 's4': ('GAA:4面で囲む', 'gaa'),
    's5': ('原子1層ずつ積むALD', 'ald'), 's6': ('裏面電源', 'power-congest'), 's7': ('各社の現状', 'tsmc'), 's8': ('CFET:縦に積む', 'cfet'),
    's9': ('関連企業', 'equipment'), 's10': ('まとめ', 'summary')}, 24)
