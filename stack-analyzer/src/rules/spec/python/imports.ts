import path from 'node:path';

import { parser } from '@lezer/python';

import { pythonImports } from '../../../loader.js';
import { sourceText } from '../manifestTokens.js';
import { oncePerRun } from '../packageManifest.js';

import type { Payload } from '../../../payload/index.js';
import type { BaseProvider, ProviderFile } from '../../../provider/base.js';

// Lezer keeps the names, aliases and punctuation of an ImportStatement as direct children.
// A from-import can name the toolkit in either half (from tkinter import ttk, from gi.repository import Gtk).
type Node = ReturnType<typeof parser.parse>['topNode'];
function* names(statement: Node, text: string): Generator<{ name: string; at: number }> {
  const tokens: Node[] = [];
  for (let node = statement.firstChild; node; node = node.nextSibling) {
    if (node.type.isError) return;
    if (node.name !== 'Comment') tokens.push(node);
  }
  let i = 1;
  function dotted(): string {
    if (tokens[i]?.name !== 'VariableName') return '';
    const parts = [text.slice(tokens[i].from, tokens[i].to)];
    i++;
    while (tokens[i]?.name === '.' && tokens[i + 1]?.name === 'VariableName') {
      parts.push(text.slice(tokens[i + 1].from, tokens[i + 1].to));
      i += 2;
    }
    return parts.join('.');
  }
  let prefix = '';
  if (tokens[0]?.name === 'from') {
    const at = tokens[i]?.from;
    const base = dotted();
    if (!base || tokens[i]?.name !== 'import') return; // relative imports start with a dot
    yield { name: base, at };
    prefix = `${base}.`;
    i++;
  }
  if (tokens[i]?.name === '(') i++;
  while (tokens[i]?.name === 'VariableName') {
    const at = tokens[i].from;
    const name = dotted();
    yield { name: prefix + name, at };
    if (tokens[i]?.name === 'as') i += 2;
    if (tokens[i]?.name !== ',') break;
    i++;
  }
}

export const pythonFile = /\.pyw?$/;

/** Recognize absolute import statements in source, without loading the modules or claiming a PyPI dependency. */
export async function detectPythonImports(
  files: ProviderFile[],
  { provider, payload }: { provider: BaseProvider; payload: Payload }
): Promise<void> {
  const sources = files.filter((file) => file.type === 'file' && pythonFile.test(file.name));
  if (sources.length === 0 || pythonImports.size === 0) return;
  const roots = [...new Set([...pythonImports.keys()].map((name) => name.split('.')[0]))];
  // Absolute imports from nested packages can resolve at the project root.
  // A directory alone is only a namespace candidate; a regular package wins.
  const atRoot = await oncePerRun(provider, {
    key: 'python:local-imports',
    read: async () => {
      const modules = new Set<string>();
      for (const entry of await provider.listDir(provider.basePath)) {
        if (entry.type === 'file' && entry.name.endsWith('.py'))
          modules.add(path.parse(entry.name).name);
        if (entry.type !== 'dir' || !roots.includes(entry.name)) continue;
        const contents = await provider.listDir(entry.fp);
        if (contents.some((f) => f.type === 'file' && f.name === '__init__.py'))
          modules.add(entry.name);
      }
      return modules;
    },
  });
  const local = new Set([
    ...atRoot,
    ...files.filter((f) => f.type === 'dir').map((f) => f.name),
    ...sources.map((f) => path.parse(f.name).name),
  ]);
  for (const file of sources) {
    const text = await sourceText(provider, file.fp).catch(() => null);
    if (
      !text ||
      text.includes('\0') ||
      !text.includes('import') ||
      !roots.some((root) => text.includes(root))
    )
      continue;
    let offset = 0;
    let line = 1;
    parser.parse(text).iterate({
      enter(node) {
        if (node.name !== 'ImportStatement') return;
        const seen = new Set<string>();
        for (const { name, at } of names(node.node, text)) {
          if (local.has(name.split('.')[0])) continue;
          let prefix = name;
          while (prefix && !pythonImports.has(prefix)) {
            const dot = prefix.lastIndexOf('.');
            prefix = dot === -1 ? '' : prefix.slice(0, dot);
          }
          const techs = pythonImports.get(prefix);
          if (!techs || seen.has(prefix)) continue;
          seen.add(prefix);
          for (; offset < at; offset++) if (text[offset] === '\n') line++;
          for (const tech of techs) {
            payload.addTech(tech, {
              reason: [`import ${prefix} in ${path.basename(file.fp)}`],
              evidence: [{ kind: 'source', value: prefix, path: file.fp, line }],
            });
          }
        }
        return false;
      },
    });
  }
}
