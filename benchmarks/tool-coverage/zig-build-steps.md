# Zig build steps

## Question

Does Zig itself list the steps of a `build.zig`, so that Daodan gets the targets of a module without reading the
build script and without building?

## Component

`daodan/core/premap/zig.py` (source `zig`) with `daodan/core/preparation/zig.py` (`VERSION`, the pinned toolchain).
The card is [`docs/reference/build-tools/zig.md`](../../docs/reference/build-tools/zig.md).

## Method

- **Tool:** Zig 0.16.0 for Linux x86-64, verified by the SHA-256 of the
  [official index](https://ziglang.org/download/index.json).
- **Projects:**

  | Project | Commit | Expected steps |
  | --- | --- | --- |
  | `mitchellh/libxev` | `05c89fbbb140254510fa812dce1a35c289bec4ca` | `test` ([declaration](https://github.com/mitchellh/libxev/blob/05c89fbbb140254510fa812dce1a35c289bec4ca/build.zig#L141)) |
  | `ziglibs/ini` | `d5b82337a2a61fd5c985e126ab5e8739660a0e94` | `example` and `test` ([declarations](https://github.com/ziglibs/ini/blob/d5b82337a2a61fd5c985e126ab5e8739660a0e94/build.zig#L39)) |

- **Test:** [`tests/test_zig_build_steps.py`](../../tests/test_zig_build_steps.py), in Daodan's container.

```sh
modal run tests/modal_engine_pytest.py --smoke ZIG --args "tests/test_zig_build_steps.py -q"
```

## Decision rule

`zig build --list-steps` exits with 0, shows `install`, `uninstall` and at least the expected steps, and leaves no
`zig-out` folder.

## Result

| Measure | Result | Provenance |
| --- | --- | --- |
| Listing | `libxev` lists `test`; `ziglibs/ini` lists `example` and `test`. Both exit with 0 and leave no `zig-out`. 27.05 s. | [`results/zig-steps.json`](results/zig-steps.json), Modal `ap-YHUsyFv7rLmBCzlj02MSnz` (in the file) |
| Tests through the step | `ziglibs/ini`: 16 of 16 tests pass. `libxev`: the selected run passes 37 of 37; the whole suite passes 107 of 146, with 4 skipped and 35 failed on `PermissionDenied` in `IoUring.init_params`. | [`results/zig-runtime.json`](results/zig-runtime.json), Modal `ap-KKPSWNQ1CHD9qdLyp1fwd9` |
| Build through the runner | `ziglibs/ini`: the pre-map gives 1 build and 1 test; the `zig` family runs `zig build example` offline, exit 0. | [`results/lotto4-jvm-systems.json`](results/lotto4-jvm-systems.json), Modal `ap-UKJqWmDRMp0kf45CgF18uK` |

The results files record no date.

## Limits

- Zig compiles its build runner and evaluates `build.zig` to produce the list
  ([runner](https://codeberg.org/ziglang/zig/raw/tag/0.16.0/lib/compiler/build_runner.zig)): the listing runs in the
  container.
- The list gives the names and descriptions of top-level steps. It gives no line and no dependency of a step:
  Daodan keeps the provenance at the level of the file.
- The text format can cut a name longer than Zig's column.
- `io_uring` is not available in the container, so tests that need it fail.
