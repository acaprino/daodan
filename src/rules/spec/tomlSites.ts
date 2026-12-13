import { parse as parseToml } from 'smol-toml';

import { bundledParser } from './hosts/source.js';

import type { Node } from 'web-tree-sitter';

/** The parts of a TOML key as TOML itself unquotes them: `a."b.c"` is `a` then `b.c`. */
function keyParts(key: string): string[] {
  const parts: string[] = [];
  let held: unknown = parseToml(`${key} = 0`);
  while (held !== null && typeof held === 'object') {
    const [entry] = Object.entries(held as Record<string, unknown>);
    if (!entry) break;
    parts.push(entry[0]);
    held = entry[1];
  }
  return parts;
}

/**
 * The 1-based line of each table and pair of a TOML text, by its key path joined with `\0`: in a table header, a
 * dotted key or an inline table, the first place that writes the path or a prefix of it. The TOML grammar gives the
 * positions, which the TOML data model has none of. An empty map for a text the grammar does not parse whole.
 */
export async function tomlKeyLines(text: string): Promise<Map<string, number>> {
  const lines = new Map<string, number>();
  const tree = (await bundledParser('toml')).parse(text);
  if (!tree) return lines;
  try {
    if (tree.rootNode.hasError) return lines;
    const paths = new Map<number, string[]>([[tree.rootNode.id, []]]);
    for (const node of tree.rootNode.descendantsOfType(['table', 'pair', 'inline_table'])) {
      const parent: Node | null = node.parent;
      const above = parent ? paths.get(parent.id) : undefined;
      if (!above) continue;
      if (node.type === 'inline_table') {
        paths.set(node.id, above);
        continue;
      }
      const key = node.firstNamedChild;
      if (!key) continue;
      const at = [...above, ...keyParts(key.text)];
      for (let cut = 1; cut <= at.length; cut++) {
        const joined = at.slice(0, cut).join('\0');
        if (!lines.has(joined)) lines.set(joined, node.startPosition.row + 1);
      }
      paths.set(node.id, at);
    }
  } finally {
    tree.delete();
  }
  return lines;
}
