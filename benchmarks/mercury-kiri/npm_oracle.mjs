// The lock slots that npm's own override rules select, to check Daodan's `locations` against them.
//
// node npm_oracle.mjs ARBORIST PROJECTS
//   ARBORIST  npm's node_modules/@npmcli/arborist
//   PROJECTS  a folder of projects that hold only their package.json files and locks, or a file of invented
//             cases (tests/fixtures/npm-overrides.json), whose expected slots must be the ones npm selects
//
// Nothing is installed or downloaded: loadVirtual reads the lock. It keeps one set of rules for each package, and with
// two consumers that set depends on the order of the visit. So OverrideSet and dep-valid are asked along every path.
import fs from 'node:fs'
import { createRequire } from 'node:module'
import os from 'node:os'
import path from 'node:path'

const [folder, projects] = process.argv.slice(2).map((name) => path.resolve(name))
const load = createRequire(path.join(folder, 'package.json'))
const Arborist = load('./lib/index.js')
const OverrideSet = load('./lib/override-set.js')
const depValid = load('./lib/dep-valid.js')
const npa = load('npm-package-arg')

// The order of Edge.spec for a `$name`.
const reference = (root, name) => ['devDependencies', 'optionalDependencies', 'dependencies', 'peerDependencies']
  .map((field) => root[field]?.[name]).find(Boolean)

const keys = (rule) => rule.parent ? [...keys(rule.parent), rule.key.replace(/@\*$/, '')] : []

// dep-valid compares an alias by version only, while an override replaces the package as well.
function holds (edge, to, spec) {
  const wanted = npa.resolve(edge.name, spec)
  return depValid(edge.to, spec, undefined, edge.from) &&
    to.packageName === (wanted.type === 'alias' ? wanted.subSpec.name : edge.name)
}

function selected (tree) {
  const found = {}
  const seen = new Map()
  const queue = [[tree, new OverrideSet({ overrides: tree.package.overrides ?? {} })]]
  for (const [node, set] of queue) {
    if (seen.get(node)?.has(set)) continue
    seen.set(node, (seen.get(node) ?? new Set()).add(set))
    for (const edge of node.edgesOut.values()) {
      const to = edge.to?.isLink ? edge.to.target : edge.to
      if (!to) continue
      let rule = set.getEdgeRule({ name: edge.name, rawSpec: edge.rawSpec, spec: edge.rawSpec })
      if (rule.name === edge.name) {
        const own = rule.value === '*' || to.inBundle || to.inShrinkwrap || to.hasShrinkwrap
        const spec = own ? edge.rawSpec : rule.value.startsWith('$') ? reference(tree.package, rule.value.slice(1)) : rule.value
        if (!(own ? depValid(edge.to, spec, undefined, node) : holds(edge, to, spec))) rule = set
        else if (!own && to.location.split('/').includes('node_modules')) (found[keys(rule).join('>')] ??= new Set()).add(to.location)
      }
      queue.push([to, rule])
    }
  }
  return Object.fromEntries(Object.entries(found).sort().map(([key, places]) => [key, [...places].sort()]))
}

const read = async (project) => selected(await new Arborist({ path: project }).loadVirtual())

if (fs.statSync(projects).isDirectory()) {
  for (const entry of fs.readdirSync(projects, { recursive: true }).sort()) {
    const name = path.dirname(entry)
    if (!/^(package-lock|npm-shrinkwrap)\.json$/.test(path.basename(entry)) || entry.includes('node_modules')) continue
    console.log(JSON.stringify({ project: name, locations: await read(path.join(projects, name)) }))
  }
} else {
  const work = fs.mkdtempSync(path.join(os.tmpdir(), 'npm-oracle-'))
  try {
    for (const [name, { root, packages, locations }] of Object.entries(JSON.parse(fs.readFileSync(projects)))) {
      const write = (file, doc) => {
        fs.mkdirSync(path.dirname(path.join(work, name, file)), { recursive: true })
        fs.writeFileSync(path.join(work, name, file), JSON.stringify(doc))
      }
      write('package.json', { name, ...root })
      write('package-lock.json', { name, lockfileVersion: 3, packages: { '': { name, ...root }, ...packages } })
      for (const member of root.workspaces ?? []) write(`${member}/package.json`, { name: member, ...packages[member] })
      const actual = JSON.stringify(await read(path.join(work, name)))
      const expected = JSON.stringify(Object.fromEntries(Object.entries(locations).sort()))
      if (actual !== expected) process.exitCode = 1
      console.log(actual === expected ? 'same' : `npm selects ${actual}, expected ${expected}`, name)
    }
  } finally {
    fs.rmSync(work, { recursive: true })
  }
}
