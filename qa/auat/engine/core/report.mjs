// The report of one run, or of many runs of the same program: what was tried, when, step by step, how it ended and where the
// proof is. `report.md` is for whoever reads or pastes it, `index.html` opens the video at the moment of a step.
// The words come from the playbook, the times and codes from results.jsonl: no text of the screen gets here.
import fs from 'node:fs';
import path from 'node:path';
import { Stop } from './outcome.mjs';

// Support English judgment types and legacy Italian types from existing sibling projects.
const JUDGED = {
  bug: 'app bug', test: 'test error', machine: 'machine limit',
  difetto: 'app bug', prova: 'test error', macchina: 'machine limit',
};
const WORD = { Context: 'Given', Action: 'When', Outcome: 'Then' };
const json = (file) => JSON.parse(fs.readFileSync(file, 'utf8'));
const html = (text) => String(text ?? '').replace(/[&<>"]/g, (one) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[one]);
const cell = (text) => String(text ?? '').replace(/\|/g, '\\|');

const day = new Intl.DateTimeFormat('en-US', { day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit', second: '2-digit', timeZoneName: 'short' });
const hour = new Intl.DateTimeFormat('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit', fractionalSecondDigits: 3, hour12: false });
const date = (iso) => (iso ? day.format(new Date(iso)) : 'unrecorded');
const time = (iso) => hour.format(new Date(iso));
const seconds = (ms) => (ms == null ? '' : ms < 1000 ? `${ms} ms` : `${(ms / 1000).toFixed(1)} s`);

/** Every run under `folder`, the oldest first. */
export function runsIn(folder) {
  return fs.readdirSync(folder, { recursive: true }).filter((name) => path.basename(name) === 'run.json').map((name) => {
    const place = path.join(folder, path.dirname(name)), results = path.join(place, 'results.jsonl');
    const lines = fs.existsSync(results) ? fs.readFileSync(results, 'utf8').split('\n').filter(Boolean).map((one) => JSON.parse(one)) : [];
    return { place, about: json(path.join(place, 'run.json')), lines };
  }).sort((a, b) => (a.about.began < b.about.began ? -1 : 1));
}

/** The decision on a failed case (judgments.json) holds only for the code it was taken on: another failure is judged again. */
function judgment(line, judged) {
  if (line.outcome !== 'failed') return '';
  const one = judged[line.id];
  if (!one) return 'to judge';
  const type = one.type ?? one.tipo;
  const code = one.code ?? one.codice;
  const note = one.note ?? one.nota;
  if (!JUDGED[type]) throw new Stop('INVALID_JUDGMENT');
  return code === line.code ? JUDGED[type] + (note ? `: ${note}` : '') : 'to judge';
}

function stepsOf(one, line) {
  return one.texts.map((text, i) => {
    const done = line.steps?.find(({ n }) => n === i + 1);
    const last = done && done === line.steps.at(-1);
    return { word: i && one.kinds[i] === one.kinds[i - 1] ? 'And' : WORD[one.kinds[i]] ?? 'And', text, ...done,
      outcome: !done ? 'not executed' : last && line.outcome !== 'passed' ? line.outcome : 'passed' };
  });
}

/** Writes the two files in `folder` and gives the counts. `cases`: all those the report speaks of, tried or not. */
export function report(folder, cases, runs, judged = {}) {
  if (!runs.length) throw new Stop('NO_RUNS');
  if (new Set(runs.map(({ about }) => `${about.version} ${about.sha256}`)).size > 1) throw new Stop('MISMATCHED_VERSIONS');
  const last = new Map(); // a case tried more than once counts as it went the last time
  for (const { place, about, lines } of runs) for (const line of lines) last.set(line.id, { line, place, about });
  const link = (place, name) => path.relative(folder, path.join(place, name)).split(path.sep).map(encodeURIComponent).join('/');
  const tried = cases.filter(({ id }) => last.has(id)).map((one) => {
    const { line, place, about } = last.get(one.id);
    const pictures = fs.existsSync(path.join(place, 'images'))
      ? fs.readdirSync(path.join(place, 'images'))
          .filter((name) => name === `${one.id}.jpg` || name.startsWith(`${one.id}-error-`) || name.startsWith(`${one.id}-snap-`))
          .sort()
      : [];
    return { ...one, ...line, about, judged: judgment(line, judged), steps: stepsOf(one, line), pictures: pictures.map((name) => [name, link(place, `images/${name}`)]), video: (at) => (at?.video ? `${link(place, at.video)}#t=${at.second}` : '') };
  });
  const count = { passed: 0, failed: 0, blocked: 0, 'not run': cases.length - tried.length };
  for (const { outcome } of tried) count[outcome]++;
  const { about } = runs[0], every = (name) => [...new Set(runs.map((run) => run.about[name]).filter(Boolean))].join(', '); // two runs may be on two machines
  const stopped = runs.filter((run) => run.about.end !== 'DONE').map((run) => run.about.end ?? 'INTERRUPTED');
  const title = `${about.name} ${about.version}`;
  const again = tried.filter((one) => one.outcome === 'passed' && one.tries > 1).length;
  const total = `${count.passed} passed${again ? ` (${again} on second try)` : ''}, ${count.failed} failed, ${count.blocked} blocked, ${count['not run']} not run`;
  const facts = Object.entries({
    Program: `${about.file ?? 'preview'}, SHA-256 ${about.sha256}`, Where: `${every('place')}${about.mobile ? ', mobile profile' : ''}`, Windows: every('system'), Browser: every('browser'), Screen: every('screen'),
    Started: date(about.began), Ended: date(runs.map((run) => run.about.ended).filter(Boolean).sort().at(-1)), 'Cases version': every('casesCommit'), 'Protocol version': every('protocol'), 'AUAT version': every('commit'), 'Combined runs': runs.length > 1 ? runs.length : null,
    'Unfinished runs': stopped.join(', '),
  }).filter(([, value]) => value);
  const left = Object.entries(Object.groupBy(cases.filter(({ id }) => !last.has(id)), ({ unit }) => unit)).map(([unit, list]) => [unit, list.length, list.filter((one) => one.blocked).length]);
  const before = (one) => (one.first ? `first try ${one.first}${one.halted ? ` at step ${one.halted}` : ''}` : '');
  const how = (one) => [one.outcome, one.code && `\`${one.code}\``, one.judged].filter(Boolean).join(' · ');

  fs.writeFileSync(path.join(folder, 'report.md'), [`# Acceptance test of ${title}`, `**${total}.**`,
    ['| | |', '|---|---|', ...facts.map(([name, value]) => `| ${name} | ${cell(value)} |`)].join('\n'),
    ['| Case | What is tested | Outcome | Started | Duration | Tries |', '|---|---|---|---|---|---|', ...tried.map((one) => `| ${one.id} | ${cell(one.title)} | ${how(one)} | ${date(one.began)} | ${seconds(one.ms)} | ${one.tries ?? 0} |`)].join('\n'),
    ...tried.map((one) => [`## ${one.id} · ${one.title}`, `**${how(one)}** · ${one.area} · ${one.about.place}${one.first ? ` · ${before(one)}` : ''}`,
      one.steps.map((step, i) => `${i + 1}. ${step.word} ${step.text} — ${step.outcome}${step.began ? `, ${time(step.began)}, ${seconds(step.ms)}` : ''}`).join('\n'),
      one.observed && `Observed: ${Object.entries(one.observed).map(([name, value]) => `${name.replaceAll('_', ' ')} ${value}`).join(', ')}.`,
      [...one.pictures.map(([name, where]) => `[${name}](${where})`), one.at?.video && `[video at second ${one.at.second}](${one.video(one.at)})`].filter(Boolean).join(' · '),
    ].filter(Boolean).join('\n\n')),
    left.length && ['## Not run', '| Unit | Cases | Without automated steps |', '|---|---|---|', ...left.map((row) => `| ${row.join(' | ')} |`)].join('\n').replace('\n', '\n\n'),
  ].filter(Boolean).join('\n\n') + '\n');

  const film = (where, text) => (where ? `<a href="${html(where)}" target="film">${text}</a>` : '');
  fs.writeFileSync(path.join(folder, 'index.html'), `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Acceptance test of ${html(title)}</title>
<style>body{font:15px/1.5 system-ui;margin:0;display:grid;grid-template-columns:minmax(0,1fr) 46%;height:100vh;color:#1c1c1c;background:#fff}main{overflow:auto;padding:16px 20px}iframe{width:100%;height:100%;border:0;background:#111}
h1{font-size:22px;margin:0 0 4px}dl{display:grid;grid-template-columns:max-content minmax(0,1fr);gap:2px 16px;margin:12px 0 20px}dt{color:#555}dd{margin:0;overflow-wrap:anywhere}details{border-top:1px solid #ddd;padding:8px 0}summary{cursor:pointer}summary b{margin-right:8px}
.outcome{font-weight:600}.passed>.outcome,summary .passed{color:#1b6e2c}.failed>.outcome,summary .failed{color:#b00020}.blocked>.outcome,summary .blocked{color:#7a5b00}small{color:#555}ol{margin:8px 0}@media(max-width:800px){body{display:block;height:auto}iframe{height:60vh}}</style>
<main><h1>Acceptance test of ${html(title)}</h1><p><strong>${total}.</strong></p><dl>${facts.map(([name, value]) => `<dt>${html(name)}<dd>${html(value)}`).join('')}</dl>
${tried.map((one) => `<details${one.outcome === 'passed' ? '' : ' open'}><summary><b>${html(one.id)}</b>${html(one.title)}<br><span class="outcome ${one.outcome}">${html(how(one).replaceAll('`', ''))}</span> <small>${date(one.began)} · ${seconds(one.ms)}${one.first ? ` · ${html(before(one))}` : ''}</small></summary>
<ol>${one.steps.map((step) => `<li class="${step.outcome}">${step.word} ${html(step.text)} <span class="outcome">${step.outcome}</span> <small>${step.began ? `${time(step.began)} · ${seconds(step.ms)}` : ''} ${film(one.video(step), 'video')}</small>`).join('')}</ol>
<p>${one.observed ? `Observed: ${html(Object.entries(one.observed).map(([name, value]) => `${name.replaceAll('_', ' ')} ${value}`).join(', '))}. ` : ''}${one.pictures.map(([name, where]) => film(where, html(name))).join(' ')}</p></details>`).join('\n')}
${left.length ? `<h2>Not run</h2><ul>${left.map(([unit, all, unbound]) => `<li>${html(unit)}: ${all}${unbound ? `, of which ${unbound} without automated steps` : ''}`).join('')}</ul>` : ''}</main><iframe name="film" title="Videos and images"></iframe></html>`);
  return count;
}
