# `daodan.formats`

The register of the file formats Daodan accepts, what GitHub Linguist calls each of them, and the rules that decide the
language of a file whose extension several languages share. The package imports nothing from `daodan.core`
([ADR](../../docs/adr/2026-12-11-keep-the-file-format-register-independent-of-daodan-core.md)); Linguist is used only
as pinned static data ([ADR](../../docs/adr/2026-11-27-use-github-linguist-only-as-pinned-static-data.md)).

## Contract

- **Register** (`register.py`): reads `data/file-formats.json` at import and refuses a file whose `schema` is not
  `daodan/file-formats/v1`. It exposes `SOURCES` (extension to language, read with symbols), `LINGUIST_NAMES`,
  `DOCUMENTS`, `PRESENTATION`, `STACK_SOURCES` and `MANIFESTS` (recorded as files, without symbols), `MAKEFILES` (a
  compiled file-name pattern), `BUILD_FOLDERS`, `DEPENDENCY_DIRECTORIES` and `READ_DOT_DIRECTORIES` (the only dot
  directories the walk enters).
- **Detection** (`detection.py`): `detect(path, text=None) -> Detection(language, decided_by)`. With `text`, the rules
  of the extension are asked in order on its first `MAX_CHARS` (2,000,000) characters and the first answer decides;
  otherwise the extension decides and `decided_by` is `extension`. `language` is `None` for a file the snapshot does
  not read. `detect_language(path, content=None)` returns the language alone. `linguist_name(path)`,
  `linguist_files(name)` and `linguist_type(name)` answer from the catalogue alone (`Unknown` for a language without a
  type). `unambiguous_formats(path)` returns the single matches for accepted formats by extension and then by
  file name, ignoring case. The app uses that order when choosing file icons.
- **Stack Analyzer's file names** (`scanner.py`). `names(selectors(export))` combines the rules and reader inputs in
  `data/stack-analyzer-files.json`, and `check(value=None, rules=None) -> list[str]` says what breaks it: a list that
  is not sorted, an expression `re` does not compile and, given the catalogue, any name the two do not share. The
  register reads the data at import and exposes `STACK_FILES`, `STACK_EXTENSIONS`, `STACK_PATTERNS` (compiled with
  `stack_pattern`) and `STACK_FOLDERS`. The snapshot records a file one of them matches
  (`daodan.core.source_files.is_stack_file`,
  [ADR](../../docs/adr/2026-12-30-take-inventory-inputs-from-stack-analyzer-rules-and-readers.md)).
- **Catalogue check** (`catalog.check(value=None, *, supported=None) -> list[str]`): one line per broken rule of
  register, catalogue and language rules; an empty list when they hold. With `supported`, it also reports where the
  register's languages and that set differ.

## Commands

```sh
daodan formats check
daodan formats build [--gem FILE]
daodan formats scanner [--catalogue FILE] [--check]
python -m daodan.formats check | build [--gem FILE] | scanner --catalogue FILE [--check]
```

`check` prints `linguist-catalog.json: holds` and exits 0, or prints the problems on standard error and exits 1.
`check` also checks `data/stack-analyzer-files.json` on its own, without the release.
`scanner` validates the names before replacing that file. With `--check` it only compares.
`daodan formats scanner` asks the installed release (`stack_analyser.inventory_catalogue`).
`python -m daodan.formats scanner` needs `--catalogue FILE`, the file `cli.mjs --inventory FILE` wrote, and so runs
without `daodan.core`. Both print `stack-analyzer-files.json: holds` and exit 0, or the problems and exit 1.
`build` rewrites `data/linguist-catalog.json` from the `github-linguist` gem at `catalog.VERSION`, then runs `check`.
Without `--gem` the gem is downloaded over HTTPS only, capped at 64 MiB; in both cases its SHA-256 must equal
`catalog.SHA256`. `daodan formats` passes `daodan.core.languages.SUPPORTED_LANGUAGES` as `supported` and binds Daodan's
SHA-256-pinned tree-sitter loader to `rules.header.PARSER`; `python -m daodan.formats` does neither and loads the C and
C++ grammars from installed `tree_sitter_c` and `tree_sitter_cpp` packages.

## Data files

| File | Holds |
| --- | --- |
| `data/file-formats.json` | The register, kept by hand: `languages` (each with `extensions` and `linguist` names), `documents`, `presentation`, `stack_sources`, `manifests`, `makefiles`, `build_folders`, `dependency_directories`, `read_dot_directories`. |
| `data/stack-analyzer-files.json` | Schema `daodan/stack-analyzer-files/v1`, written by `scanner` and never by hand: `files` (exact file names), `extensions` (suffixes, case kept), `folders` (folder names, without the slash) and `patterns` (file-name expressions as `{pattern, flags}`), each as the rules of the release give them. |
| `data/linguist-catalog.json` | Schema `daodan/linguist-catalog/v1`, written by `build`: `source` (package, version, URL, SHA-256, file), `extensions` and `filenames` (Linguist's names for each accepted format), `unread_extensions`, `unread_filenames`, `types`, and the path expressions `vendor` and `documentation`. |
| `data/language-rules.toml` | Literal content rules (`ts.xml-document`, `sql.oracle-words`): `id`, `extensions`, `language`, `test` (`starts-with` or `contains`), `texts`, optional `ignore-case`, `why`, `source`, and the samples `yes` and `no`. |
| `rules/` | Rules a literal comparison cannot ask, one class each, registered in `rules.CLASSES`: `sql_rowtype.py`, and `header.py` (`.h` as C, C++ or Objective-C from the C and C++ syntax trees). |

## What it never does

It installs and runs no code, grammar or heuristic of Linguist: the gem is read as an archive. A suffix several
Linguist languages list answers all of them, since choosing one takes Linguist's heuristics. It names no environment or
secret file: that is [`daodan.secrets`](../secrets/README.md).

## Changing the data

1. A format: edit `data/file-formats.json`, then `daodan formats build` and `daodan formats check`.
2. A content rule: add a `[[rule]]` card to `data/language-rules.toml`, or a class registered in `rules/__init__.py`,
   with `yes` and `no` samples; then `daodan formats check`. A card outside the schema does not load and the error
   names the field.
3. The Linguist version: change `VERSION` and `SHA256` in `catalog.py`, then `daodan formats build`.
4. A new Stack Analyzer release: `daodan formats scanner`, in the change that ships the archive. A file name a rule
   needs belongs to its rule in `stack-analyzer/src/rules/`. Export the selectors used by readers through
   `stack-analyzer/src/readerInputs.ts`. Keep the generated data in the same commit as the archive.

## Tests

`tests/test_codebase_map_stack_recognition.py` holds the contract of the scanner's file names: every name of the data
is a file the snapshot records. It compares a direct scan with a scan of the inventoried copy.
`tests/test_codebase_map_file_formats.py` holds the rest of the contract: the register and catalogue hold, the package never
imports `daodan.core`, the command runs in a fresh process, the download limits, and every rule on its own samples.
