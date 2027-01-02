# Dependency security

[← Review](review.md) · [L3 · Inspect the results](../../README.md#shared-services) · [Check dependencies →](../steps/09-check-dependencies.md)

## One machine

Run `daodan security update --watch` as the user running Daodan. It refreshes immediately and polls without
opening a port. Use `update` for one refresh, `status` for per-source timestamps and errors and `verify` to
check SQLite integrity and record counts offline. Both inspection commands return 2 for missing or degraded
coverage. All commands are also available through `python -I -m daodan.security` with Daodan installed.

The default location is `security` in the per-user shared cache. An absolute `DAODAN_SHARED_DIR` moves the
shared cache. An absolute `DAODAN_SECURITY_DIR` selects just the catalog directory and takes precedence.
Use the same location for the local updater and scanner, outside analyzed projects. Keep it private.
Allow room for the archives, SQLite, its write-ahead log and temporary files. Initial ingestion can take minutes.

After the first refresh, scan a project as usual. The following example writes the snapshot outside the project.

```sh
daodan snapshot write /path/to/project --out /path/to/run/manifest.sqlite
daodan security scan /path/to/run/manifest.sqlite
daodan security scan /path/to/run/manifest.sqlite --watch
```

- [Step 9](../steps/09-check-dependencies.md) writes `security.json` beside the manifest once per pass.
  Snapshot discovery runs steps 3, 4 and 6 and 9. The full pass checks again after step 8 using all recorded evidence,
  even with the dynamic observer off, a failed observer, a module cache hit or unavailable HTTP links.
  The App's **Sicurezza dipendenze** page shows the saved coverage, counts, oldest source check and
  up to five alerts. **Ricontrolla dipendenze** uses the active snapshot and local catalog. Filter by
  result type or search for a package, identifier or path. Expand a row to inspect the evidence, fixes
  reported by each source, CISA KEV and EPSS when available. **Torna al risultato salvato** returns to
  the pass summary. The recheck changes neither the saved result nor the catalog.
  A missing catalog is reported as `unavailable`. Install or sync the catalog and recheck the snapshot.
- The standalone scan, the App's authenticated `GET /api/app/security` for the active run and the MCP tool
  `codebase_map_security(run_id)` recompute against the local catalog. A stale snapshot requires a new analysis.
  A stale or incomplete producer leaves `installed_evidence_unavailable` in the report. Scanning never
  rebuilds an index. `coverage_gaps` lists affected readers and sites where available. `gaps` counts them.
- `scan --watch` checks the saved evidence every ten seconds and emits one JSON line initially and when the
  findings, support notices, coverage or source availability change. A project edit still requires a new snapshot.
- A single scan exits with 1 for matching advisories, 2 for incomplete coverage or errors without matches
  and 0 for a completed check with no matches. Release notices are separate. A missing catalog does not
  block code analysis. Scanning itself sends no package names, source files or project paths to the updater.

## One publisher and multiple installations

On the publisher, `daodan security serve --port 8765 --interval 300` listens on `127.0.0.1`, prints its URL
and public key as JSON and checks for new editions every five minutes. It keeps compressed files in memory. The minimum interval is 60 seconds. EPSS and support cycles are checked hourly. Upstream publication
and client polling add delay. Each conditional request uses the upstream ETag when available.

Keep `security/signing.key` private, back it up securely and give clients the printed Ed25519 **public** key
through a trusted channel. The server binds to loopback only. For remote distribution use a TLS reverse
proxy and restrict it to `/v1/`. Protect access at the proxy or use the optional grants below. Without
`--access-file` every process that reaches the listener can download the data. Use a separate client cache.
On each client run

```sh
daodan security sync --server https://updates.example.org --public-key PUBLIC_KEY_HEX --watch
```

Without `--watch` the client syncs once. On localhost HTTP is accepted too. The client verifies the signature of
`/v1/index.json` against the pinned key, rejects expired manifests and regressions, and checks the SHA-256 digest
and record count of each changed feed. The signed index advertises
`/v1/by-sha256/<digest>/<feed>.jsonl.gz`. The current and previous editions share unchanged bytes.
Legacy clients can still request `/v1/<feed>.jsonl.gz`. If a bundle disappears or its hash differs, the
client checks a fresh signed manifest and retries once if the feed metadata changed. Each sync commits
as a unit. A failed transfer leaves
the previous local catalog available. The publisher replaces each source independently, so a failed source
keeps its previous data with its error and the actual time of its last successful check. Timestamps are Unix
seconds. After 24 hours without a successful check, a feed is stale.

The client remembers the signing key and latest issue time across restarts. Keep public-source and subscriber
databases separate. For a key change, authenticate the new public key independently, sync into a new directory,
run `verify` and switch the scanner to that directory. Preserve the old directory until the new check succeeds.

### Optional customer access

Issue a random, high-entropy token per client through a secret manager. Deliver the raw token privately
as a file readable only by the subscriber. The publisher reads a JSON mapping from each token's lowercase
SHA-256 hex digest to an account, expiry in Unix seconds and a positive hourly request limit. Hash the
token without a trailing newline. Replace the placeholder digest and expiry in this example.

```json
{
  "TOKEN_SHA256_HEX": {"account": "example", "expires": 1893456000, "hourly_requests": 240}
}
```

```sh
daodan security serve --access-file /private/grants.json
daodan security sync --server https://updates.example.org --public-key PUBLIC_KEY_HEX --token-file /private/subscriber.token --watch
```

Replace the grants file atomically. Remove a digest to revoke access or overlap two digests for the
same account while rotating its token. Each request reads the current grants. The client rereads its
token on each sync. Missing credentials yield HTTP 401, expired or unknown grants 403, quota exhaustion
429 with `Retry-After` and an unreadable grants file 503. Each index or feed request counts, including
HEAD. A fresh client needs seven requests for the full catalog. Give all tokens on an account the same
limit. Counters are local to one process and reset on restart or at the next UTC hour. Use the gateway
for shared limits across replicas, accounting, customer management and billing.

## Operations

- Only the host updater contacts the six fixed sources in [sources.py](../../../daodan/security/sources.py).
  The EPSS current file may redirect to its dated file on the same origin. A subscriber only requests the
  configured mirror's index and feed paths. Kiri needs no new pre-approved hosts.
- `GET /healthz` checks the HTTP process. `GET /readyz` returns 200 with all six sources current and 503
  during warm-up, on missing or stale data, or on refresh failure. The publisher keeps serving the last
  signed edition through a failed publication. Clients reject an index older than 24 hours.
- Keep `/metrics`, `/healthz` and `/readyz` private at the proxy. The unauthenticated JSON metrics include
  feed states, the issue time, refresh failures, HTTP response counts for `/v1/` and the number of active
  accounts this hour. Alert on prolonged 503 responses, failing feeds or repeated quota refusals.
- The updater retries transient failures up to twice. Worker processes serialize updates using an OS lock.
  Interrupted transactions roll back. Restart the same command after an interruption. If `verify` finds a
  missing row, refresh again to fetch the source. For a corrupt database, rebuild in a fresh directory
  and retain the publisher's private key. Never send that key to subscribers.
- The foreground processes accept SIGTERM and Ctrl-C. A supervisor can restart them after a machine reboot.
  Standard output carries JSON lines for watched commands. Operation failures go to standard error.

### Backup and key rotation

Use `daodan security backup --out /private/archive.sqlite` for a consistent SQLite copy including committed
WAL data. Both the source and copy are checked. Store the key separately in a secret manager. Backups
retain replica key pins. Only restore trusted backups. With a fresh absolute `DAODAN_SECURITY_DIR`, run
`daodan security restore --from /private/archive.sqlite`, then `daodan security verify` and refresh using
the same update method. An existing destination is refused. A degraded copy can be saved but exits with 2.
Before switching clients, check freshness against the publisher and preserve the original directory.

To keep the publisher identity, restore its private key before first startup. To rotate it, choose a fresh
directory and run `daodan security public-key` to initialize a new key and print its public half. Populate
the new publisher, verify readiness and independently provision its public key on clients using new
caches. A client with a previous key pin rejects a change. Retire the old server after cutover.

### Supervision

Example systemd user unit for a single machine with the CLI installed in a Python environment under
`~/.local/daodan`. Adjust the executable path to match the installation.

```ini
[Unit]
Description=Daodan dependency catalog

[Service]
ExecStart=%h/.local/daodan/bin/daodan security update --watch
Restart=on-failure
RestartSec=30
UMask=0077
NoNewPrivileges=yes
PrivateTmp=yes

[Install]
WantedBy=default.target
```

## Before an npm restore

**Example.** The npm lockfile in `web/` takes `widget` 3.0.1 from the public registry, and an advisory names that
release as malware. Daodan installs no package of `web/`, because an install script can do harm before any report
exists. The gap `malicious_dependency_refused` names the file, the release and the advisory. The other folders install
as usual.

Kiri's Node preparation reads the effective npm lockfile of each npm root before scheduling its restore and
lifecycle scripts (`preparation/node.py`, `npm_refusal`). It passes the exact releases resolved from the public npm
registry to [`refuse`](../../../daodan/security/preflight.py), which decides on the local catalog alone and reads
no file of the project. A release matching a MAL advisory removes that root from the restore and rebuild commands,
also when the npm feed is stale. The gap `malicious_dependency_refused` names the file, release and advisory. Other
roots keep their own plans. Replace the affected selection in the project and refresh the snapshot to retry.

This safeguard covers Daodan's planned npm restores. It cannot cover arbitrary install commands in project
scripts, other package managers, unlocked requests or an unverified origin. It leaves ordinary vulnerability
advisories to the final report. When it cannot decide, the restore proceeds with a `dependency_check_unavailable`
gap whose `reason_code` names the cause: `catalog_missing`, `catalog_unreadable`, `feed_missing`, `feed_stale`,
`uncomparable_record`, `not_a_release`, `lock_unreadable` or `lock_format_unsupported` (an npm lockfile v1 is not
read). A refused member of a legacy Lerna monorepo is still installed by the root's `lerna bootstrap`. Keep the updater running and inspect `daodan security status` before
relying on coverage. No new Kiri egress permission is needed. See the
[decision](../../adr/2026-12-19-refuse-known-malicious-releases-through-the-producer-before-dependency-code-runs.md).

**Example.** Nobody has downloaded the catalog of advisories on this computer. Daodan cannot tell whether `widget` 3.0.1
is malware, so it installs it in the container all the same. The gap `dependency_check_unavailable` with
`catalog_missing` means that nobody checked the package, not that it is safe.

## What the inventory covers

`daodan security ecosystems` prints the [registry](../../../daodan/core/ecosystems.py) as JSON without
opening a catalog. Each namespace has a category, aliases and an `advisories` value. A null value means
there is no enabled advisory adapter. Registration alone says nothing about installation or observation.
See the [coverage roadmap](../../plans/copertura-dipendenze.md) for each tool's limits.

The App's recheck lists **Inventario** by ecosystem. The CLI, App and MCP receive the same `components` array.
An item identifies a selected release or a request that still needs a resolution. The identity includes the
ecosystem, name, role and version or request. Equivalent selections share evidence, including their sites.
A package may have several entries when versions or outstanding requests differ. A declared toolchain
is separate from a package with the same name. Sites can include a manifest, line, build context, root
and direct or transitive relationship. Displayable versions retain distributor epochs and port revisions.
An arbitrary version string containing a private URL or local path is withheld.

A lockfile gives releases without a container, in a site of kind `locked`. A request takes its release from the first of
these that satisfies it: the packages installed for its folder, the graph of its module, and the lockfiles of its folder
or of its workspace, when they give one release alone. Where an [override](../../upstream-gaps.md#node-override-selectors)
changed the request, the release that it chose comes before the lockfiles, whatever range the request has. The request is
then one more site of that release, with its `requirement`. A request that nothing answers stays a component of its own.
One with a marker or a platform does not take an installed package, which can be there for another request.

**Example.** The shop asks for `@scope/example@^2`. Yarn selects `2.1.0` for the shop and `2.3.0` for a tool.
Both satisfy `^2`. The inventory checks both and attaches the request to `2.1.0` alone. Its advisory includes
the line of `package.json` that asked for it.

Mercury matches the Yarn descriptor for each local name and dependency section in its own manifest.
A missing or conflicting descriptor leaves the request open even when one transitive release would fit.
An old lockfile in a known workspace member cannot override the workspace selection.

**Example.** The shop and its test runner both ask for `paint@^1`. The shop's pnpm importer selects
`1.1.0` and the runner requests `1.3.0` under the alias `ink`. The inventory shows each request beside
its own release. If the shop changes its request without updating the lock, its new request stays open.

In pnpm lockfile formats 5 and 6, step 4 matches the manifest, dependency section, local name and
literal specifier. It checks the full package key including the peer context, then links to the release
Mercury obtained from SCALIBR. A missing key, local link or patch cannot supply this link. The lockfile
may still identify a release independently. A member's own pnpm lock takes priority even when the
workspace uses format 9.

**Example.** The shop moved from npm to pnpm and left behind a `package-lock.json` that holds `express 4.17.0`. Kiri
installs `4.21.2` with pnpm, so the request takes that release. `4.17.0` stays in a row of its own, and it is checked too.
Without Kiri nothing says which of the two lockfiles was left behind, so the request stays open.

The lockfiles of npm, pnpm, Yarn, Bun, Cargo, uv, Poetry, PDM and Pipenv answer requests. Those of Python answer
`pyproject.toml`, and the `setup.cfg` and `setup.py` beside it. `pylock.toml` answers only where Daodan read no other
lockfile of the same `pyproject.toml`. `package-lock.json` also says which release npm puts at the place of the request:
one that stands inside another package does not count. In the other ecosystems the releases are listed, and each request
keeps a row of its own.

**Example.** `uv export` wrote the shop's `pylock.toml` in spring, with `requests 2.31.0`. Today `uv.lock` holds `2.32.5`,
and it is the one that answers `pyproject.toml`. The old release stays in the inventory, as the file says.

The members of a workspace share the lockfile at its root. Only pnpm can give each member one of its own. Any other
lockfile in the folder of a member of an npm, pnpm, Yarn or Bun workspace was left behind: it answers no request, and its
releases stay in rows of their own.

**Example.** `web` is a member of the shop's Yarn workspace, and an old `web/yarn.lock` was never deleted. Yarn does not
read it, so the request of `web/package.json` takes its release from the `yarn.lock` at the root. The same holds for an
old `web/package-lock.json`. In an npm workspace the package that `web` has not in its own folder is the one that npm
installs at the root.

A lockfile does not answer a request for something that it does not hold:

- what builds the package (`[build-system] requires`) and the packages of a Hatch environment, which are installed apart;
- a request of npm or Cargo without a version, because it asks for a repository, an address or a folder. There
  `package-lock.json` still says what npm installs. Cargo's `workspace = true` is no such request: the `Cargo.toml` at the
  root has its version;
- a request that takes the package from another source than the lockfile's.

**Example.** `pyproject.toml` asks for `hatchling>=1.25` under `[build-system]`, and a tool of the shop brings
`hatchling 1.27.0` into `uv.lock`. The build does not use that copy. The request keeps a row of its own.

The lockfiles of a Git submodule belong to another project. Their releases are left out, as its requests are.

`scope` lists what the sites prove that a component is needed for.

| Value | What proves it |
|---|---|
| `runtime` | The dependencies of a manifest, or the group `prod` of a lockfile |
| `dev` | The development dependencies of a manifest, the group `dev` of a lockfile, or any group of `[dependency-groups]` or of Poetry but `main`. In `pubspec.lock` that group is of the direct packages of `dev_dependencies`, and does not exclude production |
| `build` | What the build asks for, such as `[build-dependencies]`, `[build-system]` or a project SDK of MSBuild |
| `optional` | An extra or an optional dependency |
| `unknown` | Beside the others: something selects the release without saying who needs it, so production can need it too |

A component has no `scope` when no site says what it is for. Neither the verdict nor the buckets depend on it: an advisory
on a development package is reported as the others are, with its `scope`. The sections are read in the manifests of npm,
Python, Cargo and Bundler. In .NET only a project SDK has one. A dependency marked as optional inside `[dependencies]`, `[tool.poetry.dependencies]` or
`peerDependencies` counts as `runtime`.

**Example.** `pdm.lock` puts `requests` in `default` and in `dev`. Its scope is `runtime` and `dev`: a flaw there is a
flaw in production. `pytest`, only in `dev`, never reaches the customers of the shop.

**Example.** `Till.csproj` starts with `<Project Sdk="Shop.Testing/4.0.2">`. The inventory has `Shop.Testing` with the
request 4.0.2 and the scope `build`: NuGet downloads it to build the project, and no code of the project uses it. The state
is `unsupported_ecosystem`, because no advisory source covers NuGet.

**Example.** The shop's test crate and the web service select two versions of `api` in `Cargo.lock`.
Both use the same release of `common`. Its advisory shows both production and development.
Only the test version uses `mock`, so that release shows development.

**Example.** The shop uses `api` and its tests ask for `api[debug]`. The debug extra requests
`storage[trace]`, which needs a logger. Both the logger and its dependencies show development in
the inventory and on advisories. An extra that no dependency requests contributes no group.

In `uv.lock`, Mercury links an explicit `extra` to the corresponding `optional-dependencies` of the selected
package. Each extra has a separate vertex so a use of the base package cannot activate it. Local workspace
members can supply extras without becoming public packages.

**Example.** The shop's service requests a logging library only on Windows. The tests request it on
every platform. With a Linux index, the advisory shows development and the evidence names the Linux
interpreter in Kiri. With a Windows target, the same advisory would show both uses.

The [Python index](../steps/05-link-calls.md) records the marker environment of the interpreter that
prepared each lock. The inventory follows matching paths in Mercury's recorded graph. The App shows
the target on the lock evidence. A conditional declaration remains visible without overriding those paths.
All releases remain eligible for the same advisory checks, even when no path applies. The target describes
the indexed environment. The production deployment and the test runner can use other interpreters.

**Example.** The shop's lock asks for a debug extra only on an ARM machine. A scan without an index
lists the release, but the extra cannot establish a group. If the machine type is missing from an
otherwise known target, a possible production path prevents a development-only claim.

Without a matching index, ordinary dependencies keep the groups declared across platforms. An extra
requires a path without unresolved markers. A broken optional branch affects a target only when a
root can reach it. Extras chosen solely by a command line remain unverified.

**Example.** The shop's Gemfile gets the group of a tool from an environment variable. Daodan leaves
its transitive dependencies without a scope unless another path establishes their use. RubyGems
releases still show as `unsupported_ecosystem` in the inventory.

A lockfile speaks for its own project: the folder where it stands with those below it, up to another lockfile or Python
environment, and in npm the workspace.

**Example.** `api/poetry.lock` holds `rich` in `dev`. The scripts in `tools/` have an environment of their own, no lockfile
and the same release of `rich`. The scope is `dev` and `unknown`: nothing says what the scripts need it for.

One Python environment can hold several projects. A lockfile speaks for all of it only when each of its manifests has a
lockfile in its folder or above.

**Example.** The shop has a `requirements.txt` at its root, and the tests in `e2e/` are a Poetry project whose lockfile
holds `requests` in `dev`. Kiri installs both in one environment. The scope of `requests` is `dev` and `unknown`:
`requirements.txt` can need it in production.

The four disjoint buckets in `coverage` sum to `total`.

| Bucket | Meaning |
|---|---|
| `checked` | A comparable release with a current advisory feed for its ecosystem |
| `uncertain` | An unresolved request or unreadable release in a supported ecosystem |
| `unsupported` | No advisory adapter, including unknown namespaces and toolchain requests |
| `incomplete` | A missing or degraded feed, an advisory the matcher could not compare or a package from another source |

**Example.** The npm lockfile holds `widget` 2.1.0, so it is `checked`. `gadget` stands only in a `package.json`, as
`^1.0`, so it is `uncertain`. A Maven library is `unsupported`. If you last downloaded the npm advisories two days ago,
`widget` becomes `incomplete`, even when an advisory names it.

`coverage.affected` counts components with at least one match, including matches from older data.
`coverage.malware` counts those with a malware advisory. The top-level `checked` remains the number
of release lookups, including lookups with incomplete coverage. A failed reader can hide components
entirely, so always read the gaps too. No catalog leaves the verdict unavailable. A current snapshot
still supplies inventory rows. A stale snapshot requires a new analysis.

### Packages from another source

A private package can have the name and the version of a public one, and an advisory speaks of the public one.

**Example.** An advisory says that `widget` 1.2 has a flaw, and the project uses `widget` 1.2 from its own fork, where
the flaw is fixed. A match by name and version alone would raise a false alarm, so the report says that the package
comes from another source and was not checked. It does not say that the package is safe.

The scanner takes the origin from step 4's `package_origins`. It looks in the file of each evidence site, in its folder
and in the folders above it, nearest first. In each place, the first of these that is there answers:

1. the origin of the package itself. For a `catalog:` request, the one that the entry of that catalog asks for. The
   nearest folder that holds a catalog says which manager reads it: `packageManager` comes before the lockfile. The
   entry is the nearest one that this manager has. Another manager's is read only when it has none;
2. the word of a lockfile that writes where its packages come from: the public registry gives every one it does not name
   (`==`). For a package that a lockfile holds without an address (`?`) the settings answer. Another lockfile of the
   folder answers for it only when it holds the package too, with its address. In an npm project one in a folder above
   never does;
3. the registry of the package's npm scope, then the one of every package (`*`), if it is not public. A public one only
   replaces the registries set above: a lockfile above can still name the package.

npm, PyPI and crates.io are the public registries, with the hosts in
[`package-managers.json`](../../../daodan/data/package-managers.json).

**Example.** The shop moved from PDM to uv and left `pdm.lock` behind. `pyproject.toml` names a private index for every
package. Both lockfiles hold `requests`: `pdm.lock` writes no address, and `uv.lock` takes it from PyPI. Daodan compares
it with the advisories of PyPI. A package that only `pdm.lock` holds has the private index, and is not compared.

An installed or a referenced package does not say which file selects it. For an installed Python package the files that
its environment installs decide. For the others the nearest folder where a file selects the package decides, then the
files of the same installation. When no file selects it, it is the dependency of another package, and what those files
say of any package holds. If one of the files stands under a lockfile that takes the package from the public registry,
it is public. Otherwise an origin that is not public wins.

Two npm projects in one repository do not answer for each other. The members of a workspace share one project, as the
package manager lists them (`workspace`). Where it lists none, the place of the installed packages says which project
installed them, and a folder with a lockfile is a project of its own even when nothing is installed. From the folders
above a project only the settings hold, and not when its own lockfile is of npm or Bun: Yarn reads them there, and pnpm
in the folder of its workspace, where each member can have its own lockfile. When the installed packages or an npm
lockfile show that a project does not have a package its code imports, the package is the one of the nearest project
above that has it, where Node finds it. If none of them has it, the code reaches it through a file of another project,
such as a linked folder, and the files of any project that select it decide. A list of installed packages that is not
complete does not show this.

The line of a pnpm or Yarn catalog asks for nothing by itself: the `package.json` files that take their version from it
ask for the package, and only they are among its sites. The catalog's own file is one too when its `overrides` take the
version. A file that the commands of the project show pip takes only as constraints asks for
nothing either
([example](../../reference/build-tools/pip.md#in-the-pipeline)). A package installed under another name comes from where
the request with that name takes it.

**Example.** The project uses pnpm, and its catalog takes `widget` from a fork. The folder `tools/` is a Bun project of
its own, with a `bun.lock` and a catalog that asks for `widget` 2.1.0. The `widget` of `tools/` is the public one, so it
is checked. The one of the other folders is the fork, so it is not.

With another origin the component has the state `unsupported_source` and the `origin`, without credentials or path.
It has no finding, candidate or support cycle, and each site is in `coverage_gaps`. The same release taken from the
public registry in another module is a separate component and is checked. Where nothing states an origin, the package
counts as public.

The rule prefers a gap to a wrong verdict, so it also withholds these:

- a package from a private mirror of the public registry, whose content nothing recorded can prove;
- every package that a pip run selects beside a second index or a local one (`--find-links`), when uv did not resolve
  the file: pip does not record which source answered. A file that two services include has the indexes of both, and one
  that includes a compiled file, or takes it as a constraint, has the indexes of the `.in` files it was compiled from;
- an installed Python package that no file declares, when a file of its environment sets another index and no lockfile
  answers for it;
- every release of a package name that one lockfile takes from two origins, such as a Git repository and crates.io. A
  crate of the project's own workspace is no origin, and a
  [published crate of the same name](../../reference/build-tools/cargo.md#in-the-pipeline) is checked;
- a public package installed under another name, when the same `package.json` takes the package's own name from another
  source;
- the packages of an npm project without a lockfile, or of a pnpm project, below a folder whose `.npmrc` sets a registry:
  nothing says that it is no member of that folder's workspace;
- the packages of a project on pnpm 10 whose `pnpm-workspace.yaml` sets `registry`, which that pnpm ignores;
- the packages of a pnpm project whose `pnpm-workspace.yaml` sets a public `registry` and a private `default` under
  `registries`: pnpm asks the first;
- a package that a requirements file asks without an index, when the uv or Poetry project of a folder above takes that
  name from another source and uv did not resolve the file.

**Example.** A `requirements.txt` adds the company's index for its own `widget` and also asks for the public `gadget`.
When uv can read both indexes, it says where each package comes from, and `gadget` is checked. When the company's index
refuses Daodan, the two cannot be told apart, and the report says that neither was checked.

A source that nothing records leaves its packages public. These are not recorded:

- an index or a registry set outside the project, in the user's or the system's configuration, or only by an
  environment variable, and one that a Dockerfile, a script or a pipeline gives on the command line;
- the registries of `.npmrc` when the container does not run, because npm reads them there, and a change inside
  `.npmrc` alone, until another file of the snapshot changes or a new analysis starts;
- the registries of `uv.toml`, `Pipfile`, `.yarnrc` and `bunfig.toml` where no text lockfile writes them;
- the package that a requirement gives only as a URL, when uv did not resolve the file, and an npm package that Git
  gives under another key, without an npm lockfile, or that a catalog asks only as `owner/repository`;
- the entry that a catalog takes from another one with YAML's merge key (`<<`);
- what a `package.yaml` or a `package.json5` asks for: pnpm accepts them in place of `package.json`, and Daodan does not
  read them;
- the index of a requirements file for what the project beside it requests, when one pip run installs both;
- the index of the `.in` file behind a compiled file that was moved to another folder afterwards: the header still names
  the place where it was, which is a gap when no file is there.

**Example.** The address of the company's index stands only in a developer's own pip configuration, not in the
project. Daodan takes the company's `widget` 1.2 for the public package of that name. It can then report a flaw that
the company has already fixed.

**Example.** Only `.npmrc` sends `@shop` to the company's registry, and `pnpm-lock.yaml` pins `@shop/badge` 2.1.0 without
an address. A [fast scan](../steps/04-find-modules.md#fast-scan) runs no container: it takes the package for a public one
and can show an alert on it. The full analysis asks npm in the container and says that the package was not checked.

A package of a pnpm registry that has a [`prefix`](https://pnpm.io/registries#prefix), or of the built-in `npmjs:` and
`gh:`, is compared with nothing. `pnpm-lock.yaml` keys it `badge@work:1.0.4`, and no reader resolves that key. The
request stays without a release, and no gap names the entry of the lockfile.

**Example.** The shop gives the prefix `work` to the company's registry and asks for `badge` as `work:^1.0.0`. pnpm
locks 1.0.4. The inventory lists `badge` as a request without a release, and 1.0.4 is nowhere in the report. The same
happens to a public package asked as `npmjs:^1.0.0`: its advisories are not looked for.

## How to read an alert

Version matching currently covers npm, PyPI and crates.io. A declaration from another ecosystem contributes
to `gaps.unsupported_ecosystem` even if a build module has yet to claim it. This makes coverage partial.
A zero finding count with partial coverage leaves those dependencies unverified.

**Example.** A project has npm packages and one Maven library, and the report has no alert. The state is `partial` and
`daodan security scan` exits with 2. Zero alerts means that nothing was found among the npm packages. It says nothing
about the Maven library.

A match describes a package name, ecosystem and selected version. Verify the origin where the project does not
state it, as with a registry set on the machine. Review the condition and the referenced code before concluding that a vulnerability is
reachable. A malicious dependency can have effects during installation. A matching version alone cannot
establish whether an incident occurred. Check the original advisory before choosing an upgrade.

**Example.** An advisory says that one function of `widget` 2.1.0 is unsafe, and the shop never calls that function.
Daodan reports the package all the same, because it compares names and versions, not calls. The alert says that the
release is affected, not that somebody can attack the shop.

| Evidence | Coverage |
| --- | --- |
| `resolved` | Python and Rust packages in Daodan's module resolutions, with directness, source path and platform markers where supplied |
| `installed` | Python distributions reported by the indexer and packages observed in Kiri’s restored Node tree, with their environment root |
| `referenced` | External package coordinates bound to a reference by a current indexer, with file and source. Uncertain references are excluded. |
| `tags` | The npm registry response at observation time. For a different target, `tags[].findings` gives its advisories separately. |
| `locked` | The releases of a lockfile, with the group that needs each one where the file says it. For npm 7 and later, the packages table in npm-shrinkwrap.json or package-lock.json, in that order until [npm 12](../../reference/build-tools/npm.md). For the [other lockfiles](../steps/03-recognize-stack.md#lockfiles), what Step 3 read. In npm, PyPI and crates.io a release of [another source](#packages-from-another-source) stays in the inventory with its origin. The project's own packages are skipped. `ignored_lock_entries` counts the entries that the reader gives and Daodan does not list, such as one of a Git repository without an exact version. A missing registry URL leaves origin unverified. |
| `releases` | Numeric support cycles for exact package URLs and exact three-part Node and Python toolchain declarations. A newer release need not be a security fix. |

**Example.** The `releases` row. The project asks for Node 18.20.4, whose support has ended. The report lists it among
the releases and not among the findings, because the end of support is not a vulnerability. A project that asks only
for `18` gets no such notice.

Suppose the only affected release is `lib-ciao@20.1.7` on npm.

| Evidence for that package | Outcome |
| --- | --- |
| Kiri installed `20.1.7` from `latest`, which now points to `20.1.8` | The installed copy matches. The new tag target leaves that finding in place. |
| Kiri installed `20.1.8` and `latest` now points to `20.1.7` | The tag target has a warning. The installed copy is unaffected by this advisory. |
| The lock selects `20.1.7` | `findings` contains the advisory and its evidence. |
| The lock selects `20.1.8` | This advisory does not match that resolution. |
| Only `^20.1.0` or `20.1.x` is declared | `unresolved` lists the possible match, including `20.1.7`. |
| The manifest alone pins `20.1.7` | A possible match until resolution or installation confirms it. |
| Only `^21` is declared | No overlap, resolution still missing. |
| A workspace member asks for `^20.1.0`, and an override of the root puts `20.1.8` in the lock at its place | The request is answered by `20.1.8`, also when its own range excludes it. |
| Only a tag, a URL or no version is available | An explicit gap. No version is guessed. |

**Example.** `web`, a member of the shop's workspace, asks for `color` 1, and the root overrides it with 2. The lockfile
holds 2.1. An advisory on `color` 1 is not reported, because nothing in the shop has that release. An override that leads
to no release answers no request: it proves what was wanted, not what was chosen.

**Example.** The root itself asks for `color` 1 and overrides it with 2. npm refuses such a rule and installs nothing. The
request stays in `unresolved`, with the gap `override_unresolved`. pnpm, Yarn and Bun accept the same rule.

An override answers only the requests that it changed. If `web` now asks for `color` 3 and the lockfile is older, the
release that the rule chose for another package does not answer it.

`unresolved[].candidates` gives one published matching version per advisory or the affected interval
that overlaps the request. An overlap alone proves neither that the registry published a matching build nor
that it was installed. Coverage stays partial and a scan with only these candidates returns 2.
`gaps` lists coverage limits. Coverage also depends on the project readers' gaps.

[The shared version module](../../../daodan/core/versions.py) takes an ecosystem and distinguishes selected
releases from requests. It uses PEP 440 and Poetry constraints for Python, SemVer ordering and the Python
port of node-semver for npm ranges. Cargo declarations use the shared SemVer subset with comma conjunction
and implicit caret semantics. A bare Cargo declaration and an exact Cargo resolution have different meanings.
Tags, private sources and unsupported dialects need the package manager's own resolution.

Use `versions.admits(ecosystem, request, release)` for a declaration. It returns `True`, `False` or `None`
when evidence is insufficient. Pass `dist_tags` only from the same package and run. For instance,
`versions.admits("npm", "latest", "20.1.7", dist_tags={"latest": "20.1.8"})` returns `False`.
That result describes the tag at the time of the check. It says nothing about security on its own.

Use `release_key` to group equivalent release identities across sources. Python's `1.9` and `1.9.0`
share one finding. Two SemVer builds can have equal precedence and distinct identities. `in_interval`
compares precedence, including the upper bound only for an inclusive interval. The security adapter
translates OSV events into these bounds. `tool_request` classifies mise inputs for Kiri and the indexers.

The events follow [the evaluation of the OSV schema](https://ossf.github.io/osv-schema/#evaluation), with one exception.
An event said twice counts once, and a range that one release opens and closes is empty. Events that contradict each
other leave the rest of that range unread, also where the schema still has an answer. A bound that is no version of its
ecosystem (`13.0` for npm) leaves all of it unread. Unless the rest of the advisory covers the release, that release has
the state `uncomparable_advisories` and is never called clean.

**Example.** The shop's server uses `rustls` 0.23.14. RUSTSEC-2024-0399 says `introduced 0.23.0`, `fixed 0.23.0`,
`introduced 0.23.13`, `fixed 0.23.18`. The first range is empty and the second covers 0.23.14, so Daodan shows the alert.
Release 0.23.34 has none. An advisory that says only `fixed 1.0.0` cannot be compared with any release, and the report
says so.

**Example.** The shop's reports run on `apache-airflow` 3.1.0. PYSEC-2024-265 opens one range and ends it twice, at
1.2.0 and at 1.2.1. The schema calls 3.1.0 clean. Daodan says that an advisory on that package could not be compared,
without its name.

### Installed versions and moving tags

**Example.** There is no lockfile, and `package.json` asks for `widget` `^2.1.0`. In the container npm installs 2.1.4,
the newest release that fits, while the server in production still runs 2.1.0 from last month. The report speaks of
2.1.4, because Daodan does not see the server.

During a full analysis Kiri restores Node dependencies using the project's manager and lockfiles.
The `npm-installed` reader uses npm's Arborist to read the actual package files, ignoring the hidden lockfile.
It follows direct and transitive dependencies per workspace. The module's `libraries` retain the request and
any direct npm lock selection. `installed_libraries` records versions, locations and observation times.
The stack includes Python packages when the matching index is current. The installed versions describe
that analysis environment. A production deployment may have different platform choices or build options.

For direct registry tags such as `latest`, `next` or `beta`, npm-package-arg identifies the request, including
aliases. Kiri asks for dist-tags only for a package with a recorded public npm tarball, through the existing
proxy. It shares a lookup between workspaces, with up to four concurrent requests. A missing reply keeps
the installed evidence and reports a gap. A tag that stands in a catalog is not looked up.

For a dependency that takes its range from a catalog (`catalog:` in pnpm, Yarn and Bun), which npm's parser refuses,
the package that stands in `node_modules` is the one the manager selected. When the catalog's entry asks for Git or an
archive, the package is listed with that source, which no public advisory describes. A package that the project asks of
Git or an archive directly is not listed, nor is what only it brings: the list is reported as incomplete. npm refuses
the whole tree when `overrides` in the root's `package.json` names a package that the root asks with `catalog:`: no
installed package is listed then, which is a gap. Local links, private registries and layouts without readable
`node_modules` such as Yarn Plug’n’Play can leave coverage incomplete too.

A new full analysis refreshes Node observations after 15 minutes. Fast scans, viewing a saved stack and
`security scan --watch` use the recorded evidence offline. The watcher can see new advisories between
analyses. Moving a tag alone cannot change a recorded installation. Registry-only warnings stay separate
from the scan exit code for affected versions.

### Toolchains

**Example.** `.nvmrc` asks for Node 20 and `package.json` asks for `>=22`. No release satisfies both, and Daodan does
not pick one of the two. It installs nothing for that project, and the gap says that Node 20 is incompatible with
`>=22`. Make the two files agree.

Kiri preparation uses the same comparisons for Node, Bun and Python toolchain requests. A narrower range
can constrain a series. A conflicting pin produces a toolchain gap. In the container, npm's semver and uv
select actual releases. When a named channel such as `lts/*` accompanies a range, mise resolves the
channel and the native resolver checks that release against the range. A mismatch stops that setup.
Scoped Node restores check the selected tools before installing dependencies or
running lifecycle scripts. A version advisory is informational and never edits a lockfile or upgrades a project.

Explicit OSV releases and affected intervals are combined. `fixed` records the boundary reported by that
source. Linked aliases are grouped per coordinate. `kev` gives the date CISA listed a CVE. `epss` is a daily
probability estimate, independent of evidence of exploitation in this project.

## Sources and reuse

Only GHSA, MAL, PYSEC and RUSTSEC records from the selected [OSV archives](https://google.github.io/osv.dev/data/)
enter the catalog. It also includes [CISA KEV](https://github.com/cisagov/kev-data),
[FIRST EPSS](https://www.first.org/epss/data) and version and support data from [endoflife.date](https://endoflife.date).
Source links and licensing notices travel with the signed manifest. Keep the
[notices](../../../daodan/security/NOTICE.txt) with redistributed data. MIT covers Daodan's code.
Customer deployments must separately respect each data source's terms. Preserve attribution for GHSA,
PYSEC and GitHub-derived RustSec entries, and the notices for OpenSSF and endoflife.date. Review the
[FIRST terms](https://www.first.org/about/policies/terms) for the intended EPSS use and redistribution
before offering a paid mirror. Enabling access controls alone grants no redistribution rights.

## Verification

Run the focused tests with `python -B -m pytest tests/test_security.py tests/test_security_sources.py tests/test_security_transport.py tests/test_versions.py tests/test_npm_installed.py -q`.
The live source and signed transfer test opts in: `DAODAN_SECURITY_LIVE=1 python -B -m pytest tests/test_security.py -k live -q`.
It only downloads public data and transfers the resulting feeds to a second cache over loopback.

For the live npm restore and tag check, run `DAODAN_NPM_LIVE=1 python -B -m pytest tests/test_npm_installed.py -q`.
It uses a synthetic manifest and disables lifecycle scripts.

To verify a restore inside the actual Kiri, start a [real proof](../../development.md#real-proofs) with
`tests=tests/test_codebase_map_container_runner.py -k "npm-installed or kiri_resolves_a_node_channel"`
([last run](https://github.com/acaprino/daodan/actions/runs/51945946469), 26 December 2026: both pass).
The channel test records any one-analysis network decisions. The differential test in
`tests/test_versions.py` compares 394 npm requests with 384 releases using the semver in the pinned npm.
