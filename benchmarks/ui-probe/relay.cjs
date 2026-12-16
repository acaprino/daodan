'use strict';
// In Kiri only. The product driver owns launch, process groups and shutdown.
// exec -i attaches one stdio stream. The original process has the prepared env.
const fs = require('node:fs');
const net = require('node:net');
const {DatabaseSync} = require('node:sqlite');
const {randomBytes} = require('node:crypto');
const {createInterface} = require('node:readline');
const {setTimeout: sleep} = require('node:timers/promises');
const socket = '/tmp/ui-probe.sock';

if (process.argv[2] === 'attach') {
  const peer = net.connect(socket);
  process.stdin.pipe(peer).pipe(process.stdout);
  peer.on('end', () => process.exit(0));
} else {
  const server = net.createServer(peer => {
    server.close();
    session(peer).then(() => peer.end(), e => peer.end(JSON.stringify({fatal: e.name}) + '\n'));
    peer.on('close', () => process.exit(0));
  });
  server.listen(socket);
  setTimeout(() => process.exit(2), 1800_000).unref();
}

async function session(peer) {
  const app = require('./app.cjs');
  const explorer = require('./explore.cjs');
  const {chromium} = require(process.env.DAODAN_PLAYWRIGHT);
  const input = createInterface({input: peer})[Symbol.asyncIterator]();
  const next = async () => JSON.parse((await input.next()).value);
  const send = value => peer.write(JSON.stringify(value) + '\n');
  const args = process.argv.slice(2);
  const [out, name] = args;
  const secrets = {email: 'test@example.com', password: 'Test-password-1'};
  const hide = text => Object.entries(secrets).reduce((s, [key, val]) =>
    [val, encodeURIComponent(val), Buffer.from(val).toString('base64')].reduce((t, v) => t.replaceAll(v, key), s), text);
  const clean = value => JSON.parse(JSON.stringify(value, (k, v) => typeof v === 'string' ? hide(v) : v));
  send({ready: true});
  for (;;) {
    const cmd = await next();
    if (cmd.stop) break;
    if (cmd.ping !== undefined) { send(cmd); continue; }
    const prefix = ['H', 'P', 'P+'].includes(cmd.arm);
    if (!prefix) {
      secrets.email = randomBytes(6).toString('hex') + '@example.invalid';
      secrets.password = randomBytes(12).toString('hex') + 'Z9!';
    } else {
      // Only the disposable fixtures from explore.cjs, to resume its account.
      secrets.email = 'test@example.com';
      secrets.password = 'Test-password-1';
    }
    const db = '/tmp/probe-' + randomBytes(12).toString('hex') + '.sqlite';
    process.env.DB_PATH = db;
    let entered = false, finished = false;
    const start = args.slice(0, 6);
    const interval = fs.mkdtempSync('/tmp/probe-marks-');
    if (cmd.arm === 'B' || cmd.arm === 'B0') {
      // The pinned project's declared standalone start, paired with and without a preload.
      start[5] = cmd.arm === 'B0' ? 'bun run src/index.tsx' :
        'bun run --preload ' + __dirname + '/bun.cjs src/index.tsx';
      process.env.DAODAN_APP_ENV = JSON.stringify({DYN_ROOT: '/work', PROBE_INTERVAL: interval,
        DYN_BABEL: process.env.DAODAN_PLAYWRIGHT + '/../@babel/core'});
    }
    if (['Bdev','MCP','Shared'].includes(cmd.arm)) {
      process.env.DAODAN_APP_ENV = JSON.stringify({DYN_ROOT: '/work', PROBE_INTERVAL: interval,
        DYN_BABEL: process.env.DAODAN_PLAYWRIGHT + '/../@babel/core', BUN_OPTIONS: '--preload=' + __dirname + '/bun.cjs'});
    }
    await app.run(start, async (ready, dir, id, running) => {
      entered = true;
      const origin = new URL(ready.address).origin;
      const baseline = [];
      const counts = () => {
        if (!fs.existsSync(db)) return null;
        const connection = new DatabaseSync(db, {readOnly: true});
        try {
          return connection.prepare('SELECT (SELECT COUNT(*) FROM users) AS users, (SELECT COUNT(*) FROM jobs) AS jobs').get();
        } finally { connection.close(); }
      };
      const empty = counts();
      if (cmd.arm === 'MCP' || cmd.arm === 'Shared') {
        const active = fs.readdirSync(interval).find(f => f.startsWith('ready-'));
        const recorder = active && app.makeRecorder(running, interval);
        const driver = cmd.arm === 'MCP' ? require('./mcp.cjs') : require('./shared.cjs');
        const metrics = await driver.measure(origin, secrets, recorder);
        send({metrics, empty, final: counts()});
        await next();
        finished = true;
        return;
      }
      let storageState, pilot;
      if (cmd.arm === 'P+') {
        const shared = await chromium.launch({headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage']});
        pilot = {first: null, close: () => shared.close(), visit: async () => {
          const context = await shared.newContext({storageState});
          return {context, page: await context.newPage(), counted: true, close: async () => {
            storageState = await context.storageState();
            await context.close();
          }};
        }};
      }
      if (prefix) {
        await explorer.explore(ready, dir, id, JSON.parse(args[6] || '[]'), pilot, running);
        const record = JSON.parse(fs.readFileSync(dir + '/explore-' + id + '.json'));
        for (const page of record.pages) for (const c of page.controls) if (c.state === 'pressed') {
          baseline.push({from: new URL(page.url, origin).pathname, role: c.role, name: c.name,
            filled: c.filled?.map(x => x.type), to: c.navigated && new URL(c.navigated, origin).pathname,
            handler: c.handler?.url, server_sites: c.server_sites?.length || 0});
        }
      }
      const browser = await chromium.launch({headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage']});
      try {
        const context = await browser.newContext({serviceWorkers: 'block', storageState});
        await context.route('**/*', route => new URL(route.request().url()).origin === origin
          ? route.continue() : route.abort());
        const page = await context.newPage();
        page.setDefaultTimeout(4000);
        page.on('dialog', d => d.dismiss().catch(() => {}));
        context.on('page', popup => popup.close().catch(() => {}));
        const events = [], frames = [], scripts = new Map();
        page.on('response', r => {
          const u = new URL(r.url()), request = r.request();
          if (u.origin === origin && ['document','fetch','xhr'].includes(request.resourceType()))
            events.push([request.method(), u.pathname, r.status()]);
        });
        const cdp = await context.newCDPSession(page);
        cdp.on('Debugger.scriptParsed', e => scripts.set(e.scriptId, e.url));
        cdp.on('Debugger.paused', e => {
          const frame = e.callFrames[0], place = frame?.functionLocation || frame?.location;
          const url = scripts.get(place?.scriptId);
          if (url?.startsWith(origin + '/')) frames.push([new URL(url).pathname, place.lineNumber + 1, place.columnNumber]);
          cdp.send('Debugger.resume').catch(() => {});
        });
        await cdp.send('Debugger.enable');
        for (const eventName of ['click','submit','change','input'])
          await cdp.send('DOMDebugger.setEventListenerBreakpoint', {eventName});
        await page.goto(origin, {timeout: 15000});
        const active = fs.readdirSync(interval).find(f => f.startsWith('ready-'));
        const recorder = active && app.makeRecorder(running, interval);
        let controls = [], error = null, marks = null;
        const mark = async () => {
          const result = await recorder.mark();
          const files = fs.readdirSync(interval).filter(f => f.startsWith('interval-' + result.interval + '-') && f.endsWith('.json'));
          return {ok: result.ok, missing: files.map(f => JSON.parse(fs.readFileSync(interval + '/' + f)).missing.length),
            sites: result.sites.map(s => s.file + ':' + (s.line + 1) + ':' + s.column + ':' + s.name).sort()};
        };
        if (recorder) {
          await mark();
          await sleep(400);
          marks = await mark();
        }
        for (;;) {
          await page.waitForLoadState('networkidle', {timeout: 1500}).catch(() => {});
          await sleep(400);
          if (recorder && marks === null) marks = await mark();
          const url = new URL(page.url());
          if (url.origin !== origin) throw new Error('left app');
          controls = explorer.controlsOf(await page.ariaSnapshotJSON({mode: 'ai'})).filter(c => c.ref &&
            (!c.url || explorer.where(c.url, origin))).slice(0, 50);
          for (const c of controls) {
            delete c.url;
            c.type = await page.getByRef(c.ref).getAttribute('type', {timeout: 500}).catch(() => null);
            c.name = c.name.slice(0, 100);
          }
          send(clean({path: url.pathname, controls, events: events.splice(0), frames: frames.splice(0),
            baseline: baseline.splice(0), db: fs.existsSync(db), empty, counts: counts(), marks, error}));
          const action = await next();
          if (action.end) break;
          error = null;
          if (recorder) { await mark(); marks = null; }
          try {
            if (action.op === 'home') await page.goto(origin);
            else if (action.op === 'back') await page.goBack();
            else if (action.op !== 'read') {
              const c = controls.find(c => c.ref === action.ref);
              if (!c) throw new Error('stale');
              const target = page.getByRef(c.ref);
              if (action.op === 'click') await target.click();
              else if (['email','password'].includes(action.op) && action.op === c.type)
                await target.fill(secrets[action.op]);
              else throw new Error('invalid action');
            }
          } catch (e) { error = e.name; }
        }
        finished = true;
      } finally { await browser.close(); }
    }, hide);
    const status = JSON.parse(fs.readFileSync(out + '/app-' + name + '.json'));
    send({finished, entered, state: status.state, reason: status.tail?.slice(0, 240), failure: status.between_error?.split('\n')[0].slice(0,120)});
    if (!finished) break;
  }
}
