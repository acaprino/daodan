'use strict';
// Drives one desktop app in the container and prints `RESULT <json>` (plan step T3.B.15): did it start, which controls
// were read, did a click start the app's own function (its answer in the page), seconds, memory.
//   node drive.cjs electron <project dir>                    Playwright's `_electron.launch`, the explorer's reader
//   node drive.cjs webdriver <server command> <port> <caps>  a W3C WebDriver server (tauri-driver, WebKitWebDriver)
//   node drive.cjs page <cwd> <command> <port>               the app's dev server opened in Daodan's headless Chromium
// The server or the app is started, waited for and stopped by Daodan's own `app.cjs`; the controls of a Playwright
// page are read as `explore.cjs` reads them (`controlsOf` of `ariaSnapshotJSON`), those of a WebDriver session from
// the computed role and label the WebDriver standard gives each element (`getAriaRole`, `getAccessibleName`).
const fs = require('node:fs');
const path = require('node:path');
const { startApp, waitReady, stopApp, tail } = require('./daodan/app.cjs');
const { controlsOf } = require('./daodan/explore.cjs');

const LIMIT = 300000; // ms for the whole drive (a dev server compiles first): a session that never comes is a result, not a hang
const ANSWER = 'test'; // the field's value, as `explore.cjs` fills a text field
const started = Date.now();
const seconds = () => Math.round((Date.now() - started) / 100) / 10;
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

// The peak of the summed resident memory of every process of the container, sampled from /proc (shared pages count
// once per process: an upper bound); the container's own cgroup peak is read at the end (`memory.peak`).
let peak = 0;
const sampler = setInterval(() => {
  let sum = 0;
  for (const entry of fs.readdirSync('/proc')) {
    if (!/^\d+$/.test(entry)) continue; // a process folder's name: not a source text
    try { const rss = /VmRSS:\s+(\d+)/.exec(fs.readFileSync(`/proc/${entry}/status`, 'utf8')); if (rss) sum += Number(rss[1]); }
    catch (error) { /* it ended while we looked */ }
  }
  peak = Math.max(peak, sum);
}, 250);
const cgroupPeak = () => { try { return Number(fs.readFileSync('/sys/fs/cgroup/memory.peak', 'utf8')); } catch (error) { return null; } };

// Playwright's page: the controls as the explorer reads them, the field filled, the button pressed by its ref.
async function pressPage(page, result) {
  const controls = controlsOf(await page.ariaSnapshotJSON({ mode: 'ai' }));
  result.controls = controls.map(({ role, name }) => ({ role, name }));
  const field = controls.find(c => c.role === 'textbox'), button = controls.find(c => c.role === 'button');
  if (!button) throw new Error('no button in the control tree');
  if (field) await page.getByRef(field.ref).fill(ANSWER);
  await page.getByRef(button.ref).click({ timeout: 3000 });
  await page.waitForFunction(() => document.querySelector('#greet-msg').textContent !== '', null, { timeout: 5000 });
  result.answer = await page.textContent('#greet-msg');
}

// What `explore.cjs` adds on Chromium, tried on the same page: V8's precise coverage around the press and the
// `click`/`submit` event breakpoint that names the handler, through a CDP session.
async function withCdp(page, press, result) {
  const cdp = await page.context().newCDPSession(page);
  const scripts = new Map();
  let frame = null;
  cdp.on('Debugger.scriptParsed', event => scripts.set(event.scriptId, event.url));
  cdp.on('Debugger.paused', event => {
    const top = event.callFrames[0];
    if (!frame && top) frame = { name: top.functionName || '(anonymous)', url: scripts.get(top.location.scriptId) || null };
    cdp.send('Debugger.resume').catch(() => {});
  });
  await cdp.send('Profiler.enable');
  await cdp.send('Debugger.enable');
  await cdp.send('Profiler.startPreciseCoverage', { callCount: true, detailed: true });
  await cdp.send('Profiler.takePreciseCoverage');
  for (const eventName of ['click', 'submit']) await cdp.send('DOMDebugger.setEventListenerBreakpoint', { eventName });
  await press();
  const { result: coverage } = await cdp.send('Profiler.takePreciseCoverage');
  result.cdp = { handler: frame, ran: coverage.filter(script => script.url && !script.url.includes('node_modules'))
    .flatMap(script => script.functions.filter(fn => fn.ranges[0] && fn.ranges[0].count > 0)
      .map(fn => `${path.basename(script.url)}:${fn.functionName || '(anonymous)'}`)) };
}

async function electron([dir], result) {
  const { _electron } = require('playwright-core');
  const app = await _electron.launch({ executablePath: require(require.resolve('electron', { paths: [dir] })),
    args: ['--no-sandbox', '--disable-dev-shm-usage', dir], cwd: dir, timeout: 60000 });
  try {
    const page = await app.firstWindow({ timeout: 30000 });
    await page.waitForLoadState('load');
    result.started = seconds();
    await withCdp(page, () => pressPage(page, result), result);
    result.main_function_calls = await app.evaluate(() => globalThis.greeted || 0);
  } finally { await app.close().catch(() => {}); }
}

async function page([cwd, command, port], result) {
  const { chromium } = require('playwright-core');
  const served = startApp(cwd, command);
  try {
    const ready = await waitReady(served, Number(port), 240);
    result.server = ready.state;
    if (ready.state !== 'ready') throw new Error(`the dev server did not answer: ${ready.state}: ${tail(served.text)}`);
    const browser = await chromium.launch({ headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage'] });
    try {
      const tab = await browser.newPage();
      await tab.goto(ready.address, { waitUntil: 'load', timeout: 15000 });
      result.started = seconds();
      await withCdp(tab, () => pressPage(tab, result), result);
    } finally { await browser.close(); }
  } finally { result.server_tail = tail(served.text); await stopApp(served, Number(port)); }
}

async function webdriver([command, port, caps], result) {
  const { Builder, By, until } = require('selenium-webdriver');
  const server = startApp('/', command);
  let driver = null;
  try {
    const ready = await waitReady(server, Number(port), 30);
    result.server = ready.state;
    if (ready.state !== 'ready') throw new Error(`the WebDriver server did not answer: ${ready.state}`);
    driver = await new Builder().usingServer(`http://127.0.0.1:${port}/`).withCapabilities(JSON.parse(caps)).build();
    result.started = seconds();
    await driver.wait(until.elementLocated(By.css('body *')), 15000);
    const nodes = [];
    for (const [index, element] of (await driver.findElements(By.css('body *'))).entries()) {
      nodes.push({ role: await element.getAriaRole(), name: await element.getAccessibleName(), ref: index, element });
    }
    const controls = controlsOf(nodes);
    result.controls = controls.map(({ role, name }) => ({ role, name }));
    const field = controls.find(c => c.role === 'textbox'), button = controls.find(c => c.role === 'button');
    if (!button) throw new Error('no button in the control tree');
    if (field) await nodes[field.ref].element.sendKeys(ANSWER);
    await nodes[button.ref].element.click();
    const message = await driver.findElement(By.css('#greet-msg'));
    await driver.wait(until.elementTextMatches(message, /./), 5000);
    result.answer = await message.getText();
  } finally {
    if (driver) await driver.quit().catch(() => {});
    result.server_tail = tail(server.text);
    await stopApp(server, Number(port));
  }
}

const MODES = { electron, page, webdriver };
const [mode, ...args] = process.argv.slice(2);
const result = { mode, started: null, controls: null, answer: null };
const timer = new Promise((_, reject) => setTimeout(() => reject(new Error(`no answer within ${LIMIT / 1000} s`)), LIMIT));
Promise.race([MODES[mode](args, result), timer])
  .catch(error => { result.error = String(error && error.message || error).split('\n').slice(0, 4).join(' | ').slice(0, 600); })
  .then(() => {
    clearInterval(sampler);
    Object.assign(result, { seconds: seconds(), rss_peak_kib: peak, cgroup_peak_bytes: cgroupPeak() });
    console.log(`RESULT ${JSON.stringify(result)}`);
    process.exit(0);
  });
