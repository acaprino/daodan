'use strict';
// No external app argument. Use the actual browserPilot, including its context per visit.
const fs = require('node:fs');
const crypto = require('node:crypto');
const pw = require(process.env.DAODAN_PLAYWRIGHT);
const origin = 'http://localhost:3000';
const [kind, path] = process.argv.slice(2);
const proxy = { server: 'http://127.0.0.1:8091', bypass: '<-loopback>' };
const launch = pw.chromium.launch.bind(pw.chromium);
const digest = items => crypto.createHash('sha256').update(JSON.stringify(items.map(item =>
  JSON.stringify(item)).sort())).digest('hex');
let stage = 'start';
const serviceTrial = ['mixed-root', 'mixed-scope'].includes(kind);
const rootWorker = kind === 'mixed-root';
const logFile = '/dev/shm/toy-netlog.json';

// Playwright context events miss Chromium's own worker update. For these fixed
// pages only, use the browser network service's completed HTTP transactions.
// The toy accepts no headers, URLs or response text from outside this fixture.
function transactions(playwright, summary) {
  const stat = fs.lstatSync(logFile);
  if (!stat.isFile() || stat.nlink !== 1 || stat.size > 4 * 2 ** 20) throw new Error('size');
  const { constants, events } = JSON.parse(fs.readFileSync(logFile, 'utf8'));
  const codes = constants.logEventTypes;
  const paths = ['/', '/actions.js', '/cache', rootWorker ? '/sw.html' : '/sw/index.html', '/worker.js', '/echo'];
  const pending = new Map(), rows = [];
  for (const { type, source, params } of events) {
    if (type === codes.HTTP_TRANSACTION_SEND_REQUEST_HEADERS) {
      const line = params.line.trim();
      const file = paths.find(p => line === 'GET ' + (path === 'direct' ? '' : origin) + p + ' HTTP/1.1');
      if (!file || pending.has(source.id) || !params.headers.includes('Host: localhost:3000'))
        throw new Error('fixture request');
      pending.set(source.id, file);
    } else if (type === codes.HTTP_TRANSACTION_READ_RESPONSE_HEADERS) {
      if (!pending.has(source.id) || !['HTTP/1.0 200 OK', 'HTTP/1.1 200 OK'].includes(params.headers[0]))
        throw new Error('fixture reply');
      rows.push(['GET', origin + pending.get(source.id), 200]);
      pending.delete(source.id);
    }
  }
  if (pending.size || !rows.length) throw new Error('incomplete');
  const updates = rows.filter(r => r[1] === origin + '/worker.js');
  summary.contextMessages = playwright.length;
  summary.contextHistory = digest(playwright);
  summary.workerLoads = updates.length;
  // The actual transactions remain untouched, even if they fail this check.
  summary.eventParity = digest(rows) === digest([...playwright, ...updates.slice(1)]);
  return rows;
}

async function scriptCache() {
  const { scriptReader } = require('./explore.cjs');
  const api = await pw.request.newContext();
  const url = origin + '/actions.js';
  const data = {};
  try {
    for (const timing of ['serial', 'overlap', 'shared']) {
      let scripts = 0, maps = 0;
      const read = scriptReader({ get: async target => {
        if (target === url) ++scripts;
        else if (target === url + '.map') ++maps;
        else throw new Error('unexpected script');
        return api.get(target, { maxRedirects: 0 });
      } }, origin);
      const first = read(url);
      if (timing === 'serial') await first;
      const [a, b] = await Promise.all([first, timing === 'shared' ? first : read(url)]);
      const valid = a.text.length > 0 && a.text === b.text &&
        [a, b].every(r => r.map?.findEntry(1, 0)?.originalLine === 1);
      data[timing] = { scripts, maps, valid };
    }
    for (const name of ['Error', 'TimeoutError', 'AbortError']) {
      let failed = 0;
      const read = scriptReader({ get: async () => {
        ++failed;
        throw Object.assign(new Error('fixture'), { name });
      } }, origin);
      const next = scriptReader({ get: async () => ({ ok: () => true, text: async () => 'separate' }) }, origin);
      const [a, b, c] = await Promise.all([read(url), read(url), next(url)]);
      if (failed !== 1 || a !== b || a.text || a.map || c.text !== 'separate') throw new Error('reader isolation');
    }
    return data;
  } finally { await api.dispose(); }
}

async function pilot() {
  if (kind === 'script-cache') return scriptCache();
  let launches = 0, local = null;
  let exchanges = [];
  const extra = [];
  const http = require('node:http');
  const nodeTrial = kind === 'vite-node' || kind === 'vite-shared';
  const maps = kind === 'maps' || kind === 'mixed' || serviceTrial;
  const auxiliary = maps || nodeTrial;
  const mixed = {};
  const agent = path === 'node' || (nodeTrial && path === 'isolated')
    ? new http.Agent({ proxyEnv: { HTTP_PROXY: proxy.server } }) : null;
  const scripts = new Map();
  let reused = 0, callers = 0;
  let visits = 0, closed = 0, active = 0, peak = 0, reads = 0, missed = 0, foreign = 0;
  pw.chromium.launch = async opts => {
    ++launches;
    if (serviceTrial) {
      if (path !== 'direct')
        mixed.control = await require('./compare.cjs').networkControl('isolated', [3000, 3001, 8090, 8091]);
      opts = { ...opts, args: [...opts.args, '--log-net-log=' + logFile] };
    }
    const browser = await launch(path === 'direct' ? opts : { ...opts, proxy });
    // Independent context so the control cannot prime the pilot's browser cache.
    if (process.env.Z1_PORT) {
      const page = await browser.newPage({ javaScriptEnabled: false });
      try {
        const from = 'http://localhost:' + process.env.Z1_PORT + '/alias';
        const response = await page.goto(from, { timeout: 6000 });
        const redirect = response.request().redirectedFrom();
        local = response.url() === 'http://127.0.0.1:3000/' && response.status() === 200 &&
          redirect?.url() === from && (await redirect.response()).status() === 302 &&
          (await response.body()).length > 0;
      } catch { local = false; }
      finally { await page.close(); }
    }
    const create = browser.newContext.bind(browser);
    browser.newContext = async options => {
      const context = await create(options);
      ++visits;
      peak = Math.max(peak, ++active);
      context.once('close', () => { ++closed; --active; });
      if ((kind === 'mixed' || serviceTrial) && visits === 1) {
        const page = await context.newPage();
        const cdp = await context.newCDPSession(page);
        const cached = new Set(), cacheRequests = new Set();
        const network = [];
        let workers = 0;
        const observe = r => {
          if (r.fromServiceWorker()) ++workers;
          else network.push([r.request().method(), r.url(), r.status()]);
        };
        context.on('response', observe);
        cdp.on('Network.requestWillBeSent', e => {
          if (e.request.url === origin + '/cache') cacheRequests.add(e.requestId);
        });
        cdp.on('Network.requestServedFromCache', e => cached.add(e.requestId));
        cdp.on('Network.responseReceived', e => {
          if (e.response.fromDiskCache) cached.add(e.requestId);
        });
        await cdp.send('Network.enable');
        await page.goto(origin + (rootWorker ? '/sw.html' : '/sw/index.html'));
        if (serviceTrial && path === 'node') console.log('PILOT_ACTIVE');
        await page.evaluate(async root => {
          for (let i = 0; i < 2; ++i) await (await fetch('/cache')).text();
          await navigator.serviceWorker.register('/worker.js', root ? {} : { scope: '/sw/' });
          await navigator.serviceWorker.ready;
        }, rootWorker);
        await page.waitForFunction(() => !!navigator.serviceWorker.controller, null, { timeout: 10000 });
        mixed.replies = await page.evaluate(async () =>
          await (await fetch('/generated')).text() === 'local result' &&
          (await (await fetch('/echo')).text()).includes('Fixture'));
        await page.close();
        context.off('response', observe);
        mixed.hits = cached.size;
        mixed.workers = workers;
        // Only this fixture's two identical cache requests are eligible for a hit.
        const cache = network.filter(row => row[1] === origin + '/cache');
        if (cache.length !== 2 || cache.some(row => row[2] !== 200) || cacheRequests.size !== 2 ||
            [...cached].some(id => !cacheRequests.has(id))) throw new Error('cache control');
        exchanges.push(...network.filter(row => row !== cache[1] || !cached.size));
      }
      context.on('response', r => {
        const url = new URL(r.url());
        if (url.origin === origin) exchanges.push([r.request().method(), url.href, r.status()]);
        else ++foreign;
        if ((path === 'isolated' || nodeTrial) && url.origin === origin && r.request().resourceType() === 'script'
            && r.request().method() === 'GET' && r.status() === 200 && !scripts.has(url.href)) {
          scripts.set(url.href, nodeTrial ? true : r.text().catch(() => null));
        }
      });
      return context;
    };
    return browser;
  };
  // The driver also reads scripts outside Chromium. Count each read, including failures
  // it normally catches, so an unmapped function cannot silently pass a comparison.
  const request = pw.request.newContext.bind(pw.request);
  pw.request.newContext = async options => {
    const api = await request(path === 'client' ? { ...options, proxy: { server: proxy.server } } : options);
    const get = api.get.bind(api);
    const fetchScript = async (...args) => {
      ++reads;
      try {
        if (path === 'isolated' && !agent) {
          const text = await scripts.get(args[0]);
          if (typeof text !== 'string') throw new Error('script unavailable');
          ++reused;
          return { ok: () => true, text: async () => text };
        }
        if (maps && ![origin + '/actions.js', origin + '/actions.js.map'].includes(args[0])) {
          throw new Error('unexpected script');
        }
        if (nodeTrial && !scripts.has(args[0])) throw new Error('unobserved script');
        if (auxiliary && agent) {
          const response = await new Promise((resolve, reject) => {
            http.get(args[0], { agent, signal: AbortSignal.timeout(6000) }, resolve).on('error', reject);
          });
          extra.push(['GET', args[0], response.statusCode]);
          const text = await require('node:stream/consumers').text(response);
          if (response.statusCode !== 200) throw new Error('script status');
          return { ok: () => true, text: async () => text };
        }
        const response = auxiliary ? await get(args[0], { maxRedirects: 0 }) : await get(...args);
        if (auxiliary) extra.push(['GET', response.url(), response.status()]);
        if (!response.ok()) ++missed;
        return response;
      } catch (error) { ++missed; throw error; }
    };
    api.get = (...args) => {
      ++callers;
      return fetchScript(...args);
    };
    return api;
  };
  stage = 'driver';
  const { explore } = require('./explore.cjs');
  try {
    await explore({ address: origin + '/' }, '/tmp', 'toy', [], null, null);
    if (serviceTrial) {
      stage = 'transactions';
      exchanges = transactions(exchanges, mixed);
    }
  } finally {
    agent?.destroy();
    if (serviceTrial && fs.existsSync(logFile)) fs.unlinkSync(logFile);
  }
  if (serviceTrial) mixed.removed = !fs.existsSync(logFile);
  const result = JSON.parse(fs.readFileSync('/tmp/explore-toy.json', 'utf8'));
  const queries = { v: 0, t: 0, other: 0 };
  for (const [, href] of exchanges) {
    for (const key of new URL(href).searchParams.keys()) ++queries[key === 'v' || key === 't' ? key : 'other'];
  }
  const list = result.pages.flatMap(p => p.controls.filter(c => c.state === 'pressed').map(c =>
    [p.url, c.name, c.handler || null, (c.calls || []).map(f => [f.url, f.source, f.line, f.name]).sort()]));
  return { ...result.totals, ...mixed, fingerprint: digest(list), functions: list.reduce((n, c) => n + c[3].length, 0),
    ...(process.env.Z1_TRIAL ? { launches, local, path } : {}),
    ...(auxiliary ? { callers, extra: extra.length, combined: digest([...exchanges, ...extra]) } : {}),
    mapped: list.flatMap(c => c[3]).filter(fn => fn[1]).length, gaps: result.gaps.map(g => g.kind).sort(),
    visits, closed, peak, reads, reused, missed, foreign, queries, messages: exchanges.length, history: digest(exchanges),
    routes: digest(exchanges.map(([m, u, s]) => [m, new URL(u).pathname, s])) };
}

async function routing() {
  const browser = await launch({ args: ['--no-sandbox', '--disable-dev-shm-usage'],
    ...(path === 'direct' || path === 'archive' ? {} : { proxy }) });
  const files = [];
  const exchanges = [];
  let hits = 0, workers = 0;
  async function observedPage(ctx) {
    const page = await ctx.newPage();
    if (!['routing', 'redirects', 'archive', 'worker'].includes(kind)) return page;
    const cdp = await ctx.newCDPSession(page);
    const requests = new Map(), cached = new Set();
    function response(id, reply) {
      if (new URL(reply.url).origin !== origin) return;
      if (reply.fromServiceWorker) ++workers;
      else if (reply.fromDiskCache || cached.has(id)) ++hits;
      else exchanges.push([requests.get(id)?.method, reply.url, reply.status]);
    }
    cdp.on('Network.requestWillBeSent', ({ requestId, request, redirectResponse }) => {
      // Chromium reuses the request id across a redirect.
      if (redirectResponse) response(requestId, redirectResponse);
      cached.delete(requestId);
      requests.set(requestId, request);
    });
    cdp.on('Network.requestServedFromCache', e => cached.add(e.requestId));
    cdp.on('Network.responseReceived', e => response(e.requestId, e.response));
    await cdp.send('Network.enable');
    return page;
  }
  function context() {
    if (path !== 'archive') return browser.newContext();
    const file = '/recordings/' + (files.length + 1) + '.har';
    files.push(file);
    return browser.newContext({ recordHar: { path: file, mode: 'full', content: 'embed', urlFilter: origin + '/**' } });
  }
  const destinations = [];
  const visit = async route => {
    const ctx = await context();
    try {
      const page = await observedPage(ctx);
      const response = await page.goto(origin + route, { timeout: 10000 });
      if (kind === 'redirects' && (route === '/alias' || route === '/port')) {
        const authority = route === '/alias' ? '127.0.0.1:3000' : 'localhost:3001';
        const previous = response.request().redirectedFrom();
        destinations.push(response.url() === 'http://' + authority + '/wrong' &&
          previous?.url() === origin + route && (await previous.response())?.status() === 302 &&
          (await response.text()) === 'Fixture ' + authority);
      }
      return response.status();
    } finally { await ctx.close(); }
  };
  try {
    stage = 'redirect';
    const initial = await context();
    const page = await observedPage(initial);
    if (kind === 'worker') {
      stage = 'service worker';
      const actual = [];
      initial.on('response', r => {
        if (!r.fromServiceWorker()) actual.push([r.request().method(), r.url(), r.status()]);
      });
      await page.goto(origin + '/sw.html');
      await page.evaluate(async () => {
        await navigator.serviceWorker.register('/worker.js');
        await navigator.serviceWorker.ready;
      });
      await page.waitForFunction(() => !!navigator.serviceWorker.controller, null, { timeout: 10000 });
      const replies = await page.evaluate(async () => {
        const local = await fetch('/generated'), forwarded = await fetch('/echo');
        return { local: local.status === 200 && await local.text() === 'local result',
          forwarded: forwarded.status === 200 && (await forwarded.text()).includes('Fixture') };
      });
      await initial.close();
      return { ...replies, workers, pageNetwork: exchanges.length, network: actual.length, history: digest(actual) };
    }
    const route = await page.goto(origin + '/start');
    if (path === 'pending') {
      const received = await page.evaluate(async () => {
        const results = await Promise.all(Array.from({ length: 24 }, async (_, i) => {
          const response = await fetch('/document/' + i);
          return response.status === 200 && (await response.text()).length >= 32000;
        }));
        return results.filter(Boolean).length;
      });
      return { received };
    }
    if (path === 'visit') {
      console.log('VISIT_READY');
      await page.waitForTimeout(1200);
      try {
        await page.goto(origin + '/after', { timeout: 6000 });
        return { stopped: false };
      } catch (error) {
        return { stopped: error.message.includes('ERR_PROXY_CONNECTION_FAILED') };
      }
    }
    stage = 'cache';
    const responses = await page.evaluate(async () => {
      const result = [];
      for (const address of ['/cache', '/cache', '/echo', '/echo', '/echo']) {
        const init = result.length === 4 ? { method: 'POST', body: 'fixed' } : {};
        const answer = await fetch(address, init);
        result.push(answer.status);
        await answer.text();
      }
      return result;
    });
    await initial.close();
    stage = 'overlap';
    const concurrent = await Promise.all([visit('/race'), visit('/race')]);
    stage = 'other origins';
    const alias = await visit('/alias'), port = await visit('/port'), denied = await visit('/external');
    let tls = false;
    try { await visit('/secure'); } catch (error) {
      tls = error.message.includes('ERR_TUNNEL_CONNECTION_FAILED');
    }
    const result = { redirect: route.status(), responses, concurrent, alias, port, denied, tls };
    for (const file of files) fs.chmodSync(file, 0o444);
    if (kind === 'redirects') {
      result.destinations = destinations;
      if (path !== 'direct') {
        result.control = await require('./compare.cjs').networkControl('isolated', [3000, 3001, 8090, 8091]);
        const check = await browser.newPage();
        result.undeclared = (await check.goto('http://127.0.0.1:3001/undeclared', { timeout: 10000 })).status();
        await check.close();
      }
    }
    if (['routing', 'redirects', 'archive'].includes(kind)) {
      Object.assign(result, { hits, workers, network: exchanges.length, history: digest(exchanges) });
      stage = 'approved registry';
      const registry = await browser.newPage();
      try {
        const reply = await registry.goto('https://registry.npmjs.org/playwright-core/1.64.1', { timeout: 15000 });
        result.permitted = reply.status();
      } catch { result.permitted = null; }
    }
    return result;
  } finally { await browser.close(); }
}

const task = ['routing', 'redirects', 'archive', 'interrupt', 'pending', 'worker'].includes(kind) ? routing : pilot;
task().then(report => console.log(JSON.stringify(report))).catch(error => {
  const reason = ['ERR_PROXY_CONNECTION_FAILED', 'ERR_TUNNEL_CONNECTION_FAILED', 'ERR_CONNECTION_REFUSED',
    'ERR_TIMED_OUT', 'ERR_HTTP_RESPONSE_CODE_FAILURE', 'Timeout', 'ENOENT', 'fixture request', 'fixture reply',
    'incomplete', 'size'].find(v => error.message.includes(v));
  console.log(JSON.stringify({ stage, reason: reason || 'other' }));
  process.exitCode = 2;
}).finally(() => process.exit(process.exitCode || 0));
