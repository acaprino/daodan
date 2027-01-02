# Collect files from one register its consumers declare

- **Status:** Accepted
- **Date:** 2026-12-30

## Context

Every step reads only the files the inventory of step 1 holds, and Stack Analyzer receives only their verified copy. A
file step 1 does not collect is lost for everyone, and nothing says so except the count under `unread`.

Until 30 December 2026 what to collect was written in several places: the register of file formats, kept by hand
(extensions, manifests, dot folders, a build folder); the files exported by Stack Analyzer, in a second JSON; the patterns
of environment files; and constants in `source_files.py` and `tree_scope.py`. Measured on that day they held 576 entries,
55 of them written more than once, and no entry said who needed it. Three kinds of defect came from it:

- **A module asked for a file nobody collected.** 99 of the 321 names and extensions of the scanner's rules never reached
  it. Once those were added, a census of Daodan's own modules found the same defect inside Daodan.

  **Example.** The shop's CI runs `./gradlew test -Pslow`. Daodan's reader looks for the script `gradlew` in the inventory to
  know the command is Gradle's. The script has no extension and no list named it, so the command was dropped in silence.
- **The same file was collected for two reasons in two lists.** `Cargo.lock` was in the hand-kept list and is read by the
  scanner too. Removing it from the first would have looked harmless, and nothing would have said what it broke.
- **A list was true only by care.** The files the scanner's readers open were listed by hand beside the readers. 15 names
  they open were missing from it, `pom.xml` and `pyproject.toml` among them. They worked because the other list had them.

## Decision

- **One register decides what step 1 collects:** [`file-criteria.json`](../../daodan/formats/data/file-criteria.json).
  Each criterion is written once and names every consumer that needs it and, for each consumer, the technologies it needs
  it for. `source_files.is_inventory_path` asks nothing else, and the dot folders the walk enters are read from the same
  criteria (`register.READ_DOT_DIRECTORIES`), with the one exception below for pip.
- **The register is generated, and each need is written where it arises.** A module of Daodan declares the project files it
  chooses in its own `PROJECT_FILES`, beside the code that reads them. Stack Analyzer exports what its rules match and what
  its readers open (`cli.mjs --inventory`): `files` and `extensions` of a rule, and `reads` for a file its code opens. No
  list of either is copied by hand. `daodan formats criteria` writes the register ([`criteria.py`](../../daodan/formats/criteria.py)).
- **A criterion lives as long as one consumer asks for it.** Removing a module removes its name from the criteria it
  shares, and removes the criterion only when it was the last one.
- **A technology in the register explains why a file is collected.** It is never evidence that a project uses it: step 3
  alone recognizes technologies, from the content and the place of the files.
- **What a file is stays apart** in [`file-formats.json`](../../daodan/formats/data/file-formats.json): the language of an
  extension, the presentation formats, the build files a name tells. It collects nothing.
- **What is never collected is decided before the register is asked,** by the walk: what Git ignores, dependency and build
  folders, symbolic links, `.git` and `.daodan`, files over the size limit. No criterion can bring one back. Every row keeps
  its SHA-256. No module declares a file made to hold credentials (`.npmrc`, `.netrc`, keys).
- **A folder is a criterion of its own** (`.meteor/`): the walk enters it and every file directly in it is collected,
  whatever its name, because a rule that recognizes a folder can see it only through a file.
- **Of a dot folder that no criterion names, the walk reads only pip's requirements files that Git tracks,** directly in it
  or in its `requirements/` (`tree_scope.Perimeter._requirements`). pip fixes neither their name nor their folder: a
  command gives the path (`pip install -r .meta/requirements-test.txt`), so no criterion can name the folder. Git tells
  them from what a tool wrote there. [Step 1](../architecture/steps/01-list-files.md#mechanics) has an example.
- **Step 1 runs neither Node nor the scanner.** It reads the committed register.

### What fails when the two drift apart

| Drift | What fails |
| --- | --- |
| A module declares a file and the register was not written again, or the reverse | `tests/test_file_criteria.py` and `daodan formats check` |
| A module looks for a file name, suffix or folder that no criterion covers | `tests/test_file_criteria.py`, which reads the literals of the code from its syntax tree |
| A reader of the scanner opens a file its `reads` do not name | The scanner's own suite, which records every file opened in every test (`stack-analyzer/src/tests/openedFiles.ts`) |
| A rule or reader changes and the register does not | The [Stack Analyzer workflow](../../.github/workflows/stack-analyzer.yml), which compares the register with the CLI it builds |
| The archive changes and the register names another release | `tests/test_file_criteria.py` |
| The scanner says less on Daodan's copy than on the project | The manual comparison of the same workflow, which names everything the copy loses |

## Alternatives considered

- **Join the two JSON files.** Rejected: one file with two hand-kept halves still does not say who needs what.
- **Write the consumers by hand in one JSON.** Rejected: it is a list kept beside the code, the kind that drifted.
- **Let the modules register themselves while step 1 runs.** Rejected: step 1 would load every reader of Daodan, and the
  inventory would depend on which modules an installation has.
- **Read the files from the code alone.** Rejected: a name built from parts, a suffix and a pattern of a tool cannot be
  told apart from other text. The declaration is explicit, and the literals of the code are only its control.
- **Ask the scanner for its files while listing.** Rejected: step 1 would need Node and the unpacked release.
- **Record every walked file.** Rejected: binaries, images and data would enter the map.
- **Enter every dot folder, or name those seen with a requirements file.** Rejected: the first takes Yarn's SDK copies
  (`.yarn/sdks/*/package.json`), agent files and code templates for manifests of the project. The second is a list of the
  projects seen so far.

## Consequences

- Adding a technology is one declaration beside its reader and one command. See
  [Changing the data](../../daodan/formats/README.md#changing-the-data).
- On 30 December 2026 the register holds 803 criteria of 127 consumers. That is more than the 576 entries before it,
  because each module's need is now written even where a wider criterion of another module covered it by chance.
  `tsconfig.json` stays beside `*.json`: when the module that asks for every JSON file goes, the TypeScript reader still
  has its own. A narrow and a wide criterion are two needs, never a duplicate. The same criterion in two spellings is one:
  small letters hold for either case (`cargo.lock` collects `Cargo.lock`).
- The register can collect a file nothing recognizes in the end: a row with `language: null`, hashed and never parsed.
- The set of criteria is part of the parser fingerprint ([`parser_identity`](../../daodan/core/parser_identity.py)):
  when it changes, a snapshot written before is refreshed once. A change of consumers or technologies alone refreshes
  nothing, because it collects the same files.
- An expression of the scanner is JavaScript's and is read with `re` and `re.ASCII`; one `re` cannot read fails the check.
  It is tried on the name and on every trailing part of the path, so the inventory can hold a file the rule then does not
  match, never lack one it does.
- The walk enters a dot folder only when a criterion names it or Git tracks pip's requirements files there. On the 254
  pinned projects the second adds two files, both in `tqdm`. Without them the scanner loses
  [191 signs of 85,693](../../benchmarks/stack-coverage/README.md#what-daodans-copy-loses) in 29 folders nobody names.
  A module names one with a file it reads there (`.docker/Dockerfile`): the walk then enters the folder and every other
  file in it is collected by its own kind. A criterion for the whole folder (`.docker/`) would take any file in it, a key too.
- A file whose name only the content of another file gives (`make -f rules.txt`, the sources of a `COPY`) is not
  collected for that. A module that follows such a reference finds it only when a criterion covers it.
- A directory exists in the scanner's copy when a file lies directly in it or below it.
  [Step 3 places a directory mention on such a file](2026-12-30-keep-folder-matches-as-stack-mentions.md).

## Evidence

- [`tests/test_file_criteria.py`](../../tests/test_file_criteria.py) and its list of the 618 kinds of path the lists before
  the register collected, [`collected-before.json`](../../tests/fixtures/file-criteria/collected-before.json)
- [`tests/test_codebase_map_stack_recognition.py`](../../tests/test_codebase_map_stack_recognition.py)
- [`tests/test_findings_perimeter.py`](../../tests/test_findings_perimeter.py), for the dot folders
- [Step 1](../architecture/steps/01-list-files.md) and [step 3](../architecture/steps/03-recognize-stack.md)

## Related

- [Recognize the stack from the inventory with Daodan's internal package](2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)
- [Keep the file-format register independent of `daodan.core`](2026-12-11-keep-the-file-format-register-independent-of-daodan-core.md)
- [Leave no project file out for its name](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
- [Keep folder matches as stack mentions](2026-12-30-keep-folder-matches-as-stack-mentions.md)
