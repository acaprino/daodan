import { createRequire } from 'node:module';

import type { Parser } from 'web-tree-sitter';

const resolve = createRequire(import.meta.url).resolve;
const parsers = new Map<string, Promise<Parser>>();
let initialized: Promise<void> | undefined;

async function load(grammar: string): Promise<Parser> {
  const { Language, Parser } = await import('web-tree-sitter');
  initialized ??= Parser.init();
  await initialized;
  const file = resolve(`@lumis-sh/wasm-${grammar}/tree-sitter-${grammar}.wasm`);
  const language = await Language.load(file);
  return new Parser().setLanguage(language);
}

/** The bundled parser, loaded once. Callers use static grammar names, never project input. */
export function bundledParser(grammar: string): Promise<Parser> {
  let ready = parsers.get(grammar);
  if (!ready) {
    ready = load(grammar);
    parsers.set(grammar, ready);
  }
  return ready;
}
