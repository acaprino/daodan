# Motori AI di Daodan tramite Vago CLI e Mukade CLI

> **Stato:** contratto approvato dal proprietario il 9 dicembre 2026 (da implementare in sequenza Vago → Mukade → Daodan).  
> **Riferimenti:** [architettura](architettura.md) · [AI touchpoints](../architecture/services/ai-touchpoints.md) · [backlog](../backlog.md) · Vago (`acaprino/vago`, `vago.installations/1`) · Mukade (`acaprino/mukade`, `mukade.models/1`, `mukade.ask/1`).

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
- `EmbeddingGemma2` ONNX CPU locale (`daodan/core/embedding_worker.py`);
- `daodan/ui/` micro-modello GGUF su `llama-server` (finché resta dedicato);
- chiamate in ingresso da assistenti esterni verso Daodan via MCP/plugin (`codebase-map`, `senior-review`, `MCP read tools`), dove è la sessione esterna dell'utente a chiamare Daodan.

## Requisiti per repository

### 1. Vago (`acaprino/vago`)

Il contratto di lettura è già implementato (`vago --identity`, `vago list [<harness>] --json` → `vago.installations/1`).

- **Prerequisito:** pubblicare una **release GitHub di produzione** che distribuisca `vago.exe` (Windows x64) + `LICENSE`.
- **Campi letti da Daodan (`installations[]`):** `harness`, `name`, `target`, `kind` (`system` | `portable` | `bundled`), `status`, `active`, `version`, `executable.path`, `home.path`. Le copie `bundled` o `broken` vengono mostrate come non selezionabili (o con stato esplicito).

### 2. Mukade (`acaprino/mukade`)

`mukade models --json` (`mukade.models/1`) e `mukade ask <harness> --json` (`mukade.ask/1`) coprono già i black box di Daodan (`--ephemeral --no-tools --cwd <temp>`). Per sostituire l'intero `engines.py` di Daodan servono **3 estensioni** + una **release GitHub di produzione**:

1. **MCP isolato in `mukade ask` (`--mcp <file.json>` + `--allowed-tools <csv>`):**
   - Collega il server MCP indicato (formato `{"mcpServers": {"daodan": {"command": ..., "args": [...]}}}`) **disabilitando tutti i tool nativi dell'harness** (shell, lettura/scrittura file locali) e consentendo solo i tool elencati in `--allowed-tools`.
   - Regola fail-closed di Mukade: per ogni harness che non garantisce il blocco dei tool nativi insieme a MCP, `mukade ask --mcp` rifiuta prima di avviare (exit `2`, `kind: "unsupported"`), mai silenziosamente.
   - Copertura iniziale: `claude_code` (`--tools "" --strict-mcp-config --mcp-config <file> --allowedTools mcp__<server>__<tool>,...`) e `codex` (`--sandbox read-only --disable shell_tool --disable unified_exec -c mcp_servers.<server>.*`). Le altre harness entrano solo quando verificate live.
   - Supporto a `--system-file <path>` (o `--system <text>`) distinto dal prompt su stdin dove l'harness lo accetta (fallback sicuro in testa al prompt dove non lo distingue).
2. **Target API remote/locali in `mukade ask` (es. `mukade ask remote`):**
   - Riusa il layer `genai` e le guardie di `mukade chat endpoints` (`--protocol openai-chat|openai-responses|anthropic`, `--base-url`, `--model`, `--key-env <VAR>` — mai la chiave in argv; HTTP in chiaro con chiave ammesso solo su loopback; nessun redirect con credenziali).
   - Supporta `--schema <file.json>` (`response_format: json_schema` strict) per i black box di Daodan (`commands`, `runnable`).
   - Supporta `--mcp <file.json>` + `--allowed-tools <csv>` + `--max-turns <n>` (default `24`): Mukade apre il client MCP verso il server di Daodan (stesso stack MCP già presente nel crate) ed esegue il tool-loop in-process finché il modello produce la risposta finale.
   - Restituisce lo stesso JSON `mukade.ask/1` (`ok`, `text`, `session_id`, `usage`, `duration_ms`, `error`) delle harness locali.
3. **Elenco modelli per endpoint API (best-effort):**
   - `mukade models remote --protocol <p> --base-url <url> [--key-env <VAR>] --json` sullo stesso schema `mukade.models/1` (es. `GET <base_url>/models` su `openai-chat`/`openai-responses`). Se l'endpoint non espone la lista, restituisce `ok: false` e la UI di Daodan lascia il campo modello modificabile a mano.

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

## Sequenza di attuazione (4 fasi)

1. **Fase 1 · Vago:** pubblicare la prima release di produzione di `acaprino/vago` con `vago.exe` + `LICENSE`.
2. **Fase 2 · Mukade:** implementare `--mcp` + `--allowed-tools` (fail-closed per harness), `--system-file`, target `remote` (con `--schema` e tool-loop MCP su `genai`) e `mukade models remote`; pubblicare la release di produzione di `acaprino/mukade`.
3. **Fase 3 · Daodan core e test:** riscrivere `daodan/core/engines.py` su Vago + Mukade CLI, adattare `app.py` e `boxes/`, aggiungere test con fake `vago`/`mukade` e test anti-binari-piantati in `tests/test_codebase_map_host_programs.py`, rimuovere `ClaudeCode`/`Codex`/`OpenAICompatible`.
4. **Fase 4 · Daodan UI e release desktop:** aggiornare `viewer/app/engine*.ts*`, `apps/desktop/src-tauri/src/life.rs`, `.github/workflows/release.yml` e `tests/test_daodan_desktop.py`.
