"""台本1「アウトの値段 楽天の盗塁と併殺打」本編(1920x1080, 約4分24秒)。
使い方: python3 make_outvalue.py ../out.json rakuten2026_outvalue.mp4
数値は台本(得点期待値表はマルコフ連鎖による推定値)と NPB 公式記録(out.json)。選手写真は使わない。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vlib as V
from mlib import *
from vlib import header, hbars

SRC, OUT = sys.argv[1], sys.argv[2]
D = json.load(open(SRC, encoding='utf-8'))
T = {n: v['bat'] for n, v in D['teams'].items()}
W, H = V.W, V.H
set_footer('出典: NPB公式記録 npb.jp/bis/2026  ・ 得点期待値は公式記録から算出した推定値')

# 台本の得点期待値表(2026年パ・リーグ推定、倍率1.081で実際の得点に合わせた値)
RUN = ['なし', '一塁', '二塁', '一・二塁', '三塁', '一・三塁', '二・三塁', '満塁']
BASES = [set(), {1}, {2}, {1, 2}, {3}, {1, 3}, {2, 3}, {1, 2, 3}]
RE = [[.43, .23, .09], [.78, .46, .19], [1.00, .62, .29], [1.35, .86, .41],
      [1.30, .90, .35], [1.58, 1.08, .46], [1.83, 1.29, .56], [2.16, 1.53, .74]]
PE = [('四球・死球', .085), ('単打', .154), ('二塁打', .037), ('三塁打', .004), ('本塁打', .024), ('三振', .203), ('その他のアウト', .492)]

def s_hook(d, t, dur):
    text(d, (W / 2, 150), '2026年 楽天の盗塁', 56, FG, fade(t, .1, .4), 'mm')
    rk = T['楽天']
    card(d, 250, 250, 660, 440, '盗塁企図', f'{rk["SB"] + rk["CS"]}', 'リーグ1位', GOLD, fade(t, .5, .5), vs=150)
    card(d, 1010, 250, 660, 440, '盗塁刺', f'{rk["CS"]}', 'リーグ1位', RED, fade(t, 1.2, .5), vs=150)
    narr(d, t, dur, '2026年の楽天は、パ・リーグで一番多く走った。盗塁の試みは106回。でも、その分の得点はほとんど増えていない。')

def s_q(d, t, dur):
    text(d, (W / 2, 380), 'アウトの値段', 130, FG, fade(t, .2, .6), 'mm')
    text(d, (W / 2, 520), '楽天の盗塁と併殺打', 56, GOLD, fade(t, .7, .5), 'mm')
    text(d, (W / 2, 640), '盗塁は何%成功すれば得になるのか?', 40, MUTED, fade(t, 1.3, .5), 'mm')
    narr(d, t, dur, '盗塁は何%成功すれば得になるのか。今日はそれを、1枚の表から自分で導きます。鍵は「アウト1つの値段」です。')

def s_states(d, t, dur):
    header(d, t, '攻撃の状態は24通り', 'アウト数(3通り) × 走者の置き方(8通り)')
    for c, nm in enumerate(RUN):
        text(d, (330 + c * 205, 225), nm, 28, MUTED, fade(t, .3, .4), 'mm')
    for r in range(3):
        text(d, (150, 330 + r * 165), f'{r}アウト', 32, FG, fade(t, .3, .4), 'mm')
        for c in range(8):
            a = fade(t, .5 + (r * 8 + c) * .08, .3)
            diamond(d, 330 + c * 205, 330 + r * 165, 48, BASES[c], a)
    a = fade(t, 3.2, .5)
    text(d, (W / 2, 790), 'どの状態にも「ここから平均何点入るか」 = 得点期待値', 36, GOLD, a, 'mm')
    narr(d, t, dur, '攻撃の状態は、アウト数と走者の置き方で決まる。アウト3通り×走者8通り、24通り。どの状態にも「ここから平均何点入るか」という値がある。これが得点期待値。')

def s_markov(d, t, dur):
    header(d, t, 'マルコフ連鎖で表を作る', '次の状態は「今の状態」と「この打席の結果」だけで決まる、と仮定')
    a = fade(t, .3, .5)
    box(d, 110, 230, 820, 520, a)
    text(d, (520, 330), "RE(s) = Σ p(e) [ r + RE(s') ]", 50, GOLD, a, 'mm')
    for i, s in enumerate(['p(e):打席結果 e の割合', 'r:その打席で入る点', "s':次の状態", '3アウトなら RE = 0', '24個の未知数に24本の式 → まとめて解く']):
        text(d, (160, 430 + i * 62), s, 32, FG if i < 4 else MUTED, fade(t, 1 + i * .4, .4))
    text(d, (1010, 245), '打席結果の割合(2026年パ・リーグ 31,993打席)', 28, MUTED, fade(t, 1.5, .4))
    hbars(d, t, [(n, v, BLUE if n not in ('三振', 'その他のアウト') else GRID) for n, v in PE], 1010, 300, 520, 50, 16, .5, lambda v: pct(v), start=1.8, size=30)
    narr(d, t, dur, '次の状態は、今の状態と打席の結果だけで決まる。だから期待値は「結果の割合×(その打席の得点+次の状態の期待値)」の合計になる。24の式をまとめて解く。割合は2026年パ・リーグの全打席から取る。')

def s_check(d, t, dur):
    header(d, t, '検算:モデルと実際', '1試合あたりの平均得点')
    vbars(d, t, [('モデル', 3.50, GRID), ('実際(2026年パ)', 3.79, BLUE)], 560, 640, 260, 300, 380, 3.79, lambda v: f'{v:.2f}点', size=48, lsize=34)
    a = fade(t, 2.0, .5)
    arrow(d, 860, 360, 1060, 360, GOLD, a); text(d, (960, 330), '× 1.081', 40, GOLD, a, 'ms')
    text(d, (1430, 420), '損得の境目は値の「比」で決まるので', 30, FG, fade(t, 3, .5), 'lm')
    text(d, (1430, 465), 'この倍率では変わらない', 30, FG, fade(t, 3, .5), 'lm')
    text(d, (W / 2, 770), '※走者の進み方は仮定の値(単打で二塁走者の生還60%など)。盗塁・暴投・失策での進塁は含まない', 26, MUTED, fade(t, 1.0, .5), 'mm')
    narr(d, t, dur, 'この計算の1試合平均は3.50点。実際は3.79点。盗塁や暴投、失策での進塁を入れていない分、少なく出る。全体に1.081を掛けて合わせる。損得の境目は値の比で決まるので、この倍率では変わらない。')

def s_table(d, t, dur):
    header(d, t, '得点期待値表(2026年パ・リーグ 推定値)', 'その状態から、イニングの終わりまでに平均何点入るか')
    x0, y0, cw, ch = 640, 235, 280, 62
    for c in range(3): text(d, (x0 + c * cw + cw / 2, y0 - 22), f'{c}アウト', 30, MUTED, fade(t, .2, .4), 'mm')
    for r in range(8):
        a = fade(t, .3 + r * .1, .4)
        text(d, (x0 - 30, y0 + r * ch + ch / 2), RUN[r], 30, FG, a, 'rm')
        diamond(d, x0 - 250, y0 + r * ch + ch / 2, 22, BASES[r], a)
        for c in range(3):
            v = RE[r][c]; x = x0 + c * cw; y = y0 + r * ch
            d.rectangle([x + 3, y + 3, x + cw - 3, y + ch - 3], fill=mix(heat(v, 2.16), a))
            text(d, (x + cw / 2, y + ch / 2), f'{v:.2f}', 34, FG, a, 'mm')
    for k, (r, c, t0) in enumerate([(0, 0, 3.0), (1, 0, 8.0), (2, 1, 13.0)]):
        a = fade(t, t0, .4)
        if a > 0:
            x = x0 + c * cw; y = y0 + r * ch
            d.rectangle([x, y, x + cw, y + ch], outline=mix(GOLD, a), width=6)
    narr(d, t, dur, '完成した表。無死走者なしは0.43点。無死一塁は0.78点。一死二塁は0.62点。アウトが1つ増えるだけで、期待値は大きく下がる。')

def s_steal(d, t, dur):
    header(d, t, '無死一塁で二盗すると', '成功・失敗で得点期待値はどう変わるか')
    a = fade(t, .3, .5)
    diamond(d, 470, 470, 150, {1}, a)
    text(d, (470, 680), '無死一塁  0.78点', 40, FG, a, 'mm')
    b = fade(t, 1.6, .5)
    arrow(d, 650, 420, 980, 320, GREEN, b, w=8)
    box(d, 1000, 210, 760, 220, b, col=GREEN)
    diamond(d, 1110, 320, 60, {2}, b)
    text(d, (1210, 270), '成功 → 無死二塁  1.00点', 36, FG, b)
    text(d, (1210, 330), '+0.22', 80, GREEN, b)
    c = fade(t, 3.6, .5)
    arrow(d, 650, 520, 980, 620, RED, c, w=8)
    box(d, 1000, 510, 760, 220, c, col=RED)
    diamond(d, 1110, 620, 60, set(), c)
    text(d, (1210, 570), '失敗 → 一死走者なし  0.23点', 36, FG, c)
    text(d, (1210, 630), '−0.55', 80, RED, c)
    text(d, (470, 760), '損は得の約2.5倍', 40, GOLD, fade(t, 6, .5), 'mm')
    narr(d, t, dur, '無死一塁で二盗。成功すれば無死二塁で1.00点、プラス0.22点。失敗すれば一死走者なしで0.23点、マイナス0.55点。失敗の損は、成功の得の約2.5倍。')

def s_bep(d, t, dur):
    header(d, t, '盗塁の損益分岐点', '成功率 p の損得 = p × G − (1 − p) × L  (G:成功の得、L:失敗の損)')
    a = fade(t, .3, .5)
    box(d, 110, 230, 820, 470, a, col=GOLD)
    text(d, (520, 330), 'p* = L ÷ (G + L)', 66, GOLD, a, 'mm')
    text(d, (520, 450), '= 0.55 ÷ (0.22 + 0.55)', 42, FG, fade(t, 1.5, .4), 'mm')
    text(d, (520, 570), '= 71.5%', 84, FG, fade(t, 2.5, .4), 'mm')
    cols = [1040, 1250, 1450, 1660]
    for x, h in zip(cols, ['一塁走者の二盗', 'G 成功', 'L 失敗', '分岐点']):
        text(d, (x, 260), h, 28, MUTED, fade(t, 3, .4), 'mm')
    rows = [('0アウト', '+0.22', '−0.55', '71.5%'), ('1アウト', '+0.16', '−0.38', '70.3%'), ('2アウト', '+0.10', '−0.19', '66.2%')]
    for i, r in enumerate(rows):
        b = fade(t, 3.4 + i * .5, .4); y = 340 + i * 100
        d.rounded_rectangle([960, y - 40, 1760, y + 40], 12, fill=mix(CARD, b))
        for x, v, c in zip(cols, r, (FG, GREEN, RED, GOLD)):
            text(d, (x, y), v, 40, c, b, 'mm')
    text(d, (1360, 690), '目安は約7割', 56, GOLD, fade(t, 6, .5), 'mm')
    text(d, (1360, 760), '参考:MLBの例示表でも約71%(FanGraphs RE24)', 26, MUTED, fade(t, 6.5, .5), 'mm')
    narr(d, t, dur, '成功率pの損得は、p×0.22 − (1−p)×0.55。これが0になるのは、p=0.55÷(0.22+0.55)=71.5%。一死なら70.3%、二死なら66.2%。目安は約7割。')

def s_teams(d, t, dur):
    header(d, t, '2026年 6球団の盗塁成功率', '盗塁 ÷(盗塁 + 盗塁刺) ・ 点線 = 損得の目安 70%')
    rows = sorted(T, key=lambda n: -T[n]['SBp'])
    hbars(d, t, [(n, T[n]['SBp'], RED if n == '楽天' else GRID) for n in rows], 220, 270, 1150, 58, 26, .9, lambda v: pct(v), ref=.70, reflabel='70%', size=36)
    text(d, (W - 120, 790), '100打席以上で企図最多:辰己 18回(8成功)', 26, MUTED, fade(t, 4, .5), 'rm')
    narr(d, t, dur, '2026年の盗塁成功率。ソフトバンク80.2%、日本ハム72.1%。楽天は67.9%で、7割の線に届いていない。')

def s_balance(d, t, dur):
    header(d, t, '楽天の盗塁収支', '72盗塁・34盗塁刺を得点期待値で換算')
    vals = [('全部 無死なら', '−2.9', RED), ('全部 一死なら', '−1.3', RED), ('全部 二死なら', '+0.5', GREEN)]
    for i, (l, v, c) in enumerate(vals):
        card(d, 150 + i * 560, 250, 500, 380, l, v + '点', None, c, fade(t, .5 + i * .6, .5), vs=110)
    text(d, (W / 2, 700), '実際はこの間 → 得点はほぼ増えていない', 40, GOLD, fade(t, 3, .5), 'mm')
    text(d, (W / 2, 770), '※何アウトで走ったかの内訳は公式記録にないため幅で示す。三盗も二盗として計算', 26, MUTED, fade(t, 1, .5), 'mm')
    narr(d, t, dur, '72盗塁と34盗塁刺を表で換算すると、合計はマイナス3点からプラス0.5点。リーグで一番走ったのに、得点はほぼ増えていない。')

def s_gdp(d, t, dur):
    header(d, t, 'もう一つのアウトの値段:併殺打', '無死一塁からの比較')
    a = fade(t, .3, .5)
    diamond(d, 250, 430, 110, {1}, a)
    text(d, (250, 580), '無死一塁 0.78', 34, FG, a, 'mm')
    b = fade(t, 1.4, .4)
    arrow(d, 390, 390, 520, 330, RED, b); text(d, (540, 300), '併殺 → 二死なし 0.09', 30, FG, b); text(d, (540, 340), '−0.70', 64, RED, b)
    c = fade(t, 2.4, .4)
    arrow(d, 390, 480, 520, 540, MUTED, c); text(d, (540, 510), '普通のアウト → 一死一塁 0.46', 30, FG, c); text(d, (540, 550), '−0.32', 64, MUTED, c)
    text(d, (250, 690), '差 0.38点を余計に失う', 34, GOLD, fade(t, 4, .4), 'mm')
    rows = sorted(T, key=lambda n: -T[n]['GDP'])
    text(d, (1060, 240), '2026年 併殺打', 30, MUTED, fade(t, 5, .4))
    hbars(d, t, [(n, T[n]['GDP'], RED if n == '楽天' else GRID) for n in rows], 1060, 300, 520, 48, 20, 130, lambda v: f'{v:.0f}', start=5.2, size=30)
    text(d, (1060, 740), '楽天 1打席あたり2.24%(平均1.83%なら約96本)', 26, FG, fade(t, 8, .4))
    text(d, (1060, 780), '差 約22本 → 約4〜8点', 30, GOLD, fade(t, 9, .4))
    narr(d, t, dur, 'もう一つのアウトの値段が併殺打。無死一塁で併殺ならマイナス0.70点。普通のアウトより0.38点余計に失う。楽天の併殺打118はリーグ最多。1打席あたり2.24%で、リーグ平均1.83%なら約96本。差の約22本で、4〜8点。')

def s_wins(d, t, dur):
    header(d, t, '得点を勝ちに直す', 'ピタゴラス勝率(指数1.83)を得点で微分 ・ 楽天 得点473・失点555・142試合')
    a = fade(t, .3, .5)
    box(d, 560, 230, 800, 220, a, col=GOLD)
    text(d, (W / 2, 340), '7.4点 = 1勝', 96, GOLD, a, 'mm')
    for i, (l, v) in enumerate([('併殺打', '−4〜−8点 → 約 −0.5〜−1勝'), ('盗塁', '−3〜+0.5点 → ほぼ 0勝')]):
        b = fade(t, 1.8 + i * .8, .4); y = 540 + i * 110
        d.rounded_rectangle([360, y - 45, 1560, y + 45], 14, fill=mix(CARD, b))
        text(d, (420, y), l, 44, MUTED, b, 'lm'); text(d, (1500, y), v, 48, FG, b, 'rm')
    narr(d, t, dur, '楽天の得点と失点では、約7.4点で1勝。併殺打の差は約0.5〜1勝。盗塁の収支はほぼ0勝。')

def s_end(d, t, dur):
    header(d, t, 'まとめ')
    bullets(d, t, ['盗塁は約7割成功して初めて得', '楽天の課題は走る回数ではなく成功率', 'アウト1つの値段がわかれば、作戦の損得は自分で計算できる'], 180, 280, 140, size=46)
    a = fade(t, 2.5, .5)
    text(d, (W / 2, 690), '注記:得点期待値は2026年パ・リーグの公式記録からマルコフ連鎖で算出した推定値。', 28, MUTED, a, 'mm')
    text(d, (W / 2, 735), '走者の進み方は仮定の値を含む(公開されたNPBの得点期待値表は未確認)', 28, MUTED, a, 'mm')
    narr(d, t, dur, '①盗塁は約7割成功して初めて得。②楽天の課題は走る回数ではなく成功率。③アウト1つの値段がわかれば、作戦の損得は自分で計算できる。')

SCENES = [(s_hook, 10), (s_q, 14), (s_states, 20), (s_markov, 31), (s_check, 19), (s_table, 26), (s_steal, 24),
          (s_bep, 23), (s_teams, 21), (s_balance, 17), (s_gdp, 27), (s_wins, 17), (s_end, 15)]
if __name__ == '__main__':
    print('total', V.render(SCENES, OUT))
