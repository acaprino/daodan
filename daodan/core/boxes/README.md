# `daodan.core.boxes`: le black box dell'analisi

Una black box è un compito della pipeline con un ingresso e un'uscita fissi e un modello qualsiasi dietro: il
modello piccolo che addestreremo, un'API compatibile con OpenAI, un harness locale, un server MCP. Cambia il motore,
non il contratto né il record.

## Contratto

`boxes.run(box, given, engine, project)` dà sempre lo stesso record (`daodan/box/v1`):

| Campo | Che cosa dice |
| --- | --- |
| `state` | `stub` senza motore, `failed` se impostazione, mascheramento, motore o risposta falliscono, `ran` altrimenti |
| `engine` | il motore che ha risposto (`openai`, `command`, `mcp`, `claude`, `codex`) |
| `output` | la risposta, valida per lo schema del box e controllata sul progetto (`check`) |
| `gaps` | ciò che manca o è stato scartato, con il motivo |

Ogni box (`Box`) dichiara `system`, `prompt(given)`, lo schema JSON dell'uscita e `check`. Lo schema va nel testo
solo ai motori che non decodificano su di esso: un endpoint compatibile con OpenAI lo riceve in `response_format` e
non ne legge i token due volte. L'ingresso passa da
Secretlint prima di arrivare a qualsiasi motore; senza mascheramento non parte nulla. Un elemento che viola lo schema
viene scartato da solo (`box_item_malformed`), gli altri restano.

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
tra `prompt`, `system`, `schema` e `input`, quelli che il suo schema dichiara.

## Il box `commands`

Trova come ogni modulo, servizio, worker, interfaccia e strumento si avvia, si testa, si costruisce, si prepara e si
fa il debug, in ogni ambiente che il progetto dichiara; dove il progetto non dichiara nulla, propone un comando.

- **Ingresso** (`daodan/box/commands-input/v1`), il grafo statico: il pacchetto di `daodan.ui` (stack, moduli con i
  loro archi, percorsi, file ridotti), `entries`, dove partono i flussi di ogni modulo (rotte, binari, script,
  servizi: una riga per ingresso, i processi prima delle rotte, al più 8 per modulo e il conto degli altri) e
  `declared`, i fatti della pre-mappa (comandi di strumenti e CI, servizi, profili, toolchain) come parole, con i soli
  nomi delle variabili. Ogni parte ha un tetto di caratteri: il modello legge pochi token.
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
daodan box commands <manifest.sqlite> --prompt         # il testo che il modello legge
daodan box commands input.json --root <progetto> --engine '{"engine": "claude"}'
```
