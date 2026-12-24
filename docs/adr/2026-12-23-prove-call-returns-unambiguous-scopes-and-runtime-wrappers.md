# Prove call-return arrows, unambiguous member scopes, interpolated strings and runtime wrappers

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

When a flow draws both the request and the synchronous reply between two internal nodes (`Caller -> Callee` and
`Callee -> Caller`), `Callee` returns a value across the call without calling `Caller` back, so `_between` found no
forward link `Callee -> Caller` and refused the return arrow.

At the member boundary, nested functions (`create_app.verify_token`) and module- or class-level constants and fields
were rejected when cited by their unqualified name (`path::verify_token`, `path::PUBLIC_KEY`, `path::table_name`), even
when only one symbol of that name existed in the file's non-local scopes. Route paths written as Python f-strings or C#
interpolated strings had no `@hole`/`@fragment` captures in `entry-queries.json`. Test files contributed calls into
`entries.residual`, fixture writes into `flow_paths._write_coverage`, and test-double destinations into `dynamic.join`
conflicts against statically proven product calls, while `python_record.py` unwrapped `__wrapped__` only on plain
Python functions.

## Decision

- `system_map._check_arrow` (`_call_returns`) proves a return arrow `Callee -> Caller` of kind `trasferisce` (or with
  `kind` omitted) from proved `chiama` links `Caller -> Callee`, and `system_levels._code_steps` projects that return
  step in the arrow's direction with `asserts: ["trasferisce"]`.
- `module_records._member` (`_resolve_symbol`) resolves `path::name` to an exact key in `file["symbols"]`, else to the
  single unambiguous `"." + name` suffix in `file["symbols"]`, else to an exact or single unambiguous non-local
  `binding`/`property` declaration in `file["semantic"]` (module, class and namespace scopes only), refusing two or
  more matches as ambiguous without altering `symbol_spans` or `parser_fingerprint`.
- `daodan/data/entry-queries.json` (`strings`) and `entries._string` reconstruct interpolated string holes (`${}`) for
  Python f-strings and C# `interpolated_string_expression` nodes using the shared `@hole`/`@fragment` mechanism,
  rejecting escape sequences under `exact=True`.
- `flow_paths._write_coverage` ignores edges originating in `semantic_store._is_test_path` files (`entries.residual`
  was later removed in `D28.3` as unused in production);
  `dynamic.join` suppresses `conflict: True` when a non-test call site with a statically proven target reaches only
  test-file callables during a recorded run; and `dynamic/python_record.py` (`key_of`) unwraps PEP 362 `__wrapped__`
  callable objects and external closures or callable instances that delegate to a single project callable, excluding
  mocks.

## Alternatives considered

- Per-library tables or framework-specific rules for decorators, caches, task queues or nested factories: rejected;
  they overfit individual projects and violate the golden rule.
- Adding module variables and class fields directly to `symbol_spans`: rejected; it changes `parser_fingerprint` and
  inflates callable outline counts in the App and module briefs.
- Tagging every edge in `flow-links.json` with a new schema field for test origin: rejected; `edge["site"]` and
  `edge["from"]` already carry the source path.

## Consequences

- Synchronous request-response steps between internal nodes verify as `chiama` and `trasferisce` along a directed path,
  working alongside [`_only_read_inputs`](2026-12-23-keep-store-reads-beside-the-directed-flow.md).
- Ambiguous unqualified names (`first.dup` and `second.dup` in one file, or external wrappers holding two project
  callables) fail closed with an explicit ambiguity reason or no unwrap.
- Project-owned callable classes and factory closures without `__wrapped__` keep their own declaration identity at run
  time and are never collapsed into their callees.

## Evidence

- [`docs/concepts/map-model.md`](../concepts/map-model.md#the-ten-step-verbs), «The ten step verbs»
- [`docs/architecture/steps/07-run-and-observe.md`](../architecture/steps/07-run-and-observe.md), «Join»
- [`daodan/core/system_map.py`](../../daodan/core/system_map.py),
  [`daodan/core/module_records.py`](../../daodan/core/module_records.py),
  [`daodan/core/entries.py`](../../daodan/core/entries.py),
  [`daodan/core/dynamic/python_record.py`](../../daodan/core/dynamic/python_record.py)

## Related

- [Keep store reads beside the directed flow](2026-12-23-keep-store-reads-beside-the-directed-flow.md)
- [Take a flow step's verb from the kind of the edge it crosses](2026-12-09-take-a-flow-steps-verb-from-the-kind-of-its-edge.md)
- [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
- [Resolve references lexically only when unambiguous](2026-12-11-resolve-references-lexically-only-when-unambiguous.md)
- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
