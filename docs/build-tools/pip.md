# pip (`requirements.txt`)

Installatore standard dell'ecosistema Python (`requirements*.txt` / `pyproject.toml`): Daodan **non esegue mai la CLI upstream `pip`** (per sicurezza e velocità), ma parsa i file staticamente con `pip-requirements-parser` in Step 4, fa risolvere ogni file a `uv pip compile` nel container (il grafo dei pacchetti) e delega il restore a `uv pip` in Step 6 e Step 7.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Lettura statica + Modello (`uv pip compile`) + Indice + Restore/Test/Avvio (via `uv pip`)** |
| **Capacità** | Lettura ✅ (`pip-requirements-parser`) · Modello container ✅ (`uv pip compile --universal`) · Comandi box — · Restore ✅ (via `uv pip`) · Indice S6 ✅ (`scip-python`) · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [pip.pypa.io](https://pip.pypa.io/) |
| **Versione fissata** | `pip-requirements-parser==32.0.1` (parser statico); restore eseguito da `uv` `0.11.28` |
| **File trigger** | File `*requirements*.txt`/`.in` e cartelle `requirements/`, `pyproject.toml` senza lockfile (filtrato da Step 3 `build-tools.json`: `"pip": ["requirements", "uv-pip"]`, `"python": [..., "requirements", "uv-pip", ...]`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `pip`/`python` e abilita `premap/requirements.py` | Instradamento Step 4 |
| **4 · `find_modules`** | Host (`premap/requirements.py`, `python_tests.py`) | Parsa `requirements*.txt`/`.in` e gli include `-r` (BFS) senza eseguire codice per unità, dipendenze, registry e `pytest` | `units` (`python-project`), `packages` (`pypi`), `registries`, `tests` |
| **4 · `find_modules`** | Container (`premap/uv_pip.py`, `execute`) | `uv pip compile --universal` di ogni `.txt` che nessun altro `.txt` include (`-r`) o vincola (`-c`): la risoluzione che pip installerebbe, per ogni piattaforma, senza scrivere nel progetto; le righe `# via` di uv sono gli archi | `package_graphs` (`pypi`, un grafo per file) o gap `model_failed` con le parole di uv |
| **6 · `link_calls`** | Host (`engine_tools.py`, `indexers/python.py`) | Installa solo wheel da `requirements*.txt` via `uv pip --only-binary :all:` e legge `.dist-info` direttamente (evitando `pip show`) | Venv wheel-only + environment JSON per `scip-python` |
| **7 · `run_and_observe`** | Container (`preparation.py`, `dynamic/python.py`, `runner.py`) | Ripristina cartelle `requirements.txt` o `pyproject.toml` senza lockfile via `uv venv` + `uv pip install` per test `sys.monitoring` e avvii | `/daodan/state/venvs/*` → test osservati e avvii live |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa**: libreria `pip_requirements_parser` sull'host; nel container, per ogni file radice:
  ```sh
  uv pip compile --universal --no-header --quiet <file>.txt   # UV_PYTHON_DOWNLOADS=never
  ```
- **Step 6 — Venv wheel-only sull'host**:
  ```sh
  uv venv <dest> --python <ver> --no-config --cache-dir <cache>/uv
  uv pip install --python <dest> --only-binary :all: -r <dest>/daodan-requirements.txt --no-config --cache-dir <cache>/uv
  ```
- **Step 7 — Restore nel container (`RESTORES["pip"]`, `UV_PYTHON_DOWNLOADS=never`)**:
  ```sh
  r=requirements.txt; [ -f $r ] || r=pyproject.toml
  a=; for x in requirements*.txt requirements/*.txt; do [ -f "$x" ] && a="${a:+$a }-r $x"; done; a=${a:--r $r}
  uv venv -q --python python3 "/daodan/state/venvs/$f" \
    && { uv pip install -q --python "/daodan/state/venvs/$f" $a \
         || { [ "$a" != "-r $r" ] && uv pip install -q --python "/daodan/state/venvs/$f" -r "$r"; }; }
  # retry senza pacchetti VCS falliti:
  uv pip install -q --python "/daodan/state/venvs/$f" $a --overrides /daodan/state/without-vcs.txt
  ```

## File nel codice di Daodan

- [`daodan/core/premap/requirements.py`](../../daodan/core/premap/requirements.py): lettore statico `requirements@daodan/premap/v2` (include `-r`, `pip-compile`, percorsi locali, VCS, registry).
- [`daodan/core/premap/uv_pip.py`](../../daodan/core/premap/uv_pip.py): sorgente `model` `uv-pip@0.11.28`, `uv pip compile` dei file radice e lettura delle righe `# via` come archi.
- [`daodan/core/premap/python_tests.py`](../../daodan/core/premap/python_tests.py): cerca `pytest` nei file requirements e aggiunge `deps`.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py): `RESTORES["pip"]` (default famiglia Python senza lockfile), `python_vcs()`, `_python_local()`.
- [`daodan/core/engine_tools.py`](../../daodan/core/engine_tools.py) e [`daodan/core/indexers/python.py`](../../daodan/core/indexers/python.py): `python_manifests()`, installazione wheel-only e lettura `.dist-info`.

## Limiti, sicurezza e gap noti

1. **Zero `setup.py` sull'host**: `pip` non gira mai sull'host; in Step 6 sono scartati editable, percorsi locali, URL e sdist (`--only-binary :all:`).
2. **File del restore**: la cartella si attiva su `requirements.txt` o `pyproject.toml`; il restore installa insieme il file radice (`requirements.txt`, altrimenti `pyproject.toml`: le dipendenze del progetto) e ogni altro `*requirements*.txt` e `requirements/*.txt` della cartella; se quella risoluzione unica fallisce (file che fissano versioni diverse) installa il solo file radice, senza un gap per gli altri. In Step 6 i file `.in` non entrano (`manifest_unread`).
3. **Grafo solo da `.txt`**: `uv pip compile` gira sui `.txt` che nessun altro file della unità include (`-r`, anche da un `.in`: il lock compilato da quel `.in` li contiene) e nessun altro `.txt` vincola (`-c`; il `-c requirements.txt` di un `.in` a strati di pip-tools non esclude il lock); un `.in` senza il suo `.txt` non ha grafo. Un pacchetto che `--universal` stampa due volte (marker diversi) è un nodo per riga, e i `via` dei figli vanno all'ultimo. Le righe `# via` sono annotazioni di uv senza grammatica: le legge `uv_pip._graph` parola per parola (`pip-requirements-parser` le scarta come commenti).
4. **Confinamento locale**: percorsi `-e` / `file:` assoluti o che escono con `..` bloccano il restore (`local_dependency_refused`); file `-c` (constraints) non creano unità o pacchetti.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_uv_pip.py`](../../tests/test_codebase_map_premap_uv_pip.py), [`tests/test_codebase_map_premap_packages.py`](../../tests/test_codebase_map_premap_packages.py), [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py), [`tests/test_codebase_map_local_deps.py`](../../tests/test_codebase_map_local_deps.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py).
- Prova reale ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `pypa/sampleproject` — `uv pip` ripristina da `pyproject.toml`, importa `peppercorn` e passa `unittest` (`1/1 OK`); `pallets/flask@3.0.3` ([`pip-graph.json`](../../benchmarks/tool-coverage/results/pip-graph.json)) — `uv pip compile` risolve i tre file radice (`requirements/build.txt`, `requirements/dev.txt`, `examples/celery/requirements.txt`; `dev.txt` include `docs`, `tests`, `typing`): `dev.txt` 53 pacchetti, 107 archi. La risposta del restore (`tests/fixtures/premap/restore/pip.json`) è registrata di nuovo su Modal: `modal run tests/modal_pytest.py --command "env PYTHONPATH=. python tests/test_codebase_map_preparation.py record pip" --fetch tests/fixtures/premap/restore/pip.json` (fuori da Modal il registratore si rifiuta).
