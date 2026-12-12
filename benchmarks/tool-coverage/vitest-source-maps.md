# Source maps of Vitest tests

## Question

When a project's tests run under Vitest (directly or through `ng test`), does the JavaScript recorder place the
calls in the project's source files, with the command the project declares?

## Component

- `daodan/core/dynamic/javascript.py` plans the test command and sets `DYN_TEST_INSPECTOR`.
- `daodan/core/dynamic/javascript_record.js`, the recorder: with `DYN_TEST_INSPECTOR=1` it opens Node's inspector on
  a free loopback port, because some runners attach source maps only when the inspector has an address.

The recorder is described in [step 7](../../docs/architecture/steps/07-run-and-observe.md); the decision is in the
ADR [Observe calls with exact recorders injected through the environment](../../docs/adr/2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md).

## Method

Three measures on Modal, in Daodan's container, on public repositories at pinned commits.

1. **Kind of map with and without an inspector.** `ng test --watch=false` on Ionic Conference App (`bfc859271135`,
   Vitest 5.1.2, Angular 22.3.0) and on JHipster Sample App (`6b000b5d23a3`, Vitest 4.1.11). The probe turns the
   recorder's own opening off (`DYN_TEST_INSPECTOR=0`) and runs the command twice, the second time with
   `--inspect=127.0.0.1:0`. It records the kind of map V8 reports and the sites placed in source files.
2. **A second project, outside Angular.** `npm run test:integration -- tests/e2e/cache.spec.ts` on NestJS Config
   (`c22dd3aa860a8`, Vitest 5.1.2), in both modes, with `VITEST_FS_MODULE_CACHE=false`.
3. **The declared command as step 7 runs it.** `ng test --watch=false` on Ionic and `npm run test:integration` on
   NestJS Config, with the command nodes, the build and the start of Ionic, and a planning test that the listener is
   off when the run shares its network with CI services.

```sh
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args "tests/test_real_package_build_tools.py -k angular_unit_test_source_maps -q" --report benchmarks/tool-coverage/results/angular-source-maps.json
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args "tests/test_real_package_build_tools.py -k vitest_source_maps_place_nest -q" --report benchmarks/tool-coverage/results/nestjs-vitest-source-maps.json
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args 'tests/test_real_package_build_tools.py tests/test_codebase_map_dynamic_javascript.py -k "angular_targets_are or vitest_records_nest or vitest_source_maps_place_nest or tests_run_as_declared_under or recorder_opens_no_inspector or playwright_control_observations_stay" -q' --report benchmarks/tool-coverage/results/vitest-standard-tests.json
```

## Decision rule

1. Every command exits with 0. More scripts with an inline map and more sites in source files with the inspector
   listening confirm that the inspector decides the map. JHipster, on another Vitest version, is the control.
2. Both commands exit with 0; the call `get` at `tests/e2e/cache.spec.ts:27` is absent from the sites of the plain
   command and, with the inspector, is recorded as reaching `lib/config.service.ts:178`.
3. Both declared commands exit with 0 and the recorder places the calls in the sources.

## Result

| Measure | Result | Provenance |
| --- | --- | --- |
| 1. Ionic, Vitest 5.1.2 | Without a listening inspector: 42 scripts with an external map, 0 sites. With it: 42 scripts with an inline map, 1,817 sites in 36 files. All runs exit with 0. | [`results/angular-source-maps.json`](results/angular-source-maps.json), Modal `ap-vCBNDjIZyFs3FRYehN7CWp` |
| 1. JHipster, Vitest 4.1.11 | In both modes: 161 scripts with an inline map, 5,812 sites in 179 files. | the same |
| 2. NestJS Config | Without: 34 scripts with no map, 0 sites. With: 34 inline maps, 184 sites in 17 files; `cache.spec.ts:27` reaches `ConfigService.get` at `config.service.ts:178`. | [`results/nestjs-vitest-source-maps.json`](results/nestjs-vitest-source-maps.json), Modal `ap-n5UjeMAOm2LptoVDPzJhRl` |
| 3. Declared commands | Ionic: 9 command nodes, the build, `ng serve` on port 4200, and `ng test` with 1,817 sites in 36 files, 195 of which reach a function placed in the project's TypeScript. NestJS Config: 2,861 sites in 52 files, with the `cache.spec.ts:27` call placed. | [`results/vitest-standard-tests.json`](results/vitest-standard-tests.json), Modal `ap-7nIxgHbn1NPtd7qtyObEn8` |

The results files store lines from 0: `"line": 26` is line 27. The build log of measure 3 is dated 2026-12-07; the
other files record no date.

Angular 22.3.0 passes the map to Vite as a separate file
([builder](https://github.com/angular/angular-cli/blob/v22.3.0/packages/angular/build/src/builders/unit-test/runners/vitest/plugins.ts#L469-L483)),
and Vitest 5.1.2 puts it back inline in the code it runs only when it finds a listening inspector
([module runner](https://github.com/vitest-dev/vitest/blob/v5.1.2/packages/vitest/src/runtime/moduleRunner/startVitestModuleRunner.ts#L138-L142)).
NestJS Config shows the same with Vitest 5.1.2 outside Angular.

## Limits

- [`results/angular-test.json`](results/angular-test.json) is the comparison without the listener: the same
  `ng test` on Ionic ends with 0 sites and a `nothing_recorded` gap.
- The listener is not opened when the run shares its network namespace with services
  (`tests/test_codebase_map_dynamic_javascript.py`).
