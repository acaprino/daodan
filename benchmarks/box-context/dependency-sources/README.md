# Audit delle fonti delle dipendenze in Daodan

## D04.1 · radici dei moduli dopo una ripresa

Il [test di regressione](../../../tests/test_premap_ownership.py) confronta il passo 4 con gli
`expected.json` del [corpus](../../../tests/fixtures/benchmarks/project-model/fixtures) e riproduce le
[risposte registrate in container](../../../tests/fixtures/benchmarks/project-model/results/premap-runs).
In Verify su Linux, `pytest tests/test_premap_ownership.py -k d04_1` copre la scansione senza modello,
il completamento delle fonti rinviate e il recupero da JSON corrotto. Confronta le liste ordinate di
radice, tipo e nome per rilevare anche duplicati, poi verifica l'assegnazione dei file alle radici.

Su [`7ac9e4e2b`](https://github.com/acaprino/daodan/actions/runs/50604812340/job/156147729279)
i tre casi hanno superato entrambi i confronti. La scansione rapida ha lasciato le fonti in attesa,
senza unità inventate. Un altro test dello stesso job aveva una risposta simulata incompleta.

| Progetto | Strumento | Unità attive attese e rilevate | Radici |
|---|---|---:|---|
| js-npm-workspaces | npm | 3/3 | `.`, `packages/cli`, `packages/core` |
| py-uv-workspace | uv | 2/2 | `packages/app`, `packages/core` |
| jvm-maven-multi-bom-profile | Maven | 3/3 | `.`, `model`, `service` |

La [misura del 16 novembre](../../../tests/fixtures/benchmarks/project-model/results/pipeline/2026-11-16-finale.json)
contava anche `cli` fra le quattro unità Maven. Il comando registrato usa il profilo predefinito.
Il confronto segue la prova in Kiri riportata sotto e separa `cli/pom.xml`, che richiede il profilo `cli`.

## Build Units · verifica del 13 dicembre 2026

**[Matrice per tecnologia, dato e consumatore](build-units-audit.md)** · [misuratore ripetibile](build_units.py) · [regressioni](../../../tests/test_build_unit_evidence.py)

**Risultato sul codice integrato `867059ace`** · [32 gruppi su Modal](https://github.com/acaprino/daodan/actions/runs/49132602355) in 174 s, **6.093 superati, 0 falliti, 235 saltati, 1.613 sottotest superati, 9 avvisi**. La [selezione con Kiri](https://github.com/acaprino/daodan/actions/runs/49132605295) ha superato 84 test mirati e tutti e 6 i casi in VM, con 121 casi fuori dalla selezione. Le selezioni si sovrappongono. [Verify Linux e Windows](https://github.com/acaprino/daodan/actions/runs/49132950517) è passato con gli stessi sorgenti.

### Seconda passata · Stack Analyzer .16

**Codice `42577ff5` di [PR 38](https://github.com/acaprino/daodan/pull/38) contro `develop`**, nella stessa finestra su Modal: [develop](https://modal.com/apps/alfio-caprino/main/ap-pGX64h3tvQkMcInkDFVOhj) e [dopo](https://modal.com/apps/alfio-caprino/main/ap-Sufpc3Q1T4RuynCco9DaeI). Stesso metodo dello Step 4 a freddo qui sotto. Dettagli e verdetti nella [matrice](build-units-audit.md#seconda-passata-del-13-dicembre-2026).

| Caso | ms develop → dopo | KiB develop → dopo | packages | libraries |
|---|---:|---:|---:|---:|
| Express `43fca52` | 537 → 540 | 1.413 → 1.112 | 63 → 63 | 63 → 63 |
| python-semver `b6e83e3` | 505 → 420 | 1.981 → 1.471 | 25 → 25 | 22 → 22 |
| js-npm-workspaces | 178 → 164 | 1.159 → 136 | 4 → 4 | 4 → 4 |
| py-uv-workspace | 185 → 171 | 1.163 → 137 | 5 → 5 | 5 → 5 |
| sys-rust-workspace | 205 → 167 | 1.161 → 140 | 6 → 4 | 6 → 4 |

- **Memoria**: python-semver torna sotto la baseline originale (1.606 KiB). Le fixture scendono di circa 1 MB: il picco era la stringa JSON dell'intero registro in `stack_recognition._inputs`.
- **sys-rust-workspace 6 → 4 è una correzione.** Il vecchio lettore di Daodan dichiarava come crate esterni `ledger-core` e `ledger-macros`, ereditati da voci `path` del workspace. Stack Analyzer risolve l'eredità come Cargo: restano `cfg-if` e `itoa`, nella tabella condivisa e nell'uso di `crates/core`, come in `expected.json`.
- **Confronto statico** ([prima](https://modal.com/apps/alfio-caprino/main/ap-9RtpcpRVPpi5UIDUD4P7nC), [dopo](https://modal.com/apps/alfio-caprino/main/ap-ushLEVvPBTwMOKJ6qEMmHb), 13 progetti con `--mode stack`): l'unica differenza oltre a sys-rust-workspace è la fonte. In ripgrep i 57 crate con riga e gruppo che venivano da `modules.py` ora vengono da Stack Analyzer, con lo stesso sito e la stessa versione.
- **Suite** [su `813b8bb4`, Stack Analyzer .17](https://github.com/acaprino/daodan/actions/runs/49155221893): 32 gruppi, **6.190 superati, 0 falliti, 240 saltati, 1.620 sottotest superati, 9 avvisi**. Prima, [su `b80eb944` con la .16](https://github.com/acaprino/daodan/actions/runs/49151992226): 6.169 superati, 0 falliti. [Verify](https://github.com/acaprino/daodan/actions/runs/49155215104) verde. Il [confronto statico con la .17](https://modal.com/apps/alfio-caprino/main/ap-JcHPY18dvZHqQAHcxEgYUE) è identico a quello con la .16 sui 13 progetti.
- **Kiri**: i build reali di `test_real_compiled_build_tools.py` e `test_real_monorepo_build_tools.py` danno 22 superati, 2 saltati, 2 falliti. I due falliti sono `test_real_nx_resolves_inferred_targets` (nx-recipes, il modulo che possiede il bersaglio inferito manca nel grafo) e falliscono identici su `develop` `57bb46f0`: difetto preesistente, fuori da questo intervento. La [selezione Kiri del workflow](https://github.com/acaprino/daodan/actions/runs/49152549874) ha dato 91 superati e 9 prove in VM.
- **Copertura** ([stessa selezione](https://modal.com/apps/alfio-caprino/main/ap-slxqkLkXq3k5Zg4TYRD6WU), con le variabili del launcher): 2.900 / 3.178 · 91,25% sui dodici file, **2.908 / 3.178 · 91,50%** con le regressioni (prima 91,46%). `build_units.py` 617 / 665 · 92,78%, invariato.

### Step 4 a freddo

Prima della misura si fissa il criterio di accettazione. A parità di progetto il numero di chiamate a `_read_units` deve scendere senza perdere dichiarazioni, moduli o archi. Il tempo e la memoria si riportano anche quando crescono. Il test usa tre snapshot nuovi per caso, Step 3 già registrato, `fast_scan=True`, nessun modello nativo, `tracemalloc` attivo. Verifica che i conteggi siano stabili nelle tre ripetizioni. I tempi sono mediane, la memoria è la mediana dei picchi Python. Restano esclusi l'RSS di Node, i processi esterni e il costo del container di build.

| Caso | Millisecondi prima → dopo | KiB prima → dopo | Siti in packages prima → dopo | Righe libraries prima → dopo |
|---|---:|---:|---:|---:|
| Express `43fca52` | 768 → 430 | 1.845 → 1.413 | 63 → 63 | 53 → 63 |
| python-semver `b6e83e3` | 650 → 312 | 1.606 → 1.982 | 25 → 25 | 22 → 22 |
| js-npm-workspaces | 353 → 120 | 1.196 → 1.158 | 4 → 4 | 4 → 4 |
| py-uv-workspace | 371 → 130 | 1.199 → 1.162 | 5 → 5 | 4 → 5 |
| sys-rust-workspace | 373 → 134 | 1.216 → 1.163 | 6 → 6 | 4 → 6 |

In ogni caso le letture passano da **3 a 1**. I cinque progetti hanno un solo modulo visibile e zero archi nel passaggio rapido. La verifica dei membri reali richiede i modelli descritti sotto. Le righe di libreria distinte per sito e condizione non sono nomi di pacchetto nuovi.

La [baseline](https://modal.com/apps/alfio-caprino/main/ap-m45k3brLB1xIe05BcrO2xT) usa `eb8711e66` e Stack Analyzer .12. La [prova integrata](https://modal.com/apps/alfio-caprino/main/ap-PSYACBkSLxBdMrYs6tjULW) usa `867059ace` e Stack Analyzer .14. La mediana dei cinque tempi scende da 373 a 134 ms, quella dei picchi da 1.216 a 1.163 KiB. La durata dipende anche dal worker e dalle modifiche parallele. Il calo delle letture si ripete nelle prove intermedie con [.13](https://modal.com/apps/alfio-caprino/main/ap-1PfTw8T6gWcHFZt4lLwPvX) e [.14](https://modal.com/apps/alfio-caprino/main/ap-qzHgLLMSWQGstHwZknuHNP).

**Eccezione di memoria** · Su python-semver la mediana dei picchi resta 376 KiB sopra la baseline. Era 2.055 KiB nella [prima misura](https://modal.com/apps/alfio-caprino/main/ap-yWxMarkST3whxcK5IjMUjI) e nella [ripetizione](https://modal.com/apps/alfio-caprino/main/ap-S1lkoPnuqASOP3xUUW2XwG) prima di eliminare la seconda serializzazione del registro. Il [profilo intermedio](https://modal.com/apps/alfio-caprino/main/ap-7UyxQfvBIScGBbEbWQdFYw) mostra picchi diversi nei tre snapshot. La verifica del registro nel passo 3 resta necessaria per rilevare modifiche in memoria. I campioni non isolano la causa di tutta la differenza. **Risolta nella seconda passata**: la causa era la stringa JSON del registro in `stack_recognition._inputs` (sezione sopra).

### Confronto statico su dieci progetti

Con i lettori dello snapshot e Stack Analyzer, i conteggi sono **338 prima e 338 dopo**. Sono uguali anche per progetto nelle tre prove con [.12](https://modal.com/apps/alfio-caprino/main/ap-OSPPBtmbgjXFJQHiznzFSl), [.13](https://modal.com/apps/alfio-caprino/main/ap-CupOOxB9FX0kKgE0fNPbfQ) e [.14](https://modal.com/apps/alfio-caprino/main/ap-Lybx1VAv5qi0jgIlM3nJR3).

| Casi nel campione | Siti per caso |
|---|---|
| Express, Solid Hacker News, python-semver, Rich | 63, 15, 25, 28 |
| ripgrep, Spring Petclinic, lazydocker | 65, 89, 38 |
| js-npm-workspaces, py-uv-workspace, sys-rust-workspace | 4, 5, 6 |

È una misura di quantità. Le regressioni sui campi controllano separatamente versione, origine, posizione, gruppi, condizioni e ciclo di vita. Resta indeterminata la versione Java statica delle impostazioni Gradle di Spring Petclinic. Le prove con Stack Analyzer aggiornato sono state fatte nel checkout condiviso. La verifica del ramo Build Units isolato usa il pin del proprio commit.

### Confronto con i tool in Kiri

La [ripetizione statica estesa](https://modal.com/apps/alfio-caprino/main/ap-XxmFEs8U4cJO8oDqGUZspT) su `867059ace` conferma i 338 siti comuni. Altri 16 casi aggiungono 65 siti. Zero siti statici in sys-cmake-targets, sys-meson, sys-go-buildtags e sys-bazel non esclude unità native. Il catalogo composito Gradle lascia aperta anche la versione Java.

| Prova | Risultato del tool | Limite osservato |
|---|---|---|
| [npm 11.19.1](https://modal.com/apps/alfio-caprino/main/ap-m0GmYppO8mcSXNQFc8ey90) | Tre unità e due membri per js-npm-workspaces, una unità per Express e Solid Hacker News | La dichiarazione statica non sostituisce la risposta di npm |
| [Cargo 1.99.1](https://modal.com/apps/alfio-caprino/main/ap-TiWW2evd15cL6fYgIIW8G5) | Quattro unità, tre membri, cinque nodi nel grafo di sys-rust-workspace | La directory sperimentale priva di lock non ottiene una risoluzione completa con `--locked` |
| [uv 0.11.28 e Go 1.27.3](https://modal.com/apps/alfio-caprino/main/ap-TiWW2evd15cL6fYgIIW8G5) | Due unità e due membri per py-uv-workspace, un modulo per sys-go-single | Ogni versione osservata vale per la configurazione della prova |
| [Maven 3.10.0](https://modal.com/apps/alfio-caprino/main/ap-TiWW2evd15cL6fYgIIW8G5) | Tre unità e due membri per jvm-maven-multi-bom-profile | Profilo non attivo per cli/pom.xml. Kiri ha autorizzato una volta `oss.sonatype.org` e `repository.apache.org` su 443 per questa analisi |
| [.NET](https://modal.com/apps/alfio-caprino/main/ap-TiWW2evd15cL6fYgIIW8G5) | Nove siti dichiarati, zero unità native in mix-dotnet-central | SDK richiesto 8.0.404 con latestFeature, disponibile 10.0.404. `model_failed` conserva la causa |

### Prove e copertura

Su `b440f397d` hanno superato la prova **17 casi di build reali** in Kiri. I test fissano commit e risultati attesi. Il log `BUILD_TOOL_RESULT` registra le fasi separatamente.

| Gruppo | Esito | Evidenza e limiti |
|---|---:|---|
| [JVM e .NET](https://modal.com/apps/alfio-caprino/main/ap-4youWBFt9UkbovguQY0tMM) | 5/5 | Maven, Gradle, sbt e Ant hanno identificato i progetti e lanciato test o build. MSBuild ha trovato e avviato HelloMsBuild di dotnet/samples con SDK 10.0.404. Questo progetto non richiede SDK 8. Consensi per singola analisi per dl.google.com e scala.jfrog.io |
| [Build native](https://modal.com/apps/alfio-caprino/main/ap-OAlcAjzOp2jlu66njaXErB) | 6/6 | Go, Cargo, CMake, Meson, Bazel, Autotools. In byteorder Cargo ha rifiutato la risoluzione bloccata senza lockfile. Il modello senza dipendenze ha restituito il crate e i test sono passati. Il grafo completo resta indisponibile |
| [Workspace e pacchetti](https://modal.com/apps/alfio-caprino/main/ap-ZetXyGj2Ihin7kXJUO6aSO) | 6/6 | Tre membri e due archi per Lerna, due casi Turborepo, 77 pacchetti e 112 archi del lock di Poetry, tre requirements di Flask risolti con uv, script pnpm e TypeScript su Zustand |

Il [test reale di Stack Analyzer e dei programmi host](https://github.com/acaprino/daodan/actions/runs/49131953347) ha chiuso con 52 superati e 4 avvisi. In Kiri la [prima esecuzione](https://github.com/acaprino/daodan/actions/runs/49129961065) ha rilevato che il test di Solid Hacker News ometteva la fonte npm. La [ripetizione](https://github.com/acaprino/daodan/actions/runs/49131300253) ha superato i 55 test mirati e le 6 prove Kiri. Spring Petclinic risponde. Il test di Solid verifica la radice e il fallimento di avvio atteso, con pnpm 8 e `RollupError`.

Il [contatore di decodifiche](https://modal.com/apps/alfio-caprino/main/ap-LcJCE570Tq1aopQQBraa3Y) ha riprodotto anche la lettura di un file esterno al progetto. Il [controllo esteso ai workflow](https://modal.com/apps/alfio-caprino/main/ap-QM6dSCnYhlMhstqs18ax1I) ha evidenziato altre tre decodifiche di un manifest valido. Dopo la correzione sono passati [170 test mirati](https://modal.com/apps/alfio-caprino/main/ap-LoB4DkQUPV23TGmfpUKlUB), con 14 saltati. La [verifica dell'impronta](https://modal.com/apps/alfio-caprino/main/ap-L3aieq8DKUg3V5esHT0L98) ha riprodotto la seconda apertura di stack.json.

La [baseline funzionale](https://github.com/acaprino/daodan/actions/runs/49124095749) passa 391 test su 391 in 94,57 s. La [controprova sui difetti](https://modal.com/apps/alfio-caprino/main/ap-FGlTy2jDsBOOqWT9nhp92o) fallisce su tutti e sei i casi iniziali, come atteso prima della modifica. Ulteriori regressioni riguardano il [pacchetto radice Dart e il gemspec](https://modal.com/apps/alfio-caprino/main/ap-ljcr8Qhkda5EfhbZAO6dTr), [l'alias npm](https://modal.com/apps/alfio-caprino/main/ap-kh0IxtLnEBZTdDJUXxYgYm) e i [cataloghi pnpm distinti](https://modal.com/apps/alfio-caprino/main/ap-0dk1HhDdPVDBsndxXdlTW9).

La [regressione su 81eeb0944](https://github.com/acaprino/daodan/actions/runs/49129339571) ha chiuso i 32 gruppi su Modal con 6.074 superati e 234 saltati. La [prova successiva su b440f397d](https://github.com/acaprino/daodan/actions/runs/49131846531) ha rilevato due archivi simulati privi del campo `files`. Corretto il contesto, la [regressione su 0141db46c](https://github.com/acaprino/daodan/actions/runs/49132335737) ha dato **6.093 superati, 0 falliti, 235 saltati, 1.613 sottotest superati, 9 avvisi** in 169 s di esecuzione dei gruppi. I totali delle diverse selezioni e revisioni non si sommano. La [pagina rigenerata](https://github.com/acaprino/daodan/actions/runs/49128589741) è verificata dal test sui dati della pipeline. [Verify Linux e Windows](https://github.com/acaprino/daodan/actions/runs/49132336002) è passato.

La copertura è misurata con pytest-cov 7.0.0, quattro worker e Python 3.13 su Modal. Gli undici moduli sono `build_units`, `module_derive`, `module_inventory`, `modules`, `python_manifests`, `stack_recognition`, `technologies` e, in `premap`, `module_graph`, `npm_lock`, `python_build`, `stack_packages`. Sono istruzioni Python eseguibili. Il valore non rappresenta la copertura di tutti i rami o di tutti i tool. La dipendenza di misura resta fuori dal prodotto.

| Confronto | Test passati | Istruzioni coperte su 11 moduli | Solo build_units.py |
|---|---:|---:|---:|
| [Prima](https://github.com/acaprino/daodan/actions/runs/49127640909) | 391 | 2.836 / 3.109 · 91,22% | 610 / 660 · 92,42% |
| [81eeb0944, stessi file di test](https://github.com/acaprino/daodan/actions/runs/49129789090) | 391 | 2.881 / 3.160 · 91,17% | 612 / 665 · 92,03% |
| [81eeb0944, con regressioni](https://github.com/acaprino/daodan/actions/runs/49129716564) | 407 | 2.889 / 3.160 · 91,42% | 617 / 665 · 92,78% |
| [867059ace, stessi file di test](https://modal.com/apps/alfio-caprino/main/ap-REI05hUl5dHAdtNx5s120a) | 400 | 2.905 / 3.185 · 91,21% | 612 / 665 · 92,03% |
| [867059ace, con regressioni](https://modal.com/apps/alfio-caprino/main/ap-REI05hUl5dHAdtNx5s120a) | 418 | 2.913 / 3.185 · 91,46% | 617 / 665 · 92,78% |

Gli stessi dodici file raccolgono nove test in più dopo l'integrazione degli host. Le 18 regressioni di `tests/test_build_unit_evidence.py` portano il saldo a +0,24 punti sul perimetro misurato. Nel denominatore rientrano anche le modifiche concorrenti agli host e al passo 9. Nella misura finale erano presenti le variabili del launcher per Babel, Secretlint e Stack Analyzer. Una prova con 22 test saltati per variabili mancanti è esclusa.

Per ripetere la misura nella stessa immagine Modal con pytest-cov, gli argomenti della prima selezione sono i seguenti.

```text
tests/test_codebase_map_modules.py tests/test_codebase_map_modules_core.py tests/test_codebase_map_module_edges_in_connect.py tests/test_codebase_map_premap.py tests/test_codebase_map_premap_packages.py tests/test_codebase_map_premap_python_manifests.py tests/test_codebase_map_premap_npm.py tests/test_manifest_models.py tests/test_stack_package_declarations.py tests/test_codebase_map_stack_recognition.py tests/test_codebase_map_stack_rationalized.py tests/test_codebase_map_manifest_syntax.py --cov=daodan.core.build_units --cov=daodan.core.module_derive --cov=daodan.core.modules --cov=daodan.core.module_inventory --cov=daodan.core.python_manifests --cov=daodan.core.stack_recognition --cov=daodan.core.technologies --cov=daodan.core.premap.module_graph --cov=daodan.core.premap.stack_packages --cov=daodan.core.premap.npm_lock --cov=daodan.core.premap.python_build --cov-report=term -n 4
```

### Riproduzione

Eseguire da un ambiente autorizzato a lanciare Modal. Per la VM è stato usato il client Modal 1.7.0. L'analisi dei progetti e il codice dei tool restano remoti. Le opzioni di rete sono limitate alla singola analisi e le decisioni sono registrate nel risultato.

```sh
modal run tests/modal_pytest.py --command 'python benchmarks/box-context/dependency-sources/build_units.py express python-semver js-npm-workspaces py-uv-workspace sys-rust-workspace'
modal run tests/modal_pytest.py --command 'python benchmarks/box-context/dependency-sources/audit.py --mode stack /tmp/base.json express solid-hackernews python-semver rich ripgrep spring-petclinic lazydocker js-npm-workspaces py-uv-workspace sys-rust-workspace js-lerna js-pnpm-workspace js-yarn-berry jvm-gradle-kts-catalog-composite jvm-maven-multi-bom-profile mix-dotnet-central mix-swift-spm sys-cmake-targets sys-meson sys-go-buildtags sys-cpp-vcpkg-conan jvm-sbt-two-subprojects mix-infra-gha sys-bazel py-requirements-includes markers'
uv tool run --no-build --from modal==1.7.0 modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args 'tests/test_real_jvm_build_tools.py::test_real_jvm_build_tool -q --tb=short'
uv tool run --no-build --from modal==1.7.0 modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args 'tests/test_real_compiled_build_tools.py::test_compiled_build_tools_on_upstream_projects -q --tb=short'
uv tool run --no-build --from modal==1.7.0 modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args 'tests/test_real_extra_build_tools.py::test_real_lerna_model_graph_and_observed_tests tests/test_real_package_build_tools.py::test_real_poetry_show_gives_the_package_graph_of_the_lock tests/test_real_package_build_tools.py::test_real_uv_resolves_each_requirements_file_pip_is_given tests/test_real_package_build_tools.py::test_real_pnpm_scripts_and_typescript_configuration tests/test_real_monorepo_build_tools.py::test_real_turborepo_query_resolves_tasks_and_package_paths -q --tb=short'
uv tool run --no-build --from modal==1.7.0 modal run tests/modal_engine_pytest.py --command 'python benchmarks/box-context/dependency-sources/audit.py --mode native /tmp/native.json sys-rust-workspace py-uv-workspace sys-go-single jvm-maven-multi-bom-profile mix-dotnet-central'
uv tool run --no-build --from modal==1.7.0 modal run tests/modal_engine_pytest.py --command 'python benchmarks/box-context/dependency-sources/audit.py --mode npm /tmp/npm.json js-npm-workspaces express solid-hackernews'
```

Per confrontare il codice iniziale usare lo stesso misuratore sul checkout di `eb8711e66`. Il programma di misura è stato aggiunto dopo la baseline funzionale. I casi reali sono fissati da `audit.project`. I casi sintetici sono nel corpus del modello. Le esecuzioni degli strumenti ufficiali sui casi riportati sopra sono separate dai test che riproducono risposte salvate.

## Contributi precedenti

Nessuno dei sette lettori dello snapshot soddisfa tutti i criteri per la rimozione integrale nella misura iniziale. Stack Analyzer è uno strumento riutilizzabile e conta **zero codice custom**.

## Contributo di Stack Analyzer alla lettura statica

La modalità `--mode stack` aggiunge ai sette lettori le dichiarazioni di Stack Analyzer, riusando la scansione già eseguita. Il confronto esclude Renovate e i comandi dei build tool. La chiave comprende ecosistema, nome, file e condizione Python o revisione dell’azione GitHub. Si tiene il contributo se recupera dichiarazioni esterne in almeno due progetti reali, conserva le informazioni più precise dei lettori e distingue entrambe le condizioni del caso `markers`. Si controllano anche le chiavi perse, i duplicati e le differenze di versione.

Il 13 dicembre 2026, con [1.27.6-daodan.11](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.11), le dichiarazioni statiche sui 23 progetti passano da **1.356 a 1.742**. Stack Analyzer ne fornisce 1.466 e aggiunge 386 righe in 22 progetti. Il [dettaglio per progetto](stack.csv) riporta i commit e le lacune delle fonti. Le quattro prove su Modal sono [A](https://modal.com/apps/alfio-caprino/main/ap-oQX68fswUPwOdvptkLs1l3), [B](https://modal.com/apps/alfio-caprino/main/ap-yvd4e1TSJOwrZpNDD8j65Y), [C](https://modal.com/apps/alfio-caprino/main/ap-7WpvODP21eaKljFvTGEvHF) e [D](https://modal.com/apps/alfio-caprino/main/ap-XRIGSKlc3dtagmIRYsCskD).

| Dichiarazioni aggiuntive | Numero | Riscontro |
|---|---:|---|
| Riferimenti a GitHub Actions | 299 | In `python-semver`, `huginn` e `semver` più job usano revisioni diverse della stessa azione nello stesso file. |
| Moduli Go | 40 | 14 in `fiber-go-template` e 26 in `lazydocker`. |
| Immagini Docker | 26 | I repository delle immagini sono disponibili già prima della risposta di BuildKit. |
| Dipendenze Maven | 21 | Tra queste, 10 in `spring-petclinic`. |

Stack Analyzer completa anche 13 versioni assenti. La sola chiave iniziale che cambia è [`fast-semver-rs-backend` in `python-semver`](https://modal.com/apps/alfio-caprino/main/ap-eRDtFSgCItXpxToMV582CK). Rimangono il file e `>=0.1.1`, si aggiunge la condizione su CPython. Nessun conflitto nel confronto statico. In 22 progetti il riconoscimento segnala a parte la cartella `.github`, perché lo snapshot registra i file. Le dichiarazioni dei workflow hanno il percorso del singolo file.

Nella [prova integrata in Kiri](https://modal.com/apps/alfio-caprino/main/ap-mFaRVEzdb5ZpPyAICRM5EN), `--mode integrated` aggiunge Stack Analyzer alla prova `combined`. La vista mostra le due dichiarazioni di `packaging` alle righe 1 e 2, ciascuna con la versione risolta da uv e la propria condizione, rispettivamente 24.1 per Windows e 24.2 per le altre piattaforme. Nessuna richiesta di rete aggiuntiva. La prova verifica i dati della vista, senza installare quei pacchetti sui due sistemi.

## Misura iniziale sui 23 progetti reali con 1.27.6-daodan.10

I lettori e l’adattatore Renovate producono insieme **2.167 dichiarazioni esterne**. Di queste, 73 si trovano solo nei lettori, 1.283 in entrambi e 811 solo nell’adattatore Renovate. I grafi delle risoluzioni native sono misurati separatamente.

Renovate copre quindi il **94,6%** delle 1.356 chiavi dei lettori. Escludendo i loro contributi si perdono 73 dichiarazioni in otto progetti e altre 1.200 cambiano. Fra queste ultime cambiano 1.194 riferimenti al punto di dichiarazione, 231 campi versione e 34 elenchi di conflitti. I gruppi si sovrappongono. Restano **83 dichiarazioni su 1.356** uguali in tutti i campi confrontati, esclusa la provenienza. Questo conteggio non stima la percentuale di codice eliminabile.

| Lettore di Daodan | Dichiarazioni | In comune con Renovate | Perse | Cambiate | Uguali salvo provenienza |
|---|---:|---:|---:|---:|---:|
| Grafo dei moduli | 707 | 698 | 9 | 658 | 40 |
| File di progetto MSBuild | 345 | 336 | 9 | 336 | 0 |
| npm | 131 | 131 | 0 | 131 | 0 |
| File JVM | 93 | 38 | 55 | 38 | 0 |
| Build Python | 48 | 48 | 0 | 5 | 43 |
| Requirements pip | 32 | 32 | 0 | 32 | 0 |
| vcpkg | 0 | 0 | 0 | 0 | 0 |
| **Totale** | **1.356** | **1.283** | **73** | **1.200** | **83** |

- La perdita più grande è su `spring-petclinic`, con 50 chiavi. Per esempio `com.github.ben-manes.caffeine:caffeine` compare in `build.gradle` alla riga 45 e in `pom.xml` alla riga 83. Altri esempi sono `memmap2` in `ripgrep` e `Aspire.Hosting` in `ardalis-cleanarchitecture`.
- Nella direzione inversa, escludendo Renovate spariscono 811 chiavi e altre 50 cambiano. Le 811 includono anche workflow, azioni e immagini. Il valore copre tutto l’adattatore.
- Tutti i 23 progetti hanno prodotto un risultato da Renovate. Su cinque, l’adattatore segnala una condizione CI non risolta. Anche escludendo quei cinque restano 72 chiavi perse e 1.030 cambiate su 1.161. Le lacune dei singoli lettori, tra cui due errori di sintassi Groovy su `localsend`, sono parte dei limiti del campione.
- La riga vcpkg non è valutabile sui progetti reali. Nel caso di prova dedicato, rimuovendo il lettore si perdono entrambe le porte. Il caso Swift mostra anche il limite del confronto esatto. `swift-argument-parser` e `apple/swift-argument-parser` hanno chiavi diverse pur potendo indicare la stessa libreria.

[Misure per caso e revisione](cases.csv). Le righe `fixture` e `synthetic` sono sette controlli separati. Le colonne `fork_matching_name` e `fork_same_version` confrontano Stack Analyzer con l’insieme dei lettori e di Renovate. `fork_matched_sites_readers` confronta i segnali localizzati con le sole chiavi dei lettori. Le lacune elencate sono quelle delle fonti, senza gli avvisi del riconoscimento dello stack.

### Perché le sovrapposizioni non bastano

**JavaScript.** Su Express e Solid Hacker News, Renovate ritrova tutte le 59 dichiarazioni dei lettori. Disattivando il contributo di `npm_lock.py` restano gli stessi nomi e vincoli, ma 59 su 59 perdono la riga. I report grezzi del manager npm contengono nomi, valori e tipi di dipendenza. In questi due casi mancano le righe. Le restituisce già `command_nodes.json_lines` con Tree-sitter. Sui medesimi progetti Stack Analyzer fornisce tutti i 59 nomi con l’identico testo di versione, da verificare per manifest nei workspace.

**Prova con il comando npm.** La query ordinaria di npm corrisponde per file, nome e vincolo a 69 dichiarazioni su 69 fra Express, Solid Hacker News e Linkding. In `js-npm-workspaces` ritrova solo 1 su 3. Con `--package-lock-only` trova tutte e tre, ma sui due progetti Express e Solid Hacker News non restituisce alcun file utilizzabile. La scelta fra le due risposte è già in `npm.read`. Nel caso workspace le dichiarazioni esterne sono tre quando interviene il modello npm, contro quattro nel confronto senza npm, che non ha il legame al modulo interno.

**Python.** In `python-semver` Daodan registra per setuptools un conflitto fra `>=77.0.3` del lettore Python e `>= 77.0.3` riportato da Renovate. Lo spazio è irrilevante per PEP 440. Prima di cambiare la precedenza delle fonti conviene confrontare gli specificatori con `packaging` e preservare testo e origine. Su `rich` anche `<9,>=7.5.1` e `>=7.5.1,<9` producono un conflitto per ipywidgets. Sui progetti Ruby risultano 29 differenze di versione, tra cui le virgolette di `"~> 2.6.3"` su commonmarker in `lobsters`. Le altre differenze vanno verificate con lo strumento del rispettivo ecosistema.

**.NET.** Sul caso `mix-dotnet-central` il lettore XML produce 9 dichiarazioni, l’adattatore Renovate 8. Insieme a MSBuild ne restano 6 con i riferimenti ai progetti utilizzatori. Rimuovendo i fatti del lettore si perde `Microsoft.AspNetCore.App` da `src/Shop.Api/Shop.Api.csproj#L1`. Senza il contributo di MSBuild compaiono 3 righe in più e si perdono i legami `used_in` di 3 voci. Il modello raggruppa le dichiarazioni e conserva i progetti che le usano.

**Go e Maven.** Nella prova combinata, tutte le 14 dichiarazioni di Go in `fiber-go-template` e le 6 di Maven in `javapoet` sono presenti anche con Renovate. Escludere solo quei contributi nativi non cambia il contenuto delle dichiarazioni oltre alla provenienza. Il risultato lascia intatte le unità e le loro relazioni. Non basta per togliere i comandi che le hanno costruite.

### Quanto possiamo recuperare da Stack Analyzer

Sul gruppo iniziale di 15 progetti reali i sette lettori statici producono **652 dichiarazioni**. Sommando le triple distinte di ciascun progetto, il JSON di Stack Analyzer ne contiene 468 in totale. Anche quando il nome è lo stesso, il file e la riga restano da verificare.

| Confronto con Stack Analyzer | Corrispondenze | Che cosa dimostra |
|---|---:|---|
| Ecosistema e nome nel JSON grezzo | 582 / 652 | La maggioranza dei nomi è già disponibile. |
| Anche identico testo del vincolo, tra le righe con versione | 443 / 571 | La normalizzazione può cambiare il testo. `24.1` e `==24.1` risultano diversi. |
| Nome e file tra i segnali conservati | 132 / 652 | Solo parte dei pacchetti ha un segnale di tecnologia localizzato. |

`ardalis-cleanarchitecture` pesa da solo 345 dichiarazioni. Stack Analyzer vi restituisce 69 triple distinte e trova lo stesso nome per 300 dichiarazioni. Senza questo progetto la corrispondenza sul nome è 282 su 307 e quella sui segnali con file è 88 su 307. Le percentuali non stimano righe di codice eliminabili.

Allargando il confronto alle 2.167 dichiarazioni unite dei 23 progetti, 1.634 hanno nome ed ecosistema presenti in Stack Analyzer. Tra le 1.395 con versione scritta, 1.065 hanno anche lo stesso testo della versione. Tra le 1.356 dichiarazioni dei soli lettori, 245 hanno il medesimo nome e file nei segnali conservati. Il perimetro conta. Per esempio su Express il riconoscimento segnala evidenze di `.github` fuori dallo snapshot. Una mancata corrispondenza non implica che Stack Analyzer non sappia leggere il formato.

La versione iniziale raccoglieva `evidence` dei componenti e dei figli. Le triple `dependencies` del componente non identificano il file di origine. La versione successiva espone `declarations` per file prima della fusione dei componenti.

### Perdita dei marker nella versione iniziale

Il caso riproducibile `markers` contiene due righe in `requirements.txt`.

```text
packaging==24.1 ; sys_platform == "win32"
packaging==24.2 ; sys_platform != "win32"
```

- Stack Analyzer restituisce entrambe le versioni nelle triple. Le due stringhe di versione sono `24.1` e `24.2`, senza le condizioni.
- In `premap/requirements.py:293–308` il primo elemento per nome normalizzato e file vince. L’unico fatto è `==24.1` alla riga 1 senza marker. Lo stesso parser fornisce già i marker a `wheel_requirements`. La prova riguarda l’inventario e non dimostra un’installazione sbagliata.
- Renovate restituisce i due valori `==24.1` e `==24.2` senza un campo marker nel report di questo caso. La pre-mappa unita espone una sola dichiarazione `==24.1` con entrambe le fonti. Attribuirla a entrambe non rende completo il dato.
- Il grafo di `uv pip compile --universal` contiene tre nodi, il file e le due varianti con i rispettivi marker. È un riscontro indipendente sulla risoluzione.

Nelle righe prodotte da `app_view._dependencies` si vedono una dichiarazione priva di condizione e due risoluzioni dirette con i marker corretti. È stata verificata la struttura dati che alimenta la vista.

La perdita proseguiva nella fusione fra fonti e nella vista per modulo. Con la correzione, le condizioni restano separate fino alla vista. Le fonti che raggruppano per nome e file, fra cui Renovate, possono confermare una variante quando la loro versione la identifica in modo univoco.

### Esiti delle prove native

| Caso | Risultato osservato | Conseguenza |
|---|---|---|
| `fiber-go-template`, `lazydocker` | `go` aggiunge 14 e 26 dichiarazioni rispetto ai sette lettori senza Renovate. | Il modello copre dati che in sola lettura mancano. Il confronto con Renovate è separato. |
| `javapoet` | Il lettore JVM fornisce 13 dichiarazioni. Maven ne ritrova 6. Togliendo il lettore si perdono 7 righe e per le altre 6 cambiano posizione e versione. | Mantenere entrambe le origini. |
| `python-semver` | `uv` e `uv-pip` girano. Il solo grafo Python è quello di `docs/requirements.txt` con 25 nodi incluso il file. | Avere un modello del workspace uv non garantisce il grafo dei pacchetti di `uv.lock`. |
| `ripgrep`, `semver` | Cargo restituisce un grafo di 62 nodi per la radice di ripgrep. `--locked` non può aggiornare il lock di `fuzz`. Su semver non può creare i lock assenti. | Mantenere i risultati per singola radice e i motivi delle lacune. |
| `klaxon` | Gradle 9.9.1 fallisce su `jcenter()`. Restano 4 dichiarazioni statiche e una forma non letta. | Esecuzione parziale, copertura non dimostrata. |
| `ardalis-cleanarchitecture`, `eartrumpet` | MSBuild restituisce errori sul primo con SDK 10.0.404. Sul secondo il modello non emette pacchetti. | Nessuna prova per eliminare il lettore XML. |
| `py-requirements-includes` | uv non scarica `v1.4.0` dal repository di esempio. Restano 7 dichiarazioni e nessun grafo. | Conservare la dichiarazione quando la risoluzione fallisce. |
| `sys-cpp-vcpkg-conan` | Il lettore vcpkg restituisce `fmt` 10.1.1 e `zlib` 1.3.1. Il percorso alternativo `module_graph.package_facts` restituisce zero. | Quest’ultimo enumera solo sei lettori. `service_registry.step1_packages` lo chiama solo in assenza sia di `packages` sia di `sources`. La pipeline ordinaria passa la pre-mappa anche con `fast_scan`. |

### Ridurre la manutenzione

1. Conservare entrambe le dichiarazioni condizionali già interpretate da pip e `packaging`. Verificare anche la provenienza del vincolo e i conflitti nel modulo e nella vista. Per una dichiarazione `service_registry.step1_packages` trasferisce nome, ecosistema, file, riga e versione. L’elenco `sources` e i conflitti della pre-mappa si fermano lì. `app_view._dependencies` conserva invece `sources` e marker per la risoluzione.
2. Evitare di decodificare più volte `package.json` per lo stesso snapshot. `npm_lock.run` legge il documento e gestisce gli errori. `npm_start._manifests` lo rilegge per gli avvii ed è richiamato anche da `npm.commands` e `npm.read`. Condividere il risultato della lettura e mantenere una sola segnalazione per file malformato. Valutare poi quali campi recuperare da Stack Analyzer o da npm.
3. Eliminare l’elenco parallelo dei sei lettori se i chiamanti senza pre-mappa non servono più. Se resta un requisito, derivarlo dalla stessa selezione della pre-mappa e provare esplicitamente vcpkg e collegamenti interni.
4. Tenere separati fatti dichiarati e risolti. La risoluzione entra anche nelle chiavi di riuso dell’indice in `engine_pass._model_options` e dell’esplorazione in `observed_entries.exploration_digest`. L’elenco dei pacchetti installati interviene nella cache dinamica tramite `dynamic/execution_cache.py`. Una semplificazione deve mantenere l’invalidazione quando cambia solo il grafo.

La lettura di `poetry.lock` per le wheel è già condivisa da `engine_tools._declared_requirements` e `indexers/python_prep.py`. Il comando `poetry show` ha lo scopo distinto di ricostruire il grafo. Non conto questi due scopi come due implementazioni del medesimo lettore.

## Cosa ho misurato

Base di Daodan `d9891888eb3066768a4d76f0305c53f5533d1703`. La versione effettivamente caricata di Stack Analyzer è `1.27.6-daodan.10`. Renovate è `44.239.1`. I commit dei progetti sono in `examples/<nome>/source.json`. Le prove usano il checkout fissato, lo snapshot di Daodan e la copia verificata che Daodan invia a Stack Analyser. Su Modal, Stack Analyser legge la copia statica. I comandi della pre-mappa girano in Kiri.

Per «custom» intendo la logica di Daodan che interpreta la semantica di un manifest, di un lock o di una toolchain. Stack Analyzer conta **zero**. Anche con un parser standard o Tree-sitter può restare semantica custom, per esempio stabilire quale versione centrale eredita un progetto. La conversione di un risultato nel formato della mappa e la conservazione della provenienza vanno valutate separatamente.

### Criterio fissato prima delle prove

Si può togliere una lettura se il sostituto copre tutte le dichiarazioni, i vincoli, le condizioni, le posizioni, gli ambiti e gli usi, conserva la tracciabilità e i conflitti e soddisfa gli altri consumatori, anche a container spento. Servono almeno due progetti indipendenti per famiglia. Un comando indisponibile lascia il confronto aperto. Una sola perdita verificata basta a impedire la rimozione integrale.

Per ogni progetto il benchmark usa `premap.derive` con gruppi espliciti di fonti. Registra le fonti che il filtro dello stack avrebbe escluso. Isola il contributo di `packages` lasciando fissi grafo, unità e risultati degli altri strumenti. Ripete `premap.join` e `module_graph.external_packages` con e senza ciascun contributo. Verifica che la ricostruzione di partenza coincida con il risultato reale di `derive`. Il confronto misura le conseguenze sul record, senza simulare la cancellazione del codice che prepara i comandi successivi.

- L’unità è una dichiarazione per progetto, ecosistema, nome senza distinzione di maiuscole e file senza il frammento `#`, come in `premap._same`. Una libreria in tre file può contare tre volte. La fusione delle versioni centrali può trasformare più righe in una dichiarazione con `used_in`.
- «In comune» confronta le chiavi delle fonti prese separatamente. «Perse» e «cambiate» confrontano il record unito prima e dopo l’esclusione. Una chiave ancora presente può cambiare per riga, versione, ruolo, usi o conflitti. Escludo solo `sources` dal conteggio dei cambiamenti per evitare di contare come differenza la rimozione stessa della fonte. La provenienza rimane un requisito di sostituzione.
- Il confronto con Renovate comprende il suo adattatore Daodan, che aggiunge dati dai workflow e legge anche Yarn. Le azioni CI e le immagini rientrano in `packages`. I risultati non sono una misura di tutte le capacità di Renovate preso da solo.
- Per Stack Analyzer confronto le triple grezze per ecosistema e nome normalizzato con `service_registry.package_key`, senza localizzazione. Una tripla può coprire più file. Per i segnali conservati confronto nome e file, perché il segnale non ha un campo ecosistema. Sono due verifiche diverse. Nessuna delle due prova da sola la sostituibilità.
- I confronti sono relativi alle fonti disponibili. La somma delle fonti può ancora omettere dati. Per questo la prova con due marker parte da un input di cui conosciamo entrambe le dichiarazioni.

## Le 19 fonti del passo 4

Il perimetro comprende le fonti di `premap.SOURCES` che emettono `packages` o `package_graphs`. Un adattatore può usare più strumenti e può servire anche ad altro. Le righe di codice e il numero dei moduli non misurano il codice eliminabile. I percorsi nella tabella sono relativi a `daodan/core/premap/`.

| File | Che cosa fornisce oggi | Decisione e possibile riuso |
|---|---|---|
| `module_graph.py` | Riusa le unità di `../build_units.py`, recupera posizioni, legge anche Compose e filtra dipendenze interne. Le tabelle Cargo vengono da Stack Analyzer dalla .16 | Conservare il grafo e il filtro. Confrontare separatamente le regole per Ruby, Mix e Swift con manifest di Stack Analyzer e strumenti nativi. |
| `python_build.py` | Dichiarazioni nei progetti gestiti da uv, cartelle sorgenti, registri e comandi di avvio | Riusa già `build_units.python_dependencies`. Prima di accorpare verificare la divisione di lavoro su `uv.lock`, i gruppi opzionali e i progetti senza lock. |
| `requirements.py` | `pip-requirements-parser`, inclusioni, vincoli, percorsi locali, indici, righe e input per uv | Conservare il parser mantenuto. Ridurre la trasformazione che scarta informazioni già lette da pip. |
| `npm_lock.py` | Manifest npm, righe JSON via Tree-sitter, registri, link locali e avvisi sugli script | Primo candidato al riuso dei nomi e delle versioni di Stack Analyzer. Tenere le posizioni e i controlli finché manca una fonte equivalente. Anche `npm.py` usa il lettore. |
| `jvm_files.py` | POM, wrapper, cataloghi Gradle, versioni, riferimenti ai file d’uso e toolchain | Conservare le posizioni e i vincoli originali. Delegare le espressioni calcolate al modello Maven o Gradle. Il solo albero sintattico non valuta la build. |
| `project_files.py` | XML MSBuild, versioni centrali, riferimenti a framework, target e versione di Swift | Confrontare l’ereditarietà con gli elementi valutati da MSBuild. Conservare posizione e disponibilità senza esecuzione. |
| `vcpkg.py` | Porte, override e vincoli da `vcpkg.json` | Conservare per le dichiarazioni. Il grafo delle porte installate arriva da CMake. |
| `renovate.py` | Estrazione locale, toolchain, versioni centralizzate, workflow e Yarn | Riutilizzare l’estrazione. Separare le regole CI di Daodan prima di attribuire a Renovate la copertura misurata. |
| `compose.py` | Servizi, profili, immagini risolte, legami e avvii | Conservare il modello Compose. L’immagine letterale può cambiare con variabili e profili. |
| `dockerfile.py` | Stadi e immagini esterne tramite BuildKit | Conservare. Una base può essere uno stadio interno e gli argomenti possono cambiarne il nome. |
| `go.py` | `go mod edit`, `go work edit`, `go list`, sostituzioni locali e moduli esterni | Conservare il modello per risolvere `replace` e workspace. |
| `gradle.py` | Progetti, legami, toolchain, piattaforme BOM e avvii | Conservare la valutazione. L’uscita `packages` è mirata alle piattaforme. |
| `maven.py` | Reattore, dipendenze esterne e usi delle versioni centrali | Conservare il reattore e abbinarlo alle posizioni delle dichiarazioni. |
| `dotnet.py` | MSBuild valuta riferimenti, progetti e definizioni centrali con i consumatori | Conservare la valutazione. Una versione scritta nel file centrale richiede anche il collegamento al progetto che la usa. |
| `bazel.py` | `bazel query` e `bazel mod graph` | Conservare la distinzione tra target interni e moduli risolti. |
| `cargo.py` | `cargo metadata`, membri e grafo risolto se disponibile | Conservare. Il ripiego `--no-deps` può restituire le unità senza il grafo. |
| `cmake.py` | Modello nativo e grafi di Conan e vcpkg | Conservare la risoluzione e distinguere gli esiti dei gestori. |
| `poetry.py` | `poetry show` con dipendenze dirette e genitori | Conservare la risoluzione. Verificare a parte le varianti con lo stesso nome, perché la ricostruzione dei genitori usa il nome canonico. |
| `uv_pip.py` | `uv pip compile --universal`, marker, versioni e archi dalle annotazioni `via` | Conservare. Verificare i genitori ambigui quando il marker del figlio non distingue le varianti. |

I primi sette leggono lo snapshot, i sette successivi lanciano comandi e producono dichiarazioni, gli ultimi cinque producono grafi. `uv.py` usa già `uv export` e `uv tree` per workspace, registri e dipendenze interne. `npm.py` usa il modello npm per i collegamenti locali. Entrambi restano fuori dal conteggio delle 19 fonti. Il passo 3 riconosce le tecnologie. I nove indicizzatori del passo 5 coprono C/C++, C#, CSS, Go, Java, Kotlin, Python, Rust e JS/TS. Servono a collegare simboli e utilizzi. Python espone anche `installed_packages`. Un pacchetto dichiarato, uno risolto, uno installato e un riferimento nel codice rispondono a domande diverse.

## Riprodurre le misure

Modal non si usa più: i comandi aspettano la [conversione](../../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal). Il client invia il benchmark, eseguito nella macchina remota. Solo i casi reali fanno parte dei totali per progetto. I casi sotto `tests/fixtures/benchmarks/project-model/fixtures` e l’input sintetico `markers` servono a isolare i comportamenti. I comandi scrivono un JSON per prova con le versioni degli adattatori, i commit, le differenze per fonte, esempi, stati, decisioni di rete e un estratto delle lacune.

```bash
base=benchmarks/box-context/dependency-sources
modal run tests/modal_pytest.py --command "env PYTHONPATH=/repo DAODAN_CONTAINER=off python -B $base/audit.py --mode static $base/static.json" --fetch "$base/static.json"
run_dependency_audit() {
    local mode="$1" report="$2"
    shift 2
    modal run tests/modal_engine_pytest.py --command "python -B $base/audit.py --mode $mode $base/$report.json $*" --fetch "$base/$report.json"
}
run_dependency_audit live declarations
run_dependency_audit live additional symfony-demo bookstack lobsters huginn hexpm teslamate localsend flutter-wonderous mix-swift-spm mix-dotnet-central jvm-gradle-kts-catalog-composite py-requirements-includes js-npm-workspaces
run_dependency_audit native models markers fiber-go-template semver javapoet python-semver lazydocker ripgrep
run_dependency_audit native moremodels markers py-requirements-includes ardalis-cleanarchitecture eartrumpet klaxon
run_dependency_audit combined combined markers express solid-hackernews python-semver javapoet fiber-go-template mix-dotnet-central
run_dependency_audit integrated integrated markers
run_dependency_audit stack stack-a markers fiber-go-template lazydocker express solid-hackernews python-semver rich javapoet
run_dependency_audit stack stack-b healthchecks linkding spring-petclinic klaxon semver ripgrep
run_dependency_audit stack stack-c ardalis-cleanarchitecture eartrumpet symfony-demo bookstack
run_dependency_audit stack stack-d lobsters huginn hexpm teslamate localsend flutter-wonderous
run_dependency_audit npm npmfull js-npm-workspaces express solid-hackernews linkding
```

`static` usa solo i sette lettori. `live` aggiunge Renovate. `native` associa ai lettori Go, Cargo, uv, Poetry, uv pip, Gradle, Maven e MSBuild dove applicabili. `combined` unisce questi ultimi e Renovate, osserva il report grezzo e costruisce le righe della vista. `npm` isola il comando npm. Le prove hanno perimetri sovrapposti, quindi i loro totali non si sommano. La modalità combinata misura un sottoinsieme della pipeline. Poetry, Bazel, CMake e Compose sono descritti in base al codice e ai test disponibili, senza misure live di sostituibilità in questi gruppi.

Le prime prove con un’istanza di Kiri già arrestata e con il confronto npm limitato alla radice sono escluse. I numeri si riferiscono alle ripetizioni con il normale ciclo di vita del container e con le posizioni dei membri del workspace.

Nella pre-mappa l’ordine di esecuzione dipende da `commands` e la precedenza nella fusione da `RANKS`. Renovate ha un comando e il rango `reader`. Tra due fonti dello stesso rango vince la prima in `SOURCES` per il singolo campo, con eccezioni tra cui la posizione più precisa e l’unione degli usi. Abbassare il rango sposta la scelta in caso di disaccordo, senza rimuovere letture o preservare le varianti scartate prima della fusione.

### Rete e verifiche

Kiri applica la politica di base. Per ogni analisi il benchmark registra il consenso una tantum per le richieste pubbliche tramite `egress.analysis` e `egress.answered`. Nessun host aggiunto agli elenchi permanenti.

| Prova | Caso e strumento | Host autorizzati una volta per quella prova |
|---|---|---|
| `models` | fiber-go-template, Go | storage.googleapis.com |
| `models` | javapoet, Maven | oss.sonatype.org, repository.apache.org |
| `moremodels` | py-requirements-includes, uv pip | api.github.com, github.com |
| `combined` | javapoet, Maven | oss.sonatype.org, repository.apache.org |
| `combined` | fiber-go-template, Go | github.com, codeload.github.com, objects.githubusercontent.com, release-assets.githubusercontent.com, storage.googleapis.com |
| `combined` | mix-dotnet-central, MSBuild | github.com, codeload.github.com, objects.githubusercontent.com, release-assets.githubusercontent.com, dotnetcli.azureedge.net, ci.dot.net |

Test mirati su Modal al 13 dicembre 2026. La prima selezione ha dato [367 superati e uno saltato](https://modal.com/apps/alfio-caprino/main/ap-NVNyDyAIGJv1eny7eZeOzE). Il [test BuildKit su Kiri](https://modal.com/apps/alfio-caprino/main/ap-IAoY6eSwov3BBv4YMdEjPY) inizialmente saltato è passato. Altri [101 test](https://modal.com/apps/alfio-caprino/main/ap-koKGi3d1i0064VdT9HhSgC) su dipendenze locali, manifest e preparazione sono passati. Totale di 469 test distinti, zero falliti. Gli esiti parziali dei progetti descritti sopra sono misure separate.
