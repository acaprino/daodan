# Offer local setup scripts by citation and content

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

A suite may need generated fixtures or downloaded resources. Package
installation alone cannot describe this requirement. The same shell
command in a README can also be an example or an operation the reader
does not intend to run.

## Decision

Use the existing preparation offers and execution steps for setup. A
Markdown README can offer a single literal invocation of `sh` or `bash`
with a local script. Require an indented or fenced code block, a
relative file in the snapshot below the documenting folder, and no
other arguments, redirects or chained commands. Read syntax using
the pinned Markdown and Bash grammars. Never infer commands from prose.

Keep the README location on the offer. Bind the selection to its
folder, command, citation and the script's source digest. Recompute
against the current snapshot before using a saved choice. An offer
is off by default for tests and starts. A chosen command runs as
project code in Kiri and follows the same network and failure policy
as other selected steps. An unreadable manifest or a failed step
keeps its diagnostic.

A CI prerequisite still belongs to its suite. A declared Compose
service remains a service with a separate lifetime and selection.
Do not turn a service into a shell command or a technical module
solely to express a dependency. A model suggestion must still pass
the existing command validation. It grants no authorization. The `commands`
validator can attach a recommendation to the same optional offer after
checking the folder, arguments, citation, quoted command and reason.
Only the documentation reader supplies the content identity. A changed
script loses the recommendation, even if the command text stays the same.
This path cannot introduce another command or preselect a step.

## Alternatives considered

- Inferring a command from the prose of a README: rejected; an example is not an operation the reader means to run.
- Turning a Compose service into a shell command or a technical module to express a dependency: rejected; a service
  keeps its own lifetime and selection.
- Taking a model's suggestion as authorisation: rejected; it passes the same command validation and preselects
  nothing.

## Consequences

Changing the cited file at a fixed path invalidates the choice. The
digest covers the script itself. It does not describe every input the
script may read, so isolation remains necessary. Nonliteral examples
and unrecognized script forms supply no runnable evidence.

## Evidence

- [`daodan/core/premap/documented_setup.py`](../../daodan/core/premap/documented_setup.py) (the documentation reader),
  [`daodan/core/preparation/system_packages.py`](../../daodan/core/preparation/system_packages.py) (`script_option`)
- [Selection tests](../../tests/test_documented_preparations.py) and
  [isolated preparation tests](../../tests/test_findings_requirements.py)
- [Optional setup in a local script](../../benchmarks/minimum-product/w3.md#optional-setup-in-a-local-script)
