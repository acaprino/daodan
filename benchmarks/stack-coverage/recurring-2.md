# D03.2f · Second group of recurring technologies

## Decision rule before measurement

Use the [same sites](recurring-2-cases.json) at the [pinned revisions](matrix.json).
Measure the shipped .24 scanner before any changes. Count a result only when
the file reached the scanner and the declaration has the expected value in
that file. Keep the module shown by fast discovery separate from recognition.
Require a reproducible miss in two independent projects before changing a rule.

| Technology | Positive evidence | Insufficient alone |
| --- | --- | --- |
| [jsdom](https://github.com/jsdom/jsdom) | Direct npm dependency on jsdom | Jest environment name or jest-environment-jsdom |
| [CocoaPods](https://guides.cocoapods.org/using/using-cocoapods.html) | Podfile.lock with a COCOAPODS version and a Podfile alongside it | An iOS app property list |
| [Uvicorn](https://www.uvicorn.org/installation/) | Python dependency including optional groups and the standard extra | Import of a FastAPI middleware |
| [Google Fonts](https://developers.google.com/fonts/docs/css2) | HTML stylesheet link to the Google Fonts CSS API with a family | Local fonts.css or a preconnect hint |
| [reqwest](https://docs.rs/reqwest/latest/reqwest/) | A Cargo dependency, directly or inherited by a member from its workspace | A different HTTP client such as gloo-net |

Neither mobile project needs a literal Ruby `pod` call. Both record the
resolver directly in the lockfile. Do not execute a Podfile. Check the
HTML stylesheet independently from the preconnect links in Codex Monitor.
The source is a declaration. Runtime requests, installed versions and
native module assignments require separate observations.

## Extension before testing two more pages

The eight-project run at `03b460dee` classified Codex Monitor's page as
documentation. Keep it in the report. LLDAP was the only eligible page
in that sample. Apply the same rule to the application pages in Litestar
Fullstack and SvelteKit RealWorld, which link to the current and previous
versions of the [CSS API](https://developers.google.com/fonts/docs/getting_started).
The latter uses a scheme-relative URL. Score the original and additional
projects separately.

## What .24 missed on 21 December 2026

The original eight projects had eight eligible declarations, two lockfiles
outside the inventory and one excluded page. The two additional projects
supplied two more eligible declarations. All eight original projects gave
the same observations on the repeat at `00760c7aa`.

| Technology | Eligible matches | Evidence |
| --- | ---: | --- |
| jsdom | 0/3 | Bootzooka, Memos and Codex Monitor declare the npm package. |
| Uvicorn | 0/2 | Glances declares an optional Python dependency. NiceGUI FastAPI Template specifies the standard extra. |
| reqwest | 0/2 | Codex Monitor declares the crate. LLDAP's server inherits it from the workspace. |
| Google Fonts | 0/3 | LLDAP and Litestar use CSS2. SvelteKit RealWorld links to the older CSS endpoint. |
| CocoaPods | Outside inventory | The Jellyfin iOS and Flutter Wonderous iOS lockfiles were missing at step 1. |

For the first three rows the package inventory already recorded the seven
declarations at their manifest paths. The technology labels were absent.
The three stylesheet links supply no evidence of an actual network request.
The additional Codex Monitor page is listed but marked as documentation.
All five negative controls were correct.

## Scope of the inventory change

The [CocoaPods guide](https://guides.cocoapods.org/using/using-cocoapods.html)
describes the manifest and lockfile. The format register omitted both names.
Use the existing file-level manifest list and Linguist 9.7.0 metadata. The
[regression test](../../tests/test_findings_perimeter.py) includes an unrelated
lockfile and a vendored pair. It also checks that reading a Podfile never
evaluates its Ruby source. This leaves the D04.8 decision on build units open.

The npm, PyPI and crates.io inventories keep their existing version and advisory
paths. A RubyGems declaration of the CocoaPods tool in Jellyfin's Gemfile
cannot identify resolved pods. Their [security coverage](../../docs/plans/copertura-dipendenze.md)
remains open. File admission alone adds no runtime launcher or App controls.

The [inventory comparison](recurring-2-inventory.json) keeps .24 fixed.
Files rose from 4,376 to 4,383. Jellyfin iOS gained the pair in `ios`,
Flutter Wonderous gained pairs in `ios` and `macos`, and Codex Monitor gained
a single Podfile under `src-tauri/gen/apple`. The latter lacks the lock.
All 1,257 package declarations stayed the same. With both scored iOS
lockfiles available, .24 still missed all 12 applicable declarations.
The [initial inventory test](https://github.com/acaprino/daodan/actions/runs/50867227567/job/157004385114)
also reproduced the loss of all four named files.

## What .25 changed

The [scanner comparison](recurring-2.json) holds all 4,383 files and 1,257 package
declarations fixed. No previously recognized technology disappeared. The eight
original projects went from 0/10 to 10/10 after file admission, and the two
additional pages went from 0/2 to 2/2. All five negative controls remained
correct. The documentation page stayed excluded.

| Technology | .24 → .25 | Expected module present in fast scan | Expected module missing from fast scan |
| --- | --- | --- | --- |
| jsdom | 0/3 → 3/3 | Memos `web`, Codex Monitor root | Bootzooka `ui` |
| CocoaPods | 0/2 → 2/2 | — | Jellyfin iOS and Flutter Wonderous `ios` |
| Uvicorn | 0/2 → 2/2 | Glances and NiceGUI FastAPI Template roots | — |
| Google Fonts | 0/3 → 3/3 | SvelteKit RealWorld root | LLDAP `app`, Litestar Fullstack `src/js/web` |
| reqwest | 0/2 → 2/2 | — | Codex Monitor `src-tauri`, LLDAP `server` |

Five declarations reach a module at the expected path. Seven appear at the
project root while the expected submodule is absent from fast discovery.
Their ownership remains open. The table uses `rows[].assignment` in the
last scan for the twelve eligible sites. A fast module shows one source per
technology. Glances shows `all-requirements.txt`, LLDAP shows the migration
tool's Cargo manifest for reqwest, and Flutter Wonderous shows the iOS lock.
The scanner also sees Uvicorn in Glances' pyproject, reqwest on LLDAP's
server and a second CocoaPods lock on macOS. An additional jsdom declaration
in Litestar falls outside the fixed cases. Google Fonts lines 34, 9 and 15
match the three expected stylesheet links. No project code or native build
model ran. The same six unreadable host values and eight reports of evidence
outside the snapshot remain in both scans.

## Sources and security

The existing readers use package identities from [npm](https://registry.npmjs.org/jsdom/27.0.1)
(jsdom, MIT), [PyPI](https://pypi.org/pypi/uvicorn/0.38.0/json) (Uvicorn, BSD-3-Clause)
and [crates.io](https://crates.io/api/v1/crates/reqwest/0.12.24) (reqwest, MIT or Apache-2.0).
[CocoaPods](https://rubygems.org/gems/cocoapods) (MIT) records the version
in a [top-level YAML field](https://github.com/CocoaPods/Core/blob/1.16.2/lib/cocoapods-core/lockfile.rb#L195).
The reader uses the existing YAML parser on that file. The CLI could execute Ruby.
The Google Fonts rule uses the existing HTML tree and URL parser. It retains
the host and source location and discards URL parameters. No new dependencies.

In the [credential review](../secret-detection/stack-review.json), jsdom,
Uvicorn and reqwest consume other services. Google Fonts CSS is public.
The [Developer API](https://developers.google.com/fonts/docs/developer_api)
is a different integration. CocoaPods Trunk remains pending. Its
[client](https://github.com/CocoaPods/cocoapods-trunk/blob/master/lib/pod/command/trunk.rb#L132-L133)
reads a token from the environment or netrc without specifying a token format.

## Shipped scanner

On 21 December 2026 both Specfy v1.27.6 and HEAD resolved to
`14b97f27855679ec02bfae28ed8aa2af03704547`. The [producer](https://github.com/acaprino/daodan/actions/runs/50868801725/job/157009916417)
passed 3,432 tests and verified the packed CLI. It stopped on the .24 launcher
after uploading artifact 17466987718. Commit `ba416a2d3` pins the verified
archive from that job. Only Stack Analyzer changes version.

The registry gains five IDs and keeps every prior entry unchanged. It has
2,698 entries, 1,352 with rules. Simple Icons 16.37.0 (CC0) supplies the
CocoaPods and Google Fonts marks. The two libraries jsdom and reqwest have
partial support. The other three IDs describe two tools and a service.
Regenerate with the [registry and pipeline commands](../../docs/reference/service-registry.md#refreshing-the-registry).

## Reproduce

Use the case list at `00760c7aa` for all three fast scans. Run the first
command block once per row at the indicated Daodan commit with `stage` set
to the directory name. Use clean project checkouts at the recorded revisions.
The recorded third run reused the second inventory. Fresh inventories at
the same commits are also suitable.

| Directory | Daodan commit | Inputs |
| --- | --- | --- |
| original | `00760c7aa` | .24 with the original inventory |
| inventory | `d5d55cbe7` | .24 including CocoaPods files |
| scanner | `ba416a2d3` | .25 on the same files |

```sh
export DAODAN_CONTAINER=off
cases=benchmarks/stack-coverage/recurring-2-cases.json
python -I -B benchmarks/stack-coverage/module_scan.py --cases "$cases" \
  --work "/tmp/$stage" --out "/tmp/$stage.json"
```

Compare the adjacent stages on the reporting commit.

```sh
python -I -B benchmarks/stack-coverage/module_tools.py /tmp/original.json \
  /tmp/inventory.json --cases "$cases" --snapshots /tmp/original/snapshots /tmp/inventory/snapshots
python -I -B benchmarks/stack-coverage/module_tools.py /tmp/inventory.json \
  /tmp/scanner.json --cases "$cases" --snapshots /tmp/inventory/snapshots /tmp/scanner/snapshots
```

For rollback, revert the format entries, scanner rules, tests, package versions,
archive and launcher pins together with the registry additions, generated
catalog, marks, pipeline data and credential review.
