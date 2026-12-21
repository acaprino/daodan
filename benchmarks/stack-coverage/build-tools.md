# D03.2d · Build tools in the static scan

## Decision rule before measurement

Use the source revisions in [matrix.json](matrix.json) and the bundled scanner on
`6cd8b0e2a` (1.27.6-daodan.22). Require two independent projects for the same
missing declaration and a nearby negative before changing recognition. Read
only tracked files. Run the same fast scan again with the shipped replacement.
No project commands or native models. Keep any unsupported form explicit.

| Tool | Positive evidence | Insufficient alone |
| --- | --- | --- |
| [pip](https://pip.pypa.io/en/stable/cli/pip_install/) | Explicit pip install command with a requirements input | A requirements file, text shown by echo, or uv pip |
| [Xcode](https://developer.apple.com/documentation/xcode/updating-your-xcode-project-configuration-file-format) | project.pbxproj directly inside a .xcodeproj bundle | Swift source or a loose project.pbxproj |
| [Nix](https://nix.dev/manual/nix/stable/command-ref/new-cli/nix3-flake.html) | flake.nix with flake inputs and outputs | A mention or an unrelated Nix expression |
| [SwiftPM](https://docs.swift.org/package-manager/PackageDescription/PackageDescription.html) | Package.swift with the tools directive and PackageDescription import | A SwiftUI import |
| [MSBuild](https://learn.microsoft.com/en-us/visualstudio/msbuild/project-element-msbuild) | XML Project root in a managed or Visual C++ project | Source code, an unrelated XML root or a solution alone |

Score only declared signs at the expected file and check the line when known.
Keep an absent input or failed scanner separate from a successful negative.
Read module recipients separately. An absent native model cannot confirm ownership.
Tool identity alone proves neither successful compilation nor a package version.

## Results on 21 December 2026

The [comparison](build-tools.json) records 23 checks on 12 pinned projects.
All 13 selected declarations were absent from the .22 evidence at the requested sites.
Nine reached the reader. Four were missing from its input. The .23 archive
reports all 13. Both versions pass all ten negative controls.

| Tool | Change | Positive sites found in .23 | Projects with positive sites | Correct negatives in .23 |
| --- | --- | ---: | --- | ---: |
| pip | Extend command evidence | 4/4 | Microblog, Voting App, Healthchecks, Bottom | 3/3 |
| Xcode | Admit project files and add a rule | 2/2 | Ionic Conference, IceCubesApp | 3/3 |
| Nix | Admit Nix files and add a rule | 2/2 | jjui, Yazi | 1/1 |
| SwiftPM | Add a rule to the manifest reader | 3/3 | Ionic Conference, GeoLibre, IceCubesApp | 1/1 |
| MSBuild | Add a rule to the XML reader | 2/2 | EarTrumpet, zlib | 2/2 |

Across these snapshots, the inventory grew from 8,951 to 8,968 files.
No previously listed file or recognized technology disappeared. Comparing the
package records as multisets per project gave 1,468 unchanged records, zero
additions and zero removals. GeoLibre's fast scan reports SwiftPM separately
for both `tauri-plugin-dialog` and `tauri-plugin-geolocation` under `vendor/`.
Only the first plugin is in the positive count.

## What changed at the inventory boundary

The original inventory missed `.nix` and `.pbxproj`. A [regression test](https://github.com/acaprino/daodan/actions/runs/50843992102/job/156923263447)
reproduces the omission under a normal root and under `vendor/`. Step 1 now
accepts both as file-level documents without inventing code symbols.
Comparing the original and revised inventories gave these counts.

| Checkout | Original | Revised | Added | Removed |
| --- | ---: | ---: | --- | ---: |
| jjui | 355 | 366 | 11 Nix files | 0 |
| Yazi | 1,534 | 1,538 | 4 Nix files | 0 |
| Ionic Conference | 143 | 144 | 1 Xcode project | 0 |
| IceCubesApp | 555 | 556 | 1 Xcode project | 0 |

## Scope and dependencies

Specfy v1.27.6 and HEAD both resolved to `14b97f27855679ec02bfae28ed8aa2af03704547`
on 21 December 2026. All five changes use the Daodan branch. The existing
tree-sitter loader also loads the MIT-licensed Bash 0.26.8 and Nix 0.26.4
grammars from the pinned Lumis packages. Neither grammar evaluates a project.

- Dockerfile RUN shell commands and GitHub Actions run steps use the same
  shell grammar. Record only the pip command identity and location.
  Keep the existing distribution match. No inference from requirements alone.
  Exec-form RUN, heredocs, folded workflow scalars and shell wrappers remain outside this check.
- SwiftPM uses a tools directive and an import in the Swift syntax tree.
  The manifest in GeoLibre's vendored plugin is one of the positives.
  MSBuild uses the existing XML reader with the project namespace check.
  A Visual C++ file alone contributes no NuGet dependency.
- Xcode evidence belongs to the bundle path itself. It has no declaration line.
  Nix recognition covers literal outer flake bindings. It does not evaluate outputs.
  The negative in Yazi is an icon name in a theme, unrelated to a flake.

Step 9 still consumes the existing PyPI, NuGet and SwiftPM declarations with
their names, constraints and manifest sites. Only PyPI among the three has a
PURL mapping, a PEP 440 adapter and enabled OSV coverage under the existing
license policy. No package is introduced by a tool sign. NuGet and SwiftPM
retain their unsupported version and advisory status. Nix derivations and
Apple package resolution remain [open](../../docs/plans/copertura-dipendenze.md).
No new package registry, advisory feed, App control or build capability.

The [credential review](../secret-detection/stack-review.json) includes the four new identities.
MSBuild and Xcode are build consumers. SwiftPM can read
[registry credentials](https://docs.swift.org/swiftpm/documentation/packagemanagerdocs/packageregistryusage/)
and Nix supports [access-tokens](https://nix.dev/manual/nix/stable/command-ref/conf-file.html#conf-access-tokens).
Keep these forms pending specific probes. pip retains its existing HTTP Basic
coverage. None of the new signs stores arguments, URLs or token values.

The [original CLI](https://github.com/acaprino/daodan/actions/runs/50843511194/job/156921599650)
failed all six new regressions. The [package job](https://github.com/acaprino/daodan/actions/runs/50845244379/job/156927644948)
passed 3,405 tests and verified the packed CLI before stopping on the old launcher pin.
The SHA-256 of the .23 archive matched the job log. The registry gains four
tools, from 2,686 to 2,690 entries. No IDs were removed. Simple Icons supplies
the Xcode mark. The other three have no mark. The pipeline data was regenerated.

## Reproduce

Use the [case list](build-tool-cases.json) from `0db0a6491` for both runs.
At that revision Daodan still ships .22. Run the command once there, then
again at the .23 archive commit `95ac70516` with a new work directory and output name.
Run the comparison from the current checkout. The full snapshots stay outside Git.

```sh
export DAODAN_CONTAINER=off
python -I -B benchmarks/stack-coverage/module_scan.py --work /tmp/stack-before \
  --cases benchmarks/stack-coverage/build-tool-cases.json --out /tmp/before.json
python -I -B benchmarks/stack-coverage/module_scan.py --work /tmp/stack-after \
  --cases benchmarks/stack-coverage/build-tool-cases.json --out /tmp/after.json
python -I -B benchmarks/stack-coverage/module_tools.py /tmp/before.json /tmp/after.json \
  --snapshots /tmp/stack-before/snapshots /tmp/stack-after/snapshots
```

In the recorded run, the four changed inventories were created from scratch.
The other eight retained their original input snapshots at the same paths.
Steps 3 and 4 ran again for all twelve. A module's displayed evidence can select
one of several matching files. The file-level checks retain each requested site.
The model from a fast scan may group several physical projects together.
It cannot establish native module ownership or actual command execution.

Roll back the two file-format tables, scanner rules and snapshots, package
files, launcher pins, archive, registry inputs and outputs, marks, pipeline
data and credential review together.
