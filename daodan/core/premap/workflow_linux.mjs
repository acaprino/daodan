// Kiri only. Preserve the YAML document. GitHub's evaluator answers only which install steps apply
// to the Ubuntu runner. An unknown input cannot become true through null coercion or negation.
import { readFileSync } from 'node:fs';
import { Lexer, Parser, Evaluator, data } from './expressions/dist/index.js';

const doc = JSON.parse(readFileSync(0, 'utf8'));

class Context extends data.Dictionary {
  get(key) {
    const value = super.get(key);
    if (value === undefined) throw new Error('unresolved CI context');
    return value;
  }
}

function expression(source, inputs) {
  const text = source.trim();
  const body = text.startsWith('${{') && text.endsWith('}}') ? text.slice(3, -2) : text;
  const tokens = new Lexer(body).lex().tokens;
  const tree = new Parser(tokens, Object.keys(inputs), []).parse();
  const context = new Context();
  for (const [name, value] of Object.entries(inputs)) {
    const fields = new Context();
    for (const [key, word] of Object.entries(value)) fields.add(key, new data.StringData(word));
    context.add(name, fields);
  }
  return new Evaluator(tree, context).evaluate().value;
}

function condition(test, inputs) {
  if (test === undefined) return true;
  if (typeof test === 'boolean') return test;
  try {
    const answer = expression(test, inputs);
    if (typeof answer === 'boolean') return answer;
  } catch { /* a context other than the known runner or matrix */ }
  return null;
}

function ubuntu(job) {
  const allowed = condition(job.if, {});
  if (allowed === false) return false;
  if (job.container || allowed !== true) return;
  const label = job['runs-on'];
  if (typeof label !== 'string') return;
  if (label.startsWith('windows-') || label.startsWith('macos-')) return false;
  if (label.startsWith('ubuntu-')) return {};
  const matrix = job.strategy?.matrix;
  if (!label.startsWith('${{') || matrix?.include || matrix?.exclude || !Array.isArray(matrix?.os)) return;
  // Prefer the version of preparation.IMAGE. Never union packages from different matrix rows.
  for (const os of ['ubuntu-24.04', 'ubuntu-latest', ...matrix.os]) {
    if (typeof os !== 'string' || !os.startsWith('ubuntu-') || !matrix.os.includes(os)) continue;
    try {
      if (expression(label, {matrix: {os}}) === os) return {os};
    } catch { return; }
  }
}

for (const job of Object.values(doc?.jobs ?? {})) {
  if (!job || typeof job !== 'object') continue;
  const matrix = ubuntu(job);
  job.daodanUbuntu = matrix ? true : (matrix ?? null);
  if (!Array.isArray(job.steps)) continue;
  for (const step of job.steps) {
    if (!step || typeof step !== 'object') continue;
    step.daodanUbuntu = matrix ? condition(step.if, {matrix, runner: {os: 'Linux'}}) : (matrix ?? null);
  }
}
process.stdout.write(JSON.stringify(doc) + '\n');
