import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
const b = await chromium.launch();
for (const [w, h] of [[1440, 900], [390, 844], [768, 1024], [1280, 720]]) {
  const p = await (await b.newContext({ viewport: { width: w, height: h } })).newPage();
  await p.goto('http://localhost:8765/retro/'); await p.waitForTimeout(3500);
  const r = await p.evaluate(() => {
    const hero = document.querySelector('.hero').getBoundingClientRect(), scene = document.querySelector('[data-scene]'), d = scene.getBoundingClientRect();
    const reach = 0.55 * Math.hypot(d.width, d.height); const used = new Set([...scene.querySelectorAll('[data-route]')].map(e => e.dataset.route));
    const texts = ['.stagecap', '.hud', '.lede', 'h1', '.hero__kicker'].map(s => [s, document.querySelector(s)?.getBoundingClientRect()]).filter(([, b]) => b && b.height);
    let worst = []; 
    for (const el of scene.querySelectorAll('.tile[data-tile]')) {
      const t = el.getBoundingClientRect(); const cx = t.left + t.width / 2, cy = t.top + t.height / 2;
      for (const [s, b] of texts) {
        const dx = Math.max(b.left - cx, 0, cx - b.right), dy = Math.max(b.top - cy, 0, cy - b.bottom); const dist = Math.hypot(dx, dy) - 0.12 * hero.height; // band half-width
        if (dist >= reach) continue;
        const k = 1 - Math.sqrt(1 - Math.max(dist, 0) / reach); worst.push([s, el.dataset.tile, +(0.45 * (1 - k)).toFixed(2)]);
      }
    }
    worst.sort((a, b) => b[2] - a[2]); return { reach: Math.round(reach), heroH: Math.round(hero.height), worst: worst.slice(0, 6) };
  });
  console.log(w, h, JSON.stringify(r));
}
await b.close();
