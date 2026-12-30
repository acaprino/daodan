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

## Alternatives considered

- Dropping the sign loses evidence that the verified copy contains the directory.
- Treating it as a declaration would make a folder name sufficient to select readers,
  assign a technology to a module or draw a confirmed use of a service.

## Consequences

An ungrounded directory remains a gap. A mention alone adds no node, package, version,
credential rule or advisory lookup. Other evidence can still declare the same technology.

## Evidence

[Directory comparison](../../benchmarks/stack-coverage/README.md#directory-evidence)
and [placement tests](../../tests/test_codebase_map_stack_recognition.py).

## Related

- [Take inventory inputs from Stack Analyzer rules and readers](2026-12-30-take-inventory-inputs-from-stack-analyzer-rules-and-readers.md)
- [Recognize the stack from the inventory with Daodan's internal package](2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)
