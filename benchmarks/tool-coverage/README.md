# Catalogo degli strumenti di Daodan

Il catalogo collega il registro delle tecnologie ai punti della pipeline in cui Daodan ha un adattatore esplicito. L'unità del catalogo dello stack è l'ID del registro. L'unità delle fonti è l'ingresso registrato in una fase di Daodan, che può applicarsi a più tecnologie.

I risultati delle build, degli avvii e dei test su repository pubblici sono nel [report delle prove su Modal](REPORT.md). Le schede operative per singolo strumento sono in [`docs/reference/build-tools/README.md`](../../docs/reference/build-tools/README.md).

## Riproduzione

Dalla radice del repository, con le dipendenze di Daodan disponibili:

```sh
python benchmarks/tool-coverage/catalog.py --out catalog.json
python benchmarks/tool-coverage/catalog.py --upstream-json catalogo-stack.json --out catalog.json
```

La prima forma legge i dati del checkout. La seconda aggiunge i tipi originali dell'export `--catalogue` di Stack Analyser e verifica gli ID contro il registro. Per ottenere lo stesso risultato dalla release ufficiale già fissata da Daodan, eseguire il generatore con `--upstream` nell'ambiente Modal. Con gli stessi input l'output è ordinato e riproducibile.

```sh
modal run tests/modal_pytest.py --command "python benchmarks/tool-coverage/catalog.py --upstream --out benchmarks/tool-coverage/results/catalog.json" --fetch benchmarks/tool-coverage/results/catalog.json
```

## Parametri

| Campo | Evidenza |
|---|---|
| `stack_catalogue` | ID, categoria, provenienza e indicatore `stack_rule` dal registro. `stack_type` viene dall'export ufficiale, quando fornito. |
| `premap_routes`, `dedicated_reader` | Collegamenti espliciti in `daodan/data/build-tools.json` e `registry_build.READERS`. Un adattatore attivato dal manifest compare anche quando il registro non ha un ID per lo strumento. Ant è una fonte della pre-mappa attivata da `build.xml`. |
| `sources` | Formati ammessi dall'inventario, lettori dei manifest, pre-mappa, punti d'ingresso, lettori statici di comandi, tool nativi predisposti, restore, analizzatori e famiglie del passo dinamico. `emits_command_nodes` individua le fonti della pre-mappa che pubblicano l'elenco di comandi del tool. Quando c'è anche `matcher`, `filenames` riporta esempi canonici riconosciuti da quel predicato. |
| `historical_fixture_hits` | Conteggio per ID nel precedente giro riportato in `inputs.historical_stack`, con commit e versione del checker. Uno zero dice quante volte compare in quel giro. |
| `historical_command_contexts` | Nome univoco fra gli ID rilevati nel caso storico, file indicato in quel risultato e corrispondenza con i lettori del checkout. Il collegamento è per file, quindi può indicare il supporto allo script che usa uno strumento anche quando lo strumento non ha un suo lettore. |

Per Webpack i risultati storici indicano `package.json` in tududi, DocuSeal e wallabag. La stessa relazione per file vale per gli altri ID del registro. Quando uno script dichiarato in quel manifest invoca `webpack`, la fonte npm legge il comando dichiarato. `npm query` è invece il modello delle unità e delle dipendenze locali. L'esecuzione di una build Webpack richiede una misura nel container con dipendenze e configurazione del progetto.

## Regola di decisione

L'aggiunta di un adattatore parte dal formato originale e dalla prova dello strumento ufficiale, su Modal. Per indicare un comando come candidato serve evidenza dallo strumento o dal manifest nel modulo interessato. Per indicare un avvio o un test come verificato serve l'esito di un'esecuzione nel container. Un adattatore entra quando copre una lacuna riprodotta su più progetti, con la regola di valutazione definita prima della misura. Un servizio di Compose conserva l'identità di modulo anche quando il suo comando parte dalla cartella condivisa. La prova del nuovo adattatore deve esercitare quella stessa identità fino all'esecuzione, quando applicabile.

## Risultato di inventario

L'[export verificato](results/catalog.json) contiene **2.653 ID**, **1.304** dei quali provengono dal catalogo della release di Stack Analyser fissata da Daodan. Il registro classifica **181 ID** come strumenti. I produttori di nodi nativi nella pre-mappa sono **11**. Un ID con `stack_rule` ha una regola di riconoscimento e può passare dalla logica comune alle tecnologie del suo ecosistema.

| Strumento | Misura o capacità del checkout |
|---|---|
| Ant | Due manifest configurati nel container con import, include e unità distinte. Una build e un avvio di modulo, con porta pronta e arresto osservati. L'osservazione automatica dei test Ant resta da integrare. [Prova](../../tests/test_ant_command_nodes.py) |
| Compose | Due configurazioni con override risolto nel container. Ogni servizio conserva il suo comando e le sue dipendenze. Il progetto Flask di awesome-compose ha una prova di build dell'immagine e avvio del servizio. [Prova del modello](../../tests/test_native_command_nodes.py) · [Prova del servizio](../../tests/test_real_native_task_tools.py) |
| Maven | Reactor, dipendenze e avvii per plugin supportati dal POM effettivo. Il test su Modal ha letto tre unità del reactor senza lacune. Il runner ha il percorso Maven per i test. [Adattatore](../../daodan/core/premap/maven.py) · [POM effettivo](https://maven.apache.org/plugins/maven-help-plugin/effective-pom-mojo.html) |
| Zig | Daodan interroga Zig per ogni `build.zig` e associa i target al modulo proprietario. La sorgente documenta la cartella di invocazione e il file. [Adattatore](../../daodan/core/premap/zig.py) · [Prova Zig](#prova-zig) |

La [corsa Modal con il motore di Daodan](https://modal.com/apps/alfio-caprino/main/ap-i8CpjZHrVo5Y5B8Jp2UL1s) verifica insieme questi percorsi, Webpack e i runner di task. Sono passati 11 test in 81,57 secondi.

**Webpack su Modal, 2/2 casi in 45,35 secondi di pytest.** Con Webpack `5.101.3` e webpack-cli `6.0.1`, npm ha fornito i nodi per lo script `build` nella radice e per `bundle:node` nel workspace, ripreso da `build`. Il passo applicativo di Daodan ha costruito entrambi i bundle e osservato la risposta HTTP di entrambi gli avvii. Il lockfile del workspace è stato generato da npm nel container. [Test riproducibili](../../tests/test_webpack_commands.py), [esecuzione Modal](https://modal.com/apps/alfio-caprino/main/ap-z6Rq6sA2P4pcuw2g5SKAn0)

```sh
modal run tests/modal_engine_pytest.py --smoke PREMAP --args "tests/test_webpack_commands.py -q"
```

## Fonti native ed estensioni

| Strumento | Evidenza attuale | Contratto dello strumento |
|---|---|---|
| Clojure CLI | `deps.edn` attiva la CLI nel container. Daodan emette `-M:alias` per un namespace esplicito e `-X:alias` per una funzione qualificata. | Il modello EDN di tools.deps distingue gli alias eseguibili da quelli che cambiano solo la classpath. [Riferimento Clojure CLI](https://clojure.org/reference/clojure_cli) |
| Gradle | La pre-mappa interroga già il suo modello per progetti, dipendenze, toolchain e alcuni avvii. | `gradle tasks --all`, da confrontare con l'elenco interrogabile nello stesso modello Gradle. La prova deve associare il percorso della task al progetto che la possiede. [Gradle Understanding Tasks](https://docs.gradle.org/current/userguide/more_about_tasks.html) |
| Nx | `nx.json` attiva il comando Nx del progetto. Anche i target inferiti dai plugin diventano nodi con il manifest del progetto proprietario e la cartella di invocazione del workspace. | `nx show projects --json` elenca i progetti. `nx show project <progetto> --json` espone i target risolti. [Riferimento CLI Nx](https://nx.dev/docs/reference/nx-commands#nx-show) |
| Turborepo | Daodan segue gli script npm dichiarati. Le prove native coprono il piano di build e un'esecuzione reale. | `turbo run <task> --dry=json` descrive un piano mirato. Il catalogo interrogabile varia fra versioni e può includere script che `turbo run` rifiuta. [CLI run](https://turborepo.dev/docs/reference/run#--dry--dry-run) · [Turborepo query](https://turborepo.dev/docs/reference/query) |

## Prova delle source map nei test Angular

Su Ionic Conference App (`bfc859271135`) e JHipster Sample App (`6b000b5d23a3`) il test esegue `ng test --watch=false` nel container di Daodan. La sonda disattiva l'apertura automatica in entrambe le varianti con `DYN_TEST_INSPECTOR=0` e ripete il comando con `--inspect=127.0.0.1:0`. Rileva il tipo di mappa segnalato da V8 e i siti attribuiti ai file sorgente.

Il criterio è che entrambi i comandi finiscano con codice 0. Un aumento dei chunk con mappa inline e dei siti nei file sorgente con il debugger aperto conferma il ruolo della modalità di debug. Il confronto con JHipster controlla il comportamento del registratore con un'altra versione del runner.

```sh
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args "tests/test_real_package_build_tools.py -k angular_unit_test_source_maps -q" --report benchmarks/tool-coverage/results/angular-source-maps.json
```

**Risultato su Modal in 183,82 secondi.** Tutte e quattro le esecuzioni di `ng test` escono con codice 0.

| Progetto | Senza debugger in ascolto | Con debugger in ascolto |
|---|---|---|
| Ionic, Vitest 5.1.2 | 42 script con riferimento esterno, 0 siti | 42 script con mappa inline, 1.817 siti in 36 file |
| JHipster, Vitest 4.1.11 | 161 script con mappa inline, 5.812 siti in 179 file | 161 script con mappa inline, 5.812 siti in 179 file |

Angular 22.3.0 passa la mappa separata a Vite. Vitest 5.1.2 la reinserisce nel codice eseguito se rileva un inspector in ascolto. Il registratore usa una sessione Inspector interna e trova i siti quando l'esecuzione riceve la mappa inline. [Risultati](results/angular-source-maps.json) · [Corsa Modal](https://modal.com/apps/alfio-caprino/main/ap-vCBNDjIZyFs3FRYehN7CWp) · [Builder Angular](https://github.com/angular/angular-cli/blob/v22.3.0/packages/angular/build/src/builders/unit-test/runners/vitest/plugins.ts#L469-L483) · [Trasporto Vitest](https://github.com/vitest-dev/vitest/blob/v5.1.2/packages/vitest/src/runtime/moduleRunner/startVitestModuleRunner.ts#L138-L142)

### Secondo progetto con Vitest 5.1.2

Su NestJS Config (`c22dd3aa860a8`) la stessa sonda esegue `npm run test:integration -- tests/e2e/cache.spec.ts` nelle due modalità, con `VITEST_FS_MODULE_CACHE=false` in entrambe. Il criterio richiede uscita `0` in entrambe, la chiamata `get` a `tests/e2e/cache.spec.ts:27` assente dai siti del comando standard e il suo collegamento a `lib/config.service.ts:178` registrato nella variante con inspector. [Lockfile](https://github.com/nestjs/config/blob/c22dd3aa860a8a4751641c2bdc78eb97053ed23a/package-lock.json#L6016-L6018)

```sh
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args "tests/test_real_package_build_tools.py -k vitest_source_maps_place_nest -q" --report benchmarks/tool-coverage/results/nestjs-vitest-source-maps.json
```

**Risultato su Modal in 28,53 secondi.** Entrambi i comandi escono con codice `0`. Nel controllo senza inspector, V8 vede 34 script senza mappa e Daodan registra 0 siti. Con l'inspector vede 34 mappe inline e Daodan registra 184 siti in 17 file. Il sito `cache.spec.ts:27` raggiunge `ConfigService.get` in `config.service.ts:178`. Il blocco si riproduce con Vitest 5.1.2 anche fuori da Angular. [Risultati](results/nestjs-vitest-source-maps.json) · [Corsa Modal](https://modal.com/apps/alfio-caprino/main/ap-n5UjeMAOm2LptoVDPzJhRl)

### Verifica del percorso standard

La prova richiede che `ng test --watch=false` su Ionic e `npm run test:integration` su NestJS Config escano con codice `0` e che il registratore collochi le chiamate nei sorgenti. Su Ionic verifica anche i nodi comando, la build e la risposta dell'app sulla porta 4200. Un test di pianificazione verifica che il listener venga disabilitato se l'esecuzione condivide la rete con servizi CI.

```sh
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args 'tests/test_real_package_build_tools.py tests/test_codebase_map_dynamic_javascript.py -k "angular_targets_are or vitest_records_nest or vitest_source_maps_place_nest or tests_run_as_declared_under or recorder_opens_no_inspector or playwright_control_observations_stay" -q' --report benchmarks/tool-coverage/results/vitest-standard-tests.json
```

**Su Modal, 6 test passati in 127,05 secondi.** Il normale comando Ionic registra 1.817 siti in 36 file, di cui 195 raggiungono una funzione collocata nei sorgenti TypeScript del progetto. Su NestJS Config, l'intera suite registra 2.861 siti in 52 file e colloca la chiamata `cache.spec.ts:27` a `ConfigService.get` in `config.service.ts:178`. [Risultati](results/vitest-standard-tests.json) · [Corsa Modal](https://modal.com/apps/alfio-caprino/main/ap-7nIxgHbn1NPtd7qtyObEn8)

## Prova dell'inspector Bun

La fixture `tests/fixtures/dynamic/bun-inspector` esegue `bun test` con il fallback Bun fissato da Daodan. Il test seleziona a runtime una di due funzioni omonime in file distinti. La prova confronta l'uscita senza debugger con quella osservata dall'inspector WebKit su una porta temporanea del loopback del container. Riesce quando il chiamante e il bersaglio corrispondono ai sorgenti della chiamata eseguita e il test continua a passare. [Protocollo WebKit di Bun 1.4.4](https://github.com/oven-sh/bun/blob/bun-v1.4.4/packages/bun-inspector-protocol/src/protocol/jsc/protocol.json#L1159-L1174)

```sh
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args "tests/test_real_package_build_tools.py -k real_bun_inspector -q" --report benchmarks/tool-coverage/results/bun-inspector.json
```

**Su Modal, 1 test passato in 16,20 secondi.** Con Bun `1.4.4`, `test/calls.test.ts:9` raggiunge `src/first.ts:1` o `src/second.ts:3` a seconda del bersaglio scelto a runtime. Le quattro esecuzioni di `bun test` escono con codice `0`. La sonda riconduce le posizioni generate ai sorgenti tramite le mappe inline e verifica `sourcesContent` contro la copia nel container. [Risultato](results/bun-inspector.json) · [Corsa Modal](https://modal.com/apps/alfio-caprino/main/ap-cudysc2YubeHxMsH7QvoaI)

### Registrazione senza pause su due progetti

La prova confronta ciascun comando originale con lo stesso comando eseguito dallo Step 7 su Bun `1.4.4`. Il registratore usa l'hook ufficiale di caricamento Bun e consulta le posizioni delle funzioni tramite l'inspector WebKit su un socket Unix privato del container. Il criterio richiede uscita `0` in entrambe le esecuzioni e la chiamata collocata nei sorgenti.

| Progetto | Commit | Selezione | Chiamata attesa |
|---|---|---|---|
| Elysia | `e212071ad419` | `bun test` con il caso `returns properties for Object schema` | `test/schema/schema-utils.test.ts:13` → `src/schema.ts:1143` (`getSchemaProperties`) |
| IDR Exchange Rates | `a439f70bac50` | `npm run test` che esegue `bun test --isolate` | `test/utils/errors.test.ts:7` → `src/utils/errors.ts:34` (`mapErrorToHttp`) |

```sh
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args "tests/test_real_package_build_tools.py -k real_bun_records_calls_without_pausing -q" --report benchmarks/tool-coverage/results/bun-recorded-tests.json
```

**Su Modal, entrambi i progetti hanno prodotto la chiamata attesa.** Lo Step 7 ha registrato 39 siti in Elysia e 47 in IDR Exchange Rates. Entrambi i comandi sono usciti con codice `0` con e senza registratore. [Risultato](results/bun-recorded-tests.json) · [Corsa Modal](https://modal.com/apps/alfio-caprino/main/ap-SH7eemfT5cgvfhu5WZJcWw)

## Prova Zig

Il [test](../../tests/test_zig_build_steps.py) usa Zig 0.16.0 per Linux x86-64, con SHA-256 dell'[indice ufficiale](https://ziglang.org/download/index.json), in due checkout con commit fissati. La fase di esecuzione gira nel container di Daodan. Il criterio della prova richiede che `zig build --list-steps` esca con codice 0, mostri `install`, `uninstall` e almeno i target dichiarati qui sotto, e lasci assente `zig-out`.

| Progetto | Commit | Target attesi |
|---|---|---|
| libxev | `05c89fbbb140254510fa812dce1a35c289bec4ca` | `test`. [Dichiarazione](https://github.com/mitchellh/libxev/blob/05c89fbbb140254510fa812dce1a35c289bec4ca/build.zig#L141) |
| ziglibs/ini | `d5b82337a2a61fd5c985e126ab5e8739660a0e94` | `example` e `test`. [Dichiarazioni](https://github.com/ziglibs/ini/blob/d5b82337a2a61fd5c985e126ab5e8739660a0e94/build.zig#L39) |

```sh
modal run tests/modal_engine_pytest.py --smoke ZIG --args "tests/test_zig_build_steps.py -q"
```

**Risultato su Modal in 27,05 secondi.** Libxev ha elencato `test`, ziglibs/ini ha elencato `example` e `test`. Entrambi hanno restituito codice 0 e lasciato assente `zig-out`. Zig compila il runner e valuta `build.zig` per ricavare l'elenco. Il risultato contiene i nomi e le descrizioni dei target di primo livello. Daodan conserva la provenienza a livello di file. L'elenco non fornisce le righe o le dipendenze dei singoli target. [Output registrato](results/zig-steps.json) · [Corsa Modal](https://modal.com/apps/alfio-caprino/main/ap-YHUsyFv7rLmBCzlj02MSnz) · [Runner ufficiale](https://codeberg.org/ziglang/zig/raw/tag/0.16.0/lib/compiler/build_runner.zig)

Le prove di integrazione seguono i target da `premap.json` a v4, runnable e v6. I casi coprono la radice con libxev e una sottocartella con ziglibs/ini. L'adattatore usa Zig 0.16.0 come versione di base e ammette una versione dichiarata tramite la preparazione esistente del toolchain. Il formato testuale può lasciare incompleto l'elenco per nomi che eccedono la colonna di Zig. La configurazione che richiede versioni o dipendenze indisponibili lascia una lacuna con il motivo. [Corsa Modal · 6 test in 45,25 secondi](https://modal.com/apps/alfio-caprino/main/ap-I1moIXBSlygqF74eCdsI8b)
