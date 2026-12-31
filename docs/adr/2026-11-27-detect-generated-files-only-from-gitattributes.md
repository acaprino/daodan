# Detect generated files only from `.gitattributes`

- **Status:** Accepted
- **Date:** 2026-11-27

## Context

The file inventory gives each walked file the first exclusion reason that holds (`vendored`, `generated`,
`documentation`, else `binary`), as metadata for later steps. go-enry gave it, and Daodan replaced go-enry with GitHub
Linguist's own data ([Use GitHub Linguist only as pinned static
data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md)). Linguist's vendored and documentation rules are
data (`vendor.yml`, `documentation.yml`); its content-based detection of generated files (`generated.rb`) is Ruby code.
No ready tool gives `generated` from content on the host without a container: enry's Python binding has no wheel, and
the Linguist gem has native extensions. On the fixtures, the `generated` entries go-enry gave and Linguist's data does
not were 40 lockfiles in 27 projects and 106 files of generated code; lockfiles marked `generated` had removed evidence
from stack recognition.

## Decision

A file is `generated` only where `.gitattributes` says so (`linguist-generated`), read with `git check-attr`
(`file_inventory.excluded`, `ATTRIBUTES`), with no gap for what it cannot tell. Linguist's `generated.rb` is never run.
A lockfile is not `generated` unless `.gitattributes` says so.

## Alternatives considered

- Keep go-enry: it marked lockfiles as generated, which hid evidence from stack recognition.
- enry's Python binding: no wheel.
- The Linguist gem or `generated.rb`: native extensions, and code rather than data.
- A hand-written translation of Linguist's rules: a hand-written reader where the tool is code.

## Consequences

- Accepted by the owner: on the corpus, 786 generated files in 64 projects enter the map as ordinary files.
- A project that marks its generated code in `.gitattributes` has it named in `excluded`; one that does not has it
  read like any source.
- `excluded` is metadata only: Step 2 still reads the files.
- Outside a Git work tree Git reads no `.gitattributes`; where the project holds one, `excluded_unknown` says so.

## Evidence

- [Step 01 · `list_files`](../architecture/steps/01-list-files.md), «Mechanics»
- `benchmarks/project-model/test_excluded_without_enry.py` (removed from the tree; in git history), summarised in
  `docs/plans/refactoring.md` (removed from the tree; `git show d83d58e78:docs/plans/refactoring.md`): the measurement of `excluded` without go-enry and
  «Decisioni del proprietario (27 novembre 2026)»
- [`tests/test_codebase_map_file_formats.py`](../../tests/test_codebase_map_file_formats.py)

## Related

- [Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md)
- [Read lockfiles with OSV-SCALIBR's readers inside Stack Analyzer](2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md)
- [Keep Git and host programs from running code the checkout names](2026-12-11-keep-git-and-host-programs-from-running-code-the-checkout-names.md)
