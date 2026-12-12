#!/usr/bin/env node
// render_slides.js — スライドデッキ(deck.json + slides/<id>.html + deck.css)を 1920x1080 の PNG に描画する。
//
// 使い方:
//   node render_slides.js --deck <project/deck.json または project ディレクトリ> --out <frames ディレクトリ> [--ids a,b,c]
//                         [--letter-spacing 0] [--report <report.json>]
//
// 標準ブラウザ(Chromium)では描画されない独自要素の簡易スタンドイン:
//   x-shape   : kind ごとに clip-path / border-radius で塗りの形にする(arrow-* は頭が長さの最後の40%)
//   x-connector: 座標つきは親ホスト上に SVG の線+矢じりを重ねる。座標なしは自分の箱の角から角へ線を引く
//   x-icon    : 主要アイコンは簡易SVG、未知の名前は丸印で近似
// フォント: 'Noto Sans JP'(Google Fonts)を、ローカルの 'Noto Sans CJK JP' の別名として定義する。
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

function parseArgs(argv) {
  const a = { letterSpacing: null, ids: null };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i], v = argv[i + 1];
    if (k === '--deck') { a.deck = v; i++; }
    else if (k === '--out') { a.out = v; i++; }
    else if (k === '--ids') { a.ids = v.split(',').filter(Boolean); i++; }
    else if (k === '--letter-spacing') { a.letterSpacing = parseFloat(v); i++; }
    else if (k === '--report') { a.report = v; i++; }
    else if (k === '-h' || k === '--help') { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 12).join('\n')); process.exit(0); }
    else { console.error('unknown arg ' + k); process.exit(2); }
  }
  if (!a.deck || !a.out) { console.error('usage: node render_slides.js --deck <deck.json|project dir> --out <dir>'); process.exit(2); }
  return a;
}

function loadDeck(deckArg) {
  let deckJson = deckArg;
  if (fs.statSync(deckArg).isDirectory()) deckJson = path.join(deckArg, 'deck.json');
  const projectDir = path.dirname(deckJson);
  const rootDir = path.dirname(projectDir); // format.shared は "project/deck.css" のようにデッキのルートからの相対
  const deck = JSON.parse(fs.readFileSync(deckJson, 'utf8'));
  const shared = (deck.format && deck.format.shared) || ['project/deck.css'];
  const css = shared.map(p => {
    const cands = [path.join(rootDir, p), path.join(projectDir, p), path.join(projectDir, path.basename(p))];
    const f = cands.find(c => fs.existsSync(c));
    if (!f) throw new Error('stylesheet not found: ' + p);
    return fs.readFileSync(f, 'utf8');
  }).join('\n');
  return { deck, projectDir, css };
}

// 'Noto Sans JP' / 'Inter' のローカル別名。Noto Sans CJK JP は Regular と Bold のみ入っている環境を想定し、
// 100–599 を Regular、600–900 を Bold に割り当てる(500 = Medium は Regular で描画される)。
const FONT_CSS = `
@font-face { font-family: 'Noto Sans JP'; font-weight: 100 599; src: local('Noto Sans CJK JP'), local('NotoSansCJKjp-Regular'), local('Noto Sans CJK JP Regular'); }
@font-face { font-family: 'Noto Sans JP'; font-weight: 600 900; src: local('Noto Sans CJK JP Bold'), local('NotoSansCJKjp-Bold'); }
@font-face { font-family: 'Inter'; font-weight: 100 499; src: local('Inter Regular'), local('Inter-Regular'), local('Inter'); }
@font-face { font-family: 'Inter'; font-weight: 500 599; src: local('Inter Medium'), local('Inter-Medium'); }
@font-face { font-family: 'Inter'; font-weight: 600 649; src: local('Inter SemiBold'), local('Inter-SemiBold'); }
@font-face { font-family: 'Inter'; font-weight: 650 900; src: local('Inter Bold'), local('Inter-Bold'); }
`;

function harnessCss(letterSpacing, motion) {
  return `
html,body{margin:0;padding:0;background:#000;width:1920px;height:1080px;overflow:hidden}
section{width:1920px;height:1080px;position:relative;overflow:hidden}
section[hidden]{display:flex}
aside{display:none !important}
${motion ? '' : '*,*::before,*::after{animation:none !important;transition:none !important}'}
h1,h2,h3,h4,p,ul,ol{margin:0}
x-shape,x-icon,x-connector{display:block;box-sizing:border-box}
x-shape[kind="ellipse"]{border-radius:50%}
x-shape[kind="diamond"]{clip-path:polygon(50% 0,100% 50%,50% 100%,0 50%)}
x-shape[kind="arrow-right"]{clip-path:polygon(0 30%,60% 30%,60% 0,100% 50%,60% 100%,60% 70%,0 70%)}
x-shape[kind="arrow-left"]{clip-path:polygon(100% 30%,40% 30%,40% 0,0 50%,40% 100%,40% 70%,100% 70%)}
x-shape[kind="arrow-up"]{clip-path:polygon(30% 100%,30% 40%,0 40%,50% 0,100% 40%,70% 40%,70% 100%)}
x-shape[kind="arrow-down"]{clip-path:polygon(30% 0,30% 60%,0 60%,50% 100%,100% 60%,70% 60%,70% 0)}
x-shape[kind="line"]{height:0 !important;border-top:2px solid currentColor;background:none !important}
x-icon{width:48px;height:48px;color:inherit}
x-icon > svg, x-connector > svg{display:block;width:100%;height:100%;overflow:visible}
${letterSpacing !== null && !isNaN(letterSpacing) ? `section *{letter-spacing:${letterSpacing}px}` : ''}
`;
}

// <img src="相対パス"> を data: URI に埋め込む(setContent のページは about:blank なので相対パスが解決できないため)。
// 相対パスはスライドの html(slides/<id>.html)からの相対。data:/http(s): はそのまま。
function inlineImages(html, baseDir) {
  const MIME = { png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', gif: 'image/gif', webp: 'image/webp', svg: 'image/svg+xml' };
  return html.replace(/(<img\b[^>]*?\bsrc=")([^"]+)(")/g, (m, a, src, b) => {
    if (/^(data:|https?:)/i.test(src)) return m;
    const f = path.resolve(baseDir, decodeURI(src));
    if (!fs.existsSync(f)) { console.error('[render] image not found: ' + f); return m; }
    const mime = MIME[path.extname(f).slice(1).toLowerCase()] || 'application/octet-stream';
    return a + 'data:' + mime + ';base64,' + fs.readFileSync(f).toString('base64') + b;
  });
}

// ページ内で実行: 独自要素を SVG に置き換える
function standIns() {
  const NS = 'http://www.w3.org/2000/svg';
  const ICONS = {
    Check: '<path d="M5 13l4 4L19 7"/>',
    CheckCircle: '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l3 3 5-6"/>',
    Warning: '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/>',
    Star: '<path d="M12 3l2.8 5.8 6.2.9-4.5 4.4 1 6.2L12 17.4 6.5 20.3l1-6.2L3 9.7l6.2-.9z"/>',
    Lightbulb: '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.6 1 2.5h6c0-.9.2-1.7 1-2.5A6 6 0 0 0 12 3z"/>',
    Lightning: '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    Chart: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    Search: '<circle cx="11" cy="11" r="7"/><path d="M16.5 16.5L21 21"/>',
    Clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    Globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
    Users: '<circle cx="9" cy="8" r="3.5"/><path d="M2 20c0-4 3-6 7-6s7 2 7 6"/><circle cx="17" cy="9" r="2.5"/><path d="M17 14c3 0 5 2 5 5"/>',
    Lock: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    Key: '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M17 6l3 3"/>',
    Home: '<path d="M3 11l9-8 9 8M5 9v12h14V9"/>',
    Database: '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    Play: '<path d="M7 4l13 8-13 8z"/>',
    Settings: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>',
    Activity: '<path d="M2 12h4l3-8 6 16 3-8h4"/>',
    Cloud: '<path d="M7 19h11a4 4 0 0 0 0-8 6 6 0 0 0-11.5-1.5A4.5 4.5 0 0 0 7 19z"/>',
    Link: '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    Verified: '<path d="M12 2l3 2.5 4-.5.5 4L22 12l-2.5 3.5-.5 4-4-.5L12 22l-3-2.5-4 .5-.5-4L2 12l2.5-3.5.5-4 4 .5z"/><path d="M8 12l3 3 5-6"/>',
  };
  for (const ic of document.querySelectorAll('x-icon')) {
    const name = ic.getAttribute('name') || '';
    const body = ICONS[name] || '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3" fill="currentColor"/>';
    ic.innerHTML = `<svg xmlns="${NS}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${body}</svg>`;
  }

  const num = (v, ref) => {
    if (v == null) return null;
    v = String(v).trim();
    if (v.endsWith('%')) return parseFloat(v) / 100 * ref;
    return parseFloat(v);
  };
  function headPath(x, y, ang, sz, filled) {
    const a1 = ang + Math.PI * 0.82, a2 = ang - Math.PI * 0.82;
    const p1 = [x + sz * Math.cos(a1), y + sz * Math.sin(a1)], p2 = [x + sz * Math.cos(a2), y + sz * Math.sin(a2)];
    return filled
      ? `<path d="M${p1[0]} ${p1[1]} L${x} ${y} L${p2[0]} ${p2[1]} Z" fill="currentColor" stroke="none"/>`
      : `<path d="M${p1[0]} ${p1[1]} L${x} ${y} L${p2[0]} ${p2[1]}" fill="none"/>`;
  }
  function drawConnector(pts, cs, el) {
    const w = parseFloat(cs.borderTopWidth) || 2;
    const style = cs.borderTopStyle;
    const dash = style === 'dashed' ? `stroke-dasharray="${w * 3} ${w * 2}"` : style === 'dotted' ? `stroke-dasharray="${w} ${w * 1.5}" stroke-linecap="round"` : '';
    const head = el.getAttribute('head') || 'end';
    let hs = el.getAttribute('head-start') || (head === 'both' ? 'filled' : 'none');
    let he = el.getAttribute('head-end') || (head === 'end' || head === 'both' ? 'filled' : 'none');
    const d = 'M' + pts.map(p => p.join(' ')).join(' L');
    const sz = Math.max(12, w * 4);
    let s = `<path d="${d}" fill="none" ${dash}/>`;
    const n = pts.length;
    if (he !== 'none') { const [a, b] = [pts[n - 2], pts[n - 1]]; s += headPath(b[0], b[1], Math.atan2(b[1] - a[1], b[0] - a[0]), sz, he === 'filled'); }
    if (hs !== 'none') { const [a, b] = [pts[1], pts[0]]; s += headPath(b[0], b[1], Math.atan2(b[1] - a[1], b[0] - a[0]), sz, hs === 'filled'); }
    return { svg: s, w };
  }
  function route(x1, y1, x2, y2, r) {
    if (r === 'hv') return [[x1, y1], [x2, y1], [x2, y2]];
    if (r === 'vh') return [[x1, y1], [x1, y2], [x2, y2]];
    if (r === 'elbow') { const mx = (x1 + x2) / 2; return [[x1, y1], [mx, y1], [mx, y2], [x2, y2]]; }
    return [[x1, y1], [x2, y2]];
  }
  for (const el of [...document.querySelectorAll('x-connector')]) {
    const cs = getComputedStyle(el);
    const color = cs.color;
    const has = ['x1', 'y1', 'x2', 'y2'].every(k => el.hasAttribute(k));
    if (has) {
      // ホスト: position が static でない最も近い祖先 div、なければ section
      let host = el.parentElement;
      while (host && host.tagName !== 'SECTION' && getComputedStyle(host).position === 'static') host = host.parentElement;
      const hr = host.getBoundingClientRect();
      const x1 = num(el.getAttribute('x1'), hr.width), y1 = num(el.getAttribute('y1'), hr.height);
      const x2 = num(el.getAttribute('x2'), hr.width), y2 = num(el.getAttribute('y2'), hr.height);
      const { svg, w } = drawConnector(route(x1, y1, x2, y2, el.getAttribute('route') || 'straight'), cs, el);
      const box = document.createElementNS(NS, 'svg');
      box.setAttribute('width', hr.width); box.setAttribute('height', hr.height);
      box.setAttribute('style', `position:absolute;left:0;top:0;overflow:visible;pointer-events:none;color:${color}`);
      box.innerHTML = `<g stroke="currentColor" stroke-width="${w}" stroke-linejoin="round">${svg}</g>`;
      el.replaceWith(box);
    } else {
      const r = el.getBoundingClientRect();
      const W = r.width || 96, H = r.height || 0;
      const from = el.getAttribute('from') || 'tl';
      const c = { tl: [0, 0, W, H], tr: [W, 0, 0, H], bl: [0, H, W, 0], br: [W, H, 0, 0] }[from] || [0, 0, W, H];
      let [x1, y1, x2, y2] = c;
      if (H < 2) { y1 = y2 = H / 2; }
      const { svg, w } = drawConnector([[x1, y1], [x2, y2]], cs, el);
      el.style.border = 'none';
      if (H < 2) el.style.height = Math.max(24, w * 6) + 'px', y1 = y2 = Math.max(24, w * 6) / 2;
      const { svg: svg2 } = drawConnector([[x1, y1], [x2, y2]], cs, el);
      el.innerHTML = `<svg xmlns="${NS}" style="color:${color}"><g stroke="currentColor" stroke-width="${w}">${svg2}</g></svg>`;
    }
  }
}

// ページ内で実行: はみ出し・重なりの簡易検査
function inspect() {
  const sec = document.querySelector('section');
  const res = { overflowRight: [], overflowBottom: [], pastBox: [], clipped: [] };
  const walker = document.createTreeWalker(sec, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    if (!n.textContent.trim()) continue;
    const el = n.parentElement;
    if (el.closest('aside') || el.closest('svg')) continue;
    const txt = n.textContent.trim().slice(0, 24);
    const range = document.createRange(); range.selectNodeContents(n);
    const rects = [...range.getClientRects()];
    const block = el.closest('p,h1,h2,h3,li,td,th,div');
    const br = block ? block.getBoundingClientRect() : null;
    for (const r of rects) {
      if (r.right > 1920 - 64) res.overflowRight.push([txt, Math.round(r.right)]);
      if (r.bottom > 1080 - 32) res.overflowBottom.push([txt, Math.round(r.bottom)]);
      if (br && (r.right > br.right + 2 || r.left < br.left - 2)) res.pastBox.push([txt, Math.round(r.left), Math.round(r.right), Math.round(br.left), Math.round(br.right)]);
    }
    // nowrap で親の箱から出ているもの
    if (el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).overflow === 'hidden') res.clipped.push(txt);
  }
  return res;
}

async function main() {
  const args = parseArgs(process.argv);
  const { deck, projectDir, css } = loadDeck(args.deck);
  fs.mkdirSync(args.out, { recursive: true });
  const order = deck.order;
  const ids = args.ids || order;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  const report = {};
  // ページ番号: hidden のスライドは数えない
  const visibleIndex = {};
  let k = 0;
  for (const id of order) {
    const html = fs.readFileSync(path.join(projectDir, 'slides', id + '.html'), 'utf8');
    const hidden = /<section\b[^>]*\shidden(\s|>|=)/.test(html.split('>')[0] + '>');
    visibleIndex[id] = k; if (!hidden) k++;
  }
  for (const id of ids) {
    const html = inlineImages(fs.readFileSync(path.join(projectDir, 'slides', id + '.html'), 'utf8'), path.join(projectDir, 'slides'));
    const doc =`<!doctype html><html lang="ja"><head><meta charset="utf-8">
<style>${FONT_CSS}</style><style>${css}</style><style>${harnessCss(args.letterSpacing)}</style>
<style>body{counter-reset: page ${visibleIndex[id]}}</style></head><body>${html}</body></html>`;
    await page.setContent(doc, { waitUntil: 'load' });
    await page.evaluate(standIns);
    await page.evaluate(() => Promise.all([...document.images].map(i => i.decode().catch(() => {}))));
    await page.evaluate(() => document.fonts.ready);
    const fonts = await page.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight));
    report[id] = await page.evaluate(inspect);
    report[id].fonts = [...new Set(fonts)];
    await page.screenshot({ path: path.join(args.out, id + '.png'), clip: { x: 0, y: 0, width: 1920, height: 1080 } });
    const r = report[id];
    const issues = [];
    if (r.overflowRight.length) issues.push('RIGHT ' + JSON.stringify(r.overflowRight));
    if (r.overflowBottom.length) issues.push('BOTTOM ' + JSON.stringify(r.overflowBottom));
    if (r.pastBox.length) issues.push('PASTBOX ' + JSON.stringify(r.pastBox));
    console.log(`[render] ${id}.png${issues.length ? '  ' + issues.join(' | ') : ''}`);
  }
  await browser.close();
  fs.writeFileSync(args.report || path.join(args.out, 'render_report.json'), JSON.stringify(report, null, 1));
}

module.exports = { loadDeck, FONT_CSS, harnessCss, inlineImages, standIns };
if (require.main === module) main().catch(e => { console.error(e); process.exit(1); });
