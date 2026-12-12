"""analyze.py の結果(out.json)をダッシュボード用 JSON ({rows, meta}) に書き出す。
使い方: python3 analyze.py raw out.json && python3 export.py out.json data/
"""
import json, sys, os, math

src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
d = json.load(open(src))
here = os.path.dirname(os.path.abspath(__file__))
code_an = open(os.path.join(here, 'analyze.py'), encoding='utf-8').read()
code_ex = open(__file__, encoding='utf-8').read()
BASE = 'https://npb.jp/bis/2026/stats/'
META = [
    {'label': 'analyze.py', 'value': code_an, 'type': 'code', 'lang': 'python'},
    {'label': 'export.py', 'value': code_ex, 'type': 'code', 'lang': 'python'},
    {'label': '入力', 'value': 'NPB公式 個人打撃・投手成績 2026(全日程終了)パ・リーグ6球団 ' + BASE + 'idb1_e.html ほか / 2025: https://npb.jp/bis/2025/stats/idb1_e.html'},
]

def r3(x, n=3):
    if x is None or (isinstance(x, float) and math.isnan(x)): return None
    return round(x, n)

def ipfmt(x):  # 45.333 -> "45.1"
    w = int(x + 1e-9); f = round((x - w) * 3)
    if f == 3: w, f = w + 1, 0
    return f'{w}.{f}' if f else f'{w}'

def dump(name, rows):
    json.dump({'rows': rows, 'meta': META}, open(os.path.join(outdir, name), 'w'), ensure_ascii=False)
    print(name, len(rows))

HAND = {'L': '左', 'R': '右', 'S': '両'}
bat = []
for r in sorted(d['bat'], key=lambda r: -r['PA']):
    o = d['bat25'].get(r['name'])
    bat.append({'選手': r['name'], '打': HAND[r['hand']], '試合': r['G'], '打席': r['PA'], '本塁打': r['HR'],
                '打点': r['RBI'], '盗塁': r['SB'], '盗塁刺': r['CS'],
                '打率': r3(r['AVG']), '出塁率': r3(r['OBP']), '長打率': r3(r['SLG']), 'OPS': r3(r['OPS']),
                'ISO': r3(r['ISO']), 'IsoD': r3(r['IsoD']), 'BABIP': r3(r['BABIP']),
                'K率': r3(r['Kp'] * 100, 1), 'BB率': r3(r['BBp'] * 100, 1), 'BB_K比': r3(r['BBK'], 2),
                'wOBA': r3(r['wOBA']), 'wRCplus': round(r['wRCp']), 'wRAA': r3(r['wRAA'], 1), 'wRC': r3(r['wRC'], 1),
                'OPS_2025': r3(o['OPS']) if o and o['PA'] >= 50 else None,
                '打席_2025': o['PA'] if o else None})
dump('rakuten_batting_2026.json', bat)

pit = []
for r in sorted(d['pit'], key=lambda r: -r['IPd']):
    o = d['pit25'].get(r['name'])
    pit.append({'選手': r['name'], '投': HAND[r['hand']], '役割': '先発' if r['role'] == 'SP' else '救援',
                '登板': r['G'], '勝': r['W'], '敗': r['L'], 'S': r['SV'], 'H': r['HLD'],
                '投球回': ipfmt(r['IPd']), '投球回_数値': r3(r['IPd'], 2), '打者': r['BF'],
                '防御率': r3(r['ERA'], 2), 'FIP': r3(r['FIP'], 2), '防御率マイナスFIP': r3(r['ERA_FIP'], 2),
                'K率': r3(r['Kp'] * 100, 1), 'BB率': r3(r['BBp'] * 100, 1), 'K-BB率': r3(r['KBBp'] * 100, 1),
                'K9': r3(r['K9'], 2), 'BB9': r3(r['BB9'], 2), 'HR9': r3(r['HR9'], 2), 'WHIP': r3(r['WHIP'], 2),
                'BABIP': r3(r['BABIP']), 'LOB率': r3(r['LOBp'] * 100, 1) if r['LOBp'] is not None else None,
                '防御率_2025': r3(o['ERA'], 2) if o and o['IPd'] >= 20 else None,
                'FIP_2025': r3(o['FIP'], 2) if o and o['IPd'] >= 20 else None})
dump('rakuten_pitching_2026.json', pit)

STD = {'ソフトバンク': (91, 49, 3), '西武': (79, 60, 4), '日本ハム': (78, 62, 3),
       'オリックス': (65, 76, 2), 'ロッテ': (63, 77, 3), '楽天': (58, 84, 1)}
teams = []
for t, v in d['teams'].items():
    b, p = v['bat'], v['pit']; w, l, dr = STD[t]
    teams.append({'球団': t, '勝': w, '敗': l, '分': dr, '勝率': r3(w / (w + l)),
                  '得点': b['R'], '失点': p['R'], '本塁打': b['HR'], '盗塁': b['SB'],
                  '打率': r3(b['AVG']), '出塁率': r3(b['OBP']), '長打率': r3(b['SLG']), 'OPS': r3(b['OPS']),
                  'ISO': r3(b['ISO']), 'K率': r3(b['Kp'] * 100, 1), 'BB率': r3(b['BBp'] * 100, 1),
                  'wOBA': r3(b['wOBA']), 'wRCplus': round(b['wRCp']),
                  '防御率': r3(p['ERA'], 2), 'FIP': r3(p['FIP'], 2), '投手K率': r3(p['Kp'] * 100, 1),
                  '投手BB率': r3(p['BBp'] * 100, 1), 'WHIP': r3(p['WHIP'], 2), '被本塁打': p['HR']})
teams.sort(key=lambda r: -r['勝率'])
dump('pacific_teams_2026.json', teams)

c = d['ctx']
dump('pacific_league_2026.json', [{
    'リーグ打率': r3(c['avg']), 'リーグ出塁率': r3(c['obp']), 'リーグ長打率': r3(c['slg']),
    'リーグwOBA': r3(c['woba']), 'wOBAスケール': r3(c['scale']), 'リーグ得点毎打席': r3(c['rpa'], 4),
    'リーグ防御率': r3(c['era'], 2), 'FIP定数': r3(c['fipc'], 2), 'リーグK率': r3(c['k'] * 100, 1),
    'リーグBB率': r3(c['bb'] * 100, 1), 'リーグBABIP': r3(c['babip']), 'リーグISO': r3(c['iso'])}])
