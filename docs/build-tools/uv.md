# uv

Package manager e gestore di ambienti Python ultraveloce di Astral (`pyproject.toml` + `uv.lock`): in Daodan è il **motore Python trasversale**, usato end-to-end da Step 2 (interprete per sintassi Python più nuove) a Step 4 (modello workspace da `uv.lock`), Step 6 (venv wheel-only per `scip-python`) e Step 7 (restore, test `sys.monitoring` e avvii).

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ⚠️ (via `pyproject.toml`) · Restore ✅ · Indice S6 ✅ (`scip-python`) · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [docs.astral.sh/uv](https://docs.astral.sh/uv/) · [github.com/astral-sh/uv](https://github.com/astral-sh/uv) |
| **Versione fissata** | `0.11.28` (SHA-256 sia nel container Linux sia sui 5 binari host in `engine_tools.py`) |
| **File trigger** | `pyproject.toml` + `uv.lock` (filtrato da Step 3 `build-tools.json`: `"uv": ["uv"]`, `"python": ["uv", ...]`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **2 · `read_code`** | Host (`python_newer.py`) | Crea un venv vuoto della versione Python dichiarata se un file usa sintassi più recente del Python di Daodan (es. 3.14) | AST completo senza eseguire codice del progetto |
| **4 · `find_modules`** | Host (`build_units`, `python_build`) + Container (`uv`) | Esporta `uv.lock` offline (`--frozen`) per ricavare membri workspace, archi interni e registry esatti | `units` (`python-project`), `workspace` (`tool: "uv"`), `registries` |
| **6 · `link_calls`** | Host (`engine_tools.py`, `indexers/python.py`) | Esporta `uv.lock` e installa solo wheel (`--only-binary :all:`) in un venv inerte per `scip-python` / Pyright | Venv condiviso + `scip-python-environment-*.json` |
| **7 · `run_and_observe`** | Container (`dynamic/python.py`, `runner.py`) | Ripristina l'ambiente (`uv sync --locked`), installa gruppi/extra/editable e `pytest==9.1.1` fallback (e serve da motore anche per `pip`, `poetry`, `conan`) | `/daodan/state/venvs/*` → test `sys.monitoring` e avvii live |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa offline** (`UV_OFFLINE=1 UV_PYTHON_DOWNLOADS=never UV_NO_PROGRESS=1`):
  ```sh
  uv export --frozen --all-packages --no-hashes --format pylock.toml
  uv tree --frozen --depth 1 --universal
  ```
- **Step 6 — Venv wheel-only sull'host** (sempre con `--no-config --cache-dir <cache>/uv`, fuori dal progetto):
  ```sh
  uv export --frozen --no-build --no-emit-project --no-emit-workspace --all-groups --all-extras --no-hashes --no-header --format requirements-txt
  uv venv <dest> --python <ver>
  uv pip install --python <dest> --only-binary :all: -r <dest>/daodan-requirements.txt
  ```
- **Step 7 — Restore e installazioni nel container (`phase="prepare"`)**:
  ```sh
  UV_PYTHON_DOWNLOADS=automatic UV_PROJECT_ENVIRONMENT="/daodan/state/venvs/$f" uv sync --locked --all-packages --no-install-project
  uv sync -q --locked --inexact --all-packages --no-install-project [--group <g>] [--extra <e>]
  uv pip install -q --python <py> --no-deps -e /work/<env>
  ```

## File nel codice di Daodan

- [`daodan/core/premap/uv.py`](../../daodan/core/premap/uv.py), [`build_units.py`](../../daodan/core/build_units.py), [`premap/python_build.py`](../../daodan/core/premap/python_build.py): modello `uv.lock` e lettura `[tool.uv.*]`.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `NEEDS["uv"]`, `RESTORES["uv"]`, `TOOLS["uv"]`, `python_environments()`.
- [`daodan/core/engine_tools.py`](../../daodan/core/engine_tools.py), [`languages/python_newer.py`](../../daodan/core/languages/python_newer.py), [`indexers/python.py`](../../daodan/core/indexers/python.py): binario `uv` host verificato SHA-256 e venv inerziali.
- [`daodan/core/dynamic/python.py`](../../daodan/core/dynamic/python.py) e [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py): restore, test `sys.monitoring` e avvii Python.

## Limiti, sicurezza e gap noti

1. **Sicurezza host rigorosa**: mai usa `uv` dal `PATH`; sempre `--no-config`, rimuove `PIP_*`/`PYTHON*`/`UV_*`, `--only-binary :all:` (nessun sdist eseguito sull'host) e `_inert()` neutralizza `.pth` e `sitecustomize`.
2. **Dipendenze locali confinanti**: percorsi assoluti o con `..` in `uv.lock`/`pyproject.toml` bloccano il restore (`local_dependency_refused`).
3. **Sdist in Step 6**: pacchetti senza wheel restano gap `restore_failed` sull'host (servono anche >= 3 GiB liberi su disco).
4. **Pacchetti terzi in Step 4**: `premap/uv.py` emette unità locali e registry, non l'intero elenco di pacchetti terzi da `uv.lock`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap.py`](../../tests/test_codebase_map_premap.py), [`tests/test_codebase_map_python_environments.py`](../../tests/test_codebase_map_python_environments.py), [`tests/test_codebase_map_indexers_python_runs.py`](../../tests/test_codebase_map_indexers_python_runs.py), [`tests/test_real_package_build_tools.py`](../../tests/test_real_package_build_tools.py).
- Prova reale ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python)): `python-semver/python-semver` — modello da `uv.lock` e `uv build --wheel` producono `semver-3.1.1-py3-none-any.whl`.
