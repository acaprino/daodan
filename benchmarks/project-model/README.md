# Project Model Benchmarks

## Esplorazione dell'app avviata (`T3.B.21`)

Misura su container Docker reale (`docker 29.10.0` dentro una VM Sandbox di Modal, `experimental_options={"vm_runtime": True}`) attraverso l'intera pipeline di Daodan (`snapshot.read_project`, step 3–8 con `pipeline.run(..., run_commands="preselected")` e `container.find_engine()`, poi `visual.build_envelope`, `visual.validate_envelope` e `app_view.graph`).

### Parametri e comando

- **Driver:** [`modal_engine.py`](modal_engine.py) + [`engine_explore_driver.py`](engine_explore_driver.py)
- **Politica di rete:** durante i passi 3–6 e la fase di preparazione di `run_and_observe`, gli host di toolchain/installazione (`github.com`, `codeload.github.com`, `objects.githubusercontent.com`, `release-assets.githubusercontent.com`, `nodejs.org`, `mise.jdx.dev`, ecc.) ricevono risposta `"once"` via protocollo App (`DAODAN_ANSWERS=app`); gli host applicativi esterni chiesti dall'app ricevono `"no"`, così compaiono esplicitamente nelle lacune senza aprire la rete verso le API esterne.
- **Comandi di riproduzione:**
  ```powershell
  modal run benchmarks/project-model/modal_engine.py --case sveltekit-realworld \
      --out benchmarks/project-model/results/explore/sveltekit-realworld.json

  modal run benchmarks/project-model/modal_engine.py --case sveltekit-realworld \
      --commit ce36ca4f4c2484781514393de06d12502c4afd71 \
      --out benchmarks/project-model/results/explore/sveltekit-realworld-ce36ca4f.json
  ```

### Risultati misurati (`sveltekit-realworld`, `pnpm@10.20.0`, 1 dicembre 2026)

| Caso | Commit | Corsa Modal | Durata | `starts` (`pnpm`) | `entry_points` | Pagine / Controlli premuti | `assemble_graph.routes.observed` | Frecce `observed` (`app_view`) | Lacune principali |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `sveltekit-realworld` (commit pinnato in `examples/sveltekit-realworld/source.json`) | `df79670804` | `ap-wR4UreMwWuSZMSrJ9vKBR7` | 119,7 s | `pnpm run dev` (`package.json#scripts.dev`) | `noir: 17`, `sveltekit`: `model_failed` | 0 / 0 | 0 | 0 | `restore_failed` (`ERR_PNPM_BROKEN_LOCKFILE`, chiave duplicata `devalue@5.8.1:` a riga 656:3 nel lockfile upstream introdotta da Dependabot PR #205 `ec8552fee0`), `app_not_started` (`vite: not found`), `file_withheld` (`.npmrc`) |
| `sveltekit-realworld` (ultimo commit con `pnpm-lock.yaml` integro, 16 s prima del PR #205) | `ce36ca4f4c` | `ap-eiV5LEHWAkpq5PLEXXrQ53` | 150,8 s | `pnpm run dev` (`package.json#scripts.dev`) | `noir: 17`, `sveltekit: 12` (`svelte-kit sync` verde) | 3 (`/`, `/login`, `/register`) / 16 premuti (21 totali, 0 falliti) | **2** (`* POST /login`, `* POST /register`) | **2** (`directory:src/routes -> directory:src/routes/login observed`, `directory:src/routes -> directory:src/routes/register observed`) | `approval_required` (`code.ionicframework.com:80`, `fonts.googleapis.com:80`, `demo.productionready.io:80`), API esterna `https://api.realworld.show/api` irraggiungibile (`[500]` `TypeError: fetch failed` in `src/lib/api.js:17`), `login_not_passed` (2/3 pagine), `calls_unmapped` (7 script Svelte), `file_withheld` (`.npmrc`) |

### Catena verificata su `ce36ca4f4c` (`results/explore/sveltekit-realworld-ce36ca4f.json`)

1. **Riconoscimento e pre-mappa (`recognize_stack`, `find_modules`):** 9 tecnologie, 5 tool (`nodejs`, `pnpm`, `prettier`, `typescript`, `vite`); 1 unità (`realworld.svelte.dev`), toolchain `node 20` (`.nvmrc`) e `pnpm 10.20.0` (`package.json`); comando di avvio dichiarato `["pnpm", "run", "dev"]` in `package.json#scripts.dev`.
2. **Ingressi e chiamate statiche (`find_entry_points`, `link_calls`):** `svelte-kit sync` nel container (con `node 20.20.2` via `mise` e `pnpm 10.20.0` via `corepack`) estrae 12 rotte SvelteKit accanto alle 17 di Noir; `stylesheet` indicizza 43/43 file, `scip-typescript` (`svelte2tsx@0.7.64`) indicizza 18/18 JS e 24/24 Svelte in 8,8 s.
3. **Esplorazione dell'app (`run_and_observe`):** `pnpm run dev` risponde su `http://localhost:5173/`; Playwright visita `/`, `/login` e `/register`, compila i form e preme `"Sign in"` (`POST /login`) e `"Sign up"` (`POST /register`).
4. **Arco osservato in `assemble_graph` e nell'involucro (`visual.build_envelope`, `app_view.graph`):**
   - `links["routes"] == {"offered": 0, "called": 0, "linked": 0, "observed": 2}`.
   - Entrambi gli archi (`* POST /login` -> `src/routes/login/+page.server.js::load`, `* POST /register` -> `src/routes/register/+page.server.js::load`) portano `origin: "osservato"`, `confidence: "observed"`, `grades: ["observed"]`, controllo e richiesta sanitizzata.
   - `visual.validate_envelope` supera la convalida (`120` entità, `107` relazioni, `10` flussi); `app_view.graph` disegna 2 frecce `status: "observed"` tra `directory:src/routes` e `directory:src/routes/login` / `directory:src/routes/register`.

### Limiti emersi dalla misura

- **Lockfile upstream corrotto su `df79670804`:** il commit fissato in `examples/sveltekit-realworld/source.json` contiene `devalue@5.8.1:` duplicato alle righe 653 e 656 di `pnpm-lock.yaml`; Daodan mantiene correttamente `--frozen-lockfile` e segnala `restore_failed` con la causa esatta di `pnpm`.
- **Source map Svelte / sorgente del clic:** Vite dev serve 7 script `.svelte` senza source map (`calls_unmapped`); dopo il `500` provocato dall'API esterna irraggiungibile, il primo file con source map eseguito nel clic è `src/routes/+error.svelte`, che diventa l'estremo `from` dei due archi osservati.
- **Copertura lato server su Vite ESM SSR:** il registratore risponde ai segnali `SIGUSR2` (nessuna lacuna `call_tree_not_recorded`), ma `server_sites` resta `0` sotto Vite ESM SSR (limite già misurato in `T3.B.18`).
- **API esterna (`api.realworld.show`):** su Node 20 `undici` fallisce la connessione al DNS bloccato dal container (`TypeError: fetch failed` in `app-0.log`, `src/lib/api.js:17`), mentre le risorse HTTP del browser su `code.ionicframework.com`, `fonts.googleapis.com` e `demo.productionready.io` producono la lacuna strutturata `approval_required`.
