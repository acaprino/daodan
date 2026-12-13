// Only the checked-in, synthetic fixture. Never print a project's source or its syntax tree.
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { Language, Parser } from 'web-tree-sitter';

const resolve = createRequire(import.meta.url).resolve;
const literals = JSON.parse(await readFile(new URL('host-literals.json', import.meta.url), 'utf8'));
await Parser.init();
for (const [name, { source }] of Object.entries(literals)) {
  const language = await Language.load(resolve(`@lumis-sh/wasm-${name}/tree-sitter-${name}.wasm`));
  const parser = new Parser().setLanguage(language);
  const tree = parser.parse(source);
  console.log('Grammar', name, tree.rootNode.toString());
  tree.delete();
  parser.delete();
}
