import { createRequire } from 'module'; import fs from 'fs'; const { chromium } = createRequire(import.meta.url)('playwright');
const [w, h, list] = [+process.argv[2], +process.argv[3], (process.argv[4] || 'a,b,c,d,e').split(',')];
const b = await chromium.launch({ headless: false, args: ['--enable-unsafe-webgpu','--enable-features=Vulkan','--use-vulkan=swiftshader','--use-webgpu-adapter=swiftshader','--disable-vulkan-surface'] });
const lib = fs.readFileSync(new URL('../../../vendor/shaders.js', import.meta.url));
for (const v of list) {
  const ctx = await b.newContext({ viewport: { width: w, height: h } });
  await ctx.route('https://cdn.jsdelivr.net/**', r => r.fulfill({ body: lib, contentType: 'text/javascript' }));
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 160)); });
  await p.goto(`http://localhost:8765/retro/wip/scelta/#${v}`);
  try { await p.waitForSelector('.hero__holo.is-live', { timeout: 40000 }); } catch { errs.push('not live'); }
  await p.waitForTimeout(4000);
  await p.screenshot({ path: `pk-${v}-${w}-1.png` }); await p.waitForTimeout(2500); await p.screenshot({ path: `pk-${v}-${w}-2.png` });
  console.log(v, JSON.stringify({ errs, diag: await p.textContent('.pick__d') }));
  await ctx.close();
}
await b.close();
