# tox

Strumento di automazione test multi-ambiente per Python (`tox.ini`, `tox.toml`, `[tool.tox]` in `pyproject.toml`, `[tox:tox]` in `setup.cfg`): Daodan interroga `tox list` e `tox config` offline nel container in Step 4 per risolvere tutti gli ambienti (inclusi fattori e sostituzioni), ed esegue in Step 7 gli ambienti di test (`--notest` in preparazione dietro proxy, poi esecuzione offline sotto `python_record.py` con `pass_env`).

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo** |
| **Capacità** | Lettura ✅ (`tox.ini`/`tox.toml`/`pyproject.toml`/`setup.cfg`) · Modello container ✅ (`tox list` + `tox config`) · Comandi box ✅ (`tox run -e <env>`, nativi + fallback statico) · Restore ✅ (`--notest` dietro proxy) · Indice S6 ✅ (via `scip-python`) · Runtime/Test S7 ✅ (test osservati con `python_record.py` + `dynamic/runner.py`) |
| **Sito ufficiale** | [tox.wiki](https://tox.wiki/) |
| **Versione fissata** | `tox==4.67.21` installata in venv isolato via `uv` (`preparation.NEEDS["tox"]`) |
| **File trigger** | `tox.toml`, `tox.ini`, `pyproject.toml` (`[tool.tox]`), `setup.cfg` (`[tox:tox]`); Step 4 instradato sotto `"python"` in `build-tools.json` |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`python_tests.py`, `command_nodes._tox`) + Container (`premap/tox.py`) | Legge i 4 formati ufficiali con `tox list` e `tox config` offline senza creare ambienti, espandendo fattori e sostituzioni `{...}` | `command_files` (`by: "tool"`, `tox run -e <env>`), `tests` (`runner: "tox"`, ambiente Python `>= 3.12`) |
| **6 · `link_calls`** | Container / Host (`indexers/python.py`) | `scip-python` indicizza il progetto Python tramite i manifest e l'ambiente wheel-only | `engine-edges.sqlite` |
| **7 · `run_and_observe`** | Container (`dynamic/python.py`, `dynamic/runner.py`) | Crea il venv in preparazione (`--notest` dietro proxy), poi esegue offline con `--skip-pkg-install` e `-x testenv.pass_env+=PYTHONPATH,DYN_ROOT,DYN_OUT` sotto `python_record.py` | Siti di chiamata osservati (`observed-*.json`), log ed esito |

## Comandi eseguiti da Daodan

- **Setup nel container** (`preparation.NEEDS["tox"]`):
  ```sh
  uv venv -q --python python3 /daodan/state/tools/tox
  uv pip install -q --python /daodan/state/tools/tox tox==4.67.21
  ```
- **Step 4 — Modello offline** (`phase="execute"`, `TOX_WORK_DIR=/tmp/daodan-tox-work`):
  ```sh
  tox list --no-desc
  tox config -e ALL -k commands deps extras dependency_groups description package skip_install base_python
  ```
- **Step 7 — Preparazione (proxy) ed esecuzione osservata (offline)**:
  ```sh
  tox run --workdir /daodan/state/tox-work-<n> -e <env> --notest
  PYTHONPATH=/daodan/site DYN_ROOT=/work DYN_OUT=/daodan/out/observed-<n>-%p.json \
    tox run --workdir /daodan/state/tox-work-<n> -e <env> --skip-pkg-install \
    -x testenv.pass_env+=PYTHONPATH -x testenv.pass_env+=DYN_ROOT -x testenv.pass_env+=DYN_OUT
  ```

## File nel codice di Daodan

- [`daodan/core/preparation/tox.py`](../../daodan/core/preparation/tox.py) (`VERSION`, `NEED`, `ENV`, il restore `--notest`) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py) (`TOOLS["tox"]`).
- [`daodan/core/premap/tox.py`](../../daodan/core/premap/tox.py): sorgente `model` (`COMMAND_NODES = True`), rilevazione dei 4 formati, scelta ambiente `>= 3.12` per `tests`.
- [`daodan/core/premap/python_tests.py`](../../daodan/core/premap/python_tests.py) e [`command_nodes.py`](../../daodan/core/premap/command_nodes.py): fallback statico `_tox` e righe di dichiarazione da `tox.ini`.
- [`daodan/core/dynamic/python.py`](../../daodan/core/dynamic/python.py) e [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py): esecuzione in due fasi (`--notest` / `--skip-pkg-install`) con `python_record.py` e famiglia `tox` per avvii/build.
- [`daodan/data/build-tools.json`](../../daodan/data/build-tools.json) e [`daodan/core/test_runners.py`](../../daodan/core/test_runners.py): instradamento sotto `"python"` e runner canonico `"tox"`.

## Limiti, sicurezza e gap noti

1. **Ambienti Python `< 3.12`**: `python_record.py` richiede `sys.monitoring` (`>= 3.12`); ambienti dichiarati solo per Python più vecchi compaiono in `command_files` ma non generano una corsa di test automatica (`tests`).
2. **Co-esistenza con `pytest`/`unittest`**: se un progetto ha già `pytest`/`unittest` puliti senza sostituzioni `TOX_ONLY`, `dynamic/python.py` evita la doppia esecuzione a meno che `tox` non sia selezionato esplicitamente o sostituisca dipendenze `TOX_ONLY` non espandibili staticamente.
3. **Sicurezza**: in Step 4 `tox list`/`tox config` non creano ambienti né eseguono codice; in Step 7 `--notest` gira solo dietro `egress_proxy` e l'esecuzione dei test gira senza rete.

## Test e prove su Modal

- Test unitari: [`tests/test_codebase_map_premap_tox.py`](../../tests/test_codebase_map_premap_tox.py), [`tests/test_codebase_map_premap_python_tests.py`](../../tests/test_codebase_map_premap_python_tests.py), [`tests/test_codebase_map_dynamic_python.py`](../../tests/test_codebase_map_dynamic_python.py).
- Prova reale ([REPORT.md §4](../../benchmarks/tool-coverage/REPORT.md#4-javascript-e-python) · [tox-real.json](../../benchmarks/tool-coverage/results/tox-real.json) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-OZ67bDD3ax0z2pDJrDxeZK)): `python-semver/python-semver` — 13 ambienti scoperti offline (`tox config -e ALL`), `tox run -e py313` eseguito offline dopo `--notest` con **1.555 siti di chiamata osservati**.
