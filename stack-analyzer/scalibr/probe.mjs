// Does the WebAssembly module answer like the native readers, on SCALIBR's own fixtures? How big and how fast is it?
import { execFileSync } from 'node:child_process';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { WASI } from 'node:wasi';

const [wasm, native, scalibr] = process.argv.slice(2);
const names = {
  'javascript/packagelockjson': 'package-lock.json', 'javascript/pnpmlock': 'pnpm-lock.yaml', 'javascript/yarnlock': 'yarn.lock',
  'javascript/bunlock': 'bun.lock', 'python/uvlock': 'uv.lock', 'python/poetrylock': 'poetry.lock', 'python/pdmlock': 'pdm.lock',
  'python/pipfilelock': 'Pipfile.lock', 'python/pylock': 'pylock.toml', 'rust/cargolock': 'Cargo.lock', 'ruby/gemfilelock': 'Gemfile.lock',
  'php/composerlock': 'composer.lock', 'dart/pubspec': 'pubspec.lock', 'elixir/mixlock': 'mix.lock', 'erlang/rebarlock': 'rebar.lock',
  'swift/packageresolved': 'Package.resolved', 'swift/podfilelock': 'Podfile.lock', 'dotnet/packageslockjson': 'packages.lock.json',
  'dotnet/packagesconfig': 'packages.config', 'dotnet/paketlock': 'paket.lock', 'java/gradlelockfile': 'gradle.lockfile',
  'haskell/stacklock': 'stack.yaml.lock', 'haskell/cabalprojectfreeze': 'cabal.project.freeze', 'r/renvlock': 'renv.lock',
  'julia/manifesttoml': 'Manifest.toml', 'cpp/conanlock': 'conan.lock',
};
const walk = (dir) => readdirSync(dir, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(join(dir, e.name)) : [join(dir, e.name)]));
const files = Object.entries(names).flatMap(([reader, name]) =>
  walk(join(scalibr, 'extractor/filesystem/language', reader, 'testdata')).map((path) => [name, readFileSync(path, 'utf8'), `${reader}/${path.split('/testdata/')[1]}`]));

const rss = () => Math.round(process.memoryUsage().rss / 1048576);
const ms = (since) => Math.round(performance.now() - since);
console.log('wasm bytes', statSync(wasm).size, 'rss before', rss(), 'MiB');
let at = performance.now();
const bytes = readFileSync(wasm);
const module = await WebAssembly.compile(bytes);
console.log('compile', ms(at), 'ms'); at = performance.now();
console.log('imports', WebAssembly.Module.imports(module).map((i) => i.name).join(' '));
const start = async () => {
  const wasi = new WASI({ version: 'preview1', args: [], env: {} });
  const instance = await WebAssembly.instantiate(module, wasi.getImportObject());
  wasi.initialize(instance);
  return instance.exports;
};
let scalibr_ = await start();
const read = (files) => {
  const { memory, ask, read, answer } = scalibr_;
  const question = Buffer.from(JSON.stringify(files));
  const at = ask(question.length); // it can grow the memory, which replaces the buffer
  new Uint8Array(memory.buffer, at, question.length).set(question);
  const size = read();
  return Buffer.from(memory.buffer, answer(), size).toString();
};
console.log('start', ms(at), 'ms, rss', rss(), 'MiB'); at = performance.now();
const answers = files.map(([name, text]) => JSON.parse(read({ [name]: text })));
console.log('read', files.length, 'fixtures in', ms(at), 'ms, rss', rss(), 'MiB');
const expected = JSON.parse(execFileSync(native, { input: JSON.stringify(files.map(([name, text]) => [name, text])), maxBuffer: 1 << 28 }));
const sorted = (rows) => JSON.stringify(rows.map((r) => ({ ...r, packages: r.packages.map((p) => JSON.stringify({ ...p, groups: p.groups?.toSorted() })).toSorted() })));
let different = 0;
const perReader = {};
for (const [i, [, , label]] of files.entries()) {
  const reader = label.split('/').slice(0, 2).join('/');
  const total = (perReader[reader] ??= { files: 0, packages: 0, grouped: 0, failed: 0, groups: new Set() });
  total.files += 1;
  for (const lock of answers[i]) {
    total.packages += lock.packages.length; total.failed += lock.failed ? 1 : 0;
    for (const p of lock.packages) if (p.groups?.length) { total.grouped += 1; p.groups.forEach((g) => total.groups.add(g)); }
  }
  if (sorted(answers[i]) !== sorted(expected[i])) { different += 1; console.log('DIFFERENT', label); }
}
for (const [reader, t] of Object.entries(perReader)) console.log(reader.padEnd(30), 'files', t.files, 'packages', t.packages, 'grouped', t.grouped, 'failed', t.failed, [...t.groups].slice(0, 8).join(','));
console.log('different', different);
// A large lockfile: 5000 packages, as a big workspace has.
const large = { name: 'x', lockfileVersion: 3, packages: { '': { name: 'x' } } };
for (let i = 0; i < 5000; i += 1) large.packages[`node_modules/p${i}`] = { version: `1.0.${i}`, resolved: `https://registry.npmjs.org/p${i}/-/p${i}-1.0.${i}.tgz`, integrity: 'sha512-x', ...(i % 2 ? { dev: true } : {}) };
const text = JSON.stringify(large, undefined, 2);
at = performance.now();
const [big] = JSON.parse(read({ 'package-lock.json': text }));
console.log('large', text.length, 'bytes', big.packages.length, 'packages', ms(at), 'ms, rss', rss(), 'MiB');
// Hostile input must fail alone and leave the module alive.
for (const [name, hostile] of [['package-lock.json', '{"a":'.repeat(200000)], ['pnpm-lock.yaml', '['.repeat(200000)], ['uv.lock', 'a = ' + '['.repeat(200000)], ['Package.resolved', '['.repeat(1000000)], ['bun.lock', '{"packages":{"a":' + '['.repeat(200000)], ['renv.lock', '\u0000'.repeat(1000)]]) {
  at = performance.now();
  let answer; try { answer = read({ [name]: hostile }); } catch (error) { answer = `THROWN ${String(error.message ?? error.toString())}`; scalibr_ = await start(); }
  console.log('hostile', name, String(answer).slice(0, 120), ms(at), 'ms');
}
console.log('alive', read({ 'Cargo.lock': '[[package]]\nname = "a"\nversion = "1.0.0"\nsource = "registry+https://github.com/rust-lang/crates.io-index"\n' }));
if (different) process.exit(1);
