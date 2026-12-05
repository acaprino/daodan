# Scoperta statica di comandi di avvio e test

[Box context, sezione 5](../box-context/README.md#5-gli-avvii-e-i-test-che-servono-al-passo-dinamico-da-misurare) definisce i moduli di interesse. La libreria cerca come avviarli e testarli. Un avvio attribuito è anche un segnale per il substep che decide quali moduli sono runnable. I test possono appartenere anche a librerie.

## Contratto

`discover(project, modules=()) -> bytes` riceve uno snapshot immutabile con `files() -> Iterable[str]` e `read_text(path) -> str`. I percorsi sono relativi POSIX e `.` è la radice. Il chiamante delimita lo snapshot, inclusi link ed esclusioni. `Module(folder, manifests=(), technologies=(), runnable=False)` è un fatto opzionale. `runnable=True` indica un bisogno noto al chiamante. Senza fatti, i manifest riconosciuti e i contesti di build locali forniscono cartelle attribuibili. Le tecnologie forniscono una superficie solo quando il dato è univoco e documentato.

Il JSON UTF-8 contiene `commands` e `gaps`. L'identità di un comando è `(cwd, argv)`. La vista del modulo si ricava filtrando `modules`. Gli argomenti conservano la separazione originale. Quando la fonte richiede una shell, l'invocazione conserva la shell e lo script intero. Ogni provenienza dà `source`, `file` e `line` da 1. `source` vale `declared`, `launcher`, `entry_point` o `framework_default` in ordine di priorità. Un riferimento dinamico non risolto resta un gap e non diventa un argomento inventato.

`kind` vale `start` o `test`. `status` vale `candidate` per dichiarazioni e launcher e `proposed` per ingressi nel codice e default. `proposed` richiede conferma umana prima di ogni avvio. Porte e superfici si omettono se ignote o discordanti. Una porta deve avere una fonte nel progetto. Per ogni modulo runnable privo di start si emette un gap con la causa. Nei gap `module`, `file` e `line` sono opzionali quando l'evidenza relativa manca.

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
| d · Default | Schede JSON di Netlify Framework Info, fissate per revisione. Tecnologia locale e posizione della dichiarazione, più riferimento alla scheda di origine. |

Fonti dei formati [npm](https://docs.npmjs.com/cli/npm-run/) · [Yarn](https://yarnpkg.com/cli/workspace) · [PyPA](https://packaging.python.org/en/latest/specifications/pyproject-toml/#entry-points) · [Make](https://www.gnu.org/software/make/manual/make.html#Shell-Function) · [Taskfile](https://taskfile.dev/docs/guide/running-tasks) · [Honcho](https://github.com/nickstenning/honcho/blob/main/honcho/environ.py) · [BuildKit](https://github.com/moby/buildkit/tree/master/frontend/dockerfile/parser) · [Compose](https://docs.docker.com/reference/cli/docker/compose/config/) · [VS Code](https://code.visualstudio.com/docs/debugtest/debugging-configuration) · [GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [Python](https://docs.python.org/3/library/__main__.html) · [Go](https://go.dev/ref/spec#Program_execution).

Da Netlify riprendiamo schede dati e precedenza al comando esplicito che invoca il framework. Netlify passa poi ai nomi tipici e al default. Qui i nomi degli script servono solo per risolvere riferimenti e invocarli. Il confronto con il comando della scheda usa gli argomenti dell'AST. [Netlify Build Info](https://github.com/netlify/build/blob/main/packages/build-info/src/get-commands.ts) · [Framework Info](https://github.com/netlify/framework-info)

Da Railpack riprendiamo il piano JSON separato dall'esecutore, il Procfile tra le fonti e il risultato esplicito quando manca uno start. Il suo fallback Node va da script a `main` a file convenzionale. Qui tutti i candidati supportati restano disponibili e il fallback di framework richiede dati mantenuti. [Railpack CLI](https://railpack.com/reference/cli/) · [Railpack Node](https://railpack.com/languages/node/) · [Railpack Procfile](https://railpack.com/config/procfile)

## Regola di decisione

1. Conservare le uscite grezze per i tredici casi di `box-context/cases.py`. Valutarle contro `box-context/needed/` quando saranno disponibili le etichette. Fino a quel momento conteggi e tempi descrivono il prototipo e copertura e precisione restano senza misura.
2. Una fonte entra nel nucleo solo se trova almeno un comando atteso esclusivo in ciascuno di almeno due progetti. Per misurare l'esclusività si disabilita una fonte alla volta e si ripetono le stesse corse. Una fonte con un solo caso d'uso resta una lacuna.
3. Controllo di regressione noto su Actual. Tra i candidati nella radice devono comparire `yarn start:server-dev` e `yarn start:desktop`. Le associazioni seguono le catene e citano le dichiarazioni lette. [Manifest fissato](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/package.json#L20)
4. Misurare il tempo della sola scoperta e controllare i byte tra due corse con file e fatti riordinati. Le fixture contengono effetti osservabili che rimangono assenti quando si analizza il loro testo.

La CI di Daodan non esegue il corpus. Le etichette di verità non sono ancora nel repository.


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
