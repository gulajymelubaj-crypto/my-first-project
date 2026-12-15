// Renders overlay.html to transparent PNG frames: node render_overlay.js [t1,t2,...]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const plan = JSON.parse(fs.readFileSync(path.join(__dirname, 'work/plan.json')));
const FPS = 30, OUT = path.join(__dirname, 'work/ov');
fs.mkdirSync(OUT, { recursive: true });

(async () => {
  const browser = await chromium.launch();
  const only = process.argv[2] ? process.argv[2].split(',').map(Number) : null;
  const n = Math.ceil(plan.dur * FPS);
  const frames = only ? only.map(t => Math.round(t * FPS)) : [...Array(n).keys()];
  const W = only ? 1 : 4;
  const chunks = [...Array(W)].map((_, w) => frames.filter((_, i) => i % W === w));
  await Promise.all(chunks.map(async list => {
    const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
    await page.goto('file://' + path.join(__dirname, 'overlay.html'));
    await page.evaluate(p => init(p), plan);
    for (const f of list) {
      await page.evaluate(t => render(t), f / FPS);
      await page.screenshot({ path: path.join(OUT, `${String(f).padStart(5, '0')}.png`), omitBackground: true });
    }
    await page.close();
  }));
  await browser.close();
  console.log('frames', frames.length);
})();
