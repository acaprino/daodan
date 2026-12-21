import { parseArgs } from 'node:util';

import { bundledParser } from './hosts/source.js';
import { MAX_SOURCE_BYTES } from './manifestTokens.js';

import type { Payload } from '../../payload/index.js';
import type { Node } from 'web-tree-sitter';

// Neither installer inspects a shell script. Accept only documented switches
// without values (apk-add(8), apk(8), apt-get(8)). Reject unknown options so
// their values, such as an apk virtual package name, cannot become evidence.
function ffmpegOperand(program: string, args: Node[]): Node | undefined {
  const apk = program === 'apk';
  if (args[0]?.text !== (apk ? 'add' : 'install')) return;
  const operands = args.slice(1);
  if (operands.some((item) => item.type !== 'word')) return;
  try {
    const parsed = parseArgs({
      args: operands.map((item) => item.text),
      allowPositionals: true,
      tokens: true,
      options: apk
        ? { 'no-cache': { type: 'boolean' }, 'update-cache': { type: 'boolean', short: 'U' } }
        : {
            'no-install-recommends': { type: 'boolean' },
            'assume-yes': { type: 'boolean', short: 'y' },
          },
    });
    const hit = parsed.tokens.find((item) => item.kind === 'positional' && item.value === 'ffmpeg');
    if (hit) return operands[hit.index];
  } catch {
    return;
  }
}

// Inspect the command and its argument nodes once. Never expose argument values or index URLs.
export async function shellInstalls(
  payload: Payload,
  { script, file, line }: { script: string; file: string; line: number }
): Promise<void> {
  if (script.length > MAX_SOURCE_BYTES || !(script.includes('pip') || script.includes('ffmpeg')))
    return;
  const parser = await bundledParser('bash');
  // Docker normalizes CRLF before passing a continued RUN instruction to the shell.
  const tree = parser.parse(script.replaceAll('\r\n', '\n'));
  if (!tree) return;
  try {
    if (tree.rootNode.hasError) return;
    for (const command of tree.rootNode.descendantsOfType('command')) {
      const name = command.childForFieldName('name');
      if (!name) continue;
      const nodes = command.childrenForFieldName('argument');
      if (name.text === 'apk' || name.text === 'apt-get') {
        const pkg = ffmpegOperand(name.text, nodes);
        if (pkg) {
          payload.addTech('ffmpeg', {
            reason: ['FFmpeg installation'],
            evidence: [
              { kind: 'source', value: 'ffmpeg', path: file, line: line + pkg.startPosition.row },
            ],
          });
        }
        continue;
      }
      const args = nodes.map((arg) => arg.text);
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
