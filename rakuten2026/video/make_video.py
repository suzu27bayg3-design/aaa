"""楽天イーグルス 2026 データ分析の解説動画 (1920x1080, 30fps) を生成する。
使い方: python3 make_video.py ../out.json out.mp4
PIL で各フレームを描画し、ffmpeg にパイプで渡す。BGM は numpy なしで合成した WAV。
"""
import json, math, struct, subprocess, sys, wave, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vphoto

SRC, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1920, 1080, 30
D = json.load(open(SRC))
FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf'
_fc = {}
def F(size):
    if size not in _fc: _fc[size] = ImageFont.truetype(FONT, size)
    return _fc[size]

BG = (14, 17, 24); FG = (238, 240, 244); MUTED = (140, 146, 158); GRID = (48, 54, 66)
RED = (191, 30, 46); GOLD = (214, 178, 94); BLUE = (88, 150, 220); GREEN = (96, 190, 130)

def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def fade(t, a, b): return ease((t - a) / b) if b else (1.0 if t >= a else 0.0)
def mix(c, a): return tuple(int(BG[i] + (c[i] - BG[i]) * a) for i in range(3))

def text(d, xy, s, size, col=FG, a=1.0, anchor='la'):
    d.text(xy, s, font=F(size), fill=mix(col, a), anchor=anchor)

def tw(s, size): return F(size).getlength(s)

def header(d, t, title, sub=None):
    a = fade(t, 0, 0.5)
    d.rectangle([80, 70, 92, 140], fill=mix(RED, a))
    text(d, (116, 64), title, 60, FG, a)
    if sub: text(d, (118, 140), sub, 30, MUTED, a)

def caption(d, t, s, dur):
    a = min(fade(t, 0.6, 0.5), 1 - fade(t, dur - 0.5, 0.4))
    if a <= 0: return
    lines = s.split('\n'); size = 36; lh = 52
    h = len(lines) * lh + 36; y0 = H - 70 - h
    d.rounded_rectangle([160, y0, W - 160, y0 + h], 14, fill=mix((30, 35, 46), a))
    for i, ln in enumerate(lines):
        text(d, (W / 2, y0 + 18 + i * lh + lh / 2), ln, size, FG, a, 'mm')

def footer(d):
    text(d, (W - 60, H - 30), '出典: NPB公式記録 npb.jp/bis/2026  ・ 指標は公式記録から算出', 22, MUTED, 1, 'rs')

def hbars(d, t, items, x0, y0, w, bh, gap, vmax, fmtv, start=0.3, stagger=0.12, ref=None, reflabel=None, size=34):
    lw = max(tw(n, size) for n, _, _ in items) + 24
    if ref is not None:
        rx = x0 + lw + w * ref / vmax
        a = fade(t, start, 0.5)
        for yy in range(int(y0 - 10), int(y0 + len(items) * (bh + gap)), 18):
            d.line([rx, yy, rx, yy + 9], fill=mix(MUTED, a), width=2)
        if reflabel: text(d, (rx, y0 - 16), reflabel, 26, MUTED, a, 'ms')
    for i, (name, v, col) in enumerate(items):
        p = ease((t - start - i * stagger) / 0.9)
        y = y0 + i * (bh + gap)
        a = fade(t, start + i * stagger - 0.2, 0.4)
        text(d, (x0 + lw - 16, y + bh / 2), name, size, FG, a, 'rm')
        bw = max(2, w * (v / vmax) * p)
        d.rounded_rectangle([x0 + lw, y, x0 + lw + bw, y + bh], 6, fill=mix(col, a))
        if p > 0.05: text(d, (x0 + lw + bw + 14, y + bh / 2), fmtv(v * p if p < 1 else v), size, FG, a, 'lm')

f3 = lambda v: f'{v:.3f}'.replace('0.', '.', 1) if v < 1 else f'{v:.3f}'
teams = D['teams']; ctx = D['ctx']
STD = {'ソフトバンク': (91, 49), '西武': (79, 60), '日本ハム': (78, 62), 'オリックス': (65, 76), 'ロッテ': (63, 77), '楽天': (58, 84)}
rk = teams['楽天']
def pyth(rs, ra, g): p = rs ** 1.83 / (rs ** 1.83 + ra ** 1.83); return p * g
PY = pyth(rk['bat']['R'], rk['pit']['R'], 58 + 84)
bat = {r['name']: r for r in D['bat']}; pit = {r['name']: r for r in D['pit']}

# ---------------- scenes ----------------
def s_title(d, t, dur):
    a = fade(t, 0.2, 0.8)
    d.rectangle([0, 0, W, H], fill=BG)
    for i in range(6):
        x = 200 + i * 300; h = 80 + 60 * ((i * 37) % 5)
        p = ease((t - 0.1 * i) / 1.2)
        d.rectangle([x, H - 120 - h * p, x + 160, H - 120], fill=mix(RED if i == 5 else GRID, 0.6 * a))
    text(d, (W / 2, 330), '東北楽天ゴールデンイーグルス', 64, GOLD, a, 'mm')
    text(d, (W / 2, 450), '2026 データで振り返る', 110, FG, fade(t, 0.6, 0.8), 'mm')
    text(d, (W / 2, 570), 'セイバーメトリクスで見る「なぜ勝てなかったのか」', 44, MUTED, fade(t, 1.2, 0.8), 'mm')

def s_standing(d, t, dur):
    header(d, t, '2026年 最終順位', 'パ・リーグ 143試合 全日程終了')
    items = sorted(STD.items(), key=lambda kv: -kv[1][0] / (kv[1][0] + kv[1][1]))
    for i, (tm, (w, l)) in enumerate(items):
        y = 230 + i * 100; a = fade(t, 0.3 + i * 0.15, 0.4)
        col = RED if tm == '楽天' else GRID
        d.rounded_rectangle([300, y, 1620, y + 80], 12, fill=mix(col, a * (1 if tm == '楽天' else 0.7)))
        text(d, (340, y + 40), f'{i + 1}位', 40, FG, a, 'lm')
        text(d, (480, y + 40), tm, 44, FG, a, 'lm')
        text(d, (1580, y + 40), f'{w}勝 {l}敗  勝率 {w / (w + l):.3f}'.replace('0.', '.', 1), 40, FG, a, 'rm')
    caption(d, t, '楽天は58勝84敗で最下位。首位ソフトバンクとは34ゲーム差。', dur)

def s_runs(d, t, dur):
    header(d, t, '得点と失点', '勝敗の土台は「何点取って、何点取られたか」')
    names = ['ソフトバンク', '日本ハム', '西武', 'ロッテ', 'オリックス', '楽天']
    vmax = 720
    text(d, (420, 215), '得点', 36, GOLD, fade(t, 0.2, .4), 'mm'); text(d, (1340, 215), '失点', 36, BLUE, fade(t, 0.2, .4), 'mm')
    hbars(d, t, [(n, teams[n]['bat']['R'], RED if n == '楽天' else GOLD) for n in names], 120, 260, 480, 60, 26, vmax, lambda v: f'{v:.0f}', size=32)
    hbars(d, t, [(n, teams[n]['pit']['R'], RED if n == '楽天' else BLUE) for n in names], 1040, 260, 480, 60, 26, vmax, lambda v: f'{v:.0f}', start=1.0, size=32)
    caption(d, t, f'楽天の得点{rk["bat"]["R"]}はリーグ最少。失点{rk["pit"]["R"]}は6球団中4番目。\n得失点から計算する期待勝数は約{PY:.0f}勝で、実際(58勝)とほぼ同じ=運ではなく実力差。', dur)

def s_pyth(d, t, dur):
    header(d, t, '基礎原理:ピタゴラス勝率', '得点と失点から「本来の勝率」を推定する')
    a = fade(t, 0.3, 0.6)
    text(d, (W / 2, 330), '期待勝率 = 得点^1.83 ÷ ( 得点^1.83 + 失点^1.83 )', 52, FG, a, 'mm')
    b = fade(t, 1.4, 0.6)
    text(d, (W / 2, 470), f'楽天:  {rk["bat"]["R"]}^1.83 ÷ ( {rk["bat"]["R"]}^1.83 + {rk["pit"]["R"]}^1.83 ) × 142試合', 44, MUTED, b, 'mm')
    c = fade(t, 2.6, 0.6)
    n = PY * ease((t - 2.6) / 1.2)
    text(d, (W / 2, 630), f'≒ {n:.1f} 勝', 120, GOLD, c, 'mm')
    text(d, (W / 2, 750), '実際は 58 勝', 50, FG, fade(t, 3.6, .5), 'mm')
    caption(d, t, '得失点差が大きくマイナス(−82)なので、負け越しは接戦の運ではなく\n「点が取れない」という構造的な問題だと分かる。', dur)

def s_offense(d, t, dur):
    header(d, t, '打線の課題:長打力不足', 'ISO = 長打率 − 打率(単打を除いた純粋な長打力)')
    order = sorted(teams, key=lambda n: -teams[n]['bat']['ISO'])
    hbars(d, t, [(n, teams[n]['bat']['ISO'], RED if n == '楽天' else GRID) for n in order], 300, 250, 1050, 70, 30, 0.18, f3,
          ref=ctx['iso'], reflabel=f'リーグ平均 {f3(ctx["iso"])}', size=38)
    caption(d, t, f'楽天のISOは{f3(rk["bat"]["ISO"])}で6球団中5位。本塁打{rk["bat"]["HR"]}本は日本ハム(177本)の約6割。\nチームwRC+は{rk["bat"]["wRCp"]:.0f}(100=リーグ平均)。出塁はそこそこでも、還す一打が足りない。', dur)

def s_woba(d, t, dur):
    header(d, t, '基礎原理:wOBA と wRC+', '「どの出塁がどれだけ得点につながるか」で重みづけする')
    rows = [('四球', .55), ('死球', .57), ('単打', .70), ('二塁打', 1.00), ('三塁打', 1.27), ('本塁打', 1.65)]
    hbars(d, t, [(n, v, GOLD) for n, v in rows], 420, 230, 900, 58, 22, 1.8, lambda v: f'{v:.2f}点', size=38)
    text(d, (W / 2, 760), 'wRC+ = 平均的な打者と比べた得点創出力(100 = 平均、120なら2割増し)', 38, FG, fade(t, 2.2, .5), 'mm')
    caption(d, t, '打率は単打も本塁打も同じ「1安打」。wOBAは1打席の得点価値で打者を測る。\n(重みはMLB由来の値をNPBのリーグ水準に合わせて換算した近似)', dur)

def s_hitters(d, t, dur):
    header(d, t, '打者ランキング wRC+(100打席以上)', '100 = リーグ平均打者')
    rows = sorted([r for r in D['bat'] if r['PA'] >= 100], key=lambda r: -r['wRCp'])[:10]
    hbars(d, t, [(r['name'], r['wRCp'], RED if r['wRCp'] >= 100 else GRID) for r in rows], 280, 220, 1100, 44, 14, 150,
          lambda v: f'{v:.0f}', stagger=0.1, ref=100, reflabel='平均 100', size=34)
    caption(d, t, '平均を上回ったのは5人。トップはマッカスカー(24本塁打)、2位は2年目の宗山 塁。\n下位は打率.250未満が並び、上位打線への依存が大きい。', dur)

def s_mcc(d, t, dur):
    header(d, t, '注目打者', '強みと弱みを指標で分解する')
    def card(x, name, lines, col, t0):
        a = fade(t, t0, .5)
        d.rounded_rectangle([x, 230, x + 820, 800], 20, fill=mix((26, 31, 42), a), outline=mix(col, a), width=3)
        text(d, (x + 50, 290), name, 58, col, a)
        vphoto.circle(name, x + 820 - 50 - 75, 330, 75, a, ring=mix(col, a))
        for i, (k, v, note) in enumerate(lines):
            y = 400 + i * 120; b = fade(t, t0 + .4 + i * .3, .4)
            text(d, (x + 50, y), k, 34, MUTED, b); text(d, (x + 770, y), v, 56, FG, b, 'ra')
            text(d, (x + 50, y + 48), note, 26, MUTED, b)
    m = bat['マッカスカー']; s = bat['宗山 塁']; s25 = D['bat25']['宗山 塁']
    card(110, 'マッカスカー', [('wRC+', f'{m["wRCp"]:.0f}', 'チームトップの得点創出力'),
                              ('ISO', f3(m['ISO']), f'{m["HR"]}本塁打・リーグ平均の約2倍の長打力'),
                              ('三振率 K%', f'{m["Kp"] * 100:.1f}%', 'リーグ平均20.3%を大きく上回る')], GOLD, 0.3)
    card(990, '宗山 塁', [('OPS', f'{s25["OPS"]:.3f}→{s["OPS"]:.3f}'.replace('0.', '.'), '2025→2026 で大きく向上'),
                         ('三振率 K%', f'{s25["Kp"] * 100:.1f}→{s["Kp"] * 100:.1f}%', '三振が減りコンタクトが向上'),
                         ('wRC+', f'{s["wRCp"]:.0f}', 'チーム2位')], RED, 1.6)
    caption(d, t, 'マッカスカーは「三振か長打か」の典型。宗山は三振を減らしつつ長打も増やした。\nBABIP(.287)も平均並みで、運に頼らない本物の成長と見られる。', dur)

def s_trend(d, t, dur):
    header(d, t, '前年比:伸びた打者・落ちた打者', 'OPS(出塁率+長打率) 2025 → 2026、150打席以上')
    rows = []
    for r in D['bat']:
        o = D['bat25'].get(r['name'])
        if o and r['PA'] >= 150 and o['PA'] >= 150: rows.append((r['name'], o['OPS'], r['OPS']))
    rows.sort(key=lambda x: -(x[2] - x[1]))
    x0, x1 = 700, 1500; lo, hi = .45, .85
    X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)
    for v in (.5, .6, .7, .8):
        d.line([X(v), 210, X(v), 210 + len(rows) * 62], fill=GRID, width=1)
        text(d, (X(v), 200), f'{v:.3f}'.replace('0.', '.'), 24, MUTED, 1, 'ms')
    for i, (n, a25, a26) in enumerate(rows):
        y = 240 + i * 62; p = ease((t - 0.5 - i * 0.1) / 0.8); a = fade(t, 0.2 + i * 0.1, .3)
        up = a26 >= a25; col = GREEN if up else RED
        text(d, (x0 - 40, y), n, 32, FG, a, 'rm')
        d.ellipse([X(a25) - 9, y - 9, X(a25) + 9, y + 9], fill=mix(MUTED, a))
        xe = X(a25) + (X(a26) - X(a25)) * p
        d.line([X(a25), y, xe, y], fill=mix(col, a), width=6)
        d.ellipse([xe - 11, y - 11, xe + 11, y + 11], fill=mix(col, a))
        if p > .9: text(d, (x1 + 60, y), f'{a26 - a25:+.3f}'.replace('0.', '.'), 30, col, a, 'lm')
    caption(d, t, '宗山 +.166、辰己 +.079(本塁打7→15本)、中島 +.070が伸びた一方、\n黒川 −.114、浅村 −.057と主力の一部が落ち込んだ。', dur)

def s_fip(d, t, dur):
    header(d, t, '基礎原理:FIP(守備から独立した投手指標)', '三振・四死球・本塁打だけで投手の実力を測る')
    text(d, (W / 2, 300), 'FIP = ( 13×被本塁打 + 3×(与四球+与死球) − 2×奪三振 ) ÷ 投球回 + 定数', 46, FG, fade(t, .3, .6), 'mm')
    pts = [('奪三振', '守備が関与しない → 投手の実力', GREEN), ('四死球', '守備が関与しない → 投手の責任', GOLD), ('本塁打', '守備が関与しない → 投手の責任', RED),
           ('それ以外の打球', '守備位置・野手の能力・運が大きく影響', MUTED)]
    for i, (k, v, c) in enumerate(pts):
        a = fade(t, 1.2 + i * .4, .4); y = 430 + i * 95
        d.rounded_rectangle([360, y, 1560, y + 76], 12, fill=mix((26, 31, 42), a))
        text(d, (400, y + 38), k, 40, c, a, 'lm'); text(d, (800, y + 38), v, 36, FG, a, 'lm')
    caption(d, t, f'定数({ctx["fipc"]:.2f})はリーグ防御率と同じ水準になるよう決める。\n防御率がFIPより大きく悪い投手は、守備や運に足を引っ張られた可能性がある。', dur)

def s_scatter(d, t, dur):
    header(d, t, '投手:防御率 vs FIP(20回以上)', '斜線より上 = 防御率が内容より悪い(不運)')
    rows = [r for r in D['pit'] if r['IPd'] >= 20]
    x0, y0, x1, y1 = 420, 200, 1500, 780; lo, hi = 1.0, 7.0
    X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0); Y = lambda v: y1 - (v - lo) / (hi - lo) * (y1 - y0)
    d.rectangle([x0, y0, x1, y1], outline=GRID, width=2)
    for v in range(2, 7):
        d.line([X(v), y0, X(v), y1], fill=GRID); d.line([x0, Y(v), x1, Y(v)], fill=GRID)
        text(d, (X(v), y1 + 30), str(v), 26, MUTED, 1, 'mm'); text(d, (x0 - 24, Y(v)), str(v), 26, MUTED, 1, 'rm')
    text(d, (x1, y1 + 64), 'FIP →', 28, MUTED, 1, 'rm'); text(d, (x0 + 14, y0 + 24), '↑ 防御率', 28, MUTED, 1, 'lm')
    p = ease((t - .3) / 1.0)
    d.line([X(lo), Y(lo), X(lo + (hi - lo) * p), Y(lo + (hi - lo) * p)], fill=MUTED, width=2)
    hl = {'藤平 尚真', '荘司 康誠', '古謝 樹', '内 星龍', '鈴木 翔天', '早川 隆久', '岸 孝之'}
    for i, r in enumerate(sorted(rows, key=lambda r: r['IPd'])):
        a = fade(t, .8 + i * .06, .3)
        c = GOLD if r['role'] == 'SP' else BLUE
        rr = 8 + min(14, r['IPd'] / 12)
        x, y = X(r['FIP']), Y(r['ERA'])
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=mix(c, a * .85))
        if r['name'] in hl:
            off = {'古謝 樹': (-1, 14), '荘司 康誠': (1, -16), '早川 隆久': (1, 6), '岸 孝之': (1, 16)}.get(r['name'], (1, 0))
            lx = x + off[0] * (rr + 8)
            text(d, (lx, y + off[1]), r['name'].split(' ')[0], 28, FG, fade(t, 2.4, .4), 'lm' if off[0] > 0 else 'rm')
    text(d, (1560, 300), '● 先発', 30, GOLD, fade(t, .8, .3)); text(d, (1560, 350), '● 救援', 30, BLUE, fade(t, .8, .3))
    caption(d, t, '内(防御率6.32/FIP4.18)、鈴木(6.04/3.84)は残塁率が60%未満で不運の色が濃い。\n岸・早川は逆に防御率がFIPより良く、来季はやや悪化するリスクがある。', dur)

def s_closer(d, t, dur):
    f = pit['藤平 尚真']; f25 = D['pit25']['藤平 尚真']
    header(d, t, 'リーグ屈指のクローザー:藤平 尚真', '48登板 30セーブ 8ホールド')
    vphoto.circle('藤平 尚真', W - 160, 170, 100, fade(t, .2, .5), ring=mix(GOLD, fade(t, .2, .5)))
    stats = [('FIP', f'{f["FIP"]:.2f}', f'前年 {f25["FIP"]:.2f}'), ('K-BB%', f'{f["KBBp"] * 100:.1f}%', '三振率 − 四球率'),
             ('防御率', f'{f["ERA"]:.2f}', ''), ('WHIP', f'{f["WHIP"]:.2f}', '1回あたりの走者')]
    for i, (k, v, n) in enumerate(stats):
        x = 160 + i * 410; a = fade(t, .3 + i * .3, .5)
        d.rounded_rectangle([x, 300, x + 370, 680], 20, fill=mix((26, 31, 42), a))
        text(d, (x + 185, 370), k, 38, MUTED, a, 'mm'); text(d, (x + 185, 500), v, 96, GOLD if i < 2 else FG, a, 'mm')
        text(d, (x + 185, 610), n, 28, MUTED, a, 'mm')
    caption(d, t, 'K-BB%は投手の実力を最も安定して表す指標の一つ。リーグ平均は約13%。\n藤平は約25%で、三振を奪い四球を出さない理想的な内容。', dur)

def s_starters(d, t, dur):
    header(d, t, '先発陣:勝敗より内容を見る', 'K-BB%(三振率 − 四球率)、20回以上')
    rows = sorted([r for r in D['pit'] if r['IPd'] >= 20], key=lambda r: -r['KBBp'])[:10]
    hbars(d, t, [(r['name'], r['KBBp'] * 100, GOLD if r['role'] == 'SP' else BLUE) for r in rows], 300, 220, 1050, 44, 14, 28,
          lambda v: f'{v:.1f}%', stagger=.1, ref=(ctx['pk'] - ctx['pbb']) * 100, reflabel='リーグ平均', size=34)
    caption(d, t, '荘司(20.6%)、古謝(17.1%)、早川(16.7%)は先発として高水準。\n古謝は3勝11敗だがFIP3.04で、援護に恵まれなかっただけと言える。', dur)

def s_summary(d, t, dur):
    header(d, t, 'まとめ:2027年への課題', None)
    pts = [('1', '負け越しの主因は得点力', f'得点{rk["bat"]["R"]}はリーグ最少。期待勝数も約{PY:.0f}勝で、運ではなく実力差。'),
           ('2', '長打力の補強が最優先', f'チームISO {f3(rk["bat"]["ISO"])}(リーグ平均{f3(ctx["iso"])})。マッカスカー頼みの構造。'),
           ('3', '若手の成長は明るい材料', '宗山 OPS+.166、中島・辰己も向上。'),
           ('4', '投手陣は内容ほど悪くない', f'チームFIP {rk["pit"]["FIP"]:.2f}は防御率{rk["pit"]["ERA"]:.2f}より良い。藤平・荘司が軸。')]
    for i, (n, h, s) in enumerate(pts):
        y = 220 + i * 170; a = fade(t, .3 + i * .6, .5)
        d.ellipse([140, y, 230, y + 90], fill=mix(RED, a)); text(d, (185, y + 45), n, 50, FG, a, 'mm')
        text(d, (270, y + 18), h, 50, FG, a); text(d, (272, y + 84), s, 34, MUTED, a)

def s_end(d, t, dur):
    a = fade(t, .2, .6)
    text(d, (W / 2, 330), '用語と出典', 60, FG, a, 'mm')
    lines = ['データ: NPB公式記録 2026年 個人打撃・投手成績(パ・リーグ6球団)npb.jp/bis/2026/stats/',
             'wOBA・wRC+・FIP は公式記録から独自に算出した近似値(球場補正なし)',
             'バレル率・打球速度は公式記録に含まれないため本動画では扱っていません',
             '詳細な表とグラフは同名のダッシュボードで確認できます']
    for i, s in enumerate(lines): text(d, (W / 2, 470 + i * 80), s, 34, MUTED, fade(t, .5 + i * .3, .5), 'mm')


# ---------------- 写真つき選手シーン ----------------
def photo_panel(d, t, name, number, pos, x, y, w, h, t0=.2):
    """写真があれば表示。なければ背番号カード。"""
    a = fade(t, t0, .5)
    if vphoto.panel(name, x, y, w, h, a): return
    d.rounded_rectangle([x, y, x + w, y + h], 24, fill=mix((26, 31, 42), a), outline=mix(GRID, a), width=3)
    text(d, (x + w / 2, y + h * .38), number, 200, mix(RED, 1), a, 'mm')
    text(d, (x + w / 2, y + h * .62), pos, 44, MUTED, a, 'mm')

def stat_card(d, t, x, y, w, h, lines, col, t0):
    a = fade(t, t0, .4)
    d.rounded_rectangle([x, y, x + w, y + h], 20, fill=mix((26, 31, 42), a), outline=mix(col, a), width=3)
    for i, (k, v, note) in enumerate(lines):
        yy = y + 60 + i * 118; b = fade(t, t0 + .3 + i * .25, .4)
        text(d, (x + 40, yy), k, 32, MUTED, b); text(d, (x + w - 40, yy - 6), v, 60, FG, b, 'ra')
        if note: text(d, (x + 40, yy + 44), note, 26, MUTED, b)

def s_shoji(d, t, dur):
    r = pit['荘司 康誠']
    header(d, t, 'エース候補:荘司 康誠', '投手・25歳・右投右打・背番号19 ・ 先発')
    photo_panel(d, t, '荘司 康誠', '19', '投手', 120, 210, 480, 580)
    stat_card(d, t, 680, 210, 1120, 580, [
        ('防御率 / FIP', f'{r["ERA"]:.2f} / {r["FIP"]:.2f}', 'FIPのほうが良い=内容は防御率以上'),
        ('投球回 / 勝敗', f'{r["IPd"]:.0f} / {r["W"]}勝{r["L"]}敗', 'チーム最多の159回を投げた'),
        ('K-BB%', f'{r["KBBp"] * 100:.1f}%', f'三振率{r["Kp"] * 100:.1f}% − 四球率{r["BBp"] * 100:.1f}% ・ 先発でチーム最高'),
        ('被BABIP', f3(r["BABIP"]), f'リーグ平均 {f3(ctx["babip"])} より高い=運に恵まれなかった分')], GOLD, .4)
    caption(d, t, '防御率3.45に対しFIP3.03。三振を奪い四球を出さない一方、打球が安打になる運に恵まれなかった。\n9勝9敗は援護の少なさもあり、来季の防御率改善が見込める投手。', dur)

def s_yg(d, t, dur):
    r = bat['YG安田']
    header(d, t, 'もう一人の注目:YG安田', '捕手・26歳・左打・背番号55')
    photo_panel(d, t, 'YG安田', '55', '捕手', 120, 210, 480, 580)
    stat_card(d, t, 680, 210, 1120, 580, [
        ('打率 / 出塁率 / 長打率', f'{f3(r["AVG"])} / {f3(r["OBP"])} / {f3(r["SLG"])}', f'{r["PA"]}打席 ・ OPS {f3(r["OPS"])}'),
        ('wRC+', f'{r["wRCp"]:.0f}', '100打席以上でチーム3位の得点創出力'),
        ('ISO(長打力)', f3(r['ISO']), f'リーグ平均 {f3(ctx["iso"])} を上回る長打力は本物'),
        ('BABIP', f3(r['BABIP']), f'平均 {f3(ctx["babip"])} を大きく上回る=打率に運の上積みあり')], RED, .4)
    caption(d, t, '捕手でwRC+126は貴重。ただしBABIP.341は平均を大きく上回り、打率の一部は運の可能性。\n来季は打率が平均方向へ戻りやすい一方、ISOで見た長打力は期待できる。', dur)

def s_muneyama(d, t, dur):
    r = bat['宗山 塁']
    header(d, t, '打線の核:宗山 塁', '内野手・23歳・遊撃 ・ 2026年の1軍成績')
    photo_panel(d, t, '宗山 塁', '', '内野手', 120, 210, 480, 580)
    stat_card(d, t, 680, 210, 1120, 580, [
        ('打率 / 出塁率 / 長打率', f'{f3(r["AVG"])} / {f3(r["OBP"])} / {f3(r["SLG"])}', f'{r["G"]}試合 {r["PA"]}打席 ・ OPS {f3(r["OPS"])}'),
        ('wRC+', f'{r["wRCp"]:.0f}', 'リーグ平均を100として、平均より約35%多く得点を作る'),
        ('ISO(長打力)', f3(r['ISO']), f'リーグ平均 {f3(ctx["iso"])} を大きく上回る ・ 本塁打{r["HR"]}'),
        ('三振率 / 四球率', f'{r["Kp"] * 100:.1f}% / {r["BBp"] * 100:.1f}%', f'リーグ平均 三振{ctx["k"] * 100:.1f}% ・ 三振が少なく崩れにくい')], RED, .4)
    caption(d, t, '出場68試合ながらwRC+135はチーム上位。三振率11%と選球・コンタクトの安定感に長打力が加わる。\nwRC+は「平均を100とした得点創出力」。出場試合が増えるほど評価は確かになる。', dur)

def s_nakajima(d, t, dur):
    r = bat['中島 大輔']
    header(d, t, '1番の安定感:中島 大輔', '外野手・25歳 ・ 2026年の1軍成績')
    photo_panel(d, t, '中島 大輔', '', '外野手', 120, 210, 480, 580)
    stat_card(d, t, 680, 210, 1120, 580, [
        ('打率 / 出塁率 / 長打率', f'{f3(r["AVG"])} / {f3(r["OBP"])} / {f3(r["SLG"])}', f'{r["G"]}試合 {r["PA"]}打席 ・ OPS {f3(r["OPS"])}'),
        ('wRC+', f'{r["wRCp"]:.0f}', '平均より約10%多く得点を作る・出場数が多く貢献が大きい'),
        ('三振率 / 四球率', f'{r["Kp"] * 100:.1f}% / {r["BBp"] * 100:.1f}%', f'三振が少ない一方、リーグ平均の四球率は {ctx["bb"] * 100:.1f}%'),
        ('盗塁 / 本塁打', f'{r["SB"]} / {r["HR"]}', f'ISO {f3(r["ISO"])}:長打力は平均を下回り、出塁で貢献するタイプ')], BLUE, .4)
    caption(d, t, '125試合468打席に出場し、wRAA(平均比の得点上積み)は+5.0。出続ける価値は大きい。\n長打力が伸びれば、チームの課題「長打不足」の解消にもつながる。', dur)

def s_koja(d, t, dur):
    r = pit['古謝 樹']
    header(d, t, '運に泣いた左腕:古謝 樹', f'投手・{"左" if r["hand"] == "L" else "右"}投 ・ 先発 ・ 2026年の1軍成績')
    photo_panel(d, t, '古謝 樹', '', '投手', 120, 210, 480, 580)
    stat_card(d, t, 680, 210, 1120, 580, [
        ('勝敗 / 投球回', f'{r["W"]}勝{r["L"]}敗 / {r["IPd"]:.0f}', f'{r["G"]}試合 ・ 勝敗は味方の援護にも左右される'),
        ('防御率 / FIP', f'{r["ERA"]:.2f} / {r["FIP"]:.2f}', f'リーグ平均の防御率 {ctx["era"]:.2f} より良い'),
        ('K-BB%', f'{r["KBBp"] * 100:.1f}%', f'三振率{r["Kp"] * 100:.1f}% − 四球率{r["BBp"] * 100:.1f}%'),
        ('WHIP', f'{r["WHIP"]:.2f}', '1イニングあたりに許す走者数。1.2を下回れば優秀')], GOLD, .4)
    caption(d, t, '3勝11敗でも防御率3.17、FIP3.04。内容は先発として合格点。\nチームの得点がリーグ最少(473)だった影響が、勝敗に表れた形。', dur)

def s_fuji(d, t, dur):
    r = pit['藤平 尚真']
    header(d, t, '守護神:藤平 尚真', '投手・右投 ・ 救援 ・ 2026年の1軍成績')
    photo_panel(d, t, '藤平 尚真', '', '投手', 120, 210, 480, 580)
    stat_card(d, t, 680, 210, 1120, 580, [
        ('セーブ / 防御率', f'{r["SV"]}S / {r["ERA"]:.2f}', f'{r["G"]}試合 {r["IPd"]:.0f}回 ・ 失点をほとんど許さない'),
        ('FIP', f'{r["FIP"]:.2f}', '防御率より良い=運ではなく内容が優秀'),
        ('K-BB%', f'{r["KBBp"] * 100:.1f}%', f'三振率{r["Kp"] * 100:.1f}% − 四球率{r["BBp"] * 100:.1f}% ・ チームの投手でトップクラス'),
        ('WHIP', f'{r["WHIP"]:.2f}', '1.0を切る水準は一流の抑え')], RED, .4)
    caption(d, t, '三振が多く四球が少ないため、K-BB%25%という突出した数字に。守護神の安定感は数字でも裏付けられる。\n救援投手は投球回が少ないので、年ごとに数字がぶれやすい点には注意。', dur)

def s_focus(d, t, dur):
    header(d, t, '来季の3つの焦点', 'ここまでの分析から')
    items = [('1', '長打力を上げる', f'チームISO .113(リーグ平均 .132)。得点473はリーグ最少で、長打不足が最大の課題'),
             ('2', '若手を1軍に定着させる', '宗山・中島・荘司・古謝は「卒業組」。次はファームの吉納・陽・吉野ら'),
             ('3', '勝てる試合を増やす', '得失点から見た期待勝利数は約61勝。実際の58勝は運の差もあり、土台は見た目ほど悪くない')]
    for i, (n, ti, sub) in enumerate(items):
        y = 260 + i * 230; a = fade(t, .4 + i * .9, .5)
        d.ellipse([200, y, 330, y + 130], fill=mix(RED, a)); text(d, (265, y + 65), n, 72, FG, a, 'mm')
        text(d, (390, y + 10), ti, 54, FG, a); text(d, (390, y + 88), sub, 30, MUTED, a)
    caption(d, t, '分析は公式記録に基づく独自の近似値(球場補正なし)。数字は「傾向」を示すもので、予想を保証するものではない。', dur)

SCENES = [(s_title, 4.5), (s_standing, 6.5), (s_runs, 8.5), (s_pyth, 8), (s_offense, 8.5), (s_woba, 8.5), (s_hitters, 9),
          (s_mcc, 9.5), (s_muneyama, 11.5), (s_nakajima, 11.5), (s_yg, 9), (s_trend, 9), (s_fip, 9), (s_scatter, 10), (s_closer, 8),
          (s_fuji, 11.5), (s_starters, 9), (s_shoji, 9), (s_koja, 11.5), (s_focus, 12), (s_summary, 9), (s_end, 6)]
TOTAL = sum(d for _, d in SCENES)

# ---------------- BGM (soft pad) ----------------
def make_bgm(path, secs, sr=44100):
    chords = [(220.0, 277.18, 329.63), (196.0, 246.94, 293.66), (174.61, 220.0, 261.63), (196.0, 246.94, 329.63)]
    seg = 4.0; n = int(secs * sr); frames = bytearray()
    for i in range(n):
        tt = i / sr; ci = int(tt / seg) % 4; nxt = (ci + 1) % 4; ph = (tt % seg) / seg
        xf = max(0.0, (ph - 0.85) / 0.15)
        v = 0.0
        for k, (a, b) in enumerate(zip(chords[ci], chords[nxt])):
            v += (1 - xf) * math.sin(2 * math.pi * a * tt) + xf * math.sin(2 * math.pi * b * tt)
            v += 0.3 * ((1 - xf) * math.sin(2 * math.pi * a * 2 * tt + k) + xf * math.sin(2 * math.pi * b * 2 * tt + k))
        env = min(1.0, tt / 2.0, (secs - tt) / 2.5) * (0.85 + 0.15 * math.sin(2 * math.pi * 0.25 * tt))
        s = int(max(-1, min(1, v / 5 * env * 0.35)) * 32767)
        frames += struct.pack('<hh', s, s)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(bytes(frames))

wav = OUT + '.bgm.wav'
make_bgm(wav, TOTAL)
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
       '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
       '-shortest', '-movflags', '+faststart', OUT]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for si, (fn, dur) in enumerate(SCENES):
    for k in range(int(dur * FPS)):
        t = k / FPS
        img = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(img)
        vphoto.CUR[0] = img; vphoto.USED.clear()
        fn(d, t, dur)
        cl = vphoto.credit_line()
        if cl: text(d, (60, H - 30), cl, 22, MUTED, 1, 'ls')
        if fn not in (s_title, s_end): footer(d)
        # scene fade in/out
        a = min(1.0, t / 0.35, (dur - t) / 0.35)
        if a < 1: img = Image.blend(Image.new('RGB', (W, H), BG), img, max(0.0, a))
        proc.stdin.write(img.tobytes())
    print(f'scene {si + 1}/{len(SCENES)} done', flush=True)
proc.stdin.close(); proc.wait(); os.remove(wav)
print('total seconds', TOTAL)
