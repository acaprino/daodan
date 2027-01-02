// Cucumber owns the language, Background, tags, examples and interpolation.
// Only reviewed application code may perform a step. Playbooks contain no JavaScript.
import { AstBuilder, compile, GherkinClassicTokenMatcher, Parser } from '@cucumber/gherkin';
import { IdGenerator } from '@cucumber/messages';
import { alive, part } from './cases.mjs';
import { Stop } from './outcome.mjs';

function problem(code, unit, line, step) {
  const error = new Stop(code);
  error.where = [unit, line, step].filter(Boolean).join(':');
  return error;
}

function bind(actions, step, unit, line, index) {
  if (step.argument) throw problem('UNSUPPORTED_ARGUMENT', unit, line, index);
  let fn;
  for (const [pattern, action] of actions) {
    if (typeof action !== 'function' || !(typeof pattern === 'string' ||
      (pattern instanceof RegExp && !pattern.global && !pattern.sticky))) throw new Stop('INVALID_DEFINITION');
    const match = typeof pattern === 'string' ? (pattern === step.text && [step.text]) : pattern.exec(step.text);
    if (!match || match[0] !== step.text) continue;
    if (fn) throw problem('AMBIGUOUS_STEP', unit, line, index);
    fn = (s) => action(s, ...match.slice(1));
  }
  return fn;
}

export function feature(unit, source, actions) {
  const next = IdGenerator.incrementing();
  let doc;
  try {
    doc = new Parser(new AstBuilder(next), new GherkinClassicTokenMatcher()).parse(source);
  } catch (error) {
    throw problem('INVALID_GHERKIN', unit, error.errors?.[0]?.location?.line);
  }
  if (!doc.feature?.name.trim()) throw problem('EMPTY_FEATURE', unit);
  const items = compile(doc, unit + '.feature', next);
  if (!items.length) throw problem('EMPTY_FEATURE', unit);
  const scenarios = doc.feature.children.flatMap(child => child.rule?.children ?? [child]).map(child => child.scenario).filter(Boolean);
  for (const scenario of scenarios) {
    if (scenario.examples.some(e => !e.tableBody.length)) throw problem('EMPTY_EXAMPLES', unit, scenario.location.line);
  }
  const numbers = new Map();
  return items.map(({ name, steps, astNodeIds, location: { line }, tags }) => {
    const [base, ...words] = name.split(' ');
    if (!/^[A-Z]{1,4}-\d{1,3}$/.test(base)) throw problem('INVALID_ID', unit, line);
    let id = base;
    if (astNodeIds.length > 1) {
      const row = (numbers.get(astNodeIds[0]) ?? 0) + 1;
      numbers.set(astNodeIds[0], row);
      id += '.' + String(row).padStart(2, '0');
    }
    const texts = steps.map(step => step.text);
    if ([name, ...texts].some(text => /<[^<>]+>/.test(text))) throw problem('MISSING_PARAMETER', unit, line);
    if (!words.join(' ').trim() || steps[0]?.type !== 'Context' || !steps.some(step => step.type === 'Action')
      || steps.at(-1)?.type !== 'Outcome') throw problem('INCOMPLETE_CASE', unit, line);
    const calls = steps.map((step, i) => bind(actions, step, unit, line, i + 1));
    const missing = calls.indexOf(undefined) + 1;
    const labels = tags.map(tag => tag.name);
    const limits = labels.filter(label => label.startsWith('@minutes_'));
    if (limits.length > 1 || (limits.length && !/^@minutes_[1-9]\d?$/.test(limits[0]))) throw problem('INVALID_DURATION', unit, line);
    return {
      id, base, unit, line, texts, kinds: steps.map(step => step.type), missing, area: doc.feature.name, title: words.join(' '),
      expected: steps.filter(step => step.type === 'Outcome').map(step => step.text).join(' · '),
      apart: labels.includes('@apart'), fresh: labels.includes('@fresh'), once: labels.includes('@once'),
      minutes: limits.length ? Number(limits[0].slice(9)) : undefined,
      blocked: missing ? 'BLOCKED_MISSING_STEP' : undefined,
      run: missing ? undefined : async (s, step = () => {}) => {
        const observed = {};
        for (const [i, call] of calls.entries()) {
          alive();
          s.doing = id + ' / ' + (i + 1);
          step(i + 1);
          Object.assign(observed, await call(s));
        }
        if (Object.keys(observed).length) return observed;
      },
    };
  });
}

// Preserve command-line order, including for desktop cases that share a session.
export function select(catalog, wanted) {
  if (!catalog.length) throw new Stop('EMPTY_PLAYBOOK');
  part('catalog', catalog);
  if (wanted.length === 1 && (wanted[0] === 'connected' || wanted[0] === 'collegati')) {
    const ready = catalog.filter(c => !c.blocked);
    if (!ready.length) throw new Stop('NO_CONNECTED_CASES');
    return ready;
  }
  const cases = wanted.length ? wanted.flatMap(key => {
    const found = catalog.filter(c => [c.unit, c.base.toLowerCase(), c.id.toLowerCase()].includes(key));
    if (!found.length) throw new Stop('UNKNOWN_UNIT');
    return found;
  }) : catalog;
  const missing = cases.find(c => c.blocked);
  if (missing) throw problem(missing.blocked, missing.unit, missing.line, missing.missing);
  return part('selection', cases).cases;
}
