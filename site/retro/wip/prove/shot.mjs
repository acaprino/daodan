import assert from 'node:assert/strict';
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2];
const b = await chromium.launch(process.platform === 'win32' ? { channel: 'chrome' } : {});
for (const [name, w, h, opts] of [['d', 1440, 900, {}], ['m', 390, 844, { deviceScaleFactor: 2 }], ['nojs', 1280, 800, { javaScriptEnabled: false }], ['red', 1440, 900, { reducedMotion: 'reduce' }]]) {
  const c = await b.newContext({ viewport: { width: w, height: h }, ...opts });
  const p = await c.newPage();
  const errs = []; p.on('console', (m) => m.type() === 'error' && errs.push(m.text())); p.on('pageerror', (e) => errs.push(String(e))); p.on('requestfailed', (r) => errs.push('REQ ' + r.url()));
  await p.goto('http://127.0.0.1:8765/retro/'); await p.waitForTimeout(2600);
  await p.screenshot({ path: `${out}/${name}-first.png` });
  await p.screenshot({ path: `${out}/${name}-full.png`, fullPage: true });
  assert.deepEqual(errs, [], name);
  // Check intermediate widths without restarting the GPU for every resize.
  const sizes = name === 'nojs' ? [[320,640], [360,800], [412,920], [480,915], [768,1024], [800,1000], [1024,768],
    [1100,850], [1200,650], [1200,1024], [1280,720], [1366,768], [1536,864], [1920,1080], [1920,1200]] : [];
  for (const [width, height] of [[w,h], ...sizes]) {
    await p.setViewportSize({ width, height });
    await p.evaluate(() => document.fonts.ready);
    const fits = await p.evaluate(() => {
      const scene = document.querySelector('.scene').getBoundingClientRect();
      const lines = [...document.querySelectorAll('h1 .line__in')];
      return document.documentElement.scrollWidth <= innerWidth && lines.length === 2 && lines.every(el => {
        const line = el.getBoundingClientRect();
        return line.height <= Math.ceil(parseFloat(getComputedStyle(el).lineHeight)) &&
          (line.top >= scene.bottom || line.right <= scene.left);
      });
    });
    assert.ok(fits, `${name} ${width}x${height}: keep two lines clear of the drawing without horizontal overflow`);
    const checksFit = await p.locator('#risks').evaluate(section => {
      const rows = [...section.querySelectorAll('dl > div')];
      return rows.length > 0 && rows.every(row => row.scrollWidth <= row.clientWidth);
    });
    assert.ok(checksFit, `${name} ${width}x${height}: review questions must fit their column`);
  }
  console.log(name, sizes.length + 1, 'layouts checked');
  await c.close();
}
await b.close();
