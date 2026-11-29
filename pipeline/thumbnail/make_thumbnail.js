// make_thumbnail.js — thumb_*.html を 1280×720 の PNG に書き出す(Playwright / chromium)。
// 使い方: node make_thumbnail.js [a b c]   出力: out/thumb_<x>.png (YouTube の上限 2MB 以下を確認して表示)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const names = process.argv.slice(2).length ? process.argv.slice(2) : ['a', 'b', 'c'];
  fs.mkdirSync(path.join(__dirname, 'out'), { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  for (const n of names) {
    await page.goto('file://' + path.join(__dirname, `thumb_${n}.html`));
    await page.waitForTimeout(300);
    const out = path.join(__dirname, 'out', `thumb_${n}.png`);
    await page.screenshot({ path: out });
    console.log(out, (fs.statSync(out).size / 1024).toFixed(0) + 'KB');
  }
  await browser.close();
})();
