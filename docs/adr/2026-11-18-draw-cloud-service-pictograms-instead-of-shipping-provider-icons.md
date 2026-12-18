# Draw cloud-service pictograms instead of using the providers' icon packages

- **Status:** Accepted
- **Date:** 2026-11-18

## Context

Each registry entry for a service of AWS, Azure or Google Cloud needs a mark. Until 18 November 2026 Daodan fetched
the providers' own icon packages at first use and never shipped them. The terms of those packages speak of
diagrams and documentation, not of redistribution, so Daodan could not put their files in `daodan/data/marks/`.

## Decision

- The mark of every AWS, Azure and Google Cloud service in the registry is a pictogram Daodan draws from nothing, on
  Daodan's tile, in the colours of the provider's own icon for that service. No path of a provider's icon is in it,
  and none is the provider's icon or logo.
- These entries are records of `daodan/data/registry-additions.json` with `by` `daodan`; a drawing enters with
  `registry_build.py add-mark ID SVG --own` and is listed in `daodan/data/REGISTRY-NOTICES.md`. They are 90: 47 AWS,
  14 Azure, 29 Google Cloud.
- The service names remain their owners'.

## Alternatives considered

- Ship the providers' icon packages in `daodan/data/marks/`: not allowed; their terms speak of diagrams and
  documentation, not of redistribution.
- Keep fetching them at first use, as until 18 November 2026: replaced by the drawings; the sources record no
  further reason.

## Consequences

- The pictograms look like the providers' icons only by colour and subject: they are not the official icons.
- A new cloud service needs a new drawing before it has a mark.
- The same approach is the target for other marks taken provisionally
  ([Rune marks](2026-11-29-use-rune-brand-marks-as-published-until-redrawn.md)).

## Evidence

- [`REGISTRY-NOTICES.md`](../../daodan/data/REGISTRY-NOTICES.md), «Daodan's pictograms of the cloud services»

## Related

- [Keep the service registry as Daodan's own data, built from pinned public catalogs and its own additions](2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md)
- [Use Rune Icons Brands marks as published until Daodan redraws them](2026-11-29-use-rune-brand-marks-as-published-until-redrawn.md)
