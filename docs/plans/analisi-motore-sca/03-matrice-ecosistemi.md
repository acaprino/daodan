## 3. Matrice di copertura per ecosistema

C'è una riga per ogni voce dell'elenco della persona e per ogni aggiunta della critica (§2). Le celle descrivono il
codice di `develop` al 2026-12-13 e le fonti verificate quel giorno. I conteggi dei record e le dimensioni degli
archivi vengono dai rapporti r1, r2, r4, r5 e r6 con le correzioni delle loro verifiche. L'elenco degli ecosistemi
OSV (`ecosystems.txt`, 49 righe: 45 ecosistemi dello schema con archivio più `GIT`, `GSD`, `UVI` e `[EMPTY]`), l'enum dello schema OSV e l'indice dei 43 tipi PURL sono stati riletti oggi. La
colonna «Priorità» dice dove va il lavoro. Per la regola del proprietario quel lavoro sta quasi sempre nel passo
proprietario e non nel passo 9, che riceve solo la riga del registro e, se manca, l'adattatore di versione in
`daodan/core/versions.py`.

### 3.1 JavaScript e TypeScript

| Voce | Daodan oggi (riconoscimento · passo proprietario) | Evidenza al passo 9 oggi | Identità (PURL) | Schema di versione (riferimento) | Fonte avvisi | Dati offline | Preventivo | Compl. | Prio. |
|---|---|---|---|---|---|---|---|---|---|
| npm | registro `npm` con feed (`daodan/core/ecosystems.py:22-23`). Produttori: passi 3-4 (`premap/npm_lock.py`, Renovate, scanner), Kiri (`npm_installed.cjs`, Arborist), passo 6 (scip-typescript), passo 7 (`dynamic/javascript.py`) | D, L (solo `package-lock.json` e `npm-shrinkwrap.json`), R (pin diretti dal lock), I, Rf, O (i builtin come `node`, ecosistema sconosciuto) | `npm` | node-semver (`semver` 3.0.4 e `node-semver` dietro `versions.py`). La parità con lo strumento npm è provata solo su Modal | OSV `npm`: MAL 226.013, GHSA 8.351 | `all.zip` da 224 MB compressi, nel catalogo | **sì, oggi**: MAL, solo per le radici `npm` (`daodan/core/preparation/node.py:767-776`). Il parsing del lock passa alla preparazione Node (D1) | bassa | P2 |
| Yarn (classic, Berry) | alias `yarn` → `npm`. Kiri ripristina con il gestore del progetto. Renovate `npm` | D; I solo dopo il ripristino e con `node_modules` (con Plug'n'Play nessuna); Rf; O. L **no** | `npm` | node-semver | OSV `npm` | come npm | possibile: coordinate dal lock, lette da Yarn nel container. Oggi no | media | P1 preventivo (c3 P1-05); P2 evidenza `locked` (r4 E10) |
| pnpm | alias `pnpm`. Kiri come sopra | D; I dopo il ripristino (che Arborist legga il layout pnpm: non accertato); Rf; O. L no | `npm` | node-semver | OSV `npm` | come npm | possibile: `pnpm list --lockfile-only --json --depth Infinity` | media | P1 / P2 |
| Bun | alias `bun`; Renovate `bun`; osservatore `dynamic/javascript_record_bun.cjs` | D; I dopo il ripristino; Rf; O. L no | `npm` | node-semver | OSV `npm` | come npm | possibile: `bun.lock` testuale da Bun 1.2 (riga `VERSION_RULES`); prima `bun.lockb` binario | media | P1 / P2 |
| Deno | `deno.json` e `deno.jsonc` (`daodan/core/build_units.py:864`). Renovate `deno` mappato su `npm` (`daodan/core/premap/renovate.py:1109`). Preparazione del runtime | D, tutto come npm, compresi i `jsr:`. L, R, I no. Rf: non accertato | `npm` per `npm:`. Nessun tipo per gli import URL (`https://deno.land/…`) | node-semver per `npm:` | OSV `npm` per `npm:` | come npm | per `npm:` come npm, quando il produttore leggerà `deno.lock` (formato non accertato) | media | P1 (identità, vedi JSR) |
| JSR | nessuna voce di registro. I `jsr:` arrivano come npm dal manager `deno` | D con identità sbagliata (npm) | **nessun tipo** (`jsr` manca dall'indice) | SemVer | **nessuna**: JSR non è nello schema OSV, non è nel bucket, non è un ecosistema GHSA | — | no | bassa | **P1** identità (mappare per `datasource`, r4 E2); P2 copertura: lacuna `no_feed` |

### 3.2 Python

| Voce | Daodan oggi (riconoscimento · passo proprietario) | Evidenza al passo 9 oggi | Identità (PURL) | Schema di versione (riferimento) | Fonte avvisi | Dati offline | Preventivo | Compl. | Prio. |
|---|---|---|---|---|---|---|---|---|---|
| PyPI · pip | registro `pypi` con feed. Produttori: passi 3-4 (`requirements`, `python_build`, `module_graph`, Renovate, scanner), passo 6 (`indexers/python.py:596-601`), passo 7 (`python_record.py` con `importlib.metadata`) | D; R (`uv pip compile --universal`, risoluzione fatta al momento, con lo stesso `kind` di un lock); I (solo dal passo 6); Rf; O. L no | `pypi` (PEP 503, `canonicalize_name`) | PEP 440 con `packaging` 26.4 | OSV `PyPI`: MAL 12.180, PYSEC 8.029, GHSA 7.057. I 12 record `OSV-` sono scartati da `daodan/security/sources.py:27` | 38,7 MB, nel catalogo | possibile (le sdist e le build eseguono codice). Oggi no | media | P1 preventivo (c3 P1-05) e origine dell'indice (PRB-13, r4 E16 fuso con V-03) |
| uv | alias `uv`. `premap/uv.py` esegue `uv export --format pylock.toml` | D. L **no**: i `[[packages]]` del pylock sono scartati (`premap/uv.py:74-112`). R solo per i file requirements (`uv_pip.py`) | `pypi` con l'indice (`packages.index`) | PEP 440 | OSV `PyPI` | come PyPI | possibile: coordinate dal pylock prima di `uv sync` | bassa | **P1** (c3 P1-04 / r4 E8, confermati) |
| Poetry | alias `poetry`. `premap/poetry.py` (`poetry show`) | D; R (in realtà è il lock, registrato come `resolved`) senza indice né `source` | `pypi` | PEP 440. Le richieste Poetry passano per `poetry-core`: è un dialetto di richiesta, non uno schema | OSV `PyPI` | come PyPI | possibile dal lock | bassa | P1 origine (`source` del lock, PRB-13); P2 ruolo `locked` (PRB-48) |
| Pipenv | Renovate `pipenv` → `pypi`, solo `Pipfile` | D. `Pipfile.lock` non ha produttore | `pypi` | PEP 440 | OSV `PyPI` | come PyPI | possibile, dopo il produttore | bassa | P2 |
| PDM | Renovate `pep621` → `pypi`, dichiarazioni di `pyproject.toml` | D. `pdm.lock` non ha produttore | `pypi` | PEP 440 | OSV `PyPI` | come PyPI | possibile, dopo il produttore | bassa | P2 |
| Hatch | `daodan/core/python_manifests.py:82-83` legge `tool.hatch.envs.*.dependencies`; anche `pep621` | D | `pypi` | PEP 440 | OSV `PyPI` | come PyPI | — (un lock proprio di Hatch: non accertato) | bassa | P3 |
| Conda / Mamba | nessuna voce di registro e nessun lettore. Il piano lo chiede (`docs/plans/copertura-dipendenze.md:51`) | — | `conda` (`build`, `channel`, `subdir`) | ordinamento di conda: nessun adattatore | **nessuna** (né nello schema né nel bucket OSV) | — | no | alta | P3, lacuna dichiarata |

### 3.3 JVM e .NET

| Voce | Daodan oggi (riconoscimento · passo proprietario) | Evidenza al passo 9 oggi | Identità (PURL) | Schema di versione (riferimento) | Fonte avvisi | Dati offline | Preventivo | Compl. | Prio. |
|---|---|---|---|---|---|---|---|---|---|
| Maven | registro `maven` senza feed. Produttori: passi 3-4 (`jvm_files`, effective-pom in `premap/maven.py`, Renovate), Kiri (`preparation/jvm.py`), passo 6 (scip-java; `indexers/jvm.py:161-177` esegue `dependency:build-classpath` ma non registra nulla), passo 7 (`dynamic/jvm.py:143-144`) | D **senza versione** (`premap/maven.py:13,155`); Rf con nome `maven/<g>/<a>`; O con il package Java al posto delle coordinate | `maven` (`classifier`, `type`) | ComparableVersion di Apache Maven (`maven-artifact`): serve un port con i suoi vettori di prova | OSV `Maven`: GHSA 7.320, MAL 2 | 10,68 MB, non abilitato | parziale: la risoluzione stessa esegue plugin ed estensioni. MAL trascurabile | alta | **P1** |
| Gradle | alias `gradle`. `premap/gradle.py` registra solo piattaforme e BOM (riga 198). Lo script init esiste già | D (solo BOM); Rf e O come Maven | `maven` | come Maven | OSV `Maven` | come Maven | parziale (`gradle.lockfile`, se presente) | alta | **P1** |
| sbt | alias `sbt`. `premap/sbt.py` produce progetti e unità; Kiri (`preparation/sbt.py`); Renovate `sbt` → `maven` | D (da Renovate) | `maven` (il suffisso Scala `_2.13` fa parte del nome) | come Maven | OSV `Maven` | come Maven | come Maven | alta | P3. In sbt 1.x serve `addDependencyTreePlugin`; il formato JSON è documentato solo per la 2.x |
| Clojure (CLI, Leiningen) | `premap/clojure.py` (invocazioni da `deps.edn`), Kiri (`preparation/clojure.py`). Nessuna voce di registro | — | `maven` per Clojars; coordinate git come `pkg:github` o `pkg:git` | come Maven | OSV `Maven` (che copra Clojars: non accertato) | come Maven | come Maven | alta | P3 |
| Ant / Ivy | `premap/ant.py` (target), Kiri (`preparation/ant.py`). `ivy.xml` non viene letto | — | `maven` (Ivy usa coordinate Maven) | come Maven | OSV `Maven` | come Maven | come Maven | media | P3, riusa `maven` |
| NuGet | registro `nuget` senza feed. Produttori: passi 3-4 (`premap/dotnet.py:138-153` con le versioni centrali, Renovate), Kiri (`preparation/dotnet.py`, ripristino senza `NuGetAudit=false`), passo 6 (scip-dotnet), passo 7 (`dynamic/dotnet.py:97-100`) | D (i minimi NuGet presi come versione); Rf con la versione dell'assembly (`2.0.0.0`); O con il nome dell'assembly | `nuget` (il nome conserva le maiuscole, il confronto le ignora) | `NuGet.Versioning` (C#): quattro segmenti, prerelease senza distinzione di maiuscole. Il port va misurato | OSV `NuGet`: GHSA 1.293, MAL 786 | 2,93 MB, non abilitato | **sì**: i target MSBuild dei pacchetti girano alla build. MAL 786 | alta | **P1** |
| Paket | nessun lettore | — | `nuget` | come NuGet | OSV `NuGet` | come NuGet | come NuGet | media | P3 |

### 3.4 Ruby, PHP, Rust e Go

| Voce | Daodan oggi (riconoscimento · passo proprietario) | Evidenza al passo 9 oggi | Identità (PURL) | Schema di versione (riferimento) | Fonte avvisi | Dati offline | Preventivo | Compl. | Prio. |
|---|---|---|---|---|---|---|---|---|---|
| RubyGems · Bundler | registro `rubygems` (alias `bundler`, `gem`) senza lettori. `Gemfile` e `*.gemspec` in `build_units.py`. Renovate `bundler` scarta `lockedVersion`. Mancano preparazione, indice e osservatore | D | `gem` (`platform`) | `Gem::Version` (Ruby). Il port va misurato | OSV `RubyGems`: MAL 4.378, GHSA 1.241 | 5,5 MB, non abilitato | **sì**: le estensioni native eseguono `extconf.rb`. MAL 4.378 | alta (va costruita tutta la catena) | **P1** per il lock (come `copertura-dipendenze.md:104`); feed dopo il produttore |
| Composer · Packagist | registro `composer` (alias `packagist`). `composer.json` in `build_units.py:867`. Renovate `composer` scarta `lockedVersion` | D | `composer` (nomi in minuscolo). Drupal: OSV `Packagist:https://packages.drupal.org/8` | composer/semver (PHP, MIT), normalizzato a quattro componenti. Il port va misurato. `dev-*` è un riferimento mobile | OSV `Packagist`: GHSA 6.711, DRUPAL 925, MAL 1 | 11,6 MB, non abilitato | possibile (script di Composer). MAL trascurabile | alta | **P1** per il lock (come `copertura-dipendenze.md:104`); feed dopo il produttore |
| Cargo · crates.io | registro `crates` con feed. Produttori: passi 3-4 (`premap/cargo.py` con `cargo metadata --locked`, Renovate, `module_graph`), Kiri (`preparation/rust.py`), passo 6 (rust-analyzer SCIP), passo 7 (`dynamic/callgrind.py:206-211`) | D; R senza `source` (`premap/cargo.py:55-65`); Rf; O, spesso senza versione. L e I no | `cargo` | SemVer con il dialetto Cargo (`semver` 3.0.4) | OSV `crates.io`: GHSA 1.658, RUSTSEC 1.622, MAL 26. Informativi: 272 unmaintained, 244 unsound, 7 notice | 4,1 MB, nel catalogo | possibile (che `cargo metadata` non esegua `build.rs`: non accertato). MAL 26 | media | **P1** origine (D3); P2 informativi |
| Go Modules | registro `go` senza feed. Produttori: passi 3-4 (`premap/go.py` con `go mod edit -json`, Renovate `gomod`), Kiri (`preparation/go.py`, `go_modules.py`), passo 6 (scip-go dopo `go mod download`), passo 7 (`dynamic/go.py`) | D, solo i `require` diretti, `replace` ignorato (`premap/go.py:132-166`); Rf (la stdlib arriva come `github.com/golang/go/src@go1.23`, le pseudo-versioni troncate); O senza versione | `golang` solo per l'export. La chiave di confronto è il percorso del modulo come lo scrive OSV (anche `stdlib` e `toolchain`) | semver dei moduli Go (`golang.org/x/mod/semver`). Come si comporti `semver` 3.0.4 sulle pseudo-versioni: non accertato | OSV `Go`: GO 4.979, GHSA 5.227, MAL 21. Il prefisso `GO` oggi viene scartato. 662 record con `custom_ranges`, 3.605 UNREVIEWED | 13,36 MB più `modified_id.csv` da 465 KB; `vuln.go.dev/vulndb.zip` da 3,7 MB | basso valore: il download non esegue codice. MAL 21 | media | **P1**, il primo da abilitare |

### 3.5 C e C++, build nativi e codice incorporato

| Voce | Daodan oggi (riconoscimento · passo proprietario) | Evidenza al passo 9 oggi | Identità (PURL) | Schema di versione (riferimento) | Fonte avvisi | Dati offline | Preventivo | Compl. | Prio. |
|---|---|---|---|---|---|---|---|---|---|
| Conan | registro `conan` (categoria nativa, lettore `cmake`). Il grafo viene da `conan graph info` nel percorso CMake (`premap/cmake.py:551-573`) e da Kiri; Renovate `conan` | D; R con nome, versione e contesto, senza `rrev` | `conan` (`user`, `channel`, `rrev`, `prev`) | modello di versione di Conan (codice Python di Conan; `ConanVersion` di univers è un port) | **nessuna offline**: `ConanCenter` è nello schema OSV ma il suo archivio risponde 404. `conan audit` è un servizio remoto con token: escluso per riservatezza | — | no | media | P2 identità (r5 P2-2); P3 avvisi |
| vcpkg | registro `vcpkg` (nativo). `premap/vcpkg.py`; `vcpkg list` dopo l'installazione (`premap/cmake.py:525-548`) | R, ma è l'albero installato. `version>=` viene letto come versione. Triplet fisso | `vcpkg` (`port_version`, `triplet`, `repository_revision`, `vcs_url`) | quattro schemi che vcpkg non confronta tra loro, più `port-version`. Nessuna libreria Python | **nessuna**: `vcpkg` è nello schema OSV, archivio 404 | — | no | media | P2 ruolo e triplet (r5 P2-3); P3 avvisi |
| CMake | `premap/cmake.py` (file API), Kiri (`preparation/cmake.py`). Al passo 6 l'indicizzatore clang associa gli header ai pacchetti dpkg/apk (`indexers/clang.py:1083-1128`, `clang_run.py:198-218`) | Rf con gestore `.`, versione sanificata (`:`, `~` e `+` diventano `_`) e nome del pacchetto binario | quella del pacchetto di sistema che possiede il file; senza proprietario nessuna | quello del gestore di sistema | quelle della distribuzione (§3.8) | come la distribuzione | n.a. | media | **P1**: fatto strutturato ed esclusione del gestore `.` (r6 P1-B) |
| Meson | `premap/meson.py` (target, `meson introspect`), Kiri. I wrap non vengono mai scaricati | — | come CMake | — | come CMake | — | n.a. | media | P2: `intro-dependencies.json`, wrap e sottoprogetti (r5 P2-4) |
| Make / Autotools | `premap/make.py` (`make -pn`), `premap/autotools.py`, Kiri | — (solo unità di build) | come CMake | — | come CMake | — | n.a. | media | P3: l'identità passa dalle librerie collegate |
| Bazel | registro `bazel` (lettore `bazel`). `bazel mod graph` (`premap/bazel.py:64-118`), Kiri | R (moduli BCR) | `bazel` per i moduli BCR; `maven` per `rules_jvm_external` (`maven_install.json`) | BCR (`.bcr.N`) senza comparatore; per Maven l'adattatore `maven` | BCR nessuna; per Maven OSV `Maven` | come Maven | no | media | P2 coordinate Maven; P3 BCR |
| MSBuild C++ (Windows) | `*.vcxproj` e `*.vcproj` come unità (`build_units.py:876`). Nessuna build: Kiri gira su Linux | — | come CMake; vcpkg in modalità manifest segue la riga vcpkg | — | — | — | n.a. | alta | P3 |
| Librerie statiche e dinamiche | Kiri `preparation/libraries.py` (`ldd` e indice Contents di Ubuntu, solo nella preparazione desktop). Nessun fatto per il passo 9 | — | il pacchetto di sistema proprietario (`deb`, `rpm`, `apk`). Una copia senza proprietario non ha identità | quello del gestore | della distribuzione; OSV `GIT`/`OSS-Fuzz` solo se si conosce il commit | come la distribuzione | n.a. | alta | P2 |
| Dipendenze vendorizzate | nessuna prova | — | `pkg:github`, `pkg:git` o `pkg:generic` con `vcs_url` e commit, e solo con una prova | commit o tag | OSV `GIT` (238 MB) e `OSS-Fuzz` (3,17 MB). Oggi gli intervalli `GIT` vengono scartati (`sources.py:56`) | archivi OSV non abilitati | n.a. | alta | P3 |
| Compilate da sorgente (sottomoduli, FetchContent, ExternalProject) | `premap/gitmodules.py` tratta il sottomodulo come cartella esclusa e non legge il commit del gitlink. FetchContent ed ExternalProject compaiono solo nell'indicizzatore clang | — | come le vendorizzate (`vcs_url` più commit) | commit | OSV `GIT` | come sopra | n.a. | alta | P3 |

### 3.6 Mobile

| Voce | Daodan oggi (riconoscimento · passo proprietario) | Evidenza al passo 9 oggi | Identità (PURL) | Schema di versione (riferimento) | Fonte avvisi | Dati offline | Preventivo | Compl. | Prio. |
|---|---|---|---|---|---|---|---|---|---|
| SwiftPM | registro `swiftpm` (alias `swift`) senza lettori. `Package.swift` in parte (`build_units.py:868`). Renovate `swift` scarta `lockedVersion`; `Package.resolved` non viene letto | D | `swift` (namespace host/owner obbligatorio). OSV `SwiftURL` usa l'URL senza schema | SemVer dei tag (SwiftPM). `semver` 3.0.4 ignora il build | OSV `SwiftURL`: 68 GHSA (3 ritirati) | 122 KB, non abilitato | basso valore (plugin di build; nessun MAL) | media | P2 feed (D4) più identità per URL (r5 P2-7) |
| CocoaPods | Renovate `cocoapods` non è mappato: pacchetti scartati senza lacuna | — (scartato) | `cocoapods` | SemVer (CocoaPods) | **nessuna**: CocoaPods non è nello schema OSV né in GHSA | — | no | bassa | P3 |
| Carthage | nessun percorso | — | nessun tipo; per le origini GitHub `pkg:github` | tag o commit | nessuna diretta (passare da SwiftURL con l'URL del repository: non accertato) | — | no | bassa | P3 |
| Android · Gradle/AAR | segue la riga Gradle | come Gradle | `maven` (repository Google Maven) | Maven | OSV `Maven` (che copra Google Maven: non accertato) | come Maven | come Gradle | alta | P1, insieme a Gradle |
| Android · SDK, NDK, piattaforma | SDK registrato come toolchain; NDK solo in `daodan/data/system-libraries.tsv` | toolchain (D) | nessun tipo (`pkg:generic`) | schema del prodotto | nessuna per SDK e NDK. OSV `Android` riguarda AOSP, fuori ambito | `Android/all.zip` 10 MB, non pertinente | no | media | P3 SDK/NDK; AOSP fuori ambito |
| Dart/Flutter · Pub | registro `pub` (alias `melos`). `pubspec.yaml` e `melos.yaml` in `build_units.py`. Renovate `pub` (gli SDK come toolchain) | D | `pub` | `pub_semver` (Dart): il build entra nell'ordine, mentre `semver` 3.0.4 lo ignora | OSV `Pub`: 14 GHSA (2 ritirati) | 26 KB, non abilitato | basso valore | media | P2 feed (D4) |
| SDK Dart e Flutter | Renovate e `build_units.py` registrano gli SDK | toolchain (D) | `pkg:generic` | schema del prodotto | nessuna. endoflife.date non ha `flutter` né `dart` (verificato il 2026-12-13) | — | no | bassa | P3 |

### 3.7 Altri linguaggi

| Voce | Daodan oggi (riconoscimento · passo proprietario) | Evidenza al passo 9 oggi | Identità (PURL) | Schema di versione (riferimento) | Fonte avvisi | Dati offline | Preventivo | Compl. | Prio. |
|---|---|---|---|---|---|---|---|---|---|
| Elixir · Mix · Hex | registro `hex` (alias `mix`). `mix.exs` in parte (`build_units.py:869`); Renovate `mix`/`hex`. `mix.lock` non viene letto | D | `hex` | `Version` di Elixir (SemVer 2.0) | OSV `Hex`: 510 record (EEF 387, GHSA 123). Il prefisso `EEF` oggi viene scartato | 1,38 MB, non abilitato | possibile (la compilazione delle dipendenze esegue codice). Nessun MAL | media | P2 feed (D4) |
| Erlang · Rebar3 · OTP | Renovate `rebar` non è mappato: scartato. `rebar.lock` non viene letto. OTP non è registrato come runtime | — (scartato) | `hex` per i pacchetti, `otp` per il runtime | SemVer (Hex). Lo schema delle versioni OTP: non accertato | OSV `Hex` (l'ambito EEF comprende Erlang/OTP). In quale ecosistema stiano i record OTP: non accertato | come Hex | come Hex | media | P2 con Hex; P3 OTP |
| Gleam | Renovate `gleam` non è mappato: scartato. `manifest.toml` | — (scartato) | `hex` (non esiste un tipo `gleam`) | SemVer | OSV `Hex` (l'ambito EEF comprende Gleam) | come Hex | come Hex | bassa | P2, con Hex |
| Haskell · Cabal · Hackage | registro `hackage` (alias `cabal`). `*.cabal` con lacuna di manifesto (`build_units.py:709-711`). Renovate `haskell-cabal` non è mappato: scartato | — (scartato) | `hackage` | PVP (Cabal): `1.0 < 1.0.0` | OSV `Hackage`: HSEC 42; `GHC`: HSEC 3. Il prefisso `HSEC` oggi viene scartato | 71 KB più 2,8 KB | basso valore (`Setup.hs`) | media | P2 feed (D4) |
| Haskell · Stack | `stack.yaml` come workspace (`build_units.py:869`). `stack.yaml.lock` non viene letto | — | `hackage` | PVP | come Cabal | come Cabal | come Cabal | media | P2, con Cabal |
| Julia · Pkg | registro `julia`. `Project.toml` con i nomi ma senza UUID (`build_units.py:871`) | D (solo nomi) | `julia` (l'`uuid` fa parte della chiave) | `VersionNumber` (Julia): il build entra nell'ordine (3.689 confini con `+build`) | OSV `Julia`: JLSEC 2.810 (97% sui pacchetti `_jll`, CVE in `upstream`). Il prefisso oggi viene scartato | 3,67 MB | basso valore (`deps/build.jl`) | media | P2 feed (D4) |
| R · CRAN · renv | registro `cran` senza lettori | — | `cran` | `numeric_version` (R): la versione più corta viene prima | OSV `CRAN`: RSEC 14 (Apache-2.0). Il prefisso oggi viene scartato | 12 KB | no | media | P2 feed (D4) |
| R · Bioconductor | nessuno | — | **nessun tipo** (`bioconductor` non esiste) | `numeric_version` | `Bioconductor` è nello schema OSV, archivio 404. RSEC dichiara di coprirlo ma non ha dati | — | no | bassa | P3 |
| OCaml · opam | registro `opam`. `dune-project` con lacuna (`build_units.py:704-707`). Nessun risolutore | — | `opam` | ordinamento di opam in stile Debian (`~`). Nessuna libreria Python; osv-scalibr non lo supporta | OSV `opam`: OSEC 36 (CC0). Il prefisso oggi viene scartato | 102 KB | basso valore | media | P2 feed (D4) |
| Lua · LuaRocks | nessuno | — | `luarocks` | schema dei rockspec | nessuna | — | no | bassa | P3 |
| Perl · CPAN | Renovate `cpanfile` non è mappato: scartato. `cpanfile.snapshot` non viene letto | — (scartato) | `cpan` | `version.pm` | **CPANSA-DB** (Artistic-2.0, non OSV); 134 record Homebrew con strategia `cpansa` | CPANSA-DB come distribuzione CPAN, formato non OSV | no | media | P3 |
| Zig | `premap/zig.py` (passi di build), `build.zig.zon` (`build_units.py:870`), Kiri (`zig build --fetch`) | — | nessun tipo | hash del contenuto | nessuna | — | no | bassa | P3 |
| Nim, Crystal, Elm | nessun lettore. Renovate `elm` non è mappato: scartato | — | nessun tipo | — | nessuna | — | no | — | fuori ambito, con lacuna visibile (P3) |
| Unity · UPM | Renovate `unity3d` (versione dell'editor) non è mappato. `packages-lock.json` non viene letto | — | nessun tipo | — | nessuna | — | no | — | fuori ambito, con lacuna visibile (P3) |

### 3.8 Sistemi operativi e gestori di sistema

| Voce | Daodan oggi (riconoscimento · passo proprietario) | Evidenza al passo 9 oggi | Identità (PURL) | Schema di versione (riferimento) | Fonte avvisi | Dati offline | Preventivo | Compl. | Prio. |
|---|---|---|---|---|---|---|---|---|---|
| Debian, Ubuntu · APT, dpkg | registro `apt`, `deb` e `dpkg` senza feed. Le richieste APT dei comandi CI arrivano senza versione (`preparation/system_packages.py:173-177`). Kiri (Ubuntu noble) installa. clang (passo 6) legge `dpkg-query` per gli header | D (solo i nomi richiesti); Rf con gestore `.` e versione sanificata. Nessun installato | `deb` (qualificatore `arch`; `distro` compare solo negli esempi e in OSV) | dpkg (`dpkg --compare-versions`). `python-debian` è GPL-2.0+ ed è escluso. univers è una reimplementazione da misurare | OSV `Debian:<n>` (DEBIAN 68.223, DSA 6.778, DLA 5.177, DTSA 207) e `Ubuntu:<n>[:LTS]`, `Ubuntu:Pro:*` (UBUNTU 71.121, USN 9.165, LSN 57), per pacchetto sorgente | Debian 88 MiB. Ubuntu 910 MiB, oltre i 768 MiB di `daodan/security/transport.py:24`. Non abilitati | n.a. (nessun MAL) | alta | **P1** |
| Alpine · APK | registro `apk`. clang legge `/lib/apk/db/installed` solo per gli header | Rf come sopra | `apk` (`arch`) | `apk version -t`. univers usa l'algoritmo di Gentoo | OSV `Alpine:v3.x` (ALPINE 12.039, CC-BY-SA 4.0). Nella secdb la chiave `"0"` ha un significato non accertato | 10 MiB | n.a. | media | P2 |
| RPM · AlmaLinux, Rocky, SUSE/openSUSE, Azure Linux, Mageia (DNF, YUM, Zypper) | registro `rpm`, `dnf`, `yum` e `zypper` senza produttore | — | `rpm` (`epoch`, `arch`) | `rpmvercmp` (`rpm-version(7)`), da misurare nel container | OSV `AlmaLinux` (MIT), `Rocky Linux` (BSD), `SUSE` e `openSUSE` (CC-BY 4.0), `Azure Linux` (MIT), `Mageia` (licenza non accertata) | 8, 6, 49, 23, 20 e 6 MiB | n.a. | media | P2 |
| RPM · Red Hat | come sopra | — | `rpm` | `rpmvercmp` | OSV `Red Hat` (RHSA 26.198, RHBA 374, RHEA 100; CC-BY 4.0). L'ecosistema porta lo stream CPE (`Red Hat:enterprise_linux:9::appstream`); che si possa ricavare dal rpmdb: non accertato | 30 MiB | n.a. | alta | P3 (mappa repository → stream) |
| RPM · Fedora | come sopra | — | `rpm` | `rpmvercmp` | **nessuna** in OSV: Fedora non è nello schema né nel bucket (verificato il 2026-12-13) | — | n.a. | — | P3, lacuna `no_feed` |
| Altre distribuzioni e immagini curate presenti in OSV | nessun produttore | — | secondo il formato (`apk`, `rpm`, `deb`) | secondo il formato | Alpaquita, BellSoft Hardened Containers (MIT), CleanStart (Apache-2.0), Docker Hardened Images (Apache-2.0, 5.667 DHI), Echo e MinimOS (CC-BY 4.0), openEuler (CC-BY 4.0), Red Hat Lightwell (CC-BY 4.0), Root, TuxCare. Licenze di Alpaquita, Root e TuxCare: non accertate. Wolfi e Chainguard **esclusi** (CC-BY-NC-ND 4.0 / Chainguard License for Commercial Scanners) | archivi OSV | n.a. | media | P3 |
| Arch · pacman | nessuno | — | `alpm` | `vercmp` di pacman | tracker Arch in JSON (2.444 voci) senza licenza dichiarata, quindi `local_only`. Nessun ecosistema OSV | — | n.a. | media | P3 |
| Homebrew | registro `homebrew`. Renovate `homebrew` non è mappato: scartato | — (scartato) | `brew` | `PkgVersion` di Homebrew | `Homebrew/advisory-database` (CC0, 18.023 record su 599 formule, 17.918 `matched`). L'API JSON è privata. `Homebrew` è nello schema OSV, archivio 404 | repository Git | n.a. (macOS, fuori da Kiri) | media | P3 |
| WinGet, Chocolatey, Scoop | voci di registro senza lettori | — | nessun tipo | vari | nessuna fonte ufficiale | — | n.a. | — | P3 |
| Nix | Renovate `nix` non è mappato: scartato | — (scartato) | nessun tipo (`pkg:generic`) | derivazioni | nessuna. vulnix fa una corrispondenza euristica con NVD: esclusa | — | n.a. | alta | P3 |

### 3.9 Immagini, orchestrazione, infrastruttura e CI

| Voce | Daodan oggi (riconoscimento · passo proprietario) | Evidenza al passo 9 oggi | Identità (PURL) | Schema di versione (riferimento) | Fonte avvisi | Dati offline | Preventivo | Compl. | Prio. |
|---|---|---|---|---|---|---|---|---|---|
| Immagini Docker/OCI | registro `docker` (lettori `compose` e `buildkit`); Renovate `dockerfile`/`docker-compose`. `docker_build` risolve il digest (`daodan/core/docker_build.py:114`) ma non lo registra | D (riferimento testuale, per esempio `postgres:16`) | `oci` (senza namespace; versione = digest; `repository_url`, `tag`) | uguaglianza del digest | nessuna per l'immagine in sé. Il contenuto usa le righe di §3.8. Bitnami (Apache-2.0, 10 MiB) per i pacchetti Bitnami | — | n.a. | alta | **P1** per il fatto «digest + `os-release` + pacchetti dell'immagine distribuita», prerequisito della riga Debian/Ubuntu; P2 per il solo digest (r6 P2-B) |
| Docker Compose | `premap/compose.py`, `module_graph.declared_image` | D (immagini e servizi) | `oci` | digest | come le immagini | — | n.a. | media | P2 |
| Kubernetes | `profiles-files` legge le ConfigMap. Renovate `kubernetes` non è mappato: immagini scartate | — (scartato) | `oci` per le immagini | digest | `Kubernetes` è nello schema OSV senza archivio, e riguarda i componenti del progetto Kubernetes, non i manifesti | — | n.a. | media | P2, visibilità delle immagini |
| Helm | `premap/profiles.py` rende con `helm template` (helm 4.3.2). Le immagini in `profiles[].config.images` non vengono lette dal passo 9 (`daodan/security/inventory.py:141`). Renovate `helmv3` e `helm-values` non sono mappati | — | `oci` per le immagini. Chart: **nessun tipo** (`helm` non esiste) | digest; SemVer dei chart | nessuna per i chart | — | n.a. | media | P2 immagini rese; P3 chart |
| Kustomize, Skaffold | `premap/profiles.py` (kustomize 5.8.3, skaffold 2.25.0) | — | `oci` | digest | come Helm | — | n.a. | media | P2 |
| Terraform · provider | `*.tf` (`build_units.py:877`). Renovate `terraform` non è mappato: resta solo `required_version` come toolchain | — (scartato) | nessun tipo (`pkg:generic`) | SemVer | nessuna in OSV. Gli avvisi arrivano come GHSA del modulo Go del provider (la mappa: non accertata) | — | n.a. | media | P2 per il lock `.terraform.lock.hcl` (identità, versione, hash); P3 avvisi |
| Terraform · moduli | come sopra | — | nessun tipo | SemVer | nessuna | — | n.a. | media | P3: i moduli non sono nel lock e Terraform sceglie la più nuova ammessa |
| Buf | `buf.yaml` (`build_units.py:872`) | — | nessun tipo | — | nessuna | — | n.a. | bassa | P3 |
| GitHub Actions | registro `github-actions` senza feed. Renovate `github-actions` registra `uses` così come è scritto | D | **nessun** tipo `githubactions`: la chiave è il nome OSV `owner/repo`; l'export usa `pkg:github` | SemVer dei tag. Uno SHA senza tag → `unresolved_version` | OSV `GitHub Actions`: 65 record GHSA (74 voci `affected` senza PURL) | 120 KB, non abilitato | n.a. | media | P2: lockfile `.github/workflows/actions.lock` |
| GitLab CI | Renovate `gitlabci` non è mappato: immagini scartate. `system_packages.py` legge le richieste APT dei job | D (solo APT) | `oci` per le immagini | digest | come le immagini | — | n.a. | bassa | P2, visibilità |
| pre-commit | Renovate `pre-commit` non è mappato: hook scartati | — (scartato) | `pkg:github` o `pkg:git` con `rev`; `additional_dependencies` nell'ecosistema del loro linguaggio | tag o commit | nessuna per gli hook; quelle di npm e PyPI per le dipendenze aggiuntive | — | n.a. (gira sulla macchina dello sviluppatore) | bassa | P3 |

### 3.10 SBOM, toolchain e runtime

| Voce | Daodan oggi (riconoscimento · passo proprietario) | Evidenza al passo 9 oggi | Identità (PURL) | Schema di versione (riferimento) | Fonte avvisi | Dati offline | Preventivo | Compl. | Prio. |
|---|---|---|---|---|---|---|---|---|---|
| SBOM CycloneDX | nessuna importazione (`copertura-dipendenze.md:93`) | — | il PURL del documento, validato dal registro | lo schema dell'ecosistema del PURL | quelle dell'ecosistema | — | no | media | P2 importazione nei passi 3-4 (`cyclonedx-python-lib` 11.14.0, Apache-2.0). Export con `analysis.state = "in_triage"` (D2) |
| SBOM SPDX | come sopra | — | come sopra | come sopra | come sopra | — | no | media | P2 (`spdx-tools` 0.8.5, Apache-2.0; SPDX 3.0 non è stato riletto: non accertato) |
| Node, Python (runtime) | `toolchains` dai passi 3-4 (`.nvmrc`, `.python-version`, Renovate); Kiri (mise) senza registrare la versione effettiva | toolchain (D), più una lacuna `unsupported_ecosystem` per ognuno | `pkg:generic/node`, `pkg:generic/python` | SemVer, PEP 440 | cicli di endoflife.date (oggi solo node e python, `daodan/security/scan.py:149-160`). Per le CVE dei runtime: nessun feed OSV dedicato (non accertato) | `cycles` nel catalogo | no | bassa | P2 |
| Go (toolchain e stdlib) | `go`/`toolchain` di `go.mod`; Kiri | toolchain (D); la stdlib arriva da SCIP come modulo inesistente | chiave OSV `stdlib`/`toolchain` dell'ecosistema `Go` | semver di Go. Ruolo distinto: `go1.22` non è `v1.22.0` (r4 E11) | OSV `Go` (`stdlib`, `toolchain`) | con Go | no | media | P1, con Go |
| JDK, .NET (runtime) | `toolchains` (Renovate, `dotnet-sdk` di `global.json`), Kiri (mise, SDK .NET) | toolchain (D) | `pkg:generic` | schema del prodotto (`jdk_major` in `versions.py`) | cicli di endoflife.date (distribuzioni JDK, `dotnet`). `Liberica JDK` è nello schema OSV senza archivio. Nessun feed OSV per OpenJDK e per il runtime .NET (non accertato) | — | no | media | P2 (cicli) |
| Bun, Deno (runtime) | `toolchains`; preparazione del runtime Deno | toolchain (D) | `pkg:generic` | SemVer | cicli di endoflife.date (`bun`, `deno`). Avvisi del runtime: non accertati | — | no | bassa | P3 |

### 3.11 Legenda

- **Evidenza** (c3 §4): D dichiarata; L lock (`kind: "locked"`); R risolta; I installata; Rf riferita dai simboli SCIP
  del passo 6; O osservata dal passo 7 (oggi nel rapporto compare come `referenced`). «—» vuol dire che al passo 9
  non arriva nulla. «Scartato» vuol dire che Renovate estrae il pacchetto ma `daodan/core/premap/renovate.py:1104-1124`
  lo butta senza lacuna (26 manager mappati).
- **Identità**: tipo PURL presente nell'indice ufficiale dei 43 tipi (riletto il 2026-12-13). Per la chiave di
  confronto vale D5: l'origine (registro o `vcs_url`) e, per le copie installate, la posizione e l'ambiente fanno
  parte di `component_id`.
- **Schema di versione**: il comparatore ufficiale di riferimento. Oggi `versions.py` conosce tre famiglie (PEP 440,
  node-semver, SemVer con il dialetto Cargo). Ogni schema nuovo entra in `versions.py` con un test differenziale
  contro lo strumento ufficiale, eseguito su Modal.
- **Fonte avvisi**: ecosistema OSV con dati nel bucket, poi altra fonte, oppure «nessuna». Un ecosistema presente
  solo nello schema, con l'archivio a 404, conta come «nessuna».
- **Dati offline**: archivio che il catalogo locale può tenere. «Nel catalogo» vale solo per npm, PyPI e crates.io.
- **Preventivo** (D1): Kiri blocca una radice solo se una release che la preparazione ha già estratto (esatta,
  bloccata o selezionata, con origine pubblica verificata) corrisponde a un record MAL del catalogo locale, con lo
  stesso matcher centrale. «Possibile» vuol dire che le coordinate esatte sono note prima che giri codice del
  progetto o delle dipendenze e che il feed contiene record MAL. «n.a.» vuol dire che non ci sono MAL o che Daodan
  non installa nulla per quella voce.
- **Complessità**: bassa = proiettare un fatto già estratto o aggiungere una riga di registro. Media = un produttore
  nuovo con lo strumento ufficiale e un adattatore semplice o già esistente. Alta = produttore, adattatore nuovo con
  test differenziale e, spesso, la catena intera (analizzatore, integrazione del build tool, Kiri, SCIP, dinamico).
- **Priorità**: P0 = verdetto sbagliato presentato come verificato. P1 = copertura falsata o prerequisito bloccante
  di un ecosistema ad alto volume. P2 = estensione utile, o una lacuna già visibile. P3 = ecosistema raro o senza
  fonte: basta una lacuna esplicita. Nessuna cella è P0 oggi; diventa P0 chi abilita un feed senza le modifiche
  della nota 3.

### 3.12 Note sulle celle principali

1. **Tre ecosistemi su oltre settanta voci.** Solo npm, PyPI e crates.io hanno `osv=` (`daodan/core/ecosystems.py:21-48`).
   Ogni altra voce, quando arriva al passo 9, diventa `unsupported_ecosystem` (`daodan/security/scan.py:100-109`).
   È una lacuna dichiarata, non un falso «verificato». Il collo di bottiglia è l'inventario, non il catalogo: per
   JVM, Go, .NET, Ruby e PHP arrivano quasi solo dichiarazioni, spesso senza versione.
2. **Manager Renovate non mappati** (c3 P1-03, r6 P1-A, P1 confermato). CocoaPods, `haskell-cabal`, `rebar`,
   `gleam`, `elm`, `cpanfile`, `unity3d`, `nix`, `homebrew`, `terraform`, `helmv3`, `kubernetes`, `gitlabci` e
   `pre-commit` spariscono senza lacuna. Così `partial` può diventare `ready`. Basta una sola correzione nel passo 3:
   registrare il pacchetto con lo spazio dei nomi canonico (`ecosystems.canonical`) e il `datasource`, perché diventi
   un `unsupported_ecosystem` visibile. Quali di questi manager esistano in Renovate 44.239.1: non accertato. Lo
   stesso lettore scarta `lockedVersion` (in `daodan/` il campo non compare mai). Per RubyGems, Composer, Pub, SwiftPM
   e Hex è il riuso più economico prima di scrivere lettori nuovi. Che l'estrazione locale lo compili per ogni
   manager: non accertato.
3. **Abilitare un feed non è una riga sola.** `sources.py:27` accetta solo `GHSA`, `MAL`, `PYSEC` e `RUSTSEC`.
   Abilitando Go, Hex, Hackage, CRAN, Julia, opam, Packagist o le distribuzioni senza cambiare quella riga, i record
   `GO`, `EEF`, `HSEC`, `RSEC`, `JLSEC`, `OSEC`, `DRUPAL` o `DEBIAN` verrebbero scartati in silenzio, e il risultato
   sarebbe un «controllato, nessun avviso» falso (P0 latente). `sources.py:49` confronta l'ecosistema per uguaglianza
   esatta, quindi non vede gli ecosistemi per release (`Debian:12`, `Alpine:v3.22`). `sources.py:56` scarta gli
   intervalli `GIT`. Gli intervalli `ECOSYSTEM` sono stringhe che lo schema OSV non interpreta: ogni ecosistema chiede
   il suo adattatore in `versions.py`.
4. **Hex, Pub, SwiftURL, Julia, Hackage/GHC, CRAN, opam a P2 (D4).** Il feed costa poco: archivi da 12 KB a 3,7 MB,
   licenze CC0, CC-BY o Apache-2.0. r5 metteva Hex, Pub, SwiftURL e Julia a P1. Qui scendono a P2 perché nessun passo
   registra oggi le loro release risolte: un feed abilitato prima del produttore darebbe solo righe `uncertain` o
   `unresolved_version`. Ogni abilitazione è una task legata alla task del suo produttore (lock letto con lo
   strumento ufficiale nel passo 3-4 o in Kiri) e al prefisso aggiunto al registro.
5. **Origine come identità (D3, D5).** Per Cargo la priorità è P1, come c2-verify conferma: crate git o di registri
   alternativi confrontate per nome con gli avvisi di crates.io danno falsi positivi e falsi negativi di identità,
   limitati alle crate non di registro. La correzione è un elenco consentito di due origini
   (`registry+https://github.com/rust-lang/crates.io-index`, `sparse+https://index.crates.io/`). Qualsiasi altra
   origine, compresi i prefissi che Cargo potrà aggiungere, diventa `unsupported_source`. La stessa classe vale per
   PyPI (indice privato e `source` di Poetry, r4 E16, P1 nella fusione con l'origine Cargo in PRB-13), per Composer (sotto-namespace del repository) e per JSR.
6. **JSR e Deno.** Il difetto attivo è l'identità (P1): il manager `deno` è mappato su `npm`, quindi un pacchetto
   `jsr:` può ricevere candidati npm di un pacchetto diverso. La copertura degli avvisi resta P2, ma oggi non esiste
   nessuna fonte (né OSV né GHSA): si arriva al massimo a una lacuna `no_feed` corretta.
7. **La colonna Rf non dà versioni da confrontare (D6).** Le referenze SCIP portano la versione dell'assembly per
   NuGet, una stdlib Go inesistente e pseudo-versioni troncate, e il nome `maven/<g>/<a>` per Maven. Oggi
   `daodan/security/inventory.py:75-82` le tratta come release selezionate. Servono solo come prova d'uso e per la
   priorità di presentazione. Un adattatore nel passo 6 (r4 E3, P1) è il prerequisito per abilitare Go, Maven e NuGet.
8. **Preventivo (D1).** Oggi c'è solo per npm. L'estensione ha senso dove esistono record MAL e la preparazione
   conosce le coordinate prima di eseguire codice: Yarn, pnpm e Bun (feed `npm`), PyPI, crates.io, NuGet e RubyGems.
   Per Go il valore è basso, per Maven e Gradle è parziale, per i sistemi operativi non si applica. Feed stantio o
   assente, vulnerabilità ordinarie e spostamento del parsing del lock nella preparazione Node seguono la tabella di
   decisione del §8.4.
9. **Sistemi operativi.** Un pacchetto di distribuzione si confronta solo con gli avvisi della sua distribuzione e
   release, per pacchetto sorgente, mai con la versione a monte. I backport darebbero falsi positivi certi: openssh
   `1:9.2p1-2+deb12u3` in Debian 12, curl `7.88.1-10+deb12u4`. Prima serve il campo d'ambiente (r6 P1-C): l'immagine
   di Kiri (`buildpack-deps:noble`, con `libssl-dev`, `libpng-dev` e altri) è infrastruttura di Daodan, non software
   del progetto. Per Ubuntu serve anche un limite di trasferimento per feed (910 MiB contro 768 MiB).
10. **Identità PURL corrette rispetto a d1 (D7).** Esistono `opam`, `luarocks`, `vcpkg` (con `port_version`,
    `triplet`, `repository_revision`, `vcs_url`), `bazel`, `otp`, `brew`, `alpm`, `oci`, `conda` e `cocoapods`. Non
    esistono `helm`, `bioconductor`, `githubactions`, `jsr`, `terraform` né `nix`. CocoaPods non è né in OSV né in
    GHSA. CPAN ha una fonte, CPANSA-DB, anche se non in formato OSV.
11. **RubyGems e Composer a P1 per il lock.** Così la matrice si allinea all'ordine già scritto in
    `docs/plans/copertura-dipendenze.md:104` («In parallelo acquisire lock di RubyGems e Composer»). d1 metteva
    Composer a P2. La differenza si scioglie in questo modo: P1 vale per il produttore (lock con lo strumento
    ufficiale nel container, oppure `lockedVersion` di Renovate se basta). Il feed e l'adattatore arrivano dopo, con
    il loro test differenziale. Per Ruby la catena intera è quella dell'esempio della regola del proprietario.
12. **Condizioni per ogni produttore nuovo (D11).** Ogni riga che chiede un produttore porta con sé:
    - una riga `VERSION_RULES` con le quattro condizioni, più una riga in `docs/upstream-gaps.md`, dove il
      comportamento cambia con la versione dello strumento. Esempi: `bun.lock` da Bun 1.2; `dependency:tree` in JSON
      dalla 3.7.0; `getAllComponents` di Gradle dalla 1.10; `dotnet package list` da .NET 10 (prima `dotnet list
      package`); sbt 1.x contro 2.x; `configureLog` di CMake dalla 4.1; `pylock.toml` secondo la versione di uv;
    - il dimensionamento e la visibilità della memoria;
    - la regola invalicabile: ogni comando che può eseguire codice del progetto (Gradle, `mvn`, `composer`, `mix`,
      `dart pub`, `swift package`) gira solo in Kiri, con un test che lascia un segno;
    - la valutazione della copertura di sicurezza secondo la scheda in otto punti, come criterio di completamento
      della tecnologia.
13. **Toolchain.** endoflife.date ha i prodotti `go`, `dotnet`, `bun`, `deno` e le distribuzioni JDK (verificato il
    2026-12-13), ma oggi Daodan indicizza i cicli solo per node e python. Per le distribuzioni endoflife.date dà solo
    identificatori CPE (Debian), quindi il fine supporto di Debian, Ubuntu, Alpine e RHEL resta fuori finché i cicli
    sono indicizzati per PURL (r2 P2-1). La finestra di freschezza npm di 900 s spetta al produttore (passo 4): è
    fuori dall'ambito della sicurezza, P3 lato produttore (D9).
14. **Fuori ambito dichiarato.** Nim, Crystal, Elm e Unity non hanno un tipo PURL né una fonte. Il kernel Linux
    (OSV `Linux`, 61 MiB) appartiene all'host; AOSP (OSV `Android`) è piattaforma, non dipendenza dell'app.
    Restano fuori anche altre voci senza produttore, anche quando una fonte esiste: Yocto (tipo `yocto`), le
    estensioni VS Code (tipo `vscode-extension`, ecosistema OSV `VSCode`) e Chrome (tipo `chrome-extension`), i
    plugin WordPress (ecosistema OSV `WordPress`), i modelli `huggingface` e `mlflow`. Ognuna resta una lacuna
    visibile con la sua causa, senza codice nel passo 9.
