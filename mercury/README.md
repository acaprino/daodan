# Mercury · Daodan stack recognizer

Daodan uses this TypeScript module to identify technologies in a repository without running the project's code.
It reads manifests such as `package.json`, `docker-compose.yml` and `go.mod`, inspects source files and records
the evidence for each match. See the [rules](./src/rules) and [detection benchmarks](./benchmarks/README.md).

The original [specfy/stack-analyser](https://github.com/specfy/stack-analyser) is the work of Specfy and its
contributors. Its [MIT license](./LICENSE) applies here. Daodan adds readers, rules, evidence and CLI options
for sharing declarations and restricting the scan to the inventory.

## Tracking upstream changes

**Example.** A new manager may include a default path for a chart. That makes the file a candidate.
A dependency requires separate evidence from its contents.

The [upstream matrix](upstream/README.md) links the pinned Renovate manager metadata, independent
selectors, OSV-Scalibr reader comparison, Specfy, service catalogs and parser dependencies.
`--inventory` exports the manager criteria. `--evidence-only` includes the matching paths, runtime
constraints, supported Node lock selections and reader gaps. Existing map source IDs stay stable.

## How Daodan uses this module

The [Daodan workflow](../.github/workflows/mercury.yml) builds and tests the module on GitHub Actions.
Its `mercury` artifact contains `mercury.tgz`. Daodan ships that archive as
`daodan/data/mercury.tgz`. The [Python launcher](../daodan/core/stack_analyser.py) runs the packaged CLI
with Daodan's own Node.js runtime in a temporary working directory outside the analysed project.

The recognizer reports what each manifest **declares**. For example, `^3.2.0` is a request that several releases
can satisfy. Daodan records the release a resolver selected and the release observed in an installation separately.
The exact releases of the [lockfiles](#lockfiles) come from its own readers and from [OSV-SCALIBR](https://github.com/google/osv-scalibr)'s.
The shared [version engine](../daodan/core/versions.py) interprets constraints and compares releases by ecosystem.

For changes, see [Contributing](./CONTRIBUTING.md) and
[Updating the stack recognizer from Specfy](../docs/upstream-gaps.md#updating-the-stack-recognizer-from-specfy) or
[the lockfile readers from OSV-SCALIBR](../docs/upstream-gaps.md#updating-the-lockfile-readers-from-osv-scalibr).

## Python UI toolkits, frameworks and component libraries

The recognizer identifies Python UI technologies from imports in `.py` and `.pyw` files.
They include Tkinter from the Python standard library, third-party toolkits and frameworks
such as PyQt, wxPython and Kivy, and libraries of
individual widgets such as tkcalendar. The catalogue also covers web and terminal UIs, including
Streamlit and Textual.

These two lines in `viewer.py` are enough to detect both Tkinter and tkcalendar.

```python
from tkinter import ttk as widgets
from tkcalendar import DateEntry
```

The analyser parses the import statements without running the script or requiring a
`pyproject.toml`. Each match appears in `evidence` with its module, file and line, as in this
entry for Tkinter.

```json
{ "tech": "tkinter", "kind": "source", "value": "tkinter", "path": "/viewer.py", "line": 1, "source": "stack-analyser" }
```

The second line identifies the widget library `tkcalendar`. The output records where each library
is used. Daodan passes desktop toolkit evidence to its configured `commands` delegate together
with entry points, project files and documentation. For example, the delegate can identify
`python launcher.py` as the start command when `launcher.py` opens the UI defined in `viewer.py`.
See [Daodan command discovery](../daodan/core/delegated_tasks/README.md#il-compito-commands).

## CLI

The CLI and library require Node.js `^22.22.2 || ^24.15.0 || >=26.0.0`, as the packages of npm that they use. These are the two forms of the packaged CLI.

```text
cli.mjs <path> [--output <file>] [--flat] [--evidence-only] [--declarations <file>] [--skip-dirs <names>] [--ignore <paths>] [--perimeter <file>]
cli.mjs --catalogue <file>
```

Daodan supplies `--output`, `--evidence-only` and `--perimeter` for a scan. The CLI bundle at
`package/dist/cli.mjs` includes the rules to reduce [startup time](./benchmarks/README.md#startup).
Keep the archive layout intact. The [bundler](./src/scripts/bundle.ts) leaves `@cdktf/hcl2json` and
`web-tree-sitter` in `node_modules` so they can locate their WebAssembly files.

The CLI reads Maven, Gradle, NuGet, Pub, Hex and SwiftPM manifests alongside the existing package readers.
For example, a Maven module declaring `org.springframework.boot:spring-boot-starter-web` or a Gradle module
applying the Spring Boot plugin gets the technology ID `spring-boot`. A version listed only in Maven dependency
management or a Gradle plugin declared with `apply false` does not establish module use. The scanner reads static
declarations without invoking project builds. In the full JSON, `techs` contains detected technologies and an optional
`mentions` array records known service endpoints with the source file and line.
A mention's `path` is relative to the analysed root with no leading slash (`src/a.ts`), while an evidence `path`
starts with one (`/src/a.ts`), as in the upstream format.

Only an exact catalogue hostname from a literal HTTP(S) URL is a mention. A mention never adds a technology
or proves installation, configuration or use. A fixed authority followed by an interpolated path is sufficient.
There is no code evaluation, network lookup, substitution or subdomain inference. The URL parser discards
credentials, ports, paths, query strings and fragments. The line is one-based, at the literal or scalar.
Repeated occurrences of the same host for one technology at that site collapse.

The scanner loads bundled Web Tree-sitter grammars on demand (see `benchmarks/host-literals.json`).
It reads JSON values after JSON validation, YAML scalars and single-line assignments in dotenv templates.
Files larger than 2 MB, unreadable files, invalid candidate documents and unavailable grammars produce
a gap via the optional `onHostGap` callback. An explicit `skipDirs` delegates the perimeter to the caller
(including test files), still excluding dependency locks, registry catalogues and live dotenv files.

### Manifest declarations in the JSON output

Each component can include `declarations` for external packages, actions and images, including names with no
catalogue match. Each has a type, name, project-relative path and source. Readers can also report the line,
declared version constraint and Python environment marker. Cargo declarations also carry the table (`group`:
`dependencies`, `dev-dependencies`, `build-dependencies` or `workspace.dependencies`), the platform `target` of a
`[target.<cfg>]` table, the `alias` key of a renamed package and `inherited` for `workspace = true`, each table as its
own declaration and its line from the TOML grammar. An inherited package is named from the workspace root's shared
table (the one `package.workspace` names, or the nearest ancestor); where that table is out of reach it keeps its key
as the name, with no version. Composer platform packages (`php`, `ext-*`, `lib-*`,
`composer-*-api`) are not declared, as Composer installs none of them. A Dockerfile declares the images it starts from,
and the ones it copies from (`COPY --from`) or mounts (`RUN --mount=from=`), which have that instruction as `group`
(`COPY`, `RUN`). The version is the tag, the digest or both, as the file writes them, with the defaults of the
arguments above the first `FROM`. Its own stages are not declared. A file that BuildKit refuses gives nothing and is in
`readerGaps`. A Maven POM also declares the BOMs it imports, each with `role` `bom`: a list of versions, with no
technology and no entry in `dependencies`. What a BOM manages is not declared. The parent of a Maven POM has `role`
`parent`. The extensions of `build/extensions` are declared as the plugins are. An MSBuild project SDK has the group
`msbuild-sdks`, its `Condition` as `target` and `inherited` when `global.json` gives the version. A SwiftPM requirement
keeps its kind (`from 1.2.0`, `exact 1.2.0`). The reference of a Git dependency (a tag, a branch or a commit in Hex,
Pub and SwiftPM) is no version and is left out. A line of a requirements file ends where pip reads its options.
Flattening keeps the original manifest paths. The lockfile pins that this module's own readers know stay in
`dependencies`. The library exposes the same output through `payload.toJson(root, true)`.

### Declarations read by other tools

Another tool may already have read packages, images or actions from the project. `--declarations <FILE>` takes
a JSON array of them, and they are recognised with the same rules as the manifests the analyser reads itself.

```json
[
  { "type": "python", "name": "requests", "version": ">=2", "path": "setup.cfg", "line": 4, "source": "python-build" },
  { "type": "npm", "name": "react", "path": "package.json", "source": "npm-files" }
]
```

| Field     | Required | Meaning                                                                                      |
| --------- | -------- | -------------------------------------------------------------------------------------------- |
| `type`    | yes      | One of `deno`, `docker`, `githubAction`, `golang`, `hex`, `maven`, `npm`, `nuget`, `php`, `pub`, `python`, `ruby`, `rust`, `swiftpm`, `terraform`, `terraform.resource` |
| `name`    | yes      | The package, image repository or action, as the rules of that `type` expect it               |
| `path`    | yes      | The file that declares it, relative to the analysed folder and inside it                     |
| `source`  | yes      | Who read it. It is reported as is in the `source` of the evidence                            |
| `version` | no       | Must be a string when supplied. External declarations match by name. Their evidence omits this field. |
| `line`    | no       | A positive line number in `path`                                                             |

The technologies and their evidence go on the root component, with the `path`, `line` and `source` of the declaration.
A name that no rule knows adds nothing. When the analyser reads the same package itself, both pieces of evidence are
kept, each with its own `source`; what the analyser reads has the source `stack-analyser`.

The CLI exits with code 1 and writes no output when the file is not a JSON array (the message says
`declarations must be an array`), and when an entry is not valid: an unknown `type`, a missing field, or a `path` that
is absolute or leaves the analysed folder. For an entry the message starts with `declaration <index>`, the position
of the entry in the array counted from 0. It also exits with code 1 and writes no output when the value of
`--declarations` is empty. A UTF-8 byte order mark at the start of the file is ignored.

### Evidence for Daodan

`--evidence-only` writes `evidence`, optional `declarations`, `mentions` (an array of `{tech, host, path, line}`)
and `childs` at every level. The root also includes `hostGaps` with `{path, reason}` where the reason is
`invalid`, `unreadable`, `too-large` or `parser`. Full output can include private Git URLs in legacy
dependency tuples. Keep those tuples out of storage.

Optional root `hostHints` contains only `{tech, host, path, line, basis}`. A simple identifier in a Tree-sitter
interpolation can suggest a single catalogue pair through the fixed DNS suffix (`domain`) or the existing
environment rules (`variable`). The identifier and the rest of the URL stay local. The host is a possible
completion only. It never enters `mentions`, technologies or evidence.

### Lockfiles

Mercury's own readers give the releases of npm 7 and later (`npmLocks`), `pnpm-lock.yaml` 9, `yarn.lock` and `bun.lock`
(`nodeLocks`). `--evidence-only` also writes `lockfiles` on the root, one row for each other lockfile the scan meets, for
each one that those readers refuse and for each one that does not fit:

```json
{
  "path": "Pipfile.lock",
  "type": "pypi",
  "packages": [["pytest", "8.4.2", "dev"], ["requests", "2.32.5", "dev", "prod"], ["shop-ui", "2.1.0", "prod"]],
  "origins": { "https://pypi.org": ["pytest", "requests"], "https://pypi.shop.example": ["shop-ui"] }
}
```

- `type` is the one of a [package URL](https://github.com/package-url/purl-spec).
- `packages` has the name, the version and the groups that need each package, when the format says them.
- `origins` has the packages of each place: the scheme and the host of an address, `file:` for a folder, and an empty
  name for those whose place the file does not say. The rest of an address can hold a credential, so it is never written.
  An address that is only a variable, such as `$PIP_INDEX_URL`, is `file:` too: the file does not say its host. Only
  `Cargo.lock`, `Pipfile.lock`, `pdm.lock`, `pylock.toml` and `pylock.*.toml` have `origins`. Daodan reads those of npm,
  pnpm, Bun, uv and Poetry by itself.
- `ignored` counts the entries that the reader gives and that are not in `packages`, such as one without an exact version.
  The project's own packages are neither listed nor counted, and nothing counts what the reader passes over.
- `reason` says why packages are missing. `invalid` is a file that its reader refuses, or with the marks of an unfinished
  merge. `parser` is one that ends the reader, or takes more than 512 MiB of memory. `too-large` is one that does not fit,
  or one over 4 MiB (1 MiB for `Pipfile.lock`) that is not for Mercury's own readers. `unreadable` is one that cannot be
  opened. A file that no reader can read and that Mercury's own refused has no row: its gap is in `readerGaps`.

A lockfile is read at the versions of its format that its own tool reads. They are in one table,
[`src/lockfileFormats.ts`](./src/lockfileFormats.ts), each with its source, less the three that no reader here knows:
`Package.resolved` 1, `packages.lock.json` 3 and `Manifest.toml` 1. A file of any other version, or without one where its
tool asks for it, is in `readerGaps` as `invalid-or-unsupported`, and a newer one of pnpm or Bun as `newer-format`. Its
releases stay, without their groups and the links between them. `yarn.lock` and `Pipfile.lock` are not in the table: Yarn
2 and later and Pipenv refuse no version.

**Example.** The shop's `uv.lock` says `version = 2`, which uv 0.14 refuses. Its releases are in `lockfiles`, without what
tells those of development, and `readerGaps` names the file. At `version = 1` nothing is missing, and there is no gap.

All the lockfiles of a scan, `npmLocks` and `nodeLocks` included, share 200,000 rows and 12 MiB of the output. Every
element of their lists is a row: a package, a link between two packages, a root. One that does not fit is left out whole,
and a smaller one after it still can. The rules of `nodeOverrides` share the same room, each as a row: a folder whose
rules do not fit gives none, and its file is in `readerGaps` as `override-too-large`. Daodan counts the rows again in the
same way.

**Example.** Each of the shop's 60 services has a `Cargo.lock` of 1,200 packages and 3,600 links. The first 41 are in the
answer, and the other 19 are `too-large`. Without the limit, Daodan would refuse the whole answer.

The readers are those of [OSV-SCALIBR](https://github.com/google/osv-scalibr) (Apache-2.0), compiled to WebAssembly from
[`scalibr/`](./scalibr/main.go). They get the name and the text of one file and nothing else. The licences of the Go
modules in them are in `scalibr/LICENSES.txt` of the package. See the
[formats and limits](../docs/upstream-gaps.md#lockfile-readers).

### Overrides of npm, pnpm, Yarn and Bun

`nodeOverrides` has one row for each rule of `overrides`, `pnpm.overrides`, `resolutions` and `pnpm-workspace.yaml`. A rule is
no dependency: it says nothing of what is installed.

```json
{
  "path": "package.json",
  "group": "overrides",
  "selector": [{ "name": "paint", "range": "^1" }, { "name": "color" }],
  "name": "color",
  "version": "2",
  "lock": "package-lock.json",
  "locations": ["node_modules/paint/node_modules/color"]
}
```

- `path` is the lockfile for a rule that pnpm or Bun lists there and no manifest declares. pnpm's `-`, which removes a
  dependency, has no row.
- `selector` has the parents first and the package last. `name` and `version` are what the rule asks for instead: an alias has
  the name of the other package. `reference` keeps the `$name` that the manifest wrote.
- `locations` are the places of `lock` that answer a request the rule moved, as the package manager reads it. npm's come from
  [its own tree](src/rules/spec/nodejs/npmTree.ts). An empty list means that no request of the lockfile meets the rule. A row without `lock`
  was compared with none.
- `requests`, where there are some, are the ones of `locations` that a manifest of the project makes: `from` is its folder,
  relative to the one of `lock` (`.` for that folder), and `to` the place that answers. A request that the rule did not change is not among them.
- A rule without a place, and a file that no reader takes, is in `readerGaps` with `path` and `reason`: `override-alone`
  (no lockfile of the manager in use), `-lock` (its lockfile cannot be read), `-refused` (the package manager refuses the field), `-stale` (a lockfile older than the
  rule), `-too-large` (too much text, rules or an npm lockfile that did not fit, or over 60 seconds of npm's code in a scan), `-unlisted` (the lockfile does not list it),
  `-unproven` (what is read of the lockfile does not prove the request), `-unread` (the manager does not read the field) and `-unresolved` (the target is no release of a registry, or nobody declares its `$name`).

[What each manager does](../docs/upstream-gaps.md#node-override-selectors) has the limits and the evidence.

### Choosing which folders are skipped

By default the analyser does not enter the folders in the list under [Filesystem provider](#filesystem-provider),
such as `tests`, `public`, `bin`, `vendor` and `migrations`, at any depth. The caller decides what is left out.

- `--skip-dirs <NAMES>` takes comma-separated folder names and uses them **instead of** the default list. A name is
  compared with the name of a folder at any depth, so write `tests`, not `src/tests`. An entry that holds a `/` or
  a `\` is a path, not a name: the CLI names it, exits with code 1 and analyses nothing. An empty value, as in
  `--skip-dirs ""`, skips no folder at all.
- `--ignore <PATHS>` takes comma-separated paths relative to the analysed folder. A path leaves out that folder or
  file and everything below it. It applies on top of `--skip-dirs` or of the default list. A leading `/` or `./` and
  a trailing `/` are dropped, so `/gen`, `./gen`, `gen/` and `gen` mean the same folder. An entry that is absolute
  with a drive letter, such as `C:/gen`, or that has a `..` in it, is not inside the analysed folder: the CLI names
  it, exits with code 1 and analyses nothing.
- `--perimeter <FILE>` takes both lists from a JSON file, for lists too long for a command line:
  `{"skipDirs": ["name", "name"], "ignore": ["path", "path"]}`. A key left out means what the option left out means, and the
  entries follow the same rules as the options, taken as written. It cannot be used with `--skip-dirs` or `--ignore`.
  If the file is missing, is not that JSON, or has an entry the options would refuse, the CLI names the file, exits
  with code 1 and analyses nothing. A UTF-8 byte order mark at the start is ignored.

Spaces around an entry and empty entries are dropped from the two options, not from the file.

For example, `--perimeter perimeter.json` with the following content skips `node_modules` and `dist` at
any depth and excludes the two project-relative paths.

```json
{ "skipDirs": ["node_modules", "dist"], "ignore": ["docs/examples", "packages/legacy"] }
```

### The catalogue of rules

`--catalogue <FILE>` writes the rules the analyser knows, without analysing anything: no project is given and no file
of any project is read. It stands alone, so with a project path or with `--output`, `--flat`, `--evidence-only`, `--declarations`,
`--perimeter`, `--skip-dirs` or `--ignore` the CLI exits with code 1 and writes nothing.

The file is a JSON array in UTF-8 without a byte order mark, one object per rule, sorted by `tech` in code unit order.
It is written to a temporary name in the same folder and then renamed, so a reader never finds half of it; if the
folder does not exist or cannot be written, the CLI names the file and exits with code 1. A key that a rule has no value
for is left out of its entry.

```json
{
  "tech": "typescript",
  "name": "Typescript",
  "type": "language",
  "dependencies": [{ "type": "npm", "name": "typescript" }],
  "files": { "pattern": "^tsconfig(?:\\.[\\w-]+)*\\.json$" },
  "extensions": [".ts", ".tsx", ".mts", ".cts"]
}
```

- `hosts`, `dotenv` and `extensions` are lists of strings.
- `pythonImports` lists the case-sensitive module names a rule recognises in Python source.
  This command lists each supported technology alongside its import names.

  ```sh
  jq -r '.[] | select(.pythonImports) | [.tech, (.pythonImports | join(", "))] | @tsv' catalogue.json
  ```

- `dependencies` holds `{ "type", "name" }` for a package name, and `{ "type", "pattern" }` for a regular expression,
  with `"flags"` added when it has any. `pattern` is the source of the expression, so `new RegExp(pattern, flags)`
  gives it back. The example that goes with a pattern is not written.
- `files` is the list of file names, or `{ "pattern" }` (and `"flags"`) for a regular expression. A rule that gives its
  files in another way has `{ "computed": true }`.

A program gets the same list from `catalogue(rules.list)`, both exported from the package, once the rules are loaded
(see [Programmatic Usage](#programmatic-usage)).

## Programmatic Usage

Inside `src/`, import [autoload](./src/autoload.ts) once to register the default rules before analysis.

```ts
import './autoload.js';
import { analyser, FSProvider, flatten } from './index.js';

const provider = new FSProvider({ path: '/my/repository/path/' });
const result = await analyser({ provider });
const json = result.toJson(provider.basePath, true);
const flat = flatten(result);
```

`flatten` returns a new graph and leaves `result` untouched, so it can be called more than once.
Its root keeps what `result` itself holds, including the technologies of `declarations`;
`flatten(result, { merge: true })` also brings the fields of every component down to the root, as `--flat` does.

`analyser` also accepts `declarations`, the packages, images and actions that another tool already read from the
project (see [Declarations read by other tools](#declarations-read-by-other-tools)). The `Declaration` type is exported.

```ts
import './autoload.js';
import { analyser, FSProvider, type Declaration } from './index.js';

const declarations: Declaration[] = [
  { type: 'npm', name: 'react', path: 'package.json', line: 12, source: 'npm-files' },
];

const result = await analyser({
  provider: new FSProvider({ path: '/my/repository/path/' }),
  declarations,
});
```

The promise rejects with an error that starts with `declaration <index>` when an entry has a `type` that is not a
supported one, a missing field, or a `path` that is absolute or outside the project. When `declarations` is not an
array, it rejects with `declarations must be an array`, which names no entry.

### Filesystem provider

`FSProvider` accepts three optional settings.

```ts
new FSProvider({
  path: '/my/repository/path/',
  // Names relative to `path` (a leading `/` or `./` and a trailing `/` are dropped), or regular expressions.
  // Ignoring a directory excludes everything below it.
  ignorePaths: ['generated', /^packages\/[^/]+\/dist$/],
  // Largest single file the analyser reads, in bytes. The default is 32 MiB.
  maxFileBytes: 64 * 1024 * 1024,
  // Folder names that are not entered, at any depth. It replaces the default list below;
  // `[]` skips nothing. Leave it out to keep the default list.
  skipDirs: ['node_modules', 'dist'],
});
```

The default list of skipped folders, used when `skipDirs` is not given:

- Build and dependency output: `node_modules`, `dist`, `build`, `_build`, `.build`, `.dart_tool`, `obj`, `Pods`, `bin`,
  `static`, `public`, `vendor`, `terraform.tfstate.d`, `tmp`
- Tests and generated data: `migrations`, `tests`, `e2e`, `__fixtures__`, `__snapshots__`
- Tool folders: `.artifacts`, `.assets`, `.azure`, `.azure-pipelines`, `.bundle`, `.cache`, `.changelog`,
  `.docker`, `.dynamodb`, `.fusebox`, `.git`, `.gitlab`, `.gradle`, `.log`, `.metadata`, `.npm`, `.nuxt`,
  `.react-email`, `.release`, `.semgrep`, `.serverless`, `.svn`, `.terraform`, `.vercel`, `.vscode`,
  `.vuepress`

`.github`, `.forgejo`, `.gitea` and `.devcontainer` are not in the list, because the analyser reads the workflows of
GitHub, Forgejo and Gitea Actions and Dev Containers from them. With a custom `skipDirs`, only the names you give are
skipped, so add them there if you want them left out. `FakeProvider` takes the same `skipDirs` setting.

The provider reads only inside `path`. A path that resolves outside it, directly or through a symbolic link,
is reported as missing. A symbolic link is never listed, whether it points to a file or to a directory: a file
inside the repository is read where it really is. A file larger than `maxFileBytes` is skipped with a warning, so raise the limit
for a repository with an unusually large lockfile.

### How evidence is assigned

- **Hosting.** A module is placed in a hosting component (`inComponent`) only when its directory contains that
  platform's deployment configuration, such as `vercel.json`. A cloud SDK in the dependencies adds the
  technology to `techs` without making it the host. When two deployment configurations match, none is chosen.
- **Shared directories.** When one directory holds a single manifest, the technologies and endpoint mentions
  found there belong to that module. When it holds several, for example `package.json` next to `Cargo.toml`,
  they stay on the parent, because nothing in the directory says which module owns them.
- **Files.** Rules match regular files and, where a rule names one, directories. A directory is the evidence only
  when the rule matches no file beside it: `main.tf`, or any `.tf` file, comes before `.terraform/` in the same folder.
  A symbolic link never counts as evidence, and neither does a directory whose name looks like a file extension.

## Output

The fixture example below shows the full [`AnalyserJson` format](./src/types/index.ts).
Daodan requests the [evidence fields](#evidence-for-daodan) with `--evidence-only`.

Every technology of a component has at least one `evidence` item: the `kind` of what was found (`package`,
`image`, `action`, `terraform`, `file`, `extension`, `env` or `source`), its `value`, the `path` where it was found
and, when the reader knows it, the `line`. The `reason` sentences are unchanged and stay next to the evidence.
The `value` of a package, image or action is its name as the file or the declaration writes it. An image is matched by
its repository, without Docker Hub's registry and `library/` (`docker.io/library/postgres:16` is matched as `postgres`),
and its `value` is the repository as written, without the tag or digest (`docker.io/library/postgres`).

<details>
  <summary>Output</summary>

```json
{
  "id": "44xNl6ZWgpp1",
  "name": "flatten",
  "path": ["/"],
  "tech": null,
  "edges": [],
  "inComponent": null,
  "techs": [],
  "languages": {},
  "dependencies": [],
  "evidence": [],
  "childs": [
    {
      "id": "XAPpH2jgrRQq",
      "name": "@fake/api",
      "path": [
        "pkgs/api/package.json"
      ],
      "tech": null,
      "edges": [
        {
          "target": "0ijEqmU6TTVP",
          "read": true,
          "write": true
        }
      ],
      "inComponent": null,
      "childs": [],
      "techs": [ "datadog", "fastify", "nodejs", "prisma", "typescript" ],
      "languages": {
        "JSON": 1
      },
      "dependencies": [
        [ "npm","dd-trace","1.0.1" ],
        [ "npm", "fastify", "4.17.0" ],
        [ "npm", "prisma", "4.13.0" ],
        [ "npm", "typescript", "5.0.4" ]
      ],
      "evidence": [
        { "tech": "datadog", "kind": "package", "value": "dd-trace", "path": "/pkgs/api/package.json", "source": "stack-analyser" },
        { "tech": "fastify", "kind": "package", "value": "fastify", "path": "/pkgs/api/package.json", "source": "stack-analyser" },
        { "tech": "nodejs", "kind": "file", "value": "package.json", "path": "/pkgs/api/package.json", "source": "stack-analyser" },
        { "tech": "prisma", "kind": "package", "value": "prisma", "path": "/pkgs/api/package.json", "source": "stack-analyser" },
        { "tech": "typescript", "kind": "package", "value": "typescript", "path": "/pkgs/api/package.json", "source": "stack-analyser" }
      ]
    },
    {
      "id": "KDaUcHH5fbvW",
      "name": "@fake/app",
      "path": [
        "pkgs/app/package.json"
      ],
      "tech": null,
      "edges": [
        {
          "target": "XAPpH2jgrRQq",
          "read": true,
          "write": true
        }
      ],
      "inComponent": "MXFXwFMcCeaa",
      "childs": [],
      "techs": [ "html", "nodejs", "react", "scss", "typescript", "vercel", "vite" ],
      "languages": {
        "JSON": 1,
        "HTML": 1,
        "SCSS": 1
      },
      "dependencies": [
        [ "npm", "@fake/api", "1.0.0" ],
        [ "npm", "react", "4.17.0" ],
        [ "npm", "typescript", "5.0.4" ],
        [ "npm", "vite", "4.3.3" ]
      ],
      "evidence": [
        { "tech": "nodejs", "kind": "file", "value": "package.json", "path": "/pkgs/app/package.json", "source": "stack-analyser" },
        { "tech": "react", "kind": "package", "value": "react", "path": "/pkgs/app/package.json", "source": "stack-analyser" },
        { "tech": "scss", "kind": "extension", "value": ".scss", "path": "/pkgs/app/src", "source": "stack-analyser" },
        { "tech": "typescript", "kind": "package", "value": "typescript", "path": "/pkgs/app/package.json", "source": "stack-analyser" },
        { "tech": "vercel", "kind": "file", "value": ".vercel", "path": "/pkgs/app/.vercel", "source": "stack-analyser" },
        { "tech": "vite", "kind": "package", "value": "vite", "path": "/pkgs/app/package.json", "source": "stack-analyser" }
      ]
    },
    {
      "id": "GiMSHgVZxp0w",
      "name": "GCP",
      "path": [
        "terraform/.terraform.lock.hcl"
      ],
      "tech": "gcp",
      "edges": [],
      "inComponent": null,
      "childs": [],
      "techs": [],
      "languages": {},
      "dependencies": [
        [ "terraform", "registry.terraform.io/hashicorp/google", "4.61.0" ]
      ],
      "evidence": [
        { "tech": "gcp", "kind": "terraform", "value": "registry.terraform.io/hashicorp/google", "path": "/terraform/.terraform.lock.hcl", "source": "stack-analyser" }
      ]
    },
    {
      "id": "0ijEqmU6TTVP",
      "name": "datadog",
      "path": [
        "pkgs/api/package.json"
      ],
      "tech": "datadog",
      "edges": [],
      "inComponent": null,
      "childs": [],
      "techs": [],
      "languages": {},
      "dependencies": [],
      "evidence": [
        { "tech": "datadog", "kind": "package", "value": "dd-trace", "path": "/pkgs/api/package.json", "source": "stack-analyser" }
      ]
    },
    {
      "id": "PLIJw7dSPiYm",
      "name": "db",
      "path": [
        "docker-compose.yml"
      ],
      "tech": "postgresql",
      "edges": [],
      "inComponent": null,
      "childs": [],
      "techs": [],
      "languages": {},
      "dependencies": [
        [ "docker", "postgres", "14.5-alpine" ]
      ],
      "evidence": [
        { "tech": "postgresql", "kind": "image", "value": "postgres", "path": "/docker-compose.yml", "source": "stack-analyser" }
      ]
    },
    {
      "id": "qx9C1IK1eyqQ",
      "name": "fake",
      "path": [
        "package.json"
      ],
      "tech": null,
      "edges": [],
      "inComponent": null,
      "childs": [],
      "techs": [ "docker", "eslint", "nodejs", "prettier", "terraform", "typescript" ],
      "languages": {
        "YAML": 1,
        "JSON": 1,
        "HCL": 1
      },
      "dependencies": [
        [ "npm", "@typescript-eslint/eslint-plugin", "5.57.1" ],
        [ "npm", "@typescript-eslint/parser", "5.57.1" ],
        [ "npm", "eslint", "8.39.0" ],
        [ "npm", "prettier", "2.8.7" ],
        [ "npm", "typescript", "4.9.5" ]
      ],
      "evidence": [
        { "tech": "docker", "kind": "file", "value": "docker-compose.yml", "path": "/docker-compose.yml", "source": "stack-analyser" },
        { "tech": "eslint", "kind": "package", "value": "eslint", "path": "/package.json", "source": "stack-analyser" },
        { "tech": "nodejs", "kind": "file", "value": "package.json", "path": "/package.json", "source": "stack-analyser" },
        { "tech": "prettier", "kind": "package", "value": "prettier", "path": "/package.json", "source": "stack-analyser" },
        { "tech": "terraform", "kind": "file", "value": ".terraform.lock.hcl", "path": "/terraform/.terraform.lock.hcl", "source": "stack-analyser" },
        { "tech": "typescript", "kind": "package", "value": "typescript", "path": "/package.json", "source": "stack-analyser" }
      ]
    },
    {
      "id": "Z7w2sPVvm4uv",
      "name": "redis",
      "path": [
        "docker-compose.yml"
      ],
      "tech": "redis",
      "edges": [],
      "inComponent": null,
      "childs": [],
      "techs": [],
      "languages": {},
      "dependencies": [
        [ "docker", "redis", "7.0.4-alpine" ]
      ],
      "evidence": [
        { "tech": "redis", "kind": "image", "value": "redis", "path": "/docker-compose.yml", "source": "stack-analyser" }
      ]
    },
    {
      "id": "UNzMqaOoqExN",
      "name": "unknown",
      "path": [
        "docker-compose.yml"
      ],
      "tech": null,
      "edges": [],
      "inComponent": null,
      "childs": [],
      "techs": [],
      "languages": {},
      "dependencies": [
        [ "docker", "unknown", "7.17.5" ]
      ],
      "evidence": []
    },
    {
      "id": "MXFXwFMcCeaa",
      "name": "vercel",
      "path": [
        "pkgs/app/package.json",
        "terraform/.terraform.lock.hcl"
      ],
      "tech": "vercel",
      "edges": [],
      "inComponent": null,
      "childs": [],
      "techs": [ "vercel"],
      "languages": {},
      "dependencies": [
        [ "terraform", "registry.terraform.io/vercel/vercel", "4.61.0" ]
      ],
      "evidence": [
        { "tech": "vercel", "kind": "file", "value": ".vercel", "path": "/pkgs/app/.vercel", "source": "stack-analyser" },
        { "tech": "vercel", "kind": "terraform", "value": "registry.terraform.io/vercel/vercel", "path": "/terraform/.terraform.lock.hcl", "source": "stack-analyser" }
      ]
    }
  ]
}
```

</details>
