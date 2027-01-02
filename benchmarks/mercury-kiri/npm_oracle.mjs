// The lock slots that npm's own override rules select, to check Daodan's `locations` against them.
//
// node npm_oracle.mjs ARBORIST PROJECTS
//   ARBORIST  npm's node_modules/@npmcli/arborist
//   PROJECTS  a folder of projects that hold only their package.json files and locks, or a file of invented
//             cases (tests/fixtures/npm-overrides.json). npm must select the `locations` of a case. Where its
//             version differs from Daodan, the case holds under `npm` what that range of versions selects
//
// Nothing is installed or downloaded: loadVirtual reads the lock. npm gives every request its rule while it builds the
// tree, and this script only reads those edges. A walk or a rule written here would repeat Daodan's own mistakes.
import fs from 'node:fs'
import { createRequire } from 'node:module'
import os from 'node:os'
import path from 'node:path'

const [folder, projects] = process.argv.slice(2).map((name) => path.resolve(name))
const load = createRequire(path.join(folder, 'package.json'))
const Arborist = load('./lib/index.js')
const depValid = load('./lib/dep-valid.js')
const npa = load('npm-package-arg')
const semver = load('semver')
const npm = load('../../../package.json').version

const keys = (rule) => rule.parent ? [...keys(rule.parent), rule.key.replace(/@\*$/, '')] : []

// npm leaves alone a copy that came inside another package, and which copies those are depends on its version. So ask
// npm: with a rule that no release satisfies, it still accepts only a copy that it leaves alone.
function governs (edge) {
  const rule = edge.overrides
  edge.overrides = { name: edge.name, keySpec: '*', value: '<0.0.0-0' }
  const accepted = edge.satisfiedBy(edge.to)
  edge.overrides = rule
  return !accepted
}

// npm also accepts a copy that only the key leaves out, and compares an alias by version only. Such a copy is not the
// package or the release that the rule asks for.
function answers (edge) {
  const wanted = npa.resolve(edge.name, edge.spec)
  return depValid(edge.to, edge.spec, undefined, edge.from) &&
    edge.to.target.packageName === (wanted.type === 'alias' ? wanted.subSpec.name : edge.name)
}

async function selected (project) {
  const tree = await new Arborist({ path: project }).loadVirtual()
  const found = {}
  for (const edge of [...tree.inventory.values()].flatMap((node) => [...node.edgesOut.values()])) {
    const rule = edge.overrides
    if (!edge.to || edge.error || !rule?.value || rule.value === '*' || rule.name !== edge.name) continue
    const place = edge.to.target.location
    if (place.split('/').includes('node_modules') && governs(edge) && answers(edge)) {
      (found[keys(rule).join('>')] ??= new Set()).add(place)
    }
  }
  return Object.fromEntries(Object.entries(found).sort().map(([key, places]) => [key, [...places].sort()]))
}

if (fs.statSync(projects).isDirectory()) {
  for (const entry of fs.readdirSync(projects, { recursive: true }).sort()) {
    const name = path.dirname(entry)
    if (!/^(package-lock|npm-shrinkwrap)\.json$/.test(path.basename(entry)) || entry.includes('node_modules')) continue
    console.log(JSON.stringify({ project: name, locations: await selected(path.join(projects, name)) }))
  }
} else {
  const work = fs.mkdtempSync(path.join(os.tmpdir(), 'npm-oracle-'))
  try {
    for (const [name, { root, packages, locations, npm: others = {} }] of Object.entries(JSON.parse(fs.readFileSync(projects)))) {
      const write = (file, doc) => {
        fs.mkdirSync(path.dirname(path.join(work, name, file)), { recursive: true })
        fs.writeFileSync(path.join(work, name, file), JSON.stringify(doc))
      }
      write('package.json', { name, ...root })
      write('package-lock.json', { name, lockfileVersion: 3, packages: { '': { name, ...root }, ...packages } })
      for (const member of root.workspaces ?? []) write(`${member}/package.json`, { name: member, ...packages[member] })
      const actual = JSON.stringify(await selected(path.join(work, name)))
      const answer = Object.entries(others).find(([range]) => semver.satisfies(npm, range))?.[1] ?? locations
      const expected = JSON.stringify(Object.fromEntries(Object.entries(answer).sort()))
      if (actual !== expected) process.exitCode = 1
      console.log(actual === expected ? 'same' : `npm ${npm} selects ${actual}, expected ${expected}`, name)
    }
  } finally {
    fs.rmSync(work, { recursive: true })
  }
}
