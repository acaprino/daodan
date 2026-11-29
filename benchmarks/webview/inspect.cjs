'use strict';
// The same questions as `pilot.cjs` by two other ways (plan step T3.B.16.4), prints `RESULT <json>`:
//   node inspect.cjs <app binary> http    the app alone with WebKitGTK's remote inspector (`WEBKIT_INSPECTOR_HTTP_SERVER`), no WebDriver
//   node inspect.cjs <command> dev        the project's development command, its window with the same inspector
//   node inspect.cjs <app binary> wrap    a WebDriver session, `fetch` and `XMLHttpRequest` wrapped in the page before the press
const { spawn } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const result = { events: {}, errors: [], answers: {} };
const [binary, variant] = process.argv.slice(2);

function started(command, args, more) {
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'tauri-'));
  const child = spawn(command, args, { detached: true, env: { ...process.env, XDG_DATA_HOME: `${profile}/data`, XDG_CONFIG_HOME: `${profile}/config`,
    XDG_CACHE_HOME: `${profile}/cache`, ...more } });
  const held = { said: '' };
  for (const stream of [child.stdout, child.stderr]) stream.on('data', chunk => { held.said = (held.said + chunk).slice(-3000); });
  held.close = () => { try { process.kill(-child.pid, 'SIGKILL'); } catch (error) { /* gone */ } fs.rmSync(profile, { recursive: true, force: true }); };
  return held;
}

function inspector(url) {
  const socket = new WebSocket(url), pending = new Map(), listeners = [];
  let next = 1, target = null;
  const take = message => {
    if (message.id && pending.has(message.id)) { pending.get(message.id)(message); pending.delete(message.id); }
    if (message.method) { result.events[message.method] = (result.events[message.method] || 0) + 1; for (const one of listeners) one(message); }
  };
  socket.onmessage = event => {
    const message = JSON.parse(event.data);
    if (message.method === 'Target.targetCreated') { if (message.params.targetInfo.type === 'page') target = message.params.targetInfo.targetId; }
    else if (message.method === 'Target.dispatchMessageFromTarget') take(JSON.parse(message.params.message));
    else take(message);
  };
  socket.onerror = event => result.errors.push(`socket: ${event.message || event.type}`);
  const send = (method, params = {}) => new Promise(resolve => {
    const id = next++;
    pending.set(id, resolve);
    const inner = JSON.stringify({ id, method, params });
    socket.send(target ? JSON.stringify({ id: 100000 + id, method: 'Target.sendMessageToTarget', params: { targetId: target, message: inner } }) : inner);
    setTimeout(() => { if (pending.delete(id)) resolve({ error: { message: 'no answer in 5 s' } }); }, 5000);
  });
  const opened = async () => { for (let i = 0; i < 160 && !target; i++) await sleep(50); };
  return { opened, send, on: listener => listeners.push(listener), target: () => target };
}

async function http() {
  const dev = variant === 'dev', began = Date.now();
  const app = started(...(dev ? ['sh', ['-c', binary]] : [binary, []]), { WEBKIT_INSPECTOR_HTTP_SERVER: '127.0.0.1:9230' });
  try {
    let page = '', sockets = [];
    for (let i = 0; i < (dev ? 8000 : 200) && !sockets.length; i++) { // a development window compiles first
      page = await fetch('http://127.0.0.1:9230/').then(answer => answer.text()).catch(() => '');
      sockets = [...page.matchAll(/\/socket\/[^'"<>\s]+/g)].map(match => match[0]); // a listing written for a person: the socket's path
      if (!sockets.length) await sleep(50);
    }
    result.listed_after_seconds = (Date.now() - began) / 1000;
    result.page = page.replace(/\s+/g, ' ').slice(-400);
    result.sockets = sockets;
    if (dev) await sleep(4000);
    if (!sockets.length) return;
    const held = inspector(`ws://127.0.0.1:9230${sockets[0]}`);
    await held.opened();
    result.target = held.target();
    const scripts = new Map(), pauses = [], requests = [];
    held.on(({ method, params }) => {
      if (method === 'Debugger.scriptParsed') scripts.set(params.scriptId, { url: params.url, map: (params.sourceMapURL || '').slice(0, 40) || null });
      if (method === 'Debugger.paused') { pauses.push(params); held.send('Debugger.resume'); }
      if (method === 'Network.requestWillBeSent') requests.push({ method: params.request.method, url: params.request.url, type: params.type });
    });
    const ask = async (name, method, params) => {
      const said = await held.send(method, params);
      result.answers[name] = said.error ? said.error.message : 'ok';
      return said.result;
    };
    for (const [method, params] of [['Runtime.enable'], ['Debugger.enable'], ['Network.enable'], ['Page.enable'], ['DOM.enable'],
      ['Debugger.setBreakpointsActive', { active: true }],
      ['Debugger.setShouldBlackboxURL', { url: 'node_modules', shouldBlackbox: true, caseSensitive: true, isRegex: true }],
      ['Runtime.enableControlFlowProfiler']]) await ask(method, method, params);
    await ask('reload', 'Page.reload', {});
    await sleep(dev ? 6000 : 1500);
    result.retargeted = held.target();
    const { root } = (await ask('document', 'DOM.getDocument', {})) || {};
    result.controls = [];
    if (root) {
      const all = await ask('nodes', 'DOM.querySelectorAll', { nodeId: root.nodeId, selector: 'body *' });
      const at = Date.now();
      for (const nodeId of (all && all.nodeIds) || []) {
        const said = await held.send('DOM.getAccessibilityPropertiesForNode', { nodeId });
        if (said.result) { const p = said.result.properties; result.controls.push({ role: p.role, label: p.label, ignored: p.ignored, hidden: p.hidden, disabled: p.disabled }); }
        else result.controls.push(said.error.message);
      }
      result.accessibility_ms_per_node = result.controls.length ? (Date.now() - at) / result.controls.length : null;
    }
    for (const eventName of ['click', 'submit']) await ask(`break on ${eventName}`, 'DOMDebugger.setEventBreakpoint', { breakpointType: 'listener', eventName });
    const blocks = async () => {
      const found = [];
      for (const [sourceID, script] of scripts) {
        if (!script.url || script.url.startsWith('user-script') || script.url.includes('node_modules') || script.url.includes('/@')) continue; // the project's own alone
        const said = await held.send('Runtime.getBasicBlocks', { sourceID });
        found.push(said.result ? { url: script.url, blocks: said.result.basicBlocks.length,
          executed: said.result.basicBlocks.filter(b => b.hasExecuted).map(b => [b.startOffset, b.endOffset, b.executionCount]).slice(0, 12) }
          : { url: script.url, error: said.error && said.error.message });
      }
      return found;
    };
    result.before = await blocks();
    requests.length = 0;
    const evaluate = async (name, expression) => { const said = await ask(name, 'Runtime.evaluate', { expression, returnByValue: true, emulateUserGesture: true }); return said && said.result && said.result.value; };
    result.location = await evaluate('where', 'location.href');
    result.text = await evaluate('text', 'document.body.innerText.slice(0, 300)');
    await evaluate('fill', '(document.querySelector("input") || {}).value = "test"');
    await evaluate('listen', 'document.addEventListener("click", event => { window.__trusted = event.isTrusted; }, true)');
    await evaluate('press', 'document.querySelector("button").click()');
    await sleep(1000);
    result.answer = await evaluate('answer', '(document.querySelector("#greet-msg") || {}).textContent');
    result.trusted = await evaluate('trusted', 'window.__trusted');
    result.after = await blocks();
    result.pauses = pauses.map(pause => ({ reason: pause.reason, data: pause.data,
      frames: pause.callFrames.slice(0, 3).map(frame => ({ name: frame.functionName, url: (scripts.get(frame.location.scriptId) || {}).url, location: frame.location, keys: Object.keys(frame) })) }));
    Object.assign(result, { requests, scripts: [...scripts.values()].slice(0, 20) });
    result.maps = [...scripts.values()].filter(script => script.url && !script.url.startsWith('user-script') && !script.url.includes('node_modules')).map(script => [script.url, (script.map || '').slice(0, 60)]).slice(0, 20);
    const source = [...scripts].find(([, script]) => script.url.endsWith('main.js'));
    if (source) result.source = ((await held.send('Debugger.getScriptSource', { scriptId: source[0] })).result || {}).scriptSource;
  } finally { result.app_said = app.said.slice(-400); app.close(); }
  if (dev) return;
  const many = Date.now(); // four at once, as the exploration's workers
  const held = [0, 1, 2, 3].map(i => started(binary, [], { WEBKIT_INSPECTOR_HTTP_SERVER: `127.0.0.1:${9300 + i}` }));
  const listed = await Promise.all([0, 1, 2, 3].map(async i => {
    for (let n = 0; n < 200; n++) { const page = await fetch(`http://127.0.0.1:${9300 + i}/`).then(a => a.text()).catch(() => ''); if (page.includes('/socket/')) return true; await sleep(50); }
    return false;
  }));
  result.four_at_once = { seconds: (Date.now() - many) / 1000, listed };
  for (const one of held) one.close();
}

async function wrap() {
  const { Builder, By } = require('selenium-webdriver');
  const server = started('tauri-driver', ['--port', '4444', '--native-port', '4445'], {});
  try {
    for (let i = 0; i < 100; i++) { try { await fetch('http://127.0.0.1:4444/status'); break; } catch (error) { await sleep(50); } }
    const driver = await new Builder().usingServer('http://127.0.0.1:4444/')
      .withCapabilities({ browserName: 'wry', 'tauri:options': { application: binary } }).build();
    result.capabilities = [...(await driver.getCapabilities()).keys()].map(key => key);
    await driver.executeScript(`
      document.addEventListener('click', event => { window.__trusted = event.isTrusted; }, true);
      window.__seen = [];
      const was = window.fetch;
      window.fetch = function (input, init) { window.__seen.push({ url: String(input && input.url || input), method: init && init.method || 'GET', stack: new Error().stack }); return was.apply(this, arguments); };
      const open = XMLHttpRequest.prototype.open;
      XMLHttpRequest.prototype.open = function (method, url) { window.__seen.push({ url: String(url), method, stack: new Error().stack }); return open.apply(this, arguments); };`);
    await (await driver.findElement(By.css('input'))).sendKeys('test');
    await (await driver.findElement(By.css('button'))).click();
    await sleep(1000);
    result.answer = await driver.executeScript('return document.querySelector("#greet-msg").textContent');
    result.trusted = await driver.executeScript('return window.__trusted');
    result.seen = await driver.executeScript('return window.__seen');
    result.resource_timing = await driver.executeScript('return performance.getEntriesByType("resource").map(e => [e.initiatorType, e.name])');
    await driver.quit();
  } finally { server.close(); }
}

const say = () => { console.log(`RESULT ${JSON.stringify(result)}`); process.exit(0); };
const LIMIT = variant === 'dev' ? 500 : 120;
setTimeout(() => { result.errors.push(`no answer within ${LIMIT} s`); say(); }, LIMIT * 1000);
({ http, wrap, dev: http })[variant]().catch(error => result.errors.push(String((error && error.stack) || error).slice(0, 600))).then(say);
