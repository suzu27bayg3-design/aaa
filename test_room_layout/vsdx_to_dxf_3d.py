import sys, math
sys.path.insert(0,'.')
import conv
from conv import *
CEIL=3200.0
SHELL_L,SHELL_W,SHELL_T=10800.0,4800.0,200.0  # 外寸 長辺10.8m x 短辺4.8m, 壁厚   # 天井高 mm (ユーザー指定 3.2m)
# ---- 仮の高さ表(mm): [キーワード]: (床からの下端, 上端)。実測に合わせてここを編集する ----
HEIGHTS=[('API-MS',0,1500),('GC-EPD',0,1000),('CRDS',0,600),('測定部',0,600),('解析部',0,600),
 ('パーティクルカウンタ',0,500),('精製',0,1800),('パネル',0,1200),('電気配電盤',0,2000),
 ('B/S',0,1500),('C/C',0,1500),('ボンベ',0,1500),('消火設備',0,1500),('希釈',0,1000),
 ('机',0,720),('棚',0,1800),('窓',900,2100),('換気口',2300,2700)]
ZONE_KEYS=('エリア','通路','配管','分析C')     # 床面の区画表示(平面)
def zrange(m,t,L):
    if m in('Wall','Corner pilaster'): return (0,CEIL)
    if m in('Door','Double door','Opening'): return (0,2000)
    if m=='Man standing': return (0,1700)
    if t.startswith('天井'): return (CEIL-250,CEIL)
    for k,a,b in HEIGHTS:
        if k in t: return (a,b)
    return (0,1000)
def box(msp,pts,z0,z1,layer):
    b=[(x,y,z0) for x,y in pts]; tp=[(x,y,z1) for x,y in pts]
    faces=[b[::-1],tp]+[[b[i],b[(i+1)%4],tp[(i+1)%4],tp[i]] for i in range(4)]
    for f in faces:
        msp.add_3dface(f,dxfattribs={'layer':layer})
def build3d(page,path):
    r=ET.fromstring(z.read(f'visio/pages/page{page}.xml'))
    doc=ezdxf.new('R2018',setup=True); doc.units=ezdxf.units.MM
    doc.styles.add('JP',font='MS Gothic')
    for n,c in conv.LAYERS.items(): doc.layers.add(n,color=c)
    msp=doc.modelspace(); cnt={'box':0,'zone':0}; ROOM=[]
    def walk(s,T):
        m=mname.get(s.get('Master'),''); t=text(s); sub=s.find(V+'Shapes')
        if m in('Horizontal baseline',) or m.startswith('Dynamic connector') or s.get('Type')=='Foreign': return
        pinx,piny=cell(s,'PinX',0),cell(s,'PinY',0); ang=cell(s,'Angle',0.0)
        dw,dh=DEF.get(m,(None,None)); w=cell(s,'Width',dw); h=cell(s,'Height',dh)
        lx=cell(s,'LocPinX',(w or 0)/2); ly=cell(s,'LocPinY',(h or 0)/2)
        w=w or 0.0; h=h if h is not None else (dh or 0.0)
        if s.get('Type')=='Group' and sub is not None and m not in ('Room','Wall','Door','Double door','Opening','Corner pilaster','Man standing'):
            c,sn=math.cos(ang),math.sin(ang)
            def T2(p,pinx=pinx,piny=piny,lx=lx,ly=ly,c=c,sn=sn):
                dx,dy=p[0]-lx,p[1]-ly; return T((pinx+dx*c-dy*sn,piny+dx*sn+dy*c))
            for ch in sub.findall(V+'Shape'): walk(ch,T2)
            return
        if w==0 and h==0: return
        L=conv.layer_of(m,t)
        pts=[T(p) for p in conv.rect(pinx,piny,w,h,lx,ly,ang,lambda a,b:(a,b))]
        pts=[(p[0]*IN,p[1]*IN) for p in pts]
        if L=='注記': return
        if m=='' and (t.startswith('上部開放') or '上部開放' in t or '例' in t) : return   # 引出し注記
        if m=='' and not t and min(abs(w),abs(h))*IN<50: return                          # 文字なしの細い線(引出し線)
        zone = m=='Room' or L=='エリア表示' or (m=='' and any(k in t for k in ZONE_KEYS) and 'エリア' not in t) 
        if m=='Room': ROOM.append(pts)
        if zone:
            msp.add_3dface([(x,y,2) for x,y in pts],dxfattribs={'layer':L if m!='Room' else '部屋'}); cnt['zone']+=1
            lb=t
        else:
            z0,z1=zrange(m,t,L)
            if abs(z1-z0)<1 or (abs(w)<1e-6 or abs(h)<1e-6) and m not in('Wall',): z1=z0+50
            box(msp,pts,z0,z1,L); cnt['box']+=1; lb=t
            if t:
                cx=sum(p[0] for p in pts)/4; cy=sum(p[1] for p in pts)/4
                if m!='Wall':
                    msp.add_mtext(t.replace('\n','\\P'),dxfattribs={'layer':L,'style':'JP','char_height':70,'attachment_point':5,'insert':(cx,cy,z1+5)})
    for s in r.find(V+'Shapes').findall(V+'Shape'): walk(s,lambda p:p)
    # --- 試験室の外殻: 外寸 横(短辺)4.8m x 幅(長辺)10.8m, 高さ3.2m, 壁厚200mm ---
    doc.layers.add('試験室外殻(外寸10.8x4.8)',color=4)
    xs=[p[0] for p in ROOM[0]]; ys=[p[1] for p in ROOM[0]]
    x0,y0=min(xs),min(ys); X1,Y1=x0+SHELL_L,y0+SHELL_W; t=SHELL_T; LY='試験室外殻(外寸10.8x4.8)'
    for a,b,c,d in ((x0,y0,X1,y0+t),(x0,Y1-t,X1,Y1),(x0,y0+t,x0+t,Y1-t),(X1-t,y0+t,X1,Y1-t)):
        box(msp,[(a,b),(c,b),(c,d),(a,d)],0,CEIL,LY)
    msp.add_3dface([(x0,y0,0),(X1,y0,0),(X1,Y1,0),(x0,Y1,0)],dxfattribs={'layer':LY})
    doc.saveas(path); cnt['shell']=(x0,y0,X1,Y1); return cnt
if __name__=='__main__':
    for pg,nm in((3,'layout_plan_A_3D'),(4,'layout_plan_B_3D')):
        print(nm,build3d(pg,f'out/{nm}.dxf'))
