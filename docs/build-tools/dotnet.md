# .NET / MSBuild (NuGet)

SDK, motore di build MSBuild e package manager NuGet per C#, F# e VB.NET (`.sln` / `.slnx` / `.csproj`): in Daodan è coperto **end-to-end per C#**, dalla valutazione MSBuild offline (`-getProperty`/`-getItem`) all'indicizzazione `scip-dotnet`, fino a test strumentati con Mono.Cecil e avvii `dotnet run`.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo (C#)** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ⚠️ (`FOUND` starts) · Restore ✅ · Indice S6 ✅ (C#) · Runtime/Test S7 ✅ (C#) |
| **Sito ufficiale** | [dotnet.microsoft.com](https://dotnet.microsoft.com/) |
| **Versione fissata** | .NET SDK `10.0.404` (SHA-256; `global.json` installato via `mise`), `scip-dotnet` `0.2.16` (patchato), `Mono.Cecil` `0.11.6` |
| **File trigger** | `.csproj`, `.fsproj`, `.vbproj`, `.sln`, `.slnx`, `Directory.Build.props`, `Directory.Packages.props`, `nuget.config`, `global.json` (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`build_units`, `project_files`) + Container (`dotnet`) | Espande import MSBuild, proprietà SDK, `ProjectReference`, `PackageReference`, central package management e `OutputType=Exe` senza restore né build | `units` (`dotnet-project`), `workspace`, `packages` (`nuget`), `toolchains`, `starts` (`dotnet run`) |
| **6 · `link_calls`** | Container (`indexers/csharp.py`) | Compila `scip-dotnet` patchato, ripristina NuGet e indicizza ogni soluzione/progetto C# tramite Roslyn/MSBuildWorkspace | `index-*.scip` → grafo chiamate C# |
| **7 · `run_and_observe`** | Container (`dynamic/dotnet.py`, `runner.py`) | Riscrive gli assembly con Mono.Cecil e lancia `dotnet test --no-build` con `DOTNET_STARTUP_HOOKS`; avvia eseguibili con `dotnet run --project` | `calls/*.jsonl` → archi runtime (`dynamic-record-dotnet`), avvii live |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa MSBuild offline** (`phase="execute"`, `DOTNET_CLI_TELEMETRY_OPTOUT=1 MSBUILDDISABLENODEREUSE=1`):
  ```sh
  dotnet msbuild <proj> -nologo \
    -getProperty:AssemblyName -getProperty:OutputType -getProperty:TargetFramework \
    -getProperty:TargetFrameworks -getProperty:ManagePackageVersionsCentrally \
    -getItem:ProjectReference -getItem:Compile -getItem:PackageReference -getItem:PackageVersion
  ```
- **Restore / Prepare** (soluzione `.slnx`/`.sln`, con fallback per progetto):
  ```sh
  dotnet restore <solution>
  ```
- **Step 6 — Indicizzazione `scip-dotnet`**:
  ```sh
  dotnet "$DLL" index <target> --working-directory "$WORK" --output "$OUT/index-<N>.scip" --skip-dotnet-restore
  ```
- **Step 7 — Test osservati (IL rewrite + startup hook) e avvio**:
  ```sh
  dotnet build <csproj> -nologo
  dotnet Daodan.Rewrite.dll "$WORK" /daodan/out/table.tsv "$WORK"
  DOTNET_STARTUP_HOOKS=.../Daodan.Record.dll dotnet test [--project] <csproj> --no-build
  dotnet run --project <project_filename>
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py), [`premap/project_files.py`](../../daodan/core/premap/project_files.py) e [`premap/dotnet.py`](../../daodan/core/premap/dotnet.py): lettori statici e modello `dotnet msbuild`.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `NEEDS["dotnet"]`, `RESTORES["dotnet"]`, `TOOLS["dotnet"]`.
- [`daodan/core/indexers/csharp.py`](../../daodan/core/indexers/csharp.py) e [`scip-dotnet.patch`](../../daodan/core/indexers/scip-dotnet.patch): indicizzatore `scip-dotnet`.
- [`daodan/core/dynamic/dotnet.py`](../../daodan/core/dynamic/dotnet.py), [`dotnet_record/`](../../daodan/core/dynamic/dotnet_record/), [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py): strumentazione Mono.Cecil e runner `family="dotnet"`.

## Limiti, sicurezza e gap noti

1. **Solo C# in Step 6/7**: F# e VB.NET sono modellati in Step 4 ma non indicizzati/osservati.
2. **Sicurezza NuGet e Aspire**: rete limitata a `api.nuget.org` (mai `www.nuget.org`) + feed approvati; `dynamic/dotnet.py` rifiuta test Aspire (`tests_need_container_engine`) per non esporre il socket Docker.
3. **Target framework EOL e globalizzazione**: framework datati (es. `net7.0`) richiedono `DOTNET_ROLL_FORWARD=Major` su SDK 10.0.404; `DOTNET_SYSTEM_GLOBALIZATION_PREDEFINED_CULTURES_ONLY=false` evita `NETSDK1188`.
4. **Limiti noti**: nessun `command_files` (solo `starts` senza porta); test framework ereditati solo da `Directory.Build.props` non sono rilevati staticamente in `dynamic/dotnet.py`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_dotnet.py`](../../tests/test_codebase_map_premap_dotnet.py), [`tests/test_codebase_map_indexers_csharp.py`](../../tests/test_codebase_map_indexers_csharp.py), [`tests/test_codebase_map_dynamic_dotnet.py`](../../tests/test_codebase_map_dynamic_dotnet.py), [`tests/test_real_jvm_build_tools.py`](../../tests/test_real_jvm_build_tools.py).
- Prove reali ([REPORT.md §1 e §3](../../benchmarks/tool-coverage/REPORT.md#3-jvm-e-net)): `dotnet/samples` (`HelloMsBuild`, `Hello World!` con roll-forward) e `otel-demo/src/cart` (**3/3 test** passati).
