import path from 'node:path';

import { LineCounter, parseAllDocuments } from 'yaml';

import { bundledParser } from './bundledParser.js';
import { configurationSignals } from './configSignals.js';
import { MAX_SOURCE_BYTES } from './manifestTokens.js';

import type { Signal } from './configSignals.js';
import type { AnalyserOptions } from '../../analyser/index.js';
import type { ProviderFile } from '../../provider/base.js';
import type { Node } from 'web-tree-sitter';

export const grammars = new Map(
  Object.entries({
    js: 'javascript',
    jsx: 'javascript',
    mjs: 'javascript',
    cjs: 'javascript',
    ts: 'typescript',
    mts: 'typescript',
    cts: 'typescript',
    tsx: 'tsx',
  })
);

export const configFile = /\.(?:json|ya?ml)$/i;
// Standalone file-name policy. An explicit caller perimeter already selects the project files.
const excluded =
  /(?:^|\/)(?:docs?|examples?|fixtures?|tests?|__tests__|__fixtures__|node_modules|vendor|generated)(?:\/|$)|(?:[.-](?:test|spec|min|generated)|(?:^|\/)test_[^/]*)\.[^.]+$|(?:^|\/)(?:package|composer)\.json$/i;
const locks = new Set([
  'package-lock.json',
  'packages.lock.json',
  'npm-shrinkwrap.json',
  'pnpm-lock.yaml',
  'composer.lock',
]);

// Node's test runner is a built-in module. Its imports never appear in package.json.
function nodeTestImport(node: Node): boolean {
  if (node.type !== 'string' || !["'node:test'", '"node:test"'].includes(node.text)) return false;
  const parent = node.parent;
  if (!parent || parent.hasError) return false;
  if (parent.type === 'import_statement') return parent.childForFieldName('source')?.id === node.id;
  const call = parent.parent;
  return (
    parent.type === 'arguments' &&
    parent.firstNamedChild?.id === node.id &&
    call?.type === 'call_expression' &&
    !call.hasError &&
    ['require', 'import'].includes(call.childForFieldName('function')?.text ?? '')
  );
}

interface ReaderOptions extends AnalyserOptions {
  onDeclaration: (file: string, signal: Signal) => void;
}

// Keep explicit declarations of node:test and the three configuration readers in the owning module.
export async function readDeclarations(
  files: ProviderFile[],
  { provider, onDeclaration }: ReaderOptions
): Promise<void> {
  const candidates = [];
  for (const file of files) {
    const name = file.name.toLowerCase();
    const grammar = grammars.get(path.extname(name).slice(1));
    if (file.type !== 'file' || locks.has(name) || (!grammar && !configFile.test(name))) continue;
    const relative = path.relative(provider.basePath, file.fp).split(path.sep).join('/');
    if (
      relative.startsWith('../') ||
      path.isAbsolute(relative) ||
      (provider.skipDirs === undefined && excluded.test(relative))
    )
      continue;
    candidates.push({ file, relative, grammar, name });
  }

  // At most eight 2 MB files in flight. Parse in order and release each tree immediately.
  for (let start = 0; start < candidates.length; start += 8) {
    const batch = candidates.slice(start, start + 8);
    const contents = await Promise.all(
      batch.map(async ({ file }) => {
        try {
          return await provider.open(file.fp, MAX_SOURCE_BYTES);
        } catch {
          return null;
        }
      })
    );
    for (const [index, { file, relative, grammar, name }] of batch.entries()) {
      const content = contents[index];
      if (!content || Buffer.byteLength(content) > MAX_SOURCE_BYTES || content.includes('\0'))
        continue;
      const declare = (signal: Signal): void => onDeclaration(file.fp, signal);
      try {
        if (grammar) {
          if (!content.includes('node:test')) continue;
          const parser = await bundledParser(grammar);
          const tree = parser.parse(content);
          if (!tree) continue;
          try {
            for (const literal of tree.rootNode.descendantsOfType('string')) {
              if (nodeTestImport(literal))
                declare({
                  tech: 'node-test',
                  value: 'node:test',
                  line: literal.startPosition.row + 1,
                });
            }
          } finally {
            tree.delete();
          }
        } else if (
          content.includes('networking.istio.io/') ||
          relative.startsWith('.buildkite/') ||
          name.includes('mergify')
        ) {
          if (name.endsWith('.json')) JSON.parse(content);
          const counter = new LineCounter();
          for (const doc of parseAllDocuments(content, {
            lineCounter: counter,
            logLevel: 'silent',
          })) {
            if (doc.errors.length === 0)
              configurationSignals(doc, { path: relative, counter, declare });
          }
        }
      } catch {
        // A failed reader proves no declaration. Parser errors may contain private source.
        continue;
      }
    }
  }
}
