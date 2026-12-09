# Motori AI di Daodan tramite Vago CLI e Mukade CLI

> **Stato:** Implementazione completata nel codice il 9 dicembre 2026: **ogni chiamata LLM uscente di Daodan** (App, black box `commands`/`runnable`, API OpenAI/Anthropic/Ollama/`llama-server` tramite `remote`, harness locali `claude_code`/`codex`/… e rilevazione UI Step 4 `ui_context`/`daodan.ui`) passa esclusivamente da **Mukade CLI** (`--schema`, `--mcp` con `--allow-tools` server-side) con scoperta harness via **Vago CLI** e mascheratura Secretlint fail-closed. Tutti gli adattatori e alias legacy (`OpenAICompatible`, `ClaudeCode`, `Codex`, `Command`, `McpTool`, `openai`, `claude`, `mukade`, `DAODAN_OPENAI_*` e le chiamate HTTP dirette a `/v1/chat/completions`) sono rimossi. **Vago `v0.1.0`** è pubblicata su GitHub; **Mukade `v0.1.1`** è pronta al rilascio.  
> **Riferimenti:** [architettura](architettura.md) · [AI touchpoints](../architecture/services/ai-touchpoints.md) · [backlog](../backlog.md) · Vago (`acaprino/vago` `v0.1.0`, `vago.installations/1`) · Mukade (`acaprino/mukade` `v0.1.1`, `mukade.models/1`, `mukade.ask/1`).

## Decisioni fissate (9 dicembre 2026)

1. **Un solo punto di scoperta e un solo punto di esecuzione:** Daodan non cerca più harness in proprio e non mantiene adattatori specifici (`ClaudeCode`, `Codex`, `OpenAICompatible`). Usa **Vago CLI** per scoprire le installazioni locali e **Mukade CLI** per elencare i modelli ed eseguire tutte le chiamate AI (sia harness locali sia servizi API OpenAI-like / Anthropic / locali).
2. **Risposta a fine turno in v1:** niente streaming live in prima versione. Lo streaming NDJSON (`--stream`) con pannello sidebar o card in UI resta nel [backlog](../backlog.md#3-app-standalone-ui-completa-ed-esploratore-ex-ondata-10).
3. **Binari CLI-only bundlati nella release desktop:** lo zip portabile di Daodan include solo `tools/vago.exe` e `tools/mukade.exe` (con le rispettive licenze e `PROVENANCE.json`), **mai** `vago-ui.exe` né `mukade-ui.exe`, presi dalle ultime release GitHub di produzione (mai pre-release `dev-*`, stessa regola di Muro ADR-0023).

## Confine dei ruoli nella suite

| Componente | Responsabilità | Non fa |
|---|---|---|
| **Vago CLI** (`vago`) | Elenca le installazioni locali delle 7 harness (sistema + portable + bundled) con eseguibile, home, metodo, versione e stato (`vago list --json` → `vago.installations/1`) | Non elenca modelli LLM, non invia prompt; da Daodan è usato solo in lettura (mai `install`/`clean`/`reset`/`uninstall`) |
| **Mukade CLI** (`mukade`) | Elenca i modelli usabili (`mukade models --json` → `mukade.models/1`) ed esegue ogni prompt di analisi (`mukade ask --json` → `mukade.ask/1`) verso harness locali o endpoint API esterni/locali, con isolamento tool/MCP e JSON Schema | Non gestisce la persistenza delle impostazioni di Daodan né il portachiavi OS di Daodan |
| **Daodan** (`daodan/core/engines.py`, `app.py`, `boxes/`, `viewer/app/`) | Maschera ogni prompt e risposta tool con Secretlint fail-closed, espone il proprio server MCP a tool limitati (`App._tools`), invoca Vago/Mukade in cartella temporanea vuota, salva scelta in `settings.sqlite` e chiave API in `keyring` | Non contiene logica specifica per CLI vendor (`claude`, `codex`, ecc.) né client HTTP Chat Completions |

**Restano fuori da Vago/Mukade:**
- `EmbeddingGemma2` ONNX CPU locale (`daodan/core/embedding_worker.py`, non è un LLM testuale);
- chiamate in ingresso da assistenti esterni verso Daodan via MCP/plugin (`codebase-map`, `senior-review`, `MCP read tools`), dove è la sessione esterna dell'utente a chiamare Daodan.

*(Anche il rilevamento UI in Step 4 — `daodan/core/ui_context.py` con `DAODAN_UI_ENGINE`, `DAODAN_UI_MODEL_URL` su Ollama/`llama-server` o `ManagedLlamaServer` locale — e `daodan/ui/llama.py` interrogano l'endpoint esclusivamente tramite `mukade ask remote --schema`, con mascheratura Secretlint fail-closed in `ui_context.py`.)*

## Requisiti per repository

### 1. Vago (`acaprino/vago` `v0.1.0` — pubblicata)

- **Release pubblicata:** `v0.1.0` (`Vago-0.1.0-windows-x64.zip`, `2026-12-09`). Contiene `vago.exe` + `LICENSE`.
- **Contratto usato da Daodan:** `vago --identity` e `vago list [<harness>] --json` (`vago.installations/1`).
- **Campi letti da Daodan (`installations[]`):** `harness`, `name`, `target`, `kind` (`system` | `portable` | `bundled`), `status`, `active`, `version`, `executable.path`, `home.path`. Le copie `bundled` o `broken` vengono mostrate come non selezionabili (o con stato esplicito).

### 2. Mukade (`acaprino/mukade` `v0.1.0` — già pronti `ask`/`models` locali e `remote`)

Già presenti in **Mukade `v0.1.0`**:
- `mukade models [<harness>] --json` (`mukade.models/1`, `source: "harness" | "catalog"`).
- `mukade models remote --base-url <url> [--protocol <p>] [--key-env <VAR>] --json` (oppure `--endpoint <name>`): interroga `GET <base_url>models` ed emette `mukade.models/1` con `"harness": "remote"`, `"source": "endpoint"`.
- `mukade ask <harness> --ephemeral --no-tools --cwd <temp> --json` (`mukade.ask/1`, con `--model`, `--provider`, `--effort`, `--root`, `--<harness>-exe`, `--timeout`, `-- <args>...`).
- `mukade ask remote --base-url <url> --model <id> [--protocol openai-chat|openai-responses|anthropic] [--key-env <VAR>] [--system <text>] [--effort <lvl>] [--max-tokens <n>] --ephemeral --no-tools --json` (o `--endpoint <name>`): restituisce `mukade.ask/1` con `"harness": "remote"`, `"ephemeral": true`, `"protocol"`, `"truncated"`, con le guardie di sicurezza già attive (rifiuta `--key`/`--api-key`, credenziali in URL, HTTP con chiave fuori loopback, redirect; blocca risposte che riecheggiano la chiave).

**2 soli gap residui rispetto a `engines.py` completo** (da chiudere in una successiva release di Mukade; nel frattempo non bloccano l'integrazione in Daodan):
1. **MCP + tool-loop in `mukade ask` (`--mcp <file.json>` + `--allowed-tools <csv>`):**
   - Su harness locali (`claude_code`, `codex`): in `v0.1.0` Daodan può già passare il proprio server MCP con tool nativi bloccati tramite il pass-through `-- <args>...` di `mukade ask` (senza `--no-tools`), finché Mukade non espone `--mcp` + `--allowed-tools` nativi fail-closed.
   - Su `mukade ask remote`: in `v0.1.0` è sempre stateless senza tool (`--no-tools`); finché Mukade non aggiunge il tool-loop MCP in `ask remote`, le chiamate `App.ask`/`link`/`map` con i 6 tool MCP su endpoint OpenAI-like tengono temporaneamente `OpenAICompatible` (mentre `boxes`, `probe`, `models` e chiamate senza tool usano già `mukade ask remote`).
2. **`--schema <file.json>` (`response_format` strict) su `mukade ask remote`:** in `v0.1.0` non è ancora presente; i black box di Daodan funzionano comunque subito con `DECODES = False` (lo schema viaggia nell'istruzione di `boxes.instruction()`), e passeranno a `DECODES = True` appena Mukade aggiunge `--schema`.

### 3. Daodan (`acaprino/daodan`)

#### Risoluzione sicura dei binari (`daodan/core/engines.py`)
Ordine di ricerca per `vago` e `mukade` (mai `shutil.which`, mai `cwd` né voci relative di `PATH`, regola invalicabile di [`AGENTS.md`](../../AGENTS.md)):
1. Override esplicito da ambiente (`DAODAN_VAGO`, `DAODAN_MUKADE`), accettato solo se path assoluto eseguibile.
2. Cartella strumenti bundlati (`DAODAN_TOOLS_DIR`, passata da `Daodan.exe`, oppure `<dir_python>/../tools`).
3. `tree_scope.program("vago")` / `tree_scope.program("mukade")` (solo voci assolute di `PATH`, usato da wheel/CLI/dev).

Se un binario manca, Daodan restituisce un gap/errore esplicito senza fallback.

#### Motore unico in `daodan/core/engines.py` e `boxes/`
- **Scoperta:** `discover_harnesses()` chiama `vago list --json`; `list_models(...)` chiama `mukade models <target> --json`.
- **Esecuzione (`MukadeEngine`):** unico adattatore per `App` (`ask`, `link`, `map`, `probe`) e `boxes` (`commands`, `runnable`).
  - Passa il prompt già mascherato da Secretlint su **stdin**; passa sempre `--cwd <TemporaryDirectory vuota>` fuori dal progetto, `--ephemeral`, `--timeout <seconds>`, `--json`.
  - Per `boxes`: `--no-tools` + `--schema <temp.json>` (dove supportato; altrimenti lo schema resta nel testo come oggi).
  - Per `App`: `--mcp <temp_mcp.json>` (con il server MCP di Daodan avviato con `-I -P` e i 6 tool mascherati di `App._tools`) + `--allowed-tools <csv>`.
  - Per endpoint API: legge la chiave da `keyring` (come oggi) e la passa **solo** nell'ambiente del processo figlio (`DAODAN_API_KEY`) con `--key-env DAODAN_API_KEY`.
  - Per installazioni portable trovate da Vago: passa `--<harness>-exe <executable.path>` e `--root <home.path>` a `mukade models` e `mukade ask`.
  - Cancellazione: termina `mukade` e l'albero figlio (`SIGTERM` su POSIX; `engine_pass._terminate_tree` su Windows).
- **Rimozioni:** escono da `daodan/core/engines.py` `OpenAICompatible`, `_CommandLine`, `ClaudeCode`, `Codex` e il client `urllib` per Chat Completions (`McpTool` resta solo se necessario a test/box esterni).

#### Interfaccia App (`daodan/core/app.py` e `viewer/app/engine*.ts*`)
- Nuovo endpoint (o payload di `/api/app/state` + `/api/app/engine/models`): espone installazioni rilevate da Vago (sistema e portable, con versione/stato) e modelli restituiti da Mukade per la selezione corrente.
- `EngineForm` (`viewer/app/engine-form.tsx`, solo componenti Sigrid):
  - modalità **Harness locale**: selettore installazione (da Vago) + selettore modello (da Mukade, opzionale/default) + effort (se dichiarato dal modello);
  - modalità **Servizio API**: protocollo (`openai-chat`, `openai-responses`, `anthropic`), URL base, modello (con lista da `mukade models remote` se disponibile o testo libero), chiave salvata in `keyring`;
  - `Prova il motore`: esegue `mukade ask --ephemeral --no-tools --json` con parola casuale.

#### Packaging desktop (`.github/workflows/release.yml` e `apps/desktop/src-tauri/src/life.rs`)
Layout dello zip Windows (`Daodan-<version>-windows-x64.zip`):

```text
Daodan/
  Daodan.exe
  runtime/               # Python 3.13 privato con wheel daodan
  tools/
    vago.exe             # solo CLI (nessun vago-ui.exe)
    mukade.exe           # solo CLI (nessun mukade-ui.exe)
    Vago-LICENSE.txt
    Mukade-LICENSE.txt
    PROVENANCE.json      # tag release, versione, asset, SHA-256
```

- Nel job `desktop` di `.github/workflows/release.yml`: uno script scarica le ultime **release di produzione** (mai `dev-*`) di `acaprino/vago` e `acaprino/mukade`, estrae solo i due binari CLI e le licenze, verifica `vago --identity`, `vago list claude_code --json` (`vago.installations/1`), `mukade --version` e `mukade ask --help`, e scrive `tools/PROVENANCE.json`. Se un check fallisce, la build si ferma.
- `apps/desktop/src-tauri/src/life.rs` passa `.env("DAODAN_TOOLS_DIR", tools_dir)` al processo `runtime/python.exe`.
- `tests/test_daodan_desktop.py` verifica presenza di `tools/vago.exe`, `tools/mukade.exe`, licenze, `PROVENANCE.json` e assenza di `vago-ui.exe`/`mukade-ui.exe`.
- La wheel Python (job `wheel` su Linux) resta leggera senza binari bundlati e usa `DAODAN_VAGO`/`DAODAN_MUKADE` o `PATH` assoluto.

## Sequenza di attuazione (3 fasi rimaste)

1. **Fase 1 · Daodan core e test (subito con Vago `v0.1.0` + Mukade `v0.1.0`):** introdurre risoluzione sicura di `vago`/`mukade`, `discover_harnesses` (`vago list --json`), `list_models` (`mukade models --json`, inclusi `remote`) e `MukadeEngine` (`mukade ask`) in `daodan/core/engines.py` per harness locali (MCP via pass-through `--` finché Mukade non ha `--mcp`) e per `remote` senza tool (`boxes`, `probe`); aggiungere test con fake `vago`/`mukade` e anti-binari-piantati in `tests/test_codebase_map_host_programs.py`. Tenere `OpenAICompatible` solo per le chiamate `App` con tool-calling finché non arriva la Fase 3.
2. **Fase 2 · Daodan UI e release desktop (appena `mukade v0.1.0` termina la pubblicazione):** aggiornare `viewer/app/engine*.ts*` (selettore harness da Vago + modelli da Mukade + servizio API), `apps/desktop/src-tauri/src/life.rs` (`DAODAN_TOOLS_DIR`), `.github/workflows/release.yml` (bundling solo CLI `tools/vago.exe` + `tools/mukade.exe` + licenze + `PROVENANCE.json`) e `tests/test_daodan_desktop.py`.
3. **Fase 3 · Chiusura completa in Mukade (`v0.2.0`):** aggiungere `--mcp` + `--allowed-tools` (sia su harness locali sia come tool-loop su `ask remote`) e `--schema` su `ask remote`, poi rimuovere definitivamente `OpenAICompatible` e il pass-through `--` da `daodan/core/engines.py`.
