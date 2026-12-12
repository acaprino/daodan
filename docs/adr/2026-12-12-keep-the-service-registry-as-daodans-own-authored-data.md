# Keep the service registry as Daodan's own authored data

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

[Build the service registry from pinned public catalogs and curated additions](2026-11-12-build-the-service-registry-from-pinned-public-catalogs.md)
let a model propose only what the catalogs lack, and kept a proposal only when the machine verified it. The code
does neither. The verifier is gone (`registry_build.py` has no `verify-additions`, `model-input` or `accept`), and
`registry_build.apply_additions` lets any record of `daodan/data/registry-additions.json` replace the `name`,
`kind`, `type` and `site` of an entry a catalog gave. On 12 December 2026 that file held 1185 records, 410 of them
marked `by: model`: 55 add only a site, 155 make an entry no catalog has, and 196 set only the `type` of an entry.

The owner's rule of the same day: the registry is Daodan's own. Where its content comes from is Daodan's business,
and a person or a model authors it.

## Decision

- `daodan/data/service-registry.json` is Daodan's own data. Daodan answers for each entry, whoever wrote it.
- The public catalogs are sources of supply, not authorities. A record of `registry-additions.json` may add an entry
  or replace any field of one a catalog gave, whether a person or a model wrote the record.
- No machine verifier stands between an addition and the registry. `registry_build.check` holds the shape of the
  file; the content is reviewed by reading the change.
- `by` in an additions record is a note for whoever maintains the file. The built registry does not carry it.
- The sources of supply, their pinned versions and how to look for updates are listed in
  [Service registry](../reference/service-registry.md), so the registry can be refreshed from them.
- The pinned versions, the licences and the build stay as the earlier ADR decides.

## Alternatives considered

- Let a `by: model` record fill only absent fields: rejected by the owner. It keeps an authority order among
  sources that the registry does not need, and 196 types would fall back to a catalog's coarser one.
- Bring the verifier back: rejected. Nothing a machine can check says whether a type is the right one.

## Consequences

- A wrong type or site in the registry is Daodan's defect, mended in `registry-additions.json`.
- A source's new release never changes an entry by itself: the registry changes when it is rebuilt and the change
  is read.
- The registry stays outside the rule that a model's output is never a proven fact
  ([Mark each edge with its generators and keep it no more certain than its nodes](2026-12-12-mark-each-edge-with-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)):
  that rule is about what a model says of the analysed project, and the registry says nothing of a project.

## Evidence

- [`daodan/core/registry_build.py`](../../daodan/core/registry_build.py), `apply_additions`, `check`
- [`daodan/data/registry-additions.json`](../../daodan/data/registry-additions.json)
- [`tests/test_codebase_map_service_registry.py`](../../tests/test_codebase_map_service_registry.py)

## Related

- [Build the service registry from pinned public catalogs and curated additions](2026-11-12-build-the-service-registry-from-pinned-public-catalogs.md)
- [Recognize technologies only with the pinned stack-analyser fork](2026-11-21-recognize-technologies-only-with-the-stack-analyser-fork.md)
