# Keep the file-format register independent of `daodan.core`

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

The register of file formats, the Linguist catalogue and the content rules for shared extensions are read by more
than the pipeline: by `daodan.secrets` (environment files by Linguist's `Dotenv`), by the `daodan formats` command
that builds and checks the catalogue, and by many modules of `daodan.core`. The `.h` rule needs Daodan's
sha256-pinned tree-sitter loader, which lives in `daodan.core.languages`.

## Decision

- `daodan/formats/` is a standalone package: it imports nothing from `daodan.core`. The core depends on it, never
  the reverse. It owns `data/file-criteria.json` (`register.py`, written by `criteria.py`), `data/file-formats.json`
  (`register.py`), `data/linguist-catalog.json` (`catalog.py`) and the content rules (`data/language-rules.toml`,
  `rules/`, `detection.py`).
- What the core needs is given to it, never fetched: `daodan formats criteria` passes in the files the modules declare
  ([ADR](2026-12-30-collect-files-from-one-register-its-consumers-declare.md)), and
  `python -m daodan.formats criteria`, which knows no module, takes the scanner's part alone.
- The one core service it needs is injected: `daodan.core.languages` binds its pinned loader to
  `daodan.formats.rules.header.PARSER`. Unbound, `header.py` loads only the installed `tree_sitter_c` and
  `tree_sitter_cpp` packages from outside the working directory, and never downloads a grammar.
- A test enforces the boundary:
  `tests/test_codebase_map_file_formats.py::test_formats_package_is_standalone_and_never_imports_daodan_core`.

## Alternatives considered

None recorded.

## Consequences

- `python -m daodan.formats check` runs without `daodan.core` where the two C grammars are installed.
- `daodan.secrets` can use the format rules without loading the core.

## Evidence

- [`daodan.formats`](../../daodan/formats/README.md)
- [`tests/test_codebase_map_file_formats.py`](../../tests/test_codebase_map_file_formats.py)

## Related

- [Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md)
