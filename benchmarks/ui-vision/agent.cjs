'use strict';
// Only the synthetic canvas is eligible for pixels and point input. Playwright's native
// button reader cannot identify the painted target. Keep its references and checks intact.
const { randomUUID } = require('node:crypto');
const { run } = require('./session.cjs');

async function drive({ page, session, input, send }) {
  // Lay out this fixture on whole CSS pixels. Playwright rounds a fractional crop outwards.
  await page.addStyleTag({ content: 'h1 { margin: 20px 0; line-height: 38px } canvas { display: block }' });
  const canvas = page.locator('canvas');
  const status = page.getByRole('status');
  const events = () => page.evaluate(() => window.fixture.events);
  let frame;

  async function describe(view) {
    if (!view) return null;
    return { ...view, capture: await canvas.isVisible(), point: true,
      message: await status.isVisible() ? await status.innerText() : '' };
  }

  async function capture() {
    const target = await canvas.elementHandle({ timeout: 1000 });
    const box = await target.boundingBox();
    if (!box || !Object.values(box).every(Number.isInteger)) throw new Error('Unaligned crop');
    const png = await target.screenshot({ scale: 'css', timeout: 1500 });
    const scale = await page.evaluate(() => window.devicePixelRatio);
    const tree = JSON.stringify(await page.ariaSnapshotJSON({ mode: 'ai' }));
    return { target, png, box, scale, tree, id: randomUUID() };
  }

  async function point(command, original) {
    const { x, y, image_id } = command;
    if (!original || original.id !== image_id) return { status: 'stale' };
    if (!Number.isInteger(x) || !Number.isInteger(y) || x < 0 || y < 0 ||
        x >= original.box.width || y >= original.box.height) return { status: 'denied' };
    const position = { x, y };
    const before = (await events()).length;
    await original.target.click({ position, trial: true, timeout: 1500 });
    if (!await session.observe()) return { status: 'stale' };
    const fresh = await capture();
    const valid = await original.target.evaluate((el, { x, y }) => {
      const box = el.getBoundingClientRect();
      return el.isConnected && document.hasFocus() && document.elementFromPoint(box.x + x, box.y + y) === el;
    }, position);
    if (!valid || !fresh.png.equals(original.png) || original.scale !== fresh.scale ||
        original.tree !== fresh.tree || JSON.stringify(original.box) !== JSON.stringify(fresh.box)) {
      return { status: 'stale' };
    }
    await original.target.click({ position, timeout: 1500 });
    const after = await events();
    const hit = after.length === before + 1 && after[before].trusted ? after[before].label : null;
    return { status: 'executed', hit, view: await describe(await session.observe()) };
  }

  let view = await describe(await session.observe());
  send(view);
  for await (const line of input) {
    const command = JSON.parse(line);
    if (!command) break;
    const previous = frame;
    frame = null;
    let reply;
    try {
      if (!view || command.snapshot_id !== view.snapshot_id) reply = { status: 'stale' };
      else if (command.capture && view.capture && !previous) {
        const updated = await describe(await session.observe());
        if (!updated?.capture) reply = { status: 'stale' };
        else {
          frame = await capture();
          reply = { status: 'captured', view: updated, image_id: frame.id, png: frame.png.toString('base64'),
            width: frame.box.width, height: frame.box.height };
          if (process.argv[4] === 'repaint') {
            await canvas.evaluate(el => el.getContext('2d').clearRect(0, 0, el.width, el.height));
          }
        }
      } else if (command.image_id) reply = await point(command, previous);
      else {
        reply = await session.act(command);
        if (reply.view) reply.view = await describe(reply.view);
      }
    } catch { reply = { status: 'unknown' }; }
    view = reply.view;
    send(reply);
  }
}

run(drive).catch(() => { console.error('Synthetic agent session failed'); process.exitCode = 1; });
