# Build Units · fonti, perdite e prove del 13 dicembre 2026

**Partire da [FindModules.run](../../../daodan/core/pipeline/__init__.py).** È qui che si vede quali fonti vengono eseguite. La presenza di un lettore in una tabella indica una possibilità. Il risultato del progetto è quello delle voci in `premap.json.sources`, con stato, versione, motivo, fatti e lacune.

Confronto fra `eb8711e66` e le modifiche Build Units fino a `81eeb0944`. Il secondo albero include anche lo Step 9 di `620d71688`. Le [misure ripetibili](README.md) distinguono i due rami usati durante le prove e i confronti storici.

## Che cosa si può togliere

| Oggetto contato | Prima | Dopo | Criterio |
|---|---:|---:|---|
| Instradamenti statici in [build_units.py](../../../daodan/core/build_units.py) | 25 | 25 | 19 nomi, 5 suffissi, più `.tf.json` |
| Funzioni distinte chiamate da quegli instradamenti | 23 | 18 | YAML condiviso per pnpm, Melos e Stack. Una visita Ruby per due formati. Una registrazione per Cabal e Dune. Un adattatore Terraform per due grammatiche |
| Manifest riservati al modello | 21 | 21 | `MODEL_MANIFESTS` segnala una risposta mancante. Il nome del file da solo non crea il modulo |
| Produttori statici di pacchetti nel benchmark | 7 | 7 | Grafo, npm, JVM, MSBuild, build Python, pip e vcpkg. Il fork si misura separatamente |
| Fonti del percorso di compatibilità `package_facts` | 6 | 7 + fork | Eliminato il secondo ciclo manuale di esecuzione e join. Usa `premap.derive` sui dati disponibili senza runner |
| Chiamate a `_read_units` per Step 4 a freddo | 3 | 1 | Medesimo conteggio su tutti e cinque i casi misurati. Una chiamata comprende più file |
| Espressioni regolari per le richieste mise in `versions.py` | 3 | 0 | `semver.Version.parse` per i pin. I nomi di canale restano da risolvere in Kiri |

Contare le funzioni non misura le righe risparmiate. L'adattatore Terraform usa ancora due parser. I controlli di identità, l'invalidazione e la provenienza aggiungono codice. Sul nucleo applicativo il diff rispetto a `620d71688` è di **479 righe aggiunte e 423 rimosse** in 20 file. Il saldo è **+56**. Nessuna riga del fork entra nel conteggio.

## Matrice dei dati condivisi

I percorsi senza prefisso sono relativi a [daodan/core](../../../daodan/core/). Nella colonna fork delle tabelle successive, il nome di un ecosistema indica il tipo di **dichiarazione esportabile** da Step 3. “—” indica che manca un fatto equivalente nel contratto importato. Una tecnologia rilevata, da sola, non dimostra l'esistenza di un pacchetto, un membro o un arco.

| Dato | Produttore e autorità | Consumo effettivo | Doppioni, regola residua e perdita se rimossa |
|---|---|---|---|
| File, linguaggio, esclusioni, hash, directory assenti | `snapshot_store`, `file_inventory`, `module_inventory._Inventory` | Copia verificata dello scanner, lettori, appartenenza, cache | Riutilizzo delle righe di inventario per il digest. Lo scanner non conosce esclusioni e identità dello snapshot Daodan |
| Tecnologia, segno, file, riga, strumento | `stack_analyser` fissato e `stack_recognition._signs` con registro | `stack.json`, `CatalogRouter`, `technologies`, servizi, selezione degli expert | Una scansione. `mentioned` rimane separato da `declared`. Mantenere l'ultimo segno valido con la sua scansione evita di attribuirlo a una lettura fallita |
| Dichiarazione per file | [Payload del fork](https://github.com/acaprino/stack-analyzer-daodan/blob/cddcda6f2f4f0bd60cdfb26ed76c6e2741d1c96f/src/rules/spec/packageManifest.ts), `stack_recognition._package` | `premap/stack_packages` → `packages` → `service_registry.package_sites`, `technologies`, sicurezza | Richiesti versione prevista, esito positivo, origine, file inventariato e tipo noto. Le triple senza sito non hanno una provenienza attribuibile. Le voci di piattaforma Composer sono escluse |
| Vincolo, gruppo, marker, alias, target, ruolo, uso del catalogo | Manifest nel formato nativo, `premap.join`, `_package_matcher`, `_used` | `package_scopes`, grafo, vista, Step 9 | Join indicizzato per sito, variante e versione. Ogni fonte conferma una volta. Si conservano dichiarazioni incompatibili e `conflicts`. La precedenza è modello, lettore, scanner. Una conferma ambigua resta distinta |
| Unità e ambito | `build_units._read_units`, `premap.module_graph` e comandi di modello | `module_derive`, `modules.json`, preparazione, piani di avvio, indice | Le dichiarazioni statiche sono condivise, l'aggregazione rimane distinta per il grafo fisico e quello completo con le proposte. `covers` chiude solo i tipi e percorsi confermati |
| Nome, identità, natura, appartenenza | `_merge_units`, `_assign_identities`, `_ownership`, classificazioni `PHYSICAL`, `VIRTUAL_BUILD_KINDS`, `WORKSPACE_PACKAGE_KINDS` | Mappa, proposte e history, selezione dei file da indicizzare | Le identità dei vari strumenti non sono globali. Directory, famiglia e progetto specifico distinguono target coesistenti. Segmenti ambigui e cartelle mancanti restano lacune |
| Membro e arco locale | Modello nativo, altrimenti dichiarazione esplicita, `_register_members`, `_build_edges`, `enrich_with_premap` | `contains`, `declares`, dipendenze esterne e ordinamento delle unità | Un solo calcolo dei figli immediati mediante `PurePosixPath.parents` condiviso fra i due passaggi. `external_packages` opera per ecosistema e manifest. Una destinazione locale non cancella un'alternativa remota condizionale |
| Risoluzione, transitive, provenienza | `package_graphs` del tool, oppure `node_declarations.locked` per il lock npm | `technologies._resolved_libraries`, `app_view._dependencies`, `daodan/security/scan.py` | `graph_algorithms.reachable` per membro, inclusi cicli. Gli archi dev degli altri membri non si propagano. Il grafo originale conserva più dettagli della vista. Un pin diretto si affianca alla richiesta solo per corrispondenza univoca |
| Presenza installata e versione disponibile | `npm_installed`, distribuzioni Python dell'ambiente dell'indice | `runtime_stack`, `installed_libraries`, App, controllo delle dipendenze | Nome fisico, alias, posizione, data e dist-tag possono divergere dal lock. Una disponibilità di registro non equivale a installazione |
| Riferimento e uso osservato | Indice, `code_graph`, `edge_store`, osservatori dinamici | Completamento `imports` e `calls`, mappa, analisi di esecuzione | Il grafo strutturale resta leggibile prima dell'indice. Un riferimento statico e un'esecuzione sono prove distinte. Il modello non prova l'uso |
| Comando, origine, runtime, risorse | `premap.SOURCES`, `command_nodes`, `preparation`, `versions` | `commands`, runner Kiri, `engine_pass`, analisi dinamica | La sintassi identifica il sito. Il tool decide i parametri e il valore calcolato. Il fork non prepara ambienti e non esegue build |

## Matrice per tecnologia

Il nome del lettore rimanda al modulo omonimo in [premap](../../../daodan/core/premap/) oppure alla funzione in [build_units](../../../daodan/core/build_units.py). I consumatori per tipo di dato sono quelli della tabella precedente. Gli strumenti citati come candidati indicano il confine di una sostituzione possibile. Solo i risultati collegati a una prova nel benchmark sono verifiche dal vivo.

### Python, JavaScript e Rust

| Tecnologia e dato | Fork | Parser, produttore e fonte preferita | Consumatore specifico, sovrapposizione e perdita |
|---|---|---|---|
| PEP 621, 508, 735, extra, build e gruppi di sviluppo | python | `_pyproject`, `tomllib`, [packaging.Requirement](https://packaging.pypa.io/en/stable/requirements.html), `python_manifests.lists` | `python_build`, `python_tests`, uv e vista. Il fork dà vincoli e talvolta marker. Servono anche gruppi, righe e più condizioni per nome |
| Poetry, PDM, Hatch, setuptools | python | `python_manifests.poetry_tables/sources`, [poetry-core Factory](https://github.com/python-poetry/poetry-core/blob/main/src/poetry/core/factory.py), `python_build`, `poetry` | Percorsi dei sorgenti, script e origini per preparazione. Tabelle di backend distinte. Un errore in un marker lascia una lacuna, senza promuovere la richiesta a incondizionata |
| setup.cfg e setup.py | python parziale | `_setup_cfg`, `_setup_py`, `configparser`, AST Python e valori letterali | La stessa lettura serve struttura, build e test. Importare setuptools sul progetto potrebbe eseguire codice. Restano ignoti i valori calcolati e le direttive non risolte |
| requirements, inclusioni, constraints e tox | python | `requirements`, `pip-requirements-parser`, `uv_pip`, `tox` | Strumenti Python e indice. Le inclusioni e i vincoli non sono pacchetti autonomi. La compilazione universale può dare più versioni condizionali |
| uv.lock, membri, esclusioni e sorgenti locali | python | `uv_roots`, `uv_manifests`, [uv](https://docs.astral.sh/uv/concepts/projects/workspaces/) in Kiri | Radice e membri dal modello, dichiarazioni indipendenti in `python_build` per i file affidati a uv. Un lock senza risposta non autorizza unità inventate |
| npm, Yarn, pnpm e Bun, manifest e script | npm | `npm_lock`, JSON, YAML e JSONC, `command_nodes.json_lines`, `npm_start`, `npm_tests`, Renovate per Yarn | Script, registri e rischi di installazione per Node. Il nome compare in più sezioni. Renovate indica il [catalogo pnpm](https://pnpm.io/catalogs) o [Yarn](https://yarnpkg.com/features/catalogs) e la directory che lo dichiara. `use_sites` conserva il gruppo del file utilizzatore e `version_from` la dichiarazione centrale. La soppressione per solo nome perde peer, dev e optional |
| npm, collegamenti e workspace | npm | [npm query](https://docs.npmjs.com/cli/v11/commands/npm-query/), `npm`, npm-package-arg nel container | Unità e link dal tool. `pnpm-workspace.yaml` conserva pattern e negazioni mediante `_yaml_workspace`. Rimossa la sintesi di unità npm dal solo nome del manifest |
| npm, lock, alias e albero installato | npm parziale | `npm_lock.locked` su `packages`, `npm_installed` con npm nel container | Il lock mantiene identità e posizione, il modello installato anche transitivi e istante. Il ramo storico `locked_version` legge mappe precedenti. Un lock incompleto non sostituisce un restore |
| Angular, Nx, Lerna, Turbo e TypeScript | npm | `angular_workspace`, `nx`, `lerna`, `turbo`, `tsc --showConfig`, `_nx_project` per il solo progetto autonomo | Target, riferimenti, comandi e radici di configurazione. Il catalogo delle dipendenze npm non descrive il grafo dei progetti |
| Deno, import map e membri | deno | `_deno`, JSON e JSONC. Candidato per la risoluzione completa `deno info --json` in Kiri | L'unità conserva iscrizioni e dati letterali. Pacchetti e versioni degli import calcolati restano parziali |
| Cargo, crate, alias, target, dipendenze ereditate e locali | rust | `_cargo_requirements` con TOML e posizioni da Tree-sitter. [cargo metadata](https://doc.rust-lang.org/cargo/commands/cargo-metadata.html) con `--no-deps` e `--locked` | `cargo`, Rust, indice e grafo. Il modello normalizza i vincoli. Il manifest mantiene la scrittura, i gruppi, le sostituzioni dev e l'alias. La risoluzione può fallire indipendentemente dai membri |
| Go, moduli, replace e workspace | golang | `go`, Go modules e workspace nel container | `preparation/go` e `go_modules`. Le dichiarazioni già disponibili servono alla scansione rapida. Solo il tool determina membri e sostituzioni effettive |

### JVM, .NET e build native

| Tecnologia e dato | Fork | Parser, produttore e fonte preferita | Consumatore specifico, sovrapposizione e perdita |
|---|---|---|---|
| Maven, wrapper, Java, Kotlin e coordinate | maven | `jvm_files`, XML e proprietà, `maven` con effective POM | L'expert JVM riceve distribuzione e vincoli. L'XML conserva il sito anche se un profilo non è attivo. Solo Maven compone il reactor, i parent e i BOM |
| Gradle Groovy e Kotlin, plugin, cataloghi e sorgenti | maven | Tree-sitter, TOML e proprietà in `jvm_files`, `gradle` con init script | Collegare `used_in` al modulo utilizzatore evita che il catalogo diventi il proprietario. Il progetto configurato sostituisce le lacune di toolchain solo dove Gradle ha risposto |
| Scala e sbt | — per il grafo | `sbt`, descrizione dei progetti e classpath prodotta da sbt | L'expert sbt riceve nomi, basi e relazioni. La decodifica dell'output testuale resta sensibile alla versione. Non si interpreta `build.sbt` sull'host |
| Ant e Clojure | — per le unità | `ant`, `clojure`, comandi nativi e tools.deps | Target, radici e relazioni agli expert corrispondenti. L'esecuzione di target o codice di configurazione richiede Kiri |
| .NET, soluzioni, SDK, progetti e versioni centrali | nuget | `project_files` e parser XML per TFM, LangVersion e riferimenti, `dotnet` e MSBuild per progetti valutati | Le proprietà importate e le condizioni richiedono l'SDK. Un vincolo in `Directory.Packages.props` si attribuisce al sito d'uso. Uno scarto di SDK resta esplicito |
| Visual C++ | — per gli archi | `_vcxproj`, XML per `.vcproj` e `.vcxproj` | Riferimenti e identità per file nello stesso percorso. La lettura non equivale alla valutazione degli strumenti Visual Studio |
| CMake, vcpkg, Conan | — | `vcpkg` legge JSON. `cmake` usa file API e tool di ripristino | L'expert CMake usa toolchain e target configurati. Rimuovere JSON perde le porte prima del restore. Il campione reale storico non contiene porte vcpkg |
| Meson e Bazel | — | `meson introspect` e `bazel query` | Target e dipendenze per gli expert. I nomi dei file non provano il risultato di macro e configurazione |
| Make e Autotools | — | `make` sul database di GNU Make, `autotools.MODEL` con Autoconf e Automake | Expert Make e Autotools. L'adattatore conserva il sito delle ricette e segnala Makefile.am orfani. Anche una richiesta di stampa del database può eseguire codice |
| Zig | — | `_zig`, albero Zig di ZON, `zig build --list-steps` | Dipendenze locali dichiarate e passi calcolati sono dati distinti per l'expert Zig. La grammatica non esegue build.zig |

### Altri linguaggi, infrastruttura e comandi

| Tecnologia e dato | Fork | Parser, produttore e fonte preferita | Consumatore specifico, sovrapposizione e perdita |
|---|---|---|---|
| PHP e Composer | php | `_composer`, JSON, filtro `COMPOSER_PLATFORM` e Renovate. Candidato `composer show --locked` | Relazioni locali e vincoli senza eseguire plugin. Separare PHP e le estensioni dai pacchetti installabili evita falsi positivi |
| Ruby, Bundler, RubyGems | ruby | `_ruby`, Tree-sitter Ruby. Valutazione completa tramite Bundler e [RubyGems](https://guides.rubygems.org/specification-reference/) solo in Kiri | Il Gemfile e il gemspec hanno siti distinti. Selettori delle chiamate e argomenti letterali danno informazioni in assenza del runtime. Condizioni dinamiche restano parziali |
| Dart, Flutter e Melos | pub | `_pubspec` e `_yaml_workspace` su PyYAML. [Pub workspaces](https://dart.dev/tools/pub/workspaces/) definisce radice e membri | Il grafo conserva il pacchetto della radice, SDK e dipendenze di percorso. Il fork non trasferisce il grafo dei membri. Il controllo completo richiederebbe `dart pub workspace list` e `dart pub deps` |
| SwiftPM | swiftpm | `_package_swift`, `project_files`, grammatica Swift. Candidato `swift package dump-package` | Nome, dipendenze locali e direttiva degli strumenti. Valutare Package.swift equivale a eseguire codice |
| Elixir e Mix | hex | `_mix`, grammatica Elixir. Candidato `mix deps.tree` | Il lettore riconosce progetti umbrella, percorsi e dipendenze letterali. Mix può calcolare il resto solo nel container |
| Haskell Stack e Cabal | — | YAML per Stack, `_registration` per Cabal | Iscrizioni al workspace e posizione del pacchetto. Servono Stack o Cabal e GHC per il modello. In assenza della grammatica Cabal si dichiara il limite, senza interpretare manualmente il file |
| OCaml e Dune | — | `_registration`, candidato `dune describe` | Solo registrazione della radice con lacuna esplicita sul nome. La distribuzione di grammatiche fissata non comprende Dune |
| Julia | — | `_julia`, TOML. Candidato Pkg di Julia | Nome e dipendenze del progetto. Project.toml non stabilisce lo stato del depot o una risoluzione completa |
| Terraform e OpenTofu | terraform, terraform.resource | `_terraform` con albero HCL e [sintassi JSON](https://developer.hashicorp.com/terraform/language/syntax/json) | Solo i blocchi di modulo locali letterali registrano un arco. Stessa decisione per i due parser. I provider rilevati non stabiliscono la topologia. Espressioni e sorgenti calcolate restano lacune |
| Buf e plugin Daodan | — | `_buf` con YAML e `_daodan_plugin` con TOML e schema `daodan/v1` | Moduli Buf, radici multiple e relazioni dei plugin. La semantica dei plugin appartiene a Daodan. Un descrittore generico di pacchetti non la possiede |
| Git, submodule ed esclusioni | — | `gitmodules`, inventario e `list_files` | Il grafo e la copia da analizzare devono concordare. Un percorso escluso non può diventare un membro o una prova per una tecnologia |
| Dockerfile, Compose e immagini | docker | `compose.file_services`, YAML, Compose config, `dockerfile` e frontend BuildKit | Nome familiare dell'immagine, servizi dichiarati, stadi esterni, contesto e profili. La normalizzazione statica serve prima dell'helper Go nel container. Variabili ignote e immagini mancanti restano lacune |
| GitHub Actions, GitLab CI, pacchetti di sistema | githubAction, docker | `renovate`, parser YAML e albero Bash con `command_nodes` | Trigger, servizi, ambiente, comandi e prerequisiti per unità. Ogni revisione di una action è distinta. Ricostruire variabili arbitrarie o script dinamici sarebbe inaffidabile |
| Kubernetes, Helm, Kustomize, Skaffold | — per i profili | `profiles.FILES_READER` su YAML e `profiles` con gli eseguibili ufficiali | ConfigMap, overlay e profili al piano di esecuzione. La sovrapposizione statica conserva le righe per directory prima del rendering |
| just, mise, Task | — | `task_commands.SOURCES`, dump e liste dei comandi nativi | `command_files`, `targets` e relative cartelle agli expert `just`, `mise`, `task`. Una descrizione testuale non autorizza il replay di uno script |

## Tabelle e algoritmi che restano in Daodan

| Sede | Responsabilità verificabile e motivo |
|---|---|
| `build_units.READERS`, `SUFFIX_READERS`, `MODEL_MANIFESTS`, `_family` | Selezionano un formato, un tool o una famiglia di compatibilità. Il contratto del fork non distingue tutte le radici. Una dichiarazione statica può sopravvivere al fallimento del modello |
| `module_inventory`, `manifest_syntax`, `command_nodes` | Confinamento, lettura verificata dello snapshot e localizzazione tramite alberi sintattici. Le righe di un parser di dati privo di posizioni possono mancare. Non si esegue il file per ricavarle |
| `premap.module_graph.KIND`, `ROOT_PACKAGE`, `MANIFEST`, `WORKSPACE`, `PACKAGE_ECOSYSTEM` | Traducono i tipi statici nei nomi comuni, distinguono versione centrale, pacchetto radice e membri. Tolti i rami che inventavano unità nel percorso statico riservato ai modelli |
| `module_derive.PREMAP_KIND_ECOSYSTEM`, `ECOSYSTEM_TOOLS`, `LANGUAGE_TOOLS`, `INHERITED_TOOLS`, `JVM_TOOLS` | Correlano identificatori di formati diversi con runtime e toolchain sull'unità o sulle directory antenate. Uno stesso linguaggio può richiedere più build tool |
| `premap.SOURCES`, `_chosen`, `IDENTITY`, `RANKS`, `EXECUTES`, `covers`, `_REMEDIES` | Router da `daodan/data/build-tools.json`, precedenza, chiavi per fatto, consenso all'esecuzione, supersessione e recupero. Lo scanner non stabilisce quando riprovare un comando. I modelli intermedi saltano il join dei pacchetti, che si fa per il risultato finale |
| `technologies`, `service_registry`, `app_view` | Assegnazione dei siti al modulo, filtri dei cataloghi e delle immagini, deduplicazione e unione univoca tra stati. Nessuno strumento esterno conosce il registro dei servizi né gli identificatori di mappa Daodan |
| `preparation/__init__`, `base`, `libraries`, `system_packages`, `display`, `node_runtime` | Gli expert indicati sopra consumano il modello. Le parti comuni impostano risorse, runtime e dipendenze del container. `node.VERSION_RULES` mantiene l'eccezione misurata per Next prima di 16.5.0. Nessuna nuova eccezione. Gli strumenti decidono le versioni nel container |
| `versions`, `premap.origins`, adattatori CLI | `packaging`, `semver` e `node-semver` trattano le versioni. Restano la distinzione tra canale e serie, la normalizzazione degli host, i nomi di file, i messaggi dei tool, il commento di pip-compile e il testo emesso da sbt e uv. Questi formati non forniscono tutti un modello strutturato nel percorso usato |

## Persistenza e confine di esecuzione

1. Lo Step 3 legge la copia verificata. L'adattatore limita tempo, heap e dimensione dell'output. `stack_packages` accetta solo il risultato del fork atteso. Il catalogo seleziona i modelli da chiedere al passo successivo.
2. Lo Step 4 condivide l'inventario nel singolo passaggio. `inventory_digest` dipende da intestazione, percorsi, hash e linguaggi. Il modello registrato deve appartenere a radice e inventario corretti. Un cambio durante la derivazione interrompe la pubblicazione.
3. `unit-resolution.33`, `npm-files@daodan/premap/v5`, `package-used-in-v3` e `MATCHER_VERSION = 11` invalidano le letture precedenti. Il digest semantico separa modello in memoria e modello salvato. Workspace, pacchetti, toolchain ed errori contribuiscono al confronto. Le date dei file non entrano nella struttura deterministica.
4. Si mantengono gli schemi del grafo e delle tecnologie. `modules._changes` confronta il grafo precedente, il ledger resta un input e la scrittura degli archi ha un proprio stato. Una struttura aggiornata può ancora richiedere il completamento degli archi. Il controllo di freschezza della vista è di sola lettura.
5. Con runner indisponibile si registrano fonte, causa e rimedio. Il passo completo riprova quanto era differito. Le build e le configurazioni eseguibili dei progetti vengono valutate solo in Kiri. Gli esiti di ingresso, uscita e mancata disponibilità sono coperti dalla suite, senza autorizzazioni di rete permanenti.

## Fork e aggiornamenti

L'upstream `@specfy/stack-analyser` era a 1.27.6. I tre tarball scaricati dalle release del proprietario hanno la versione indicata nel `package.json` interno e questi SHA256.

| Release | Commit di pubblicazione | SHA256 |
|---|---|---|
| [1.27.6-daodan.12](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.12) | [cddcda6f](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49106767499) | `f53a02387ed900eb631cb2d582b7426dc0752913e2a6c7a338949f37a1937666` |
| [1.27.6-daodan.13](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.13) | [b3f169e8](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49126098762) | `4f2051e3d4ce37dcbb5d70625019ae5e0b5860d0916d71e634a42fe43f736e90` |
| [1.27.6-daodan.14](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.14) | [fb86dc0c](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49128893475) | `3b1bca0ab9bc5bae56c2ecd73194114329e7226d269356264a1d865380d146f6` |

La base di Build Units usa .12. La .13 appartiene all'intervento parallelo sugli host e include anche Ant. La .14 limita i contenuti dei diagnostici YAML. I test nel checkout condiviso ne verificano la compatibilità. La transizione del pin resta nel suo commit separato. Build Units non ha pubblicato un rilascio proprio. Il fork già condivide i documenti tra letture tramite `oncePerRun` e produce dichiarazioni puntuali. Duplicare nel fork le priorità della mappa, gli archi fra moduli e i risultati del container legherebbe il rilevatore alla semantica di Daodan. Un'estensione generale utile resta l'esportazione di tutte le occorrenze con il gruppo di origine, inclusi più gruppi per nome. La sola mappa nome → versione di `packageComponent` non può farlo. Prima di togliere il lettore servono anche risultati quando il rilevatore è indisponibile.

Nel controllo dei registri del 13 dicembre 2026 risultavano allineati [packaging 26.4](https://pypi.org/project/packaging/), [poetry-core 2.5.0](https://pypi.org/project/poetry-core/), [pip-requirements-parser 32.0.1](https://pypi.org/project/pip-requirements-parser/) e [node-semver 0.9.2](https://pypi.org/project/node-semver/). Sono candidati a verifica separata [tree-sitter](https://pypi.org/project/tree-sitter/) 0.26.0 → 0.27.0 e [language-pack](https://pypi.org/project/tree-sitter-language-pack/) 1.13.5 → 2.2.0 per ABI e hash delle grammatiche, [semver](https://pypi.org/project/semver/) 3.0.4 → 3.2.1 per la compatibilità dei pin, [uv](https://pypi.org/project/uv/) 0.11.28 → 0.13.15, [npm](https://www.npmjs.com/package/npm) 11.19.1 → 12.2.3 e [Renovate](https://www.npmjs.com/package/renovate) 44.239.1 → 45.32.2 per i contratti CLI. Non sono stati promossi senza prova sul corpus. Il launcher per la prova VM ha usato il client Modal 1.7.0. Le dipendenze inline di MCP includono ora `cryptography>=43`, già richiesta dal nucleo.
