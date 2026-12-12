import re, html, json, sys, os
D = sys.argv[1]
TEAMS = {'e':'楽天','h':'ソフトバンク','l':'西武','m':'ロッテ','f':'日本ハム','b':'オリックス'}

def table(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    out = []
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>', t, re.S):
        c = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip()
             for x in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r, re.S)]
        if c and c[0] != '選手': out.append(c)
    return out

def ip(s):
    s = s.strip()
    if s == '+': return 0.0
    if '.' in s:
        a, b = s.split('.'); return int(a) + int(b) / 3
    return float(s or 0)

def name(s):
    hand = 'L' if s.startswith('*') else ('S' if s.startswith('+') else 'R')
    return s.lstrip('*+').replace('　', ' '), hand

BK = ['G','PA','AB','R','H','2B','3B','HR','TB','RBI','SB','CS','SH','SF','BB','IBB','HBP','SO','GDP']
PK = ['G','W','L','SV','HLD','HP','CG','SHO','NBB','WPCT','BF','IP','H','HR','BB','IBB','HBP','SO','WP','BK','R','ER','ERA']

def bat(path, team):
    rows = []
    for c in table(path):
        n, hand = name(c[0]); d = {'name': n, 'hand': hand, 'team': team}
        for k, v in zip(BK, c[1:20]): d[k] = int(v)
        rows.append(d)
    return rows

def pit(path, team):
    rows = []
    for c in table(path):
        n, hand = name(c[0]); d = {'name': n, 'hand': hand, 'team': team}
        for k, v in zip(PK, c[1:24]):
            d[k] = ip(v) if k == 'IP' else ((float(v) if v.replace('.','').isdigit() else float('nan')) if k in ('WPCT', 'ERA') else int(v))
        rows.append(d)
    return rows

# ---- linear weights (run value above an out; MLB-derived approximation) ----
LW = {'uBB': .55, 'HBP': .57, '1B': .70, '2B': 1.00, '3B': 1.27, 'HR': 1.65}

def raw_woba(d):
    b1 = d['H'] - d['2B'] - d['3B'] - d['HR']
    num = (LW['uBB']*(d['BB']-d['IBB']) + LW['HBP']*d['HBP'] + LW['1B']*b1 +
           LW['2B']*d['2B'] + LW['3B']*d['3B'] + LW['HR']*d['HR'])
    den = d['AB'] + d['BB'] - d['IBB'] + d['HBP'] + d['SF']
    return num / den if den else 0, den

def tot(rows, keys):
    return {k: sum(r[k] for r in rows) for k in keys}

def league_ctx(B, P):
    L = tot(B, BK)
    obp = (L['H']+L['BB']+L['HBP']) / (L['AB']+L['BB']+L['HBP']+L['SF'])
    rw, _ = raw_woba(L)
    scale = obp / rw
    LP = tot(P, ['IP','HR','BB','HBP','SO','ER','R','BF','H'])
    lgERA = LP['ER']*9 / LP['IP']
    fipc = lgERA - (13*LP['HR'] + 3*(LP['BB']+LP['HBP']) - 2*LP['SO']) / LP['IP']
    return dict(obp=obp, woba=obp, scale=scale, rpa=L['R']/L['PA'],
                avg=L['H']/L['AB'], slg=L['TB']/L['AB'], era=lgERA, fipc=fipc,
                k=L['SO']/L['PA'], bb=L['BB']/L['PA'],
                babip=(L['H']-L['HR'])/(L['AB']-L['SO']-L['HR']+L['SF']),
                iso=(L['TB']-L['H'])/L['AB'], pa=L['PA'],
                pk=LP['SO']/LP['BF'], pbb=LP['BB']/LP['BF'],
                hr9=LP['HR']*9/LP['IP'], whip=(LP['H']+LP['BB'])/LP['IP'])

def bat_metrics(d, C):
    pa, ab = d['PA'], d['AB']
    r = dict(d)
    if pa == 0: return None
    avg = d['H']/ab if ab else 0
    obp_den = ab + d['BB'] + d['HBP'] + d['SF']
    obp = (d['H']+d['BB']+d['HBP'])/obp_den if obp_den else 0
    slg = d['TB']/ab if ab else 0
    bden = ab - d['SO'] - d['HR'] + d['SF']
    rw, wden = raw_woba(d)
    woba = rw * C['scale']
    wraa = (woba - C['woba']) / C['scale'] * wden
    wrc = wraa + C['rpa']*pa
    wrcp = (wraa/pa + C['rpa']) / C['rpa'] * 100
    sbatt = d['SB'] + d['CS']
    r.update(AVG=avg, OBP=obp, SLG=slg, OPS=obp+slg, ISO=slg-avg, IsoD=obp-avg,
             BABIP=(d['H']-d['HR'])/bden if bden > 0 else None,
             Kp=d['SO']/pa, BBp=d['BB']/pa, BBK=d['BB']/d['SO'] if d['SO'] else None,
             HRp=d['HR']/pa, wOBA=woba, wRAA=wraa, wRC=wrc, wRCp=wrcp,
             SBp=d['SB']/sbatt if sbatt else None)
    return r

def pit_metrics(d, C):
    if d['IP'] == 0: return None
    r = dict(d); i = d['IP']; bf = d['BF']
    fip = (13*d['HR'] + 3*(d['BB']+d['HBP']) - 2*d['SO'])/i + C['fipc']
    bip = bf - d['BB'] - d['HBP'] - d['SO'] - d['HR']
    lob_den = d['H'] + d['BB'] + d['HBP'] - 1.4*d['HR']
    r.update(IPd=i, Kp=d['SO']/bf, BBp=d['BB']/bf, KBBp=(d['SO']-d['BB'])/bf,
             K9=d['SO']*9/i, BB9=d['BB']*9/i, HR9=d['HR']*9/i,
             WHIP=(d['H']+d['BB'])/i, FIP=fip, ERA_FIP=d['ERA']-fip,
             BABIP=(d['H']-d['HR'])/bip if bip > 0 else None,
             LOBp=(d['H']+d['BB']+d['HBP']-d['R'])/lob_den if lob_den > 0 else None,
             role='SP' if d['G'] and d['IP']/d['G'] >= 3 else 'RP')
    return r

B26 = sum((bat(f'{D}/idb1_{t}.html', n) for t, n in TEAMS.items()), [])
P26 = sum((pit(f'{D}/idp1_{t}.html', n) for t, n in TEAMS.items()), [])
C = league_ctx(B26, P26)

def team_line(t):
    b = [r for r in B26 if r['team'] == t]; p = [r for r in P26 if r['team'] == t]
    bt = tot(b, BK); bt.update(name=t, team=t, hand='')
    pt = tot(p, ['IP','HR','BB','HBP','SO','ER','R','BF','H','G','W','L','SV','HLD','HP','CG','SHO','NBB','IBB','WP','BK'])
    pt.update(name=t, team=t, hand='', ERA=pt['ER']*9/pt['IP'], WPCT=0)
    return bat_metrics(bt, C), pit_metrics(pt, C)

teams = {t: team_line(t) for t in TEAMS.values()}
bat_e = [m for m in (bat_metrics(r, C) for r in B26 if r['team'] == '楽天') if m]
pit_e = [m for m in (pit_metrics(r, C) for r in P26 if r['team'] == '楽天') if m]

# 2025 Rakuten (league context approximated by 2026 context is wrong; compute with own team only for raw rates)
B25 = bat(f'{D}/2025_idb1_e.html', '楽天'); P25 = pit(f'{D}/2025_idp1_e.html', '楽天')
b25 = {r['name']: r for r in (bat_metrics(x, C) for x in B25) if r}
p25 = {r['name']: r for r in (pit_metrics(x, C) for x in P25) if r}

out = dict(ctx=C, teams={k: {'bat': v[0], 'pit': v[1]} for k, v in teams.items()},
           bat=bat_e, pit=pit_e,
           bat25={k: {x: v[x] for x in ('PA','AVG','OBP','SLG','OPS','HR','Kp','BBp','ISO','BABIP')} for k, v in b25.items()},
           pit25={k: {x: v[x] for x in ('IPd','ERA','FIP','Kp','BBp','WHIP','G')} for k, v in p25.items()})
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, default=float)

# ---- console report ----
print('league ctx', {k: round(v, 4) for k, v in C.items()})
print('\nTEAMS bat: OPS wOBA wRC+ K% BB% ISO | pit: ERA FIP K% BB% WHIP')
for t, (b, p) in teams.items():
    print(f"{t:6} {b['OPS']:.3f} {b['wOBA']:.3f} {b['wRCp']:5.0f} {b['Kp']:.3f} {b['BBp']:.3f} {b['ISO']:.3f} | "
          f"{p['ERA']:.2f} {p['FIP']:.2f} {p['Kp']:.3f} {p['BBp']:.3f} {p['WHIP']:.2f}  R={b['R']} RA={p['R']}")
print('\nRakuten batters PA>=100 by wRC+')
for r in sorted([r for r in bat_e if r['PA'] >= 100], key=lambda r: -r['wRCp']):
    print(f"{r['name']:10}{r['hand']} PA{r['PA']:4} AVG{r['AVG']:.3f} OBP{r['OBP']:.3f} SLG{r['SLG']:.3f} "
          f"HR{r['HR']:3} ISO{r['ISO']:.3f} BABIP{(r['BABIP'] or 0):.3f} K%{r['Kp']*100:4.1f} BB%{r['BBp']*100:4.1f} "
          f"wOBA{r['wOBA']:.3f} wRC+{r['wRCp']:4.0f} wRAA{r['wRAA']:+5.1f} SB{r['SB']}/{r['SB']+r['CS']}")
print('\nRakuten pitchers IP>=20 by FIP')
for r in sorted([r for r in pit_e if r['IPd'] >= 20], key=lambda r: r['FIP']):
    print(f"{r['name']:10}{r['hand']} {r['role']} G{r['G']:3} IP{r['IPd']:6.1f} ERA{r['ERA']:5.2f} FIP{r['FIP']:5.2f} "
          f"K%{r['Kp']*100:4.1f} BB%{r['BBp']*100:4.1f} K-BB%{r['KBBp']*100:5.1f} HR9{r['HR9']:.2f} "
          f"WHIP{r['WHIP']:.2f} BABIP{(r['BABIP'] or 0):.3f} LOB%{(r['LOBp'] or 0)*100:4.1f} W{r['W']}-{r['L']} SV{r['SV']} HLD{r['HLD']}")
