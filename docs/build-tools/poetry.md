# Poetry

Build tool e package manager Python basato su `pyproject.toml` (`[tool.poetry]`) e `poetry.lock`: Daodan legge i manifest e chiede a Poetry stesso la risoluzione del lock (`poetry show`) in Step 4, crea venv wheel-only via `uv` dai pin di `poetry.lock` in Step 6 ed esegue `poetry install` nel container in Step 7 per test osservati e avvii.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — Modello Poetry + Comandi + Indice dal lock + Restore/Test/Avvio nel container** |
| **Capacità** | Lettura ✅ · Modello container ✅ (`poetry show --format json`) · Comandi box ✅ (`[tool.poetry.scripts]`) · Restore ✅ (`poetry install`) · Indice S6 ✅ (pin di `poetry.lock`, tutti i gruppi, con i marker) · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [python-poetry.org](https://python-poetry.org/) · [PyPI `poetry==2.5.0`](https://pypi.org/project/poetry/2.5.0/) |
| **Versione fissata** | Poetry `2.5.0` (installata nel container da PyPI tramite `uv` `0.11.28`) |
| **File trigger** | `pyproject.toml` (`[tool.poetry]`) + `poetry.lock` su disco (riconosciuto in Step 3 come `poetry`, sorgente `poetry` in `build-tools.json`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`build_units`, `python_build`, `python_tests`, `requirements`) + Container (`renovate`, `poetry`) | Estrae unità, `source_roots` (`packages[].from`), `registries`, `pytest`, dipendenze `path`/`git`, vincolo `python` e gli script di `[tool.poetry.scripts]`; in ogni cartella con `poetry.lock` chiede a Poetry la risoluzione del lock | `units` (`python-project`), `packages`, `toolchains`, `tests`, `starts` e `command_files` degli script, `package_graphs` (`pypi`) |
| **6 · `link_calls`** | Host (`engine_tools.py`, `indexers/python.py`) | Legge i pin di `poetry.lock` con `tomllib` (tutti i gruppi, con i marker; senza lock i nomi di `dependencies`, `dev-dependencies` e `group.*`) e installa wheel tramite `uv` per `scip-python` | Venv wheel-only per `scip-python` |
| **7 · `run_and_observe`** | Container (`preparation.py`, `dynamic/python.py`, `runner.py`) | Ripristina da `poetry.lock` con `poetry install --no-root`, ricava l'interprete con `poetry env info -e` ed esegue test `sys.monitoring` / avvii | Virtualenv Poetry → test osservati e avvii live |

## Comandi eseguiti da Daodan

- **Step 4 — Risoluzione del lock** (sorgente `poetry`, nel container, `POETRY_VIRTUALENVS_CREATE=false`: nessun ambiente creato):
  ```sh
  poetry show --format json --all --why         # ogni pacchetto del lock, la versione, chi lo richiede
  poetry show --format json --all --top-level   # quelli che il progetto richiede, tutti i gruppi
  ```
- **Step 6**: la CLI `poetry` non viene eseguita; `poetry.lock` si legge con `tomllib`.
- **Step 7 — Setup Poetry nel container (`NEEDS["poetry"]`)**:
  ```sh
  uv venv -q --python python3 /daodan/state/tools/poetry \
    && uv pip install -q --python /daodan/state/tools/poetry poetry==2.5.0 \
    && ln -sf /daodan/state/tools/poetry/bin/poetry /daodan/state/tools/bin/poetry
  ```
- **Step 7 — Restore e risoluzione interprete (`RESTORES["poetry"]`, `python_interpreter`)**:
  ```sh
  poetry install --no-root --no-interaction
  "$(cd '/work/<env>' && poetry env info -e)"
  # poi via uv pip install sullo stesso interprete: --no-deps -e /work/<env> e pytest fallback
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py), [`premap/python_build.py`](../../daodan/core/premap/python_build.py), [`premap/requirements.py`](../../daodan/core/premap/requirements.py), [`premap/python_tests.py`](../../daodan/core/premap/python_tests.py): lettori statici per `[tool.poetry.*]`.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py): `POETRY_VERSION = "2.5.0"`, `NEEDS["poetry"]`, `RESTORES["poetry"]`, `python_interpreter()`, `_python_local()` (valida `poetry.lock`).
- [`daodan/core/premap/poetry.py`](../../daodan/core/premap/poetry.py): `package_graphs` da `poetry show`; [`premap/command_nodes.py`](../../daodan/core/premap/command_nodes.py) (`_pyproject`): nodi di `[tool.poetry.scripts]`.
- [`daodan/core/engine_tools.py`](../../daodan/core/engine_tools.py) (`_poetry_locked`): pin di `poetry.lock` per Step 6.
- [`daodan/core/dynamic/python.py`](../../daodan/core/dynamic/python.py) e [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py): supporto clausole `^`/`~` e uso dell'ambiente Poetry in Step 7.

## Limiti, sicurezza e gap noti

1. **Lock non aggiornato**: dove `pyproject.toml` è cambiato dopo `poetry.lock`, Poetry si rifiuta («Run `poetry lock`») e la cartella è un gap `model_failed` con le sue parole; Daodan non riscrive il lock (su `python-poetry/poetry` succede ai fixture interni, non alla radice).
2. **Senza lock, Step 6 ha solo i nomi**: i vincoli di Poetry (`^`, `~`) non sono PEP 440 e non si passano a `uv`.
3. **Pacchetti non da registro**: in Step 6 i pacchetti del lock da cartella, file, URL o git restano fuori dall'ambiente wheel-only.
4. **Nessun retry VCS (limite verificato)**: Poetry 2.5.0 non ha un'opzione per installare un lock senza un pacchetto (`install` ha solo `--with`/`--without`/`--only` per gruppi), ed `export` è un plugin non incluso: `RESTORES["poetry"]` non ha il ripiego `without` di uv e pip, e una dipendenza VCS che non si installa resta un gap `restore_failed`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py), [`tests/test_codebase_map_local_deps.py`](../../tests/test_codebase_map_local_deps.py), [`tests/test_codebase_map_dynamic_python.py`](../../tests/test_codebase_map_dynamic_python.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py).
- Prova reale ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `python-poetry/poetry` — Poetry `2.5.0` ripristina da `poetry.lock`, importa `poetry.core` e compila `poetry-2.6.0.dev0-py3-none-any.whl` (11 gap attesi su fixture annidate rotte).
- Prova reale del grafo: `python-poetry/poetry` — `poetry show` dà 77 pacchetti del lock, 32 richiesti dal progetto, 112 archi. [poetry-graph.json](../../benchmarks/tool-coverage/results/poetry-graph.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-0lj73PLSqcV7ThPB31j1U3)
- Test: [`tests/test_codebase_map_premap_poetry.py`](../../tests/test_codebase_map_premap_poetry.py).
