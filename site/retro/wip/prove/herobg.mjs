import assert from 'node:assert/strict';
import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
const [out, w, h, mode] = [process.argv[2], +process.argv[3], +process.argv[4], process.argv[5] || 'motion'];
const gpu = mode !== 'nogpu';
const b = await chromium.launch(process.platform === 'win32' ? { channel: 'chrome' } : { headless: !gpu, args: gpu ? ['--enable-unsafe-webgpu','--enable-features=Vulkan','--use-vulkan=swiftshader','--use-webgpu-adapter=swiftshader','--disable-vulkan-surface'] : [] });
const ctx = await b.newContext({ viewport: { width: w, height: h }, reducedMotion: mode === 'reduce' ? 'reduce' : 'no-preference', deviceScaleFactor: 1 });
const p = await ctx.newPage();
if (!gpu) await p.addInitScript(() => Object.defineProperty(navigator, 'gpu', { value: undefined }));
const reqs = []; p.on('request', r => reqs.push(r.url()));
const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.type() + ': ' + m.text().slice(0, 200)); });
await p.goto('http://localhost:8765/retro/', { waitUntil: 'load' });
const still = await p.evaluate(() => document.querySelector('.hero__holo img')?.naturalWidth);
assert.ok(still, 'The opening frame must be visible before the animation loads');
const checkBackground = async () => {
  const images = await p.locator('.topbar, .field').evaluateAll(elements => elements.map(el => getComputedStyle(el).backgroundImage));
  assert.ok(images.length && images.every(image => image === 'none'), 'The blue areas must start and stay free of vertical lines');
};
await checkBackground();
const t0 = Date.now();
for (const t of (process.argv[6] || '6000').split(',').map(Number)) {
  await p.waitForTimeout(Math.max(0, t - (Date.now() - t0)));
  await p.screenshot({ path: `${out}-${t}.png` });
  await checkBackground();
  console.log(t, JSON.stringify(await p.evaluate(() => ({ heroLive: !!document.querySelector('.hero__holo.is-live'), face: !!document.querySelector('.holo.is-live'), op: document.querySelector('.hero__gl') && getComputedStyle(document.querySelector('.hero__gl')).opacity }))));
}
await p.evaluate(() => document.querySelector('[data-seal]').scrollIntoView({ block: 'center' }));
await p.waitForTimeout(5000);
await p.locator('.band__mark').screenshot({ path: `${out}-seal.png` });
console.log(JSON.stringify({ shaderReqs: reqs.filter(u => /shaders/.test(u)).length, external: reqs.filter(u => !u.startsWith('http://localhost')), errs, sealLive: await p.evaluate(() => !!document.querySelector('.seal.is-live')) }));
await b.close();
