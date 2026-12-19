"""新しい指標動画(得点期待値・BaseRuns・DER・打順)の共通部品。選手写真は使わない。"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vlib as V
from vlib import text, fade, mix, F, tw, BG, FG, MUTED, GRID, RED, GOLD, BLUE, GREEN

CARD = (26, 31, 42)

def set_footer(s):
    """全場面の下部に入れる出典の文言を差し替える。"""
    def footer(d):
        text(d, (V.W - 60, V.H - 30), s, 22, MUTED, 1, 'rs')
    V.footer = footer

def wrap(s, size, maxw):
    lines, cur = [], ''
    for ch in s:
        if ch == '\n':
            lines.append(cur); cur = ''; continue
        if tw(cur + ch, size) > maxw and ch not in '、。)」』%':
            k = max(cur.rfind('、'), cur.rfind('。'))
            if 0 < k >= len(cur) - 12 and k < len(cur) - 1:
                lines.append(cur[:k + 1]); cur = cur[k + 1:] + ch
            else:
                lines.append(cur); cur = ch
        else:
            cur += ch
    if cur: lines.append(cur)
    return lines

def segs(s, maxc=78):
    """ナレーションを文単位で、画面に出す塊(最大2〜3行)に分ける。"""
    parts = [p + '。' for p in s.split('。') if p.strip()]
    if not s.endswith('。') and parts: parts[-1] = parts[-1][:-1]
    out, cur = [], ''
    for p in parts:
        if cur and len(cur) + len(p) > maxc:
            out.append(cur); cur = p
        else:
            cur += p
    if cur: out.append(cur)
    return out or ['']

def narr(d, t, dur, s, size=36, maxw=1540, y_bottom=None):
    """字幕(ナレーションを兼ねる)。長い文は塊に分けて順に表示する。"""
    ss = segs(s); n = len(ss); seg = dur / n
    i = min(int(t / seg), n - 1); t0 = i * seg; t1 = t0 + seg
    a = min(fade(t, t0 + (0.5 if i == 0 else 0.15), 0.35), 1 - fade(t, t1 - 0.4, 0.3))
    if a <= 0: return
    lines = wrap(ss[i], size, maxw); lh = int(size * 1.45); h = len(lines) * lh + 36
    yb = y_bottom if y_bottom is not None else V.H - 70
    y0 = yb - h; x0 = (V.W - maxw) / 2 - 40
    d.rounded_rectangle([x0, y0, V.W - x0, y0 + h], 14, fill=mix((30, 35, 46), a))
    for j, ln in enumerate(lines):
        text(d, (V.W / 2, y0 + 18 + j * lh + lh / 2), ln, size, FG, a, 'mm')

def card(d, x, y, w, h, label, value, sub, col, a, vs=110, ls=38):
    d.rounded_rectangle([x, y, x + w, y + h], 22, fill=mix(CARD, a), outline=mix(col, a), width=3)
    text(d, (x + w / 2, y + 64), label, ls, MUTED, a, 'mm')
    text(d, (x + w / 2, y + h / 2 + 14), value, vs, col, a, 'mm')
    if sub: text(d, (x + w / 2, y + h - 56), sub, 34, FG, a, 'mm')

def box(d, x, y, w, h, a, col=GRID, fill=CARD, width=3, r=18):
    d.rounded_rectangle([x, y, x + w, y + h], r, fill=mix(fill, a), outline=mix(col, a), width=width)

def diamond(d, cx, cy, s, bases, a, col=GOLD, line=MUTED):
    """内野のダイヤモンド。bases は走者のいる塁(1,2,3)の集合。"""
    pts = [(cx, cy + s), (cx + s, cy), (cx, cy - s), (cx - s, cy)]
    d.polygon(pts, outline=mix(line, a))
    d.line(pts + [pts[0]], fill=mix(line, a), width=max(2, int(s / 30)))
    b = max(6, s * 0.2)
    for k, (bx, by) in zip((1, 2, 3), pts[1:]):
        q = [(bx, by - b), (bx + b, by), (bx, by + b), (bx - b, by)]
        if k in bases: d.polygon(q, fill=mix(col, a))
        else: d.polygon(q, fill=mix(BG, a), outline=mix(line, a))
    hx, hy = pts[0]
    d.polygon([(hx - b * .7, hy - b * .3), (hx + b * .7, hy - b * .3), (hx + b * .7, hy + b * .3), (hx, hy + b), (hx - b * .7, hy + b * .3)], fill=mix(FG, a * .7))

def arrow(d, x0, y0, x1, y1, col, a, w=6, head=22):
    d.line([x0, y0, x1, y1], fill=mix(col, a), width=w)
    ang = math.atan2(y1 - y0, x1 - x0)
    p1 = (x1 - head * math.cos(ang - .45), y1 - head * math.sin(ang - .45))
    p2 = (x1 - head * math.cos(ang + .45), y1 - head * math.sin(ang + .45))
    d.polygon([(x1, y1), p1, p2], fill=mix(col, a))

def dashed_v(d, x, y0, y1, col, a, w=2, step=16):
    for yy in range(int(y0), int(y1), step):
        d.line([x, yy, x, min(yy + step / 2, y1)], fill=mix(col, a), width=w)

def dashed(d, x0, y0, x1, y1, col, a, w=2, n=40):
    for i in range(0, n, 2):
        t0, t1 = i / n, (i + 1) / n
        d.line([x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0, x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1], fill=mix(col, a), width=w)

def heat(v, vmax, base=RED, lo=.12, hi=.9):
    k = lo + (hi - lo) * max(0.0, min(1.0, v / vmax))
    return tuple(int(CARD[i] + (base[i] - CARD[i]) * k) for i in range(3))

def vbars(d, t, items, x0, base, w, gap, hmax, vmax, fmtv, start=.3, stagger=.12, size=34, lsize=30):
    """縦棒。items = [(ラベル, 値, 色)]"""
    for i, (n, v, c) in enumerate(items):
        a = fade(t, start + i * stagger, .5)
        x = x0 + i * (w + gap); h = hmax * v / vmax * a
        d.rectangle([x, base - h, x + w, base], fill=mix(c, max(a, .01)))
        text(d, (x + w / 2, base - h - 14), fmtv(v), size, FG, a, 'ms')
        text(d, (x + w / 2, base + 16), n, lsize, MUTED, a, 'ma')

def bullets(d, t, items, x, y0, gap, size=50, t0=.3, step=.6, col=RED):
    for i, s in enumerate(items):
        a = fade(t, t0 + i * step, .4); y = y0 + i * gap
        d.ellipse([x, y - 40, x + 80, y + 40], fill=mix(col, a)); text(d, (x + 40, y), str(i + 1), 44, FG, a, 'mm')
        text(d, (x + 120, y), s, size, FG, a, 'lm')

def pct(v, k=1): return f'{v * 100:.{k}f}%'
