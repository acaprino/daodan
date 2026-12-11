# Recognize the stack first, from the inventory alone

- **Status:** Accepted
- **Date:** 2026-11-27

## Context

The stack-analyser fork is Daodan's only recognizer ([Recognize technologies only with the pinned stack-analyser
fork](2026-11-21-recognize-technologies-only-with-the-stack-analyser-fork.md)). As designed, the pre-map
(`find_modules`) ran before the stack, and `recognize_stack` sent the fork the pre-map's declarations (packages,
images, Dockerfile bases) and took its perimeter from the pre-map. The stack therefore depended on `find_modules`,
against the pipeline rule that a step knows only what earlier owners wrote ("the files: from `list_files`"), and the
stack could not choose which `find_modules` sources to run.

Measured on the corpus (184 of 186 fixtures), the fork without declarations lost 88 technology entries in 39 fixtures,
and did not name build tools the sources found: CMake 10, .NET 9, Mix 4, autotools 1, sbt 1.

## Decision

- `recognize_stack` runs before `find_modules` and reads only the inventory of `list_files`
  (`RecognizeStack.INPUTS = ("inventory",)` in `daodan/core/pipeline/__init__.py`). The fork receives the files and
  a perimeter taken from the inventory (`stack_recognition.perimeter`: the header's `excluded`, links, and folders that
  hold no inventoried file); it never receives declarations (`stack_recognition.run`). There is no second fork run
  after `find_modules`.
- The build tools the fork names choose the sources of `find_modules` through `daodan/data/build-tools.json`
  (`{registry id: [source NAME, ...]}`, loaded as `premap.BUILD_TOOLS`, applied by `premap._chosen` with a
  `CatalogRouter`). A listed source runs only when a named tool lists it; a source not in the file always runs; with no
  stack record, or when the fork did not run (`tools` is `null`), every source runs.
- What the fork misses without declarations becomes a rule of the fork, never code in Daodan. Fork release
  `1.27.6-daodan.6` added the uncovered build tools (CMake, autotools, .NET SDK, Mix, sbt, Python requirements and
  others) and the rules that compensate the lost declarations.

## Alternatives considered

- Keep the stack after the pre-map, fed with its declarations: rejected; the stack would depend on `find_modules` and
  could not route its sources.
- Run the fork a second time after `find_modules`: rejected; one run, on the inventory.

## Consequences

- The owner accepted, on 2026-11-27, losing the technologies that entered only through pre-map declarations until fork
  release `.6` covered them.
- Technologies are assigned to modules after `find_modules`, by the file that declares them (`technologies.ensure`).
- The fork reads a temporary copy of the inventoried files, each checked against its inventory hash
  (`stack_recognition._scanner_input`), so it sees exactly the inventory.
- Signs found only by a file extension were still dropped, which kept inventoried manifests from their readers; fixed
  on 2026-12-06 ([Bind extension evidence to inventoried files and read every inventoried manifest](2026-12-06-stack-and-manifests.md)).

## Evidence

- [The stack-build-tools benchmark](https://github.com/acaprino/daodan/blob/0baef85/benchmarks/stack-build-tools/README.md)
  (2026-11-27, removed from the tree since): the fork with and without the pre-map's declarations.

## Related

- [Bind extension evidence to inventoried files and read every inventoried manifest](2026-12-06-stack-and-manifests.md)
- [Run the analysis as eight steps with one owner per fact](2026-11-25-run-the-analysis-as-eight-steps-with-one-owner-per-fact.md)
- [Build the pre-map from the build tools' own models](2026-11-14-build-the-pre-map-from-the-build-tools-own-models.md)
- [Recognize technologies only with the pinned stack-analyser fork](2026-11-21-recognize-technologies-only-with-the-stack-analyser-fork.md) (partially superseded by this decision)
