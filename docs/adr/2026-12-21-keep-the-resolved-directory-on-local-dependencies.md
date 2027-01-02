# Keep the resolved directory on local dependencies

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

Several packages can share a name within a repository. A generator template
and a library may even have identical manifests. A resolver working within
one lock can still identify the exact target. Reducing the result to a name
loses that evidence when the module graph combines multiple build scopes.

## Decision

Keep the direct dependency names in `depends_on`. When the same model supplies
an unambiguous directory, retain it under that name in `dependency_roots`.
Resolve such a reference by ecosystem family, package name and project-relative
directory together. If no single module matches, report the gap. A package with
the same name elsewhere cannot satisfy that reference.

The [uv reader](../../daodan/core/premap/uv.py) takes edges from the frozen
tree and directories from the export of that lock. An export alone supplies
no edges. When a name denotes multiple directories within one export, retain
the units and report the ambiguity. The tree cannot disambiguate their edges.

The [Go reader](../../daodan/core/premap/go.py) takes the directory from the
member of the same `go.work` or from the replacement that Go applies. The
[Cargo reader](../../daodan/core/premap/cargo.py) takes it from the `path` that
`cargo metadata` gives for the dependency. A request for a crate that `[patch]`
or `[replace]` takes from a folder has no `path`. There the folder is the one of
the crate that the resolved graph names.

## Alternatives considered

- Prefer the nearest package. Folder proximity cannot recover a resolver's choice.
- Replace dependency names with paths. The package inventory also needs the names
  to distinguish local requests from external ones.

## Consequences

The [graph builder](../../daodan/core/module_derive.py) can use exact references
without reopening project files. Existing unqualified references still use the
model's name or root. This rule establishes a declared link. Evidence of a build
or an execution belongs to the corresponding observation.

## Evidence

- [Two real collisions before and after the change](../../benchmarks/module-discovery/w2/README.md#local-python-targets)
- [Pinned Kiri comparison](../../tests/test_uv_local_paths.py)
- [Ambiguous exports and missing tree](../../tests/test_module_discovery_readers.py)
- [Mismatched package name and folder](../../tests/test_w2_modules.py)
- Modules of one name in [two Go workspaces](../../tests/test_go_workspaces.py) and crates of one name in
  [two Cargo workspaces](../../tests/test_cargo_resolution.py), then
  [with the real tools in Kiri](../../benchmarks/mercury-kiri/native/test_go_cargo.py)

## Related

- [Preserve technical module identity across nested builds](2026-12-21-preserve-technical-module-identity-across-nested-builds.md)
