import { createRequire } from 'node:module';

import type { Node, Parser } from 'web-tree-sitter';

// Only these static names may select a bundled grammar. Never resolve a module from the project.
export const grammars = new Map(
  Object.entries({
    py: 'python',
    pyw: 'python',
    js: 'javascript',
    jsx: 'javascript',
    mjs: 'javascript',
    cjs: 'javascript',
    ts: 'typescript',
    mts: 'typescript',
    cts: 'typescript',
    tsx: 'tsx',
    cs: 'csharp',
    ex: 'elixir',
    exs: 'elixir',
    go: 'go',
    java: 'java',
    kt: 'kotlin',
    kts: 'kotlin',
    php: 'php',
    rs: 'rust',
    rb: 'ruby',
    dart: 'dart',
    swift: 'swift',
    vue: 'vue',
  })
);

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

const literals = [
  'string',
  'template_string',
  'string_literal',
  'raw_string_literal',
  'interpreted_string_literal',
  'interpolated_string_expression',
  'encapsed_string',
  'line_string_literal',
  'multi_line_string_literal',
];
const fragments = new Set([
  'string_content',
  'quoted_content',
  'string_fragment',
  'string_literal_content',
  'interpreted_string_literal_content',
  'raw_string_literal_content',
  'line_str_text',
  'multi_line_str_text',
]);

export interface Slot {
  name: string;
  tail: string;
  partial: boolean;
}

export type Emit = (value: string, site: { line: number; partial?: boolean; slot?: Slot }) => void;
interface Source {
  grammar: string;
  emit: Emit;
  offset?: number;
  onNodeTest?: (line: number) => void;
}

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

function literal(node: Node, { grammar, emit, offset = 0, onNodeTest }: Source): void {
  if (node.hasError) return;
  if (onNodeTest && nodeTestImport(node)) onNodeTest(offset + node.startPosition.row + 1);
  const parts = node.namedChildren.filter(
    (child) => !['string_start', 'string_end', 'interpolation_start'].includes(child.type)
  );
  // Decode only the grammar's literal escape nodes. No evaluation or substitution.
  if (
    ['javascript', 'typescript', 'tsx'].includes(grammar) &&
    node.type === 'string' &&
    parts.some((part) => part.type === 'escape_sequence')
  ) {
    let decoded = '';
    for (const part of parts) {
      if (part.type === 'string_fragment') decoded += part.text;
      else if (part.type === 'escape_sequence') {
        if (part.text === String.raw`\'`) decoded += "'";
        else {
          try {
            decoded += JSON.parse('"' + part.text + '"');
          } catch {
            return; // the escape has no JSON representation
          }
        }
      } else return;
    }
    emit(decoded, { line: offset + node.startPosition.row + 1 });
    return;
  }
  const first = parts.at(0);
  if (first && fragments.has(first.type)) {
    const line = offset + first.startPosition.row + 1;
    const hole = parts.at(1);
    const tail = parts.at(2);
    if (
      hole &&
      ['interpolation', 'template_substitution'].includes(hole.type) &&
      hole.namedChildCount === 1 &&
      hole.firstNamedChild?.type === 'identifier' &&
      (!tail || fragments.has(tail.type))
    ) {
      emit(first.text, {
        line,
        partial: true,
        slot: {
          name: hole.firstNamedChild.text,
          tail: tail?.text ?? '',
          partial: parts.length > 3,
        },
      });
    } else emit(first.text, { line, partial: parts.length > 1 });
    return;
  }
  // Dart's grammar exposes delimiters and substitutions but no content nodes.
  if (grammar === 'dart' && node.firstChild && node.lastChild) {
    const start = node.firstChild.endIndex;
    const end = (first ?? node.lastChild).startIndex;
    if (start < end)
      emit(node.text.slice(start - node.startIndex, end - node.startIndex), {
        line: offset + node.startPosition.row + 1,
        partial: Boolean(first),
      });
  }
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

export async function sourceValues(text: string, source: Source): Promise<void> {
  const { grammar, emit } = source;
  const parser = await bundledParser(grammar);
  const tree = parser.parse(text);
  if (!tree) throw new Error('incomplete parse');
  try {
    if (grammar === 'vue') {
      for (const node of tree.rootNode.descendantsOfType(['attribute_value', 'raw_text'])) {
        if (node.type === 'attribute_value') emit(node.text, { line: node.startPosition.row + 1 });
        else if (node.parent?.type === 'script_element') {
          const attrs = node.parent.firstNamedChild?.descendantsOfType('attribute') ?? [];
          const lang = attrs.find((a) => a.firstNamedChild?.text === 'lang');
          const extension = lang?.descendantsOfType('attribute_value')[0]?.text ?? 'js';
          const script = grammars.get(extension);
          if (script && ['javascript', 'typescript', 'tsx'].includes(script))
            await sourceValues(node.text, {
              grammar: script,
              emit,
              offset: node.startPosition.row,
            });
        }
      }
    } else {
      for (const node of tree.rootNode.descendantsOfType(literals)) literal(node, source);
    }
  } finally {
    tree.delete();
  }
}
