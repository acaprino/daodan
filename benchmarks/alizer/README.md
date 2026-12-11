# Alizer for the modules to start and observe

## Status

Stopped at gate e: Alizer is not used, and the comparison on the corpus was not run. The decision is in
[Do not use Alizer to choose the modules to start and observe](../../docs/adr/2026-12-05-do-not-use-alizer-to-choose-modules.md).

## Question

Does the component detection of Alizer (`devfile/alizer`) find the folders that start and are worth observing, so
that Daodan can take them from a ready tool?

## Component

The choice of the modules the dynamic step starts: Daodan's static graph of modules judged by the delegated task
`runnable` (`daodan/core/delegated_tasks/runnable.py`). Alizer is the candidate measured against it; the labels of
the modules of interest are those of [`box-context`](../box-context/README.md) (`benchmarks/box-context/needed/`).

## Method

| Parameter | Value |
| --- | --- |
| Alizer | `v1.10.0`, the last release with a Linux binary: the official asset `alizer-v1.10.0-linux-amd64`, checked by SHA-256 (`ALIZER_SHA256` in `check_gates.py`). |
| Gates | a) no project code runs, checked first in the source; b) `component` and `analyze` work with the network disabled; c) a suitable licence and activity in the last 12 months; d) an official Linux binary; e) identical JSON in two runs with the same arguments and input. |
| Proof of gates b and e | A fixture ([`fixtures/project`](fixtures/project)) with an npm package, sources of equal weight in two languages and several Compose services bound to the same folder. The same path in the container for every run, `--network=none`. The bytes of stdout are compared without normalising them; two outputs per command are kept, the first and the first different one within 32 runs (`MAX_RUNS`). |
| Corpus run (not run) | `alizer component /project` with the default port strategy, network disabled, one timed run per case of `cases.CASES` in [`box-context/cases.py`](../box-context/cases.py) (thirteen cases), compared folder by folder with Daodan's modules and port by port with `examples/<case>/commands.json`. |
| Checks on `actual` (not run) | `packages/sync-server`, `packages/desktop-client`, `packages/desktop-electron` and `packages/mobile-client` appear; `api`, `crdt`, `vite-plugin-peggy`, `eslint-plugin` and `ci-actions` do not; the sync server has port 5006 and the web client 3001. |

Rerun the gates: download the
[Linux amd64 asset](https://github.com/devfile/alizer/releases/download/v1.10.0/alizer-v1.10.0-linux-amd64) and, from
a checkout of Daodan with the repository's Python environment, pass the file and a new output directory.

```sh
python -B benchmarks/alizer/check_gates.py <linux-amd64-binary> <new-directory>
```

The script checks the hash of the binary, pulls the Debian image pinned by digest (`IMAGE`), runs every sample in
Daodan's container engine with the network disabled, compares raw stdout and exits with 1 when the output changes.

## Decision rule

- If a gate (a to e) fails, Alizer is not fit: the README says which and why, and the measure stops there.
- The judgement on the modules is not given by eye. The raw outputs stay in the repository and are scored against
  the labels of `box-context/needed/`, with the threshold of the hand-written rule: at least 90% of the labelled
  modules of interest recognised over the thirteen cases; extra components count as a cost.
- Until the labels are scored, only the three checks on `actual` and the counts hold.

## Result

**Alizer does not pass gate e.** Checked on 2026-12-05 with the binary of `v1.10.0` (commit
`119553af77cbaba35b6d9236186fad2b583ee6cd`, [release](https://github.com/devfile/alizer/releases/tag/v1.10.0)). The
raw outputs are in [`gates/`](gates).

| Gate | Outcome | Evidence |
| --- | --- | --- |
| a. Static reading | Yes | `component` and `analyze` walk local files, read the manifests and apply text analysers; Dockerfiles are read with BuildKit's parser. No start of project code or command was found on these paths, nor on the path that selects a devfile. The fixture's signal file stayed absent. [CLI](https://github.com/devfile/alizer/blob/v1.10.0/pkg/cli/cli.go) · [Local reading and Dockerfile parser](https://github.com/devfile/alizer/blob/v1.10.0/pkg/utils/detector.go) · [Devfile selection](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/devfile_recognizer.go) |
| b. Offline | Yes | Both commands returned JSON in Daodan's container with `--network=none`. [Component detection](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/component_recognizer.go) · [Language detection](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/language_recognizer.go) |
| c. Licence and activity | Yes | Repository licence Apache-2.0; some files keep an EPL-2.0 header. Latest release `1.11.0` on 2026-10-19, last commit on `main` on 2026-12-04 (`7bac474`). [LICENSE](https://github.com/devfile/alizer/blob/v1.10.0/LICENSE) · [Header example](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/language_recognizer.go#L1-L9) · [Release](https://github.com/devfile/alizer/releases/tag/1.11.0) · [Commit](https://github.com/devfile/alizer/commit/7bac4749104bb4000f4c1f8e61ace660bdca6ab3) |
| d. Linux binary | Yes | Official for Linux amd64, arm64, ppc64le and s390x in `v1.10.0`; no binary attached to `1.11.0`. [Assets of v1.10.0](https://api.github.com/repos/devfile/alizer/releases/tags/v1.10.0) · [Assets of 1.11.0](https://api.github.com/repos/devfile/alizer/releases/latest) |
| e. Repeatable JSON | **No** | With identical input and arguments `component` returned port 5001 on the first run and 5002 on the sixth: Compose takes the first matching service while iterating a Go map. `analyze` swapped Python and JavaScript between the first two runs: the stable sort by weight keeps the map's order at equal weight. [Serialisation](https://github.com/devfile/alizer/blob/v1.10.0/pkg/utils/cliUtils.go#L30-L40) · [Compose service selection](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/enricher/enricher.go#L184-L250) · [Language weights](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/language_recognizer.go#L97-L120) |

| Command | First run | First different run |
| --- | --- | --- |
| `alizer component /tmp/project` | [5001](gates/component-first.json) | [5002, run 6](gates/component-repeat.json) |
| `alizer analyze /tmp/project` | [Python, JavaScript](gates/analyze-first.json) | [JavaScript, Python, run 2](gates/analyze-repeat.json) |

The value of `component` changes, so sorting the arrays of the JSON would leave the difference between the ports.
The comparison on the thirteen cases, the times per case and the three checks on `actual` have no measure.

What the source of `v1.10.0` says of the three things the comparison would have used:

- **What counts as a component.** A folder with a manifest: `pom.xml` and `build.gradle` (Java), `go.mod` (Go),
  `package.json` (JavaScript and TypeScript), `composer.json` (PHP), `requirements.txt` and `pyproject.toml`
  (Python), `.*proj` files and `appsettings.json` (.NET); a Dockerfile or Containerfile; for a folder without a
  manifest, its prevailing language. `Cargo.toml` is configured for Rust, but the enricher that validates it is
  missing in this version. A start is not required: the npm fixture without a `start` script appears under the
  package's name. [Manifests and languages](https://github.com/devfile/alizer/blob/v1.10.0/pkg/utils/langfiles/resources/languages-customization.yml)
  · [Component rule](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/component_recognizer.go)
  · [Enrichers](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/enricher/enricher.go#L85-L110)
  · [Fixture output](gates/component-first.json)
- **Ports.** Dockerfile, then Compose, then source, stopping at the first strategy that gives ports. The Dockerfile
  parser reads numeric `EXPOSE`; Compose takes the container side of `ports` and `expose` from the first service
  whose textual `build` matches; the source rules cover a fixed list of Go, JavaScript, Java, Python and PHP
  frameworks. [Port detection](https://github.com/devfile/alizer/blob/v1.10.0/docs/public/port_detection.md)
  · [Dockerfile](https://github.com/devfile/alizer/blob/v1.10.0/pkg/utils/detector.go#L380-L445)
  · [Compose](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/enricher/enricher.go#L141-L250)
- **Devfile.** `alizer devfile` queries `/v2index` over HTTP, on the public registry by default, and returns the
  name, language, type, tags and versions of a matching stack. The command lines are in the devfile's YAML and are
  the commands of the registry's template, not of the project.
  [Request and selection](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/devfile_recognizer.go#L131-L170)
  · [Official index](https://registry.devfile.io/v2index)

## Limits

- The gates ran on one fixture; no project of the corpus was read by Alizer.
- The image is Debian Bookworm Slim: the binary did not load on Alpine (`not found`).
- `1.11.0` has no binary and was not measured.
