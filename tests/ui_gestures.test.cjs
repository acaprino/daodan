'use strict';
// node --test tests/ui_gestures.test.cjs
const assert = require('node:assert/strict');
const test = require('node:test');
const { interval, pressWindow } = require('../daodan/core/dynamic/app.cjs');
const { attach } = require('../daodan/core/dynamic/ui_window.cjs');

const site = { file: 'app.py', line: 42 };
const ok = { ok: true, sites: [site], python: '3.13' };
const partial = { ...ok, unanswered: 1 };

for (const [cause, marks] of [
  ['missed opening', [{ ok: false }, ok]],
  ['partial opening', [partial, ok]],
  ['partial closing', [ok, partial]],
  ['missed closing', [ok, { ok: false, sites: [site] }]],
]) {
  test(cause + ' keeps the event but assigns no calls', async () => {
    const entry = { name: 'Save' }, gaps = [];
    const result = await interval({ mark: async () => marks.shift() }, async () => true, entry, gaps);
    assert.equal(result.hit, true);
    assert.equal(marks.length, 0);
    assert.deepEqual(entry, { name: 'Save' });
    assert.equal(gaps[0].kind, 'call_tree_not_recorded');
  });
}

test('a complete interval with no call is known to be empty, for a guided press only', async () => {
  const marks = () => { const left = [ok, { ok: true, sites: [] }]; return { mark: async () => left.shift() }; };
  const guided = { name: 'Save' }, gaps = [];
  assert.equal((await interval(marks(), async () => true, guided, gaps)).recorded, true);
  assert.deepEqual(guided, { name: 'Save', server_sites: [] });
  assert.deepEqual(gaps, []);
  const scripted = { name: 'Save' };
  await interval(marks(), async () => true, scripted);
  assert.deepEqual(scripted, { name: 'Save' });
});

test('even a lost receipt closes the interval once', async () => {
  const log = [], entry = {};
  await assert.rejects(interval({ mark: async () => { log.push('mark'); return ok; } }, async () => {
    log.push('click');
    throw Error('lost');
  }, entry, []), /lost/);
  assert.deepEqual(log, ['mark', 'click', 'mark']);
  assert.deepEqual(entry, {});
});

const button = (name, path) => ({ name, role: 'push button', path: ['tk', path] });
const first = { apps: 1, by: 'tk', cut: false, controls: [button('Cancel', '.cancel'), button('Save', '.save')] };

test('guided adapters: a stopped web press never becomes an executed click', async t => {
  const { attach } = require('../daodan/core/dynamic/ui_buttons.cjs');
  for (const [fault, status, events] of [
    ['cap', 'blocked', 0], ['changed', 'stale', 0], ['lost', 'unknown', 1], ['ok', 'executed', 1],
  ]) await t.test(fault, async () => {
    let clicks = 0, disposed = 0, ref = 'save';
    const target = {
      isVisible: async () => true, isEnabled: async () => true, evaluate: async () => true,
      async evaluateHandle() {
        return { evaluate: async () => true, dispose: async () => { disposed++; } };
      },
      async click({ trial }) {
        if (trial) return;
        clicks++;
        if (fault === 'lost') throw Error('lost receipt');
      },
    };
    const empty = () => ({ count: async () => 0 });
    const page = {
      on() {}, off() {}, url: () => 'https://shop.invalid/', context: () => ({ pages: () => [page] }),
      frames: () => [page], locator: empty, getByRole: empty, getByRef: () => target,
      ariaSnapshotJSON: async () => [{ role: 'button', name: 'Save', ref }],
    };
    const session = attach(page, 'https://shop.invalid', new Set(['Save']), async () => false, async (_, dispatch) => {
      if (fault === 'cap') return false;
      if (fault === 'changed') ref = 'replacement';
      return dispatch();
    });
    const command = { snapshot_id: (await session.observe()).snapshot_id, ref: 'r0' };
    const result = await session.act(command);
    assert.equal(result.status, status);
    assert.equal(result.hit, status === 'executed' ? 'Save' : undefined);
    assert.deepEqual(await session.act(command), { status: 'stale' });
    assert.equal(clicks, events);
    assert.equal(disposed, 1);
    session.close();
  });
});

test('guided adapters: only the desktop reader can rule out delivery after the last check', async t => {
  for (const [fault, status, events] of [
    ['cap', 'blocked', 0], ['refused', 'blocked', 0], ['changed', 'stale', 0],
    ['lost', 'unknown', 1], ['lost next view', 'executed', 1],
  ]) await t.test(fault, async () => {
    const sent = [];
    const read = async () => {
      if (sent.length) throw Error('window closed');
      return fault === 'changed' ? { ...first, controls: [] } : first;
    };
    const session = attach(first, read, async (target, proof) => {
      if (fault === 'cap' || !await proof.current()) return false;
      if (fault === 'refused') { proof.refused(); return false; }
      sent.push(target.name);
      if (fault === 'lost') throw Error('lost receipt');
      return proof.delivered();
    }, new Set(['Save']), async () => ({ events: [...sent] }));
    const command = { snapshot_id: (await session.observe()).snapshot_id, ref: 'r0' };
    const result = await session.press(command);
    assert.equal(result.status, status);
    if (status === 'executed') assert.deepEqual(result, { status, hit: 'Save', view: null });
    assert.deepEqual(await session.press(command), { status: 'stale' });
    assert.equal(sent.length, events);
  });
});

async function windowRun(fault) {
  let reading = structuredClone(first), events = [], marks = 0, calls = 0;
  const recorder = { async mark() {
    marks++;
    if (marks === 1 && fault === 'replace') reading.controls[1].path = ['tk', '.other'];
    return marks === 1 && fault === 'unanswered' ? partial : ok;
  } };
  const ask = async ([op, arg], limit, reader) => {
    assert.equal(reader, 'window_tk.py');
    if (op === 'read') return reading;
    assert.equal(JSON.parse(arg).name, 'Save');
    calls++;
    events = fault === 'double' ? ['Save', 'Save'] : ['Save'];
    return fault === 'lost' ? { failed: 'no answer' } : { pressed: true, action: 'invoke' };
  };
  let reply;
  const guide = async (initial, read, press) => {
    const session = attach(initial, read, press, new Set(['Save']), async () => ({
      heading: events.length ? 'Saved' : 'Editor', confirmed: !!events.length, events,
    }));
    const view = await session.observe();
    assert.deepEqual(view.buttons, ['Save']);
    const command = { snapshot_id: view.snapshot_id, ref: 'r0' };
    reply = await session.press(command);
    assert.deepEqual(await session.press(command), { status: 'stale' });
  };
  const result = await pressWindow(first, recorder, {}, 'Editor', ask, guide);
  assert.equal(result.totals.controls, 1);
  assert.equal(marks, 2);
  assert.equal(calls, fault === 'replace' ? 0 : 1);
  return { reply, entry: result.pages[0].controls[0], gaps: result.gaps };
}

test('guide invokes just its selected control and uses only the closing interval', async () => {
  const { entry, reply, gaps } = await windowRun();
  assert.equal(reply.view.confirmed, true);
  assert.deepEqual(entry.server_sites, [site]);
  assert.equal(entry.name, 'Save');
  assert.equal(entry.server_python, '3.13');
  assert.equal(entry.delivery, 'delivered');
  assert.equal(entry.effect, undefined); // Tk's reader asks the app's loop and hears no event
  assert.deepEqual(gaps, []);
});

test('visible success and insufficient evidence remain separate', async () => {
  const { entry, reply, gaps } = await windowRun('unanswered');
  assert.equal(reply.view.confirmed, true);
  assert.equal(entry.state, 'pressed');
  assert.equal(entry.server_sites, undefined);
  assert.equal(gaps[0].kind, 'call_tree_not_recorded');
});

for (const fault of ['replace', 'lost', 'double']) {
  test(fault + ' cannot cause attribution or batch fallback', async () => {
    const { entry, reply } = await windowRun(fault);
    assert.equal(reply.status, fault === 'replace' ? 'stale' : 'unknown');
    assert.equal(entry.state, 'failed');
    assert.equal(entry.server_sites, undefined);
    // only a press that was not sent may be tried again
    assert.equal(entry.delivery, fault === 'replace' ? 'not_delivered' : 'uncertain');
  });
}

test('a lost window stops the batch before another dispatch or recording', async () => {
  const controls = ['Show', 'Edit', 'Confirm'].map((name, i) => ({ name, role: 'button', path: [i] }));
  let marks = 0;
  const recorder = { mark: async () => { marks++; return ok; } };
  const asked = [];
  async function ask(args, limit, reader) {
    asked.push(reader);
    if (reader === 'window_probe.py') return { failed: 'display closed' };
    return { pressed: true, action: 'click', ended: 'quiet' };
  }
  const report = await pressWindow({ controls }, recorder, {}, 'Home', ask, undefined, '0x1');
  assert.deepEqual(asked, ['window_reader.py', 'window_probe.py']);
  assert.equal(marks, 2);
  assert.equal(report.totals.pressed, 1);
  assert.equal(report.totals.skipped, 2);
  assert.equal(report.gaps.length, 1);
  assert.equal(report.gaps[0].kind, 'window_not_explored');
  assert.equal(report.gaps[0].controls, 2);
  assert.equal(report.gaps[0].detail, 'Pressed 1 of 3 eligible controls. Skipped 2 because the current window could not be verified.');
  for (const action of report.pages[0].controls.slice(1)) {
    assert.equal(action.reason, 'window_unavailable');
    assert.equal(action.delivery, 'not_delivered');
    assert.equal(action.server_sites, undefined);
  }
});

test('a press records its delivery, and the effect where its reader waited for the app', async () => {
  const answers = {
    Save: { pressed: true, action: 'Press', delivery: 'delivered', events: 3, waited: 1.2, ended: 'quiet' },
    Old: { pressed: true, action: 'invoke' }, // a reader that says neither: delivered, and the fixed pause
    Idle: { pressed: true, action: 'Press', delivery: 'delivered', events: 0, waited: 0.4, ended: 'silent' },
    Clock: { pressed: true, action: 'Press', delivery: 'delivered', events: 40, waited: 2, ended: 'limit' },
    Gone: { pressed: false, reason: 'not_found_again', delivery: 'not_delivered' },
    Busy: { pressed: false, reason: 'Did not receive a reply', delivery: 'uncertain' },
    Lost: { failed: 'no answer' },
    Mute: { pressed: false, reason: 'refused' },
  };
  const controls = Object.keys(answers).map((name, index) => ({ role: 'push button', name, path: [0, 0, index] }));
  const asked = {};
  const ask = async ([, control], limit, reader) => {
    if (reader === 'window_probe.py') return { id: '0x1' };
    const { name } = JSON.parse(control);
    asked[name] = Date.now();
    return answers[name];
  };
  const result = await pressWindow({ controls }, null, { ended: null }, 'Shop', ask, undefined, '0x1');
  assert.deepEqual(result.pages[0].controls.map(one => [one.name, one.state, one.delivery, one.effect]), [
    ['Save', 'pressed', 'delivered', 'observed'], ['Old', 'pressed', 'delivered', undefined],
    ['Idle', 'pressed', 'delivered', 'not_observed'], ['Clock', 'pressed', 'delivered', 'indeterminate'],
    ['Gone', 'failed', 'not_delivered', undefined], ['Busy', 'failed', 'uncertain', undefined],
    ['Lost', 'failed', 'uncertain', undefined], ['Mute', 'failed', 'uncertain', undefined]]);
  // the reader's wait replaces the pause: none after «Save», the pause after «Old»
  assert.ok(asked.Old - asked.Save < 300, `paused ${asked.Old - asked.Save} ms after a reader that waited`);
  assert.ok(asked.Idle - asked.Old >= 390, `paused ${asked.Idle - asked.Old} ms after a reader that did not`);
});

test('a guided press starts at the current page after a previous navigation',
  { skip: !process.env.DAODAN_PLAYWRIGHT, timeout: 30000 }, async t => {
    const fs = require('node:fs'), path = require('node:path');
    const { browserPilot, explore } = require('../daodan/core/dynamic/explore.cjs');
    const out = fs.mkdtempSync(path.join(require('node:os').tmpdir(), 'guided-'));
    t.after(() => fs.rmSync(out, { recursive: true, force: true }));
    const address = 'http://ui.invalid';
    const routes = {
      '/': '<form action="/home" method="post"><input type="password"><button>Start</button></form>',
      '/home': '<a href="/past">History</a>',
      '/past': '<input type="checkbox" aria-label="Select all">',
    };
    const pilot = await browserPilot();
    const visit = pilot.visit;
    pilot.visit = async () => {
      const tab = await visit();
      await tab.context.route('**/*', route => {
        const url = new URL(route.request().url());
        return url.origin === address && Object.hasOwn(routes, url.pathname)
          ? route.fulfill({ contentType: 'text/html', body: routes[url.pathname] }) : route.abort();
      });
      return tab;
    };
    const intervals = [], servers = [];
    pilot.onArrival = async (page, origin, measure) => {
      for (const [role, name] of [['link', 'History'], ['checkbox', 'Select all']]) {
        await measure({ role, name, occurrence: 0 }, async () => {
          await page.getByRole(role, { name }).click({ timeout: 2000 });
          return true;
        }, (calls, server) => { intervals.push(calls.slice()); servers.push(server); calls.push({ source: 'ignored' }); });
      }
    };
    await explore({ address }, out, 'guided', [], pilot);
    const report = JSON.parse(fs.readFileSync(path.join(out, 'explore-guided.json'), 'utf8'));
    assert.equal(report.totals.pressed, 3);
    const form = report.pages[0].controls.find(c => c.name === 'Start');
    const [link, checkbox] = form.revealed;
    assert.deepEqual(intervals, [link.calls, checkbox.calls]);
    // No app recorder here: no server interval, so null and never an empty list.
    assert.deepEqual(servers, [null, null]);
    assert.equal(form.navigated, address + '/home');
    assert.equal(link.navigated, address + '/past');
    assert.equal(checkbox.navigated, undefined);
    assert.deepEqual(checkbox.opened_by, ['Start', 'History']);
  });
