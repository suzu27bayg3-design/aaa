"""台本2「得点の作られ方 BaseRunsで見る楽天の473点」本編(1920x1080, 約4分15秒)。
使い方: python3 make_baseruns.py rakuten2026_baseruns.mp4
数値は台本(NPB公式 チーム打撃成績から計算した BaseRuns の各項)。選手写真は使わない。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vlib as V
from mlib import *
from vlib import header, hbars, f3

OUT = sys.argv[1]
W, H = V.W, V.H
set_footer('出典: NPB公式記録 npb.jp/bis/2026  ・ 指標は公式記録から算出')

# 台本の表(A 走者・B 進塁・C アウト・D 本塁打・生還率・見積もり(補正後)・実際)
TB = {'ソフトバンク': (1664, 1777, 3690, 162, .325, 669, 707), '日本ハム': (1458, 1673, 3732, 177, .310, 598, 591),
      '西武': (1478, 1549, 3762, 109, .292, 514, 503), 'オリックス': (1460, 1449, 3713, 96, .281, 482, 483),
      'ロッテ': (1406, 1461, 3766, 131, .279, 499, 492), '楽天': (1465, 1444, 3743, 103, .278, 487, 473)}

def formula(d, t, s, y, size, t0=.3, col=GOLD, w=1700):
    a = fade(t, t0, .5)
    box(d, (W - w) / 2, y - 70, w, 140, a, col=col)
    text(d, (W / 2, y), s, size, col, a, 'mm')

def s_hook(d, t, dur):
    text(d, (W / 2, 150), '楽天 2026年', 56, FG, fade(t, .1, .4), 'mm')
    card(d, 250, 250, 660, 440, '得点', '473', 'リーグ6位(最少)', RED, fade(t, .5, .5), vs=150)
    card(d, 1010, 250, 660, 440, '塁に出た走者', '1,465', 'リーグ3位', GOLD, fade(t, 2.5, .5), vs=150)
    narr(d, t, dur, '楽天の得点473は、パ・リーグで最少。でも、塁に出た走者の数は6球団中3位。出ているのに、還ってこない。')

def s_q(d, t, dur):
    text(d, (W / 2, 380), '得点の作られ方', 130, FG, fade(t, .2, .6), 'mm')
    text(d, (W / 2, 520), 'BaseRuns で見る楽天の473点', 56, GOLD, fade(t, .7, .5), 'mm')
    narr(d, t, dur, '得点はどうやって作られるのか。安打や四球の内訳から得点を見積もる式「BaseRuns」で分解する。')

def s_idea(d, t, dur):
    header(d, t, '考え方', '得点 = 本塁打 + 塁に出た走者 × 生還する確率')
    text(d, (W / 2, 260), 'BaseRuns = A × B ÷ (B + C) + D', 56, GOLD, fade(t, .3, .5), 'mm')
    bx = [(120, 'A', '塁に出た走者', BLUE, .8), (620, 'B÷(B+C)', '生還率', GOLD, 1.6), (1120, 'D', '本塁打', RED, 2.4), (1560, '', '得点', FG, 3.2)]
    for x, k, l, c, t0 in bx:
        a = fade(t, t0, .4); w = 360 if x < 1500 else 260
        box(d, x, 380, w, 180, a, col=c)
        if k: text(d, (x + w / 2, 435), k, 44, c, a, 'mm')
        text(d, (x + w / 2, 505 if k else 470), l, 36, FG, a, 'mm')
    for x, s, t0 in [(550, '×', 1.4), (1050, '+', 2.2), (1510, '=', 3.0)]:
        text(d, (x, 470), s, 64, FG, fade(t, t0, .3), 'mm')
    a = fade(t, 5, .5)
    arrow(d, 700, 690, 700, 580, GREEN, a); text(d, (700, 730), 'B 進塁の量 → 生還率を上げる', 30, GREEN, a, 'mm')
    arrow(d, 1000, 690, 1000, 580, RED, a); text(d, (1000, 770), 'C アウト → 生還率を下げる', 30, RED, a, 'mm')
    narr(d, t, dur, '得点は「本塁打」と「塁に出た走者×生還する確率」の合計。生還率は「進塁の量」と「アウトの数」の綱引きで決まる。')

def s_a(d, t, dur):
    header(d, t, 'A:塁に出た走者', '本塁打は塁に残らないので別に数える(D)')
    formula(d, t, 'A = H + BB + HBP − 0.5×IBB − HR', 330, 56, col=BLUE)
    text(d, (W / 2, 520), '楽天', 40, MUTED, fade(t, 1.5, .4), 'mm')
    text(d, (W / 2, 630), '1,465', 140, BLUE, fade(t, 1.8, .5), 'mm')
    text(d, (W / 2, 760), 'H 安打 / BB 四球 / HBP 死球 / IBB 故意四球 / HR 本塁打', 28, MUTED, fade(t, 1, .4), 'mm')
    narr(d, t, dur, 'Aは塁に出た走者。安打と四死球の合計から、本塁打と故意四球の半分を引く。本塁打は塁に残らず、別に数えるから。')

def s_b(d, t, dur):
    header(d, t, 'B:進塁の量', '係数(1.4、0.6、3 など)はMLBのデータで決められたもの')
    a = fade(t, .3, .5)
    box(d, 110, 250, 1700, 230, a, col=GREEN)
    l1 = 'B = 1.1 × [ 1.4×TB − 0.6×H − 3×HR'
    l2 = '+ 0.1×(BB + HBP − IBB) + 0.9×(SB − CS − GDP) ]'
    text(d, (W / 2, 320), l1, 50, GREEN, a, 'mm'); text(d, (W / 2, 410), l2, 50, GREEN, a, 'mm')
    x1 = W / 2 - tw(l1, 50) / 2; x2 = W / 2 - tw(l2, 50) / 2
    tags = [(x1 + tw('B = 1.1 × [ ', 50) + tw('1.4×TB', 50) / 2, 255, '長打(塁打)', GOLD, 1.5, -1),
            (x2 + tw('+ 0.1×(BB + HBP − IBB) + 0.9×(', 50) + tw('SB − CS', 50) / 2, 415, '走塁', BLUE, 2.5, 1),
            (x2 + tw('+ 0.1×(BB + HBP − IBB) + 0.9×(SB − CS − ', 50) + tw('GDP', 50) / 2, 415, '併殺', RED, 3.5, 1)]
    for x, y, l, c, t0, s in tags:
        b = fade(t, t0, .4)
        if s < 0:
            arrow(d, x, 228, x, 268, c, b, w=4, head=14); text(d, (x, 222), l, 30, c, b, 'ms')
        else:
            arrow(d, x, 530, x, 450, c, b, w=4, head=14); text(d, (x, 540), l, 30, c, b, 'ma')
    text(d, (W / 2, 625), '楽天', 36, MUTED, fade(t, 4.5, .4), 'mm')
    text(d, (W / 2, 700), '1,444', 120, GREEN, fade(t, 4.8, .5), 'mm')
    narr(d, t, dur, 'Bは進塁の量。塁打が多いほど大きく、盗塁で増え、盗塁刺と併殺打で減る。係数はMLBのデータで決められたもの。')

def s_c(d, t, dur):
    header(d, t, 'C:アウト', '打席から出塁と犠打・犠飛を引き、盗塁刺と併殺で増えたアウトを足す')
    formula(d, t, 'C = PA − BB − SF − SH − HBP − H + CS + GDP', 330, 52, col=RED)
    text(d, (W / 2, 520), '楽天', 40, MUTED, fade(t, 1.5, .4), 'mm')
    text(d, (W / 2, 630), '3,743', 140, RED, fade(t, 1.8, .5), 'mm')
    text(d, (W / 2, 760), 'PA 打席 / SF 犠飛 / SH 犠打 / CS 盗塁刺 / GDP 併殺打', 28, MUTED, fade(t, 1, .4), 'mm')
    narr(d, t, dur, 'Cはアウト。打席から出塁と犠打・犠飛を引き、盗塁刺と併殺で増えたアウトを足す。')

def s_rate(d, t, dur):
    header(d, t, '生還率 B ÷ (B + C)', '塁に出た走者が還ってくる割合(2026年パ・リーグ)')
    rows = sorted(TB, key=lambda n: -TB[n][4])
    hbars(d, t, [(n, TB[n][4], RED if n == '楽天' else GRID) for n in rows], 220, 260, 1200, 60, 26, .35, f3, size=38)
    narr(d, t, dur, '生還率 B÷(B+C) を比べる。ソフトバンク.325。楽天は.278でリーグ最低。走者は平均並みにいるのに、還す力が一番弱い。')

def s_scatter(d, t, dur):
    header(d, t, '式の見積もり と 実際の得点', '点線 = 見積もりと実際が一致する線')
    x0, x1, y0, y1, lo, hi = 560, 1360, 210, 790, 430, 720
    X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)
    Y = lambda v: y1 - (v - lo) / (hi - lo) * (y1 - y0)
    a = fade(t, .3, .5)
    d.rectangle([x0, y0, x1, y1], outline=mix(GRID, a), width=2)
    for v in range(450, 701, 50):
        text(d, (X(v), y1 + 12), str(v), 24, MUTED, a, 'ma'); text(d, (x0 - 12, Y(v)), str(v), 24, MUTED, a, 'rm')
    text(d, ((x0 + x1) / 2, y1 + 50), '見積もり(BaseRuns・補正後) →', 28, MUTED, a, 'ma')
    text(d, (x0 - 70, y0 - 16), '↑ 実際の得点', 28, MUTED, a, 'ls')
    dashed(d, X(lo), Y(lo), X(hi), Y(hi), MUTED, fade(t, .8, .5))
    off = {'ソフトバンク': (-20, 0, 'rm'), '日本ハム': (20, 0, 'lm'), '西武': (22, 4, 'lm'), 'オリックス': (-22, -4, 'rm'),
           'ロッテ': (-40, -50, 'rm'), '楽天': (24, 22, 'lm')}
    for i, (n, v) in enumerate(TB.items()):
        b = fade(t, 1.2 + i * .25, .4); est, act = v[5], v[6]
        c = RED if n == '楽天' else BLUE
        d.ellipse([X(est) - 11, Y(act) - 11, X(est) + 11, Y(act) + 11], fill=mix(c, b))
        ox, oy, an = off[n]; text(d, (X(est) + ox, Y(act) + oy), n, 28, FG, b, an)
        if n == 'ロッテ': d.line([X(est) - 8, Y(act) - 8, X(est) + ox + 4, Y(act) + oy + 8], fill=mix(MUTED, b), width=2)
    c = fade(t, 4.5, .5); est, act = 487, 473
    dashed_v(d, X(est), Y(est), Y(act), GOLD, c, w=4, step=10)
    text(d, (X(est) - 50, Y(act) + 50), '−14', 44, GOLD, c, 'mm')
    box(d, 1430, 300, 400, 200, fade(t, 5, .5), col=RED)
    text(d, (1630, 360), '楽天', 34, MUTED, fade(t, 5, .5), 'mm')
    text(d, (1630, 430), '487 → 473', 48, FG, fade(t, 5, .5), 'mm')
    narr(d, t, dur, '6球団で「式の見積もり」と「実際の得点」を並べる。そろって斜めの線の近くに乗る。楽天は見積もり487点に対して実際473点。')

def s_gap(d, t, dur):
    header(d, t, '差の14点は「つながり」', '同じ安打の数でも、どの順番で出たかで生まれる差')
    hbars(d, t, [('実際', 473, RED), ('見積もり', 487, BLUE)], 200, 300, 800, 90, 50, 520, lambda v: f'{v:.0f}点', size=44)
    a = fade(t, 2.5, .5)
    box(d, 1330, 260, 470, 300, a, col=GOLD)
    text(d, (1565, 340), '14点 ≈ 1.9勝', 56, GOLD, a, 'mm')
    text(d, (1565, 420), '(7.4点で1勝)', 30, MUTED, a, 'mm')
    text(d, (1565, 500), '「運」とは断定しない', 28, MUTED, a, 'mm')
    text(d, (W / 2, 690), '見積もりの487点でもリーグ5位 → 中心は実力の差', 40, FG, fade(t, 5, .5), 'mm')
    narr(d, t, dur, '差の14点は、同じ安打の数でも「どの順番で出たか」で生まれる差。約2勝分。ただし見積もりの487点でもリーグ5位。中心は、やはり実力の差。')

def s_whatif(d, t, dur):
    header(d, t, '何を変えれば得点が増えるか', '式を使った「もしも」の計算(楽天)')
    vbars(d, t, [('長打力を平均に', 25, GOLD), ('併殺打を平均に', 6, BLUE)], 300, 650, 300, 160, 340, 25, lambda v: f'+{v:.0f}点', size=56, lsize=34, start=.6, stagger=.8)
    a = fade(t, 1.0, .4)
    text(d, (450, 730), 'ISO .113 → .132', 28, MUTED, a, 'ma')
    text(d, (910, 730), '118本 → 96本', 28, MUTED, fade(t, 1.8, .4), 'ma')
    b = fade(t, 3, .5)
    box(d, 1260, 310, 520, 340, b, col=GREEN)
    text(d, (1520, 380), '四球', 40, MUTED, b, 'mm')
    text(d, (1520, 470), 'すでに平均以上', 48, GREEN, b, 'mm')
    text(d, (1520, 560), '楽天 7.8% / 平均 7.5%', 32, FG, b, 'mm')
    text(d, (W / 2, 790), '※長打力の計算は安打数をそのままに塁打だけ増やした仮定。現実には三振など他の数字も動く', 26, MUTED, fade(t, 4, .5), 'mm')
    narr(d, t, dur, '式を使って「もしも」を計算する。長打力(長打率−打率)をリーグ平均に上げると+25点、約3勝。併殺打を平均に減らすと+6点。四球はすでに平均より多い。')

def s_sum(d, t, dur):
    header(d, t, 'まとめ')
    bullets(d, t, ['楽天は塁には出ている', '足りないのは走者を還す長打', 'つながりの悪さは約2勝、長打不足は約3勝分'], 220, 300, 150, size=50)
    narr(d, t, dur, '①楽天は塁には出ている。②足りないのは走者を還す長打。③つながりの悪さは約2勝、長打不足は約3勝分。')

def s_note(d, t, dur):
    header(d, t, '注記')
    lines = ['式の係数はMLB向け。パ・リーグ6球団の得点合計に合うよう 0.952 を掛けて補正',
             'NPB向けに合わせ直した係数は一次資料で未確認。式の誤差の大きさもNPBでは未確認',
             '式:FanGraphs「BaseRuns」 / 数値:NPB公式記録 2026年 パ・リーグ チーム打撃成績']
    for i, s in enumerate(lines):
        text(d, (160, 280 + i * 100), '・' + s, 34, FG if i < 2 else MUTED, fade(t, .3 + i * .4, .4))
    narr(d, t, dur, '式の係数はMLB向け。パ・リーグの得点合計に合わせて0.952を掛けている。')

SCENES = [(s_hook, 14), (s_q, 14), (s_idea, 24), (s_a, 20), (s_b, 28), (s_c, 15), (s_rate, 25), (s_scatter, 28),
          (s_gap, 24), (s_whatif, 33), (s_sum, 20), (s_note, 10)]
if __name__ == '__main__':
    print('total', V.render(SCENES, OUT))
