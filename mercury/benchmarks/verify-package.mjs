// Proves that the packed tarball runs from an empty folder with plain node and no npm install.
//
//   node benchmarks/verify-package.mjs
//
// Runs `npm pack` here, unpacks the .tgz into a temporary folder outside the repository, and runs from there,
// with NODE_PATH empty, `node package/dist/cli.mjs` on `--catalogue <file>`, the host fixtures with and without a grammar, and
// <repo>/tests/__fixtures__ with `--perimeter <file>` holding `{"skipDirs": [], "ignore": []}`, then the same
// analysis with `--output out.json`.
// Exits with 1 when a command fails, when a package travels without the text of its licence or would pass without one of
// those in `licenses/`, when the catalogue is not a non-empty JSON array of entries that all have `tech`, `name` and `type`, when the perimeter run writes no output, when
// no component has a technology proved by `terraform` evidence (the WebAssembly file of @cdktf/hcl2json did not load), or
// when none has `package` evidence.
// Prints the absolute path of the .tgz, whose name `npm pack` takes from the package name and version, and its
// sha256. The .tgz stays where it is, so that it can be uploaded; the unpacked folder is removed. A failed run
// removes the .tgz as well.
import { rejects } from 'node:assert/strict';
import { exec, execFile } from 'node:child_process';
import { createHash } from 'node:crypto';
import { access, mkdir, mkdtemp, readFile, rename, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';

const shell = promisify(exec);
const run = promisify(execFile);
const repo = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const MAX_BUFFER = 64 * 1024 * 1024;

const exists = (target) => access(target).then(() => true, () => false);

// Node finds a package by looking in the node_modules of every folder above the importing file, so a
// node_modules anywhere above the unpacked package would hide a dependency the tarball does not carry.
async function assertNoNodeModulesAbove(folder) {
  for (let dir = folder; ; dir = dirname(dir)) {
    if (await exists(join(dir, 'node_modules'))) {
      throw new Error(`${dir} has a node_modules folder, which Node would find from the unpacked package`);
    }
    if (dirname(dir) === dir) return;
  }
}

async function readJson(file, what) {
  try {
    return JSON.parse(await readFile(file, 'utf8'));
  } catch (err) {
    throw new Error(`${what} wrote no readable JSON file (${file}): ${err.message}`);
  }
}

// A package brings its licence under one of the names npm always packs, or `licenses/` has the text and its first words
// name the package and the version it was taken for. A package with WebAssembly needs the second even when it has a file
// of its own: that is the licence of the packaging, or of one of the sources, and the code of others is compiled in. A text
// taken for another version is refused as well: an upgrade may change the licence, or that code.
// The code of a development package travels inside dist/cli.mjs, where esbuild names every file it takes: the text that
// src/scripts/bundle.ts gathers has to name each of them, at the version of package-lock.json.
async function assertLicences(root, files) {
  const taken = new Set();
  const gathered = new Set();
  for (const file of files.filter((file) => dirname(file) === 'licenses')) {
    const text = await readFile(join(root, file), 'utf8');
    for (const [, name, version] of text.matchAll(/^Licence of .*?(\S+) (\d\S*) \(https:/gm)) taken.add(`${name} ${version}`);
    for (const [, id] of text.matchAll(/^(\S+ \d\S*) \([^()]+\)$/gm)) gathered.add(id);
  }

  const shipped = new Set();
  const without = [];
  const { packages } = await readJson(join(repo, 'package-lock.json'), 'npm');
  const cli = await readFile(join(root, 'dist', 'cli.mjs'), 'utf8');
  for (const folder of new Set(Array.from(cli.matchAll(/^\/\/ ((?:\S+\/)?node_modules\/(?:@[^/\s]+\/)?[^/\s]+)\//gm), ([, folder]) => folder))) {
    const id = `${folder.slice(folder.lastIndexOf('node_modules/') + 'node_modules/'.length)} ${packages[folder].version}`;
    if (packages[folder].dev && !gathered.has(id)) without.push(id);
  }
  for (const file of files.filter((file) => /(?:^|\/)node_modules\/(?:@[^/]+\/)?[^/]+\/package\.json$/.test(file))) {
    const { name, version } = await readJson(join(root, file), file);
    const folder = `${dirname(file)}/`;
    const inside = files.filter((other) => other.startsWith(folder)).map((other) => other.slice(folder.length));
    const own = inside.some((other) => /^(?:licen[cs]e|copying)[^/]*$/i.test(other));
    const compiled = inside.some((other) => !other.startsWith('node_modules/') && /\.wasm(?:\.gz)?$/.test(other));
    shipped.add(`${name} ${version}`);
    if ((compiled || !own) && !taken.has(`${name} ${version}`)) without.push(`${name} ${version}`);
  }

  const stale = [...taken].filter((id) => !shipped.has(id));
  if (without.length + stale.length > 0) {
    throw new Error([
      ...without.map((id) => `${id} has no licence text: take it from the repository of its author at that version, into licenses/`),
      ...stale.map((id) => `licenses/ has the text of ${id}, which is not in the package: take it at the version that is`),
    ].join('\n'));
  }
}

function* components(payload) {
  yield payload;
  for (const child of payload.childs) yield* components(child);
}

async function main(workdir) {
  const unpacked = join(workdir, 'unpacked');
  await mkdir(unpacked);
  await assertNoNodeModulesAbove(unpacked);

  // npm trusts node_modules/.package-lock.json until a folder is newer, and that file leaves out the `files` list of
  // each package: packed right after an install, the bundled dependencies carry files they exclude from their own.
  await rm(join(repo, 'node_modules', '.package-lock.json'), { force: true });
  // `npm pack` runs the prepack and prepare scripts if the package has any, so this is the real package.
  const packCmd = process.platform === 'win32'
    ? 'npm pack --json --pack-destination "%PACK_DEST%"'
    : 'npm pack --json --pack-destination "$PACK_DEST"';
  const { stdout } = await shell(packCmd, { cwd: repo, env: { ...process.env, PACK_DEST: workdir }, maxBuffer: MAX_BUFFER });
  const [packed] = JSON.parse(stdout);
  const tarball = join(workdir, packed.filename);

  // Relative names: a drive letter such as `C:` would be read by GNU tar as a remote host.
  await run('tar', ['-xzf', packed.filename, '-C', 'unpacked'], { cwd: workdir });
  const files = packed.files.map((file) => file.path);
  await assertLicences(join(unpacked, 'package'), files);
  for (const text of files.filter((file) => dirname(file) === 'licenses')) {
    const others = files.filter((file) => file !== text);
    await rejects(assertLicences(join(unpacked, 'package'), others), undefined, `the package passes without ${text}`);
  }

  const cli = join('package', 'dist', 'cli.mjs');
  const fixtures = join(repo, 'tests', '__fixtures__');
  // Plain node from the unpacked folder with an empty NODE_PATH, which is how a user runs the package.
  // Any outbound socket or evaluation of the canary below must fail this check, even if the caller catches errors.
  await writeFile(join(unpacked, 'offline.mjs'), `
    import { Socket } from 'node:net';
    Socket.prototype.connect = () => process.exit(91);
    process.on('exit', () => console.log('CLI-RSS', Math.round(process.memoryUsage().rss / 1024), process.resourceUsage().maxRSS));
  `);
  const runCli = async (args) => {
    try {
      const { stdout } = await run(process.execPath, ['--import', './offline.mjs', cli, ...args], {
        cwd: unpacked,
        env: { ...process.env, NODE_PATH: '' },
        maxBuffer: MAX_BUFFER,
        timeout: 5 * 60 * 1000,
      });
      if (args.includes('mentions.json')) console.log(stdout.split('\n').find(line => line.startsWith('CLI-RSS')));
    } catch (err) {
      throw new Error(`node ${cli} ${args.join(' ')} failed with ${err.code ?? err.signal}:\n${String(err.stderr || err.stdout || err.message).trim()}`);
    }
  };

  await runCli(['--catalogue', 'catalogue.json']);
  const catalogue = await readJson(join(unpacked, 'catalogue.json'), '--catalogue');
  if (!Array.isArray(catalogue) || catalogue.length === 0) {
    throw new Error('--catalogue did not write a non-empty JSON array');
  }
  const incomplete = catalogue.findIndex((entry) => ['tech', 'name', 'type'].some((key) => typeof entry?.[key] !== 'string' || entry[key] === ''));
  if (incomplete !== -1) {
    throw new Error(`--catalogue entry ${incomplete} (${JSON.stringify(catalogue[incomplete])}) has no tech, name or type`);
  }

  // The packed CLI must resolve all WASM grammars offline, away from the build's node_modules.
  const literals = await readJson(join(repo, 'benchmarks/host-literals.json'), 'host literals');
  const sample = join(unpacked, 'literals');
  await mkdir(sample);
  for (const { file, source } of Object.values(literals)) await writeFile(join(sample, file), source);
  await writeFile(join(sample, 'canary.mjs'), 'process.exit(92); const u = "https://api.telegram.org/";');
  await writeFile(join(sample, 'dynamic.mjs'), 'const u = `https://${TELEGRAM_HOST}/?dynamic-canary`;');
  // A lockfile that is Elixir: a reader that ran it would leave the file `executed`.
  const release = '"phoenix": {:hex, :phoenix, "1.8.1", "0123", [:mix], [], "hexpm", "4567"}';
  await writeFile(join(sample, 'mix.lock'), `%{\n  ${release},\n  "mark": File.write!("executed", ""),\n}\n`);
  await runCli([sample, '--evidence-only', '--output', 'mentions.json']);
  const findings = await readJson(join(unpacked, 'mentions.json'), 'host mentions');
  if (!findings.hostHints?.some(h => h.path === 'dynamic.mjs' && h.line === 1 && h.basis === 'variable' &&
      h.tech === 'telegram' && h.host === 'api.telegram.org') || findings.mentions.some(m => m.path === 'dynamic.mjs') ||
      JSON.stringify(findings).includes('dynamic-canary') || JSON.stringify(findings).includes('TELEGRAM_HOST'))
    throw new Error('Missing or unsafe dynamic host projection');
  if (findings.hostGaps.length || !findings.mentions.some(m => m.path === 'canary.mjs') || Object.values(literals).some(({ file }) =>
    !findings.mentions.some(m => m.path === file && m.line === 2 && m.tech === 'telegram' && m.host === 'api.telegram.org')
  )) throw new Error('Missing host grammar or site in the standalone package');
  const locked = JSON.stringify([{ path: 'mix.lock', type: 'hex', packages: [['phoenix', '1.8.1']] }]);
  if (JSON.stringify(findings.lockfiles) !== locked || (await exists(join(unpacked, 'executed'))) || (await exists(join(sample, 'executed'))))
    throw new Error(`Expected the releases of mix.lock, read and not run: ${JSON.stringify(findings.lockfiles)}`);

  // Missing runtime assets must surface as safe gaps, with other evidence intact.
  const assets = ['node_modules/@lumis-sh/wasm-python/tree-sitter-python.wasm', 'scalibr/readers.wasm.gz'];
  for (const asset of assets) await rename(join(unpacked, 'package', asset), join(unpacked, 'package', asset + '.held'));
  await runCli([sample, '--evidence-only', '--output', 'missing.json']);
  for (const asset of assets) await rename(join(unpacked, 'package', asset + '.held'), join(unpacked, 'package', asset));
  const partial = await readJson(join(unpacked, 'missing.json'), 'missing grammar and readers');
  if (!partial.hostGaps.some(g => g.path === 'client.py' && g.reason === 'parser') ||
      !partial.mentions.some(m => m.path === 'client.ts')) throw new Error('Expected an isolated Python grammar gap');
  if (JSON.stringify(partial.lockfiles) !== JSON.stringify([{ path: 'mix.lock', packages: [], reason: 'parser' }]))
    throw new Error('Expected the lockfile as a gap without its readers');

  // npm's loader, without the installer that the package leaves out, follows a rule through a workspace.
  const shop = join(unpacked, 'shop');
  const web = { name: 'web', version: '1.0.0', dependencies: { cart: '1' }, devDependencies: { cart: '1' } };
  const packages = {
    '': { name: 'shop', workspaces: ['web'] },
    web,
    'node_modules/web': { resolved: 'web', link: true },
    'node_modules/cart': { version: '1.0.0', dependencies: { paint: '1' } },
    'node_modules/paint': { version: '2.0.0' },
  };
  await mkdir(join(shop, 'web'), { recursive: true });
  await writeFile(join(shop, 'package.json'), JSON.stringify({ ...packages[''], overrides: { cart: { paint: '2' } } }));
  await writeFile(join(shop, 'web', 'package.json'), JSON.stringify(web));
  await writeFile(join(shop, 'package-lock.json'), JSON.stringify({ lockfileVersion: 3, packages }));
  await runCli([shop, '--evidence-only', '--output', 'shop.json']);
  const { nodeOverrides: rules, readerGaps } = await readJson(join(unpacked, 'shop.json'), 'The overrides');
  if (rules.length !== 1 || String(rules[0].locations) !== 'node_modules/paint' || readerGaps.length)
    throw new Error(`Expected the slot of an npm override: ${JSON.stringify({ rules, readerGaps })}`);

  // A perimeter that skips nothing and ignores nothing: the file is read and accepted, and the analysis still ends.
  await writeFile(join(unpacked, 'perimeter.json'), JSON.stringify({ skipDirs: [], ignore: [] }));
  await runCli([fixtures, '--perimeter', 'perimeter.json', '--output', 'perimeter-out.json']);
  const perimeterOutput = await readJson(join(unpacked, 'perimeter-out.json'), '--perimeter');
  if (perimeterOutput === null || typeof perimeterOutput !== 'object') {
    throw new Error('--perimeter wrote an output that is not a JSON object');
  }

  await runCli([fixtures, '--output', 'out.json']);
  const kinds = new Set();
  const output = await readJson(join(unpacked, 'out.json'), 'The analysis');
  for (const component of components(output)) {
    for (const item of component.evidence) kinds.add(item.kind);
  }
  const missing = {
    terraform: 'the WebAssembly file of @cdktf/hcl2json did not load, or it did not parse .terraform.lock.hcl',
    package: 'the package.json of the fixtures was not read',
  };
  const problems = Object.entries(missing).filter(([kind]) => !kinds.has(kind));
  if (problems.length > 0) {
    throw new Error(problems.map(([kind, why]) => `No component has ${kind} evidence: ${why}`).join('\n'));
  }

  await rm(unpacked, { recursive: true, force: true });
  const sha256 = createHash('sha256').update(await readFile(tarball)).digest('hex');
  console.log(`package  ${tarball}`);
  console.log(`sha256   ${sha256}`);
  console.log(`size     ${packed.size} bytes, ${packed.entryCount} files`);
}

const workdir = await mkdtemp(join(tmpdir(), 'stack-analyser-package-'));
try {
  await main(workdir);
} catch (err) {
  console.error(`FAIL: ${err.message}`);
  await rm(workdir, { recursive: true, force: true });
  process.exit(1);
}
