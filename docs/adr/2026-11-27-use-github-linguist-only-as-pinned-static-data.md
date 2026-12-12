# Use GitHub Linguist only as pinned static data

- **Status:** Accepted
- **Date:** 2026-11-27

## Context

`list_files` must give a name and a type to the files no Daodan reader reads, and tell vendored, generated and
documentation files from the project's own code. GitHub Linguist is the reference for all of this (MIT). Its data
(`languages.yml`, `vendor.yml`, `documentation.yml`, `heuristics.yml`) is reusable. Its classifier and `generated.rb`
are Ruby code, and the gem has native extensions (on Windows not verified). go-enry, its Go port, has no published
binary and ran only in the container; its Python binding has no wheel. `list_files` runs on the host.

## Decision

- Daodan takes Linguist's data, never its code. `daodan/formats/catalog.py` reads `languages.yml`, `vendor.yml` and
  `documentation.yml` from the `github-linguist` gem at a fixed version (`VERSION`), checked by `SHA256`, as an
  archive: nothing of the gem is installed or run. It writes `daodan/formats/data/linguist-catalog.json`.
- `list_files` uses that catalogue for the name and type of unread files (`unread`) and for the vendored and
  documentation path expressions (`excluded`). Which languages Daodan reads, and how, stays Daodan's register
  (`file-formats.json`), joined to Linguist's names; `daodan formats check` reports where the two disagree.
- A generated file is known only from `.gitattributes` (`linguist-generated`), because Linguist decides it in code
  ([Detect generated files only from `.gitattributes`](2026-11-27-detect-generated-files-only-from-gitattributes.md)).
- go-enry is not used: `list_files` counts the files it does not read by Linguist's names, on the host.
- Updating Linguist means changing `VERSION` and `SHA256` in `catalog.py` and running `daodan formats build`.

## Alternatives considered

- Run Linguist or go-enry: rejected; Linguist's classifier is Ruby code with native extensions, and go-enry has no
  published binary and ran only in the container.
- A reader built on Linguist's data alone, heuristics included: retired; it read 95 C++ headers as C and took 8 to
  48 seconds on malformed files.

## Consequences

- Generated files without a `.gitattributes` mark enter the map as ordinary files ([Detect generated files only from `.gitattributes`](2026-11-27-detect-generated-files-only-from-gitattributes.md)).
- Shared extensions (`.h`, `.ts`, `.sql`) are decided by Daodan's own content rules with samples
  (`daodan/formats/data/language-rules.toml`, `daodan/formats/rules/`), not by Linguist's heuristics.

## Evidence

- [Pre-map tools survey](../research/stack-project-model-tools.md), §2.3 «Language per file»
- [`REGISTRY-NOTICES.md`](../../daodan/data/REGISTRY-NOTICES.md), «Linguist (the catalogue of file formats)»
- [`daodan.formats`](../../daodan/formats/README.md)

## Related

- [Keep the file-format register independent of `daodan.core`](2026-12-11-keep-the-file-format-register-independent-of-daodan-core.md)
- [Read source code with tree-sitter; keep SQL and PL/SQL on declared regex readers](2026-11-27-read-source-code-with-tree-sitter-except-sql-and-pl-sql.md)
- [Detect generated files only from `.gitattributes`](2026-11-27-detect-generated-files-only-from-gitattributes.md)
