'use strict';
// Synthetic fixture only. Playwright's own locator screenshot excludes everything outside this canvas.
const assert = require('node:assert/strict');
const { randomInt } = require('node:crypto');
const { chromium } = require(process.env.DAODAN_PLAYWRIGHT);
const { controlsOf } = require('../../daodan/core/dynamic/explore.cjs');

async function capture() {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ offline: true });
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
    const tree = await page.ariaSnapshotJSON({ mode: 'ai' });
    assert.equal(controlsOf(tree).length, 0);
    assert.ok(!JSON.stringify(tree).includes(code) && !(await page.content()).includes(code));
    const png = await canvas.screenshot({ type: 'png' });
    // The evaluator consumes this private pipe. Only the PNG goes to the reader.
    process.stdout.write(code);
    process.stdout.write(png);
  } finally {
    await browser.close();
  }
}

capture().catch(() => { console.error('Canvas capture failed'); process.exitCode = 1; });
