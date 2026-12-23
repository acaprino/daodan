export const meta = {
  name: 'corpus-focus',
  description: 'Third pass on the reviewed cases: the registers that the sampled audit found weak, and the critical points of the request, case by case',
  phases: [{ title: 'Third pass', detail: 'stores, flows, gaps, dependencies, variables and missing deployments, by agents that did not review the case' }],
}
const OUT = { type: 'object', required: ['case', 'done', 'check', 'added', 'corrected', 'removed', 'gaps_solved', 'main_errors', 'open_problems'], properties: {
  case: { type: 'string' }, done: { type: 'boolean' }, check: { type: 'string', description: 'last output line of check.py' },
  added: { type: 'integer' }, corrected: { type: 'integer' }, removed: { type: 'integer' }, gaps_solved: { type: 'integer' },
  main_errors: { type: 'array', items: { type: 'string' } }, open_problems: { type: 'array', items: { type: 'string' } } } }
const PARTS = {
  all: ['all the JSON files', 'everything below'],
  map: ['system.json', 'the functional map and its flows (points 1, 3, 5, 6 for system.json)'],
  registers: ['graph.json, expected.json, commands.json and secrets.json', 'the technical graph, the commands, the environment, the logins and the secrets (points 1, 2, 4, 5, 6 for these files)'],
}
const prompt = (c, part) => `Read /home/user/review/GUIDE.md first and follow it entirely (paths, rules with no exception, what good looks like, above all the section on the defects that the audit found). The case is \`${c}\`. Two agents have already reviewed it; you are the third pass and you did not take part. Notes in /home/user/review/work/${c}/. You may change ${PARTS[part][0]} of examples/${c}/ (never source.json or the .daodan by hand). Your area: ${PARTS[part][1]}.${part === 'all' ? '' : ' Another agent works on the other files of this case at the same time: do not change them, and read their current state when names must agree.'}

The first two passes made most single entries right. What remains is less visible, so read the source, not the citations:
1. Run \`/home/user/review/venv/bin/python /home/user/review/coherence.py ${c}\` and settle every candidate of your files against the source. If /home/user/review/audit1-out.json holds items for this case, settle those too.
2. Stores: for each one, search all the code that writes, deletes and reads it, and complete the lists. Find stores that are missing.
3. Flows: read each flow next to the code it describes. For each arrow, open the cited line: does this line do this thing, from this node to that one? Then ask what the flow leaves out: condition, refusal, failure, fallback, final effect, second trigger. Then list the behaviours of the product with no flow (go through routes, commands, jobs, settings, menus) and add those with a distinct effect.
4. Environment and commands: go through the shell lines of every workflow, script, Makefile and Dockerfile once, and compare variable by variable and command by command. Check the summaries (\`what\`, \`note\`) against the body of the script.
5. Gaps, one by one: search again what each says is unknown. Solve it, make it exact, or remove it when it states no unknown. The critical points of the owner: no documented deployment, no declared debug, proposed commands, flows in separate parts, services with no arrow. For each that applies to this case, look for the evidence once more, in places nobody looks (package scripts called by other scripts, IDE folders, docs, contributing guides, release notes, bots); if there is none, one precise gap must say what was searched.
6. Texts with absolute words: look for the exception and correct the text.

Change only what the source shows to be wrong, incomplete or missing; do not reword what is right, and do not pad. Then run \`check.py ${c}\`${part === 'all' ? ' (it regenerates the .daodan)' : ''} until it says ok${part === 'all' ? '' : ' for your files'}, and write report-focus${part === 'all' ? '' : '-' + part}.json as the guide says with role "focus${part === 'all' ? '' : '-' + part}" (errors_found: only what this pass changed). Return the summary.`
const jobs = args.cases.flatMap(([c, t]) => (t === 'L' ? ['map', 'registers'] : ['all']).map(p => [c, p]))
const r = await parallel(jobs.map(([c, p]) => async () => {
  let x = null
  for (let i = 0; i < 2 && !(x && x.done); i++) x = await agent(prompt(c, p) + (i ? '\n\nAn earlier agent with this same job stopped before the end: look at its notes and at the current files, and finish the job.' : ''), { label: `${c}:focus-${p}`, phase: 'Third pass', schema: OUT })
  if (x) log(`${c} ${p}: +${x.added} ~${x.corrected} -${x.removed} ${x.check}`.slice(0, 200))
  return x && [c, p, x.done, `${x.added}/${x.corrected}/${x.removed}/${x.gaps_solved}`, x.check.slice(0, 90)].join(' ')
}))
return r
