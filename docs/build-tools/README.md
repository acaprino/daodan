# Build tool supportati da Daodan

Indice operativo delle **37 schede** dei build tool, task runner e package manager con integrazione attiva nel codice di Daodan. Ogni scheda elenca cosa fa lo strumento, sito ufficiale, versione fissata, passi della pipeline, comandi esatti, file nel repository, limiti e prove su Modal.

> Report delle prove reali su Modal: [`benchmarks/tool-coverage/REPORT.md`](../../benchmarks/tool-coverage/REPORT.md) · Inventario catalogo: [`benchmarks/tool-coverage/README.md`](../../benchmarks/tool-coverage/README.md).

## Scala del livello di supporto (1–5)

| Voto | Significato | Quanti |
| --- | --- | ---: |
| **5/5** | **End-to-end completo** — Step 4 (modello/lettura), Step 6 (indice chiamate `scip-*`) e Step 7 (restore + test osservati + avvio app); per un orchestratore di container, modello + box + build/avvio automatici nel pod. Per gli strumenti di supporto vale il loro ruolo: **task runner** — modello nativo in Step 4, fallback statico, nodi nei box ed esecuzione reale di target/ricette in Step 7 (`dynamic/runner.py`, e Callgrind per i `make-target` in `dynamic/clang.py`); **package manager C/C++** — lettura del manifest, `packages` e `package_graphs` in Step 4, restore isolato propagato a Step 4, 6 e 7 senza rompere il Debug dello Step 7; **profili Kubernetes** — rendering offline completo in Step 4 (values, overlay, configurazione base senza cluster) ed estrazione di porte, workload, immagini e artefatti collegati ai moduli del grafo fino allo Step 8 (`profile_flows`/`app_view`) | 31 |
| **4/5** | **Fino a Step 7 parziale o tetto esterno** — arriva a runtime/test, ma manca l'indice Step 6 o il registratore runtime per limiti documentati dello strumento esterno (Ant/sbt su `scip-java`, `.zig`/`.clj` fuori dagli indicizzatori SCIP, Bun su JavaScriptCore, Angular CLI senza source map inline nei chunk del test runner) | 6 |
| **3/5** | **Modello + Restore o Indice (Step 6)** — ripristina dipendenze/toolchain e/o genera il grafo chiamate semantico | 0 |
| **2/5** | **Modello nativo nel container** — interroga lo strumento in Step 4 per target, nodi comando o profili (o supporta solo script dedicati) | 0 |
| **1/5** | **Solo lettura statica** — legge il file sull'host senza mai eseguire la CLI dello strumento | 0 |

Legenda colonne: `✅` supportato · `⚠️` parziale / indiretto · `—` assente.

---

## 1. Task runner e container (9)

| Strumento | Livello | Lettura | Modello S4 | Box | Restore | Indice S6 | Runtime/Test S7 | Versione fissata |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | --- |
| [Docker Compose](docker-compose.md) | **5/5** | ✅ | ✅ | ✅ | — | — | ✅ | `5.6.1` |
| [BuildKit (Dockerfile)](buildkit.md) | **5/5** | ✅ | ✅ | ✅ | — | ✅ | ✅ | `v0.35.1` + buildx `v0.39.1` (S7 `v0.34.2`) |
| [GNU Make](make.md) | **5/5** | ✅ | ✅ | ✅ | — | ✅ | ✅ | `4.3` (base) |
| [Mise](mise.md) | **5/5** | ✅ | ✅ | ✅ | ✅ | — | ✅ | `2026.11.8` |
| [Just](just.md) | **5/5** | ✅ | ✅ | ✅ | — | — | ✅ | `1.59.0` |
| [Task (go-task)](task.md) | **5/5** | ✅ | ✅ | ✅ | — | — | ✅ | `3.55.0` |
| [Helm](helm.md) | **5/5** | — | ✅ | — | — | — | — | `4.3.2` |
| [Kustomize](kustomize.md) | **5/5** | — | ✅ | — | — | — | — | `5.8.3` |
| [Skaffold](skaffold.md) | **5/5** | ⚠️ | ✅ | — | — | — | — | `2.25.0` |

## 2. Compilatori, sistemi e C/C++ (9)

| Strumento | Livello | Lettura | Modello S4 | Box | Restore | Indice S6 | Runtime/Test S7 | Versione fissata |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | --- |
| [Cargo (Rust)](cargo.md) | **5/5** | ✅ | ✅ | ⚠️ | ✅ | ✅ | ✅ | `1.99.1` |
| [Go](go.md) | **5/5** | ✅ | ✅ | ⚠️ | ✅ | ✅ | ✅ | `1.27.3` |
| [CMake (e Ninja)](cmake.md) | **5/5** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | `4.4.5` / `3.28.3` + Ninja `1.13.2` |
| [Meson](meson.md) | **5/5** | — | ✅ | ✅ | — | ✅ | ✅ | `1.12.1` + Ninja `1.13.2` |
| [GNU Autotools](autotools.md) | **5/5** | ✅ | ✅ | ✅ | — | ✅ | ✅ | base (`noble`) + Bear `3.1.3` |
| [Bazel](bazel.md) | **5/5** | — | ✅ | ✅ | ✅ | ✅ | ✅ | `9.3.1` |
| [vcpkg](vcpkg.md) | **5/5** | ✅ | ✅ | — | ✅ | ✅ | ✅ | `2026-10-29` (restore solo CMake) |
| [Conan](conan.md) | **5/5** | ✅ | ✅ | — | ✅ | ✅ | ✅ | `2.34.0` (restore solo CMake) |
| [Zig](zig.md) | **4/5** | ⚠️ | ✅ | ✅ | ✅ | — | ✅ | `0.16.0` |

## 3. JVM e .NET (6)

| Strumento | Livello | Lettura | Modello S4 | Box | Restore | Indice S6 | Runtime/Test S7 | Versione fissata |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | --- |
| [Apache Maven](maven.md) | **5/5** | ✅ | ✅ | ⚠️ | ✅ | ✅ | ✅ | `3.10.0` (wrapper in S6/S7) |
| [Gradle](gradle.md) | **5/5** | ✅ | ✅ | ⚠️ | ✅ | ✅ | ✅ | `9.9.1` (wrapper in S6/S7) |
| [.NET / MSBuild (NuGet)](dotnet.md) | **5/5** | ✅ | ✅ | ⚠️ | ✅ | ✅ | ✅ | SDK `10.0.404` (`global.json` via `mise`) |
| [Apache Ant](ant.md) | **4/5** | ✅ | ✅ | ✅ | — | — | ✅ | `1.10.18` |
| [sbt](sbt.md) | **4/5** | ✅ | ✅ | ✅ | ✅ | — | ✅ | launcher `1.13.1` |
| [Clojure CLI](clojure-cli.md) | **4/5** | ✅ | ✅ | ✅ | ✅ | — | ✅ | `1.12.8.1686` |

## 4. JavaScript / TypeScript e monorepo (9)

| Strumento | Livello | Lettura | Modello S4 | Box | Restore | Indice S6 | Runtime/Test S7 | Versione fissata |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | --- |
| [npm](npm.md) | **5/5** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | con Node `24.22.3` |
| [pnpm](pnpm.md) | **5/5** | ✅ | ⚠️ | ✅ | ✅ | ✅ | ✅ | via Corepack (`packageManager`) |
| [Yarn](yarn.md) | **5/5** | ✅ | ⚠️ | ✅ | ✅ | ✅ | ✅ | Corepack + `@yarnpkg/parsers@3.1.0` |
| [Angular CLI](angular-cli.md) | **4/5** | ✅ | ✅ | ✅ | ⚠️ | ✅ | ⚠️ | del progetto (`@angular/cli`) |
| [Bun](bun.md) | **4/5** | ✅ | ⚠️ | ✅ | ✅ | ✅ | ⚠️ | fallback `1.4.4` / pin via `mise` |
| [TypeScript (`tsc`)](tsc.md) | **5/5** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | locale / fallback `6.0.3` + `scip-typescript@0.6.2` |
| [Lerna](lerna.md) | **5/5** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | del progetto (`< 7` bootstrap) |
| [Nx](nx.md) | **5/5** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | del progetto (`./node_modules/.bin/nx`) |
| [Turborepo](turborepo.md) | **5/5** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | del progetto (`>= 2.1.0` per `loose`) |

## 5. Python (4)

| Strumento | Livello | Lettura | Modello S4 | Box | Restore | Indice S6 | Runtime/Test S7 | Versione fissata |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | --- |
| [uv](uv.md) | **5/5** | ✅ | ✅ | ⚠️ | ✅ | ✅ | ✅ | `0.11.28` |
| [pip (`requirements.txt`)](pip.md) | **5/5** | ✅ | ✅ | — | ✅ | ✅ | ✅ | `pip-requirements-parser==32.0.1` + `uv` |
| [Poetry](poetry.md) | **5/5** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | `2.5.0` (installata via `uv`) |
| [tox](tox.md) | **5/5** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | `4.67.21` (installata via `uv`) |

---

## Strumenti senza scheda dedicata

- **Eseguiti tramite altri strumenti**: **Ninja** (`1.13.2`) gira come backend di [CMake](cmake.md) e [Meson](meson.md); **Vite** e **Webpack** non hanno adattatori propri e girano tramite gli script dichiarati di [npm](npm.md) / [pnpm](pnpm.md) / [Yarn](yarn.md) / [Bun](bun.md) (con prove reali su Modal in [`REPORT.md §4`](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)).
- **Oggi solo a livello di manifest/stack (nessun adattatore di esecuzione nel container)**: **Composer** (`composer.json`), **Bundler** (`Gemfile`, `*.gemspec`), **Pub / Melos** (`pubspec.yaml`, `melos.yaml`), **SwiftPM** (`Package.swift`), **Mix** (`mix.exs`), **Deno** (`deno.json`, `deno.jsonc`), **Cabal / Stack** (`*.cabal`, `stack.yaml`), **Dune** (`dune-project`), **Julia** (`Project.toml`), **Buf** (`buf.yaml`) — letti staticamente in [`daodan/core/build_units.py`](../../daodan/core/build_units.py) e inventariati in [`benchmarks/tool-coverage/results/catalog.json`](../../benchmarks/tool-coverage/results/catalog.json).
