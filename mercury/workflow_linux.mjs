// Kiri only. Keep the replay verdict separate from evidence of compatible matrix rows.
// An unknown input cannot become true through null coercion or negation.
import { readFileSync } from 'node:fs';
import { isDeepStrictEqual } from 'node:util';
import { Lexer, Parser, Evaluator, data } from '@actions/expressions';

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
// Gitea names this context `gitea` too, Forgejo `forgejo` and `forge`: the same object (their `exprparser`).
const contexts = {github, gitea: github, forgejo: github, forge: github};

// The value of a context as the evaluator takes it: an object by its fields (`matrix.target.os`), as a matrix can list
// objects. Undefined for any other: an expression that reads it is then unresolved.
function known(value) {
  if (typeof value === 'string') return new data.StringData(value);
  if (typeof value === 'boolean') return new data.BooleanData(value);
  if (typeof value === 'number') return new data.NumberData(value);
  if (!value || typeof value !== 'object' || Array.isArray(value)) return;
  const fields = new Context();
  for (const [key, one] of Object.entries(value)) {
    const field = known(one);
    if (field) fields.add(key, field);
  }
  return fields;
}

function expression(source, inputs) {
  const text = source.trim();
  const body = text.startsWith('${{') && text.endsWith('}}') ? text.slice(3, -2) : text;
  const tokens = new Lexer(body).lex().tokens;
  const tree = new Parser(tokens, Object.keys(inputs), [...status.values()]).parse();
  const context = new Context();
  for (const [name, value] of Object.entries(inputs)) context.add(name, known(value) ?? new data.Dictionary());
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
  result = result.filter(row => !exclude.some(rule => Object.entries(rule).every(([k, v]) => isDeepStrictEqual(row[k], v))));
  const extra = [];
  for (const rule of include) {
    const matches = result.filter(row => Object.keys(axes).every(k => !Object.hasOwn(rule, k) || isDeepStrictEqual(row[k], rule[k])));
    if (!matches.length) extra.push(rule);
    for (const row of matches) Object.defineProperties(row, Object.getOwnPropertyDescriptors(rule));
  }
  return result.length + extra.length <= 256 ? [...result, ...extra] : [];
}

function literal(value) {
  if (typeof value === 'string') return value.length <= 256 && !value.includes('${{');
  return typeof value === 'number' || typeof value === 'boolean';
}

const EXPR = /\$\{\{(?:[^'$}]|\$(?!\{\{)|'[^']*'|\}(?!\}))*\}\}/g;

function resolveLabel(label, inputs) {
  if (!label.includes('${{')) return label;
  const trimmed = label.trim();
  if (trimmed.startsWith('${{') && trimmed.endsWith('}}')) {
    const matches = [...trimmed.matchAll(EXPR)];
    if (matches.length === 1 && matches[0][0] === trimmed) {
      return expression(trimmed, inputs);
    }
  }
  return resolveText(label, inputs);
}

function resolveText(text, inputs) {
  let replaced = false;
  const out = text.replace(EXPR, match => {
    replaced = true;
    const value = expression(match, inputs);
    if (typeof value !== 'string' && typeof value !== 'number' && typeof value !== 'boolean') {
      throw new Error('unresolved CI expression');
    }
    return String(value);
  });
  if (!replaced || out.includes('${{')) throw new Error('unresolved CI expression');
  return out;
}

// The system a label of a hosted runner names, as `runner.os` says it. A label of the person's own names none.
function system(label) {
  if (label.startsWith('windows-')) return 'Windows';
  if (label.startsWith('macos-')) return 'macOS';
  // A runner of Forgejo or Gitea maps a label to its own image or host (`ubuntu-latest:docker://node:20-bookworm`, in
  // its configuration). Only the plain label names an Ubuntu: one that carries the mapping says what it runs on.
  if (label.startsWith('ubuntu-') && !label.includes(':')) return 'Linux';
}

// The runners of a job, one for each row of its matrix (`null` without a matrix), whatever the job's condition says.
// Without an `os` the job does not prove its system. A matrix that is not resolved has no row and proves no Ubuntu.
function runners(job) {
  const labels = job['runs-on'];
  const label = Array.isArray(labels) && labels.length === 1 ? labels[0] : labels;
  const matrix = job.strategy?.matrix;
  const known = matrix === undefined ? [null] : rows(matrix);
  return (known.length ? known : [undefined]).map(row => {
    let name;
    try {
      if (typeof label === 'string' && !job.container) name = resolveLabel(label, {matrix: row});
    } catch { /* a label that reads another context */ }
    const os = typeof name === 'string' ? system(name) : undefined;
    return {row, label: name, os: row === undefined && os === 'Linux' ? undefined : os};
  });
}

function ubuntu(allowed, candidates, eligible, ubuntuRows) {
  if (allowed !== true) return allowed === false ? false : undefined;
  let choice, preferred;
  for (const [index, {row, label, os}] of candidates.entries()) {
    if (os !== 'Linux') continue;
    ubuntuRows.push(row);
    if (row && Object.values(row).every(literal)) eligible.set(index, row);
    if (label === 'ubuntu-24.04') preferred ??= {matrix: row, os: label};
    else if (label === 'ubuntu-latest') { if (choice?.os !== 'ubuntu-latest') choice = {matrix: row, os: label}; }
    else choice ??= {matrix: row, os: label};
  }
  if (preferred || choice) return preferred ?? choice;
  if (candidates.every(({os}) => os)) return false;
}

// Whether one of these runners runs the step: null where its condition is true on none and unresolved on one.
function applies(step, candidates) {
  let answer = false;
  for (const {row, os} of candidates) {
    const verdict = condition(step.if, {...contexts, ...(row !== undefined && {matrix: row}), ...(os && {runner: {os}})});
    if (verdict === true) return true;
    if (verdict === null) answer = null;
  }
  return answer;
}

// The text of a step as each row of the matrix writes it, each text once. Evidence for the reader of the suites, never
// a command to run. One row Expressions cannot resolve leaves none: the reader compares them all.
// shortcut: 1 MB of texts for a step, enough for 256 rows of 4 KB. Compare the rows here when a project needs more.
function runs(step, candidates) {
  if (typeof step.run !== 'string' || !step.run.includes('${{')) return [];
  const texts = new Set();
  let size = 0;
  try {
    for (const row of candidates) {
      if (condition(step.if, {matrix: row, ...contexts, runner: {os: 'Linux'}}) === false) continue;
      const text = resolveText(step.run, {matrix: row});
      if ((size += text.length) > 1_000_000) return [];
      texts.add(text);
    }
  } catch { return []; }
  return [...texts];
}

for (const job of Object.values(doc?.jobs ?? {})) {
  if (!job || typeof job !== 'object') continue;
  delete job.daodanMatrix;
  const eligible = new Map();
  const ubuntuRows = [];
  const allowed = condition(job.if, contexts);
  const candidates = runners(job);
  const matrix = ubuntu(allowed, candidates, eligible, ubuntuRows);
  job.daodanUbuntu = matrix ? true : (matrix ?? null);
  job.daodanRunner = matrix?.os ?? null;
  if (!Array.isArray(job.steps)) continue;
  // A job on a runner Daodan cannot place still declares its suites: then every row counts.
  const written = ubuntuRows.length ? ubuntuRows : rows(job.strategy?.matrix);
  const linux = candidates.filter(({os}) => os === 'Linux');
  const others = candidates.filter(({os}) => !os || os === 'Linux');
  for (const step of job.steps) {
    if (!step || typeof step !== 'object') continue;
    delete step.daodanRows;
    delete step.daodanRuns;
    delete step.daodanElsewhere;
    const texts = runs(step, written);
    if (texts.length) step.daodanRuns = texts;
    // Only Windows or macOS runs the step, or may run it: no runner that is, or may be, an Ubuntu does. A step whose
    // condition is false on every runner is not theirs either, and it is false for the Ubuntu in any job.
    const never = allowed === false || applies(step, candidates) === false;
    step.daodanUbuntu = never ? false : matrix ? applies(step, linux) : matrix ?? null;
    if (!never && applies(step, others) === false) step.daodanElsewhere = true;
    const shell = step.shell ?? job.defaults?.run?.shell ?? doc.defaults?.run?.shell ?? 'bash';
    if (!eligible.size || !['bash', 'sh'].includes(shell) || typeof step.run !== 'string'
        || !step.run.includes('${{')) continue;
    const applicable = [];
    for (const [index, row] of eligible) {
      if (condition(step.if, {matrix: row, ...contexts, runner: {os: 'Linux'}}) === true) applicable.push(index);
    }
    if (applicable.length) {
      job.daodanMatrix ??= Object.fromEntries(eligible);
      step.daodanRows = applicable;
    }
  }
}
process.stdout.write(JSON.stringify(doc) + '\n');
