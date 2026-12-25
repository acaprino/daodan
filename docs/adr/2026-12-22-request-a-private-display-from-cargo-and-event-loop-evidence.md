# Request a private display from Cargo and event loop evidence

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

A Cargo package can contain a command line tool and a native application.
A package in its resolved dependency graph may come from another target,
a build script or a feature for another operating system. Starting a windowed
program without a display can end the process before the first interaction.

## Decision

For each binary reported by `cargo metadata`, use the binary's entry file
(`_display` in `daodan/core/premap/cargo.py`).
Require an unconditional, direct, non-optional runtime dependency on
`winit` and an unconditional top-level import from its `event_loop`
module. Use Cargo's dependency name and the Rust grammar's bindings,
including grouped imports and aliases. Keep the file, line and imported
path with the inferred desktop surface. An explicit UI assessment can
override this hint.

Reuse the isolated desktop launch and window probe. The Cargo desktop
runtime (`DESKTOP` in `daodan/core/preparation/display.py`) supplies the X11, keyboard and software rendering libraries
that can be opened dynamically. Include the libraries that winit loads
when creating its X11 connection, including Xcursor and XInput2.
The linker cannot list these as required imports of the binary.
Only a visible window establishes
that the application opened. Interaction and test results remain separate.

## Alternatives considered

Preparing a display for every Rust package adds dependencies to unrelated
builds. A lockfile or package-wide scan assigns the same surface to
unrelated binaries. A name taken from a project list cannot handle
a new repository.

## Consequences

A conditional import, indirect helper without a matching entry import,
dependency by local path or unavailable source can leave the surface
unknown. An unused import may request a display unnecessarily.
The reader does not infer a successful launch or a usable control from it.

## Evidence

[Cargo metadata cases](../../tests/test_codebase_map_premap.py) and
[launch comparison](../../benchmarks/minimum-product/pilot.md#rust-window-evidence).
