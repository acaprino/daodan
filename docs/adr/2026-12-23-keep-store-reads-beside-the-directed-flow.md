# Keep store reads beside the directed flow

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

**Example.** The shop's stock job reads orders and writes a cache. The orders feed the job, so
following arrows from the job reaches the cache but misses the orders. The person should see the
orders as an input and the cache as the effect.

## Decision

In [`system_map._flow_verdict`](../../daodan/core/system_map.py), keep the direction of every arrow.
For disjoint entries and effects, `_only_read_inputs` allows a node outside their directed paths only
when it supplies at least one read and all its incident arrows are precise, proved `legge` links
from its store keys to path members. Every endpoint must still lie on a path.

Check connectivity without those inputs. Exclude their reads from `_effect_store_proved`.

## Alternatives considered

- Reverse each read. This creates a route into the store and potentially out through another reader.
- Accept any incoming arrow. An unrelated caller or a citation alone could then justify a participant.

## Consequences

Two jobs sharing an input still need a connection of their own. An isolated node, a read chain
outside the path or an imprecise reader leaves the flow incomplete. Event cards still require a
write. No extra link is stored and saved maps are checked again on load.

## Evidence

- [Reference counts and decision rule](../../benchmarks/blind-discovery/README.md#store-reads-beside-a-directed-path)
- [Store and reader checks](../../tests/test_codebase_map_graph_consistency.py)

## Related

- [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
