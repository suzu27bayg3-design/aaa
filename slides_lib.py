import json, os, re
S = []



def slide(sid, eyebrow, title, body, footer, aside, cls='s-content'):
    html = f'<section id="{sid}" class="{cls}" data-transition="fade">\n'
    html += f'<div class="head">\n<p class="eyebrow">{eyebrow}</p>\n<h2 class="title">{title}</h2>\n</div>\n'
    html += f'<div class="body body-center" style="gap:24px">\n{body}\n</div>\n'
    html += f'<p class="footer">{footer}</p>\n<aside>{aside.strip()}</aside>\n</section>\n'
    S.append((sid, html))


def card(label, text, cls='', style=''):
    return (f'<div class="card enter {cls}" style="padding:24px 32px; gap:8px; {style}">'
            f'<p class="label">{label}</p><p class="text" style="font-size:30px; line-height:1.5">{text}</p></div>')


def svg(w, h, inner, label, style=''):
    return (f'<svg class="fade" width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="flex:none; {style}" '
            f'aria-label="{label}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>')



INK, BLUE, AMBER, DOWN, BAR, LINE = '#111B2E', '#1F5FA8', '#F2A93B', '#C8611E', '#6F7F96', '#D3CDC1'
GRAY='#E8E4DB'



def txt(x, y, s, size=26, fill=INK, anchor='start', weight=400):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" font-family="Noto Sans JP, sans-serif">{s}</text>')



W = 1664
def row(*items, gap=32, extra=''):
    return f'<div class="row items-center" style="gap:{gap}px; justify-content:center; width:{W}px; {extra}">' + ''.join(items) + '</div>'
def colw(w, *items, gap=20):
    return f'<div class="col" style="gap:{gap}px; width:{w}px">' + ''.join(items) + '</div>'
def dash(t):
    return f'<div class="card-dash enter d4" style="width:{W}px; padding:18px 32px"><p class="card-title">{t}</p></div>'
def big(label, val, sub='', cls='', style='', size=64):
    return (f'<div class="card enter {cls}" style="padding:24px 32px; gap:8px; {style}"><p class="label">{label}</p>'
            f'<p class="bignum" style="font-size:{size}px">{val}</p>' + (f'<p class="text" style="font-size:28px; line-height:1.45">{sub}</p>' if sub else '') + '</div>')
def chain(items, cls_extra=''):
    return (f'<div class="chain" style="width:{W}px; gap:16px">' + '<p class="lead b700 center" style="align-self:center">▶</p>'.join(
        f'<div class="card enter d{min(i,4)}" style="flex:1; align-items:center; justify-content:center; padding:24px 16px"><p class="card-title" style="text-align:center; font-size:28px">{t}</p></div>' for i, t in enumerate(items)) + '</div>')


SPOKEN = []
_slide = slide
def set_spoken(pairs):
    global SPOKEN
    SPOKEN = pairs
def spoken(t):
    for a, b in SPOKEN:
        t = t.replace(a, b)
    return t
def slide(sid, eyebrow, title, body, footer, aside, cls='s-content'):
    _slide(sid, eyebrow, title, body, footer, spoken(aside), cls)

def cover(title, sub, aside, footer='数値の出典: 各スライド下部と概要欄', svg_inner='', note=''):
    s = f'<svg class="pin fade" style="left:1000px; top:190px; width:792px; height:700px" width="792" height="700" viewBox="0 0 792 700" aria-label="表紙のイラスト" xmlns="http://www.w3.org/2000/svg">{svg_inner}</svg>' if svg_inner else ''
    S.append(('cover', f'''<section id="cover" class="s-dark" data-transition="fade" style="justify-content:flex-start">
{s}<p class="eyebrow enter">解説・2026年12月時点</p>
<h1 class="display enter d1">{title}</h1>
<p class="lead enter d2" style="font-size:56px; line-height:1.3">{sub}</p>
<p class="chip-outline enter d3">学習用の解説/企業や製品への投資を勧めるものではありません</p>
<p class="footer">{footer}</p>
<aside>{spoken(aside.strip())}</aside>
</section>
'''))

def write(OUT, title, sections, expect):
    order = [sid for sid, _ in S]
    assert len(order) == expect, len(order)
    os.makedirs(os.path.join(OUT, 'slides'), exist_ok=True)
    for sid, html in S:
        open(os.path.join(OUT, 'slides', sid + '.html'), 'w').write(html)
    deck = {'v': 5, 'createdOnFiles': {'v': 1, 'at': '2026-12-12T00:00:00Z'}, 'lists': 'css', 'format': {'v': 1, 'shared': ['project/deck.css']},
            'title': title, 'cover': 'cover', 'order': order,
            'sections': {k: {'description': v[0], 'start': v[1]} for k, v in sections.items()},
            'faces': {'noto-sans-jp': {'family': 'Noto Sans JP', 'href': 'https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700&display=swap'},
                      'inter': {'family': 'Inter', 'href': 'https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap'}}, 'designSystems': []}
    json.dump(deck, open(os.path.join(OUT, 'deck.json'), 'w'), ensure_ascii=False, indent=2)
    print(len(order), 'slides')
