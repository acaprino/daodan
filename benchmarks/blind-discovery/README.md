# Blind Discovery Benchmark (`benchmarks/blind-discovery/`)

Misura end-to-end della scoperta cieca della mappa di sistema su un repository reale di `examples/<case>/source.json`
usando `@google/gemini-cli` su Modal VM Sandbox (con `dockerd` reale) collegato al solo server MCP di Daodan,
confrontata localmente contro `examples/<case>/system.json`.

## Parametri e protocollo

- **Isolamento cieco:** nel VM Sandbox entra **solo** `examples/<case>/source.json`; nessun file di riferimento
  (`system.json`, `graph.json`, `commands.json`, `<case>.daodan`) lascia mai l'host.
- **Confinamento:** il codice del progetto analizzato gira solo nei container Docker di Daodan dentro il VM Sandbox
  Modal (`pipeline.run(..., run_commands="preselected")`); `@google/gemini-cli` gira come utente `runner` in una
  cartella vuota con tutti i tool nativi esclusi e il solo server MCP `daodan` abilitato.
- **Due sessioni isolate per modello:**
  1. Sessione regole di collegamento (`llm_orchestrator.LINKS`, max `session_timeout` s).
  2. Sessione fresca di mappatura dell'intero sistema (`plugins/codebase-map/roles/system-mapper.md` + `llm_orchestrator.MAP`).
- **Comando:**
  ```bash
  modal run benchmarks/blind-discovery/modal_blind.py \
    --case bank-of-anthos \
    --models gemini-4-hydrogen \
    --out benchmarks/blind-discovery/results/bank-of-anthos-hydrogen.json
  ```
- **Secret Modal richiesto:** `gemini-cli` con `GEMINI_API_KEY`.

## Risultati misurati

### 1 dicembre 2026 — `bank-of-anthos` (`db35fea9`, `gemini-4-hydrogen`, run `ap-53UFwiMDqGTlpn1wDpGen5`)

- **Preparazione pipeline Daodan (Docker reale):** `387,3 s`, `402` file nello snapshot, `0` errori di pipeline;
  `scip-java@0.14.2` (`1.865` siti, `0` holes, `0` uncertain), `scip-python@0.6.8` (`101/102` pacchetti),
  `scip-typescript@0.6.2` e `stylesheet@964d8a304562` tutti **`fresh`**.
- **Sessione 1 (regole):** `960,8 s`, `status=success`, `275` chiamate MCP (`203 read`, `43 flows`, `12 search`, ...),
  `14,92M` token (`1,68M` cached), **50 regole salvate** (`30 ingresso`, `12 legge`, `4 scrive`, `3 rotta`, `1 attiva`).
- **Sessione 2 (mappa):** `670,8 s`, `status=success`, `272` chiamate MCP (`239 flows`, `23 read`, `8 search`, `2 modules`),
  `8,79M` token (`5,06M` cached), **38 nodi**, **10 flussi**, **27 frecce** (`7 proved`, `20 declared`, `0 refused`),
  di cui **4 flussi `reachability=verified`** (`Add Contact`, `Create User`, `Record Ledger Transaction`, `Record Monolith Ledger Transaction`).

| Metrica vs `examples/bank-of-anthos/system.json` | Esito `gemini-4-hydrogen` |
| --- | --- |
| Nodi contati (`found / of`) | `9 / 47` (`0-1`: `0/20`, `2`: `9/27`) |
| Nodi fuori registro (`apart`) | `4 / 8` |
| Precisione nodi | `13 / 38` (`0.342`) |
| Parti `0-1` raggiunte (`reach`) | `11 / 20` (`0.550`) |
| Tipo nodo corretto | `7 / 13` (`0.538`) |
| Gerarchia `inside` mantenuta | `0 / 0` (su `39` attesi) |
| Flussi trovati (diretti / per nodi) | `0 / 26` / `0 / 26` |
| Media Jaccard flussi a profondità 1 (`flows_depth_1`) | `0.299` |
| Frecce (`proved / declared / refused`) | `7 / 20 / 0` (`proved_share = 0.259`) |

#### Cause principali osservate

1. **Taglio dei nodi (`0/20` a profondità `0-1`, `reach 11/20`):** il modello ha identificato i 7 microservizi e i 2 database, ma ha assegnato `2–3` file per servizio invece dell'intera cartella del modulo (`Jaccard < 0.5`) e ha omesso `inside`.
2. **Regole `rotta` incomplete sul frontend Python:** mancano le regole per `requests.get`/`requests.post` in `src/frontend/frontend.py`, lasciando scollegato il frontend dai 5 microservizi backend.
3. **Flussi spezzati e profili/DevOps assenti:** i 4 flussi `verified` coprono solo il tratto interno `controller -> db -> store` (2–3 nodi); mancano i flussi end-to-end dal browser e i flussi DevOps/Kubernetes/Skaffold (`T2.F`).

Risultato completo: `benchmarks/blind-discovery/results/bank-of-anthos-hydrogen.json`.
