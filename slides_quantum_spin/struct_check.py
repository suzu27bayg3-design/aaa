import re,json,sys
from html.parser import HTMLParser
import os
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'project')
order=json.load(open(S+'/deck.json'))['order']
css=open(S+'/deck.css').read()
VOID={'br','hr','img','meta','input'}
class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.stack=[]; s.boxes=0; s.svgel=0; s.maxdiv=0; s.pins={}; s.ids=[]; s.insvg=0; s.issues=[]; s.svgs=[]
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='svg' and not s.insvg:
            s.svgs.append(a)
        if s.insvg or t=='svg':
            if t!='svg' or s.insvg: s.svgel+=1
            if 'id' in a: s.ids.append(a['id'])
            if t=='text': s.issues.append('svg <text>')
            for k in a:
                if k.startswith('on'): s.issues.append('svg on*')
            if t in('clippath','mask','foreignobject','image','script'): s.issues.append('svg '+t)
            if t=='svg': s.insvg+=1; s.boxes+=1
            elif t not in VOID and not t in ('path','circle','rect','line','ellipse','polygon','polyline','stop','use'): pass
            if t=='svg' and s.insvg>1: pass
            # self-closing handled in startendtag
            s.stack.append(t) if t not in('path','circle','rect','line','ellipse','polygon','polyline','stop','use') else None
            return
        if t=='aside': s.stack.append(t); return
        if any(x=='aside' for x in s.stack): 
            if t not in VOID: s.stack.append(t)
            return
        s.boxes+=1
        st=a.get('style','') or ''
        for bad in ['z-index','float','url(','clip-path','mask','position:fixed','sticky','background-size','conic-gradient',':has']:
            if bad in st: s.issues.append('style '+bad+' in <'+t+'>')
        cls=(a.get('class') or '').split()
        pinned=('pin' in cls) or ('position:absolute' in st.replace(' ',''))
        if pinned:
            # host = nearest div ancestor or section
            host=None
            for i in range(len(s.stack)-1,-1,-1):
                if s.stack[i] in ('div','section'): host=i; break
            s.pins[host]=s.pins.get(host,0)+1
        if t not in VOID:
            s.stack.append(t)
            d=sum(1 for x in s.stack if x=='div'); s.maxdiv=max(s.maxdiv,d)
    def handle_startendtag(s,t,a):
        if s.insvg:
            s.svgel+=1
            if dict(a).get('id'): s.ids.append(dict(a)['id'])
            return
        s.handle_starttag(t,a)
        if t not in VOID and s.stack and s.stack[-1]==t: s.stack.pop()
    def handle_endtag(s,t):
        if s.insvg and t=='svg': s.insvg-=1
        if t in('path','circle','rect','line','ellipse','polygon','polyline','stop','use'): return
        # pop to matching
        for i in range(len(s.stack)-1,-1,-1):
            if s.stack[i]==t: del s.stack[i:]; break
for i in (sys.argv[1:] or order):
    h=open(f'{S}/slides/{i}.html').read()
    p=P(); p.feed(h)
    dup=sorted(set(x for x in p.ids if p.ids.count(x)>1))
    svgsizes=[len(m) for m in re.findall(r'<svg.*?</svg>',h,flags=re.S)]
    vb=[]
    for a in p.svgs:
        v=a.get('viewbox','').split()
        if len(v)==4 and (a.get('width')!=v[2] or a.get('height')!=v[3]): vb.append((a.get('width'),a.get('height'),a.get('viewbox')))
        if len(v)!=4: vb.append(('noviewbox',))
    print(f"{i:16s} boxes={p.boxes:3d} svgInner={p.svgel:4d} maxDivDepth={p.maxdiv:2d} maxPins={max(p.pins.values()) if p.pins else 0:2d} svgKB={max(svgsizes)/1024 if svgsizes else 0:.1f} dupIDs={dup} vb={vb} {p.issues}")
