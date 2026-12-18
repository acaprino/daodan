// The update shared by the apps of the suite (Mukade, Xiox, Daodan, Chrysalis): the same file in each, run by
// .github/workflows/suite.yml. Sigrid is taken from its GitHub Releases, a tarball for npm and a tag for Cargo,
// and every release has a version of its own (a version is published once). This moves the pins to the latest
// release, and changes nothing else.
//   npm    every package.json in the repository that names a release tarball of Sigrid: the address names the
//          latest release, a range of the same package under peerDependencies (a library built with it) starts at
//          that release, and the entries in the package-lock.json beside it, where there is one, are written again from
//          the tarballs (`npm install --package-lock-only`, no script)
//   Cargo  every Cargo.toml that takes tauri-plugin-sigrid from Sigrid's git: its tag is Sigrid's latest release, and
//          every Cargo.lock that holds it reads the tag again (`cargo update -p tauri-plugin-sigrid`)
// The latest release is asked of GitHub with `gh` (GH_TOKEN in a workflow).
// Usage: node .github/scripts/suite.mjs   (prints what it took; the workflow commits what changed)
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';

const RELEASE = /^https:\/\/github\.com\/acaprino\/(sigrid)\/releases\/download\/v[^/]+\/acaprino-\1-[^/]+\.tgz$/;
const CRATE = 'tauri-plugin-sigrid';
const FROM_GIT = /name = "tauri-plugin-sigrid"\nversion = "[^"]*"\nsource = "(git\+https:\/\/github\.com\/acaprino\/sigrid[^"]*)"/;
const LEGACY_GIT = /name = "imago-shell"\n/;
const PIN = /(tauri-plugin-sigrid\s*=\s*\{[^}\n]*git\s*=\s*"https:\/\/github\.com\/acaprino\/sigrid"[^}\n]*tag\s*=\s*")v[^"]+(")/;
const text = (path) => readFileSync(path, 'utf8').replace(/\r\n/g, '\n');
const run = (cmd, args, cwd) => execFileSync(cmd, args, { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'inherit'] });
const exec = (cmd, args, cwd) => execFileSync(cmd, args, { cwd, stdio: ['ignore', 'ignore', 'inherit'] });
const tracked = (pattern) => run('git', ['ls-files', '-z', pattern]).split('\0').filter(Boolean);

const latest = new Map();
/** The version of the latest release of acaprino/<repo>, without its `v`. */
function latestOf(repo) {
  if (!latest.has(repo)) {
    const tag = run('gh', ['api', `repos/acaprino/${repo}/releases/latest`, '--jq', '.tag_name']).trim();
    if (!/^v\d+\.\d+\.\d+$/.test(tag)) throw new Error(`acaprino/${repo}: the latest release is "${tag}", not v<major>.<minor>.<patch>`);
    latest.set(repo, tag.slice(1));
  }
  return latest.get(repo);
}
const tarball = (repo, version) => `https://github.com/acaprino/${repo}/releases/download/v${version}/acaprino-${repo}-${version}.tgz`;

for (const manifest of tracked('*package.json')) {
  const dir = dirname(manifest);
  const lockPath = join(dir, 'package-lock.json');
  let raw = readFileSync(manifest, 'utf8');
  const pkg = JSON.parse(raw);
  const pins = Object.entries({ ...pkg.dependencies, ...pkg.devDependencies, ...pkg.optionalDependencies })
    .filter(([, spec]) => typeof spec === 'string' && RELEASE.test(spec));
  if (!pins.length) continue;
  for (const [name, spec] of pins) {
    const repo = RELEASE.exec(spec)[1];
    raw = raw.split(JSON.stringify(spec)).join(JSON.stringify(tarball(repo, latestOf(repo))));
    // The peer a library declares starts at the release it is built with and accepts every later one: the apps move to
    // the latest release of each library on their own, and a caret range on 0.0.x would accept that one version only.
    const peer = pkg.peerDependencies?.[name];
    if (typeof peer === 'string' && /^(\^|>=)\d+\.\d+\.\d+$/.test(peer)) {
      raw = raw.split(`${JSON.stringify(name)}: ${JSON.stringify(peer)}`).join(`${JSON.stringify(name)}: ${JSON.stringify(`>=${latestOf(repo)}`)}`);
    }
  }
  writeFileSync(manifest, raw);
  // A repository that keeps no lockfile installs what the address names.
  if (!existsSync(lockPath)) continue;
  const lock = JSON.parse(readFileSync(lockPath, 'utf8'));
  for (const [name] of pins) delete lock.packages?.[`node_modules/${name}`];
  delete lock.packages?.['node_modules/@acaprino/imago'];
  delete lock.dependencies?.['@acaprino/imago'];
  writeFileSync(lockPath, JSON.stringify(lock, null, 2) + '\n');
  exec('npm', ['install', '--package-lock-only', '--ignore-scripts', '--no-audit', '--no-fund'], dir === '.' ? undefined : dir);
  const after = JSON.parse(readFileSync(lockPath, 'utf8'));
  for (const [name] of pins) {
    const entry = after.packages?.[`node_modules/${name}`];
    console.log(`${lockPath}  ${name}  ${entry?.version ?? 'missing'}  ${entry?.integrity ?? 'missing'}`);
  }
}

for (const manifest of tracked('*Cargo.toml')) {
  const raw = readFileSync(manifest, 'utf8');
  if (!PIN.test(raw)) continue;
  writeFileSync(manifest, raw.replace(PIN, `$1v${latestOf('sigrid')}$2`));
}

for (const lockPath of tracked('*Cargo.lock')) {
  const current = text(lockPath);
  const dir = dirname(lockPath);
  const cwd = dir === '.' ? undefined : dir;
  if (FROM_GIT.test(current)) {
    exec('cargo', ['update', '-p', CRATE], cwd);
  } else if (LEGACY_GIT.test(current)) {
    exec('cargo', ['metadata', '--format-version', '1'], cwd);
  } else {
    continue;
  }
  console.log(`${lockPath}  ${CRATE}  ${FROM_GIT.exec(text(lockPath))?.[1] ?? 'missing'}`);
}
