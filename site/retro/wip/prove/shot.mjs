import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2];
const b = await chromium.launch();
for (const [name, w, h, opts] of [['d', 1440, 900, {}], ['m', 390, 844, { deviceScaleFactor: 2 }], ['nojs', 1280, 800, { javaScriptEnabled: false }], ['red', 1440, 900, { reducedMotion: 'reduce' }]]) {
  const c = await b.newContext({ viewport: { width: w, height: h }, ...opts });
  const p = await c.newPage();
  const errs = []; p.on('console', (m) => m.type() === 'error' && errs.push(m.text())); p.on('pageerror', (e) => errs.push(String(e))); p.on('requestfailed', (r) => errs.push('REQ ' + r.url()));
  await p.goto('http://127.0.0.1:8765/retro/'); await p.waitForTimeout(2600);
  await p.screenshot({ path: `${out}/${name}-first.png` });
  await p.screenshot({ path: `${out}/${name}-full.png`, fullPage: true });
  console.log(name, 'errors', errs.length, errs.slice(0, 3), 'sideways', await p.evaluate(() => document.documentElement.scrollWidth - innerWidth));
  await c.close();
}
await b.close();
