// Measures the committed map page (`daodan/assets/viewer`) served by `visual.make_server` + `export_routes`
// on the 80,001-entity scale envelope (`T2.D.11`). Reads the page by roles, names and Italian copy.
// Usage: NODE_PATH=/opt/playwright/node_modules node measure.js <url> [graph [<group>...]]
// `graph` measures any export: its first graph, then with each named group opened too, and for a layout the page
// stopped the time the same worker needs without the page's budget.
// `part` opens the named groups, presses «Mostra una parte del grafo» where the layout was stopped, and goes from thing to
// thing: the time to the drawing and to the details of each, in the same document.
'use strict';

const { chromium } = require('playwright-core');

const VIEWPORT = { width: 1440, height: 900 };
const PAINT_TIMEOUT_MS = 30000;
const SELECTION_COUNT = 20;
const UNBOUNDED_MS = 60000;

function summarizeSelections(times) {
  if (!times.length) return null;
  const sorted = [...times].sort((a, b) => a - b);
  const pick = q => sorted[Math.min(sorted.length - 1, Math.floor(q * (sorted.length - 1)))];
  return {
    count: sorted.length,
    p50: pick(0.5),
    p95: pick(0.95),
    max: sorted[sorted.length - 1],
    all: times,
  };
}

function workerInitScript(keptState) {
  try {
    if (keptState === null) localStorage.removeItem('daodan-map-v1');
    else localStorage.setItem('daodan-map-v1', JSON.stringify(keptState));
  } catch {
    // Ignore storage failures in restricted contexts.
  }
  if (window.__benchInit) return;
  window.__benchInit = true;
  window.__layouts = [];
  const NativeWorker = window.Worker;
  window.Worker = class InstrumentedWorker extends NativeWorker {
    constructor(...args) {
      super(...args);
      this.__pending = new Map();
      window.__layoutWorker = [NativeWorker, args];
      this.addEventListener('message', event => {
        const data = event.data || {};
        const entry = this.__pending.get(data.id);
        if (!entry) return;
        this.__pending.delete(data.id);
        window.__layouts.push({
          id: data.id,
          nodes: entry.nodes,
          edges: entry.edges,
          ms: Math.round(performance.now() - entry.started),
          ok: data.error === undefined && Boolean(data.layout),
          terminated: false,
          error: data.error || null,
        });
      });
    }
    postMessage(message, ...rest) {
      if (message && typeof message === 'object' && 'id' in message && message.graph) {
        window.__layoutAsked = message;
        this.__pending.set(message.id, {
          started: performance.now(),
          nodes: Array.isArray(message.graph.nodes) ? message.graph.nodes.length : 0,
          edges: Array.isArray(message.graph.edges) ? message.graph.edges.length : 0,
        });
      }
      return super.postMessage(message, ...rest);
    }
    terminate() {
      const now = performance.now();
      for (const [id, entry] of this.__pending.entries()) {
        window.__layouts.push({
          id,
          nodes: entry.nodes,
          edges: entry.edges,
          ms: Math.round(now - entry.started),
          ok: false,
          terminated: true,
          error: 'terminated',
        });
      }
      this.__pending.clear();
      return super.terminate();
    }
  };
}

function attachViewTracker(page) {
  const started = new Map();
  const responses = [];
  page.on('request', req => {
    if (req.url().includes('/api/view')) started.set(req, Date.now());
  });
  page.on('response', async res => {
    const req = res.request();
    if (!req.url().includes('/api/view')) return;
    const t0 = started.get(req) ?? Date.now();
    started.delete(req);
    let body = Buffer.alloc(0);
    let parsed = null;
    let parseError = null;
    try {
      body = await res.body();
      parsed = JSON.parse(body.toString('utf-8'));
    } catch (err) {
      parsed = null;
      parseError = err instanceof Error ? err.message : String(err);
    }
    const ms = Date.now() - t0;
    const nodes = Array.isArray(parsed?.nodes) ? parsed.nodes : [];
    const edges = Array.isArray(parsed?.edges) ? parsed.edges : [];
    const open = Array.isArray(parsed?.open) ? parsed.open : [];
    responses.push({
      url: res.url(),
      status: res.status(),
      parseError,
      ms,
      bytes: body.length,
      nodes: nodes.length,
      dim: nodes.filter(n => Boolean(n.dim)).length,
      edges: edges.length,
      open: open.map(g => g.id),
      more: nodes.filter(n => n.kind === 'more').map(n => n.name),
    });
  });
  return {
    responses,
    clear() { responses.length = 0; },
    async waitForNext(previousCount, timeoutMs = PAINT_TIMEOUT_MS) {
      const deadline = Date.now() + timeoutMs;
      while (responses.length <= previousCount) {
        if (Date.now() > deadline) throw new Error('timed out waiting for /api/view response');
        await new Promise(resolve => setTimeout(resolve, 20));
      }
      const entry = responses[responses.length - 1];
      if (entry.status !== 200 || entry.parseError) {
        throw new Error(`/api/view failed: HTTP ${entry.status}${entry.parseError ? ` (${entry.parseError})` : ''}`);
      }
      return entry;
    },
  };
}

async function waitForSettled(page, expectedNodes, originTimeMs) {
  return page.evaluate(({ expectedNodes, timeoutMs, originTimeMs }) => {
    const parseIntIt = text => Number(String(text || '').replace(/\D/g, ''));
    const nodeButtons = () => [...document.querySelectorAll('[role="group"][aria-label="Naviga il grafo"] [data-slot="graph-node"]')]
      .map(el => (el.getAttribute('role') === 'button' ? el : el.querySelector(':scope > [role="button"][aria-label]')))
      .filter(el => el && el.getAttribute('aria-label') && !/^(Apri|Chiudi) /.test(el.getAttribute('aria-label')));
    const drawnEdgesCount = () => document.querySelectorAll('[role="group"][aria-label="Naviga il grafo"] .react-flow__edge').length;
    const layoutAlert = () => [...document.querySelectorAll('main [role="alert"]')]
      .map(el => (el.textContent || '').trim())
      .find(text => text.includes('Impossibile disporre il grafo'));
    const statusCounts = () => {
      for (const el of document.querySelectorAll('main [role="status"]')) {
        const match = (el.textContent || '').trim().match(/^([\d.,\s]+) nod[oi] · ([\d.,\s]+) relazion/);
        if (match) return { nodes: parseIntIt(match[1]), edges: parseIntIt(match[2]) };
      }
      return null;
    };
    const isBusy = () => Boolean(document.querySelector('main [aria-busy="true"]'));

    return new Promise(resolve => {
      const deadline = performance.now() + timeoutMs;
      let stable = 0;
      let lastDrawn = -1;
      const tick = () => {
        const err = layoutAlert();
        if (err) {
          return resolve({
            status: 'layout_timeout',
            error: err,
            elapsed_ms: Math.round(performance.now() - originTimeMs),
            painted_ms: null,
            drawn: 0,
            drawn_edges: 0,
          });
        }
        const counts = statusCounts();
        const busy = isBusy();
        const drawn = counts && !busy ? nodeButtons().length : 0;
        const matched = counts && !busy && (expectedNodes == null || counts.nodes === expectedNodes);
        if (matched && drawn > 0) {
          stable = drawn === lastDrawn ? stable + 1 : 1;
          lastDrawn = drawn;
          if (stable >= 2) {
            return requestAnimationFrame(() => resolve({
              status: 'painted',
              error: null,
              elapsed_ms: Math.round(performance.now() - originTimeMs),
              painted_ms: Math.round(performance.now() - originTimeMs),
              drawn,
              drawn_edges: drawnEdgesCount(),
            }));
          }
        } else {
          stable = 0;
          lastDrawn = -1;
        }
        if (performance.now() > deadline) {
          return resolve({
            status: 'timeout',
            error: `not settled in ${timeoutMs} ms (drawn=${drawn}, busy=${busy}, counts=${JSON.stringify(counts)})`,
            elapsed_ms: Math.round(performance.now() - originTimeMs),
            painted_ms: null,
            drawn,
            drawn_edges: drawnEdgesCount(),
          });
        }
        requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    });
  }, { expectedNodes, timeoutMs: PAINT_TIMEOUT_MS, originTimeMs });
}

async function measureSelections(page) {
  const times = await page.evaluate(async count => {
    const nodeButtons = () => [...document.querySelectorAll('[role="group"][aria-label="Naviga il grafo"] [data-slot="graph-node"]')]
      .map(el => (el.getAttribute('role') === 'button' ? el : el.querySelector(':scope > [role="button"][aria-label]')))
      .filter(el => el && el.getAttribute('aria-label') && !/^(Apri|Chiudi) /.test(el.getAttribute('aria-label')));
    const available = nodeButtons();
    if (!available.length) return [];
    const results = [];
    let previousLabel = null;
    for (let i = 0; i < count; i += 1) {
      const current = nodeButtons();
      if (!current.length) break;
      let idx = Math.floor((i * current.length) / count);
      let target = current[idx];
      let label = target.getAttribute('aria-label') || '';
      if (current.length > 1 && label === previousLabel) {
        idx = (idx + 1) % current.length;
        target = current[idx];
        label = target.getAttribute('aria-label') || '';
      }
      if (current.length === 1 && previousLabel !== null) {
        document.querySelector('aside[aria-label="Dettaglio"] button[aria-label="Chiudi"]')?.click();
        await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      }
      const start = performance.now();
      target.click();
      await new Promise((resolve, reject) => {
        const deadline = performance.now() + 8000;
        const check = () => {
          const shown = document.querySelector('aside[aria-label="Dettaglio"] [aria-live="polite"]')?.textContent?.trim();
          if (shown && (label === shown || label.startsWith(`${shown},`))) {
            return requestAnimationFrame(() => resolve());
          }
          if (performance.now() > deadline) return reject(new Error(`selection did not open details for ${label}`));
          requestAnimationFrame(check);
        };
        requestAnimationFrame(check);
      });
      results.push(Math.round(performance.now() - start));
      previousLabel = label;
    }
    return results;
  }, SELECTION_COUNT);
  return summarizeSelections(times);
}

async function collectHeapAndDom(page) {
  const cdp = await page.context().newCDPSession(page);
  try {
    await cdp.send('HeapProfiler.collectGarbage');
    await cdp.send('Performance.enable');
    const { metrics } = await cdp.send('Performance.getMetrics');
    const metric = name => metrics.find(item => item.name === name)?.value;
    const jsHeapBytes = metric('JSHeapUsedSize') || 0;
    return {
      js_heap_mb: Math.round((jsHeapBytes / (1024 * 1024)) * 10) / 10,
      dom_nodes: Math.round(metric('Nodes') || 0),
    };
  } finally {
    await cdp.detach().catch(() => {});
  }
}

async function measureDirectCase(browser, url, keptState) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  const page = await context.newPage();
  const pageErrors = [];
  page.on('pageerror', err => pageErrors.push(err.message));
  await page.addInitScript(workerInitScript, keptState);
  const tracker = attachViewTracker(page);
  try {
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    const viewRes = await tracker.waitForNext(0);
    const settled = await waitForSettled(page, viewRes.nodes, 0);
    const layouts = await page.evaluate(() => window.__layouts.slice());
    const compactPressed = settled.status === 'painted'
      ? await page.getByRole('button', { name: 'Compatta', exact: true })
          .getAttribute('aria-pressed', { timeout: 2000 })
          .catch(err => {
            pageErrors.push(`Compatta toggle unavailable: ${err instanceof Error ? err.message : String(err)}`);
            return null;
          })
      : null;
    const selectionMs = settled.status === 'painted' ? await measureSelections(page) : null;
    const memory = await collectHeapAndDom(page);
    return {
      status: settled.status,
      error: settled.error,
      compact: compactPressed === 'true',
      view_ms: viewRes.ms,
      view_bytes: viewRes.bytes,
      nodes: viewRes.nodes,
      dim: viewRes.dim,
      edges: viewRes.edges,
      open: viewRes.open,
      more: viewRes.more,
      layouts,
      layout_ms: layouts.length ? layouts[layouts.length - 1].ms : null,
      painted_ms: settled.painted_ms,
      drawn: settled.drawn,
      drawn_edges: settled.drawn_edges,
      selection_ms: selectionMs,
      ...memory,
      page_errors: pageErrors,
    };
  } finally {
    await context.close();
  }
}

async function measureSidebarAction(page, tracker, buttonName) {
  const nav = page.getByRole('navigation', { name: 'Mappa' });
  const btn = nav.getByRole('button', { name: buttonName, exact: true });
  await btn.waitFor({ state: 'visible', timeout: PAINT_TIMEOUT_MS });
  const beforeViews = tracker.responses.length;
  const beforeLayouts = await page.evaluate(() => window.__layouts.length);
  const originTimeMs = await page.evaluate(() => performance.now());
  await btn.click();
  return settledCase(page, await tracker.waitForNext(beforeViews), originTimeMs, beforeLayouts);
}

async function settledCase(page, viewRes, originTimeMs, beforeLayouts) {
  const settled = await waitForSettled(page, viewRes.nodes, originTimeMs);
  const layouts = await page.evaluate(from => window.__layouts.slice(from), beforeLayouts);
  const selectionMs = settled.status === 'painted' ? await measureSelections(page) : null;
  const memory = await collectHeapAndDom(page);
  return {
    status: settled.status,
    error: settled.error,
    view_ms: viewRes.ms,
    view_bytes: viewRes.bytes,
    nodes: viewRes.nodes,
    dim: viewRes.dim,
    edges: viewRes.edges,
    open: viewRes.open,
    more: viewRes.more,
    layouts,
    layout_ms: layouts.length ? layouts[layouts.length - 1].ms : null,
    painted_ms: settled.painted_ms,
    drawn: settled.drawn,
    drawn_edges: settled.drawn_edges,
    selection_ms: selectionMs,
    ...memory,
  };
}

async function measureOpenCases(browser, url) {
  // Case 2: open component:c0001 (73 files) in a fresh context after the first load settles.
  const openOne = await (async () => {
    const context = await browser.newContext({ viewport: VIEWPORT });
    const page = await context.newPage();
    const pageErrors = [];
    page.on('pageerror', err => pageErrors.push(err.message));
    await page.addInitScript(workerInitScript, null);
    const tracker = attachViewTracker(page);
    try {
      await page.goto(url, { waitUntil: 'domcontentloaded' });
      const initialView = await tracker.waitForNext(0);
      await waitForSettled(page, initialView.nodes, 0);
      const result = await measureSidebarAction(page, tracker, 'Apri componente 1');
      return { ...result, page_errors: pageErrors };
    } finally {
      await context.close();
    }
  })();

  // Cases 3 & 4: open wide group component:c0000 (300 files + «altri 132»), then expand «altri 132» (432 files).
  const [wideGroup, moreBlock] = await (async () => {
    const context = await browser.newContext({ viewport: VIEWPORT });
    const page = await context.newPage();
    const pageErrors = [];
    page.on('pageerror', err => pageErrors.push(err.message));
    await page.addInitScript(workerInitScript, null);
    const tracker = attachViewTracker(page);
    try {
      await page.goto(url, { waitUntil: 'domcontentloaded' });
      const initialView = await tracker.waitForNext(0);
      await waitForSettled(page, initialView.nodes, 0);
      const first = await measureSidebarAction(page, tracker, 'Apri componente 0');
      const second = await measureSidebarAction(page, tracker, 'Apri altri 132');
      return [
        { ...first, page_errors: pageErrors.slice() },
        { ...second, page_errors: pageErrors.slice() },
      ];
    } finally {
      await context.close();
    }
  })();

  return { openOne, wideGroup, moreBlock };
}

// The time the last layout needs with no budget, in a worker of its own; null when it passes UNBOUNDED_MS too.
function unboundedLayout(page) {
  return page.evaluate(limit => new Promise(resolve => {
    const [NativeWorker, args] = window.__layoutWorker;
    const worker = new NativeWorker(...args);
    const started = performance.now();
    const timer = setTimeout(() => { worker.terminate(); resolve({ ms: null, over_ms: limit }); }, limit);
    worker.onmessage = event => {
      clearTimeout(timer);
      worker.terminate();
      resolve({ ms: Math.round(performance.now() - started), error: event.data.error || null });
    };
    worker.postMessage(window.__layoutAsked);
  }), UNBOUNDED_MS);
}

async function addUnbounded(page, result) {
  if (result.status === 'layout_timeout') result.unbounded = await unboundedLayout(page);
}

async function measureGraph(browser, url, groups) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  const page = await context.newPage();
  const pageErrors = [];
  page.on('pageerror', err => pageErrors.push(err.message));
  await page.addInitScript(workerInitScript, null);
  const tracker = attachViewTracker(page);
  const cases = {};
  try {
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    cases['primo grafo'] = await settledCase(page, await tracker.waitForNext(0), 0, 0);
    await addUnbounded(page, cases['primo grafo']);
    for (const group of groups) {
      cases[`+ ${group}`] = await measureSidebarAction(page, tracker, `Apri ${group}`);
      await addUnbounded(page, cases[`+ ${group}`]);
    }
    return { cases, page_errors: pageErrors };
  } finally {
    await context.close();
  }
}

const WALK = 10;

async function measurePart(browser, url, groups) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  const page = await context.newPage();
  const pageErrors = [];
  let documents = 0;
  page.on('pageerror', err => pageErrors.push(err.message));
  page.on('domcontentloaded', () => { documents += 1; });
  await page.addInitScript(workerInitScript, null);
  const tracker = attachViewTracker(page);
  try {
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    let whole = await settledCase(page, await tracker.waitForNext(0), 0, 0);
    for (const group of groups) whole = await measureSidebarAction(page, tracker, `Apri ${group}`);
    const result = { whole: whole.status, nodes: whole.nodes, edges: whole.edges, documents, page_errors: pageErrors };
    if (whole.status !== 'layout_timeout') return result;
    const settledFrom = async (origin, before) => {
      const settled = await waitForSettled(page, null, origin);
      const layouts = await page.evaluate(from => window.__layouts.slice(from), before);
      const said = await page.locator('main [role="status"]').filter({ hasText: 'intorno a' }).first().textContent({ timeout: 2000 }).catch(() => '');
      const [, nodes, edges, around] = said.match(/^([\d.]+) nod[oi] · ([\d.]+) relazion[ei] .*intorno a (.+)$/) ?? [];
      return { status: settled.status, error: settled.error, ms: settled.painted_ms, layout_ms: layouts.at(-1)?.ms ?? null, nodes: Number(nodes), edges: Number(edges), around };
    };
    const now = () => page.evaluate(() => [performance.now(), window.__layouts.length]);
    let [origin, before] = await now();
    await page.getByRole('button', { name: 'Mostra una parte del grafo', exact: true }).click();
    const first = await settledFrom(origin, before);
    const walk = [];
    let thing = null;
    for (let step = 0; step < WALK && first.status === 'painted'; step += 1) {
      [origin, before] = await now();
      const label = await page.evaluate(([at, before]) => {
        const things = [...document.querySelectorAll('[role="group"][aria-label="Naviga il grafo"] [data-slot="graph-node"]')]
          .map(el => (el.getAttribute('role') === 'button' ? el : el.querySelector(':scope > [role="button"][aria-label]')))
          .filter(el => el && el.getAttribute('aria-label') && !/^(Apri|Chiudi) /.test(el.getAttribute('aria-label')) && el.getAttribute('aria-label') !== before);
        const thing = things[at % things.length];
        thing.click();
        return thing.getAttribute('aria-label');
      }, [step * 37 + 1, thing]);
      thing = label;
      await page.waitForFunction(wanted => {
        const said = document.querySelector('aside[aria-label="Dettaglio"] [aria-live="polite"]')?.textContent?.trim();
        return said && (wanted === said || wanted.startsWith(`${said},`));
      }, label, { timeout: 8000 });
      walk.push(await settledFrom(origin, before));
    }
    return { ...result, first, walk, documents };
  } finally {
    await context.close();
  }
}

async function checkFps(browser) {
  const context = await browser.newContext({ viewport: VIEWPORT });
  const page = await context.newPage();
  try {
    const info = await page.evaluate(() => new Promise(resolve => {
      let frames = 0;
      const start = performance.now();
      const tick = () => {
        frames += 1;
        if (performance.now() - start < 1000) requestAnimationFrame(tick);
        else resolve({ fps: frames, agent: navigator.userAgent, cores: navigator.hardwareConcurrency });
      };
      requestAnimationFrame(tick);
    }));
    if (info.fps < 30) throw new Error(`frames throttled to ${info.fps} per second`);
    return info;
  } finally {
    await context.close();
  }
}

async function main() {
  const url = process.argv[2];
  if (!url) throw new Error('usage: node measure.js <url>');
  const browser = await chromium.launch({ headless: true });
  try {
    const env = await checkFps(browser);
    if (process.argv[3] === 'graph' || process.argv[3] === 'part') {
      const graph = await (process.argv[3] === 'part' ? measurePart : measureGraph)(browser, url, process.argv.slice(4));
      process.stdout.write(`${JSON.stringify({ browser: `${browser.version()} headless`, ...env, ...graph }, null, 2)}\n`);
      return;
    }
    const primo = await measureDirectCase(browser, url, null);
    const { openOne, wideGroup, moreBlock } = await measureOpenCases(browser, url);
    const filtroHide = await measureDirectCase(browser, url, { natures: ['logico'], natureMode: 'hide', compact: false });
    const filtroHideCompatta = await measureDirectCase(browser, url, { natures: ['logico'], natureMode: 'hide', compact: true });
    const filtroHighlight = await measureDirectCase(browser, url, { natures: ['logico'], natureMode: 'highlight', compact: false });
    const vistaCompatta = await measureDirectCase(browser, url, { natures: [], natureMode: 'highlight', compact: true });
    const output = {
      url,
      browser: `${browser.version()} headless`,
      viewport: [VIEWPORT.width, VIEWPORT.height],
      ...env,
      cases: {
        'primo grafo': primo,
        'gruppo aperto': openOne,
        'gruppo a blocchi': wideGroup,
        'blocco «altri N»': moreBlock,
        'filtro hide': filtroHide,
        'filtro highlight': filtroHighlight,
        'vista compatta': vistaCompatta,
        'filtro hide (compatta)': filtroHideCompatta,
      },
    };
    process.stdout.write(`${JSON.stringify(output, null, 2)}\n`);
  } finally {
    await browser.close();
  }
}

main().catch(err => {
  console.error(err?.stack || String(err));
  process.exit(1);
});
