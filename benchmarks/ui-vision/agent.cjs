'use strict';
// Only the synthetic canvas is eligible for pixels and point input. Playwright's native
// button reader cannot identify the painted target. Keep its references and checks intact.
const { drive } = require('./agent_driver.cjs');
const { isDeepStrictEqual } = require('node:util');
const { run } = require('./session.cjs');

async function web({ page, session, input, send }) {
  // Lay out this fixture on whole CSS pixels. Playwright rounds a fractional crop outwards.
  await page.addStyleTag({ content: 'h1 { margin: 20px 0; line-height: 38px } canvas { display: block }' });
  const canvas = page.locator('canvas');
  const status = page.getByRole('status');

  async function describe(view) {
    if (!view) return null;
    const { confirmed: _, ...publicView } = view;
    const visible = await canvas.isVisible();
    return { ...publicView, capture: visible, point: visible,
      message: await status.isVisible() ? await status.innerText() : '' };
  }

  async function capture(target) {
    const box = await target.boundingBox();
    if (!box || !Object.values(box).every(Number.isInteger)) throw new Error('Unaligned crop');
    const png = await target.screenshot({ scale: 'css', timeout: 1500 });
    const scale = await page.evaluate(() => window.devicePixelRatio);
    const tree = await page.ariaSnapshotJSON({ mode: 'ai' });
    return { box, png, scale, tree };
  }

  async function screenshot() {
    const target = await canvas.elementHandle({ timeout: 1000 });
    const original = await capture(target);
    if (process.argv[4] === 'repaint') {
      await target.evaluate(el => el.getContext('2d').clearRect(0, 0, el.width, el.height));
    } else if (process.argv[4] === 'replace') {
      await target.evaluate(el => {
        const copy = el.cloneNode();
        copy.getContext('2d').drawImage(el, 0, 0);
        el.replaceWith(copy);
      });
    }
    return { target, original, png: original.png, width: original.box.width, height: original.box.height,
      dispose: () => target.dispose().catch(() => {}) };
  }

  async function point(position, { target, original }) {
    const count = await page.evaluate(() => window.fixture.events.length);
    // Always use the original element. A new canvas can have exactly the same pixels and geometry.
    if (!await target.evaluate(el => el.isConnected)) return { status: 'stale' };
    await target.click({ position, trial: true, timeout: 1500 });
    if (!await session.observe() || !isDeepStrictEqual(await capture(target), original)) return { status: 'stale' };
    const valid = await target.evaluate((el, { x, y }) => {
      const box = el.getBoundingClientRect();
      return el.isConnected && document.hasFocus() && document.elementFromPoint(box.x + x, box.y + y) === el;
    }, position);
    if (!valid) return { status: 'stale' };
    try {
      await target.click({ position, timeout: 1500 });
      const hit = await page.evaluate(({ x, y, count }) => {
        const { events, lastPoint } = window.fixture;
        return events.length === count + 1 && events[count].trusted &&
          lastPoint?.x === x && lastPoint?.y === y ? events[count].label : null;
      }, { ...position, count });
      return { status: 'executed', hit, view: await describe(await session.observe()) };
    } catch { return { status: 'unknown' }; }
  }

  return drive({ input, send }, {
    observe: async () => describe(await session.observe()), capture: screenshot, point,
    async press(command) {
      const reply = await session.act(command);
      if (reply.view) reply.view = await describe(reply.view).catch(() => null);
      return reply;
    },
  });
}

run(web).catch(() => { console.error('Synthetic agent session failed'); process.exitCode = 1; });
