// Runs inside Kiri, on its restored copy. Only require tools from Daodan's pinned npm.
const { readFileSync } = require('node:fs')
const { createRequire } = require('node:module')
const path = require('node:path')
const npm = createRequire(path.join(process.argv[2], 'package.json'))
const Arborist = npm('@npmcli/arborist')
const npa = npm('npm-package-arg')
const fetch = npm('npm-registry-fetch')
const semver = npm('semver')
const { breadth } = npm('treeverse')
const registry = 'https://registry.npmjs.org'

function publicTarball(value) {
  try {
    const url = new URL(value)
    return url.origin === registry && !url.username && !url.password
  } catch {
    return false
  }
}

function request(edge) {
  try {
    // An override that names no package makes npm throw here.
    const written = edge.spec
    // npm's parser refuses the protocols of pnpm, Yarn and Bun. The range of a `catalog:` is in a file of the workspace,
    // and the manager has already applied it: the package that stands there is the one it selected.
    if (written.startsWith('catalog:')) return { catalog: true }
    if (written.startsWith('workspace:')) return { member: true }
    const spec = npa.resolve(edge.name, written)
    return spec.subSpec || spec
  } catch {
    return null
  }
}

// Resolve from each workspace's own edges. A hoisted dependency may belong to several
// workspaces, while two versions at different locations must survive independently.
function inventory(root, owner, queries) {
  const installed = []
  const locations = new Set()
  let missing = 0
  // npm's treeverse BFS works on Arborist objects inside Kiri. Keep direct aliases
  // before deduplicating transitive edges by their physical installation.
  function getChildren(parent) {
    const children = []
    for (const edge of parent.edgesOut.values()) {
      if (parent !== owner && edge.dev) continue
      const spec = request(edge)
      const node = edge.to?.target
      // A copy of a member (pnpm's injected packages) is listed as the member. Only the project itself asks for one.
      if (node?.isWorkspace || (parent === owner && spec?.member)) continue
      if (!node) {
        if ((spec?.registry || spec?.catalog) && !edge.optional) missing++
        continue
      }
      const location = path.relative(process.cwd(), node.realpath)
      if (location.startsWith('..') || !location.split(path.sep).includes('node_modules')) continue
      // Git or an archive gives it: neither it nor what it brings is listed.
      if (!spec?.registry && !spec?.catalog) {
        missing++
        continue
      }
      if (node.resolved && !publicTarball(node.resolved)) {
        missing++
        continue
      }
      const name = node.package.name
      const version = node.version
      if ((!spec.catalog && name !== spec.name) || !semver.valid(version)) {
        missing++
        continue
      }
      const direct = owner === parent
      const firstVisit = !locations.has(location)
      if (!direct && !firstVisit) continue
      locations.add(location)
      if (firstVisit) children.push(node)
      const row = { name, version, location, direct }
      if (edge.name !== name) row.alias = edge.name
      installed.push(row)
      // No new disclosure of private names. Query only a tag of a direct package
      // whose recorded tarball already came from the public npm registry.
      if (direct && spec.type === 'tag') {
        row.tag = spec.fetchSpec
        if (!node.resolved) continue
        if (!queries.has(spec.escapedName)) queries.set(spec.escapedName, [])
        queries.get(spec.escapedName).push(row)
      }
    }
    return children
  }
  breadth({ tree: owner, getChildren })
  return { root, installed, missing }
}

async function tags(queries) {
  const queue = queries.entries()
  const deadline = Date.now() + 30000
  async function worker() {
    for (const [name, rows] of queue) {
      if (Date.now() >= deadline) break
      try {
        const tags = await fetch.json('/-/package/' + name + '/dist-tags', {
          registry, retry: { retries: 1 }, timeout: 5000, preferOnline: true,
        })
        for (const row of rows) {
          if (Object.hasOwn(tags, row.tag) && semver.valid(tags[row.tag])) row.available = tags[row.tag]
        }
      } catch {
        // Keep installed evidence. The reader reports unanswered tags separately.
      }
    }
  }
  await Promise.all(Array.from({ length: Math.min(4, queries.size) }, worker))
}

async function main(roots) {
  const owners = new Map()
  const queries = new Map()
  const results = []
  for (const root of roots) {
    try {
      if (!owners.has(root)) {
        const tree = await new Arborist({ path: path.resolve(root) }).loadActual({ forceActual: true })
        owners.set(root, tree)
        for (const node of tree.inventory.values()) {
          if (node.isWorkspace) owners.set(path.relative(process.cwd(), node.realpath), node.target)
        }
      }
      results.push(inventory(root, owners.get(root), queries))
    } catch {
      // The reader reports a missing root without exposing package manager diagnostics.
    }
  }
  await tags(queries)
  process.stdout.write(JSON.stringify(results))
}

main(JSON.parse(readFileSync(process.argv[3], 'utf8'))).catch(() => { process.exitCode = 1 })
