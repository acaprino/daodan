// One case after the other. Each is tried at most twice, leaves a picture and its moment in the film, and says only what this
// program wrote. From qamille-enterprise/collaudo/casi.mjs, without what protected the real mail.
import { AsyncLocalStorage } from 'node:async_hooks';
import { CASE, codeOf, record, Stop } from './outcome.mjs';

const CAPTURE_LABEL = /^[a-z0-9][a-z0-9-]{0,39}$/;

/** The cases of a unit, checked before anything starts: an id or a text that is missing stops the run at once. */
export function part(name, cases) {
  const ids = new Set();
  for (const one of cases) {
    if (!CASE.test(one.id)) throw new Stop('INVALID_ID');
    if (ids.has(one.id)) throw new Stop('DUPLICATE_ID');
    ids.add(one.id);
    if (!one.area || !one.title || !one.expected || !(one.run || one.blocked)) throw new Stop('INCOMPLETE_CASE');
  }
  return { name, cases };
}

const running = new AsyncLocalStorage();
/** Called by whatever gives the app to a case (session.mjs): one whose time is over does nothing more, whatever it waits for. */
export const alive = () => { if (running.getStore()?.over) throw new Stop('CASE_TIMEOUT'); };
/** A case that never ends would hold the others: after its time it fails, and the app is started again. */
async function within(minutes, work) {
  const mine = { over: false };
  let timer;
  const late = new Promise((_, reject) => { timer = setTimeout(() => { mine.over = true; reject(new Stop('CASE_TIMEOUT')); }, minutes * 60_000); });
  const done = running.run(mine, async () => work());
  done.catch(() => {});
  try { return await Promise.race([done, late]); } finally { clearTimeout(timer); }
}

/**
 * A case: `run(s, step)` gives what it observed, as numbers and codes, and says with `step(n)` that its step n begins.
 * `once`: no second try. `minutes`: its time, 4 without.
 * `fresh`: when it fails the app is always opened again, because a window of Windows may still be in front of it.
 * `apart`: it needs a machine of its own (the real mouse, an installer); elsewhere it is "blocked", never "passed".
 * `blocked`: why it cannot be proven at all. A code that starts with BLOCKED_ (or legacy BLOCCATO_) says so while trying.
 * `s.revive(force)` opens the app again when it closed by itself, and always after a case whose time was over or that is `fresh`.
 */
export async function runCases({ cases, s, recording, file, apart = false, beforeAttempt }) {
  const count = { passed: 0, failed: 0, blocked: 0 };
  const end = (result) => { record(file, result); count[result.outcome]++; };
  try {
    for (const one of cases) {
      const blocked = one.blocked ?? (one.apart && !apart ? 'BLOCKED_REQUIRES_VM' : null);
      const began = new Date().toISOString();
      if (blocked) { end({ id: one.id, outcome: 'blocked', code: blocked, began }); continue; }
      const start = performance.now();
      let result, first, halted, steps;
      const close = () => { const last = steps.at(-1); if (last) last.ms ??= performance.now() - last.from; };
      const step = (n) => { close(); steps.push({ n, began: new Date().toISOString(), from: performance.now(), ...recording?.now() }); };
      s.capture = async (label, page) => {
        alive();
        if (typeof label !== 'string' || !CAPTURE_LABEL.test(label)) throw new Stop('INVALID_CAPTURE_LABEL');
        await recording?.picture(`${one.id}-snap-${label}`, page);
      };
      for (let tries = 1; !result; tries++) {
        s.doing = 'case start';
        steps = []; // those of the last attempt are the ones that count
        let at;
        try {
          const observed = await within(one.minutes ?? 4, async () => {
            if (beforeAttempt) await beforeAttempt();
            at = recording?.now();
            return one.run(s, step);
          });
          close();
          result = { id: one.id, outcome: 'passed', ms: performance.now() - start, tries, first, observed, at };
        } catch (error) {
          const code = codeOf(error);
          close();
          await recording?.picture(`${one.id}-error-${tries}`);
          if (code.startsWith('BLOCKED_') || code.startsWith('BLOCCATO_')) result = { id: one.id, outcome: 'blocked', code, step: s.doing, tries, first, at };
          else if (tries === 2 || one.once) result = { id: one.id, outcome: 'failed', code, step: s.doing, ms: performance.now() - start, tries, first, at };
          else [first, halted] = [code, steps.at(-1)?.n];
          await s.revive(code === 'CASE_TIMEOUT' || one.fresh === true);
        }
      }
      if (result.outcome === 'passed') await recording?.picture(one.id);
      Object.assign(result, { began, steps, halted });
      // What this case observed may not be written down: a mistake of the case, which must not end the run.
      try { end(result); } catch (error) { end({ ...result, outcome: 'failed', code: codeOf(error), observed: undefined }); }
    }
  } finally { delete s.capture; }
  return count;
}
