# How many technologies need a version review?

[Tool coverage](README.md#questions) · [Version register](../../docs/upstream-gaps.md#version-support) · [Review plan](../../docs/plans/compatibilita-versioni.md)

## Question

**Example.** The shop uses Next.js 14. The catalog counts Next.js once even if two folders use different
releases. The [route reader](../../docs/upstream-gaps.md#nextjs) needs a separate review for each interface.

How many distinct IDs explicitly identify a tool, framework or library in the current catalog?

## Component

[Service registry](../../daodan/data/service-registry.json) and [build tool mappings](../../daodan/data/build-tools.json)
at [`c4cf550d3`](https://github.com/acaprino/daodan/tree/c4cf550d35a5890cd00fed00594446cdb5c5fd12).

## Method

From the repository root at that revision, read the two JSON files with the Python standard library.

```sh
python - <<'PY'
from collections import Counter
import json
from pathlib import Path
data = Path("daodan/data")
registry = json.loads((data / "service-registry.json").read_text(encoding="utf-8"))
gates = json.loads((data / "build-tools.json").read_text(encoding="utf-8"))
rows = registry["entries"]
print(registry["versions"]["stack-analyser"], len(rows), len({r["id"] for r in rows}))
print(Counter((r.get("category"), r["support"]) for r in rows))
print(len(gates), len({source for sources in gates.values() for source in sources}))
PY
```

## Decision rule

Check that IDs are unique before counting rows. Use the explicit `category` and group by the catalog's
`support` field. Count the mapping keys and distinct source names independently. A source may serve
several tools. Neither count adds technologies to the total.

## Result

On 26 December 2026, Stack Analyzer `1.27.6-daodan.26` had 2,712 rows with 2,712 distinct IDs.

| Explicit category | `full` | `partial` | Total |
| --- | ---: | ---: | ---: |
| Framework | 8 | 205 | 213 |
| Library | 2 | 224 | 226 |
| Tool | 200 | 0 | 200 |
| **Review population** | **210** | **429** | **639** |

Another 766 entries have category `service` and 1,307 have no explicit category.
The build tool file maps 14 keys to 16 distinct source names.

## Limits

This count measures catalog scope. It establishes no version compatibility. The [older adapter inventory](tool-inventory.md)
has its own snapshot and classification. To cover Daodan's tools, also reconcile the preparation, indexing,
observation and launch integrations with the catalog. For each operation, measure the exact combinations
and failures under the [proposed protocol](../../docs/plans/compatibilita-versioni.md#2-prima-misura-con-nextjs).
