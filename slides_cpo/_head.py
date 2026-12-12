#!/usr/bin/env python3
"""台本(Claude Doc「量子コンピュータを冷やす技術」)からスライドHTMLとdeck.jsonを作る。
ナレーションは台本の掛け合いを読み上げ用に整えたもの(出典の[S番号]は画面の下と概要欄へ)。"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'project')
S = []  # (id, html)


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


def txt(x, y, s, size=26, fill=INK, anchor='start', weight=400):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" font-family="Noto Sans JP, sans-serif">{s}</text>')


def fridge(x, y, scale=1.0, widths=(300, 240, 190, 140, 90), gap=84, plate=18):
    """段の板が下に行くほど小さくなる冷凍機のイラスト。(x,y)は中心上端。"""
    out = ''
    cx = x
    yy = y
    prev = None
    for i, w in enumerate(widths):
        w = w * scale
        out += f'<rect x="{cx - w/2}" y="{yy}" width="{w}" height="{plate}" rx="4" fill="#E0B25A" stroke="#8A6A22" stroke-width="2"/>'
        if prev is not None:
            pw, py = prev
            for dx in (-0.35, 0.35):
                out += f'<line x1="{cx + dx*min(pw, w)}" y1="{py+plate}" x2="{cx + dx*min(pw, w)}" y2="{yy}" stroke="#8A6A22" stroke-width="5"/>'
        prev = (w, yy)
        yy += plate + gap * scale
    return out, yy


