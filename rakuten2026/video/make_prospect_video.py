"""楽天プロスペクト 2026 解説動画。
使い方: python3 make_prospect_video.py ../farm_out.json ../out.json prospects.mp4
"""
import json, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlib import *
import vphoto

FARM, ONE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
D = json.load(open(FARM)); O = json.load(open(ONE)); C = D['ctx']
B = {r['name']: r for r in D['bat']}; P = {r['name']: r for r in D['pit']}
OB = {r['name']: r for r in O['bat']}; OP = {r['name']: r for r in O['pit']}
def ipf(x): w = int(x + 1e-9); f = round((x - w) * 3); return f'{w}.{f}' if f else f'{w}'
pct = lambda v: f'{v * 100:.1f}%'

def card(d, t, x, y, w, h, title, sub, lines, col, t0, big=56):
    a = fade(t, t0, .5)
    d.rounded_rectangle([x, y, x + w, y + h], 20, fill=mix((26, 31, 42), a), outline=mix(col, a), width=3)
    text(d, (x + 40, y + 36), title, 52, col, a)
    text(d, (x + 40, y + 104), sub, 28, MUTED, a)
    vphoto.circle(title, x + w - 40 - 60, y + 90, 60, a, ring=mix(col, a))
    for i, (k, v, note) in enumerate(lines):
        yy = y + 170 + i * 112; b = fade(t, t0 + .4 + i * .25, .4)
        text(d, (x + 40, yy), k, 32, MUTED, b); text(d, (x + w - 40, yy - 6), v, big, FG, b, 'ra')
        if note: text(d, (x + 40, yy + 44), note, 26, MUTED, b)

def s_title(d, t, dur):
    for i in range(7):
        x = 160 + i * 240; h = 60 + 40 * i; p = ease((t - .1 * i) / 1.2)
        d.rectangle([x, H - 140 - h * p, x + 150, H - 140], fill=mix(GOLD if i == 6 else GRID, .55 * fade(t, .1, .6)))
    text(d, (W / 2, 300), '東北楽天ゴールデンイーグルス', 60, GOLD, fade(t, .2, .8), 'mm')
    text(d, (W / 2, 420), 'プロスペクト分析 2026', 112, FG, fade(t, .6, .8), 'mm')
    text(d, (W / 2, 540), 'ファーム(2軍)のデータで探す「次の主力」', 46, MUTED, fade(t, 1.2, .8), 'mm')

def s_define(d, t, dur):
    header(d, t, 'プロスペクトの見方', '対象:2026年7月1日時点で25歳以下の選手')
    pts = [('① 年齢', f'同じ成績なら若いほど伸びしろ大。東地区の平均年齢は打者{C["bat_age"]:.1f}歳・投手{C["pit_age"]:.1f}歳'),
           ('② 率で見る', '三振率・四球率・ISO(長打力)は、打率より少ない打席で実力が表れやすい'),
           ('③ 打席数に注意', '打席・投球回が少ないほど偶然の影響が大きく、翌年は平均へ戻りやすい')]
    for i, (k, v) in enumerate(pts):
        a = fade(t, .5 + i * .8, .5); y = 260 + i * 170
        d.rounded_rectangle([160, y, 1760, y + 140], 16, fill=mix((26, 31, 42), a))
        text(d, (210, y + 70), k, 46, GOLD, a, 'lm'); text(d, (600, y + 70), v, 33, FG, a, 'lm')
    caption(d, t, 'ファームの指標は東地区5球団(楽天・日本ハム・ロッテ・ヤクルト・オイシックス)の平均を基準に計算。', dur)

def s_league(d, t, dur):
    header(d, t, '2026 ファーム・リーグ東地区', '楽天ファームは2位')
    st = [('日本ハム', 62, 42, 7), ('楽天', 57, 55, 5), ('ロッテ', 51, 56, 7), ('ヤクルト', 48, 56, 8), ('オイシックス', 46, 69, 4)]
    for i, (tm, w, l, dr) in enumerate(st):
        y = 250 + i * 110; a = fade(t, .3 + i * .15, .4)
        d.rounded_rectangle([340, y, 1580, y + 88], 12, fill=mix(RED if tm == '楽天' else GRID, a * (1 if tm == '楽天' else .7)))
        text(d, (380, y + 44), f'{i + 1}位', 40, FG, a, 'lm'); text(d, (520, y + 44), tm, 44, FG, a, 'lm')
        text(d, (1540, y + 44), f'{w}勝 {l}敗 {dr}分  勝率 {w / (w + l):.3f}'.replace('0.', '.', 1), 40, FG, a, 'rm')
    caption(d, t, '1軍は最下位だったが、ファームは勝ち越して東地区2位。\nただしファームの勝敗は育成優先の起用に左右されるため、個人の中身を見ることが大切。', dur)

def s_grads(d, t, dur):
    header(d, t, 'すでに1軍で戦力になった若手', '2026年 1軍成績(25歳以下)')
    m, n, s, k = OB['宗山 塁'], OB['中島 大輔'], OP['荘司 康誠'], OP['古謝 樹']
    items = [('宗山 塁', '内野手・23歳', 'wRC+', f'{m["wRCp"]:.0f}', RED), ('中島 大輔', '外野手・25歳', 'wRC+', f'{n["wRCp"]:.0f}', RED),
             ('荘司 康誠', '投手・25歳', 'FIP', f'{s["FIP"]:.2f}', GOLD), ('古謝 樹', '投手・24歳', 'FIP', f'{k["FIP"]:.2f}', GOLD)]
    anyp = any(vphoto.has(it[0]) for it in items)
    for i, (nmv, sub, kk, v, col) in enumerate(items):
        x = 130 + i * 425; a = fade(t, .3 + i * .3, .5)
        if anyp:   # 顔写真レイアウト(写真のない選手はイニシャル円)
            d.rounded_rectangle([x, 230, x + 385, 780], 20, fill=mix((26, 31, 42), a), outline=mix(col, a), width=3)
            if not vphoto.circle(nmv, x + 192, 330, 80, a, ring=mix(col, a)):
                d.ellipse([x + 112, 250, x + 272, 410], fill=mix((40, 46, 60), a), outline=mix(col, a), width=3)
                text(d, (x + 192, 330), nmv[0], 80, MUTED, a, 'mm')
            text(d, (x + 192, 460), nmv, 48, col, a, 'mm'); text(d, (x + 192, 520), sub, 28, MUTED, a, 'mm')
            text(d, (x + 192, 610), kk, 34, MUTED, a, 'mm'); text(d, (x + 192, 710), v, 100, FG, a, 'mm')
        else:
            d.rounded_rectangle([x, 260, x + 385, 700], 20, fill=mix((26, 31, 42), a), outline=mix(col, a), width=3)
            text(d, (x + 192, 330), nmv, 48, col, a, 'mm'); text(d, (x + 192, 395), sub, 28, MUTED, a, 'mm')
            text(d, (x + 192, 490), kk, 34, MUTED, a, 'mm'); text(d, (x + 192, 590), v, 100, FG, a, 'mm')
    caption(d, t, '宗山・中島は打線の中心、荘司・古謝は先発ローテーションの柱に。\n彼らは「卒業組」。ここからはファームにいる次の世代を見ていく。', dur)

def s_scatter(d, t, dur):
    header(d, t, '打者:年齢 × ファームでの打撃(wRC+)', 'ファーム80打席以上 ・ 100 = 東地区の平均打者')
    rows = [r for r in D['bat'] if r['PA'] >= 80 and r['age']]
    x0, y0, x1, y1 = 300, 200, 1560, 790; ax0, ax1, wy0, wy1 = 18, 36, 20, 200
    X = lambda v: x0 + (v - ax0) / (ax1 - ax0) * (x1 - x0); Y = lambda v: y1 - (v - wy0) / (wy1 - wy0) * (y1 - y0)
    d.rectangle([x0, y0, x1, y1], outline=GRID, width=2)
    for v in range(20, 37, 4): d.line([X(v), y0, X(v), y1], fill=GRID); text(d, (X(v), y1 + 28), f'{v}歳', 26, MUTED, 1, 'mm')
    for v in (50, 100, 150): d.line([x0, Y(v), x1, Y(v)], fill=GRID); text(d, (x0 - 16, Y(v)), str(v), 26, MUTED, 1, 'rm')
    a = fade(t, .4, .5)
    d.rectangle([x0, y0, X(25.5), y1], fill=mix((40, 34, 24), a * .9))
    text(d, (x0 + 16, y0 + 24), 'プロスペクト(25歳以下)', 28, GOLD, a, 'lm')
    for yy in range(y0, y1, 18): d.line([X(C['bat_age']), yy, X(C['bat_age']), yy + 9], fill=mix(MUTED, a), width=2)
    text(d, (X(C['bat_age']) + 8, y1 - 20), f'東地区平均 {C["bat_age"]:.1f}歳', 24, MUTED, a, 'lm')
    for xx in range(x0, x1, 18): d.line([xx, Y(100), xx + 9, Y(100)], fill=mix(MUTED, a), width=2)
    hl = {'吉納 翼', '吉野 創士', '陽 柏翔', '金子 京介', '小森 航大郎'}
    for i, r in enumerate(sorted(rows, key=lambda r: r['PA'])):
        b = fade(t, .8 + i * .05, .3); pr = r['age'] <= 25
        rr = 7 + r['PA'] / 30; x, y = X(r['age'] + (i % 3 - 1) * .12), Y(max(wy0, min(wy1, r['wRCp'])))
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=mix(GOLD if pr else MUTED, b * (.9 if pr else .5)))
        if r['name'] in hl:
            left = r['name'] in ('繁永 晟', '陽 柏翔')
            text(d, (x - rr - 8 if left else x + rr + 8, y + (14 if r['name'] == '繁永 晟' else 0)), r['name'].split(' ')[0], 28, FG, fade(t, 2.6, .4), 'rm' if left else 'lm')
    text(d, (x1, y1 + 64), '年齢 →', 28, MUTED, 1, 'rm'); text(d, (x0 - 16, y0 + 14), 'wRC+', 26, MUTED, 1, 'rm')
    caption(d, t, '左上(若くて打てている)ほど有望。円の大きさは打席数。\n21〜23歳で平均以上の陽・吉野・吉納が「若さ」と「結果」を両立している。', dur)

def s_power(d, t, dur):
    header(d, t, '1軍の課題「長打力」に応える2人', f'1軍チームISOはリーグ5位(.113)')
    y, k = B['吉納 翼'], B['金子 京介']
    card(d, t, 110, 220, 820, 600, '吉納 翼', f'外野手・{y["age"]}歳・左打', [
        ('ISO(長打力)', f3(y['ISO']), f'東地区平均 {f3(C["iso"])} の約1.8倍'),
        ('本塁打 / 打席', f'{y["HR"]} / {y["PA"]}', ''),
        ('wRC+', f'{y["wRCp"]:.0f}', f'BB% {pct(y["BBp"])}:四球も選べる')], GOLD, .3)
    card(d, t, 990, 220, 820, 600, '金子 京介', f'内野手・{k["age"]}歳・右打', [
        ('本塁打', f'{k["HR"]}', 'チームのファーム最多'),
        ('ISO', f3(k['ISO']), ''),
        ('三振率 K%', pct(k['Kp']), f'東地区平均 {pct(C["k"])}:確実性が課題')], RED, 1.4)
    caption(d, t, '吉納は打率.230でも長打と四球で平均以上の得点力。1軍に足りない「長打」を持つ。\n金子は22歳で13本塁打と素材は一級品。三振を減らせるかが1軍定着の鍵。', dur)

def s_growth(d, t, dur):
    header(d, t, '前年からの成長(ファームOPS 2025 → 2026)', '25歳以下・両年とも50打席以上')
    rows = [(r['name'], r['f25_OPS'], r['OPS'], r['age']) for r in D['bat']
            if r['age'] and r['age'] <= 25 and r['f25_OPS'] is not None and r['PA'] >= 80]
    rows.sort(key=lambda x: -(x[2] - x[1]))
    x0, x1 = 760, 1500; lo, hi = .45, 1.05
    X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)
    for v in (.5, .6, .7, .8, .9, 1.0):
        d.line([X(v), 220, X(v), 220 + len(rows) * 80], fill=GRID)
        text(d, (X(v), 208), f'{v:.3f}'.replace('0.', '.'), 24, MUTED, 1, 'ms')
    for i, (n, a25, a26, age) in enumerate(rows):
        y = 260 + i * 80; p = ease((t - .5 - i * .12) / .8); a = fade(t, .2 + i * .1, .3)
        col = GREEN if a26 >= a25 else RED
        text(d, (x0 - 40, y), f'{n}({age})', 32, FG, a, 'rm')
        d.ellipse([X(a25) - 9, y - 9, X(a25) + 9, y + 9], fill=mix(MUTED, a))
        xe = X(a25) + (X(a26) - X(a25)) * p
        d.line([X(a25), y, xe, y], fill=mix(col, a), width=7); d.ellipse([xe - 12, y - 12, xe + 12, y + 12], fill=mix(col, a))
        if p > .9: text(d, (x1 + 50, y), f'{a26 - a25:+.3f}'.replace('0.', '.'), 32, col, a, 'lm')
    caption(d, t, '陽 柏翔は21歳でOPSが約.18上昇し、最も伸びた一人。吉野・吉納も着実にレベルアップ。\n小森は大幅上昇だが、打席数が少ない点に注意(次のシーン)。', dur)

def s_sample(d, t, dur):
    k = B['小森 航大郎']; ab = k['AB']; p = k['AVG']; se = math.sqrt(p * (1 - p) / ab); lo_, hi_ = p - 1.96 * se, p + 1.96 * se
    header(d, t, '基礎原理:少ない打席は「ぶれる」', f'小森 航大郎(内野手・{k["age"]}歳・現役ドラフトで移籍)ファーム {k["PA"]}打席')
    text(d, (W / 2, 280), f'打率 {f3(p)}  wRC+ {k["wRCp"]:.0f}  三振率 {pct(k["Kp"])}', 56, FG, fade(t, .3, .5), 'mm')
    x0, x1 = 360, 1560; X = lambda v: x0 + (v - .15) / (.50 - .15) * (x1 - x0)
    a = fade(t, 1.2, .5); yb = 520
    d.line([x0, yb, x1, yb], fill=mix(GRID, a), width=3)
    for v in (.20, .25, .30, .35, .40, .45): d.line([X(v), yb - 10, X(v), yb + 10], fill=mix(MUTED, a), width=2); text(d, (X(v), yb + 44), f3(v), 28, MUTED, a, 'mm')
    q = ease((t - 1.6) / 1.2)
    d.rounded_rectangle([X(p) - (X(p) - X(lo_)) * q, yb - 26, X(p) + (X(hi_) - X(p)) * q, yb + 26], 10, fill=mix(GOLD, .45 * a))
    d.ellipse([X(p) - 14, yb - 14, X(p) + 14, yb + 14], fill=mix(GOLD, a))
    text(d, (X(p), yb - 60), f'実力の範囲(95%)  {f3(lo_)} 〜 {f3(hi_)}', 34, GOLD, fade(t, 2.4, .5), 'mm')
    text(d, (W / 2, 690), '打率の誤差 ≒ 1.96 × √( 打率 × (1 − 打率) ÷ 打数 )', 40, FG, fade(t, 3.0, .5), 'mm')
    caption(d, t, f'{ab}打数では、本当の実力が.270台でも.366を打つことは十分起こり得る。\nただし三振率3.4%は少ない打席でも安定しやすい指標で、コンタクト能力の高さは本物の可能性。', dur)

def s_pitch(d, t, dur):
    header(d, t, '投手:K-BB%(三振率 − 四球率)', 'ファーム15回以上 ・ 25歳以下')
    rows = sorted([r for r in D['pit'] if r['age'] and r['age'] <= 25 and r['IP'] >= 15], key=lambda r: -r['KBBp'])[:10]
    hbars(d, t, [(f'{r["name"]}({r["age"]})', r['KBBp'] * 100, GOLD if r['role'] == 'SP' else BLUE) for r in rows], 280, 220, 1050, 44, 14, 28,
          lambda v: f'{v:.1f}%', stagger=.1, ref=(C['pk'] - C['pbb']) * 100, reflabel=f'東地区平均 {(C["pk"] - C["pbb"]) * 100:.1f}%', size=32)
    text(d, (1640, 260), '■ 先発', 30, GOLD, fade(t, .3, .3)); text(d, (1640, 305), '■ 救援', 30, BLUE, fade(t, .3, .3))
    caption(d, t, 'K-BB%は少ない投球回でも実力が表れやすく、投手の将来性を測る代表的な指標。\n中込・田中・日當の救援3人が平均を大きく上回る。', dur)

def s_pcards(d, t, dur):
    header(d, t, '注目の投手プロスペクト', None)
    n, h, o = P['中込 陽翔'], P['日當 直喜'], P['大内 誠弥']
    card(d, t, 80, 180, 570, 640, '中込 陽翔', f'投手・{n["age"]}歳・救援', [
        ('K-BB%', pct(n['KBBp']), ''), ('FIP', f'{n["FIP"]:.2f}', ''), ('三振率', pct(n['Kp']), '1軍でも13.1回を経験')], BLUE, .3, big=52)
    card(d, t, 675, 180, 570, 640, '日當 直喜', f'投手・{h["age"]}歳・救援・戦力外', [
        ('三振率 K%', pct(h['Kp']), '20歳で三振を奪う力'), ('四球率 BB%', pct(h['BBp']), '制球が次の課題'), ('FIP', f'{h["FIP"]:.2f}', '')], BLUE, 1.1, big=52)
    card(d, t, 1270, 180, 570, 640, '大内 誠弥', f'投手・{o["age"]}歳・先発', [
        ('投球回', ipf(o['IP']), 'チームのファーム最多'), ('FIP', f'{o["FIP"]:.2f}', f'防御率 {o["ERA"]:.2f} より良い'), ('K-BB%', pct(o['KBBp']), '')], GOLD, 1.9, big=52)
    caption(d, t, '中込はK-BB%25%と1軍の藤平並み。日當は20歳で奪三振力が際立つ。\n大内は20歳で100回超を投げ切った耐久性が武器。FIPは防御率より良く、内容は数字以上。', dur)

def s_rank(d, t, dur):
    header(d, t, 'データで選ぶ 楽天プロスペクト TOP5', '年齢・ファームの指標・前年からの伸びを総合(独自評価)')
    top = [('吉納 翼', '外野手・23歳', 'ISO .221 — 1軍に足りない長打力'),
           ('陽 柏翔', '内野手・21歳', '最年少クラスで wRC+113、OPS +.18 の急成長'),
           ('吉野 創士', '外野手・22歳', 'wRC+119 チーム上位、打率・長打・四球のバランス'),
           ('中込 陽翔', '投手・24歳', 'K-BB% 25.0%、すぐ1軍で通用する救援候補'),
           ('大内 誠弥', '投手・20歳', '20歳で100回超、将来の先発ローテ候補')]
    anyp = any(vphoto.has(t_[0]) for t_ in top)
    for i, (n, sub, why) in enumerate(top):
        y = 210 + i * 125; a = fade(t, .3 + i * .5, .5)
        d.ellipse([150, y, 240, y + 90], fill=mix(GOLD if i == 0 else RED, a)); text(d, (195, y + 45), str(i + 1), 50, FG, a, 'mm')
        dx = 0
        if anyp:
            dx = 110
            if not vphoto.circle(n, 325, y + 45, 45, a, ring=mix(GOLD if i == 0 else RED, a)):
                d.ellipse([280, y, 370, y + 90], fill=mix((40, 46, 60), a)); text(d, (325, y + 45), n[0], 44, MUTED, a, 'mm')
        text(d, (280 + dx, y + 10), n, 48, FG, a); text(d, (600 + dx, y + 22), sub, 30, MUTED, a)
        text(d, (282 + dx, y + 68), why, 30, MUTED, a)
    text(d, (1500, 300), '次点', 34, GOLD, fade(t, 3.0, .5))
    for i, (s, st) in enumerate([('日當 直喜(投・20)', '戦力外'), ('金子 京介(内・22)', ''), ('小森 航大郎(内・23)', '現役ドラフトで移籍')]):
        text(d, (1500, 360 + i * 80), s, 32, FG, fade(t, 3.2 + i * .2, .4))
        if st: text(d, (1500, 398 + i * 80), st, 24, RED, fade(t, 3.2 + i * .2, .4))

def s_end(d, t, dur):
    text(d, (W / 2, 300), '注意点と出典', 60, FG, fade(t, .2, .6), 'mm')
    lines = ['データ: NPB公式記録 2026年 ファーム個人成績(東地区5球団)・2025年イースタン・リーグ成績・選手一覧(生年月日)',
             'wRC+・FIP は東地区平均を基準に公式記録から独自に算出した近似値(球場補正なし)',
             'ファームの成績は1軍でそのまま出るわけではない(相手のレベル差)',
             '順位は公開記録だけに基づく独自評価で、スカウティング情報(球速・守備など)は含まない']
    for i, s in enumerate(lines): text(d, (W / 2, 440 + i * 80), s, 32, MUTED, fade(t, .5 + i * .3, .5), 'mm')

def s_obo(d, t, dur):
    o = B['大坪 梓恩']
    header(d, t, '育成の大型外野手:大坪 梓恩', f'外野手・{o["age"]}歳・右投右打・190cm 110kg・育成選手')
    card(d, t, 110, 220, 820, 600, '長所:長打の素材', '初めての2軍で平均以上の長打力', [
        ('ISO(長打力)', f3(o['ISO']), f'東地区平均 {f3(C["iso"])}'),
        ('二塁打 / 本塁打', f'{o["2B"]} / {o["HR"]}', '二塁打は将来の本塁打の予備軍'),
        ('打点', f'{o["RBI"]}', '')], GOLD, .3)
    card(d, t, 990, 220, 820, 600, '課題:選球眼', '四球が少なく出塁できていない', [
        ('四球率 BB%', pct(o['BBp']), f'東地区平均 {pct(C["bb"])} の約半分'),
        ('出塁率', f3(o['OBP']), f'東地区平均 {f3(C["obp"])}'),
        ('wRC+', f'{o["wRCp"]:.0f}', '現時点では平均を下回る')], RED, 1.4)
    caption(d, t, '若い打者は二塁打が年齢とともに本塁打へ変わりやすく、体格を考えると長打はまだ伸びる余地がある。\n四球率を7〜8%台に上げられれば、同じく育成から支配下になった金子に続く候補に。', dur)

BAT_NOTE = {'小森 航大郎': '現役ドラフトで移籍。打席少', '吉野 創士': '総合力が高い', '吉納 翼': '長打力はチーム随一', '陽 柏翔': '21歳で平均以上',
            '繁永 晟': '打率.318、長打は0本', '武藤 敦貴': '9盗塁、出塁も良い', '入江 大樹': '四球を選べる', '金子 京介': '13本塁打、三振多い',
            '大坪 梓恩': '長打素材、四球少', '阪上 翔也': 'チーム最多打席', '岸本 佑也': '19歳、チーム最年少', '幌村 黛汰': '俊足タイプ',
            '水上 桂': '捕手', 'ワォーターズ': '12盗塁、打撃は課題'}
PIT_NOTE = {'中込 陽翔': '藤平並みのK-BB%', '田中 千晴': '三振30%、四球が課題', '日當 直喜': '戦力外。奪三振力は高い', '古謝 樹': '1軍ローテの調整登板',
            '伊藤 樹': '1軍でも30回を経験', '大内 誠弥': '20歳で2軍最多投球回', '松田 啄磨': 'FIPは防御率より良い', '中沢 匠磨': '防御率1.71、内容は平均的',
            '藤原 聡大': '四球率14.6%が課題', '江原 雅裕': '四球率が課題', '古賀 康誠': '21歳左腕、75回', '坂井 陽翔': '防御率2.59もFIPは4.88',
            '渡辺 翔太': '四球率が課題'}

def table_scene(d, t, cols, rows, y0=200, rh=44, size=28):
    a = fade(t, .2, .4)
    for x, lbl, anc in cols: text(d, (x, y0), lbl, 26, MUTED, a, 'ls' if anc == 'l' else 'rs')
    d.line([120, y0 + 12, 1800, y0 + 12], fill=mix(GRID, a), width=2)
    for i, (vals, hi) in enumerate(rows):
        y = y0 + 22 + i * rh; b = fade(t, .4 + i * .08, .3)
        if hi: d.rectangle([120, y, 1800, y + rh - 4], fill=mix((44, 38, 26), b))
        for (x, _, anc), (v, col) in zip(cols, vals):
            text(d, (x, y + rh / 2 - 2), v, size, col, b, 'lm' if anc == 'l' else 'rm')

def s_bat_list(d, t, dur):
    header(d, t, '打者プロスペクト 全14人', '25歳以下・2軍80打席以上(wRC+順) ・ 育 = 育成選手')
    rows = sorted([r for r in D['bat'] if r['age'] and r['age'] <= 25 and r['PA'] >= 80], key=lambda r: -r['wRCp'])
    cols = [(140, '選手', 'l'), (560, '年齢', 'r'), (640, '打席', 'r'), (740, '本塁打', 'r'), (840, '盗塁', 'r'), (960, '打率', 'r'),
            (1080, 'ISO', 'r'), (1200, 'BB%', 'r'), (1320, 'K%', 'r'), (1430, 'wRC+', 'r'), (1480, 'ひとこと', 'l')]
    out = []
    for r in rows:
        wc = GREEN if r['wRCp'] >= 100 else (RED if r['wRCp'] < 80 else FG)
        out.append(([(r['name'] + (' 育' if r['dev'] else ''), GOLD if r['dev'] else FG), (str(r['age']), FG), (str(r['PA']), FG), (str(r['HR']), FG),
                     (str(r['SB']), FG), (f3(r['AVG']), FG), (f3(r['ISO']), GOLD if r['ISO'] >= C['iso'] else FG),
                     (f'{r["BBp"] * 100:.1f}', RED if r['BBp'] < .06 else FG), (f'{r["Kp"] * 100:.1f}', RED if r['Kp'] > .25 else FG),
                     (f'{r["wRCp"]:.0f}', wc), (BAT_NOTE.get(r['name'], ''), MUTED)], r['name'] == '大坪 梓恩'))
    table_scene(d, t, cols, out, y0=218, rh=44)
    caption(d, t, f'ISOが東地区平均({f3(C["iso"])})以上は金色、四球率6%未満・三振率25%超は赤。\n平均以上の打撃(wRC+100超)は7人。育成4人は今後の伸びに期待。', dur)

def s_pit_list(d, t, dur):
    header(d, t, '投手プロスペクト 全13人', '25歳以下・2軍15回以上(K-BB%順) ・ 育 = 育成選手')
    rows = sorted([r for r in D['pit'] if r['age'] and r['age'] <= 25 and r['IP'] >= 15], key=lambda r: -r['KBBp'])
    cols = [(140, '選手', 'l'), (520, '年齢', 'r'), (620, '役割', 'r'), (740, '投球回', 'r'), (860, '防御率', 'r'), (970, 'FIP', 'r'),
            (1080, 'K%', 'r'), (1190, 'BB%', 'r'), (1320, 'K-BB%', 'r'), (1380, 'ひとこと', 'l')]
    out = []
    for r in rows:
        out.append(([(r['name'] + (' 育' if r['dev'] else ''), GOLD if r['dev'] else FG), (str(r['age']), FG), ('先発' if r['role'] == 'SP' else '救援', FG),
                     (ipf(r['IP']), FG), (f'{r["ERA"]:.2f}', FG), (f'{r["FIP"]:.2f}', GREEN if r['FIP'] <= 3.5 else (RED if r['FIP'] >= 4.6 else FG)),
                     (f'{r["Kp"] * 100:.1f}', GOLD if r['Kp'] >= .25 else FG), (f'{r["BBp"] * 100:.1f}', RED if r['BBp'] >= .12 else FG),
                     (f'{r["KBBp"] * 100:.1f}', GREEN if r['KBBp'] >= (C['pk'] - C['pbb']) else FG), (PIT_NOTE.get(r['name'], ''), MUTED)], False))
    table_scene(d, t, cols, out, y0=218, rh=46)
    caption(d, t, f'K-BB%が東地区平均({(C["pk"] - C["pbb"]) * 100:.1f}%)以上は緑、四球率12%以上は赤。\n若手投手の多くは「四球」が共通の課題。三振を奪える中込・田中・日當が一歩リード。', dur)

def dive(d, t, dur, name, head, sub, lines, col, cap, pos):
    header(d, t, head, sub)
    a = fade(t, .2, .5)
    if not vphoto.panel(name, 120, 210, 480, 580, a):
        d.rounded_rectangle([120, 210, 600, 790], 24, fill=mix((26, 31, 42), a), outline=mix(GRID, a), width=3)
        text(d, (360, 440), name[0], 200, MUTED, a, 'mm'); text(d, (360, 600), pos, 44, MUTED, a, 'mm')
    x, y, w, h = 680, 210, 1120, 580; a = fade(t, .4, .4)
    d.rounded_rectangle([x, y, x + w, y + h], 20, fill=mix((26, 31, 42), a), outline=mix(col, a), width=3)
    for i, (k, v, note) in enumerate(lines):
        yy = y + 60 + i * 118; b = fade(t, .7 + i * .25, .4)
        text(d, (x + 40, yy), k, 32, MUTED, b); text(d, (x + w - 40, yy - 6), v, 60, FG, b, 'ra')
        if note: text(d, (x + 40, yy + 44), note, 26, MUTED, b)
    caption(d, t, cap, dur)

def s_d_yoshino(d, t, dur):
    r = B['吉納 翼']
    dive(d, t, dur, '吉納 翼', 'TOP1 深掘り:吉納 翼', f'外野手・{r["age"]}歳・左打 ・ 2026年ファーム', [
        ('打率 / 出塁率 / 長打率', f'{f3(r["AVG"])} / {f3(r["OBP"])} / {f3(r["SLG"])}', f'{r["G"]}試合 {r["PA"]}打席 ・ OPS {f3(r["OPS"])}'),
        ('ISO(長打力)', f3(r['ISO']), f'東地区平均 {f3(C["iso"])} の約{r["ISO"] / C["iso"]:.1f}倍 ・ 本塁打{r["HR"]}'),
        ('wRC+', f'{r["wRCp"]:.0f}', f'前年(2025ファーム)は{r["f25_wRCp"]:.0f} ・ 1年で大きく伸びた'),
        ('三振率', pct(r['Kp']), f'東地区平均{C["k"] * 100:.1f}%より高い=確実性が課題')], GOLD, '長打力は東地区トップクラス。三振の多さを減らせるかが、1軍で通用する最大のカギ。\n1軍では15打席のみで、数字は参考にならない(サンプルが少なすぎる)。', '外野手')

def s_d_you(d, t, dur):
    r = B['陽 柏翔']
    dive(d, t, dur, '陽 柏翔', 'TOP2 深掘り:陽 柏翔', f'内野手・{r["age"]}歳・左打 ・ 2026年ファーム', [
        ('打率 / 出塁率 / 長打率', f'{f3(r["AVG"])} / {f3(r["OBP"])} / {f3(r["SLG"])}', f'{r["G"]}試合 {r["PA"]}打席 ・ OPS {f3(r["OPS"])}'),
        ('OPSの伸び', f3(r['OPS'] - r['f25_OPS']).join(['+', '']), f'前年 {f3(r["f25_OPS"])} → 今年 {f3(r["OPS"])}'),
        ('wRC+', f'{r["wRCp"]:.0f}', f'前年は{r["f25_wRCp"]:.0f} ・ 21歳は東地区の打者平均({C["bat_age"]:.1f}歳)より約4歳若い'),
        ('BABIP', f3(r['BABIP']), f'平均 {f3(C["babip"])} を大きく上回る=運の上積みの可能性')], RED, '21歳で平均を超える打撃は大きな価値。ただしBABIP.358は高く、来年は打率が下がる可能性も。\n運を除いた力は、ISOや三振率など「運に左右されにくい指標」で確認していく。', '内野手')

def s_d_yoshino2(d, t, dur):
    r = B['吉野 創士']
    dive(d, t, dur, '吉野 創士', 'TOP3 深掘り:吉野 創士', f'外野手・{r["age"]}歳・右打 ・ 2026年ファーム', [
        ('打率 / 出塁率 / 長打率', f'{f3(r["AVG"])} / {f3(r["OBP"])} / {f3(r["SLG"])}', f'{r["G"]}試合 {r["PA"]}打席 ・ OPS {f3(r["OPS"])}'),
        ('wRC+', f'{r["wRCp"]:.0f}', f'チーム上位 ・ 前年は{r["f25_wRCp"]:.0f}'),
        ('三振率 / 四球率', f'{r["Kp"] * 100:.1f}% / {r["BBp"] * 100:.1f}%', f'東地区平均 三振{C["k"] * 100:.1f}% 四球{C["bb"] * 100:.1f}%'),
        ('ISO / 盗塁', f'{f3(r["ISO"])} / {r["SB"]}', f'ISOは平均 {f3(C["iso"])} 超え ・ 長打・足・選球のバランス型')], BLUE, '打率・長打・四球の三拍子がそろったバランス型。どれか一つ突出するより、穴が少ないのが強み。\n1軍では36打席と少なく、通用するかは出場機会の積み重ね次第。', '外野手')

def s_d_nakagome(d, t, dur):
    r = P['中込 陽翔']
    dive(d, t, dur, '中込 陽翔', 'TOP4 深掘り:中込 陽翔', f'投手・{r["age"]}歳・右投 ・ 救援 ・ 2026年ファーム', [
        ('防御率 / FIP', f'{r["ERA"]:.2f} / {r["FIP"]:.2f}', f'{r["G"]}試合 {ipf(r["IP"])}回 ・ 前年FIPは{r["f25_FIP"]:.2f}'),
        ('K-BB%', pct(r['KBBp']), f'三振率{r["Kp"] * 100:.1f}% − 四球率{r["BBp"] * 100:.1f}% ・ 1軍の守護神・藤平並み'),
        ('WHIP', f'{r["WHIP"]:.2f}', '1イニングに許す走者数が非常に少ない'),
        ('1軍での登板', f'{ipf(r["one_IP"])}回 / FIP {r["one_FIP"]:.2f}', 'わずか13回強で、数字は参考程度(サンプル不足)')], GOLD, 'ファームで圧倒できている一方、1軍では13回1/3で数字が悪化。ただし投球回が少なく結論は出せない。\nファームの内容が良い投手は、チャンスを得たときの再現性に注目したい。', '投手')

SCENES = [(s_title, 5), (s_define, 10), (s_league, 7.5), (s_grads, 8.5), (s_scatter, 11), (s_power, 10.5), (s_obo, 11),
          (s_growth, 9.5), (s_sample, 10.5), (s_bat_list, 13), (s_pitch, 9.5), (s_pcards, 11), (s_pit_list, 13),
          (s_d_yoshino, 11.5), (s_d_you, 11.5), (s_d_yoshino2, 11.5), (s_d_nakagome, 11.5), (s_rank, 10.5), (s_end, 7)]
print('total', render(SCENES, OUT, plain=(s_title, s_end)))
