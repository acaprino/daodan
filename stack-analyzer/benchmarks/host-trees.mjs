// Only the checked-in, synthetic fixture. Never print a project's source or its syntax tree.
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { Language, Parser } from 'web-tree-sitter';

const resolve = createRequire(import.meta.url).resolve;
const literals = JSON.parse(await readFile(new URL('host-literals.json', import.meta.url), 'utf8'));
await Parser.init();
for (const [name, { source }] of Object.entries(literals).sort((a, b) => a[1].file.localeCompare(b[1].file))) {
  const language = await Language.load(resolve(`@lumis-sh/wasm-${name}/tree-sitter-${name}.wasm`));
  const parser = new Parser().setLanguage(language);
  const tree = parser.parse(source);
  if (process.argv.includes('--memory')) {
    const { rss, external } = process.memoryUsage();
    console.log('HOST-RSS', name, Math.round(rss / 1024), Math.round(external / 1024), process.resourceUsage().maxRSS);
  } else console.log('Grammar', name, tree.rootNode.toString());
  tree.delete();
  parser.delete();
}
