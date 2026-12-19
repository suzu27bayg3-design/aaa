#!/usr/bin/env python3
"""High-NA EUV 改訂版台本(34枚)からスライドHTMLとdeck.jsonを作る。図はすべて自作。
流用スライドは、12月15日版(slides_euv/gen.py)のスライド本体を取り込み、見出し・出典・ナレーションだけを台本に合わせて差し替える。"""
import sys, os, math, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import slides_lib as L

# --- 旧版を「記録だけ」で走らせて、部品とスライド本体を取り出す ---
cap = {}
_slide, _write, _cover = L.slide, L.write, L.cover
L.slide = lambda sid, eb, title, body, footer, aside, cls='s-content': cap.__setitem__(sid, dict(eb=eb, title=title, body=body, footer=footer, aside=aside))
L.write = lambda *a, **k: None
L.cover = lambda *a, **k: None
L.S.clear()
ns = runpy.run_path(os.path.join(HERE, '..', 'slides_euv', 'gen.py'))
L.slide, L.write, L.cover = _slide, _write, _cover
L.S.clear()
L.set_spoken([])

pill, c2, colcard, arrow, grid3, tcard, svg, dash, big = (ns[k] for k in ('pill', 'c2', 'colcard', 'arrow', 'grid3', 'tcard', 'svg', 'dash', 'big'))
txt, row, colw, W, INK, BLUE, DOWN = L.txt, L.row, L.colw, L.W, L.INK, L.BLUE, L.DOWN
OUT = os.path.join(HERE, 'project')
GRAYT = '#4A5A73'
EQ = []   # 式のスライド(話速0.85倍・2秒止める)

def S(sid, eb, title, body, footer, aside, eq=False):
    if eq:
        EQ.append(sid)
    L.slide(sid, eb, title, body, footer, aside)

def reuse(sid, new_id, eb, title, footer, aside, edit=None, eq=False):
    o = cap[sid]; body = o['body']
    if edit:
        for a, b in edit:
            assert a in body, a
            body = body.replace(a, b)
    S(new_id, eb, title, body, footer, aside, eq)

C1, C2, C3, C4, C5, C6, C7 = ('01 導入', '02 なぜ細かく描けなくなるか', '03 支配する式', '04 光と鏡と機械の精度', '05 制約とトレードオフ', '06 2026年の動向', '07 まとめ')
def eqcard(lines, size=64, cls='d1', style=''):
    return f'<div class="card enter {cls}" style="padding:28px 40px; gap:10px; {style}">' + ''.join(f'<p class="bignum" style="font-size:{size}px; letter-spacing:0">{t}</p>' for t in lines) + '</div>'
def tag(t, col='#1F5FA8'):
    return f'<span style="display:inline-block; align-self:flex-start; padding:2px 14px; border-radius:999px; background:{col}; color:#fff; font-size:26px; font-weight:700">{t}</span>'

# ===== 01 導入 =====
L.S.append(('cover', f'''<section id="cover" class="s-dark" data-transition="fade" style="justify-content:center; gap:40px">
<p class="eyebrow enter">解説・2026年12月時点</p>
<h1 class="display enter d1">High-NA EUV露光</h1>
<div class="row enter d2" style="gap:40px; width:1664px">
<div class="card" style="flex:1; background:#1A2840; border-color:#2A3B57; min-height:300px; justify-content:center"><p class="label" style="color:#A9B4C4; font-size:30px">1回の露光で描ける形</p><p class="bignum" style="font-size:110px; color:#F4F2ED">1.7倍小さい</p></div>
<div class="card" style="flex:1; background:#1A2840; border-color:#2A3B57; min-height:300px; justify-content:center"><p class="label" style="color:#A9B4C4; font-size:30px">トランジスタの密度</p><p class="bignum" style="font-size:110px; color:#F4F2ED">2.9倍</p></div>
</div>
<p class="chip-outline enter d3">学習用の解説/企業や製品への投資を勧めるものではありません</p>
<p class="footer">ASMLの説明[S6]・メーカー公表</p>
<aside>Z: 新しいEUV露光装置は、これまでより1.7倍小さい形を描けて、トランジスタを2.9倍の密度で並べられるとメーカーは説明しているのだ。
M: 1.7と2.9、どういう関係なのかしら。</aside>
</section>
'''))

S('question', C1, '今日の問い',
  '<div class="col" style="gap:36px; width:1664px">' + ''.join(
      f'<div class="card enter d{i}" style="padding:48px 56px; min-height:260px; justify-content:center"><p class="label" style="font-size:30px">問い{i}</p><p class="card-title" style="font-size:60px; line-height:1.35">{t}</p></div>'
      for i, t in [(1, '光で描ける細かさは、何で決まる?'), (2, 'High-NAは何を変えて、何を犠牲にした?')]) + '</div>',
  '学習用の解説です', '''Z: 今日はこの2つの問いを、式から順に答えていくのだ。
M: エンジニア向けね。式が出ても逃げないわ。''')

flow = ['現象', '式', '装置', '制約', '2026年の動向']
S('agenda', C1, '今日の流れ',
  '<div class="chain" style="width:1664px; gap:16px">' + '<p class="lead b700 center" style="align-self:center; font-size:48px">▶</p>'.join(
      f'<div class="card enter d{min(i, 4)}" style="flex:1; align-items:center; justify-content:center; padding:24px 12px; min-height:330px"><p class="step-num" style="font-size:56px">{i + 1}</p><p class="card-title" style="text-align:center; font-size:42px">{t}</p></div>' for i, t in enumerate(flow)) + '</div>'
  + dash('途中で、1.7倍と2.9倍の関係も分かる'),
  '学習用の解説です', '''Z: まず何が困るのかを見て、それを支配する式を出す。装置でどう実現しているかを見て、限界と各社の動きまで行くのだ。
M: 途中で1.7と2.9の関係も分かるのね。''')

# ===== 02 現象 =====
reuse('exposure', 'exposure', C2, '露光とは', '図は模式図', '''Z: 露光は、マスクに描いた回路の形を、光学系で縮めてウェハの上の感光材に写す工程なのだ。
M: 写真の焼き付けを、ものすごく小さくする感じね。''')

def grating(x0, y0, period, n, h=240):
    return ''.join(f'<rect x="{x0 + i * period}" y="{y0}" width="{period / 2}" height="{h}" fill="#4A5A73"/>' for i in range(n))
def diffr(ox, oy, ang, col, L_=330):
    a = math.radians(ang); return (f'<path d="M{ox} {oy} L{ox + L_ * math.cos(a):.0f} {oy - L_ * math.sin(a):.0f}" stroke="{col}" stroke-width="6"/>'
                                   f'<path d="M{ox} {oy} L{ox + L_ * math.cos(a):.0f} {oy + L_ * math.sin(a):.0f}" stroke="{col}" stroke-width="6"/>')
def panel(ox, period, n, ang, lab, col):
    gx = ox + 40
    return (grating(gx, 40, period, n) + '<path d="M%d 160 H%d" stroke="#F2A93B" stroke-width="6"/>' % (ox - 40, gx - 6)
            + f'<path d="M{gx + n * period + 10} 160 H{gx + n * period + 360}" stroke="#F2A93B" stroke-width="6" stroke-dasharray="4 8"/>'
            + diffr(gx + n * period + 10, 160, ang, col) + txt(ox + 330, 340, lab, 26, INK, 'middle', 700))
s5 = panel(40, 40, 4, 12, '周期 p が広い → 角度 θ は小さい', '#1F5FA8') + panel(780, 16, 8, 32, '周期 p が細かい → 角度 θ は大きい', '#C8611E')
S('diffraction', C2, '細かい形ほど、光は大きく広がる',
  svg(1400, 360, s5, '周期の違う2つの格子と回折光の角度の比較。周期が細かいほど角度が大きい') + dash('p [nm]:縞の周期、θ [度]:回折光の角度(模式図)'),
  '図は模式図。回折は光学の一般的な現象', '''Z: 細かい縞に光を当てると、光は回折して斜めに広がるのだ。縞が細かいほど、広がる角度は大きくなる。
M: 広がりすぎると、レンズに入りきらないのね。''')

reuse('ladder', 'ladder', C2, '露光の歴史は、波長を短くする歴史', 'ASML「Light and lasers」[S3](メーカー)', '''Z: だから露光の歴史は、波長を短くする歴史だったのだ。g線の436ナノメートルから始まって、今のEUVは13.5ナノメートルなのだ。
M: 描ける線の幅も、1マイクロメートルから38ナノメートルまで来たのね。''',
      edit=[("約1000 nm", "約1 µm(1000 nm)")])

s7 = ('<path d="M60 70 L380 180 L60 290 Z" fill="#E8E4DB" stroke="#6F7F96" stroke-width="3"/><path d="M60 140 L380 180 L60 220 Z" fill="#C8DAF0" stroke="#1F5FA8" stroke-width="3"/>'
      + '<ellipse cx="400" cy="180" rx="22" ry="150" fill="#9FB4D6" stroke="#1F5FA8" stroke-width="4"/>'
      + '<path d="M420 140 L760 180 L420 220" fill="none" stroke="#C8611E" stroke-width="5"/><path d="M420 60 L760 180 L420 300" fill="none" stroke="#C8611E" stroke-width="5" stroke-dasharray="12 8"/>'
      + '<circle cx="760" cy="180" r="12" fill="#C8611E"/>' + txt(760, 230, 'ウェハ上の1点', 26, INK, 'middle', 700)
      + txt(400, 360, 'レンズ', 26, INK, 'middle', 700) + txt(560, 370, '破線:角度 θ が広い場合 / 実線:狭い場合', 26, '#C8611E', 'middle', 700) + txt(150, 175, '', 24))
S('na-cone', C2, 'もう1つの道:光を取り込む角度',
  svg(860, 380, s7, 'レンズに入る光の円錐。角度が広いほどNAが大きい')
  + dash('角度θが広いほどNA(開口数)が大きい。NAは無次元の数'),
  'ASML「Lenses and mirrors」[S2](メーカー)。図は模式図', '''Z: もう1つの道は、レンズが取り込める光の角度を広げることなのだ。これをNA、開口数というのだ。
M: High-NAは、こっちの道なのね。''')

reuse('duv-na', 'duv-na', C2, 'DUVの液浸と、EUVのNA', 'ASML「Lenses and mirrors」[S2](メーカー)', '''Z: DUVはレンズとウェハの間に水を挟む液浸で、NAが1.35まで上がっているのだ。水がなければ、NAを1より大きくするのは無理だったのだ。
M: それでもEUVが細かく描けるのは、波長がずっと短いからね。''')

# ===== 03 式 =====
s9 = (grating(60, 60, 30, 4, 240) + '<path d="M0 180 H54" stroke="#F2A93B" stroke-width="6"/>'
      + '<path d="M190 180 H700" stroke="#1F5FA8" stroke-width="6"/><path d="M190 180 L700 60" stroke="#1F5FA8" stroke-width="6"/><path d="M190 180 L700 300" stroke="#C8611E" stroke-width="6" stroke-dasharray="10 8"/>'
      + '<rect x="560" y="10" width="30" height="110" fill="#4A5A73"/><rect x="560" y="240" width="30" height="110" fill="#4A5A73"/>'
      + txt(740, 70, '+1次光(開口に入る)', 24, BLUE, 'start', 700) + txt(740, 186, '0次光(開口に入る)', 24, BLUE, 'start', 700) + txt(740, 306, '−1次光(開口の外)', 24, DOWN, 'start', 700)
      + txt(575, 380, 'レンズの開口', 24, GRAYT, 'middle', 700) + txt(120, 330, 'マスクの周期 p', 24, GRAYT, 'middle', 700) + txt(140, 130, 'θ', 28, INK, 'middle', 700))
S('imaging', C3, '像ができる条件',
  row(svg(1050, 400, s9, '0次光と±1次光のうち2本が開口に入る図'),
      colw(560, eqcard(['sin θ = λ / p'], 54), c2('記号と単位', 'λ:波長 [nm]、p:マスクの周期 [nm]、θ:回折角 [度]', 'd2', '', 24),
           c2('斜めから照らすと', 'p_min = λ / (2 NA)', 'd3', 'border-color:#C8611E', 30)), gap=24)
  + dash('像を作るには、少なくとも2本の回折光が開口に入ること'),
  '光学の一般的な式(特定の出典なし)', '''Z: 周期pの形から出る回折光は、サインθがλ割るpの方向に出るのだ。像を作るには、少なくとも2本の回折光が開口に入らないといけないのだ。
M: 斜めから照らせば、ぎりぎりλ割る2NAの周期まで写せるのね。''', eq=True)

S('rayleigh', C3, 'レイリーの式',
  eqcard(['R = k₁ × λ ÷ NA'], 96, 'd1', f'width:{W}px')
  + row(colw(880, c2('記号と単位', 'R:描ける最小のハーフピッチ [nm]、λ:波長 [nm]、NA:無次元、k₁:プロセス係数(無次元)', 'd2', '', 28),
              c2('k₁の下限', '理論の下限は k₁ = 0.25', 'd3', '', 30)),
        colw(720, c2('ASMLの公称', 'NA 0.33 → 13 nm、NA 0.55 → 8 nm', 'd2', 'border-color:#C8611E', 34),
             c2('線が1.7分の1なら', '面積は縦×横なので 1.7 × 1.7 ≒ 2.9倍の密度', 'd3', '', 30)), gap=32),
  'ASML製品ページ[S6][S6c](メーカー公表値)', '''Z: これが今日いちばん大事な式なのだ。描ける線の細かさRは、k₁かける波長割るNAで決まるのだ。理論の下限はk₁が0.25なのだ。
Z: NAを0.33から0.55に上げると、ASMLの公称では13ナノメートルが8ナノメートルになるのだ。線の幅が1.7分の1になれば、面積は縦かける横なので、密度は1.7かける1.7で約2.9倍になるのだ。
M: 最初の問いの答えが出たわね。''', eq=True)

S('dof', C3, '焦点深度の式',
  row(svg(820, 340, ns['s18b'], '広い角度から集めるほど、ピントの合う範囲が狭くなる図(模式図)'),
      colw(800, eqcard(['DOF = k₂ × λ ÷ NA²'], 58, 'd1'), c2('記号と単位', 'DOF:焦点深度 [nm]、k₂:係数(無次元)。NAが分母で2乗', 'd2', '', 26),
           c2('imecの見積もり', 'High-NAでは焦点深度が2〜3分の1に浅くなる', 'd3', 'border-color:#C8611E', 30)), gap=32)
  + dash('NAを上げると、細かさより速くピントが浅くなる'),
  'imec[S4](研究機関)。式は一般式', '''Z: 代わりに困るのが焦点深度なのだ。ピントが合う深さは、NAの2乗に反比例するのだ。imecは、High-NAでは2〜3分の1に浅くなると書いているのだ。
M: NAを上げると、細かさより速くピントが浅くなるのね。''', eq=True)

reuse('k1tools', 'k1tools', C3, 'k₁を下げる工夫', 'ASML「Pushing k1 further」[S11](メーカー)', '''Z: k₁は、光の当て方とマスクの形の補正で下げられるのだ。照明の形は、単純な点から複雑な点の模様まで作り分けるのだ。
M: 式の3つ目のつまみね。''')

S('photon', C3, '光子1個のエネルギーと揺らぎ',
  row(colw(860, eqcard(['E = h c / λ'], 54, 'd1'), eqcard(['N = D · A / E'], 54, 'd2'), eqcard(['σ / N = 1 / √N'], 54, 'd3')),
      colw(760, c2('E', '光子1個のエネルギー [J]。波長λ [m] に反比例', 'd1', '', 26), c2('N', '面積A [m²] に入る光子数。D:露光量 [J/m²]', 'd2', '', 26),
           c2('σ/N', '光子数のばらつきの割合(無次元)。Nが少ないほど大きい', 'd3', 'border-color:#C8611E', 26)), gap=32)
  + dash('波長が短い → 光子1個が重い → 同じ露光量でも数が減る → 揺らぎが大きい'),
  '物理の一般式(特定の出典なし)', '''Z: 光は光子という粒の集まりなのだ。光子1個のエネルギーは、波長に反比例するのだ。
Z: 小さな面積に入る光子の数Nはばらつく。ばらつきの割合はルートN分の1なのだ。
M: 波長が短いと1個が重くて、同じエネルギーでも数が減る。だから揺らぎが大きくなるのね。''', eq=True)

s14 = (''.join(f'<rect x="60" y="{60 + i * 22}" width="520" height="12" fill="{"#C8611E" if i % 2 == 0 else "#6F9AD1"}"/>' for i in range(10))
       + '<path d="M0 10 L300 60" stroke="#F2A93B" stroke-width="6"/>' + '<path d="M300 60 L0 30" stroke="#F2A93B" stroke-width="5" stroke-dasharray="10 6"/>'
       + ''.join(f'<path d="M{300 + k * 8} {60 + k * 22} L{250 - k * 30} {40 + k * 6}" stroke="#F2A93B" stroke-width="3" opacity=".6"/>' for k in range(1, 4))
       + txt(320, 336, '各界面の弱い反射が、同じ位相で重なる', 26, INK, 'middle', 700) + txt(320, 368, '周期 d [nm]', 24, GRAYT, 'middle', 700) + txt(320, 304, '膜を交互に重ねる', 24, GRAYT, 'middle', 700))
S('mirror-physics', C3, 'なぜ鏡なのか:多層膜の反射',
  row(svg(700, 380, s14, '多層膜の各界面の弱い反射が同位相で重なる図'),
      colw(900, eqcard(['2 d cos θ = m λ'], 54, 'd1'), c2('なぜ鏡か', 'EUVはほとんどの物質に吸収される → レンズは使えず、真空の中で鏡を使う', 'd2', '', 28),
           c2('1枚の反射率', '約67.5%(1998年の実測値)。残りは吸収される', 'd3', 'border-color:#C8611E', 30)), gap=32)
  + dash('モリブデンとシリコンを交互に重ねた膜(d:周期 [nm]、m:整数)'),
  'ASML[S2](メーカー)・LLNL 1998[S15](論文)', '''Z: EUVはほとんどの物質に吸収されるので、レンズが使えないのだ。そこで真空の中で鏡を使うのだ。
Z: 鏡はモリブデンとシリコンを交互に重ねた膜で、各層の弱い反射が強め合う周期にしてあるのだ。それでも1枚で反射できるのは約7割で、残りは吸収されてしまうのだ。
M: 結晶のブラッグ反射を、人工の膜でやっているのね。''', eq=True)

s15 = ('<rect x="60" y="300" width="520" height="30" fill="#2A3B57"/>' + txt(320, 360, '反射型マスク', 26, INK, 'middle', 700)
       + '<path d="M130 40 L300 300 M130 40 L250 300" stroke="#F2A93B" stroke-width="5" fill="none"/><path d="M300 300 L470 40 M250 300 L360 40" stroke="#C8611E" stroke-width="5" fill="none"/>'
       + '<path d="M250 300 L420 40" stroke="#C8611E" stroke-width="3" stroke-dasharray="8 6"/>'
       + txt(130, 30, '入射光', 24, '#B07A1A', 'middle', 700) + txt(470, 30, '反射光', 24, DOWN, 'middle', 700)
       + txt(700, 120, 'NAを広げると角度が広がり', 26, INK, 'start', 700) + txt(700, 160, '入る光と出る光がぶつかる', 26, DOWN, 'start', 700))
S('anamorphic', C3, '露光範囲が半分になる理由',
  row(svg(1100, 390, s15, '反射型マスクで入射光と反射光の角度が重なる図'),
      colw(560, c2('対策', '縮小率を一方向だけ4倍から8倍に(アナモルフィック光学系)', 'd1', 'border-color:#C8611E', 28),
           c2('代償', 'マスクの大きさは同じ → その方向に写せる範囲が半分', 'd2', '', 28)), gap=24)
  + dash('犠牲にしたものの1つ目:露光範囲'),
  'imec[S4](研究機関)・EUVL Symposium 2015[S16](学会資料)', '''Z: マスクも反射型なのだ。NAを広げるとマスクでの光の角度も広がって、入る光と出る光がぶつかってしまうのだ。
Z: そこで一方向だけ縮小率を4倍から8倍に上げて、角度を抑えたのだ。マスクの大きさは同じなので、その方向に写せる範囲が半分になるのだ。
M: 犠牲にしたものの1つ目ね。''')

# ===== 04 精度 =====
reuse('tin', 'tin', C4, 'EUVの光の作り方', 'ASML「The hottest thing…」[S1](メーカー)', '''Z: スズの小さな粒を秒速70メートルで飛ばして、レーザーを2回当てるのだ。1回目で平たくして、2回目でプラズマにするのだ。
M: それを1秒に5万回。約50万度の世界ね。''',
      edit=[("溶けたスズの小さな粒を、2回のレーザーで光らせる", "1秒に5万回くり返す。プラズマは約50万K")])

reuse('mirror', 'flat', C4, '鏡の平らさ', 'ASML「Lenses and mirrors」[S2](メーカー)', '''Z: 鏡の膜は100層を超えて、表面は原子1個分より滑らかなのだ。ドイツの大きさに広げても、出っ張りは1ミリなのだ。
M: 桁がおかしいわ。''')

reuse('optics', 'heat', C4, '温まる光学系の補正', 'ASML「Lenses and mirrors」[S2](メーカー)', '''Z: 強い光のパルスを繰り返し当てると、光学系が温まってゆがみが出るのだ。数千のアクチュエータで鏡やレンズの位置と向きを調整して、その影響を打ち消しているのだ。
M: 鏡1枚で3割も吸われるなら、熱も出るわね。''',
      edit=[("強い光で光学系が温まる。ミリケルビン、ナノメートルの変化でも不良につながる", "強い光のパルスで光学系が温まり、ゆがむ。わずかな変化でも不良につながる"),
            ("数千の調整器で、位置と向きをこまかく動かし続ける", "数千のアクチュエータで、鏡やレンズの位置と向きを調整して、ゆがみを補正する"),
            ("数千の調整器が位置と向きを補正", "数千のアクチュエータで位置と向きを調整"),
            ("位置はナノメートル単位、鏡の表面は数十ピコメートルの滑らかさ", "位置はナノメートル単位で合わせる")])

reuse('stage', 'stage', C4, 'ウエハーステージの精度', 'ASML「Mechanics & mechatronics」[S10](メーカー)', '''Z: ウエハーの位置は、1秒に約2万回測られていて、センサーの精度は約60ピコメートルなのだ。
M: 原子の大きさより小さいのね。''')

reuse('metro', 'metro', C4, '描いたあとの計測', 'ASML「Measuring accuracy」[S12](メーカー)', '''Z: 描いたあとは、層の重なりのずれを測って、そのデータをすぐ露光装置に戻して補正するのだ。電子ビームの検査では、1つ1つの欠陥を調べるのだ。
M: 描きっぱなしではないのね。''')

# ===== 05 制約 =====
s21 = (f'<rect x="40" y="40" width="{26 * 8}" height="{33 * 8}" fill="#6F7F96" opacity=".75"/>' + txt(40 + 104, 40 + 132, '従来', 30, '#fff', 'middle', 700)
       + f'<rect x="420" y="40" width="{26 * 8}" height="{16.5 * 8}" fill="#C8611E"/>' + txt(420 + 104, 40 + 78, 'High-NA', 30, '#fff', 'middle', 700)
       + f'<rect x="420" y="{40 + 16.5 * 8}" width="{26 * 8}" height="{16.5 * 8}" fill="none" stroke="#C8611E" stroke-width="3" stroke-dasharray="10 8"/>'
       + txt(144, 330, '26 mm × 33 mm', 28, INK, 'middle', 700) + txt(524, 330, '26 mm × 16.5 mm', 28, INK, 'middle', 700)
       + txt(144, 30, '幅 26 mm', 24, GRAYT, 'middle', 700) + txt(530, 30, '幅 26 mm', 24, GRAYT, 'middle', 700)
       + txt(670, 150, '高さ 16.5 mm', 24, DOWN, 'start', 700) + txt(20, 200, '', 24))
GRAYT_ = GRAYT
S('field', C5, '露光範囲:26 mm × 33 mm → 26 mm × 16.5 mm',
  row(svg(900, 350, s21, '露光範囲の比較。26×33 mmと26×16.5 mmを同じ縮尺で並べる'),
      colw(640, c2('同じ縮尺', '1回で写せる範囲は、縦(高さ)が半分になる', 'd1', '', 30), c2('問い', '半分より大きいチップは、どうするか', 'd2', 'border-color:#C8611E', 32)), gap=32),
  'EUVL Symposium 2015[S16]・ASML[S17](学会資料・メーカー)', '''Z: 1回で写せる範囲は、これまでの26かける33ミリから、26かける16.5ミリになるのだ。
M: 半分より大きいチップは、どうするの？''')

s22 = ('<rect x="40" y="60" width="760" height="220" fill="#F4F2ED" stroke="#4A5A73" stroke-width="4"/>'
       + '<rect x="40" y="60" width="380" height="220" fill="#F2A93B" opacity=".6"/><rect x="420" y="60" width="380" height="220" fill="#6F9AD1" opacity=".6"/>'
       + '<path d="M420 40 V300" stroke="#C8611E" stroke-width="5" stroke-dasharray="12 8"/>'
       + txt(230, 180, '1回目の露光', 30, INK, 'middle', 700) + txt(610, 180, '2回目の露光', 30, INK, 'middle', 700)
       + txt(420, 340, 'つなぎ目(境界)をスクライブ線に置く配置もある', 26, DOWN, 'middle', 700) + txt(420, 30, 'スクライブ線:チップの切り分け線', 24, GRAYT, 'middle', 700))
S('stitch', C5, 'スティッチング', svg(860, 370, s22, '大きなチップを2回の露光でつなぐ図') + dash('2回に分けて写してつなぐ → 境界の位置が設計の課題'),
  'Semiconductor Engineering[S14](報道・業界誌)', '''Z: 2回に分けて写して、つなぐのだ。これをスティッチングというのだ。Intelは18Aで、境界をチップの切り分け線に置く配置にしたと報じられているのだ。
M: 大きなAIチップほど影響を受けそうね。''')

def chain_boxes(items, cols):
    out = ''
    for i, (t, c) in enumerate(zip(items, cols)):
        out += f'<div class="card enter d{min(i + 1, 4)}" style="flex:1; min-height:250px; justify-content:center; align-items:center; border-color:{c}; border-width:3px"><p class="card-title" style="font-size:38px; text-align:center; line-height:1.4">{t}</p></div>'
        if i < len(items) - 1:
            out += '<p class="lead b700" style="align-self:center; font-size:44px">▶</p>'
    return f'<div class="row" style="gap:16px; width:{W}px; align-items:stretch">{out}</div>'
S('resist', C5, '焦点深度とレジスト',
  chain_boxes(['ピントが浅い', 'レジストは<br>20 nm未満が必要', '薄いと吸収する<br>光子が減る', 'σ/N が大きくなる<br>(揺らぎ)'], ['#6F7F96', '#6F7F96', '#C8611E', '#C8611E'])
  + dash('スライド13の「光子の揺らぎ」と、ここでつながる'),
  'imec[S4](研究機関)', '''Z: ピントが浅いので、感光材は20ナノメートルより薄くする必要があるのだ。でも薄いと、吸収できる光子が減るのだ。
M: スライド13の揺らぎと、ここでつながるのね。''')

s24 = ('<path d="M120 300 H600" stroke="#4A5A73" stroke-width="10"/><path d="M360 300 V340" stroke="#4A5A73" stroke-width="14"/>'
       + '<path d="M120 300 L360 200 L600 300" fill="none" stroke="#4A5A73" stroke-width="2"/>'
       + '<rect x="40" y="130" width="280" height="140" rx="12" fill="#6F9AD1"/>' + txt(180, 190, '露光量 ↑', 34, '#fff', 'middle', 700) + txt(180, 236, '欠陥(揺らぎ) ↓', 28, '#fff', 'middle', 700)
       + '<rect x="400" y="170" width="280" height="100" rx="12" fill="#C8611E"/>' + txt(540, 215, '処理枚数 ↓', 34, '#fff', 'middle', 700) + txt(540, 252, '(光源出力が同じなら)', 24, '#fff', 'middle', 700))
S('dose', C5, '露光量と生産性',
  row(svg(760, 360, s24, '露光量を上げると欠陥は減るが、処理枚数が減る天秤'),
      colw(780, c2('トレードオフ', '揺らぎを減らすには露光量を上げたい。でも光源の出力が同じなら、1時間に処理できる枚数が減る', 'd1', '', 30),
           c2('鍵', 'レジストの感度(少ない露光量でも反応するか)', 'd2', 'border-color:#C8611E', 30)), gap=40),
  '一般的な関係(特定の出典なし)', '''Z: 揺らぎを減らすには露光量を上げたいのだ。でも光源の出力が同じなら、1時間に処理できる枚数が減るのだ。
M: 感光材の感度が鍵になるのね。''')

reuse('roles', 'roles', C5, 'EUVとDUVの役割分担', 'ASML「EUV lithography systems」[S13](メーカー)', '''Z: すべての層をEUVで描くわけではないのだ。いちばん細かい層だけに使って、ほかはDUVで描くのだ。両方が何年も並んで使われるとメーカーも書いているのだ。
M: High-NAも、多重露光より安くなる層から使われるのね。''')

# ===== 06 2026年の動向 =====
def tl_rows(items, hl=False):
    return ''.join(f'<div style="display:grid; grid-template-columns:230px 1fr; gap:20px; align-items:baseline"><p class="card-title" style="font-size:30px; color:#C8611E">{d}</p><p class="text" style="font-size:30px; line-height:1.4">{t}</p></div>' for d, t in items)
S('timeline', C6, '2026年の動き',
  row(f'<div class="card enter d1" style="flex:1.5; gap:12px; padding:28px 36px; align-self:stretch; justify-content:center; min-height:440px"><p class="label" style="font-size:28px">これまで</p>' + tl_rows([
      ('2025年12月', 'Intelが受け入れ完了 [S5]'), ('2026年2月', 'SPIEでIntelがHigh-NA向け設計ツールを発表'), ('3月', 'imecが最新機を受領'), ('7月', 'Intelが18Aの一部の層で使用と発表'),
      ('9月', 'imecの成果報告'), ('11月30日', 'NY Createsが初露光')]) + '</div>'
      + f'<div class="card enter d2" style="flex:1; gap:12px; padding:28px 36px; align-self:stretch; justify-content:center; border-color:#C8611E; min-height:440px"><p class="label" style="font-size:28px">これから(計画)</p>' + tl_rows([
          ('2028年', 'SamsungがDRAMに'), ('2030年', 'TSMCが量産に'), ('2031年', '大型マスクの試作ライン')]) + '</div>', gap=32),
  'Tom\'s Hardware[S5]・Semiconductor Engineering[S14](報道)', '''Z: 2026年の動きを1枚にまとめたのだ。ここから順に見ていくのだ。
M: 研究から量産へ、少しずつ移っているわね。''')

s27 = (txt(20, 36, '1つの層に必要な工程数(Intelの例)', 26, GRAYT, 'start', 700)
       + pill(20, 70, 640, 80, '#6F7F96') + txt(36, 122, 'EUV 3回:約40工程', 32, '#fff', 'start', 700)
       + pill(20, 190, 160, 80, '#C8611E') + txt(196, 242, 'EUV 1回:10工程未満', 32, INK, 'start', 700) + txt(20, 320, '工程数(棒の長さ、約40を基準)', 24, GRAYT, 'start', 700))
S('intel-steps', C6, 'Intel:工程が4分の1以下に',
  svg(1100, 340, s27, 'EUV3回で約40工程から、1回で10工程未満になったという報道の棒グラフ') + dash(f'出典の種類:{tag("報道(業界誌)", "#C8611E")} 装置が高くても、工程が減れば元が取れるか'),
  'Semiconductor Engineering[S14](報道・業界誌)', '''Z: Intelは18Aの一部の層でHigh-NAを使ったと発表したのだ。ある層では、EUV3回で約40工程だったのが、1回で10工程未満になったと報じられているのだ。
M: 装置は高くても、工程が減れば元が取れるかもしれないのね。''')

s28 = (txt(20, 36, '装置が動いていられる割合(稼働率)', 26, GRAYT, 'start', 700)
       + pill(20, 70, 93 * 8, 80, '#6F7F96') + txt(36, 122, '仕様 93%', 32, '#fff', 'start', 700)
       + pill(20, 190, 90 * 8, 80, '#C8611E') + txt(36, 242, 'Intelの見込み(2026年末) 約90%', 32, '#fff', 'start', 700) + txt(20, 320, '横軸:稼働率 [%](0〜100、棒の長さ)', 24, GRAYT, 'start', 700))
S('uptime', C6, '稼働率の目標',
  svg(1000, 340, s28, '稼働率の仕様93%と、Intelの2026年末の見込み約90%') + dash(f'出典の種類:{tag("報道(業界誌)", "#C8611E")} 量産で使うには、稼働率が大事'),
  'Semiconductor Engineering[S14](報道・業界誌)', '''Z: 装置がどれだけ動いていられるかの仕様は93%なのだ。Intelは2026年末に約90%を見込んでいると報じられているのだ。
M: 量産で使うには、そこが大事ね。''')

S('research', C6, '研究機関の成果',
  grid3([big('imec:1回の露光で', '22 nm', 'ラインとスペース(化学増幅型レジスト)', 'd1', 'min-height:380px; justify-content:center', 96),
         big('imec:1回の露光で', '28 nm', 'ピッチのビア(穴)', 'd2', 'min-height:380px; justify-content:center', 96),
         big('NY Creates', '11月30日', '初露光', 'd3', 'min-height:380px; justify-content:center', 64)])
  + dash('今ある普通の材料(化学増幅型レジスト)でも、ここまで来ている'),
  'Semiconductor Engineering[S14](報道・業界誌)', '''Z: imecは、普通の化学増幅型の感光材で、1回の露光で22ナノメートルの線と、28ナノメートル間隔の穴を描けたと報告したのだ。
M: 今ある材料でもここまで来ているのね。''')

def plan(name, items, cls):
    return f'<div class="card enter {cls}" style="flex:1; gap:12px; padding:28px 32px; align-self:stretch; min-height:420px; justify-content:center"><p class="card-title-lg" style="font-size:50px">{name}</p>' + ''.join(f'<p class="text" style="font-size:34px; line-height:1.45">{t}</p>' for t in items) + '</div>'
S('plans', C6, '各社の計画',
  row(plan('Samsung', ['2026年前半に2台目 [S5]', 'DRAMでの生産は2028年 [S14]'], 'd1'), plan('SK hynix', ['メモリメーカーで初めて導入 [S5]'], 'd2'),
      plan('TSMC', ['量産導入は2030年から [S14]', 'ASMLと6×12インチのマスクの試作ラインを2031年に [S14]'], 'd3'), gap=24)
  + dash('出典の種類:報道。計画は変わることがある'),
  'Tom\'s Hardware[S5]・Semiconductor Engineering[S14](報道)', '''Z: Samsungは2028年にDRAMで使う計画、TSMCは2030年から量産に入れる計画なのだ。TSMCはASMLと、今より大きいマスクの試作ラインも計画しているのだ。
M: 大きなマスクなら、露光範囲が半分になる問題を和らげられるのね。''')

S('specs', C6, '装置の仕様:EXE:5200B',
  row(f'<div class="card enter d1" style="flex:1; gap:12px; padding:28px 36px; align-self:stretch; justify-content:center; min-height:420px">{tag("メーカー公表(ASML製品ページ)")}'
      '<p class="bignum" style="font-size:72px; letter-spacing:0">NA 0.55</p><p class="text" style="font-size:36px">解像度 8 nm</p><p class="text" style="font-size:36px">コントラスト 40%向上</p></div>'
      f'<div class="card enter d2" style="flex:1; gap:12px; padding:28px 36px; align-self:stretch; justify-content:center; border-color:#C8611E; min-height:420px">{tag("報道(Bits&amp;Chips)", "#C8611E")}'
      '<p class="bignum" style="font-size:72px; letter-spacing:0">毎時175枚</p><p class="text" style="font-size:36px">露光量 50 mJ/cm² の条件</p><p class="text" style="font-size:30px">後継機の名前:EXE:5400、EXE:5600 [S14]</p></div>', gap=32)
  + dash('メーカーの公表値と、報道の数字を分けて見る'),
  'ASML[S6](メーカー)・Bits&Chips[S18](報道)・S14(報道)', '''Z: 今の量産機はEXE:5200Bなのだ。8ナノメートルの解像度と、40%高いコントラストはメーカーの公表値なのだ。
Z: 処理能力の毎時175枚は、報道で伝えられた数字なのだ。
M: メーカーの数字と報道の数字を分けて書いているのね。''')

def jp(name, lines, cls, st=''):
    return f'<div class="card enter {cls}" style="flex:1; gap:12px; padding:28px 32px; align-self:stretch; justify-content:center; min-height:420px; {st}"><p class="card-title-lg" style="font-size:46px">{name}</p>' + ''.join(f'<p class="text" style="font-size:32px; line-height:1.45">{t}</p>' for t in lines) + '</div>'
S('japan', C6, '支える日本企業',
  row(jp('レーザーテック', ['EUV光でマスクの欠陥を検査', 'ACTIS A300がHigh-NAに対応', '[S7](報道)'], 'd1'),
      jp('東京応化工業', ['EUV向けを含むレジストの新製造棟', '2026年11月稼働予定と発表', '[S8](報道)'], 'd2', 'border-color:#C8611E'),
      jp('HOYA・AGC', ['マスクブランクスで9割超', '(調査会社の推計)', '[S9](報道)'], 'd3'), gap=24)
  + dash('検査装置、感光材、マスクの材料。売買をすすめるものではありません'),
  'S7・S8・S9(報道)。会社の紹介であり、売買をすすめるものではありません', '''Z: 日本の会社も、検査装置、感光材、マスクの材料で支えているのだ。
M: マスクの材料は2社でほとんどなのね。''')

# ===== 07 まとめ =====
def gl(f, gain, loss, cls):
    return (f'<div class="card enter {cls}" style="flex:1; gap:12px; padding:28px 28px; align-self:stretch; justify-content:center; min-height:440px"><p class="bignum" style="font-size:48px; letter-spacing:0">{f}</p>'
            f'<p class="text" style="font-size:34px; color:#1F5FA8; font-weight:700">得たもの:{gain}</p><p class="text" style="font-size:34px; color:#A8441A; font-weight:700">失ったもの:{loss}</p></div>')
S('recap', C7, '3本の式で振り返る',
  row(gl('R = k₁λ / NA', '細かさ 1.7倍', '—', 'd1'), gl('DOF = k₂λ / NA²', '—', 'ピントが浅い', 'd2'), gl('σ/N = 1/√N', '—', '小さな形ほど光子の揺らぎが効く', 'd3'), gap=24)
  + dash('NAを上げて細かさを1.7倍に。代わりに、ピントは浅く、写せる範囲は半分に'),
  '学習用の解説です。特定の銘柄の売買をすすめるものではありません', '''Z: NAを上げて細かさを1.7倍にした代わりに、ピントは浅く、写せる範囲は半分になったのだ。小さな形ほど、光子の揺らぎも効いてくるのだ。
M: 式3本で、今日の話が全部つながるわね。''', eq=True)

S('closing', C7, '考えてみよう',
  '<div class="col" style="gap:32px; width:1664px">' + ''.join(
      f'<div class="card enter d{i}" style="padding:44px 56px; min-height:240px; justify-content:center"><p class="label" style="font-size:30px">問い{i}</p><p class="text" style="font-size:40px; line-height:1.5">{t}</p></div>'
      for i, t in [(1, '露光量を2倍にすると、光子数の揺らぎは何倍になる? 処理枚数にはどう効く?'), (2, 'EUVでマスクも反射型になったことが、なぜ露光範囲を半分にしたのか?')]) + '</div>',
  '学習用の解説です。特定の銘柄の売買をすすめるものではありません。音声: VOICEVOX:ずんだもん / VOICEVOX:四国めたん', '''Z: 最後に問いを2つ置いておくのだ。答えはコメント欄で待っているのだ。
M: ルートの式を思い出せば解けるわ。''')

import json

# ---- 後処理: ①文の数に合わせて出現のタイミング(dN)を割り振る ②カードを拡大(zoom)して余白を埋める ----
import re
SC = json.load(open(os.path.join(HERE, 'sent_counts.json'))) if os.path.exists(os.path.join(HERE, 'sent_counts.json')) else {}
ZZ = json.load(open(os.path.join(HERE, 'zz.json'))) if os.path.exists(os.path.join(HERE, 'zz.json')) else {}
def retime(sid, html):
    n = SC.get(sid)
    if not n:
        return html
    pat = re.compile(r'class="([^"]*\benter\b[^"]*)"')
    ms = list(pat.finditer(html))
    m = len(ms)
    if not m:
        return html
    out, last = [], 0
    for i, mm in enumerate(ms):
        cls = re.sub(r'\bd\d+\b', '', mm.group(1)).strip() + f' d{1 + (i * n) // m}'
        out.append(html[last:mm.start()]); out.append(f'class="{cls}"'); last = mm.end()
    out.append(html[last:])
    return ''.join(out)
newS = []
for sid, html in L.S:
    html = html.replace('width:1664px', 'width:100%').replace(f'width:{W}px', 'width:100%')
    html = retime(sid, html)
    if sid not in ('cover',):
        html = html.replace('<section id="%s" class="s-content"' % sid, '<section id="%s" class="s-content" style="--zz:%s"' % (sid, ZZ.get(sid, 1.3)), 1)
    newS.append((sid, html))
L.S[:] = newS

secs = {'s1': ('導入', 'cover'), 's2': ('なぜ細かく描けなくなるか', 'exposure'), 's3': ('支配する式', 'imaging'), 's4': ('光と鏡と機械の精度', 'tin'),
        's5': ('制約とトレードオフ', 'field'), 's6': ('2026年の動向', 'timeline'), 's7': ('まとめ', 'recap')}
L.write(OUT, 'High-NA EUV露光(改訂版)', secs, 34)
json.dump(EQ, open(os.path.join(HERE, 'eq_slides.json'), 'w'))
print('EQ', EQ)
