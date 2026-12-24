import { chromium } from 'playwright';
import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';
import { setTimeout as pause } from 'node:timers/promises';

const owner = Number(process.argv[2]);
assert(Number.isSafeInteger(owner) && owner > 0);
function server() {
  const pid = execFileSync('powershell.exe', ['-NoProfile', '-Command', `
    $children = @(Get-CimInstance Win32_Process -Filter "ParentProcessId=${owner} AND Name='python.exe'" |
      Where-Object { $_.ExecutablePath -eq "$env:RUNNER_TEMP\\app\\Daodan\\runtime\\python.exe" })
    if ($children.Count -ne 1) { throw "expected one private Python, found $($children.Count)" }
    $children[0].ProcessId
  `], {encoding:'utf8'}).trim();
  assert(Number.isSafeInteger(Number(pid)) && Number(pid)>0);
  return Number(pid);
}
for (let i=0; ; ++i) {
  if (await fetch('http://127.0.0.1:9222/json/version').then(r=>r.ok,()=>false)) break;
  if (i===90) throw Error('WebView2 did not start');
  await pause(1000);
}
const browser = await chromium.connectOverCDP('http://127.0.0.1:9222');
try {
  const page = browser.contexts()[0].pages()[0];
  page.setDefaultTimeout(45000);
  await page.getByLabel('URL GitHub').waitFor();
  const toolbar = page.getByRole('toolbar', { name:'Daodan', exact:true });
  const selected = page.getByRole('status').filter({hasText:'File aperto'}).getByText('koa.daodan', {exact:true});
  async function check() {
    const names = ['Panoramica','Analisi','Grafo','Codice','Esplorazione','Motore'];
    await toolbar.waitFor();
    assert.deepEqual((await toolbar.getByRole('button').allInnerTexts()).slice(0,6),names);
    await selected.waitFor();
    for (const name of names) {
      await toolbar.getByRole('button',{name, exact:true}).click();
      await page.getByRole('main',{name,exact:true}).waitFor();
      console.log('View:', name);
    }
    await selected.waitFor();
    console.log('Selected project visible, toolbar:', names.join(', '));
  }
  const upload = page.waitForResponse(r=>new URL(r.url()).pathname==='/api/app/project/upload');
  await page.getByRole('region',{name:'Apri un file .daodan'}).locator('input[type=file]').setInputFiles('published/examples/koa/koa.daodan');
  const state = (await (await upload).json()).state;
  assert.equal(state.context.opened_file,'koa.daodan');
  assert.equal(state.run,null);
  await check();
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
    const response = await fetch('/api/app/state', {headers:{'X-Daodan-Token':token}});
    if (!response.ok) throw Error('Could not read the restored selection');
    return response.json();
  }, stream.searchParams.get('token'));
  assert.deepEqual(next.context,state.context);
  assert.equal(next.run,null);
  await check();
  const second = server();
  assert.notEqual(first,second);
  console.log('Same window and selection, no analysis, one replacement server:', second);
} finally {
  await browser.close();
}
