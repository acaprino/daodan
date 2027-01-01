import { bundledParser } from '../bundledParser.js';

import type { Node } from 'web-tree-sitter';

// Bundler::Dsl evaluates Gemfiles. Read literal gem calls and enclosing group blocks without running Ruby.
function literal(node: Node | null): string | undefined {
  if (node?.type === 'simple_symbol') return node.text.slice(1);
  if (node?.type !== 'string' || node.namedChildCount !== 1) return;
  const content = node.firstNamedChild;
  return content?.type === 'string_content' ? content.text : undefined;
}

function groups(call: Node): string[] {
  const values: string[] = [];
  let current: Node | null = call;
  while (current?.type === 'call' && !current.childForFieldName('receiver')) {
    const method = current.childForFieldName('method')?.text;
    if (method !== 'gem' && method !== 'group') return [];
    for (const arg of current.childForFieldName('arguments')?.namedChildren ?? []) {
      if (arg.type === 'pair') {
        const key = arg.childForFieldName('key')?.text;
        if (!key || !['group', 'groups', ':group', ':groups'].includes(key)) return [];
        const value = arg.childForFieldName('value');
        if (value?.type === 'array') {
          for (const item of value.namedChildren) values.push(literal(item) ?? '');
        } else values.push(literal(value) ?? '');
      } else if (method === 'group') values.push(literal(arg) ?? '');
      else if (arg.type !== 'string') return [];
    }
    const parent: Node | null = current.parent;
    if (parent?.type === 'program') {
      if (values.length === 0) return ['prod'];
      const scopes = new Set<string>();
      for (const group of values) {
        if (group === 'development' || group === 'test') scopes.add('dev');
        else if (group === 'default' || group === 'production') scopes.add('prod');
        else return [];
      }
      return [...scopes];
    }
    if (parent?.type !== 'body_statement' || parent.parent?.type !== 'do_block') return [];
    current = parent.parent.parent;
  }
  return [];
}

export async function gemGroups(source: string): Promise<Map<string, string[]>> {
  const result = new Map<string, string[]>();
  const parser = await bundledParser('ruby');
  const tree = parser.parse(source);
  if (!tree) return result;
  try {
    if (tree.rootNode.hasError) return result;
    for (const call of tree.rootNode.descendantsOfType('call')) {
      if (call.childForFieldName('method')?.text !== 'gem') continue;
      const name = literal(call.childForFieldName('arguments')?.firstNamedChild ?? null);
      if (name) result.set(name, result.has(name) ? [] : groups(call));
    }
  } finally {
    tree.delete();
  }
  return result;
}
