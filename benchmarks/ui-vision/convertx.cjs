'use strict';
// A single fixture in Kiri. Keep all project-specific checks out of the product.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { createInterface } = require('node:readline');
const { randomUUID } = require('node:crypto');
const { DatabaseSync } = require('node:sqlite');
const app = require('./app.cjs');
const { browserPilot, controlsOf, explore } = require('./explore.cjs');
const { drive } = require('./agent_driver.cjs');

const mode = process.argv[2];
const out = '/tmp/out';
const proof = { history: false, selected: false };
const send = data => process.stdout.write(JSON.stringify(data) + '\n');
// The only allowed transitions are a same-origin GET and an empty selection.
// Withhold the first native ref in the fallback arm. Keep the real page unchanged.
async function guide(page, origin, measure) {
  const home = origin + '/', history = origin + '/history';
  const empty = async () => await page.locator('[data-checkbox-type="job"]').count() === 0 &&
    await page.locator('#delete-selected-btn').isDisabled({ timeout: 1000 }) &&
    await page.locator('#selected-count').innerText({ timeout: 1000 }) === '0';
  const active = async url => page.url() === url && page.frames().length === 1 &&
    page.context().pages().length === 1 &&
    !await page.locator('dialog[open], [aria-modal=true], input[type=password]').count();
  let current;
  async function observe() {
    current = null;
    const opened = proof.history;
    const url = opened ? history : home;
    const heading = opened ? 'Results' : 'Convert';
    assert(await active(url) && await page.getByRole('heading', { name: heading, exact: true }).isVisible());
    const role = opened ? 'checkbox' : 'link', name = opened ? 'Select all' : 'History';
    const visual = !opened && mode === 'fallback';
    const snapshot_id = randomUUID();
    let target, tree;
    if (visual) {
      // Only a safety boundary for this fixture. The agent gets no locator, position or native ref.
      target = page.locator('a[href="/history"]');
    } else {
      tree = await page.ariaSnapshotJSON({ mode: 'ai' });
      const matches = controlsOf(tree).filter(c => c.ref && c.role === role && c.name === name);
      assert.equal(matches.length, 1);
      target = page.getByRef(matches[0].ref);
    }
    assert(await target.isVisible() && await target.isEnabled());
    if (opened) {
      assert(await empty() && await target.getAttribute('id') === 'select-all');
      proof.selected = await target.isChecked();
    } else {
      assert(await target.evaluate((el, url) => el instanceof HTMLAnchorElement && !el.target &&
        !el.hasAttribute('download') && el.href === url && !el.children.length && el.innerText.trim() === 'History', history));
    }
    current = { url, target, tree, visual, choice: { role, name, occurrence: 0 } };
    return { snapshot_id, heading, buttons: visual || proof.selected ? [] : [name], capture: visual, point: visual,
      message: !opened ? '' : 'List empty. Select all is ' + (proof.selected ? 'checked.' : 'unchecked.'),
      confirmed: proof.selected };
  }

  async function capture() {
    assert(current.visual && await active(home));
    const target = current.target;
    const clip = await target.evaluate(el => {
      const box = el.getBoundingClientRect();
      const x = Math.ceil(box.left), y = Math.ceil(box.top);
      const width = Math.floor(box.right) - x, height = Math.floor(box.bottom) - y;
      if (el.innerText.trim() !== 'History' || el.children.length || width < 20 || height < 8 ||
          width > 120 || height > 48 || scrollX || scrollY) return null;
      for (let i = x; i < x + width; i++) {
        for (let j = y; j < y + height; j++) if (document.elementFromPoint(i, j) !== el) return null;
      }
      return { x, y, width, height };
    });
    assert(clip);
    const png = await page.screenshot({ clip, scale: 'css', timeout: 2000 });
    assert(png.length < 16000 && png.readUInt32BE(16) === clip.width && png.readUInt32BE(20) === clip.height);
    return { ...clip, png };
  }

  const events = [];
  const observer = 'press_' + randomUUID().replaceAll('-', '');
  await page.exposeFunction(observer, hit => events.push(hit === true));
  async function press(command, frame) {
    const { url, target, choice, visual, tree } = current;
    if (proof.selected || visual !== !!frame || (!visual && command.ref !== 'r0')) return { status: 'denied' };
    const hit = await measure(choice, async () => {
      if (!await active(url)) return false;
      if (visual) {
        const now = await capture();
        if (!frame.png.equals(now.png) || now.x !== frame.x || now.y !== frame.y) return false;
      } else {
        await target.click({ trial: true, timeout: 1500 });
        if (JSON.stringify(await page.ariaSnapshotJSON({ mode: 'ai' })) !== JSON.stringify(tree)) return false;
      }
      if (url === home && await target.getAttribute('href') !== '/history') return false;
      if (url === history && (!await empty() || await target.isChecked())) return false;
      events.length = 0;
      await target.evaluate((el, key) => document.addEventListener('click', event => {
        window[key](event.isTrusted && event.composedPath().includes(el));
      }, { capture: true, once: true }), observer);
      if (visual) await page.mouse.click(frame.x + command.x, frame.y + command.y);
      else await target.click({ timeout: 3000 });
      await page.waitForURL(history, { timeout: 3000 });
      if (url === history) await page.locator('#select-all:checked').waitFor({ timeout: 1500 });
      return events.length === 1 && events[0] && await active(history);
    });
    if (!hit) return { status: 'unknown' };
    proof.history = true;
    return { status: 'executed', hit: choice.name, view: await observe() };
  }
  const input = createInterface({ input: process.stdin });
  try { await drive({ input, send }, { observe, capture, press, point: press }); }
  finally { input.close(); }
}

async function browser(ready, folder, name, running) {
  if (mode === 'script') return explore(ready, folder, name, [], null, running);
  const pilot = await browserPilot();
  pilot.onArrival = guide;
  await explore(ready, folder, name, [], pilot, running);
}

async function run() {
  assert(['script', 'native', 'fallback'].includes(mode));
  fs.mkdirSync(out, { mode: 0o700 });
  await app.run([out, '0', '/work', '3000', '45', 'exec bun run src/index.tsx'], browser);
  const started = JSON.parse(fs.readFileSync(out + '/app-0.json', 'utf8'));
  assert(started.state === 'ready' && !started.between_error && !started.left.length);
  const db = new DatabaseSync('/work/data/mydb.sqlite', { readOnly: true });
  for (const table of ['users', 'jobs', 'file_names']) {
    proof[table] = db.prepare('SELECT COUNT(*) AS n FROM ' + table).get().n;
  }
  db.close();
  fs.writeFileSync(out + '/proof.json', JSON.stringify(proof));
  if (mode !== 'script') send({ closed: true });
}

run().catch(error => { console.error('ConvertX probe failed', error.name); process.exitCode = 1; });
