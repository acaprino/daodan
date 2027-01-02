# Roadmap della copertura delle dipendenze

Stato del codice al **2 gennaio 2027** · [Roadmap generale](../roadmap.md) · [Schede degli strumenti](../reference/build-tools/README.md) · [Linguaggi](../reference/languages.md)

Questa pagina raccoglie le lacune note per le famiglie considerate. Un gestore assente dalla tabella resta
da valutare. La copertura effettiva di un progetto si legge nel suo rapporto e dipende anche da piattaforma,
file disponibili, comandi selezionati e autorizzazioni della singola analisi.

## Quali lacune riguardano il mio progetto?

| Domanda | Dove guardare |
|---|---|
| Come legge le dipendenze Mercury dopo la rimozione del processo Renovate? | [Piano di unificazione](unificazione-stack-analyzer.md), con i risultati del confronto sui lockfile e le estensioni studiate in OSV-Scalibr. |
| Quali versioni funzionano per una singola operazione? | [Registro delle prove](../upstream-gaps.md#version-support) e [piano per le combinazioni mancanti](compatibilita-versioni.md). La copertura degli avvisi si valuta a parte. |
| Kiri sa installare e compilare, ma mancano gli avvisi? | [Java e Kotlin, Go, .NET e C/C++](#ecosistemi-con-un-percorso-di-esecuzione). Il catalogo confronta oggi solo npm, PyPI e crates.io. |
| Daodan legge il manifesto, ma manca il percorso dinamico? | [Ruby, PHP, Dart, Swift e altri gestori](#manifesti-parziali-o-gestori-senza-percorso-dedicato). La tabella indica anche i gestori senza lettore dedicato. |
| Il progetto invoca FFmpeg o usa una libreria di sistema? | [Programmi esterni, sistema e immagini](#programmi-esterni-sistema-e-immagini). La versione effettiva può dipendere dalla distribuzione e dalle sue correzioni. |
| Che cosa conviene sviluppare prima? | [Ordine di lavoro proposto](#ordine-di-lavoro-proposto), con una prova di completamento per ogni obiettivo. Il dettaglio per fasi e task è nell'[analisi del motore SCA](analisi-motore-sca.md). |

## Come leggere la matrice

- **Lettura e modello** indica quali dichiarazioni o risoluzioni arrivano dai passi 3 e 4. Un manifesto può essere leggibile anche senza un modello eseguibile.
- **Preparazione e build** indica se Kiri sa predisporre l'ambiente ed eseguire i comandi pertinenti. Una build può risolvere più dipendenze di quante Daodan riesca a elencare.
- **Indice** indica l'analisi semantica del passo 6. **Dinamico** indica di quali chiamate il passo 7 può raccogliere prove durante l'esecuzione. Un comando generico o un servizio avviato può dare un esito senza fornire queste prove.
- **Avvisi** indica il confronto locale delle versioni al passo 9. «Sì» richiede un'identità compatibile, un'origine che possa essere il [registro pubblico](../architecture/services/security.md#packages-from-another-source), una versione verificabile e il catalogo. «No» lascia il componente rilevato nell'inventario con la causa. Il passo funziona anche con il dinamico spento.

Un esempio concreto è `fmt 10.1.1#2`. vcpkg può dare nome, versione e revisione del port, CMake può
costruire il progetto e Callgrind può osservare i test C++. Resta da dimostrare a quale sorgente e a quali
correzioni corrisponda il port prima di associare un avviso.

## Ecosistemi con un percorso di esecuzione

| Ambito | Lettura e modello | Preparazione e build | Indice | Dinamico | Avvisi | Lacuna da chiudere |
|---|---|---|---|---|---|---|
| Node.js · npm | Manifesti, lock, workspaces, installato e [override collegati al lock](../../benchmarks/mercury-kiri/README.md#node-overrides) | npm | JS/TS | JS/TS | Sì, npm | Copie senza origine verificabile, registri privati e richieste senza risoluzione. Il lock v1 non identifica la posizione delle copie. Una regola che restringe solo il proprio pacchetto (`minimatch@10`) non viene scritta. Il rapporto non dice ancora che una transitiva vulnerabile è bloccata da una regola del progetto |
| pnpm · Yarn · Bun | Versioni [dal lockfile](#versioni-lette-dai-lockfile), senza container. [Selettori pnpm e risoluzioni Yarn semplici](../upstream-gaps.md#node-override-selectors) | Gestore del progetto | JS/TS | JS/TS secondo il runner | Sì, pacchetti npm identificati | Un selettore da solo non prova l’installazione. Le `resolutions` di Yarn con un padre o un glob restano una lacuna del file. Installazioni senza `node_modules` leggibile, inclusa Yarn Plug’n’Play. Gruppo delle transitive di Yarn e Bun. Pacchetti di un registro pnpm [con un prefisso](../architecture/services/security.md#packages-from-another-source). Il pnpm che il lockfile fissa per sé (`packageManagerDependencies`, visto in Hono e Mealie) non diventa un componente, e i suoi avvisi non si controllano |
| Python · pip, uv, Poetry, tox, Poe the Poet, Hatch, PDM, Taskipy, Pipenv | Requisiti, grafi e ambienti secondo lo strumento; file pip anche in una [cartella nascosta](../architecture/steps/01-list-files.md#mechanics), se Git li traccia; una richiesta senza versione ha quella del suo vincolo `-c`, anche senza container; versioni [dal lockfile](#versioni-lette-dai-lockfile) di uv, Poetry, PDM, Pipenv e `pylock`; task e script Poe (`[tool.poe.tasks]`, `poe_tasks.*`), Hatch (`[tool.hatch.envs.*.scripts]`, `hatch.toml`), PDM (`[tool.pdm.scripts]`), Taskipy (`[tool.taskipy.tasks]`) e Pipenv (`Pipfile` `[scripts]`) letti staticamente ed espansi in CI | uv, Poetry e ambienti di test | Python | pytest, unittest, tox | Sì, PyPI | Varianti per piattaforma, ripristino di PDM e Pipenv in Kiri, ambienti non ripristinati e sorgenti private |
| Rust · Cargo, cargo-nextest | Metadati e grafo Cargo; versioni [da `Cargo.lock`](#versioni-lette-dai-lockfile); profili di `.config/nextest.toml` e suite `cargo nextest run` della CI | Cargo; nextest non si installa | Rust | Callgrind su `cargo test`, anche per le suite di nextest | Sì, crates.io | Identità dei fork, dipendenze Git e registri alternativi. Un crate che lo stesso lock prende da Git e da crates.io non si confronta con gli avvisi |
| Java/Kotlin · Maven e Gradle | Modello JVM, proprietà, cataloghi e coordinate, BOM importati con il ruolo `bom`, estensioni di build; versioni [da `gradle.lockfile`](#versioni-lette-dai-lockfile) | Sì, anche wrapper supportati | Java/Kotlin | Agente JVM | No | Versioni transitive selezionate per configurazione, versione dei consumatori decisa da un BOM esterno e confronto Maven |
| JVM · Ant e sbt | Modello e comandi | Ant senza ripristino generale, sbt con ripristino | Nessun indice dedicato ai due strumenti | Test JVM compatibili | No | Scala senza osservatore dedicato, classpath e indice incompleti |
| Clojure CLI · Zig | Modello nativo | Sì | No per questi linguaggi | Avvii/build, senza registratore dedicato | No | Indice, registratore e identità delle dipendenze |
| Go Modules | Moduli, workspace, sostituzioni e [requisiti indiretti](../upstream-gaps.md#go-module-requirements) con file e `group=indirect` | Go | Go | `go test` | No | `unsupported_ecosystem`. Mancano grafo selezionato, PURL, confronto versioni dei moduli e fonte autorizzata per gli avvisi Go |
| .NET · NuGet | MSBuild: riferimenti anche centralizzati e framework condivisi (`FrameworkReference`, senza versione); SDK MSBuild con versione, anche da `global.json` (`msbuild-sdks`, scopo `build`); `GlobalPackageReference` con la versione valutata; versioni [dal lockfile](#versioni-lette-dai-lockfile) di NuGet e Paket | SDK .NET | C# | `dotnet test` per C# | No | Risoluzione per framework e piattaforma, versione dei framework condivisi (quella del runtime scelto da `TargetFramework`), confronto NuGet, SDK nominati dai file importati e dai progetti `.wixproj`, `.sqlproj`, `.esproj`, `PackageDownload` e `DotNetCliToolReference`, copertura F# e VB |
| C/C++ · CMake, Conan, vcpkg | Grafo Conan o installato vcpkg tramite CMake; versioni [da `conan.lock`](#versioni-lette-dai-lockfile) | Ripristino nel percorso CMake | Clang | CTest e Callgrind | No | Provenienza, revisione e patch di ciascun artefatto, profili e target |
| C/C++ · Meson, Make, Autotools, Bazel | Modelli e comandi di compilazione secondo il tool | Sì, secondo il progetto | Clang, parziale per Bazel | Percorsi supportati da Callgrind | No | Identità delle librerie collegate, vendorizzate o compilate da sorgente |

TypeScript, Angular CLI, Nx, Turborepo e Lerna usano il percorso Node. Vite e Webpack possono passare
dagli script del progetto. Just, Task, Make, mise e i task runner Python Poe the Poet (`poethepoet`), Hatch (`hatch`),
PDM (`pdm`), Taskipy (`taskipy`) e Pipenv (`pipenv`, tutti coperti come pacchetti PyPI quando dichiarati nelle
dipendenze Python, con alias PyPI per `pdm`, `pipenv` e `hatch` in `ecosystems.py`) possono eseguire comandi di
un'altra famiglia.
L'esecuzione di un comando da sola non fornisce un indice o una registrazione delle chiamate.

Alcuni casi richiedono di distinguere lo strumento dai file che produce.

- Per **Python** Daodan legge dipendenze dichiarate, nodi comando statici ed espansione CI degli script per Pipenv
  (`Pipfile`), PDM (`[tool.pdm.*]`) e Hatch (`[tool.hatch.*]`, `hatch.toml`, incluse le dipendenze
  `[envs.*.{dependencies,extra-dependencies}]`), oltre a Taskipy (`[tool.taskipy.*]`). Le versioni di `pdm.lock` e
  `Pipfile.lock` arrivano [dal file](#versioni-lette-dai-lockfile). Restano da verificare il ripristino nativo in Kiri e
  la corrispondenza tra i loro ambienti e quello osservato. Conda e Mamba richiedono un percorso dedicato per canale,
  build e piattaforma.
- **cargo-nextest** è di solito un programma della CI, che lo installa con `taiki-e/install-action`, `cargo binstall` o
  `cargo install`: nessun manifesto lo dichiara. Il file `.config/nextest.toml` lo fa riconoscere nello stack e non dà
  una versione installata, quindi non entra nell'inventario e non riceve avvisi. Un crate `cargo-nextest` scritto in un
  `Cargo.toml` è invece una dipendenza come le altre: ecosistema `crates`, schema di versione di Cargo e avvisi OSV di
  crates.io, già presenti in `ecosystems.py`, `versions.py` e nel catalogo. Il passo 9 cambia in un punto: una lacuna del
  lettore `nextest` non rende incompleto l'inventario, perché quel file non può dichiarare dipendenze (`DECLARE_NONE` in
  [`coverage.py`](../../daodan/security/coverage.py)).

  **Esempio.** Il negozio ha `.config/nextest.toml` e la sua CI installa nextest con `taiki-e/install-action@v2`. Il
  rapporto mostra `cargo-nextest` tra le tecnologie e nessun avviso su di lui, anche se la versione installata dalla CI ne
  avesse uno.
- Per **Vue, Svelte e Astro** la lettura dei componenti e l'indice degli script o degli stili dipendono dal formato. Manca un osservatore specifico per ciascuno, anche quando il gestore Node ha installato le dipendenze.
- **SQL e PL/SQL** sono leggibili al passo 2. Mancano indice semantico e osservatore delle chiamate. Per fogli di stile e markup esistono lettori e un indice degli stili con limiti per formato. Manca un osservatore dedicato.

### Versioni lette dai lockfile

Dal 31 dicembre 2026 il passo 3 legge dai lockfile la versione esatta di ogni pacchetto, senza container. Mercury legge
da sé quelli di npm 7 e successivi, pnpm 9, Yarn e Bun, e con i lettori di
[OSV-SCALIBR](../adr/2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md) tutti gli altri. File, formati e limiti sono
nel [registro](../upstream-gaps.md#lockfile-readers).

**Esempio.** Il negozio ha un `Gemfile.lock` con `rack 3.2.3`. L'inventario mostra `rack 3.2.3` con il file da cui viene,
nello stato «Ecosistema non coperto», perché nessun archivio di RubyGems è abilitato. Prima mostrava solo la richiesta
`~> 3.2` del `Gemfile`, che resta in una riga a parte.

| Criterio | Copertura |
|---|---|
| Dipendenze identificabili | Le versioni bloccate, anche transitive, di npm (pnpm, Yarn, Bun, npm 6), PyPI, crates.io, RubyGems, Packagist, Pub, Hex, SwiftPM, CocoaPods, NuGet, Maven (Gradle), Hackage, CRAN, Julia e Conan |
| Campi e prova | Nome, versione, file del lockfile, `scope` dai gruppi espliciti o dai percorsi verificati e, per npm, PyPI e crates.io, da dove viene il pacchetto. La prova è di tipo `locked`. Quella di un'installazione resta separata |
| Identità | Già in [`ecosystems.py`](../../daodan/core/ecosystems.py). Aggiunto `cocoapods` |
| Versioni | [`versions.py`](../../daodan/core/versions.py) confronta npm, PyPI e crates.io. Le altre restano testo |
| Avvisi | OSV per npm, PyPI e crates.io, come prima. Gli altri ecosistemi sono `unsupported_ecosystem` |
| Registro e catalogo | Nessun nuovo adattatore. Gli archivi da abilitare sono nell'[ordine di lavoro](#ordine-di-lavoro-proposto) |
| Test, App e documentazione | [Inventario](../../tests/test_security.py), [dichiarazioni](../../tests/test_stack_package_declarations.py), [App](../../viewer/test/app-security.test.ts), [che cosa copre l'inventario](../architecture/services/security.md#what-the-inventory-covers) |

**Esempio.** Una libreria serve sia al servizio del negozio sia ai suoi test. Se i due percorsi portano alla stessa
versione, l’inventario e gli avvisi mostrano «Per la produzione e lo sviluppo». Una versione senza percorso resta
senza gruppo. Il [passo 4](../architecture/steps/04-find-modules.md) segue i grafi di Yarn, Bun, uv, Cargo e Bundler.
Per Yarn Classic e Berry e per i formati 5 e 6 di pnpm il [controllo](../architecture/services/security.md)
collega ogni richiesta del singolo `package.json` alla versione scelta, anche fra più versioni compatibili.
Se manca la voce corrispondente, la richiesta resta aperta.

**Esempio.** Il negozio usa `api`, i test richiedono `api[debug]`. Le librerie che servono soltanto a
`debug` risultano di sviluppo anche negli avvisi. Il passo 4 segue gli extra chiesti esplicitamente in
`uv.lock`, inclusi quelli di un altro membro del workspace. Un extra solo disponibile non assegna alcun gruppo.

**Esempio.** Il servizio del negozio usa una libreria solo su Windows, i test la usano ovunque. Se il
passo 5 ha indicizzato quel progetto su Linux, l’avviso riporta il gruppo di sviluppo e mostra nelle prove
l’ambiente di Kiri. Senza indice restano visibili i gruppi ordinari di tutte le piattaforme.

Per i collegamenti di `uv.lock` Daodan valuta le condizioni PEP 508 con i dati dell’interprete
registrato per quel file. Tutte le versioni restano nell’inventario. Una condizione di produzione
che i dati non bastano a verificare impedisce di indicare il solo sviluppo.

Lavoro che resta:

- distinguere gli ambienti effettivi di avvio e di test da quello di indicizzazione e riconoscere gli
  extra attivati solo da un comando;
- fuori da npm, PyPI e crates.io, collegare la richiesta del manifesto alla versione del lockfile, e distinguere i
  pacchetti di una cartella, di un repository o di un server privato. Serve prima di abilitare i loro avvisi;
- collegare i nomi di `Package.swift` agli indirizzi di `Package.resolved`, e quelli di `mix.lock` ai nomi di Hex.

### Dichiarazioni aggiunte il 2 gennaio 2027

**Esempio.** Il negozio importa nel `pom.xml` il BOM della sua piattaforma, scritto con le proprietà del POM, e prova la
cassa con un progetto che inizia con `<Project Sdk="Shop.Testing/4.0.2">`. Prima nessuno dei due arrivava
nell’inventario. Ora ci sono entrambi, con il file e la riga, nello stato «Ecosistema non coperto». Per pip gli esempi
sono nella [sua scheda](../reference/build-tools/pip.md#in-the-pipeline).

| Criterio | Maven e Gradle | NuGet | pip |
|---|---|---|---|
| Dipendenze identificabili | I BOM importati da un POM, anche con coordinate scritte come proprietà, e gli artefatti di `build/extensions`. Le librerie che un BOM gestisce non entrano. Da Gradle, anche le coordinate scritte dentro condizioni, cicli, funzioni, script applicati e source set Kotlin | Gli [SDK MSBuild](../reference/build-tools/dotnet.md#project-sdks) con una versione e i `GlobalPackageReference` | I requisiti dei file pip che Git traccia in una cartella nascosta e quelli scritti come URL con `#egg=` |
| Campi | Nome, `role` `bom`, file e riga, `expression` e versione quando una proprietà la dà. La condizione di una dipendenza Gradle è una lacuna alla stessa riga | Nome, versione richiesta, file e riga, gruppo `msbuild-sdks` (scopo `build`), condizione in `target`, progetti che li usano | Nome, vincolo di versione, marker, origine dell’URL, file e riga |
| Prova | Una richiesta del progetto, mai una versione installata | Lo stesso | Lo stesso. Un file che i comandi mostrano usato solo con `-c` non chiede nulla e non entra |
| Identità | `maven`, già in `ecosystems.py` | `nuget`, già in `ecosystems.py` | `pypi`, già in `ecosystems.py` |
| Versioni | `versions.py` non le confronta: restano testo | Lo stesso | PEP 440, già in `versions.py`. Senza una versione fissata il componente resta `unresolved_version` finché uv non la risolve in Kiri |
| Avvisi | Nessun archivio abilitato: `unsupported_ecosystem` | Lo stesso | OSV per PyPI, come prima. Un URL di un altro host resta `unsupported_source` |
| Registro e catalogo | Nessuna estensione e nessun adattatore | `purl` e `osv` entrano insieme alla fonte degli avvisi e allo schema di versione | Nessuna estensione e nessun adattatore |
| Test | [Pre-mappa di Maven](../../tests/test_codebase_map_premap_maven.py), [di Gradle](../../tests/test_codebase_map_premap_packages.py), [Mercury](../../mercury/src/rules/spec/jvm/component.test.ts) | [Dalla dichiarazione al passo 9](../../tests/test_nuget_project_sdks.py), [Mercury](../../mercury/src/rules/spec/nuget/component.test.ts) | [Dalla dichiarazione al passo 9](../../tests/test_codebase_map_premap_python_manifests.py), [perimetro](../../tests/test_findings_perimeter.py), [Mercury](../../mercury/src/rules/spec/python/lockfile.test.ts) |

**Esempio.** Il negozio scrive in `mise.toml` `"pypi:shop-lint" = "1.4.0"` e in un `Earthfile` `FROM rust:1.97.1-alpine`. Prima
nessuno dei due arrivava nell’inventario. Ora il primo è un pacchetto PyPI di sviluppo, che il passo 9 confronta con gli
avvisi, e il secondo un’immagine nello stato «Ecosistema non coperto».

| Criterio | Strumenti di mise | Immagini di un `Earthfile` |
|---|---|---|
| Dipendenze identificabili | I pacchetti che mise installa da cinque registri: `npm:`, `pypi:` o `pipx:`, `cargo:`, `gem:` e `dotnet:` | Le immagini di `FROM` e di `--pull`. Un bersaglio (`+deps`, `./web+dist`) non è un’immagine |
| Campi | Nome, versione richiesta, file, gruppo `tools`, uso di sviluppo. Nessun modulo li ha tra le sue librerie | Nome, tag, digest, file. Con un `ARG` nel tag l’immagine resta senza versione, e `FROM $BASE` non ne dà nessuna |
| Prova | Una richiesta del progetto, mai una versione installata | Lo stesso |
| Identità | `npm`, `pypi`, `crates`, `rubygems` e `nuget`, già in `ecosystems.py` | `docker`, già in `ecosystems.py` |
| Versioni | npm, PyPI e Cargo già in `versions.py`. RubyGems e NuGet restano testo | Nessun confronto, come per le altre immagini |
| Avvisi | OSV per npm, PyPI e crates.io. RubyGems e NuGet restano `unsupported_ecosystem` | `unsupported_ecosystem` |
| Registro e catalogo | Nessuna estensione e nessun adattatore | Lo stesso |
| Test | [Dai manifesti](../../tests/test_mercury_manifests.py) e [al passo 9](../../tests/test_security.py). L’App non cambia | [Dai manifesti](../../tests/test_mercury_manifests.py). L’App non cambia |

**Da decidere quando NuGet avrà gli avvisi.** Un SDK e un `PackageReference` con lo stesso nome e la stessa versione sono
un solo componente, con i due siti nelle prove e lo scopo `build`. `Component.scope` ignora una richiesta senza gruppo, per
ogni ecosistema: con gli avvisi quel componente dovrà dire anche `unknown`.

Gli [override npm](../upstream-gaps.md#node-override-selectors) non aggiungono dipendenze né campi: la versione resta quella
del lockfile. In `versions.py` entra solo `npm_ranges_overlap`. Il campo `requests` dei lock npm e le chiavi senza un rilascio
servono a scegliere la regola e non arrivano all'inventario. Sui 41 progetti del corpus con regole, componenti (70.786)
e avvisi (6.733) non cambiano.

### Identità aggiunte nei [lotti 3–8 di W2](../../benchmarks/stack-coverage/recurring-rest.md)

TanStack Query, Husky, Zustand, i18next, lint-staged e Handlebars seguono il percorso npm del progetto.
Crossterm, rustls e tracing usano Cargo, pytest-cov usa PyPI. Per gli avvisi servono sempre
il nome del pacchetto e la versione del singolo modulo. Il plugin di pubblicazione Sonatype ha
coordinate Maven. Una sorgente crates.io, un download del wrapper Maven o una risorsa jsDelivr
identificano il fornitore e da soli non risolvono una versione. `node:test` fa parte di Node.js.

La configurazione iOS, le pipeline Buildkite e Mergify, il Gateway Istio e un riferimento a Jina
Reader non aggiungono pacchetti installati. Per Authelia resta da verificare l'immagine risolta.
Lo scanner include `rork-xcode` 0.13.0 e `properties-file` 5.0.8
per leggere i file di configurazione. Sono dipendenze dello scanner, separate da quelle del progetto.

## Manifesti parziali o gestori senza percorso dedicato

Queste integrazioni non coprono l'intero percorso dal ripristino all'osservazione. Per le famiglie di
pacchetti qui elencate mancano gli avvisi specifici. Un pacchetto npm identificato in un altro ambiente
segue la riga npm. Un'immagine del progetto può comunque avviare un'applicazione.

| Ambito | Quanto arriva oggi | Prossima prova utile |
|---|---|---|
| Ruby · Bundler, RubyGems | `Gemfile`, `*.gemspec`, dichiarazioni, versioni di `Gemfile.lock`. La riga `ruby` del `Gemfile` è la versione del linguaggio: non è una gemma e oggi non arriva come runtime | Confrontare `Gemfile.lock` con le gem effettive per gruppo e piattaforma |
| PHP · Composer | `composer.json`, dichiarazioni, versioni di `composer.lock` divise tra produzione e sviluppo, e script utente (`composer-scripts`: suite PHPUnit/Pest, avvii `dev`/`serve`/`start` con porta e legame ai passi/servizi CI, separati dagli hook di installazione; passo 7 emette `runner_not_observed` / `start_runner_not_supported`) | Confrontare lock e installato distinguendo estensioni, runtime e pacchetti |
| Dart/Flutter · Pub, Melos | `pubspec.yaml`, `melos.yaml`, workspace e SDK dichiarati, versioni di `pubspec.lock` | Distinguere Pub, SDK, path e Git in un workspace |
| Swift · SwiftPM e Xcode | `Package.swift` parziale, versioni di `Package.resolved` con l'indirizzo del repository come nome. Il file `project.pbxproj` identifica il progetto Xcode. Un pacchetto di `project.pbxproj` o `Package.swift` ha il nome che SwiftPM gli dà, l'ultimo elemento dell'indirizzo, e l'indirizzo non resta nella riga | Correlare i nomi di `Package.swift` con gli indirizzi, la revisione e il prodotto. Un progetto Xcode da solo non identifica un pacchetto |
| Apple · CocoaPods, Carthage | [Il passo 1 conserva Podfile e Podfile.lock](../../benchmarks/stack-coverage/recurring-2.md) senza eseguire Ruby. Ogni pod di `Podfile.lock` ha identità e versione (ecosistema `cocoapods`, `unsupported_ecosystem`). Carthage resta senza percorso dedicato | Verificare lock e framework per piattaforma. Prima del confronto degli avvisi per i pod servono regole di confronto, fonte con licenza verificata e relativo adattatore |
| Elixir/Erlang · Mix, Hex | `mix.exs` parziale, versioni di `mix.lock` e `rebar.lock` | Confrontare le versioni con quelle installate, anche in un progetto umbrella |
| Deno | `deno.json` e `deno.jsonc`, richieste npm e preparazione del runtime | Risolvere lock, import map e provenienza npm o URL |
| Deno · JSR | Mercury distingue gli import e gli operandi letterali `jsr:` da `npm:`. Conserva ecosistema `jsr`, nome, richiesta e file. Il controllo segnala `unsupported_ecosystem` | Verificare le selezioni in `deno.lock`, la forma PURL e le regole di versione. Prima di abilitare il confronto servono una fonte di avvisi con licenza verificata, il suo adattatore e prove del rapporto e dell’App |
| Haskell · Cabal, Stack, Hackage | Rilevamento `*.cabal` e workspace `stack.yaml`, versioni di `cabal.project.freeze` e `stack.yaml.lock` | Acquisire il piano effettivo con flag e componenti |
| Julia · Pkg | `Project.toml`, nomi dichiarati, versioni di `Manifest.toml` | Legare UUID e release di `Manifest.toml` all'ambiente effettivo |
| OCaml · Dune, opam | Rilevamento `dune-project`, nessun risolutore opam | Identificare lo switch e i pacchetti risolti |
| R · CRAN, renv | Versioni dei pacchetti CRAN di `renv.lock` | Collegare `DESCRIPTION`, `renv.lock`, repository e libreria installata |
| C++ · MSBuild Windows | `*.vcxproj`, `*.vcproj` | Provare una build nativa e il collegamento ai pacchetti per configurazione |
| GitHub Actions, GitLab CI e SourceHut Builds | Riferimenti, alcuni strumenti e prerequisiti dei job (inclusi `.build.yml` e `.builds/*.yml` su immagini Ubuntu 24.04) | Risolvere tag e revisioni, distinguere azioni e immagini dai pacchetti che installano; su SourceHut con immagini non Ubuntu (`archlinux`, `alpine/*`, `*bsd`) i `packages` non usano APT e restano una lacuna esplicita. Le azioni composite del progetto danno anche le versioni degli strumenti che impostano, come passi del lavoro che le chiama: nel corpus dieci progetti, e in `normcap` è l'unica. Nei workflow la versione scritta in `with` si legge [solo per i runtime](../reference/tool-playbook.md#ci-evaluation--apt-prerequisites), non per strumenti come uv o golangci-lint |
| Forgejo Actions e Gitea Actions | Le azioni di `uses:`, i servizi, i pacchetti APT e le versioni degli strumenti dei workflow in `.forgejo/workflows/` e `.gitea/workflows/`, come per GitHub Actions. Mercury legge già queste cartelle. Un'azione su un altro host (`https://code.forgejo.org/actions/checkout@v6`) entra nell'inventario con l'host nel nome, una con l'indirizzo di `github.com` con il suo nome breve | L'ecosistema `github-actions` resta `unsupported_ecosystem`. OSV ha la fonte `GitHub Actions` (GHSA, CC-BY-4.0), non abilitata nel catalogo; per le azioni di altri host non è stata trovata una fonte. `versions.py` non conosce lo schema dei tag. Per abilitarla servono il campo `osv` in `ecosystems.py`, il confronto dei tag, l'adattatore del catalogo e l'host nell'identità (PRB-61, T-82). `actions/checkout@v4` in un workflow Forgejo viene da `data.forgejo.org`, ma nell'inventario ha lo stesso nome dell'azione di `github.com`. Serve l'host di origine nell'identità prima di confrontare le versioni |
| mise · strumenti da un registro di pacchetti | `npm:`, `pypi:` o `pipx:`, `cargo:`, `gem:` e `dotnet:` di `mise.toml` e `.tool-versions` come pacchetti di npm, PyPI, crates.io, RubyGems e NuGet, gruppo `tools`, uso di sviluppo | Leggere `mise.lock` e il pacchetto che mise ha installato. Restano fuori `go:`, `spm:`, `conda:`, i file di rilascio, i plugin e i registri privati |
| Terraform e Buf | Lettura di moduli e manifesti | Acquisire identità e versioni di provider, moduli e plugin |

**Esempio.** Il negozio scrive in `mise.toml` `"npm:shop-schema-tool" = "2.1.0"`. Daodan elenca quel pacchetto npm e il passo 9
ne controlla la versione. Nessun modulo lo ha tra le sue librerie, perché mise lo installa in una cartella a parte. La versione
di Flutter in `.fvmrc` invece non arriva: nessun lettore apre quel file.

## Programmi esterni, sistema e immagini

| Ambito | Capacità attuale | Lacuna |
|---|---|---|
| Ubuntu · APT, apt-get, dpkg | Kiri installa pacchetti espliciti da comandi ammessi. Quando la configurazione di CMake o Meson fallisce, installa i pacchetti che lo strumento non ha trovato e li scrive nell'inventario ([decisione](../adr/2026-12-27-install-the-ubuntu-packages-the-configure-of-a-c-or-cpp-project-lacks.md)). Fa lo stesso con quelli delle librerie che le crate di un programma Rust con una finestra dichiarano per system-deps. La preparazione desktop cerca con `ldd` le librerie mancanti. Per Python consulta anche i `Depends` nativi tramite `python3-apt` di Ubuntu solo se nome sorgente e pagina del progetto coincidono. Questa misura di supporto resta separata dall'inventario | Acquisire versione installata, pacchetto sorgente, distribuzione, architettura e correzioni del fornitore |
| Debian · APT, dpkg | Alcune build di immagini possono usare APT | Manca un inventario Debian per distribuzione e versione, separato dall'Ubuntu di Kiri |
| Alpine · APK | Uso interno e casi di build Dockerfile, con limiti sulle sorgenti HTTP | Manca un percorso generale per i pacchetti APK del progetto |
| RPM, DNF, YUM, Zypper, Pacman | Nessun gestore dedicato per il progetto (incluse le liste `packages:` di SourceHut su immagini Arch o Fedora) | Distinguere distribuzioni, epoca, versione, release e architettura |
| Nix e Nixpkgs | File `.nix` nell’inventario. I nomi degli input di un flake non identificano i pacchetti installati | Correlare il lock con le derivazioni effettive, definirne identità, versioni e fonte degli avvisi |
| Homebrew · macOS e Linux | Nessun gestore dedicato | Formule, cask, revisioni e piattaforma |
| WinGet, Chocolatey, Scoop · Windows | Nessun gestore dedicato | Identità del produttore e versione effettiva su Windows |
| Eseguibili e runtime | Richieste degli strumenti e alcuni pacchetti dichiarati. Il passo 3 riconosce le richieste esplicite di FFmpeg con `apt-get install` e `apk add` | Identificare l'eseguibile realmente usato, la distribuzione, la versione e la fonte degli avvisi anche per FFmpeg e ImageMagick |
| Librerie native | Alcuni grafi e librerie condivise nella preparazione desktop | Collegamento statico, copie incorporate, commit e patch per OpenSSL, zlib, Qt, OpenCV e simili |
| Docker, Compose, BuildKit | Riferimenti a immagini e servizi, alcuni avvii e build | Collegare il digest effettivo ai componenti dell'immagine. Il digest scritto accanto all'etichetta è un campo a parte della mappa, e il passo 9 lo riporta nel requisito (`3.24@sha256:…`), anche quando non è `sha256`. Distinguere build e runtime: un'immagine da cui il build copia soltanto ha `group` `COPY` o `RUN`, che l'inventario mostra e che lo scopo non usa ancora. Le immagini dei file Quadlet (`*.container`, `Image=`) non hanno un lettore. Quelle di un `Earthfile` si leggono come quelle di Compose, senza il valore degli `ARG`. Un contesto con nome passato al build si legge come immagine |
| Dev Containers · Features OCI | Il passo 4 legge da `devcontainer.json` l'immagine, con nome e riga, e le Features pubblicate (`ghcr.io/devcontainers/features/php:1`), con tag o digest e riga. L'immagine è un componente `docker`, la Feature un `devcontainer-feature` `unsupported_ecosystem`. Dal 2 gennaio 2027 il `version` di una Feature ufficiale di un linguaggio (`features/node` con `"version": "22.14.0"`) è anche uno strumento di quel file. Di Node e Python scritti con tre numeri il passo 9 controlla il ciclo di supporto | Nessuna fonte di avvisi copre le Features e il tag non è una versione risolta. Leggere `devcontainer-lock.json` per il digest e inventariare i pacchetti che lo script della Feature installa. Restano fuori le Features locali o da URL |
| Helm, Kustomize, Skaffold | Profili e rendering secondo lo strumento | Separare immagini dichiarate e distribuite. Nessuna deduzione di versione da un nome di servizio |
| SBOM · CycloneDX e SPDX | Manca un'importazione generale al passo 9 | Conciliare identificativi, hash e provenienza con la revisione del progetto |

Per esempio una richiesta APT di `ffmpeg` indica un prerequisito. Il pacchetto `ffmpeg` di un registro
di linguaggio, il binario del sistema e una copia inclusa in un'immagine possono avere origini diverse.
Lo stesso vale per server e servizi come PostgreSQL, Redis o Nginx. La presenza di un client non
identifica la versione del server.

## Ordine di lavoro proposto

| Ordine | Lavoro aperto | Criterio di completamento |
|---|---|---|
| 1 | Estendere gli avvisi dove esiste già una risoluzione utilizzabile. Partire da Maven, NuGet e Go. RubyGems, Composer, Pub e Hex hanno già le versioni dei lockfile | Per ogni ecosistema, verificare identità, confronti col gestore nativo, sorgente degli avvisi, termini di riuso e confini tra release affette e corrette |
| 2 | Collegare Conan, vcpkg e pacchetti Ubuntu alle versioni effettive, comprese le dipendenze esterne | Dimostrare con casi reali una correzione della distribuzione a parità di versione originale e distinguere una libreria incorporata da una installata |
| 3 | Completare i gestori fermi alla lettura. Partire da Bundler e Composer, poi Pub, Mix e SwiftPM | Provare separatamente il ripristino isolato in Kiri, la build, l'indice e una chiamata registrata da un test. Registrare ogni limite residuo |
| 4 | Estendere immagini e SBOM agli altri sistemi e gestori | Unire solo componenti con identità dimostrabile, mostrare divergenze e componenti esclusi, verificare i casi senza catalogo |
| 5 | Valutare le famiglie restanti su progetti rappresentativi | Per ogni famiglia indicare i casi misurati, il costo e quali passaggi restano scoperti |

Le priorità sono proposte, senza date di rilascio. L'[analisi del motore SCA](analisi-motore-sca.md) (§11 e §15) segue questo ordine e aggiunge in testa i prerequisiti comuni: registro, catalogo v2 e adattatori di versione. Per aggiornare una riga, collegare la scheda dello strumento
e una prova ripetibile del passaggio interessato. I risultati dei casi reali sono nei
[benchmark](../../benchmarks/tool-coverage/). I difetti degli strumenti esterni hanno un
[registro distinto](../upstream-gaps.md).

## Dove controllare

- [Lettori dei manifesti](../../daodan/core/build_units.py), [modelli](../../daodan/core/premap/) e [preparazione](../../daodan/core/preparation/__init__.py).
- [Famiglie eseguibili](../../daodan/core/dynamic/runner.py), [comandi di test](../../daodan/core/test_runners.py), [osservatori](../../daodan/core/dynamic/) e [indicizzatori](../../daodan/core/indexers/).
- [Registro degli ecosistemi](../../daodan/core/ecosystems.py) e [controllo di sicurezza](../architecture/services/security.md). `daodan security ecosystems` mostra gli identificativi e i cataloghi abilitati.
- Nell'App, **Analisi → Sicurezza dipendenze → Ricontrolla dipendenze** mostra le voci del progetto. Il filtro **Inventario** è diviso per ecosistema.
