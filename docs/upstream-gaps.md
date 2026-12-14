# Official tools: upstream gaps and what Daodan does

[← Gap kinds](reference/gap-kinds.md) · [L4 · Tools and catalogs](README.md#tools-and-catalogs) · [Languages and tools →](reference/languages.md)

Daodan takes each fact from the official tool of the analysed technology, at a pinned version and hash. This page is the
register of the places where such a tool has a measured defect: Daodan either builds the tool from the owner's fork that
carries the fix, or declares the gap, or sets a parameter for a range of versions. The versions in use are in
[`reference/languages.md`](reference/languages.md).

## Register of forks and gaps

One row for each difference between the official tool and what Daodan runs. Every row is checked again at each release
of the tool and at least once a month; whoever checks updates the date.

| Tool | What is missing | What Daodan does | Upstream | Last checked | Removed when |
| --- | --- | --- | --- | --- | --- |
| CPython through 3.12 | In Kiri, `os.cpu_count()` reports all 20 host CPUs even when affinity allows four. A pool sized from that count can exhaust the container's memory. | Keep affinity and set the native worker limits for uv builds and pytest-xdist auto mode. Pass `PYTHON_CPU_COUNT` to interpreters that support it. Arbitrary pools on older Python can still count the host. | [CPython added the override in 3.13](https://docs.python.org/3/using/cmdline.html#envvar-PYTHON_CPU_COUNT) | 13 December 2026 on CPython 3.12.3, Kiri [module tests](../tests/test_codebase_map_dynamic_app.py) | When all supported project interpreters accept the override |
| Specfy stack-analyser | Declared dependencies do not cover the imports of Python GUI libraries, among them Tkinter of the standard library | Runs the owner's fork (`VERSION`, `URL`, `SHA256` in `daodan/core/stack_analyser.py`), which reads imports from the syntax tree and gives file and line. Checked on IDLE, CustomTkinter and Fluent-M3U8 | [Fork release 1.27.6-daodan.10](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.10) | 13 December 2026 | An upstream release recognizes these imports without a manifest and gives their position |
| Specfy stack-analyser 1.27.6 | The [dependency tuple](https://github.com/specfy/stack-analyser/blob/main/src/types/index.ts) loses the declaring file and environment marker when components merge and can retain private Git URLs | The fork records constraints at their source before lock resolution. Daodan reads declarations from the safe projection with `--evidence-only` and reuses them in the [pre-map](../benchmarks/box-context/dependency-sources/README.md) | [Fork release 1.27.6-daodan.12](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.12) | 13 December 2026 | Upstream can omit raw tuples and preserve file, constraint and condition for declarations including packages outside the catalogue |
| Specfy stack-analyser [1.27.6 Rust and PHP readers](https://github.com/specfy/stack-analyser/blob/v1.27.6/src/rules/spec/rust/component.ts) | A Cargo declaration has no table, target, alias, inheritance or line, the workspace's shared table is not declared, and Composer's platform packages (`php`, `ext-*`) come out as packages | [Fork .17](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.17) declares each Cargo table with `group`, `target`, `alias`, `inherited` and the line of the bundled TOML grammar (an inherited crate whose shared table is out of reach keeps its key as the name), and leaves out Composer's platform packages with Composer's own pattern. Daodan takes them from the stack step and no longer reads Cargo.toml for packages | [Fork PR 1](https://github.com/acaprino/stack-analyzer-daodan/pull/1), [audit](../benchmarks/box-context/dependency-sources/build-units-audit.md) | 13 December 2026 | Retire when an upstream release declares Cargo tables with these fields and omits platform packages |
| Specfy stack-analyser [1.27.6 CLI](https://github.com/specfy/stack-analyser/blob/v1.27.6/src/cli.ts) | The public CLI has no sited host projection. The prior fork's CLI omitted the mentions computed in its payload | [Fork .15](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.15) supplies parsed HTTP(S) sites, isolated dynamic candidates and bounded reasons in the same scan. Only a simple interpolation with a unique catalogue match qualifies. Unknown hosts remain unresolved. Daodan verifies the catalogue pair, inventory and line. Ruby and Dart are inventoried for the fork without symbol extraction | [Fork change](https://github.com/acaprino/stack-analyzer-daodan/compare/cddcda6f...3a950867), [replay](../benchmarks/service-hosts/README.md) | 13 December 2026 | Retire the fork change when upstream provides equivalent structured, offline sites without exposing URLs. |
| [scip-clang v0.4.1](#scip-clang) | Symbols declared in an `extern "C"` block | Declared gap (`EXTERN_C` in `daodan/core/indexers/clang.py`) | Issue [#544](https://github.com/sourcegraph/scip-clang/issues/544); PR [#548](https://github.com/sourcegraph/scip-clang/pull/548) by a third party, open, with a comment of ours | 9 December 2026: not merged, absent from v0.4.3 | A release contains #548 |
| scip-clang v0.4.1 | The kind of a symbol: `SymbolInformation.kind` is always 0 | Worked around: the kind is read from the suffix of the SCIP descriptor (`code_graph.node_kind`), and a type defined only in C files is a value (`classify` in `daodan/core/indexers/clang.py`). A C++ `typedef` used in a cast stays callable | No issue and no PR found (searches "kind SymbolInformation", "symbol kind", "UnspecifiedKind"); no issue of ours opened | 9 December 2026: on `main` neither `indexer/Indexer.cc` nor `SymbolFormatter.cc` writes the `kind`; the latest release is v0.4.3 | A release writes the `kind`: Daodan reads that |
| [scip-dotnet 0.2.16](#scip-dotnet) | Names with type arguments | The owner's fork: branch `daodan-0.2.16` of `acaprino/scip-dotnet`, commit `35d118a0e6d3` (`COMMIT` in `daodan/core/indexers/csharp.py`) | PR [#138](https://github.com/sourcegraph/scip-dotnet/pull/138) by a third party, open, with a comment of ours | 9 December 2026: not merged, no review; `main` lacks `VisitGenericName` and `CandidateSymbols` | A release contains #138 and #140 |
| [scip-dotnet 0.2.16](#scip-dotnet) | Method groups passed as `Delegate` | The same commit of the fork | PR [#140](https://github.com/sourcegraph/scip-dotnet/pull/140) by the owner, from branch `method-group-candidate` of `acaprino/scip-dotnet` | 9 December 2026: open, no review | As above |
| [Noir 1.5.0](#noir) | The prefix of an Express router mounted with `app.use("/api", apiRouter)`, when the routes are registered by a function in another file that receives the router as an argument: 312 routes of `anything-llm` without `/api` | Nothing: the route keeps Noir's path. No patch and no gap in the product ([ADR](adr/2026-12-09-leave-noirs-lost-express-mount-prefixes-to-an-upstream-release.md)) | No issue of ours. On `main`, after v1.5.0, unreleased fixes near this case (among them PR [#3587](https://github.com/owasp-noir/noir/pull/3587) and [#3612](https://github.com/owasp-noir/noir/pull/3612)); not tested whether they cover it | 9 December 2026: v1.5.0 is the latest release | A Noir release gives the prefix on `anything-llm`; if it still does not, the issue is opened upstream |
| Renovate 44.239.1 | The pnpm of a `pnpm-lock.yaml` without `packageManager`: the extraction (`--dry-run=extract`) derives the npm and Yarn constraints from the lockfile format (`extractedConstraints`, `extract/post/locked-versions.ts`), and the pnpm one only when Renovate rewrites a lockfile (`getConstraintFromLockFile`, `extract/pnpm.ts`) | A hand-written table of one row (`PNPM_LOCKS` in `daodan/core/preparation/node.py`: lockfile format 6 gives pnpm 8); measured in [`benchmarks/pnpm-version`](../benchmarks/pnpm-version/README.md) ([ADR](adr/2026-12-10-choose-the-pnpm-version-from-corepack-then-engines-then-the-lockfile.md)) | No issue of ours, and existing ones were not searched; to propose: the extraction reports `extractedConstraints.pnpm` | 9 December 2026: source read at tag 44.239.1 | The extraction of a release reports the pnpm constraint from the lockfile: Daodan reads it there and removes `PNPM_LOCKS` |
| npm query (the npm bundled with Node) | npm reads its own lockfile and the `workspaces` of a `package.json`, not those of another manager: in a pnpm (`pnpm-workspace.yaml`, `pnpm-lock.yaml`), Yarn (`yarn.lock`) or Bun workspace it gives no members and no `workspace:` link between units. Not a defect of npm, which does not claim them | A `model_partial` gap names the manager and the folder, in place of the npm lockfile the person could not supply (`read` in `daodan/core/premap/npm.py`) | None: the official source is each manager's own model, to read in the container (intervention I7 of the 13 December 2026 review) | 14 December 2026 | The pre-map reads the members and links of each manager from that manager's own model |
| Next.js < 16.5.0 | The number of build processes follows `os.cpus()`, the CPUs of the machine, not those given to the step (`experimental.cpus` in `dist/server/config-shared.js`): 19 processes in 10 GB for the chakra-ui site, killed by the kernel (measured 10 December 2026, Modal run `48664368662`, in [`benchmarks/module-runtime`](../benchmarks/module-runtime/README.md)) | A version rule of the Node specialist (`VERSION_RULES` in `daodan/core/preparation/node.py`): for a module whose `next` is in that range the step sets `CIRCLE_NODE_TOTAL` to the CPUs given plus one, the variable the same file reads before `os.cpus()` ([ADR](adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)) | Fixed upstream: from 16.5.0 Next.js counts `os.availableParallelism()`. No issue of ours | 11 December 2026: read the published packages 14.0.0, 15.0.0, 16.0.0, 16.4.6 (`os.cpus()`), 16.5.0 and 16.5.1 (`availableParallelism`) | Never: the range is closed and holds for projects pinned to those versions. The check is that a new major does not go back to `os.cpus()` |

**How a row is checked.** Read the state of the pull requests and the notes of the latest release. To know whether a fix
is in the code without trusting the notes: for scip-clang, `LinkageSpecDecl` is absent from the list of unhandled cases
in `indexer/SymbolFormatter.cc`; for scip-dotnet, `ScipDotnet/ScipCSharpSyntaxWalker.cs` has `VisitGenericName` and
reads `CandidateSymbols`. For Noir, run the `anything-llm` measurement again with the new release and count the routes
that start with `/api`.

**How Daodan moves to the official release.** scip-clang: raise `VERSION` in `clang.py` to the release with the fix and
remove `EXTERN_C` with its test. scip-dotnet: set `VERSION`, `COMMIT` and the address and hash of `SOURCE` in
`csharp.py` to the official release (`sourcegraph/scip-dotnet`) and delete the fork's branch; if the release holds only
one of the two fixes, the fork restarts from that release with the other alone. In both cases the proof is the
measurement on Modal named in the notes below (tinyxml2, eShop): the same numbers without Daodan's fix.

## Manifest coverage

These gaps concern the models and grammars available to the pre-map. They require no tool fork.

| Manifest | What is missing | What Daodan does | Upstream | Last checked | Removed when |
| --- | --- | --- | --- | --- | --- |
| `*.cabal` | Package name and build dependencies (`name`, each component's `build-depends`, conditionals included) | A unit without a name and a `manifest_partial` gap (`_cabal` in `daodan/core/build_units.py`). The official reader is the Cabal library (`cabal`), which needs GHC in the container and is no pre-map source; tree-sitter-language-pack 1.13.5 has `haskell` and no Cabal grammar | None: a coverage limit of Daodan | 12 December 2026: `_supported_languages.py` of tree-sitter-language-pack 1.13.5 | A Cabal model runs in the container, or the pinned pack carries a Cabal grammar |
| `dune-project` | Project name (the top-level `name` stanza) | A unit without a name and a `manifest_partial` gap (`_dune` in `daodan/core/build_units.py`). The official reader is `dune describe`, which needs OCaml and Dune in the container and is no pre-map source; the pack has no Dune grammar, and its S-expression grammars (`scheme`, `commonlisp`, `racket`) lex other languages, not Dune's atoms, `%{…}` forms and comments | None: a coverage limit of Daodan | 12 December 2026: as above | A Dune model runs in the container, or the pinned pack carries a Dune grammar |
| `deno.json`, `deno.jsonc` | The package and version of an `npm:`, `jsr:` or URL import specifier | JSON and JSONC give the name, the workspace members, the aliases and local import maps; each `npm:`, `jsr:` and URL import is a `deno_specifier_unread` gap and no package (`_deno` in `daodan/core/build_units.py`). Deno's own reading (`deno info --json`) runs Deno and resolves the specifiers over the network, and is no pre-map source | None: a coverage limit of Daodan | 12 December 2026 | A Deno model in the container reports the package and version of each alias |

## Version rules: how they are maintained

A specialist (a module of `daodan/core/preparation/`) or a launcher runs a tool inside a container. When one is created,
or the tool it runs changes, the first step is to measure in the real container what the tool sees: the CPUs given to
the step or those of the machine, the memory of the container or that of the machine. The test for Python and Node is
`test_real_kiri_says_a_test_the_kernel_killed_at_the_memory_the_person_set` (`tests/test_codebase_map_dynamic_app.py`),
and the numbers are in [`benchmarks/module-runtime`](../benchmarks/module-runtime/README.md). The result is written in
the specialist's file; a tool that counts the machine gets its parameter through a version rule, or a row of the
register as a gap.

A version rule is a row of `VERSION_RULES` in the specialist: `(package, range, variable, value)`. A module whose
package is in the range runs with the variable set. Each rule has a row in the register above. At each release of the
tool, and at least once a month:

1. Read the release notes and, in the published package, the file the row names: is the behaviour still the row's?
2. If a release fixes it, close the rule's range at that release (`<16.5.0`); if a new version falls back, add a row
   with its own range.
3. If the parameter the rule sets changes name or meaning within a range, split the row: never a parameter the version
   does not read.
4. Run again, on Modal, the measurement the row's benchmark declares, and write the result there.
5. Update the "Last checked" date. A rule is removed only when the register says so.

<a id="scip-clang"></a>

## scip-clang: names declared in `extern "C"`

**Measurement:** 16 November 2026, scip-clang v0.4.1; occurrences measured on Modal (`tests/modal_pytest.py`).

- In C++, scip-clang v0.4.1 writes no occurrence for what is declared in an `extern "C"` block: the functions of the C
  library (`printf`, `fopen`, `strlen`: glibc declares them in `__BEGIN_DECLS`) and the project's own C.
  `SymbolFormatter::getContextSymbol` does not handle `LinkageSpecDecl` ("Pending: LinkageSpecDecl") and returns
  `nullopt`. On tinyxml2 these are 91 calls.
- Upstream: issue [#544](https://github.com/sourcegraph/scip-clang/issues/544), fixed by PR
  [#548](https://github.com/sourcegraph/scip-clang/pull/548) (open), a change of four lines: a `LinkageSpecDecl` is a
  transparent context.
- Daodan does not build a patched scip-clang, and the gap stays declared (`EXTERN_C` in
  `daodan/core/indexers/clang.py`): see the
  [ADR](adr/2026-11-16-declare-the-scip-clang-extern-c-gap-instead-of-building-a-patched-indexer.md).
- Checked on 9 December 2026: the issue and the PR are open, the PR has no review, and its branch merges into `main`
  without conflicts. On `main`, `getContextSymbol` lists `LinkageSpecDecl` among the unhandled cases. The latest
  release is v0.4.3, and its notes do not name the fix.

<a id="scip-dotnet"></a>

## scip-dotnet: names with type arguments and method groups

**Measurement:** 16 November 2026, scip-dotnet 0.2.16 (tag `v0.2.16`) with Roslyn 5.3.0; Roslyn's answers and the
occurrences measured on Modal (`tests/modal_pytest.py`) on eShop at commit `913acea`.

- `ScipCSharpSyntaxWalker` writes an occurrence for each `IdentifierNameSyntax` and reads only
  `GetSymbolInfo(node).Symbol`. Two cases get no occurrence: names with type arguments (`GenericNameSyntax`:
  `new List<Order>()`, `AddSingleton<A, B>()`), and method groups converted to `System.Delegate`
  (`app.MapGet("/items", GetItems)`), where Roslyn gives no symbol and the method as the only candidate.
- On eShop, the C# references that resolve go from 84.7% to 92.1% with the fix: of the 966 names with type arguments
  without an occurrence 55 remain, and of the other 997 names 911 remain.
- Daodan builds scip-dotnet from the source of the owner's fork: see [The fix in the fork](#the-fix-in-the-fork) and
  the [ADR](adr/2026-12-10-build-scip-dotnet-from-the-owners-fork-at-a-pinned-commit.md).
- Upstream, PR [#138](https://github.com/sourcegraph/scip-dotnet/pull/138) adds `VisitGenericName` and brings a
  constructed or reduced method back to its definition (`ReducedFrom`, `OriginalDefinition`). It covers the first case,
  and a defect the fork does not touch: `MethodDisambiguator` compares the symbol with the members of its type, a
  constructed method equals none, and the call receives the symbol of the first overload. It does not read the
  candidates: method groups passed as `Delegate` stay without an occurrence, which PR
  [#140](https://github.com/sourcegraph/scip-dotnet/pull/140) covers.
- Checked on 9 December 2026: no scip-dotnet issue treats the two cases, and no release note touches them. On `main`
  the fork's change applies unmodified, and Roslyn is 5.6.0, on which the two cases are not measured.

### The fix in the fork

The fix is one changed file (`ScipDotnet/ScipCSharpSyntaxWalker.cs`) holding both cases, at commit `35d118a0e6d3` of
branch `daodan-0.2.16` of `acaprino/scip-dotnet`, on top of the commit of release 0.2.16. Upstream it corresponds to PR
#138 plus PR #140. `csharp.py` takes the archive of that commit, pinned by sha256 (`COMMIT`, `SOURCE`); the branch stays
as long as Daodan uses it.

<a id="noir"></a>

## Noir: the Express mount prefix

**Measurement:** 9 December 2026, Noir 1.5.0 in Daodan's container on Modal, `anything-llm` at commit `593c0943`.

- `server/index.js` creates `apiRouter`, mounts it with `app.use("/api", apiRouter)` and passes it to one function per
  file (`systemEndpoints(apiRouter)` and the others). In `server/endpoints/system.js` the function is
  `function systemEndpoints(app)`, exported by name (`module.exports = { systemEndpoints }`), and registers the routes
  on its parameter: `app.get("/ping", …)`.
- Noir 1.5.0 finds these routes and Daodan binds each to its function, but the path lacks `/api` on 312 routes. It is
  not measured whether this prevents joining the route to a client call that uses the served path.
- Seen on one project. On Hono (`documenso`) the same measurement does not say which of the two paths is right.
- Upstream `main` has unreleased fixes for Express prefixes after v1.5.0, among them "carry a mount prefix through an
  aggregator factory that hands on the router" (PR #3587, issue #3575) and "mark unread router mount prefixes as
  unresolved" (PR #3612). The first follows a router passed to a function; as read in the code it seems to resolve only
  the default export, and here the export is by name. Not tested with a Noir built from `main`.
- Why there is no patch and no gap: the
  [ADR](adr/2026-12-09-leave-noirs-lost-express-mount-prefixes-to-an-upstream-release.md).

<a id="contributo"></a>

## Upstream contributions

The texts of the contributions that support the rows above. A pull request with generic names alone would duplicate
#138: the contribution supports it with the measurement and proposes the part it lacks.

**1. Comment on PR [sourcegraph/scip-dotnet#138](https://github.com/sourcegraph/scip-dotnet/pull/138)**

> We run scip-dotnet 0.2.16 with a local patch that adds the same `VisitGenericName`, so here is a measurement in support of this PR. On dotnet/eShop (commit 913acea), 966 names written with type arguments have no occurrence with 0.2.16 (`new List<Order>()`, `services.AddSingleton<IFoo, Foo>()`, `typeof(Handler<,>)`); with the override, plus a single-candidate fallback, 911 of them get one. With the whole patch, C# references that resolve go from 84.7% to 92.1% on that repository.
>
> One case this PR does not cover: a method group converted to `System.Delegate` (`app.MapGet("/items", GetItems)`) has no `SymbolInfo.Symbol`, only the method as its single candidate. I am opening a small separate PR for it; the same helper would serve `VisitGenericName` for a generic method group.

**2. PR [sourcegraph/scip-dotnet#140](https://github.com/sourcegraph/scip-dotnet/pull/140): method groups**

Title: `Index method groups converted to System.Delegate`

> A method group converted to `System.Delegate` through its natural type, the way ASP.NET Core minimal APIs take handlers (`app.MapGet("/items", GetItems)`), gets no occurrence: `SemanticModel.GetSymbolInfo` returns no `Symbol`, but `CandidateReason.OverloadResolutionFailure` with the method as the only candidate, although the code compiles. `VisitIdentifierName` passes `GetSymbolInfo(node).Symbol`, and `ScipDocumentIndexer.VisitOccurrence` drops a null symbol.
>
> This PR takes the bound symbol or, where binding picks none and names exactly one candidate, that candidate. Roslyn's IDE takes a candidate too (`SymbolInfoExtensions.GetAnySymbol`: `info.Symbol ?? info.CandidateSymbols.FirstOrDefault()`); taking it only when it is the only one leaves an ambiguous name without an occurrence.
>
> Measured on dotnet/eShop (commit 913acea) with scip-dotnet 0.2.16 and Roslyn 5.3.0: 86 names gain an occurrence, most of them minimal-API handlers such as `CatalogApi.GetAllItemsV1` and `OrdersApi.CancelOrderAsync`. Not re-measured on the Roslyn 5.6.0 that `main` uses now.
>
> Independent of #138 (names with type arguments); the helper takes a `SimpleNameSyntax` so that `VisitGenericName` can use it too.
>
> The snapshot input has a new case in `Expressions.cs`; the expected outputs are regenerated with `SCIP_UPDATE_SNAPSHOTS=true dotnet test` for net8.0, net9.0 and net10.0.

```diff
--- a/ScipDotnet/ScipCSharpSyntaxWalker.cs
+++ b/ScipDotnet/ScipCSharpSyntaxWalker.cs
@@ -22,12 +22,21 @@ public class ScipCSharpSyntaxWalker : CSharpSyntaxWalker
     {
         if (!node.IsVar)
         {
-            _scipDocumentIndexer.VisitOccurrence(_semanticModel.GetSymbolInfo(node).Symbol, node.GetLocation(), false);
+            _scipDocumentIndexer.VisitOccurrence(Referenced(node), node.GetLocation(), false);
         }
 
         base.VisitIdentifierName(node);
     }
 
+    // The symbol a name binds to or, where binding picks none and names exactly one candidate, that candidate:
+    // a method group converted to `System.Delegate` (`app.MapGet("/items", GetItems)`) has no symbol, and its
+    // method as the only candidate (CandidateReason.OverloadResolutionFailure), although the code compiles.
+    private ISymbol? Referenced(SimpleNameSyntax node)
+    {
+        var info = _semanticModel.GetSymbolInfo(node);
+        return info.Symbol ?? (info.CandidateSymbols.Length == 1 ? info.CandidateSymbols[0] : null);
+    }
+
     public override void VisitClassDeclaration(ClassDeclarationSyntax node)
     {
         _scipDocumentIndexer.VisitOccurrence(_semanticModel.GetDeclaredSymbol(node), node.Identifier.GetLocation(), true);
--- a/snapshots/input/syntax/Main/Expressions.cs
+++ b/snapshots/input/syntax/Main/Expressions.cs
@@ -337,4 +337,18 @@ public class Expressions
         var a = s is int.MaxValue;
         var d = s is nameof(a);
     }
+
+    void MethodGroupAsDelegate()
+    {
+        TakeDelegate(MethodGroupTarget);
+    }
+
+    void TakeDelegate(Delegate handler)
+    {
+    }
+
+    int MethodGroupTarget(int page)
+    {
+        return page;
+    }
 }
```

The expected outputs of `Expressions.cs` are regenerated for net8.0, net9.0 and net10.0: the method group receives the
reference to `Main/Expressions#MethodGroupTarget().`. One snapshot test, `Snapshot("snapshots/input/syntax")` on
`Packages.cs` and `Packages.vb` (the references to DiffPlex are missing), fails in the same way on the unmodified
upstream `main`: it is not caused by the fix.

**3. Comment on PR [sourcegraph/scip-clang#548](https://github.com/sourcegraph/scip-clang/pull/548)**

> We hit #544 in a downstream tool that indexes C++ with scip-clang: on leethomason/tinyxml2, 91 call sites of functions declared inside `extern "C"` get no occurrence with v0.4.1 (the C library functions that glibc declares in `__BEGIN_DECLS`: `printf`, `fopen`, `strlen`). On `main` at f348afe (2026-12-07) `getContextSymbol` still lists `LinkageSpecDecl` among the unhandled contexts, and this branch still merges into `main` without conflicts. Is anything blocking a review?
