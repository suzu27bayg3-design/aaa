"""新しい指標のショート2本(1080x1920, 30fps, 各約52秒)。選手写真は使わない。
使い方: python3 make_metrics_shorts.py ../out.json rakuten2026_outvalue_short.mp4 rakuten2026_der_short.mp4
ショートは画面下部(約350px)に再生UIが重なるため、要素は y=100〜1520 に収める。
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vlib as V
V.W, V.H = 1080, 1920
from vlib import text, fade, mix, BG, FG, MUTED, GRID, RED, GOLD, BLUE, GREEN
from mlib import diamond, arrow, box, dashed_v
W, H = V.W, V.H
ONE, OUT_A, OUT_B = sys.argv[1:4]
T = json.load(open(ONE))['teams']
TEAMS = ['楽天', 'ソフトバンク', '西武', 'ロッテ', '日本ハム', 'オリックス']

def src(d, s):
    text(d, (W / 2, 120), s, 26, MUTED, 1, 'mm')

def title(d, t, s, sub=None, y=260):
    a = fade(t, 0, .4)
    for i, ln in enumerate(s.split('\n')):
        text(d, (W / 2, y + i * 88), ln, 72, FG, a, 'mm')
    if sub: text(d, (W / 2, y + len(s.split('\n')) * 88 + 10), sub, 36, MUTED, a, 'mm')
    d.rectangle([W / 2 - 60, y - 80, W / 2 + 60, y - 72], fill=mix(RED, a))

def tele(d, t, s, t0=.8, y=1330, col=FG):
    a = fade(t, t0, .4)
    lines = s.split('\n'); lh = 64; h = len(lines) * lh + 50
    d.rounded_rectangle([60, y, W - 60, y + h], 24, fill=mix((30, 35, 46), a))
    for i, ln in enumerate(lines): text(d, (W / 2, y + 25 + i * lh + lh / 2), ln, 46, col, a, 'mm')

def bars(d, t, items, y0, fmtv, vmax, ref=None, reflabel=None, bh=70, gap=34, size=40, start=.3):
    V.hbars(d, t, items, 70, y0, 600, bh, gap, vmax, fmtv, start=start, stagger=.1, ref=ref, reflabel=reflabel, size=size)

# ================= A: アウトの値段 =================
SA = '出典: NPB公式記録(npb.jp)・期待得点は公式記録からの推定値'

def a_hook(d, t, dur):
    text(d, (W / 2, 540), '楽天は', 90, FG, fade(t, .1, .3), 'mm')
    text(d, (W / 2, 690), '走るほど', 120, GOLD, fade(t, .4, .3), 'mm')
    text(d, (W / 2, 840), '損をした?', 120, RED, fade(t, .7, .3), 'mm')
    a = fade(t, 1.4, .4)
    sb = T['楽天']['bat']; att = sb['SB'] + sb['CS']
    text(d, (W / 2, 1060), f'盗塁企図 {att}回', 70, FG, a, 'mm')
    text(d, (W / 2, 1160), 'パ・リーグ1位', 50, GOLD, a, 'mm')

def a_value(d, t, dur):
    src(d, SA); title(d, t, '1つの盗塁の値段', '無死一塁(期待得点 0.78点)から二盗')
    a = fade(t, .4, .4)
    diamond(d, W / 2, 760, 170, {1}, a)
    b = fade(t, 1.5, .4)
    box(d, 90, 990, 420, 230, b, col=GREEN)
    text(d, (300, 1050), '成功 → 無死二塁', 34, MUTED, b, 'mm'); text(d, (300, 1140), '+0.22点', 70, GREEN, b, 'mm')
    c = fade(t, 2.5, .4)
    box(d, 570, 990, 420, 230, c, col=RED)
    text(d, (780, 1050), '失敗 → 一死なし', 34, MUTED, c, 'mm'); text(d, (780, 1140), '−0.55点', 70, RED, c, 'mm')
    tele(d, t, '失敗の損は、成功の得の約2.5倍', 4)

def a_bep(d, t, dur):
    src(d, SA); title(d, t, '損得が釣り合う成功率', '損益分岐点 p*')
    a = fade(t, .4, .4)
    text(d, (W / 2, 600), 'p* = 失う点 ÷ (得る点 + 失う点)', 44, FG, a, 'mm')
    text(d, (W / 2, 700), '= 0.55 ÷ (0.22 + 0.55)', 52, MUTED, fade(t, 1.4, .4), 'mm')
    text(d, (W / 2, 900), '約7割', 200, GOLD, fade(t, 2.6, .4), 'mm')
    text(d, (W / 2, 1060), '(無死71.5%・一死70.3%・二死66.2%)', 36, MUTED, fade(t, 3.4, .4), 'mm')
    tele(d, t, '7割以上成功しないと\n走るほど点が減る', 5)

def a_teams(d, t, dur):
    src(d, SA); title(d, t, '盗塁成功率', '盗塁 ÷ (盗塁 + 盗塁死)')
    rows = sorted(TEAMS, key=lambda n: -T[n]['bat']['SBp'])
    bars(d, t, [(n, T[n]['bat']['SBp'], RED if n == '楽天' else GRID) for n in rows], 520, lambda v: f'{v * 100:.1f}%', .9, ref=.70, reflabel='70%')
    tele(d, t, '楽天は67.9%で7割に届かず\n盗塁の収支は約−3〜+0.5点', 2.5)

def a_gdp(d, t, dur):
    src(d, SA); title(d, t, 'もう一つのアウト:併殺打', '6球団の併殺打')
    rows = sorted(TEAMS, key=lambda n: -T[n]['bat']['GDP'])
    bars(d, t, [(n, T[n]['bat']['GDP'], RED if n == '楽天' else GRID) for n in rows], 520, lambda v: f'{v:.0f}', 140)
    tele(d, t, '118本でリーグ最多\n打席あたり平均なら約96本\n差の約22本で 約4〜8点の損', 2.2)

def a_end(d, t, dur):
    src(d, SA)
    text(d, (W / 2, 600), '走るなら', 90, FG, fade(t, .1, .3), 'mm')
    text(d, (W / 2, 760), '7割', 200, GOLD, fade(t, .4, .3), 'mm')
    text(d, (W / 2, 960), 'アウトにも値段がある', 60, FG, fade(t, 1.2, .4), 'mm')
    tele(d, t, '注記:期待得点は\nNPB公式記録からの推定値\n走者の進み方の一部は仮定の値', 1.8, col=MUTED)

A = [(a_hook, 6), (a_value, 10), (a_bep, 10), (a_teams, 12), (a_gdp, 8), (a_end, 6)]

# ================= B: 守備効率 DER =================
SB_ = '出典: NPB公式記録(npb.jp)・DERは公式記録から算出した近似値'
ERR = [('ソフトバンク', 53), ('楽天', 57), ('ロッテ', 59), ('オリックス', 59), ('西武', 66), ('日本ハム', 88)]
DER = [('西武', .730), ('ソフトバンク', .725), ('ロッテ', .724), ('日本ハム', .720), ('楽天', .705), ('オリックス', .702)]

def b_hook(d, t, dur):
    text(d, (W / 2, 540), '失策は少ないのに', 80, FG, fade(t, .1, .3), 'mm')
    text(d, (W / 2, 690), '楽天の守備は', 90, FG, fade(t, .5, .3), 'mm')
    text(d, (W / 2, 840), '平均以下?', 120, RED, fade(t, .9, .3), 'mm')
    a = fade(t, 1.6, .4)
    text(d, (W / 2, 1060), '失策 57', 80, GOLD, a, 'mm')
    text(d, (W / 2, 1160), 'リーグで2番目に少ない', 46, MUTED, a, 'mm')

def dots(d, x0, y0, marks, a, r=26, gap=74):
    for i, m in enumerate(marks):
        x = x0 + i * gap
        if m == 'o': d.ellipse([x - r, y0 - r, x + r, y0 + r], outline=mix(GREEN, a), width=6)
        else:
            d.line([x - r, y0 - r, x + r, y0 + r], fill=mix(RED, a), width=7); d.line([x - r, y0 + r, x + r, y0 - r], fill=mix(RED, a), width=7)

def b_fpct(d, t, dur):
    src(d, SB_); title(d, t, '守備率が見るもの', '守った打球のうち、失策しなかった割合')
    a = fade(t, .4, .4)
    text(d, (W / 2, 580), '守備率 = (刺殺+補殺) ÷ (刺殺+補殺+失策)', 38, FG, a, 'mm')
    dots(d, 200, 760, 'ooooooooo', fade(t, 1.2, .4))
    text(d, (W / 2, 860), '触った打球をミスしなかったか', 40, MUTED, fade(t, 1.8, .4), 'mm')
    tele(d, t, '追いつけずにヒットになった打球は\n守備率に出てこない', 3.2)

def b_der(d, t, dur):
    src(d, SB_); title(d, t, 'DER(守備効率)', '前に飛んだ打球を、何割アウトにしたか')
    a = fade(t, .4, .4)
    text(d, (W / 2, 560), 'DER = 1 − (安打−本塁打)', 44, FG, a, 'mm')
    text(d, (W / 2, 630), '÷ (打席−四球−三振−死球−本塁打)', 40, FG, a, 'mm')
    dots(d, 200, 790, 'ooxoooxoo', fade(t, 1.4, .4))
    text(d, (W / 2, 890), '○ アウト  × ヒット', 40, MUTED, fade(t, 1.8, .4), 'mm')
    tele(d, t, '捕れなかった打球も数える\n失策による出塁は含めない(近似)', 3.0)

def b_rank(d, t, dur):
    src(d, SB_); title(d, t, '順位が入れ替わる', '左:失策の少なさ  右:DER')
    xl, xr, y0, gap = 300, 780, 560, 110
    text(d, (xl, 490), '失策', 40, MUTED, fade(t, .3, .4), 'mm'); text(d, (xr, 490), 'DER', 40, MUTED, fade(t, .3, .4), 'mm')
    for i, (n, v) in enumerate(ERR):
        a = fade(t, .5 + i * .1, .4); c = RED if n == '楽天' else FG
        text(d, (xl, y0 + i * gap), f'{i + 1}. {n}', 36, c, a, 'mm'); text(d, (xl, y0 + i * gap + 40), f'{v}', 30, MUTED, a, 'mm')
    for i, (n, v) in enumerate(DER):
        a = fade(t, 1.6 + i * .1, .4); c = RED if n == '楽天' else FG
        text(d, (xr, y0 + i * gap), f'{i + 1}. {n}', 36, c, a, 'mm'); text(d, (xr, y0 + i * gap + 40), f'{v:.3f}'[1:], 30, MUTED, a, 'mm')
    b = fade(t, 3.2, .5)
    arrow(d, xl + 150, y0 + gap, xl + 150 + (xr - xl - 300) * b, y0 + gap + 3 * gap * b, RED, b)
    tele(d, t, '失策は2番目に少ないのに\nDERは5位', 4)

def grid(d, cx, y0, hits, a, col, label, sub):
    cell = 36
    x0 = cx - 5 * cell
    for k in range(100):
        r, c = divmod(k, 10)
        x = x0 + c * cell; y = y0 + r * cell
        f = col if k < hits else GRID
        d.ellipse([x + 5, y + 5, x + cell - 5, y + cell - 5], fill=mix(f, a))
    text(d, (cx, y0 - 40), label, 38, FG, a, 'mm')
    text(d, (cx, y0 + 10 * cell + 40), sub, 36, col, a, 'mm')

def b_dots(d, t, dur):
    src(d, SB_); title(d, t, '前に飛んだ打球100本で', 'ヒットになった数')
    grid(d, 290, 540, 28, fade(t, .4, .4), BLUE, 'リーグ平均', '約28本(28.2)')
    grid(d, 790, 540, 30, fade(t, 1.2, .4), RED, '楽天', '約30本(29.5)')
    text(d, (W / 2, 1060), '年間 約44本 ≒ 最大30点', 60, GOLD, fade(t, 2.6, .4), 'mm')
    tele(d, t, '100本で2本の差でも\n1年分では大きい', 4)

def b_end(d, t, dur):
    src(d, SB_); title(d, t, 'ただし', None)
    for i, s in enumerate(['DERには投手の打球の質も混ざる', '本拠地の広さ・芝も混ざる', '守備だけの責任とは言い切れない']):
        text(d, (W / 2, 520 + i * 110), s, 46, FG, fade(t, .3 + i * .5, .4), 'mm')
    tele(d, t, '注記:前に飛んだ打球の数は\n公式記録から計算\n失策による出塁は含めず(近似値)', 2.2, col=MUTED)

B = [(b_hook, 6), (b_fpct, 9), (b_der, 9), (b_rank, 10), (b_dots, 10), (b_end, 8)]

if __name__ == '__main__':
    print('A', V.render(A, OUT_A, plain=tuple(f for f, _ in A)))
    print('B', V.render(B, OUT_B, plain=tuple(f for f, _ in B)))
