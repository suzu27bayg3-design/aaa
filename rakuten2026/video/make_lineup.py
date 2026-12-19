"""台本4「打順は何点動かすか マルコフ連鎖で楽天の打順を計算」本編(1920x1080, 約4分35秒)。
使い方: python3 make_lineup.py rakuten2026_lineup.mp4
数値は台本(9! = 362,880通りをマルコフ連鎖で計算した結果)。選手写真は使わない。
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vlib as V
from mlib import *
from vlib import header, hbars, f3

OUT = sys.argv[1]
W, H = V.W, V.H
set_footer('出典: NPB公式記録 npb.jp/bis/2026  ・ 得点は公式記録からマルコフ連鎖で算出した推定値')

P = [('辰己', 568, .342, .402), ('村林', 536, .320, .331), ('黒川', 491, .316, .314), ('中島', 468, .333, .382),
     ('マッカスカー', 406, .320, .494), ('浅村', 333, .315, .343), ('太田', 285, .255, .265), ('宗山', 272, .342, .453), ('平良', 266, .284, .386)]
NAMES = [p[0] for p in P]
BEST = ['浅村', '辰己', 'マッカスカー', '宗山', '中島', '黒川', '平良', '村林', '太田']
WORST = ['太田', '黒川', '村林', '浅村', '平良', '宗山', 'マッカスカー', '中島', '辰己']
EXAMPLE = ['中島', '宗山', '辰己', 'マッカスカー', '村林', '浅村', '黒川', '平良', '太田']
TOP3 = {'辰己', 'マッカスカー', '宗山'}
# 上位1%(3,628通り)で各選手が入った打順の割合(台本の表)
SLOT = {'辰己': [32, 26, 15, 14, 9, 3, 1, 0, 0], 'マッカスカー': [6, 19, 30, 25, 13, 6, 1, 0, 0], '宗山': [15, 12, 13, 30, 23, 7, 1, 0, 0],
        '中島': [8, 18, 18, 17, 19, 11, 4, 2, 2], '浅村': [23, 8, 6, 4, 6, 13, 13, 14, 12], '黒川': [6, 17, 17, 7, 9, 11, 8, 9, 15],
        '平良': [0, 0, 0, 2, 12, 30, 35, 19, 2], '村林': [11, 0, 0, 1, 8, 13, 17, 25, 24], '太田': [0, 0, 0, 0, 0, 6, 19, 29, 45]}

def lineup_card(d, x, y, names, title, a, hl=(), col=GOLD, w=420, sub=None):
    h = 125 + 9 * 56
    box(d, x, y, w, h, a, col=col)
    text(d, (x + w / 2, y + 45), title, 34, MUTED if col == GRID else col, a, 'mm')
    if sub: text(d, (x + w / 2, y + 85), sub, 26, MUTED, a, 'mm')
    for i, n in enumerate(names):
        yy = y + 130 + i * 56
        text(d, (x + 40, yy), f'{i + 1}', 32, MUTED, a, 'lm')
        text(d, (x + 100, yy), n, 36, GOLD if n in hl else FG, a, 'lm')

def s_hook(d, t, dur):
    a = fade(t, .2, .4)
    rnd = random.Random(int(t * 5) if t < 9 else 999)
    order = NAMES[:]; rnd.shuffle(order)
    lineup_card(d, 260, 200, order, '打順', a, col=GRID)
    text(d, (1250, 380), '9人の並べ方', 50, MUTED, fade(t, .8, .4), 'mm')
    text(d, (1250, 500), '9! = 362,880', 100, GOLD, fade(t, 1.4, .5), 'mm')
    text(d, (1250, 620), '通り', 50, MUTED, fade(t, 1.4, .5), 'mm')
    narr(d, t, dur, '9人の並べ方は362,880通り。その全部を計算したら、楽天の得点はどれだけ変わるのか。')

def s_nine(d, t, dur):
    header(d, t, '使う9人', '2026年の楽天で打席が多い9人 ・ 守備位置や実際の起用は考えない')
    x0, x1, y0, y1 = 420, 1500, 250, 770
    xl, xh, yl, yh = .24, .36, .25, .52
    X = lambda v: x0 + (v - xl) / (xh - xl) * (x1 - x0)
    Y = lambda v: y1 - (v - yl) / (yh - yl) * (y1 - y0)
    a = fade(t, .3, .5)
    d.rectangle([x0, y0, x1, y1], outline=mix(GRID, a), width=2)
    for v in (.25, .28, .31, .34):
        text(d, (X(v), y1 + 12), f3(v), 24, MUTED, a, 'ma')
    for v in (.30, .35, .40, .45, .50):
        text(d, (x0 - 12, Y(v)), f3(v), 24, MUTED, a, 'rm')
    text(d, ((x0 + x1) / 2, y1 + 46), '出塁率 →', 28, MUTED, a, 'ma')
    text(d, (x0 - 60, y0 - 16), '↑ 長打率', 28, MUTED, a, 'ls')
    off = {'辰己': (16, -16, 'lm'), '宗山': (16, -18, 'lm'), '中島': (-16, 6, 'rm'), '村林': (16, 0, 'lm'), '黒川': (-16, 8, 'rm'),
           '浅村': (-16, -10, 'rm'), 'マッカスカー': (16, 0, 'lm'), '太田': (16, 0, 'lm'), '平良': (16, 0, 'lm')}
    for i, (n, pa, obp, slg) in enumerate(P):
        b = fade(t, .8 + i * .25, .4)
        c = GOLD if n in TOP3 else BLUE
        d.ellipse([X(obp) - 11, Y(slg) - 11, X(obp) + 11, Y(slg) + 11], fill=mix(c, b))
        ox, oy, an = off[n]; text(d, (X(obp) + ox, Y(slg) + oy), f'{n}({pa})', 26, FG, b, an)
    text(d, (x1 + 30, y1 - 10), '( )内は打席数', 24, MUTED, a, 'ls')
    narr(d, t, dur, '2026年に打席が多かった9人を使う。出塁率と長打率はこのとおり。')

def s_markov(d, t, dur):
    header(d, t, 'マルコフ連鎖で1試合を計算', '状態 = アウト数・走者(24通り) × 次の打者(9人)')
    a = fade(t, .3, .5)
    diamond(d, 400, 500, 160, {1, 3}, a)
    box(d, 240, 710, 320, 80, a, col=GOLD)
    text(d, (400, 750), '次の打者:3番', 34, GOLD, a, 'mm')
    for i in range(3):
        d.ellipse([300 + i * 80, 225, 340 + i * 80, 265], fill=mix(RED if i < 1 else GRID, a))
    text(d, (400, 300), '1アウト', 30, MUTED, a, 'mm')
    b = fade(t, 1.5, .5)
    box(d, 760, 230, 1000, 300, b, col=GOLD)
    text(d, (1260, 320), 'x(n+1) = x(n) · P(k)', 56, GOLD, b, 'mm')
    text(d, (1260, 430), 'E[得点] = Σ x(n) · r(k)', 48, FG, fade(t, 3, .4), 'mm')
    for i, s in enumerate(['x:各状態にいる確率', 'P(k):k番打者の打席結果の割合で状態が移る表', 'r(k):その打席で入る点の期待値', '3アウトで次の回へ。9回つなげて1試合']):
        text(d, (780, 580 + i * 50), s, 30, FG if i < 3 else MUTED, fade(t, 4 + i * .6, .4))
    narr(d, t, dur, '状態は「アウト数、走者、次の打者」。打者ごとに四球・単打・本塁打などの割合があり、その割合で状態が移り変わる。これを9回つなげれば、1試合の期待得点が出る。')

def s_hist(d, t, dur):
    header(d, t, '362,880通りの結果', '1試合の期待得点の分布')
    x0, x1, base, top = 260, 1660, 700, 250
    lo, hi = 3.46, 3.63
    X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)
    a = fade(t, .3, .5)
    d.line([x0, base, x1, base], fill=mix(MUTED, a), width=2)
    for v in (3.48, 3.52, 3.56, 3.60):
        text(d, (X(v), base + 14), f'{v:.2f}', 26, MUTED, a, 'ma')
    text(d, ((x0 + x1) / 2, base + 52), '1試合の期待得点 →', 28, MUTED, a, 'ma')
    # 模式図:最悪3.473〜最善3.614の範囲に、中央値3.542付近が最も多い山を描く(形は模式)
    mn, md, mx = 3.473, 3.542, 3.614
    nb = 60; grow = fade(t, .6, 1.5)
    for i in range(nb):
        v = mn + (mx - mn) * (i + .5) / nb
        u = (v - mn) / (mx - mn)
        dens = (u ** 3) * ((1 - u) ** 3) / (0.5 ** 6)
        bw = (X(mx) - X(mn)) / nb
        hgt = (base - top) * dens * grow
        d.rectangle([X(mn) + i * bw + 1, base - hgt, X(mn) + (i + 1) * bw - 1, base], fill=mix(BLUE, .85 * a))
    for v, l, c, t0 in [(mn, '最悪 3.473', RED, 2.5), (md, '中央値 3.542', FG, 3.5), (mx, '最善 3.614', GOLD, 4.5)]:
        b = fade(t, t0, .4)
        dashed_v(d, X(v), top - 30, base, c, b, w=3)
        text(d, (X(v), top - 40), l, 30, c, b, 'ms')
    text(d, (W / 2, 822), '※山の形は模式図(最悪・中央値・最善の値は計算結果)', 26, MUTED, fade(t, 1, .5), 'mm')
    narr(d, t, dur, '362,880通りの結果。一番多いのは1試合約3.54点のあたり。最善は3.61点、最悪は3.47点。')

def s_year(d, t, dur):
    header(d, t, '143試合に直すと', '最善の打順との差(年間)・ 約7.4点で1勝')
    hbars(d, t, [('最善 − 最悪', 20, RED), ('最善 − 中央値', 10, BLUE), ('最善 − 例の打順', 4, GRID)], 220, 280, 1000, 80, 50, 22, lambda v: f'{v:.0f}点', size=40)
    for i, s in enumerate(['約2.7勝', '約1.4勝', '約0.5勝']):
        text(d, (1660, 320 + i * 130), s, 40, GOLD, fade(t, 1 + i * .4, .4), 'mm')
    narr(d, t, dur, '143試合に直すと、最善と最悪の差は約20点。約7.4点で1勝なので約3勝。最善と真ん中の差は約10点。')

def s_bw(d, t, dur):
    header(d, t, '最善の打順と最悪の打順', '金色 = 出塁率・長打率がともに高い 辰己・マッカスカー・宗山')
    lineup_card(d, 330, 190, BEST, '最善  3.614点', fade(t, .3, .5), hl=TOP3, col=GOLD)
    lineup_card(d, 1170, 190, WORST, '最悪  3.473点', fade(t, 1.5, .5), hl=TOP3, col=RED)
    narr(d, t, dur, '最善の打順では辰己・マッカスカー・宗山が2〜4番。最悪の打順は、その3人が6・7・9番と後ろにいる。')

def s_pa(d, t, dur):
    header(d, t, '打順ごとの1試合の打席数', 'モデル・例の打順 ・ 1つ下がるごとに約0.11打席減る')
    vals = [4.64 - (4.64 - 3.77) * i / 8 for i in range(9)]
    vbars(d, t, [(f'{i + 1}番', v, GOLD if i == 0 else (RED if i == 8 else BLUE)) for i, v in enumerate(vals)], 300, 700, 120, 34, 340, 4.8,
          lambda v: f'{v:.2f}', size=30, lsize=30, stagger=.15)
    text(d, (W / 2, 790), '※2〜8番は1番(4.64)と9番(3.77)の間を等間隔で示した目安', 26, MUTED, fade(t, 2, .5), 'mm')
    b = fade(t, 3, .5)
    box(d, 1380, 170, 420, 130, b, col=GOLD)
    text(d, (1590, 205), '1番と9番の差', 30, MUTED, b, 'mm'); text(d, (1590, 260), '年間 約125打席', 44, GOLD, b, 'mm')
    narr(d, t, dur, '打順が1つ下がるごとに、1試合の打席は約0.11減る。1番と9番では年間約125打席の差。良い打者を上に置くほど、その打者の打席が増える。')

def s_top(d, t, dur):
    header(d, t, '上位1%(3,628通り)で各選手が入った打順', '色が濃いほど多い ・ 上位同士の差は年間約3点')
    order = ['辰己', 'マッカスカー', '宗山', '中島', '浅村', '黒川', '平良', '村林', '太田']
    x0, y0, cw, ch = 520, 225, 130, 60
    for c in range(9): text(d, (x0 + c * cw + cw / 2, y0 - 22), f'{c + 1}番', 28, MUTED, fade(t, .2, .4), 'mm')
    for r, n in enumerate(order):
        a = fade(t, .4 + r * .15, .4)
        text(d, (x0 - 24, y0 + r * ch + ch / 2), n, 32, GOLD if n in TOP3 else FG, a, 'rm')
        for c in range(9):
            v = SLOT[n][c]; x = x0 + c * cw; y = y0 + r * ch
            d.rectangle([x + 2, y + 2, x + cw - 2, y + ch - 2], fill=mix(heat(v, 45, BLUE, .05, .95), a))
            text(d, (x + cw / 2, y + ch / 2), f'{v}%', 26, FG if v >= 10 else MUTED, a, 'mm')
    narr(d, t, dur, '上位1%の打順を集めると、辰己・マッカスカー・宗山はほぼ1〜5番、太田は7〜9番。ただし上位同士の差は年間約3点だけ。「正解は1つ」ではない。')

def s_example(d, t, dur):
    header(d, t, '常識的な打順なら', '計算用に作った例の打順')
    lineup_card(d, 330, 190, EXAMPLE, '例  3.587点', fade(t, .3, .5), hl=TOP3, col=BLUE, sub='楽天の実際の打順ではありません')
    a = fade(t, 2, .5)
    box(d, 1050, 300, 640, 260, a, col=GOLD)
    text(d, (1370, 390), '最善との差', 34, MUTED, a, 'mm')
    text(d, (1370, 480), '−4点 ≒ −0.5勝', 64, GOLD, a, 'mm')
    text(d, (1370, 640), '注記:楽天が2026年に実際に組んだ打順とは比べていない', 26, MUTED, fade(t, 3, .5), 'mm')
    narr(d, t, dur, 'たとえば中島・宗山・辰己・マッカスカー…と並べただけでも、最善との差は年間約4点。打順をいじって稼げるのは、せいぜい数点。')

def s_compare(d, t, dur):
    header(d, t, '打順の工夫 と 打者の力', '年間の得点で比べる')
    x0, w, vmax = 520, 1100, 28
    X = lambda v: x0 + w * v / vmax
    a = fade(t, .4, .5)
    text(d, (x0 - 24, 360), '打順の工夫', 40, FG, a, 'rm')
    d.rectangle([X(4), 320, X(4) + (X(10) - X(4)) * a, 400], fill=mix(BLUE, a))
    text(d, (X(10) + 20, 360), '約4〜10点', 40, FG, a, 'lm')
    b = fade(t, 1.6, .5)
    text(d, (x0 - 24, 520), '長打力を平均に', 40, FG, b, 'rm')
    d.rectangle([x0, 480, x0 + (X(25) - x0) * b, 560], fill=mix(GOLD, b))
    text(d, (X(25) + 20, 520), '約25点', 40, FG, b, 'lm')
    text(d, (W / 2, 690), '長打力の約25点は台本2(BaseRuns)の「もしも」の計算', 28, MUTED, fade(t, 2.5, .5), 'mm')
    narr(d, t, dur, '一方、台本2の計算では、チームの長打力をリーグ平均に上げるだけで約25点。打順より、打者の力そのものの方が大きい。')

def s_sum(d, t, dur):
    header(d, t, 'まとめ')
    bullets(d, t, ['打順の差は最大で年間約20点', '良い打者を上に。それ以上の工夫の差は小さい', '得点を増やす本筋は打者の力'], 220, 300, 150, size=50)
    narr(d, t, dur, '①打順の差は最大で年間約20点。②良い打者を上に。それ以上の工夫の差は小さい。③得点を増やす本筋は打者の力。')

def s_note(d, t, dur):
    header(d, t, '注記')
    lines = ['守備位置・左右・走力・相手投手は計算に入っていない',
             '走者の進み方は仮定の値(台本1と同じ)。各打者の走力も入っていない',
             'モデルの得点(1試合約3.5〜3.6点)は実際(3.31点)より高い。使うのは打順同士の「差」',
             '方法:Bukiet, Harold & Palacios (1997) / 数値:NPB公式記録 2026年 楽天 個人打撃成績']
    for i, s in enumerate(lines):
        text(d, (140, 260 + i * 95), '・' + s, 32, FG if i < 3 else MUTED, fade(t, .3 + i * .3, .4))
    narr(d, t, dur, '守備位置、左右、走力、相手投手は計算に入っていない。')

SCENES = [(s_hook, 14), (s_nine, 20), (s_markov, 36), (s_hist, 30), (s_year, 22), (s_bw, 28), (s_pa, 28), (s_top, 32),
          (s_example, 22), (s_compare, 18), (s_sum, 15), (s_note, 10)]
if __name__ == '__main__':
    print('total', V.render(SCENES, OUT))
