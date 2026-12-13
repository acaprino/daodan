# Specifications

A specification states exactly what the code does: fields, types, allowed values, who owns a fact. The meaning of the
terms is in the [concepts](../concepts/glossary.md); the reason behind a rule is in its [ADR](../adr/README.md).

## Normative

The code follows these pages. Where it does not, the difference is listed under «Where the code departs from the
contract» in the [architecture index](../architecture/README.md#where-the-code-departs-from-the-contract).

| Specification | States |
|---|---|
| [Pipeline contract](pipeline-contract.md) | The nine steps and the facts each one owns, how commands are known, the plan, how the App follows the plan, the registries |
| [Project file](project-file.md) | The SQLite format of a `.daodan` file: tables, identity and versions, integrity at save, manual edits and conflicts |
| [Visual envelope](visual-envelope.md) | The fields of `daodan/visual@1`, the map as the App and the explorer receive it |
| [Module preparation and start](module-preparation-and-start.md) | How one module is prepared, built, tested and started in the container, and what the run reports |

## Proposed

Each proposal distinguishes current behaviour from work still under evaluation.

| Proposal | Proposes |
|---|---|
| [Access and credentials](proposed/access-and-credentials.md) | Recognizing access barriers from protocol signals, passing them the project's way first, then with test credentials a person gives |
| [ZAP passive scan](proposed/zap-passive-scan.md) | A passive proxy inside Kiri. Live capture remains disabled. The [project file](project-file.md#technical_records) defines the saved evidence Daodan can read today |
