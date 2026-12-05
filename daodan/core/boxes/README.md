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

Trova come ogni modulo, servizio, worker, interfaccia e strumento si avvia, si testa, si costruisce, si prepara e si
fa il debug, in ogni ambiente che il progetto dichiara; dove il progetto non dichiara nulla, propone un comando.

- **Ingresso** (`daodan/box/commands-input/v2`), il grafo statico: `modules` ed `edges` (il pacchetto di
  `daodan.ui`), `entries`, dove partono i flussi di ogni modulo (rotte, binari, script, servizi: una riga per
  ingresso, i processi prima delle rotte, al più 8 per modulo e il conto degli altri), `declared`, i fatti della
  pre-mappa (comandi di strumenti e CI, servizi, profili, toolchain) come parole, con i soli nomi delle variabili, ed
  `evidence`, l'indice dei file che possono scrivere un comando, per unità (un modulo del grafo, con il nome e, se
  un altro modulo ha lo stesso nome, la cartella, come `cedinia @cedinia/android`; oppure il sistema intero per ciò
  che nessun modulo contiene): percorso e dimensione, nessun testo. Sono i file che nessun analizzatore
  di codice legge: quelli dello snapshot senza linguaggio e i file di testo che Git traccia e lo snapshot non registra
  (`justfile`, `build.zig`, uno script senza estensione, `.devcontainer/`, `.vscode/`). Senza Git questi ultimi
  mancano, e lo dice il gap `box_evidence_partial`.
- **Chiamate**, un'unità per volta e quattro unità insieme, ognuna di al più 24.000 caratteri: una chiamata `pick`
  con l'intestazione dell'unità (la sua riga del grafo, i suoi archi, ingressi e fatti dichiarati) e l'indice dei
  suoi file, in cui il modello sceglie che cosa leggere; poi le chiamate `read` sui file scelti, ogni riga dopo il suo
  numero, quanti file ne entrano in una chiamata, al più 24.000 caratteri di file per unità. L'ultima chiamata di
  un'unità lo dice (`LAST`) e porta ciò che le precedenti hanno trovato (`FOUND`): solo lì il modello può proporre.
  Ciò che trovano le chiamate di un modulo ha come `unit` quell'unità. Le risposte si uniscono, un comando una volta
  sola. Le misure sono in `benchmarks/box-context`.
- **Uscita**: i campi dei riferimenti del corpus (`examples/*/commands.json`): `commands` (uno per variante, con
  `profile` ed `env`), `environment` (le variabili, mai i valori), `gaps`. Un comando dichiarato cita la riga che lo
  contiene (`declared_in`, `has`); una proposta cita i punti su cui si basa (`rests_on`, `why`). Ogni riferimento del
  corpus è già l'etichetta del suo caso (`commands.label`), senza conversioni a mano.
- **Controlli**: si scarta, con il motivo, il comando la cui riga non contiene ciò che dice, la proposta che poggia su
  file inesistenti, la cartella, il modulo o la variabile che il progetto non mostra.
- **Pipeline**: `run_and_observe` tiene il record accanto all'istantanea (`commands-box.json`) prima di eseguire
  qualsiasi cosa, sul grafo statico di `link_calls`; i suoi avvii, test e build arrivano al passo dinamico come
  `proposto`, mai preselezionati, finché la persona non li conferma.

## Comandi

```sh
daodan box commands <manifest.sqlite>                  # il record dell'analisi, chiesto al motore impostato
daodan box commands <manifest.sqlite> --input          # l'ingresso, senza chiedere nulla
daodan box commands <manifest.sqlite> --prompt         # i testi delle prime chiamate (gli indici)
daodan box commands input.json --root <progetto> --engine '{"engine": "claude"}'
```
