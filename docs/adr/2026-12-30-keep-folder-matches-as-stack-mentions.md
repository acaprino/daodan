# Keep folder matches as stack mentions

- **Status:** Accepted
- **Date:** 2026-12-30

## Context

**Example.** The shop keeps `.circleci/config.yml`. Stack Analyzer reports the name of the
directory, even if the file is empty. The stack can show a trace of CircleCI, while the
evidence says nothing about which module runs a pipeline.

The scanner's [file matcher](../../stack-analyzer/src/matchAllFiles.ts) uses `file` for
both files and directories. The inventory records files. Attaching an ordinary file sign
to a descendant would give that file the technology's icon and could assert a service call.

## Decision

[`stack_recognition._signs`](../../daodan/core/stack_recognition.py) keeps exact file matches
first. A directory match requires a file sign from the scanner without a line, a name in
the release's folder selectors, a matching basename or full path and an eligible inventoried
descendant. Use the first such file in lexical order as the site. Keep the directory's
project-relative path in `value` so two ancestors of the same file remain distinct.
The sign has kind `folder` and strength `mentioned`.

A mention never takes the place of a declaration. A rule can name a folder and a file, as Terraform's does with
`.terraform/` and `main.tf`. Stack Analyzer gives one of them for each directory it lists, and it gives the folder only
when the rule matches no file and no extension beside it (since `1.27.6-daodan.35`, 31 December 2026).

## Alternatives considered

- Dropping the sign loses evidence that the verified copy contains the directory.
- Treating it as a declaration would make a folder name sufficient to select readers,
  assign a technology to a module or draw a confirmed use of a service.

## Consequences

An ungrounded directory remains a gap. A mention alone adds no node, package, version,
credential rule or advisory lookup. Other evidence can still declare the same technology.

## Evidence

[Directory comparison](../../benchmarks/stack-coverage/README.md#directory-evidence)
and [placement tests](../../tests/test_codebase_map_stack_recognition.py). For a folder beside a file,
`test_the_real_tool_declares_a_file_beside_a_folder_of_the_same_rule` runs the release on every rule whose file and
folder can stand side by side.

## Related

- [Collect files from one register its consumers declare](2026-12-30-collect-files-from-one-register-its-consumers-declare.md)
- [Recognize the stack from the inventory with Daodan's internal package](2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)
