# Specifications

[← Check dependencies](../architecture/steps/09-check-dependencies.md) · [L4 · Reference](../README.md#l4--reference) · [Pipeline contract →](pipeline-contract.md)

To inspect the [shop's order request](../concepts/flows-and-links.md#how-sure-is-this-path) in an exported map,
look up `status` on the [relation](visual-envelope.md#relations) and `complete` on the [flow](visual-envelope.md#flows).
The [project file](project-file.md) explains how the App keeps the map across analyses.

Use the [glossary](../concepts/glossary.md) for a term and the [decision records](../adr/README.md) for the
reason behind a rule.

## Normative

The code follows these pages. Where it does not, the difference is listed under «Where the code departs from the
contract» in the [architecture index](../architecture/README.md#where-the-code-departs-from-the-contract).

| Specification | States |
|---|---|
| [Pipeline contract](pipeline-contract.md) | The nine steps and the facts each one owns, how commands are known, the plan, how the App follows the plan, the registries |
| [Module preparation and start](module-preparation-and-start.md) | How one module is prepared, built, tested and started in the container, and what the run reports |
| [Visual envelope](visual-envelope.md) | The fields of `daodan/visual@1`, the map as the App and the explorer receive it |
| [Project file](project-file.md) | How the `.daodan` database preserves identities, revisions, manual edits and conflicts |

[Step 9](../architecture/steps/09-check-dependencies.md) checks dependency versions for known vulnerabilities,
including CVEs. See [current coverage](../architecture/services/security.md#what-the-inventory-covers)
and [planned work on dependency security](../plans/prodotto-minimo/piano.md#09-sicurezza-delle-dipendenze--daodan-sicurezza-dipendenze).

## Implemented experiments

| Available today | What is still being evaluated |
|---|---|
| [AI stack review](proposed/stack-review.md) flags possible assignment errors on request. | The [original comparison](../../benchmarks/stack-review/README.md#result) found no gain. The [current comparison](../../benchmarks/step4-value/README.md#does-the-source-of-a-use-show-the-role) varies the evidence for each package's role. |
| [Service addresses](../../daodan/core/delegated_tasks/README.md#the-hosts-task) can also be reviewed on request. | [Selecting configuration values](../../benchmarks/service-hosts/README.md#what-does-the-configuration-value-add) for each caller without human hints. |
| [Uncertain paths](proposed/uncertain-paths.md) are available through `codebase_map_trace` with `uncertain=true`. | Whether the alternatives and their evidence help a model explain the path. |

## Proposed

The [roadmap](../roadmap.md) tracks priorities and results. The proposals below describe possible changes
to the current contracts.

| Proposal | Proposes |
|---|---|
| [Indexed evidence for module technologies](proposed/stack-review-indice.md) | Link declarations and indexed references before asking about a package's role. Keep registry matches separate. [Indexed evidence](../../benchmarks/step4-value/resoconto-stack-2026-12-27.md) · [Source excerpts](../../benchmarks/step4-value/README.md#janura-bd-results) |
| [AI in one forward analysis](proposed/ia-revisione-cumulativa.md) | Ask for static classifications after step 6 has found the entry points. Compare with [two passes](proposed/ia-due-passate.md). [Implementation plan](../plans/ia-revisione-cumulativa.md) |
| [Version compatibility by operation](proposed/compatibilita-versioni.md) | Show evidence and limits for the versions used by each module. Flag upstream changes for review. [Implementation plan](../plans/compatibilita-versioni.md) |
| [Project guide and review decisions](proposed/guida-e-review.md) | Read a flow through its graph, cards and evidence, then use Mxplain on a single review finding and record a decision. [Implementation plan](../plans/guida-e-review.md) |
| [Reviewing by property](proposed/review-by-property.md) | Ask for a verdict on each relation joined by a key if the benchmark warrants it. |
| [Access and credentials](proposed/access-and-credentials.md) | Recognizing access barriers from protocol signals, passing them the project's way first, then with test credentials a person gives |
| [ZAP passive scan](proposed/zap-passive-scan.md) | A passive proxy inside Kiri. Live capture remains disabled. The [project file](project-file.md#technical_records) defines the saved evidence Daodan can read today. [Implementation plan](../plans/zap-passive-scan.md) |
| [Progress the tools declare](proposed/avanzamento-degli-strumenti.md) | The tools, steps and runs that do not say yet how far they are, and when to add them. The contract and the readers of the others are in the code |
| [Live stream of the exploration](proposed/stream-live-esplorazione.md) | Show in the App the continuous video of the explored app's screen while the exploration works. The video never leaves the computer, is not sent to a model and is not kept |

---

[Reading guide](../README.md#l4--reference) · [What does each step promise? →](pipeline-contract.md)
