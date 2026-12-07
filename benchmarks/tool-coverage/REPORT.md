# Build tool su progetti reali

Ogni riga riporta l'operazione arrivata fino al container di Daodan su Modal. I risultati JSON conservano repository, commit, cartella, comando, codice di uscita ed evidenza. Un avvio TCP riuscito prova l'apertura della porta indicata. Un test di Daodan con esito verde può anche verificare che un errore previsto venga riportato correttamente.

Il perimetro comprende le integrazioni di build, i ripristini delle dipendenze e gli strumenti invocati dagli script del progetto. Il catalogo dello stack include anche tecnologie che Daodan riconosce a partire da file o dipendenze. I livelli sono descritti nel [catalogo](README.md).

## 1. Task e container

| Strumento | Progetto | Esito su Modal |
|---|---|---|
| GNU Make | `antirez/kilo` | `make -pnk` trova `kilo`. `make kilo` produce l'eseguibile. |
| GNU Make, passo 7 | `cesanta/mongoose` 7.20, `madler/zlib` v1.3.1 | La famiglia `make` costruisce con `make example` e avvia con `make all` il server REST di mongoose (porta 8000). Su zlib, il cui `configure` scrive il Makefile, gli obiettivi sono citati in `Makefile.in` (`check` alla riga 80, quelli con il nome in una variabile alla loro regola), senza `command_origin_missing`; `./configure` e poi `make check` sotto Callgrind escono con 0 e danno 309 siti di chiamata. [Risultato](results/task-runners.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-gDVXyRJ3yACQIioNW2r8rS) |
| Just | `casey/just` | Il modello JSON trova `quine`. `just quine` compila e confronta l'output con l'originale. |
| Just, passo 7 e import | `pivoshenko/catppuccin-startpage`, `thechangelog/pipely` | La famiglia `just` esegue `just run-dev-server` e la porta 8000 risponde. Le 16 ricette che un justfile di pipely importa da `../../just/fly.just` sono citate in quel file; le 2 di `flyctl.just` e `op.just` restano senza riga: la grammatica tree-sitter di Just non legge `[private]` su una variabile. [Risultato](results/task-runners.json) |
| Mise | `alexrios/uuid` | Il modello JSON trova `test`. `mise run test` esegue i test Zig del progetto. |
| Mise, passo 7 | `atomfinger/brunost`, `NeckBeardPrince/nes-outage-status-checker` | La preparazione installa con mise Zig 0.16.0 e Python; la famiglia `mise` esegue `mise run build` e `mise run demo:start` (porta 8765) senza rete né installazioni; il secondo progetto risponde a `mise run serve` sulla porta 8000. [Risultato](results/task-runners.json) |
| Task | `go-task/task`, `CircleCI-Public/chunk-cli` | La CLI risolve `sleepit:run` fra 207 Taskfile. Daodan compila ed esegue `sleepit version`. Il secondo progetto produce l'eseguibile con `task build`. |
| Task, passo 7 e nomi | `RemyVim/ink-if-story-template`, `koaning/arxiv-frontpage` | La famiglia `task` esegue `task serve` e la porta 8000 risponde. Il `taskfile.yml` minuscolo di arxiv-frontpage è elencato da Task (`index` alla riga 4). [Risultato](results/task-runners.json) |
| Docker Compose | `docker/awesome-compose` (`flask`), `open-telemetry/opentelemetry-demo`, `sissbruecker/linkding`, `chrisvel/tududi` | La CLI risolve il modello e Daodan conserva il nodo `docker compose up web`; l'osservatore avvia `web` dal modello e rileva la porta 8000. Su otel-demo il modello completo esce con le porte del `.env`, su linkding con `.env.sample` al posto di `.env`; tududi, che chiede `DB_PASSWORD`, resta al fallback `--services`. |
| BuildKit | Stesso progetto Flask | Daodan legge il Dockerfile, risolve lo stage `builder`, costruisce e importa l'immagine. |
| BuildKit, Containerfile e stage di test | `jelmer/xandikos`, `mrc-ide/covid-sim`, `BretFisher/docker-ci-automation` | Un `Containerfile` da solo è costruito, importato e avviato (porta 8000). Lo stage `test` che un passo CI costruisce per nome, letto dal comando `build` di buildx, è costruito dal passo 7: i suoi `RUN` passano su covid-sim (21 minuti) e su docker-ci-automation. [Containerfile](results/buildkit-containerfile.json) · [Stage CI](results/buildkit-ci-stages.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-CcXxRNK3cWfect0BLP5KoZ) |
| Zig | `mitchellh/libxev`, `ziglibs/ini` | I target nativi arrivano alla v6 con la cartella proprietaria. Passano 37 test epoll di libxev e 16 test di ini in `tools/ini`. La suite intera di libxev registra 107 passati, 4 saltati e 35 falliti per `io_uring`. |

[Risultati task e container](results/native-real.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-0vKoWnnQNSzWdzBbNSx4d4) · [Task con verifica d'integrità](results/native-verified-task.json) · [Risultati Zig](results/zig-runtime.json) · [Modal Zig](https://modal.com/apps/alfio-caprino/main/ap-KKPSWNQ1CHD9qdLyp1fwd9) · [Profilo seccomp Docker](https://docs.docker.com/engine/security/seccomp/)

Compose ha una misura separata per gli esempi `.env`. Dopo la copia, `config` riesce in tre casi su quattro. In tududi, l'esempio lascia da impostare `DB_PASSWORD`. La prova Flask verifica build, avvio e porta. Helm, Kustomize e Skaffold hanno prove separate di risoluzione dei profili e rendering su progetti pubblici. A 5/5 renderizzano offline base, overlay, file values e subchart `file://`, e legano artefatti, workload, porte e Service ai moduli fino allo Step 8: 5 prove su 5 (`bank-of-anthos`, `skaffold` `getting-started` senza profili, `linkerd2`, `cloud-on-k8s`). [Risultati `.env`](../box-context/results/compose-env.json) · [Prove sui profili](../project-model/README.md#strumenti-ufficiali-dei-profili-nel-container-t2f2) · [Profili a 5/5](../project-model/README.md#profili-kubernetes-a-55-7-dicembre-2026) · [Risultati](results/k8s-profiles.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-S9JXb71ExKwoFKS7ScbHeX)

**`cart` è un modulo di otel-demo.** Il suo Dockerfile appartiene al modulo `cart`, con contesto di build nella radice condivisa. Compose pubblica `docker compose up cart` come candidato. Il suo progetto .NET viene compilato e passa **3 test su 3** dalla cartella `src/cart`. Su Modal il servizio costruito da BuildKit ha risposto `SERVING` via gRPC sulla porta 7070. Tutto viene dal piano di Daodan, senza cablaggio nella prova: il Dockerfile che il `.env` nomina (letto da BuildKit), le variabili, e i fratelli di `depends_on` con le loro condizioni. Flagd e Valkey sono pronti; `otel-collector` fallisce senza socket Docker né `/hostfs`, e cart non lo attende (`service_started`). [Prova di Cart e Compose](results/compose-runtime.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-cM7Tz1H8wtDcInLMxexVpk)

Quando `config` con l'interpolazione fallisce (tududi), Daodan usa l'elenco ufficiale dei servizi senza risolvere l'ambiente. I nodi sono parziali e conservano le fonti e la lacuna della configurazione completa. La misura precedente, su otel-demo e linkding prima delle porte e degli esempi `.env`, resta in [compose-env-fallback.json](results/compose-env-fallback.json) · [Test di cart precedenti](results/otel-cart-tests.json) · [CLI Compose](https://docs.docker.com/reference/cli/docker/compose/config/)

## 2. Compilazione

| Strumento | Progetto | Esito su Modal |
|---|---|---|
| Go | `google/uuid` | Il modello nativo trova il modulo e il runner esegue `go test -vet=off ./...`. Il compilatore incluso soddisfa il minimo del progetto. |
| Cargo | `BurntSushi/byteorder` | `cargo metadata --no-deps` recupera il modello quando manca il lockfile. Passano 802 test dell'osservatore Rust. |
| CMake e Ninja | `xiph/ogg` | File API, configurazione e build con generatore Ninja riuscite. Passano gli eseguibili `test_bitwise` e `test_framing`. Il progetto registra zero test in CTest. |
| CMake, eseguibili e CTest | `madler/zlib` v1.3.1 | La File API nomina quattro eseguibili, `ctest --show-only=json-v1` due test: sei nodi di comando e quattro avvii. Il passo 7 configura in preparazione, costruisce e avvia `example`, che esce con codice 0. [Risultato](results/cmake-executables.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-7d1XqWSVi2urZnJa7fGWeo) |
| Meson | `xiph/opus` | Introspezione, configurazione e `test_opus_api` riusciti. La prova include `package_version` dall'archivio ufficiale verificato. Al checkout copiato da Git manca il dato di versione. |
| Autotools | `xiph/ogg` | `autoreconf -fi`, `configure` e `make check` riusciti. |
| Bazel | `google/googletest` | `query` e `mod graph` risolvono il target `//googletest/test:gtest_unittest`. Il target passa quando `fetch` e `test` condividono la stessa identità nel container. La separazione delle fasi ha esposto un problema di accesso alla cache. |
| vcpkg | `MicrosoftDocs/vcpkg-docs`, esempio ufficiale CMake | Daodan ripristina fmt, cxxopts e range-v3, modella il target `fibo` e compila il programma. L'eseguibile stampa `fib(10) = 55`. |
| Conan | `conan-io/examples2`, esempio ufficiale CMake | Daodan ripristina zlib 1.3.1 e usa il toolchain generato da Conan. L'eseguibile comprime 207 byte in 149 byte. |
| vcpkg e Conan, grafo e passo 7 | gli stessi due esempi | Dopo il restore del passo 4 Daodan legge ciò che il gestore ha risolto: per vcpkg l'albero installato (`vcpkg list`, `x-package-info`) collega il progetto a cxxopts 3.3.1#1, fmt 12.2.1 e range-v3 0.12.0#5 (5 pacchetti); per Conan `conan graph info` lo collega a zlib 1.3.1 (`package_graphs`). Il passo 7 ripristina come il passo 6, configura Debug (Conan: il progetto Debug su zlib Release), compila e avvia `fibo` e `compressor`, che escono con 0. [Risultato](results/cpp-packages.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-ndQZ0aW3gctIQ79WfWo2oF) |

[Risultati compilatori](results/compiled-real.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-pmNxCNB8dCiPJow5zsZd8T) · [Ripetizione Bazel](results/bazel-real.json) · [Modal Bazel](https://modal.com/apps/alfio-caprino/main/ap-CTAIIMdPj43fZGMUBdmcnx)

L'esempio vcpkg fissa il commit del progetto e risolve i pacchetti dal registro al momento della corsa. [Risultati vcpkg e Conan](results/package-native.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-XYWMjLAkugDi8nFtlHmT63)

## 3. JVM e .NET

| Strumento | Progetto | Esito su Modal |
|---|---|---|
| Ant | `apache/ant` | Il modello Ant trova il target `jars`, che produce `ant.jar`. Le fixture XML volutamente invalide mantengono il messaggio del parser. |
| Ant, test JUnit | `norkator/cryptography` | Il modello di Ant dà i task di ogni target: `Cryptography` esegue `<junit fork="yes">`. Lo step dinamico lancia `ant Cryptography` con l'agente JVM: 117 test (3 errori del progetto) in 39 JVM, 1982 siti collocati. `rjo1970/dumbster` (`javax.activation`) e `hunterhacker/jdom` (`source="1.5"`) non compilano sul JDK 17. [Risultato](results/ant-junit.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-frHHFDLqE34Ps9X8smDv77) |
| Maven | `apache/commons-csv` | POM effettivo e `mvn test` riusciti con locale UTF-8. Maven riporta 923 casi, 11 saltati e zero fallimenti. |
| Gradle | `gradle/gradle-build-scan-quickstart` | Modello nativo e `gradle test` riusciti. |
| sbt | `scala/scala-java8-compat` | Modello nativo e 25 test mirati riusciti. La suite intera passa 115 casi su 116. Il caso restante richiede un download da `git.io`, bloccato dal perimetro di rete. |
| .NET, MSBuild e NuGet | `dotnet/samples`, `core/console-apps/HelloMsBuild` | Il modello MSBuild, `dotnet restore` e l'avvio riescono. Il programma stampa `Hello World!` con roll-forward esplicito da .NET 7 alla versione disponibile. Il campione usa il framework di base. |
| Clojure CLI | `cognitect-labs/test-runner`, `clojure/tools.namespace`, `clojure/tools.deps` | I nodi prodotti da Daodan eseguono `-M:test` con 4 test e 11 asserzioni e `-X:test` con 26 test e 62 asserzioni. L'alias `:test` che modifica solo la classpath resta fuori dai comandi. |

La [prova di Stack Analyser su Modal](https://modal.com/apps/alfio-caprino/main/ap-m2IqspRXCeGrk2YbwSZ9DE) verifica Maven, Gradle, sbt e .NET. La release fissata da Daodan riconosce quei quattro strumenti. Ant parte dal manifest `build.xml`. La regola per Ant nel repository di Stack Analyser attende un rilascio e il relativo aggiornamento del pin.

Clojure si attiva da `deps.edn` anche accanto a un POM Maven. Il modello ufficiale di tools.deps attribuisce i comandi al manifest proprietario e conserva la cartella di invocazione. La release fissata di Stack Analyser non emette l'ID `clojure` nei tre casi misurati. I task `-T`, le composizioni fra alias e gli argomenti obbligatori restano fuori da questa misura. [Risultati Clojure](results/clojure-integration.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-1IKeEXuFQ9cFNIZrPJiheZ) · [Rilevamento dello stack](results/clojure-stack.json)

[Risultati JVM e .NET](results/jvm-real-graph.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-36fpH4Of4SLG9GLTB47l31) · [Diagnostica Ant](results/ant-real-diagnostics.json) · [Modal Ant](https://modal.com/apps/alfio-caprino/main/ap-64vC5yZiLB5hxZWE5giRr4)

## 4. JavaScript e Python

| Strumento | Progetto | Esito su Modal |
|---|---|---|
| npm e Webpack | `nicolargo/glances`, `glances/outputs/static` | Il modello npm trova la build e l'avvio del modulo. Webpack compila e l'osservatore rileva la porta 61209. |
| pnpm e TypeScript | `pmndrs/zustand`, `PallabDev/Monorepo-Setup` | 289 test Vitest con pnpm e `tsc --noEmit` su `zustand`; wrapper `{T}/bin/tsc` usa il `node_modules/.bin/tsc` del progetto (`Version 7.0.2` su `Monorepo-Setup` invece del fallback `6.0.3`), legge `tsconfig*.json` con tree-sitter JSON (commenti e `extends` array TS 5+) ed emette `command_files` (`build`/`typecheck`/`compile`) e `builds` `tsc -b`. [Risultato](results/lotto2-turbo-tsc-bun.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-1cXZLLmd3pudrTrCxdNcUV) |
| Yarn | `yarnpkg/example-yarn-package` | Ripristino dal lockfile ed esecuzione del test Jest riusciti con Yarn 1.22.22. |
| Bun | `elysiajs/elysia`, `daodan/explore-fixtures/bun-dev` | `bunsh` instradato in `build-tools.json`; `bun.lock`/`bun.lockb`/`unlocked` nel restore; `bun run build` produce 120 file sotto `dist/` su `elysia`; con `.bun-version` `1.4.4`, `app.observe` avvia `bun run dev` fino a `ready` su `http://localhost:3000/`. `bun test` resta non osservabile su JavaScriptCore (`runner_not_observed`). [Risultato](results/lotto2-turbo-tsc-bun.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-1cXZLLmd3pudrTrCxdNcUV) |
| Vite | `mutoe/vue3-realworld-example-app` | Lo script costruisce `dist/index.html`. L'avvio via pnpm raggiunge la porta 4173. |
| Angular CLI | `gothinkster/angular-realworld-example-app` | Il modello legge il progetto `angular-conduit`. La build in configurazione `development` produce il bundle e `ng serve` raggiunge la porta 4200. |
| Angular CLI, target e test | `ionic-team/ionic-conference-app` | `readWorkspace` dà 9 nodi comando (ogni target e configurazione, `ng run`) alla riga della chiave. La build produce il bundle, `ng test --watch=false` (`@angular/build:unit-test`, Vitest su jsdom) esce 0 e `ng serve` raggiunge la porta 4200. Il registratore JS non vede i 42 chunk del builder (nessuna source map inline): 0 siti, gap `not_observed`. [Risultato](results/angular-test.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-r1sGjEGosv8aCiiL483HXc) |
| Lerna | `lerna/getting-started-example`, `bitflower/stencil-lerna` | Modello nativo `lerna list --all --json` e `--graph` (3 membri, grafo `remixapp -> footer, header`, nodi `lerna.json`); bootstrap Lerna 5 e 3 collega i pacchetti locali; Jest osservato in `packages/header` (**5 siti registrati**) e Stencil produce `lib/index.js`. [Risultato](results/nx-lerna-real.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-PX5mhuAMnNLo1IjDpfFeWE) |
| Nx | `nrwl/nx-recipes`, workspace `npm-workspaces` e `react-monorepo` | Lo Stack Analyser rileva `nxjs`. `nx graph --file` (fallback `nx show`) estrae 7 unità con `depends_on`, 2 avvii, 5 test e i target Vite inferiti; in `npm-workspaces` compila `vite:build` senza cache e in `react-monorepo` osserva `@react-monorepo/orders:test` (Vitest, **6 siti registrati**). [Risultato](results/nx-lerna-real.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-PX5mhuAMnNLo1IjDpfFeWE) |
| Turborepo | `vercel/turborepo` (`examples/with-vite`, `examples/with-vitest`) e `PallabDev/Monorepo-Setup` | `command_nodes._turbo` (tree-sitter JSON/JSONC) + `premap.turbo` (`turbo run <tasks...> --dry=json`) emettono `command_files` con `needs`, `builds`, `starts` e `tests` (`runner="turbo-run"`). Su `Monorepo-Setup` `npx --no turbo run @minurl/api#build` compila dipendenza e API (`2 successful`); su `examples/with-vitest` Step 7 osserva `npx --no turbo run docs#test` con `TURBO_FORCE=true` registrando **6 siti di chiamata**. [Risultato](results/lotto2-turbo-tsc-bun.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-1cXZLLmd3pudrTrCxdNcUV) |
| uv | `python-semver/python-semver` | Il modello dal lockfile individua il progetto e `uv build --wheel` produce `semver-3.1.1-py3-none-any.whl`. |
| pip | `pypa/sampleproject` | Daodan usa `uv pip` per il restore da `pyproject.toml`. Il progetto importa `peppercorn` dall'ambiente ripristinato e passa un test. |
| pip, grafo dei requirements | `pallets/flask@3.0.3` | `uv pip compile --universal` risolve nel container i tre file radice (`requirements/build.txt`, `requirements/dev.txt`, `examples/celery/requirements.txt`); `dev.txt`, che include `docs`, `tests` e `typing`, dà 53 pacchetti e 107 archi dalle righe `# via`. [Risultato](results/pip-graph.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-Zuscrj8R6ugPre1fLmZOvY) |
| Poetry | `python-poetry/poetry` | Poetry 2.5.0 ripristina il progetto radice dal lock e produce `poetry-2.6.0.dev0-py3-none-any.whl`. Restano 11 lacune nei restore dei fixture interni del progetto. |
| Poetry, grafo del lock | `python-poetry/poetry` | `poetry show --format json` dà 77 pacchetti del lock, 32 richiesti dal progetto e 112 archi, senza creare ambienti. I fixture interni con lock non aggiornato restano gap `model_failed`. [Risultato](results/poetry-graph.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-0lj73PLSqcV7ThPB31j1U3) |
| tox | `python-semver/python-semver` | `tox==4.67.21` (via `uv`): `tox list` + `tox config -e ALL` scoprono offline 13 ambienti e scelgono `py313`; Step 7 prepara con `--notest` ed esegue offline `tox run -e py313 --skip-pkg-install` sotto `python_record.py` registrando **1.555 siti di chiamata**. [Risultato](results/tox-real.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-OZ67bDD3ax0z2pDJrDxeZK) |

npm espone il modello degli script in questi casi JavaScript. I package manager eseguono gli script dichiarati dal progetto.

[Risultati npm, Webpack e uv](results/packages-real.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-odAZsRjOVolH13p01bj5YU) · [Risultati pnpm, TypeScript e Yarn](results/packages-managers.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-FAcGcOglrKGBmaxy0cghfr) · [Misura Bun](results/bun-pipeline.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-D0oPXygXX6Vs6ARbb9dj6F)

[Risultati Lerna e Vite](results/extra-real-remediated.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-KgHdteJh6Dx3BUZhWpdLiE) · [Risultati pip e Poetry](results/packages-python.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-lWyKD3InvIKJKmdBcPafMe)

La prova Angular inizializza il submodule `realworld` alla revisione dichiarata. La build di produzione tenta di scaricare Google Fonts e si ferma al proxy; la configurazione di sviluppo fornita dal progetto compila offline. [Risultati Angular](results/angular-runtime.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-h1288qfi6aO6WkPHmkhYEN) · [Configurazioni Angular](https://angular.dev/reference/configs/workspace-config#optimization-configuration)

SvelteKit ha una prova separata su un'implementazione RealWorld. L'avvio usa `svelte-kit sync` e `pnpm run dev` e raggiunge il browser. Le interrogazioni di Next.js, React Router/Remix e Nuxt riportano i modelli delle route. Questi percorsi hanno prove e criteri propri. [Risultati SvelteKit](../project-model/results/explore/sveltekit-realworld-ce36ca4f.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-eiV5LEHWAkpq5PLEXXrQ53)

**Turborepo usa `turbo run <tasks...> --dry=json` sui task dichiarati in `turbo.json`/`turbo.jsonc`** invece di `turbo query`, perché `turbo query` cambia schema GraphQL tra `2.10.12` e `2.11.7` e suggerisce script non configurati (`web#preview`). [Risultati Turbo v1](results/monorepo-turbo-verified.json) · [Risultati Lotto 2](results/lotto2-turbo-tsc-bun.json) · [Modal Lotto 2](https://modal.com/apps/alfio-caprino/main/ap-1cXZLLmd3pudrTrCxdNcUV)

[Risultati Nx](results/nx-real.json) · [Esecuzione Nx su Modal](https://modal.com/apps/alfio-caprino/main/ap-b1MggZzvqcx8aoHO2Rsh9T) · [Riconoscimento Nx su Modal](https://modal.com/apps/alfio-caprino/main/ap-zvsY6uuvf3zpt09YCnh1td)

## 5. Code review e riproduzione

1. La preparazione entra nella fase con il proxy anche quando lo strumento finale lavora offline. La generazione riceve il `PATH` del container. Quando serve Bun, il ripristino avviene nel volume del consumatore, così lo script trova l'eseguibile anche dentro un'analisi con preparazione Node condivisa.
2. Daodan trasferisce gli script lunghi in file verificati con SHA-256. La regressione modifica il file dalla fase di preparazione e controlla che la fase successiva rifiuti di eseguirlo. La prova reale di Task copre il percorso lungo.
3. I toolchain Go rispettano sia i pin del progetto sia i minimi superiori alla versione inclusa. Una versione minima già soddisfatta usa il toolchain incluso.
4. I benchmark verificano un eseguibile, un artefatto, un risultato test o una porta, secondo il caso. Le prove con accesso a host aggiuntivi usano decisioni temporanee sul singolo checkout. I target del progetto analizzato girano nel container di Daodan.
5. Il restore Lerna legacy precede quelli isolati dei membri che gestisce. I workspace moderni, i pacchetti filtrati e i lockfile di altri client mantengono il proprio percorso. Quando più moduli condividono una cartella, il comando privilegia il modulo che dichiara il suo manifest. Poetry 2.5.0 legge i gruppi dichiarati nel progetto. [Regressioni di preparazione](https://modal.com/apps/alfio-caprino/main/ap-OBNoGzkyEkkjFhhlGlzq4V) · [Release Poetry](https://pypi.org/project/poetry/2.5.0/)

[Controlli del trasporto](https://modal.com/apps/alfio-caprino/main/ap-Dx2gw5X7vvlIfnFlPXBlWr) · [Controlli Go, runner e avvii](https://modal.com/apps/alfio-caprino/main/ap-eClxHAL4VlK4VNifejx4RZ)

La suite di regressione che include nodi, comandi di modulo e `runnable` ha registrato **442 test passati, 39 saltati e 52 subtest passati**. Due controlli hanno segnalato le righe mancanti di Nx e Clojure nella mappa della pipeline. Dopo la rigenerazione dei dati, tutti e **6 i controlli della mappa** passano. [Suite di regressione](https://modal.com/apps/alfio-caprino/main/ap-0oV3LJ5kDw9XapuqHhHjBz) · [Controlli della mappa](https://modal.com/apps/alfio-caprino/main/ap-MMFdkrVpHCqU0nl8o7L6M5)

```sh
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args 'tests/test_real_native_task_tools.py tests/test_real_compiled_build_tools.py tests/test_real_jvm_build_tools.py tests/test_real_package_build_tools.py tests/test_real_extra_build_tools.py tests/test_real_monorepo_build_tools.py tests/test_clojure_aliases.py -k "not real_clojure_stack and not real_nx_stack and not real_jvm_stack" -q' --report benchmarks/tool-coverage/results/replay.json
modal run tests/modal_engine_pytest.py --smoke ZIG --args "tests/test_zig_build_steps.py -q" --report benchmarks/tool-coverage/results/zig-replay.json
modal run tests/modal_pytest.py --args 'tests/test_real_jvm_build_tools.py tests/test_real_monorepo_build_tools.py tests/test_clojure_aliases.py -k "real_jvm_stack or real_nx_stack or real_clojure_stack" -q'
```

L'osservazione automatica dei test e la verifica degli avvii hanno un perimetro distinto per ogni strumento. Il [catalogo](README.md#fonti-native-ed-estensioni) registra le fonti native ancora da estendere.

Composer, Bundler, Pub/Melos, SwiftPM, Mix, Deno, Cabal/Stack, Dune, Julia e Buf compaiono nel livello dei manifest o del riconoscimento dello stack. Il percorso di esecuzione va verificato a parte per questi strumenti. [Inventario delle integrazioni](results/catalog.json)

Il punteggio delle scatole è una misura separata. Il ricalcolo sulle risposte v6 archiviate, con i comandi Compose per servizio accettati su otel-demo, porta gli avvii a **18/33 per Sonnet** e **16/33 per Haiku**. Un confronto equivalente con v4 richiede le risposte grezze v4 sulle stesse etichette. [Ricalcolo otel-demo](../box-context/README.md#avvii-per-servizio-in-otel-demo-6-dicembre-2026)
