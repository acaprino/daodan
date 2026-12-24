# Keep the reference registers separate from execution

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

A reference can describe multiple launches in the same folder, test variants, an IDE profile or a deployment
action. The stated-command log has one current command per slot and participates in the user's trust decisions.

## Decision

`tests/references/project_files.py` writes the [registers](../specs/project-file.md#the-apps-file-and-a-corpus-cases-file)
as versioned, read-only `reference` records. The generator strips literal settings, account names and copied
source fragments from registers and uses the offline secret scanner. It never reads `secrets.json`.
Only the corpus vocabulary admits declared deployments, checks and upkeep. Local execution stays under the existing approval rules.

## Alternatives considered

Using the command log would conflate alternatives and attribute declarations to an operator.
Leaving the registers in sidecar files would lose the evidence when opening a single project.

## Consequences

The existing record API exposes the registers. Regeneration is required for older examples.
Layer 1 compares their contents and checks for execution choices. A reference remains a draft.

## Evidence

[Reference checks and scope](../reference/reference-corpus.md#the-layers-verify_corpuspy) and
[writer tests](../../tests/references/test_project_files.py).

## Related

[Keep stated commands and trust only approved ones](2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md)
