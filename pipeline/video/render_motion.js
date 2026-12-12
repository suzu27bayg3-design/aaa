#!/usr/bin/env node
// render_motion.js — スライドのCSSアニメーションを、各文の開始時刻に合わせて再生しながら連番PNGに撮る。
//   dN クラスの付いた要素(enter d1 / d2 …)は、そのスライドの N 文目の開始時刻に出る(N が文の数を超えたら最後の文)。
//   dN の無い動き(fade など)はスライドの先頭から。動きの無いスライドは静止のまま。
//   ごく弱いズームイン(1.00→1+zoom)を CSS transform で掛けるので、文字は毎フレーム描き直され、にじまない。
// 使い方: node render_motion.js --deck <deck.json> --timeline <timeline.json> --durations <durations.json> --out <dir>
//         [--fps 24] [--zoom 0.03] [--pad 4] [--slice i/n] [--ids a,b]
// 出力: <out>/<id>/<フレーム番号 6桁>.png  (フレーム番号は動画全体の通し番号。スライドの前後に pad フレームずつ余分に撮る)
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const R = require('./render_slides.js');

const A = { fps: 24, zoom: 0.03, pad: 4, slice: '0/1' };
for (let i = 2; i < process.argv.length; i += 2) A[process.argv[i].replace(/^--/, '')] = process.argv[i + 1];
A.fps = +A.fps; A.zoom = +A.zoom; A.pad = +A.pad;

(async () => {
  const { projectDir, css } = R.loadDeck(A.deck);
  const tl = JSON.parse(fs.readFileSync(A.timeline, 'utf8'));
  const dur = JSON.parse(fs.readFileSync(A.durations, 'utf8'));
  const [si, sn] = A.slice.split('/').map(Number);
  let slides = tl.slides.map((s, i) => ({ ...s, i }));
  if (A.ids) slides = slides.filter(s => A.ids.split(',').includes(s.id));
  slides = slides.filter(s => s.i % sn === si);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  for (const s of slides) {
    const html = R.inlineImages(fs.readFileSync(path.join(projectDir, 'slides', s.id + '.html'), 'utf8'), path.join(projectDir, 'slides'));
    const doc = `<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>${R.FONT_CSS}</style><style>${css}</style><style>${R.harnessCss(null, true)}</style>
<style>section{transform-origin:50% 50%} body{counter-reset: page ${s.i}}</style></head><body>${html}</body></html>`;
    await page.setContent(doc, { waitUntil: 'load' });
    await page.evaluate(R.standIns);
    await page.evaluate(() => Promise.all([...document.images].map(i => i.decode().catch(() => {}))));
    await page.evaluate(() => document.fonts.ready);
    // 各文の開始(スライド先頭からのミリ秒)
    const sents = (dur[s.id].sentences || []).map(x => (s.speech_start - s.start + x.start) * 1000);
    const n = await page.evaluate((sents) => {
      let cnt = 0;
      for (const a of document.getAnimations()) {
        const el = a.effect && a.effect.target;
        a.pause();
        const m = el && [...el.classList].map(c => /^d(\d+)$/.exec(c)).find(Boolean);
        if (m && sents.length) {
          const k = Math.min(parseInt(m[1], 10), sents.length) - 1;
          a.effect.updateTiming({ delay: sents[k] });
        }
        cnt++;
      }
      return cnt;
    }, sents);
    const len = s.end - s.start;
    const k0 = Math.round(s.start * A.fps), k1 = Math.round(s.end * A.fps);
    const lo = s.i === 0 ? k0 : k0 - A.pad, hi = s.i === tl.slides.length - 1 ? k1 : k1 + A.pad;
    const dir = path.join(A.out, s.id);
    fs.mkdirSync(dir, { recursive: true });
    for (let k = lo; k < hi; k++) {
      const t = k / A.fps - s.start;                       // スライド先頭からの秒(先頭前は負)
      const z = 1 + A.zoom * Math.min(1, Math.max(0, (t + A.pad / A.fps) / (len + 2 * A.pad / A.fps)));
      await page.evaluate(([ms, z]) => {
        for (const a of document.getAnimations()) a.currentTime = Math.max(0, ms);
        document.querySelector('section').style.transform = `scale(${z})`;
      }, [t * 1000, z]);
      await page.screenshot({ path: path.join(dir, String(k).padStart(6, '0') + '.png'), clip: { x: 0, y: 0, width: 1920, height: 1080 } });
    }
    console.log(`[motion] ${s.id}: anim=${n} sentences=${sents.length} frames ${lo}..${hi - 1}`);
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
