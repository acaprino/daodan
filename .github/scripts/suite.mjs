// The update shared by the apps of the suite (Imago, Mukade, Xiox, Muro, Daodan, Chrysalis): the same file in each, run by
// .github/workflows/suite.yml. Sigrid and Imago are taken from their GitHub Releases, a tarball for npm and a tag for Cargo,
// and a release of theirs replaces the package of the same version. The integrity npm recorded and the commit Cargo
// recorded then name a package that is gone: `npm ci` refuses it, and Cargo builds the old crate. This takes the current
// ones, and changes nothing else.
//   npm    every package.json in the repository that names a release tarball of Sigrid or Imago: their entries in the
//          package-lock.json beside it are written again from the tarballs (`npm install --package-lock-only`, no script)
//   Cargo  every Cargo.lock in the repository that takes imago-shell from Imago's git: `cargo update -p imago-shell`, which
//          reads the tag again
// Usage: node .github/scripts/suite.mjs   (prints what it took; the workflow commits what changed)
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';

const RELEASE = /^https:\/\/github\.com\/acaprino\/(sigrid|imago)\/releases\/download\//;
const CRATE = 'imago-shell';
// imago-shell as Imago's release gives it; Imago's own lock holds it as a crate of its workspace, with no source.
const FROM_GIT = /name = "imago-shell"\nversion = "[^"]*"\nsource = "(git\+https:\/\/github\.com\/acaprino\/imago[^"]*)"/;
const text = (path) => readFileSync(path, 'utf8').replace(/\r\n/g, '\n');
const run = (cmd, args, cwd) => execFileSync(cmd, args, { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'inherit'] });
const tracked = (pattern) => run('git', ['ls-files', '-z', pattern]).split('\0').filter(Boolean);

for (const manifest of tracked('*package.json')) {
  const dir = dirname(manifest);
  const lockPath = join(dir, 'package-lock.json');
  if (!existsSync(lockPath)) continue;
  const pkg = JSON.parse(readFileSync(manifest, 'utf8'));
  const names = Object.entries({ ...pkg.dependencies, ...pkg.devDependencies, ...pkg.optionalDependencies })
    .filter(([, spec]) => typeof spec === 'string' && RELEASE.test(spec))
    .map(([name]) => name);
  if (!names.length) continue;
  const raw = readFileSync(lockPath, 'utf8');
  const lock = JSON.parse(raw);
  for (const name of names) delete lock.packages?.[`node_modules/${name}`];
  writeFileSync(lockPath, JSON.stringify(lock, null, 2) + '\n');
  run('npm', ['install', '--package-lock-only', '--ignore-scripts', '--no-audit', '--no-fund'], dir === '.' ? undefined : dir);
  const after = JSON.parse(readFileSync(lockPath, 'utf8'));
  for (const name of names) console.log(`${lockPath}  ${name}  ${after.packages?.[`node_modules/${name}`]?.integrity ?? 'missing'}`);
}

for (const lockPath of tracked('*Cargo.lock')) {
  if (!FROM_GIT.test(text(lockPath))) continue;
  run('cargo', ['update', '-p', CRATE], dirname(lockPath));
  console.log(`${lockPath}  ${CRATE}  ${FROM_GIT.exec(text(lockPath))?.[1] ?? 'missing'}`);
}
