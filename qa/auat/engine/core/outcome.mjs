// The only way out for what a run observes: case ids, outcomes, times and codes. From qamille-enterprise/collaudo/esito.mjs.
// An error's own message can quote the page (Playwright prints it), so it is never written.
import fs from 'node:fs';

const CODE = /^[A-Z][A-Z0-9_]{1,60}$/;
export const CASE = /^[A-Z]{1,4}-\d{1,3}(?:\.\d{1,2})?$/;
const OUTCOMES = new Set(['passed', 'failed', 'blocked']);

/** Ends the run, or fails a case, with a code and never with a text. */
export class Stop extends Error {
  constructor(code) {
    if (!CODE.test(code)) throw new TypeError('STOP_CODE');
    super(code);
    this.name = 'Stop';
    this.code = code;
  }
}

/** What may be said of any error. */
export function codeOf(error) {
  if (error instanceof Stop) return error.code;
  if (error?.name === 'TimeoutError') return 'TIMEOUT';
  return 'PROGRAM_ERROR';
}

/** What was measured or counted: numbers, yes or no, codes. A text of the page cannot be here. */
function facts(observed) {
  for (const [name, value] of Object.entries(observed)) {
    const allowed = typeof value === 'boolean' || (typeof value === 'number' && Number.isFinite(value)) || (typeof value === 'string' && CODE.test(value));
    if (!/^[a-z_]{1,40}$/.test(name) || !allowed) throw new Stop('INVALID_OBSERVED');
  }
  return observed;
}

const CLOCK = /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$/;
/** When each step began and how long it took. Its words stay in the playbook: here it is a number. */
const moments = (steps) => steps.map(({ n, began, ms, video, second }) => {
  if (!Number.isInteger(n) || !CLOCK.test(began)) throw new Stop('INVALID_STEP');
  return { n, began, ms: Math.round(ms), ...(video && { video, second }) };
});

/** `first` and `halted`: the code and the step of the first attempt, when there was a second one. */
export function line({ id, outcome, code = '', began, ms = null, tries, first, halted, step, steps, observed, at }) {
  if (!CASE.test(id)) throw new Stop('INVALID_ID');
  if (!OUTCOMES.has(outcome)) throw new Stop('INVALID_OUTCOME');
  if (code && !CODE.test(code)) throw new Stop('INVALID_CODE');
  if (outcome !== 'passed' && !code) throw new Stop('MISSING_REASON');
  return { id, outcome, code, ...(began && { began }), ms: ms === null ? null : Math.round(ms), ...(tries && { tries }), ...(first && { first }), ...(halted && { halted }), ...(step && { step: String(step).slice(0, 160) }), ...(steps?.length && { steps: moments(steps) }), ...(observed && { observed: facts(observed) }), ...(at && { at }) };
}

/** Prints a result and keeps it in `file`, one JSON object a line: a run that is cut leaves what it had proved. */
export function record(file, result) {
  const clean = line(result);
  fs.appendFileSync(file, `${JSON.stringify(clean)}\n`);
  console.log([clean.id, clean.outcome, clean.code, clean.ms ?? '', clean.tries > 1 ? `tries ${clean.tries}, first ${clean.first}` : '', clean.outcome === 'passed' ? '' : clean.step ?? '', clean.observed ? JSON.stringify(clean.observed) : ''].join('\t').trimEnd());
  return clean;
}
