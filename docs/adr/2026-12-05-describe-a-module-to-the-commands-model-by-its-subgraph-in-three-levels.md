# Describe a module to the commands model by its subgraph, in three levels

- **Status:** Accepted
- **Date:** 2026-12-05

## Context

The `module_commands` task (v5) sent the model the paths of a module's files and let it choose what to read. In a run
on five cases, 10 of the 33 groups of needs it lost were lost because files chosen first had spent the read budget;
across the 13 cases, 7 of the 54 uncovered groups were lost before the model, because the one file that declared them
was longer than the budget. Daodan already holds what a model needs
to place a command (declarations with their lines, signatures, call edges, exports, Compose services, toolchains,
technologies) but sent only paths.

## Decision

The owner's direction: the model reads a subgraph of the module, detailed where it matters, with its meta-information
(stack, libraries, build tools, toolchains, environment), and text only around a line the subgraph points to.
`module_commands` v6 (`daodan/core/delegated_tasks/module_commands.py`, `module_graph.py`) carries it:

- **One call per module** on a text Daodan builds (`prepared`, `module_graph.text`): no file choice, no pieces, no
  `LAST`.
- **Three levels.** Sources never whole: a map (`SKELETON`, entries, edges). Build tool files as a graph of command
  nodes: the module's own nodes with all their lines, those of the folders above cut at `NODE_CHARS`, then a name under
  `also:`. Prose and environment whole: the `README*` files of the root, of each folder above and of the module, each
  line numbered and citable, the root's first and identical for every module of the project (a prefix an engine with a
  cache pays once). Only [checked examples](../architecture/services/secrets-and-masking.md#environment-files-by-name)
  can supply environment file contents. A private file contributes its name only (`ENV:`).
- **More on request.** The other prose files are a list (`PROSE:`), build files with no node another (`MANIFESTS:`);
  which matter the model decides, not a list of names. A request (`read`) gives the module one second call, whose
  answer replaces the first; a request outside the lists is the gap `box_read_dropped`. Prose is what Linguist's
  catalogue types `prose` (`formats.detection`), plus a `README` without a suffix.
- **The answer names a node** (`node`, `args`); `check` takes folder, words and place from the node, whatever the model
  wrote. The status is derived, never the model's: the same invocation is `confirmed`, another `corrected`. For each
  module, kind and surface the best-grounded command stays: node, then cited line, then proposal. A command cited from
  prose passes only if the cited lines write its words.
- **One size limit**, the call's (`CALL_CHARS`, 60,000 characters): what does not fit is left out with a gap that names
  it, and can still be asked for. No per-file cap on README files.

## Alternatives considered

- Paths of whole files for the model to choose (v5): groups were lost to the read budget.
- A per-file cap on README files: rejected; only the call's limit applies.
- A list of document names that matter: rejected; the model asks.

## Consequences

- Measured without a model: 40 of 54 groups have their command in a node shown with its lines, 3 more in a README
  given whole; module texts have a median of 22,048 characters and a maximum of 45,805, none past the limit.
- The text sent grows (1,318,414 characters for the 67 first calls, 556,705 of them repeated prefixes), which is why
  the comparison with the pipeline's task counts non-repeated characters.
- v6 is not the pipeline's task until it passes its promotion gate.

## Evidence

- [`benchmarks/box-context/module-text.md`](../../benchmarks/box-context/module-text.md) and
  [`benchmarks/box-context/command-nodes.md`](../../benchmarks/box-context/command-nodes.md)
- [`tests/test_module_commands.py`](../../tests/test_module_commands.py)

## Related

- [Keep `module_commands` v6 out of the pipeline until it passes its promotion gate](2026-12-06-keep-module-commands-v6-out-of-the-pipeline-until-it-passes-its-gate.md)
- [Let the commands model choose from an index of files what it reads](2026-12-04-let-the-commands-model-choose-from-an-index-what-it-reads.md)
- [Leave no project file out for its name; mask secrets with Secretlint, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
