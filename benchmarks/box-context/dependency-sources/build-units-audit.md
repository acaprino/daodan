# Build Units · fonti, perdite e prove del 13 dicembre 2026

**Partire da [FindModules.run](../../../daodan/core/pipeline/__init__.py).** È qui che si vede quali fonti vengono eseguite. La presenza di un lettore in una tabella indica una possibilità. Il risultato del progetto è quello delle voci in `premap.json.sources`, con stato, versione, motivo, fatti e lacune.

Confronto fra `eb8711e66` e le modifiche Build Units fino a `867059ace`. Le [misure ripetibili](README.md) distinguono le modifiche di questo intervento dalle integrazioni parallele degli host e dello Step 9.

## Che cosa si può togliere

| Oggetto contato | Prima | Dopo | Criterio |
|---|---:|---:|---|
| Instradamenti statici in [build_units.py](../../../daodan/core/build_units.py) | 25 | 25 | 19 nomi, 5 suffissi, più `.tf.json` |
| Funzioni distinte chiamate da quegli instradamenti | 23 | 18 | YAML condiviso per pnpm, Melos e Stack. Una visita Ruby per due formati. Una registrazione per Cabal e Dune. Un adattatore Terraform per due grammatiche |
| Manifest riservati al modello | 21 | 21 | `MODEL_MANIFESTS` segnala una risposta mancante. Il nome del file da solo non crea il modulo |
| Produttori statici di pacchetti nel benchmark | 7 | 7 | Grafo, npm, JVM, MSBuild, build Python, pip e vcpkg. Stack Analyzer si misura separatamente |
| Fonti del percorso di compatibilità `package_facts` | 6 | 7 + Stack Analyzer | Eliminato il secondo ciclo manuale di esecuzione e join. Usa `premap.derive` sui dati disponibili senza runner |
| Chiamate a `_read_units` per Step 4 a freddo | 3 | 1 | Medesimo conteggio su tutti e cinque i casi misurati. Una chiamata comprende più file |
| Decodifiche JSON per inventario npm | 6 valide e 5 malformate | 1 e 1 | Due file, lettori degli script, Compose, modello npm, ripristino e lock. Estendendo il test a CI e vincoli, il primo intervento lasciava ancora tre decodifiche del file valido in Renovate, ora eliminate |
| Aperture di `stack.json` per la verifica di `technologies.state` con i fatti disponibili | 2 | 1 | `stack_recognition.fresh` restituisce il record verificato. Il suo digest comprende già l'intero registro e viene ricalcolato anche per una modifica del registro in memoria |
| Espressioni regolari per le richieste mise in `versions.py` | 3 | 0 | `semver.Version.parse` per i pin. I nomi di canale restano da risolvere in Kiri |

Contare le funzioni non misura le righe risparmiate. L'adattatore Terraform usa ancora due parser. I controlli di identità, l'invalidazione e la provenienza aggiungono codice. In `daodan/core` i tre confronti isolati sono `620d71688..81eeb0944` (+479/−423), `f6099f851..b440f397d` (+97/−106) e `0141db46c..867059ace` (+8/−7). Il saldo su 27 file distinti è **+48 righe**. Le 536 rimozioni includono sostituzioni. I conteggi escludono Stack Analyzer, test, documenti, bundle e commit delle altre attività.

## Matrice dei dati condivisi

I percorsi senza prefisso sono relativi a [daodan/core](../../../daodan/core/). Nella colonna Stack Analyzer delle tabelle successive, il nome di un ecosistema indica il tipo di **dichiarazione esportabile** da Step 3. “—” indica che manca un fatto equivalente nel contratto importato. Una tecnologia rilevata, da sola, non dimostra l'esistenza di un pacchetto, un membro o un arco.

| Dato | Produttore e autorità | Consumo effettivo | Doppioni, regola residua e perdita se rimossa |
|---|---|---|---|
| File, linguaggio, esclusioni, hash, directory assenti | `snapshot_store`, `file_inventory`, `module_inventory._Inventory` | Copia verificata dello scanner, lettori, appartenenza, cache | Riutilizzo delle righe di inventario per il digest. Lo scanner non conosce esclusioni e identità dello snapshot Daodan |
| Tecnologia, segno, file, riga, strumento | `stack_analyser` fissato e `stack_recognition._signs` con registro | `stack.json`, `CatalogRouter`, `technologies`, servizi, selezione degli expert | Una scansione. `mentioned` rimane separato da `declared`. Mantenere l'ultimo segno valido con la sua scansione evita di attribuirlo a una lettura fallita |
| Dichiarazione per file | [Payload di Stack Analyzer](https://github.com/acaprino/stack-analyzer-daodan/blob/cddcda6f2f4f0bd60cdfb26ed76c6e2741d1c96f/src/rules/spec/packageManifest.ts), `stack_recognition._package` | `premap/stack_packages` → `packages` → `service_registry.package_sites`, `technologies`, sicurezza | Richiesti versione prevista, esito positivo, origine, file inventariato e tipo noto. Le triple senza sito non hanno una provenienza attribuibile. Le voci di piattaforma Composer sono escluse |
| Vincolo, gruppo, marker, alias, target, ruolo, uso del catalogo | Manifest nel formato nativo, `premap.join`, `_package_matcher`, `_used` | `package_scopes`, grafo, vista, Step 9 | Join indicizzato per sito, variante e versione. Ogni fonte conferma una volta. Si conservano dichiarazioni incompatibili e `conflicts`. La precedenza è modello, lettore, scanner. Una conferma ambigua resta distinta |
| Unità e ambito | `build_units._read_units`, `premap.module_graph` e comandi di modello | `module_derive`, `modules.json`, preparazione, piani di avvio, indice | Le dichiarazioni statiche sono condivise, l'aggregazione rimane distinta per il grafo fisico e quello completo con le proposte. `covers` chiude solo i tipi e percorsi confermati |
| Nome, identità, natura, appartenenza | `_merge_units`, `_assign_identities`, `_ownership`, classificazioni `PHYSICAL`, `VIRTUAL_BUILD_KINDS`, `WORKSPACE_PACKAGE_KINDS` | Mappa, proposte e history, selezione dei file da indicizzare | Le identità dei vari strumenti non sono globali. Directory, famiglia e progetto specifico distinguono target coesistenti. Segmenti ambigui e cartelle mancanti restano lacune |
| Membro e arco locale | Modello nativo, altrimenti dichiarazione esplicita, `_register_members`, `_build_edges`, `enrich_with_premap` | `contains`, `declares`, dipendenze esterne e ordinamento delle unità | Un solo calcolo dei figli immediati mediante `PurePosixPath.parents` condiviso fra i due passaggi. `external_packages` opera per ecosistema e manifest. Una destinazione locale non cancella un'alternativa remota condizionale |
| Risoluzione, transitive, provenienza | `package_graphs` del tool, oppure `node_declarations.locked` per il lock npm | `technologies._resolved_libraries`, `app_view._dependencies`, `daodan/security/scan.py` | `graph_algorithms.reachable` per membro, inclusi cicli. Gli archi dev degli altri membri non si propagano. Il grafo originale conserva più dettagli della vista. Un pin diretto si affianca alla richiesta solo per corrispondenza univoca |
| Presenza installata e versione disponibile | `npm_installed`, distribuzioni Python dell'ambiente dell'indice | `runtime_stack`, `installed_libraries`, App, controllo delle dipendenze | Nome fisico, alias, posizione, data e dist-tag possono divergere dal lock. Una disponibilità di registro non equivale a installazione |
| Riferimento e uso osservato | Indice, `code_graph`, `edge_store`, osservatori dinamici | Completamento `imports` e `calls`, mappa, analisi di esecuzione | Il grafo strutturale resta leggibile prima dell'indice. Un riferimento statico e un'esecuzione sono prove distinte. Il modello non prova l'uso |
| Comando, origine, runtime, risorse | `premap.SOURCES`, `command_nodes`, `preparation`, `versions` | `commands`, runner Kiri, `engine_pass`, analisi dinamica | La sintassi identifica il sito. Il tool decide i parametri e il valore calcolato. Stack Analyzer non prepara ambienti e non esegue build |

## Matrice per tecnologia

Il nome del lettore rimanda al modulo omonimo in [premap](../../../daodan/core/premap/) oppure alla funzione in [build_units](../../../daodan/core/build_units.py). I consumatori per tipo di dato sono quelli della tabella precedente. Gli strumenti citati come candidati indicano il confine di una sostituzione possibile. Solo i risultati collegati a una prova nel benchmark sono verifiche dal vivo.

### Python, JavaScript e Rust

| Tecnologia e dato | Stack Analyzer | Parser, produttore e fonte preferita | Consumatore specifico, sovrapposizione e perdita |
|---|---|---|---|
| PEP 621, 508, 735, extra, build e gruppi di sviluppo | python | `_pyproject`, `tomllib`, [packaging.Requirement](https://packaging.pypa.io/en/stable/requirements.html), `python_manifests.lists` | `python_build`, `python_tests`, uv e vista. Stack Analyzer dà vincoli e talvolta marker. Servono anche gruppi, righe e più condizioni per nome |
| Poetry, PDM, Hatch, setuptools | python | `python_manifests.poetry_tables/sources`, [poetry-core Factory](https://github.com/python-poetry/poetry-core/blob/main/src/poetry/core/factory.py), `python_build`, `poetry` | Percorsi dei sorgenti, script e origini per preparazione. Tabelle di backend distinte. Un errore in un marker lascia una lacuna, senza promuovere la richiesta a incondizionata |
| setup.cfg e setup.py | python parziale | `_setup_cfg`, `_setup_py`, `configparser`, AST Python e valori letterali | La stessa lettura serve struttura, build e test. Importare setuptools sul progetto potrebbe eseguire codice. Restano ignoti i valori calcolati e le direttive non risolte |
| requirements, inclusioni, constraints e tox | python | `requirements`, `pip-requirements-parser`, `uv_pip`, `tox` | Strumenti Python e indice. Le inclusioni e i vincoli non sono pacchetti autonomi. La compilazione universale può dare più versioni condizionali |
| uv.lock, membri, esclusioni e sorgenti locali | python | `uv_roots`, `uv_manifests`, [uv](https://docs.astral.sh/uv/concepts/projects/workspaces/) in Kiri | Radice e membri dal modello, dichiarazioni indipendenti in `python_build` per i file affidati a uv. Un lock senza risposta non autorizza unità inventate |
| npm, Yarn, pnpm e Bun, manifest e script | npm | `npm_lock`, JSON, YAML e JSONC, `command_nodes.json_lines`, `npm_start`, `npm_tests`, Renovate per Yarn | Script, registri e rischi di installazione per Node. Il nome compare in più sezioni. Renovate indica il [catalogo pnpm](https://pnpm.io/catalogs) o [Yarn](https://yarnpkg.com/features/catalogs) e la directory che lo dichiara. `use_sites` conserva il gruppo del file utilizzatore e `version_from` la dichiarazione centrale. La soppressione per solo nome perde peer, dev e optional |
| npm, collegamenti e workspace | npm | [npm query](https://docs.npmjs.com/cli/v11/commands/npm-query/), `npm`, npm-package-arg nel container | Unità e link dal tool. `pnpm-workspace.yaml` conserva pattern e negazioni mediante `_yaml_workspace`. Rimossa la sintesi di unità npm dal solo nome del manifest |
| npm, lock, alias e albero installato | npm parziale | `npm_lock.locked` su `packages`, `npm_installed` con npm nel container | Il lock mantiene identità e posizione, il modello installato anche transitivi e istante. Il ramo storico `locked_version` legge mappe precedenti. Un lock incompleto non sostituisce un restore |
| Angular, Nx, Lerna, Turbo e TypeScript | npm | `angular_workspace`, `nx`, `lerna`, `turbo`, `tsc --showConfig`, `_nx_project` per il solo progetto autonomo | Target, riferimenti, comandi e radici di configurazione. Il catalogo delle dipendenze npm non descrive il grafo dei progetti |
| Deno, import map e membri | deno | `_deno`, JSON e JSONC. Candidato per la risoluzione completa `deno info --json` in Kiri | L'unità conserva iscrizioni e dati letterali. Pacchetti e versioni degli import calcolati restano parziali |
| Cargo, crate, alias, target, dipendenze ereditate e locali | rust | Le dichiarazioni di Stack Analyzer .16: tabella, target, alias, eredità e riga dalla grammatica TOML. [cargo metadata](https://doc.rust-lang.org/cargo/commands/cargo-metadata.html) con `--no-deps` e `--locked` | `cargo`, Rust, indice e grafo. Il modello normalizza i vincoli. Il manifest mantiene la scrittura, i gruppi, le sostituzioni dev e l'alias. La risoluzione può fallire indipendentemente dai membri |
| Go, moduli, replace e workspace | golang | `go`, Go modules e workspace nel container | `preparation/go` e `go_modules`. Le dichiarazioni già disponibili servono alla scansione rapida. Solo il tool determina membri e sostituzioni effettive |

### JVM, .NET e build native

| Tecnologia e dato | Stack Analyzer | Parser, produttore e fonte preferita | Consumatore specifico, sovrapposizione e perdita |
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

| Tecnologia e dato | Stack Analyzer | Parser, produttore e fonte preferita | Consumatore specifico, sovrapposizione e perdita |
|---|---|---|---|
| PHP e Composer | php | `_composer`, JSON, filtro `COMPOSER_PLATFORM` e Renovate. Candidato `composer show --locked` | Relazioni locali e vincoli senza eseguire plugin. Separare PHP e le estensioni dai pacchetti installabili evita falsi positivi |
| Ruby, Bundler, RubyGems | ruby | `_ruby`, Tree-sitter Ruby. Valutazione completa tramite Bundler e [RubyGems](https://guides.rubygems.org/specification-reference/) solo in Kiri | Il Gemfile e il gemspec hanno siti distinti. Selettori delle chiamate e argomenti letterali danno informazioni in assenza del runtime. Condizioni dinamiche restano parziali |
| Dart, Flutter e Melos | pub | `_pubspec` e `_yaml_workspace` su PyYAML. [Pub workspaces](https://dart.dev/tools/pub/workspaces/) definisce radice e membri | Il grafo conserva il pacchetto della radice, SDK e dipendenze di percorso. Stack Analyzer non trasferisce il grafo dei membri. Il controllo completo richiederebbe `dart pub workspace list` e `dart pub deps` |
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

Il JSON di Node viene letto da `npm_lock.package_documents` una volta per inventario. I risultati sono condivisi in sola lettura fra `npm_start`, `npm_tests`, `npm`, `npm_installed`, `lerna`, `compose`, `renovate` e i comandi delegati che ricevono lo stesso inventario. Un nuovo inventario riparte dai file verificati. La vista `manifests` esclude i documenti illeggibili dalle radici ripristinabili. Restano il sito, il lock e la causa attribuita a `npm-files`. La visita Tree-sitter continua a servire per le righe, assenti da `json.loads`. Le query e le installazioni osservate da npm in Kiri riguardano un altro stato del filesystem.

Per una procedura CI, `compose.Reader` ricava gli script dal manifest inventariato. Un file di supporto senza estensione può non risultare nello snapshot. In quel caso `confinement.safe_subpath` e `read_source` limitano la lettura al progetto, a file regolari senza link e alla dimensione massima già in uso per i sorgenti. Un hash non valido di un file censito interrompe la lettura. Il codice del progetto resta confinato in Kiri.

| Sede | Responsabilità verificabile e motivo |
|---|---|
| `build_units.READERS`, `SUFFIX_READERS`, `MODEL_MANIFESTS`, `_family` | Selezionano un formato, un tool o una famiglia di compatibilità. Il contratto di Stack Analyzer non distingue tutte le radici. Una dichiarazione statica può sopravvivere al fallimento del modello |
| `module_inventory`, `manifest_syntax`, `command_nodes` | Confinamento, lettura verificata dello snapshot e localizzazione tramite alberi sintattici. Le righe di un parser di dati privo di posizioni possono mancare. Non si esegue il file per ricavarle |
| `premap.module_graph.KIND`, `ROOT_PACKAGE`, `MANIFEST`, `WORKSPACE`, `PACKAGE_ECOSYSTEM` | Traducono i tipi statici nei nomi comuni, distinguono versione centrale, pacchetto radice e membri. Tolti i rami che inventavano unità nel percorso statico riservato ai modelli |
| `module_derive.PREMAP_KIND_ECOSYSTEM`, `ECOSYSTEM_TOOLS`, `LANGUAGE_TOOLS`, `INHERITED_TOOLS`, `JVM_TOOLS` | Correlano identificatori di formati diversi con runtime e toolchain sull'unità o sulle directory antenate. Uno stesso linguaggio può richiedere più build tool |
| `premap.SOURCES`, `_chosen`, `IDENTITY`, `RANKS`, `EXECUTES`, `covers`, `_REMEDIES` | Router da `daodan/data/build-tools.json`, precedenza, chiavi per fatto, consenso all'esecuzione, supersessione e recupero. Lo scanner non stabilisce quando riprovare un comando. I modelli intermedi saltano il join dei pacchetti, che si fa per il risultato finale |
| `technologies`, `service_registry`, `app_view` | Assegnazione dei siti al modulo, filtri dei cataloghi e delle immagini, deduplicazione e unione univoca tra stati. Nessuno strumento esterno conosce il registro dei servizi né gli identificatori di mappa Daodan |
| `preparation/__init__`, `base`, `libraries`, `system_packages`, `display`, `node_runtime` | Gli expert indicati sopra consumano il modello. Le parti comuni impostano risorse, runtime e dipendenze del container. `node.VERSION_RULES` mantiene l'eccezione misurata per Next prima di 16.5.0. Nessuna nuova eccezione. Gli strumenti decidono le versioni nel container |
| `versions`, `premap.origins`, adattatori CLI | `packaging`, `semver` e `node-semver` trattano le versioni. Restano la distinzione tra canale e serie, la normalizzazione degli host, i nomi di file, i messaggi dei tool, il commento di pip-compile e il testo emesso da sbt e uv. Questi formati non forniscono tutti un modello strutturato nel percorso usato |

## Persistenza e confine di esecuzione

1. Lo Step 3 legge la copia verificata. L'adattatore limita tempo, heap e dimensione dell'output. `stack_packages` accetta solo il risultato di Stack Analyzer atteso. Il catalogo seleziona i modelli da chiedere al passo successivo.
2. Lo Step 4 condivide l'inventario nel singolo passaggio. `inventory_digest` dipende da intestazione, percorsi, hash e linguaggi. Il modello registrato deve appartenere a radice e inventario corretti. Un cambio durante la derivazione interrompe la pubblicazione.
3. `unit-resolution.33`, `npm-files@daodan/premap/v5`, `package-used-in-v3` e `MATCHER_VERSION = 11` invalidano le letture precedenti. Il digest semantico separa modello in memoria e modello salvato. Workspace, pacchetti, toolchain ed errori contribuiscono al confronto. Le date dei file non entrano nella struttura deterministica.
4. Si mantengono gli schemi del grafo e delle tecnologie. `modules._changes` confronta il grafo precedente, il ledger resta un input e la scrittura degli archi ha un proprio stato. Una struttura aggiornata può ancora richiedere il completamento degli archi. Il controllo di freschezza della vista è di sola lettura.
5. Con runner indisponibile si registrano fonte, causa e rimedio. Il passo completo riprova quanto era differito. Le build e le configurazioni eseguibili dei progetti vengono valutate solo in Kiri. Gli esiti di ingresso, uscita e mancata disponibilità sono coperti dalla suite, senza autorizzazioni di rete permanenti.

## Stack Analyzer e aggiornamenti

L'upstream `@specfy/stack-analyser` era a 1.27.6. I tarball scaricati dalle release del proprietario hanno la versione indicata nel `package.json` interno e questi SHA256.

| Release | Commit di pubblicazione | SHA256 |
|---|---|---|
| [1.27.6-daodan.12](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.12) | [cddcda6f](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49106767499) | `f53a02387ed900eb631cb2d582b7426dc0752913e2a6c7a338949f37a1937666` |
| [1.27.6-daodan.13](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.13) | [b3f169e8](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49126098762) | `4f2051e3d4ce37dcbb5d70625019ae5e0b5860d0916d71e634a42fe43f736e90` |
| [1.27.6-daodan.14](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.14) | [fb86dc0c](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49128893475) | `3b1bca0ab9bc5bae56c2ecd73194114329e7226d269356264a1d865380d146f6` |
| [1.27.6-daodan.15](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.15) | [3a950867](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49149076907) | `eec4a33c335e321b4645840533a3131301650e234283ed1824d46fb71292227d` |
| [1.27.6-daodan.16](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.16) | [df00a290](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49150862271) | `6d74eb0d4444059cb683a18599e29d8f67db6483c1519335149f9f1819254f32` |
| [1.27.6-daodan.17](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.17) | [4b78036b](https://github.com/acaprino/stack-analyzer-daodan/actions/runs/49154897153) | `a55166ad7c1c9bcce8f7bcc5ae554f47cf9cdbab971206fd094b7ad9b4af9e10` |

La base di Build Units usa .12. La .13 appartiene all'intervento parallelo sugli host e include anche Ant. La .14 limita i contenuti dei diagnostici YAML. I test nel checkout condiviso ne verificano la compatibilità. La transizione del pin resta nel suo commit separato. La .15 aggiunge i suggerimenti degli host dell'altra attività. La .16 è il primo rilascio di Build Units: parte dalla .15 e aggiunge le tabelle Cargo e le piattaforme Composer (sezione sotto). La .17 porta le correzioni della seconda revisione. Stack Analyzer già condivide i documenti tra letture tramite `oncePerRun` e produce dichiarazioni puntuali. Duplicare in Stack Analyzer le priorità della mappa, gli archi fra moduli e i risultati del container legherebbe il rilevatore alla semantica di Daodan. Un'estensione generale utile resta l'esportazione di tutte le occorrenze con il gruppo di origine, inclusi più gruppi per nome. La sola mappa nome → versione di `packageComponent` non può farlo. Per Cargo la .16 lo fa, e il lettore di Daodan è stato tolto: con il rilevatore indisponibile resta la lacuna dello Step 3 e nessun crate statico, finché il modello di Cargo non risponde in Kiri.

Nel controllo dei registri del 13 dicembre 2026 risultavano allineati [packaging 26.4](https://pypi.org/project/packaging/), [poetry-core 2.5.0](https://pypi.org/project/poetry-core/), [pip-requirements-parser 32.0.1](https://pypi.org/project/pip-requirements-parser/) e [node-semver 0.9.2](https://pypi.org/project/node-semver/). Sono candidati a verifica separata [tree-sitter](https://pypi.org/project/tree-sitter/) 0.26.0 → 0.27.0 e [language-pack](https://pypi.org/project/tree-sitter-language-pack/) 1.13.5 → 2.2.0 per ABI e hash delle grammatiche, [semver](https://pypi.org/project/semver/) 3.0.4 → 3.2.1 per la compatibilità dei pin, [uv](https://pypi.org/project/uv/) 0.11.28 → 0.13.15, [npm](https://www.npmjs.com/package/npm) 11.19.1 → 12.2.3 e [Renovate](https://www.npmjs.com/package/renovate) 44.239.1 → 45.32.2 per i contratti CLI. Non sono stati promossi senza prova sul corpus. Il launcher per la prova VM ha usato il client Modal 1.7.0. Le dipendenze inline di MCP includono ora `cryptography>=43`, già richiesta dal nucleo.

## Seconda passata del 13 dicembre 2026

Base: `develop` a `ca66dcc4`, Stack Analyzer .14. Dopo: il ramo `claude/project-thread-urynl4` di [PR 38](https://github.com/acaprino/daodan/pull/38), Stack Analyzer .16 per le misure e .17 dopo la seconda revisione. Nessuna compilazione locale: misure e test su Modal e GitHub Actions.

### Che cosa cambia

| Oggetto | Prima | Dopo | Prova |
|---|---|---|---|
| Lettore Cargo di Daodan (`module_graph._cargo_requirements`, TOML con posizioni e ripiego `tomllib`) | 25 righe | 0 | Stack Analyzer dichiara ogni tabella Cargo con `group`, `target`, `alias`, `inherited` e la riga data dalla grammatica TOML inclusa nel pacchetto, anche un crate ereditato la cui tabella condivisa è fuori portata. `stack_recognition._package` le valida come gli altri campi testuali. Perdita accettata: senza Stack Analyzer nessun crate statico, solo la lacuna dello Step 3. Un `Cargo.toml` malformato non ha più `manifest_unreadable`: resta `model_unit_missing` e, in Kiri, il fallimento di `cargo metadata` |
| Scambio alias per i crate ereditati in `premap.join` | 8 righe | 0 | Stack Analyzer risolve l'alias dalla tabella `[workspace.dependencies]` della radice, come Cargo |
| Filtro delle piattaforme Composer in `stack_packages` | 4 righe | 0 | Stack Analyzer non dichiara `php`, `ext-*`, `lib-*`, `composer-*-api`. Resta la tabella in `renovate.py` per i dati di Renovate |
| `COMPOSER_PLATFORM`, pattern di Composer | Backtracking esponenziale su un nome lungo | Lineare | Stessi nomi accettati. Test con 5.000 caratteri in Daodan e in Stack Analyzer |
| Picco di memoria dello Step 4 | Una stringa JSON dell'intero registro (0,7 MB) in `stack_recognition._inputs` | Hash a blocchi di 64 voci (voce per voce raddoppiava il tempo) | Il digest segue ancora una modifica in memoria. Test sul picco sotto un quarto del registro |
| Cargo senza lockfile | `model_partial` con il solo stderr | Con `cause` e `remedy` | Daodan non risolve mai i crate senza `Cargo.lock`: `--locked` resta |

Le misure prima e dopo, il confronto statico, la suite e la copertura sono nel [README](README.md#seconda-passata--stack-analyzer-16). In `daodan/core` il saldo di questa passata è **+35 / −62, −27 righe**. Stack Analyzer, che non conta come codice di Daodan, cresce di +119 / −15 righe di sorgente, più i test.

### Causa della regressione di memoria

Il [profilo per fase](https://modal.com/apps/alfio-caprino/main/ap-N31NxwvAtSbZbBHiP9fM34) (`build_units.py --phases`) mostrava `stack_recognition._inputs` circa 1.100 KiB sopra l'ingresso in ogni progetto: `json.dumps` dell'intero registro in una sola stringa. Era il picco dello Step 4 dappertutto, anche nelle fixture da 4 pacchetti. Dopo la correzione `_inputs` sta fra 47 e 182 KiB. La varianza residua di python-semver viene dal primo import di poetry-core e lark dentro `premap.derive` (1.261 KiB al primo snapshot, circa 311 KiB nei successivi).

### Le tre anomalie residue

| Caso | Verdetto | Prova |
|---|---|---|
| .NET SDK 8 in mix-dotnet-central | Non è un difetto. Con `--mode native` Renovate è escluso, ed è Renovate a dare la toolchain di `global.json`. In `--mode combined` mise installa l'SDK richiesto e il modello dotnet dà 2 unità e il workspace della soluzione | [Kiri combined](https://modal.com/apps/alfio-caprino/main/ap-u9VpIhut7FBrjhKeVcB3Al), host approvati una volta per l'analisi |
| Cargo senza lockfile in sys-rust-workspace | Corretto il messaggio. `crates/experimental` è escluso dal workspace e non ha lock: resta il modello `--no-deps` con `model_partial`, ora con causa e rimedio | Stessa prova, `test_a_crate_without_a_lockfile_keeps_the_declared_model_and_says_how_to_resolve_it` |
| Maven `cli/pom.xml` in jvm-maven-multi-bom-profile | Non è un difetto. Il modulo è dichiarato solo in un profilo inattivo: `model_unit_missing` è la semantica di Maven | Stessa prova |

### I 18 lettori di `build_units`

Nessuno dei 18 si toglie senza perdere dati in questa passata. Stack Analyzer non esporta l'identità di un'unità (nome, membri, dipendenze locali), quindi non può sostituire un lettore di unità come ha sostituito il lettore dei pacchetti Cargo. Un tool ufficiale che esegue il manifest (Swift, Mix, Ruby, `setup.py`) gira solo in Kiri e serve un modello nuovo, con le sue prove. Il lettore statico resta perché una dichiarazione statica deve sopravvivere al fallimento o all'assenza del modello.

| Lettori | Strumento ufficiale valutato | Perché resta, e quando si toglie |
|---|---|---|
| `_pyproject`, `_setup_cfg`, `_setup_py` | uv e Poetry in Kiri (solo con lock), backend PEP 517 | Senza lock nessun modello dà nome e dipendenze senza eseguire il backend. Il parsing è già di `packaging`, poetry-core e Tree-sitter |
| `_yaml_workspace` (pnpm, Melos, Stack) | `pnpm ls -r --json`, `melos list --json`, `stack ide targets` in Kiri | Legge solo i glob dei membri con il parser YAML. Si toglie con un modello Kiri per ciascuno |
| `_composer`, `_ruby`, `_pubspec`, `_deno` | Stack Analyzer (pacchetti), `bundle list`, `dart pub workspace list`, `deno info --json` | Stack Analyzer ha già i pacchetti di questi formati, non l'unità e le dipendenze locali. Si toglie con un contratto di Stack Analyzer che esporti l'identità dell'unità |
| `_package_swift`, `_mix` | `swift package dump-package`, `mix deps.tree` in Kiri | Il manifest è codice: il tool ufficiale gira solo in Kiri. Si toglie con quei modelli |
| `_terraform` | `terraform-config-inspect --json` di HashiCorp | Il candidato più forte: statico, ufficiale, non esegue il progetto. Serve un binario fissato per versione e hash, da valutare in una passata dedicata |
| `_zig`, `_julia`, `_buf`, `_nx_project`, `_vcxproj` | `zig build` (già modello dei passi), `Pkg`, `buf config ls-modules`, il modello Nx (solo con `nx.json`), MSBuild C++ (non valuta su Linux) | Pochi campi letti con parser esistenti (ZON con Tree-sitter, TOML, YAML, JSON, XML) |
| `_registration` (Cabal, `dune-project`) | `cabal-plan`, `dune describe` in Kiri | Crea un'unità dal solo nome del file, contro il principio di `MODEL_MANIFESTS`. È una scelta del proprietario: spostarli in `MODEL_MANIFESTS` toglie 12 righe e lascia una lacuna finché non c'è un modello |
| `_daodan_plugin` | — | Lo schema è di Daodan |

### Seconda revisione

Quattro revisori indipendenti (Cargo in Stack Analyzer, PHP e tipi in Stack Analyzer, consumatori in Daodan, digest, test e documenti), poi una verifica avversaria per ciascuno. Confermati e corretti:

| Difetto | Correzione | Prova |
|---|---|---|
| Un crate `workspace = true` la cui tabella condivisa è fuori portata (radice fuori dall'analisi, `package.workspace` che non è un antenato, radice malformata) non aveva dichiarazione: Daodan lo perdeva dopo lo spostamento | Stack Analyzer lo dichiara con la chiave come nome, gruppo, target, riga e `inherited`, senza versione. `package.workspace` si legge direttamente, come Cargo | Test di Stack Analyzer con radice sorella e membro isolato, Stack Analyzer .17 |
| `tomlKeyLines` copiava ogni prefisso di ogni chiave: quadratico su un nome di tabella di migliaia di parti, su un repository ostile | Tiene le prime parti che il lettore cerca (quattro) | Test ostile: 5.000 parti e 10.000 coppie sotto 5 s, riga di `serde` corretta |
| `cause: no usable Cargo.lock` su ogni fallimento di `--locked`, anche un registro o una credenziale | Solo quando Cargo scrive «--locked was passed». Gli altri fallimenti tengono lo stderr | Test con un errore di rete |
| `COMPOSER_PLATFORM` in Python piegava le maiuscole Unicode (`ext-ſ`) e accettava un a capo finale: diverso da Composer e da Stack Analyzer | `re.ASCII` e `\Z`, i flag `iD` di PHP | Test |
| Documenti che nominavano ancora il lettore Cargo tolto (tipi di lacuna, matrice, README) | Aggiornati, con la perdita accettata scritta | Lettura |

Respinti dalla verifica: `config.dependency_names` dei crate senza lettore (resta un fatto di Cargo sull'unità) e il `manifest_unreadable` di un `Cargo.toml` malformato (resta `model_unit_missing`, e in Kiri il fallimento di `cargo metadata`).

### Aggiornamenti

Nessun aggiornamento promosso. In Stack Analyzer è disponibile yaml 2.8.0 → 2.9.1. Gli altri candidati sono quelli della sezione precedente, invariati.
