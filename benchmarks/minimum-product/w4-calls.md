# W4 · The same 20 calls across three waves

22 December 2026 · [Protocol](README.md#same-20-calls-across-w2-w4) · [Graph replay](w4.md#recorded-runs-at-the-original-revisions)

Each pair starts with a direct call followed by a dispatch. Lines refer to the original
[project revisions](cases.tsv). The [site records](results/graph-observed.jsonl) follow this table in order.
They give the full path, project commit, declarations, open alternatives and edge sources. An observed
destination establishes one possibility in one run. A contract or an overridable body alone leaves
the implementation open.

| Site | W2 · Static evidence | W3 · Project destinations observed | W4 · Evidence for a concrete destination |
| --- | --- | --- | --- |
| Ardalis · `AddLoggerConfigs` 6 | 2 candidates | 1 | Run |
| Ardalis · `SendEmailAsync` 13 | 10 candidates | Site not exercised | Open |
| Atuin · `save_raw` 529 | Concrete helper | Timed out | Static |
| Atuin · `entries` 180 | Trait | Timed out | Open |
| chi · `Find` 374 | Concrete receiver | 1 | Both |
| chi · `ServeHTTP` 491 | 4 candidates | 1 | Run |
| cJSON · `cJSON_ParseWithOpts` 1229 | Concrete function | Site not exercised | Static |
| cJSON · `allocate` 199 | Missing occurrence | External allocator | Open, no project edge |
| GeoLibre · `getActiveMapCrs` 93 | Concrete export | Timed out | Static |
| GeoLibre · `fitBounds` 57 | Interface | Timed out | Open |
| JavaPoet · `get` 78 | Concrete method | 1 | Both |
| JavaPoet · `emit` 221 | Overridable body | 6 | Run |
| Klaxon · `convertToJsonObject` 305 | Concrete method | 1 | Both |
| Klaxon · `canConvert` 268 | Interface | 13, including targets outside the example list | Run |
| Linkding · `removeAll` 24 | Concrete function | No suite | Static |
| Linkding · `init` 23 | Overridable body | No suite | Open |
| NormCap · `_copy` 60 | Concrete helper | Site not exercised | Static |
| NormCap · `copy` 41 | Protocol | Site not exercised | Open |
| TinyXML2 · `StringEqual` 731 | Concrete helper | 1 | Both |
| TinyXML2 · `Accept` 787 | Pure virtual declaration | 5 | Run |

| Coverage | W2 | W3 | W4 |
| --- | ---: | ---: | ---: |
| Direct | 9/10 | 5/10 | 10/10 |
| Dispatch | 0/10 | 4/10 | 4/10 |
| Distinct sites | 9/20 | 9/20 | **14/20** |
| Unsupported claims of certainty | 0 | 0 | 0 |

Four sites have both kinds of evidence. Execution covered five of the eleven sites left open
by W2. Six still lack evidence for any concrete project destination. The graph preserved 30
observed targets at nine sites and all the open alternatives. The cJSON hole is in the benchmark
record only. The graph has no occurrence for it. No trial here exercised a conflicting destination.

## Audit trail

- [Static answers](results/native-edited.jsonl) at `5ee420301` and the [review of the original sites](w2.md#calls-d052).
  The replay maps the edited coordinates back to their original locations.
- [Execution records](results/observed-calls.jsonl) carry the Daodan commit and run ID for each project.
  The two [timeouts](pilot.md#retry-of-the-two-lost-streams) leave four sites without evidence.
- [Graph assembly](graph_calls.py) and [saved results at 9ff4a10a2](https://github.com/acaprino/daodan/blob/9ff4a10a2/benchmarks/minimum-product/results/graph-observed.jsonl).
  The [checks](test_edited_calls.py) compare pins, call locations, recorded targets, edge status and unresolved alternatives.
  This comparison reuses those records. The guided web trials do not supply missing suite evidence.
- **Candidate recheck at `fa44b825f` on 24 December 2026 (`D28.6`).** [Edited static indexes](results/native-edited-2026-12-24-candidate.jsonl) ([`ap-rRQSiJVDi3cKntwg5uUI5y`](https://modal.com/apps/alfio-caprino/main/ap-rRQSiJVDi3cKntwg5uUI5y)) and [observed runs](results/observed-calls-2026-12-24-candidate.jsonl) ([`ap-FTAqkBKjqSZYF6IcvzSsZL`](https://modal.com/apps/alfio-caprino/main/ap-FTAqkBKjqSZYF6IcvzSsZL), keeping `atuin` and `geolibre` at their `3,480 s` W3 limit per `DR-D25`) retain **zero unsupported claims of certainty (`0/20`)**, `7/10` static direct links (`atuin`, `chi`, `cjson`, `geolibre`, `linkding`, `normcap`, `tinyxml2`), `4/20` observed sites (`chi` and `tinyxml2` direct + dispatch) and `9/20` union concrete targets (`7/10` direct, `2/10` dispatch). The `5`-site drop vs `14/20` comes from `javapoet` and `klaxon` failing Step 4 pre-map under `mise` `java@latest` (JDK 27, `R-0017`, `4` sites) and `ardalis-cleanarchitecture`'s `FunctionalTests` not starting (`1` dynamic-only direct site).
