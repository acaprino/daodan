# Keep the service registry as Daodan's own data, built from pinned public catalogs and its own additions

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

The map names the frameworks, libraries, tools and services a project uses. Each needs a name, a type, a site and a
mark. A survey of public catalogs on 12 November 2026 found none that gives all of these. stack-analyser's rules give
the type and the signs in code (MIT), but no site and no mark. Simple Icons gives marks (CC0). The CNCF Landscape gives
cloud and infrastructure entries with category and site (CC BY 4.0). A trial of stack-analyser 1.27.6 on a real
project the same day recognized 25 technologies in 1.6 seconds without a model, and missed others its manifests
declared: useful, not enough alone.

What the catalogs lack, or give coarser than the map needs, Daodan writes in records of its own, and a model wrote
many of them: on 12 December 2026 `registry-additions.json` held 1185 records, 410 of them marked `by: model` (155 set
the `name`, `kind`, `type` and `site` of an entry, 196 set only the `type` of an entry, 55 add only a site). Nothing a
machine can check says whether a type is the right one. The owner's rule of the same day: the registry is Daodan's
own. Where its content comes from is Daodan's business, and a person or a model authors it.

## Decision

- `daodan/data/service-registry.json` is Daodan's own data: Daodan answers for each entry, whoever wrote it.
  `daodan/core/registry_build.py`, a development tool, builds it (`build`) from the sources of supply named in
  `registry_build.SOURCES`, each catalog at a fixed version recorded in the file's `versions` field:
  - the rule catalogue of the stack-analyser fork release Daodan runs (`stack_analyser.catalogue`, at
    `stack_analyser.VERSION`), the base: the id, name, type and hosts of each rule (`_from_rule`), no sign;
  - the CNCF Landscape at a pinned commit (`CNCF_COMMIT`, `cncf_items`), which widens the infrastructure entries: a
    new entry with its name, its site, and a kind and type read from its subcategory (`CNCF_HOSTED`, `CNCF_TYPES`), or
    the site an entry of the same name lacks;
  - Simple Icons (`SIMPLE_ICONS`), joined by name, for marks (`apply_marks`);
  - Rune Icons Brands (`RUNE_BRANDS`), joined by name, for the site an entry lacks and the mark no other source gives
    (`apply_rune`);
  - `daodan/data/registry-additions.json`, Daodan's own records.
- The catalogs are sources of supply, not authorities. A record of `registry-additions.json` with a `name` makes an
  entry; any of `name`, `kind`, `type`, `site`, `category` and `surface` it carries replaces what a catalog gave
  (`registry_build.apply_additions`), and its `mark` or `mark_source` stands where Simple Icons gives no mark
  (`apply_marks`, below), whether a person or a model wrote it. `by` notes which, for whoever maintains the file; the
  built registry does not carry it.
- An entry's mark is the Simple Icons one; else the owner's official mark (`add-mark --url`, or a member of the
  owner's package recorded as `mark_source` by `add-package-mark` and taken out on first use by
  `service_registry.mark_file`) or Daodan's own drawing (`add-mark --own`,
  [cloud-service pictograms](2026-11-18-draw-cloud-service-pictograms-instead-of-shipping-provider-icons.md)); else
  the Rune one ([Rune marks](2026-11-29-use-rune-brand-marks-as-published-until-redrawn.md)).
- No machine verifier stands between an addition and the registry. `registry_build.check` holds the shape of the file
  and of the marks beside it, and refuses `signs` in an entry and `signs` or `wrong_signs` in an addition: recognition
  is the fork's ([Recognize the stack only with the pinned stack-analyser fork, first, from the inventory alone](2026-11-27-recognize-the-stack-only-with-the-stack-analyser-fork-from-the-inventory-alone.md)).
  The content is reviewed by reading the change.
- The licences are honoured in `daodan/data/REGISTRY-NOTICES.md`: the MIT notice of stack-analyser, the CC BY 4.0
  attribution of the CNCF Landscape and the terms of each mark's source.
- [Service registry](../reference/service-registry.md) lists the sources, their pins and how to refresh the registry
  from them.

## Alternatives considered

- enthec/webappanalyzer (Wappalyzer's continuation): rejected; it recognizes running sites, not code, and its GPL-3.0
  data cannot be copied into a plugin under another licence.
- APIs.guru OpenAPI Directory: left out; it has neither a type nor signs in code.
- tech-stack-analyzer, the Go rewrite of stack-analyser: not adoptable; its GitHub repository answered 404.
- InfraMap: not adopted; it serves only Terraform projects and its maintenance is unclear. cdxgen (`evinse`,
  `saasbom`): not adopted; it needs Java 21 and long runs. Syft: adds no recognition, since Daodan already reads the
  manifests.
- Let a `by: model` record fill only absent fields: rejected by the owner. It keeps an authority order among sources
  that the registry does not need, and 196 types would fall back to a catalog's coarser one.
- A machine verifier of the additions: rejected. Nothing a machine can check says whether a type is the right one.

## Consequences

- The registry keeps the names, types and hosts of the fork's rules and no sign; a missing technology becomes a rule
  of the fork.
- A wrong type or site in the registry is Daodan's defect, mended in `registry-additions.json`.
- A source's new release never changes an entry by itself: raising a pin means rebuilding the registry and its marks
  (`registry_build.py build`, `marks`, `check`) and reading the change.
- Entries the catalogs name differently are joined through curated fields of the additions: `cncf`, `simple_icon` and
  `rune`.
- The registry stays outside the rule that a model never writes an edge
  ([Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)):
  that rule is about what a model says of the analysed project, and the registry says nothing of a project. A
  classification the registry gives (`source: registro`) is Daodan's own (`flows.RULE_SOURCES` leaves it out).

## Evidence

- [Public catalogs of services and external projects](../research/stack-service-catalogs.md)
- [`REGISTRY-NOTICES.md`](../../daodan/data/REGISTRY-NOTICES.md)
- [`daodan/core/registry_build.py`](../../daodan/core/registry_build.py) (`SOURCES`, `build`, `apply_additions`,
  `apply_marks`, `apply_rune`, `check`), [`daodan/data/registry-additions.json`](../../daodan/data/registry-additions.json)
- [`tests/test_codebase_map_service_registry.py`](../../tests/test_codebase_map_service_registry.py)

## Related

- [Recognize the stack only with the pinned stack-analyser fork, first, from the inventory alone](2026-11-27-recognize-the-stack-only-with-the-stack-analyser-fork-from-the-inventory-alone.md)
- [Draw cloud-service pictograms instead of using the providers' icon packages](2026-11-18-draw-cloud-service-pictograms-instead-of-shipping-provider-icons.md)
- [Use Rune Icons Brands marks as published until Daodan redraws them](2026-11-29-use-rune-brand-marks-as-published-until-redrawn.md)
- [Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
