# `daodan.core.boxes`: le black box dell'analisi

Una black box è un compito della pipeline con un ingresso e un'uscita fissi e un modello qualsiasi dietro: il
modello piccolo che addestreremo, un'API compatibile con OpenAI, un harness locale, un server MCP. Cambia il motore,
non il contratto né il record.

## Contratto

`boxes.run(box, given, engine, project)` dà sempre lo stesso record (`daodan/box/v1`):

| Campo | Che cosa dice |
| --- | --- |
| `state` | `stub` senza motore, `failed` se l'impostazione non si legge o nessuna chiamata ha risposta, `ran` altrimenti |
| `engine` | il motore che ha risposto (`openai`, `command`, `mcp`, `claude`, `codex`) |
| `output` | la risposta, valida per lo schema del box e controllata sul progetto (`check`) |
| `gaps` | ciò che manca o è stato scartato, con il motivo |

Ogni box (`Box`) dichiara lo schema JSON dell'uscita, `asked(given, ask, project)` e `check`. `asked` costruisce la
risposta con le chiamate che servono: ogni `ask(system, schema, text)` è una chiamata al motore, con la sua istruzione,
lo schema della sua risposta e il testo che il modello legge. Il contesto lo costruisce Daodan, in modo statico; il
modello dà solo la risposta. Lo schema va nel testo solo ai motori che non decodificano su di esso: un endpoint
compatibile con OpenAI lo riceve in `response_format` e non ne legge i token due volte. Il testo di ogni chiamata passa
da Secretlint prima di arrivare a qualsiasi motore; senza mascheramento non parte nulla. Una chiamata che fallisce
lascia il suo gap e le altre proseguono. Un elemento che viola lo schema viene scartato da solo
(`box_item_malformed`), gli altri restano.

## Motori

Il motore di un box si imposta con un oggetto JSON in `DAODAN_BOX_<NOME>` (per esempio `DAODAN_BOX_COMMANDS`),
altrimenti in `DAODAN_BOX`, che vale per tutti i box. La chiave non sta mai nell'impostazione: `api_key_env` nomina
la variabile che la contiene.

```sh
# il modello piccolo sotto llama-server, vLLM o Ollama, oppure un'API ospitata (decodifica allo schema)
DAODAN_BOX_COMMANDS='{"engine": "openai", "base_url": "http://127.0.0.1:8080/v1", "model": "daodan-commands"}'
DAODAN_BOX_COMMANDS='{"engine": "openai", "base_url": "https://api.openai.com/v1", "model": "gpt-5", "api_key_env": "OPENAI_API_KEY"}'
# un harness locale qualsiasi: prompt sullo standard input, risposta sullo standard output
DAODAN_BOX_COMMANDS='{"engine": "command", "argv": ["ollama", "run", "qwen3"]}'
DAODAN_BOX_COMMANDS='{"engine": "claude"}'
# un tool di un server MCP, avviato con le sue parole o raggiunto al suo indirizzo
DAODAN_BOX_COMMANDS='{"engine": "mcp", "server": {"command": "uvx", "args": ["my-model-server"]}, "tool": "complete"}'
DAODAN_BOX_COMMANDS='{"engine": "mcp", "server": {"url": "http://127.0.0.1:9000/mcp"}, "tool": "complete"}'
```

Un harness o un server MCP partono in una cartella vuota tutta loro, mai in quella del progetto. Il tool MCP riceve,
tra `prompt`, `system` e `schema`, quelli che il suo schema dichiara.

## Il box `commands`

Per ogni modulo del progetto, come il passo dinamico lo avvia dal vivo e come ne esegue i test. Daodan conosce i
moduli (il grafo statico) e trova da solo ciò che può: la pre-mappa legge la configurazione di ogni build tool con il
suo lettore ufficiale e dà avvii e test. Il modello conferma quei comandi per ogni modulo, li corregge, o costruisce
dai file del modulo quelli che mancano.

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

## Il box `runnable`

Il primo dei due step che danno i comandi al passo dinamico (`benchmarks/box-context/README.md`, sezione 5): quali
moduli del progetto si avviano e si osservano, di che tipo sono e che cosa fanno. Il codice non decide nulla: raccoglie
ciò che sa con certezza, e il giudizio è solo del modello. Nessun file del progetto si legge o si esegue.

- **Ingresso** (`daodan/box/runnable-input/v1`): `modules`, una riga per modulo del grafo, con l'unità che gli dà il
  box `commands`: id del grafo, cartella, manifest, tipo di pacchetto, la descrizione del manifest (`says`), linguaggi,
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
  lettura. Il file tenuto è il record del box (`runnable-box.json`), non una terza copia del grafo.
- **Pipeline**: non è ancora collegato. Entra, e `commands` chiede solo i suoi moduli, dopo la misura sui tredici
  casi (criterio di successo nella stessa sezione 5).

## Comandi

```sh
daodan box commands <manifest.sqlite>                  # il record dell'analisi, chiesto al motore impostato
daodan box commands <manifest.sqlite> --input          # l'ingresso, senza chiedere nulla
daodan box commands <manifest.sqlite> --prompt         # i testi delle prime chiamate (gli indici)
daodan box commands input.json --root <progetto> --engine '{"engine": "claude"}'
daodan box runnable <manifest.sqlite> --prompt         # le righe dei moduli, senza chiedere nulla
```
