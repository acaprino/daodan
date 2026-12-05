# Scoperta statica di comandi di avvio e test

[Box context, sezione 5](../box-context/README.md#5-gli-avvii-e-i-test-che-servono-al-passo-dinamico-da-misurare) definisce i moduli di interesse. Il primo substep decide quali moduli si possono avviare e osservare. Il secondo cerca come avviarli e testarli. Questa libreria sperimenta la parte programmatica del secondo. Un avvio associato è un segnale per il primo. Un test può appartenere anche a una libreria.

## Contratto

`discover(project, modules=()) -> bytes` restituisce un documento JSON UTF-8. `project` offre due operazioni, `files() -> Iterable[str]` e `read_text(path: str) -> str`. I file costituiscono uno snapshot stabile con percorsi relativi POSIX. Ogni fatto modulo dà la sua cartella, i manifest e, quando note, le tecnologie. La libreria usa solo i file elencati e i fatti ricevuti. L'adattatore del chiamante è responsabile di leggere lo snapshot senza seguire link fuori dal perimetro.

Un comando ha una directory di lavoro, un'invocazione, un tipo, una lista di moduli e una o più fonti. Ogni fonte riporta la classe di prova, il file e la riga a partire da 1. I comandi sono distinti dai moduli. Uno stesso comando dalla radice può avviare più moduli. La vista del modulo filtra il catalogo per appartenenza. Un collegamento sconosciuto resta esplicito, con una lista vuota e una lacuna quando c'è evidenza da spiegare.

Esempio per un'invocazione alla radice che avvia due servizi.

```json
{
  "commands": [
    {
      "cwd": ".",
      "argv": ["docker", "compose", "-f", "compose.yaml", "up", "api"],
      "kind": "start",
      "modules": ["api", "worker"],
      "provenance": [
        {"source": "declared", "file": "compose.yaml", "line": 2},
        {"source": "declared", "file": "compose.yaml", "line": 6}
      ]
    }
  ],
  "gaps": []
}
```

`argv` preserva i confini degli argomenti. Quando la fonte richiede una shell, l'invocazione conserva la shell e il testo originale come suoi argomenti. L'identità usa directory e argomenti. La lista dei moduli usa le cartelle relative come identificativi. Le lacune hanno un codice stabile e, quando disponibile, la posizione della prova incompleta.

Il risultato registra le evidenze e le lacune statiche. Un comando è una descrizione da valutare nel passo successivo. La libreria non avvia processi, non carica codice o plugin del progetto, non valuta espressioni o configurazioni e non consulta rete o ambiente. Le versioni dei parser e di eventuali dati esterni sono fissate prima della corsa.

## Fonti in ordine di evidenza

| Priorità | Fonte | Lettura statica |
| --- | --- | --- |
| 1 | Dichiarazione nel progetto | Script di manifest e task runner, Makefile, justfile, Taskfile, Procfile, direttive Dockerfile, servizi Compose, configurazioni di lancio e CI. Si applica la semantica documentata del formato. |
| 2 | Launcher | File di shell, Batch o PowerShell. L'estensione seleziona il parser e l'interprete. La classificazione richiede segnali nel contenuto. |
| 3 | Ingresso nel codice | Il parser del linguaggio individua un ingresso definito dalla sua specifica. Il launcher deriva dalla toolchain. |
| 4 | Default di framework | Dati fissati di un catalogo mantenuto da terzi. Il progetto fornisce la prova locale da associare alla voce del catalogo. |

Più fonti possono sostenere un'invocazione identica. La precedenza ordina la provenienza e la presentazione. Un'alternativa con un'invocazione diversa resta distinta. Il formato, la versione fissata e i limiti di ogni reader entrano nella scheda della misura prima di interpretare i risultati.

Per codice e markup si interrogano alberi tree-sitter. Per manifest e configurazioni strutturate si usano reader esistenti che espongono i dati e le posizioni, o un albero per ottenere le posizioni esatte. I comandi che valutano il progetto sono esclusi anche quando hanno un'opzione di anteprima. GNU Make, ad esempio, può valutare `$(shell …)` quando legge un Makefile. [Manuale di GNU Make](https://www.gnu.org/software/make/manual/make.html#Shell-Function)

Le CLI che materializzano il file richiedono una verifica specifica. Il JSON canonico di `docker compose config` perde le posizioni e il loader può risolvere include e file di ambiente. Un reader YAML con posizioni permette di usare le dichiarazioni letterali nello snapshot. `task --dry` può eseguire le variabili `sh`. `launch.json` distingue semanticamente `launch` da `attach`. Una CI dichiara shell e directory delle azioni `run` e permette variabili e strategie che richiedono il contesto della corsa. [Compose](https://docs.docker.com/reference/cli/docker/compose/config/) · [PyYAML](https://pyyaml.org/wiki/PyYAMLDocumentation.html) · [Task](https://taskfile.dev/docs/guide/running-tasks) · [VS Code](https://code.visualstudio.com/docs/debugtest/debugging-configuration) · [GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

Per gli ingressi nel codice valgono le convenzioni pubblicate, per esempio il nome dell'ambiente top-level in Python e la combinazione di pacchetto e funzione principale in Go. I default di Netlify sono dati JSON ufficiali con comando e porta di sviluppo. L'uso di una voce richiede una corrispondenza documentata con le tecnologie del modulo e la versione del catalogo. [Python](https://docs.python.org/3/library/__main__.html) · [Go](https://go.dev/ref/spec#Program_execution) · [Netlify Framework Info](https://github.com/netlify/framework-info)

## Pseudocodice

```text
snapshot := index(project.files(), modules)
facts, gaps := read_supported_formats(snapshot, project.read_text)
references := resolve_literal_references(facts, snapshot)
for each candidate in facts ordered by source priority:
    kind, modules, evidence := classify(candidate, references)
    if a run or test is supported:
        add invocation with its evidence and modules
    else if a required fact is unavailable:
        add gap with its location and cause
coalesce equal invocations, union modules and evidence
sort commands, modules, evidence and gaps by stable keys
return canonical_json_utf8(commands, gaps)
```

La risoluzione di riferimenti segue solo collegamenti letterali, con rilevazione di cicli, ambiguità e percorsi oltre la radice. Una dipendenza installata, una ricetta di preparazione o una directory comune da sole non provano che si avvii un modulo. La serializzazione usa chiavi ordinate, separatori fissi e un solo LF finale. Timestamp e misure rimangono nel report del benchmark.

## Misura

La porta della libreria è l'unico punto di ingresso per fixture e corpus. Nelle fixture i comandi e il codice contengono effetti osservabili se eseguiti. La prova verifica che la sola scoperta non li produca. Gli snapshot reali sono letti al commit fissato e i risultati includono i percorsi e le righe per controllare le associazioni.

Il benchmark confronta i byte fra due corse con gli stessi file in ordine diverso. Riporta risultati per progetto, copertura e precisione rispetto alle etichette con fonti, lacune e tempo della sola scoperta. Le etichette descrivono bisogni verificati direttamente nelle fonti. I comandi osservati fuori dalle etichette restano da classificare se l'inventario è parziale. Un segnale può passare oltre il prototipo solo se copre bisogni in almeno due progetti, come per i moduli di interesse in box context.
