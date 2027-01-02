// Where a run goes and on what: run.json, beside its results. It is there from the start, so a run cut short still says what it was.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const root = path.join(import.meta.dirname, '..');
const onVm = () => process.platform === 'win32'
  && ['VmTest/ready.txt', 'VmTest/pronta.txt'].some((file) => fs.existsSync(path.join(process.env.ProgramFiles, file)));
/** The mark the kit leaves on the VM it has prepared (vm/windows/setup-windows.ps1). GitHub's machines live for one run. */
export const place = process.env.RUNNER_ENVIRONMENT === 'github-hosted' ? 'GitHub' : onVm() ? 'VM' : 'this PC';
/** Nobody works on this machine: a case may take its mouse and its desktop. */
export const APART = place !== 'this PC';

function protocol() {
  const file = path.join(root, 'protocol.json');
  if (!fs.existsSync(file)) return undefined;
  try { return JSON.parse(fs.readFileSync(file, 'utf8')).version; } catch { return undefined; }
}

/** The version of AUAT, or of the cases in `folder`. A kit has no repository: it carries the answers of the computer that made it (auat.mjs, kit). */
export function commit(folder = root) {
  const carried = path.join(folder, folder === root ? 'app/commit.txt' : 'commit.txt');
  if (fs.existsSync(carried)) return fs.readFileSync(carried, 'utf8');
  try {
    const git = (...words) => execFileSync('git', ['-C', folder, ...words], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
    return git('rev-parse', '--short', 'HEAD') + (git('status', '--porcelain', '--', '.') ? ' with uncommitted changes' : '');
  } catch { return 'unrecorded'; }
}

export class Run {
  constructor(folder, about) {
    this.file = path.join(folder, 'run.json');
    this.about = {};
    const version = protocol();
    this.add({ ...about, place, system: `${os.version()} ${os.release()}`, ...(version && { protocol: version }), commit: commit(), began: new Date().toISOString() });
  }
  add(more) { fs.writeFileSync(this.file, JSON.stringify(Object.assign(this.about, more), null, 2)); }
  /** `how`: DONE, or the code that stopped it. */
  end(how) { this.add({ end: how, ended: new Date().toISOString() }); }
}
