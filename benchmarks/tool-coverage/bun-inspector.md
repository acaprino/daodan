# Bun's inspector for recorded tests

## Question

Can Daodan record which project function a `bun test` call reaches, placed in the source files, without changing
the outcome of the tests?

## Component

- `daodan/core/dynamic/javascript_record_bun.sh`, the shim that runs `bun test` under the recorder, and
  `daodan/core/dynamic/javascript_record_bun.cjs`, the recorder.
- `daodan/core/dynamic/javascript.py`, which plans the command.

The decision is in the ADR
[Observe calls with exact recorders injected through the environment](../../docs/adr/2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md).

## Method

Two measures on Modal, in Daodan's container, with Bun `1.4.4`.

1. **The inspector locates a call.** The fixture `tests/fixtures/dynamic/bun-inspector` has a test that chooses at
   run time one of two functions of the same name in two files. The probe compares the exit of `bun test` without a
   debugger with the one observed through Bun's WebKit inspector
   ([protocol](https://github.com/oven-sh/bun/blob/bun-v1.4.4/packages/bun-inspector-protocol/src/protocol/jsc/protocol.json#L1159-L1174)).
2. **Recording without pauses on two projects.** Each project's own command is run as declared and then by step 7
   under the recorder.

   | Project | Commit | Command | Expected call |
   | --- | --- | --- | --- |
   | Elysia | `e212071ad419` | `bun test`, case `returns properties for Object schema` | `test/schema/schema-utils.test.ts:13` to `src/schema.ts:1143` (`getSchemaProperties`) |
   | IDR Exchange Rates | `a439f70bac50` | `npm run test`, which runs `bun test --isolate` | `test/utils/errors.test.ts:7` to `src/utils/errors.ts:34` (`mapErrorToHttp`) |

```sh
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args "tests/test_real_package_build_tools.py -k real_bun_inspector -q" --report benchmarks/tool-coverage/results/bun-inspector.json
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args "tests/test_real_package_build_tools.py -k real_bun_records_calls_without_pausing -q" --report benchmarks/tool-coverage/results/bun-recorded-tests.json
```

## Decision rule

1. The caller and the target match the sources of the call that ran, for each of the two targets, and the test still
   passes.
2. Both runs of each project exit with 0, and the expected call is placed in the sources.

## Result

| Measure | Result | Provenance |
| --- | --- | --- |
| 1. Fixture | `test/calls.test.ts:9` reaches `src/first.ts:1` or `src/second.ts:3`, as chosen at run time. The four runs of `bun test` exit with 0. The positions come from the inline source maps. | [`results/bun-inspector.json`](results/bun-inspector.json), Modal `ap-cudysc2YubeHxMsH7QvoaI` |
| 2. Elysia | 39 sites; the expected call is placed; exit 0 with and without the recorder. | [`results/bun-recorded-tests.json`](results/bun-recorded-tests.json), Modal `ap-SH7eemfT5cgvfhu5WZJcWw` |
| 2. IDR Exchange Rates | 47 sites; the expected call is placed; exit 0 with and without the recorder. | the same |

The results files store lines from 0 (`"line": 12` is line 13) and record no date.

## Limits

- The measure selects one test case on Elysia; the count of sites is of that selection.
- A run the shim cannot observe goes on unrecorded and says so (`DAODAN-BUN-UNOBSERVED`).
