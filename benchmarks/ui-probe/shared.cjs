'use strict';
// One pinned ConvertX run in Kiri. A trusted, fixed MCP script, no model arguments.
const {PassThrough} = require('node:stream');
const {setTimeout: sleep} = require('node:timers/promises');
const {controlsOf, where} = require('./explore.cjs');
const loginWall = require('./login_wall.cjs');
const pw = process.env.DAODAN_PLAYWRIGHT;
const {chromium} = require(pw);
const {tools} = require(pw + '/lib/coreBundle.js');
const {Client, StdioServerTransport} = require(pw + '/lib/utilsBundle.js');

exports.measure = async (origin, fixtures, recorder) => {
  const metrics = {intervals: [], leaked: false, pauses: 0, contextsRequested: 0};
  if (!recorder) return {error: 'missing recorder'};
  // utilsBundle exports the SDK's bidirectional stdio codec. Keep both streams in this process.
  const requests = new PassThrough(), responses = new PassThrough();
  const client = new Client({name: 'ui-shared', version: '1'});
  const secrets = {EMAIL: fixtures.email};
  const browser = await chromium.launch({headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage']});
  let server;
  try {
    const context = await browser.newContext({serviceWorkers: 'block'});
    const page = await context.newPage();
    const wall = loginWall.observe(page, origin);
    const login = async () => loginWall.judge({...await wall.read(), landed: where(page.url(), origin)})?.kind ?? null;
    const cdp = await context.newCDPSession(page);
    cdp.on('Debugger.paused', () => {
      metrics.pauses++;
      cdp.send('Debugger.resume').catch(() => {});
    });
    await cdp.send('Debugger.enable');
    await cdp.send('Profiler.enable');
    await cdp.send('Profiler.startPreciseCoverage', {callCount: true, detailed: true});
    server = await tools.createConnection({
      browser: {isolated: false}, network: {allowedOrigins: [origin]}, imageResponses: 'omit',
      snapshot: {mode: 'none'}, secrets,
    }, async () => { metrics.contextsRequested++; return context; });
    await server.connect(new StdioServerTransport(requests, responses));
    await client.connect(new StdioServerTransport(responses, requests));

    async function call(name, args) {
      metrics.stage = name;
      await cdp.send('Profiler.takePreciseCoverage');
      const before = await recorder.mark();
      const reply = await client.callTool({name, arguments: args});
      if (name === 'browser_click') await sleep(400);
      const after = await recorder.mark();
      const {result} = await cdp.send('Profiler.takePreciseCoverage');
      metrics.intervals.push({name, ok: before.ok && after.ok, sites: after.sites.length,
        appScripts: result.filter(s => s.url && where(s.url, origin)).length});
      metrics.leaked ||= Object.values(fixtures).some(value => JSON.stringify(reply).includes(value));
      if (reply.isError || metrics.leaked || context.pages().length !== 1 || context.pages()[0] !== page)
        throw new Error(name);
      return reply;
    }
    await call('browser_navigate', {url: origin + '/'});
    metrics.start = new URL(page.url()).pathname;
    metrics.loginBefore = await login();
    // Only the relay sets the private JSON switch. Use MCP's own snapshot as the sole source of refs.
    async function snapshot() {
      const reply = await call('browser_snapshot', {_meta: {json: true}});
      const controls = controlsOf(JSON.parse(reply.content[0].text).snapshot);
      const refs = new Map();
      for (const c of controls) {
        if (c.ref) refs.set(await page.getByRef(c.ref).getAttribute('type', {timeout: 500}), c.ref);
      }
      return refs;
    }
    const refs = await snapshot();
    const fields = ['email', 'password'];
    if (metrics.start !== '/setup' || !fields.every(key => refs.has(key))) throw new Error('setup');
    secrets.PASSWORD = fixtures.password;
    await call('browser_fill_form', {fields: fields.map(name => ({
      name, type: 'textbox', target: refs.get(name), value: name.toUpperCase()
    }))});
    metrics.filled = await Promise.all(fields.map(async name =>
      await page.getByRef(refs.get(name)).inputValue({timeout: 500}) === fixtures[name]));
    if (!metrics.filled.every(Boolean)) throw new Error('secret lookup');
    const submit = (await snapshot()).get('submit');
    if (!submit) throw new Error('submit');
    for (const eventName of ['click', 'submit'])
      await cdp.send('DOMDebugger.setEventListenerBreakpoint', {eventName});
    await call('browser_click', {target: submit});
    metrics.destination = new URL(page.url()).pathname;
    metrics.loginAfter = await login();
    delete metrics.stage;
  } catch (error) {
    metrics.error = error.name;
  } finally {
    await client.close().catch(() => {});
    if (server) await server.close().catch(() => {});
    await browser.close();
  }
  return metrics;
};
