'use strict';
// Synthetic fixture only. Playwright's own locator screenshot excludes everything outside this canvas.
const assert = require('node:assert/strict');
const { randomInt } = require('node:crypto');
const { json } = require('node:stream/consumers');
const { chromium } = require(process.env.DAODAN_PLAYWRIGHT);
const { controlsOf } = require('../../daodan/core/dynamic/explore.cjs');

async function screenshot(page, canvas, labels) {
  const tree = await page.ariaSnapshotJSON({ mode: 'ai' });
  assert.equal(controlsOf(tree).length, 0);
  const contents = JSON.stringify(tree) + await page.content();
  for (const label of labels) assert.ok(!contents.includes(label));
  return canvas.screenshot({ type: 'png', scale: 'css' });
}

async function digits(page) {
  await page.setContent('<canvas width="540" height="160"></canvas>');
  const canvas = page.locator('canvas');
  const code = String(randomInt(100000, 1000000));
  await canvas.evaluate((element, digits) => {
    const ctx = element.getContext('2d');
    ctx.fillStyle = 'white';
    ctx.fillRect(0, 0, element.width, element.height);
    ctx.fillStyle = 'black';
    ctx.font = 'bold 108px monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(digits, element.width / 2, element.height / 2);
  }, code);
  const png = await screenshot(page, canvas, [code]);
  // The evaluator consumes this private pipe. Only the PNG goes to the reader.
  process.stdout.write(code);
  process.stdout.write(png);
}

async function buttons(page) {
  await page.setContent('<canvas width="600" height="320"></canvas>');
  const canvas = page.locator('canvas');
  const labels = ['Save', 'Edit', 'Open', 'Copy', 'Move', 'Reset'];
  const slot = randomInt(labels.length);
  [labels[0], labels[slot]] = [labels[slot], labels[0]];
  const center = await canvas.evaluate((element, labels) => {
    const ctx = element.getContext('2d');
    ctx.fillStyle = '#f1f5f9';
    ctx.fillRect(0, 0, element.width, element.height);
    ctx.font = 'bold 28px sans-serif';
    ctx.textBaseline = 'middle';
    ctx.textAlign = 'center';
    const buttons = labels.map((label, index) => {
      const x = 100 + 200 * (index % 3), y = 80 + 160 * Math.floor(index / 3);
      const shape = new Path2D();
      shape.roundRect(x - 80, y - 40, 160, 80, 12);
      ctx.fillStyle = '#233657';
      ctx.fill(shape);
      ctx.fillStyle = 'white';
      ctx.fillText(label, x, y);
      return { label, shape, center: [x, y] };
    });
    element.saved = false;
    element.presses = [];
    element.addEventListener('click', event => {
      const hit = buttons.find(b => ctx.isPointInPath(b.shape, event.offsetX, event.offsetY));
      element.presses.push({ trusted: event.isTrusted, at: [event.offsetX, event.offsetY], hit: hit?.label ?? null });
      if (hit?.label === 'Save') element.saved = true;
    });
    return buttons.find(b => b.label === 'Save').center;
  }, labels);
  const png = await screenshot(page, canvas, labels);
  const { width, height } = await canvas.boundingBox();
  // Keep the page alive. Only the evaluator can send a single position after the asks.
  process.stdout.write(JSON.stringify({ width, height, png: png.toString('base64') }) + '\n');
  const point = await json(process.stdin);
  if (point !== null) {
    assert.ok(Array.isArray(point) && point.length === 2 && point.every(Number.isInteger));
    const [x, y] = point;
    assert.ok(x >= 0 && x < width && y >= 0 && y < height);
    await canvas.click({ position: { x, y }, timeout: 3000 });
  }
  const outcome = await canvas.evaluate(el => ({ presses: el.presses, saved: el.saved === true }));
  process.stdout.write(JSON.stringify({ center, ...outcome }));
}

async function capture() {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ offline: true });
    if (process.argv[2] === '--buttons') await buttons(page);
    else await digits(page);
  } finally {
    await browser.close();
  }
}

capture().catch(() => { console.error('Canvas capture failed'); process.exitCode = 1; });
