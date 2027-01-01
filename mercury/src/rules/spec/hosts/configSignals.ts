import { isMap, isScalar, isSeq } from 'yaml';

import type { Document, LineCounter } from 'yaml';

export interface Signal {
  tech: 'buildkite' | 'istio' | 'mergify' | 'node-test';
  value: string;
  line: number;
}

interface SignalContext {
  path: string;
  counter: LineCounter;
  declare: (signal: Signal) => void;
}

function command(value: unknown): boolean {
  if (typeof value === 'string') return value.trim() !== '';
  return isSeq(value) && value.items.some((item) => isScalar(item) && command(item.value));
}

// The CI tools execute user commands. Inspect their documented YAML fields on the
// existing tree instead. Keep aliases unresolved and evidence free of command text.
export function configurationSignals(
  doc: Document,
  { path, counter, declare }: SignalContext
): void {
  if (!isMap(doc.contents)) return;
  const api = doc.get('apiVersion', true);
  if (
    isScalar(api) &&
    api.range &&
    typeof api.value === 'string' &&
    api.value.startsWith('networking.istio.io/') &&
    doc.get('kind') === 'Gateway'
  ) {
    const line = counter.linePos(api.range[0]).line;
    declare({ tech: 'istio', value: 'networking.istio.io', line });
  }
  if (/^(?:\.mergify|\.github\/mergify)\.ya?ml$/.test(path)) {
    for (const key of ['pull_request_rules', 'queue_rules']) {
      const rules = doc.get(key);
      if (!isSeq(rules) || !rules.range) continue;
      if (rules.items.some((rule) => isMap(rule) && typeof rule.get('name') === 'string')) {
        const line = counter.linePos(rules.range[0]).line;
        declare({ tech: 'mergify', value: key, line });
        break;
      }
    }
  }
  if (!/^\.buildkite\/pipeline\.ya?ml$/.test(path)) return;
  const steps = doc.get('steps');
  if (!isSeq(steps)) return;
  for (const step of steps.items) {
    if (!isMap(step)) continue;
    for (const key of ['command', 'commands']) {
      const field = step.get(key, true);
      if ((isScalar(field) || isSeq(field)) && field.range && command(step.get(key))) {
        const line = counter.linePos(field.range[0]).line;
        declare({ tech: 'buildkite', value: key, line });
        return;
      }
    }
  }
}
