"""楽天 2026 ファーム(2軍)プロスペクト分析。
使い方: python3 farm_analyze.py raw_farm out.json farm_out.json
- ファーム東地区5球団の個人成績からリーグ平均・wOBAスケール・FIP定数を算出
- 楽天選手に年齢(2026/7/1時点)・育成/支配下・1軍成績を結合
- プロスペクト = 2026/7/1時点で25歳以下
"""
import re, html, json, sys, datetime
RAW, ONE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
EAST = {'e': '楽天', 'f': '日本ハム', 'm': 'ロッテ', 's': 'ヤクルト', 'a': 'オイシックス'}
REF = datetime.date(2026, 7, 1)

def table(path):
    t = open(path, encoding='utf-8', errors='replace').read(); out = []
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>', t, re.S):
        c = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r, re.S)]
        if c: out.append(c)
    return out

def nm(s): return s.lstrip('*+').replace('　', ' ')
def ip(s):
    s = s.strip()
    if s in ('+', ''): return 0.0
    if '.' in s: a, b = s.split('.'); return int(a) + int(b) / 3
    return float(s)

BK = ['G','PA','AB','R','H','2B','3B','HR','TB','RBI','SB','CS','SH','SF','BB','IBB','HBP','SO','GDP']
PK = ['G','W','L','SV','CG','SHO','NBB','WPCT','BF','IP','H','HR','BB','IBB','HBP','SO','WP','BK','R','ER','ERA']

def bat(path, team):
    rows = []
    for c in table(path):
        if c[0] == '選手' or len(c) < 23: continue
        d = {'name': nm(c[0]), 'hand': 'L' if c[0].startswith('*') else ('S' if c[0].startswith('+') else 'R'), 'team': team}
        for k, v in zip(BK, c[1:20]): d[k] = int(v)
        rows.append(d)
    return rows

def pit(path, team):
    rows = []
    for c in table(path):
        if c[0] == '選手' or len(c) < 22: continue
        d = {'name': nm(c[0]), 'hand': 'L' if c[0].startswith('*') else 'R', 'team': team}
        for k, v in zip(PK, c[1:22]):
            if k == 'IP': d[k] = ip(v)
            elif k in ('WPCT', 'ERA'): d[k] = float(v) if re.fullmatch(r'[\d.]+', v) else None
            else: d[k] = int(v)
        rows.append(d)
    return rows

def roster(path):
    out = {}; pos = None
    for c in table(path):
        if c[0] == 'No.': pos = c[1]; continue
        if len(c) >= 7 and re.fullmatch(r'\d{4}\.\d{2}\.\d{2}', c[2]):
            y, m, d = map(int, c[2].split('.')); b = datetime.date(y, m, d)
            age = REF.year - b.year - ((REF.month, REF.day) < (b.month, b.day))
            out[nm(c[1])] = {'pos': pos, 'birth': c[2], 'age': age, 'dev': len(c[0]) == 3, 'no': c[0],
                             'height': c[3], 'weight': c[4], 'throws': c[5], 'bats': c[6]}
    return out

LW = {'uBB': .55, 'HBP': .57, '1B': .70, '2B': 1.00, '3B': 1.27, 'HR': 1.65}
def raw_woba(d):
    b1 = d['H'] - d['2B'] - d['3B'] - d['HR']
    num = LW['uBB']*(d['BB']-d['IBB']) + LW['HBP']*d['HBP'] + LW['1B']*b1 + LW['2B']*d['2B'] + LW['3B']*d['3B'] + LW['HR']*d['HR']
    den = d['AB'] + d['BB'] - d['IBB'] + d['HBP'] + d['SF']
    return (num / den if den else 0), den

B = sum((bat(f'{RAW}/idb2_{t}.html', n) for t, n in EAST.items()), [])
P = sum((pit(f'{RAW}/idp2_{t}.html', n) for t, n in EAST.items()), [])
L = {k: sum(r[k] for r in B) for k in BK}
lg_obp = (L['H']+L['BB']+L['HBP'])/(L['AB']+L['BB']+L['HBP']+L['SF'])
scale = lg_obp / raw_woba(L)[0]; rpa = L['R']/L['PA']
LP = {k: sum(r[k] for r in P) for k in ['IP','HR','BB','HBP','SO','ER','BF','H','R']}
lg_era = LP['ER']*9/LP['IP']
fipc = lg_era - (13*LP['HR'] + 3*(LP['BB']+LP['HBP']) - 2*LP['SO'])/LP['IP']
ctx = dict(obp=lg_obp, woba=lg_obp, scale=scale, rpa=rpa, avg=L['H']/L['AB'], iso=(L['TB']-L['H'])/L['AB'],
           k=L['SO']/L['PA'], bb=L['BB']/L['PA'], era=lg_era, fipc=fipc, pk=LP['SO']/LP['BF'], pbb=LP['BB']/LP['BF'],
           babip=(L['H']-L['HR'])/(L['AB']-L['SO']-L['HR']+L['SF']))

ages = {}
for t in ('e', 'f', 'm', 's'): ages.update({(EAST[t], k): v for k, v in roster(f'{RAW}/rst_{t}.html').items()})
R = roster(f'{RAW}/rst_e.html')

def bm(d):
    pa, ab = d['PA'], d['AB']
    if pa == 0: return None
    rw, den = raw_woba(d); woba = rw*scale
    wraa = (woba - ctx['woba'])/scale*den
    obp = (d['H']+d['BB']+d['HBP'])/(ab+d['BB']+d['HBP']+d['SF']) if ab+d['BB']+d['HBP']+d['SF'] else 0
    avg = d['H']/ab if ab else 0; slg = d['TB']/ab if ab else 0
    bden = ab - d['SO'] - d['HR'] + d['SF']
    return dict(AVG=avg, OBP=obp, SLG=slg, OPS=obp+slg, ISO=slg-avg, Kp=d['SO']/pa, BBp=d['BB']/pa,
                BABIP=(d['H']-d['HR'])/bden if bden > 0 else None, wOBA=woba, wRAA=wraa, wRCp=(wraa/pa + rpa)/rpa*100)

def pm(d):
    if d['IP'] == 0: return None
    i, bf = d['IP'], d['BF']
    return dict(FIP=(13*d['HR'] + 3*(d['BB']+d['HBP']) - 2*d['SO'])/i + fipc, Kp=d['SO']/bf, BBp=d['BB']/bf,
                KBBp=(d['SO']-d['BB'])/bf, WHIP=(d['H']+d['BB'])/i, HR9=d['HR']*9/i,
                role='SP' if d['G'] and i/d['G'] >= 3 else 'RP')

# 1軍成績 (2026)
one = json.load(open(ONE))
one_b = {r['name']: r for r in one['bat']}; one_p = {r['name']: r for r in one['pit']}
# 2025 ファーム
B25 = {r['name']: r for r in bat(f'{RAW}/2025_idb2_e.html', '楽天')}
P25 = {r['name']: r for r in pit(f'{RAW}/2025_idp2_e.html', '楽天')}

# 東地区の打席加重平均年齢 (年齢が分かる選手のみ)
wa = [(ages[(r['team'], r['name'])]['age'], r['PA']) for r in B if (r['team'], r['name']) in ages and r['PA'] > 0]
lg_bat_age = sum(a*w for a, w in wa)/sum(w for _, w in wa)
wp = [(ages[(r['team'], r['name'])]['age'], r['IP']) for r in P if (r['team'], r['name']) in ages and r['IP'] > 0]
lg_pit_age = sum(a*w for a, w in wp)/sum(w for _, w in wp)
ctx.update(bat_age=lg_bat_age, pit_age=lg_pit_age)

bats, pits = [], []
for r in B:
    if r['team'] != '楽天' or r['PA'] == 0: continue
    m = bm(r); info = R.get(r['name'], {})
    o = one_b.get(r['name']); o25 = B25.get(r['name']); m25 = bm(o25) if o25 and o25['PA'] >= 50 else None
    bats.append({**r, **m, 'age': info.get('age'), 'dev': info.get('dev'), 'pos': info.get('pos'), 'birth': info.get('birth'),
                 'one_PA': o['PA'] if o else 0, 'one_wRCp': o['wRCp'] if o else None, 'one_OPS': o['OPS'] if o else None,
                 'f25_PA': o25['PA'] if o25 else 0, 'f25_OPS': m25['OPS'] if m25 else None, 'f25_wRCp': m25['wRCp'] if m25 else None})
for r in P:
    if r['team'] != '楽天' or r['IP'] == 0: continue
    m = pm(r); info = R.get(r['name'], {})
    o = one_p.get(r['name']); o25 = P25.get(r['name']); m25 = pm(o25) if o25 and o25['IP'] >= 15 else None
    pits.append({**r, **m, 'age': info.get('age'), 'dev': info.get('dev'), 'pos': info.get('pos'), 'birth': info.get('birth'),
                 'one_IP': o['IPd'] if o else 0, 'one_FIP': o['FIP'] if o else None, 'one_ERA': o['ERA'] if o else None,
                 'f25_IP': o25['IP'] if o25 else 0, 'f25_FIP': m25['FIP'] if m25 else None, 'f25_KBBp': m25['KBBp'] if m25 else None})

json.dump(dict(ctx=ctx, bat=bats, pit=pits), open(OUT, 'w'), ensure_ascii=False, default=float)

print('ctx', {k: round(v, 3) for k, v in ctx.items()})
print('\nBATTERS age<=25 PA>=80 by wRC+')
for r in sorted([r for r in bats if (r['age'] or 99) <= 25 and r['PA'] >= 80], key=lambda r: -r['wRCp']):
    print(f"{r['name']:8} {r['age']}歳{'育' if r['dev'] else ' '} {r['pos']} PA{r['PA']:4} AVG{r['AVG']:.3f} OBP{r['OBP']:.3f} SLG{r['SLG']:.3f} HR{r['HR']:3} "
          f"ISO{r['ISO']:.3f} K%{r['Kp']*100:4.1f} BB%{r['BBp']*100:4.1f} wRC+{r['wRCp']:4.0f} SB{r['SB']} | 1軍PA{r['one_PA']} | 25F OPS {r['f25_OPS'] and round(r['f25_OPS'],3)}")
print('\nPITCHERS age<=25 IP>=15 by K-BB%')
for r in sorted([r for r in pits if (r['age'] or 99) <= 25 and r['IP'] >= 15], key=lambda r: -r['KBBp']):
    print(f"{r['name']:8} {r['age']}歳{'育' if r['dev'] else ' '} {r['role']} G{r['G']:3} IP{r['IP']:6.1f} ERA{(r['ERA'] or 0):5.2f} FIP{r['FIP']:5.2f} "
          f"K%{r['Kp']*100:4.1f} BB%{r['BBp']*100:4.1f} K-BB%{r['KBBp']*100:5.1f} HR9{r['HR9']:.2f} | 1軍IP{r['one_IP']:.1f} | 25F FIP {r['f25_FIP'] and round(r['f25_FIP'],2)}")
print('\nunmatched age:', [r['name'] for r in bats + pits if r['age'] is None])
