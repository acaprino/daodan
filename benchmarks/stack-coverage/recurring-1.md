# D03.2f · First five recurring technologies

## Decision rule before measurement

Use the [pinned projects](matrix.json) and the [same sites](recurring-1-cases.json)
with the shipped .23 scanner on `426870159` and its replacement. Require a missing
declaration in at least two independent projects and a nearby negative. Score
each file only if admitted and scanned. Check the exact value for npm and the
Python registry, and the package operand's line for Dockerfile installations.
The source line in a manifest is a locator for review. The npm and TOML readers
provide file evidence. Keep fast module assignments separate from file results.

| Technology | Positive evidence | Insufficient alone |
| --- | --- | --- |
| [Sass](https://sass-lang.com/install/) | npm dependency on the Sass compiler | A .scss file or sass-parser |
| [PostCSS](https://github.com/postcss/postcss) | npm dependency on postcss | CSS syntax or a plugin |
| [Radix UI](https://www.radix-ui.com/primitives/docs/overview/introduction) | The specific published primitives, even next to an already recognized label | Icons or unrelated scoped names |
| [PyPI](https://docs.astral.sh/uv/concepts/indexes/) | A package in a paired uv.lock records the official PyPI simple index | A Python manifest, another index or an artifact URL |
| [FFmpeg](https://ffmpeg.org/ffmpeg.html) | Explicit installation of the ffmpeg package in a Dockerfile for [Alpine](https://pkgs.alpinelinux.org/packages?name=ffmpeg) or [Debian](https://packages.debian.org/bookworm/ffmpeg) | A wrapper, ffprobe, an image name or a command printed as text |

Keep all existing package facts. A locked registry records a source selected
at resolution time. An install instruction records a build requirement.
Neither establishes a connection, an installed version or an observed execution.
Use static discovery only. Never run a project command.

## Results on 21 December 2026

The .23 archive reported 2 of 16 expected sites across nine projects.
All the selected files reached the scanner. Ten sites had no sign for their
technology. Four lacked the expected Radix package among other matching
packages. All ten negative controls stayed negative. The two retained label
sites count as positives in both runs.

| Technology | Positive projects | .23 | .24 | Recovered evidence |
| --- | --- | ---: | ---: | --- |
| Sass | Owncast, Gin Vue Admin | 0/2 | 2/2 | Compiler dependency in both web manifests |
| PostCSS | Owncast, ConvertX | 0/2 | 2/2 | Processor dependency in each manifest |
| Radix UI | Beszel, Bootzooka | 2/6 | 6/6 | Dropdown menu and tooltip in both applications |
| PyPI | Elia, python-semver | 0/2 | 2/2 | Registry in both uv locks |
| FFmpeg | Owncast, MediaMTX, ConvertX, Whisper-WebUI | 0/4 | 4/4 | Two Alpine and two Debian package requests |

The [paired scans](recurring-1.json) found 16 of 16 sites with .24.
All ten negative controls stayed negative. Both scans kept the same 4,200
files and 816 package declarations, including duplicates. No project lost a
technology. Eight reports still flag `.github` as outside the file snapshot.
Three still report 21 files with unreadable host values in total.

The fast map groups these projects at the root and shows one source per
technology per module. For Radix UI the first recognized dependency moved
from line 27 to 22 in Beszel and from 27 to 26 in Bootzooka. PyPI appears as
a service in Elia and python-semver. FFmpeg appears as a required tool.
This comparison does not measure attribution under native build models.

## What the evidence means

The [before run](https://github.com/acaprino/daodan/actions/runs/50857393579/job/156969851369)
failed all four new scanner tests and passed the previous 3,405. The tests cover
both CSS tools together. Per-package checks on real manifests distinguish a
missing primitive from a missing library. An existing match for
`@radix-ui/react-label` cannot satisfy the tooltip check.

- Use the existing npm reader, including its registry alias handling and
  exclusion of local names. The [Sass](https://www.npmjs.com/package/sass)
  and [PostCSS](https://www.npmjs.com/package/postcss) packages match exactly.
  The published [radix-ui 1.9.1](https://registry.npmjs.org/radix-ui/1.9.1)
  archive provides 35 public React primitive packages in `dist/index.d.ts`.
  Keep the existing context and umbrella matches. The package scope also
  contains internal helpers and icons. All three npm sources are MIT licensed.
- Read `package.source.registry` with the existing TOML reader for a v1
  `uv.lock` beside a readable `pyproject.toml`, within the 2 MB source limit.
  Accept the literal HTTPS simple index with or without its trailing slash.
  Emit only `pypi.org`. A private source or an artifact URL supplies no
  PyPI sign. Other installers, publishing workflows and implicit defaults
  remain unmeasured. No project, credentials or command arguments are sent out.
- Read shell-form Dockerfile RUN instructions and supported GitHub Actions
  run steps with the same Bash syntax tree as pip. Check a literal ffmpeg
  operand in `apk add` or `apt-get install`. Node's argument parser accepts
  only the documented boolean switches in the rule. Unknown flags, wrappers
  and dynamic arguments are outside this check. A name after `--virtual`
  can refer to an Alpine package group. It cannot prove the program is required.

The existing long-input [setup.py test](../../stack-analyzer/src/rules/spec/hostile.test.ts)
exceeded five seconds in [two](https://github.com/acaprino/daodan/actions/runs/50858362178/job/156973293468)
[runs](https://github.com/acaprino/daodan/actions/runs/50859011046/job/156975561573).
The reader only accepts calls whose callee ends in the literal name `setup`.
It now skips that parse when the name is absent. The limit and input are
unchanged. Files containing that name still go through Lezer for proof.

## Dependencies and security

The npm and PyPI inventories still own package names, aliases, constraints
and manifest sites. Step 9 uses the existing PURL mapping, npm semver and
PEP 440 adapters and licensed OSV sources. Neither a PyPI service sign nor
an FFmpeg installer command creates a package version. Distribution identity,
resolved version and advisory matching for Debian and Alpine remain
[open](../../docs/plans/copertura-dipendenze.md). No new advisory feed,
runtime launcher or App control is introduced.

The [credential review](../secret-detection/stack-review.json) treats both CSS
tools, Radix UI and FFmpeg as consumers. Two [synthetic cases](../secret-detection/stack_fixtures.py)
exercise the existing PyPI upload token rule in `TWINE_PASSWORD` and `.pypirc`.
The token shape comes from the existing provider fixture in
[`secret_formats.py`](../../tests/secret_formats.py).

## Shipped scanner

Specfy v1.27.6 and HEAD resolved to `14b97f27855679ec02bfae28ed8aa2af03704547`
on 21 December 2026. The [producer](https://github.com/acaprino/daodan/actions/runs/50859671839/job/156977855982)
passed 3,417 tests and verified the packed CLI. It stopped at the previous
launcher version after uploading artifact 17463587870. Commit `a1aa2824e`
ships that exact archive with its verified SHA-256 and matching launcher.
Only Stack Analyzer changes version.

The registry gains Sass, PostCSS and PyPI, with three marks from Simple
Icons. FFmpeg keeps its CNCF identity and mark. Radix UI keeps its original
ID and partial support. The catalog grows from 2,690 to 2,693 entries and
the number with rules grows from 1,343 to 1,347. No ID was removed.
Regenerate with the [registry and pipeline commands](../../docs/reference/service-registry.md#refreshing-the-registry).

## Reproduce

Use the case list from `40d04c203` throughout. Run the first command on that
commit, the second on the .24 archive commit recorded in [the comparison](recurring-1.json)
and the last on the reporting commit. Keep both work directories outside Git.
The recorded run reused the same file snapshots for the second fast scan.
Fresh inventories at the same project commits are also suitable.

```sh
export DAODAN_CONTAINER=off
cases=benchmarks/stack-coverage/recurring-1-cases.json
python -I -B benchmarks/stack-coverage/module_scan.py --cases "$cases" \
  --work /tmp/recurring-before --out /tmp/recurring-before.json
python -I -B benchmarks/stack-coverage/module_scan.py --cases "$cases" \
  --work /tmp/recurring-after --out /tmp/recurring-after.json
python -I -B benchmarks/stack-coverage/module_tools.py /tmp/recurring-before.json \
  /tmp/recurring-after.json --cases "$cases" \
  --snapshots /tmp/recurring-before/snapshots /tmp/recurring-after/snapshots
```

Revert scanner rules, tests, package versions, CLI archive and launcher pins
together with the registry inputs, generated catalog, marks, pipeline data
and credential review.
