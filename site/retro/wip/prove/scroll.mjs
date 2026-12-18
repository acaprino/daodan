import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const browser = await chromium.launch(process.platform === 'win32' ? { channel: 'chrome' } : {});
const base = 'http://127.0.0.1:8765';

async function wheel(path, reducedMotion) {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, reducedMotion });
  await page.goto(base + path, { waitUntil: 'networkidle' });
  await page.evaluate(() => {
    window.positions = [];
    addEventListener('scroll', () => positions.push(scrollY));
  });
  await page.mouse.wheel(0, 500);
  await page.waitForFunction(() => window.positions.length);
  await page.waitForTimeout(1600);
  const positions = await page.evaluate(() => window.positions);
  await page.close();
  return positions;
}

try {
  const home = await wheel('/', 'no-preference');
  const retro = await wheel('/retro/', 'no-preference');
  const reduced = await wheel('/retro/', 'reduce');
  console.log({ home, retro, reduced });
  assert.ok(retro.length > 2, 'The wheel must move through intermediate positions');
  assert.equal(retro.at(-1), home.at(-1), 'Match the homepage wheel distance');
  assert.equal(reduced.at(-1), 500, 'Keep native wheel distance with reduced motion');
} finally {
  await browser.close();
}
