// Kiri only. Keep the replay verdict separate from evidence of compatible matrix rows.
// An unknown input cannot become true through null coercion or negation.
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

// The replay is a successful run. No branch, PR payload or unselected event is assumed.
const status = new Map(['always', 'success', 'failure', 'cancelled'].map(name =>
  [name, {name, minArgs: 0, maxArgs: 0, call: () => new data.BooleanData(['always', 'success'].includes(name))}]));
const events = typeof doc?.on === 'string' ? [doc.on] : Array.isArray(doc?.on) ? doc.on : Object.keys(doc?.on ?? {});
const github = events.length === 1 && typeof events[0] === 'string' ? {event_name: events[0]} : {};

function expression(source, inputs) {
  const text = source.trim();
  const body = text.startsWith('${{') && text.endsWith('}}') ? text.slice(3, -2) : text;
  const tokens = new Lexer(body).lex().tokens;
  const tree = new Parser(tokens, Object.keys(inputs), [...status.values()]).parse();
  const context = new Context();
  for (const [name, value] of Object.entries(inputs)) {
    const fields = value === null ? new data.Dictionary() : new Context();
    for (const [key, word] of Object.entries(value ?? {})) {
      if (typeof word === 'string') fields.add(key, new data.StringData(word));
      else if (typeof word === 'boolean') fields.add(key, new data.BooleanData(word));
      else if (typeof word === 'number') fields.add(key, new data.NumberData(word));
    }
    context.add(name, fields);
  }
  return new Evaluator(tree, context, status).evaluate().value;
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

// Expressions evaluates one context at a time. GitHub bounds a job matrix at 256 rows.
// Use a single compatible Linux row throughout the job, including all step guards.
function rows(matrix) {
  if (!matrix || typeof matrix !== 'object' || Array.isArray(matrix)) return [];
  const {include = [], exclude = [], ...axes} = matrix;
  if (!Array.isArray(include) || !Array.isArray(exclude) || include.length > 256 || exclude.length > 256) return [];
  if ([...include, ...exclude].some(rule => !rule || typeof rule !== 'object' || Array.isArray(rule))) return [];
  let result = Object.keys(axes).length ? [{}] : [];
  for (const [key, values] of Object.entries(axes)) {
    if (!Array.isArray(values) || !values.length || values.length * result.length > 256) return [];
    result = result.flatMap(row => values.map(value => ({...row, [key]: value})));
  }
  result = result.filter(row => !exclude.some(rule => Object.entries(rule).every(([k, v]) => row[k] === v)));
  const extra = [];
  for (const rule of include) {
    const matches = result.filter(row => Object.keys(axes).every(k => !Object.hasOwn(rule, k) || row[k] === rule[k]));
    if (!matches.length) extra.push(rule);
    for (const row of matches) Object.defineProperties(row, Object.getOwnPropertyDescriptors(rule));
  }
  return result.length + extra.length <= 256 ? [...result, ...extra] : [];
}

function literal(value) {
  if (typeof value === 'string') return value.length <= 256 && !value.includes('${{');
  return typeof value === 'number' || typeof value === 'boolean';
}

function ubuntu(job, eligible) {
  const allowed = condition(job.if, {github});
  if (allowed === false) return false;
  if (job.container || allowed !== true) return;
  const labels = job['runs-on'];
  const label = Array.isArray(labels) && labels.length === 1 ? labels[0] : labels;
  if (typeof label !== 'string') return;
  if (label.startsWith('windows-') || label.startsWith('macos-')) return false;
  const matrix = job.strategy?.matrix;
  let choice, preferred;
  const candidates = matrix === undefined ? [null] : rows(matrix);
  for (const [index, row] of candidates.entries()) {
    let os;
    try {
      os = label.startsWith('${{') ? expression(label, {matrix: row}) : label;
    } catch { continue; }
    if (typeof os !== 'string' || !os.startsWith('ubuntu-')) continue;
    if (row && Object.values(row).every(literal)) eligible.set(index, row);
    if (os === 'ubuntu-24.04') preferred ??= {matrix: row, os};
    if (!choice || os === 'ubuntu-latest') choice = {matrix: row, os};
  }
  return preferred ?? choice;
}

for (const job of Object.values(doc?.jobs ?? {})) {
  if (!job || typeof job !== 'object') continue;
  delete job.daodanMatrix;
  const eligible = new Map();
  const matrix = ubuntu(job, eligible);
  job.daodanUbuntu = matrix ? true : (matrix ?? null);
  job.daodanRunner = matrix?.os ?? null;
  if (!Array.isArray(job.steps)) continue;
  for (const step of job.steps) {
    if (!step || typeof step !== 'object') continue;
    delete step.daodanRows;
    step.daodanUbuntu = matrix ? condition(step.if, {...matrix, github, runner: {os: 'Linux'}}) : (matrix ?? null);
    const shell = step.shell ?? job.defaults?.run?.shell ?? doc.defaults?.run?.shell ?? 'bash';
    if (!eligible.size || !['bash', 'sh'].includes(shell) || typeof step.run !== 'string'
        || !step.run.includes('${{')) continue;
    const applicable = [];
    for (const [index, row] of eligible) {
      if (condition(step.if, {matrix: row, github, runner: {os: 'Linux'}}) === true) applicable.push(index);
    }
    if (applicable.length) {
      job.daodanMatrix ??= Object.fromEntries(eligible);
      step.daodanRows = applicable;
    }
  }
}
process.stdout.write(JSON.stringify(doc) + '\n');
