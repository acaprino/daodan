import { Payload } from '../../payload/index.js';
import { register } from '../../register.js';
import { bundledParser } from '../spec/bundledParser.js';
import { sourceText } from '../spec/manifestTokens.js';

import type { ComponentMatcher } from '../../types/rule.js';

// nix flake metadata can fetch inputs. Only the syntax of the outer flake is needed here.
const detectFlake: ComponentMatcher = async (files, provider) => {
  const file = files.find((item) => item.type === 'file' && item.name === 'flake.nix');
  if (!file) return false;
  const content = await sourceText(provider, file.fp);
  if (!content) return false;
  const parser = await bundledParser('nix');
  const tree = parser.parse(content);
  if (!tree) return false;
  try {
    const root = tree.rootNode.childForFieldName('expression');
    if (tree.rootNode.hasError || root?.type !== 'attrset_expression') return false;
    const set = root.namedChildren.find((node) => node.type === 'binding_set');
    if (!set) return false;
    let inputs = false;
    let line: number | undefined;
    for (const binding of set.childrenForFieldName('binding')) {
      const key = binding.childForFieldName('attrpath');
      if (key?.childForFieldName('attr')?.text === 'inputs') inputs = true;
      if (key?.text === 'outputs') line = key.startPosition.row + 1;
    }
    if (!inputs || line === undefined) return false;
    const result = new Payload({ name: null, folderPath: file.fp });
    result.addTech('nix', {
      reason: ['Flake inputs and outputs'],
      evidence: [{ kind: 'file', value: file.name, path: file.fp, line }],
    });
    return result;
  } finally {
    tree.delete();
  }
};

register({
  tech: 'nix',
  name: 'Nix',
  type: 'package_manager',
  detect: detectFlake,
  reads: ['flake.nix'],
});
