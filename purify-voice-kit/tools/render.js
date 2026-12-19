const {createCanvas,registerFont}=require('canvas');
const FONT=process.env.FONT||['/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf','C:/Windows/Fonts/BIZ-UDGothicR.ttc','C:/Windows/Fonts/meiryo.ttc','/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc'].find(p=>require('fs').existsSync(p));
if(FONT){for(const fam of ['Zen Kaku Gothic New','Hanken Grotesk','IBM Plex Mono'])registerFont(FONT,{family:fam});}
const fs=require('fs'),{spawn}=require('child_process');
const load=require('./load');
const ep=+process.argv[2],mode=process.argv[3]||'video',FPS=+(process.env.FPS||24);
const E=load(ep),S=E.S,SC=E.SCENES;
const dir=require('path').join(__dirname,'..','work','ep'+ep);fs.mkdirSync(dir,{recursive:true});const CREDIT=process.env.CREDIT||'';
const T=JSON.parse(fs.readFileSync(dir+'/timing.json'));
const W=1920,H=1080,cv=createCanvas(W,H),c=cv.getContext('2d');
const epTitle=E.title.replace(/^ガス精製の原理\s*/,'');
// timeline
const seg=[];let t=T.lead,sceneStart={};
for(const x of T.lines){if(!(x.s in sceneStart))sceneStart[x.s]=t;seg.push({...x,t0:t,ss:sceneStart[x.s]});t+=x.d;}
const total=t;
function at(g){let k=0;while(k<seg.length-1&&seg[k+1].t0<=g)k++;const s=seg[k];return {s:s.s,l:s.l,st:Math.max(0,g-s.ss)};}
// rich text
function runs(html){const out=[];let mode=null;html=html.replace(/<br\s*\/?>/g,' ');const re=/<(\/?)(sub|sup)>|<[^>]+>|([^<]+)/g;let m;while((m=re.exec(html))){if(m[2])mode=m[1]?null:m[2];else if(m[3])out.push({t:m[3].replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&nbsp;/g,' '),m:mode});}return out;}
function font(sz,b){return (b?'700 ':'')+sz+'px "Zen Kaku Gothic New"';}
// layout chars into lines; returns height
function rich(html,x,y,maxW,sz,col,lh,draw=true,bold=false){
  const rs=runs(html);const lines=[[]];let cw=0;
  for(const r of rs){const s=r.m?sz*.68:sz;c.font=font(s,bold);const toks=r.t.match(/[A-Za-z0-9.,%~〜µ°\-+−×⁰¹²³⁴⁵⁶⁷⁸⁹⁻₀₁₂₃₄]+[。、）」]?|[^\s][。、）」]*|\s/g)||[];for(const tk of toks){const gl=[...tk].map(ch=>({ch,m:r.m,s,w:c.measureText(ch).width}));const tw=gl.reduce((a,g)=>a+g.w,0);if(cw+tw>maxW&&tk!==' '&&lines[lines.length-1].length){lines.push([]);cw=0;}if(tk===' '&&cw===0)continue;lines[lines.length-1].push(...gl);cw+=tw;}}
  if(draw){c.fillStyle=col;c.textBaseline='alphabetic';lines.forEach((L,i)=>{let xx=x;const yy=y+sz+i*lh;for(const g of L){c.font=font(g.s,bold);c.fillText(g.ch,xx,yy+(g.m==='sub'?sz*.22:g.m==='sup'?-sz*.38:0));xx+=g.w;}});}
  return lines.length*lh;
}
function rr(x,y,w,h,r,fill){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();c.fillStyle=fill;c.fill();}
function panel(eq,li){
  const x=1290,w=590;let y=130;
  const re=/<span class="f">([\s\S]*?)<\/span>|<li([^>]*)>([\s\S]*?)<\/li>|<p[^>]*>([\s\S]*?)<\/p>/g;let m;
  while((m=re.exec(eq||''))){
    if(m[1]!==undefined){y+=rich(m[1],x,y,w,30,S.sky,42)+10;}
    else if(m[3]!==undefined){const dl=/data-l="(\d+)"/.exec(m[2]);const on=!dl||+dl[1]<=li;c.globalAlpha=on?1:.35;
      c.fillStyle=on?S.gd:S.mut;c.beginPath();c.arc(x+8,y+17,5,0,7);c.fill();
      y+=rich(m[3],x+26,y,w-26,24,on?S.ink:S.mut,34)+10;c.globalAlpha=1;}
    else if(m[4]!==undefined){y+=rich(m[4],x,y,w,21,S.mut,30)+8;}
    if(y>840)break;
  }
}
function frame(g){
  const {s,l,st}=at(g),sc=SC[s];
  c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.fillStyle=S.bg;c.fillRect(0,0,W,H);
  c.textBaseline='alphabetic';c.fillStyle=S.mut;c.font=font(24);c.textAlign='left';c.fillText('ガス精製の原理  '+epTitle,40,52);
  c.textAlign='right';c.fillText('シーン '+(s+1)+' / '+SC.length,W-40,52);c.textAlign='left';
  c.fillStyle=S.ink;c.font=font(40,true);c.fillText(sc.t.replace(/<[^>]+>/g,''),40,100);
  rr(30,120,1230,770,14,S.pn||'#0f2f50');
  c.save();c.beginPath();c.rect(30,120,1230,770);c.clip();c.translate(45,135);c.scale(1.5,1.5);
  try{sc.draw(c,800,493,st,l);}catch(e){c.setTransform(1,0,0,1,0,0);c.fillStyle=S.pk;c.font=font(20);c.fillText('描画エラー: '+e.message,60,180);if(!frame.err){frame.err=1;console.error('draw error scene',s+1,e.stack);}}
  c.restore();c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.textAlign='left';c.textBaseline='alphabetic';c.setLineDash([]);
  panel(sc.eq,l);
  rr(30,905,W-60,150,14,'rgba(0,0,0,.35)');
  const html=sc.lines[l];c.font=font(36);
  const h=rich(html,60,0,W-120,36,S.ink,50,false);rich(html,60,905+(150-h)/2-8,W-120,36,S.ink,50);
  if(CREDIT){c.font=font(20);c.fillStyle=S.mut;c.textAlign='right';c.fillText(CREDIT,W-40,1072-4);c.textAlign='left';}
  c.fillStyle=S.grid;c.fillRect(0,H-6,W,6);c.fillStyle=S.sky;c.fillRect(0,H-6,W*g/total,6);
}
async function main(){
  if(mode==='png'){const ts=process.argv.slice(4).map(Number);for(const g of ts){frame(g);fs.writeFileSync(`${dir}/f_${g}.png`,cv.toBuffer('image/png'));}console.log('total',total.toFixed(1));return;}
  const n=Math.ceil(total*FPS),out=`${dir}/ep${ep}.mp4`;
  const ff=spawn(process.env.FFMPEG||'ffmpeg',['-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',W+'x'+H,'-r',String(FPS),'-i','pipe:0','-i',dir+'/narr.wav','-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
  const t0=Date.now();
  for(let i=0;i<n;i++){frame(i/FPS);const buf=cv.toBuffer('raw');if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%2400===0)console.log('frame',i,'/',n,((Date.now()-t0)/1000).toFixed(0)+'s');}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));console.log('done',out,((Date.now()-t0)/1000).toFixed(0)+'s');
}
main();
