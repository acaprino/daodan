# Benchmarks

Start with the question you need to answer. Each study owns its inputs, decision rule,
results and limits. A past score describes the revision and corpus on that page.
[Real proofs](../docs/development.md#real-proofs) run on GitHub Actions on the owner's request.
Old launchers [awaiting conversion](../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal)
are historical records only.

## Step 4 · What can the model add?

**Example.** A shop declares a storage library in the API and imports it only in a test.
The tools can establish that use. The question for the model is what role the library
plays in this module. Count an incorrect change to a correct assignment separately.

| Question | Where to look |
| --- | --- |
| What do tools find alone? | [Baseline](step4-baseline/README.md) covers 252 container cases and two fast scans. [Module discovery](module-discovery/README.md) checks ownership and repeatability. |
| What changes with each of the four requests? | [Step 4 comparison](step4-value/README.md) measures interface detection, runnable modules, technology assignments and service addresses. |
| Does the code around a package use help identify its role? | [Indexed use vs source, B/D](step4-value/README.md#does-the-source-of-a-use-show-the-role) follows the [first comparison](step4-value/resoconto-stack-2026-12-27.md). [Original review](stack-review/README.md) used different questions and labels for its variants. |
| Which address does the caller reach? | [Service hosts](service-hosts/README.md#what-does-the-configuration-value-add) separates choosing the configuration keys from interpreting their values. |

[Stack coverage](stack-coverage/README.md) measures recognition before review.
[Compose services](service-modules/README.md) checks which module a service starts.
[Task context](box-context/README.md) compares what the planner and classifiers see.

## Find a study

| Area | Studies |
| --- | --- |
| Inventory and configuration | [Reference format](format-limits/README.md) · [pnpm versions](pnpm-version/README.md) · [CMake and Meson packages](configure-packages/README.md) · [Tool coverage](tool-coverage/README.md) |
| Commands and execution | [Start declarations](start-discovery/README.md) · [Start predictions](start-recipe/README.md) · [Kubernetes images](kubernetes-starts/README.md) · [Container sizing](module-runtime/README.md) · [Trace costs](recording-time/README.md) |
| Isolation and network | [Kiri](kiri-everywhere/README.md) · [Transparent gateway](transparent-gateway/README.md) · [Tool isolation](whitehat-socket/README.md) · [Browser proxy](zap-proxy/README.md) |
| Windows and controls | [Windows package](app-on-windows/README.md) · [Native starts](window-starts/README.md) · [Python windows](gui-python/README.md) · [AT-SPI](gui-atspi/README.md) |
| Interaction | [Screens and logins](ui-flows-auth/README.md) · [Vision](ui-vision/README.md) · [Agent navigation](ui-vision/agent.md) |
| Graph and map | [Syntax tree queries](tree-walk/README.md) · [Graph performance](graph-analysis/README.md) · [Projection and layout](codebase-explorer/README.md) · [Project history](project-history/README.md) |
| Data protection | [Secret masking](secret-detection/README.md) · [Exported project files](package-security/README.md) |
| Review and agents | [Reviewer selection](review-dependencies/README.md) · [Interface layers](review-recall/interface-layers.md) · [Blind discovery](blind-discovery/README.md) |

## Deferred or unmeasured

- **Functional analysis.** Revisit [semantic modules](semantic-modules/README.md) and
  [map synthesis](map-synthesis/README.md) together after steps 1–8 stabilize.
  The existing graph assembly still runs. The semantic coverage figure needs a recount.
- **No full measurement yet.** [Map tasks](map-tasks/README.md) and
  [review recall](review-recall/README.md) describe their protocols.

## Earlier decisions

| Status | Evidence |
| --- | --- |
| Release baseline | [Minimum product](minimum-product/README.md) records the gates for v0.1.0. |
| Superseded environment | [Project model](project-model/README.md) records early starts and deployment profiles. |
| Stopped experiments | [Alizer](alizer/README.md) · [Context retrieval](context-retrieval/README.md) · [Runtime frontiers](frontiers/README.md) · [Review after execution](run-review/README.md) · [Layout tracking](ui-flows-auth/layout.md) |

## Recording a measure

Give each question a component, corpus, parameters and reproducible method. Write the
decision rule before measuring. Report the result with its date, revision, evidence and
limits. Mark stopped experiments at the top. Keep the script and evidence needed to
repeat a result in the repository. For several questions, link their pages from the
study's README.
