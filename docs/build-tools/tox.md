# tox

Strumento di automazione test multi-ambiente per Python (`tox.ini`): Daodan **non installa né esegue mai `tox`**, ma legge `tox.ini` staticamente sull'host per estrarre runner (`pytest`/`unittest`), dipendenze di test e nodi comando per i box LLM.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **1/5 — Solo lettura statica** |
| **Capacità** | Lettura ✅ (`tox.ini`) · Modello container — · Comandi box ✅ (statici) · Restore ⚠️ (solo `deps` estratti via `uv`) · Indice S6 — · Runtime/Test S7 ⚠️ (esegue `pytest`/`unittest` direttamente, non `tox`) |
| **Sito ufficiale** | [tox.wiki](https://tox.wiki/) |
| **Versione fissata** | Nessuna (mai scaricato o eseguito; letto con `configparser` + tree-sitter `ini`) |
| **File trigger** | `tox.ini` (Step 4 `python_tests.py` filtrato da `"python"` in `build-tools.json`; nodi box sempre attivi per basename `tox.ini`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`premap/python_tests.py`, `reader`) | Riconosce `[pytest]`, righe `python -m unittest`, `deps`, `extras` e `dependency_groups` in `[testenv]` senza eseguire `tox` | `tests` (`runner`, `args`, `deps` con `requirements`/`extras`/`groups`) |
| **7 · Box comandi e test** | Host (box v6/`runnable`) + Container (`dynamic/python.py`) | Fornisce nodi statici `tox [-e <env>]` ai box; `dynamic/python.py` installa i `deps` estratti via `uv` ed esegue `pytest`/`unittest` direttamente | Nodi statici `NODES`, dipendenze test installate nel venv |

## Comandi eseguiti da Daodan

- **CLI `tox`**: **nessun comando eseguito** (mai invocata né sull'host né nel container).
- **Invocazioni emesse nei nodi statici (`command_nodes._tox`)**:
  ```sh
  tox             # per [testenv]
  tox -e <env>    # per [testenv:<env>]
  ```
- **Installazione indiretta dei `deps` estratti da `tox.ini` in Step 7 (`dynamic/python.py`)**:
  ```sh
  uv sync -q --locked --inexact --all-packages --no-install-project [--group <g>] [--extra <e>]
  uv pip install -q --python <py> <requirements...>
  ```

## File nel codice di Daodan

- [`daodan/core/premap/python_tests.py`](../../daodan/core/premap/python_tests.py): estrae `[pytest]`, `unittest`, `deps`, `extras` e `dependency_groups` da `tox.ini`.
- [`daodan/core/premap/command_nodes.py`](../../daodan/core/premap/command_nodes.py): lettore statico `_tox` (`configparser` con `interpolation=None` + tree-sitter `ini` per i numeri di riga delle sezioni).
- [`daodan/core/dynamic/python.py`](../../daodan/core/dynamic/python.py): installa i `deps` estratti via `uv` e filtra righe con sostituzioni/fattori (`TOX_ONLY`).
- [`daodan/core/boxes/module_commands.py`](../../daodan/core/boxes/module_commands.py) e [`runnable.py`](../../daodan/core/boxes/runnable.py): consumano i nodi statici di `tox.ini`.

## Limiti, sicurezza e gap noti

1. **Solo `tox.ini` statico**: nessun supporto a `[tool.tox]` in `pyproject.toml`, `tox.toml`, `toxfile.py` o `tox list`/`tox config` nel container.
2. **Sostituzioni e fattori**: espande solo `{toxinidir}`/`{tox_root}` (in `deps`) e rimuove `{posargs}` (in `unittest`); altre graffe `{...}` e condizioni fattore (`py312: ...`) vengono saltate con gap `test_dependencies_not_installed`.
3. **Righe dei comandi**: `command_nodes._tox` associa tutte le righe `commands` alla riga dell'intestazione `[testenv:...]` (la grammatica tree-sitter `ini` non gestisce valori multi-riga).
4. **Sicurezza**: `configparser` gira con `interpolation=None` e non esegue mai `tox` o `toxfile.py`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_python_tests.py`](../../tests/test_codebase_map_premap_python_tests.py), [`tests/test_codebase_map_dynamic_python.py`](../../tests/test_codebase_map_dynamic_python.py), [`tests/test_command_nodes.py`](../../tests/test_command_nodes.py).
- Benchmark: `tox.ini` compare in 3/238 casi del corpus ([benchmarks/box-context/README.md](../../benchmarks/box-context/README.md#L650)); nessuna prova Modal dedicata in `REPORT.md`.
