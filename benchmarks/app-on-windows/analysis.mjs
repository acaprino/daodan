// One real analysis in Daodan's own window, over the remote debugging of its WebView2: the machine is turned on by hand,
// the analysis takes it over, every public host is allowed once as a person would, the step under way is kept on the
// screen, and what its bar says is written down with a photo of each kind of count. At the end the machine is turned on
// and off. .github/workflows/windows-app.yml starts it, and the README beside it says what it decides.
//   node analysis.mjs <https://github.com/owner/name> <branch> <folder of the photos> <minutes>
//   STOP_AT=<step>    «Spegni» is pressed once in that step, such as run_and_observe, then «Rianalizza»
//   PERCENTAGE=false  the project's tools give no total: a percentage would be wrong
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { setTimeout as pause } from 'node:timers/promises';
import { chromium } from 'playwright';

const [, , url, branch, out, minutes] = process.argv;
fs.mkdirSync(out, { recursive: true });
const began = Date.now();
const at = () => new Date().toISOString().slice(11, 19);
const say = (...words) => console.log(at(), ...words);

for (let i = 0; ; ++i) {
  if (await fetch('http://127.0.0.1:9222/json/version').then(r => r.ok, () => false)) break;
  if (i === 120) throw new Error('the window did not open its debugging port in 2 minutes');
  await pause(1000);
}
const browser = await chromium.connectOverCDP('http://127.0.0.1:9222');
let page;
for (let i = 0; i < 60 && !(page = browser.contexts()[0]?.pages()?.[0]); ++i) await pause(500);
assert(page, 'no page in the window');
page.setDefaultTimeout(60000);
page.on('pageerror', error => say('PAGE ERROR', error.message));
await page.getByLabel('URL GitHub').waitFor();
const cdp = await page.context().newCDPSession(page);
await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 860, deviceScaleFactor: 2, mobile: false });

let shots = 0;
const shot = async name => {
  const plain = name.normalize('NFD').replace(/\p{M}/gu, '').replace(/[^\p{L}\p{N}]+/gu, '-').toLowerCase();
  const file = `${String(++shots).padStart(2, '0')}-${plain}.png`;
  await page.screenshot({ path: path.join(out, file) }).then(() => say('PHOTO', file), error => say('NO PHOTO', file, error.message.split('\n')[0]));
};
const stream = page.waitForRequest(r => new URL(r.url()).pathname === '/api/stream');
await page.reload();
const token = new URL((await stream).url()).searchParams.get('token');
await page.getByLabel('URL GitHub').waitFor();
const ask = (route, body) => page.evaluate(async ([route, body, token]) => {
  const answer = await fetch(route, { method: body ? 'POST' : 'GET', headers: { 'X-Daodan-Token': token, ...(body && { 'Content-Type': 'application/json' }) },
    ...(body && { body: JSON.stringify(body) }) });
  return { status: answer.status, body: await answer.json().catch(() => null) };
}, [route, body ?? null, token]);

const nav = page.getByRole('navigation', { name: 'Viste', exact: true });
const go = async name => {
  await nav.getByRole('button', { name: new RegExp(`^${name}`) }).click();
  await page.getByRole('main', { name, exact: true }).waitFor();
};
const main = page.getByRole('main'), foot = page.locator('[data-slot="app-shell-actions"]');

// -- the machine, by hand
const machineIs = async (word, seconds) => {
  await main.getByRole('status').filter({ hasText: new RegExp(`^${word}$`) }).waitFor({ timeout: seconds * 1000 });
  say('MACHINE', word);
};
const press = async name => { say('PRESS', name); await main.getByRole('button', { name, exact: true }).click(); };
await go('Macchine');
await pause(6000);
say('MACHINE AT FIRST', (await main.innerText()).replace(/\s+/g, ' ').slice(0, 300));
await shot('macchina prima');
await press('Avvia');
await machineIs('Accesa', 900);
await pause(5000);
await shot('macchina accesa a mano');

// -- the repository
await go('Analisi');
await page.getByLabel('URL GitHub').fill(url);
await foot.getByRole('button', { name: 'Verifica accesso', exact: true }).click();
await main.getByText('Accesso', { exact: false }).first().waitFor().catch(() => {});
await pause(4000);
await shot('repository verificata');
// The page asks for an AI profile before it starts an analysis: none is on this machine, so its own request is sent without one.
const chosen = await ask('/api/app/select', { url, branch });
say('SELECT', chosen.status, JSON.stringify(chosen.body?.job ?? chosen.body).slice(0, 300));
assert.equal(chosen.status, 200);

// -- the analysis
const steps = main.getByRole('list', { name: 'Percorso di analisi', exact: true });
const drawer = page.getByRole('complementary', { name: 'Richieste', exact: true });
const status = page.getByRole('status').filter({ hasText: 'Analisi in corso' });
const counts = new Map(), taken = new Set(), hosts = [];
let last = '', idle = 0, ended = false;
let stopAt = process.env.STOP_AT;
while (Date.now() - began < Number(minutes) * 60000) {
  await pause(1200);
  // What asks for a host waits for the person: «Consenti», for this analysis alone.
  const cards = drawer.getByRole('article', { name: /vuole accedere/ });
  if (await cards.count().catch(() => 0)) {
    const text = (await cards.first().innerText().catch(() => '')).replace(/\s+/g, ' ');
    if (!hosts.length) await shot('richiesta di rete');
    hosts.push(text.slice(0, 160));
    say('ONCE', text.slice(0, 200));
    await cards.first().getByRole('button', { name: 'Consenti', exact: true }).click({ timeout: 5000 }).catch(error => say('NOT PRESSED', error.message.split('\n')[0]));
    await pause(700);
    if (!(await cards.count().catch(() => 0))) await drawer.getByRole('button', { name: 'Chiudi', exact: true }).click({ timeout: 3000 }).catch(() => {});
    continue;
  }
  const state = (await ask('/api/app/state').catch(() => null))?.body;
  if (state?.job?.state === 'failed') throw new Error(`the preparation failed: ${JSON.stringify(state.job)}`);
  const now = state?.run?.plan?.steps?.find(step => step.state === 'running');
  if (state?.context && state.run?.plan && !now && !(await status.count().catch(() => 1))) {
    if (++idle >= 8) { ended = true; break; }
    continue;
  }
  idle = 0;
  // The step under way, on the screen.
  const running = steps.getByRole('listitem').filter({ hasText: /, in corso/ }).first();
  if (await running.count().catch(() => 0)) {
    if (await running.getAttribute('aria-current').catch(() => '') !== 'step') await running.getByRole('button').first().click({ timeout: 3000 }).catch(() => {});
  }
  const bar = main.getByRole('progressbar', { name: 'Azione in corso' }).first();
  if (!(await bar.count().catch(() => 0))) continue;
  const said = await bar.getAttribute('aria-valuetext').catch(() => null) ?? '';
  const step = now?.id ?? '?';
  const around = (await bar.locator('xpath=..').innerText().catch(() => '')).replace(/\s+/g, ' ').slice(0, 200);
  const line = `${step} | ${around} | ${said}`;
  if (line !== last) { say('BAR', line); last = line; }
  const work = main.getByRole('list', { name: 'Container al lavoro' });
  if (stopAt === step && await work.count().catch(() => 0)) {
    // «Spegni» with an analysis at work: the machine goes off at once, the analysis is stopped and can be started again.
    stopAt = '';
    await go('Macchine');
    await pause(4000);
    await shot('macchina durante l analisi');
    const pressed = Date.now();
    await press('Spegni');
    await machineIs('Spenta', 60);
    say('TURNED OFF after', Date.now() - pressed, 'ms');
    await shot('macchina spenta durante l analisi');
    await pause(30000);
    const stopped = (await ask('/api/app/state')).body, machine = (await ask('/api/app/machine')).body;
    say('STOPPED', JSON.stringify(stopped.run?.pass ?? null).slice(0, 400), 'MACHINE', JSON.stringify(machine).slice(0, 300));
    assert.equal(machine.state, 'off');
    await go('Analisi');
    await page.getByRole('status').filter({ hasText: 'Analisi fermata' }).waitFor();
    say('PAGE', (await main.innerText()).replace(/\s+/g, ' ').slice(0, 1200));
    await shot('analisi fermata');
    await main.getByRole('button', { name: 'Rianalizza', exact: true }).click();
    say('PRESS Rianalizza');
    await pause(8000);
    continue;
  }
  if (!taken.has(`${step} work`) && !/\d/.test(said) && await work.count().catch(() => 0) && /Scaricati/.test(await work.innerText().catch(() => ''))) {
    taken.add(`${step} work`);
    await shot(`${step} sta lavorando`);
  }
  const count = /^([\d.]+)(?: di ([\d.]+))? ([^,]+?)(?:, (\d+)%| finora)$/.exec(said);
  if (!count) continue;
  const [, done, total, unit, percent] = count, name = `${step} ${unit}`;
  const values = counts.get(name) ?? counts.set(name, []).get(name);
  if (values.at(-1) !== said) values.push(said);
  for (const mark of percent === undefined ? ['finora'] : [0, 40, 80].filter(level => Number(percent) >= level).map(String)) {
    if (taken.has(`${name} ${mark}`)) continue;
    taken.add(`${name} ${mark}`);
    await shot(`${name} ${percent === undefined ? done : `${percent}%`}`);
    break;
  }
}
await shot(ended ? 'fine analisi' : 'tempo finito');
const state = (await ask('/api/app/state')).body;
say('ENDED', ended, 'after', Math.round((Date.now() - began) / 1000), 's');
for (const step of state.run?.plan?.steps ?? []) say('STEP', step.id, step.state, step.started_at ?? '', step.finished_at ?? step.ended_at ?? '', JSON.stringify(step.cause ?? '').slice(0, 300));
for (const action of state.run?.plan?.actions ?? []) if (action.cause || action.state !== 'done') say('ACTION', action.id, action.state, JSON.stringify(action.cause ?? '').slice(0, 600));
for (const gap of state.run?.plan?.gaps ?? []) say('GAP', JSON.stringify(gap).slice(0, 400));
say('PASS', JSON.stringify(state.run?.pass ?? null).slice(0, 600));
for (const [name, values] of counts) say('COUNT', name, values.length, 'values:', values.slice(0, 3).join(' · '), '…', values.slice(-2).join(' · '));
say('HOSTS', hosts.length);

// -- the machine after it, then by hand again
await go('Macchine');
await machineIs('Spenta', 180);
await shot('macchina dopo l’analisi');
await press('Avvia');
await machineIs('Accesa', 300);
await press('Spegni');
await machineIs('Spenta', 120);
await shot('macchina spenta a mano');
await browser.close();
assert(ended, 'the analysis did not end in time');
assert(!stopAt, `«Spegni» was never pressed: no container was seen at work in ${stopAt}`);
assert(['fresh', 'partial'].includes(state.run?.pass?.state), `the analysis ended as ${state.run?.pass?.state}`);
const whole = [...counts.values()].some(values => values.some(said => said.includes('%')));
assert.equal(whole, process.env.PERCENTAGE !== 'false', whole ? 'a percentage where the tool gives no total' : 'no count with a percentage was seen');
assert(counts.size, 'no count was seen');
