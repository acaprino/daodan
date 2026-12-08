// Bun's native test recorder. The CLI starts its WebKit inspector on a private Unix socket.
// The preload captures actual function objects and places them after the tests, without debugger pauses.
'use strict';
const { randomUUID } = require('node:crypto');
const { EventEmitter, once } = require('node:events');
const { readFileSync, renameSync, writeFileSync } = require('node:fs');
const { SourceMap } = require('node:module');
const { extname, isAbsolute, resolve, sep } = require('node:path');
const { pathToFileURL } = require('node:url');

const LIMIT = 3000;
const HOLDER = '__dynBunRefs';

function sharedRecorder() {
  const previous = globalThis.__dynHooks;
  globalThis.__dynHooks = true;
  try { return require('./javascript_record.js'); }
  finally {
    if (previous === undefined) delete globalThis.__dynHooks;
    else globalThis.__dynHooks = previous;
  }
}

async function connect(path) {
  const socket = new WebSocket(`ws+unix://${path}`);
  const stopped = new AbortController();
  const signal = AbortSignal.any([stopped.signal, AbortSignal.timeout(LIMIT)]);
  const events = new EventEmitter();
  const scripts = new Map();
  socket.addEventListener('open', () => events.emit('open'));
  socket.addEventListener('error', () => stopped.abort(new Error('WebKit inspector connection failed')));
  socket.addEventListener('close', () => stopped.abort(new Error('WebKit inspector closed')));
  socket.addEventListener('message', ({ data }) => {
    let message;
    try { message = JSON.parse(data); } catch (error) { stopped.abort(error); return; }
    if (message.method === 'Debugger.scriptParsed') scripts.set(message.params.scriptId, message.params);
    if (message.id !== undefined) events.emit(`reply:${message.id}`, message);
  });
  try { await once(events, 'open', { signal }); } catch (error) { socket.close(); throw signal.reason || error; }
  let next = 0;
  async function send(method, params = {}) {
    signal.throwIfAborted();
    const id = ++next;
    const reply = once(events, `reply:${id}`, { signal });
    try { socket.send(JSON.stringify({ id, method, params })); } catch (error) { stopped.abort(error); }
    const [message] = await reply;
    if (message.error) throw new Error(`${method}: ${message.error.message}`);
    return message.result;
  }
  return { send, scripts, signal, close: () => socket.close() };
}

async function inlineMap(script, url, signal) {
  if (!script.sourceMapURL?.startsWith('data:')) return null;
  const response = await fetch(script.sourceMapURL, { signal });
  const payload = await response.json();
  const base = payload.sourceRoot ? new URL(`${payload.sourceRoot.replace(/\/$/, '')}/`, url) : url;
  const contents = new Map(payload.sources.map((name, index) => [new URL(name, base).href, payload.sourcesContent?.[index]]));
  return { map: new SourceMap(payload), base, contents };
}

function original(script, location, input, mapping) {
  if (!input || !mapping) return null;
  const line = location.lineNumber - script.startLine;
  const column = location.columnNumber - (line === 0 ? script.startColumn : 0);
  if (!Number.isInteger(line) || line < 0 || !Number.isInteger(column) || column < 0) return null;
  const entry = mapping.map.findEntry(line, column);
  if (entry.generatedLine !== line || !entry.originalSource) return null;
  const contents = mapping.contents.get(new URL(entry.originalSource, mapping.base).href);
  if (contents === input.raw) return entry;
  if (contents !== input.code) return null;
  // Bun's onLoad map can name the text returned by the hook. Compose it with the Babel
  // map only when sourcesContent proves that this is the exact text Babel printed.
  const source = input.map.findEntry(entry.originalLine, entry.originalColumn);
  return source.generatedLine === entry.originalLine && source.originalSource ? source : null;
}

function watchProject(root, babel, shared, inputs, unavailable) {
  // Only runtime source filenames are matched. Babel parses the actual contents.
  const prefix = root.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const filter = new RegExp(`^${prefix}/(?!node_modules/|.*/node_modules/).+\\.(?:[cm]?[jt]s|[jt]sx)$`);
  Bun.plugin({ name: 'daodan-dynamic-record', setup(builder) {
    builder.onLoad({ filter }, ({ path }) => {
      const { file } = shared.calleeKind(path);
      const extension = extname(path);
      const syntax = ['decorators-legacy', 'importAttributes'];
      if (extension.endsWith('ts') || extension === '.tsx') syntax.push('typescript');
      if (extension.endsWith('x')) syntax.push('jsx');
      try {
        const raw = readFileSync(path, 'utf8');
        const { code, map } = babel.transformSync(raw, {
          filename: path, sourceType: 'unambiguous', babelrc: false, configFile: false, plugins: [shared],
          retainLines: true, sourceMaps: true, inputSourceMap: false,
          parserOpts: { plugins: syntax, allowAwaitOutsideFunction: true, allowReturnOutsideFunction: true },
        });
        inputs.set(file, { raw, code, map: new SourceMap(map) });
        // Bun chooses its configured loader for this extension when the hook omits loader.
        return { contents: code };
      } catch (error) {
        unavailable(file);
        return undefined;
      }
    });
  } });
}

async function inspect(path, functions, locate, remember) {
  const client = await connect(path);
  try {
    await client.send('Inspector.enable');
    await client.send('Debugger.enable');
    await client.send('Debugger.setBreakpointsActive', { active: false });
    await client.send('Inspector.initialized');
    const { result } = await client.send('Runtime.evaluate', { expression: `globalThis.${HOLDER}.functions`, objectGroup: HOLDER });
    if (!result?.objectId) throw new Error('Inspector cannot see the running test’s function references');
    const { properties } = await client.send('Runtime.getProperties', { objectId: result.objectId, ownProperties: true });
    for (const { name, value } of properties) {
      const fn = functions[Number(name)];
      if (!fn || !value?.objectId) continue;
      let details;
      try { ({ details } = await client.send('Debugger.getFunctionDetails', { functionId: value.objectId })); }
      catch (error) {
        // JSC cannot give the source of a proxy, bound or host function via this command.
        // The same reply covers different callables, so it cannot identify a native target.
        client.signal.throwIfAborted();
        if (error.message !== 'Debugger.getFunctionDetails: Cannot resolve function details.') throw error;
      }
      remember(fn, details?.location ? await locate(client, details, fn) : null);
    }
    // Disconnecting discards this session's remote objects and its script IDs.
  } catch (error) {
    throw client.signal.reason || error;
  } finally {
    client.close();
  }
}

function run(socketPath, root, target) {
  const shared = sharedRecorder();
  const babel = require(process.env.DYN_BABEL);
  const startsOf = shared.functionStarts(babel);
  const rootUrl = pathToFileURL(`${root}${sep}`);
  const inputs = new Map();
  const unobserved = new Set();
  const inspectorGaps = new Set();
  const known = new WeakMap();
  const callees = new Map();
  const sites = new Map();
  const holder = { functions: [] };
  let pending = new Map();
  let active = null;
  let dirty = false;
  let flushing = Promise.resolve();

  function unavailable(file) {
    if (!file || unobserved.has(file)) return;
    unobserved.add(file);
    dirty = true;
  }

  function associate(site, callee) {
    if (callee === null) return;
    if (!sites.has(site)) sites.set(site, new Set());
    const seen = sites.get(site);
    if (!seen.has(callee)) { seen.add(callee); dirty = true; }
  }

  function record(site, fn) {
    if (known.has(fn)) { associate(site, known.get(fn)); return; }
    if (!pending.has(fn)) pending.set(fn, new Set());
    pending.get(fn).add(site);
  }

  function remember(fn, callee) {
    const key = callee ? JSON.stringify(callee) : null;
    if (key !== null) callees.set(key, callee);
    known.set(fn, key);
    for (const site of active.get(fn) || []) associate(site, key);
    for (const site of pending.get(fn) || []) associate(site, key);
    active.delete(fn);
    pending.delete(fn);
  }

  function skip(calls) {
    for (const seen of calls.values()) for (const site of seen) unavailable(site.split('|', 1)[0]);
  }

  function incomplete(reason) {
    inspectorGaps.add(reason);
    dirty = true;
  }

  function write(final) {
    if (!dirty && !final) return;
    try {
      const rows = shared.serializeSites(sites, key => callees.get(key));
      writeFileSync(`${target}.tmp`, JSON.stringify({ exact: true, final, bun: Bun.version,
        inspectorGaps: [...inspectorGaps], unobserved: [...unobserved].sort(), sites: rows }));
      renameSync(`${target}.tmp`, target);
      dirty = false;
    } catch (error) {
      console.error(`Daodan Bun recorder: ${error.message}`);
    }
  }

  async function flush() {
    active = pending;
    pending = new Map();
    holder.functions = [...active.keys()];
    const maps = new Map();
    async function locate(client, details, fn) {
      const script = client.scripts.get(details.location.scriptId);
      if (!script?.url || (!isAbsolute(script.url) && !URL.canParse(script.url))) return null;
      const url = new URL(script.url, rootUrl);
      const kind = url.protocol === 'bun:' ? { kind: 'runtime', module: url.href } : shared.calleeKind(url.href);
      const described = details.name || details.displayName || Object.getOwnPropertyDescriptor(fn, 'name')?.value;
      const name = typeof described === 'string' ? described : '';
      if (kind.kind !== 'project') return { ...kind, name };
      const file = kind.file;
      try {
        if (!maps.has(script)) maps.set(script, await inlineMap(script, url, client.signal));
        const at = original(script, details.location, inputs.get(file), maps.get(script));
        if (at) {
          const head = shared.declarationAt(startsOf, file, at.originalLine, at.originalColumn);
          return { ...kind, name, ...(head || { line: at.originalLine }) };
        }
      } catch (error) {
        client.signal.throwIfAborted();
      }
      unavailable(file);
      return null;
    }
    try {
      if (active.size) await inspect(socketPath, holder.functions, locate, remember);
      skip(active);
    } catch (error) {
      incomplete(error.name === 'TimeoutError' ? 'timeout' : 'failed');
      console.error(`Daodan Bun recorder: ${error.message}`);
    } finally {
      active = null;
      holder.functions = [];
      write(false);
    }
  }

  const { afterAll } = require('bun:test');
  Object.defineProperty(globalThis, HOLDER, { value: holder, configurable: true });
  shared.callHooks(record, () => {})(globalThis);
  watchProject(root, babel, shared, inputs, unavailable);
  afterAll(() => { flushing = flushing.then(flush); return flushing; }, LIMIT + 1000);
  process.once('exit', () => {
    if (active?.size || pending.size) incomplete('interrupted');
    write(true);
  });
}

if (process.env.DYN_OUT) {
  try {
    const { DYN_BUN_SOCKET, DYN_ROOT, DYN_OUT } = process.env;
    if (!DYN_BUN_SOCKET || !isAbsolute(DYN_BUN_SOCKET)) throw new Error('Missing private inspector socket path');
    if (!DYN_ROOT) throw new Error('Missing project root');
    const target = DYN_OUT.replace('%p', `${process.pid}-${randomUUID()}`);
    run(DYN_BUN_SOCKET, resolve(DYN_ROOT), target);
  } catch (error) {
    console.error(`Daodan Bun recorder: ${error.message}`);
  }
}
