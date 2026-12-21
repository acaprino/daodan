import { bundledParser } from '../hosts/source.js';
import { MAX_SOURCE_BYTES } from '../manifestTokens.js';

import type { Payload } from '../../../payload/index.js';

// pip's CLI cannot inspect a shell command without running it. Read only the command
// and its argument nodes. Never put argument values (including index URLs) in the result.
export async function pipInstalls(
  payload: Payload,
  { script, file, line }: { script: string; file: string; line: number }
): Promise<void> {
  if (!script.includes('pip') || script.length > MAX_SOURCE_BYTES) return;
  const parser = await bundledParser('bash');
  const tree = parser.parse(script);
  if (!tree) return;
  try {
    if (tree.rootNode.hasError) return;
    for (const command of tree.rootNode.descendantsOfType('command')) {
      const name = command.childForFieldName('name');
      if (!name) continue;
      const args = command.childrenForFieldName('argument').map((arg) => arg.text);
      if (name.text === 'python' || name.text === 'python3') {
        if (args.shift() !== '-m' || args.shift() !== 'pip') continue;
      } else if (name.text !== 'pip' && name.text !== 'pip3') continue;
      if (args.shift() !== 'install') continue;
      const end = args.indexOf('--');
      if (end !== -1) args.length = end;
      if (!args.some((arg, i) => (arg === '-r' || arg === '--requirement') && i + 1 < args.length))
        continue;
      payload.addTech('pip', {
        reason: ['pip install with a requirements input'],
        evidence: [
          { kind: 'source', value: 'pip install', path: file, line: line + name.startPosition.row },
        ],
      });
    }
  } finally {
    tree.delete();
  }
}
