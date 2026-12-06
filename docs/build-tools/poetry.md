# Poetry

Build tool e package manager Python basato su `pyproject.toml` (`[tool.poetry]`) e `poetry.lock`: Daodan legge staticamente i manifest in Step 4, crea venv wheel-only via `uv` in Step 6 ed esegue `poetry install` nel container in Step 7 per test osservati e avvii.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **4/5 — Lettura statica + Restore/Test/Avvio nel container (Step 7)** |
| **Capacità** | Lettura ✅ · Modello container — · Comandi box — · Restore ✅ (`poetry install`) · Indice S6 ⚠️ (nomi da `pyproject.toml`, ignora `poetry.lock`) · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [python-poetry.org](https://python-poetry.org/) · [PyPI `poetry==2.5.0`](https://pypi.org/project/poetry/2.5.0/) |
| **Versione fissata** | Poetry `2.5.0` (installata nel container da PyPI tramite `uv` `0.11.28`) |
| **File trigger** | `pyproject.toml` (`[tool.poetry]`) + `poetry.lock` su disco (riconosciuto in Step 3 come `poetry`, ma non ha una sorgente dedicata in `build-tools.json`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`build_units`, `python_build`, `python_tests`, `requirements`) + Container (`renovate`) | Estrae unità, `source_roots` (`packages[].from`), `registries`, `pytest`, dipendenze `path`/`git` e vincolo `python` senza lanciare Poetry | `units` (`python-project`), `packages`, `toolchains`, `tests` |
| **6 · `link_calls`** | Host (`engine_tools.py`, `indexers/python.py`) | Legge i nomi pacchetto da `[tool.poetry.dependencies]` e installa wheel tramite `uv` per `scip-python` | Venv wheel-only per `scip-python` |
| **7 · `run_and_observe`** | Container (`preparation.py`, `dynamic/python.py`, `runner.py`) | Ripristina da `poetry.lock` con `poetry install --no-root`, ricava l'interprete con `poetry env info -e` ed esegue test `sys.monitoring` / avvii | Virtualenv Poetry → test osservati e avvii live |

## Comandi eseguiti da Daodan

- **Step 4 / Step 6**: la CLI `poetry` non viene eseguita.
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
- [`daodan/core/engine_tools.py`](../../daodan/core/engine_tools.py): lettura nomi da `tool.poetry.dependencies` per Step 6.
- [`daodan/core/dynamic/python.py`](../../daodan/core/dynamic/python.py) e [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py): supporto clausole `^`/`~` e uso dell'ambiente Poetry in Step 7.

## Limiti, sicurezza e gap noti

1. **Nessuna sorgente `model` in Step 4**: `poetry.lock` non genera `package_graphs` (viene però parsato con `tomllib` da `_python_local` per bloccare dipendenze locali assolute o con `..` → `local_dependency_refused`).
2. **Script `[tool.poetry.scripts]` non letti**: `python_build.py` e `command_nodes._pyproject` leggono solo PEP 621 `[project.scripts]` / `[project.gui-scripts]`.
3. **Step 6 parziale**: `engine_tools.py` ignora `poetry.lock`, i gruppi `dev`/`group.*` e i vincoli di versione (usa solo i nomi in `tool.poetry.dependencies`).
4. **Nessun retry VCS**: `RESTORES["poetry"]` non ha fallback `without` su dipendenze VCS rotte; gira sempre nel container dietro proxy.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py), [`tests/test_codebase_map_local_deps.py`](../../tests/test_codebase_map_local_deps.py), [`tests/test_codebase_map_dynamic_python.py`](../../tests/test_codebase_map_dynamic_python.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py).
- Prova reale ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `python-poetry/poetry` — Poetry `2.5.0` ripristina da `poetry.lock`, importa `poetry.core` e compila `poetry-2.6.0.dev0-py3-none-any.whl` (11 gap attesi su fixture annidate rotte).
