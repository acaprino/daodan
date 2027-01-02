// AUAT: Gherkin acceptance tests on Windows and isolated web previews.
//   node auat.mjs run [<app>] [live] [mobile] [unit …]    here: on this PC or on the VM/CI
//   node auat.mjs units [<app>] [live] [mobile] [unit …]  unit matrix JSON for CI runners
//   node auat.mjs machines [provider|capability] [--env] [--status]   Project VMs and GitHub Actions
//   node auat.mjs report [--out <dir>] [<app>] [dir …]    one report from runs of the same program
//   node auat.mjs init|upgrade|protocol <project-dir>     manage the versioned stampino in a project
//   node auat.mjs vm <command> [argument]                 the Windows VM on Google Cloud (vm/vm.sh)
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { runCases } from './core/cases.mjs';
import { candidate, isEmbedded, playbook, stage, units } from './core/playbook.mjs';
import { codeOf, Stop } from './core/outcome.mjs';
import { putBack, setAside } from './core/profile.mjs';
import { program } from './core/program.mjs';
import { APART, commit, Run } from './core/run.mjs';
import { Recording } from './core/recording.mjs';
import { report, runsIn } from './core/report.mjs';

const here = import.meta.dirname;
const [command, ...rest] = process.argv.slice(2);
const RUNS = path.join(here, 'runs');
const embedded = isEmbedded();
const splitApp = (args) => (embedded ? [undefined, ...args] : args);

const running = (pid) => { try { return process.kill(pid, 0); } catch { return false; } };
const exitStatus = count => count.failed ? 2 : count.blocked ? 4 : 0;

async function check(name, ...wanted) {
  const plan = await playbook(name, wanted);
  if (plan.app.type === 'web') console.log('CANDIDATE', candidate(plan).sha256);
  console.log('CONNECTED STEPS', plan.cases.length, plan.cases.map(c => c.id).join(' '));
}

async function listUnits(name, ...wanted) {
  const plan = await playbook(name, wanted);
  console.log(JSON.stringify(units(plan)));
}

async function inventory(name, ...wanted) {
  const { cases } = await playbook(name, [], true);
  const groups = Object.groupBy(cases, c => c.unit);
  const ready = list => list.filter(c => !c.blocked).length;
  for (const key of wanted.length ? wanted : Object.keys(groups)) {
    const list = groups[key];
    if (!list) throw new Stop('UNKNOWN_UNIT');
    console.log(key, ready(list) + '/' + list.length);
    if (wanted.length) for (const c of list) console.log(c.id, c.blocked ? 'missing step ' + c.missing : 'connected', 'line', c.line);
  }
  console.log('APP TOTAL', ready(cases) + '/' + cases.length, 'connected, not executed');
}

/** The cases of a project and what they need, for a machine that has neither the project nor a repository. */
function kit(folder, plan) {
  stage(folder, plan);
  fs.writeFileSync(path.join(folder, 'app/commit.txt'), commit());
  fs.writeFileSync(path.join(folder, 'app', plan.name, 'commit.txt'), commit(plan.dir));
}

const fresh = (name) => path.join(RUNS, `${new Date().toISOString().slice(0, 19).replace(/[:T]/g, '-')}-${name}`);
/** What was decided on the cases that failed: it stays with the cases, in the repository of the app. */
const judged = (dir) => {
  const file = ['judgments.json', 'giudizi.json'].map(name => path.join(dir, name)).find(p => fs.existsSync(p));
  return file ? JSON.parse(fs.readFileSync(file, 'utf8')) : {};
};
function writeReport(folder, dir, cases, runs) {
  const count = report(folder, cases, runs, judged(dir));
  console.log(`REPORT\t${path.join(folder, 'index.html')}\n\t${path.join(folder, 'report.md')}`);
  return count;
}

/** Without folders: every run in runs/ of the program tried last. */
async function together(...args) {
  let out = null;
  const pos = [];
  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--out') {
      if (!args[i + 1]) throw new Stop('MISSING_OUT_DIR');
      out = path.resolve(args[++i]);
    } else pos.push(args[i]);
  }
  const [name, ...folders] = splitApp(pos);
  const { name: appName, app, dir, cases } = await playbook(name, [], true);
  let runs = (folders.length ? folders : [RUNS])
    .filter((folder) => fs.existsSync(folder))
    .flatMap((folder) => runsIn(path.resolve(folder)))
    .filter((run) => run.about.app === appName || (embedded && run.about.name === app.name));
  if (!folders.length && runs.length) runs = runs.filter((run) => run.about.sha256 === runs.at(-1).about.sha256);
  if (!runs.length) throw new Stop('NO_RUNS');
  const folder = out ?? path.join(RUNS, embedded ? 'report' : `report-${appName}`);
  fs.mkdirSync(folder, { recursive: true });
  console.log(JSON.stringify(writeReport(folder, dir, cases, runs)));
}

/** The cases of a run, whatever opens the app; then the closing, and the report also after an error. */
async function web(plan, recording, run, results) {
  const { browser } = await import('./core/web.mjs');
  const { mobile, source, cases } = plan;
  fs.writeFileSync(path.join(recording.folder, 'candidate.json'), JSON.stringify(candidate(plan), null, 2));
  const s = await browser({ folder: source.preview, live: source.live, photos: source.photos, mobile, recording });
  run.add({ browser: s.browser });
  try { return exitStatus(await runCases({ cases, s, recording, file: results, apart: APART, beforeAttempt: s.start })); }
  finally { await s.quit(); }
}

async function desktop({ name, app, cases }, { folder }, recording, run, results) {
  const { Session } = await import('./core/session.mjs');
  const root = path.join(os.tmpdir(), `auat-${name}`); // always the same: the next run finds what one cut short left there
  const mine = path.join(process.env.APPDATA, app.roaming), aside = path.join(here, 'restore', name);
  const holder = Number(fs.existsSync(path.join(aside, 'pid')) && fs.readFileSync(path.join(aside, 'pid'), 'utf8'));
  if (holder && running(holder)) throw new Stop('ALREADY_RUNNING');
  const s = new Session({ app, folder, root, recording });
  let ended, stopped;
  try {
    await s.kill(); // the folders are of AUAT alone: a process there is of a run that was cut short
    fs.rmSync(root, { recursive: true, force: true, maxRetries: 20, retryDelay: 500 });
    setAside(mine, aside);
    fs.writeFileSync(path.join(aside, 'pid'), String(process.pid));
    s.profile();
    app.seed(s);
    await s.start();
    run.add(await s.machine());
    ended = exitStatus(await runCases({ cases, s, recording, file: results, apart: APART }));
    await s.quit();
  } catch (error) { error.where = s.doing; stopped = error; }
  // Always, also after an error: no process stays, and the files of the person are as they were.
  try {
    await s.kill();
    putBack(mine, aside);
    fs.rmSync(root, { recursive: true, force: true, maxRetries: 20, retryDelay: 500 });
    console.log('CLEANUP\tDONE');
  } catch (error) { console.log(`CLEANUP\t${codeOf(error)}`); run.end(`CLEANUP_${codeOf(error)}`); return 3; }
  if (stopped) throw stopped;
  return ended;
}

async function execute(name, ...wanted) {
  const plan = await playbook(name, wanted);
  const { name: appName, app, cases, dir, mobile } = plan;
  if (app.remoteOnly && !APART) throw new Stop('BLOCKED_REQUIRES_VM');
  const isWeb = app.type === 'web';
  const files = isWeb ? candidate(plan) : await program(app, path.join(here, 'programs'));
  const recording = new Recording(fresh(appName));
  const { folder } = recording, results = path.join(folder, 'results.jsonl');
  const run = new Run(folder, { app: appName, name: app.name, version: app.version, file: files.file, sha256: files.sha256, url: files.url, mobile, casesCommit: commit(dir), cases: cases.map((one) => one.id) });
  console.log(`START\t${app.name} ${app.version}\t${run.about.place}\t${cases.length} cases`);
  try {
    const ended = isWeb ? await web(plan, recording, run, results) : await desktop(plan, files, recording, run, results);
    if (!run.about.end) run.end('DONE');
    return ended;
  } catch (error) { run.end(codeOf(error)); throw error; }
  finally {
    const count = writeReport(folder, dir, cases, runsIn(folder));
    console.log(`DONE\t${JSON.stringify(count)}`);
    if (fs.existsSync(results) && fs.readFileSync(results, 'utf8').includes('BLOCKED_REQUIRES_VM')) console.log('VM\tSome cases require a separate machine: see "On the VM" in README.md');
  }
}

async function loadProtocol() {
  const file = path.join(here, 'core/protocol.mjs');
  if (!fs.existsSync(file)) throw new Stop('TEMPLATE_REPO_ONLY');
  return import('./core/protocol.mjs');
}

async function init(...args) {
  const { initProject } = await loadProtocol();
  let name;
  const pos = [];
  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--name') {
      if (!args[i + 1]) throw new Stop('MISSING_APP_NAME');
      name = args[++i];
    } else pos.push(args[i]);
  }
  const info = initProject(pos[0], { name });
  console.log(`INIT\t${info.protocol} ${info.version}\tapp=${info.app.APP_SLUG}\tcreated=${info.created.length}\tskipped=${info.skipped.length}`);
  if (info.skipped.length) console.log(`SKIPPED\t${info.skipped.join(', ')}`);
}

async function upgrade(...args) {
  const { upgradeProject } = await loadProtocol();
  const adopt = args.includes('--adopt');
  const target = args.find((arg) => arg !== '--adopt');
  const info = upgradeProject(target, { adopt });
  console.log(`UPGRADE\t${info.protocol}\t${info.from ?? 'unmanaged'} -> ${info.to}\tupdated=${info.updated.length}\tunchanged=${info.unchanged.length}\tremoved=${info.removed.length}`);
  if (info.updated.length) console.log(`UPDATED\t${info.updated.join(', ')}`);
  if (info.removed.length) console.log(`REMOVED\t${info.removed.join(', ')}`);
  if (info.changedTemplates.length) console.log(`TEMPLATES_CHANGED\t${info.changedTemplates.join(', ')}`);
  if (info.missingScaffold.length) console.log(`MISSING_SCAFFOLD\t${info.missingScaffold.join(', ')}`);
}

async function protocol(...args) {
  const { protocolStatus } = await loadProtocol();
  const target = args[0] === 'status' ? args[1] : args[0];
  const info = protocolStatus(target);
  console.log(`PROTOCOL\t${info.state}\tinstalled=${info.installed ?? 'none'}\tlatest=${info.latest}`);
  if (info.changedManaged.length) console.log(`CHANGED_MANAGED\t${info.changedManaged.join(', ')}`);
  if (info.removedManaged.length) console.log(`REMOVED_MANAGED\t${info.removedManaged.join(', ')}`);
  if (info.changedTemplates.length) console.log(`TEMPLATES_CHANGED\t${info.changedTemplates.join(', ')}`);
  if (info.missingScaffold.length) console.log(`MISSING_SCAFFOLD\t${info.missingScaffold.join(', ')}`);
}

async function vm(...words) {
  if (embedded) throw new Stop('TEMPLATE_REPO_ONLY');
  const { bash } = await import('./vm/bash.mjs');
  if (process.platform === 'win32' && !fs.existsSync(bash)) { console.log('Git for Windows is required: vm.sh runs in its bash.'); return 1; }
  return spawnSync(bash, [path.join(here, 'vm/vm.sh'), ...words], { stdio: 'inherit' }).status ?? 1;
}

try {
  if (command === 'run') process.exitCode = await execute(...splitApp(rest));
  else if (command === 'check') await check(...splitApp(rest));
  else if (command === 'units') await listUnits(...splitApp(rest));
  else if (command === 'inventory') await inventory(...splitApp(rest));
  else if (command === 'machines') {
    if (!embedded) throw new Stop('PROJECT_ONLY');
    const { machines } = await import('./core/machines.mjs');
    const list = await machines(path.dirname(here), rest);
    process.stdout.write(JSON.stringify(list) + '\n');
    if (list.some(vm => vm.status === 'unavailable')) process.exitCode = 1;
  } else if (command === 'report') await together(...rest);
  else if (command === 'prepare') kit(rest[0], await playbook(...splitApp(rest.slice(1))));
  else if (command === 'init') await init(...rest);
  else if (command === 'upgrade') await upgrade(...rest);
  else if (command === 'protocol') await protocol(...rest);
  else if (command === 'vm') process.exitCode = await vm(...rest);
  else {
    console.log(embedded
      ? 'node auat.mjs inventory|check|units|run [live] [mobile] [unit …]\nnode auat.mjs report [--out <dir>] [folder …]\nnode auat.mjs machines [provider|capability] [--env] [--status]'
      : 'node auat.mjs inventory|check|units|run <app> [live] [mobile] [unit …]\nnode auat.mjs report [--out <dir>] <app> [folder …]\nnode auat.mjs init <dir> [--name <app>] | upgrade <dir> [--adopt] | protocol <dir>\nnode auat.mjs vm <command>');
    process.exitCode = 1;
  }
} catch (error) {
  console.log('STOPPED', codeOf(error), error.where ?? '');
  process.exitCode = 1;
}
