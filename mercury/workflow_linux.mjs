// Kiri only. Keep the replay verdict separate from evidence of compatible matrix rows.
// An unknown input cannot become true through null coercion or negation.
import { readFileSync, realpathSync } from 'node:fs';
import { posix, sep } from 'node:path';
import { isDeepStrictEqual } from 'node:util';
import { Lexer, Parser, Evaluator, data } from '@actions/expressions';
import { parse } from 'yaml';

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

function ubuntu(job, eligible, ubuntuRows) {
  const allowed = condition(job.if, contexts);
  if (allowed === false) return false;
  if (job.container || allowed !== true) return;
  const labels = job['runs-on'];
  const label = Array.isArray(labels) && labels.length === 1 ? labels[0] : labels;
  if (typeof label !== 'string') return;
  if (!label.includes('${{') && (label.startsWith('windows-') || label.startsWith('macos-'))) return false;
  const matrix = job.strategy?.matrix;
  let choice, preferred, sawForeign = false, sawUnresolved = false;
  const candidates = matrix === undefined ? [null] : rows(matrix);
  if (matrix !== undefined && !candidates.length) return;
  for (const [index, row] of candidates.entries()) {
    let os;
    try {
      os = resolveLabel(label, {matrix: row});
    } catch { sawUnresolved = true; continue; }
    if (typeof os !== 'string' || !os) { sawUnresolved = true; continue; }
    if (os.startsWith('windows-') || os.startsWith('macos-')) { sawForeign = true; continue; }
    // A runner of Forgejo or Gitea maps a label to its own image or host (`ubuntu-latest:docker://node:20-bookworm`, in
    // its configuration). Only the plain label names an Ubuntu: one that carries the mapping says what it runs on.
    if (!os.startsWith('ubuntu-') || os.includes(':')) { sawUnresolved = true; continue; }
    ubuntuRows.push(row);
    if (row && Object.values(row).every(literal)) eligible.set(index, row);
    if (os === 'ubuntu-24.04') preferred ??= {matrix: row, os};
    else if (os === 'ubuntu-latest') { if (choice?.os !== 'ubuntu-latest') choice = {matrix: row, os}; }
    else choice ??= {matrix: row, os};
  }
  if (preferred || choice) return preferred ?? choice;
  if (sawForeign && !sawUnresolved) return false;
}

// `guards`: the step's `if`, after those of the steps that call the composite action it is in, each with the inputs it
// reads. One row must pass them all.
function stepApplies(guards, matrix, ubuntuRows) {
  if (!matrix) return matrix ?? null;
  const verdict = row => {
    const answers = guards.map(([test, given]) => condition(test, {matrix: row, ...contexts, runner: {os: 'Linux'}, ...given}));
    return answers.includes(false) ? false : answers.includes(null) ? null : true;
  };
  if (ubuntuRows.length > 1) {
    const answers = ubuntuRows.map(verdict);
    return answers.includes(true) ? true : answers.includes(null) ? null : false;
  }
  return verdict(matrix.matrix);
}

// GitHub runs the steps of a composite action in the job that calls it (docs.github.com, «Metadata syntax»). `./` names a
// folder of the workspace and `$/` one of the repository of the file, with no ref: here both are this checkout.
const checkout = realpathSync('.') + sep;
const composites = new Map();

function composite(uses) {
  if (typeof uses !== 'string' || !(uses.startsWith('./') || (uses.startsWith('$/') && !uses.includes('@')))) return null;
  const folder = posix.join('.', uses.slice(2));
  if (!composites.has(folder)) composites.set(folder, manifest(folder));
  return composites.get(folder);
}

// The runner takes `action.yml`, then `action.yaml`. The reader of the manifests tells of a file that is no YAML.
function manifest(folder) {
  for (const name of ['action.yml', 'action.yaml']) {
    const file = posix.join(folder, name);
    try {
      if (!realpathSync(file).startsWith(checkout)) return null;
      const {inputs, runs} = parse(readFileSync(file, 'utf8'), {strict: true, merge: true, logLevel: 'error'}) ?? {};
      return String(runs?.using).toLowerCase() === 'composite' && Array.isArray(runs.steps) ? {file, inputs, steps: runs.steps} : null;
    } catch (error) {
      if (error.code !== 'ENOENT') return null;
    }
  }
  return null;
}

// The text an action gets for an input, or undefined where an expression reads what Daodan does not know.
function input(value, given) {
  if (value !== null && typeof value === 'object') return;
  const text = String(value ?? '');
  if (!text.includes('${{')) return text;
  try {
    const answer = resolveLabel(text, given);
    if (['string', 'number', 'boolean'].includes(typeof answer)) return String(answer);
  } catch { /* a context other than the inputs */ }
}

// The actions a composite action uses, as steps of the job that calls it. An input is what the caller writes in `with`,
// else its default (the runner's `ActionRunner`). `daodanGiven` names what a step takes from the caller: the caller
// states it, the action (`daodanPlace`) the rest. Ten actions one inside the other are the runner's limit
// (`CompositeActionsMaxDepth`).
// shortcut: 1,000 calls in a workflow. Only actions that call each other in a loop get there.
let calls = 0;

// Whether no system of GitHub's runners takes a step: what its inputs switch off is not the step of another system.
function never(test, given) {
  return ['Linux', 'Windows', 'macOS'].every(os => condition(test, {...contexts, runner: {os}, ...given}) === false);
}

function composed(step, given, guards, applies) {
  const action = composite(step.uses);
  if (!action || guards.length > 10 || ++calls > 1000) return [];
  const inputs = {}, own = {};
  for (const [name, value] of Object.entries(step.with ?? {})) inputs[name.toLowerCase()] = input(value, given);
  for (const [name, one] of Object.entries(action.inputs ?? {})) {
    if (!Object.hasOwn(inputs, name.toLowerCase())) own[name.toLowerCase()] = input(one?.default, {});
  }
  const all = {inputs: {...own, ...inputs}};
  return action.steps.flatMap((one, index) => {
    if (typeof one?.uses !== 'string' || never(one.if, all)) return [];
    const held = [...guards, [one.if, all]];
    if (composite(one.uses)) return composed(one, all, held, applies);
    const values = {}, asked = [];
    for (const [name, value] of Object.entries(one.with ?? {})) {
      const said = input(value, {inputs: own});
      if (said === undefined) asked.push(name);
      values[name] = said ?? input(value, all) ?? value;
    }
    return [{uses: one.uses, with: values, daodanGiven: asked, daodanPlace: `${action.file}#runs.steps.${index}`,
      daodanUbuntu: applies(held)}];
  });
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
  const matrix = ubuntu(job, eligible, ubuntuRows);
  job.daodanUbuntu = matrix ? true : (matrix ?? null);
  job.daodanRunner = matrix?.os ?? null;
  if (!Array.isArray(job.steps)) continue;
  // A job on a runner Daodan cannot place still declares its suites: then every row counts.
  const written = ubuntuRows.length ? ubuntuRows : rows(job.strategy?.matrix);
  const applies = guards => stepApplies(guards, matrix, ubuntuRows);
  for (const step of job.steps) {
    if (!step || typeof step !== 'object') continue;
    delete step.daodanRows;
    delete step.daodanRuns;
    for (const key of ['daodanSteps', 'daodanGiven', 'daodanPlace']) delete step[key];
    const texts = runs(step, written);
    if (texts.length) step.daodanRuns = texts;
    step.daodanUbuntu = applies([[step.if]]);
    const steps = composed(step, {}, [[step.if]], applies);
    if (steps.length) step.daodanSteps = steps;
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
