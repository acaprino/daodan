import { readFile, readdir, writeFile } from 'node:fs/promises';
import path from 'node:path';

import { build } from 'esbuild';

/**
 * What npm's Arborist imports to install, to query the registry or to run git. Loading a lockfile calls none of it, so
 * the bundle carries an empty module in its place and no code that opens a connection or starts a process.
 */
const installer = new Set([
  '@npmcli/git',
  '@npmcli/query',
  'bin-links',
  'glob',
  'npm-registry-fetch',
  'pacote',
]);

// One file with the CLI, every rule and every dependency: Node reads it once instead of resolving and parsing
// more than a thousand small modules, which is what makes a cold start take seconds.
const { metafile } = await build({
  entryPoints: ['src/cli.ts'],
  outfile: 'dist/cli.mjs',
  bundle: true,
  platform: 'node',
  format: 'esm',
  target: 'es2022',
  metafile: true,
  // Dependencies written as CommonJS call `require`, which an ES module does not have.
  banner: {
    js: "import { createRequire as __createRequire } from 'node:module';\nconst require = __createRequire(import.meta.url);",
  },
  // It loads a WebAssembly file by a path relative to its own module, so it has to stay a package in node_modules.
  alias: { 'jsonc-parser': 'jsonc-parser/lib/esm/main.js' },
  external: ['@cdktf/hcl2json', 'web-tree-sitter'],
  // Arborist's debug mode follows the environment and the folder of its module, and checks the whole tree at each step.
  define: { 'process.env.ARBORIST_DEBUG': '"0"' },
  plugins: [
    {
      name: 'installer',
      setup(context) {
        context.onResolve({ filter: /^[@a-z]/ }, ({ path: name }) =>
          installer.has(name) ? { path: name, namespace: 'installer' } : undefined
        );
        context.onLoad({ filter: /.*/, namespace: 'installer' }, () => ({
          contents: 'module.exports = {};',
        }));
      },
    },
  ],
});

// The archive holds node_modules, with its licences, only for the dependencies of the package. What the bundle takes
// from a development package brings its licence here.
const lock = JSON.parse(await readFile('package-lock.json', 'utf8')) as {
  packages: Record<string, { dev?: boolean; license?: string; version: string }>;
};
const folders = Object.keys(metafile.inputs)
  .map((file) => /^(?:.*\/)?node_modules\/(?:@[^/]+\/)?[^/]+/.exec(file)?.[0])
  .filter((folder) => folder !== undefined && lock.packages[folder].dev);
const notices: string[] = [];
for (const folder of [...new Set(folders as string[])].sort()) {
  const files = await readdir(folder);
  const file = files.find((name) => /^licen[cs]e/i.test(name));
  if (!file) throw new Error(`${folder} has no licence file`);
  const { version, license } = lock.packages[folder];
  const name = folder.slice(folder.lastIndexOf('node_modules/') + 'node_modules/'.length);
  const text = await readFile(path.join(folder, file), 'utf8');
  notices.push(`${name} ${version} (${license ?? 'see below'})\n\n${text.trim()}\n`);
}
await writeFile(
  'licenses/npmcli-arborist.txt',
  [
    "Licences of npm's Arborist and of the packages that dist/cli.mjs takes with it.\n",
    ...notices,
  ].join(`\n${'-'.repeat(80)}\n\n`)
);
