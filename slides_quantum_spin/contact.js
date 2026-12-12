// コンタクトシート: check/shots/<id>.png を並べて1枚にする。
// 使い方: node contact.js                → contact_sheet.png(全スライド、4列、各480x270)
//         node contact.js --out x.png --cols 2 --w 960 id1 id2 ...   (一部を大きめに並べて目視する)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const args = process.argv.slice(2);
let out = path.join(__dirname, 'contact_sheet.png'), cols = 4, w = 480; const ids = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--out') out = args[++i]; else if (args[i] === '--cols') cols = +args[++i]; else if (args[i] === '--w') w = +args[++i]; else ids.push(args[i]);
}
const order = JSON.parse(fs.readFileSync(path.join(__dirname, 'project/deck.json'), 'utf8')).order;
const list = ids.length ? ids : order;
const h = Math.round(w * 9 / 16);
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: cols * (w + 8) + 8, height: 600 } });
  const cells = list.map(id => `<div class=c><img src="data:image/png;base64,${fs.readFileSync(path.join(__dirname, 'check/shots', id + '.png')).toString('base64')}"><div class=l>${order.indexOf(id) + 1} ${id}</div></div>`).join('');
  await p.setContent(`<style>body{margin:0;background:#333;font:20px sans-serif;color:#fff}.g{display:grid;grid-template-columns:repeat(${cols},${w}px);gap:8px;padding:8px}.c img{width:${w}px;height:${h}px;display:block}.l{height:24px}</style><div class=g>${cells}</div>`);
  await p.screenshot({ path: out, fullPage: true });
  await b.close();
  console.log('wrote', out);
})();
