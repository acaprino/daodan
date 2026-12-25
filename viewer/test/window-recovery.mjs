// Automated WebView2 window recovery check for the packaged Windows portable release (DR-D30, D13.3).
// Connects over CDP to Daodan.exe, opens a reference .daodan file, verifies all eight views in the sidebar,
// terminates only the window's private Python server, and verifies that a single replacement server restores
// the selection in the same window with no active analysis run.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { basename, resolve } from 'node:path';
import { setTimeout as pause } from 'node:timers/promises';
import { chromium } from 'playwright';

const [, , pidArg, runtimeArg, sampleArg] = process.argv;
const owner = Number(pidArg);
assert(Number.isSafeInteger(owner) && owner > 0, 'expected positive window PID');
const expectedPython = resolve(runtimeArg).toLowerCase();
const sample = resolve(sampleArg);
const sampleName = basename(sample);

const VIEWS = ['Panoramica', 'Analisi', 'Grafo', 'Codice', 'Modifiche', 'Problemi', 'Esplorazione', 'Motore', 'Macchine'];

function server() {
  const escaped = expectedPython.replaceAll("'", "''");
  const pid = execFileSync('powershell.exe', ['-NoProfile', '-Command', `
    $children = @(Get-CimInstance Win32_Process -Filter "ParentProcessId=${owner} AND Name='python.exe'" |
      Where-Object { $_.ExecutablePath -and $_.ExecutablePath.ToLowerInvariant() -eq '${escaped}' })
    if ($children.Count -ne 1) { throw "expected one private Python, found $($children.Count)" }
    $children[0].ProcessId
  `], { encoding: 'utf8' }).trim();
  const numeric = Number(pid);
  assert(Number.isSafeInteger(numeric) && numeric > 0, `invalid server PID: ${pid}`);
  return numeric;
}

for (let i = 0; ; ++i) {
  if (await fetch('http://127.0.0.1:9222/json/version').then(r => r.ok, () => false)) break;
  if (i === 90) throw new Error('WebView2 remote debugging endpoint did not start within 90s');
  await pause(1000);
}

const browser = await chromium.connectOverCDP('http://127.0.0.1:9222');
try {
  let page;
  for (let i = 0; i < 30; ++i) {
    page = browser.contexts()[0]?.pages()?.[0];
    if (page) break;
    await pause(500);
  }
  assert(page, 'WebView2 page not found');
  page.setDefaultTimeout(45000);
  await page.getByLabel('URL GitHub').waitFor();

  const nav = page.getByRole('navigation', { name: 'Viste', exact: true });
  const selected = page.getByRole('status').filter({ hasText: 'File aperto' }).getByText(sampleName, { exact: true });

  async function checkViews() {
    await nav.waitFor();
    await selected.waitFor();
    for (const name of VIEWS) {
      const button = nav.getByRole('button', { name: new RegExp(`^${name}`) });
      await button.waitFor();
      await button.click();
      await page.getByRole('main', { name, exact: true }).waitFor();
      console.log('View:', name);
    }
    await selected.waitFor();
    console.log('Selected project visible across views:', VIEWS.join(', '));
  }

  const upload = page.waitForResponse(r => new URL(r.url()).pathname === '/api/app/project/upload');
  await page.getByRole('region', { name: 'Apri un file .daodan' }).locator('input[type=file]').setInputFiles(sample);
  const state = (await (await upload).json()).state;
  assert.equal(state.context.opened_file, sampleName);
  assert.equal(state.run, null);
  await checkViews();

  const first = server();
  let reloaded = false;
  page.on('framenavigated', frame => {
    if (frame === page.mainFrame() && frame.url().startsWith('http://127.0.0.1:')) reloaded = true;
  });
  const restored = page.waitForRequest(r => reloaded && new URL(r.url()).pathname === '/api/stream');
  console.log('Ending the server of the test window', owner, first);
  process.kill(first);

  const stream = new URL((await restored).url());
  const next = await page.evaluate(async token => {
    const response = await fetch('/api/app/state', { headers: { 'X-Daodan-Token': token } });
    if (!response.ok) throw new Error('Could not read the restored selection');
    return response.json();
  }, stream.searchParams.get('token'));

  assert.deepEqual(next.context, state.context);
  assert.equal(next.run, null);
  await checkViews();

  const second = server();
  assert.notEqual(first, second);
  console.log('Same window and selection, no analysis, one replacement server:', second);
} finally {
  await browser.close();
}
