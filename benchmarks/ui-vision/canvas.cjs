'use strict';
// Synthetic fixture only. Playwright's own locator screenshot excludes everything outside this canvas.
const assert = require('node:assert/strict');
const { randomInt } = require('node:crypto');
const { createInterface } = require('node:readline');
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

async function buttons(page, navigate) {
  const menus = navigate ? [
    ['Invoices', 'Reports', 'News', 'Offers', 'Reminders', 'Receipts'],
    ['Email', 'Post', 'SMS', 'App', 'Pickup', 'None'],
    ['Apply', 'Edit', 'Cancel', 'Reset', 'Back', 'Discard'],
  ] : [['Save', 'Edit', 'Open', 'Copy', 'Move', 'Reset']];
  // The target in each menu gets a different random slot. A repeated point cannot pass.
  const slots = menus[0].map((_, i) => i);
  for (const labels of menus) {
    const [slot] = slots.splice(randomInt(slots.length), 1);
    [labels[0], labels[slot]] = [labels[slot], labels[0]];
  }
  const receipt = navigate ? String(randomInt(100000, 1000000)) : null;
  await page.setContent(`<canvas width="600" height="${navigate ? 400 : 320}"></canvas>`);
  const canvas = page.locator('canvas');
  const center = await canvas.evaluate((element, { menus, receipt }) => {
    const ctx = element.getContext('2d');
    const state = element.state = { category: null, delivery: null, saved: false };
    const presses = element.presses = [];
    let buttons;
    function draw() {
      ctx.fillStyle = '#f1f5f9';
      ctx.fillRect(0, 0, element.width, element.height);
      ctx.font = receipt ? 'bold 26px sans-serif' : 'bold 28px sans-serif';
      ctx.textBaseline = 'middle';
      ctx.textAlign = 'center';
      const { category, delivery, saved } = state;
      const menu = !category ? 0 : !delivery ? 1 : 2;
      if (receipt) {
        ctx.fillStyle = '#233657';
        const title = ['Delivery settings · Choose a category', category + ' · Choose delivery',
          category + ' by ' + delivery + (saved ? ' · Saved' : ' · Unsaved')][menu];
        ctx.fillText(title, 300, 40);
        if (saved) {
          ctx.fillText('Confirmation number', 300, 160);
          ctx.font = 'bold 72px monospace';
          ctx.fillText(receipt, 300, 245);
          buttons = [];
          return;
        }
      }
      buttons = menus[menu].map((label, index) => {
        const x = 100 + 200 * (index % 3), y = (receipt ? 160 : 80) + 160 * Math.floor(index / 3);
        const shape = new Path2D();
        shape.roundRect(x - 80, y - 40, 160, 80, 12);
        ctx.fillStyle = '#233657';
        ctx.fill(shape);
        ctx.fillStyle = 'white';
        ctx.fillText(label, x, y, 148);
        return { label, shape, center: [x, y] };
      });
    }
    draw();
    element.addEventListener('click', event => {
      const hit = buttons.find(b => ctx.isPointInPath(b.shape, event.offsetX, event.offsetY));
      presses.push({ trusted: event.isTrusted, at: [event.offsetX, event.offsetY], hit: hit?.label ?? null });
      if (!hit) return;
      if (!receipt) {
        state.saved = hit.label === 'Save';
        return;
      }
      if (!state.category) state.category = hit.label;
      else if (!state.delivery) state.delivery = hit.label;
      else if (hit.label === 'Apply') state.saved = true;
      else if (['Edit', 'Back'].includes(hit.label)) state.delivery = null;
      else state.category = state.delivery = null;
      draw();
    });
    return buttons.find(b => b.label === 'Save')?.center;
  }, { menus, receipt });

  const { width, height } = await canvas.boundingBox();
  const labels = menus.flat();
  if (receipt) labels.push(receipt);
  async function observe(outcome = {}) {
    const png = await screenshot(page, canvas, labels);
    process.stdout.write(JSON.stringify({ width, height, png: png.toString('base64'), ...outcome }) + '\n');
  }
  // The private pipe carries the observed action back to the evaluator. Mukade only receives the PNG.
  await observe();
  const input = createInterface({ input: process.stdin });
  let count = 0;
  for await (const line of input) {
    const point = JSON.parse(line);
    if (point !== null) {
      assert.ok(Array.isArray(point) && point.length === 2 && point.every(Number.isInteger));
      const [x, y] = point;
      assert.ok(x >= 0 && x < width && y >= 0 && y < height);
      await canvas.click({ position: { x, y }, timeout: 3000 });
    }
    const { presses, state } = await canvas.evaluate(el => ({ presses: el.presses.splice(0), state: el.state }));
    if (!navigate) {
      process.stdout.write(JSON.stringify({ center, presses, saved: state.saved }));
      break;
    }
    await observe({ presses, state, receipt: state.saved ? receipt : null });
    if (state.saved || ++count === menus.length || point === null) break;
  }
}

async function capture() {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ offline: true });
    if (['--buttons', '--navigate'].includes(process.argv[2])) await buttons(page, process.argv[2] === '--navigate');
    else await digits(page);
  } finally {
    await browser.close();
  }
}

capture().catch(() => { console.error('Canvas capture failed'); process.exitCode = 1; });
