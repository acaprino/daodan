# Build the service registry from pinned public catalogs and curated additions

- **Status:** Accepted, partially superseded by [Keep the service registry as Daodan's own authored data](2026-12-12-keep-the-service-registry-as-daodans-own-authored-data.md)
- **Date:** 2026-11-12

## Context

The map names the frameworks, libraries, tools and services a project uses. Each needs a name, a type, a site and a
mark, and something must recognize it in the code. A survey of public catalogs on 12 November 2026 found none that
gives all of these. stack-analyser's rules give the type and the signs in code (MIT), but no site and no mark.
Simple Icons gives marks (CC0). The CNCF Landscape gives cloud and infrastructure entries with category and site
(CC BY 4.0). A trial of stack-analyser 1.27.6 on a real project the same day recognized 25 technologies in 1.6
seconds without a model, and missed others its manifests declared: useful, not enough alone.

## Decision

- `daodan/data/service-registry.json` is built by `daodan/core/registry_build.py`, a development tool, from sources
  at fixed versions recorded in its `versions` field (`registry_build.SOURCES`):
  - stack-analyser's rules, the base, which already have the type and the signs; today the catalogue of the fork
    release Daodan runs (`stack_analyser.catalogue`, [Recognize technologies only with the pinned stack-analyser fork](2026-11-21-recognize-technologies-only-with-the-stack-analyser-fork.md));
  - Simple Icons (`SIMPLE_ICONS`), joined by name, for marks;
  - the CNCF Landscape at a pinned commit (`CNCF_COMMIT`), to widen the infrastructure entries with name, category
    and site;
  - `daodan/data/registry-additions.json`, the curated entries and fields the catalogs lack.
- Marks the catalogs lack came later: the owners' official marks, Daodan's own drawings
  ([cloud-service pictograms](2026-11-18-draw-cloud-service-pictograms-instead-of-shipping-provider-icons.md)) and
  Rune Icons Brands ([Rune marks](2026-11-29-use-rune-brand-marks-as-published-until-redrawn.md)).
- A model may propose only what is missing (a site, a type where absent); only what the machine verifies stays
  (additions marked `model`).
- The licences are honoured in `daodan/data/REGISTRY-NOTICES.md`: the MIT notice and the CC BY 4.0 attribution.

## Alternatives considered

- enthec/webappanalyzer (Wappalyzer's continuation): rejected; it recognizes running sites, not code, and its GPL-3.0
  data cannot be copied into a plugin under another licence.
- APIs.guru OpenAPI Directory: left out; it has neither a type nor signs in code.
- tech-stack-analyzer, the Go rewrite of stack-analyser: not adoptable; its GitHub repository answered 404.
- InfraMap: later, for Terraform projects only. cdxgen (`evinse`, `saasbom`): not now; it needs Java 21 and long runs.
  Syft: adds no recognition, since Daodan already reads the manifests.

## Consequences

- Since recognition moved to the stack-analyser fork ([Recognize technologies only with the pinned stack-analyser fork](2026-11-21-recognize-technologies-only-with-the-stack-analyser-fork.md)), the registry keeps the names, types and hosts of its
  rules but no signs: `registry_build.check` refuses `signs` in entries and additions, and a missing technology
  becomes a rule of the fork.
- Raising a source version means rebuilding the registry and its marks (`registry_build.py build`, `check`).
- Entries the catalogs name differently are merged through curated fields (`cncf`, `rune`).

## Evidence

- [Public catalogs of services and external projects](../research/stack-service-catalogs.md)
- [`REGISTRY-NOTICES.md`](../../daodan/data/REGISTRY-NOTICES.md)
- [`tests/test_codebase_map_service_registry.py`](../../tests/test_codebase_map_service_registry.py)

## Related

- [Keep the service registry as Daodan's own authored data](2026-12-12-keep-the-service-registry-as-daodans-own-authored-data.md)
- [Recognize technologies only with the pinned stack-analyser fork](2026-11-21-recognize-technologies-only-with-the-stack-analyser-fork.md)
- [Draw cloud-service pictograms instead of using the providers' icon packages](2026-11-18-draw-cloud-service-pictograms-instead-of-shipping-provider-icons.md)
- [Use Rune Icons Brands marks as published until Daodan redraws them](2026-11-29-use-rune-brand-marks-as-published-until-redrawn.md)
