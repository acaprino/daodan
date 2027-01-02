# What the Node lockfiles add before installation

Compare Daodan's static Node reader with OSV-Scanner v2.8.1 on the same five
project-model fixtures. Keep the two npm files as controls. Count distinct
external name and version pairs per fixture. Report local workspace entries
separately. A useful addition must recover an exact selection still missing in
Daodan without presenting a workspace as a registry release. Check the recorded
Renovate answers before proposing another reader.

**Example.** A workspace asks for TypeScript through a shared pnpm catalog.
The catalog declares `^5.6.2`, and the lock selects `5.6.3`. Both facts can be
true even when the project has never been installed.

Independently, give both matchers the same exact coordinates and synthetic
OSV records for npm, PyPI and crates.io. Compare advisory IDs per coordinate
before alias grouping. Separate ordinary version boundaries from edge cases.
An absent package or a failed read is not a negative result. Do not query
public advisory services, restore dependencies or run any project code.

## Results on Daodan 271432078

[Raw results](results.json) · [Reader](../../../daodan/core/premap/npm_lock.py) ·
[Direct lookup](../../../daodan/core/preparation/node.py) ·
[OSV-Scalibr pnpm reader](https://github.com/google/osv-scalibr/blob/49ec7913b240/extractor/filesystem/language/javascript/pnpmlock/pnpmlock.go#L260-L338)

The static measurement passes the `npm-files` reader's facts to `scan.report`.
It excludes installation, indexers and container commands. Renovate columns use the
repository's [previously recorded answers](../../../tests/fixtures/benchmarks/project-model/results/premap-runs).
The reader can identify a name and a requested range without verifying a release.
The counts below refer to exact external selections. A pair counts again in another project.

| Fixture | Static Daodan | OSV-Scanner | Extra pairs already in Renovate |
| --- | ---: | ---: | ---: |
| npm single | 2 | 2 | 0 |
| npm workspaces | 3 | 3 | 0 |
| pnpm workspace | 0 | 3 | 3 |
| Yarn Berry | 0 | 2 | 2 |
| Bun | 0 | 2 | 0 |

Four OSV rows had the names of the fixtures' local workspaces. The two npm entries
carried `source=LOCAL`, while the two Yarn entries had version `0.0.0-use.local`.
Exclude these known members when counting external pairs. Name alone is insufficient
for deciding origin in a general repository.

### Larger examples

| Input | Direct sites with a Renovate lock value | Distinct direct pairs from Daodan's `locked_direct` | OSV inventory |
| --- | ---: | ---: | ---: |
| Memos web | 54/54 | 54 | 314 npm pairs |
| Hoppscotch root lock | 532/541 | 289 | 2,678 npm pairs and 2 Git entries |
| FastAPI template Bun | 0/54 | Outside this helper's scope | 592 pairs including 2 workspace references |

The benchmark called `locked_direct` separately with manifest sites in the recordings.
All the pairs it returned also appear in OSV. Hoppscotch has two more locks in nested
projects. The table excludes their ten sites. Counts of sites include repeated use of
one version. A missing Renovate value does not establish a missing package.

On Memos the static reader reported all 54 direct names, with zero checked releases.
OSV returned 260 pairs beyond the 54 direct ones, 127 of those marked development-only.
For example, the [manifest](https://github.com/usememos/memos/blob/509e41bd1a1b2882404ad804ce2f2954cfad236a/web/package.json#L27)
requests React Query. Its [snapshot](https://github.com/usememos/memos/blob/509e41bd1a1b2882404ad804ce2f2954cfad236a/web/pnpm-lock.yaml#L2226-L2229)
brings in Query Core. A lock entry can also be optional, platform-specific or unused.
No count here measures packages installed in production or vulnerabilities.

**Example.** In Hoppscotch, the [agent](https://github.com/hoppscotch/hoppscotch/blob/55908a76a1d0555c9bbb5d74244c14173df95b06/packages/hoppscotch-agent/package.json#L24)
requests Axios 1.19.0. A [root override](https://github.com/hoppscotch/hoppscotch/blob/55908a76a1d0555c9bbb5d74244c14173df95b06/package.json#L45)
raises that version to the 1.20.0 recorded in the [lockfile](https://github.com/hoppscotch/hoppscotch/blob/55908a76a1d0555c9bbb5d74244c14173df95b06/pnpm-lock.yaml#L129-L131).

For pnpm lockfile format 9, Scalibr lists `packages` and follows `snapshots` from the
`importers` development and production roots separately to classify dev-only
packages. It accounts for peer variants before merging the results. Daodan can
reuse its existing direct lookup first. For transitive evidence, evaluate
[pnpm list --lockfile-only](https://pnpm.io/10.x/cli/list#--lockfile-only)
where supported, retaining each importer, source, group and link. This command
was not part of this run. Keep workspace and private origins separate when
using another extractor. Record lock selections separately from installed versions.

### Same catalog, same coordinates

Both tools agreed on 24 ordinary cases across npm, PyPI and crates.io,
including the introduction, first fixed release, last affected release and explicit
version lists. Two additional cases diverged. With `introduced: 0` and `limit: 2.0.0`
OSV-Scanner reported npm 2.0.0 and Daodan excluded it. With only `1.9` listed,
Daodan matched PyPI 1.9.0 and OSV-Scanner did not. These hand-picked cases do
not estimate accuracy or the frequency of differences in public advisories.

## Repeat

Use the [Linux amd64 release](https://github.com/google/osv-scanner/releases/tag/v2.8.1),
Python 3.12 with the project's core requirements, pytest and keyring, and the
cached parsing grammars. The script checks the binary's digest and uses only
an isolated synthetic OSV cache. Run from the repository root in an approved
test environment.

```sh
PYTHONPATH=.:tests python -B benchmarks/dependency-check/lockfiles/compare.py /path/to/osv-scanner /path/to/samples
```

Omit the last argument to reproduce the five fixtures and the matching comparison
alone. To reproduce the larger examples, place only these unmodified files in
the indicated subdirectories. The script verifies their digests.

| Directory | Files |
| --- | --- |
| `memos` | [package.json](https://github.com/usememos/memos/blob/509e41bd1a1b2882404ad804ce2f2954cfad236a/web/package.json) and [pnpm-lock.yaml](https://github.com/usememos/memos/blob/509e41bd1a1b2882404ad804ce2f2954cfad236a/web/pnpm-lock.yaml) |
| `hoppscotch` | [pnpm-lock.yaml](https://github.com/hoppscotch/hoppscotch/blob/55908a76a1d0555c9bbb5d74244c14173df95b06/pnpm-lock.yaml) |
| `full-stack-fastapi` | [bun.lock](https://github.com/fastapi/full-stack-fastapi-template/blob/aabb90126964a164e02aff39e7c385bb0598236d/bun.lock) |

## Mercury inventory on 31 December 2026

**Example.** A patched dependency in Memos has a version in the lockfile. Mercury records that selection
and its patch origin. The public catalog comparison excludes that release.

[The new comparison](mercury_compare.py) passes the original files through the verified Mercury package,
the npm file reader, the pre-map and the security report. It uses no Renovate report. It compares sets of
name/version pairs with OSV-Scanner 2.8.1 using synthetic offline advisories. The [results](mercury-results.json)
include both directions of the difference and were written again on 2 January 2027 with Mercury `.44`. Counts do not measure vulnerabilities in these projects.

| Input | Daodan locked npm pairs | OSV npm pairs | Checked locally | Difference |
| --- | ---: | ---: | ---: | --- |
| Five fixtures above | 12 | 16 | 12 | OSV lists four local workspace members. All 12 external pairs match. The previous static reader supplied 5 |
| Memos | 314 | 314 | 313 | All 54 direct edges and 139 development-only pairs retained. The development sets match. One patch |
| Hoppscotch | 2,678 | 2,678 | 2,678 | All 1,196 development-only pairs match. OSV separately identifies two Git dependencies. Mercury retains their graph edges and reports a coverage gap |
| Full Stack FastAPI | 590 | 592 | 590 | OSV also returns the local workspaces `emails` and `frontend` |

Direct edges count importer links, including links through Git vertices. A link can have a manifest site
only if the sample includes the corresponding manifest. Peer variants stay separate for reachability.
For Yarn and Bun the comparison counts locked pairs whose only reported scope is development.
In Full Stack FastAPI the 54 Bun roots lead to 168 development-only pairs. They were 238 until Mercury `.43`, which left out
the peers of a production package. `bun install --production` of 1.4.5 and 1.5.0 installs such a package, even when the
root asks for it only for development. In the Bun fixture
TypeScript is a development dependency. OSV-Scanner labels neither sample for development,
so this comparison measures additional classifications. It cannot verify them independently.
The [scope tests](../../../tests/test_mercury.py) check known paths, shared releases and cycles.

**2 January 2027, Mercury `1.27.6-daodan.43`, OSV-Scanner 2.8.1.** The same eight inputs give the same counts: 3,594
pairs in Daodan, 3,600 in OSV-Scanner, 3,593 checked. The six pairs that only OSV-Scanner lists are workspaces of the
projects. The one that is not checked is the patched package. The two Git packages stay outside npm in both.
OSV-Scanner 2.8.1 selects OSV-Scalibr `49ec7913b240`, and Mercury compiles `51620443f66a`. Their 194 folders of file
readers are the same, so a difference between the two programs does not come from the revision.

Use the same binary and files as in [Repeat](#repeat), plus Daodan's pinned Node release and bundled archive.

```sh
PYTHONPATH=.:tests python -B benchmarks/dependency-check/lockfiles/mercury_compare.py /path/to/osv-scanner /path/to/samples
```
