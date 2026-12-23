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

[AI stack review](proposed/stack-review.md) can flag missing or conflicting technology assignments in step 4.
With no engine it records a stub. Its [benchmark](../../benchmarks/stack-review/README.md#result)
did not establish an improvement under the stated decision rule.

## Proposed

Each proposal distinguishes current behaviour from work still under evaluation.

| Proposal | Proposes |
|---|---|
| [Project guide and review decisions](proposed/guida-e-review.md) | Read a flow through its graph, cards and evidence, then use Mxplain on a single review finding and record a decision. [Implementation plan](../plans/guida-e-review.md) |
| [Start recipe](proposed/start-recipe.md) | Describe every start before it runs, say whether it is ready, incomplete or to verify, and keep the prediction beside the outcome. [Plan](../plans/ricetta-avvio.md) |
| [Reviewing by property](proposed/review-by-property.md) | Give each review job the relations the map joins by a key as properties to verify, with a verdict for each and a count beside the files; built only if the benchmark's causes ask for it |
| [Investigating uncertain paths](proposed/uncertain-paths.md) | Give an LLM a bounded subgraph with the alternatives and their evidence, using 0–1 BFS |
| [Access and credentials](proposed/access-and-credentials.md) | Recognizing access barriers from protocol signals, passing them the project's way first, then with test credentials a person gives |
| [ZAP passive scan](proposed/zap-passive-scan.md) | A passive proxy inside Kiri. Live capture remains disabled. The [project file](project-file.md#technical_records) defines the saved evidence Daodan can read today |

---

[Reading guide](../README.md#l4--reference) · [What does each step promise? →](pipeline-contract.md)
