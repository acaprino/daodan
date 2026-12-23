export const meta = {
  name: 'corpus-review',
  description: 'Independent review of the reference corpus cases against their sources, then a cross review by a different agent',
  phases: [
    { title: 'Review', detail: 'blind reading of the source, then comparison and correction, by area' },
    { title: 'Cross review', detail: 'a different agent tries to break the corrected case' },
  ],
}
const OUT = {
  type: 'object',
  required: ['case', 'done', 'check', 'added', 'corrected', 'removed', 'gaps_solved', 'main_errors', 'open_problems'],
  properties: {
    case: { type: 'string' }, done: { type: 'boolean', description: 'false when part of the work remains' },
    check: { type: 'string', description: 'last output line of check.py' },
    added: { type: 'integer' }, corrected: { type: 'integer' }, removed: { type: 'integer' }, gaps_solved: { type: 'integer' },
    main_errors: { type: 'array', items: { type: 'string' }, description: 'at most 5, one short sentence each with path:line' },
    open_problems: { type: 'array', items: { type: 'string' }, description: 'what remains to do or a limit of the format or of the tools; empty when none' },
  },
}
const AREAS = {
  all: ['graph.json, expected.json, system.json, commands.json and secrets.json', 'all areas: technical graph, functional map and flows, commands, deployment and CI/CD, registers, environment, secrets'],
  map: ['graph.json, expected.json and system.json', 'the technical graph (modules, edges, technologies, externals, entry points, routes, calls, stores, configuration) and the functional map with its flows'],
  graph: ['graph.json and expected.json', 'the technical graph: modules, edges, technologies, externals, entry points, routes, calls, stores, configuration'],
  flows: ['system.json', 'the functional map: actors, interfaces, features, stores, external systems and the end to end flows'],
  commands: ['commands.json and secrets.json', 'commands and scripts, deployment and CI/CD, publication, environment variables, logins, secrets'],
}
const base = c => `Read /home/user/review/GUIDE.md first and follow it entirely. The case is \`${c}\`. Your working notes go in /home/user/review/work/${c}/. `
const author = (c, role) => {
  const [files, what] = AREAS[role]
  return `${base(c)}You are the first-pass reviewer with role \`${role}\`: ${what}. The files you may change are ${files} of examples/${c}/.${role === 'all' ? '' : ' Another agent reviews the other files of this case at the same time: do not change them; read their current state when you need module or node names, and if your change needs one of theirs, write it in open_problems and keep the files consistent as they are.'}

1. Blind pass. Do not open examples/${c}/ or its baseline yet. Run the \`inventory\` mode of coverage.py, read every declaration file of your area it lists (all CI workflows, manifests, containers, scripts, setup documents), then the source itself: entry points, wiring, clients, persistence, background work, authentication. Search as well for what the inventory cannot list (hosts, SDK clients, sockets, queues, timers, subprocesses, environment reads). Write what you found, with path:line, in survey-${role}.md. It must be your own reconstruction of the project.
2. Compare the survey with the current files of the case, entry by entry in both directions: what is missing, what is wrong (classification, direction, unit, folder, port, arguments, cited line that does not prove the statement), what is duplicated, obsolete, invented or unproved. Check every existing entry of your files against the source, not only a sample. Where a file has several hundred entries of one mechanical sort, check each group and say in the report what you sampled.
3. Run the \`flags\` and \`uncited\` modes and settle each line of your area: solve it with evidence, or keep it with a precise reason.
4. Correct the files. Then run \`check.py ${c} --no-write\` until it says ok (it generates and checks a private copy; the cross reviewer writes the real .daodan)${role === 'all' ? '' : '; problems caused by the other agent\'s unfinished edit can be ignored: say so'}.
5. Write report-${role}.json as the guide says. Return the summary.`
}
const cross = (c, role, roles) => {
  const [files, what] = AREAS[role]
  return `${base(c)}You are the cross reviewer (role \`cross-${role}\`), and you did not do the first pass, which other agents did (${roles.join(', ')}; their notes and reports are in the work folder). Your area: ${what}. The files you may change are ${files} of examples/${c}/.${role === 'all' ? '' : ' Another agent cross reviews the other files of this case at the same time: do not change them.'}

Assume the first pass is wrong until the source says otherwise. In this order:
1. Read the source on your own for your area, before the reports: the declaration files and the main code paths. List what a complete reference must hold.
2. Read the case files as they are now and compare them with your list. Look actively for: information still missing (modules, edges, routes, events, stores, services, commands, workflows, publications, variables, logins, secrets); arbitrary interpretations; relations or flows with no evidence on the cited line; incomplete commands, or commands of the wrong module or folder; services with no demonstrable use; wrong directions; generic or invented flows; gaps that evidence can solve, or whose reason is not verifiable; true gaps that were deleted.
3. Compare with /home/user/review/baseline-examples/${c}/ (use \`diff\` on pretty-printed copies in your notes folder): check every change of the first pass against the source, and every removal: a removal must be right. Check that open_problems of the first pass reports are settled.
4. Check coherence between system.json, graph.json, commands.json, expected.json and secrets.json: same modules, services, stores, ports, interfaces and names. ${role === 'all' ? 'Fix' : 'In your files fix'} what is wrong.
5. Run \`coverage.py ${c} uncited\` and \`flags\` again and settle what is left. Run \`check.py ${c}\`${role === 'all' ? ' (this time it also regenerates the .daodan file) until it prints ok' : ' until your files have no problem (if another agent\'s unfinished edit fails the check, wait a minute and run it again)'}. Then verify that nothing is lost in the generated file: open examples/${c}/${c}.daodan read only with sqlite3 or daodan/core/project_records and compare the counts of its registers, flows, nodes and gaps with the JSON files.
6. Write report-cross-${role}.json as the guide says: errors_found holds what you corrected after the first pass, saying which were introduced by it. Return the summary.`
}
const PLAN = { S: [['all'], ['all']], M: [['map', 'commands'], ['all']], L: [['graph', 'flows', 'commands'], ['map', 'commands']] }
const run = async (label, prompt, phase) => {
  for (let i = 0; i < 2; i++) {
    const r = await agent(prompt + (i ? '\n\nAn earlier agent with this same job stopped before the end. Look at its notes in the work folder and at the current state of the files, and finish the job.' : ''), { label, phase, schema: OUT })
    if (r && r.done) return r
    if (r && i) return r
  }
  return null
}
// a case may carry the roles already finished in an earlier session: [case, tier, ['graph', 'flows']]
const RESUMED = '\n\nAn earlier session may have stopped in the middle of this job. Look at the work folder and compare the case files with /home/user/review/baseline-examples: if there are notes or changes for your area, check them and finish the job instead of starting again.'
const results = await pipeline(args.cases,
  ([c, tier, over = []]) => parallel(PLAN[tier][0].filter(role => !over.includes(role)).map(role => () => run(`${c}:${role}`, author(c, role) + (over.length || args.resumed ? RESUMED : ''), 'Review'))),
  async (first, [c, tier, over = []]) => {
    const second = await parallel(PLAN[tier][1].map(role => () => run(`${c}:cross-${role}`, cross(c, role, PLAN[tier][0]), 'Cross review')))
    const bad = [...first, ...second].filter(r => !r || !r.done).length
    log(`${c}: ${bad ? bad + ' unfinished' : 'done'} (${second.map(r => r && r.check).join(' | ')})`)
    return { case: c, unfinished: bad, checks: second.map(r => r && r.check.slice(0, 160)), n: [...first, ...second].filter(Boolean).reduce((a, r) => [a[0] + r.added, a[1] + r.corrected, a[2] + r.removed, a[3] + r.gaps_solved], [0, 0, 0, 0]).join('/') }
  })
return results