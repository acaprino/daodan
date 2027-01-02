// Opens a released WebView2 program on an invented profile, gives its page to the cases and closes it as a person does.
// The launch comes from qamille-enterprise/collaudo/qamille.mjs.
import { execFile, spawn } from 'node:child_process';
import fs from 'node:fs';
import net from 'node:net';
import path from 'node:path';
import { promisify } from 'node:util';
import { chromium } from 'playwright-core';
import { alive } from './cases.mjs';
import { Stop } from './outcome.mjs';
import { place } from './run.mjs';

const run = promisify(execFile);
const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
/** Windows PowerShell, which every Windows has. Values go in the environment, never in the text of the script. */
export const powershell = async (script, env = {}) => (await run('powershell.exe', ['-NoProfile', '-NonInteractive', '-Command', script], { env: { ...process.env, ...env } })).stdout.trim();

/** Waits for `check()` to give something, or stops with `code`: a case waits for a fact, never for a time. */
export async function until(code, check, { timeout = 30_000, every = 250 } = {}) {
  const deadline = Date.now() + timeout;
  for (;;) {
    alive();
    try {
      const found = await check();
      if (found) return found;
    } catch (error) {
      if (error instanceof Stop) throw error;
    }
    if (Date.now() > deadline) throw new Stop(code);
    await delay(every);
  }
}

async function freePort() {
  const server = net.createServer();
  await new Promise((resolve, reject) => { server.once('error', reject); server.listen(0, '127.0.0.1', resolve); });
  const { port } = server.address();
  await new Promise((resolve) => server.close(resolve));
  return port;
}

// Only what Windows itself needs: no key, no token and no setting of the person reaches the program.
const SYSTEM = /^(systemroot|systemdrive|windir|comspec|pathext|os|processor_.*|number_of_processors|program(files|w6432|data).*|commonprogram.*|allusersprofile|public|computername|username|userdomain)$/i;
const NO_NETWORK = 'http://127.0.0.1:9';
// On GitHub's machines every program runs as administrator. There WebView2, from its version 150, ignores the variable with its
// arguments and reads only this policy (MicrosoftEdge/WebView2Feedback#5640). Those machines are thrown away after the run.
const POLICY = 'HKLM\\SOFTWARE\\Policies\\Microsoft\\Edge\\WebView2\\AdditionalBrowserArguments';

export class Session {
  #page = null;
  doing = '';

  /** `folder`: the unpacked release. `root`: the temporary folder of this run, where the invented profile is. */
  constructor({ app, folder, root, recording }) {
    Object.assign(this, { app, folder, root, recording, child: null, browser: null });
  }

  /** Makes the invented profile and the environment that points there. */
  profile() {
    const { root, app } = this;
    const dir = (...names) => { const one = path.join(root, ...names); fs.mkdirSync(one, { recursive: true }); return one; };
    this.home = dir('home');
    dir('home/Desktop'); // without it Windows covers the folder picker with "Location is not available"
    const [windows, profile] = [process.env.SystemRoot, this.home];
    this.env = {
      ...Object.fromEntries(Object.entries(process.env).filter(([name]) => SYSTEM.test(name))),
      PATH: [path.join(windows, 'System32'), windows, path.join(windows, 'System32/WindowsPowerShell/v1.0')].join(';'),
      USERPROFILE: profile, HOME: profile, APPDATA: dir('home/AppData/Roaming'), LOCALAPPDATA: dir('home/AppData/Local'), TEMP: dir('tmp'), TMP: dir('tmp'),
      WEBVIEW2_USER_DATA_FOLDER: dir('webview'), HTTPS_PROXY: NO_NETWORK, HTTP_PROXY: NO_NETWORK,
      ...app.env(dir('data')),
    };
  }

  get page() { alive(); return this.#page; }

  /** What shows the app, for the record of the run. */
  async machine() {
    const [width, height, scale] = await this.#page.evaluate(() => [screen.width, screen.height, devicePixelRatio]);
    return { browser: `WebView2 ${this.browser.version()}`, screen: `${width}×${height}, scale ${Math.round(scale * 100)}%` };
  }

  async start() {
    const port = await freePort();
    const exe = path.join(this.folder, this.app.exe);
    const told = `--remote-debugging-port=${port}`;
    if (place === 'GitHub') await run('reg', ['add', POLICY, '/v', path.basename(exe), '/t', 'REG_SZ', '/d', told, '/f']);
    this.child = spawn(exe, [], { cwd: this.root, stdio: 'ignore', env: { ...this.env, WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS: told } });
    let failed = false;
    this.child.on('error', () => { failed = true; });
    await until('WINDOW_NOT_OPENED', async () => {
      if (failed || this.child.exitCode !== null) throw new Stop('CLOSED_AT_START');
      return (await fetch(`http://127.0.0.1:${port}/json/version`, { signal: AbortSignal.timeout(1000) })).ok;
    }, { timeout: 60_000 });
    this.browser = await chromium.connectOverCDP(`http://127.0.0.1:${port}`);
    this.#page = await until('PAGE_MISSING', () => this.browser.contexts()[0].pages().find((one) => /tauri\.localhost/.test(one.url())));
    this.#page.setDefaultTimeout(15_000);
    await this.app.ready(this.#page);
    await this.recording?.start(this.#page);
  }

  /** The processes of this release or on this profile, whoever started them. */
  async leftovers() {
    const found = await powershell(`Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne $PID -and ("$($_.ExecutablePath)".StartsWith($env:LOOK_FOLDER, 'OrdinalIgnoreCase') -or "$($_.CommandLine)".IndexOf($env:LOOK_ROOT, [StringComparison]::OrdinalIgnoreCase) -ge 0) } | ForEach-Object { $_.ProcessId }`, { LOOK_FOLDER: this.folder + path.sep, LOOK_ROOT: this.root });
    return found.split(/\s+/).filter(Boolean).map(Number);
  }

  /** As a person closes it; it must leave no process behind. */
  async quit() {
    await this.recording?.stop();
    await this.app.close(this.#page).catch(() => {}); // the page goes away under the click: what follows says how it went
    await until('DID_NOT_CLOSE', () => this.child.exitCode !== null);
    await this.browser.close().catch(() => {});
    this.#page = null;
    await until('LEFTOVER_PROCESSES', async () => !(await this.leftovers()).length, { timeout: 20_000, every: 500 });
  }
  async restart() { await this.quit(); await this.start(); }

  /** Only the processes of this run: they are found by its own folders. */
  async kill() {
    await this.recording?.stop();
    await this.browser?.close().catch(() => {});
    this.#page = null;
    await until('LEFTOVER_PROCESSES', async () => {
      const left = await this.leftovers();
      await Promise.all(left.map((pid) => run('taskkill', ['/PID', String(pid), '/T', '/F']).catch(() => {})));
      return !left.length;
    }, { every: 500 });
  }
  /** After a case that failed: the app afresh when it has closed, no longer answers, or `force`. */
  async revive(force) {
    const answers = !force && this.#page && this.child.exitCode === null && await Promise.race([this.#page.evaluate(() => true).catch(() => false), delay(5000)]);
    if (answers) return;
    await this.kill();
    await this.start();
  }
}
