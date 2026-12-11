# Compiti delegati

Daodan prepara i dati del progetto, definisce la forma della risposta e controlla il risultato.
L’utente sceglie in configurazione lo strumento che svolge ciascun compito. Per esempio,
`commands` cerca i comandi di avvio e di test e `runnable` classifica i moduli e indica quali sono avviabili.
La pipeline legge il risultato attraverso lo stesso contratto indipendentemente dallo strumento scelto.
Gli adattatori disponibili oggi invocano un LLM tramite Mukade, usando un endpoint o un harness locale.

## Contratto

Il risultato di un compito ha il formato versionato `daodan/box/v1`, usato anche dagli snapshot precedenti.

| Campo | Che cosa dice |
| --- | --- |
| `state` | `stub` senza motore, `failed` se l'impostazione non si legge o nessuna chiamata ha risposta, `ran` altrimenti |
| `engine` | il motore che ha risposto (`remote`, `claude_code`, `codex`, `opencode`, `pi`, … via Mukade) |
| `output` | la risposta, valida per lo schema del compito e controllata sul progetto (`check`) |
| `gaps` | ciò che manca o è stato scartato, con il motivo |

Ogni modulo espone `given` per costruire l’ingresso e un oggetto `Task` con nome, versione, schema JSON
dell’uscita e controlli. Nell’implementazione attuale `asked` prepara le chiamate al modello.
Daodan maschera il testo con Secretlint prima dell’invio, verifica la risposta rispetto allo schema e
applica `check` ai dati del progetto. Per esempio, un comando di avvio dichiarato in un file deve
superare il controllo sulla fonte citata. Gli elementi scartati hanno una motivazione in `gaps`.

## Motori

Il motore di un compito si imposta con un oggetto JSON in `DAODAN_TASK_<NOME>` (per esempio `DAODAN_TASK_COMMANDS`),
altrimenti in `DAODAN_TASK`, che vale per tutti i compiti. La chiave non sta mai nell'impostazione: `api_key_env` nomina
la variabile che la contiene.

```sh
# un'API remota o locale (OpenAI Chat/Responses, Anthropic, Ollama, vLLM, llama-server) tramite Mukade CLI
DAODAN_TASK_COMMANDS='{"engine": "remote", "base_url": "http://127.0.0.1:11434/v1", "model": "qwen3"}'
DAODAN_TASK_COMMANDS='{"engine": "remote", "base_url": "https://api.openai.com/v1", "model": "gpt-5", "api_key_env": "OPENAI_API_KEY"}'
# oppure un profilo nominato in MUKADE_DATA_DIR/endpoints.json
DAODAN_TASK_COMMANDS='{"engine": "remote", "endpoint": "analisi"}'
# un harness locale tramite Mukade CLI
DAODAN_TASK_COMMANDS='{"engine": "claude_code"}'
DAODAN_TASK_COMMANDS='{"engine": "codex"}'
```

Ogni chiamata tramite Mukade CLI parte in una cartella vuota tutta sua, mai in quella del progetto.

## Il compito `commands`

Per ogni modulo del progetto, come il passo dinamico lo avvia dal vivo e come ne esegue i test. Daodan conosce i
moduli (il grafo statico) e trova da solo ciò che può: la pre-mappa legge la configurazione di ogni build tool con il
suo lettore ufficiale e dà avvii e test. Il modello conferma quei comandi per ogni modulo, li corregge, o costruisce
dai file del modulo quelli che mancano.

Per le GUI desktop Python, il delegate di `commands` riceve in `gui_imports` la tecnologia
riconosciuta da Stack Analyser e, per ogni import, il modulo Python, il file e la riga.
L’indice delle evidenze comprende anche i sorgenti Python dell’unità interessata. Il delegate
può confrontarli con i punti d’ingresso, i comandi dichiarati e la documentazione per stabilire
se esiste un avvio, in quale cartella e con quali argomenti. Se gli indizi sono insufficienti,
può indicare il motivo in `gaps`. Un avvio esplicito in `[project.gui-scripts]` è disponibile
anche senza un delegate. Le proposte del delegate passano alla scelta dell’utente.

- **Ingresso** (`daodan/box/commands-input/v3`), nulla del progetto eseguito: `modules`, i moduli del grafo a cui un
  file può appartenere, ognuno un'unità (`unit_key`: il nome e, se un altro modulo ha lo stesso nome o la stessa
  cartella in un altro ecosistema, `@root` o `@root@tool`, come `cedinia@cedinia/android`) con cartella, manifest e strumenti; `entries`, i processi che avviano ogni modulo (binari,
  script, servizi: una riga ciascuno, nessuna rotta, al più 8 per modulo e il conto degli altri); `found`, gli avvii e
  i test della pre-mappa come parole; `calls`, le invocazioni rilevate dal tool con cartella e fonte;
  `evidence`, l'indice dei file che possono scrivere un comando, per unità (o il
  sistema intero per ciò che nessun modulo contiene): percorso e dimensione, nessun testo. Sono i file che nessun
  analizzatore di codice legge: quelli dello snapshot senza linguaggio e i file di testo che Git traccia e lo
  snapshot non registra (uno script senza estensione, `.devcontainer/`, `.vscode/`). Senza
  Git questi ultimi mancano, e lo dice il gap `box_evidence_partial`.
- **Chiamate**, un'unità per volta e quattro unità insieme, ognuna di al più 24.000 caratteri, con l'intestazione
  dell'unità (la sua riga, i suoi processi, ciò che la pre-mappa ha trovato): se i suoi file stanno in 24.000
  caratteri si leggono tutti; altrimenti una chiamata `pick` sull'indice sceglie quali. Poi le chiamate `read`, ogni
  riga dopo il suo numero, quanti file ne entrano in una chiamata. L'ultima chiamata di un'unità lo dice (`LAST`) e
  porta ciò che le precedenti hanno dato (`SO FAR`): solo lì il modello può proporre. Le risposte si uniscono, un
  comando una volta sola, ognuno con la sua unità. Le misure sono in `benchmarks/box-context`.
- **Uscita**: `commands`, solo avvii e test, ognuno `confirmed`, `corrected` o `added`, dichiarato con la riga che
  lo contiene (`declared_in`, `has`) o proposto con i punti su cui si basa (`rests_on`, `why`), con i campi che il
  passo dinamico legge (`root`, `argv`, `surface`, `port`, `runner`); `gaps`, un modulo che non si avvia o non ha
  test, e perché. Gli script di orchestrazione di un `workspace` vanno sul sistema intero (`whole_system`) o sui moduli
  avviati (`targets`), mai come avvio proprio del workspace. Un riferimento del corpus (`examples/*/commands.json`) è
  l'etichetta del suo caso (`commands.label`).
- **Controlli**: si scarta, con il motivo, il comando la cui riga non contiene ciò che dice, la proposta che poggia su
  file inesistenti, la cartella che il progetto non ha.
- **Pipeline**: `run_and_observe` tiene il record accanto all'istantanea (`commands-box.json`) prima di eseguire
  qualsiasi cosa, sul grafo statico di `link_calls`; i suoi avvii e test arrivano al passo dinamico come `proposto`,
  mai preselezionati, finché la persona non li conferma.

## Il compito `runnable`

Il primo dei due step che danno i comandi al passo dinamico (`benchmarks/box-context/README.md`, sezione 5): quali
moduli del progetto si avviano e si osservano, di che tipo sono e che cosa fanno. Il codice non decide nulla: raccoglie
ciò che sa con certezza, e il giudizio è solo del modello. Nessun file del progetto si legge o si esegue.

- **Ingresso** (`daodan/box/runnable-input/v1`): `modules`, una riga per modulo del grafo, con l'unità che gli dà il
  compito `commands`: id del grafo, cartella, manifest, tipo di pacchetto, la descrizione del manifest (`says`), linguaggi,
  numero di file sorgente, strumenti, framework e superfici delle sue tecnologie, i processi che lo avviano, gli avvii
  della pre-mappa nella sua cartella, i moduli del progetto da cui dipende e che dipendono da lui.
- **Chiamate**: le righe, una riga JSON per modulo, quante ne stanno in 24.000 caratteri: una chiamata per quasi
  tutti i progetti.
- **Uscita (v9, `daodan/core/module_taxonomy.py`)**: `modules`, per ogni unità `category` (`module` o `support`, `null`
  se indecidibile), `kind` (`app`, `service`, `worker`, `cli`, `library`, `plugin` per `module`; `workspace`, `config`,
  `tooling`, `test`, `benchmark`, `example`, `docs` per `support`; `engine` è rimosso), `surfaces` (sottoinsieme di
  `registry_build.SURFACES`, non vuoto solo per `module`/`app`), `runnable` (`bool`) e `description`. Specifica e regole
  di confine in `docs/architecture/steps/04-find-modules.md` («Canonical module taxonomy»).
- **Controlli**: ogni risposta riceve l'id del grafo; si scarta, con il motivo, la risposta per un modulo che il
  progetto non ha e la seconda per lo stesso modulo; eventuali contraddizioni ortogonali della risposta del modello
  vengono segnalate come gap `box_module_inconsistent` senza sovrascrivere la parola del modello; i moduli rimasti senza
  risposta si dicono (`box_modules_unanswered`).
- **Dove manca il giudizio il modulo resta dentro** (`runnable.units`): passano tutti i moduli se il record non è
  `ran`, e ogni modulo senza risposta. Ciò che il modello dice di un modulo vale com'è.
- **Registro dei moduli** (`runnable.registry`): ogni riga dell'ingresso con le parole del modello, unite per id alla
  lettura. Il file tenuto è il record del compito (`runnable-box.json`), non una terza copia del grafo.
- **Pipeline**: non è ancora collegato. Entra, e `commands` chiede solo i suoi moduli, dopo la misura sui tredici
  casi (criterio di successo nella stessa sezione 5).

## Comandi

La CLI accetta anche il nome precedente `daodan box`. Le impostazioni `DAODAN_BOX_<NOME>` e `DAODAN_BOX`
rimangono valide. L’impostazione specifica del compito ha precedenza su quella generale.
A parità di ambito prevale il nome `DAODAN_TASK` o `DAODAN_TASK_<NOME>`.

```sh
daodan delegate commands <manifest.sqlite>                  # il record dell'analisi, chiesto al motore impostato
daodan delegate commands <manifest.sqlite> --input          # l'ingresso, senza chiedere nulla
daodan delegate commands <manifest.sqlite> --prompt         # i testi delle prime chiamate (gli indici)
daodan delegate commands input.json --root <progetto> --engine '{"engine": "claude_code"}'
daodan delegate runnable <manifest.sqlite> --prompt         # le righe dei moduli, senza chiedere nulla
```
