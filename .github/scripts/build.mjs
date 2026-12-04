// The release build of the suite: the same file in every app (from acaprino/suite-ci, template/). It makes release/
// from what .github/release.json says, on Windows and on Linux: in the release (release-desktop.yml, with --ci) and on
// the owner's computer (build-release.bat, which then installs release/). The keys it reads:
//   npm      the folder where `npm ci` runs when its node_modules is missing
//   jobs     parallel Rust jobs of the build when CARGO_BUILD_JOBS is not set (the release sets it off main)
//   build    the commands that compile, run from the repository (cmd on Windows, bash elsewhere); release/ is
//            removed before them, and they may write into it
//   release  what is then copied into release/: "<path>" under its own name, "<path> -> <name>" under another, a
//            name ending in / being a folder; a * in the last part of a path takes every match, also none
//   exe      the program that must be in release/; with .github/scripts/installer.iss, Inno Setup 6 makes
//            release/installer/<app>-<version>-setup.exe from release/ (on Windows; required with --ci)
//   prepare  with --ci, commands run first (what the release installs or tests before the build)
//   checks   with --ci, commands run last, on what the build made (the release's tests of the program)
// Usage: node .github/scripts/build.mjs [--ci]
import { spawnSync } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, readdirSync, rmSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';

const ci = process.argv.includes('--ci');
const windows = process.platform === 'win32';
const fail = (message) => { console.error(`build: ${message}`); process.exit(1); };
const read = (...args) => {
  const result = spawnSync(process.execPath, ['.github/scripts/release.mjs', ...args], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'inherit'] });
  if (result.status !== 0) process.exit(1);
  return result.stdout.split(/\r?\n/).filter(Boolean);
};
const config = (key) => read('config', key);
const run = (command) => {
  console.log(`> ${command}`);
  const result = spawnSync(command, { stdio: 'inherit', shell: windows ? true : '/bin/bash' });
  if (result.status !== 0) fail(`${command} failed`);
};

const [app] = config('app');
const [version] = read('current');
const [exe] = config('exe');
const commit = spawnSync('git', ['rev-parse', '--short', 'HEAD'], { encoding: 'utf8' }).stdout?.trim() || '?';
console.log(`${app} ${version}, commit ${commit}`);

// Tauri's build scripts compile the Windows resources with rc.exe (embed-resource), whose own lookup can name an rc.exe
// that is not there: unless RC_x86_64_pc_windows_msvc is set, it is the rc.exe of the newest Windows SDK that has one.
if (windows && !process.env.RC_x86_64_pc_windows_msvc) {
  const kits = join(process.env['ProgramFiles(x86)'] ?? '', 'Windows Kits/10/bin');
  const sdk = existsSync(kits) && readdirSync(kits).filter((name) => name.startsWith('10.')).sort().reverse()
    .find((name) => existsSync(join(kits, name, 'x64/rc.exe')));
  if (sdk) process.env.RC_x86_64_pc_windows_msvc = join(kits, sdk, 'x64/rc.exe');
}
if (ci) config('prepare').forEach(run);
const [npm] = config('npm');
if (npm && !existsSync(join(npm, 'node_modules/.package-lock.json'))) run(npm === '.' ? 'npm ci' : `npm ci --prefix ${npm}`);

try { rmSync('release', { recursive: true, force: true }); } catch { fail('release/ could not be removed: a file in it is in use'); }
// jobs holds for the build alone: what the release tests before and after it compiles with Cargo's own count.
const [jobs] = config('jobs');
const ownJobs = !process.env.CARGO_BUILD_JOBS && jobs;
if (ownJobs) process.env.CARGO_BUILD_JOBS = jobs;
if (process.env.CARGO_BUILD_JOBS) console.log(`${process.env.CARGO_BUILD_JOBS} parallel Rust jobs`);
config('build').forEach(run);
if (ownJobs) delete process.env.CARGO_BUILD_JOBS;
for (const entry of config('release')) {
  const [from, to] = entry.split('->').map((part) => part.trim());
  const name = basename(from);
  const pattern = name.includes('*') && new RegExp(`^${name.replace(/[.+?^${}()|[\]\\]/g, '\\$&').replaceAll('*', '.*')}$`);
  const sources = pattern ? (existsSync(dirname(from)) ? readdirSync(dirname(from)).filter((file) => pattern.test(file)).map((file) => join(dirname(from), file)) : []) : [from];
  for (const source of sources) {
    if (!existsSync(source)) fail(`${source} is not there`);
    const target = join('release', !to ? basename(source) : to.endsWith('/') ? join(to, basename(source)) : to);
    mkdirSync(dirname(target), { recursive: true });
    cpSync(source, target, { recursive: true });
  }
}
if (exe && !existsSync(join('release', exe))) fail(`release/${exe} was not made`);

if (windows && exe && existsSync('.github/scripts/installer.iss')) {
  const places = [...(process.env.PATH ?? '').split(';'), ...['ProgramFiles(x86)', 'ProgramFiles', 'LOCALAPPDATA']
    .map((root) => join(process.env[root] ?? '', root === 'LOCALAPPDATA' ? 'Programs/Inno Setup 6' : 'Inno Setup 6'))];
  const iscc = places.map((place) => join(place, 'ISCC.exe')).find(existsSync);
  if (iscc) {
    const result = spawnSync(iscc, ['/Q', `/DApp=${app}`, `/DVersion=${version}`, `/DExe=${exe}`, `/DSource=${resolve('release')}`,
      `/O${resolve('release/installer')}`, '.github/scripts/installer.iss'], { stdio: 'inherit' });
    if (result.status !== 0) fail('the installer was not made');
  } else if (ci) fail('Inno Setup 6 (ISCC.exe) is not there: the release needs the installer');
  else console.log('no installer: Inno Setup 6 is not there (winget install JRSoftware.InnoSetup)');
}
if (!existsSync('release')) fail('the build made no release/');
for (const file of readdirSync('release', { withFileTypes: true })) console.log(`  ${file.name}${file.isDirectory() ? '/' : ''}`);
if (ci) config('checks').forEach(run);
console.log(`${app} ${version}: release/ is ready`);
