# `daodan.formats`

The one register of the files step 1 collects, what Daodan and GitHub Linguist call a file, and the rules that decide the
language of a file whose extension several languages share. The package imports nothing from `daodan.core`
([ADR](../../docs/adr/2026-12-11-keep-the-file-format-register-independent-of-daodan-core.md)); Linguist is used only
as pinned static data ([ADR](../../docs/adr/2026-11-27-use-github-linguist-only-as-pinned-static-data.md)).

## Contract

- **What is collected** (`register.py`, `data/file-criteria.json`). `CRITERIA` maps each criterion to its consumers, and
  each consumer to the technologies it needs the file for. A consumer is a module of Daodan, by its path inside
  `daodan/`, or `stack-analyzer`. `COLLECTED` is the same criteria compiled: `path in COLLECTED` is the whole question
  step 1 asks (`daodan.core.source_files.is_inventory_path`). `READ_DOT_DIRECTORIES` are the dot folders the criteria name, less
  `.git` and `.daodan`: the only ones the walk enters for every file it collects. Of any other it reads only pip's
  requirements files that Git tracks ([step 1](../../docs/architecture/steps/01-list-files.md#mechanics)).
  `SCANNER_VERSION` is the release the register was written with.
  A technology says why a file is collected. It is no evidence that a project uses it.

  | A criterion written as | Holds for |
  | --- | --- |
  | `Cargo.lock` | A file of this name, in any folder |
  | `gradle/libs.versions.toml` | A path that ends so |
  | `*.py`, `Dockerfile.*` | A file name, with `*` for any characters |
  | `.meteor/` | Any file directly in a folder of this name |
  | `/^cypress\.config\.(?:[cm]?[jt]s)$/` | A file whose name, or whose path from any folder on, the expression finds |

  Outside an expression small letters match either case, and capitals only themselves: `makefile` is also `Makefile`, while
  Bazel's `BUILD` is not a script called `build`.
- **What the register is written from** (`criteria.py`). `build(current, modules, inventory)` puts together what the modules
  declare and what Mercury exports. `check(value, modules, inventory, technologies)` says where the register and a
  consumer differ, one line each ([ADR](../../docs/adr/2026-12-30-collect-files-from-one-register-its-consumers-declare.md)).
- **What a file is** (`register.py`, `data/file-formats.json`, schema `daodan/file-formats/v2`). `SOURCES` (extension to
  language, read with symbols), `LINGUIST_NAMES`, `PRESENTATION` and `STACK_SOURCES` (recorded without symbols) and
  `BUILD_FILES` (a build file its name alone tells). It collects nothing: `sources("python")` turns the extensions of a
  language into criteria for the module that declares them.
- **Detection** (`detection.py`): `detect(path, text=None) -> Detection(language, decided_by)`. With `text`, the rules
  of the extension are asked in order on its first `MAX_CHARS` (2,000,000) characters and the first answer decides;
  otherwise the extension decides and `decided_by` is `extension`. `language` is `None` for a file the snapshot does
  not read. `detect_language(path, content=None)` returns the language alone. `linguist_name(path)`,
  `linguist_files(name)` and `linguist_type(name)` answer from the catalogue alone (`Unknown` for a language without a
  type). `unambiguous_formats(path)` returns the single matches by extension and then by file name, ignoring case. The
  app uses that order when choosing file icons.
- **Catalogue check** (`catalog.check(value=None, *, supported=None) -> list[str]`): one line per broken rule of
  register, catalogue and language rules; an empty list when they hold. With `supported`, it also reports where the
  register's languages and that set differ.

## Commands

```sh
daodan formats check
daodan formats build [--gem FILE]
daodan formats criteria [--catalogue FILE] [--check]
python -m daodan.formats check | build [--gem FILE] | criteria --catalogue FILE [--check]
```

`check` prints `linguist-catalog.json: holds` and exits 0, or prints the problems on standard error and exits 1.
`check` compares `data/file-criteria.json` with what the modules declare too, without the release.
`criteria` rewrites that file from the modules, and keeps the scanner's part. With `--catalogue FILE`, the file
`cli.mjs --inventory FILE` wrote, it takes the scanner's part from there. It validates before it replaces the file, and with
`--check` it only compares. `python -m daodan.formats criteria` runs without `daodan.core`, knows no module, and so needs
`--catalogue`. Both print `file-criteria.json: holds` and exit 0, or the problems and exit 1.
`build` rewrites `data/linguist-catalog.json` from the `github-linguist` gem at `catalog.VERSION`, then runs `check`.
Without `--gem` the gem is downloaded over HTTPS only, capped at 64 MiB; in both cases its SHA-256 must equal
`catalog.SHA256`. `daodan formats` passes `daodan.core.languages.SUPPORTED_LANGUAGES` as `supported` and binds Daodan's
SHA-256-pinned tree-sitter loader to `rules.header.PARSER`; `python -m daodan.formats` does neither and loads the C and
C++ grammars from installed `tree_sitter_c` and `tree_sitter_cpp` packages.

## Data files

| File | Holds |
| --- | --- |
| `data/file-criteria.json` | Schema `daodan/file-criteria/v1`, written by `criteria` and never by hand: `scanner` (the release of Mercury) and `criteria`, one line each, with its consumers and their technologies. |
| `data/file-formats.json` | Kept by hand: `languages` (each with `extensions` and `linguist` names), `presentation`, `stack_sources`, `build_files`. |
| `data/linguist-catalog.json` | Schema `daodan/linguist-catalog/v2`, written by `build`: `source` (package, version, URL, SHA-256, file), `extensions` and `filenames` (Linguist's names for each), `types`, and the path expressions `vendor` and `documentation`. |
| `data/language-rules.toml` | Literal content rules (`ts.xml-document`, `sql.oracle-words`): `id`, `extensions`, `language`, `test` (`starts-with` or `contains`), `texts`, optional `ignore-case`, `why`, `source`, and the samples `yes` and `no`. |
| `rules/` | Rules a literal comparison cannot ask, one class each, registered in `rules.CLASSES`: `sql_rowtype.py`, and `header.py` (`.h` as C, C++ or Objective-C from the C and C++ syntax trees). |

## What it never does

It installs and runs no code, grammar or heuristic of Linguist: the gem is read as an archive. A suffix several
Linguist languages list answers all of them, since choosing one takes Linguist's heuristics. It names no environment or
secret file: that is [`daodan.secrets`](../secrets/README.md).

## Changing the data

1. A file a module needs: name it in the module's own `PROJECT_FILES`, beside the code that reads it, then run
   `daodan formats criteria`. The key is a technology of the service registry, or `None` where no single one applies.

   **Example.** Suppose Daodan gains a reader of Tilt. Its module says `PROJECT_FILES = {"tilt": "Tiltfile"}` and the
   command adds the line `"Tiltfile": {"core/premap/tilt.py": ["tilt"]}`. Without the command the tests fail and say that
   `core/premap/tilt.py` asks for `Tiltfile`.
2. A file a rule or reader of Mercury needs: `files`, `extensions` or `reads` of the rule in
   `mercury/src/rules/`. The change that ships the new archive runs `daodan formats criteria --catalogue FILE`.
3. The language of an extension: edit `data/file-formats.json`, then `daodan formats criteria` and `daodan formats check`.
4. A content rule: add a `[[rule]]` card to `data/language-rules.toml`, or a class registered in `rules/__init__.py`,
   with `yes` and `no` samples; then `daodan formats check`. A card outside the schema does not load and the error
   names the field.
5. The Linguist version: change `VERSION` and `SHA256` in `catalog.py`, then `daodan formats build`.

## Tests

`tests/test_file_criteria.py` holds the register: it is what its consumers declare, it lost nothing the lists before it
collected, and no module looks for a kind of file it does not hold. `tests/test_codebase_map_stack_recognition.py`
compares a scan of the project with a scan of the inventoried copy, and names what the second loses.
`tests/test_codebase_map_file_formats.py` holds the rest of the contract: the register and catalogue hold, the package never
imports `daodan.core`, the command runs in a fresh process, the download limits, and every rule on its own samples.
