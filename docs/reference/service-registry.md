# Service registry

[← Build tools](build-tools/README.md) · [L4 · Tools and catalogs](../README.md#tools-and-catalogs) · [Recognize stack →](../architecture/steps/03-recognize-stack.md)

Browse the [Stack Analyzer and UI catalog](stack-catalog.md) for all technologies or check
[supported workflows](../technology-support.md) for a specific language, build tool or device.
Use the [version register](../upstream-gaps.md#version-support) to check a particular release. The
`versions` field identifies the catalog sources. The `support` field rates the available readers.

Daodan maintains [`service-registry.json`](../../daodan/data/service-registry.json) to name frameworks,
libraries, tools and services on the map. Each entry has an ID and a name. It can also carry a category,
site, mark, UI target and planner card. The [design decision](../adr/2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md)
explains why Daodan owns this data. The sources below supply the inputs for each update.

## Sources of supply

`registry_build.SOURCES` names them; the built file records the version of each in its `versions` field.

| Source | What it supplies | Pinned at | Where the pin is |
|---|---|---|---|
| Stack Analyzer, bundled | Base entries with id, name, type and hosts | [Bundled version](stack-catalog.md) | `VERSION`, `ARCHIVE`, `SHA256` in `daodan/core/stack_analyser.py` |
| Simple Icons | Marks, joined by name | `16.37.0` | `SIMPLE_ICONS` in `daodan/core/registry_build.py` |
| CNCF Landscape | Infrastructure entries: name, site, and a kind and type read from the subcategory | commit `75b47639d132` | `CNCF_COMMIT` in `registry_build.py` |
| Rune Icons Brands | A site where an entry has none, and a mark where no other source gives one | `0.1.0` | `RUNE_BRANDS` in `registry_build.py` |
| `daodan/data/registry-additions.json` | Entries no catalog has, and any field Daodan sets itself | the file in the repository | — |

The licences and attributions of the sources are in
[`REGISTRY-NOTICES.md`](../../daodan/data/REGISTRY-NOTICES.md).

## Additions

A record of `registry-additions.json` names an entry by `id`. With a `name` it makes the entry; without one it adds
to an entry that exists. Any of `name`, `kind`, `type`, `site`, `category` and `surface` it carries replaces the
entry's (`registry_build.apply_additions`); its `mark` or `mark_source` stands where Simple Icons gives no mark
(`registry_build.apply_marks`). `simple_icon` names the Simple Icons slug where the names differ, or is false where the
icon of the entry's name or id is another brand's (`make` is GNU Make, Simple Icons' `make` is Make.com). A person or a model writes a record; `by` notes
which, for whoever maintains the file, and the built registry does not carry it.

## Fields Daodan's code decides

No source and no record writes these two: `registry_build.apply_own_fields` sets them on every build and every
`sync-additions`. `check` refuses a `support` other than the one `registry_build.support` gives, and a `card` that
is missing, wrong, or set where the technology has no card.

| Field | What it says | Taken from |
|---|---|---|
| `support` | How far Daodan supports the entry: `full`, `partial` or `none` | Stack Analyzer's rule, the category and `READERS` (`registry_build.support`) |
| `card` | The technology's [planner card](planner-cards.md): the file of the expert that holds it, from `daodan/core/` | `PLANNING` of the experts in `preparation.TECHNOLOGIES` (`registry_build.cards`) |

The `from` field identifies the source of a name. Entries marked `catalogue_only` preserve
identifiers for older maps and have `support: none`. Stack Analyzer exports this flag as
`catalogueOnly`. Shared readers and parent rules can still supply evidence for other entries.

For a framework or library, `none` means no detection rule, `partial` means detection alone and
`full` adds a dedicated reader. For tools and services, detection alone counts as `full`.
A UI tag identifies a target. Check [launch support](../technology-support.md#interfaces-and-devices)
and [tested controls](../architecture/services/ui-agent/lettori.md#copertura-per-interfaccia) separately.

An entry without a planner card has no `card`. After a card is added or retired, run
`python -m daodan.core.registry_build sync-additions FILE` with a `FILE` that holds an empty list (`[]`): it writes
the links again. A card keyed by a program Stack Analyzer does not recognize has no entry to link it.

## Publishing the catalog

When `registry_build` writes `daodan/data/service-registry.json` in the checkout, it also writes
[stack-catalog.md](stack-catalog.md). Commit both files together. Writing a registry elsewhere leaves
the public catalog alone.

If only the [active UI targets](../../daodan/core/dynamic/app.py) change, run
`python -B -m daodan.core.registry_catalog` to refresh the Markdown from the shipped registry.
Edit the [support guide](../technology-support.md) when language, build, control or device capabilities
change. It describes what a user can do beyond identifying a technology.

## Refreshing the registry

Use the local `stack-catalog` agent in Codex or Claude. The
[shared brief](../../.claude/agents/stack-catalog.md) covers a manual review too.
Work on a short branch from `develop`. Builds and Vitest run on GitHub Actions, the generators and the protocol's Python
tests in a cloud session; locally only when the owner asks in the same request.

1. On each release and at least monthly, compare upstream changes against the pins above. Review
   removals, renames, license changes and collisions. Record the date, old and new revisions and decisions
   in [the upstream register](../upstream-gaps.md#updating-the-stack-recognizer-from-specfy).
2. For detection, follow [the Specfy update protocol](../upstream-gaps.md#updating-the-stack-recognizer-from-specfy)
   or [add a custom rule](../../stack-analyzer/CONTRIBUTING.md#add-a-rule). Keep the stable `tech` ID, also
   when upstream renames it: a changed or removed ID is the owner's decision. Test a positive, a nearby
   negative and the reported location. Vitest snapshots edited by hand are confirmed by the CI run. Review
   step 9 dependency coverage and hand each credential type to [secret-catalog](../../daodan/secrets/README.md#maintenance)
   with the tech ID, its official source and the contexts where the value appears.
   Record the [versions and operations covered](../upstream-gaps.md#maintaining-version-support) for new or
   changed integrations. Keep detection separate from any claim about execution.
   Review the [credential probes](../../benchmarks/secret-detection/README.md#stack-analyzer-credential-probes)
   for each new or renamed technology ID. Update the explicit review groups or add a direct fixture in the
   pull request that ships the archive with the ID: CI compares the shipped CLI, the registry and the reviewed
   IDs, and fails on an ID the shipped CLI lacks. Leave missing evidence in `pending`.
3. For descriptive metadata, change the relevant pin in `registry_build.py` or author a record in
   `registry-additions.json`. Check the `cncf` name or `rune` slug where names differ. Review marks and
   terms in [the notices](../../daodan/data/REGISTRY-NOTICES.md). Use `add-mark` or `add-package-mark`
   for a new mark. Preserve local additions on every upstream refresh.
4. For a runtime change use the [Stack Analyzer workflow](../../.github/workflows/stack-analyzer.yml)
   artifact from the exact revision. Align the archive and launcher pins. Regenerate the registry,
   marks, pipeline data and the [register of the files step 1 collects](../../daodan/formats/README.md#commands) in the
   remote checkout, then inspect technology IDs gained or lost,
   duplicate services, overridden fields, attribution, support and marks. The workflow fails while
   `file-criteria.json` differs from the CLI's `--inventory` export. The `stack-analyzer` artifact
   includes that export as `inventory.json`. Run the workflow manually with `inventory=true` to compare real scans,
   adding `refresh=true` to regenerate the registry and pipeline page in the `scanner-data` artifact.
5. Verify the packed CLI comparison, registry check, affected tests and generated pipeline page. Keep
   the archive, launcher pins, generated data, additions and tests in the same PR and revert them together.

```sh
python -m daodan.core.registry_build build --out daodan/data/service-registry.json
python -m daodan.core.registry_build check daodan/data/service-registry.json
python -m daodan.core.pipeline_tree build
python -m daodan formats criteria --catalogue inventory.json
```

The [command line reference](cli.md) lists the options. A metadata update alone keeps the existing CLI.
