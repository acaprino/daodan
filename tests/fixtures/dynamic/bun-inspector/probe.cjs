// This controller runs in Daodan's container. Bun's v1.4.4 inspector protocol
// client was unavailable from npm, so Node's WebSocket carries native JSC JSON.
const assert = require('node:assert/strict');
const { execFileSync, spawn } = require('node:child_process');
const { EventEmitter, once } = require('node:events');
const { readFile } = require('node:fs/promises');
const { SourceMap } = require('node:module');
const { createInterface } = require('node:readline');
const { fileURLToPath } = require('node:url');

const ROOT = new URL('file:///work/');
const CALLER = 'test/calls.test.ts';
const CALL_LINE = 8;
const TARGETS = { first: { file: 'src/first.ts', line: 0 }, second: { file: 'src/second.ts', line: 2 } };
const LIMIT = 15000;

function runTest(target, inspect = false) {
  const args = ['test', ...(inspect ? ['--inspect-wait=127.0.0.1:0'] : []), `./${CALLER}`];
  const child = spawn('bun', args, {
    cwd: ROOT,
    env: { ...process.env, DAODAN_BUN_PROBE_TARGET: target },
    stdio: ['ignore', 'pipe', 'pipe'],
    timeout: LIMIT,
    killSignal: 'SIGKILL',
  });
  let log = '';
  for (const stream of [child.stdout, child.stderr]) {
    stream.setEncoding('utf8');
    stream.on('data', chunk => { log = (log + chunk).slice(-6000); });
  }
  const stopped = new AbortController();
  const done = new Promise(resolve => {
    let error;
    child.on('error', cause => { error = cause.message; });
    child.once('close', (exit_code, signal) => {
      resolve({ exit_code, signal, ...(error ? { error } : {}) });
      stopped.abort();
    });
  });
  return { child, done, signal: AbortSignal.any([stopped.signal, AbortSignal.timeout(LIMIT)]), log: () => log };
}

async function endpoint(run) {
  const lines = createInterface({ input: run.child.stderr, signal: run.signal });
  try {
    for await (const line of lines) {
      if (!line.trim().startsWith('ws://')) continue;
      const url = new URL(line.trim());
      assert.equal(url.hostname, '127.0.0.1');
      assert.equal(url.protocol, 'ws:');
      assert.ok(url.port);
      return url;
    }
    throw new Error('Bun exited without reporting a WebKit inspector endpoint');
  } finally {
    lines.close();
  }
}

async function connect(url, signal) {
  signal.throwIfAborted();
  const socket = new WebSocket(url);
  const disconnected = new AbortController();
  signal = AbortSignal.any([signal, disconnected.signal]);
  const events = new EventEmitter();
  const scripts = new Map();
  const opened = new Promise((resolve, reject) => {
    socket.addEventListener('open', resolve, { once: true });
    signal.addEventListener('abort', () => reject(signal.reason), { once: true });
  });
  socket.addEventListener('close', () => disconnected.abort(new Error('WebKit inspector closed')));
  socket.addEventListener('error', () => disconnected.abort(new Error('WebKit inspector connection failed')));
  socket.addEventListener('message', ({ data }) => {
    let message;
    try { message = JSON.parse(data); } catch (error) { disconnected.abort(error); return; }
    if (message.method === 'Debugger.scriptParsed') scripts.set(message.params.scriptId, message.params);
    events.emit(message.method ?? `reply:${message.id}`, message);
  });
  try { await opened; } catch (error) { socket.close(); throw error; }
  let id = 0;
  async function send(method, params = {}) {
    signal.throwIfAborted();
    const reply = once(events, `reply:${++id}`, { signal });
    try { socket.send(JSON.stringify({ id, method, params })); } catch (error) { disconnected.abort(error); }
    const [message] = await reply;
    if (message.error) throw new Error(`${method}: ${message.error.message}`);
    return message.result;
  }
  async function pauseAfter(method) {
    const [pause] = await Promise.all([once(events, 'Debugger.paused', { signal }), send(method)]);
    return pause[0].params.callFrames;
  }
  return { send, pauseAfter, scripts, close: () => socket.close() };
}

function projectFile(url) {
  assert.equal(url.protocol, 'file:');
  const path = fileURLToPath(url);
  const prefix = fileURLToPath(ROOT);
  assert.ok(path.startsWith(prefix), `Source is outside the fixture: ${path}`);
  return path.slice(prefix.length);
}

async function original(debuggerClient, location) {
  const script = debuggerClient.scripts.get(location.scriptId);
  assert.ok(script, `No script metadata for ${location.scriptId}`);
  const url = new URL(script.url, ROOT);
  const line = location.lineNumber - script.startLine;
  const column = location.columnNumber - (line === 0 ? script.startColumn : 0);
  assert.ok(Number.isInteger(column) && column >= 0, 'No column in WebKit location');
  if (!script.sourceMapURL) {
    const { scriptSource } = await debuggerClient.send('Debugger.getScriptSource', { scriptId: location.scriptId });
    const file = projectFile(url);
    assert.equal(scriptSource, await readFile(url, 'utf8'), `Bun did not expose a source map for ${file}`);
    return { file, line, column, mapping: 'original' };
  }
  const mapUrl = new URL(script.sourceMapURL, url);
  let payload;
  if (mapUrl.protocol === 'data:') {
    payload = await (await fetch(mapUrl)).json();
  } else {
    projectFile(mapUrl);
    payload = JSON.parse(await readFile(mapUrl, 'utf8'));
  }
  const entry = new SourceMap(payload).findEntry(line, column);
  assert.equal(entry.generatedLine, line, 'No mapping for the generated line');
  assert.ok(entry.originalSource, 'Source map entry has no original source');
  const base = mapUrl.protocol === 'data:' ? url : mapUrl;
  const sourceRoot = payload.sourceRoot;
  const root = sourceRoot ? new URL(sourceRoot.endsWith('/') ? sourceRoot : `${sourceRoot}/`, base) : base;
  const mapped = new URL(entry.originalSource, root);
  assert.equal(mapped.protocol, 'file:');
  // Bun's inline-map test shows that file paths under cwd can start with /.
  // https://github.com/oven-sh/bun/blob/bun-v1.4.4/test/cli/inspect/inspect-inline-sourcemap.test.ts#L69-L80
  const checkout = mapped.href.startsWith(ROOT.href) ? mapped : new URL(`.${mapped.pathname}`, ROOT);
  const file = projectFile(checkout);
  const index = payload.sources.findIndex(source => new URL(source, root).href === mapped.href);
  assert.equal(payload.sourcesContent?.[index], await readFile(checkout, 'utf8'), `Source map content differs for ${file}`);
  return { file, line: entry.originalLine, column: entry.originalColumn, mapping: 'source_map',
    reported_source: entry.originalSource };
}

async function trace(client, target, info) {
  await client.send('Inspector.enable');
  await client.send('Debugger.enable');
  await client.send('Debugger.setBreakpointsActive', { active: true });
  await client.send('Debugger.setPauseOnDebuggerStatements', { enabled: true });
  const [frame] = await client.pauseAfter('Inspector.initialized');
  const { result } = await client.send('Debugger.evaluateOnCallFrame', {
    callFrameId: frame.callFrameId,
    expression: 'selected',
  });
  assert.equal(result.type, 'function');
  const { details } = await client.send('Debugger.getFunctionDetails', { functionId: result.objectId });
  info.function_location = details.location;
  info.callee = await original(client, details.location);
  assert.equal(info.callee.file, TARGETS[target].file);
  assert.equal(info.callee.line, TARGETS[target].line);

  // The debugger statement is followed by a single call. Pause until its actual
  // frame appears, then record its immediate caller at the suspended call site.
  for (let step = 0; step < 4; step++) {
    const [called, calling] = await client.pauseAfter('Debugger.stepInto');
    if (called.location.scriptId !== details.location.scriptId) continue;
    assert.ok(calling, 'Selected function reached without a caller frame');
    info.caller_location = calling.location;
    info.caller = await original(client, calling.location);
    assert.equal(info.caller.file, CALLER);
    assert.equal(info.caller.line, CALL_LINE);
    await client.send('Debugger.resume');
    return;
  }
  throw new Error('Stepping did not reach the selected function');
}

async function measure(target, info) {
  const baseline = runTest(target);
  info.baseline = await baseline.done;
  assert.equal(info.baseline.exit_code, 0, baseline.log());
  const instrumented = runTest(target, true);
  let client;
  try {
    client = await connect(await endpoint(instrumented), instrumented.signal);
    await trace(client, target, info);
    info.instrumented = await instrumented.done;
    assert.equal(info.instrumented.exit_code, info.baseline.exit_code, instrumented.log());
  } finally {
    client?.close();
    if (instrumented.child.exitCode === null && instrumented.child.signalCode === null) {
      instrumented.child.kill('SIGKILL');
    }
    info.instrumented ??= await instrumented.done;
  }
}

async function main() {
  assert.equal(process.cwd(), fileURLToPath(ROOT).slice(0, -1), 'This probe belongs in Daodan’s container');
  const report = { coordinate_base: 0, cases: [] };
  try {
    report.bun = execFileSync('bun', ['--version'], { encoding: 'utf8', timeout: 5000, killSignal: 'SIGKILL' }).trim();
    for (const target of Object.keys(TARGETS)) {
      const info = { target };
      report.cases.push(info);
      await measure(target, info);
    }
  } catch (error) {
    report.error = error.message;
    process.exitCode = 1;
  } finally {
    process.stdout.write(`BUN_INSPECTOR_RESULT ${JSON.stringify(report)}\n`);
  }
}

main().catch(error => { process.stderr.write(`${error.message}\n`); process.exitCode = 1; });
