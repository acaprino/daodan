# Use Rune Icons Brands marks as published until Daodan redraws them

- **Status:** Accepted
- **Date:** 2026-11-29

## Context

After Simple Icons and the owners' official marks, many registry entries still had no mark and some had no site.
Rune Icons Brands (npm `runeicons-brands` 0.1.0) publishes brand SVGs and sites. Its Apache-2.0 licence covers only
the package's code: each logo keeps the licence it was published under, which the package records per brand
(`license`, with the owner's `guidelines` where they exist).

## Decision

- Rune's marks are taken as they are, under the licence the pinned package lists for each slug, to be drawn again by
  Daodan later, as the cloud-service pictograms were (owner's decision of 29 November 2026).
- `registry_build.apply_rune` joins a brand to an entry by name, like Simple Icons, or by the curated `rune` field of
  `registry-additions.json` (a slug, or `false` for none). It gives the entry the brand's `site` when the entry has
  none and the site is a page, and the brand's SVG when neither Simple Icons nor an official mark nor the additions
  give one. The package is pinned at `registry_build.RUNE_BRANDS`.
- The SVG is reduced to drawing (`clean_svg`), clipped to the mark's own box and put in Daodan's tile; the mark stays
  its owner's, as `daodan/data/REGISTRY-NOTICES.md` states.

## Alternatives considered

None recorded.

## Consequences

- The licences of these marks vary per logo; the pinned package's list is the reference.
- Redrawing them is pending work; until then the registry ships third-party marks under their own terms.

## Evidence

- [`REGISTRY-NOTICES.md`](../../daodan/data/REGISTRY-NOTICES.md), «Rune Icons Brands 0.1.0»

## Related

- [Keep the service registry as Daodan's own data, built from pinned public catalogs and its own additions](2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md)
- [Draw cloud-service pictograms instead of using the providers' icon packages](2026-11-18-draw-cloud-service-pictograms-instead-of-shipping-provider-icons.md)
