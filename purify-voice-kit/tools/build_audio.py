"""Concatenate per-line narration wavs into work/epN/narr.wav and write work/epN/timing.json.
Usage: python build_audio.py N [voice_dir]   (voice_dir default: ../voice)"""
import sys,os,json,wave,array
ep=int(sys.argv[1]);base=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
vdir=sys.argv[2] if len(sys.argv)>2 else os.path.join(base,'voice')
rows=[r for r in json.load(open(os.path.join(base,'lines.json'),encoding='utf-8')) if r['ep']==ep]
LEAD,GAP,SGAP=0.6,0.35,0.6
missing=[r['file'] for r in rows if not os.path.exists(os.path.join(vdir,r['file']))]
if missing: sys.exit('missing wav: '+', '.join(missing[:10])+(' ...' if len(missing)>10 else ''))
sr=None;pcm=array.array('h');timing=[]
def sil(sec): pcm.extend([0]*int(sec*sr))
for i,r in enumerate(rows):
    w=wave.open(os.path.join(vdir,r['file']),'rb')
    if sr is None: sr=w.getframerate();sil(LEAD)
    assert w.getframerate()==sr,'all wavs must share one sample rate'
    assert w.getsampwidth()==2,'16-bit wav required'
    a=array.array('h',w.readframes(w.getnframes()));ch=w.getnchannels();w.close()
    if ch>1: a=array.array('h',a[::ch])
    nxt=rows[i+1] if i+1<len(rows) else None
    gap=GAP+(SGAP if (nxt is None or nxt['scene']!=r['scene']) else 0)
    pcm.extend(a);sil(gap)
    timing.append({'s':r['scene']-1,'l':r['line'],'d':(len(a)+int(gap*sr))/sr,'speech':len(a)/sr})
out=os.path.join(base,'work',f'ep{ep}');os.makedirs(out,exist_ok=True)
w=wave.open(os.path.join(out,'narr.wav'),'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(pcm.tobytes());w.close()
json.dump({'lead':LEAD,'lines':timing},open(os.path.join(out,'timing.json'),'w'))
print('ep',ep,'total',round(len(pcm)/sr,1),'s')
