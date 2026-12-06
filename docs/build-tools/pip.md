# pip (`requirements.txt`)

Installatore standard dell'ecosistema Python (`requirements*.txt` / `pyproject.toml`): Daodan **non esegue mai la CLI upstream `pip`** (per sicurezza e velocità), ma parsa i file staticamente con `pip-requirements-parser` in Step 4 e delega il restore a `uv pip` in Step 6 e Step 7.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **4/5 — Lettura statica + Indice + Restore/Test/Avvio (via `uv pip`)** |
| **Capacità** | Lettura ✅ (`pip-requirements-parser`) · Modello container — (delegato a `uv pip`) · Comandi box — · Restore ✅ (via `uv pip`) · Indice S6 ✅ (`scip-python`) · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [pip.pypa.io](https://pip.pypa.io/) |
| **Versione fissata** | `pip-requirements-parser==32.0.1` (parser statico); restore eseguito da `uv` `0.11.28` |
| **File trigger** | File `*requirements*.txt`/`.in` e cartelle `requirements/`, `pyproject.toml` senza lockfile (filtrato da Step 3 `build-tools.json`: `"pip": ["requirements"]`, `"python": [..., "requirements", ...]`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `pip`/`python` e abilita `premap/requirements.py` | Instradamento Step 4 |
| **4 · `find_modules`** | Host (`premap/requirements.py`, `python_tests.py`) | Parsa `requirements*.txt`/`.in` e gli include `-r` (BFS) senza eseguire codice per unità, dipendenze, registry e `pytest` | `units` (`python-project`), `packages` (`pypi`), `registries`, `tests` |
| **6 · `link_calls`** | Host (`engine_tools.py`, `indexers/python.py`) | Installa solo wheel da `requirements*.txt` via `uv pip --only-binary :all:` e legge `.dist-info` direttamente (evitando `pip show`) | Venv wheel-only + environment JSON per `scip-python` |
| **7 · `run_and_observe`** | Container (`preparation.py`, `dynamic/python.py`, `runner.py`) | Ripristina cartelle `requirements.txt` o `pyproject.toml` senza lockfile via `uv venv` + `uv pip install` per test `sys.monitoring` e avvii | `/daodan/state/venvs/*` → test osservati e avvii live |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa**: nessun comando CLI (solo libreria `pip_requirements_parser` sull'host).
- **Step 6 — Venv wheel-only sull'host**:
  ```sh
  uv venv <dest> --python <ver> --no-config --cache-dir <cache>/uv
  uv pip install --python <dest> --only-binary :all: -r <dest>/daodan-requirements.txt --no-config --cache-dir <cache>/uv
  ```
- **Step 7 — Restore nel container (`RESTORES["pip"]`, `UV_PYTHON_DOWNLOADS=never`)**:
  ```sh
  r=requirements.txt; [ -f $r ] || r=pyproject.toml
  uv venv -q --python python3 "/daodan/state/venvs/$f" \
    && uv pip install -q --python "/daodan/state/venvs/$f" -r "$r"
  # retry senza pacchetti VCS falliti:
  uv pip install -q --python "/daodan/state/venvs/$f" -r "$r" --overrides /daodan/state/without-vcs.txt
  ```

## File nel codice di Daodan

- [`daodan/core/premap/requirements.py`](../../daodan/core/premap/requirements.py): lettore statico `requirements@daodan/premap/v2` (include `-r`, `pip-compile`, percorsi locali, VCS, registry).
- [`daodan/core/premap/python_tests.py`](../../daodan/core/premap/python_tests.py): cerca `pytest` nei file requirements e aggiunge `deps`.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py): `RESTORES["pip"]` (default famiglia Python senza lockfile), `python_vcs()`, `_python_local()`.
- [`daodan/core/engine_tools.py`](../../daodan/core/engine_tools.py) e [`daodan/core/indexers/python.py`](../../daodan/core/indexers/python.py): `python_manifests()`, installazione wheel-only e lettura `.dist-info`.

## Limiti, sicurezza e gap noti

1. **Zero `setup.py` sull'host**: `pip` non gira mai sull'host; in Step 6 sono scartati editable, percorsi locali, URL e sdist (`--only-binary :all:`).
2. **Nomi file per il restore**: `RESTORES["pip"]` si attiva solo su `requirements.txt` e `pyproject.toml` (file come `requirements/base.txt` o `requirements-dev.txt` entrano solo se richiesti da `python_tests`); in Step 6 file non `requirements*.txt` emettono `manifest_unread`.
3. **Confinamento locale**: percorsi `-e` / `file:` assoluti o che escono con `..` bloccano il restore (`local_dependency_refused`); file `-c` (constraints) non creano unità o pacchetti.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_packages.py`](../../tests/test_codebase_map_premap_packages.py), [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py), [`tests/test_codebase_map_local_deps.py`](../../tests/test_codebase_map_local_deps.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py).
- Prova reale ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `pypa/sampleproject` — `uv pip` ripristina da `pyproject.toml`, importa `peppercorn` e passa `unittest` (`1/1 OK`).
