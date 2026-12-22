// Uses Daodan's own window as a person does, over WebView2's debugging port: writes the address, starts the analysis, allows
// each host for this analysis alone, waits for the end and reads «Attività» of the step «Esecuzione».
import { chromium } from 'playwright';
import { execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';

const [address, out, minutes] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const say = (...words) => console.log(new Date().toISOString().slice(11, 19), ...words);
const pause = ms => new Promise(done => setTimeout(done, ms));
const until = async (what, limit, read) => {
  let why;
  for (const end = Date.now() + limit; Date.now() < end; await pause(1000)) {
    const found = await read().catch(error => { why = error.message; });
    if (found) return found;
  }
  throw new Error(`${what}: not within ${limit / 1000} s${why ? `, ${why}` : ''}`);
};
// The whole desktop, for the frame of the window and what Windows shows over it.
const desktop = name => {
  try {
    execFileSync('powershell.exe', ['-NoProfile', '-Command',
  `Add-Type -AssemblyName System.Windows.Forms, System.Drawing; $b = [Windows.Forms.SystemInformation]::VirtualScreen;
   $i = New-Object Drawing.Bitmap $b.Width, $b.Height; ([Drawing.Graphics]::FromImage($i)).CopyFromScreen($b.Location, [Drawing.Point]::Empty, $b.Size);
   $i.Save('${out}\\${name}.png')`], { stdio: 'inherit' });
  } catch (error) { say('no picture of the desktop', error.message.split('\n')[0]); }
};

const browser = await until('the debugging port', 120000, () => chromium.connectOverCDP('http://127.0.0.1:9222'));
const page = await until('the page of the App', 120000, async () => browser.contexts().flatMap(one => one.pages()).find(one => one.url().startsWith('http://127.0.0.1:')));
page.setDefaultTimeout(30000);
let token = new URL(page.url()).searchParams.get('token');
page.on('request', request => { token ||= request.headers()['x-daodan-token']; });
page.on('pageerror', error => say('PAGE ERROR', error.message));
const shot = name => page.screenshot({ path: `${out}/${name}.png` });
const foot = page.locator('[data-slot="app-shell-actions"]');
await page.getByLabel('URL GitHub').waitFor();
say('window open', new URL(page.url()).pathname, await page.title());
desktop('1-finestra');
try {
  await page.getByLabel('URL GitHub').fill(address);
  say('tests and apps on:', await page.getByRole('switch', { name: 'Esegui i test e le app del progetto' }).isChecked());
  await foot.getByRole('button', { name: 'Verifica accesso' }).click();
  await foot.getByRole('button', { name: /Avvia l.analisi/ }).click({ timeout: 120000 });
  say('analysis asked');
  await shot('2-avvio');
  const state = () => page.evaluate(async key => {
    const answer = await fetch('/api/app/state', { headers: { 'X-Daodan-Token': key } });
    if (!answer.ok) throw new Error(`the state answered ${answer.status}`);
    return answer.json();
  }, token);
  let said = '', last, unread = 0, seen = Date.now();
  const end = Date.now() + minutes * 60000;
  for (;; await pause(5000)) {
    if (Date.now() > end) throw new Error(`the analysis did not end within ${minutes} minutes`);
    const asked = page.locator('[data-slot="permission-request"]').filter({ has: page.getByRole('button', { name: 'Consenti', exact: true }) }).first();
    if (await asked.isVisible().catch(() => false)) {
      say('asked:', (await asked.innerText()).replaceAll('\n', ' | ').slice(0, 300));
      await shot(`richiesta-${Date.now()}`);
      await asked.getByRole('button', { name: 'Consenti', exact: true }).click().catch(error => say('answer not given', error.message.split('\n')[0]));
    }
    if (Date.now() - seen > 60000) {
      seen = Date.now();
      await shot('ora').catch(() => {});
    }
    last = await state().catch(error => { say('state not read', error.message.split('\n')[0]); });
    if (!last && (unread += 1) > 5) throw new Error('the state is not readable');
    if (!last) continue;
    unread = 0;
    writeFileSync(`${out}/state.json`, JSON.stringify(last, null, 1));
    if (last.job?.state === 'failed') throw new Error(`preparation failed: ${JSON.stringify(last.job)}`);
    const steps = last.run?.plan?.steps ?? [], pass = last.run?.pass?.state;
    const now = JSON.stringify([last.job?.state, pass, ...steps.map(step => `${step.id}:${step.state}`), (last.egress ?? []).length]);
    if (now !== said) say(said = now);
    // `FINAL` of daodan/core/app.py: what the page itself takes as the end of an analysis.
    if (steps.length && ['fresh', 'partial', 'unavailable', 'failed', 'off'].includes(pass) && !steps.some(step => step.state === 'running')) break;
  }
  say('analysis ended');
  await page.getByRole('main').getByRole('list', { name: 'Percorso di analisi', exact: true }).getByRole('button', { name: /^Esecuzione/ }).click();
  await shot('3-esecuzione');
  const activity = page.getByRole('button', { name: /^Attività/ }).first();
  if (await activity.getAttribute('aria-pressed') !== 'true') await activity.click();
  await page.getByRole('heading', { name: 'Eventi' }).waitFor();
  await shot('4-attivita');
  for (const more of await page.getByRole('button', { name: /event[oi]/ }).all()) await more.click().catch(() => {});
  const text = await page.locator('body').innerText();
  writeFileSync(`${out}/attivita.txt`, text);
  say('«Attività» says:');
  for (const line of text.split('\n')) if (/Modulo disponibile|Avviato|Avvio |Comando terminato|Test (riuscito|fallito)|Memoria esaurita|Preparazione dell.ambiente fallita/.test(line)) console.log('   ', line);
  desktop('5-fine');
} catch (error) {
  await shot('errore').catch(() => {});
  desktop('errore-desktop');
  writeFileSync(`${out}/pagina.txt`, await page.locator('body').innerText().catch(() => ''));
  throw error;
} finally {
  await browser.close();  // leaves the window: it only ends this connection
}
