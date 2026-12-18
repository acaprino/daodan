# Da dove viene Daodan

**1.444 repository esterni** · Una riga per origine. Il nome apre il progetto e l’ultima colonna porta al punto in cui Daodan lo usa, lo studia o lo mette alla prova.

Per capire **come parte un progetto**, comincia dalle prime righe. Daodan ricava il piano dai file e dal grafo. Con il planner attivo, l’IA lo controlla, lo corregge o lo completa. Solo Kiri esegue il progetto e verifica l’avvio.

| Vai alla sezione | Righe | Cosa indica la classe |
| --- | ---: | --- |
| [Avvio e skill](#avvio-e-skill) | 14 | Fonti del planner, del prototipo di avvio e delle skill di revisione. |
| [Materiale incorporato](#materiale-incorporato) | 32 | `intake` · Abbiamo adattato codice, istruzioni, dati, regole o risorse. |
| [Idee adottate](#idee-adottate) | 7 | `idea` · Abbiamo ripreso un criterio o un metodo. |
| [Strumenti e librerie](#strumenti-e-librerie) | 131 | `using` · Daodan utilizza lo strumento o la libreria nel percorso indicato, anche facoltativo. |
| [Sviluppo e CI](#sviluppo-e-ci) | 17 | `dev` · Supporta sviluppo, test, benchmark o distribuzione. |
| [Progetti studiati](#progetti-studiati) | 111 | `studio` · Valutato o citato per decidere, anche quando lo abbiamo scartato. |
| [Casi di prova](#casi-di-prova) | 271 | `caso` · Progetto analizzato, esempio di test o confronto tra strumenti. |
| [Voci del registro](#voci-del-registro) | 109 | `catalogo` · Il catalogo riporta il progetto come riferimento per una tecnologia. |
| [Dipendenze indirette](#dipendenze-indirette) | 752 | `indiretta` · Pacchetto richiesto da altre dipendenze, anche per piattaforme specifiche. |

Le sezioni contano righe. Quando la stessa origine svolge più ruoli, le etichette convivono sulla stessa riga. Per esempio, un progetto del corpus può fornire anche una libreria.

## Perimetro e manutenzione

La ricognizione parte da [develop a86b6083](https://github.com/acaprino/daodan/tree/a86b6083c14b59a7f0b067368b4c4d934f1685a2) e comprende il planner v12. Le fonti sono codice, manifesti e lockfile, avvisi di licenza, decisioni, ricerche, benchmark, corpus e registro dei servizi. Per le due skill di avvio sono indicati i commit adottati e la [licenza](../../daodan/core/delegated_tasks/NOTICE.txt).

Per i pacchetti abbiamo usato le origini pubblicate su npm, PyPI e crates.io e i percorsi dei moduli Go. Abbiamo raggruppato per repository i pacchetti dello stesso monorepo. La colonna finale identifica il componente che li richiede. Le versioni esatte restano nei file collegati. Un lockfile può includere pacchetti opzionali o di altre piattaforme.

Il registro copre le origini identificabili. Restano fuori nomi fittizi, semplici profili di organizzazioni, servizi senza repository identificato, dipendenze interne dei progetti campione e idee mai documentate. Alcuni indirizzi storici potrebbero essere privati o cambiati. Per licenze, obblighi e revisioni fanno fede gli avvisi e i file originali.

**Come aggiornarlo** · Quando un repository influenza una scelta, aggiungere una riga con il perché e la prova, anche per una semplice idea. Se esiste già, aggiornare i ruoli sulla stessa riga. Un passaggio da `studio` a `intake` richiede di indicare cosa è entrato e dove.

## Avvio e skill

Le due skill MIT sono adattamenti locali. Il planner usa le istruzioni revisionate in Daodan. Nessuno script delle skill viene eseguito. [Metodo di confronto](../../benchmarks/module-runtime/README.md) · [Implementazione](../../daodan/core/delegated_tasks/module_commands.py)

| Repository | Classe | Uso in Daodan | Riferimento |
| --- | --- | --- | --- |
| [9kkd/run-this-repo](https://github.com/9kkd/run-this-repo) | `intake` | Revisione del piano nativo con comandi, cartelle, servizi, variabili, migrazioni e porte · [MIT](../../daodan/core/delegated_tasks/NOTICE.txt) | [30a2929f](https://github.com/9kkd/run-this-repo/tree/30a2929f1d47976dfe3ad5db6a87e26b2d7b8dc1) · [planner](../../daodan/core/delegated_tasks/module_commands.py) |
| [Jia-ben00/repo-runner](https://github.com/Jia-ben00/repo-runner) | `intake` | Verifica di versioni, lockfile e prerequisiti, poi diagnosi per fase sul rapporto di Kiri · [MIT](../../daodan/core/delegated_tasks/NOTICE.txt) | [2b7ee402](https://github.com/Jia-ben00/repo-runner/tree/2b7ee40274ae0e25522ebf08e719887e522be568) · [planner](../../daodan/core/delegated_tasks/module_commands.py) |
| [libracoder/kiri](https://github.com/libracoder/kiri) | `using` | Esegue il progetto nei container isolati, compresi installazione, test e avvio | [container.py](../../daodan/core/container.py) |
| [acaprino/mukade](https://github.com/acaprino/mukade) | `using` | Gestisce i motori di IA e include Vago per individuare quelli locali | [engines.py](../../daodan/core/engines.py) |
| [obra/superpowers](https://github.com/obra/superpowers) | `idea` | Adattato il metodo per isolare la causa e richiedere una prova prima di dichiarare risolto un errore | [metodo](../../benchmarks/module-runtime/README.md) |
| [getsentry/skills](https://github.com/getsentry/skills) | `idea` | Ripreso da iterate-pr il ciclo di lettura degli esiti e correzione mirata | [metodo](../../benchmarks/module-runtime/README.md) |
| [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) | `intake` | Classi di rischio tradotte in otto ruoli di revisione e tre controlli aggiuntivi | [ruoli](../../docs/research/review-security-classes.md) |
| [netlify/framework-info](https://github.com/netlify/framework-info) | `intake` | Tabella dei comandi di sviluppo nel prototipo statico di start-discovery | [decisione](../../docs/adr/2026-12-05-design-static-start-discovery-after-netlify-build-info-and-railpack.md) |
| [netlify/build](https://github.com/netlify/build) | `idea` | Priorità ai comandi espliciti del framework nel prototipo di scoperta | [decisione](../../docs/adr/2026-12-05-design-static-start-discovery-after-netlify-build-info-and-railpack.md) |
| [railwayapp/railpack](https://github.com/railwayapp/railpack) | `idea` | Piano JSON separato dall’esecuzione, Procfile e motivi per gli avvii mancanti | [decisione](../../docs/adr/2026-12-05-design-static-start-discovery-after-netlify-build-info-and-railpack.md) |
| [nickstenning/honcho](https://github.com/nickstenning/honcho) | `studio` | Valutata la lettura del Procfile per il prototipo di scoperta | [prototipo](../../benchmarks/start-discovery/README.md) |
| [devfile/alizer](https://github.com/devfile/alizer) | `studio` | Confronto della scoperta automatica di linguaggi, framework e avvii | [prova](../../benchmarks/alizer/README.md) |
| [tomii1k/run-this-repo](https://github.com/tomii1k/run-this-repo) | `studio` | Valutata la skill omonima di avvio, nessun materiale incorporato | [skill](https://github.com/tomii1k/run-this-repo) |
| [guanyuxxxx/repo-onboarding-skill](https://github.com/guanyuxxxx/repo-onboarding-skill) | `studio` | Esaminata la procedura di orientamento in un repository, nessun materiale incorporato | [skill](https://github.com/guanyuxxxx/repo-onboarding-skill) |

## Materiale incorporato

| Repository | Classe | Uso in Daodan | Riferimento |
| --- | --- | --- | --- |
| [acaprino/imago](https://github.com/acaprino/imago) | `intake` | Icona di Daodan distribuita con il sito | [sito](../../site/README.md) |
| [acaprino/suite-ci](https://github.com/acaprino/suite-ci) | `intake` | Modelli condivisi degli script di build e rilascio | [script](../../.github/scripts/release.mjs) |
| [AnujanKopu/wsm-browser-agent](https://github.com/AnujanKopu/wsm-browser-agent) | `intake` | Nel benchmark FlowState distingue stati diversi alla stessa URL | [flowstate_identity.py](../../benchmarks/ui-vision/flowstate_identity.py) |
| [betterleaks/betterleaks](https://github.com/betterleaks/betterleaks) | `intake` | Regole TOML e componenti selezionati per il filtro dei segreti | [regole](../../daodan/secrets/README.md) |
| [bridgecrewio/checkov](https://github.com/bridgecrewio/checkov) | `intake` | Logo ufficiale della voce Checkov | [fonti](../../daodan/data/REGISTRY-NOTICES.md) |
| [cisagov/kev-data](https://github.com/cisagov/kev-data) | `intake` | Elenco delle vulnerabilità già sfruttate | [fonti](../../daodan/security/NOTICE.txt) |
| [cncf/landscape](https://github.com/cncf/landscape) | `intake` | Nomi, categorie e siti dei progetti cloud nel registro dei servizi | [fonti](../../daodan/data/REGISTRY-NOTICES.md) |
| [darkroomengineering/lenis](https://github.com/darkroomengineering/lenis) | `intake` | Scorrimento delle pagine del sito con la libreria inclusa | [licenza](../../site/vendor/LICENSE-lenis.txt) |
| [dokku/dokku](https://github.com/dokku/dokku) | `intake` | Logo ufficiale della voce Dokku | [fonti](../../daodan/data/REGISTRY-NOTICES.md) |
| [endoflife-date/endoflife.date](https://github.com/endoflife-date/endoflife.date) | `intake` | Date di rilascio e fine supporto | [fonti](../../daodan/security/NOTICE.txt) |
| [expo/logos](https://github.com/expo/logos) | `intake` | Logo ufficiale della voce Expo | [fonti](../../daodan/data/REGISTRY-NOTICES.md) |
| [fontsource/font-files](https://github.com/fontsource/font-files) | `intake` | Font IBM Plex Mono e Instrument Serif forniti tramite Fontsource | [sito](../../site/README.md) |
| [github-linguist/linguist](https://github.com/github-linguist/linguist) | `intake` | Dati di riconoscimento dei linguaggi | [fonti](../../daodan/data/REGISTRY-NOTICES.md) |
| [github/advisory-database](https://github.com/github/advisory-database) | `intake` | Avvisi di vulnerabilità normalizzati per il catalogo locale | [fonti](../../daodan/security/NOTICE.txt) |
| [gitleaks/gitleaks](https://github.com/gitleaks/gitleaks) | `intake` | Regole confrontate e deduplicate con Betterleaks | [regole](../../daodan/secrets/README.md) |
| [google/osv-scalibr](https://github.com/google/osv-scalibr) | `intake` | Origine di regole per riconoscere credenziali | [fonti](../../daodan/data/REGISTRY-NOTICES.md) |
| [IBM/plex](https://github.com/IBM/plex) | `intake` | Font Plex Sans e Mono distribuiti con il sito | [licenza](../../site/fonts/LICENSE-ibm-plex-mono.txt) |
| [Instrument/instrument-serif](https://github.com/Instrument/instrument-serif) | `intake` | Font corsivo distribuito con il sito | [licenza](../../site/fonts/LICENSE-instrument-serif.txt) |
| [mongodb/kingfisher](https://github.com/mongodb/kingfisher) | `intake` | Regole YAML native e Veles per identificare credenziali | [regole](../../daodan/secrets/README.md) |
| [ossf/malicious-packages](https://github.com/ossf/malicious-packages) | `intake` | Segnalazioni di pacchetti malevoli | [fonti](../../daodan/security/NOTICE.txt) |
| [praetorian-inc/noseyparker](https://github.com/praetorian-inc/noseyparker) | `intake` | Origine di parte delle regole incluse tramite Titus | [fonti](../../daodan/data/REGISTRY-NOTICES.md) |
| [praetorian-inc/titus](https://github.com/praetorian-inc/titus) | `intake` | Regole di riconoscimento dei segreti adattate dal modulo Go | [regole](../../daodan/secrets/README.md) |
| [pypa/advisory-database](https://github.com/pypa/advisory-database) | `intake` | Avvisi sui pacchetti Python nel catalogo di sicurezza | [fonti](../../daodan/security/NOTICE.txt) |
| [Runeicons/runeicons](https://github.com/Runeicons/runeicons) | `intake` | Siti e simboli dei marchi per integrare il registro | [fonti](../../daodan/data/REGISTRY-NOTICES.md) |
| [RustSec/advisory-db](https://github.com/RustSec/advisory-db) | `intake` | Avvisi sui crate Rust nel catalogo di sicurezza | [fonti](../../daodan/security/NOTICE.txt) |
| [scip-code/scip](https://github.com/scip-code/scip) | `intake` | Schema Protobuf per scambiare simboli, relazioni e occorrenze con gli indicizzatori | [scip_pb2.py](../../daodan/core/scip_pb2.py) |
| [secretlint/secretlint](https://github.com/secretlint/secretlint) | `intake` | Port delle regole TypeScript e termine di confronto storico del filtro | [regole](../../daodan/secrets/README.md) |
| [shader-effects-inc/shaders](https://github.com/shader-effects-inc/shaders) | `intake` | Effetti WebGPU nella pagina retro del sito | [sito](../../site/README.md) |
| [simple-icons/simple-icons](https://github.com/simple-icons/simple-icons) | `intake` | Simboli SVG e colori dei marchi nel registro | [fonti](../../daodan/data/REGISTRY-NOTICES.md) |
| [sourcegraph/scip-dotnet](https://github.com/sourcegraph/scip-dotnet) | `intake` | Sorgente del fork usato per C# e riferimento per le correzioni a monte | [registro](../../docs/upstream-gaps.md) |
| [specfy/stack-analyser](https://github.com/specfy/stack-analyser) | `intake` | Base MIT di Stack Analyzer, regole di riconoscimento e dati sui servizi | [fonti](../../daodan/data/REGISTRY-NOTICES.md) |
| [twentyhq/twenty](https://github.com/twentyhq/twenty) | `intake` | Logo ufficiale della voce Twenty CRM | [fonti](../../daodan/data/REGISTRY-NOTICES.md) |

## Idee adottate

| Repository | Classe | Uso in Daodan | Riferimento |
| --- | --- | --- | --- |
| [Aider-AI/aider](https://github.com/Aider-AI/aider) | `idea` | Spunto per ordinare il contesto in base ai collegamenti del grafo con PageRank | [ricerca](../../docs/research/context-graph-literature.md) |
| [alumnium-hq/alumnium](https://github.com/alumnium-hq/alumnium) | `idea` | Nel benchmark UI si distingue l’obiettivo dal singolo gesto | [UI](../../docs/plans/esplorazione-ui-guidata-dall-ai/intake.md) |
| [angular/angular](https://github.com/angular/angular) | `idea` | Guida tecnica per distinguere target di test, builder e server di sviluppo | [node.py](../../daodan/core/preparation/node.py) |
| [bytedance/UI-TARS-desktop](https://github.com/bytedance/UI-TARS-desktop) | `idea` | Nel benchmark si alternano controlli nativi e immagini durante la stessa esplorazione | [UI](../../docs/plans/esplorazione-ui-guidata-dall-ai/intake.md) |
| [django/django](https://github.com/django/django) | `idea` | Guida tecnica per distinguere impostazioni, permessi e database di test | [python.py](../../daodan/core/preparation/python.py) |
| [nvm-sh/nvm](https://github.com/nvm-sh/nvm) | `idea` | Riferimento per interpretare alias di versione nei file .nvmrc | [node.py](../../daodan/core/preparation/node.py) |
| [trycua/cua](https://github.com/trycua/cua) | `idea` | Studio del legame tra controllo, struttura della finestra e schermata, driver da valutare | [UI](../../docs/plans/esplorazione-ui-guidata-dall-ai/intake.md) |

## Strumenti e librerie

| Repository | Classe | Uso in Daodan | Riferimento |
| --- | --- | --- | --- |
| [acaprino/scip-dotnet](https://github.com/acaprino/scip-dotnet) | `using` | Fork fissato per indicizzare progetti C# con MSBuild | [csharp.py](../../daodan/core/indexers/csharp.py) |
| [acaprino/sigrid](https://github.com/acaprino/sigrid) | `using` | Componenti condivisi della suite usati nell’app desktop | [desktop](../../apps/desktop/src-tauri/Cargo.toml) |
| [actions/languageservices](https://github.com/actions/languageservices) | `using` | Valutazione delle condizioni dei passi Linux tramite @actions/expressions | [renovate.py](../../daodan/core/premap/renovate.py) |
| [actions/toolkit](https://github.com/actions/toolkit) | `using` | Integrazione con GitHub Actions `@actions/core`, `@actions/exec`, `@actions/http-client` e altri 1 | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [adoptium/temurin17-binaries](https://github.com/adoptium/temurin17-binaries) | `using` | JDK precompilato per gli strumenti Java | [base.py](../../daodan/core/preparation/base.py) |
| [ai/nanoid](https://github.com/ai/nanoid) | `using` | Generazione degli identificatori `nanoid` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [angular/angular-cli](https://github.com/angular/angular-cli) | `using` | Lettura dei progetti e dei target definiti nel workspace Angular | [angular-cli](../../docs/reference/build-tools/angular-cli.md) |
| [apache/ant](https://github.com/apache/ant) | `using` | Modello dei target e dei riferimenti di Ant | [ant](../../docs/reference/build-tools/ant.md) |
| [apache/maven](https://github.com/apache/maven) | `using` | Risoluzione di moduli e build JVM dai POM | [maven](../../docs/reference/build-tools/maven.md) |
| [asm/asm](https://gitlab.ow2.org/asm/asm) | `using` | Riscrittura del bytecode per tracciare chiamate JVM | [jvm.py](../../daodan/core/dynamic/jvm.py) |
| [astral-sh/uv](https://github.com/astral-sh/uv) | `using` | Gestione degli ambienti e delle dipendenze Python | [uv](../../docs/reference/build-tools/uv.md) |
| [babel/babel](https://github.com/babel/babel) | `using` | Strumentazione delle chiamate JavaScript durante i test | [javascript_record.js](../../daodan/core/dynamic/javascript_record.js) |
| [bazelbuild/bazel](https://github.com/bazelbuild/bazel) | `using` | Individuazione di target e dipendenze Bazel | [bazel](../../docs/reference/build-tools/bazel.md) |
| [casey/just](https://github.com/casey/just) | `using` | Ricette dichiarate nei justfile | [just](../../docs/reference/build-tools/just.md) |
| [clojure/brew-install](https://github.com/clojure/brew-install) | `using` | Distribuzione degli strumenti CLI per i progetti Clojure | [clojure-cli](../../docs/reference/build-tools/clojure-cli.md) |
| [compose-spec/compose-go](https://github.com/compose-spec/compose-go) | `using` | Modello dei servizi Compose e dei loro contesti di build | [dockerfile_stages.go](../../daodan/core/premap/dockerfile_stages.go) |
| [conan-io/conan](https://github.com/conan-io/conan) | `using` | Trattamento dei pacchetti C e C++ dichiarati con Conan | [conan](../../docs/reference/build-tools/conan.md) |
| [distribution/reference](https://github.com/distribution/reference) | `using` | Interpretazione dei nomi e dei riferimenti alle immagini | [dockerfile_stages.go](../../daodan/core/premap/dockerfile_stages.go) |
| [docker/buildx](https://github.com/docker/buildx) | `using` | Interpretazione dei parametri di build nei comandi CI | [dockerfile_stages.go](../../daodan/core/premap/dockerfile_stages.go) |
| [docker/cli](https://github.com/docker/cli) | `using` | Lettura dei comandi Docker nei piani di build | [dockerfile_stages.go](../../daodan/core/premap/dockerfile_stages.go) |
| [docker/compose](https://github.com/docker/compose) | `using` | Risoluzione di servizi, configurazioni e dipendenze Compose | [docker-compose](../../docs/reference/build-tools/docker-compose.md) |
| [dotnet/msbuild](https://github.com/dotnet/msbuild) | `using` | Valutazione delle proprietà e dei riferimenti di progetto | [dotnet](../../docs/reference/build-tools/dotnet.md) |
| [dotnet/sdk](https://github.com/dotnet/sdk) | `using` | Preparazione e test dei progetti .NET | [dotnet](../../docs/reference/build-tools/dotnet.md) |
| [eemeli/yaml](https://github.com/eemeli/yaml) | `using` | Lettura YAML `yaml` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [eslint/csstree](https://github.com/eslint/csstree) | `using` | Albero sintattico dei fogli di stile `@eslint/css-tree` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | `using` | Server locale facoltativo per l’interpretazione della UI | [ui_runtime.py](../../daodan/core/ui_runtime.py) |
| [git/git](https://github.com/git/git) | `using` | Recupero di dipendenze VCS nel container | [python.py](../../daodan/core/preparation/python.py) |
| [GNOME/at-spi2-core](https://gitlab.gnome.org/GNOME/at-spi2-core) | `using` | Lettura dei controlli accessibili delle applicazioni desktop | [window_reader.py](../../daodan/core/dynamic/window_reader.py) |
| [GNOME/pygobject](https://gitlab.gnome.org/GNOME/pygobject) | `using` | Accesso Python alle interfacce native del desktop | [window_reader.py](../../daodan/core/dynamic/window_reader.py) |
| [GNU/autoconf](https://git.savannah.gnu.org/cgit/autoconf.git) | `using` | Preparazione di progetti basati su configure | [autotools](../../docs/reference/build-tools/autotools.md) |
| [GNU/automake](https://git.savannah.gnu.org/cgit/automake.git) | `using` | Preparazione dei Makefile generati con Automake | [autotools](../../docs/reference/build-tools/autotools.md) |
| [GNU/libtool](https://git.savannah.gnu.org/cgit/libtool.git) | `using` | Gestione delle librerie native con GNU Libtool | [autotools](../../docs/reference/build-tools/autotools.md) |
| [GNU/make](https://git.savannah.gnu.org/cgit/make.git) | `using` | Lettura dei target e delle dipendenze dei Makefile | [make](../../docs/reference/build-tools/make.md) |
| [go-task/task](https://github.com/go-task/task) | `using` | Lettura delle attività dichiarate nei Taskfile | [task](../../docs/reference/build-tools/task.md) |
| [golang/go](https://github.com/golang/go) | `using` | Moduli, pacchetti, compilazione e test Go | [go](../../docs/reference/build-tools/go.md) |
| [google/re2](https://github.com/google/re2) | `using` | Valutazione delle espressioni regolari per i segreti `google-re2` | [motore](../../uv.lock) |
| [GoogleContainerTools/skaffold](https://github.com/GoogleContainerTools/skaffold) | `using` | Profili e configurazione del progetto Kubernetes | [skaffold](../../docs/reference/build-tools/skaffold.md) |
| [gradle/gradle](https://github.com/gradle/gradle) | `using` | Importazione del modello dei progetti JVM e dei loro test | [gradle](../../docs/reference/build-tools/gradle.md) |
| [haproxy/haproxy](https://github.com/haproxy/haproxy) | `using` | Isola il proxy di osservazione e instrada le richieste del browser | [zap.py](../../daodan/core/dynamic/zap.py) |
| [hashicorp/terraform-cdk](https://github.com/hashicorp/terraform-cdk) | `using` | Lettura HCL `@cdktf/hcl2json` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [helm/helm](https://github.com/helm/helm) | `using` | Interpretazione dei chart e delle risorse di distribuzione | [helm](../../docs/reference/build-tools/helm.md) |
| [jaraco/keyring](https://github.com/jaraco/keyring) | `using` | Accesso all’archivio credenziali del sistema `keyring` | [motore](../../uv.lock) |
| [jbevain/cecil](https://github.com/jbevain/cecil) | `using` | Strumentazione delle chiamate negli assembly .NET | [dotnet.py](../../daodan/core/dynamic/dotnet.py) |
| [jdx/mise](https://github.com/jdx/mise) | `using` | Riconoscimento di strumenti e attività dichiarati in mise | [mise](../../docs/reference/build-tools/mise.md) |
| [jestjs/jest](https://github.com/jestjs/jest) | `using` | Riconoscimento dei comandi Jest dichiarati nei pacchetti | [npm_tests.py](../../daodan/core/premap/npm_tests.py) |
| [JetBrains/kotlin](https://github.com/JetBrains/kotlin) | `using` | Compilatore per risolvere simboli e tipi Kotlin | [kotlin.py](../../daodan/core/indexers/kotlin.py) |
| [jslicense/spdx-expression-parse.js](https://github.com/jslicense/spdx-expression-parse.js) | `using` | Analisi delle espressioni di licenza SPDX `spdx-expression-parse` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [kieler/elkjs](https://github.com/kieler/elkjs) | `using` | Disposizione dei nodi del grafo `elkjs` | [viewer](../../viewer/package-lock.json) |
| [Kitware/CMake](https://github.com/Kitware/CMake) | `using` | Modello di target, sorgenti e dipendenze C e C++ | [cmake](../../docs/reference/build-tools/cmake.md) |
| [kubernetes-sigs/kustomize](https://github.com/kubernetes-sigs/kustomize) | `using` | Ricostruzione delle risorse Kubernetes per configurazione | [kustomize](../../docs/reference/build-tools/kustomize.md) |
| [lddubeau/saxes](https://github.com/lddubeau/saxes) | `using` | Lettura XML `saxes` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [leandrocp/lumis](https://github.com/leandrocp/lumis) | `using` | Grammatiche dei linguaggi in WebAssembly `@lumis-sh/wasm-csharp`, `@lumis-sh/wasm-dart`, `@lumis-sh/wasm-elixir` e altri 13 | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [lerna/lerna](https://github.com/lerna/lerna) | `using` | Individuazione e collegamento dei pacchetti nei monorepo | [lerna](../../docs/reference/build-tools/lerna.md) |
| [less/less.js](https://github.com/less/less.js) | `using` | Analisi dei file Less `less` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [lezer/python](https://code.haverbeke.berlin/lezer/python) | `using` | Parser Python `@lezer/python` | [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [llvm/llvm-project](https://github.com/llvm/llvm-project) | `using` | Strumenti Clang per analizzare le unità di compilazione | [clang.py](../../daodan/core/indexers/clang.py) |
| [lukeed/kleur](https://github.com/lukeed/kleur) | `using` | Colori della console `kleur` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [mesonbuild/meson](https://github.com/mesonbuild/meson) | `using` | Introspezione dei progetti e dei target nativi | [meson](../../docs/reference/build-tools/meson.md) |
| [microsoft/playwright](https://github.com/microsoft/playwright) | `using` | Controlla il browser durante l’esplorazione, raccoglie schermate e interazioni · Controllo dei server già avviati dai test | [UI](../../docs/plans/esplorazione-ui-guidata-dall-ai/intake.md) · [guida](../../daodan/core/preparation/node.py) |
| [Microsoft/pyright](https://github.com/Microsoft/pyright) | `using` | Risoluzione dei tipi e dei simboli Python | [python.py](../../daodan/core/indexers/python.py) |
| [microsoft/TypeScript](https://github.com/microsoft/TypeScript) | `using` | Risoluzione dei progetti TypeScript e dei riferimenti tra configurazioni | [tsc](../../docs/reference/build-tools/tsc.md) |
| [microsoft/vcpkg](https://github.com/microsoft/vcpkg) | `using` | Port e dipendenze native richiamate dai progetti CMake | [vcpkg](../../docs/reference/build-tools/vcpkg.md) |
| [microsoft/vcpkg-tool](https://github.com/microsoft/vcpkg-tool) | `using` | Strumento per preparare i pacchetti vcpkg | [vcpkg](../../docs/reference/build-tools/vcpkg.md) |
| [microsoft/windows-rs](https://github.com/microsoft/windows-rs) | `using` | API di Windows `windows`, `windows-collections`, `windows-core` e altri 18 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [moby/buildkit](https://github.com/moby/buildkit) | `using` | Frontend Dockerfile per ricostruire stadi, argomenti e immagini | [dockerfile_stages.go](../../daodan/core/premap/dockerfile_stages.go) |
| [moby/patternmatcher](https://github.com/moby/patternmatcher) | `using` | Esclusioni dal contesto secondo .dockerignore | [dockerfile_stages.go](../../daodan/core/premap/dockerfile_stages.go) |
| [mochajs/mocha](https://github.com/mochajs/mocha) | `using` | Riconoscimento dei test Mocha dagli script npm | [npm_tests.py](../../daodan/core/premap/npm_tests.py) |
| [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) | `using` | Protocollo MCP del server `mcp`, `mcp-types` | [motore](../../uv.lock) |
| [motdotla/dotenv](https://github.com/motdotla/dotenv) | `using` | Lettura della configurazione di ambiente `dotenv` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [networkx/networkx](https://github.com/networkx/networkx) | `using` | Algoritmi sui grafi `networkx` | [motore](../../uv.lock) |
| [nexB/pip-requirements-parser](https://github.com/nexB/pip-requirements-parser) | `using` | Lettura dei file requirements `pip-requirements-parser` | [motore](../../uv.lock) |
| [ninja-build/ninja](https://github.com/ninja-build/ninja) | `using` | Backend di build dei progetti nativi | [meson.py](../../daodan/core/preparation/meson.py) |
| [nodejs/corepack](https://github.com/nodejs/corepack) | `using` | Selezione del gestore di pacchetti dichiarato dal progetto | [node.py](../../daodan/core/preparation/node.py) |
| [nodejs/node](https://github.com/nodejs/node) | `using` | Runtime dei progetti e degli strumenti Node | [node.py](../../daodan/core/preparation/node.py) |
| [npm/cli](https://github.com/npm/cli) | `using` | Dipendenze, workspace e comandi di avvio e test Node | [npm](../../docs/reference/build-tools/npm.md) |
| [npm/node-semver](https://github.com/npm/node-semver) | `using` | Scelta della versione Node che rispetta i vincoli engines | [node.py](../../daodan/core/preparation/node.py) |
| [npm/npm-package-arg](https://github.com/npm/npm-package-arg) | `using` | Interpretazione degli identificatori npm `npm-package-arg` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [nrwl/nx](https://github.com/nrwl/nx) | `using` | Modello di progetti e target del workspace | [nx](../../docs/reference/build-tools/nx.md) |
| [oven-sh/bun](https://github.com/oven-sh/bun) | `using` | Gestione dei progetti Bun e osservazione dei test JavaScript | [bun](../../docs/reference/build-tools/bun.md) |
| [owasp-noir/noir](https://github.com/owasp-noir/noir) | `using` | Ricerca delle rotte HTTP nel container | [noir.py](../../daodan/core/entry_points/noir.py) |
| [pnpm/pnpm](https://github.com/pnpm/pnpm) | `using` | Installazione delle dipendenze nei workspace pnpm | [pnpm](../../docs/reference/build-tools/pnpm.md) |
| [podhmo/python-node-semver](https://github.com/podhmo/python-node-semver) | `using` | Vincoli di versione npm `node-semver` | [motore](../../uv.lock) |
| [protocolbuffers/protobuf](https://github.com/protocolbuffers/protobuf) | `using` | Decodifica degli indici SCIP `protobuf` | [motore](../../uv.lock) |
| [pyca/cryptography](https://github.com/pyca/cryptography) | `using` | Primitive crittografiche `cryptography` | [motore](../../uv.lock) |
| [pypa/packaging](https://github.com/pypa/packaging) | `using` | Versioni e vincoli dei pacchetti Python `packaging` | [motore](../../uv.lock) |
| [pypa/pip](https://github.com/pypa/pip) | `using` | Lettura delle dipendenze e installazione dei pacchetti Python | [pip](../../docs/reference/build-tools/pip.md) |
| [pypa/setuptools](https://github.com/pypa/setuptools) | `using` | Lettura delle dichiarazioni di build dei pacchetti Python | [python_build.py](../../daodan/core/premap/python_build.py) |
| [pytest-dev/pytest](https://github.com/pytest-dev/pytest) | `using` | Esecuzione dei test Python dichiarati e verifica di Daodan | [python.py](../../daodan/core/dynamic/python.py) |
| [python-jsonschema/jsonschema](https://github.com/python-jsonschema/jsonschema) | `using` | Validazione dei contratti JSON `jsonschema` | [motore](../../uv.lock) |
| [python-poetry/poetry](https://github.com/python-poetry/poetry) | `using` | Gestione dei progetti Python con lockfile Poetry | [poetry](../../docs/reference/build-tools/poetry.md) |
| [python-poetry/poetry-core](https://github.com/python-poetry/poetry-core) | `using` | Lettura dei vincoli Poetry `poetry-core` | [motore](../../uv.lock) |
| [python/cpython](https://github.com/python/cpython) | `using` | Interprete per il motore e i progetti Python | [python.py](../../daodan/core/preparation/python.py) |
| [rcjsuen/dockerfile-ast](https://github.com/rcjsuen/dockerfile-ast) | `using` | Lettura della struttura dei Dockerfile `dockerfile-ast` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [react/react](https://github.com/react/react) | `using` | Componenti dell’interfaccia `react`, `react-compiler-runtime`, `react-dom` e altri 3 | [viewer](../../viewer/package-lock.json) |
| [renovatebot/renovate](https://github.com/renovatebot/renovate) | `using` | Estrazione locale dei vincoli di versione delle toolchain | [renovate.py](../../daodan/core/premap/renovate.py) |
| [rust-lang/cargo](https://github.com/rust-lang/cargo) | `using` | Metadata di workspace, pacchetti e target Rust | [cargo](../../docs/reference/build-tools/cargo.md) |
| [rust-lang/rust](https://github.com/rust-lang/rust) | `using` | Compilatore per preparare i progetti Rust | [rust.py](../../daodan/core/preparation/rust.py) |
| [rust-lang/rust-analyzer](https://github.com/rust-lang/rust-analyzer) | `using` | Indici SCIP per i workspace Rust | [rust.py](../../daodan/core/indexers/rust.py) |
| [sass/dart-sass](https://github.com/sass/dart-sass) | `using` | Analisi Sass e SCSS `sass`, `sass-parser` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [sbt/sbt](https://github.com/sbt/sbt) | `using` | Estrazione dei moduli e delle dipendenze Scala | [sbt](../../docs/reference/build-tools/sbt.md) |
| [scip-code/scip-go](https://github.com/scip-code/scip-go) | `using` | Indici di simboli e riferimenti per moduli Go | [go.py](../../daodan/core/indexers/go.py) |
| [scip-code/scip-java](https://github.com/scip-code/scip-java) | `using` | Indice Java generato durante la build Maven o Gradle | [java.py](../../daodan/core/indexers/java.py) |
| [sindresorhus/figures](https://github.com/sindresorhus/figures) | `using` | Simboli nella console `figures` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sourcegraph/scip-clang](https://github.com/sourcegraph/scip-clang) | `using` | Indice dei simboli C e C++ | [clang.py](../../daodan/core/indexers/clang.py) |
| [sourcegraph/scip-python](https://github.com/sourcegraph/scip-python) | `using` | Indici Python con definizioni e riferimenti | [python.py](../../daodan/core/indexers/python.py) |
| [sourcegraph/scip-typescript](https://github.com/sourcegraph/scip-typescript) | `using` | Indici JavaScript e TypeScript | [typescript.py](../../daodan/core/indexers/typescript.py) |
| [squirrelchat/smol-toml](https://github.com/squirrelchat/smol-toml) | `using` | Lettura TOML `smol-toml` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [stefankoegl/python-json-pointer](https://github.com/stefankoegl/python-json-pointer) | `using` | Risoluzione dei puntatori JSON `jsonpointer` | [motore](../../uv.lock) |
| [stylus/stylus](https://github.com/stylus/stylus) | `using` | Analisi degli stili Stylus `stylus` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [sveltejs/svelte](https://github.com/sveltejs/svelte) | `using` | Analisi dei componenti Svelte `svelte` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [tauri-apps/tauri](https://github.com/tauri-apps/tauri) | `using` | Interfaccia nativa e integrazione con il sistema `@tauri-apps/api`, `tauri`, `tauri-build` e altri 6 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) · [viewer](../../viewer/package-lock.json) |
| [tj/commander.js](https://github.com/tj/commander.js) | `using` | Argomenti della riga di comando `commander` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [tobymao/sqlglot](https://github.com/tobymao/sqlglot) | `using` | Analisi delle query SQL `sqlglot` | [motore](../../uv.lock) |
| [tox-dev/tox](https://github.com/tox-dev/tox) | `using` | Individuazione degli ambienti e dei comandi di test Python | [tox](../../docs/reference/build-tools/tox.md) |
| [tree-sitter/py-tree-sitter](https://github.com/tree-sitter/py-tree-sitter) | `using` | Alberi sintattici del sorgente `tree-sitter` | [motore](../../uv.lock) |
| [tree-sitter/tree-sitter](https://github.com/tree-sitter/tree-sitter) | `using` | Analisi sintattica tramite WebAssembly `web-tree-sitter` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [unjs/consola](https://github.com/unjs/consola) | `using` | Messaggi di log `consola` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [Valgrind](https://sourceware.org/git/?p=valgrind.git) | `using` | Registrazione delle chiamate native C, C++ e Rust con Callgrind | [callgrind.py](../../daodan/core/dynamic/callgrind.py) |
| [vercel/turborepo](https://github.com/vercel/turborepo) | `using` | Lettura delle attività e delle dipendenze tra pacchetti | [turborepo](../../docs/reference/build-tools/turborepo.md) |
| [vitest-dev/vitest](https://github.com/vitest-dev/vitest) | `using` | Individuazione degli script di test e test di Stack Analyzer | [npm_tests.py](../../daodan/core/premap/npm_tests.py) |
| [vuejs/core](https://github.com/vuejs/core) | `using` | Lettura dei blocchi stile Vue `@vue/compiler-core`, `@vue/compiler-dom`, `@vue/compiler-sfc` e altri 2 | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [web-infra-dev/midscene](https://github.com/web-infra-dev/midscene) | `using` | Il benchmark UI usa ComputerDevice per catture e clic sullo schermo privato | [UI](../../docs/plans/esplorazione-ui-guidata-dall-ai/intake.md) |
| [withastro/compiler](https://github.com/withastro/compiler) | `using` | Analisi dei componenti Astro `@astrojs/compiler` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [WojciechMula/pyahocorasick](https://github.com/WojciechMula/pyahocorasick) | `using` | Ricerca simultanea di sequenze di testo `pyahocorasick` | [motore](../../uv.lock) |
| [xberg-io/tree-sitter-language-pack](https://github.com/xberg-io/tree-sitter-language-pack) | `using` | Grammatiche dei linguaggi analizzati `tree-sitter-language-pack` | [motore](../../uv.lock) |
| [xorg/xserver](https://gitlab.freedesktop.org/xorg/xserver) | `using` | Display X11 virtuale Xvfb per i test e gli avvii grafici | [display.py](../../daodan/core/preparation/display.py) |
| [yaml/pyyaml](https://github.com/yaml/pyyaml) | `using` | Lettura delle configurazioni YAML `pyyaml` | [motore](../../uv.lock) |
| [yarnpkg/berry](https://github.com/yarnpkg/berry) | `using` | Gestione dei workspace Yarn moderni | [yarn](../../docs/reference/build-tools/yarn.md) |
| [yarnpkg/yarn](https://github.com/yarnpkg/yarn) | `using` | Gestione dei progetti Yarn Classic | [yarn](../../docs/reference/build-tools/yarn.md) |
| [zaproxy/zaproxy](https://github.com/zaproxy/zaproxy) | `using` | Analisi passiva nel percorso isolato, con cattura live disabilitata nel benchmark | [zap.py](../../daodan/core/dynamic/zap.py) |
| [ziglang/zig](https://codeberg.org/ziglang/zig) | `using` | Modellazione delle fasi di build e test Zig | [zig](../../docs/reference/build-tools/zig.md) |

## Sviluppo e CI

| Repository | Classe | Uso in Daodan | Riferimento |
| --- | --- | --- | --- |
| [actions/cache](https://github.com/actions/cache) | `dev` | Riutilizzo dei file tra job | [release-desktop.yml](../../.github/workflows/release-desktop.yml) |
| [actions/checkout](https://github.com/actions/checkout) | `dev` | Copia dei sorgenti nei job | [libraries.yml](../../.github/workflows/libraries.yml) |
| [actions/download-artifact](https://github.com/actions/download-artifact) | `dev` | Raccolta dei risultati degli shard | [modal.yml](../../.github/workflows/modal.yml) |
| [actions/setup-node](https://github.com/actions/setup-node) | `dev` | Configurazione di Node nei job | [release-desktop.yml](../../.github/workflows/release-desktop.yml) |
| [actions/setup-python](https://github.com/actions/setup-python) | `dev` | Configurazione di Python nei job | [modal.yml](../../.github/workflows/modal.yml) |
| [actions/upload-artifact](https://github.com/actions/upload-artifact) | `dev` | Pubblicazione degli artefatti dei job | [modal.yml](../../.github/workflows/modal.yml) |
| [bodinsamuel/eslint-config](https://github.com/bodinsamuel/eslint-config) | `dev` | Pacchetto `@h1fra/eslint-config` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [DefinitelyTyped/DefinitelyTyped](https://github.com/DefinitelyTyped/DefinitelyTyped) | `dev` | Pacchetti `@types/chai`, `@types/d3-array`, `@types/d3-color` e altri 22 | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [evanw/esbuild](https://github.com/evanw/esbuild) | `dev` | Pacchetti `@esbuild/aix-ppc64`, `@esbuild/android-arm`, `@esbuild/android-arm64` e altri 24 | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [modal-labs/modal-client](https://github.com/modal-labs/modal-client) | `dev` | Client del runner remoto opzionale `modal` | [test e distribuzione](../../benchmarks/) |
| [privatenumber/tsx](https://github.com/privatenumber/tsx) | `dev` | Pacchetto `tsx` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [pypa/hatch](https://github.com/pypa/hatch) | `dev` | Creazione dei pacchetti Python `hatchling` | [test e distribuzione](../../pyproject.toml) |
| [python-pillow/Pillow](https://github.com/python-pillow/Pillow) | `dev` | Elaborazione delle schermate di prova `Pillow` | [test e distribuzione](../../benchmarks/) |
| [serde-rs/json](https://github.com/serde-rs/json) | `dev` | Pacchetto `serde_json` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [Stebalien/tempfile](https://github.com/Stebalien/tempfile) | `dev` | Pacchetto `tempfile` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [Swatinem/rust-cache](https://github.com/Swatinem/rust-cache) | `dev` | Cache delle compilazioni Rust | [release-desktop.yml](../../.github/workflows/release-desktop.yml) |
| [vitejs/vite](https://github.com/vitejs/vite) | `dev` | Build del viewer `vite` | [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |

## Progetti studiati

| Repository | Classe | Uso in Daodan | Riferimento |
| --- | --- | --- | --- |
| [acaprino/stack-analyzer-daodan](https://github.com/acaprino/stack-analyzer-daodan) | `studio` | Riferimento storico del riconoscitore nella prova sulle fonti delle dipendenze | [prova](../../benchmarks/box-context/dependency-sources/README.md) |
| [aferr/secverilog](https://github.com/aferr/secverilog) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [AlmaLinux/osv-database](https://github.com/AlmaLinux/osv-database) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [anchore/syft](https://github.com/anchore/syft) | `studio` `catalogo` | Confronto degli inventari di componenti software · Sito della voce `syft` nel registro dei servizi | [fonte](../../docs/research/stack-project-model-tools.md) · [registro](../../daodan/data/service-registry.json) |
| [APIs-guru/openapi-directory](https://github.com/APIs-guru/openapi-directory) | `studio` | Valutato come sorgente di indirizzi dei servizi da OpenAPI | [fonte](../../docs/research/stack-service-catalogs.md) |
| [appium/appium-mcp](https://github.com/appium/appium-mcp) | `studio` | Valutato come strumento MCP per osservare o controllare le interfacce | [fonte](../../docs/plans/esplorazione-ui-guidata-dall-ai.md) |
| [aquasecurity/trivy](https://github.com/aquasecurity/trivy) | `studio` | Confrontata l’attribuzione delle dipendenze ai manifesti | [ricerca](../../docs/research/stack-project-model-tools.md) |
| [aws/aws-bedrock-token-generator-python](https://github.com/aws/aws-bedrock-token-generator-python) | `studio` | Riferimento per distinguere i formati delle credenziali nel benchmark | [formati](../../benchmarks/secret-detection/README.md) |
| [bitcoin/bips](https://github.com/bitcoin/bips) | `studio` | Specifiche per riconoscere e proteggere le frasi mnemoniche | [fonte](../../daodan/secrets/README.md) |
| [bitnami/vulndb](https://github.com/bitnami/vulndb) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [bndr/pipreqs](https://github.com/bndr/pipreqs) | `studio` | Valutata la ricostruzione delle dipendenze dagli import Python | [fonte](../../docs/research/stack-project-model-tools.md) |
| [BolaRay-d/BolaRay](https://github.com/BolaRay-d/BolaRay) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [boyter/scc](https://github.com/boyter/scc) | `studio` | Valutato per classificare e contare i file sorgente | [fonte](../../docs/research/stack-project-model-tools.md) |
| [briandfoy/cpan-security-advisory](https://github.com/briandfoy/cpan-security-advisory) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [btraceio/btrace](https://github.com/btraceio/btrace) | `studio` | Valutata l’osservazione delle chiamate e del punto di invocazione | [jvm.py](../../daodan/core/dynamic/jvm.py) |
| [build-server-protocol/build-server-protocol](https://github.com/build-server-protocol/build-server-protocol) | `studio` | Studiato il modello di target e dipendenze delle build | [ricerca](../../docs/research/stack-project-model-tools.md) |
| [bytemanproject/byteman](https://github.com/bytemanproject/byteman) | `studio` | Studiata la copertura del tracciamento con regole JVM | [jvm.py](../../daodan/core/dynamic/jvm.py) |
| [canonical/ubuntu-security-notices](https://github.com/canonical/ubuntu-security-notices) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [cd-public/Isadora](https://github.com/cd-public/Isadora) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [cd-public/Isadora_soc](https://github.com/cd-public/Isadora_soc) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [ChicagoHAI/self-recognition](https://github.com/ChicagoHAI/self-recognition) | `studio` | Studio della scelta del modello e della stima di affidabilità | [fonte](../../docs/research/review-model-tiering.md) |
| [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) | `studio` | Valutato come strumento MCP per osservare o controllare le interfacce | [fonte](../../docs/plans/esplorazione-ui-guidata-dall-ai.md) |
| [cielverse/llm-vuln-agent-reasoning-eval](https://github.com/cielverse/llm-vuln-agent-reasoning-eval) | `studio` | Studio della selezione dei modelli per revisioni di sicurezza | [fonte](../../docs/research/review-model-routing.md) |
| [cisagov/vulnrichment](https://github.com/cisagov/vulnrichment) | `studio` | Valutato l’arricchimento dei record CVE | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [ComputerUseAgent/AutoCua](https://github.com/ComputerUseAgent/AutoCua) | `studio` | Confronto di strumenti per pilotare un’interfaccia da un obiettivo | [fonte](../../docs/research/prompt-ui-tools.md) |
| [comsec-group/cellift-meta](https://github.com/comsec-group/cellift-meta) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [coverlet-coverage/coverlet](https://github.com/coverlet-coverage/coverlet) | `studio` | Confrontata la strumentazione degli assembly per misurare la copertura | [dotnet.py](../../daodan/core/dynamic/dotnet.py) |
| [CursorTouch/Windows-MCP](https://github.com/CursorTouch/Windows-MCP) | `studio` | Valutato come strumento MCP per osservare o controllare le interfacce | [fonte](../../docs/plans/esplorazione-ui-guidata-dall-ai.md) |
| [CVEProject/cvelistV5](https://github.com/CVEProject/cvelistV5) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [cycloidio/inframap](https://github.com/cycloidio/inframap) | `studio` | Confronto della mappatura dei servizi da infrastruttura dichiarata | [fonte](../../docs/research/stack-service-catalogs.md) |
| [DataDog/dd-trace-dotnet](https://github.com/DataDog/dd-trace-dotnet) | `studio` | Verificati i limiti delle tracce su metodi selezionati | [dotnet.py](../../daodan/core/dynamic/dotnet.py) |
| [dotnet/diagnostics](https://github.com/dotnet/diagnostics) | `studio` | Confrontato il campionamento delle chiamate con dotnet-trace | [dotnet.py](../../daodan/core/dynamic/dotnet.py) |
| [dsam99/QueRE](https://github.com/dsam99/QueRE) | `studio` | Studio della scelta del modello e della stima di affidabilità | [fonte](../../docs/research/review-model-tiering.md) |
| [elastic/apm-agent-java](https://github.com/elastic/apm-agent-java) | `studio` | Confrontata la granularità delle tracce JVM | [jvm.py](../../daodan/core/dynamic/jvm.py) |
| [enthec/webappanalyzer](https://github.com/enthec/webappanalyzer) | `studio` | Confronto degli strumenti per ricostruire stack e dipendenze | [fonte](../../docs/research/stack-project-model-tools.md) |
| [FoundryHQ-AI/swe-prbench](https://github.com/FoundryHQ-AI/swe-prbench) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [fpgmaas/deptry](https://github.com/fpgmaas/deptry) | `studio` | Confrontata l’inferenza dei pacchetti Python dagli import | [ricerca](../../docs/research/stack-project-model-tools.md) |
| [FriendsOfPHP/security-advisories](https://github.com/FriendsOfPHP/security-advisories) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [FSoft-AI4Code/RepoHyper](https://github.com/FSoft-AI4Code/RepoHyper) | `studio` | Studio del recupero di contesto da grafi del repository | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [giancarloerra/socraticode](https://github.com/giancarloerra/socraticode) | `studio` | Confronto di ricerca nel codice, indicizzazione e recupero del contesto | [fonte](../../docs/research/context-code-intelligence-tools.md) |
| [gitlab-org/advisories-community](https://gitlab.com/gitlab-org/advisories-community) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [gitlab-org/security-products/gemnasium-db](https://gitlab.com/gitlab-org/security-products/gemnasium-db) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [glowroot/glowroot](https://github.com/glowroot/glowroot) | `studio` | Valutato il perimetro di osservazione delle chiamate Java | [jvm.py](../../daodan/core/dynamic/jvm.py) |
| [GNOME/pyatspi2](https://gitlab.gnome.org/GNOME/pyatspi2) | `studio` | Valutata l’API Python di accessibilità desktop | [window_reader.py](../../daodan/core/dynamic/window_reader.py) |
| [go-enry/go-enry](https://github.com/go-enry/go-enry) | `studio` | Valutato per riconoscere linguaggi e file generati | [fonte](../../docs/research/stack-project-model-tools.md) |
| [golang/vulndb](https://github.com/golang/vulndb) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [google/magika](https://github.com/google/magika) | `studio` | Valutato per il riconoscimento del formato dei file | [fonte](../../docs/research/stack-project-model-tools.md) |
| [google/oss-fuzz-vulns](https://github.com/google/oss-fuzz-vulns) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [google/osv.dev](https://github.com/google/osv.dev) | `studio` | Valutati schema OSV e licenze delle fonti aggregate | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [gousiosg/java-callgraph](https://github.com/gousiosg/java-callgraph) | `studio` | Confrontati i dati sul chiamante prodotti da javacg-dynamic | [jvm.py](../../daodan/core/dynamic/jvm.py) |
| [Graphify-Labs/graphify](https://github.com/Graphify-Labs/graphify) | `studio` | Confronto di ricerca nel codice, indicizzazione e recupero del contesto | [fonte](../../docs/research/context-code-intelligence-tools.md) |
| [haskell/security-advisories](https://github.com/haskell/security-advisories) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [haydenschmitty/floorplan](https://github.com/haydenschmitty/floorplan) | `studio` | Confronto di ricerca nel codice, indicizzazione e recupero del contesto | [fonte](../../docs/research/context-code-intelligence-tools.md) |
| [Homebrew/advisory-database](https://github.com/Homebrew/advisory-database) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [iotaledger/iota](https://github.com/iotaledger/iota) | `studio` | Riferimento per distinguere i formati delle credenziali nel benchmark | [formati](../../benchmarks/secret-detection/README.md) |
| [iris-sast/iris](https://github.com/iris-sast/iris) | `studio` | Studio della combinazione di analisi statica e modelli per seguire i flussi | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [jordansissel/xdotool](https://github.com/jordansissel/xdotool) | `studio` | Valutato il controllo per coordinate delle finestre | [window_reader.py](../../daodan/core/dynamic/window_reader.py) |
| [JuliaLang/SecurityAdvisories.jl](https://github.com/JuliaLang/SecurityAdvisories.jl) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [Kiarahmani/CLOTHO](https://github.com/Kiarahmani/CLOTHO) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [lilicoding/soot-infoflow-android-iccta](https://github.com/lilicoding/soot-infoflow-android-iccta) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [LongFuncEval/toolJSONprocessing](https://github.com/LongFuncEval/toolJSONprocessing) | `studio` | Studio della scelta del modello e della stima di affidabilità | [fonte](../../docs/research/review-model-tiering.md) |
| [M3SOulu/EMSE2025SAR-Benchmarks](https://github.com/M3SOulu/EMSE2025SAR-Benchmarks) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [M3SOulu/EMSE2025SAR-Replication](https://github.com/M3SOulu/EMSE2025SAR-Replication) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [M3SOulu/EMSE2025SAR-Tools](https://github.com/M3SOulu/EMSE2025SAR-Tools) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [McSCert/Reach-Coreach](https://github.com/McSCert/Reach-Coreach) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [McSCert/Signature](https://github.com/McSCert/Signature) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [microsoft/AzureLinuxVulnerabilityData](https://github.com/microsoft/AzureLinuxVulnerabilityData) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [microsoft/build-server-for-gradle](https://github.com/microsoft/build-server-for-gradle) | `studio` | Confronto dei target di build Gradle tramite BSP | [fonte](../../docs/research/stack-project-model-tools.md) |
| [microsoft/CLRInstrumentationEngine](https://github.com/microsoft/CLRInstrumentationEngine) | `studio` | Valutati i dati offerti dal profiler CLR | [dotnet.py](../../daodan/core/dynamic/dotnet.py) |
| [microsoft/component-detection](https://github.com/microsoft/component-detection) | `studio` | Confronto degli strumenti per ricostruire stack e dipendenze | [fonte](../../docs/research/stack-project-model-tools.md) |
| [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) | `studio` | Valutato come strumento MCP per osservare o controllare le interfacce | [fonte](../../docs/plans/esplorazione-ui-guidata-dall-ai.md) |
| [mitchellh/libxev](https://github.com/mitchellh/libxev) | `studio` | Esempio di fasi di build Zig | [fonte](../../benchmarks/tool-coverage/zig-build-steps.md) |
| [mobile-next/mobile-mcp](https://github.com/mobile-next/mobile-mcp) | `studio` | Valutato come strumento MCP per osservare o controllare le interfacce | [fonte](../../docs/plans/esplorazione-ui-guidata-dall-ai.md) |
| [modelscope/modelscope-agent](https://github.com/modelscope/modelscope-agent) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [ocaml/security-advisories](https://github.com/ocaml/security-advisories) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [open-telemetry/opentelemetry-dotnet-instrumentation](https://github.com/open-telemetry/opentelemetry-dotnet-instrumentation) | `studio` | Studiata la copertura delle chiamate .NET | [dotnet.py](../../daodan/core/dynamic/dotnet.py) |
| [open-telemetry/opentelemetry-java-instrumentation](https://github.com/open-telemetry/opentelemetry-java-instrumentation) | `studio` | Confrontata la copertura delle chiamate nelle tracce Java | [jvm.py](../../daodan/core/dynamic/jvm.py) |
| [OpenAdaptAI/OpenAdapt](https://github.com/OpenAdaptAI/OpenAdapt) | `studio` | Confronto di strumenti per pilotare un’interfaccia da un obiettivo | [fonte](../../docs/research/prompt-ui-tools.md) |
| [oss-review-toolkit/ort](https://github.com/oss-review-toolkit/ort) | `studio` | Confronto degli strumenti per ricostruire stack e dipendenze | [fonte](../../docs/research/stack-project-model-tools.md) |
| [ozyyshr/RepoGraph](https://github.com/ozyyshr/RepoGraph) | `studio` | Studio della selezione del contesto tramite il grafo del repository | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [pardeike/Harmony](https://github.com/pardeike/Harmony) | `studio` | Valutata l’intercettazione dei metodi a runtime | [dotnet.py](../../daodan/core/dynamic/dotnet.py) |
| [polkadot-js/docs](https://github.com/polkadot-js/docs) | `studio` | Riferimento per distinguere i formati delle credenziali nel benchmark | [formati](../../benchmarks/secret-detection/README.md) |
| [raphw/byte-buddy](https://github.com/raphw/byte-buddy) | `studio` | Valutata la strumentazione basata su agenti JVM | [jvm.py](../../daodan/core/dynamic/jvm.py) |
| [RConsortium/r-advisory-database](https://github.com/RConsortium/r-advisory-database) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [rubysec/ruby-advisory-db](https://github.com/rubysec/ruby-advisory-db) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [rust-lang/crates.io-index](https://github.com/rust-lang/crates.io-index) | `studio` | Indice considerato per identificare versioni e pacchetti Rust | [fonte](../../docs/plans/analisi-motore-sca/03-matrice-ecosistemi.md) |
| [SceneDroid/SceneDroid](https://github.com/SceneDroid/SceneDroid) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [secure-software-engineering/DroidBench](https://github.com/secure-software-engineering/DroidBench) | `studio` | Corpus di confronto per la ricostruzione dei flussi Android | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [SocietyMaster/FlowCog](https://github.com/SocietyMaster/FlowCog) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [solana-foundation/solana-com](https://github.com/solana-foundation/solana-com) | `studio` | Riferimento per distinguere i formati delle credenziali nel benchmark | [formati](../../benchmarks/secret-detection/README.md) |
| [sourcebot-dev/sourcebot](https://github.com/sourcebot-dev/sourcebot) | `studio` | Confronto di ricerca nel codice, indicizzazione e recupero del contesto | [fonte](../../docs/research/context-code-intelligence-tools.md) |
| [sourcegraph/docs](https://github.com/sourcegraph/docs) | `studio` | Confronto tra ricerca, navigazione dei simboli e contesto | [fonte](../../docs/research/context-code-intelligence-tools.md) |
| [SpringJasmine/FlowDroid_Jasmine](https://github.com/SpringJasmine/FlowDroid_Jasmine) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [SpringJasmine/Jasmine](https://github.com/SpringJasmine/Jasmine) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [SpringJasmine/Spring-micro-benchmarks](https://github.com/SpringJasmine/Spring-micro-benchmarks) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [SteveGilham/altcover](https://github.com/SteveGilham/altcover) | `studio` | Studiata la riscrittura degli assembly per rilevare i rami | [dotnet.py](../../daodan/core/dynamic/dotnet.py) |
| [sverweij/dependency-cruiser](https://github.com/sverweij/dependency-cruiser) | `studio` | Valutata la ricostruzione degli import JavaScript e TypeScript | [fonte](../../docs/research/stack-project-model-tools.md) |
| [Symbolk/SmartCommitCore](https://github.com/Symbolk/SmartCommitCore) | `studio` | Studio dei collegamenti fra modifiche al codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [Symbolk/SmartCommitEvaluation-Viz](https://github.com/Symbolk/SmartCommitEvaluation-Viz) | `studio` | Confronto dei risultati sul raggruppamento delle modifiche | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [theskumar/python-dotenv](https://github.com/theskumar/python-dotenv) | `studio` | Riferimento per riconoscere i file di configurazione di ambiente | [fonte](../../docs/architecture/services/secrets-and-masking.md) |
| [trailhq/trail-code](https://github.com/trailhq/trail-code) | `studio` | Confronto di ricerca nel codice, indicizzazione e recupero del contesto | [fonte](../../docs/research/context-code-intelligence-tools.md) |
| [tuhh-softsec/code2DFD](https://github.com/tuhh-softsec/code2DFD) | `studio` | Studio dell’estrazione di diagrammi di flusso dai microservizi | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [tuhh-softsec/microSecEnD](https://github.com/tuhh-softsec/microSecEnD) | `studio` | Studio della ricostruzione e della verifica dei flussi nel codice | [fonte](../../docs/research/flow-reconstruction-literature.md) |
| [vercel/vercel](https://github.com/vercel/vercel) | `studio` | Confronto degli strumenti per ricostruire stack e dipendenze | [fonte](../../docs/research/stack-project-model-tools.md) |
| [webpro-nl/knip](https://github.com/webpro-nl/knip) | `studio` | Valutata la scoperta di dipendenze ed esportazioni inutilizzate | [fonte](../../docs/research/stack-project-model-tools.md) |
| [wolfi-dev/advisories](https://github.com/wolfi-dev/advisories) | `studio` | Valutazione di copertura e licenza come fonte di avvisi di sicurezza | [fonte](../../docs/plans/analisi-motore-sca/04-fonti-e-licenze.md) |
| [XAMPPRocky/tokei](https://github.com/XAMPPRocky/tokei) | `studio` | Valutato per le statistiche per linguaggio | [fonte](../../docs/research/stack-project-model-tools.md) |
| [zaproxy/zap-extensions](https://github.com/zaproxy/zap-extensions) | `studio` | Esaminate le regole del proxy nelle prove di osservazione passiva | [README.md](../../benchmarks/zap-proxy/README.md) |
| [ziglibs/ini](https://github.com/ziglibs/ini) | `studio` | Esempio di fasi di build Zig | [fonte](../../benchmarks/tool-coverage/zig-build-steps.md) |
| [zigtools/lsp-kit](https://github.com/zigtools/lsp-kit) | `studio` | Dipendenza citata nelle risposte del benchmark su zls | [fonte](../../benchmarks/box-context/results/needed-phaseA-C-haiku/zls.json) |
| [zzet/gortex](https://github.com/zzet/gortex) | `studio` | Confronto di ricerca nel codice, indicizzazione e recupero del contesto | [fonte](../../docs/research/context-code-intelligence-tools.md) |

## Casi di prova

I 238 [casi principali](../../examples) e gli 8 [casi GUI aggiuntivi](../../benchmarks/gui-python/cases) indicano il commit di riferimento. Qui figurano anche i [casi sugli host](../../benchmarks/service-hosts/cases.json) e gli esempi isolati dei test. La presenza di un comando atteso non certifica che sia stato eseguito con successo.

| Repository | Classe | Uso in Daodan | Riferimento |
| --- | --- | --- | --- |
| [actualbudget/actual](https://github.com/actualbudget/actual) | `caso` | Mappa di Vitest, Vite con yarn, gradle · comandi di avvio, test, preparazione | [9f046e7d](../../examples/actual/source.json) |
| [Akuli/porcupine](https://github.com/Akuli/porcupine) | `caso` | GUI tkinter | [f077e630](../../benchmarks/gui-python/cases/porcupine/source.json) |
| [alacritty/alacritty](https://github.com/alacritty/alacritty) | `caso` | Pilota P · Mappa di winit, glutin con cargo · comandi di avvio, test, preparazione | [791efff6](../../examples/alacritty/source.json) |
| [android/architecture-samples](https://github.com/android/architecture-samples) | `caso` | Mappa di Android, Jetpack Compose con gradle · comandi di avvio, test, preparazione | [ee66e152](../../examples/android-architecture/source.json) |
| [android/nowinandroid](https://github.com/android/nowinandroid) | `caso` | Mappa di Android, Jetpack Compose con gradle · comandi di avvio, test, preparazione | [2982e63c](../../examples/nowinandroid/source.json) |
| [AntennaPod/AntennaPod](https://github.com/AntennaPod/AntennaPod) | `caso` | Mappa di Android, Wear OS con gradle · comandi di avvio, test, preparazione | [08d5fba2](../../examples/antennapod/source.json) |
| [aome510/spotify-player](https://github.com/aome510/spotify-player) | `caso` | Mappa di Ratatui, crossterm con cargo · comandi di avvio, test, preparazione | [8d17edec](../../examples/spotify-player/source.json) |
| [apache/answer](https://github.com/apache/answer) | `caso` | Mappa di Gin, XORM con go, pnpm · comandi di avvio, test, preparazione | [9e6ca4a0](../../examples/apache-answer/source.json) |
| [apple/swift-argument-parser](https://github.com/apple/swift-argument-parser) | `caso` | Riferimento nei test di modules core | [test](../../tests/test_codebase_map_modules_core.py) |
| [apple/swift-nio](https://github.com/apple/swift-nio) | `caso` | Riferimento nei test di premap packages | [test](../../tests/test_codebase_map_premap_packages.py) |
| [ardalis/CleanArchitecture](https://github.com/ardalis/CleanArchitecture) | `caso` | Mappa di ASP.NET Core, FastEndpoints con dotnet, hugo · comandi di avvio, test, preparazione | [ecf2f4df](../../examples/ardalis-cleanarchitecture/source.json) |
| [aristocratos/btop](https://github.com/aristocratos/btop) | `caso` | Mappa di GoogleTest con cmake · comandi di avvio, test, preparazione | [dff655f5](../../examples/btop/source.json) |
| [ArthurSonzogni/git-tui](https://github.com/ArthurSonzogni/git-tui) | `caso` | Mappa di FTXUI con cmake · comandi di avvio, preparazione | [43e954de](../../examples/git-tui/source.json) |
| [atuinsh/atuin](https://github.com/atuinsh/atuin) | `caso` | Prova di riconoscimento dell’host di `atuin-sync` da un’espressione letterale · Mappa di Ratatui, sqlx con cargo, uv · comandi di avvio, test, preparazione | [fd95859e](../../benchmarks/service-hosts/cases.json) · [fd95859e](../../examples/atuin/source.json) |
| [auth0-samples/auth0-golang-web-app](https://github.com/auth0-samples/auth0-golang-web-app) | `caso` | Mappa di Gin, jQuery con go, npm · comandi di avvio, test, preparazione | [c497850b](../../examples/auth0-go/source.json) |
| [AutoDarkMode/Windows-Auto-Night-Mode](https://github.com/AutoDarkMode/Windows-Auto-Night-Mode) | `caso` | Mappa di WinUI, Windows App SDK con dotnet, cargo · comandi di avvio, test, preparazione | [a199a26b](../../examples/auto-dark-mode/source.json) |
| [Automattic/simplenote-electron](https://github.com/Automattic/simplenote-electron) | `caso` | Mappa di Electron, React con npm, bundler · comandi di avvio, test, preparazione | [a9cb2cc8](../../examples/simplenote-electron/source.json) |
| [avalon60/ctk_theme_builder](https://github.com/avalon60/ctk_theme_builder) | `caso` | Mappa di CustomTkinter, Tkinter con poetry · comandi di avvio, test, preparazione · GUI customtkinter | [c33cbaaf](../../examples/ctk-theme-builder/source.json) |
| [ayangweb/EcoPaste](https://github.com/ayangweb/EcoPaste) | `caso` | Mappa di React, Ant Design con pnpm, cargo · comandi di avvio, test, preparazione | [5139d30b](../../examples/ecopaste/source.json) |
| [beekeeper-studio/beekeeper-studio](https://github.com/beekeeper-studio/beekeeper-studio) | `caso` | Mappa di Electron, Vue.js con pnpm, npm · comandi di avvio, test, preparazione | [ec4c91ed](../../examples/beekeeper-studio/source.json) |
| [BetterDiscord/Installer](https://github.com/BetterDiscord/Installer) | `caso` | Mappa di Wails, SvelteKit con go, bun · comandi di avvio, test, preparazione | [ee515772](../../examples/betterdiscord-installer/source.json) |
| [bluenviron/mediamtx](https://github.com/bluenviron/mediamtx) | `caso` | Mappa di Gin, Pion WebRTC con go · comandi di avvio, test, preparazione | [a84d3ac0](../../examples/mediamtx/source.json) |
| [bluesky-social/social-app](https://github.com/bluesky-social/social-app) | `caso` | Mappa di Expo, React Native con pnpm, go · comandi di avvio, test, preparazione | [b742690c](../../examples/bluesky-social-app/source.json) |
| [BookStackApp/BookStack](https://github.com/BookStackApp/BookStack) | `caso` | Mappa di Laravel, PHPUnit con composer, npm · comandi di avvio, test, preparazione | [0b6b667e](../../examples/bookstack/source.json) |
| [brocoders/nestjs-boilerplate](https://github.com/brocoders/nestjs-boilerplate) | `caso` | Mappa di NestJS, Express con npm · comandi di avvio, test, preparazione | [9620f159](../../examples/nestjs-boilerplate/source.json) |
| [BurntSushi/ripgrep](https://github.com/BurntSushi/ripgrep) | `caso` | Mappa di PCRE2, Serde con cargo · comandi di avvio, test, preparazione | [3e85c6c1](../../examples/ripgrep/source.json) |
| [C4illin/ConvertX](https://github.com/C4illin/ConvertX) | `caso` | Mappa di Elysia, Tailwind CSS con bun · comandi di avvio, test, preparazione | [6c4e3eca](../../examples/convertx/source.json) |
| [cbeust/klaxon](https://github.com/cbeust/klaxon) | `caso` | Mappa di TestNG con gradle · comandi di test, preparazione | [1173bdc5](../../examples/klaxon/source.json) |
| [chakra-ui/chakra-ui](https://github.com/chakra-ui/chakra-ui) | `caso` | Mappa di Vitest, Storybook con pnpm · comandi di avvio, test, preparazione | [d8d067df](../../examples/chakra-ui/source.json) |
| [chalk/chalk](https://github.com/chalk/chalk) | `caso` `indiretta` | Mappa di node:test con npm · comandi di test, preparazione · Pacchetto `chalk` | [72110019](../../examples/chalk/source.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [charmbracelet/bubbletea](https://github.com/charmbracelet/bubbletea) | `caso` | Mappa di Bubble Tea, Bubbles con go · comandi di avvio, test, preparazione | [61462ec8](../../examples/bubbletea-lib/source.json) |
| [charmbracelet/glow](https://github.com/charmbracelet/glow) | `caso` | Mappa di Bubble Tea, Cobra con go · comandi di avvio, test, preparazione | [6ede681f](../../examples/glow/source.json) |
| [charmbracelet/gum](https://github.com/charmbracelet/gum) | `caso` | Mappa di Kong, Bubble Tea con go · comandi di avvio, test, preparazione | [b4a8ecee](../../examples/gum/source.json) |
| [charmbracelet/lipgloss](https://github.com/charmbracelet/lipgloss) | `caso` | Mappa di Bubble Tea con go · comandi di test, preparazione | [22b09d7f](../../examples/lipgloss-lib/source.json) |
| [chrisvel/tududi](https://github.com/chrisvel/tududi) | `caso` | Mappa di React, Express con npm · comandi di avvio, test, preparazione | [71da9d7b](../../examples/tududi/source.json) |
| [Cinnamon/kotaemon](https://github.com/Cinnamon/kotaemon) | `caso` | Mappa di Gradio, SQLAlchemy con uv · comandi di avvio, test, preparazione | [9ad3e4e4](../../examples/kotaemon/source.json) |
| [clap-rs/clap](https://github.com/clap-rs/clap) | `caso` | Mappa di trycmd, trybuild con cargo · comandi di avvio, test, preparazione | [275db34e](../../examples/clap/source.json) |
| [clash-verge-rev/clash-verge-rev](https://github.com/clash-verge-rev/clash-verge-rev) | `caso` | Mappa di React, Vite con pnpm, cargo · comandi di avvio, test, preparazione | [186ec116](../../examples/clash-verge-rev/source.json) |
| [ClementTsang/bottom](https://github.com/ClementTsang/bottom) | `caso` | Mappa di Ratatui, clap con cargo, pip · comandi di avvio, test, preparazione | [7f0faeb3](../../examples/bottom/source.json) |
| [clojars/clojars-web](https://github.com/clojars/clojars-web) | `caso` | Riferimento nei test di secret formats | [test](../../tests/secret_formats.py) |
| [codecentric/spring-boot-admin](https://github.com/codecentric/spring-boot-admin) | `caso` | Mappa di Spring Boot, Spring WebFlux con maven, npm · comandi di avvio, test, preparazione | [af1e29ef](../../examples/spring-boot-admin/source.json) |
| [console-rs/indicatif](https://github.com/console-rs/indicatif) | `caso` | Mappa dei moduli con cargo · comandi di test | [e42a8031](../../examples/indicatif/source.json) |
| [create-go-app/fiber-go-template](https://github.com/create-go-app/fiber-go-template) | `caso` | Mappa di Fiber, sqlx con go · comandi di avvio, test, preparazione | [286d0d84](../../examples/fiber-go-template/source.json) |
| [csjophon/AIi18n](https://github.com/csjophon/AIi18n) | `caso` | Prova di riconoscimento dell’host di `openai` da un’espressione nel sorgente | [c6f72f73](../../benchmarks/service-hosts/cases.json) |
| [CTFd/CTFd](https://github.com/CTFd/CTFd) | `caso` | Mappa di Flask, SQLAlchemy con uv, yarn · comandi di avvio, test, preparazione | [485d59e7](../../examples/ctfd/source.json) |
| [dail8859/NotepadNext](https://github.com/dail8859/NotepadNext) | `caso` | Mappa di Qt con cmake · comandi di avvio, preparazione | [594670bc](../../examples/notepad-next/source.json) |
| [dani-garcia/vaultwarden](https://github.com/dani-garcia/vaultwarden) | `caso` | Mappa di Rocket, Diesel con cargo, npm · comandi di avvio, test, preparazione | [2b31cea1](../../examples/vaultwarden/source.json) |
| [darrenburns/elia](https://github.com/darrenburns/elia) | `caso` | Mappa di Textual, Click con uv · comandi di avvio, preparazione · controllo negativo textual | [3236532d](../../examples/elia/source.json) |
| [darrenburns/posting](https://github.com/darrenburns/posting) | `caso` | Mappa di Terma, gRPC con go, uv · comandi di avvio, test, preparazione | [32c45669](../../examples/posting/source.json) |
| [DaveGamble/cJSON](https://github.com/DaveGamble/cJSON) | `caso` | Mappa di Unity con cmake · comandi di test, preparazione | [6d9f2443](../../examples/cjson/source.json) |
| [dcastil/tailwind-merge](https://github.com/dcastil/tailwind-merge) | `caso` `indiretta` | Mappa di Vite, Next.js con pnpm · comandi di test, preparazione · Pacchetto `tailwind-merge` | [583baa23](../../examples/tailwind-merge/source.json) · [viewer](../../viewer/package-lock.json) |
| [denoland/saaskit](https://github.com/denoland/saaskit) | `caso` | Mappa di Fresh, Preact con deno · comandi di avvio, test, preparazione | [bc8043e8](../../examples/saaskit-deno/source.json) |
| [derailed/k9s](https://github.com/derailed/k9s) | `caso` | Mappa di Cobra, tview con go · comandi di avvio, test, preparazione | [a54dd895](../../examples/k9s/source.json) |
| [DevToys-app/DevToys](https://github.com/DevToys-app/DevToys) | `caso` | Mappa di Blazor, WPF con dotnet, npm · comandi di avvio, test, preparazione | [2dbbc8aa](../../examples/devtoys/source.json) |
| [dexidp/dex](https://github.com/dexidp/dex) | `caso` | Mappa di gorilla/mux, gRPC con go · comandi di avvio, test, preparazione | [5bd1b03a](../../examples/dex/source.json) |
| [dialect-app/dialect](https://github.com/dialect-app/dialect) | `caso` | Mappa di GTK 4, libadwaita con uv, meson · comandi di avvio, test, preparazione · GUI gtk4 | [d237666b](../../examples/dialect/source.json) |
| [diffary/chanel_radar](https://github.com/diffary/chanel_radar) | `caso` | Prova di riconoscimento dell’host di `telegram` da un’espressione nel sorgente | [c4440095](../../benchmarks/service-hosts/cases.json) |
| [Dimillian/CodexMonitor](https://github.com/Dimillian/CodexMonitor) | `caso` | Mappa di React, Vite con npm, cargo · comandi di avvio, test, preparazione | [dd61b9ab](../../examples/codex-monitor/source.json) |
| [Dimillian/IceCubesApp](https://github.com/Dimillian/IceCubesApp) | `caso` | Mappa di SwiftUI, SwiftData con xcodebuild, swiftpm · comandi di avvio, test, preparazione | [98098b9c](../../examples/icecubesapp/source.json) |
| [dlvhdr/gh-dash](https://github.com/dlvhdr/gh-dash) | `caso` | Mappa di Bubble Tea, Cobra con go, pnpm · comandi di avvio, test, preparazione | [38fca36b](../../examples/gh-dash/source.json) |
| [dockersamples/example-voting-app](https://github.com/dockersamples/example-voting-app) | `caso` | Mappa di Express, Socket.IO con npm, dotnet · comandi di avvio, test, preparazione | [63e9150c](../../examples/voting-app/source.json) |
| [documenso/documenso](https://github.com/documenso/documenso) | `caso` | Mappa di React, Zod con npm · comandi di avvio, test, preparazione | [209d4544](../../examples/documenso/source.json) |
| [docusealco/docuseal](https://github.com/docusealco/docuseal) | `caso` | Mappa di Ruby on Rails, Sidekiq con bundler, yarn · comandi di avvio, test, preparazione | [0dac1abe](../../examples/docuseal/source.json) |
| [Dokploy/dokploy](https://github.com/Dokploy/dokploy) | `caso` | Mappa di Next.js, React con pnpm, go · comandi di avvio, test, preparazione | [6e37e1a4](../../examples/dokploy/source.json) |
| [dotnet/eShop](https://github.com/dotnet/eShop) | `caso` | Mappa di ASP.NET Core, Blazor con dotnet, npm · comandi di avvio, test, preparazione | [913acea6](../../examples/eshop/source.json) |
| [dotnet/eShopSupport](https://github.com/dotnet/eShopSupport) | `caso` | Mappa di .NET Aspire, ASP.NET Core con dotnet, pip · comandi di avvio, test, preparazione | [1a772ff8](../../examples/eshop-support/source.json) |
| [dtolnay/semver](https://github.com/dtolnay/semver) | `caso` `indiretta` | Mappa dei moduli con cargo · comandi di test, preparazione · Confronto delle versioni semantiche `semver` | [280ebcb6](../../examples/semver/source.json) · [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [DuarteSantos8/openGym](https://github.com/DuarteSantos8/openGym) | `caso` | Mappa di React, React Router con npm, gradle · comandi di avvio, test, preparazione | [e4a68a94](../../examples/opengym/source.json) |
| [dweymouth/supersonic](https://github.com/dweymouth/supersonic) | `caso` | Mappa di Fyne con go · comandi di avvio, test, preparazione | [f28980f8](../../examples/supersonic/source.json) |
| [dynobo/normcap](https://github.com/dynobo/normcap) | `caso` | Pilota P · Mappa di PySide6 con uv · comandi di avvio, test, preparazione · GUI pyside6 | [acaccb76](../../examples/normcap/source.json) |
| [egornomic/feedfold](https://github.com/egornomic/feedfold) | `caso` | Prova di riconoscimento dell’host di `telegram` da un’espressione nel sorgente | [405d6bd9](../../benchmarks/service-hosts/cases.json) |
| [electron/fiddle](https://github.com/electron/fiddle) | `caso` | Mappa di Electron, React con yarn · comandi di avvio, test, preparazione | [3d6d12b2](../../examples/electron-fiddle/source.json) |
| [elk-zone/elk](https://github.com/elk-zone/elk) | `caso` | Mappa di Nuxt, Vue con pnpm · comandi di avvio, test, preparazione | [6b956a6d](../../examples/elk/source.json) |
| [epicweb-dev/epic-stack](https://github.com/epicweb-dev/epic-stack) | `caso` | Mappa di React Router, React con npm · comandi di avvio, test, preparazione | [893610db](../../examples/epic-stack/source.json) |
| [experientiallabs/experiential](https://github.com/experientiallabs/experiential) | `caso` | Prova di riconoscimento dell’host di `openai` da un’espressione nel sorgente | [ff5076f7](../../benchmarks/service-hosts/cases.json) |
| [expressjs/express](https://github.com/expressjs/express) | `caso` | Mappa di Mocha, SuperTest con npm · comandi di avvio, test, preparazione | [43fca52d](../../examples/express/source.json) |
| [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template) | `caso` | Mappa di FastAPI, SQLModel con bun, uv · comandi di avvio, test, preparazione | [aabb9012](../../examples/full-stack-fastapi/source.json) |
| [fastapi/sqlmodel](https://github.com/fastapi/sqlmodel) | `caso` | Mappa di SQLAlchemy, Pydantic con uv · comandi di avvio, test, preparazione | [8debceb2](../../examples/sqlmodel/source.json) |
| [fastapi/typer](https://github.com/fastapi/typer) | `caso` | Mappa dei moduli con uv · comandi di avvio, test, preparazione | [6d6383fc](../../examples/typer/source.json) |
| [fastify/demo](https://github.com/fastify/demo) | `caso` | Mappa di Fastify, Knex con npm · comandi di avvio, test, preparazione | [895908e4](../../examples/fastify-demo/source.json) |
| [File-New-Project/EarTrumpet](https://github.com/File-New-Project/EarTrumpet) | `caso` | Mappa di WPF, Desktop Bridge con msbuild · comandi di avvio, preparazione | [e6d957f7](../../examples/eartrumpet/source.json) |
| [files-community/Files](https://github.com/files-community/Files) | `caso` | Mappa di WinUI, MSTest con msbuild · comandi di avvio, test, preparazione | [0876258a](../../examples/files-winui/source.json) |
| [flameshot-org/flameshot](https://github.com/flameshot-org/flameshot) | `caso` | Mappa di Qt, MkDocs con cmake, make · comandi di avvio, test, preparazione | [6a50b3a4](../../examples/flameshot/source.json) |
| [flipped-aurora/gin-vue-admin](https://github.com/flipped-aurora/gin-vue-admin) | `caso` | Mappa di Gin, GORM con go, pnpm · comandi di avvio, test, preparazione | [0592a692](../../examples/gin-vue-admin/source.json) |
| [Flow-Launcher/Flow.Launcher](https://github.com/Flow-Launcher/Flow.Launcher) | `caso` | Mappa di WPF, NUnit con dotnet · comandi di avvio, test, preparazione | [282500d3](../../examples/flow-launcher/source.json) |
| [fmtlib/fmt](https://github.com/fmtlib/fmt) | `caso` | Riferimento nei test di indexers clang | [test](../../tests/test_codebase_map_indexers_clang.py) |
| [fyne-io/fyne](https://github.com/fyne-io/fyne) | `caso` | Mappa di Fyne con go · comandi di avvio, test, preparazione | [da3b7397](../../examples/fyne-lib/source.json) |
| [gaphor/gaphor](https://github.com/gaphor/gaphor) | `caso` | GUI gtk4 | [73a61ff5](../../benchmarks/gui-python/cases/gaphor/source.json) |
| [gin-gonic/gin](https://github.com/gin-gonic/gin) | `caso` | Mappa dei moduli con go · comandi di test | [eb4d4b52](../../examples/gin/source.json) |
| [gitui-org/gitui](https://github.com/gitui-org/gitui) | `caso` | Mappa di Ratatui, Nextest con cargo · comandi di avvio, test, preparazione | [d7214ecc](../../examples/gitui/source.json) |
| [go-chi/chi](https://github.com/go-chi/chi) | `caso` | Mappa di chi con go · comandi di avvio, test, preparazione | [c64ed7d6](../../examples/chi/source.json) |
| [go-gorm/gorm](https://github.com/go-gorm/gorm) | `caso` | Mappa di GORM, Testify con go · comandi di test, preparazione | [ead4e04b](../../examples/gorm/source.json) |
| [GoogleCloudPlatform/bank-of-anthos](https://github.com/GoogleCloudPlatform/bank-of-anthos) | `caso` | Mappa di Spring Boot, Spring MVC con maven, uv · comandi di avvio, test, preparazione | [db35fea9](../../examples/bank-of-anthos/source.json) |
| [gotify/server](https://github.com/gotify/server) | `caso` | Mappa di Gin, GORM con go, yarn · comandi di avvio, test, preparazione | [03dfc3d7](../../examples/gotify/source.json) |
| [grammyjs/grammY](https://github.com/grammyjs/grammY) | `caso` | Prova di riconoscimento dell’host di `telegram` da un’espressione letterale | [72892581](../../benchmarks/service-hosts/cases.json) |
| [graphql/graphiql](https://github.com/graphql/graphiql) | `caso` `catalogo` | Mappa di React, Vite con pnpm, npm · comandi di avvio, test, preparazione · Sito della voce `graphiql` nel registro dei servizi | [7a6311da](../../examples/graphiql/source.json) · [registro](../../daodan/data/service-registry.json) |
| [gskinnerTeam/flutter-wonderous-app](https://github.com/gskinnerTeam/flutter-wonderous-app) | `caso` | Mappa di Flutter, GoRouter con pub, gradle · comandi di avvio, preparazione | [30ccc36a](../../examples/flutter-wonderous/source.json) |
| [gtimelog/gtimelog](https://github.com/gtimelog/gtimelog) | `caso` | GUI gtk3 | [158c1e21](../../benchmarks/gui-python/cases/gtimelog/source.json) |
| [GUI-for-Cores/GUI.for.SingBox](https://github.com/GUI-for-Cores/GUI.for.SingBox) | `caso` | Mappa di Wails, Vue.js con go, pnpm · comandi di avvio, preparazione | [4e457a9f](../../examples/gui-for-singbox/source.json) |
| [healthchecks/healthchecks](https://github.com/healthchecks/healthchecks) | `caso` | Prova di riconoscimento dell’host di `pushover` da un’espressione letterale · Pilota P · Mappa di Django, Pydantic con pip · comandi di avvio, test, preparazione | [6c05a7ad](../../benchmarks/service-hosts/cases.json) · [6c05a7ad](../../examples/healthchecks/source.json) |
| [henrygd/beszel](https://github.com/henrygd/beszel) | `caso` | Mappa di PocketBase, Cobra con go, bun · comandi di avvio, test, preparazione | [4c8b62b4](../../examples/beszel/source.json) |
| [heroui-inc/heroui](https://github.com/heroui-inc/heroui) | `caso` | Mappa di Turborepo, Husky con pnpm · comandi di avvio, test, preparazione | [9adb9c89](../../examples/heroui/source.json) |
| [hexpm/hexpm](https://github.com/hexpm/hexpm) | `caso` | Mappa di Phoenix, Phoenix LiveView con mix · comandi di avvio, test, preparazione | [92147c59](../../examples/hexpm/source.json) |
| [hibiken/asynqmon](https://github.com/hibiken/asynqmon) | `caso` | Mappa di Gorilla Mux, React con go, yarn · comandi di avvio, test, preparazione | [d1b88945](../../examples/asynqmon/source.json) |
| [honojs/hono](https://github.com/honojs/hono) | `caso` | Mappa di Vite+, Vitest con pnpm, deno · comandi di test, preparazione | [717dc17c](../../examples/hono/source.json) |
| [hoppscotch/hoppscotch](https://github.com/hoppscotch/hoppscotch) | `caso` | Mappa di NestJS, Apollo Server con pnpm, cargo · comandi di avvio, test, preparazione | [55908a76](../../examples/hoppscotch/source.json) |
| [htop-dev/htop](https://github.com/htop-dev/htop) | `caso` | Mappa di ncurses, Performance Co-Pilot con autotools · comandi di avvio, test, preparazione | [b9dc8aae](../../examples/htop/source.json) |
| [huginn/huginn](https://github.com/huginn/huginn) | `caso` | Mappa di Ruby on Rails, Devise con bundler, npm · comandi di avvio, test, preparazione | [c769b539](../../examples/huginn/source.json) |
| [iced-rs/iced](https://github.com/iced-rs/iced) | `caso` | Mappa di winit, Iced con cargo · comandi di avvio, test, preparazione | [280cd8f8](../../examples/iced-lib/source.json) |
| [icsharpcode/ILSpy](https://github.com/icsharpcode/ILSpy) | `caso` | Mappa di Avalonia, NUnit con dotnet · comandi di avvio, test, preparazione | [4008485e](../../examples/ilspy/source.json) |
| [idursun/jjui](https://github.com/idursun/jjui) | `caso` | Mappa di Bubble Tea, Bubbles con go · comandi di avvio, test, preparazione | [1c649b77](../../examples/jjui/source.json) |
| [imsnif/bandwhich](https://github.com/imsnif/bandwhich) | `caso` | Mappa di Ratatui, Crossterm con cargo · comandi di avvio, test, preparazione | [1899870c](../../examples/bandwhich/source.json) |
| [InspectorHub/OpenInspection](https://github.com/InspectorHub/OpenInspection) | `caso` | Prova di riconoscimento dell’host di `twilio` da un’espressione nel sorgente | [92262ec3](../../benchmarks/service-hosts/cases.json) |
| [instana/robot-shop](https://github.com/instana/robot-shop) | `caso` | Mappa di Express, Spring Boot con npm, maven · comandi di avvio, preparazione | [55292e21](../../examples/robot-shop/source.json) |
| [ionic-team/ionic-conference-app](https://github.com/ionic-team/ionic-conference-app) | `caso` | Mappa di Angular, Ionic con npm, gradle · comandi di avvio, test, preparazione | [189c4156](../../examples/ionic-conference/source.json) |
| [ionic-team/ionic-react-conference-app](https://github.com/ionic-team/ionic-react-conference-app) | `caso` | Mappa di Ionic React, Capacitor con npm, gradle · comandi di avvio, test, preparazione | [695f3e03](../../examples/ionic-react-conference/source.json) |
| [jacobobryant/biff](https://github.com/jacobobryant/biff) | `caso` | Mappa di Ring, Reitit con clojure-deps · comandi di avvio, test, preparazione | [bb789b6b](../../examples/biff/source.json) |
| [jaehyeon-kim/nicegui-fastapi-template](https://github.com/jaehyeon-kim/nicegui-fastapi-template) | `caso` | Mappa di FastAPI, NiceGUI con pip · comandi di avvio, preparazione | [2fad9e80](../../examples/nicegui-fastapi-template/source.json) |
| [jasontaylordev/CleanArchitecture](https://github.com/jasontaylordev/CleanArchitecture) | `caso` | Mappa di ASP.NET Core, Aspire con nuget, dotnet · comandi di avvio, test, preparazione | [57c9d5d4](../../examples/jasontaylor-cleanarchitecture/source.json) |
| [jellyfin/jellyfin](https://github.com/jellyfin/jellyfin) | `caso` | Mappa di ASP.NET Core, Entity Framework Core con dotnet · comandi di avvio, test, preparazione | [07bcec2e](../../examples/jellyfin/source.json) |
| [jellyfin/jellyfin-ios](https://github.com/jellyfin/jellyfin-ios) | `caso` | Mappa di React Native, Expo con npm, cocoapods · comandi di avvio, test, preparazione | [38cf4181](../../examples/jellyfin-ios/source.json) |
| [jesseduffield/lazydocker](https://github.com/jesseduffield/lazydocker) | `caso` | Mappa di gocui, flaggy con go · comandi di avvio, test, preparazione | [596fd59d](../../examples/lazydocker/source.json) |
| [jesseduffield/lazygit](https://github.com/jesseduffield/lazygit) | `caso` | Mappa di tcell con go · comandi di avvio, test, preparazione | [50997504](../../examples/lazygit/source.json) |
| [JetBrains/kotlinconf-app](https://github.com/JetBrains/kotlinconf-app) | `caso` | Mappa di Kotlin Multiplatform, Compose Multiplatform con gradle, xcode · comandi di avvio, test, preparazione | [146e891c](../../examples/kotlinconf/source.json) |
| [jhipster/jhipster-sample-app](https://github.com/jhipster/jhipster-sample-app) | `caso` | Mappa di Spring Boot, Spring MVC con npm, maven · comandi di avvio, test, preparazione | [6b000b5d](../../examples/jhipster-sample/source.json) |
| [jhj0517/Whisper-WebUI](https://github.com/jhj0517/Whisper-WebUI) | `caso` | Mappa di Gradio, PyTorch con pip · comandi di avvio, test, preparazione | [c3bb3b18](../../examples/whisper-webui/source.json) |
| [jordanbaird/Ice](https://github.com/jordanbaird/Ice) | `caso` | Mappa di SwiftUI, AppKit con xcode · comandi di avvio, preparazione | [11edd391](../../examples/ice-macos/source.json) |
| [joreilly/PeopleInSpace](https://github.com/joreilly/PeopleInSpace) | `caso` | Mappa di Android, Jetpack Compose con gradle, xcode · comandi di avvio, test, preparazione | [2db46a03](../../examples/peopleinspace/source.json) |
| [JunkFood02/Seal](https://github.com/JunkFood02/Seal) | `caso` | Mappa di Android, Jetpack Compose con gradle · comandi di avvio, test, preparazione | [5a4f5fb9](../../examples/seal-android/source.json) |
| [karakeep-app/karakeep](https://github.com/karakeep-app/karakeep) | `caso` | Mappa di Turborepo, Next.js con pnpm · comandi di avvio, test, preparazione | [c95ec8a7](../../examples/karakeep/source.json) |
| [kdash-rs/kdash](https://github.com/kdash-rs/kdash) | `caso` | Mappa di Ratatui, Tokio con cargo · comandi di avvio, test, preparazione | [975b0f42](../../examples/kdash/source.json) |
| [knadh/listmonk](https://github.com/knadh/listmonk) | `caso` | Mappa di Echo, Alpine.js con go, bun · comandi di avvio, test, preparazione | [14035ecb](../../examples/listmonk/source.json) |
| [koajs/koa](https://github.com/koajs/koa) | `caso` | Mappa di Koa con npm · comandi di test, preparazione | [22eb9fa6](../../examples/koa/source.json) |
| [koel/koel](https://github.com/koel/koel) | `caso` | Mappa di Laravel, PHPUnit con composer, pnpm · comandi di avvio, test, preparazione | [9ec40db3](../../examples/koel/source.json) |
| [Kozea/Radicale](https://github.com/Kozea/Radicale) | `caso` | Mappa di WSGI, Hypercorn con setuptools · comandi di avvio, test, preparazione | [72332c30](../../examples/radicale/source.json) |
| [kuvasz-uptime/kuvasz](https://github.com/kuvasz-uptime/kuvasz) | `caso` | Mappa di Micronaut, jOOQ con gradle, pip · comandi di avvio, test, preparazione | [16c87cb4](../../examples/kuvasz/source.json) |
| [labstack/echo](https://github.com/labstack/echo) | `caso` | Mappa di Testify con go · comandi di test, preparazione | [59aacddc](../../examples/echo/source.json) |
| [lapce/lapce](https://github.com/lapce/lapce) | `caso` | Mappa di Floem, Wasmtime con cargo · comandi di avvio, test, preparazione | [fbd06b35](../../examples/lapce/source.json) |
| [leethomason/tinyxml2](https://github.com/leethomason/tinyxml2) | `caso` | Mappa dei moduli con cmake · comandi di test, preparazione | [9148bdf7](../../examples/tinyxml2/source.json) |
| [leptos-rs/start-axum](https://github.com/leptos-rs/start-axum) | `caso` | Mappa di Leptos, Axum con cargo, npm · comandi di avvio, test, preparazione | [6de10e4e](../../examples/leptos-start-axum/source.json) |
| [levi-xy/vantage](https://github.com/levi-xy/vantage) | `caso` | Prova di riconoscimento dell’host di `telegram` da un’espressione nel sorgente | [30d5c080](../../benchmarks/service-hosts/cases.json) |
| [linkwarden/linkwarden](https://github.com/linkwarden/linkwarden) | `caso` | Mappa di Next.js, React con yarn, xcodebuild · comandi di avvio, test, preparazione | [7edc0198](../../examples/linkwarden/source.json) |
| [litestar-org/litestar-fullstack](https://github.com/litestar-org/litestar-fullstack) | `caso` | Mappa di Litestar, SQLAlchemy con uv, bun · comandi di avvio, test, preparazione | [1e88da3c](../../examples/litestar-fullstack/source.json) |
| [lldap/lldap](https://github.com/lldap/lldap) | `caso` | Pilota P · Mappa di Actix Web, Juniper con cargo · comandi di avvio, test, preparazione | [99c510a7](../../examples/lldap/source.json) |
| [lobsters/lobsters](https://github.com/lobsters/lobsters) | `caso` | Mappa di Ruby on Rails, Solid Queue con bundler · comandi di avvio, test, preparazione | [28bc8d6b](../../examples/lobsters/source.json) |
| [localsend/localsend](https://github.com/localsend/localsend) | `caso` | Mappa di Flutter, flutter_test con pub, cargo · comandi di avvio, test, preparazione | [d1e6198f](../../examples/localsend/source.json) |
| [locustio/locust](https://github.com/locustio/locust) | `caso` | Mappa di Flask, gevent con uv, yarn · comandi di avvio, test, preparazione | [e390185d](../../examples/locust/source.json) |
| [louislam/uptime-kuma](https://github.com/louislam/uptime-kuma) | `caso` | Mappa di Express, Socket.IO con npm · comandi di avvio, test, preparazione | [e24ab873](../../examples/uptime-kuma/source.json) |
| [lukeed/clsx](https://github.com/lukeed/clsx) | `caso` `indiretta` | Mappa di uvu, Terser con npm · comandi di test, preparazione · Pacchetto `clsx` | [925494cf](../../examples/clsx/source.json) · [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [ma2za/telegram-llm-bot](https://github.com/ma2za/telegram-llm-bot) | `caso` | Prova di riconoscimento dell’host di `telegram` da un’espressione nel sorgente | [fe2d3772](../../benchmarks/service-hosts/cases.json) |
| [macrozheng/mall](https://github.com/macrozheng/mall) | `caso` | Mappa di Spring Boot, Lombok con maven · comandi di avvio, test, preparazione | [dcaa93b3](../../examples/mall/source.json) |
| [madler/zlib](https://github.com/madler/zlib) | `caso` | Mappa di NUnit con cmake, make · comandi di test, preparazione | [51b7f2ab](../../examples/zlib/source.json) |
| [mantinedev/mantine](https://github.com/mantinedev/mantine) | `caso` | Mappa di React, Next.js con npm · comandi di avvio, test, preparazione | [49e2bcbf](../../examples/mantine/source.json) |
| [manusa/electronim](https://github.com/manusa/electronim) | `caso` | Prova di riconoscimento dell’host di `openai` da un’espressione nel sorgente | [83f7ff85](../../benchmarks/service-hosts/cases.json) |
| [mattermost/mattermost-mobile](https://github.com/mattermost/mattermost-mobile) | `caso` | Mappa di React Native, React con npm, gradle · comandi di avvio, test, preparazione | [b8b7310b](../../examples/mattermost-mobile/source.json) |
| [mealie-recipes/mealie](https://github.com/mealie-recipes/mealie) | `caso` | Mappa di FastAPI, SQLAlchemy con uv, pnpm · comandi di avvio, test, preparazione | [04ba6b72](../../examples/mealie/source.json) |
| [mher/flower](https://github.com/mher/flower) | `caso` | Mappa di Tornado, Celery con setuptools · comandi di avvio, test, preparazione | [15d22672](../../examples/flower/source.json) |
| [microsoft/WinUI-Gallery](https://github.com/microsoft/WinUI-Gallery) | `caso` | Mappa di WinUI 3 con dotnet · comandi di avvio, test, preparazione | [6da9e3ab](../../examples/winui-gallery/source.json) |
| [miguelgrinberg/microblog](https://github.com/miguelgrinberg/microblog) | `caso` | Mappa di Flask, SQLAlchemy con pip · comandi di avvio, test, preparazione | [a975ef64](../../examples/microblog/source.json) |
| [Mintplex-Labs/anything-llm](https://github.com/Mintplex-Labs/anything-llm) | `caso` | Mappa di Jest, Express con yarn, helm · comandi di avvio, test, preparazione | [b0144700](../../examples/anything-llm/source.json) |
| [mithi/hexapod-robot-simulator](https://github.com/mithi/hexapod-robot-simulator) | `caso` | Mappa di Dash, Flask con pip · comandi di avvio, test, preparazione | [35d83a83](../../examples/hexapod-simulator/source.json) |
| [mitmproxy/mitmproxy](https://github.com/mitmproxy/mitmproxy) | `caso` | Mappa di Tornado, Flask con setuptools, npm · comandi di avvio, test, preparazione · controllo negativo urwid | [04661852](../../examples/mitmproxy/source.json) |
| [mkbula/qbitwebui](https://github.com/mkbula/qbitwebui) | `caso` | Mappa di React, Hono con bun, go · comandi di avvio, test, preparazione | [a45d1d4b](../../examples/qbitwebui/source.json) |
| [MonitorControl/MonitorControl](https://github.com/MonitorControl/MonitorControl) | `caso` | Mappa di AppKit, IOKit con xcode · comandi di avvio, preparazione | [7cfe6450](../../examples/monitorcontrol/source.json) |
| [mountain-loop/yaak](https://github.com/mountain-loop/yaak) | `caso` | Mappa di Tauri, React con cargo, npm · comandi di avvio, test, preparazione | [6196bf2a](../../examples/yaak/source.json) |
| [mRemoteNG/mRemoteNG](https://github.com/mRemoteNG/mRemoteNG) | `caso` | Mappa di Windows Forms, WPF con dotnet, msbuild · comandi di avvio, test, preparazione | [647e5134](../../examples/mremoteng/source.json) |
| [mslaursen/fastapi-forge](https://github.com/mslaursen/fastapi-forge) | `caso` | Mappa di NiceGUI, Click con uv · comandi di avvio, test, preparazione | [2052c6e1](../../examples/fastapi-forge/source.json) |
| [navidrome/navidrome](https://github.com/navidrome/navidrome) | `caso` | Mappa di chi, Cobra con go, npm · comandi di avvio, test, preparazione | [498fb5e1](../../examples/navidrome/source.json) |
| [neovide/neovide](https://github.com/neovide/neovide) | `caso` | Mappa di winit, Skia con cargo · comandi di avvio, test, preparazione | [89ef6d59](../../examples/neovide/source.json) |
| [netbox-community/netbox](https://github.com/netbox-community/netbox) | `caso` | Mappa di Django, Django REST framework con hatch, yarn · comandi di avvio, test, preparazione | [836c1e43](../../examples/netbox/source.json) |
| [NickeManarin/ScreenToGif](https://github.com/NickeManarin/ScreenToGif) | `caso` | Mappa di WPF, Windows Forms con dotnet · comandi di avvio, test, preparazione | [a4d0a67c](../../examples/screentogif/source.json) |
| [nicolargo/glances](https://github.com/nicolargo/glances) | `caso` | Mappa di FastAPI, Starlette con uv, npm · comandi di avvio, test, preparazione | [9c8548e8](../../examples/glances/source.json) |
| [nrwl/nx-examples](https://github.com/nrwl/nx-examples) | `caso` | Mappa di Nx, Jest con yarn, dotnet · comandi di avvio, test, preparazione | [5be502c2](../../examples/nx-examples/source.json) |
| [obytes/react-native-template-obytes](https://github.com/obytes/react-native-template-obytes) | `caso` | Mappa di Expo, Expo Router con pnpm · comandi di avvio, test, preparazione | [fd9b358e](../../examples/rn-template-obytes/source.json) |
| [open-telemetry/opentelemetry-cpp](https://github.com/open-telemetry/opentelemetry-cpp) | `caso` | Riferimento nei test di docker build | [test](../../tests/test_codebase_map_docker_build.py) |
| [open-telemetry/opentelemetry-demo](https://github.com/open-telemetry/opentelemetry-demo) | `caso` | Mappa di Entity Framework Core, ASP.NET Core con npm, go · comandi di avvio, test, preparazione | [b825c7c2](../../examples/otel-demo/source.json) |
| [openai/openai-node](https://github.com/openai/openai-node) | `caso` | Prova di riconoscimento dell’host di `openai` da un’espressione letterale | [c407729b](../../benchmarks/service-hosts/cases.json) |
| [OpenDigitalProductFactory/opendigitalproductfactory](https://github.com/OpenDigitalProductFactory/opendigitalproductfactory) | `caso` | Prova di riconoscimento dell’host di `github` da un’espressione nel sorgente | [2d690b90](../../benchmarks/service-hosts/cases.json) |
| [openfga/openfga](https://github.com/openfga/openfga) | `caso` | Mappa di gRPC, gRPC-Gateway con go · comandi di avvio, test, preparazione | [a6d23adb](../../examples/openfga/source.json) |
| [opengeos/GeoLibre](https://github.com/opengeos/GeoLibre) | `caso` | Mappa di Playwright, React con npm, cargo · comandi di avvio, test, preparazione | [70348afb](../../examples/geolibre/source.json) |
| [openssh/openssh-portable](https://github.com/openssh/openssh-portable) | `caso` | Riferimento nei test di secret formats | [test](../../tests/secret_formats.py) |
| [orhun/gpg-tui](https://github.com/orhun/gpg-tui) | `caso` | Mappa di Ratatui, GPGME con cargo · comandi di avvio, test, preparazione | [575dfc59](../../examples/gpg-tui/source.json) |
| [owncast/owncast](https://github.com/owncast/owncast) | `caso` | Mappa di chi, oapi-codegen con go, npm · comandi di avvio, test, preparazione | [b2c4e695](../../examples/owncast/source.json) |
| [palantir/blueprint](https://github.com/palantir/blueprint) | `caso` | Mappa di Nx, Lerna con pnpm · comandi di avvio, test, preparazione | [1cb05f06](../../examples/blueprint/source.json) |
| [pallets/itsdangerous](https://github.com/pallets/itsdangerous) | `caso` | Riferimento nei test di app | [test](../../tests/test_codebase_map_app.py) |
| [paperless-ngx/paperless-ngx](https://github.com/paperless-ngx/paperless-ngx) | `caso` | Pilota P · Mappa di Django, Django REST framework con uv, pnpm · comandi di avvio, test, preparazione | [c3fa454f](../../examples/paperless-ngx/source.json) |
| [PiniShv/MergeStory](https://github.com/PiniShv/MergeStory) | `caso` | Prova di riconoscimento dell’host di `openai` da un’espressione nel sorgente | [8558dbfc](../../benchmarks/service-hosts/cases.json) |
| [plausible/analytics](https://github.com/plausible/analytics) | `caso` | Mappa di Phoenix, Phoenix LiveView con mix, npm · comandi di avvio, test, preparazione | [012522e4](../../examples/plausible/source.json) |
| [pmndrs/zustand](https://github.com/pmndrs/zustand) | `caso` `indiretta` | Mappa di React con pnpm · comandi di avvio, test, preparazione · Pacchetto `zustand` | [5d66d53b](../../examples/zustand/source.json) · [viewer](../../viewer/package-lock.json) |
| [pocket-id/pocket-id](https://github.com/pocket-id/pocket-id) | `caso` | Mappa di SvelteKit, Svelte con pnpm, go · comandi di avvio, test, preparazione | [6f00a50b](../../examples/pocket-id/source.json) |
| [polarsource/polar](https://github.com/polarsource/polar) | `caso` | Mappa di Next.js, React con pnpm, uv · comandi di avvio, test, preparazione | [ee8e1c01](../../examples/polar/source.json) |
| [postalserver/postal](https://github.com/postalserver/postal) | `caso` | Mappa di Ruby on Rails, Puma con bundler · comandi di avvio, test, preparazione | [7cd8bf8f](../../examples/postal/source.json) |
| [PostgREST/postgrest](https://github.com/PostgREST/postgrest) | `caso` | Mappa di Warp, WAI con cabal, nix · comandi di avvio, test, preparazione | [ad018028](../../examples/postgrest/source.json) |
| [pot-app/pot-desktop](https://github.com/pot-app/pot-desktop) | `caso` | Mappa di React, Vite con pnpm, cargo · comandi di avvio, preparazione | [594d32ed](../../examples/pot-desktop/source.json) |
| [primer/react](https://github.com/primer/react) | `caso` | Mappa di React, Storybook con npm · comandi di avvio, test, preparazione | [ed62894b](../../examples/primer-react/source.json) |
| [psf/requests](https://github.com/psf/requests) | `caso` | Mappa di urllib3, pytest con setuptools · comandi di test, preparazione | [3c7baaa0](../../examples/requests/source.json) |
| [pyfa-org/Pyfa](https://github.com/pyfa-org/Pyfa) | `caso` | Mappa di wxPython, SQLAlchemy con uv · comandi di avvio, test, preparazione · GUI wxpython | [dd627f79](../../examples/pyfa/source.json) |
| [python-semver/python-semver](https://github.com/python-semver/python-semver) | `caso` `using` | Mappa di pytest, Sphinx con uv · comandi di avvio, test, preparazione · Confronto delle versioni semantiche `semver` | [b6e83e3e](../../examples/python-semver/source.json) · [motore](../../uv.lock) |
| [qarmin/czkawka](https://github.com/qarmin/czkawka) | `caso` | Mappa di Slint, GTK 4 con cargo, gradle · comandi di avvio, test, preparazione | [9945e352](../../examples/czkawka/source.json) |
| [qertis/telegram-bot-api-express](https://github.com/qertis/telegram-bot-api-express) | `caso` | Prova di riconoscimento dell’host di `telegram` da un’espressione nel sorgente | [af008e88](../../benchmarks/service-hosts/cases.json) |
| [quarkusio/quarkus-super-heroes](https://github.com/quarkusio/quarkus-super-heroes) | `caso` | Mappa di Quarkus, Quarkus REST con maven, npm · comandi di avvio, test, preparazione | [f2404b05](../../examples/quarkus-super-heroes/source.json) |
| [r0x0r/pywebview](https://github.com/r0x0r/pywebview) | `caso` | Mappa di Bottle, pytest con uv, npm · comandi di avvio, test, preparazione | [dbc7ad94](../../examples/pywebview-lib/source.json) |
| [radix-ui/themes](https://github.com/radix-ui/themes) | `caso` | Mappa di Next.js, React con pnpm · comandi di avvio, test, preparazione | [1faff10a](../../examples/radix-themes/source.json) |
| [ramseyroot/skeleton-crew](https://github.com/ramseyroot/skeleton-crew) | `caso` | Prova di riconoscimento dell’host di `telegram` da un’espressione nel sorgente | [59898825](../../benchmarks/service-hosts/cases.json) |
| [Ranchero-Software/NetNewsWire](https://github.com/Ranchero-Software/NetNewsWire) | `caso` | Mappa di AppKit, SwiftUI con xcodebuild, swift · comandi di avvio, test, preparazione | [43964754](../../examples/netnewswire/source.json) |
| [ratatui/ratatui](https://github.com/ratatui/ratatui) | `caso` | Mappa di Crossterm con cargo · comandi di avvio, test | [9ecdde77](../../examples/ratatui-lib/source.json) |
| [rawdash/rawdash](https://github.com/rawdash/rawdash) | `caso` | Prova di riconoscimento dell’host di `openai` da un’espressione nel sorgente | [5391ee01](../../benchmarks/service-hosts/cases.json) |
| [redromnon/iBackep](https://github.com/redromnon/iBackep) | `caso` | GUI flet | [ba80f594](../../benchmarks/gui-python/cases/ibackep/source.json) |
| [reflex-dev/reflex-chat](https://github.com/reflex-dev/reflex-chat) | `caso` | Mappa di Reflex con pip · comandi di avvio, preparazione | [b5c02280](../../examples/reflex-chat/source.json) |
| [reflex-dev/reflex-llm-examples](https://github.com/reflex-dev/reflex-llm-examples) | `caso` | Mappa di Reflex, Agno con pip · comandi di avvio, preparazione | [0aa66e00](../../examples/reflex-llm-examples/source.json) |
| [resend/react-email](https://github.com/resend/react-email) | `caso` | Mappa di Next.js, React con pnpm · comandi di avvio, test, preparazione | [02cbb444](../../examples/react-email/source.json) |
| [responsively-org/responsively-app](https://github.com/responsively-org/responsively-app) | `caso` | Mappa di Electron, React con yarn, npm · comandi di avvio, test, preparazione | [048d018d](../../examples/responsively-app/source.json) |
| [retifrav/tap-adql-sandbox](https://github.com/retifrav/tap-adql-sandbox) | `caso` | GUI dearpygui | [f5e16ddc](../../benchmarks/gui-python/cases/tap-adql-sandbox/source.json) |
| [rocksdanister/lively](https://github.com/rocksdanister/lively) | `caso` | Mappa di gRPC, ONNX Runtime con dotnet · comandi di avvio, preparazione | [25a0a5f4](../../examples/lively/source.json) |
| [sanderland/katrain](https://github.com/sanderland/katrain) | `caso` | GUI kivy | [b124f2ad](../../benchmarks/gui-python/cases/katrain/source.json) |
| [sandialabs/suncal](https://github.com/sandialabs/suncal) | `caso` | GUI mista pyqt6 | [1c3bb684](../../benchmarks/gui-python/cases/suncal/source.json) |
| [satnaing/astro-paper](https://github.com/satnaing/astro-paper) | `caso` | Mappa di Astro, Tailwind CSS con pnpm · comandi di avvio, preparazione | [4bc2dafa](../../examples/astro-paper/source.json) |
| [ShareX/ShareX](https://github.com/ShareX/ShareX) | `caso` | Mappa di Avalonia, SQLite con dotnet · comandi di avvio, test, preparazione | [9a806cad](../../examples/sharex/source.json) |
| [sharkdp/fd](https://github.com/sharkdp/fd) | `caso` | Mappa di clap con cargo · comandi di avvio, test, preparazione | [c74413f5](../../examples/fd/source.json) |
| [sindresorhus/caprine](https://github.com/sindresorhus/caprine) | `caso` | Mappa di Electron con npm · comandi di avvio, preparazione | [c3cbcf94](../../examples/caprine/source.json) |
| [sindresorhus/got](https://github.com/sindresorhus/got) | `caso` | Mappa di node:test, Express con npm · comandi di avvio, test, preparazione | [c196ad00](../../examples/got/source.json) |
| [sindresorhus/ora](https://github.com/sindresorhus/ora) | `caso` `using` | Mappa di node:test con npm · comandi di avvio, test, preparazione · Indicatori di avanzamento `ora` | [413994cb](../../examples/ora/source.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sissbruecker/linkding](https://github.com/sissbruecker/linkding) | `caso` | Mappa di Django, Django REST Framework con uv, npm · comandi di avvio, test, preparazione | [27b7303b](../../examples/linkding/source.json) |
| [softwaremill/bootzooka](https://github.com/softwaremill/bootzooka) | `caso` | Mappa di Tapir, Ox con sbt, yarn · comandi di avvio, test, preparazione | [b6028a08](../../examples/bootzooka/source.json) |
| [solidjs/solid-hackernews](https://github.com/solidjs/solid-hackernews) | `caso` | Mappa di SolidJS con pnpm · comandi di avvio, preparazione | [68add8eb](../../examples/solid-hackernews/source.json) |
| [sonnyp/Workbench](https://github.com/sonnyp/Workbench) | `caso` | Mappa di GTK, libadwaita con meson, npm · comandi di avvio, test, preparazione | [f5832a0e](../../examples/workbench-gtk/source.json) |
| [spring-petclinic/spring-petclinic-microservices](https://github.com/spring-petclinic/spring-petclinic-microservices) | `caso` | Mappa di Spring Boot, Spring Cloud Config con maven · comandi di avvio, test | [e8b747ab](../../examples/petclinic-microservices/source.json) |
| [spring-projects/spring-petclinic](https://github.com/spring-projects/spring-petclinic) | `caso` | Mappa di Spring Boot, Spring MVC con maven · comandi di avvio, test, preparazione | [500158f7](../../examples/spring-petclinic/source.json) |
| [square/javapoet](https://github.com/square/javapoet) | `caso` | Mappa di JUnit con maven · comandi di test | [b9017a95](../../examples/javapoet/source.json) |
| [squidowl/halloy](https://github.com/squidowl/halloy) | `caso` | Mappa di Iced, Tokio con cargo, bun · comandi di avvio, test, preparazione | [72450be0](../../examples/halloy/source.json) |
| [streamlit/demo-uber-nyc-pickups](https://github.com/streamlit/demo-uber-nyc-pickups) | `caso` | Mappa di Streamlit con pip · comandi di avvio, preparazione | [62fa70f5](../../examples/streamlit-uber-pickups/source.json) |
| [streamlit/llm-examples](https://github.com/streamlit/llm-examples) | `caso` | Mappa di Streamlit, LangChain con pip · comandi di avvio, test, preparazione | [7cf26074](../../examples/streamlit-llm-examples/source.json) |
| [SubtitleEdit/subtitleedit](https://github.com/SubtitleEdit/subtitleedit) | `caso` | Mappa di Avalonia, libmpv con dotnet · comandi di avvio, test, preparazione | [65e74c98](../../examples/subtitleedit/source.json) |
| [sveltejs/realworld](https://github.com/sveltejs/realworld) | `caso` | Mappa di SvelteKit, Svelte con pnpm · comandi di avvio, preparazione | [df796708](../../examples/sveltekit-realworld/source.json) |
| [sxyazi/yazi](https://github.com/sxyazi/yazi) | `caso` | Mappa di Ratatui, Tokio con cargo · comandi di avvio, test, preparazione | [80a63dd5](../../examples/yazi/source.json) |
| [symfony/demo](https://github.com/symfony/demo) | `caso` | Mappa di Symfony, Doctrine ORM con composer · comandi di avvio, test, preparazione | [f42980c6](../../examples/symfony-demo/source.json) |
| [Syncplay/syncplay](https://github.com/Syncplay/syncplay) | `caso` | GUI mista pyside6 | [49e2a1bf](../../benchmarks/gui-python/cases/syncplay/source.json) |
| [szabodanika/microbin](https://github.com/szabodanika/microbin) | `caso` | Mappa di Actix Web, Askama con cargo · comandi di avvio, test, preparazione | [52689241](../../examples/microbin/source.json) |
| [tajo/ladle](https://github.com/tajo/ladle) | `caso` | Mappa di React, Vite con npm · comandi di avvio, test, preparazione | [592a3fc3](../../examples/ladle/source.json) |
| [tconbeer/harlequin](https://github.com/tconbeer/harlequin) | `caso` | Mappa di Textual, Click con uv · comandi di avvio, test, preparazione | [96c2b011](../../examples/harlequin/source.json) |
| [telegraf/telegraf](https://github.com/telegraf/telegraf) | `caso` | Prova di riconoscimento dell’host di `telegram` da un’espressione letterale | [4fb0a27b](../../benchmarks/service-hosts/cases.json) |
| [teslamate-org/teslamate](https://github.com/teslamate-org/teslamate) | `caso` | Mappa di Phoenix, Phoenix LiveView con mix, npm · comandi di avvio, test, preparazione | [4f4cbfe2](../../examples/teslamate/source.json) |
| [Textualize/frogmouth](https://github.com/Textualize/frogmouth) | `caso` | Mappa di Textual con poetry · comandi di avvio, preparazione · controllo negativo textual | [15c3e85a](../../examples/frogmouth/source.json) |
| [Textualize/rich](https://github.com/Textualize/rich) | `caso` | Mappa di pytest, Sphinx con uv · comandi di avvio, test, preparazione | [3a109ccd](../../examples/rich/source.json) |
| [teydra/OpenAutark](https://github.com/teydra/OpenAutark) | `caso` | Prova di riconoscimento dell’host di `telegram` da un’espressione nel sorgente | [ce4b3938](../../benchmarks/service-hosts/cases.json) |
| [TheAxelander/OpenBudgeteer](https://github.com/TheAxelander/OpenBudgeteer) | `caso` | Mappa di ASP.NET Core, Blazor con dotnet · comandi di avvio, test, preparazione | [48eba085](../../examples/openbudgeteer/source.json) |
| [thomiceli/opengist](https://github.com/thomiceli/opengist) | `caso` | Mappa di Echo, GORM con go, npm · comandi di avvio, test, preparazione | [2acf3dae](../../examples/opengist/source.json) |
| [tilt-dev/tilt-avatars](https://github.com/tilt-dev/tilt-avatars) | `caso` | Mappa di Flask, React con pip, yarn · comandi di avvio, test, preparazione | [2223f74d](../../examples/tilt-example-microservices/source.json) |
| [tiny-craft/tiny-rdm](https://github.com/tiny-craft/tiny-rdm) | `caso` | Mappa di Wails, Gin con go, npm · comandi di avvio, preparazione | [c46b9934](../../examples/tiny-rdm/source.json) |
| [tokio-rs/axum](https://github.com/tokio-rs/axum) | `caso` `catalogo` | Mappa di Tower, Hyper con cargo · comandi di avvio, test, preparazione · Sito della voce `axum` nel registro dei servizi | [216d1aeb](../../examples/axum/source.json) · [registro](../../daodan/data/service-registry.json) |
| [TomSchimansky/CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) | `caso` | Mappa di Tkinter, setuptools con setuptools · comandi di test, preparazione | [33a77cb1](../../examples/customtkinter-lib/source.json) |
| [torakiki/pdfsam](https://github.com/torakiki/pdfsam) | `caso` | Mappa di JavaFX, Sejda con maven, msbuild · comandi di avvio, test, preparazione | [a47cd536](../../examples/pdfsam/source.json) |
| [tqdm/tqdm](https://github.com/tqdm/tqdm) | `caso` | Mappa dei moduli con pip · comandi di avvio, test, preparazione | [9cf5a12b](../../examples/tqdm/source.json) |
| [transmission/transmission](https://github.com/transmission/transmission) | `caso` | Mappa di Qt, Qt Test con cmake, npm · comandi di avvio, test, preparazione | [1a3c942d](../../examples/transmission/source.json) |
| [tw93/Pake](https://github.com/tw93/Pake) | `caso` | Mappa di Tauri, Tokio con pnpm, cargo · comandi di avvio, test, preparazione | [ba67529c](../../examples/pake/source.json) |
| [Tyrrrz/YoutubeDownloader](https://github.com/Tyrrrz/YoutubeDownloader) | `caso` | Mappa di Avalonia, CommunityToolkit.Mvvm con dotnet · comandi di avvio, preparazione | [1a082671](../../examples/youtube-downloader/source.json) |
| [umami-software/umami](https://github.com/umami-software/umami) | `caso` | Mappa di Next.js, React con pnpm · comandi di avvio, test, preparazione | [b18d5144](../../examples/umami/source.json) |
| [usebruno/bruno](https://github.com/usebruno/bruno) | `caso` | Mappa di Playwright, Jest con npm · comandi di avvio, test, preparazione | [ad05959d](../../examples/bruno/source.json) |
| [usememos/memos](https://github.com/usememos/memos) | `caso` | Mappa di Connect, gRPC con go, pnpm · comandi di avvio, test, preparazione | [509e41bd](../../examples/memos/source.json) |
| [vaadin/flow-crm-tutorial](https://github.com/vaadin/flow-crm-tutorial) | `caso` | Mappa di Vaadin Flow, Spring Boot con maven · comandi di avvio, test, preparazione | [801f6651](../../examples/vaadin-crm/source.json) |
| [vadimdemedes/ink](https://github.com/vadimdemedes/ink) | `caso` `catalogo` | Mappa di React, React Reconciler con npm · comandi di avvio, test, preparazione · Sito della voce `ink` nel registro dei servizi | [011b1d1e](../../examples/ink-lib/source.json) · [registro](../../daodan/data/service-registry.json) |
| [vercel/nextjs-subscription-payments](https://github.com/vercel/nextjs-subscription-payments) | `caso` | Mappa di Next.js, React con pnpm · comandi di avvio, preparazione | [bdd08132](../../examples/next-subscriptions/source.json) |
| [wagtail/bakerydemo](https://github.com/wagtail/bakerydemo) | `caso` | Mappa di Django, Wagtail con pip, npm · comandi di avvio, test, preparazione | [890285b9](../../examples/bakerydemo/source.json) |
| [wallabag/wallabag](https://github.com/wallabag/wallabag) | `caso` | Mappa di Symfony, Doctrine ORM con composer, yarn · comandi di avvio, test, preparazione | [15a90c68](../../examples/wallabag/source.json) |
| [wger-project/wger](https://github.com/wger-project/wger) | `caso` | Mappa di Django, Django REST framework con uv, npm · comandi di avvio, test, preparazione | [d4cc7d77](../../examples/wger/source.json) |
| [wikimedia/wikipedia-ios](https://github.com/wikimedia/wikipedia-ios) | `caso` | Mappa di SwiftUI, WebKit con xcode, swiftpm · comandi di avvio, test, preparazione | [13a5863a](../../examples/wikipedia-ios/source.json) |
| [wmalarski/qwik-city-movies](https://github.com/wmalarski/qwik-city-movies) | `caso` | Mappa di Qwik, Qwik City con pnpm · comandi di avvio, preparazione | [c7f122ff](../../examples/qwik-city-movies/source.json) |
| [Yeraze/meshmonitor](https://github.com/Yeraze/meshmonitor) | `caso` | Prova di riconoscimento dell’host di `github` da un’espressione nel sorgente | [06060d04](../../benchmarks/service-hosts/cases.json) |
| [yorukot/superfile](https://github.com/yorukot/superfile) | `caso` | Mappa di Bubble Tea, Astro con go, pnpm · comandi di avvio, test, preparazione | [59e64c57](../../examples/superfile/source.json) |
| [zhiyiYo/Fluent-M3U8](https://github.com/zhiyiYo/Fluent-M3U8) | `caso` | Mappa di PySide6, QFluentWidgets con pip · comandi di avvio, test, preparazione · GUI pyside6 | [b78f52cc](../../examples/fluent-m3u8/source.json) |
| [zigtools/zls](https://github.com/zigtools/zls) | `caso` | Mappa dei moduli con zig · comandi di avvio, test, preparazione | [37a0d598](../../examples/zls/source.json) |

## Voci del registro

| Repository | Classe | Uso in Daodan | Riferimento |
| --- | --- | --- | --- |
| [aceeric/desktop-kubernetes](https://github.com/aceeric/desktop-kubernetes) | `catalogo` | Sito della voce `desktop-kubernetes` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [agent-substrate/substrate](https://github.com/agent-substrate/substrate) | `catalogo` | Sito della voce `agent-substrate` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [anchore/grype](https://github.com/anchore/grype) | `catalogo` | Sito della voce `grype` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [aquasecurity/kube-bench](https://github.com/aquasecurity/kube-bench) | `catalogo` | Sito della voce `kube-bench` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [aquasecurity/kube-hunter](https://github.com/aquasecurity/kube-hunter) | `catalogo` | Sito della voce `kube-hunter` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [axolotl-ai-cloud/axolotl](https://github.com/axolotl-ai-cloud/axolotl) | `catalogo` | Sito della voce `axolotl` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [buzzfeed/sso](https://github.com/buzzfeed/sso) | `catalogo` | Sito della voce `sso` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [bytecodealliance/ComponentizeJS](https://github.com/bytecodealliance/ComponentizeJS) | `catalogo` | Sito della voce `componentize-js` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [bytecodealliance/javy](https://github.com/bytecodealliance/javy) | `catalogo` | Sito della voce `javy` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [bytecodealliance/wasm-micro-runtime](https://github.com/bytecodealliance/wasm-micro-runtime) | `catalogo` | Sito della voce `wamr` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [casbin/casbin](https://github.com/casbin/casbin) | `catalogo` | Sito della voce `casbin` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [chainguard-dev/kaniko](https://github.com/chainguard-dev/kaniko) | `catalogo` | Sito della voce `kaniko` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [chroma-core/chroma](https://github.com/chroma-core/chroma) | `catalogo` | Sito della voce `chroma` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [cilium/hubble](https://github.com/cilium/hubble) | `catalogo` | Sito della voce `hubble` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [cilium/tetragon](https://github.com/cilium/tetragon) | `catalogo` | Sito della voce `tetragon` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [container2wasm/container2wasm](https://github.com/container2wasm/container2wasm) | `catalogo` | Sito della voce `container2wasm` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [containerd/runwasi](https://github.com/containerd/runwasi) | `catalogo` | Sito della voce `runwasi` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [containers/composefs](https://github.com/containers/composefs) | `catalogo` | Sito della voce `composefs` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [containers/crun](https://github.com/containers/crun) | `catalogo` | Sito della voce `crun` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [cure53/DOMPurify](https://github.com/cure53/DOMPurify) | `catalogo` | Sito della voce `dompurify` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [cybozu-go/cke](https://github.com/cybozu-go/cke) | `catalogo` | Sito della voce `cybozu-kubernetes-engine` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [darksworm/argonaut](https://github.com/darksworm/argonaut) | `catalogo` | Sito della voce `argonaut` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [darxkies/k8s-tew](https://github.com/darxkies/k8s-tew) | `catalogo` | Sito della voce `kubernetes-the-easier-way` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [deepchecks/deepchecks](https://github.com/deepchecks/deepchecks) | `catalogo` | Sito della voce `deepchecks` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [distribution/distribution](https://github.com/distribution/distribution) | `catalogo` | Sito della voce `distribution` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [easzlab/kubeasz](https://github.com/easzlab/kubeasz) | `catalogo` | Sito della voce `kubeasz` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [eb-k8s/kubeaver](https://github.com/eb-k8s/kubeaver) | `catalogo` | Sito della voce `kubeaver` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [elastiflow/mermin](https://github.com/elastiflow/mermin) | `catalogo` | Sito della voce `mermin` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [fabric8io/kubernetes-client](https://github.com/fabric8io/kubernetes-client) | `catalogo` | Sito della voce `fabric8-kubernetes-client` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [FasterXML/jackson](https://github.com/FasterXML/jackson) | `catalogo` | Sito della voce `jackson` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [fdehau/tui-rs](https://github.com/fdehau/tui-rs) | `catalogo` | Sito della voce `tui-rs` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [flannel-io/flannel](https://github.com/flannel-io/flannel) | `catalogo` | Sito della voce `flannel` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [gofiber/fiber](https://github.com/gofiber/fiber) | `catalogo` | Sito della voce `fiber` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [GoogleChromeLabs/asyncify](https://github.com/GoogleChromeLabs/asyncify) | `catalogo` | Sito della voce `asyncify` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [guidance-ai/guidance](https://github.com/guidance-ai/guidance) | `catalogo` | Sito della voce `guidance` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [hyperlight-dev/hyperlight](https://github.com/hyperlight-dev/hyperlight) | `catalogo` | Sito della voce `hyperlight` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [hyscale/hyscale](https://github.com/hyscale/hyscale#readme) | `catalogo` | Sito della voce `hyscale` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [influxdata/influxdb](https://github.com/influxdata/influxdb) | `catalogo` | Sito della voce `influxdb` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [ipvm-wg/homestar](https://github.com/ipvm-wg/homestar) | `catalogo` | Sito della voce `homestar` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [JetBrains/Exposed](https://github.com/JetBrains/Exposed) | `catalogo` | Sito della voce `exposed` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [jmoiron/sqlx](https://github.com/jmoiron/sqlx) | `catalogo` | Sito della voce `sqlx-go` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [kelseyhightower/nocode](https://github.com/kelseyhightower/nocode) | `catalogo` | Sito della voce `no-code` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [knix-microfunctions/knix](https://github.com/knix-microfunctions/knix?tab=readme-ov-file) | `catalogo` | Sito della voce `knix` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [Kotlin/kotlinx.serialization](https://github.com/Kotlin/kotlinx.serialization) | `catalogo` | Sito della voce `kotlinx-serialization` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [kubeflow/model-registry](https://github.com/kubeflow/model-registry) | `catalogo` | Sito della voce `kubeflow-model-registry` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [kubeflow/spark-operator](https://github.com/kubeflow/spark-operator) | `catalogo` | Sito della voce `kubeflow-spark-operator` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [kuberhealthy/kuberhealthy](https://github.com/kuberhealthy/kuberhealthy) | `catalogo` | Sito della voce `kuberhealthy` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [kubernetes-sigs/kind](https://github.com/kubernetes-sigs/kind) | `catalogo` | Sito della voce `kind` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [kubewharf/godel-scheduler](https://github.com/kubewharf/godel-scheduler) | `catalogo` | Sito della voce `godel-scheduler` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [kubewharf/kubeadmiral](https://github.com/kubewharf/kubeadmiral) | `catalogo` | Sito della voce `kubeadmiral` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [kubewharf/kubebrain](https://github.com/kubewharf/kubebrain) | `catalogo` | Sito della voce `kubebrain` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [kubewharf/kubegateway](https://github.com/kubewharf/kubegateway) | `catalogo` | Sito della voce `kubegateway` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [langfuse/langfuse](https://github.com/langfuse/langfuse) | `catalogo` | Sito della voce `langfuse` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [linki/chaoskube](https://github.com/linki/chaoskube) | `catalogo` | Sito della voce `chaoskube` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [linuxkit/linuxkit](https://github.com/linuxkit/linuxkit) | `catalogo` | Sito della voce `linuxkit` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [llmmanorg/llmman](https://github.com/llmmanorg/llmman) | `catalogo` | Sito della voce `llmman` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [loft-sh/kiosk](https://github.com/loft-sh/kiosk) | `catalogo` | Sito della voce `kiosk` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [loggie-io/loggie](https://github.com/loggie-io/loggie) | `catalogo` | Sito della voce `loggie` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [lucky-sideburn/kubeinvaders](https://github.com/lucky-sideburn/kubeinvaders) | `catalogo` | Sito della voce `kubeinvaders` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [megaease/easeagent](https://github.com/megaease/easeagent) | `catalogo` | Sito della voce `easeagent` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [Metarget/metarget](https://github.com/Metarget/metarget) | `catalogo` | Sito della voce `metarget` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [microsoft/DeepSpeed](https://github.com/microsoft/DeepSpeed) | `catalogo` | Sito della voce `deepspeed` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [microsoft/vscode-wasm](https://github.com/microsoft/vscode-wasm) | `catalogo` | Sito della voce `vscode-wasm` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [midwayjs/midway](https://github.com/midwayjs/midway) | `catalogo` | Sito della voce `midway-serverless` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [modelpack/model-spec](https://github.com/modelpack/model-spec) | `catalogo` | Sito della voce `modelpack` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [motdotla/node-lambda](https://github.com/motdotla/node-lambda) | `catalogo` | Sito della voce `node-lambda` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [nestybox/sysbox](https://github.com/nestybox/sysbox) | `catalogo` | Sito della voce `sysbox` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [Netflix/eureka](https://github.com/Netflix/eureka) | `catalogo` | Sito della voce `netflix-eureka` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [Netflix/zuul](https://github.com/Netflix/zuul) | `catalogo` | Sito della voce `netflix-zuul` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [NexClipper/NexClipper](https://github.com/NexClipper/NexClipper?tab=readme-ov-file) | `catalogo` | Sito della voce `nexclipper` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [NVIDIA/Megatron-LM](https://github.com/NVIDIA/Megatron-LM) | `catalogo` | Sito della voce `megatron-lm` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [NVIDIA/nccl](https://github.com/NVIDIA/nccl) | `catalogo` | Sito della voce `nccl` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [oapi-codegen/oapi-codegen](https://github.com/oapi-codegen/oapi-codegen) | `catalogo` | Sito della voce `oapi-codegen` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [open-falcon/falcon-plus](https://github.com/open-falcon/falcon-plus) | `catalogo` | Sito della voce `falcon` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [pgvector/pgvector](https://github.com/pgvector/pgvector) | `catalogo` | Sito della voce `pgvector` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [philippemerle/KubeDiagrams](https://github.com/philippemerle/KubeDiagrams) | `catalogo` | Sito della voce `kubediagrams` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [powerfulseal/powerfulseal](https://github.com/powerfulseal/powerfulseal) | `catalogo` | Sito della voce `powerfulseal` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [qiniu/qmgo](https://github.com/qiniu/qmgo) | `catalogo` | Sito della voce `qmgo` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [rails/solid_queue](https://github.com/rails/solid_queue) | `catalogo` | Sito della voce `solid-queue` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [rancher/k3k](https://github.com/rancher/k3k) | `catalogo` | Sito della voce `k3k` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [ray-project/kuberay](https://github.com/ray-project/kuberay) | `catalogo` | Sito della voce `kuberay` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [rkt/rkt](https://github.com/rkt/rkt) | `catalogo` | Sito della voce `rkt` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [rohitg00/kubectl-mcp-server](https://github.com/rohitg00/kubectl-mcp-server) | `catalogo` | Sito della voce `kubectl-mcp-server` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [runsidekick/sidekick](https://github.com/runsidekick/sidekick) | `catalogo` | Sito della voce `sidekick` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [scylladb/scylladb](https://github.com/scylladb/scylladb) | `catalogo` | Sito della voce `scylladb` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [second-state/dapr-sdk-wasmedge](https://github.com/second-state/dapr-sdk-wasmedge) | `catalogo` | Sito della voce `dapr-sdk` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [second-state/wasmedge-quickjs](https://github.com/second-state/wasmedge-quickjs) | `catalogo` | Sito della voce `wasmedge-quickjs` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [second-state/witc](https://github.com/second-state/witc) | `catalogo` | Sito della voce `witc` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [SlimPlanet/SlimFaas](https://github.com/SlimPlanet/SlimFaas) | `catalogo` | Sito della voce `slimfaas` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [sogou/srpc](https://github.com/sogou/srpc) | `catalogo` | Sito della voce `srpc` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [sogou/workflow](https://github.com/sogou/workflow) | `catalogo` | Sito della voce `sogou-c-workflow` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [spf13/viper](https://github.com/spf13/viper) | `catalogo` | Sito della voce `viper` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [sqlc-dev/sqlc](https://github.com/sqlc-dev/sqlc) | `catalogo` | Sito della voce `sqlc` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [statelyai/xstate](https://github.com/statelyai/xstate) | `catalogo` | Sito della voce `xstate` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [stretchr/testify](https://github.com/stretchr/testify) | `catalogo` | Sito della voce `testify` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [teamcapybara/capybara](https://github.com/teamcapybara/capybara) | `catalogo` | Sito della voce `capybara` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [tessi/wasmex](https://github.com/tessi/wasmex) | `catalogo` | Sito della voce `wasmex` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [typestack/class-transformer](https://github.com/typestack/class-transformer) | `catalogo` | Sito della voce `class-transformer` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [typestack/class-validator](https://github.com/typestack/class-validator) | `catalogo` | Sito della voce `class-validator` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [urfave/cli](https://github.com/urfave/cli) | `catalogo` | Sito della voce `urfave-cli` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [uselagoon/lagoon](https://github.com/uselagoon/lagoon) | `catalogo` | Sito della voce `lagoon` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [vm-api/vm-api](https://github.com/vm-api/vm-api) | `catalogo` | Sito della voce `vmapi` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [wasm3/wasm3](https://github.com/wasm3/wasm3) | `catalogo` | Sito della voce `wasm3` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [wasmerio/vscode-wasm](https://github.com/wasmerio/vscode-wasm) | `catalogo` | Sito della voce `vscode-wasm-extension` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [wasmerio/wai](https://github.com/wasmerio/wai) | `catalogo` | Sito della voce `wai` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [WebAssembly/binaryen](https://github.com/WebAssembly/binaryen) | `catalogo` | Sito della voce `binaryen` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [WebAssembly/wabt](https://github.com/WebAssembly/wabt) | `catalogo` | Sito della voce `wabt` nel registro dei servizi · Sito della voce `wasm2c` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [WebAssembly/wasi-logging](https://github.com/WebAssembly/wasi-logging) | `catalogo` | Sito della voce `wasi-logging` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |
| [youki-dev/youki](https://github.com/youki-dev/youki) | `catalogo` | Sito della voce `youki-wasm` nel registro dei servizi | [registro](../../daodan/data/service-registry.json) |

## Dipendenze indirette

La colonna finale collega i lockfile del motore Python, del desktop, del viewer, di Stack Analyzer e degli analizzatori CSS, oppure il manifesto Go del lettore Dockerfile.

| Repository | Classe | Uso in Daodan | Riferimento |
| --- | --- | --- | --- |
| [7rulnik/source-map-js](https://github.com/7rulnik/source-map-js) | `indiretta` | Pacchetto `source-map-js` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [A11yance/aria-query](https://github.com/A11yance/aria-query) | `indiretta` | Pacchetto `aria-query` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [A11yance/axobject-query](https://github.com/A11yance/axobject-query) | `indiretta` | Pacchetto `axobject-query` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [acornjs/acorn](https://github.com/acornjs/acorn) | `indiretta` | Pacchetto `acorn` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [acornjs/acorn-jsx](https://github.com/acornjs/acorn-jsx) | `indiretta` | Pacchetto `acorn-jsx` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [Actyx/sync_wrapper](https://github.com/Actyx/sync_wrapper) | `indiretta` | Pacchetto `sync_wrapper` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [adobe/css-tools](https://github.com/adobe/css-tools) | `indiretta` | Pacchetto `@adobe/css-tools` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [adobe/react-spectrum](https://github.com/adobe/react-spectrum) | `indiretta` | Pacchetti `@internationalized/date`, `@internationalized/number` | [viewer](../../viewer/package-lock.json) |
| [agext/levenshtein](https://github.com/agext/levenshtein) | `indiretta` | Pacchetto `agext/levenshtein` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [agnivade/levenshtein](https://github.com/agnivade/levenshtein) | `indiretta` | Pacchetto `agnivade/levenshtein` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [agronholm/anyio](https://github.com/agronholm/anyio) | `indiretta` | Pacchetto `anyio` | [motore](../../uv.lock) |
| [ajv-validator/ajv](https://github.com/ajv-validator/ajv) | `indiretta` | Pacchetto `ajv` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [alexeyraspopov/picocolors](https://github.com/alexeyraspopov/picocolors) | `indiretta` | Pacchetto `picocolors` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [alexreardon/tiny-invariant](https://github.com/alexreardon/tiny-invariant) | `indiretta` | Pacchetto `tiny-invariant` | [viewer](../../viewer/package-lock.json) |
| [AltF02/x11-rs](https://github.com/AltF02/x11-rs) | `indiretta` | Pacchetti `x11`, `x11-dl` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [Amanieu/parking_lot](https://github.com/Amanieu/parking_lot) | `indiretta` | Pacchetti `lock_api`, `parking_lot`, `parking_lot_core` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [ampproject/remapping](https://github.com/ampproject/remapping) | `indiretta` | Pacchetto `@ampproject/remapping` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [annotated-types/annotated-types](https://github.com/annotated-types/annotated-types) | `indiretta` | Pacchetto `annotated-types` | [motore](../../uv.lock) |
| [antfu/strip-literal](https://github.com/antfu/strip-literal) | `indiretta` | Pacchetto `strip-literal` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [apparentlymart/go-cidr](https://github.com/apparentlymart/go-cidr) | `indiretta` | Pacchetto `apparentlymart/go-cidr` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [apparentlymart/go-textseg](https://github.com/apparentlymart/go-textseg) | `indiretta` | Pacchetto `apparentlymart/go-textseg/v15` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [AriPerkkio/ast-v8-to-istanbul](https://github.com/AriPerkkio/ast-v8-to-istanbul) | `indiretta` | Pacchetto `ast-v8-to-istanbul` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [asaskevich/govalidator](https://github.com/asaskevich/govalidator) | `indiretta` | Pacchetto `asaskevich/govalidator` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [ashtuchkin/iconv-lite](https://github.com/ashtuchkin/iconv-lite) | `indiretta` | Pacchetto `iconv-lite` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [aws/aws-sdk-go-v2](https://github.com/aws/aws-sdk-go-v2) | `indiretta` | Pacchetti `aws/aws-sdk-go-v2`, `aws/aws-sdk-go-v2/config`, `aws/aws-sdk-go-v2/credentials` e altri 10 | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [aws/smithy-go](https://github.com/aws/smithy-go) | `indiretta` | Pacchetto `aws/smithy-go` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [azat-io/eslint-plugin-perfectionist](https://github.com/azat-io/eslint-plugin-perfectionist) | `indiretta` | Pacchetto `eslint-plugin-perfectionist` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [Azure/go-ansiterm](https://github.com/Azure/go-ansiterm) | `indiretta` | Pacchetto `Azure/go-ansiterm` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [bcoe/v8-coverage](https://github.com/bcoe/v8-coverage) | `indiretta` | Pacchetto `@bcoe/v8-coverage` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [benmccann/esm-env](https://github.com/benmccann/esm-env) | `indiretta` | Pacchetto `esm-env` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [bitflags/bitflags](https://github.com/bitflags/bitflags) | `indiretta` | Pacchetto `bitflags` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [bkchr/proc-macro-crate](https://github.com/bkchr/proc-macro-crate) | `indiretta` | Pacchetto `proc-macro-crate` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [blakeembrey/pluralize](https://github.com/blakeembrey/pluralize) | `indiretta` | Pacchetto `pluralize` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [blang/semver](https://github.com/blang/semver) | `indiretta` | Pacchetto `blang/semver` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [bluss/scopeguard](https://github.com/bluss/scopeguard) | `indiretta` | Pacchetto `scopeguard` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [bojand/infer](https://github.com/bojand/infer) | `indiretta` | Pacchetto `infer` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [Brendonovich/swift-rs](https://github.com/Brendonovich/swift-rs) | `indiretta` | Pacchetto `swift-rs` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [broofa/node-mime](https://github.com/broofa/node-mime) | `indiretta` | Pacchetto `mime` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [browserify/resolve](https://github.com/browserify/resolve) | `indiretta` | Pacchetto `resolve` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [browserslist/browserslist](https://github.com/browserslist/browserslist) | `indiretta` | Pacchetto `browserslist` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [browserslist/caniuse-lite](https://github.com/browserslist/caniuse-lite) | `indiretta` | Pacchetto `caniuse-lite` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [browserslist/update-db](https://github.com/browserslist/update-db) | `indiretta` | Pacchetto `update-browserslist-db` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [BurntSushi/aho-corasick](https://github.com/BurntSushi/aho-corasick) | `indiretta` | Pacchetto `aho-corasick` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [BurntSushi/byteorder](https://github.com/BurntSushi/byteorder) | `indiretta` | Pacchetto `byteorder` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [BurntSushi/jiff](https://github.com/BurntSushi/jiff) | `indiretta` | Pacchetti `jiff`, `jiff-core`, `jiff-static` e altri 2 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [BurntSushi/memchr](https://github.com/BurntSushi/memchr) | `indiretta` | Pacchetto `memchr` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [BurntSushi/same-file](https://github.com/BurntSushi/same-file) | `indiretta` | Pacchetto `same-file` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [BurntSushi/walkdir](https://github.com/BurntSushi/walkdir) | `indiretta` | Pacchetto `walkdir` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [BurntSushi/winapi-util](https://github.com/BurntSushi/winapi-util) | `indiretta` | Pacchetto `winapi-util` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [bytecodealliance/rustix](https://github.com/bytecodealliance/rustix) | `indiretta` | Pacchetto `rustix` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [bytecodealliance/target-lexicon](https://github.com/bytecodealliance/target-lexicon) | `indiretta` | Pacchetto `target-lexicon` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [bytecodealliance/wasi-rs](https://github.com/bytecodealliance/wasi-rs) | `indiretta` | Pacchetti `wasi`, `wasip2` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [bytecodealliance/wit-bindgen](https://github.com/bytecodealliance/wit-bindgen) | `indiretta` `catalogo` | Pacchetto `wit-bindgen` · Sito della voce `wit-bindgen` nel registro dei servizi | [desktop](../../apps/desktop/src-tauri/Cargo.lock) · [registro](../../daodan/data/service-registry.json) |
| [camino-rs/camino](https://github.com/camino-rs/camino) | `indiretta` | Pacchetto `camino` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [cenkalti/backoff](https://github.com/cenkalti/backoff) | `indiretta` | Pacchetto `cenkalti/backoff/v5` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [cespare/xxhash](https://github.com/cespare/xxhash) | `indiretta` | Pacchetto `cespare/xxhash/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [chaijs/assertion-error](https://github.com/chaijs/assertion-error) | `indiretta` | Pacchetto `assertion-error` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [chaijs/chai](https://github.com/chaijs/chai) | `indiretta` | Pacchetto `chai` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [chaijs/check-error](https://github.com/chaijs/check-error) | `indiretta` | Pacchetto `check-error` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [chaijs/deep-eql](https://github.com/chaijs/deep-eql) | `indiretta` | Pacchetto `deep-eql` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [chaijs/loupe](https://github.com/chaijs/loupe) | `indiretta` | Pacchetto `loupe` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [chaijs/pathval](https://github.com/chaijs/pathval) | `indiretta` | Pacchetto `pathval` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [chakra-ui/ark](https://github.com/chakra-ui/ark) | `indiretta` | Pacchetto `@ark-ui/react` | [viewer](../../viewer/package-lock.json) |
| [chakra-ui/zag](https://github.com/chakra-ui/zag) | `indiretta` | Pacchetti `@zag-js/accordion`, `@zag-js/anatomy`, `@zag-js/angle-slider` e altri 74 | [viewer](../../viewer/package-lock.json) |
| [chalk/ansi-regex](https://github.com/chalk/ansi-regex) | `indiretta` | Pacchetto `ansi-regex` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [chalk/ansi-styles](https://github.com/chalk/ansi-styles) | `indiretta` | Pacchetto `ansi-styles` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [chalk/strip-ansi](https://github.com/chalk/strip-ansi) | `indiretta` | Pacchetto `strip-ansi` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [chalk/supports-color](https://github.com/chalk/supports-color) | `indiretta` | Pacchetto `supports-color` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [chalk/wrap-ansi](https://github.com/chalk/wrap-ansi) | `indiretta` | Pacchetto `wrap-ansi` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [ChALkeR/safer-buffer](https://github.com/ChALkeR/safer-buffer) | `indiretta` | Pacchetto `safer-buffer` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [chanced/jsonptr](https://github.com/chanced/jsonptr) | `indiretta` | Pacchetto `jsonptr` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [chicoxyzzy/node-releases](https://github.com/chicoxyzzy/node-releases) | `indiretta` | Pacchetto `node-releases` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [chippers/serialize-to-javascript](https://github.com/chippers/serialize-to-javascript) | `indiretta` | Pacchetti `serialize-to-javascript`, `serialize-to-javascript-impl` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [ChrisDenton/static_vcruntime](https://github.com/ChrisDenton/static_vcruntime) | `indiretta` | Pacchetto `static_vcruntime` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [chronotope/chrono](https://github.com/chronotope/chrono) | `indiretta` | Pacchetto `chrono` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [clauderic/dnd-kit](https://github.com/clauderic/dnd-kit) | `indiretta` | Pacchetti `@dnd-kit/accessibility`, `@dnd-kit/core`, `@dnd-kit/sortable` e altri 1 | [viewer](../../viewer/package-lock.json) |
| [clipperhouse/uax29](https://github.com/clipperhouse/uax29) | `indiretta` | Pacchetto `clipperhouse/uax29/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [cloudflare/circl](https://github.com/cloudflare/circl) | `indiretta` | Pacchetto `cloudflare/circl` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [codemirror/autocomplete](https://code.haverbeke.berlin/codemirror/autocomplete) | `indiretta` | Pacchetto `@codemirror/autocomplete` | [viewer](../../viewer/package-lock.json) |
| [codemirror/commands](https://code.haverbeke.berlin/codemirror/commands) | `indiretta` | Pacchetto `@codemirror/commands` | [viewer](../../viewer/package-lock.json) |
| [codemirror/lang-css](https://github.com/codemirror/lang-css) | `indiretta` | Pacchetto `@codemirror/lang-css` | [viewer](../../viewer/package-lock.json) |
| [codemirror/lang-html](https://code.haverbeke.berlin/codemirror/lang-html) | `indiretta` | Pacchetto `@codemirror/lang-html` | [viewer](../../viewer/package-lock.json) |
| [codemirror/lang-javascript](https://github.com/codemirror/lang-javascript) | `indiretta` | Pacchetto `@codemirror/lang-javascript` | [viewer](../../viewer/package-lock.json) |
| [codemirror/lang-json](https://github.com/codemirror/lang-json) | `indiretta` | Pacchetto `@codemirror/lang-json` | [viewer](../../viewer/package-lock.json) |
| [codemirror/lang-markdown](https://code.haverbeke.berlin/codemirror/lang-markdown) | `indiretta` | Pacchetto `@codemirror/lang-markdown` | [viewer](../../viewer/package-lock.json) |
| [codemirror/lang-python](https://github.com/codemirror/lang-python) | `indiretta` | Pacchetto `@codemirror/lang-python` | [viewer](../../viewer/package-lock.json) |
| [codemirror/lang-rust](https://github.com/codemirror/lang-rust) | `indiretta` | Pacchetto `@codemirror/lang-rust` | [viewer](../../viewer/package-lock.json) |
| [codemirror/language](https://code.haverbeke.berlin/codemirror/language) | `indiretta` | Pacchetto `@codemirror/language` | [viewer](../../viewer/package-lock.json) |
| [codemirror/lint](https://code.haverbeke.berlin/codemirror/lint) | `indiretta` | Pacchetto `@codemirror/lint` | [viewer](../../viewer/package-lock.json) |
| [codemirror/search](https://code.haverbeke.berlin/codemirror/search) | `indiretta` | Pacchetto `@codemirror/search` | [viewer](../../viewer/package-lock.json) |
| [codemirror/state](https://code.haverbeke.berlin/codemirror/state) | `indiretta` | Pacchetto `@codemirror/state` | [viewer](../../viewer/package-lock.json) |
| [codemirror/streamparser](https://code.haverbeke.berlin/codemirror/streamparser) | `indiretta` | Pacchetto `@codemirror/streamparser` | [viewer](../../viewer/package-lock.json) |
| [codemirror/view](https://code.haverbeke.berlin/codemirror/view) | `indiretta` | Pacchetto `@codemirror/view` | [viewer](../../viewer/package-lock.json) |
| [colorjs/color-name](https://github.com/colorjs/color-name) | `indiretta` | Pacchetto `color-name` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [comex/rust-shlex](https://github.com/comex/rust-shlex) | `indiretta` | Pacchetto `shlex` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [contain-rs/bit-vec](https://github.com/contain-rs/bit-vec) | `indiretta` | Pacchetti `bit-set`, `bit-vec` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [containerd/console](https://github.com/containerd/console) | `indiretta` | Pacchetto `containerd/console` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [containerd/containerd](https://github.com/containerd/containerd) | `indiretta` | Pacchetti `containerd/containerd/api`, `containerd/containerd/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [containerd/continuity](https://github.com/containerd/continuity) | `indiretta` | Pacchetto `containerd/continuity` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [containerd/errdefs](https://github.com/containerd/errdefs) | `indiretta` | Pacchetti `containerd/errdefs`, `containerd/errdefs/pkg` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [containerd/log](https://github.com/containerd/log) | `indiretta` | Pacchetti `containerd/log`, `containerd/log/otel` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [containerd/platforms](https://github.com/containerd/platforms) | `indiretta` | Pacchetto `containerd/platforms` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [containerd/ttrpc](https://github.com/containerd/ttrpc) | `indiretta` | Pacchetto `containerd/ttrpc` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [containerd/typeurl](https://github.com/containerd/typeurl) | `indiretta` | Pacchetto `containerd/typeurl/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [crate-py/rpds](https://github.com/crate-py/rpds) | `indiretta` | Pacchetto `rpds-py` | [motore](../../uv.lock) |
| [CreepySkeleton/proc-macro-error](https://gitlab.com/CreepySkeleton/proc-macro-error) | `indiretta` | Pacchetti `proc-macro-error`, `proc-macro-error-attr` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [crossbeam-rs/crossbeam](https://github.com/crossbeam-rs/crossbeam) | `indiretta` | Pacchetti `crossbeam-channel`, `crossbeam-utils` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [cuviper/autocfg](https://github.com/cuviper/autocfg) | `indiretta` | Pacchetto `autocfg` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [cyberphone/json-canonicalization](https://github.com/cyberphone/json-canonicalization) | `indiretta` | Pacchetto `cyberphone/json-canonicalization` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [d3/d3-array](https://github.com/d3/d3-array) | `indiretta` | Pacchetto `d3-array` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-color](https://github.com/d3/d3-color) | `indiretta` | Pacchetto `d3-color` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-dispatch](https://github.com/d3/d3-dispatch) | `indiretta` | Pacchetto `d3-dispatch` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-drag](https://github.com/d3/d3-drag) | `indiretta` | Pacchetto `d3-drag` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-ease](https://github.com/d3/d3-ease) | `indiretta` | Pacchetto `d3-ease` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-format](https://github.com/d3/d3-format) | `indiretta` | Pacchetto `d3-format` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-interpolate](https://github.com/d3/d3-interpolate) | `indiretta` | Pacchetto `d3-interpolate` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-path](https://github.com/d3/d3-path) | `indiretta` | Pacchetto `d3-path` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-scale](https://github.com/d3/d3-scale) | `indiretta` | Pacchetto `d3-scale` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-selection](https://github.com/d3/d3-selection) | `indiretta` | Pacchetto `d3-selection` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-shape](https://github.com/d3/d3-shape) | `indiretta` | Pacchetto `d3-shape` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-time](https://github.com/d3/d3-time) | `indiretta` | Pacchetto `d3-time` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-time-format](https://github.com/d3/d3-time-format) | `indiretta` | Pacchetto `d3-time-format` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-timer](https://github.com/d3/d3-timer) | `indiretta` | Pacchetto `d3-timer` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-transition](https://github.com/d3/d3-transition) | `indiretta` | Pacchetto `d3-transition` | [viewer](../../viewer/package-lock.json) |
| [d3/d3-zoom](https://github.com/d3/d3-zoom) | `indiretta` | Pacchetto `d3-zoom` | [viewer](../../viewer/package-lock.json) |
| [dagrejs/dagre](https://github.com/dagrejs/dagre) | `indiretta` | Pacchetto `@dagrejs/dagre` | [viewer](../../viewer/package-lock.json) |
| [dagrejs/graphlib](https://github.com/dagrejs/graphlib) | `indiretta` | Pacchetto `@dagrejs/graphlib` | [viewer](../../viewer/package-lock.json) |
| [dai-shi/proxy-compare](https://github.com/dai-shi/proxy-compare) | `indiretta` | Pacchetto `proxy-compare` | [viewer](../../viewer/package-lock.json) |
| [dai-shi/proxy-memoize](https://github.com/dai-shi/proxy-memoize) | `indiretta` | Pacchetto `proxy-memoize` | [viewer](../../viewer/package-lock.json) |
| [daxpedda/web-time](https://github.com/daxpedda/web-time) | `indiretta` | Pacchetto `web-time` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [debug-js/debug](https://github.com/debug-js/debug) | `indiretta` | Pacchetto `debug` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [decred/dcrd](https://github.com/decred/dcrd) | `indiretta` | Pacchetto `decred/dcrd/dcrec/secp256k1/v4` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [denoland/rust-urlpattern](https://github.com/denoland/rust-urlpattern) | `indiretta` | Pacchetto `urlpattern` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [Diggsey/rust-field-offset](https://github.com/Diggsey/rust-field-offset) | `indiretta` | Pacchetto `field-offset` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [digitorus/pkcs7](https://github.com/digitorus/pkcs7) | `indiretta` | Pacchetto `digitorus/pkcs7` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [digitorus/timestamp](https://github.com/digitorus/timestamp) | `indiretta` | Pacchetto `digitorus/timestamp` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [dirs-dev/dirs-sys-rs](https://github.com/dirs-dev/dirs-sys-rs) | `indiretta` | Pacchetto `dirs-sys` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dirs/dirs-rs](https://codeberg.org/dirs/dirs-rs) | `indiretta` | Pacchetto `dirs` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [diwic/dbus-rs](https://github.com/diwic/dbus-rs) | `indiretta` | Pacchetti `dbus`, `libdbus-sys` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [djc/rustc-version-rs](https://github.com/djc/rustc-version-rs) | `indiretta` | Pacchetto `rustc_version` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [DmitrySoshnikov/regexp-tree](https://github.com/DmitrySoshnikov/regexp-tree) | `indiretta` | Pacchetto `regexp-tree` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [docker/cli-docs-tool](https://github.com/docker/cli-docs-tool) | `indiretta` | Pacchetto `docker/cli-docs-tool` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [docker/docker](https://github.com/docker/docker) | `indiretta` | Pacchetto `docker/docker` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [docker/docker-credential-helpers](https://github.com/docker/docker-credential-helpers) | `indiretta` | Pacchetto `docker/docker-credential-helpers` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [docker/go-connections](https://github.com/docker/go-connections) | `indiretta` | Pacchetto `docker/go-connections` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [docker/go-units](https://github.com/docker/go-units) | `indiretta` | Pacchetto `docker/go-units` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [dockview/dockview](https://github.com/dockview/dockview) | `indiretta` | Pacchetti `dockview`, `dockview-core`, `dockview-react` | [viewer](../../viewer/package-lock.json) |
| [dominictarr/json-buffer](https://github.com/dominictarr/json-buffer) | `indiretta` | Pacchetto `json-buffer` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [dropbox/rust-alloc-no-stdlib](https://github.com/dropbox/rust-alloc-no-stdlib) | `indiretta` | Pacchetti `alloc-no-stdlib`, `alloc-stdlib` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dropbox/rust-brotli](https://github.com/dropbox/rust-brotli) | `indiretta` | Pacchetto `brotli` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dropbox/rust-brotli-decompressor](https://github.com/dropbox/rust-brotli-decompressor) | `indiretta` | Pacchetto `brotli-decompressor` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/anyhow](https://github.com/dtolnay/anyhow) | `indiretta` | Pacchetto `anyhow` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/dtoa](https://github.com/dtolnay/dtoa) | `indiretta` | Pacchetto `dtoa` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/dyn-clone](https://github.com/dtolnay/dyn-clone) | `indiretta` | Pacchetto `dyn-clone` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/erased-serde](https://github.com/dtolnay/erased-serde) | `indiretta` | Pacchetto `erased-serde` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/itoa](https://github.com/dtolnay/itoa) | `indiretta` | Pacchetto `itoa` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/proc-macro2](https://github.com/dtolnay/proc-macro2) | `indiretta` | Pacchetto `proc-macro2` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/quote](https://github.com/dtolnay/quote) | `indiretta` | Pacchetto `quote` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/ref-cast](https://github.com/dtolnay/ref-cast) | `indiretta` | Pacchetti `ref-cast`, `ref-cast-impl` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/rustversion](https://github.com/dtolnay/rustversion) | `indiretta` | Pacchetto `rustversion` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/serde-repr](https://github.com/dtolnay/serde-repr) | `indiretta` | Pacchetto `serde_repr` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/serde-untagged](https://github.com/dtolnay/serde-untagged) | `indiretta` | Pacchetto `serde-untagged` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/syn](https://github.com/dtolnay/syn) | `indiretta` | Pacchetto `syn` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/thiserror](https://github.com/dtolnay/thiserror) | `indiretta` | Pacchetti `thiserror`, `thiserror-impl` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/typeid](https://github.com/dtolnay/typeid) | `indiretta` | Pacchetto `typeid` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/unicode-ident](https://github.com/dtolnay/unicode-ident) | `indiretta` | Pacchetto `unicode-ident` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [dtolnay/zmij](https://github.com/dtolnay/zmij) | `indiretta` | Pacchetto `zmij` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [ebarnard/rust-plist](https://github.com/ebarnard/rust-plist) | `indiretta` | Pacchetto `plist` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [egoist/cac](https://github.com/egoist/cac) | `indiretta` | Pacchetto `cac` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [eliben/pycparser](https://github.com/eliben/pycparser) | `indiretta` | Pacchetto `pycparser` | [motore](../../uv.lock) |
| [EmbarkStudios/cfg-expr](https://github.com/EmbarkStudios/cfg-expr) | `indiretta` | Pacchetto `cfg-expr` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [emilbayes/siginfo](https://github.com/emilbayes/siginfo) | `indiretta` | Pacchetto `siginfo` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [emilio/precomputed-hash](https://github.com/emilio/precomputed-hash) | `indiretta` | Pacchetto `precomputed-hash` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [emk/cesu8-rs](https://github.com/emk/cesu8-rs) | `indiretta` | Pacchetto `cesu8` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [enthought/pywin32-ctypes](https://github.com/enthought/pywin32-ctypes) | `indiretta` | Pacchetto `pywin32-ctypes` | [motore](../../uv.lock) |
| [epoberezkin/fast-deep-equal](https://github.com/epoberezkin/fast-deep-equal) | `indiretta` | Pacchetto `fast-deep-equal` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [epoberezkin/fast-json-stable-stringify](https://github.com/epoberezkin/fast-json-stable-stringify) | `indiretta` | Pacchetto `fast-json-stable-stringify` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [epoberezkin/json-schema-traverse](https://github.com/epoberezkin/json-schema-traverse) | `indiretta` | Pacchetto `json-schema-traverse` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [eslint-community/eslint-utils](https://github.com/eslint-community/eslint-utils) | `indiretta` | Pacchetto `@eslint-community/eslint-utils` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [eslint-community/regexpp](https://github.com/eslint-community/regexpp) | `indiretta` | Pacchetto `@eslint-community/regexpp` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [eslint/doctrine](https://github.com/eslint/doctrine) | `indiretta` | Pacchetto `doctrine` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [eslint/eslint](https://github.com/eslint/eslint) | `indiretta` | Pacchetti `@eslint/js`, `eslint` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [eslint/eslintrc](https://github.com/eslint/eslintrc) | `indiretta` | Pacchetto `@eslint/eslintrc` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [eslint/js](https://github.com/eslint/js) | `indiretta` | Pacchetti `eslint-scope`, `eslint-visitor-keys`, `espree` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [eslint/rewrite](https://github.com/eslint/rewrite) | `indiretta` | Pacchetti `@eslint/config-array`, `@eslint/config-helpers`, `@eslint/core` e altri 2 | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [estools/esquery](https://github.com/estools/esquery) | `indiretta` | Pacchetto `esquery` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [estools/esrecurse](https://github.com/estools/esrecurse) | `indiretta` | Pacchetto `esrecurse` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [estools/estraverse](https://github.com/estools/estraverse) | `indiretta` | Pacchetto `estraverse` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [estools/esutils](https://github.com/estools/esutils) | `indiretta` | Pacchetto `esutils` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [etcd-io/bbolt](https://github.com/etcd-io/bbolt) | `indiretta` | Pacchetto `go.etcd.io/bbolt` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [fb55/entities](https://github.com/fb55/entities) | `indiretta` | Pacchetto `entities` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [felixge/httpsnoop](https://github.com/felixge/httpsnoop) | `indiretta` | Pacchetto `felixge/httpsnoop` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [feross/queue-microtask](https://github.com/feross/queue-microtask) | `indiretta` | Pacchetto `queue-microtask` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [feross/run-parallel](https://github.com/feross/run-parallel) | `indiretta` | Pacchetto `run-parallel` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [fitzgen/bumpalo](https://github.com/fitzgen/bumpalo) | `indiretta` | Pacchetto `bumpalo` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [fizyk20/generic-array](https://github.com/fizyk20/generic-array) | `indiretta` | Pacchetto `generic-array` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [flmnt/graphemer](https://github.com/flmnt/graphemer) | `indiretta` | Pacchetto `graphemer` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [floating-ui/floating-ui](https://github.com/floating-ui/floating-ui) | `indiretta` | Pacchetti `@floating-ui/core`, `@floating-ui/dom`, `@floating-ui/utils` | [viewer](../../viewer/package-lock.json) |
| [FormidableLabs/victory](https://github.com/FormidableLabs/victory) | `indiretta` | Pacchetto `victory-vendor` | [viewer](../../viewer/package-lock.json) |
| [frenic/csstype](https://github.com/frenic/csstype) | `indiretta` | Pacchetto `csstype` | [viewer](../../viewer/package-lock.json) |
| [Frommi/miniz_oxide](https://github.com/Frommi/miniz_oxide) | `indiretta` | Pacchetto `miniz_oxide` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [fsevents/fsevents](https://github.com/fsevents/fsevents) | `indiretta` | Pacchetto `fsevents` | [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [fvbommel/sortorder](https://github.com/fvbommel/sortorder) | `indiretta` | Pacchetto `fvbommel/sortorder` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [garycourt/uri-js](https://github.com/garycourt/uri-js) | `indiretta` | Pacchetto `uri-js` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [gdesmott/system-deps](https://github.com/gdesmott/system-deps) | `indiretta` | Pacchetto `system-deps` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [gentoo90/winreg-rs](https://github.com/gentoo90/winreg-rs) | `indiretta` | Pacchetto `winreg` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [Gilnaa/memoffset](https://github.com/Gilnaa/memoffset) | `indiretta` | Pacchetto `memoffset` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [gkz/levn](https://github.com/gkz/levn) | `indiretta` | Pacchetto `levn` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [gkz/optionator](https://github.com/gkz/optionator) | `indiretta` | Pacchetto `optionator` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [gkz/prelude-ls](https://github.com/gkz/prelude-ls) | `indiretta` | Pacchetto `prelude-ls` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [gkz/type-check](https://github.com/gkz/type-check) | `indiretta` | Pacchetto `type-check` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [go-logr/logr](https://github.com/go-logr/logr) | `indiretta` | Pacchetto `go-logr/logr` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [go-logr/stdr](https://github.com/go-logr/stdr) | `indiretta` | Pacchetto `go-logr/stdr` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [go-openapi/analysis](https://github.com/go-openapi/analysis) | `indiretta` | Pacchetto `go-openapi/analysis` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [go-openapi/errors](https://github.com/go-openapi/errors) | `indiretta` | Pacchetto `go-openapi/errors` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [go-openapi/jsonpointer](https://github.com/go-openapi/jsonpointer) | `indiretta` | Pacchetto `go-openapi/jsonpointer` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [go-openapi/jsonreference](https://github.com/go-openapi/jsonreference) | `indiretta` | Pacchetto `go-openapi/jsonreference` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [go-openapi/loads](https://github.com/go-openapi/loads) | `indiretta` | Pacchetto `go-openapi/loads` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [go-openapi/runtime](https://github.com/go-openapi/runtime) | `indiretta` | Pacchetti `go-openapi/runtime`, `go-openapi/runtime/server-middleware` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [go-openapi/spec](https://github.com/go-openapi/spec) | `indiretta` | Pacchetto `go-openapi/spec` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [go-openapi/strfmt](https://github.com/go-openapi/strfmt) | `indiretta` | Pacchetto `go-openapi/strfmt` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [go-openapi/swag](https://github.com/go-openapi/swag) | `indiretta` | Pacchetti `go-openapi/swag`, `go-openapi/swag/cmdutils`, `go-openapi/swag/conv` e altri 9 | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [go-openapi/validate](https://github.com/go-openapi/validate) | `indiretta` | Pacchetto `go-openapi/validate` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [go-viper/mapstructure](https://github.com/go-viper/mapstructure) | `indiretta` | Pacchetto `go-viper/mapstructure/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [gobwas/glob](https://github.com/gobwas/glob) | `indiretta` | Pacchetto `gobwas/glob` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [goccy/go-json](https://github.com/goccy/go-json) | `indiretta` | Pacchetto `goccy/go-json` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [gofrs/flock](https://github.com/gofrs/flock) | `indiretta` | Pacchetto `gofrs/flock` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [golang/crypto](https://github.com/golang/crypto) | `indiretta` | Pacchetto `golang.org/x/crypto` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [golang/mod](https://github.com/golang/mod) | `indiretta` | Pacchetto `golang.org/x/mod` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [golang/net](https://github.com/golang/net) | `indiretta` | Pacchetto `golang.org/x/net` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [golang/snappy](https://github.com/golang/snappy) | `indiretta` | Pacchetto `golang/snappy` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [golang/sync](https://github.com/golang/sync) | `indiretta` | Pacchetto `golang.org/x/sync` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [golang/sys](https://github.com/golang/sys) | `indiretta` | Pacchetto `golang.org/x/sys` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [golang/term](https://github.com/golang/term) | `indiretta` | Pacchetto `golang.org/x/term` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [golang/text](https://github.com/golang/text) | `indiretta` | Pacchetto `golang.org/x/text` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [golang/time](https://github.com/golang/time) | `indiretta` | Pacchetto `golang.org/x/time` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [golang/tools](https://github.com/golang/tools) | `indiretta` | Pacchetto `golang.org/x/tools` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [google/certificate-transparency-go](https://github.com/google/certificate-transparency-go) | `indiretta` | Pacchetto `google/certificate-transparency-go` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [google/go-cmp](https://github.com/google/go-cmp) | `indiretta` | Pacchetto `google/go-cmp` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [google/go-containerregistry](https://github.com/google/go-containerregistry) | `indiretta` | Pacchetto `google/go-containerregistry` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [google/go-dap](https://github.com/google/go-dap) | `indiretta` | Pacchetto `google/go-dap` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [google/shlex](https://github.com/google/shlex) | `indiretta` | Pacchetto `google/shlex` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [google/uuid](https://github.com/google/uuid) | `indiretta` | Pacchetto `google/uuid` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [googleapis/go-genproto](https://github.com/googleapis/go-genproto) | `indiretta` | Pacchetti `google.golang.org/genproto/googleapis/api`, `google.golang.org/genproto/googleapis/rpc` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [GREsau/schemars](https://github.com/GREsau/schemars) | `indiretta` | Pacchetti `schemars`, `schemars_derive` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [grpc-ecosystem/grpc-gateway](https://github.com/grpc-ecosystem/grpc-gateway) | `indiretta` `catalogo` | Pacchetto `grpc-ecosystem/grpc-gateway/v2` · Sito della voce `grpc-gateway` nel registro dei servizi | [lettore Dockerfile](../../daodan/core/premap/go.mod) · [registro](../../daodan/data/service-registry.json) |
| [grpc/grpc-go](https://github.com/grpc/grpc-go) | `indiretta` | Pacchetto `google.golang.org/grpc` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [gtk-rs/gtk-rs-core](https://github.com/gtk-rs/gtk-rs-core) | `indiretta` | Pacchetti `cairo-rs`, `cairo-sys-rs`, `gdk-pixbuf` e altri 9 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [gtk-rs/gtk3-rs](https://github.com/gtk-rs/gtk3-rs) | `indiretta` | Pacchetti `atk`, `atk-sys`, `gdk` e altri 7 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [gulpjs/glob-parent](https://github.com/gulpjs/glob-parent) | `indiretta` | Pacchetto `glob-parent` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [gulpjs/parse-node-version](https://github.com/gulpjs/parse-node-version) | `indiretta` | Pacchetto `parse-node-version` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [guybedford/es-module-lexer](https://github.com/guybedford/es-module-lexer) | `indiretta` | Pacchetto `es-module-lexer` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [hashicorp/go-cleanhttp](https://github.com/hashicorp/go-cleanhttp) | `indiretta` | Pacchetto `hashicorp/go-cleanhttp` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [hashicorp/go-cty-funcs](https://github.com/hashicorp/go-cty-funcs) | `indiretta` | Pacchetto `hashicorp/go-cty-funcs` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [hashicorp/hcl](https://github.com/hashicorp/hcl) | `indiretta` | Pacchetto `hashicorp/hcl/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [hiddeco/sshsig](https://github.com/hiddeco/sshsig) | `indiretta` | Pacchetto `hiddeco/sshsig` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [hiddentao/fast-levenshtein](https://github.com/hiddentao/fast-levenshtein) | `indiretta` | Pacchetto `fast-levenshtein` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [hsivonen/idna_adapter](https://github.com/hsivonen/idna_adapter) | `indiretta` | Pacchetto `idna_adapter` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [hsivonen/utf8_iter](https://github.com/hsivonen/utf8_iter) | `indiretta` | Pacchetto `utf8_iter` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [hsivonen/utf_types](https://github.com/hsivonen/utf_types) | `indiretta` | Pacchetto `utf_types` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [humanwhocodes/humanfs](https://github.com/humanwhocodes/humanfs) | `indiretta` | Pacchetti `@humanfs/core`, `@humanfs/node` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [humanwhocodes/module-importer](https://github.com/humanwhocodes/module-importer) | `indiretta` | Pacchetto `@humanwhocodes/module-importer` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [humanwhocodes/retry](https://github.com/humanwhocodes/retry) | `indiretta` | Pacchetto `@humanwhocodes/retry` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [hyperium/http](https://github.com/hyperium/http) | `indiretta` | Pacchetto `http` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [hyperium/http-body](https://github.com/hyperium/http-body) | `indiretta` | Pacchetti `http-body`, `http-body-util` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [hyperium/hyper](https://github.com/hyperium/hyper) | `indiretta` | Pacchetto `hyper` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [hyperium/hyper-util](https://github.com/hyperium/hyper-util) | `indiretta` | Pacchetto `hyper-util` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [hyperium/mime](https://github.com/hyperium/mime) | `indiretta` | Pacchetto `mime` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [idubrov/json-patch](https://github.com/idubrov/json-patch) | `indiretta` | Pacchetto `json-patch` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [illicitonion/num_enum](https://github.com/illicitonion/num_enum) | `indiretta` | Pacchetti `num_enum`, `num_enum_derive` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [image-rs/fdeflate](https://github.com/image-rs/fdeflate) | `indiretta` | Pacchetto `fdeflate` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [image-rs/image-png](https://github.com/image-rs/image-png) | `indiretta` | Pacchetto `png` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [immerjs/immer](https://github.com/immerjs/immer) | `indiretta` | Pacchetto `immer` | [viewer](../../viewer/package-lock.json) |
| [immutable-js/immutable-js](https://github.com/immutable-js/immutable-js) | `indiretta` | Pacchetto `immutable` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [import-js/eslint-import-resolver-typescript](https://github.com/import-js/eslint-import-resolver-typescript) | `indiretta` | Pacchetto `eslint-import-resolver-typescript` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [import-js/eslint-plugin-import](https://github.com/import-js/eslint-plugin-import) | `indiretta` | Pacchetto `eslint-import-resolver-node` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [in-toto/attestation](https://github.com/in-toto/attestation) | `indiretta` | Pacchetto `in-toto/attestation` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [in-toto/in-toto-golang](https://github.com/in-toto/in-toto-golang) | `indiretta` | Pacchetto `in-toto/in-toto-golang` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [inconshreveable/mousetrap](https://github.com/inconshreveable/mousetrap) | `indiretta` | Pacchetto `inconshreveable/mousetrap` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [indexmap-rs/equivalent](https://github.com/indexmap-rs/equivalent) | `indiretta` | Pacchetto `equivalent` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [indexmap-rs/indexmap](https://github.com/indexmap-rs/indexmap) | `indiretta` | Pacchetto `indexmap` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [inspect-js/hasOwn](https://github.com/inspect-js/hasOwn) | `indiretta` | Pacchetto `hasown` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [inspect-js/is-core-module](https://github.com/inspect-js/is-core-module) | `indiretta` | Pacchetto `is-core-module` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [inspect-js/node-supports-preserve-symlinks-flag](https://github.com/inspect-js/node-supports-preserve-symlinks-flag) | `indiretta` | Pacchetto `supports-preserve-symlinks-flag` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [isaacs/isexe](https://github.com/isaacs/isexe) | `indiretta` | Pacchetto `isexe` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [isaacs/jackspeak](https://github.com/isaacs/jackspeak) | `indiretta` | Pacchetto `jackspeak` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [isaacs/minimatch](https://github.com/isaacs/minimatch) | `indiretta` | Pacchetto `minimatch` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [isaacs/minipass](https://github.com/isaacs/minipass) | `indiretta` | Pacchetto `minipass` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [isaacs/node-glob](https://github.com/isaacs/node-glob) | `indiretta` | Pacchetto `glob` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [isaacs/node-graceful-fs](https://github.com/isaacs/node-graceful-fs) | `indiretta` | Pacchetto `graceful-fs` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [isaacs/node-lru-cache](https://github.com/isaacs/node-lru-cache) | `indiretta` | Pacchetto `lru-cache` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [isaacs/node-which](https://github.com/isaacs/node-which) | `indiretta` | Pacchetto `which` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [isaacs/package-json-from-dist](https://github.com/isaacs/package-json-from-dist) | `indiretta` | Pacchetto `package-json-from-dist` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [isaacs/path-scurry](https://github.com/isaacs/path-scurry) | `indiretta` | Pacchetto `path-scurry` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [isaacs/sax-js](https://github.com/isaacs/sax-js) | `indiretta` | Pacchetto `sax` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [istanbuljs/istanbuljs](https://github.com/istanbuljs/istanbuljs) | `indiretta` | Pacchetti `istanbul-lib-coverage`, `istanbul-lib-report`, `istanbul-lib-source-maps` e altri 1 | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [istanbuljs/schema](https://github.com/istanbuljs/schema) | `indiretta` | Pacchetto `@istanbuljs/schema` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [istanbuljs/test-exclude](https://github.com/istanbuljs/test-exclude) | `indiretta` | Pacchetto `test-exclude` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jaraco/jaraco.classes](https://github.com/jaraco/jaraco.classes) | `indiretta` | Pacchetto `jaraco-classes` | [motore](../../uv.lock) |
| [jaraco/jaraco.context](https://github.com/jaraco/jaraco.context) | `indiretta` | Pacchetto `jaraco-context` | [motore](../../uv.lock) |
| [jaraco/jaraco.functools](https://github.com/jaraco/jaraco.functools) | `indiretta` | Pacchetto `jaraco-functools` | [motore](../../uv.lock) |
| [jaredwray/file-entry-cache](https://github.com/jaredwray/file-entry-cache) | `indiretta` | Pacchetto `file-entry-cache` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jaredwray/flat-cache](https://github.com/jaredwray/flat-cache) | `indiretta` | Pacchetto `flat-cache` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jaredwray/keyv](https://github.com/jaredwray/keyv) | `indiretta` | Pacchetto `keyv` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jbgutierrez/path-parse](https://github.com/jbgutierrez/path-parse) | `indiretta` | Pacchetto `path-parse` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jedisct1/rust-siphash](https://github.com/jedisct1/rust-siphash) | `indiretta` | Pacchetto `siphasher` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [JelteF/derive_more](https://github.com/JelteF/derive_more) | `indiretta` | Pacchetti `derive_more`, `derive_more-impl` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [jensyt/imurmurhash-js](https://github.com/jensyt/imurmurhash-js) | `indiretta` | Pacchetto `imurmurhash` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jhchen/fast-diff](https://github.com/jhchen/fast-diff) | `indiretta` | Pacchetto `fast-diff` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jhpratt/deranged](https://github.com/jhpratt/deranged) | `indiretta` | Pacchetto `deranged` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [jhpratt/num-conv](https://github.com/jhpratt/num-conv) | `indiretta` | Pacchetto `num-conv` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [jhpratt/powerfmt](https://github.com/jhpratt/powerfmt) | `indiretta` | Pacchetto `powerfmt` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [jni-rs/jni-rs](https://github.com/jni-rs/jni-rs) | `indiretta` | Pacchetto `jni` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [jni-rs/jni-sys](https://github.com/jni-rs/jni-sys) | `indiretta` | Pacchetti `jni-sys`, `jni-sys-macros` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [jonasbb/serde_with](https://github.com/jonasbb/serde_with) | `indiretta` | Pacchetti `serde_with`, `serde_with_macros` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [jonschlinkert/fill-range](https://github.com/jonschlinkert/fill-range) | `indiretta` | Pacchetto `fill-range` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jonschlinkert/is-extglob](https://github.com/jonschlinkert/is-extglob) | `indiretta` | Pacchetto `is-extglob` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jonschlinkert/is-number](https://github.com/jonschlinkert/is-number) | `indiretta` | Pacchetto `is-number` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jonschlinkert/word-wrap](https://github.com/jonschlinkert/word-wrap) | `indiretta` | Pacchetto `word-wrap` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jorgebucaran/classcat](https://github.com/jorgebucaran/classcat) | `indiretta` | Pacchetto `classcat` | [viewer](../../viewer/package-lock.json) |
| [JoshuaKGoldberg/ts-api-utils](https://github.com/JoshuaKGoldberg/ts-api-utils) | `indiretta` | Pacchetto `ts-api-utils` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jpadilla/pyjwt](https://github.com/jpadilla/pyjwt) | `indiretta` | Pacchetto `pyjwt` | [motore](../../uv.lock) |
| [jprichardson/node-fs-extra](https://github.com/jprichardson/node-fs-extra) | `indiretta` | Pacchetto `fs-extra` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jprichardson/node-jsonfile](https://github.com/jprichardson/node-jsonfile) | `indiretta` | Pacchetto `jsonfile` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jridgewell/gen-mapping](https://github.com/jridgewell/gen-mapping) | `indiretta` | Pacchetto `@jridgewell/gen-mapping` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jridgewell/resolve-uri](https://github.com/jridgewell/resolve-uri) | `indiretta` | Pacchetto `@jridgewell/resolve-uri` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jridgewell/set-array](https://github.com/jridgewell/set-array) | `indiretta` | Pacchetto `@jridgewell/set-array` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jridgewell/sourcemap-codec](https://github.com/jridgewell/sourcemap-codec) | `indiretta` | Pacchetto `@jridgewell/sourcemap-codec` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jridgewell/sourcemaps](https://github.com/jridgewell/sourcemaps) | `indiretta` | Pacchetto `@jridgewell/remapping` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [jridgewell/trace-mapping](https://github.com/jridgewell/trace-mapping) | `indiretta` | Pacchetto `@jridgewell/trace-mapping` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jslicense/spdx-correct.js](https://github.com/jslicense/spdx-correct.js) | `indiretta` | Pacchetto `spdx-correct` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jslicense/spdx-license-ids](https://github.com/jslicense/spdx-license-ids) | `indiretta` | Pacchetto `spdx-license-ids` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [juliangruber/balanced-match](https://github.com/juliangruber/balanced-match) | `indiretta` | Pacchetto `balanced-match` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [juliangruber/brace-expansion](https://github.com/juliangruber/brace-expansion) | `indiretta` | Pacchetto `brace-expansion` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [jviereck/regjsparser](https://github.com/jviereck/regjsparser) | `indiretta` | Pacchetto `regjsparser` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [kaelzhang/node-ignore](https://github.com/kaelzhang/node-ignore) | `indiretta` | Pacchetto `ignore` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [kemitchell/spdx-exceptions.json](https://github.com/kemitchell/spdx-exceptions.json) | `indiretta` | Pacchetto `spdx-exceptions` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [kemitchell/validate-npm-package-license.js](https://github.com/kemitchell/validate-npm-package-license.js) | `indiretta` | Pacchetto `validate-npm-package-license` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [kevva/shebang-command](https://github.com/kevva/shebang-command) | `indiretta` | Pacchetto `shebang-command` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [kilian/electron-to-chromium](https://github.com/kilian/electron-to-chromium) | `indiretta` | Pacchetto `electron-to-chromium` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [kjd/idna](https://github.com/kjd/idna) | `indiretta` | Pacchetto `idna` | [motore](../../uv.lock) |
| [klauspost/compress](https://github.com/klauspost/compress) | `indiretta` | Pacchetto `klauspost/compress` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [Kludex/python-multipart](https://github.com/Kludex/python-multipart) | `indiretta` | Pacchetto `python-multipart` | [motore](../../uv.lock) |
| [Kludex/starlette](https://github.com/Kludex/starlette) | `indiretta` | Pacchetto `starlette` | [motore](../../uv.lock) |
| [Kludex/uvicorn](https://github.com/Kludex/uvicorn) | `indiretta` | Pacchetto `uvicorn` | [motore](../../uv.lock) |
| [knurling-rs/defmt](https://github.com/knurling-rs/defmt) | `indiretta` | Pacchetti `defmt`, `defmt-macros`, `defmt-parser` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [koichik/node-tunnel](https://github.com/koichik/node-tunnel) | `indiretta` | Pacchetto `tunnel` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [KokaKiwi/rust-hex](https://github.com/KokaKiwi/rust-hex) | `indiretta` | Pacchetto `hex` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [komagata/eastasianwidth](https://github.com/komagata/eastasianwidth) | `indiretta` | Pacchetto `eastasianwidth` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [kornelski/dunce](https://gitlab.com/kornelski/dunce) | `indiretta` | Pacchetto `dunce` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [krisprice/ipnet](https://github.com/krisprice/ipnet) | `indiretta` | Pacchetto `ipnet` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [kubernetes-sigs/yaml](https://github.com/kubernetes-sigs/yaml) | `indiretta` | Pacchetto `sigs.k8s.io/yaml` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [kubernetes/klog](https://github.com/kubernetes/klog) | `indiretta` | Pacchetto `k8s.io/klog/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [lambda-fairy/rust-errno](https://github.com/lambda-fairy/rust-errno) | `indiretta` | Pacchetto `errno` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [lddubeau/xmlchars](https://github.com/lddubeau/xmlchars) | `indiretta` | Pacchetto `xmlchars` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [lestrrat-go/blackmagic](https://github.com/lestrrat-go/blackmagic) | `indiretta` | Pacchetto `lestrrat-go/blackmagic` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [lestrrat-go/dsig](https://github.com/lestrrat-go/dsig) | `indiretta` | Pacchetto `lestrrat-go/dsig` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [lestrrat-go/dsig-secp256k1](https://github.com/lestrrat-go/dsig-secp256k1) | `indiretta` | Pacchetto `lestrrat-go/dsig-secp256k1` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [lestrrat-go/httpcc](https://github.com/lestrrat-go/httpcc) | `indiretta` | Pacchetto `lestrrat-go/httpcc` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [lestrrat-go/httprc](https://github.com/lestrrat-go/httprc) | `indiretta` | Pacchetto `lestrrat-go/httprc/v3` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [lestrrat-go/jwx](https://github.com/lestrrat-go/jwx) | `indiretta` | Pacchetto `lestrrat-go/jwx/v3` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [lestrrat-go/option](https://github.com/lestrrat-go/option) | `indiretta` | Pacchetto `lestrrat-go/option/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [lezer-parser/html](https://github.com/lezer-parser/html) | `indiretta` | Pacchetto `@lezer/html` | [viewer](../../viewer/package-lock.json) |
| [lezer-parser/json](https://github.com/lezer-parser/json) | `indiretta` | Pacchetto `@lezer/json` | [viewer](../../viewer/package-lock.json) |
| [lezer/common](https://code.haverbeke.berlin/lezer/common) | `indiretta` | Pacchetto `@lezer/common` | [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [lezer/css](https://code.haverbeke.berlin/lezer/css) | `indiretta` | Pacchetto `@lezer/css` | [viewer](../../viewer/package-lock.json) |
| [lezer/highlight](https://code.haverbeke.berlin/lezer/highlight) | `indiretta` | Pacchetto `@lezer/highlight` | [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [lezer/javascript](https://code.haverbeke.berlin/lezer/javascript) | `indiretta` | Pacchetto `@lezer/javascript` | [viewer](../../viewer/package-lock.json) |
| [lezer/lr](https://code.haverbeke.berlin/lezer/lr) | `indiretta` | Pacchetto `@lezer/lr` | [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [lezer/markdown](https://code.haverbeke.berlin/lezer/markdown) | `indiretta` | Pacchetto `@lezer/markdown` | [viewer](../../viewer/package-lock.json) |
| [lezer/rust](https://code.haverbeke.berlin/lezer/rust) | `indiretta` | Pacchetto `@lezer/rust` | [viewer](../../viewer/package-lock.json) |
| [lib.rs/cargo_toml](https://gitlab.com/lib.rs/cargo_toml) | `indiretta` | Pacchetto `cargo_toml` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [litejs/natural-compare-lite](https://github.com/litejs/natural-compare-lite) | `indiretta` | Pacchetto `natural-compare` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [lodash/lodash](https://github.com/lodash/lodash) | `indiretta` | Pacchetto `lodash.merge` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [Lokathor/bytemuck](https://github.com/Lokathor/bytemuck) | `indiretta` | Pacchetto `bytemuck` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [Lokathor/tinyvec](https://github.com/Lokathor/tinyvec) | `indiretta` | Pacchetto `tinyvec` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [lovell/detect-libc](https://github.com/lovell/detect-libc) | `indiretta` | Pacchetto `detect-libc` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [lukeed/escalade](https://github.com/lukeed/escalade) | `indiretta` | Pacchetto `escalade` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [lydell/js-tokens](https://github.com/lydell/js-tokens) | `indiretta` | Pacchetto `js-tokens` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [madsmtm/objc2](https://github.com/madsmtm/objc2) | `indiretta` | Pacchetti `block2`, `dispatch2`, `objc2` e altri 16 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [mafintosh/why-is-node-running](https://github.com/mafintosh/why-is-node-running) | `indiretta` | Pacchetto `why-is-node-running` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [marijn/crelt](https://code.haverbeke.berlin/marijn/crelt) | `indiretta` | Pacchetto `crelt` | [viewer](../../viewer/package-lock.json) |
| [marijn/find-cluster-break](https://code.haverbeke.berlin/marijn/find-cluster-break) | `indiretta` | Pacchetto `@marijn/find-cluster-break` | [viewer](../../viewer/package-lock.json) |
| [marijn/style-mod](https://code.haverbeke.berlin/marijn/style-mod) | `indiretta` | Pacchetto `style-mod` | [viewer](../../viewer/package-lock.json) |
| [marijnh/orderedmap](https://github.com/marijnh/orderedmap) | `indiretta` | Pacchetto `orderedmap` | [viewer](../../viewer/package-lock.json) |
| [marijnh/rope-sequence](https://github.com/marijnh/rope-sequence) | `indiretta` | Pacchetto `rope-sequence` | [viewer](../../viewer/package-lock.json) |
| [marijnh/w3c-keyname](https://github.com/marijnh/w3c-keyname) | `indiretta` | Pacchetto `w3c-keyname` | [viewer](../../viewer/package-lock.json) |
| [marshallpierce/rust-base64](https://github.com/marshallpierce/rust-base64) | `indiretta` | Pacchetto `base64` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [Marwes/combine](https://github.com/Marwes/combine) | `indiretta` | Pacchetto `combine` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [Masterminds/semver](https://github.com/Masterminds/semver) | `indiretta` | Pacchetto `Masterminds/semver/v3` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [mathiasbynens/emoji-regex](https://github.com/mathiasbynens/emoji-regex) | `indiretta` | Pacchetto `emoji-regex` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [mathiasbynens/jsesc](https://github.com/mathiasbynens/jsesc) | `indiretta` | Pacchetto `jsesc` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [mathiasbynens/punycode.js](https://github.com/mathiasbynens/punycode.js) | `indiretta` | Pacchetto `punycode` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [matklad/once_cell](https://github.com/matklad/once_cell) | `indiretta` | Pacchetto `once_cell` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [MattiasBuelens/wasm-streams](https://github.com/MattiasBuelens/wasm-streams) | `indiretta` | Pacchetto `wasm-streams` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [mattn/go-runewidth](https://github.com/mattn/go-runewidth) | `indiretta` | Pacchetto `mattn/go-runewidth` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [mattn/go-shellwords](https://github.com/mattn/go-shellwords) | `indiretta` | Pacchetto `mattn/go-shellwords` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [mbostock/internmap](https://github.com/mbostock/internmap) | `indiretta` | Pacchetto `internmap` | [viewer](../../viewer/package-lock.json) |
| [mbrubeck/rust-debug-unreachable](https://github.com/mbrubeck/rust-debug-unreachable) | `indiretta` | Pacchetto `new_debug_unreachable` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [mcollina/fastq](https://github.com/mcollina/fastq) | `indiretta` | Pacchetto `fastq` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [mcollina/reusify](https://github.com/mcollina/reusify) | `indiretta` | Pacchetto `reusify` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [mcountryman/simd-adler32](https://github.com/mcountryman/simd-adler32) | `indiretta` | Pacchetto `simd-adler32` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [mdn/data](https://github.com/mdn/data) | `indiretta` | Pacchetto `mdn-data` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [mdsteele/rust-cfb](https://github.com/mdsteele/rust-cfb) | `indiretta` | Pacchetto `cfb` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [mdsteele/rust-ico](https://github.com/mdsteele/rust-ico) | `indiretta` | Pacchetto `ico` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [mesqueeb/copy-anything](https://github.com/mesqueeb/copy-anything) | `indiretta` | Pacchetto `copy-anything` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [mesqueeb/is-what](https://github.com/mesqueeb/is-what) | `indiretta` | Pacchetto `is-what` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [mhammond/pywin32](https://github.com/mhammond/pywin32) | `indiretta` | Pacchetto `pywin32` | [motore](../../uv.lock) |
| [micromatch/braces](https://github.com/micromatch/braces) | `indiretta` | Pacchetto `braces` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [micromatch/is-glob](https://github.com/micromatch/is-glob) | `indiretta` | Pacchetto `is-glob` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [micromatch/micromatch](https://github.com/micromatch/micromatch) | `indiretta` | Pacchetto `micromatch` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [micromatch/picomatch](https://github.com/micromatch/picomatch) | `indiretta` | Pacchetto `picomatch` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [micromatch/to-regex-range](https://github.com/micromatch/to-regex-range) | `indiretta` | Pacchetto `to-regex-range` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [Microsoft/go-winio](https://github.com/Microsoft/go-winio) | `indiretta` | Pacchetto `Microsoft/go-winio` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [Microsoft/tslib](https://github.com/Microsoft/tslib) | `indiretta` | Pacchetto `tslib` | [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [Microsoft/vscode-languageserver-node](https://github.com/Microsoft/vscode-languageserver-node) | `indiretta` | Pacchetti `vscode-languageserver-textdocument`, `vscode-languageserver-types` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [MikeMcl/decimal.js-light](https://github.com/MikeMcl/decimal.js-light) | `indiretta` | Pacchetto `decimal.js-light` | [viewer](../../viewer/package-lock.json) |
| [mitchellh/go-wordwrap](https://github.com/mitchellh/go-wordwrap) | `indiretta` | Pacchetto `mitchellh/go-wordwrap` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [mitya57/secretstorage](https://github.com/mitya57/secretstorage) | `indiretta` | Pacchetto `secretstorage` | [motore](../../uv.lock) |
| [mmastrac/linktime](https://github.com/mmastrac/linktime) | `indiretta` | Pacchetto `ctor` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [mmkal/expect-type](https://github.com/mmkal/expect-type) | `indiretta` | Pacchetto `expect-type` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [moby/docker-image-spec](https://github.com/moby/docker-image-spec) | `indiretta` | Pacchetto `moby/docker-image-spec` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [moby/go-archive](https://github.com/moby/go-archive) | `indiretta` | Pacchetto `moby/go-archive` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [moby/locker](https://github.com/moby/locker) | `indiretta` | Pacchetto `moby/locker` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [moby/moby](https://github.com/moby/moby) | `indiretta` | Pacchetti `moby/moby/api`, `moby/moby/client` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [moby/policy-helpers](https://github.com/moby/policy-helpers) | `indiretta` | Pacchetto `moby/policy-helpers` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [moby/sys](https://github.com/moby/sys) | `indiretta` | Pacchetti `moby/sys/atomicwriter`, `moby/sys/mountinfo`, `moby/sys/sequential` e altri 1 | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [moby/term](https://github.com/moby/term) | `indiretta` | Pacchetto `moby/term` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [more-itertools/more-itertools](https://github.com/more-itertools/more-itertools) | `indiretta` | Pacchetto `more-itertools` | [motore](../../uv.lock) |
| [morikuni/aec](https://github.com/morikuni/aec) | `indiretta` | Pacchetto `morikuni/aec` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [motiondivision/motion](https://github.com/motiondivision/motion) | `indiretta` | Pacchetti `framer-motion`, `motion`, `motion-dom` e altri 1 | [viewer](../../viewer/package-lock.json) |
| [moxystudio/node-cross-spawn](https://github.com/moxystudio/node-cross-spawn) | `indiretta` | Pacchetto `cross-spawn` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [mozilla/source-map](https://github.com/mozilla/source-map) | `indiretta` | Pacchetto `source-map` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [mrmlnc/fast-glob](https://github.com/mrmlnc/fast-glob) | `indiretta` | Pacchetto `fast-glob` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [mystor/synstructure](https://github.com/mystor/synstructure) | `indiretta` | Pacchetto `synstructure` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [nabijaczleweli/rust-embed-resource](https://github.com/nabijaczleweli/rust-embed-resource) | `indiretta` | Pacchetto `embed-resource` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [nabijaczleweli/vswhom-sys.rs](https://github.com/nabijaczleweli/vswhom-sys.rs) | `indiretta` | Pacchetto `vswhom-sys` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [nabijaczleweli/vswhom.rs](https://github.com/nabijaczleweli/vswhom.rs) | `indiretta` | Pacchetto `vswhom` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [nagisa/rust_libloading](https://github.com/nagisa/rust_libloading) | `indiretta` | Pacchetto `libloading` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [napi-rs/napi-rs](https://github.com/napi-rs/napi-rs) | `indiretta` | Pacchetto `@napi-rs/wasm-runtime` | [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [nfrasser/linkifyjs](https://github.com/nfrasser/linkifyjs) | `indiretta` | Pacchetto `linkifyjs` | [viewer](../../viewer/package-lock.json) |
| [nical/android_system_properties](https://github.com/nical/android_system_properties) | `indiretta` | Pacchetto `android_system_properties` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [niklak/dom_query](https://github.com/niklak/dom_query) | `indiretta` | Pacchetto `dom_query` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [nodeca/argparse](https://github.com/nodeca/argparse) | `indiretta` | Pacchetto `argparse` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [nodeca/js-yaml](https://github.com/nodeca/js-yaml) | `indiretta` | Pacchetto `js-yaml` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [nodeca/probe-image-size](https://github.com/nodeca/probe-image-size) | `indiretta` | Pacchetto `probe-image-size` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [nodejs/node-addon-api](https://github.com/nodejs/node-addon-api) | `indiretta` | Pacchetto `node-addon-api` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [nodejs/undici](https://github.com/nodejs/undici) | `indiretta` | Pacchetto `undici-types` | [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [nodelib/nodelib](https://github.com/nodelib/nodelib) | `indiretta` | Pacchetti `@nodelib/fs.scandir`, `@nodelib/fs.stat`, `@nodelib/fs.walk` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [npm/hosted-git-info](https://github.com/npm/hosted-git-info) | `indiretta` | Pacchetto `hosted-git-info` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [npm/normalize-package-data](https://github.com/npm/normalize-package-data) | `indiretta` | Pacchetto `normalize-package-data` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [npm/proc-log](https://github.com/npm/proc-log) | `indiretta` | Pacchetto `proc-log` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [npm/validate-npm-package-name](https://github.com/npm/validate-npm-package-name) | `indiretta` | Pacchetto `validate-npm-package-name` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [Nullus157/bs58-rs](https://github.com/Nullus157/bs58-rs) | `indiretta` | Pacchetto `bs58` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [nvzqz/embed-plist-rs](https://github.com/nvzqz/embed-plist-rs) | `indiretta` | Pacchetto `embed_plist` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [oklog/ulid](https://github.com/oklog/ulid) | `indiretta` | Pacchetto `oklog/ulid/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [oli-obk/cargo_metadata](https://github.com/oli-obk/cargo_metadata) | `indiretta` | Pacchetto `cargo_metadata` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [open-policy-agent/opa](https://github.com/open-policy-agent/opa) | `indiretta` | Pacchetto `open-policy-agent/opa` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [open-telemetry/opentelemetry-go](https://github.com/open-telemetry/opentelemetry-go) | `indiretta` | Pacchetti `go.opentelemetry.io/otel`, `go.opentelemetry.io/otel/exporters/otlp/otlpmetric/otlpmetricgrpc`, `go.opentelemetry.io/otel/exporters/otlp/otlpmetric/otlpmetrichttp` e altri 8 | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [open-telemetry/opentelemetry-go-contrib](https://github.com/open-telemetry/opentelemetry-go-contrib) | `indiretta` | Pacchetti `go.opentelemetry.io/contrib/instrumentation/google.golang.org/grpc/otelgrpc`, `go.opentelemetry.io/contrib/instrumentation/net/http/httptrace/otelhttptrace`, `go.opentelemetry.io/contrib/instrumentation/net/http/otelhttp` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [open-telemetry/opentelemetry-go-instrumentation](https://github.com/open-telemetry/opentelemetry-go-instrumentation) | `indiretta` | Pacchetto `go.opentelemetry.io/auto/sdk` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [open-telemetry/opentelemetry-proto-go](https://github.com/open-telemetry/opentelemetry-proto-go) | `indiretta` | Pacchetto `go.opentelemetry.io/proto/otlp` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [open-telemetry/opentelemetry-python](https://github.com/open-telemetry/opentelemetry-python) | `indiretta` | Pacchetto `opentelemetry-api` | [motore](../../uv.lock) |
| [OpenByteDev/dlopen2](https://github.com/OpenByteDev/dlopen2) | `indiretta` | Pacchetti `dlopen2`, `dlopen2_derive` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [opencontainers/go-digest](https://github.com/opencontainers/go-digest) | `indiretta` | Pacchetto `opencontainers/go-digest` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [opencontainers/image-spec](https://github.com/opencontainers/image-spec) | `indiretta` | Pacchetto `opencontainers/image-spec` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [orlp/foldhash](https://github.com/orlp/foldhash) | `indiretta` | Pacchetto `foldhash` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [oxc-project/oxc](https://github.com/oxc-project/oxc) | `indiretta` | Pacchetto `@oxc-project/types` | [viewer](../../viewer/package-lock.json) |
| [oyvindln/adler2](https://github.com/oyvindln/adler2) | `indiretta` | Pacchetto `adler2` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [package-url/packageurl-go](https://github.com/package-url/packageurl-go) | `indiretta` | Pacchetto `package-url/packageurl-go` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [paholg/typenum](https://github.com/paholg/typenum) | `indiretta` | Pacchetto `typenum` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [pallets/click](https://github.com/pallets/click) | `indiretta` | Pacchetto `click` | [motore](../../uv.lock) |
| [parcel-bundler/lightningcss](https://github.com/parcel-bundler/lightningcss) | `indiretta` | Pacchetti `lightningcss`, `lightningcss-android-arm64`, `lightningcss-darwin-arm64` e altri 9 | [viewer](../../viewer/package-lock.json) |
| [parcel-bundler/watcher](https://github.com/parcel-bundler/watcher) | `indiretta` | Pacchetti `@parcel/watcher`, `@parcel/watcher-android-arm64`, `@parcel/watcher-darwin-arm64` e altri 10 | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [paulmillr/chokidar](https://github.com/paulmillr/chokidar) | `indiretta` | Pacchetto `chokidar` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [paulmillr/readdirp](https://github.com/paulmillr/readdirp) | `indiretta` | Pacchetto `readdirp` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [pelletier/go-toml](https://github.com/pelletier/go-toml) | `indiretta` | Pacchetto `pelletier/go-toml/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [pkg/browser](https://github.com/pkg/browser) | `indiretta` | Pacchetto `pkg/browser` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [pkg/errors](https://github.com/pkg/errors) | `indiretta` | Pacchetto `pkg/errors` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [pkgjs/parseargs](https://github.com/pkgjs/parseargs) | `indiretta` | Pacchetto `@pkgjs/parseargs` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [planetscale/vtprotobuf](https://github.com/planetscale/vtprotobuf) | `indiretta` | Pacchetto `planetscale/vtprotobuf` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [planttheidea/fast-equals](https://github.com/planttheidea/fast-equals) | `indiretta` | Pacchetto `fast-equals` | [viewer](../../viewer/package-lock.json) |
| [postcss/postcss](https://github.com/postcss/postcss) | `indiretta` | Pacchetto `postcss` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [prettier/eslint-config-prettier](https://github.com/prettier/eslint-config-prettier) | `indiretta` | Pacchetto `eslint-config-prettier` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [prettier/eslint-plugin-prettier](https://github.com/prettier/eslint-plugin-prettier) | `indiretta` | Pacchetto `eslint-plugin-prettier` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [prettier/prettier](https://github.com/prettier/prettier) | `indiretta` | Pacchetto `prettier` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [prettier/prettier-linter-helpers](https://github.com/prettier/prettier-linter-helpers) | `indiretta` | Pacchetto `prettier-linter-helpers` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [primus/eventemitter3](https://github.com/primus/eventemitter3) | `indiretta` | Pacchetto `eventemitter3` | [viewer](../../viewer/package-lock.json) |
| [privatenumber/get-tsconfig](https://github.com/privatenumber/get-tsconfig) | `indiretta` | Pacchetto `get-tsconfig` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [privatenumber/resolve-pkg-maps](https://github.com/privatenumber/resolve-pkg-maps) | `indiretta` | Pacchetto `resolve-pkg-maps` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [prosemirror/prosemirror-changeset](https://code.haverbeke.berlin/prosemirror/prosemirror-changeset) | `indiretta` | Pacchetto `prosemirror-changeset` | [viewer](../../viewer/package-lock.json) |
| [prosemirror/prosemirror-commands](https://code.haverbeke.berlin/prosemirror/prosemirror-commands) | `indiretta` | Pacchetto `prosemirror-commands` | [viewer](../../viewer/package-lock.json) |
| [prosemirror/prosemirror-dropcursor](https://code.haverbeke.berlin/prosemirror/prosemirror-dropcursor) | `indiretta` | Pacchetto `prosemirror-dropcursor` | [viewer](../../viewer/package-lock.json) |
| [prosemirror/prosemirror-gapcursor](https://github.com/prosemirror/prosemirror-gapcursor) | `indiretta` | Pacchetto `prosemirror-gapcursor` | [viewer](../../viewer/package-lock.json) |
| [prosemirror/prosemirror-history](https://code.haverbeke.berlin/prosemirror/prosemirror-history) | `indiretta` | Pacchetto `prosemirror-history` | [viewer](../../viewer/package-lock.json) |
| [prosemirror/prosemirror-inputrules](https://code.haverbeke.berlin/prosemirror/prosemirror-inputrules) | `indiretta` | Pacchetto `prosemirror-inputrules` | [viewer](../../viewer/package-lock.json) |
| [prosemirror/prosemirror-keymap](https://github.com/prosemirror/prosemirror-keymap) | `indiretta` | Pacchetto `prosemirror-keymap` | [viewer](../../viewer/package-lock.json) |
| [prosemirror/prosemirror-model](https://code.haverbeke.berlin/prosemirror/prosemirror-model) | `indiretta` | Pacchetto `prosemirror-model` | [viewer](../../viewer/package-lock.json) |
| [prosemirror/prosemirror-schema-list](https://code.haverbeke.berlin/prosemirror/prosemirror-schema-list) | `indiretta` | Pacchetto `prosemirror-schema-list` | [viewer](../../viewer/package-lock.json) |
| [prosemirror/prosemirror-state](https://github.com/prosemirror/prosemirror-state) | `indiretta` | Pacchetto `prosemirror-state` | [viewer](../../viewer/package-lock.json) |
| [ProseMirror/prosemirror-tables](https://github.com/ProseMirror/prosemirror-tables) | `indiretta` | Pacchetto `prosemirror-tables` | [viewer](../../viewer/package-lock.json) |
| [prosemirror/prosemirror-transform](https://code.haverbeke.berlin/prosemirror/prosemirror-transform) | `indiretta` | Pacchetto `prosemirror-transform` | [viewer](../../viewer/package-lock.json) |
| [prosemirror/prosemirror-view](https://code.haverbeke.berlin/prosemirror/prosemirror-view) | `indiretta` | Pacchetto `prosemirror-view` | [viewer](../../viewer/package-lock.json) |
| [protocolbuffers/protobuf-go](https://github.com/protocolbuffers/protobuf-go) | `indiretta` | Pacchetto `google.golang.org/protobuf` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [ProtonMail/go-crypto](https://github.com/ProtonMail/go-crypto) | `indiretta` | Pacchetto `ProtonMail/go-crypto` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [pydantic/httpx2](https://github.com/pydantic/httpx2) | `indiretta` | Pacchetti `httpcore2`, `httpx2`, `httpx2-jsfetch` | [motore](../../uv.lock) |
| [pydantic/pydantic](https://github.com/pydantic/pydantic) | `indiretta` | Pacchetti `pydantic`, `pydantic-core` | [motore](../../uv.lock) |
| [pydantic/typing-inspection](https://github.com/pydantic/typing-inspection) | `indiretta` | Pacchetto `typing-inspection` | [motore](../../uv.lock) |
| [pyparsing/pyparsing](https://github.com/pyparsing/pyparsing) | `indiretta` | Pacchetto `pyparsing` | [motore](../../uv.lock) |
| [python-attrs/attrs](https://github.com/python-attrs/attrs) | `indiretta` | Pacchetto `attrs` | [motore](../../uv.lock) |
| [python-cffi/cffi](https://github.com/python-cffi/cffi) | `indiretta` | Pacchetto `cffi` | [motore](../../uv.lock) |
| [python-hyper/h11](https://github.com/python-hyper/h11) | `indiretta` | Pacchetto `h11` | [motore](../../uv.lock) |
| [python-jsonschema/jsonschema-specifications](https://github.com/python-jsonschema/jsonschema-specifications) | `indiretta` | Pacchetto `jsonschema-specifications` | [motore](../../uv.lock) |
| [python-jsonschema/referencing](https://github.com/python-jsonschema/referencing) | `indiretta` | Pacchetto `referencing` | [motore](../../uv.lock) |
| [python/typing_extensions](https://github.com/python/typing_extensions) | `indiretta` | Pacchetto `typing-extensions` | [motore](../../uv.lock) |
| [Qix-/color-convert](https://github.com/Qix-/color-convert) | `indiretta` | Pacchetto `color-convert` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [r-efi/r-efi](https://github.com/r-efi/r-efi) | `indiretta` | Pacchetto `r-efi` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rapidfuzz/strsim-rs](https://github.com/rapidfuzz/strsim-rs) | `indiretta` | Pacchetto `strsim` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [Raynos/function-bind](https://github.com/Raynos/function-bind) | `indiretta` | Pacchetto `function-bind` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [rcrowley/go-metrics](https://github.com/rcrowley/go-metrics) | `indiretta` | Pacchetto `rcrowley/go-metrics` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [recharts/recharts](https://github.com/recharts/recharts) | `indiretta` | Pacchetto `recharts` | [viewer](../../viewer/package-lock.json) |
| [redox-os/kernel](https://gitlab.redox-os.org/redox-os/kernel) | `indiretta` | Pacchetto `redox_syscall` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [redox-os/libredox](https://gitlab.redox-os.org/redox-os/libredox) | `indiretta` | Pacchetto `libredox` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [redox-os/users](https://gitlab.redox-os.org/redox-os/users) | `indiretta` | Pacchetto `redox_users` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [reduxjs/react-redux](https://github.com/reduxjs/react-redux) | `indiretta` | Pacchetto `react-redux` | [viewer](../../viewer/package-lock.json) |
| [reduxjs/redux](https://github.com/reduxjs/redux) | `indiretta` | Pacchetto `redux` | [viewer](../../viewer/package-lock.json) |
| [reduxjs/redux-thunk](https://github.com/reduxjs/redux-thunk) | `indiretta` | Pacchetto `redux-thunk` | [viewer](../../viewer/package-lock.json) |
| [reduxjs/redux-toolkit](https://github.com/reduxjs/redux-toolkit) | `indiretta` | Pacchetto `@reduxjs/toolkit` | [viewer](../../viewer/package-lock.json) |
| [reduxjs/reselect](https://github.com/reduxjs/reselect) | `indiretta` | Pacchetto `reselect` | [viewer](../../viewer/package-lock.json) |
| [retep998/winapi-rs](https://github.com/retep998/winapi-rs) | `indiretta` | Pacchetti `winapi`, `winapi-i686-pc-windows-gnu`, `winapi-x86_64-pc-windows-gnu` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [Rich-Harris/estree-walker](https://github.com/Rich-Harris/estree-walker) | `indiretta` | Pacchetto `estree-walker` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [Rich-Harris/is-reference](https://github.com/Rich-Harris/is-reference) | `indiretta` | Pacchetto `is-reference` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [Rich-Harris/locate-character](https://gitlab.com/Rich-Harris/locate-character) | `indiretta` | Pacchetto `locate-character` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [rich-harris/magic-string](https://github.com/rich-harris/magic-string) | `indiretta` | Pacchetto `magic-string` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [rolldown/plugins](https://github.com/rolldown/plugins) | `indiretta` | Pacchetto `@rolldown/pluginutils` | [viewer](../../viewer/package-lock.json) |
| [rolldown/rolldown](https://github.com/rolldown/rolldown) | `indiretta` | Pacchetti `@rolldown/binding-android-arm-eabi`, `@rolldown/binding-android-arm64`, `@rolldown/binding-darwin-arm64` e altri 14 | [viewer](../../viewer/package-lock.json) |
| [rollup/rollup](https://github.com/rollup/rollup) | `indiretta` | Pacchetti `@rollup/rollup-android-arm-eabi`, `@rollup/rollup-android-arm64`, `@rollup/rollup-darwin-arm64` e altri 18 | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [rust-lang/cc-rs](https://github.com/rust-lang/cc-rs) | `indiretta` | Pacchetti `cc`, `find-msvc-tools` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-lang/cfg-if](https://github.com/rust-lang/cfg-if) | `indiretta` | Pacchetto `cfg-if` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-lang/flate2-rs](https://github.com/rust-lang/flate2-rs) | `indiretta` | Pacchetto `flate2` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-lang/futures-rs](https://github.com/rust-lang/futures-rs) | `indiretta` | Pacchetti `futures-channel`, `futures-core`, `futures-executor` e altri 5 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-lang/glob](https://github.com/rust-lang/glob) | `indiretta` | Pacchetto `glob` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-lang/hashbrown](https://github.com/rust-lang/hashbrown) | `indiretta` | Pacchetto `hashbrown` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-lang/libc](https://github.com/rust-lang/libc) | `indiretta` | Pacchetto `libc` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-lang/log](https://github.com/rust-lang/log) | `indiretta` | Pacchetto `log` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-lang/pkg-config-rs](https://github.com/rust-lang/pkg-config-rs) | `indiretta` | Pacchetto `pkg-config` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-lang/regex](https://github.com/rust-lang/regex) | `indiretta` | Pacchetti `regex`, `regex-automata`, `regex-syntax` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-lang/rustc-hash](https://github.com/rust-lang/rustc-hash) | `indiretta` | Pacchetto `rustc-hash` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-lang/socket2](https://github.com/rust-lang/socket2) | `indiretta` | Pacchetto `socket2` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-mobile/ndk](https://github.com/rust-mobile/ndk) | `indiretta` | Pacchetti `ndk`, `ndk-sys` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-num/num-traits](https://github.com/rust-num/num-traits) | `indiretta` | Pacchetto `num-traits` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-phf/rust-phf](https://github.com/rust-phf/rust-phf) | `indiretta` | Pacchetti `phf`, `phf_codegen`, `phf_generator` e altri 2 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-random/getrandom](https://github.com/rust-random/getrandom) | `indiretta` | Pacchetto `getrandom` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-windowing/android-ndk-rs](https://github.com/rust-windowing/android-ndk-rs) | `indiretta` | Pacchetto `ndk-context` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-windowing/keyboard-types](https://github.com/rust-windowing/keyboard-types) | `indiretta` | Pacchetto `keyboard-types` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-windowing/raw-window-handle](https://github.com/rust-windowing/raw-window-handle) | `indiretta` | Pacchetto `raw-window-handle` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-windowing/softbuffer](https://github.com/rust-windowing/softbuffer) | `indiretta` | Pacchetto `softbuffer` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rust-windowing/winit](https://github.com/rust-windowing/winit) | `indiretta` | Pacchetto `dpi` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [RustCrypto/hashes](https://github.com/RustCrypto/hashes) | `indiretta` | Pacchetto `sha2` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [RustCrypto/traits](https://github.com/RustCrypto/traits) | `indiretta` | Pacchetti `crypto-common`, `digest` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [RustCrypto/utils](https://github.com/RustCrypto/utils) | `indiretta` | Pacchetti `block-buffer`, `cpufeatures` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [rvagg/node-errno](https://github.com/rvagg/node-errno) | `indiretta` | Pacchetto `errno` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [rvagg/prr](https://github.com/rvagg/prr) | `indiretta` | Pacchetto `prr` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [RyanZim/universalify](https://github.com/RyanZim/universalify) | `indiretta` | Pacchetto `universalify` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [samn/json-stable-stringify](https://github.com/samn/json-stable-stringify) | `indiretta` | Pacchetto `json-stable-stringify-without-jsonify` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [samverschueren/clean-regexp](https://github.com/samverschueren/clean-regexp) | `indiretta` | Pacchetto `clean-regexp` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [santhosh-tekuri/jsonschema](https://github.com/santhosh-tekuri/jsonschema) | `indiretta` | Pacchetto `santhosh-tekuri/jsonschema/v6` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [seanmonstar/httparse](https://github.com/seanmonstar/httparse) | `indiretta` | Pacchetto `httparse` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [seanmonstar/reqwest](https://github.com/seanmonstar/reqwest) | `indiretta` | Pacchetto `reqwest` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [seanmonstar/try-lock](https://github.com/seanmonstar/try-lock) | `indiretta` | Pacchetto `try-lock` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [seanmonstar/want](https://github.com/seanmonstar/want) | `indiretta` | Pacchetto `want` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [secure-systems-lab/go-securesystemslib](https://github.com/secure-systems-lab/go-securesystemslib) | `indiretta` | Pacchetto `secure-systems-lab/go-securesystemslib` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [segmentio/asm](https://github.com/segmentio/asm) | `indiretta` | Pacchetto `segmentio/asm` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [serde-rs/serde](https://github.com/serde-rs/serde) | `indiretta` | Pacchetti `serde`, `serde_core`, `serde_derive` e altri 1 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [SergioBenitez/cookie-rs](https://github.com/SergioBenitez/cookie-rs) | `indiretta` | Pacchetto `cookie` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [SergioBenitez/version_check](https://github.com/SergioBenitez/version_check) | `indiretta` | Pacchetto `version_check` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [servo/core-foundation-rs](https://github.com/servo/core-foundation-rs) | `indiretta` | Pacchetti `core-foundation`, `core-foundation-sys`, `core-graphics` e altri 1 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [servo/html5ever](https://github.com/servo/html5ever) | `indiretta` | Pacchetti `html5ever`, `markup5ever`, `tendril` e altri 1 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [servo/rust-cssparser](https://github.com/servo/rust-cssparser) | `indiretta` | Pacchetti `cssparser`, `cssparser-macros` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [servo/rust-fnv](https://github.com/servo/rust-fnv) | `indiretta` | Pacchetto `fnv` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [servo/rust-url](https://github.com/servo/rust-url) | `indiretta` | Pacchetti `form_urlencoded`, `idna`, `percent-encoding` e altri 1 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [servo/string-cache](https://github.com/servo/string-cache) | `indiretta` | Pacchetti `string_cache`, `string_cache_codegen` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [servo/stylo](https://github.com/servo/stylo) | `indiretta` | Pacchetti `selectors`, `servo_arc` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [sethmlarson/truststore](https://github.com/sethmlarson/truststore) | `indiretta` | Pacchetto `truststore` | [motore](../../uv.lock) |
| [sfackler/foreign-types](https://github.com/sfackler/foreign-types) | `indiretta` | Pacchetti `foreign-types`, `foreign-types-macros`, `foreign-types-shared` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [shibumi/go-pathspec](https://github.com/shibumi/go-pathspec) | `indiretta` | Pacchetto `shibumi/go-pathspec` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [shtylman/node-stackback](https://github.com/shtylman/node-stackback) | `indiretta` | Pacchetto `stackback` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [shuding/stable-hash](https://github.com/shuding/stable-hash) | `indiretta` | Pacchetto `stable-hash` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sigstore/protobuf-specs](https://github.com/sigstore/protobuf-specs) | `indiretta` | Pacchetto `sigstore/protobuf-specs` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [sigstore/rekor](https://github.com/sigstore/rekor) | `indiretta` | Pacchetto `sigstore/rekor` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [sigstore/rekor-tiles](https://github.com/sigstore/rekor-tiles) | `indiretta` | Pacchetto `sigstore/rekor-tiles/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [sigstore/sigstore](https://github.com/sigstore/sigstore) | `indiretta` | Pacchetto `sigstore/sigstore` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [sigstore/sigstore-go](https://github.com/sigstore/sigstore-go) | `indiretta` | Pacchetto `sigstore/sigstore-go` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [sigstore/timestamp-authority](https://github.com/sigstore/timestamp-authority) | `indiretta` | Pacchetto `sigstore/timestamp-authority/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [sindresorhus/builtin-modules](https://github.com/sindresorhus/builtin-modules) | `indiretta` | Pacchetto `builtin-modules` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/callsites](https://github.com/sindresorhus/callsites) | `indiretta` | Pacchetto `callsites` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/cli-cursor](https://github.com/sindresorhus/cli-cursor) | `indiretta` | Pacchetto `cli-cursor` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/cli-spinners](https://github.com/sindresorhus/cli-spinners) | `indiretta` | Pacchetto `cli-spinners` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/escape-string-regexp](https://github.com/sindresorhus/escape-string-regexp) | `indiretta` | Pacchetto `escape-string-regexp` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/eslint-plugin-unicorn](https://github.com/sindresorhus/eslint-plugin-unicorn) | `indiretta` | Pacchetto `eslint-plugin-unicorn` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/find-up](https://github.com/sindresorhus/find-up) | `indiretta` | Pacchetto `find-up` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/find-up-simple](https://github.com/sindresorhus/find-up-simple) | `indiretta` | Pacchetto `find-up-simple` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/get-east-asian-width](https://github.com/sindresorhus/get-east-asian-width) | `indiretta` | Pacchetto `get-east-asian-width` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/globals](https://github.com/sindresorhus/globals) | `indiretta` | Pacchetto `globals` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/has-flag](https://github.com/sindresorhus/has-flag) | `indiretta` | Pacchetto `has-flag` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/import-fresh](https://github.com/sindresorhus/import-fresh) | `indiretta` | Pacchetto `import-fresh` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/indent-string](https://github.com/sindresorhus/indent-string) | `indiretta` | Pacchetto `indent-string` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/index-to-position](https://github.com/sindresorhus/index-to-position) | `indiretta` | Pacchetto `index-to-position` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/is-builtin-module](https://github.com/sindresorhus/is-builtin-module) | `indiretta` | Pacchetto `is-builtin-module` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/is-fullwidth-code-point](https://github.com/sindresorhus/is-fullwidth-code-point) | `indiretta` | Pacchetto `is-fullwidth-code-point` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/is-interactive](https://github.com/sindresorhus/is-interactive) | `indiretta` | Pacchetto `is-interactive` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/is-unicode-supported](https://github.com/sindresorhus/is-unicode-supported) | `indiretta` | Pacchetto `is-unicode-supported` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/locate-path](https://github.com/sindresorhus/locate-path) | `indiretta` | Pacchetto `locate-path` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/log-symbols](https://github.com/sindresorhus/log-symbols) | `indiretta` | Pacchetto `log-symbols` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/make-dir](https://github.com/sindresorhus/make-dir) | `indiretta` | Pacchetto `make-dir` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/mimic-function](https://github.com/sindresorhus/mimic-function) | `indiretta` | Pacchetto `mimic-function` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/onetime](https://github.com/sindresorhus/onetime) | `indiretta` | Pacchetto `onetime` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/p-limit](https://github.com/sindresorhus/p-limit) | `indiretta` | Pacchetto `p-limit` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/p-locate](https://github.com/sindresorhus/p-locate) | `indiretta` | Pacchetto `p-locate` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/parent-module](https://github.com/sindresorhus/parent-module) | `indiretta` | Pacchetto `parent-module` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/parse-json](https://github.com/sindresorhus/parse-json) | `indiretta` | Pacchetto `parse-json` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/path-exists](https://github.com/sindresorhus/path-exists) | `indiretta` | Pacchetto `path-exists` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/path-key](https://github.com/sindresorhus/path-key) | `indiretta` | Pacchetto `path-key` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/read-package-up](https://github.com/sindresorhus/read-package-up) | `indiretta` | Pacchetto `read-package-up` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/read-pkg](https://github.com/sindresorhus/read-pkg) | `indiretta` | Pacchetto `read-pkg` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/resolve-from](https://github.com/sindresorhus/resolve-from) | `indiretta` | Pacchetto `resolve-from` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/restore-cursor](https://github.com/sindresorhus/restore-cursor) | `indiretta` | Pacchetto `restore-cursor` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/shebang-regex](https://github.com/sindresorhus/shebang-regex) | `indiretta` | Pacchetto `shebang-regex` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/stdin-discarder](https://github.com/sindresorhus/stdin-discarder) | `indiretta` | Pacchetto `stdin-discarder` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/string-width](https://github.com/sindresorhus/string-width) | `indiretta` | Pacchetto `string-width` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/strip-indent](https://github.com/sindresorhus/strip-indent) | `indiretta` | Pacchetto `strip-indent` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/strip-json-comments](https://github.com/sindresorhus/strip-json-comments) | `indiretta` | Pacchetto `strip-json-comments` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/type-fest](https://github.com/sindresorhus/type-fest) | `indiretta` | Pacchetto `type-fest` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/unicorn-magic](https://github.com/sindresorhus/unicorn-magic) | `indiretta` | Pacchetto `unicorn-magic` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sindresorhus/yocto-queue](https://github.com/sindresorhus/yocto-queue) | `indiretta` | Pacchetto `yocto-queue` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sirupsen/logrus](https://github.com/sirupsen/logrus) | `indiretta` | Pacchetto `sirupsen/logrus` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [smallvec/smallvec](https://github.com/smallvec/smallvec) | `indiretta` | Pacchetto `smallvec` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [smol-rs/atomic-waker](https://github.com/smol-rs/atomic-waker) | `indiretta` | Pacchetto `atomic-waker` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [smol-rs/fastrand](https://github.com/smol-rs/fastrand) | `indiretta` | Pacchetto `fastrand` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [soc/option-ext](https://github.com/soc/option-ext) | `indiretta` | Pacchetto `option-ext` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [spf13/cobra](https://github.com/spf13/cobra) | `indiretta` | Pacchetto `spf13/cobra` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [spf13/pflag](https://github.com/spf13/pflag) | `indiretta` | Pacchetto `spf13/pflag` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [srijs/rust-crc32fast](https://github.com/srijs/rust-crc32fast) | `indiretta` | Pacchetto `crc32fast` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [standard-schema/standard-schema](https://github.com/standard-schema/standard-schema) | `indiretta` | Pacchetti `@standard-schema/spec`, `@standard-schema/utils` | [viewer](../../viewer/package-lock.json) |
| [steveruizok/perfect-freehand](https://github.com/steveruizok/perfect-freehand) | `indiretta` | Pacchetto `perfect-freehand` | [viewer](../../viewer/package-lock.json) |
| [storyyeller/stable_deref_trait](https://github.com/storyyeller/stable_deref_trait) | `indiretta` | Pacchetto `stable_deref_trait` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [strawlab/iana-time-zone](https://github.com/strawlab/iana-time-zone) | `indiretta` | Pacchetti `iana-time-zone`, `iana-time-zone-haiku` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [substack/node-concat-map](https://github.com/substack/node-concat-map) | `indiretta` | Pacchetto `concat-map` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [sunfishcode/linux-raw-sys](https://github.com/sunfishcode/linux-raw-sys) | `indiretta` | Pacchetto `linux-raw-sys` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [SunsetTechuila/is-bun-module](https://github.com/SunsetTechuila/is-bun-module) | `indiretta` | Pacchetto `is-bun-module` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [SuperchupuDev/tinyglobby](https://github.com/SuperchupuDev/tinyglobby) | `indiretta` | Pacchetto `tinyglobby` | [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [sveltejs/acorn-typescript](https://github.com/sveltejs/acorn-typescript) | `indiretta` | Pacchetto `@sveltejs/acorn-typescript` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [sveltejs/devalue](https://github.com/sveltejs/devalue) | `indiretta` | Pacchetto `devalue` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [sveltejs/esrap](https://github.com/sveltejs/esrap) | `indiretta` | Pacchetto `esrap` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [sveltejs/zimmerframe](https://github.com/sveltejs/zimmerframe) | `indiretta` | Pacchetto `zimmerframe` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [swc-project/swc](https://github.com/swc-project/swc) | `indiretta` | Pacchetto `@swc/helpers` | [viewer](../../viewer/package-lock.json) |
| [sysid/sse-starlette](https://github.com/sysid/sse-starlette) | `indiretta` | Pacchetto `sse-starlette` | [motore](../../uv.lock) |
| [tafia/quick-xml](https://github.com/tafia/quick-xml) | `indiretta` | Pacchetto `quick-xml` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [taiki-e/pin-project-lite](https://github.com/taiki-e/pin-project-lite) | `indiretta` | Pacchetto `pin-project-lite` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [taiki-e/portable-atomic](https://github.com/taiki-e/portable-atomic) | `indiretta` | Pacchetto `portable-atomic` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [taiki-e/portable-atomic-util](https://github.com/taiki-e/portable-atomic-util) | `indiretta` | Pacchetto `portable-atomic-util` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [takluyver/jeepney](https://gitlab.com/takluyver/jeepney) | `indiretta` | Pacchetto `jeepney` | [motore](../../uv.lock) |
| [TanStack/store](https://github.com/TanStack/store) | `indiretta` | Pacchetti `@tanstack/react-store`, `@tanstack/store` | [viewer](../../viewer/package-lock.json) |
| [TanStack/table](https://github.com/TanStack/table) | `indiretta` | Pacchetti `@tanstack/react-table`, `@tanstack/table-core` | [viewer](../../viewer/package-lock.json) |
| [TanStack/virtual](https://github.com/TanStack/virtual) | `indiretta` | Pacchetti `@tanstack/react-virtual`, `@tanstack/virtual-core` | [viewer](../../viewer/package-lock.json) |
| [tapjs/foreground-child](https://github.com/tapjs/foreground-child) | `indiretta` | Pacchetto `foreground-child` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [tapjs/signal-exit](https://github.com/tapjs/signal-exit) | `indiretta` | Pacchetto `signal-exit` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [tauri-apps/javascriptcore-rs](https://github.com/tauri-apps/javascriptcore-rs) | `indiretta` | Pacchetti `javascriptcore-rs`, `javascriptcore-rs-sys` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tauri-apps/libappindicator-rs](https://github.com/tauri-apps/libappindicator-rs) | `indiretta` | Pacchetti `libappindicator`, `libappindicator-sys` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tauri-apps/muda](https://github.com/tauri-apps/muda) | `indiretta` | Pacchetto `muda` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tauri-apps/tao](https://github.com/tauri-apps/tao) | `indiretta` | Pacchetti `tao`, `tao-macros` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tauri-apps/tauri-plugin-vibrancy](https://github.com/tauri-apps/tauri-plugin-vibrancy) | `indiretta` | Pacchetto `window-vibrancy` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tauri-apps/tray-icon](https://github.com/tauri-apps/tray-icon) | `indiretta` | Pacchetto `tray-icon` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tauri-apps/webkit2gtk-rs](https://github.com/tauri-apps/webkit2gtk-rs) | `indiretta` | Pacchetti `webkit2gtk`, `webkit2gtk-sys` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tauri-apps/winres](https://github.com/tauri-apps/winres) | `indiretta` | Pacchetto `tauri-winres` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tauri-apps/winrt-notification](https://github.com/tauri-apps/winrt-notification) | `indiretta` | Pacchetto `tauri-winrt-notification` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tauri-apps/wry](https://github.com/tauri-apps/wry) | `indiretta` | Pacchetto `wry` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tchap/go-patricia](https://github.com/tchap/go-patricia) | `indiretta` | Pacchetto `tchap/go-patricia/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [teambition/merge2](https://github.com/teambition/merge2) | `indiretta` | Pacchetto `merge2` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [TedDriggs/darling](https://github.com/TedDriggs/darling) | `indiretta` | Pacchetti `darling`, `darling_core`, `darling_macro` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [TedDriggs/ident_case](https://github.com/TedDriggs/ident_case) | `indiretta` | Pacchetto `ident_case` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [thecodrr/fdir](https://github.com/thecodrr/fdir) | `indiretta` | Pacchetto `fdir` | [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [thejameskyle/min-indent](https://github.com/thejameskyle/min-indent) | `indiretta` | Pacchetto `min-indent` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [theupdateframework/go-tuf](https://github.com/theupdateframework/go-tuf) | `indiretta` | Pacchetto `theupdateframework/go-tuf/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [thlorenz/deep-is](https://github.com/thlorenz/deep-is) | `indiretta` | Pacchetto `deep-is` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [time-rs/time](https://github.com/time-rs/time) | `indiretta` | Pacchetti `time`, `time-core`, `time-macros` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [timvisee/version-compare](https://gitlab.com/timvisee/version-compare) | `indiretta` | Pacchetto `version-compare` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tinylibs/tinybench](https://github.com/tinylibs/tinybench) | `indiretta` | Pacchetto `tinybench` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [tinylibs/tinyexec](https://github.com/tinylibs/tinyexec) | `indiretta` | Pacchetto `tinyexec` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [tinylibs/tinypool](https://github.com/tinylibs/tinypool) | `indiretta` | Pacchetto `tinypool` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [tinylibs/tinyrainbow](https://github.com/tinylibs/tinyrainbow) | `indiretta` | Pacchetto `tinyrainbow` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [tinylibs/tinyspy](https://github.com/tinylibs/tinyspy) | `indiretta` | Pacchetto `tinyspy` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [tokio-rs/bytes](https://github.com/tokio-rs/bytes) | `indiretta` | Pacchetto `bytes` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tokio-rs/mio](https://github.com/tokio-rs/mio) | `indiretta` | Pacchetto `mio` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tokio-rs/slab](https://github.com/tokio-rs/slab) | `indiretta` | Pacchetto `slab` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tokio-rs/tokio](https://github.com/tokio-rs/tokio) | `indiretta` | Pacchetti `tokio`, `tokio-util` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tokio-rs/tracing](https://github.com/tokio-rs/tracing) | `indiretta` | Pacchetti `tracing`, `tracing-core` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tomas/needle](https://github.com/tomas/needle) | `indiretta` | Pacchetto `needle` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) |
| [toml-rs/toml](https://github.com/toml-rs/toml) | `indiretta` | Pacchetti `serde_spanned`, `toml`, `toml_datetime` e altri 3 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tonistiigi/dchapes-mode](https://github.com/tonistiigi/dchapes-mode) | `indiretta` | Pacchetto `tonistiigi/dchapes-mode` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [tonistiigi/fsutil](https://github.com/tonistiigi/fsutil) | `indiretta` | Pacchetto `tonistiigi/fsutil` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [tonistiigi/go-csvvalue](https://github.com/tonistiigi/go-csvvalue) | `indiretta` | Pacchetto `tonistiigi/go-csvvalue` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [tonistiigi/jaeger-ui-rest](https://github.com/tonistiigi/jaeger-ui-rest) | `indiretta` | Pacchetto `tonistiigi/jaeger-ui-rest` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [tonistiigi/units](https://github.com/tonistiigi/units) | `indiretta` | Pacchetto `tonistiigi/units` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [tonistiigi/vt100](https://github.com/tonistiigi/vt100) | `indiretta` | Pacchetto `tonistiigi/vt100` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [toss/es-toolkit](https://github.com/toss/es-toolkit) | `indiretta` | Pacchetto `es-toolkit` | [viewer](../../viewer/package-lock.json) |
| [tower-rs/tower](https://github.com/tower-rs/tower) | `indiretta` | Pacchetti `tower`, `tower-layer`, `tower-service` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [tower-rs/tower-http](https://github.com/tower-rs/tower-http) | `indiretta` | Pacchetto `tower-http` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [toyobayashi/emnapi](https://github.com/toyobayashi/emnapi) | `indiretta` | Pacchetti `@emnapi/core`, `@emnapi/runtime`, `@emnapi/wasi-threads` | [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [toyobayashi/wasm-util](https://github.com/toyobayashi/wasm-util) | `indiretta` | Pacchetto `@tybys/wasm-util` | [Stack Analyzer](../../stack-analyzer/package-lock.json) · [viewer](../../viewer/package-lock.json) |
| [transparency-dev/formats](https://github.com/transparency-dev/formats) | `indiretta` | Pacchetto `transparency-dev/formats` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [transparency-dev/merkle](https://github.com/transparency-dev/merkle) | `indiretta` | Pacchetto `transparency-dev/merkle` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [trifectatechfoundation/zlib-rs](https://github.com/trifectatechfoundation/zlib-rs) | `indiretta` | Pacchetto `zlib-rs` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [typescript-eslint/typescript-eslint](https://github.com/typescript-eslint/typescript-eslint) | `indiretta` | Pacchetti `@typescript-eslint/eslint-plugin`, `@typescript-eslint/parser`, `@typescript-eslint/scope-manager` e altri 6 | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [ueberdosis/tiptap](https://github.com/ueberdosis/tiptap) | `indiretta` | Pacchetti `@tiptap/core`, `@tiptap/extension-blockquote`, `@tiptap/extension-bold` e altri 25 | [viewer](../../viewer/package-lock.json) |
| [un-ts/eslint-plugin-import-x](https://github.com/un-ts/eslint-plugin-import-x) | `indiretta` | Pacchetto `eslint-plugin-import-x` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [un-ts/pkgr](https://github.com/un-ts/pkgr) | `indiretta` | Pacchetto `@pkgr/core` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [un-ts/synckit](https://github.com/un-ts/synckit) | `indiretta` | Pacchetto `synckit` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [unicode-org/icu4x](https://github.com/unicode-org/icu4x) | `indiretta` | Pacchetti `icu_collections`, `icu_locale_core`, `icu_normalizer` e altri 15 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [unicode-rs/unicode-segmentation](https://github.com/unicode-rs/unicode-segmentation) | `indiretta` | Pacchetto `unicode-segmentation` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [unjs/magicast](https://github.com/unjs/magicast) | `indiretta` | Pacchetto `magicast` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [unjs/pathe](https://github.com/unjs/pathe) | `indiretta` | Pacchetto `pathe` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [unjs/std-env](https://github.com/unjs/std-env) | `indiretta` | Pacchetto `std-env` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [unjs/uqr](https://github.com/unjs/uqr) | `indiretta` | Pacchetto `uqr` | [viewer](../../viewer/package-lock.json) |
| [unrs/unrs-resolver](https://github.com/unrs/unrs-resolver) | `indiretta` | Pacchetti `@unrs/resolver-binding-darwin-arm64`, `@unrs/resolver-binding-darwin-x64`, `@unrs/resolver-binding-freebsd-x64` e altri 13 | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [upsuper/dtoa-short](https://github.com/upsuper/dtoa-short) | `indiretta` | Pacchetto `dtoa-short` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [uuid-rs/uuid](https://github.com/uuid-rs/uuid) | `indiretta` | Pacchetto `uuid` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [valyala/fastjson](https://github.com/valyala/fastjson) | `indiretta` | Pacchetto `valyala/fastjson` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [vektah/gqlparser](https://github.com/vektah/gqlparser) | `indiretta` | Pacchetto `vektah/gqlparser/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [vercel/ms](https://github.com/vercel/ms) | `indiretta` | Pacchetto `ms` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [vitest-dev/eslint-plugin-vitest](https://github.com/vitest-dev/eslint-plugin-vitest) | `indiretta` | Pacchetto `@vitest/eslint-plugin` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [wasm-bindgen/wasm-bindgen](https://github.com/wasm-bindgen/wasm-bindgen) | `indiretta` | Pacchetti `js-sys`, `wasm-bindgen`, `wasm-bindgen-futures` e altri 4 | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [watson/ci-info](https://github.com/watson/ci-info) | `indiretta` | Pacchetto `ci-info` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [WebReflection/flatted](https://github.com/WebReflection/flatted) | `indiretta` | Pacchetto `flatted` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [WebReflection/html-escaper](https://github.com/WebReflection/html-escaper) | `indiretta` | Pacchetto `html-escaper` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [winnow-rs/winnow](https://github.com/winnow-rs/winnow) | `indiretta` | Pacchetto `winnow` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [withoutboats/heck](https://github.com/withoutboats/heck) | `indiretta` | Pacchetto `heck` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [World/Rust/soup3-rs](https://gitlab.gnome.org/World/Rust/soup3-rs) | `indiretta` | Pacchetti `soup3`, `soup3-sys` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [wravery/webview2-rs](https://github.com/wravery/webview2-rs) | `indiretta` | Pacchetti `webview2-com`, `webview2-com-macros`, `webview2-com-sys` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [xeipuuv/gojsonpointer](https://github.com/xeipuuv/gojsonpointer) | `indiretta` | Pacchetto `xeipuuv/gojsonpointer` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [xeipuuv/gojsonreference](https://github.com/xeipuuv/gojsonreference) | `indiretta` | Pacchetto `xeipuuv/gojsonreference` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [xhit/go-str2duration](https://github.com/xhit/go-str2duration) | `indiretta` | Pacchetto `xhit/go-str2duration/v2` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [xtermjs/xterm.js](https://github.com/xtermjs/xterm.js) | `indiretta` | Pacchetti `@xterm/addon-fit`, `@xterm/xterm` | [viewer](../../viewer/package-lock.json) |
| [xyflow/xyflow](https://github.com/xyflow/xyflow) | `indiretta` | Pacchetti `@xyflow/react`, `@xyflow/system` | [viewer](../../viewer/package-lock.json) |
| [yaahc/displaydoc](https://github.com/yaahc/displaydoc) | `indiretta` | Pacchetto `displaydoc` | [desktop](../../apps/desktop/src-tauri/Cargo.lock) |
| [yaml/go-yaml](https://github.com/yaml/go-yaml) | `indiretta` | Pacchetti `go.yaml.in/yaml/v2`, `go.yaml.in/yaml/v3`, `go.yaml.in/yaml/v4` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [yargs/cliui](https://github.com/yargs/cliui) | `indiretta` | Pacchetto `@isaacs/cliui` | [CSS](../../daodan/core/indexers/css_engines/package-lock.json) · [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [yashtewari/glob-intersection](https://github.com/yashtewari/glob-intersection) | `indiretta` | Pacchetto `yashtewari/glob-intersection` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [yobacca/natural-orderby](https://github.com/yobacca/natural-orderby) | `indiretta` | Pacchetto `natural-orderby` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
| [youmark/pkcs8](https://github.com/youmark/pkcs8) | `indiretta` | Pacchetto `youmark/pkcs8` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [zclconf/go-cty](https://github.com/zclconf/go-cty) | `indiretta` | Pacchetto `zclconf/go-cty` | [lettore Dockerfile](../../daodan/core/premap/go.mod) |
| [zloirock/core-js](https://github.com/zloirock/core-js) | `indiretta` | Pacchetto `core-js-compat` | [Stack Analyzer](../../stack-analyzer/package-lock.json) |
