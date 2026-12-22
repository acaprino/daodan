'use strict';
// The two scripted fixtures choose the gestures. Only Daodan's journal assigns the requests.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { randomUUID } = require('node:crypto');
const { execFileSync } = require('node:child_process');
const { DatabaseSync } = require('node:sqlite');
const app = require('./app.cjs');
const { browserPilot, pressJournal } = require('./explore.cjs');
const loginWall = require('./login_wall.cjs');

const out = '/tmp/out';
const intervals = '/tmp/marks';
let stage = 'startup';

function record(entry, origin, method, path, template = path) {
  const matching = entry.requests.filter(r => r.method === method && r.url === origin + path);
  assert.equal(matching.length, 1);
  assert(!entry.requests_omitted && !matching[0].failed);
  return { run_id: entry.run_id, press_id: entry.press_id, method, path: template, status: matching[0].status };
}

async function linkding(pilot, running) {
  const origin = 'http://127.0.0.1:8000';
  const recorder = app.makeRecorder(running, intervals);
  stage = 'session';
  const cookie = execFileSync('.venv/bin/python', ['manage.py', 'shell', '-v', '0', '-c', `
from django.contrib.auth import get_user_model
from django.test import Client
from django.conf import settings
client = Client()
client.force_login(get_user_model().objects.create_user("w4"))
print(client.cookies[settings.SESSION_COOKIE_NAME].value)
`], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
  const db = new DatabaseSync('data/db.sqlite3');
  assert.equal(process.env.LD_ENABLE_SNAPSHOTS, undefined);
  const results = [];
  try {
    for (const control of [false, true]) {
      const { page, context, close } = await pilot.visit();
      page.setDefaultTimeout(10000);
      await context.addCookies([{ name: 'ld_sessionid', value: cookie, url: origin }]);
      const press = pressJournal(origin)(page, loginWall.observe(page, origin));
      const run = randomUUID();
      const title = 'Flow ' + run;
      const url = 'https://bookmark.invalid/' + run;
      const path = '/bookmarks/new';
      const before = db.prepare('SELECT count(*) AS n FROM bookmarks_bookmark WHERE url = ?').get(url).n;
      assert.equal(before, 0);
      stage = 'open form';
      await page.goto(origin + path + '?' + new URLSearchParams({ auto_close: '', url, title }));
      const button = page.locator('input[type=submit]');
      assert.equal(await button.inputValue(), 'Save and close');
      if (control) db.exec('CREATE TRIGGER lost_row AFTER INSERT ON bookmarks_bookmark BEGIN DELETE FROM bookmarks_bookmark WHERE id = NEW.id; END');
      stage = 'save';
      const entry = {};
      const location = '/bookmarks/close';
      const confirmation = 'You can now close this window.';
      const { recorded } = await press(recorder, entry, async () => {
        const [redirect] = await Promise.all([
          page.waitForRequest(origin + location),
          button.click(),
        ]);
        const from = redirect.redirectedFrom();
        assert.equal(from?.method(), 'POST');
        assert.equal(new URL(from.url()).pathname, path);
        await page.waitForURL(origin + location);
        const notice = page.locator('.content p').filter({ hasText: confirmation });
        await notice.waitFor();
        assert.equal((await notice.innerText()).trim(), confirmation);
        return true;
      });
      stage = 'response';
      const request = record(entry, origin, 'POST', path);
      assert.equal(request.status, 302);
      assert(entry.requests.some(r => r.path === '/bookmarks/close' && r.status === 200));
      // Python recorder coordinates are zero-based. Count distinct call sites, not executions.
      const calls = [
        ['bookmarks/views/bookmarks.py', 225, 'save'],
        ['bookmarks/forms.py', 97, 'create_bookmark'],
        ['bookmarks/services/bookmarks.py', 35, 'save'],
      ].filter(([file, line, name]) => entry.server_sites?.some(s =>
        s.file === file && s.line + 1 === line && s.name === name && s.role === 'call'));
      stage = 'stored bookmark';
      const after = db.prepare('SELECT count(*) AS n FROM bookmarks_bookmark WHERE url = ? AND title = ?').get(url, title).n;
      const list = await page.goto(origin + '/bookmarks');
      assert.equal(list.status(), 200);
      await page.locator('ul.bookmark-list').waitFor();
      const anchors = page.locator(`ul.bookmark-list a[href="${url}"]`);
      const visible = await anchors.count() > 0;
      if (visible) {
        const match = anchors.filter({ hasText: title });
        assert(await match.isVisible() && (await match.innerText()).trim() === title);
      }
      results.push({ control, requests: [request], recorded, calls, confirmation, before, after, visible, location });
      await close();
    }
  } finally { db.close(); }
  return results;
}

async function main() {
  const shop = process.argv[2] === 'robot-shop';
  if (!shop) process.env.DAODAN_APP_ENV = JSON.stringify({
    DYN_ROOT: '/work', PYTHONPATH: __dirname + '/site', DYN_INTERVAL_DIR: intervals,
    BIND: '127.0.0.1:8000 --noreload',
  });
  const pilot = await browserPilot();
  let results;
  try {
    const port = shop ? '8090' : '8000';
    const command = shop ? 'exec nginx -c ' + __dirname + '/nginx.conf' : 'exec make serve';
    await app.run([out, '0', '/work', port, '50', command], async (_, _dir, _name, running) => {
      try { results = shop ? await require('./shop.cjs')(pilot, record) : await linkding(pilot, running); }
      catch (error) {
        const line = error.stack.match(/(shop|flow_browser)\.cjs:\d+/);
        console.error('W4_STEP', stage, line?.[0] || 'unknown');
        throw error;
      }
    }, () => '[withheld]');
  } finally { await pilot.close(); }
  const { state, left, between_error } = JSON.parse(fs.readFileSync(out + '/app-0.json'));
  assert(state === 'ready' && !between_error && !left.length && results, state);
  fs.writeFileSync(out + '/proof.json', JSON.stringify(results));
}

main().then(() => process.exit(0), () => { console.error('W4_STEP', stage); process.exit(1); });
