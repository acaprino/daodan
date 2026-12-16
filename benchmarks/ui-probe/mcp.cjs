'use strict';
// Exercise the bundled server and SDK in Kiri, with the same Chromium as the direct arm.
// The pinned --init-page callback gives structured refs without parsing a text snapshot.
const fs = require('node:fs');
const {setTimeout: sleep} = require('node:timers/promises');
const {controlsOf} = require('./explore.cjs');
const pw = process.env.DAODAN_PLAYWRIGHT;

exports.default = async ({page}) => {
  const file = process.env.PROBE_FILE;
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('Debugger.enable');
  cdp.on('Debugger.paused', () => {
    fs.appendFileSync(file + '.events', 'click\n');
    cdp.send('Debugger.resume').catch(() => {});
  });
  await cdp.send('DOMDebugger.setEventListenerBreakpoint', {eventName: 'click'});
  page.on('load', async () => {
    try {
      const controls = controlsOf(await page.ariaSnapshotJSON({mode: 'ai'}));
      const fields = [];
      for (const c of controls) {
        if (c.ref) fields.push({ref: c.ref, type: await page.getByRef(c.ref).getAttribute('type', {timeout: 500})});
      }
      fs.writeFileSync(file, JSON.stringify({path: new URL(page.url()).pathname, fields}));
    } catch (e) { fs.writeFileSync(file, JSON.stringify({error: e.name})); }
  });
};

exports.measure = async (origin, secrets, recorder) => {
  const {Client, StdioClientTransport} = require(pw + '/lib/utilsBundle.js');
  const folder = fs.mkdtempSync('/tmp/ui-mcp-'), file = folder + '/seen';
  fs.writeFileSync(folder + '/test.env', 'EMAIL=' + secrets.email + '\nPASSWORD=' + secrets.password + '\n', {mode: 0o600});
  const [shell] = fs.globSync(process.env.PLAYWRIGHT_BROWSERS_PATH + '/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell');
  if (!shell) throw new Error('headless shell unavailable');
  fs.mkdirSync(folder + '/work');
  const transport = new StdioClientTransport({command: process.execPath, cwd: folder + '/work',
    env: {...process.env, PROBE_FILE: file},
    args: [pw + '/cli.js', 'mcp', '--headless', '--no-sandbox', '--isolated', '--image-responses', 'omit',
      '--allowed-origins', origin, '--caps', 'testing', '--secrets', folder + '/test.env',
      '--executable-path', shell, '--init-page', __filename]});
  const client = new Client({name: 'ui-probe', version: '1'});
  const metrics = {calls: [], leaked: false};
  const call = async (name, args) => {
    if (recorder) await recorder.mark();
    const start = Date.now();
    const result = await client.callTool({name, arguments: args});
    const text = JSON.stringify(result);
    metrics.leaked ||= Object.values(secrets).some(v => text.includes(v));
    metrics.calls.push([name, Date.now()-start, text.length, !!result.isError]);
    if (recorder) {
      const after = await recorder.mark();
      (metrics.intervals ??= []).push({tool: name, ok: after.ok, sites: after.sites.length});
    }
    if (result.isError) {
      if (!metrics.leaked) metrics.reason = result.content?.[0]?.text?.slice(0, 240);
      throw new Error(name);
    }
    return text;
  };
  async function loaded() {
    for (let i=0; i<50 && !fs.existsSync(file); i++) await sleep(100);
    return JSON.parse(fs.readFileSync(file));
  }
  try {
    await client.connect(transport);
    const {tools} = await client.listTools();
    metrics.locator = tools.some(t => t.name === 'browser_generate_locator');
    const text = await call('browser_navigate', {url: origin + '/'});
    const before = await loaded();
    metrics.start = before.path;
    metrics.hook = before.error || before.fields?.map(f => f.type);
    if (before.path !== '/setup') throw new Error('setup');
    const ref = type => before.fields.find(f => f.type === type).ref;
    const types = ['email', 'password', 'submit'];
    metrics.refs = types.map(type => text.includes('ref=' + ref(type)));
    const snapshot = await call('browser_snapshot', {});
    metrics.explicitRefs = types.map(type => snapshot.includes('ref=' + ref(type)));
    if (metrics.locator) {
      for (const type of types) await call('browser_generate_locator', {target: ref(type)});
    }
    await call('browser_fill_form', {fields: types.slice(0,2).map(type => ({
      name: type, type: 'textbox', target: ref(type), value: type.toUpperCase()}))});
    fs.unlinkSync(file);
    await call('browser_click', {target: ref('submit')});
    metrics.destination = (await loaded()).path;
    metrics.paused = fs.existsSync(file + '.events');
  } catch (error) {
    metrics.error = error.name;
    metrics.stage = metrics.calls.at(-1)?.[0] || 'connect';
  } finally {
    await client.close().catch(() => {});
    fs.rmSync(folder, {recursive: true, force: true});
  }
  return metrics;
};
