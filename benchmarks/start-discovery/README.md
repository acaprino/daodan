# Scoperta statica di comandi di avvio e test

[Box context, sezione 5](../box-context/README.md#5-gli-avvii-e-i-test-che-servono-al-passo-dinamico-da-misurare) definisce i moduli di interesse. La libreria cerca come avviarli e testarli. Un avvio attribuito è anche un segnale per il substep che decide quali moduli sono runnable. I test possono appartenere anche a librerie.

## Contratto

`discover(project, modules=()) -> bytes` riceve uno snapshot immutabile con `files() -> Iterable[str]` e `read_text(path) -> str`. I percorsi sono relativi POSIX e `.` è la radice. Il chiamante delimita lo snapshot, inclusi link ed esclusioni. `Module(folder, manifests=(), technologies=(), runnable=False)` è un fatto opzionale. `runnable=True` indica un bisogno noto al chiamante. Senza fatti, i manifest riconosciuti e i contesti di build locali forniscono cartelle attribuibili. Le tecnologie forniscono una superficie solo quando il dato è univoco e documentato.

Il JSON UTF-8 contiene `commands` e `gaps`. L'identità di un comando è `(cwd, argv)`. La vista del modulo si ricava filtrando `modules`. Gli argomenti conservano la separazione originale. Quando la fonte richiede una shell, l'invocazione conserva la shell e lo script intero. Ogni provenienza dà `source`, `file` e `line` da 1. `source` vale `declared`, `launcher`, `entry_point` o `framework_default` in ordine di priorità. Un riferimento dinamico non risolto resta un gap e non diventa un argomento inventato.

`kind` vale `start` o `test`. `status` vale `candidate` per dichiarazioni e launcher e `proposed` per ingressi nel codice e default. `proposed` richiede conferma umana prima di ogni avvio. Porte e superfici si omettono se ignote o discordanti. Una porta deve avere una fonte nel progetto. Per ogni modulo runnable privo di start si emette un gap con la causa. Nei gap `module`, `file` e `line` sono opzionali quando l'evidenza relativa manca.

Schema JSON (Draft 2020-12).

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object", "required": ["commands", "gaps"], "additionalProperties": false,
  "properties": {
    "commands": {"type": "array", "items": {"$ref": "#/$defs/command"}},
    "gaps": {"type": "array", "items": {"$ref": "#/$defs/gap"}}
  },
  "$defs": {
    "line": {"type": "integer", "minimum": 1},
    "place": {"type": "object", "required": ["source", "file", "line"], "properties": {
      "source": {"enum": ["declared", "launcher", "entry_point", "framework_default"]},
      "file": {"type": "string"}, "line": {"$ref": "#/$defs/line"}
    }},
    "command": {"type": "object", "required": ["cwd", "argv", "kind", "status", "modules", "provenance"],
      "properties": {"cwd": {"type": "string"}, "argv": {"type": "array", "minItems": 1, "items": {"type": "string"}},
        "kind": {"enum": ["start", "test"]}, "status": {"enum": ["candidate", "proposed"]},
        "modules": {"type": "array", "uniqueItems": true, "items": {"type": "string"}},
        "provenance": {"type": "array", "minItems": 1, "items": {"$ref": "#/$defs/place"}},
        "port": {"type": "integer", "minimum": 1, "maximum": 65535}, "surface": {"type": "string"}
    }},
    "gap": {"type": "object", "required": ["code", "why"], "properties": {
      "code": {"type": "string"}, "why": {"type": "string"}, "module": {"type": "string"},
      "file": {"type": "string"}, "line": {"$ref": "#/$defs/line"}
    }}
  }
}
```

Esempio.

```json
{
  "commands": [{
    "cwd": ".", "argv": ["docker", "compose", "-f", "compose.yaml", "up", "api"],
    "kind": "start", "status": "candidate", "modules": ["api", "worker"], "port": 8080,
    "provenance": [{"source": "declared", "file": "compose.yaml", "line": 2}]
  }],
  "gaps": [{"code": "sdk_required", "module": "mobile", "why": "Serve l'SDK per la piattaforma dichiarata."}]
}
```

La libreria legge solo file elencati. I parser sono precaricati da artefatti fissati. La libreria non avvia processi, non importa sorgenti analizzati, non valuta configurazioni o espressioni e non consulta rete o ambiente. Ordinamento di chiavi e array, separatori fissi e un solo LF finale rendono il JSON ripetibile. I tempi appartengono alla misura, fuori dal JSON di scoperta.

## Fonti e reader

| Fonte | Reader scelto |
| --- | --- |
| a · Script npm | `json` per dati e tree-sitter JSON per posizioni, reader Bash di Daodan per il contenuto. Semantica delle invocazioni dai manuali del package manager. |
| a · `[project.scripts]` / `gui-scripts` | `tomllib`, grammatica TOML per le posizioni, `importlib.metadata.EntryPoint` per il riferimento dichiarato. |
| a · Makefile / justfile | Grammatiche tree-sitter Make e Just. Un dry run di GNU Make può valutare `$(shell …)`. Si trattano solo ricette letterali. |
| a · Taskfile / Procfile | PyYAML sui nodi del Taskfile, reader in memoria di Honcho per il Procfile. I comandi estratti vanno al reader della shell. `task --dry` può eseguire le variabili `sh`. |
| a · Dockerfile | Parser BuildKit di Daodan quando isolabile come parser in un contenitore, oppure grammatica tree-sitter Containerfile già confezionata. Serve il contesto dell'immagine per ricavare un comando esterno da `CMD / ENTRYPOINT`. |
| a · Compose | Nodi PyYAML con posizioni per la lettura letterale. Il modello ufficiale `compose config` perde le righe e può risolvere include e file d'ambiente. Le configurazioni che richiedono risoluzione restano gap. |
| a · Configurazioni di lancio / CI | Albero JSONC per VS Code, nodi PyYAML per le azioni `run` della CI e i relativi `shell` e `working-directory`. Si risolvono solo valori locali letterali. |
| b · Launcher | Reader Bash di Daodan. Grammatiche tree-sitter per Batch e PowerShell da qualificare. Con runtime incompatibile si riporta un gap. |
| c · Entry point nel codice | Query AST tree-sitter sui costrutti definiti da Python, Java e Go. Launcher definito dalla rispettiva toolchain. |
| d · Default | Netlify Build Info nel monorepo mantenuto, fissato per revisione. Tree-sitter TypeScript estrae solo i dati letterali delle schede, con prova locale della tecnologia e riferimento alla scheda. |

Fonti dei formati [npm](https://docs.npmjs.com/cli/npm-run/) · [Yarn](https://yarnpkg.com/cli/workspace) · [PyPA](https://packaging.python.org/en/latest/specifications/pyproject-toml/#entry-points) · [Make](https://www.gnu.org/software/make/manual/make.html#Shell-Function) · [Taskfile](https://taskfile.dev/docs/guide/running-tasks) · [Honcho](https://github.com/nickstenning/honcho/blob/main/honcho/environ.py) · [BuildKit](https://github.com/moby/buildkit/tree/master/frontend/dockerfile/parser) · [Compose](https://docs.docker.com/reference/cli/docker/compose/config/) · [VS Code](https://code.visualstudio.com/docs/debugtest/debugging-configuration) · [GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [Python](https://docs.python.org/3/library/__main__.html) · [Go](https://go.dev/ref/spec#Program_execution).

Da Netlify riprendiamo schede dati e precedenza al comando esplicito che invoca il framework. Netlify passa poi ai nomi tipici e al default. Qui i nomi degli script servono solo per risolvere riferimenti e invocarli. Il confronto con il comando della scheda usa gli argomenti dell'AST. [Netlify Build Info](https://github.com/netlify/build/blob/main/packages/build-info/src/get-commands.ts) · [Framework Info](https://github.com/netlify/framework-info)

Da Railpack riprendiamo il piano JSON separato dall'esecutore, il Procfile tra le fonti e il risultato esplicito quando manca uno start. Il suo fallback Node va da script a `main` a file convenzionale. Qui tutti i candidati supportati restano disponibili e il fallback di framework richiede dati mantenuti. [Railpack CLI](https://railpack.com/reference/cli/) · [Railpack Node](https://railpack.com/languages/node/) · [Railpack Procfile](https://railpack.com/config/procfile)

## Regola di decisione

1. Conservare le uscite grezze per i tredici casi di `box-context/cases.py`. Valutarle contro `box-context/needed/` quando saranno disponibili le etichette. Fino a quel momento conteggi e tempi descrivono il prototipo e copertura e precisione restano senza misura.
2. Una fonte entra nel nucleo solo se trova almeno un comando atteso esclusivo in ciascuno di almeno due progetti. Per misurare l'esclusività si disabilita una fonte alla volta e si ripetono le stesse corse. Una fonte con un solo caso d'uso resta una lacuna.
3. Controllo di regressione noto su Actual. Tra i candidati nella radice devono comparire `yarn start:server-dev` e `yarn start:desktop`. Le associazioni seguono le catene e citano le dichiarazioni lette. [Manifest fissato](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/package.json#L20)
4. Misurare il tempo della sola scoperta e controllare i byte tra due corse con file e fatti riordinati. Le fixture contengono effetti osservabili che rimangono assenti quando si analizza il loro testo.

La CI di Daodan non esegue il corpus. Le etichette sono in `benchmarks/box-context/needed/`.


## Pseudocodice

```text
snapshot := indicizza l'elenco dei file e i fatti opzionali sui moduli
raccogli dichiarazioni (a) e launcher (b) con reader statici e posizioni
raccogli ingressi AST (c) e default da catalogo fissato (d)
per ogni candidato, interpreta i soli argomenti letterali dell'AST
crea riferimenti verso script, workspace, file e servizi risolvibili
segui i riferimenti con visita del grafo e registra cicli o ambiguità
classifica start/test dai processi raggiunti e dalla semantica dichiarata
attribuisci i moduli dei processi raggiunti e conserva tutte le prove
emetti c/d come proposed; annota prerequisiti e attribuzioni incerte
unisci per (cwd, argv), preservando prove, moduli e alternative distinte
aggiungi un gap con causa per ogni runnable senza start utilizzabile
ordina per fonte, poi cwd e argv; serializza il JSON in UTF-8
```

Il contesto di un riferimento comprende directory, dialect della shell e dichiarazione del package manager. In una catena si conserva il comando esterno originale. Il calcolo dei moduli usa le destinazioni attestate. La radice di un monorepo è una directory di lancio, non una prova sui moduli avviati. Decisioni condizionali opache, build mancanti, immagini esterne, SDK e piattaforme escluse possono lasciare lacune anche quando esiste un candidato.


## Inventario Daodan

| Fonte | Già in Daodan | Riutilizzo e lavoro mancante |
| --- | --- | --- |
| a · npm | Sì, `premap/npm_start.py`, `npm_tests.py`, `shell.py`. | Si riusa il reader tree-sitter della shell. Il reader npm attuale limita gli avvii per nome e usa il `Context` della pre-mappa. Qui servono righe JSON, catene e classificazione del contenuto. |
| a · Python | Sì, `premap/python_build.py` e `entry_points/flow_entries.py`. | `tomllib` legge lo stesso schema PEP 621. Il collegamento esistente richiede unità di build e snapshot SQLite. Qui servono posizioni TOML nell'input in memoria. |
| a · Make / Just / Task / Procfile | Make parziale, `premap/make.py` e `compose.makes`. | Il model di Make interroga GNU Make e il fallback di Compose scansiona il testo. Riutilizzabili come riferimento, mentre qui serve un AST. Gli altri tre formati non hanno un reader dedicato. |
| a · Dockerfile | Sì, `premap/dockerfile_stages.go` e `dockerfile.py`. | Helper BuildKit lanciato come processo dal modello e legato al contesto di build. Il prototipo può usare un AST in-process e trattare l'immagine o la build mancante come gap. |
| a · Compose | Sì, `premap/compose.py` e `entry_points/flow_entries.py`. | Il reader statico usa PyYAML e fornisce nomi, immagini e profili. Il modello ufficiale ricava build, porte e dipendenze in un processo. Qui i nodi PyYAML forniscono in memoria i campi letterali e le righe. |
| a · Launch / CI | Launch no. CI sì, `premap/renovate.py` e `entry_points/flow_entries.py`. | Il reader CI in Daodan riceve un modello YAML prodotto da un processo Node. Riutilizzare il reader shell per gli step. La CI dichiara anche azioni e trigger, che da soli non sono avvii. |
| b · Launcher | Bash sì, `premap/shell.py` e `compose.started`. Batch e PowerShell no. | Riutilizzare la decodifica dalle foglie dell'AST Bash con il visitatore di `languages/_treesitter.py`. Importare il solo reader evita l'inizializzazione della pre-mappa. |
| c · Entry point | Parziale, `entry_points/flow_entries.py`, `entry_points/python_script.py` e `premap/go.py`. | Lettura di dichiarazioni da snapshot o dopo preparazione. I simboli tree-sitter sono disponibili. Mancano estrazione isolata dei main e generazione di proposte senza toolchain. |
| d · Default | No, `entry_points/frameworks.py` rileva strutture dei framework. | La tabella di comandi rimane del fornitore. Il catalogo applicativo di Daodan non entra nel prototipo. |

I reader tree-sitter sono l'unica libreria interna utilizzabile dalla scoperta. `cases.py` e i moduli del grafo appartengono solo all'adattatore del benchmark. Una funzione di pre-mappa che richiede il suo contesto o un processo non è una dipendenza caricabile dal prototipo.


## Perimetro del prototipo

| Fonte | Copertura del prototipo |
| --- | --- |
| a · npm | Invocazioni e alias in Bash, workspace dichiarati, glob di script, launcher letterali, comandi Node e wrapper documentati. La presenza di un file Node invocato lo rende un candidato anche quando il suo ruolo applicativo resta da verificare. |
| a · Python | Entry point di packaging PEP 621 con posizioni TOML. Un comando installato richiede l'installazione in un eventuale passo successivo. |
| a · Compose e Dockerfile | Servizi e dipendenze letterali, contesto di build locale, porte TCP pubblicate in sintassi lunga e corta. `CMD / ENTRYPOINT` isolati producono un gap sull'immagine. |
| a · Make, Taskfile, Procfile | Ricette e comandi letterali. Il reader Procfile di Honcho viene usato anche per ottenere le posizioni con le sue stesse regole. Just resta un gap. |
| a · Launch e CI | Configurazioni Node letterali di VS Code e step Bash o sh di GitHub Actions. Espressioni CI, GitLab, variabili di debugger e runtime non risolti restano gap. |
| b · Launcher | `.sh` e riferimenti a launcher con shebang, inclusi file senza estensione. Batch e PowerShell producono gap di piattaforma. |
| c / d | Pseudocodice e contratto `proposed`. Il catalogo viene usato per riconoscere invocazioni esplicite, senza produrre default. |

`framework-commands.json` è la proiezione meccanica di tutti i campi `dev.command` esistenti in `src/frameworks/*.json` alla revisione `db4604fc35bcea5dfdb502571ba257ea17d877ca`. I valori sono di Netlify e la licenza MIT è accanto ai dati. Il catalogo storico è archiviato. La fonte d è progettata sulle schede della versione mantenuta. La porta viene sempre dalla dichiarazione del progetto. [Catalogo fissato](https://github.com/netlify/framework-info/tree/db4604fc35bcea5dfdb502571ba257ea17d877ca/src/frameworks)

Per gli script composti, `wcmatch` gestisce i glob di workspace e task. Il reader originale di `npm-run-all` usa Minimatch con i due punti come separatore. Il prototipo adatta quel separatore a `wcmatch` e lascia irrisolti gli argomenti incorporati in un pattern. I wrapper `cross-env` e `nodemon --exec` sono letti secondo la loro semantica CLI, con risoluzione di argomenti letterali. I casi noti sono Actual e tududi per `cross-env` e `nodemon`, Actual e Simplenote per le dichiarazioni Electron da manifest e Make. Lo stesso aggregatore collega gli script di avvio in SandDance. [Manifest di SandDance](https://github.com/microsoft/SandDance/blob/657cd479a2b216fbed0211dc5229bad60d636895/package.json#L23) [npm-run-all](https://github.com/mysticatea/npm-run-all/blob/master/lib/match-tasks.js) · [cross-env](https://github.com/kentcdodds/cross-env#usage) · [nodemon](https://github.com/remy/nodemon#running-non-node-scripts) · [Electron](https://www.electronjs.org/docs/latest/tutorial/tutorial-first-app)

Il parser delle porte in sintassi corta è del Docker SDK. Si usano i suoi campi senza espandere i range. [Docker SDK](https://github.com/docker/docker-py/blob/7.1.0/docker/utils/ports.py)

La copertura sintattica è deliberatamente parziale. Un `cd` dinamico interrompe l'attribuzione successiva, anche dentro un launcher. Una catena con prova di test e avvio si classifica come test, perché l'avvio può preparare il test. Le alternative con directory o argomenti distinti restano nel catalogo.


## Riproduzione remota

Dalla radice del checkout, con Modal configurato, la prima invocazione prova le fixture in un container senza rete. La seconda misura i tredici casi. Su Windows usare una console UTF-8 per i messaggi del client Modal.

```sh
modal run benchmarks/start-discovery/modal_run.py
modal run benchmarks/start-discovery/modal_run.py --measure
```

`benchmark.py` riusa `cases.fetched` per il checkout e `cases.analysed` per il grafo e la pre-mappa statica. L’adattatore predispone solo l’inventario al percorso che `cases.analysed` riusa. Evita la lettura semantica completa e la preparazione di interpreti eventualmente richiesta da quella lettura. I fatti `runnable` sono il segnale di una partenza della pre-mappa o di un framework nella scheda del modulo. I fatti sono input della misura e non costituiscono etichette. Ogni corsa salva i byte grezzi in `results/<caso>.json`. `results/measurement.json` contiene tempi della sola scoperta, conteggi, controllo dei byte e verifica dei due comandi di Actual. `--cases actual` consente di ripetere una prova mirata. Per la riproduzione integrale usare le opzioni predefinite, in un container Linux. GitHub Actions non avvia il corpus né raccoglie automaticamente le fixture di questo benchmark.


La prova sul corpus con py-tree-sitter 0.26.0 si fermava su `otel-demo` durante la visita dell'AST del Makefile. Il benchmark fissa il binding Python a `0.26.1`, che include la correzione upstream alla gestione dei riferimenti di `Point`. Il pin riguarda il solo prototipo. [Segnalazione upstream](https://github.com/tree-sitter/py-tree-sitter/issues/472) · [Release 0.26.1](https://github.com/tree-sitter/py-tree-sitter/pull/518)


## Esito misurato

Modal, Linux x86-64, Python 3.13, py-tree-sitter 0.26.1. Dieci fixture verdi in 0,86 s, con rete bloccata. La misura del corpus usa due letture per caso, invertendo file e fatti modulo nella seconda. I tempi riportano solo la prima scoperta e lasciano fuori checkout e preparazione del grafo. [Fixture su Modal](https://modal.com/apps/alfio-caprino/main/ap-1bIsfqUXPcpA290gLvbD6y) · [Corpus su Modal](https://modal.com/apps/alfio-caprino/main/ap-igeAHoymVxVCQl1p6t8GpO)

| Parametro | Risultato |
| --- | --- |
| Casi completati e con JSON identico | 13 di 13 |
| Candidati di avvio | 94, di cui 93 dichiarati e 1 launcher |
| Candidati di test | 0 nel corpus. Le fixture coprono quelli supportati. |
| Lacune | 404 |
| Tempo della sola scoperta per progetto | 3,5–439,2 ms, mediana 44,6 ms |

In Actual compaiono entrambi i comandi alla radice. `start:desktop` associa `packages/desktop-client` e `packages/desktop-electron`. `start:server-dev` associa `packages/sync-server`. La parte web di quest'ultimo passa per il launcher `bin/watch-browser` con directory calcolata in shell e rimane irrisolta. [Uscita Actual](results/actual.json) · [Misure per caso](results/measurement.json)

### Regola dei due progetti (5 dicembre 2026)

La misura statica ha letto gli oggetti Git dei tredici commit in un container Linux senza rete, usando i fatti
modulo degli snapshot salvati. Due letture in ordine inverso hanno dato lo stesso output in ogni caso.

| Fonte disattivata | Progetti che perdono un comando atteso | Soglia |
| --- | --- | --- |
| Dichiarazioni | Actual (`yarn start:server-dev`), Tududi (`npm start`) | Raggiunta |
| Launcher | Tududi (`npm start`) | 1 progetto su 2 |

Tududi ha bisogno sia dello script npm sia del launcher che lo script richiama. L'ablazione esclude i candidati
della fonte e interrompe i riferimenti verso quei candidati. I metadati dei manifest restano disponibili per
leggere workspace e package manager. Ingressi nel codice e default di framework come fonti autonome sono ancora
da implementare. Il catalogo serve a riconoscere invocazioni già dichiarate.

Il prototipo copre **2 moduli su 33 con un avvio atteso**, su 94 candidati, e **0 test su 33** con il punteggio della
sezione 5. Gli avvii che richiedono una build restano scoperti. Il dettaglio per progetto e modulo è in
[`results/source-comparison.json`](results/source-comparison.json).

Per ripetere la misura, eseguire nel container con gli snapshot salvati e i pacchetti di `requirements.txt`.

1. `python benchmarks/start-discovery/benchmark.py --work <work> --results <risultati> --saved-snapshots --ablate`
2. `python benchmarks/start-discovery/evaluate.py <work> --results <risultati> --out <confronto.json>`
