# Benchmarks

[Pipeline](#pipeline) · [Other measurements](#other-measurements) · [Open work](#open-work) · [Historical studies](#historical-studies)

Each score applies to the inputs and revision named on its page. Only the studies
explicitly listed in [Verify](../.github/verify.json) run as part of the development checks.

## Pipeline

**Example.** A shop declares a storage library in the API and imports it only in a test.
The tools can establish that use. The question for the model is what role the library
plays in this module. Count an incorrect change to a correct assignment separately.

| Question | Evidence |
| --- | --- |
| What does the stack recognizer see? | [Stack coverage](stack-coverage/README.md) measures each technology and its location. [Stack Analyzer](../stack-analyzer/benchmarks/README.md) owns the scanner checks. |
| Which files belong to each module? | [Module discovery](module-discovery/README.md) compares ownership and edges. The [Step 4 baseline](step4-baseline/README.md) separates 252 container captures from two fast scans. |
| Which evidence should a model receive? | [Task context](box-context/README.md) compares input selection. [Step 4](step4-value/README.md#in-the-container) compares module classification and interface detection with build data. |
| What role does a package play? | [Indexed references](step4-value/resoconto-stack-2026-12-27.md) link declarations and uses. [B/D results](step4-value/README.md#janura-bd-results) compare two ways to present that evidence. |
| Which service is involved? | [Compose services](service-modules/README.md) links a service to a module. [Service hosts](service-hosts/README.md) studies a caller's destination and configuration. |
| Where does call resolution spend its time? | [SCIP indexing](scip-indexing/README.md) replays one real project at a time through step 5, and says what stays when a part of it fails. |

## Other measurements

| Area | Studies |
| --- | --- |
| Inventory and configuration | [Reference format](format-limits/README.md) · [pnpm versions](pnpm-version/README.md) · [CMake and Meson packages](configure-packages/README.md) · [Tool coverage](tool-coverage/README.md) |
| Execution | [Start recipes](start-recipe/README.md) · [Kubernetes](kubernetes-starts/README.md) · [Container sizing](module-runtime/README.md) · [Recording costs](recording-time/README.md) |
| Windows and interaction | [Windows package](app-on-windows/README.md) · [Native starts](window-starts/README.md) · [Python windows](gui-python/README.md) · [Screens and logins](ui-flows-auth/README.md) |
| Graph and map | [Syntax tree queries](tree-walk/README.md) · [Graph performance](graph-analysis/README.md) · [Projection and layout](codebase-explorer/README.md) · [Project history](project-history/README.md) |
| Containers and network | [Kiri on Linux](kiri-everywhere/README.md) · [Who starts the other WSL distribution](wsl-neighbour/README.md) · [Transparent gateway](transparent-gateway/README.md) · [Tool isolation](whitehat-socket/README.md) · [Browser proxy](zap-proxy/README.md) |
| Data protection | [Secret masking](secret-detection/README.md) · [Exported project files](package-security/README.md) |
| Review and agents | [Reviewer selection](review-dependencies/README.md) · [Interface layers](review-recall/interface-layers.md) · [Blind discovery](blind-discovery/README.md) |

## Open work

- **Functional analysis.** Revisit [semantic modules](semantic-modules/README.md) and
  [map synthesis](map-synthesis/README.md) together after steps 1–8 stabilize.
  The existing graph assembly still runs. The semantic coverage figure needs a recount.
- **No full measurement yet.** [Map tasks](map-tasks/README.md) and
  [review recall](review-recall/README.md) describe their protocols.

## Historical studies

| Status | Evidence |
| --- | --- |
| Earlier stack questions | [Stack review](stack-review/README.md) replays 18 scored logs. Its B/C labels refer to instructions. The later B/D study also changed evidence and batching. |
| Prototypes | [Project model](project-model/README.md) · [Start discovery](start-discovery/README.md) · [AT-SPI](gui-atspi/README.md) · [UI vision](ui-vision/README.md) |
| Release baseline | [Minimum product](minimum-product/README.md) records the gates for v0.1.0. |
| Stopped experiments | [Alizer](alizer/README.md) · [Context retrieval](context-retrieval/README.md) · [Runtime frontiers](frontiers/README.md) · [Review after execution](run-review/README.md) · [Layout tracking](ui-flows-auth/layout.md) |

## Recording a measure

1. Reuse the study for that question. Identify the component, corpus, revision, parameters and decision rule before a run.
2. Keep the inputs, scoring method and evidence needed to reproduce the result. Generate secondary tables from the saved data.
3. Record the date, coverage, cost, failures and limits. Keep interrupted attempts distinct from completed repetitions.
4. Use [GitHub Actions](../docs/development.md#real-proofs) for real runs on the owner's request. Repeat only missing cases.

Modal is retired. Some [modules awaiting conversion](../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal)
still contain scoring or fixture code used by tests. The [earlier snapshot](https://github.com/acaprino/daodan/tree/c3f116eca/benchmarks)
preserves retired launchers and excluded attempts for provenance.
