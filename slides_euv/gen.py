#!/usr/bin/env python3
"""台本(Claude Doc「High-NA EUV露光:動画台本」)からスライドHTMLとdeck.jsonを作る。図はすべて自作。"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from slides_lib import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'project')
set_spoken([])  # 読みは readings_euv.json(音声だけ)で直す。字幕・画面は原文のまま

def pill(x, y, w, h, fill, label='', size=26, col='#FFFFFF', stroke='', rx=8):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="3"' if stroke else '') + '/>'
            + (txt(x + w / 2, y + h / 2 + size * .35, label, size, col, 'middle', 700) if label else ''))
def c2(label, text, cls='', style='', size=30):
    return card(label, text, cls, style).replace('font-size:30px', f'font-size:{int(size * 1.12)}px').replace('padding:24px 32px; gap:8px', 'padding:28px 36px; gap:10px')
def colcard(h, rows, cls, st='', hs=42, rs=30):
    f = 1.35 if len(rows) <= 3 else 1.2
    hs, rs = hs * f / 1.2, rs * f / 1.2
    return (f'<div class="card enter {cls}" style="flex:1; gap:14px; min-height:{380 if len(rows) <= 3 else 0}px; justify-content:center; padding:36px 40px; {st}"><p class="card-title-lg" style="font-size:{int(hs * 1.15)}px">{h}</p>'
            + ''.join(f'<p class="text" style="font-size:{int(rs * 1.2)}px; line-height:1.5">{r}</p>' for r in rows) + '</div>')
def arrow(x1, y1, x2, y2, col=INK, w=5):
    a = math.atan2(y2 - y1, x2 - x1); L = 18
    p1 = (x2 - L * math.cos(a - .4), y2 - L * math.sin(a - .4)); p2 = (x2 - L * math.cos(a + .4), y2 - L * math.sin(a + .4))
    return (f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{col}" stroke-width="{w}" fill="none"/>'
            f'<path d="M{x2} {y2} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} Z" fill="{col}"/>')
def grid3(cards):
    return '<div class="grid-3" style="width:1664px">' + ''.join(cards) + '</div>'
def tcard(i, n, t, size=31):
    size = int(size * 1.3)
    return f'<div class="card enter d{i}" style="gap:14px; min-height:400px; justify-content:center"><p class="step-num" style="font-size:48px">{n}</p><p class="text" style="font-size:{size}px; line-height:1.5">{t}</p></div>'
SRC = '概要欄の出典'
import slides_lib as _L
def svg(w, h, inner, label, style='', k=None):
    k = k or min(2.0, 520 / h)
    return (f'<svg class="fade" viewBox="0 0 {w} {h}" style="flex:0 1 auto; min-width:0; width:{int(w * k)}px; max-width:100%; height:auto; aspect-ratio:{w}/{h}; {style}" '
            f'aria-label="{label}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>')
def dash(t):
    return f'<div class="card-dash enter d4" style="width:{W}px; padding:22px 36px"><p class="card-title" style="font-size:40px">{t}</p></div>'
def big(label, val, sub='', cls='', style='', size=64):
    return (f'<div class="card enter {cls}" style="padding:28px 36px; gap:10px; {style}"><p class="label" style="font-size:28px">{label}</p>'
            f'<p class="bignum" style="font-size:{int(size * 1.15)}px">{val}</p>' + (f'<p class="text" style="font-size:34px; line-height:1.45">{sub}</p>' if sub else '') + '</div>')

# 1 表紙
cv = ('<path d="M120 520 Q395 380 670 520" fill="none" stroke="#6F9AD1" stroke-width="22" stroke-linecap="round"/>'
      + '<path d="M395 300 L395 470" stroke="#F2A93B" stroke-width="10" stroke-dasharray="14 10"/>'
      + arrow(395, 300, 395, 470, '#F2A93B', 8)
      + '<rect x="300" y="170" width="190" height="90" rx="10" fill="#2A3B57" stroke="#F2A93B" stroke-width="4"/>' + txt(395, 228, 'マスク', 36, '#F4F2ED', 'middle', 700)
      + '<ellipse cx="395" cy="610" rx="230" ry="60" fill="#6F7F96"/><rect x="300" y="585" width="190" height="40" rx="6" fill="#F2A93B"/>' + txt(395, 614, 'ウエハー', 28, INK, 'middle', 700)
      + txt(395, 120, '光と鏡で回路を描く', 34, '#A9B4C4', 'middle', 700))
cover('High-NA EUV露光', '回路を光で描く装置の原理', '''Z: スマホやAIのチップは、光で回路を焼き付けて作るのだ。その最先端の装置が「High-NA EUV露光装置」で、1台約3億8000万ドルと言われているのだ。
M: 機械1台の値段とは思えないわ。どんな仕組みなの？''', '数値の出典: 各スライド下部と概要欄(ASML・imec・報道など)', cv)

# 2 何がすごい
slide('wow', '01 導入', '何がそんなにすごいの',
      grid3([big('解像度(描ける最小の線)', '13 nm → 8 nm', '従来のEUV → High-NA', 'd1', 'min-height:420px; justify-content:center', 64),
             big('1回の露光で描ける形', '1.7倍 小さい', 'これまでのEUV装置との比較', 'd2', 'min-height:420px; justify-content:center', 64),
             big('トランジスタの密度', '2.9倍', '同じ面積に並べられる数', 'd3', 'min-height:420px; justify-content:center', 80)])
      + dash('1.7と2.9はどう関係する? → 最後に分かる'),
      '出典: ASML製品ページ(概要欄S6)。メーカーの説明', '''Z: これまでのEUV装置の解像度は13 nmだったのが、High-NAでは8 nmになったのだ。1回の露光で描ける形は1.7倍小さく、トランジスタは2.9倍の密度で並べられるとメーカーは説明しているのだ。
M: 1.7と2.9、どういう関係なのかしら。''')

# 3 今日の流れ
ag = [('1', '光で描く原理', '露光・波長・解像度の式'), ('2', 'EUVの光の作り方', 'スズ・レーザー・鏡'), ('3', 'High-NAで変わること', 'NA 0.55と新しい難しさ'), ('4', '各社の動き', '仕様・導入・ロードマップ'), ('5', '支える会社', '装置・検査・材料')]
slide('agenda', '01 導入', '今日の流れ',
      '<div style="display:grid; grid-template-columns:repeat(5,1fr); gap:20px; width:1664px">' + ''.join(
          f'<div class="card enter d{min(i, 4)}" style="min-height:360px; gap:14px; justify-content:center"><p class="step-num" style="font-size:72px">{n}</p><p class="card-title" style="font-size:38px; line-height:1.3">{t}</p><p class="text" style="font-size:28px; line-height:1.4">{d}</p></div>' for i, (n, t, d) in enumerate(ag, 1)) + '</div>'
      + dash('式が1本だけ出てくる: 解像度＝k1×波長÷NA'),
      '学習用の解説です', '''Z: 光で回路を描く原理から順番に見ていくのだ。最後には1.7と2.9の関係も分かるのだ。
M: 式も出てくるのね。お手柔らかにお願いするわ。''')

# 4 露光
bx = lambda x, y, w, h, f, l, c='#fff': pill(x, y, w, h, f, l, 26, c)
s4 = (bx(10, 150, 110, 90, '#F2A93B', '光源', INK) + arrow(120, 195, 165, 195) + bx(165, 150, 130, 90, '#2A3B57', 'マスク') + txt(230, 270, '回路の原版', 24, INK, 'middle', 700)
      + arrow(295, 195, 340, 195) + '<rect x="340" y="120" width="200" height="150" rx="8" fill="#6F9AD1"/>' + txt(440, 185, '縮小する', 28, INK, 'middle', 700) + txt(440, 222, '光学系', 28, INK, 'middle', 700)
      + arrow(540, 195, 600, 195) + '<rect x="600" y="165" width="140" height="22" fill="#C8611E"/><rect x="600" y="187" width="140" height="40" fill="#6F7F96"/>'
      + txt(670, 150, 'レジスト(膜)', 24, DOWN, 'middle', 700) + txt(670, 260, 'ウエハー', 26, INK, 'middle', 700))
slide('exposure', '02 光で回路を描く', '露光は写真の焼き付け',
      row(svg(760, 330, s4, '光源からマスク、縮小する光学系を通り、ウエハー上のレジストに回路が写る'),
          colw(800, c2('マスク', '回路の原版。光を当てて、縮めてウエハーに写す', 'd1', '', 30), c2('レジスト', '光が当たった所だけ、溶けたり残ったりする膜', 'd2', '', 30)), gap=40)
      + dash('フィルム写真の焼き付けと似ている'),
      '図は模式図', '''Z: 回路の原版(マスク)に光を当て、縮めてウエハーに写すのだ。ウエハーには光で性質が変わる膜(レジスト)が塗ってあって、光が当たった所だけ溶けたり残ったりするのだ。
M: フィルム写真の焼き付けと似ているわね。''')

# 5 波長と細かさ
def wave(x0, y, w, per, amp, col):
    pts = ' '.join(f'{x0 + i:.0f},{y - amp * math.sin(2 * math.pi * i / per):.1f}' for i in range(0, w + 1, 4))
    return f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="6"/>'
s5 = (txt(190, 50, '波長が長い光', 28, DOWN, 'middle', 700) + wave(20, 130, 340, 170, 50, '#C8611E') + txt(190, 230, '細かい形はにじむ', 28, INK, 'middle', 700)
      + txt(570, 50, '波長が短い光', 28, BLUE, 'middle', 700) + wave(420, 130, 300, 42, 50, '#1F5FA8') + txt(570, 230, '細かい形も描ける', 28, INK, 'middle', 700)
      + '<rect x="130" y="270" width="120" height="30" rx="15" fill="#C8611E"/>' + '<rect x="530" y="278" width="80" height="14" rx="7" fill="#1F5FA8"/>' + txt(190, 330, '太い筆', 26, INK, 'middle', 700) + txt(570, 330, '細い筆', 26, INK, 'middle', 700))
slide('wavelength', '02 光で回路を描く', '光の波長と細かさ',
      row(svg(760, 350, s5, '波長が長い光はにじみ、短い光は細かい形を描ける'), colw(800, c2('光は波', '波長より細かい形は、にじんでしまう', 'd1', '', 32), c2('だから', '波長が短いほど、小さい形を描ける', 'd2', '', 32)), gap=40)
      + dash('細い字を書くには、細い筆が要る'),
      '出典: ASML「Light and lasers」(概要欄S3)', '''Z: 光は波なので、波長より細かい形はにじんでしまうのだ。だから波長が短いほど、小さい形を描けるのだ。
M: 細い字を書くには細い筆が要る、ということね。''')

# 6 波長の歴史(ASML公表の数字)
hist = [(436, 'g線 436 nm', '#9FB4D6', '約1000 nm'), (365, 'i線 365 nm', '#8FA6C8', '〜220 nm'), (248, 'KrF 248 nm', '#6F7F96', '〜80 nm'),
        (193, 'ArF 193 nm', '#6F9AD1', '〜38 nm'), (13.5, 'EUV 13.5 nm', '#C8611E', '13 nm → High-NAで8 nm')]
s6 = txt(20, 40, '光の波長(棒の長さ・同じ縮尺)', 26, '#4A5A73', 'start', 700) + txt(900, 40, '描けた線の幅(ASML公表)', 26, '#4A5A73', 'start', 700)
for i, (v, lab, col, fine) in enumerate(hist):
    y = 70 + i * 84
    s6 += pill(20, y, max(v * 1.2, 10), 60, col) + txt(20 + max(v * 1.2, 10) + 14, y + 42, lab, 30, INK, 'start', 700) + txt(900, y + 42, fine, 30, INK, 'start', 700)
slide('ladder', '02 光で回路を描く', '光の波長は、こう短くなってきた',
      svg(1500, 500, s6, '波長の歴史。436、365、248、193、13.5ナノメートル')
      + dash('EUVの13.5 nmは、DUV(ArF)の光より14倍以上短い'),
      '出典: ASML「Light and lasers」(概要欄S3)・製品ページ(S6)', '''Z: ASMLの説明では、最初の装置は水銀ランプの青い光、436 nmのg線で、描ける線は約1000 nmだったのだ。次に365 nmのi線で、220 nmまで細くなったのだ。
Z: 1980年代半ばからはレーザーに替わって、KrFの248 nmで80 nm、ArFの193 nmで38 nmまで描けるようになったのだ。
Z: そしてEUVは13.5 nm。ArFの光より14倍以上短くて、従来のEUV装置で13 nm、High-NAで8 nmなのだ。
M: 波長が短くなるたびに、描ける線も細くなってきたのね。''')

# 7 解像度の式
slide('formula', '02 光で回路を描く', '解像度の式',
      big('描ける最小の線幅', '解像度 ＝ k1 × 波長 ÷ NA', '光学の一般的な式', 'd1', f'width:{W}px', 72)
      + grid3([tcard(1, '波長', '短くする(DUV→EUV)', 32), tcard(2, 'NA', '大きくする(今日の主役)', 32), tcard(3, 'k1', '工夫で下げる係数(小さいほど細かく描ける)', 32)]),
      '光学の一般的な式として紹介。特定の出典の式ではありません', '''Z: 描ける最小の線幅は「k1×波長÷NA」で決まるのだ。波長を短くするか、NAを大きくするか、k1(工夫で下げる係数)を小さくするか、の3つしか手がないのだ。
M: 今日の主役のNAは、この式の分母なのね。''')

# 7c DUVとEUVのNA
s7c = txt(20, 40, 'NA(大きいほど光を広く集める)', 26, '#4A5A73', 'start', 700) + txt(20, 250, '光の波長', 26, '#4A5A73', 'start', 700)
for i, (v, lab, col) in enumerate([(1.35, '液浸DUV 1.35', '#6F9AD1'), (0.55, 'High-NA EUV 0.55', '#C8611E'), (0.33, '従来のEUV 0.33', '#6F7F96')]):
    s7c += pill(20, 60 + i * 56, v * 330, 44, col) + txt(20 + v * 330 + 14, 60 + i * 56 + 32, lab, 28, INK, 'start', 700)
s7c += pill(20, 270, 193 * 2.2, 44, '#6F9AD1') + txt(20 + 193 * 2.2 + 14, 302, 'ArF 193 nm', 28, INK, 'start', 700)
s7c += pill(20, 326, 13.5 * 2.2, 44, '#C8611E') + txt(20 + 13.5 * 2.2 + 14, 358, 'EUV 13.5 nm', 28, INK, 'start', 700)
slide('duv-na', '02 光で回路を描く', 'NAはDUVの方が大きいのに、なぜEUVが細かい?',
      row(svg(820, 390, s7c, 'NAと波長の比較。液浸DUVはNA1.35、EUVは0.55。波長はEUVがずっと短い'),
          colw(780, c2('液浸(2003年)', 'レンズとウエハーの間に水の層を入れ、同じ波長のままNAを1.35まで上げた', 'd1', '', 30),
               c2('光学系の大きさ', '最高性能のDUVは高さ1.2 m・重さ1トン以上。EUVの最大の鏡は直径1 m', 'd2', '', 30),
               c2('答え', 'EUVはNAが小さくても、波長がずっと短い', 'd3', 'border-color:#C8611E', 30)), gap=36),
      '出典: ASML「Lenses and mirrors」(概要欄S2)', '''Z: 実はNAだけを見ると、DUVの方が大きいのだ。ASMLは2003年に、レンズとウエハーの間に水の層を入れる液浸を実用化して、同じ波長のままNAを1.35まで上げたのだ。水がないとNAは1を超えられなかったのだ。
M: じゃあ、NA 0.55のEUVは負けているの？
Z: でもEUVは波長が13.5 nmと、ずっと短いのだ。式の波長の効きが大きくて、NAが小さくてもEUVの方が細かい線を描けるのだ。
Z: 光学系も巨大で、最高性能のDUVは高さ1.2 m・重さ1トン以上。EUVの最大の鏡は直径1 mなのだ。''')

# 7d k1を下げる工夫
def pupil(cx, cy, kind, r=46):
    base = f'<circle cx="{cx}" cy="{cy}" r="{r + 16}" fill="#E8E4DB" stroke="#6F7F96" stroke-width="3"/>'
    on = '#C8611E'
    if kind == 'disk':
        return base + f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{on}"/>'
    if kind == 'ring':
        return base + f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{on}" stroke-width="18"/>'
    if kind == 'dipole':
        return base + ''.join(f'<circle cx="{cx + d}" cy="{cy}" r="16" fill="{on}"/>' for d in (-34, 34))
    return base + ''.join(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="14" fill="{on}"/>' for dx in (-28, 28) for dy in (-28, 28))
s7d = ''.join(pupil(100 + i * 190, 100, k) + txt(100 + i * 190, 210, lab, 26, INK, 'middle', 700) for i, (k, lab) in enumerate([('disk', '丸'), ('ring', '輪'), ('dipole', '2点'), ('quad', '4点')]))
slide('k1tools', '02 光で回路を描く', 'k1を下げる工夫',
      row(svg(780, 230, s7d, '光の当て方の形(瞳形状)の模式図。丸、輪、2点、4点'),
          colw(820, c2('光の当て方を変える', '斜めから光を当て、光の形(瞳形状)を変えて、像のコントラストを上げる', 'd1', '', 23),
               c2('形を自在に作る', 'DUVは4000個の鏡で任意の形に(FlexRay)。EUVにも同じ役目(FlexPupil)', 'd2', '', 23),
               c2('原版を計算で設計', 'シミュレーションで原版のパターンを補正する(OPC)', 'd3', '', 23)), gap=40)
      + dash('波長もNAも同じでも、光の当て方で細かさは変わる'),
      '出典: ASML「Pushing k1 further」(概要欄S11)。図は模式図', '''Z: 式の最後のk1は、波長とNA以外の工夫を全部まとめた係数なのだ。小さいほど細かく描けるのだ。
Z: たとえば原版に斜めから光を当てたり、光の形、瞳形状を丸や輪、2点、4点などに変えると、像のコントラストが上がるのだ。
Z: DUV装置のFlexRayは4000個の鏡で好きな形を作れて、EUV装置のFlexPupilも同じ役目なのだ。さらに、原版そのものをシミュレーションで設計して補正するOPCという技術も使うのだ。
M: 装置を変えなくても、光の当て方で細かさが変わるのね。''')


# 8 多重露光
s8a = (''.join(f'<rect x="{30 + i * 50}" y="70" width="26" height="150" fill="{"#C8611E" if i % 2 == 0 else "#1F5FA8"}"/>' for i in range(8))
       + txt(230, 50, '1つの模様を2色に分けて', 26, INK, 'middle', 700) + txt(230, 262, '2回に分けて描く', 26, INK, 'middle', 700))
s8b = (txt(20, 40, '7 nm世代の工程数', 26, INK, 'start', 700)
       + pill(20, 70, 34 / 34 * 380, 60, '#6F7F96') + txt(410, 112, '193 nmで最大34回', 28, INK, 'start', 700)
       + pill(20, 160, 9 / 34 * 380, 60, '#C8611E') + txt(135, 202, 'EUVで9回', 28, INK, 'start', 700))
slide('multi', '02 光で回路を描く', '多重露光という回り道',
      row(svg(460, 290, s8a, '1つの模様を2色に分けて2回描く図'), svg(700, 260, s8b, '工程数の棒グラフ。193ナノメートルで最大34回、EUVで9回'), gap=40)
      + dash('工程が多いほど、時間もお金もかかる'),
      '出典: Tom\'s Hardware(概要欄S5)。工程数の比較', '''Z: 波長を変えずに細かくするには、1つの模様を何回かに分けて描く「多重露光」もあるのだ。193 nmの光で7 nm世代を作ると最大34回の工程が要り、EUVなら9回で済むという比較があるのだ。
M: 工程が多いほど、時間もお金もかかるわね。''')

# 8b EUVとDUVの役割分担
layers = ['#6F9AD1'] * 3 + ['#C8611E'] * 2 + ['#6F9AD1'] * 3
s8c = ''.join(f'<rect x="40" y="{300 - i * 42}" width="420" height="34" rx="6" fill="{c}"/>' for i, c in enumerate(layers))
s8c += txt(480, 300 - 3 * 42 + 26, '最も細かい層 → EUV', 28, DOWN, 'start', 700) + txt(480, 300 - 6 * 42 + 26, 'ほかの層 → DUV', 28, BLUE, 'start', 700) + txt(250, 340, 'チップの層(模式図)', 26, '#4A5A73', 'middle', 700)
slide('roles', '02 光で回路を描く', 'EUVだけで作るわけではない',
      row(svg(820, 360, s8c, 'チップの層のうち、細かい層だけEUV、ほかはDUVで描くことを示す模式図'),
          colw(780, c2('役割分担', 'EUVは最も細かい層に使い、残りはDUVで描く。両方が長く必要', 'd1', '', 30),
               c2('従来のEUV(NXE)', '解像度13 nm。7・5・3 nm世代の土台の層を描いてきた', 'd2', '', 30),
               c2('High-NA(EXE)', '2025〜2026年に量産へ。2 nmのロジック、次にメモリ', 'd3', 'border-color:#C8611E', 30)), gap=36),
      '出典: ASML「EUV lithography systems」(概要欄S13)・製品ページ(S6)', '''Z: EUVは、チップの全部の層を描くわけではないのだ。最も細かい層にEUVを使って、残りの層はいろいろなDUV装置で描くのだ。ASMLは、この両方がこれからも長く必要になると説明しているのだ。
M: 従来のEUVはどこまで使われているの？
Z: 従来のNXEは解像度13 nmで、7 nm、5 nm、3 nmの世代の土台になる層を描いてきたのだ。High-NAのEXEは、2025年から2026年に量産に使われる見込みで、2 nmのロジックから始まって、次にメモリなのだ。''')


# 9 スズ
def f9(x, kind):
    g = f'<rect x="{x}" y="30" width="230" height="260" rx="12" fill="#F4F2ED" stroke="#D3CDC1" stroke-width="3"/>'
    if kind == 0:
        g += '<circle cx="%d" cy="150" r="16" fill="#6F7F96"/>' % (x + 115) + arrow(x + 115, 90, x + 115, 120, INK, 4) + txt(x + 115, 250, '①スズの粒', 26, INK, 'middle', 700) + txt(x + 115, 280, '秒速70 m', 24, DOWN, 'middle', 700)
    elif kind == 1:
        g += '<ellipse cx="%d" cy="150" rx="60" ry="10" fill="#6F7F96"/>' % (x + 115) + '<path d="M%d 60 L%d 140" stroke="#6F9AD1" stroke-width="8"/>' % (x + 20, x + 100) + txt(x + 115, 250, '②平たくつぶす', 26, INK, 'middle', 700) + txt(x + 115, 280, '(弱いレーザー)', 24, DOWN, 'middle', 700)
    else:
        g += '<circle cx="%d" cy="150" r="50" fill="#F2A93B"/><circle cx="%d" cy="150" r="30" fill="#FFF3C2"/>' % (x + 115, x + 115) + '<path d="M%d 60 L%d 130" stroke="#C8611E" stroke-width="12"/>' % (x + 20, x + 90) + txt(x + 115, 250, '③蒸発させる', 26, INK, 'middle', 700) + txt(x + 115, 280, '(強いレーザー)', 24, DOWN, 'middle', 700)
    return g
s9 = f9(10, 0) + arrow(245, 160, 275, 160) + f9(280, 1) + arrow(515, 160, 545, 160) + f9(550, 2)
slide('tin', '03 EUVの光の作り方', 'スズの粒にレーザー',
      svg(800, 320, s9, 'スズの粒が飛び、弱いレーザーで平たくなり、強いレーザーで光る3コマ', 'align-self:center') + dash('溶けたスズの小さな粒を、2回のレーザーで光らせる'),
      '出典: ASML(概要欄S1)。図は模式図', '''Z: EUVの光は、溶けたスズの小さな粒を秒速70 mで飛ばし、弱いレーザーで平たくつぶしてから、強いレーザーで蒸発させて作るのだ。
M: 飛んでいる粒にレーザーを当てるの？すごい精度ね。''')

# 10 5万回 50万K
s10 = (pill(60, 60, 150, 260, '#E8E4DB') + pill(60, 60 + 260 - 70, 150, 70, '#6F7F96') + txt(135, 355, '太陽の表面', 26, INK, 'middle', 700)
       + pill(300, 60, 150, 260, '#E8E4DB') + pill(300, 60 + 20, 150, 240, '#C8611E') + txt(375, 355, 'プラズマ', 26, INK, 'middle', 700) + txt(375, 40, '約50万K', 30, DOWN, 'middle', 700)
       + txt(135, 40, 'これより低い', 24, '#6F7F96', 'middle', 700))
slide('temp', '03 EUVの光の作り方', '1秒5万回、約50万K',
      row(svg(520, 380, s10, '温度の比較。太陽の表面よりプラズマのほうが熱い'), colw(1000, big('くり返し', '1秒に5万回', '', 'd1', '', 64), big('プラズマの温度', '約50万 K', '太陽の表面より熱い。ここから13.5 nmの光が出る', 'd2', '', 64)), gap=40),
      '出典: ASML(概要欄S1)。温度計は大小関係を示す模式図', '''Z: これを1秒に5万回くり返すのだ。できたプラズマは約50万Kで、太陽の表面より熱いのだ。ここから13.5 nmの光が出るのだ。
M: 1秒に5万回…想像が追いつかないわ。''')

# 11 レンズが使えない
s11 = ('<path d="M40 100 H200" stroke="#F2A93B" stroke-width="10"/>' + '<ellipse cx="260" cy="100" rx="40" ry="80" fill="#6F9AD1" opacity=".6"/>' + '<path d="M300 100 H330" stroke="#F2A93B" stroke-width="10" stroke-dasharray="6 8" opacity=".5"/>'
       + txt(260, 220, 'ガラスのレンズ', 26, INK, 'middle', 700) + txt(260, 252, '光が吸収されて消える', 26, DOWN, 'middle', 700)
       + '<path d="M440 60 L530 140" stroke="#F2A93B" stroke-width="10"/><path d="M440 190 Q520 120 600 190" fill="none" stroke="#6F7F96" stroke-width="0"/>'
       + '<path d="M500 160 Q540 110 600 160" fill="none" stroke="#6F7F96" stroke-width="16" stroke-linecap="round"/><path d="M590 140 L700 60" stroke="#F2A93B" stroke-width="10"/>'
       + txt(580, 220, '真空の中で鏡', 26, INK, 'middle', 700) + txt(580, 252, '光をはね返して運ぶ', 26, BLUE, 'middle', 700))
slide('nolens', '03 EUVの光の作り方', 'レンズが使えない',
      svg(780, 310, s11, 'ガラスのレンズでは光が消え、真空中の鏡で光を運ぶ', 'align-self:center') + dash('EUVの光は、ほとんどの物質に吸収される → 装置の中は真空'),
      '出典: ASML「Lenses and mirrors」(概要欄S2)', '''Z: EUVの光は、ほとんどの物質に吸収されてしまうのだ。ガラスのレンズでは光が消えてしまうので、真空の部屋の中で鏡を使って光を運ぶのだ。
M: だから装置の中は真空なのね。''')

# 12 100層の鏡
s12a = (''.join(f'<rect x="40" y="{60 + i * 14}" width="340" height="9" fill="{"#6F9AD1" if i % 2 == 0 else "#C8611E"}"/>' for i in range(16))
        + txt(210, 40, '鏡の断面(薄い層の重なり)', 26, INK, 'middle', 700) + txt(210, 320, '100層を超える', 28, BLUE, 'middle', 700)
       )
s12b = ('<path d="M30 280 H560" stroke="#6F7F96" stroke-width="6"/><path d="M290 280 L300 262 L310 280" fill="#C8611E" stroke="#C8611E" stroke-width="3"/>'
        + txt(295, 240, '一番高い山 1 mm', 28, DOWN, 'middle', 700) + txt(295, 330, 'ドイツの大きさ', 28, INK, 'middle', 700) + '<path d="M30 300 H560" stroke="#D3CDC1" stroke-width="2"/>')
slide('mirror', '03 EUVの光の作り方', '100層を超える鏡',
      row(svg(420, 340, s12a, '鏡の断面。薄い層が100層以上重なる'), svg(590, 350, s12b, '鏡をドイツの大きさに広げても、一番高い山が1ミリメートルという平らさ'), gap=40)
      + dash('層の厚さをそろえて、はね返った光が強め合うようにしている。表面は原子1個分より滑らか'),
      '出典: ASML「Lenses and mirrors」(概要欄S2)。図は模式図', '''Z: 鏡には100層を超える材料が重ねてあるのだ。薄い層それぞれではね返った光が強め合うように、層の厚さをそろえてあるのだ。表面は原子1個分より滑らかで、鏡をドイツの大きさに広げても一番高い山が1 mmという平らさなのだ。
M: 国の大きさで1 mm！''')

# 13 原版も鏡
s13 = ('<path d="M60 70 L330 210" stroke="#F2A93B" stroke-width="10"/>' + arrow(60, 70, 330, 210, '#F2A93B', 10) + '<path d="M330 210 L600 70" stroke="#F2A93B" stroke-width="10"/>' + arrow(330, 210, 600, 70, '#F2A93B', 10)
       + '<rect x="130" y="230" width="400" height="38" fill="#C8611E"/><rect x="130" y="268" width="400" height="60" fill="#D3CDC1"/>'
       + txt(330, 205, '', 20) + txt(330, 252, '反射する膜(欠陥なく重ねる)', 24, '#fff', 'middle', 700) + txt(330, 306, '熱で伸び縮みしにくいガラス', 26, INK, 'middle', 700)
       + txt(330, 360, 'マスク(断面)', 26, INK, 'middle', 700))
slide('mask', '03 EUVの光の作り方', '原版も鏡',
      row(svg(680, 380, s13, '斜めに当たった光がマスクの反射膜ではね返る図と、マスクの断面'),
          colw(900, c2('反射型マスク', '光を通さず、はね返す仕組み', 'd1', '', 32), c2('作り方', '熱で伸び縮みしにくいガラスをとても平らに磨き、その上に反射する膜を欠陥なく重ねる', 'd2', '', 30)), gap=40),
      '出典: Business Insider Japan(概要欄S9)。図は模式図', '''Z: 原版のマスクも光を通さず、はね返す仕組みなのだ。熱で伸び縮みしにくいガラスをとても平らに磨き、その上に反射する膜を欠陥なく重ねて作るのだ。
M: 原版まで鏡でできているのね。''')

# 13c 光学系の精度と熱
s13c = ('<rect x="60" y="60" width="380" height="40" rx="10" fill="#6F9AD1"/>' + txt(250, 90, '鏡(直径 約1 m)', 28, '#fff', 'middle', 700)
        + ''.join(f'<path d="M{x} 100 V170" stroke="#1F5FA8" stroke-width="8"/><circle cx="{x}" cy="180" r="12" fill="#1F5FA8"/>' for x in (110, 190, 270, 350, 410))
        + txt(250, 230, '数千の調整器が位置と向きを補正', 26, BLUE, 'middle', 700)
        + ''.join(f'<path d="M{x} 10 V50" stroke="#F2A93B" stroke-width="6"/>' for x in (130, 250, 370))
        + txt(250, 290, '光が当たり続けて温まる → ゆがむ', 26, DOWN, 'middle', 700))
slide('optics', '03 EUVの光の作り方', '鏡は、温まるだけでもゆがむ',
      row(svg(520, 320, s13c, '鏡の下に並ぶ調整器が、温度によるゆがみを補正する模式図'),
          colw(1000, c2('なぜ補正がいるか', '強い光で光学系が温まる。ミリケルビン、ナノメートルの変化でも不良につながる', 'd1', '', 27),
               c2('どう補正するか', '数千の調整器で、位置と向きをこまかく動かし続ける', 'd2', '', 27),
               c2('精度', '位置はナノメートル単位、鏡の表面は数十ピコメートルの滑らかさ', 'd3', '', 27)), gap=40)
      + dash('補正しながら動く装置'),
      '出典: ASML「Lenses and mirrors」(概要欄S2)。図は模式図', '''Z: 鏡は、並べて終わりではないのだ。強い光を何度も当てると光学系が温まって、ゆがんでしまうのだ。
Z: その変化はミリケルビン、ナノメートルの単位だけれど、それでも不良のチップにつながるのだ。だから数千の調整器で、鏡やレンズの位置と向きをこまかく動かし続けているのだ。
M: 鏡の表面は数十ピコメートルの滑らかさ、位置もナノメートル単位で合わせるのね。
Z: 動きながら補正する装置なのだ。''')


# 13b 装置の光の道
slide('toolmap', '03 EUVの光の作り方', '光の通り道をつなぐと',
      chain(['光源<br>(スズ+レーザー)', '鏡で集める', '反射型のマスク', '縮小する<br>鏡の光学系', 'ウエハー<br>(レジスト)'])
      + dash('光の通り道は、ずっと鏡(と反射するマスク)でつながる。装置の中は真空'),
      '出典: ASML・Business Insider Japan(概要欄S1・S2・S9)をつないだ模式図', '''Z: ここまでの部品をつなぐと、こうなるのだ。スズから出た光を鏡で集め、反射型のマスクではね返し、鏡の光学系で縮めてウエハーに写すのだ。全部が真空の中なのだ。
M: 光の通り道が、ずっと鏡でつながっているのね。''')

# 14 NAとは
def cone(cx, half, col, label):
    a = math.radians(half)
    x1, x2 = cx - 200 * math.tan(a), cx + 200 * math.tan(a)
    return (f'<path d="M{x1:.0f} 40 L{cx} 240 L{x2:.0f} 40 Z" fill="{col}" opacity=".35"/><path d="M{x1:.0f} 40 L{cx} 240 M{x2:.0f} 40 L{cx} 240" stroke="{col}" stroke-width="5"/>'
            + txt(cx, 300, label, 30, INK, 'middle', 700) + '<circle cx="%d" cy="240" r="8" fill="%s"/>' % (cx, col))
s14 = cone(190, 18, '#6F7F96', 'NA 0.33(狭い角度)') + cone(560, 33, '#C8611E', 'NA 0.55(広い角度)') + txt(375, 30, '', 20)
slide('na', '04 High-NAで何が変わるか', 'NA(開口数)とは',
      row(svg(760, 330, s14, '光の円すいを2つ並べる。角度が狭い0.33と、広い0.55'),
          colw(820, c2('NA(開口数)', '光学系がどれだけ広い角度から光を集めて絞れるかを表す数', 'd1', '', 30), c2('広いほど', '細かい形をくっきり結べる', 'd2', '', 32)), gap=40)
      + dash('大きな鏡で、広い角度から光を集める'),
      '出典: ASML「Lenses and mirrors」(概要欄S2)。図は模式図', '''Z: NA(開口数)は、光学系がどれだけ広い角度から光を集めて絞れるかを表す数なのだ。広い角度から光を集めるほど、細かい形をくっきり結べるのだ。
M: 大きな鏡で、広い角度から光を集めるということね。''')

# 15 0.33から0.55
slide('na-num', '04 High-NAで何が変わるか', '0.33から0.55へ',
      grid3([colcard('従来のEUV', ['波長 13.5 nm', 'NA 0.33', '1回の露光で約13 nm'], 'd1', '', 42, 32),
             colcard('High-NA', ['波長 13.5 nm(同じ)', 'NA 0.55', '1回の露光で約8 nm'], 'd2', 'border-color:#C8611E', 42, 32),
             colcard('光学系', ['鏡はZEISSと共同開発', '最大の鏡は直径約1 m', '位置はナノメートル単位で調整'], 'd3', '', 42, 32)])
      + dash('波長はそのまま。分母のNAだけを大きくした'),
      '出典: imec・Tom\'s Hardware・ASML(概要欄S2・S4・S5)', '''Z: 従来のEUVはNA 0.33で、1回の露光で約13 nmだったのだ。High-NAはNA 0.55で約8 nmなのだ。光学系は最大の鏡が直径1 mほどもあって、ZEISSと一緒に作っているのだ。
M: 波長はそのままで、分母だけ大きくしたのね。''')

# 16 1.7と2.9
s16 = ('<rect x="60" y="40" width="270" height="270" fill="#6F7F96" opacity=".85"/>' + txt(195, 185, '従来', 40, '#fff', 'middle', 700)
       + f'<rect x="460" y="{40 + 270 - 270 / 1.7:.0f}" width="{270 / 1.7:.0f}" height="{270 / 1.7:.0f}" fill="#C8611E"/>' + txt(540, 270, '1.7分の1', 28, '#fff', 'middle', 700)
       + arrow(335, 175, 450, 175, INK, 6) + txt(195, 340, '縦×横', 26, INK, 'middle', 700) + txt(540, 340, '面積は約2.9分の1', 26, DOWN, 'middle', 700))
slide('area', '04 High-NAで何が変わるか', '1.7倍と2.9倍の関係',
      row(svg(680, 360, s16, '正方形の縦と横をそれぞれ1.7分の1にすると、面積は約2.9分の1'),
          colw(900, c2('線の細さ', 'NAは 0.55 ÷ 0.33 ≒ 1.7倍 → 線は約1.7分の1', 'd1', '', 32), c2('面積', '縦も横も1.7分の1 → 1.7 × 1.7 ≒ 2.9分の1。同じ面積に約2.9倍のトランジスタ', 'd2', '', 30), c2('おまけ', '像のくっきりさ(コントラスト)も40%上がる', 'd3', '', 30)), gap=40),
      '出典: ASML(概要欄S6)', '''Z: NAは0.55÷0.33で約1.7倍、だから線も約1.7分の1なのだ。縦も横も1.7分の1になると、面積は縦×横だから、1.7×1.7で約2.9分の1なのだ。同じ面積に約2.9倍のトランジスタを置けるのだ。
M: 冒頭の数字がつながったわ。像のくっきりさ(コントラスト)も40%上がるそうね。''')

# 17 1回で描ける
slide('one-pass', '04 High-NAで何が変わるか', '1回で描ける意味',
      row(colcard('従来機', ['細かい層は、何回かに分けて描く', '露光① → 露光② → …'], 'd1', '', 42, 32),
          '<p class="lead b700 center" style="align-self:center">▶</p>',
          colcard('High-NA', ['同じ層を、1回で描く', '露光①'], 'd2', 'border-color:#C8611E', 42, 32), gap=24)
      + dash('工程が減れば、時間も手間も減る。重ねる位置のずれの心配も減る'),
      '出典: imec(概要欄S4)', '''Z: 従来機で何回かに分けて描いていた細かい層を、1回で描けるようになるのが狙いなのだ。工程が減れば、時間も手間も減るのだ。
M: 何回も描くと、重ねる位置がずれる心配もあるものね。''')

# 18 向きで縮め方
s18 = ('<rect x="40" y="70" width="300" height="220" fill="#6F7F96" opacity=".6"/>' + txt(190, 190, '従来の範囲', 28, '#fff', 'middle', 700)
       + '<rect x="420" y="70" width="300" height="110" fill="#C8611E"/>' + '<rect x="420" y="180" width="300" height="110" fill="#F2A93B"/>' + txt(570, 135, '1回目', 28, '#fff', 'middle', 700) + txt(570, 245, '2回目', 28, INK, 'middle', 700)
       + txt(570, 330, 'つなぎ合わせる', 26, INK, 'middle', 700) + txt(190, 330, '1回で全部', 26, INK, 'middle', 700) + arrow(345, 180, 410, 180, INK, 6) + txt(380, 60, '範囲は半分', 24, DOWN, 'middle', 700))
slide('aniso', '04 High-NAで何が変わるか', '向きで縮め方を変える',
      row(colw(760, big('縮小率', '横 1/4 ・ 縦 1/8', '向きで変える特殊な光学系', 'd1', '', 56)), svg(780, 350, s18, '1回に写せる範囲が半分になり、2回に分けてつなぎ合わせる図'), gap=40)
      + dash('つなぎ目をきれいに合わせるのが、新しい課題'),
      '出典: imec(概要欄S4)。縦横で倍率が違う理由は出典になく、ここでは触れない', '''Z: High-NAでは、横は4分の1、縦は8分の1と、向きで縮小率を変える特殊な光学系を使うのだ。そのぶん1回に写せる範囲は従来の半分になり、大きなチップは2回に分けてつなぎ合わせるのだ。
M: つなぎ目をきれいに合わせるのが新しい課題ね。''')

# 18b 焦点深度
def beam(cx, half, rng, col, label):
    a = math.radians(half); t = math.tan(a)
    ln = ''.join(f'<path d="M{cx - 200 * t * sg:.0f} 20 L{cx + 200 * t * sg:.0f} 240 M{cx + 200 * t * sg:.0f} 20 L{cx - 200 * t * sg:.0f} 240" stroke="{col}" stroke-width="5" fill="none"/>' for sg in [1])
    return (ln + f'<rect x="{cx - 70}" y="{130 - rng / 2}" width="140" height="{rng}" fill="{col}" opacity=".3"/>'
            + txt(cx, 285, label, 28, INK, 'middle', 700) + txt(cx, 322, '色の帯=ピントが合う範囲', 24, col, 'middle', 700))
s18b = beam(190, 18, 100, '#6F7F96', 'NA 0.33') + beam(560, 33, 36, '#C8611E', 'NA 0.55')
slide('dof', '04 High-NAで何が変わるか', 'ピントの合う深さをNAで比べる',
      row(svg(820, 340, s18b, '広い角度から集めるほど、ピントの合う範囲が狭くなる図'),
          colw(800, c2('焦点深度とNA', 'ピントの合う深さは、NAの2乗に反比例して浅くなる', 'd1', '', 30), c2('0.33から0.55にすると', 'ピントの合う範囲は、従来の2〜3分の1になると予測されている(imec)', 'd2', '', 30), c2('なぜ', '広い角度から光を集めるほど、ピントの前後ですぐボケるから', 'd3', '', 30)), gap=40),
      '出典: imec(概要欄S4)。予測を含む。図は模式図', '''Z: ピントの合う深さは、NAの2乗に反比例して浅くなるのだ。0.33から0.55にすると、従来の2〜3分の1になると予測されているのだ。
M: 細かく描ける代わりに、ピントの余裕は減るのね。
Z: 光を広い角度から集めるほど、ピントの前後ですぐボケるからなのだ。''')

# 19 新しい難しさ
s19 = ('<path d="M40 200 H300" stroke="#6F7F96" stroke-width="3"/><path d="M170 40 L120 200 M170 40 L220 200" stroke="#F2A93B" stroke-width="5" fill="none"/>'
       + '<rect x="100" y="188" width="140" height="24" fill="#6F9AD1" opacity=".8"/>' + txt(170, 250, 'ピントが合う幅', 24, INK, 'middle', 700))
s19b = (''.join(f'<rect x="{30 + i * 44}" y="40" width="22" height="130" fill="{BLUE}"/>' for i in range(5)) + '<rect x="118" y="90" width="22" height="30" fill="#fff"/>' + '<rect x="206" y="40" width="44" height="130" fill="#C8611E"/>'
        + txt(140, 215, '切れる・つながる', 24, DOWN, 'middle', 700))
slide('hard', '04 High-NAで何が変わるか', '新しい難しさ',
      grid3([f'<div class="card enter d1" style="gap:10px; align-items:center">{svg(320, 270, s19, "ピントの合う幅が狭くなる図")}<p class="text" style="font-size:28px; line-height:1.45">焦点深度はNAの2乗で浅くなり、従来の2〜3分の1と予測</p></div>',
             big('レジストの厚さ', '20 nm未満', 'レジストも薄くする必要がある', 'd2', '', 52),
             f'<div class="card enter d3" style="gap:10px; align-items:center">{svg(320, 270, s19b, "線が切れたりつながったりする欠陥")}<p class="text" style="font-size:28px; line-height:1.45">光の粒の数が少ないと「確率的な欠陥」が増えやすい</p></div>'])
      + dash('細かくなるほど、偶然の影響が出てくる'),
      '出典: imec(概要欄S4)。予測を含む。図は模式図', '''Z: ピントの合う深さ(焦点深度)はNAの2乗で浅くなり、従来の2〜3分の1になると予測されているのだ。だからレジストも20 nmより薄くする必要があるのだ。
Z: 光の粒の数が少ないと、ところどころ線が切れたりくっついたりする「確率的な欠陥」も増えやすいのだ。
M: 細かくなるほど、偶然の影響が出てくるのね。''')

# 19b ウエハーステージ
s19b2 = (pill(40, 120, 230, 120, '#F2A93B', '', 26) + txt(155, 170, '露光中', 28, INK, 'middle', 700) + txt(155, 208, 'ウエハー①', 26, INK, 'middle', 700)
         + pill(330, 120, 230, 120, '#6F9AD1', '', 26) + txt(445, 170, '位置を測定中', 28, INK, 'middle', 700) + txt(445, 208, 'ウエハー②', 26, INK, 'middle', 700)
         + txt(300, 60, '2枚のテーブルを同時に動かす(TWINSCAN)', 28, INK, 'middle', 700)
         + arrow(300, 270, 300, 310, INK, 5) + txt(300, 350, '測定が終わったら入れ替える', 26, INK, 'middle', 700))
slide('stage', '04 High-NAで何が変わるか', '精密さと速さを両立する機械',
      row(svg(640, 380, s19b2, '2枚のウエハーテーブルで、露光と測定を同時に行う模式図'),
          colw(940, c2('ウエハーの台', '磁気で浮かせた台が最大7 g(重力の7倍)で動く', 'd1', '', 30),
               c2('位置の測定', '毎秒2万回、精度は約60ピコメートル(シリコン原子より小さい)', 'd2', '', 30),
               c2('原版との同期', '原版とウエハーは逆向きに動き、ナノ秒の精度で同期', 'd3', '', 30)), gap=36),
      '出典: ASML「Mechanics & mechatronics」(概要欄S10)。図は模式図', '''Z: 光学系だけでなく、機械も極限なのだ。ウエハーを載せる台は、磁気で浮かせたまま最大で重力の7倍の加速度で動くのだ。それでも振動や発熱はほとんど起きないのだ。
Z: ASMLは2000年から、2枚のウエハーテーブルを同時に動かすTWINSCANという方式を使っているのだ。1枚を露光している間に、もう1枚の位置を測っておくから、速く処理できるのだ。
M: 位置はどのくらい正確に測るの？
Z: 毎秒2万回測って、精度は約60ピコメートル、シリコン原子より小さいのだ。原版とウエハーも逆向きに動きながら、ナノメートルとナノ秒の精度で足並みをそろえるのだ。''')

# 19c 計測
s19c = ('<rect x="40" y="200" width="340" height="30" rx="6" fill="#6F7F96"/>'
        + ''.join(f'<rect x="{60 + i * 40}" y="176" width="20" height="24" fill="#4A5A73"/>' for i in range(8))
        + '<path d="M80 40 L200 176" stroke="#F2A93B" stroke-width="6"/><path d="M200 176 L320 40" stroke="#F2A93B" stroke-width="6" stroke-dasharray="10 8"/>'
        + txt(210, 270, '光の反射パターンから形を割り出す', 26, INK, 'middle', 700) + txt(210, 308, 'YieldStar', 28, BLUE, 'middle', 700)
        + '<rect x="500" y="200" width="340" height="30" rx="6" fill="#6F7F96"/>'
        + ''.join(f'<circle cx="{560 + i * 70}" cy="{60 + (i % 3) * 34}" r="8" fill="#C8611E"/><path d="M{560 + i * 70} {70 + (i % 3) * 34} V196" stroke="#C8611E" stroke-width="3" stroke-dasharray="6 6"/>' for i in range(4))
        + txt(670, 270, '電子の散らばり方から欠陥を探す', 26, INK, 'middle', 700) + txt(670, 308, 'HMI', 28, DOWN, 'middle', 700))
slide('metro', '04 High-NAで何が変わるか', '描いたあとも、すぐ測る',
      row(svg(880, 340, s19c, '光の回折で形を測るYieldStarと、電子線で欠陥を探すHMIの模式図'),
          colw(740, c2('何を測るか', '層の重なりのずれ(オーバーレイ)と、ピント', 'd1', '', 27),
               c2('光で測る', '繰り返し模様に光を当て、反射パターンで判断(YieldStar)', 'd2', '', 27),
               c2('電子で測る', '電子線で1つ1つの欠陥を探す(HMI)', 'd3', '', 27)), gap=40)
      + dash('データはすぐ装置に戻り、次の露光を補正する'),
      '出典: ASML「Measuring accuracy」(概要欄S12)。図は模式図', '''Z: 描いたあとの確認も大事なのだ。ASMLは、光の反射の仕方から形を割り出すYieldStarと、電子線で1つ1つの欠陥を探すHMIの2つを使っているのだ。
Z: 測るのは、2つの層の重なりのずれ、オーバーレイと、ピントの合い具合などなのだ。測ったデータは製造ラインの中で、すぐ露光装置に戻されて、補正に使われるのだ。
M: 描いて、測って、直して、をくり返しているのね。''')


# 20b ASML公表の仕様(自作図)
rows = [('NXE:3800E', '0.33', 13, 220, '#6F7F96', '30'), ('EXE:5000', '0.55', 8, 110, '#6F9AD1', '50'), ('EXE:5200B', '0.55', 8, 175, '#C8611E', '50')]
s20b = txt(20, 40, '装置', 26, '#4A5A73', 'start', 700) + txt(260, 40, 'NA', 26, '#4A5A73', 'start', 700) + txt(380, 40, '解像度(小さいほど細かい)', 26, '#4A5A73', 'start', 700) + txt(930, 40, '1時間の処理枚数(以上)', 26, '#4A5A73', 'start', 700)
for i, (nm, na, res, wph, col, dose) in enumerate(rows):
    y = 70 + i * 110
    s20b += txt(20, y + 48, nm, 30, INK, 'start', 700) + txt(260, y + 48, na, 30, INK, 'start', 700)
    s20b += pill(380, y + 8, res * 30, 56, col) + txt(380 + res * 30 + 14, y + 48, f'{res} nm', 30, INK, 'start', 700)
    s20b += pill(930, y + 8, wph * 2, 56, col) + txt(930 + wph * 2 + 14, y + 48, f'{wph}枚', 30, INK, 'start', 700)
slide('specs', '05 各社の動き', 'ASMLが公表している仕様',
      svg(1500, 420, s20b, 'ASML公表の仕様。NXE:3800EはNA0.33で13nm、毎時220枚以上。EXE:5000はNA0.55で8nm、110枚以上。EXE:5200BはNA0.55で8nm、175枚以上')
      + dash('NAを上げると8 nm。5200Bで処理枚数も増えた(露光量の条件は機種で違う)'),
      '出典: ASML製品ページ(概要欄S6)。図はASMLの数字を自作の図に描き直したもの', '''Z: ASMLが公表している仕様を並べてみるのだ。従来のNXE:3800EはNAが0.33で解像度は13 nm、1時間に220枚以上なのだ。
Z: High-NAの1号機EXE:5000はNAが0.55で解像度は8 nm、1時間に110枚以上。後継のEXE:5200Bは同じ8 nmのまま175枚以上まで増えたのだ。
M: 処理枚数の比べ方には注意ね。露光量の条件が機種で違うのよね。
Z: そうなのだ。従来機は30、High-NAの2機種は50 mJ/cm²という条件の数字なのだ。''')

# 20 速さと値段
s20 = (txt(20, 40, '1時間に処理できるウエハー(枚)', 26, INK, 'start', 700)
       + pill(20, 70, 175 * 3, 56, '#C8611E') + txt(20 + 175 * 3 + 14, 112, 'EXE:5200B 175', 28, INK, 'start', 700)
       + pill(20, 150, 160 * 3, 56, '#6F9AD1') + txt(20 + 160 * 3 + 14, 192, '次の機種 160(つなぎ合わせあり)', 28, INK, 'start', 700)
       + pill(20, 230, 190 * 3, 56, '#6F7F96') + txt(20 + 190 * 3 + 14, 272, '次の機種 190(なし)※目標', 28, INK, 'start', 700))
slide('speed', '05 各社の動き', '速さと値段',
      row(svg(1100, 320, s20, '1時間あたりの処理枚数。175枚、次の機種は160枚と190枚'), big('価格', '約3億8000万ドル', 'EXE:5200B', 'd1', 'flex:1', 44), gap=32)
      + dash('高い装置ほど、たくさん処理しないと元が取れない'),
      '出典: Tom\'s Hardware(概要欄S5)。次の機種の数字は目標', '''Z: 最新のEXE:5200Bは1時間に175枚のウエハーを処理でき、価格は約3億8000万ドルなのだ。次の機種は、つなぎ合わせありで1時間160枚、なしで190枚を目指しているのだ。
M: 高い装置ほど、たくさん処理しないと元が取れないわね。''')

# 21 Intel
s21 = ('<path d="M60 150 H700" stroke="#6F7F96" stroke-width="6"/>' + ''.join(f'<circle cx="{x}" cy="150" r="14" fill="#C8611E"/>' for x in (160, 600))
       + txt(160, 100, '2025年12月', 30, INK, 'middle', 700) + txt(160, 210, '受け入れ試験完了', 28, INK, 'middle', 700)
       + txt(600, 100, '2027年', 30, INK, 'middle', 700) + txt(600, 210, '14Aのリスク生産(目指す)', 28, INK, 'middle', 700))
slide('intel', '05 各社の動き', 'Intel',
      svg(760, 280, s21, '2025年12月に受け入れ試験完了、2027年に14Aのリスク生産を目指す年表', 'align-self:center') + dash('14A世代の最も細かい層に使う予定'),
      '出典: Tom\'s Hardware(概要欄S5)。2027年は目標', '''Z: Intelは2025年12月に受け入れ試験を終えたのだ。14A世代の最も細かい層に使う予定で、2027年にリスク生産を目指しているのだ。
M: 一番乗りを狙っているのね。''')

# 22 Samsung, SK hynix
slide('samsung-hynix', '05 各社の動き', 'Samsung と SK hynix',
      row(colcard('Samsung', ['1台目を受け取った', '2026年前半に2台目を入れる計画', '1.4 nm世代向け'], 'd1', '', 42, 30),
          colcard('SK hynix', ['メモリメーカーで初めて', '商用機を設置した'], 'd2', 'border-color:#C8611E', 42, 30), gap=40)
      + dash('計算用のチップだけでなく、メモリでも使う'),
      '出典: Tom\'s Hardware(概要欄S5)。計画を含む', '''Z: Samsungは1台目を受け取り、2026年前半に2台目を1.4 nm世代向けに入れる計画なのだ。SK hynixはメモリメーカーで初めて商用機を設置したのだ。
M: 計算用のチップだけじゃなく、メモリでも使うのね。''')

# 23 TSMC
slide('tsmc', '05 各社の動き', 'TSMCは別の作戦',
      row(colcard('高い新装置を早く入れる', ['High-NAで1回に描く'], 'd1', '', 40, 30),
          colcard('今の装置で2回描く', ['従来のEUVで2回描けば8 nmに届く', 'その方が安いかもしれない(分析)'], 'd2', 'border-color:#C8611E', 40, 30), gap=40)
      + dash('TSMCはA16とA14ではHigh-NAを使わないと明言。導入は1 nm級のA10、2029〜2030年ごろという見方'),
      '出典: Tom\'s Hardware(概要欄S5)。見方・分析を含む', '''Z: TSMCはA16とA14ではHigh-NAを使わないと明言しているのだ。導入は1 nm級のA10、2029〜2030年ごろという見方があるのだ。
Z: 従来のEUVで2回描けば8 nmに届き、その方が安いかもしれないという分析もあるのだ。
M: 高い装置を早く使うか、今ある装置で工夫するか、作戦が分かれているのね。''')

# 24 Hyper-NA
x = lambda na: 60 + (na - 0.3) / 0.6 * 640
s24 = ('<path d="M60 170 H700" stroke="#6F7F96" stroke-width="6"/>'
       + ''.join(f'<circle cx="{x(v):.0f}" cy="170" r="14" fill="{c}"/>' + txt(x(v), 130, str(v), 30, INK, 'middle', 700) + txt(x(v), 225, lab, 24, INK, 'middle', 700)
                 for v, c, lab in [(0.33, '#6F7F96', 'EUV'), (0.55, '#C8611E', 'High-NA'), (0.75, '#1F5FA8', 'Hyper-NA')])
       + f'<circle cx="{x(0.85):.0f}" cy="170" r="14" fill="none" stroke="#1F5FA8" stroke-width="4" stroke-dasharray="6 5"/>' + txt(x(0.85), 130, '0.85', 30, '#6F7F96', 'middle', 700) + txt(x(0.85), 262, '検討中', 24, '#6F7F96', 'middle', 700))
slide('hyper', '05 各社の動き', 'その先のHyper-NA',
      svg(760, 280, s24, 'NAの数直線。0.33、0.55、0.75、点線で0.85') + row(c2('推定価格', '1台約7億2000万ドルという推定', 'd1', '', 30), c2('時期', 'ASMLの元CTOは「2030年ごろから見えてくる機会」と話している', 'd2', '', 30), gap=32).replace('<div class="row', '<div class="row', 1),
      '出典: Tom\'s Hardware(概要欄S5)。推定・発言を含む', '''Z: さらに先には、NAを0.75に上げる「Hyper-NA」の計画もあるのだ。0.85も検討中で、1台約7億2000万ドルという推定もあるのだ。
Z: ASMLの元CTOは、2030年ごろから見えてくる機会だと話しているのだ。
M: 式の分母を、まだ大きくするつもりなのね。''')

# 24d 年表
yx = lambda y: 80 + (y - 2025) * 250
s24d = ('<path d="M60 170 H1620" stroke="#6F7F96" stroke-width="6"/>'
        + ''.join(txt(yx(y), 215, str(y), 28, '#6F7F96', 'middle', 700) + f'<path d="M{yx(y)} 160 V180" stroke="#6F7F96" stroke-width="4"/>' for y in range(2025, 2032))
        + ''.join(f'<circle cx="{x:.0f}" cy="170" r="13" fill="{c}"/>' + txt(x, yy, l1, 28, INK, 'middle', 700) + txt(x, yy + 34, l2, 24, '#6F7F96', 'middle', 700)
                  for x, yy, c, l1, l2 in [(yx(2025.95), 110, '#C8611E', 'Intel', '2025年12月 受け入れ試験'), (yx(2026.3), 300, '#C8611E', 'Samsung', '2026年前半 2台目'),
                                           (yx(2027.3), 110, '#C8611E', 'Intel 14A', '2027年 リスク生産(目指す)'), (yx(2029.5), 300, '#1F5FA8', 'TSMC A10', '2029〜2030年ごろ(見方)'),
                                           (yx(2030.3), 110, '#9FB4D6', 'Hyper-NA', '2030年ごろから(元CTO)')]))
slide('roadmap', '05 各社の動き', '各社の動きを年表にすると',
      svg(1664, 380, s24d, '各社のHigh-NAの時期を並べた年表') + dash('実績(受け入れ試験)と、目標・見方・計画が混ざっている'),
      '出典: Tom\'s Hardware(概要欄S5)。時期の位置は年を等間隔にした模式図', '''Z: ここまでの各社の動きを、年表にまとめるのだ。2025年12月にIntelが受け入れ試験を終え、2026年前半にSamsungが2台目、2027年にIntelの14Aがリスク生産、2029〜2030年ごろにTSMCのA10、2030年ごろからHyper-NAという見方なのだ。
M: 実績と、これからの目標や見方が混ざっているのね。''')

# 25 ASMLとZEISS
slide('asml-zeiss', '06 支える会社', 'ASMLとZEISS',
      row(colcard('ASML(オランダ)', ['High-NA装置のメーカー'], 'd1', '', 42, 32), colcard('ZEISS(ドイツ)', ['光を写す鏡の光学系を', 'ASMLと一緒に開発'], 'd2', 'border-color:#C8611E', 42, 32), gap=40)
      + dash('1社で全部作っているわけではない'),
      '出典: ASML製品ページ(概要欄S6)。会社の紹介であり、売買をすすめるものではありません', '''Z: High-NAの装置を作っているのはオランダのASMLで、光を写す鏡の光学系はドイツのZEISSと一緒に開発しているのだ。
M: 1社で全部作っているわけじゃないのね。''')

# 26 レーザーテック
s26 = (pill(60, 60, 220, 90, '#2A3B57', 'マスク', 30) + '<circle cx="170" cy="105" r="8" fill="#C8611E"/>' + txt(170, 190, '小さな傷', 26, DOWN, 'middle', 700)
       + arrow(285, 105, 340, 105, INK, 6) + ''.join(pill(360 + (i % 3) * 110, 50 + (i // 3) * 80, 90, 60, '#6F7F96') + f'<circle cx="{405 + (i % 3) * 110}" cy="{80 + (i // 3) * 80}" r="7" fill="#C8611E"/>' for i in range(6))
       + txt(520, 250, '全部のチップに写る', 28, DOWN, 'middle', 700))
slide('lasertec', '06 支える会社', '日本の会社①:マスクの検査',
      row(svg(740, 300, s26, 'マスクの小さな傷が、全部のチップに写るイラスト'), colw(860, c2('レーザーテック', 'EUVの光を使ってマスクの欠陥を調べる装置を作っている', 'd1', '', 30), c2('ACTIS A300', 'High-NAに向けた微細化にも対応するとしている', 'd2', '', 30)), gap=40)
      + dash('原版に傷があったら、全部のチップに写ってしまう'),
      '出典: 電波新聞デジタル(概要欄S7)。会社の紹介であり、売買をすすめるものではありません', '''Z: 日本ではレーザーテックが、EUVの光を使ってマスクの欠陥を調べる装置を作っているのだ。ACTIS A300は、High-NAに向けた微細化にも対応するとしているのだ。
M: 原版に傷があったら、全部のチップに写ってしまうものね。''')

# 27 材料
slide('materials', '06 支える会社', '日本の会社②:材料',
      row(colcard('マスクブランクス', ['マスクの元になる板', 'HOYAとAGCの2社で9割超(調査会社の推計)'], 'd1', '', 40, 30),
          colcard('レジスト', ['東京応化工業:EUV向けも作る新しい製造棟', '2026年11月から稼働予定と発表'], 'd2', 'border-color:#C8611E', 40, 30), gap=40)
      + dash('装置だけでなく、材料にも日本の会社が多い'),
      '出典: 調査の推計・発表(概要欄S8・S9)。稼働の実績は未確認。売買をすすめるものではありません', '''Z: マスクの元になる板「マスクブランクス」は、HOYAとAGCの2社で9割を超えるという調査があるのだ。
Z: レジストでは東京応化工業が、EUV向けも作る新しい製造棟を2026年11月から動かす予定と発表していたのだ。
M: 装置だけじゃなく、材料にも日本の会社が多いのね。''')

# 27b 使った公開資料
src = [('S1', 'ASML 技術解説', 'EUVの光の作り方'), ('S2', 'ASML 技術解説', '鏡・真空・NA'), ('S3', 'ASML 技術解説', '波長の歴史'),
       ('S4', 'imecの記事', 'NA 0.55の効果と課題'), ('S5', 'Tom\'s Hardware', 'ロードマップ・各社'), ('S6', 'ASML 製品ページ', '仕様・1.7倍・2.9倍'),
       ('S7', '電波新聞デジタル', 'マスク検査装置'), ('S8', 'EE Times Japan', 'レジスト製造棟'), ('S9', 'Business Insider Japan', 'マスクブランクス'),
       ('S10', 'ASML 技術解説', '機械・ステージ'), ('S11', 'ASML 技術解説', 'k1を下げる工夫'), ('S12', 'ASML 技術解説', '計測'), ('S13', 'ASML EUV製品の概要', '役割分担')]
slide('sources', '07 まとめ', 'この動画で使った公開資料',
      '<div class="grid-4" style="width:1664px; gap:16px">' + ''.join(f'<div class="card enter d{min(i // 4 + 1, 4)}" style="gap:2px; padding:10px 20px"><p class="label">{a}</p><p class="card-title" style="font-size:28px">{b}</p><p class="text" style="font-size:24px">{c}</p></div>' for i, (a, b, c) in enumerate(src)) + '</div>'
      + dash('リンクは概要欄に載せています。数字は出典のままです'),
      '出典の一覧: 概要欄(S1〜S13)', '''Z: この動画で使った公開資料を、まとめて示しておくのだ。装置メーカーの技術解説や製品ページ、研究機関の記事、報道などなのだ。リンクは概要欄に載せているのだ。
M: 自分で確かめたくなったら、ここから読めるのね。''')

# 28 3行まとめ
slide('summary', '07 まとめ', '3つの要点',
      grid3([tcard(1, 1, '描ける細かさは「k1×波長÷NA」で決まる'), tcard(2, 2, 'High-NAは波長はそのままでNAを0.33から0.55にし、約13 nmを約8 nmにした'), tcard(3, 3, '代わりにピントが浅く、1回に写せる範囲が半分になる、という新しい課題もある')]),
      '学習用の解説です。特定の銘柄の売買をすすめるものではありません', '''Z: 1つ目、描ける細かさは「k1×波長÷NA」で決まる。2つ目、High-NAは波長はそのままでNAを0.33から0.55にし、約13 nmを約8 nmにした。3つ目、代わりにピントが浅く、1回に写せる範囲が半分になる、という新しい課題もあるのだ。
M: 式1本で、3.8億ドルの理由が分かったわ。''')

# 29 締め
s29 = ('<path d="M100 470 Q395 360 690 470" fill="none" stroke="#6F9AD1" stroke-width="20" stroke-linecap="round"/><path d="M395 200 L395 330" stroke="#F2A93B" stroke-width="10" stroke-dasharray="14 10"/>'
       + '<rect x="290" y="340" width="210" height="110" rx="12" fill="#2A3B57" stroke="#F2A93B" stroke-width="4"/>' + txt(395, 405, 'チップ', 36, '#F4F2ED', 'middle', 700) + txt(395, 150, '光と鏡', 40, '#A9B4C4', 'middle', 700))
slide('closing', '07 まとめ', 'ニュースの裏にある光と鏡',
      row(svg(780, 520, s29, 'チップの上に光と鏡のイラスト'), colw(820, c2('次に「何ナノのチップ」というニュースを見たら', '裏にある光と鏡の話を思い出してほしい', 'd1', '', 34), c2('この動画について', '特定の銘柄をすすめる動画ではありません。投資は自分で調べて判断してください', 'd2', '', 30), c2('チャンネル', 'チャンネル登録もよろしくお願いします', 'd3', '', 30)), gap=40),
      '学習用の解説です。特定の銘柄の売買をすすめるものではありません。音声: VOICEVOX:ずんだもん / VOICEVOX:四国めたん',
      '''Z: 次に「何ナノのチップ」というニュースを見たら、裏にある光と鏡の話を思い出してほしいのだ。
M: 特定の銘柄をすすめる動画ではないから、投資は自分で調べて判断してね。''')

write(OUT, 'High-NA EUV露光', {
    's1': ('導入', 'cover'), 's2': ('光で回路を描く', 'exposure'), 's3': ('EUVの光の作り方', 'tin'), 's4': ('High-NAで何が変わるか', 'na'),
    's5': ('各社の動き', 'speed'), 's6': ('支える会社', 'asml-zeiss'), 's7': ('まとめ', 'summary')}, 40)
