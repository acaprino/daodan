'use strict';
// A single in-memory Playwright page after the explorer's scripted visit. Playwright owns the
// accessibility tree, target identity, actionability and click. Only this process holds native refs.
// The explorer's browser stays in the launcher's CPU and memory cgroup. No extra process or size
// flag is needed. The launcher reports a cgroup OOM kill as memory_limit_reached.
const { randomBytes } = require('node:crypto');
const { controlsOf } = require('./explore.cjs');

function attach(page, origin, allowed, confirmed, measure) {
  const url = page.url();
  let current = null, blocked = false;
  const block = () => { blocked = true; };
  const events = ['close', 'dialog', 'popup', 'framenavigated'];
  for (const event of events) page.on(event, block);

  async function active() {
    return !blocked && page.url() === url && new URL(url).origin === origin && page.context().pages().length === 1
      && page.frames().length === 1 && !await page.locator('dialog[open], [aria-modal=true], input[type=password]').count();
  }

  const plainButton = el => el instanceof HTMLButtonElement && el.type === 'button' && !el.form;

  async function observe() {
    current = null;
    if (!await active()) return null;
    const complete = await confirmed(page);
    const tree = await page.ariaSnapshotJSON({ mode: 'ai' });
    const headings = page.getByRole('heading');
    const heading = await headings.count() === 1 ? await headings.innerText({ timeout: 1000 }) : '';
    const buttons = controlsOf(tree).filter(c => c.role === 'button' && c.ref && allowed.has(c.name));
    const targets = [];
    for (const button of buttons) {
      if (buttons.filter(c => c.name === button.name).length !== 1) continue;
      const target = page.getByRef(button.ref);
      if (await target.isVisible() && await target.isEnabled() && await target.evaluate(plainButton)) {
        targets.push(button);
        if (targets.length >= 30) break;
      }
    }
    if (!await active()) return null;
    const snapshot_id = randomBytes(6).toString('hex');
    current = { snapshot_id, tree: JSON.stringify(tree), targets };
    return { snapshot_id, heading, buttons: targets.map(c => c.name), confirmed: complete };
  }

  async function act(command) {
    const before = current;
    current = null; // consume even on refusal or loss of the reply
    if (!before || command?.snapshot_id !== before.snapshot_id) return { status: 'stale' };
    const choice = before.targets.find((_, index) => command.ref === 'r' + index);
    if (!choice || Object.keys(command).length !== 2) return { status: 'denied' };
    const same = async () => await active() &&
      JSON.stringify(await page.ariaSnapshotJSON({ mode: 'ai' })) === before.tree;
    let target, evidence;
    try {
      if (!await same()) return { status: 'stale' };
      target = page.getByRef(choice.ref);
      await target.click({ trial: true, timeout: 1500 });
      if (!await same() || !await target.evaluate(plainButton)) return { status: 'stale' };
      // Playwright's click completion alone cannot show where the browser delivered the event.
      evidence = await target.evaluateHandle(el => {
        const events = [], controller = new AbortController();
        document.addEventListener('click', event => events.push(event.isTrusted && event.composedPath().includes(el)),
          { capture: true, signal: controller.signal });
        return { events, controller };
      });
    } catch { return { status: 'blocked' }; }

    let status = 'blocked';
    try {
      // One dispatch. A lost acknowledgement is never a reason for another click.
      const dispatch = async () => {
        // Opening the interval can itself take seconds. Never use a target replaced during that wait.
        if (status !== 'blocked') return false;
        if (!await same() || !await target.evaluate(plainButton)) {
          status = 'stale';
          return false;
        }
        status = 'unknown';
        await target.click({ timeout: 3000 });
        await new Promise(resolve => setTimeout(resolve, 400));
        return evidence.evaluate(({ events }) => events.length === 1 && events[0]);
      };
      const hit = await (measure ? measure(choice, dispatch) : dispatch());
      if (status !== 'unknown' || !hit) return { status };
      return { status: 'executed', hit: choice.name, view: await observe().catch(() => null) };
    } catch {
      return { status };
    } finally {
      await evidence.evaluate(({ controller }) => controller.abort()).catch(() => {});
      await evidence.dispose().catch(() => {});
    }
  }

  function close() {
    current = null;
    blocked = true;
    for (const event of events) page.off(event, block);
  }
  return { observe, act, close };
}

module.exports = { attach };
