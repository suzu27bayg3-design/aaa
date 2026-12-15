"""縦型ショート動画 (1080x1920, 30fps) を2本生成する。
使い方: python3 make_shorts.py ../out.json ../farm_out.json short_analysis.mp4 short_prospects.mp4
ショートは画面下部(約350px)と右端に再生UIが重なるため、要素は y=150〜1500, x=60〜1000 に収める。
"""
import json, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vlib as V
import vphoto
V.W, V.H = 1080, 1920
V.CREDIT_POS = (540, 170)   # ショートは上部にクレジット(下部は再生UIと重なる)
from vlib import text, fade, ease, mix, F, BG, FG, MUTED, GRID, RED, GOLD, BLUE, GREEN, f3
W, H = V.W, V.H
ONE, FARM, OUT_A, OUT_B = sys.argv[1:5]
O = json.load(open(ONE)); D = json.load(open(FARM))
T = O['teams']; RK = T['楽天']; CX = O['ctx']; FC = D['ctx']
OB = {r['name']: r for r in O['bat']}; OP = {r['name']: r for r in O['pit']}
FB = {r['name']: r for r in D['bat']}; FP = {r['name']: r for r in D['pit']}
PY = (lambda rs, ra: rs ** 1.83 / (rs ** 1.83 + ra ** 1.83) * 142)(RK['bat']['R'], RK['pit']['R'])
pct = lambda v: f'{v * 100:.1f}%'
def ipf(x): w = int(x + 1e-9); f = round((x - w) * 3); return f'{w}.{f}' if f else f'{w}'

def src(d, s='出典: NPB公式記録(npb.jp)・指標は公式記録から算出'):
    text(d, (W / 2, 120), s, 26, MUTED, 1, 'mm')

def title(d, t, s, sub=None, y=260):
    a = fade(t, 0, .4)
    for i, ln in enumerate(s.split('\n')):
        text(d, (W / 2, y + i * 88), ln, 72, FG, a, 'mm')
    if sub: text(d, (W / 2, y + len(s.split('\n')) * 88 + 10), sub, 36, MUTED, a, 'mm')
    d.rectangle([W / 2 - 60, y - 80, W / 2 + 60, y - 72], fill=mix(RED, a))

def tele(d, t, s, t0=.8, y=1330, col=FG):
    """画面下寄りの大きな字幕(1〜3行)"""
    a = fade(t, t0, .4)
    lines = s.split('\n'); lh = 64; h = len(lines) * lh + 50
    d.rounded_rectangle([60, y, W - 60, y + h], 24, fill=mix((30, 35, 46), a))
    for i, ln in enumerate(lines): text(d, (W / 2, y + 25 + i * lh + lh / 2), ln, 46, col, a, 'mm')

def big(d, t, v, y, size=200, col=GOLD, t0=.3, label=None):
    a = fade(t, t0, .4)
    if label: text(d, (W / 2, y - size * .75), label, 44, MUTED, a, 'mm')
    text(d, (W / 2, y), v, size, col, a, 'mm')

def bars(d, t, items, y0, fmtv, vmax, ref=None, reflabel=None, bh=70, gap=34, size=40, start=.3):
    V.hbars(d, t, items, 70, y0, 600, bh, gap, vmax, fmtv, start=start, stagger=.1, ref=ref, reflabel=reflabel, size=size)

def countup(t, t0, v, dur=1.0): return v * ease((t - t0) / dur)

# ================= A: 1軍分析ショート =================
def a_hook(d, t, dur):
    text(d, (W / 2, 560), '楽天が', 90, FG, fade(t, .1, .3), 'mm')
    text(d, (W / 2, 700), '最下位だった', 120, RED, fade(t, .4, .3), 'mm')
    text(d, (W / 2, 840), '本当の理由', 120, FG, fade(t, .7, .3), 'mm')
    text(d, (W / 2, 1040), 'データで1分解説', 56, GOLD, fade(t, 1.2, .3), 'mm')
    text(d, (W / 2, 1160), '2026年シーズン', 40, MUTED, fade(t, 1.4, .3), 'mm')

def a_record(d, t, dur):
    src(d); title(d, t, '2026年 最終成績')
    big(d, t, '58勝84敗', 640, 150, FG, .3)
    big(d, t, 'パ・リーグ 6位', 820, 80, RED, .8)
    tele(d, t, '首位ソフトバンクと\n34ゲーム差', 1.3)

def a_runs(d, t, dur):
    src(d); title(d, t, '得点はリーグ最少', '6球団の総得点')
    names = sorted(T, key=lambda n: -T[n]['bat']['R'])
    bars(d, t, [(n, T[n]['bat']['R'], RED if n == '楽天' else GRID) for n in names], 480, lambda v: f'{v:.0f}', 720)
    tele(d, t, f'楽天は{RK["bat"]["R"]}点\n首位ソフトバンクより{T["ソフトバンク"]["bat"]["R"] - RK["bat"]["R"]}点少ない', 1.8)

def a_pyth(d, t, dur):
    src(d); title(d, t, '運が悪かった?', '得点と失点から「本来の勝数」を計算')
    a = fade(t, .4, .4)
    text(d, (W / 2, 560), '得点^1.83 ÷ (得点^1.83 + 失点^1.83)', 40, MUTED, a, 'mm')
    big(d, t, f'{countup(t, .8, PY):.1f}勝', 800, 170, GOLD, .8, '期待勝数')
    text(d, (W / 2, 990), '実際は 58勝', 64, FG, fade(t, 2.0, .4), 'mm')
    tele(d, t, 'ほぼ同じ\n→ 運ではなく「点が取れない」実力差', 2.6)

def a_iso(d, t, dur):
    src(d); title(d, t, '原因は長打力', 'ISO = 長打率 − 打率')
    names = sorted(T, key=lambda n: -T[n]['bat']['ISO'])
    bars(d, t, [(n, T[n]['bat']['ISO'], RED if n == '楽天' else GRID) for n in names], 520, f3, .18, ref=CX['iso'], reflabel=f'平均{f3(CX["iso"])}')
    tele(d, t, f'本塁打{RK["bat"]["HR"]}本は日本ハム(177本)の約6割\n還す一打が足りない', 1.8)

def a_wrc(d, t, dur):
    src(d); title(d, t, 'チームの打撃TOP5', 'wRC+(100=リーグ平均の打者)')
    rows = sorted([r for r in O['bat'] if r['PA'] >= 100], key=lambda r: -r['wRCp'])[:5]
    bars(d, t, [(r['name'], r['wRCp'], RED) for r in rows], 520, lambda v: f'{v:.0f}', 150, ref=100, reflabel='平均100', size=38)
    tele(d, t, '平均を超えたのは5人だけ\n上位打線への依存が大きい', 1.8)

def face(d, t, name, col=RED):
    """写真があれば見出しの下に円形写真を入れ、以降の要素を下げる量(dy)を返す。なければ 0。"""
    if not vphoto.has(name): return 0
    vphoto.circle(name, W / 2, 530, 120, fade(t, .2, .4), ring=mix(col, fade(t, .2, .4)))
    return 130

def a_mune(d, t, dur):
    s = OB['宗山 塁']; s25 = O['bat25']['宗山 塁']
    src(d); title(d, t, '明るい材料:宗山 塁', '内野手・23歳')
    dy = face(d, t, '宗山 塁')
    a = fade(t, .3, .4)
    text(d, (W / 2, 560 + dy), 'OPS', 50, MUTED, a, 'mm')
    text(d, (W / 2 - 230, 720 + dy), f3(s25['OPS']), 110, MUTED, a, 'mm')
    text(d, (W / 2, 720 + dy), '→', 90, FG, fade(t, .8, .3), 'mm')
    text(d, (W / 2 + 230, 720 + dy), f3(s['OPS']), 110, GREEN, fade(t, 1.1, .4), 'mm')
    text(d, (W / 2, 900 + dy), f'三振率 {pct(s25["Kp"])} → {pct(s["Kp"])}', 54, FG, fade(t, 1.6, .4), 'mm')
    tele(d, t, '三振を減らして長打も増加\nチーム2位のwRC+ 135', 2.0)

def a_fuji(d, t, dur):
    f = OP['藤平 尚真']
    src(d); title(d, t, '絶対的守護神:藤平 尚真', '48登板 30セーブ')
    dy = 200 if face(d, t, "藤平 尚真", GOLD) else 0
    big(d, t, f'{f["FIP"]:.2f}', 680 + dy, 200, GOLD, .3, 'FIP(守備に左右されない防御率)')
    text(d, (W / 2, 900 + dy), f'K-BB% {pct(f["KBBp"])}(平均 約13%)', 54, FG, fade(t, 1.0, .4), 'mm')
    tele(d, t, '三振を奪い、四球を出さない\nリーグ屈指の内容', 1.6)

def a_koja(d, t, dur):
    k = OP['古謝 樹']
    src(d); title(d, t, '勝敗だけ見ると損する', '古謝 樹(投手・24歳)')
    dy = face(d, t, '古謝 樹', GOLD)
    big(d, t, f'{k["W"]}勝{k["L"]}敗', 640 + dy, 150, MUTED, .3)
    text(d, (W / 2, 820 + dy), '↓ でも中身は', 50, FG, fade(t, 1.0, .3), 'mm')
    big(d, t, f'FIP {k["FIP"]:.2f}', 1000 + dy, 130, GOLD, 1.4)
    tele(d, t, '先発陣でトップクラスの内容\n負けは打線の援護不足', 2.0)

def a_end(d, t, dur):
    src(d); title(d, t, 'まとめ')
    pts = ['負けの主因は得点力', '最優先は長打力の補強', '宗山・藤平・古謝は本物']
    for i, s in enumerate(pts):
        a = fade(t, .3 + i * .5, .4); y = 520 + i * 170
        d.ellipse([90, y - 45, 180, y + 45], fill=mix(RED, a)); text(d, (135, y), str(i + 1), 50, FG, a, 'mm')
        text(d, (220, y), s, 60, FG, a, 'lm')
    tele(d, t, '詳しい解説は本編動画で', 2.0, col=GOLD)

# ================= B: プロスペクトショート =================
def b_hook(d, t, dur):
    text(d, (W / 2, 560), '楽天の', 90, FG, fade(t, .1, .3), 'mm')
    text(d, (W / 2, 700), '次の主力は誰?', 120, GOLD, fade(t, .4, .3), 'mm')
    text(d, (W / 2, 880), '2軍データで選ぶ', 64, FG, fade(t, .8, .3), 'mm')
    text(d, (W / 2, 990), 'プロスペクトTOP5', 90, RED, fade(t, 1.1, .3), 'mm')

def b_rule(d, t, dur):
    src(d); title(d, t, '選び方')
    pts = [('対象', '25歳以下'), ('重視', '三振率・四球率・長打力'), ('加点', '若さ・前年からの伸び')]
    for i, (k, v) in enumerate(pts):
        a = fade(t, .3 + i * .5, .4); y = 480 + i * 200
        d.rounded_rectangle([70, y, W - 70, y + 160], 20, fill=mix((26, 31, 42), a))
        text(d, (120, y + 80), k, 52, GOLD, a, 'lm'); text(d, (330, y + 80), v, 50, FG, a, 'lm')
    tele(d, t, f'2軍の東地区平均年齢は 打者{FC["bat_age"]:.1f}歳\nこれより若くて結果を出せば有望', 1.8)

def rank_card(d, t, n, name, sub, stats, note, col):
    src(d)
    a = fade(t, .1, .3); has = vphoto.has(name)
    if has:    # 顔写真レイアウト:大きな円形写真+順位バッジ
        vphoto.circle(name, W / 2, 360, 150, a, ring=mix(GOLD if n == 1 else RED, a))
        d.ellipse([W / 2 - 230, 200, W / 2 - 110, 320], fill=mix(GOLD if n == 1 else RED, a)); text(d, (W / 2 - 170, 260), f'{n}位', 46, FG, a, 'mm')
        ny, sy, y0 = 600, 690, 790
    else:
        d.ellipse([W / 2 - 90, 190, W / 2 + 90, 370], fill=mix(GOLD if n == 1 else RED, a))
        text(d, (W / 2, 280), f'{n}位', 70, FG, a, 'mm')
        ny, sy, y0 = 470, 570, 700
    text(d, (W / 2, ny), name, 100, col, fade(t, .3, .3), 'mm')
    text(d, (W / 2, sy), sub, 44, MUTED, fade(t, .4, .3), 'mm')
    for i, (k, v) in enumerate(stats):
        y = y0 + i * 190; b = fade(t, .7 + i * .35, .35)
        d.rounded_rectangle([90, y, W - 90, y + 160], 20, fill=mix((26, 31, 42), b))
        text(d, (140, y + 80), k, 44, MUTED, b, 'lm'); text(d, (W - 140, y + 80), v, 84, FG, b, 'rm')
    tele(d, t, note, 1.9, y=1310)

def b5(d, t, dur):
    o = FP['大内 誠弥']
    rank_card(d, t, 5, '大内 誠弥', f'投手・{o["age"]}歳・先発', [('投球回', ipf(o['IP'])), ('FIP', f'{o["FIP"]:.2f}')],
              '20歳でチームの2軍最多イニング\n将来の先発ローテ候補', GOLD)
def b4(d, t, dur):
    n = FP['中込 陽翔']
    rank_card(d, t, 4, '中込 陽翔', f'投手・{n["age"]}歳・救援', [('K-BB%', pct(n['KBBp'])), ('三振率', pct(n['Kp']))],
              '1軍の守護神・藤平と同水準\nすぐ戦力になれる救援候補', BLUE)
def b3(d, t, dur):
    y = FB['吉野 創士']
    rank_card(d, t, 3, '吉野 創士', f'外野手・{y["age"]}歳', [('wRC+', f'{y["wRCp"]:.0f}'), ('OPS', f3(y['OPS']))],
              '打率・長打・四球のバランス型\n前年からOPS +.099', FG)
def b2(d, t, dur):
    y = FB['陽 柏翔']
    rank_card(d, t, 2, '陽 柏翔', f'内野手・{y["age"]}歳', [('wRC+', f'{y["wRCp"]:.0f}'), ('OPS 伸び', f'+{y["OPS"] - y["f25_OPS"]:.3f}'.replace('0.', '.'))],
              '21歳で平均以上の打撃\n前年から急成長', FG)
def b1(d, t, dur):
    y = FB['吉納 翼']
    rank_card(d, t, 1, '吉納 翼', f'外野手・{y["age"]}歳・左打', [('ISO(長打力)', f3(y['ISO'])), ('本塁打', f'{y["HR"]}本')],
              '2軍平均の約1.8倍の長打力\n1軍に足りない「長打」を持つ', GOLD)

def b_caution(d, t, dur):
    k = FB['小森 航大郎']
    src(d); title(d, t, '注意:少ない打席はぶれる', f'小森 航大郎(内野手・{k["age"]}歳・現役ドラフトで移籍)')
    dy = face(d, t, '小森 航大郎')
    big(d, t, f'打率 {f3(k["AVG"])}', 640 + dy, 130, GOLD, .3)
    text(d, (W / 2, 800 + dy), f'でも {k["PA"]}打席だけ', 60, FG, fade(t, .9, .3), 'mm')
    se = math.sqrt(k['AVG'] * (1 - k['AVG']) / k['AB'])
    text(d, (W / 2, 950 + dy), f'実力の範囲 {f3(k["AVG"] - 1.96 * se)}〜{f3(k["AVG"] + 1.96 * se)}', 56, MUTED, fade(t, 1.4, .3), 'mm')
    tele(d, t, '打席が少ないと偶然の幅が大きい\nだから次点に', 1.9)

def b_end(d, t, dur):
    src(d); title(d, t, 'TOP5 まとめ')
    rows = [('1', '吉納 翼', '外・23'), ('2', '陽 柏翔', '内・21'), ('3', '吉野 創士', '外・22'), ('4', '中込 陽翔', '投・24'), ('5', '大内 誠弥', '投・20')]
    for i, (n, nm, s) in enumerate(rows):
        a = fade(t, .2 + i * .25, .3); y = 470 + i * 140
        d.ellipse([110, y - 45, 200, y + 45], fill=mix(GOLD if i == 0 else RED, a)); text(d, (155, y), n, 48, FG, a, 'mm')
        nx = 240
        if any(vphoto.has(r_[1]) for r_ in rows):
            nx = 360
            if not vphoto.circle(nm, 280, y, 48, a, ring=mix(GOLD if i == 0 else RED, a)):
                d.ellipse([232, y - 48, 328, y + 48], fill=mix((40, 46, 60), a)); text(d, (280, y), nm[0], 44, MUTED, a, 'mm')
        text(d, (nx, y), nm, 62, FG, a, 'lm'); text(d, (W - 110, y), s, 44, MUTED, a, 'rm')
    tele(d, t, '次点:日當(戦力外)・金子\n小森(現役ドラフトで移籍)\n詳しくは本編動画で', 1.8, y=1180, col=GOLD)

A = [(a_hook, 3.5), (a_record, 4.5), (a_runs, 5.5), (a_pyth, 6.0), (a_iso, 5.5), (a_wrc, 5.5), (a_mune, 5.5), (a_fuji, 5.0), (a_koja, 5.5), (a_end, 5.0)]
B = [(b_hook, 3.5), (b_rule, 5.5), (b5, 5.0), (b4, 5.0), (b3, 5.0), (b2, 5.0), (b1, 5.5), (b_caution, 5.5), (b_end, 5.5)]
print('A', V.render(A, OUT_A, plain=tuple(f for f, _ in A)))
print('B', V.render(B, OUT_B, plain=tuple(f for f, _ in B)))
