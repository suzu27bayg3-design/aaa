const { chromium } = require('playwright');
const fs = require('fs');
// 使い方: node render_check.js [id ...]   (引数なしで deck.json の order の全スライド)
// 出力: check/shots/<id>.png(1920x1080)、check/report.json、標準出力に はみ出し・24px未満・箱からのはみ出し
const path = require('path');
const P = path.join(__dirname, 'project');
const OUT = path.join(__dirname, 'check');
fs.mkdirSync(OUT + '/shots', { recursive: true });
// 'Noto Sans JP' / 'Inter' をローカルの Noto Sans CJK JP / Inter に割り当てる(pipeline/video/render_slides.js と同じ)
const FONT_CSS = `
@font-face { font-family: 'Noto Sans JP'; font-weight: 100 599; src: local('Noto Sans CJK JP'), local('NotoSansCJKjp-Regular'), local('Noto Sans CJK JP Regular'); }
@font-face { font-family: 'Noto Sans JP'; font-weight: 600 900; src: local('Noto Sans CJK JP Bold'), local('NotoSansCJKjp-Bold'); }
@font-face { font-family: 'Inter'; font-weight: 100 499; src: local('Inter Regular'), local('Inter-Regular'), local('Inter'); }
@font-face { font-family: 'Inter'; font-weight: 500 599; src: local('Inter Medium'), local('Inter-Medium'); }
@font-face { font-family: 'Inter'; font-weight: 600 649; src: local('Inter SemiBold'), local('Inter-SemiBold'); }
@font-face { font-family: 'Inter'; font-weight: 650 900; src: local('Inter Bold'), local('Inter-Bold'); }
`;
const css = fs.readFileSync(P + '/deck.css', 'utf8');
const order = JSON.parse(fs.readFileSync(P + '/deck.json', 'utf8')).order;
const only = process.argv.slice(2);
const harness = `
html,body{margin:0;padding:0;background:#888}
section{width:1920px;height:1080px;position:relative;overflow:hidden}
section[hidden]{display:flex}
aside{display:none}
*{animation:none !important}
x-shape{display:block}
x-shape[kind="arrow-right"]{clip-path:polygon(0 30%,60% 30%,60% 0,100% 50%,60% 100%,60% 70%,0 70%)}
x-icon,x-connector{display:block}
h1,h2,h3,p,ul{margin:0}
`;
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  const report = {};
  const list = only.length ? only : order;
  for (let i = 0; i < list.length; i++) {
    const id = list[i];
    // <img src="相対パス">(slides/<id>.html からの相対)を data: URI に埋め込む(render_slides.js と同じ)
    const html = fs.readFileSync(`${P}/slides/${id}.html`, 'utf8').replace(/(<img\b[^>]*?\bsrc=")([^"]+)(")/g, (m, a, src, b) => {
      if (/^(data:|https?:)/i.test(src)) return m;
      const f = path.resolve(`${P}/slides`, decodeURI(src));
      if (!fs.existsSync(f)) { console.error('image not found: ' + f); return m; }
      const ext = path.extname(f).slice(1).toLowerCase();
      return a + 'data:' + (ext === 'jpg' || ext === 'jpeg' ? 'image/jpeg' : 'image/' + ext) + ';base64,' + fs.readFileSync(f).toString('base64') + b;
    });
    const idx = order.indexOf(id);
    // counter: set page counter so page number equals position
    const pre = `<style>body{counter-reset: page ${idx}}</style>`;
    await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${FONT_CSS}</style><style>${css}</style><style>${harness}</style>${pre}</head><body>${html}</body></html>`);
    await page.evaluate(() => Promise.all([...document.images].map(i => i.decode().catch(() => {}))));
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: `${OUT}/shots/${id}.png` });
    report[id] = await page.evaluate(() => {
      const sec = document.querySelector('section');
      const res = { overflowRight: [], overflowBottom: [], smallFont: [], textPastBox: [], title: null, contentBottom: 0, gaps: [] };
      const t = sec.querySelector('.title, .head');
      const tt = sec.querySelector('.title');
      if (tt) { const r = tt.getBoundingClientRect(); res.title = [Math.round(r.top), Math.round(r.bottom)]; }
      const walker = document.createTreeWalker(sec, NodeFilter.SHOW_TEXT);
      let n;
      while ((n = walker.nextNode())) {
        if (!n.textContent.trim()) continue;
        const el = n.parentElement;
        if (el.closest('aside')) continue;
        const cs = getComputedStyle(el);
        const fs = parseFloat(cs.fontSize);
        const txt = n.textContent.trim().slice(0, 30);
        if (fs < 24) res.smallFont.push([txt, fs]);
        const range = document.createRange(); range.selectNodeContents(n);
        const rects = [...range.getClientRects()];
        const isFooter = !!el.closest('.footer');
        for (const r of rects) {
          if (r.right > 1792.5) res.overflowRight.push([txt, Math.round(r.right)]);
          if (!isFooter && r.bottom > 920.5) res.overflowBottom.push([txt, Math.round(r.bottom)]);
          if (!isFooter) res.contentBottom = Math.max(res.contentBottom, Math.round(r.bottom));
        }
        // text past its own block box
        const block = el.closest('p,h1,h2,h3,li,td,th,div');
        if (!block) continue; const br = block.getBoundingClientRect();
        for (const r of rects) {
          if (r.right > br.right + 1 || r.left < br.left - 1) res.textPastBox.push([txt, Math.round(r.left), Math.round(r.right), Math.round(br.left), Math.round(br.right)]);
        }
      }
      // non-text elements bottoms/right
      for (const el of sec.querySelectorAll('div,svg,x-shape,table,hr,img')) {
        const r = el.getBoundingClientRect();
        if (r.width === 0) continue;
        if (r.right > 1792.5 && !el.matches('svg') ) res.overflowRight.push(['<' + el.tagName + ' ' + el.className + '>', Math.round(r.right)]);
        if (el.matches('svg') && r.right > 1792.5) res.overflowRight.push(['<svg>', Math.round(r.right)]);
        if (r.bottom > 920.5 && !el.closest('.footer')) res.overflowBottom.push(['<' + el.tagName + ' ' + (el.className.baseVal ?? el.className) + '>', Math.round(r.bottom)]);
        const painted = el.matches('.card,.card-ink,.tile,.step,.step-hl,.chart,table,hr,x-shape,.bar,.bar-up,.bar-down,.bar-focus,.track,.chip,img') || (el.matches('svg') && !el.closest('.chart') && !sec.classList.contains('s-dark'));
        if (painted && !el.closest('.footer')) res.contentBottom = Math.max(res.contentBottom, Math.round(r.bottom));
        if (el.matches('.body,.row,.col,.grid-2,.grid-3,.grid-4') && el.scrollHeight > el.clientHeight + 1) res.overflowBottom.push(['scroll '+el.className, el.scrollHeight - el.clientHeight]);
      }
      const body = sec.querySelector('.body');
      if (body) {
        const kids = [...body.children].filter(k => k.tagName !== 'ASIDE');
        for (let i = 1; i < kids.length; i++) {
          const a = kids[i - 1].getBoundingClientRect(), b = kids[i].getBoundingClientRect();
          res.gaps.push(Math.round(b.top - a.bottom));
        }
        const br = body.getBoundingClientRect();
        res.body = [Math.round(br.top), Math.round(br.bottom)];
      }
      return res;
    });
  }
  await browser.close();
  fs.writeFileSync(`${OUT}/report${only.length ? '-partial' : ''}.json`, JSON.stringify(report, null, 1));
  for (const [id, r] of Object.entries(report)) {
    const issues = [];
    if (r.overflowRight.length) issues.push('RIGHT ' + JSON.stringify(r.overflowRight));
    if (r.overflowBottom.length) issues.push('BOTTOM ' + JSON.stringify(r.overflowBottom));
    if (r.smallFont.length) issues.push('SMALL ' + JSON.stringify(r.smallFont));
    if (r.textPastBox.length) issues.push('PASTBOX ' + JSON.stringify(r.textPastBox));
    console.log(id, 'title', JSON.stringify(r.title), 'bottom', r.contentBottom, 'gaps', JSON.stringify(r.gaps), issues.join(' | '));
  }
})();
