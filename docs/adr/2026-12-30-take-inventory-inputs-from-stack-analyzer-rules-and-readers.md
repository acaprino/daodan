# Take inventory inputs from Stack Analyzer rules and readers

- **Status:** Accepted
- **Date:** 2026-12-30

## Context

Stack Analyzer sees only the files of the inventory: the stack step stages them, each checked against its hash, and
the scanner reads nothing else. A rule that names a file therefore fires only when the inventory holds that file.

The inventory chose its files from Daodan's register of file formats alone, a list kept by hand. The rules of the
scanner carry their own list of file names, extensions and file-name expressions, and nothing compared the two.
Measured on the catalogue of release `1.27.6-daodan.32` on 30 December 2026: of 321 literal file names and
extensions the rules give, 99 named a file the inventory never recorded. Among them `nginx.conf`, `httpd.conf`,
`Rakefile`, `.dockerignore`, `composer.lock` and the source suffixes of Haskell, Perl, Lua, R, Scala and Zig. The
scanner run alone found each of them; Daodan found none, and no gap said why, because the file was only counted
among the unread ones.

**Example.** A shop builds an image from `Dockerfile.dev`. The Docker reader opens this file even though
no rule identifies the technology from that name alone. Looking only at the rule catalogue kept the reader
from seeing its `FROM` instruction.

## Decision

- The inventory records files selected by the rules and readers of the shipped release through
  [`source_files.is_stack_file`](../../daodan/core/source_files.py), one of the conditions of `is_inventory_path`.
  A file name is compared whole, a suffix with its case, and a compound suffix (`.rs.in`) counts, as the release
  compares them.
- The names are data written from the release's own catalogue, never a list of Daodan's:
  [`stack-analyzer-files.json`](../../daodan/formats/data/stack-analyzer-files.json), produced by
  `daodan formats scanner` ([`daodan/formats/scanner.py`](../../daodan/formats/scanner.py)) from the output of the
  CLI's `--inventory`. It includes the rules and the [selectors shared with the readers](../../stack-analyzer/src/readerInputs.ts).
  `--catalogue` continues to serve the technology registry. A rules-only export is rejected before writing.
- A file-name expression of the release is JavaScript's. It is read with `re` and `re.ASCII`; an expression or a
  flag `re` cannot read fails the check of the data. The release tests some expressions on the path from the
  project's root, which `is_inventory_path` does not know: each is tried on the name and on every trailing part of
  the path. The inventory can so hold a file the rule then does not match, never lack one it does.
- The walk enters the dot folders named by folder rules in addition to configuration directories such as
  `.codesandbox`. Git exclusions, link and size checks still apply. The shared build configuration stays
  limited to the configuration directories. No new files are created for empty directories.
- Three checks keep the two lists together. The
  [Stack Analyzer workflow](../../.github/workflows/stack-analyzer.yml), which runs whenever the scanner, its archive
  or its launcher changes, compares the data with the catalogue of the CLI it builds.
  `tests/test_codebase_map_stack_recognition.py`, part of Verify, asserts that every name of the data is a file
  the inventory records. The manual proof compares evidence and declarations from a direct scan with the
  same scanner on the verified copy. The file-rule tests also check where Daodan places each sign.
- The data is part of the parser fingerprint ([`parser_identity`](../../daodan/core/parser_identity.py)): a new
  catalogue refreshes the snapshots written with the old one.

## Alternatives considered

- **Add the missing names to the register by hand.** Rejected: it is the list that drifted, and each new release
  of the scanner would ask for the same comparison again.
- **Ask the release for its catalogue while listing files.** Rejected: step 1 would need Node and the unpacked
  release, and the inventory would differ where they are missing.
- **Record every walked file.** Rejected: binaries, images and data files would enter the map, and the register
  would stop saying what Daodan reads.
- **Keep the names in the service registry.** Rejected: the registry holds what a technology is called, never its
  signs (`registry_build.check` refuses `signs`).

## Consequences

- A project is recognized from files nothing of Daodan's reads: a row with `language: null`, hashed and never
  parsed, counted under `unread` in the header.
- Upgrading the scanner includes `daodan formats scanner`. The workflow compares the data with the new export.
- A directory exists in the scanner's copy when at least one eligible file lies below it. A folder-only
  sign such as `.circleci/` still produces `evidence_outside_snapshot` at [step 3](../architecture/steps/03-recognize-stack.md).

## Evidence

- [`tests/test_codebase_map_stack_recognition.py`](../../tests/test_codebase_map_stack_recognition.py)
- [Step 1](../architecture/steps/01-list-files.md) and [step 3](../architecture/steps/03-recognize-stack.md)

## Related

- [Recognize the stack from the inventory with Daodan's internal package](2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)
- [Keep the file-format register independent of `daodan.core`](2026-12-11-keep-the-file-format-register-independent-of-daodan-core.md)
- [Leave no project file out for its name](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
