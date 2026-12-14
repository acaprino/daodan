# Service registry

[← Build tools](build-tools/README.md) · [L4 · Tools and catalogs](../README.md#tools-and-catalogs) · [Recognize stack →](../architecture/steps/03-recognize-stack.md)

The service registry (`daodan/data/service-registry.json`) is Daodan's own list of the frameworks, libraries, tools
and services it can name on a map: for each, an id, a name, a kind, a type, a category, a site and a mark. Daodan
authors it and answers for it ([ADR](../adr/2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md)). This page lists where its content is taken from, so that the
sources can be read again for updates.

## Sources of supply

`registry_build.SOURCES` names them; the built file records the version of each in its `versions` field.

| Source | What it supplies | Pinned at | Where the pin is |
|---|---|---|---|
| stack-analyser, the owner's fork | The base entries: id, name, type, hosts | `1.27.6-daodan.10` | `VERSION`, `URL`, `SHA256` in `daodan/core/stack_analyser.py` |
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
(`registry_build.apply_marks`). A person or a model writes a record; `by` notes
which, for whoever maintains the file, and the built registry does not carry it.

## Refreshing the registry

1. Read the new release of a source and decide what to take.
2. Raise the pin of that source, or write the records in `registry-additions.json` (`daodan registry_build
   sync-additions FILE` merges a list of records and refuses what `check` refuses).
3. Rebuild with `daodan registry_build build --out FILE` and verify with `daodan registry_build check FILE`.
4. Read the difference in the registry before committing it.

The commands and their options are in the [command line reference](cli.md).
