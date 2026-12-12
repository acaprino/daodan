# Recognize technologies only with the pinned stack-analyser fork

- **Status:** Accepted, partially superseded by [Recognize the stack first, from the inventory alone](2026-11-27-recognize-the-stack-first-from-the-inventory-alone.md)
- **Date:** 2026-11-21

## Context

Knowledge of technologies lived in two places: the rules of stack-analyser (Specfy's Node program that recognizes
frameworks, libraries, tools and services from a project's files; the owner keeps a fork) and Daodan's
`service-registry.json`, which Daodan matched in Python against what its readers found. The fork never ran during an
analysis. The owner asked for "confinement of responsibility, cleanliness, order and a single point of analysis".
Running the fork means a Node runtime on the machine and, at the time, about 3.3 s just to load its rules, and the fast
scan (run at every change, without a container) has to recognize as well as the full one.

## Decision

The owner's decisions of 2026-11-21:

- One recognizer: the fork `acaprino/stack-analyzer-daodan`. It recognizes what the project declares. What the code
  uses without declaring it (an HTTP call to a service with no SDK) is left to the later flow analysis. The registry
  (`daodan/data/service-registry.json`) is a register of names, categories, types, sites, marks and the hosts of the
  fork's catalogue, with no recognition signs. No second recognizer in the product, not even temporarily: comparisons with the old one live in benchmarks.
- The fork recognizes in every scan, fast and full; only its input changes. It reads two inputs: the files it reads by
  itself and the declarations Daodan already has, each with its source (Daodan's readers in the fast scan; Renovate and
  the build tools too in the full scan). Renovate is a source of declarations, not a recognizer.
- Daodan runs a pinned release of the fork (`stack_analyser.VERSION`, `stack_analyser.URL`), checked against
  `stack_analyser.SHA256`, downloaded once with its dependencies inside, unpacked and run with no package install. It
  always runs on the host, outside the container and outside every project, and reads files only: it executes nothing of the project.
- Every sign keeps its source, its file and its line when known. Package, image, action, resource, file and source
  evidence is `declared`; an environment variable is `mentioned`, and so is a URL host, which stays with
  `registry_hosts` (tree-sitter over the sources). A `mentioned` sign never makes a module's technology or a graph node
  (`technologies.derive`).
- A scan replaces only the signs of the sources it ran; the others stay while their file exists, each with the scan
  that made it (`technologies.merge`). A technology stays while it has one sign.

## Alternatives considered

- The fork reads everything by itself, in the container: rejected; the fast scan has no container, so technologies
  would vanish at every change, the fork skipped folders that Daodan analyses, and readers Daodan has would be
  rewritten in the fork.
- Daodan applies the fork's rules in Python: milliseconds and no new requirement; rejected by the owner, because the
  fork always recognizes.

## Consequences

- Daodan's Python checkers of the registry and the commands that wrote recognition signs into
  `registry-additions.json` left the product. A framework or build tool the fork does not know is added to the fork,
  then `stack_analyser.VERSION` is raised ([docs/upstream-gaps.md](../upstream-gaps.md) records the fork).
- As a program Daodan starts on the host, the fork has the test the container rule asks for: a project that sets traps
  which, if executed, leave a mark (`tests/test_codebase_map_host_programs.py`,
  `test_the_real_stack_analyser_runs_nothing_of_the_project`).
- The fork runs in a temporary folder of its own, without the caller's `NODE_*` variables. Daodan now starts it on its
  own pinned Node (`stack_analyser.node`, `daodan/core/indexers/runtime.py` `NODE_VERSION`), so no Node is asked of the
  user.
- An install that fails (no network, no disk) is remembered for the life of the process (`stack_analyser._remembered`):
  later scans return the same gap, whose remedy says to restart Daodan. A failed run (error exit, invalid JSON,
  `stack_analyser.TIMEOUT`) is a `checker_failed` gap, and the next scan tries again.
- The registry is built from the fork's catalogue plus public catalogs ([Build the service registry from pinned public catalogs and curated additions](2026-11-12-build-the-service-registry-from-pinned-public-catalogs.md)).

## Evidence

- [The approved spec of 2026-11-21](https://github.com/acaprino/daodan/blob/96d4dc12c/docs/specs/2026-11-21-stack-dal-fork.md)
  («Decisioni del proprietario», «Strade considerate», «Scelte di chi scrive»).
- [docs/research/stack-project-model-tools.md](../research/stack-project-model-tools.md): stack-analyser against the
  other tools that read project files.

## Related

- [Bind extension evidence to inventoried files and read every inventoried manifest](2026-12-06-stack-and-manifests.md)
- [Build the service registry from pinned public catalogs and curated additions](2026-11-12-build-the-service-registry-from-pinned-public-catalogs.md)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Recognize the stack first, from the inventory alone](2026-11-27-recognize-the-stack-first-from-the-inventory-alone.md) (partially supersedes this decision)
