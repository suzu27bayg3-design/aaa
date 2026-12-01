// render_short_anim.js — 動きのあるショート動画(縦 1080×1920、字幕なし)を、フレームごとに描画して無音の MP4 にする。
// 使い方: node render_short_anim.js <scenes.json> <timeline.json> <out_silent.mp4> <fx.json>
//   timeline.json: {fps, scenes:[{id, frames, dur, start}]}(make_short.py が音声の長さから作る)
//   fx.json      : 効果音を入れる時刻(動画全体の秒)。{events:[{t, type}]}  type = whoosh | pop | slam
// 仕組み: 各場面の HTML に window.setT(t)(場面内の秒)を持たせ、t から全要素の位置・大きさ・透明度・数字を決める(決定論的)。
//         Playwright で t = 0, 1/fps, 2/fps … を setT して撮影し、ffmpeg(image2pipe)に流し込む。
// 動き: 見出しのせり上がり、棒のせり上がり、数字のカウントアップ、変化額ラベルの弾み、「約半分」スタンプ、
//       場面切り替えのワイプ、上部の進行バー、背景の光の揺れ。画面の文字は 24px 相当(1080幅で 28px)以上を保つ。
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');

const CSS = `
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1920px;overflow:hidden;background:#111B2E;color:#F4F2ED;position:relative;
  font-family:'Noto Sans CJK JP','Noto Sans JP',sans-serif}
.abs{position:absolute}
#glow{position:absolute;left:-220px;top:-280px;width:980px;height:980px;border-radius:50%;
  background:radial-gradient(circle,rgba(242,169,59,.26),rgba(242,169,59,0) 68%)}
#glow2{position:absolute;left:420px;top:1050px;width:900px;height:900px;border-radius:50%;
  background:radial-gradient(circle,rgba(62,123,209,.20),rgba(62,123,209,0) 68%)}
#prog{position:absolute;left:0;top:0;height:10px;width:0;background:#F2A93B}
.chip{position:absolute;left:60px;top:44px;background:#F2A93B;color:#111B2E;font-weight:700;font-size:44px;padding:8px 26px;border-radius:14px}
.disc{position:absolute;left:62px;top:124px;font-size:34px;color:#C9D1DE}
.headline{position:absolute;left:60px;top:200px;width:960px;font-size:92px;font-weight:700;line-height:1.18;white-space:nowrap}
.sub{position:absolute;left:62px;top:420px;width:960px;font-size:38px;color:#B7C0CF;white-space:nowrap}
.bar{position:absolute;width:340px;border-radius:16px 16px 0 0}
.val{position:absolute;width:480px;text-align:center;font-size:78px;font-weight:700;white-space:nowrap}
.yr{position:absolute;width:480px;text-align:center;font-size:40px;color:#D5DBE6;white-space:nowrap}
.base{position:absolute;left:60px;width:960px;height:6px;background:#8EA0BE}
.pill{position:absolute;left:0;width:1080px;text-align:center}
.pill span{display:inline-block;font-size:100px;font-weight:700;color:#111B2E;padding:8px 44px;border-radius:22px}
.note{position:absolute;left:60px;width:960px;font-size:28px;color:#B7C0CF;white-space:nowrap}
.src{position:absolute;left:62px;top:1600px;width:900px;font-size:30px;color:#9AA7BC;line-height:1.35}
.hl{position:absolute;left:60px;width:960px}
.hl .l{font-size:46px;font-weight:700;color:#D5DBE6}
.hl .bb{position:absolute;left:0;top:64px;height:76px;border-radius:12px;background:#F2A93B}
.hl .t{position:absolute;top:56px;font-size:74px;font-weight:700;white-space:nowrap}
.stamp{position:absolute;font-size:120px;font-weight:700;color:#C8611E;border:10px solid #C8611E;border-radius:24px;padding:4px 36px;white-space:nowrap;background:rgba(17,27,46,.82)}
.card{position:absolute;left:60px;width:960px;background:#1B2A44;border:3px solid #34476A;border-radius:28px;padding:44px}
.big{position:absolute;left:60px;font-weight:700;white-space:nowrap}
.img{position:absolute;border-radius:24px}
#wipe{position:absolute;left:0;top:0;width:1080px;height:1920px;background:#F2A93B}
`;

const ENGINE = `
const E={lin:x=>x,outCubic:x=>1-Math.pow(1-x,3),inOutCubic:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,
 outBack:x=>{const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)},
 outElastic:x=>{if(x<=0)return 0;if(x>=1)return 1;const c=2*Math.PI/3;return Math.pow(2,-10*x)*Math.sin((x*10-.75)*c)+1}};
const regs=[],cnts=[],fns=[];
const cl=x=>Math.max(0,Math.min(1,x));
function A(sel,t0,dur,props,ease){regs.push({els:[...document.querySelectorAll(sel)],t0,dur,props,ease:E[ease||'outCubic']});}
function C(sel,t0,dur,from,to,fmt){cnts.push({els:[...document.querySelectorAll(sel)],t0,dur,from,to,fmt:fmt||(v=>String(v))});}
function F(fn){fns.push(fn);}
window.setT=function(t){
  const st=new Map();
  const R=regs.slice().sort((a,b)=>a.t0-b.t0);
  for(const r of R){
    const p=r.ease(cl((t-r.t0)/r.dur)), active=t>=r.t0;
    for(const el of r.els){
      if(!st.has(el))st.set(el,{});
      const s=st.get(el);
      for(const k in r.props){
        const [a,b]=r.props[k];
        if(active) s[k]=a+(b-a)*p; else if(s[k]===undefined) s[k]=a;
      }
    }
  }
  for(const [el,s] of st){
    if(s.op!==undefined) el.style.opacity=s.op;
    const tr=[];
    if(s.x!==undefined||s.y!==undefined) tr.push('translate('+(s.x||0)+'px,'+(s.y||0)+'px)');
    if(s.r!==undefined) tr.push('rotate('+s.r+'deg)');
    if(s.s!==undefined) tr.push('scale('+s.s+')');
    if(tr.length) el.style.transform=tr.join(' ');
    if(s.h!==undefined){el.style.height=s.h+'px';}
    if(s.w!==undefined){el.style.width=s.w+'px';}
    if(s.top!==undefined){el.style.top=s.top+'px';}
  }
  for(const c of cnts){
    const v=c.from+(c.to-c.from)*E.outCubic(cl((t-c.t0)/c.dur));
    for(const el of c.els) el.textContent=c.fmt(Math.round(v));
  }
  for(const f of fns) f(t);
};
`;

const fmtOku = v => v.toLocaleString('en-US') + '億円';

// 場面ごとの HTML と、動きの定義(JS)を作る。D = 場面の長さ(秒)、G = 場面の開始(動画全体の秒)、TOTAL = 全体の長さ(秒)
function build(meta, sc, D, G, TOTAL, first) {
  const d = sc.data || {};
  let vis = '', js = '', fx = [];
  const fxAt = (t, type) => fx.push({ t: +t.toFixed(3), type });

  if (sc.template === 'hook') {
    // 3行を順にたたきつける。最後の「3年前の半分」は大きく、揺れる。
    vis += `<div class="big l1" style="top:230px;font-size:104px">売上は伸びたのに</div>`;
    vis += `<div class="big l2" style="top:370px;font-size:118px">営業利益は</div>`;
    vis += `<div class="big l3" style="top:520px;font-size:176px;color:#F2A93B;line-height:1.05">3年前の<br>半分</div>`;
    vis += `<img class="img ill" style="left:140px;top:960px;width:800px;height:500px" src="${d.src}" alt="">`;
    vis += `<div class="pill n1" style="top:1480px"><span style="background:#5B7DB1;font-size:68px">567億円</span> <span style="font-size:68px;color:#F4F2ED;background:none;padding:0 8px">→</span> <span style="background:#C8611E;font-size:68px">272億円</span></div>`;
    js += `A('.l1',0,0.01,{op:[1,1]});A('.l2',1.5,0.35,{op:[0,1],x:[-120,0]},'outBack');
           A('.l3',2.3,0.5,{op:[0,1],s:[2.2,1]},'outBack');
           F(t=>{const e=document.querySelector('.l3');if(t>2.8&&t<4.2){e.style.transform='rotate('+(Math.sin((t-2.8)*26)*2.2*Math.max(0,1-(t-2.8)/1.4))+'deg)';}});
           A('.ill',0.2,0.8,{op:[0,1],y:[60,0]});
           F(t=>{const e=document.querySelector('.ill');e.style.transform='translate(0px,'+(Math.sin(t*2)*-8)+'px) scale('+(1+t*0.012)+')';});
           A('.n1',Math.max(3.6,D*0.5),0.5,{op:[0,1],s:[0.6,1]},'outBack');`;
    fxAt(2.3, 'slam'); fxAt(Math.max(3.6, D * 0.5), 'pop');
  } else if (sc.template === 'bars2') {
    const baseY = 1330, maxH = 540, scale = maxH / Math.max(...d.values);
    const xs = [150, 590], hs = d.values.map(v => Math.round(v * scale));
    vis += `<div class="pill pl" style="top:520px"><span style="background:${d.deltaColor}">${d.delta}</span></div>`;
    vis += `<div class="base" style="top:${baseY}px"></div>`;
    const t1 = 0.35, t2 = Math.max(1.6, D * 0.34), t3 = D * 0.64;
    d.values.forEach((v, i) => {
      vis += `<div class="bar b${i}" style="left:${xs[i]}px;top:${baseY - hs[i]}px;height:${hs[i]}px;background:${d.colors[i]}"></div>`;
      vis += `<div class="val v${i}" style="left:${xs[i] - 70}px;top:${baseY - hs[i] - 104}px">0</div>`;
      vis += `<div class="yr y${i}" style="left:${xs[i] - 70}px;top:${baseY + 26}px">${d.labels[i]}</div>`;
    });
    if (d.note) vis += `<div class="note nt" style="top:${baseY + 96}px">${d.note}</div>`;
    if (d.chip) vis += `<div class="stamp cp" style="left:300px;top:1150px;font-size:84px;color:#8EB4E8;border-color:#8EB4E8">${d.chip}</div>`;
    [0, 1].forEach(i => {
      const ti = i === 0 ? t1 : t2;
      js += `A('.b${i}',${ti},0.8,{h:[0,${hs[i]}],top:[${baseY},${baseY - hs[i]}]},'outCubic');
             A('.v${i}',${ti},0.8,{op:[0,1],top:[${baseY - 104},${baseY - hs[i] - 104}]},'outCubic');
             C('.v${i}',${ti},0.8,0,${d.values[i]},${fmtOku.toString()});
             A('.y${i}',${ti - 0.1},0.4,{op:[0,1]});`;
      fxAt(ti, 'pop');
    });
    js += `A('.pl',${t3},0.6,{op:[0,1],s:[0.3,1]},'outElastic');`; fxAt(t3, 'pop');
    if (d.chip) { js += `A('.cp',${D * 0.42},0.4,{op:[0,1],s:[1.8,1],r:[-8,-8]},'outBack');`; fxAt(D * 0.42, 'slam'); }
    if (d.note) js += `A('.nt',${t3 + 0.2},0.5,{op:[0,1]});`;
    if (d.stamp) {
      vis += `<div class="stamp st" style="left:210px;top:1085px;transform:rotate(-10deg)">${d.stamp}</div>`;
      const ts = Math.max(t3 + 0.5, D * 0.8);
      js += `A('.st',${ts},0.35,{op:[0,1],s:[2.6,1],r:[-18,-10]},'outBack');
             F(t=>{const e=document.querySelector('.st');if(t>${ts + 0.3}&&t<${ts + 1.5}){e.style.transform='rotate('+(-10+Math.sin((t-${ts + 0.3})*30)*2.5*Math.max(0,1-(t-${ts + 0.3})/1.2))+'deg)';}});`;
      fxAt(ts, 'slam');
    }
  } else if (sc.template === 'hbars') {
    const max = Math.max(...d.rows.map(r => r.value)), scale = 640 / max;
    d.rows.forEach((r, i) => {
      const top = 560 + i * 215, w = Math.round(r.value * scale);
      vis += `<div class="hl h${i}" style="top:${top}px"><div class="l">${r.label}</div><div class="bb" style="width:0px"></div><div class="t" style="left:0px">+0億円</div></div>`;
      const ti = 0.3 + (D * 0.62) * (i / d.rows.length) * 0.9;
      js += `A('.h${i}',${ti},0.3,{op:[0,1],x:[-80,0]});A('.h${i} .bb',${ti + 0.1},0.7,{w:[0,${w}]});
             F(t=>{const p=Math.min(1,Math.max(0,(t-${ti + 0.1})/0.7));const e=document.querySelector('.h${i} .t');e.style.left=(${w}*(1-Math.pow(1-p,3))+24)+'px';});
             C('.h${i} .t',${ti + 0.1},0.7,0,${r.value},v=>'+'+v+'億円');`;
      fxAt(ti + 0.1, 'pop');
    });
    vis += `<div class="note nt" style="top:1440px">${d.note}</div>`;
    js += `A('.nt',${D * 0.8},0.5,{op:[0,1]});`;
  } else if (sc.template === 'cta') {
    vis += `<img class="img th" style="left:60px;top:560px;width:960px;height:540px" src="${d.src}" alt="">`;
    vis += `<div class="big ar" style="left:0;width:1080px;text-align:center;top:1150px;font-size:150px;color:#F2A93B">↓</div>`;
    vis += `<div class="big tx" style="left:0;width:1080px;text-align:center;top:1330px;font-size:84px">本編は概要欄から</div>`;
    js += `A('.th',0.3,0.6,{op:[0,1],y:[160,0]},'outBack');A('.tx',0.9,0.5,{op:[0,1],s:[0.6,1]},'outBack');A('.ar',0.9,0.01,{op:[1,1]});
           F(t=>{const e=document.querySelector('.ar');e.style.transform='translateY('+(Math.abs(Math.sin(t*5))*26)+'px)';e.style.opacity=t>0.9?1:0;});`;
    fxAt(0.3, 'pop');
  } else if (sc.template === 'text') {
    vis += `<div class="card cd" style="top:620px;text-align:center"><div style="font-size:58px;font-weight:700;line-height:1.55;white-space:nowrap">${d.lines.join('<br>')}</div>` +
           `<div style="font-size:34px;color:#B7C0CF;margin-top:32px;line-height:1.5">${d.small}</div></div>`;
    js += `A('.cd',0.25,0.55,{op:[0,1],y:[80,0]},'outBack');`;
  }

  const headIn = first ? '' : `A('.headline',0.2,0.5,{op:[0,1],y:[50,0]},'outBack');A('.sub',0.35,0.5,{op:[0,1]});`;
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head><body>
<div id="glow"></div><div id="glow2"></div>
<div class="chip">${meta.channel_chip}</div><div class="disc">${meta.disclaimer}</div>
${sc.template === 'hook' ? '' : `<div class="headline">${sc.headline}</div>${sc.sub ? `<div class="sub">${sc.sub}</div>` : ''}`}
${vis}
<div class="src">${meta.source_note}</div>
<div id="prog"></div>
${first ? '' : '<div id="wipe"></div>'}
<script>${ENGINE}
${js}
${sc.template === 'hook' ? '' : headIn}
F(t=>{document.getElementById('glow').style.transform='translate('+(Math.sin((${G}+t)*0.8)*70)+'px,'+(Math.cos((${G}+t)*0.6)*60)+'px)';
      document.getElementById('glow2').style.transform='translate('+(Math.cos((${G}+t)*0.5)*60)+'px,'+(Math.sin((${G}+t)*0.7)*70)+'px)';
      document.getElementById('prog').style.width=((${G}+t)/${TOTAL}*1080)+'px';});
${first ? '' : "A('#wipe',0,0.34,{y:[0,-1960]},'inOutCubic');"}
<\/script></body></html>`;
  return { html, fx, wipe: !first };
}

(async () => {
  const [scenesPath, timelinePath, outMp4, fxPath] = process.argv.slice(2);
  if (!scenesPath || !timelinePath || !outMp4) { console.error('usage: node render_short_anim.js <scenes.json> <timeline.json> <out.mp4> <fx.json>'); process.exit(2); }
  const meta = JSON.parse(fs.readFileSync(scenesPath, 'utf8'));
  const tl = JSON.parse(fs.readFileSync(timelinePath, 'utf8'));
  const base = path.dirname(path.resolve(scenesPath));
  const fps = tl.fps, TOTAL = tl.scenes.reduce((s, x) => s + x.dur, 0);
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', '-r', String(fps), '-tune', 'animation', outMp4],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise(res => ff.on('close', res));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const events = [];
  let gstart = 0, total = 0;
  for (let i = 0; i < meta.scenes.length; i++) {
    const sc = meta.scenes[i], T = tl.scenes[i];
    const first = i === 0;
    const { html, fx, wipe } = build(meta, sc, T.dur, T.start, TOTAL, first);
    const tmp = path.join(base, `.tmp_anim_${sc.id}.html`);
    fs.writeFileSync(tmp, html);
    await page.goto('file://' + tmp);
    await page.waitForTimeout(200);
    if (wipe) events.push({ t: +(T.start).toFixed(3), type: 'whoosh' });
    for (const e of fx) events.push({ t: +(T.start + e.t).toFixed(3), type: e.type });
    for (let f = 0; f < T.frames; f++) {
      await page.evaluate(t => window.setT(t), f / fps);
      const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      total++;
    }
    fs.unlinkSync(tmp);
    console.log(`[anim] ${sc.id}: ${T.frames} frames`);
  }
  ff.stdin.end(); await done; await browser.close();
  if (fxPath) fs.writeFileSync(fxPath, JSON.stringify({ events }, null, 1));
  console.log(`[anim] ${outMp4}: ${total} frames @ ${fps}fps`);
})();
