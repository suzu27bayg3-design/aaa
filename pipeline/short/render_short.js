// render_short.js — scenes_*.json の各場面を 1080×1920(縦型)のPNGに描画する(Playwright / chromium)。
// 使い方: node render_short.js <scenes.json> <出力ディレクトリ>   → <out>/<id>.png
// 画面構成(上から): 銘柄チップ → 免責(常時表示) → 見出し → 図(棒グラフ/絵/表) → 字幕(ナレーションの文) → 出典
// 字幕と重要な文字は、ショートの操作ボタンに隠れにくい位置(下部 約300px と右端を避ける)に置く。
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');

const CSS = `
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1920px;overflow:hidden;background:#111B2E;color:#F4F2ED;position:relative;
  font-family:'Noto Sans CJK JP','Noto Sans JP',sans-serif}
.glow{position:absolute;left:-200px;top:-260px;width:900px;height:900px;border-radius:50%;
  background:radial-gradient(circle,rgba(242,169,59,.22),rgba(242,169,59,0) 68%)}
.chip{position:absolute;left:60px;top:70px;background:#F2A93B;color:#111B2E;font-weight:700;font-size:44px;padding:8px 26px;border-radius:14px}
.disc{position:absolute;left:62px;top:150px;font-size:34px;color:#C9D1DE}
.headline{position:absolute;left:60px;top:230px;width:900px;font-size:84px;font-weight:700;line-height:1.2}
.sub{position:absolute;left:62px;top:430px;width:900px;font-size:38px;color:#B7C0CF}
.vis{position:absolute;left:0;top:500px;width:1080px;height:700px}
.caption{position:absolute;left:50px;top:1240px;width:900px;min-height:300px;background:#1B2A44;border:3px solid #34476A;
  border-radius:28px;padding:32px 36px;font-size:58px;font-weight:700;line-height:1.38;display:flex;align-items:center;line-break:strict;text-wrap:balance}
.src{position:absolute;left:62px;top:1580px;width:880px;font-size:30px;color:#9AA7BC;line-height:1.35}
.bar{position:absolute;width:300px;border-radius:14px 14px 0 0}
.val{position:absolute;width:420px;text-align:center;font-size:62px;font-weight:700;white-space:nowrap}
.yr{position:absolute;width:420px;text-align:center;font-size:36px;color:#D5DBE6;white-space:nowrap}
.base{position:absolute;left:60px;width:960px;height:5px;background:#8EA0BE}
.pill{position:absolute;left:0;width:1080px;text-align:center;top:0}
.pill span{display:inline-block;font-size:76px;font-weight:700;color:#111B2E;padding:6px 38px;border-radius:18px}
.hrow{position:absolute;left:60px;width:960px}
.hrow .l{font-size:40px;font-weight:700;color:#D5DBE6}
.hrow .b{height:54px;border-radius:10px;margin-top:6px;display:inline-block;vertical-align:middle}
.hrow .t{font-size:52px;font-weight:700;margin-left:20px;vertical-align:middle;white-space:nowrap}
.note{position:absolute;left:62px;width:900px;font-size:30px;color:#B7C0CF}
.card{position:absolute;left:60px;width:960px;background:#1B2A44;border:3px solid #34476A;border-radius:28px;padding:40px}
.img{position:absolute;border-radius:24px}
`;

function frame(meta, sc) {
  const d = sc.data || {};
  let vis = '';
  if (sc.template === 'image') {
    const left = Math.round((1080 - d.w) / 2), top = Math.round((700 - d.h) / 2);
    vis = `<img class="img" style="left:${left}px;top:${top}px;width:${d.w}px;height:${d.h}px" src="${d.src}" alt="">`;
  } else if (sc.template === 'bars2') {
    const base = 600, max = Math.max(...d.values), scale = 400 / max;      // 棒の高さ = 値 × scale(0 起点・同じ基準線)
    const xs = [100, 500];                                                   // 棒の左端(幅300)
    vis += `<div class="pill"><span style="background:${d.deltaColor}">${d.delta}</span></div>`;
    vis += `<div class="base" style="top:${base}px"></div>`;
    d.values.forEach((v, i) => {
      const h = Math.round(v * scale), x = xs[i];
      vis += `<div class="bar" style="left:${x}px;top:${base - h}px;height:${h}px;background:${d.colors[i]}"></div>`;
      vis += `<div class="val" style="left:${x - 60}px;top:${base - h - 84}px">${d.texts[i]}</div>`;
      vis += `<div class="yr" style="left:${x - 60}px;top:${base + 22}px">${d.labels[i]}</div>`;
    });
    if (d.note) vis += `<div class="note" style="top:${base + 70}px;left:60px;width:960px;font-size:28px;white-space:nowrap">${d.note}</div>`;
  } else if (sc.template === 'hbars') {
    const max = Math.max(...d.rows.map(r => r.value)), scale = 560 / max;
    d.rows.forEach((r, i) => {
      const top = 10 + i * 140, w = Math.round(r.value * scale);
      vis += `<div class="hrow" style="top:${top}px"><div class="l">${r.label}</div>` +
             `<span class="b" style="width:${w}px;background:#F2A93B"></span><span class="t">${r.text}</span></div>`;
    });
    vis += `<div class="note" style="top:590px">${d.note}</div>`;
  } else if (sc.template === 'text') {
    vis = `<div class="card" style="top:60px;text-align:center"><div style="font-size:58px;font-weight:700;line-height:1.5;white-space:nowrap">` +
          d.lines.join('<br>') + `</div><div style="font-size:34px;color:#B7C0CF;margin-top:28px;line-height:1.4">${d.small}</div></div>`;
  }
  return `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head><body>
<div class="glow"></div>
<div class="chip">${meta.channel_chip}</div><div class="disc">${meta.disclaimer}</div>
<div class="headline">${sc.headline}</div>${sc.sub ? `<div class="sub">${sc.sub}</div>` : ''}
<div class="vis">${vis}</div>
<div class="caption"><span>${sc.narration}</span></div>
<div class="src">${meta.source_note}</div>
</body></html>`;
}

(async () => {
  const [scenesPath, outDir] = process.argv.slice(2);
  if (!scenesPath || !outDir) { console.error('usage: node render_short.js <scenes.json> <outdir>'); process.exit(2); }
  const meta = JSON.parse(fs.readFileSync(scenesPath, 'utf8'));
  const base = path.dirname(path.resolve(scenesPath));
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  for (const sc of meta.scenes) {
    const html = frame(meta, sc);
    const tmp = path.join(base, `.tmp_${sc.id}.html`);      // 相対パス(画像)を解決するため、シーンファイルと同じ場所に一時保存
    fs.writeFileSync(tmp, html);
    await page.goto('file://' + tmp);
    await page.waitForTimeout(250);
    const out = path.join(outDir, `${sc.id}.png`);
    await page.screenshot({ path: out });
    fs.unlinkSync(tmp);
    console.log('[render]', out);
  }
  await browser.close();
})();
