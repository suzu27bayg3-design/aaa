// Load an episode page's script in node and return {SCENES,S,title}
const fs=require('fs');
module.exports=function load(ep,mkRealCtx){
  const html=fs.readFileSync(require('path').join(__dirname,'..','pages',`ep0${ep}.html`),'utf8');
  const a=html.indexOf('<script>'),b=html.lastIndexOf('</script>');
  let js=html.slice(a+8,b);
  const idx=js.lastIndexOf('}');
  js=js.slice(0,idx)+';globalThis.__EP={SCENES,S};\n}';
  const title=(html.match(/<title>([^<]*)<\/title>/)||[])[1]||'';
  const proxy=()=>new Proxy({},{get:(o,k)=>{if(k in o)return o[k];if(k==='createLinearGradient'||k==='createRadialGradient')return ()=>({addColorStop(){}});return function(){return {width:10}}},set:(o,k,v)=>{o[k]=v;return true}});
  const els={};
  function el(id){if(els[id])return els[id];const e={id,value:'0',checked:false,textContent:'',innerHTML:'',disabled:false,style:{},dataset:{},classList:{toggle(){},add(){},remove(){},contains(){return false}},setAttribute(){},removeAttribute(){},getAttribute(){return null},addEventListener(){},getBoundingClientRect:()=>({width:800,height:300,left:0,top:0}),getContext:()=>proxy(),width:0,height:0,querySelectorAll:()=>[],querySelector:()=>null,select(){},focus(){},appendChild(){}};els[id]=e;return e;}
  const g=globalThis;
  g.document={getElementById:el,querySelectorAll:()=>[],querySelector:()=>null,createElement:()=>({style:{},remove(){},setAttribute(){},appendChild(){},click(){}}),body:{appendChild(){},classList:{toggle(){},add(){}}},documentElement:{style:{}},addEventListener(){}};
  g.window={devicePixelRatio:1,addEventListener(){},matchMedia:()=>({matches:false,addEventListener(){}})};
  g.matchMedia=()=>({matches:false,addEventListener(){}});
  g.getComputedStyle=()=>({color:'rgb(0,0,0)',getPropertyValue:()=>''});
  g.requestAnimationFrame=()=>0;g.speechSynthesis={getVoices:()=>[],cancel(){},speak(){}};g.SpeechSynthesisUtterance=function(){};
  g.navigator={clipboard:{writeText:async()=>{}}};g.addEventListener=()=>{};g.ResizeObserver=function(){this.observe=()=>{}};g.MutationObserver=function(){this.observe=()=>{}};g.setInterval=()=>0;
  g.localStorage={getItem:()=>null,setItem(){}};g.location={hash:''};
  if(!g.performance)g.performance=require('perf_hooks').performance;
  (0,eval)(js);
  const r=g.__EP;r.title=title;return r;
};
