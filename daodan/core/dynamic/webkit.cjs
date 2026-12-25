'use strict';
// A WebKitGTK window as the exploration drives a page (`explore.cjs`), through WebKit's own remote Web Inspector
// (`WEBKIT_INSPECTOR_HTTP_SERVER`, WebKitGTK's since 2.38): `windowOf(port, seconds)` connects to the first window the app
// lists on that port and gives `{page, context, close}`, with the calls of Playwright's page and of a CDP session the
// exploration makes, said in WebKit's protocol. Runs INSIDE the container.
// Evaluated (`https://github.com/acaprino/daodan/blob/3e5513e9/benchmarks/webview/README.md`, «Il pilota di Tauri»): `tauri-driver` (WebKitWebDriver) gives no handler and no
// function that ran, and its session does not open beside this inspector; Playwright drives a WebKit of its own, not an app's.
// Declared limits: the press is a `click()` with the events a pointer sends before it, under the protocol's emulated user
// gesture, not the pointer's own (`isTrusted` is false); the first window alone; no control inside a shadow root or a frame;
// the functions that ran have no name, their place says which they are.
const LISTED = /\/socket\/[^'"<>\s]+\/WebPage/; // the listing is a page for a person: the socket's path is an address in it, with no grammar
const ANSWER = 10000; // ms a command of the protocol has to answer
const STILL = 500; // ms with no request under way: the network is idle
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

// Where the inspector of an app's first window answers, null while it lists none.
async function listed(port) {
  try { return (LISTED.exec(await (await fetch(`http://127.0.0.1:${port}/`)).text()) || [null])[0]; } catch (error) { return null; }
}

// The inspector's protocol over its socket: the commands go to the page's target, whose answers and events come wrapped.
function connect(url) {
  const socket = new WebSocket(url), pending = new Map(), listeners = new Map();
  let next = 1, target = null, closed = false, found, lost;
  const ready = new Promise((resolve, reject) => { found = resolve; lost = reject; });
  const end = why => {
    closed = true;
    lost(new Error(why));
    for (const held of pending.values()) held.reject(new Error(why));
    pending.clear();
  };
  ready.catch(() => {});
  socket.onerror = () => end('the window\'s inspector did not answer');
  socket.onclose = () => end('the window closed');
  const take = message => {
    if (message.id === undefined) {
      for (const listener of listeners.get(message.method) || []) {
        try { listener(message.params); } catch (error) { process.stderr.write(`webkit listener error (${message.method}): ${error?.message || error}\n`); }
      }
      return;
    }
    const held = pending.get(message.id);
    if (!held) return;
    pending.delete(message.id);
    if (message.error) held.reject(new Error(`${held.method}: ${message.error.message}`)); else held.resolve(message.result || {});
  };
  socket.onmessage = ({ data }) => {
    try {
      const { method, params } = JSON.parse(data);
      if (method === 'Target.targetCreated' && params.targetInfo.type === 'page' && !params.targetInfo.isProvisional) { target = params.targetInfo.targetId; found(); }
      else if (method === 'Target.didCommitProvisionalTarget') target = params.newTargetId;
      else if (method === 'Target.dispatchMessageFromTarget' && params.targetId === target) take(JSON.parse(params.message));
    } catch (error) { process.stderr.write(`webkit message error: ${error?.message || error}\n`); }
  };
  return { ready, close: () => socket.close(),
    on: (method, listener) => listeners.set(method, [...(listeners.get(method) || []), listener]),
    send: (method, params = {}) => new Promise((resolve, reject) => {
      if (closed) { reject(new Error('the window closed')); return; }
      const id = next++;
      const timer = setTimeout(() => { if (pending.delete(id)) reject(new Error(`${method}: no answer in ${ANSWER / 1000} s`)); }, ANSWER);
      const done = settle => value => { clearTimeout(timer); settle(value); };
      pending.set(id, { method, resolve: done(resolve), reject: done(reject) });
      socket.send(JSON.stringify({ id: -id, method: 'Target.sendMessageToTarget',
        params: { targetId: target, message: JSON.stringify({ id, method, params }) } }));
    }) };
}

// The functions that ran between two readings of a script's `Runtime.getBasicBlocks`, as the ranges V8's coverage gives: the list
// holds the script's blocks, which do not overlap, with how many times each ran, and its functions, so a function is a range
// that holds another (or is there twice, the function and its one block). A function ran when a count changed whose
// innermost function it is.
function functionsRan(blocks, before) {
  const key = block => `${block.startOffset}-${block.endOffset}`, real = blocks.filter(block => block.endOffset > block.startOffset);
  const counted = list => { const sum = new Map(); for (const block of list) sum.set(key(block), (sum.get(key(block)) || 0) + (block.hasExecuted ? block.executionCount : 0)); return sum; };
  const was = counted(before), is = counted(real), twice = new Set(), seen = new Set();
  for (const block of real) { if (seen.has(key(block))) twice.add(key(block)); seen.add(key(block)); }
  const holds = (outer, inner) => outer.startOffset <= inner.startOffset && outer.endOffset >= inner.endOffset && key(outer) !== key(inner);
  const distinct = [...new Map(real.map(block => [key(block), block])).values()];
  const functions = distinct.filter(one => twice.has(key(one)) || distinct.some(other => holds(one, other)))
    .sort((a, b) => (a.endOffset - a.startOffset) - (b.endOffset - b.startOffset));
  const ran = new Map();
  for (const block of distinct) {
    const count = is.get(key(block)) - (was.get(key(block)) || 0);
    if (count <= 0) continue;
    const inner = functions.find(one => key(one) === key(block) || holds(one, block));
    if (inner) ran.set(key(inner), { startOffset: inner.startOffset, endOffset: inner.endOffset, count: Math.max(count, (ran.get(key(inner)) || { count: 0 }).count) });
  }
  return [...ran.values()];
}

// Run in the page, on an element.
const FILL = (element, text) => {
  element.focus();
  // the prototype's setter: a framework that keeps its field's value under its own sees this one as a person's
  Object.getOwnPropertyDescriptor(Object.getPrototypeOf(element), 'value').set.call(element, text);
  element.dispatchEvent(new InputEvent('input', { bubbles: true }));
  element.dispatchEvent(new Event('change', { bubbles: true }));
};
const CHOOSE = (element, wanted) => {
  if (typeof wanted === 'string') element.value = wanted; else element.selectedIndex = wanted.index;
  for (const name of ['input', 'change']) element.dispatchEvent(new Event(name, { bubbles: true }));
};
const VISIBLE = element => { const box = element.getBoundingClientRect(); return element.checkVisibility({ visibilityProperty: true, opacityProperty: true }) && box.width > 0 && box.height > 0; };
const ENABLED = element => !element.matches(':disabled') && element.getAttribute('aria-disabled') !== 'true';
const PRESS = element => {
  element.scrollIntoView({ block: 'center', inline: 'center' });
  const box = element.getBoundingClientRect(), clientX = box.x + box.width / 2, clientY = box.y + box.height / 2;
  const top = document.elementFromPoint(clientX, clientY);
  if (top && !element.contains(top) && !top.contains(element) && !(element.labels && [...element.labels].some(label => label.contains(top)))) {
    throw new Error(`<${top.localName}> intercepts pointer events`);
  }
  const how = { bubbles: true, cancelable: true, composed: true, clientX, clientY, button: 0, pointerType: 'mouse', isPrimary: true };
  for (const name of ['pointerdown', 'mousedown', 'pointerup', 'mouseup']) {
    element.dispatchEvent(new (name.startsWith('pointer') ? PointerEvent : MouseEvent)(name, how));
  }
  element.click();
};
// Before a page's own scripts: a dialog is dismissed at once, as the browser's are, and its kind kept.
const DIALOGS = `window.__daodanDialogs = [];
for (const [name, answer] of [['alert', undefined], ['confirm', false], ['prompt', null]]) {
  window[name] = () => { window.__daodanDialogs.push(name); return answer; };
}`;

async function windowOf(port, seconds) {
  const until = Date.now() + seconds * 1000;
  let path = null;
  while (!(path = await listed(port))) { if (Date.now() > until) throw new Error(`no window in ${seconds} s`); await sleep(50); }
  const session = connect(`ws://127.0.0.1:${port}${path}`), { send, on } = session;
  await Promise.race([session.ready, sleep(ANSWER).then(() => { throw new Error('the window\'s inspector named no page'); })]);

  const said = new Map(), scripts = new Map(), requests = new Map(), underway = new Set();
  let current = '', main = null, changed = Date.now(), counted = new Map();
  const emit = (name, value) => {
    for (const listener of said.get(name) || []) {
      try { listener(value); } catch (error) { process.stderr.write(`webkit event error (${name}): ${error?.message || error}\n`); }
    }
  };
  on('Debugger.scriptParsed', script => scripts.set(script.scriptId, script));
  on('Debugger.globalObjectCleared', () => { scripts.clear(); counted = new Map(); }); // a page loaded again: its scripts and counts are new
  on('Console.messageAdded', ({ message }) => { if (message.source === 'javascript' && message.level === 'error') emit('pageerror', { message: message.text }); });
  on('Network.requestWillBeSent', ({ requestId, request, type, frameId }) => {
    const made = { resourceType: () => String(type || '').toLowerCase(), method: () => request.method, url: () => request.url,
      isNavigationRequest: () => type === 'Document', frame: () => (frameId === main ? frame : {}), postData: () => request.postData || null };
    requests.set(requestId, made);
    underway.add(requestId);
    changed = Date.now();
    emit('request', made);
  });
  const ended = requestId => { underway.delete(requestId); changed = Date.now(); };
  on('Network.responseReceived', ({ requestId, response }) => {
    const headers = Object.fromEntries(Object.entries(response.headers || {}).map(([name, value]) => [name.toLowerCase(), value]));
    const made = requests.get(requestId);
    if (made) emit('response', { request: () => made, url: () => response.url || made.url(), status: () => response.status, headers: () => headers });
  });
  on('Network.loadingFinished', ({ requestId }) => ended(requestId));
  on('Network.loadingFailed', ({ requestId, errorText, canceled }) => {
    ended(requestId);
    const made = requests.get(requestId);
    if (made) {
      made.failure = () => ({ errorText: canceled ? 'net::ERR_ABORTED' : errorText });
      emit('requestfailed', made);
    }
  });

  const value = ({ result, wasThrown }) => {
    if (wasThrown) throw new Error(result.description || String(result.value));
    return result.value;
  };
  const evaluate = async expression => value(await send('Runtime.evaluate', { expression, returnByValue: true, emulateUserGesture: true }));
  const element = object => ({
    call: async (fn, ...args) => value(await send('Runtime.callFunctionOn', { objectId: await object(), returnByValue: true, emulateUserGesture: true,
      functionDeclaration: `function (...given) { return (${fn})(this, ...given); }`, arguments: args.map(one => ({ value: one })) })) });
  // where the page is and the dialogs it asked since the last look
  const look = async () => {
    const [url, dialogs] = await evaluate('[location.href, (window.__daodanDialogs || []).splice(0)]');
    current = url;
    for (const kind of dialogs) emit('dialog', { type: () => kind, dismiss: async () => {} });
  };
  const byRef = nodeId => {
    let held = null;
    const { call } = element(async () => (held = held || (await send('DOM.resolveNode', { nodeId })).object.objectId));
    return { isVisible: () => call(VISIBLE), isEnabled: () => call(ENABLED), evaluate: fn => call(fn), click: async () => { await call(PRESS); await look(); } };
  };
  const locator = selector => {
    const first = (fn, ...args) => evaluate(`(${fn})(${[`document.querySelector(${JSON.stringify(selector)})`, ...args.map(one => JSON.stringify(one))].join(', ')})`);
    return { evaluateAll: fn => evaluate(`(${fn})([...document.querySelectorAll(${JSON.stringify(selector)})])`),
      check: () => first(one => { if (!one.checked) one.click(); }), fill: text => first(FILL, text), selectOption: wanted => first(CHOOSE, wanted) };
  };
  const frame = { parentFrame: () => null, locator };
  const page = { url: () => current, locator, getByRef: byRef, mainFrame: () => frame, frames: () => [frame],
    on: (name, listener) => said.set(name, [...(said.get(name) || []), listener]),
    title: () => evaluate('document.title'),
    ariaSnapshot: () => evaluate('document.body ? document.body.innerText : ""'),
    goto: async url => { await send('Page.navigate', { url }); await sleep(100); await page.waitForLoadState('load'); },
    waitForLoadState: async (state, { timeout = 15000 } = {}) => {
      const limit = Date.now() + timeout;
      for (;;) {
        // a page being replaced answers nothing for a moment
        const loaded = await evaluate('document.readyState').catch(() => '') === 'complete';
        if (loaded && (state === 'load' || (!underway.size && Date.now() - changed > STILL))) break;
        if (Date.now() > limit) { await look().catch(() => {}); throw new Error(`the page is not at "${state}" in ${timeout / 1000} s`); }
        await sleep(50);
      }
      await look();
    },
    // the page's elements with the role and the name WebKit's accessibility computes, as a flat tree
    ariaSnapshotJSON: async () => {
      const { root } = await send('DOM.getDocument');
      const { nodeIds } = await send('DOM.querySelectorAll', { nodeId: root.nodeId, selector: 'body *' });
      const nodes = await Promise.all(nodeIds.map(async nodeId => {
        try {
          const { properties: one } = await send('DOM.getAccessibilityPropertiesForNode', { nodeId });
          if (!one.exists || one.ignored || one.hidden) return null;
          return { role: one.role, name: one.label || '', ref: nodeId, ...(one.role === 'link' ? { url: await byRef(nodeId).evaluate(link => (typeof link.href === 'string' ? link.href : (link.href && typeof link.href.baseVal === 'string' ? link.href.baseVal : null)) || null) } : {}) };
        } catch (error) { return null; } // an element the page took away meanwhile
      }));
      await look();
      return nodes.filter(Boolean);
    } };

  // CDP's calls, as the exploration makes them, in WebKit's protocol.
  const parsed = [];
  const cdp = {
    on: (method, listener) => {
      if (method === 'Debugger.scriptParsed') parsed.push(listener);
      if (method !== 'Debugger.paused') { on(method, listener); return; }
      on(method, pause => listener({ ...pause, callFrames: pause.callFrames.map((one, index) => { // an async function's body is a frame of its own, with no name
        const outer = pause.callFrames[index + 1];
        return one.functionName || !outer || outer.location.scriptId !== one.location.scriptId || outer.location.lineNumber !== one.location.lineNumber
          ? one : { ...one, functionName: outer.functionName };
      }) }));
    },
    send: async (method, params = {}) => {
      if (method === 'Debugger.setBlackboxPatterns') {
        for (const url of [...params.patterns, '^user-script:']) await send('Debugger.setShouldBlackboxURL', { url, shouldBlackbox: true, caseSensitive: true, isRegex: true });
      } else if (method === 'DOMDebugger.setEventListenerBreakpoint') await send('DOMDebugger.setEventBreakpoint', { breakpointType: 'listener', eventName: params.eventName });
      else if (method === 'DOMDebugger.removeEventListenerBreakpoint') await send('DOMDebugger.removeEventBreakpoint', { breakpointType: 'listener', eventName: params.eventName });
      else if (method === 'Profiler.takePreciseCoverage') {
        const result = [];
        for (const [scriptId, { url }] of [...scripts]) {
          if (!url || url.startsWith('user-script:')) continue;
          const { basicBlocks } = await send('Runtime.getBasicBlocks', { sourceID: scriptId }).catch(() => ({ basicBlocks: [] }));
          const ran = functionsRan(basicBlocks, counted.get(scriptId) || []);
          counted.set(scriptId, basicBlocks);
          if (ran.length) result.push({ url, functions: ran.map(range => ({ functionName: '', ranges: [range] })) });
        }
        return { result };
      } else if (method === 'Debugger.enable') { // on since the window opened: it says the scripts it has, as CDP's does
        for (const script of scripts.values()) for (const listener of parsed) listener(script);
      } else if (method === 'Debugger.resume') await send(method).catch(() => {});
      return {};
    } };

  for (const [method, params] of [['Runtime.enable'], ['Debugger.enable'], ['Debugger.setBreakpointsActive', { active: true }], ['Network.enable'],
    ['Console.enable'], ['Page.enable'], ['Page.setBootstrapScript', { source: DIALOGS }], ['Runtime.enableControlFlowProfiler']]) await send(method, params);
  main = (await send('Page.getResourceTree')).frameTree.frame.id;
  // the page of a window that just opened may still be the empty one it starts from
  while ((await evaluate('location.href').catch(() => 'about:blank')) === 'about:blank') { if (Date.now() > until) throw new Error(`the window shows no page in ${seconds} s`); await sleep(50); }
  await page.waitForLoadState('load');
  await send('Page.reload'); // again, with the profiler, the debugger and the bootstrap script on from its start
  await sleep(100);
  await page.waitForLoadState('load');
  return { page, context: { on: () => {}, newCDPSession: async () => cdp }, close: () => session.close() };
}

module.exports = { windowOf, listed, functionsRan };
