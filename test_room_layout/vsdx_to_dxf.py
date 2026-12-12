import zipfile, math, sys
import xml.etree.ElementTree as ET
import ezdxf
from ezdxf.enums import TextEntityAlignment
V='{http://schemas.microsoft.com/office/visio/2012/main}'
IN=25.4  # inch -> mm
z=zipfile.ZipFile('in.vsdx')
mm=ET.fromstring(z.read('visio/masters/masters.xml'))
mname={m.get('ID'):m.get('NameU') for m in mm.findall(V+'Master')}
def cell(s,n,d=None):
    for c in s.findall(V+'Cell'):
        if c.get('N')==n:
            try: return float(c.get('V'))
            except: return d
    return d
def text(s):
    t=s.find(V+'Text')
    return ''.join(t.itertext()).replace(' ','\n').strip() if t is not None else ''
DEF={'Wall':(None,7.874015748),'Door':(0.7086614*0+17.7165,5.9055),'Double door':(62.99,5.9055),'Room':(None,None)}
LAYERS={'壁':7,'開口(ドア・窓)':3,'部屋':8,'機器':1,'家具・棚':30,'エリア表示':5,'注記':2,'寸法':4,'天井設備':6,'配管・通路':140,'人物':9,'画像':8}
def layer_of(name,t):
    if name=='Wall' or name=='Corner pilaster': return '壁'
    if name in('Door','Double door','Opening') or t in('窓','換気口'): return '開口(ドア・窓)'
    if name=='Room': return '部屋'
    if name=='Auto-size box': return 'エリア表示' if 'エリア' in t else '注記'
    if name=='Horizontal baseline': return '寸法'
    if name=='Man standing': return '人物'
    if t.startswith('天井'): return '天井設備'
    if t in('机','棚'): return '家具・棚'
    if '配管' in t or '通路' in t: return '配管・通路'
    return '機器'
def rect(x,y,w,h,lx,ly,ang,T):
    pts=[(0,0),(w,0),(w,h),(0,h)]
    c,s_=math.cos(ang),math.sin(ang)
    out=[]
    for px,py in pts:
        dx,dy=px-lx,py-ly
        out.append(T(x+dx*c-dy*s_, y+dx*s_+dy*c))
    return out
def build(page_no,path,title):
    r=ET.fromstring(z.read(f'visio/pages/page{page_no}.xml'))
    doc=ezdxf.new('R2018',setup=True); doc.units=ezdxf.units.MM
    doc.styles.add('JP',font='MS Gothic') if 'JP' not in doc.styles else None
    for n,col in LAYERS.items(): doc.layers.add(n,color=col)
    msp=doc.modelspace()
    n_draw=[0]
    def walk(s,T,depth=0):
        m=mname.get(s.get('Master'),'')
        t=text(s)
        sub=s.find(V+'Shapes')
        pinx,piny=cell(s,'PinX',0),cell(s,'PinY',0)
        ang=cell(s,'Angle',0.0)
        dw,dh=DEF.get(m,(None,None))
        w=cell(s,'Width',dw); h=cell(s,'Height',dh)
        lx=cell(s,'LocPinX',(w or 0)/2); ly=cell(s,'LocPinY',(h or 0)/2)
        if w is None: w=0.0
        if h is None: h=dh or 0.0
        if m=='Horizontal baseline': return   # 寸法線(表示値が固定の"25.00"のため除外)
        if m.startswith('Dynamic connector'):
            bx,by,ex,ey=cell(s,'BeginX'),cell(s,'BeginY'),cell(s,'EndX'),cell(s,'EndY')
            if bx is not None and ey is not None:
                p0=T((bx,by)); p1=T((ex,ey))
                msp.add_line((p0[0]*IN,p0[1]*IN),(p1[0]*IN,p1[1]*IN),dxfattribs={'layer':'注記'})
            return
        if s.get('Type')=='Group' and sub is not None:
            c,sn=math.cos(ang),math.sin(ang)
            def T2(px,py,pinx=pinx,piny=piny,lx=lx,ly=ly,c=c,sn=sn):
                dx,dy=px-lx,py-ly
                return T((pinx+dx*c-dy*sn,piny+dx*sn+dy*c))
            for ch in sub.findall(V+'Shape'): walk(ch,lambda p,T2=T2:T2(*p),depth+1)
            return
        if s.get('Type')=='Foreign': return
        L=layer_of(m,t)
        if w==0 and h==0: return
        pts=[T(p) for p in rect(pinx,piny,w,h,lx,ly,ang,lambda a,b:(a,b))]
        pts=[(p[0]*IN,p[1]*IN) for p in pts]
        if m=='Auto-size box' and not 'エリア' in t:
            pass  # annotation: text only
        else:
            msp.add_lwpolyline(pts,close=True,dxfattribs={'layer':L})
        if t:
            cx=sum(p[0] for p in pts)/4; cy=sum(p[1] for p in pts)/4
            ht=min(max(min(w,h)*IN*0.35,50),110) if L!='注記' else 110
            if L in('機器','家具・棚','天井設備','開口(ドア・窓)','配管・通路'):
                ht=min(80, max(40, (min(abs(w),abs(h))*IN)/ (t.count('\n')+2)*0.9))
            msp.add_mtext(t.replace('\n','\\P'),dxfattribs={'layer':L,'style':'JP','char_height':ht,'attachment_point':5,'insert':(cx,cy)})
        n_draw[0]+=1
    for s in r.find(V+'Shapes').findall(V+'Shape'): walk(s,lambda p:p)
    msp.add_mtext(title,dxfattribs={'layer':'注記','style':'JP','char_height':150,'attachment_point':7,'insert':(0,-300)}) if False else None
    doc.saveas(path); return n_draw[0],doc
if __name__=='__main__':
    for no,name in ((3,'layout_plan_A'),(4,'layout_plan_B'),(1,'wall_v1'),(2,'wall_v2')):
        n,_=build(no,f'out/{name}.dxf',name); print(name,n)
