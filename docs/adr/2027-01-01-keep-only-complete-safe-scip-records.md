# Keep only complete safe SCIP records when a protected value blocks an index

- **Status** Accepted
- **Date** 2027-01-01

## Context

**Example.** A shop uses a common library name as a private setting. The same bytes occur in
one library symbol in the binary index. A checkout helper in an unrelated file can still
provide evidence about the shop's environment reads.

## Decision

The Python and TypeScript indexer adapters opt into a narrow recovery path in
`daodan/core/container.py`. In private staging, `scrubbed` removes the original matching
`out/index.scip`. For inputs up to 64 MiB, `_partial_scip` reads the official protobuf,
requires safe metadata with a named tool and discards whole affected documents, including
other segments for the same path. It omits affected external records and requires a remaining
document with a symbol occurrence. The entire new serialization must pass the same protected
byte check, including values that did not match in the original file.

## Alternatives considered

- Replacing symbol substrings could merge distinct identifiers.
- Removing a single occurrence could hide ambiguity inside a retained document.
- Ignoring short or frequent values could disclose private settings.
- Rejecting every document loses unrelated local evidence.

## Consequences

The derived output carries `scip_records_withheld`. `engine_pass._incomplete_reason` makes
the result partial and prevents promotion into the reusable complete-index cache. Missing
definitions remain gaps. A missing reference cannot establish absence. Recovery failure,
other paths and other binary formats retain the default `output_withheld` behavior.

## Evidence

- [Record filtering and rejection cases](../../tests/test_address_bindings.py)
- [Independent Step 8 protocol and Windows evidence](../../benchmarks/service-hosts/evidence30.md)
- [Tool limits](../upstream-gaps.md)

## Related

- [Resolve calls through one evidence model](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)
- [Mask secrets and environment values](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
