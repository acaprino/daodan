# GNU Autotools

Suite storica di build per C/C++ (`configure.ac` / `configure.in` + `Makefile.am`, Autoconf/Automake/Libtool): Daodan legge i manifest staticamente sull'host in Step 4 senza eseguire script, poi esegue `autoreconf`, `configure` out-of-tree e `make` sotto Bear nel container in Step 6 per indicizzare con `scip-clang`.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **3/5 — Lettura statica + Indice (Step 6)** |
| **Capacità** | Lettura ✅ · Modello container — · Comandi box — · Restore — · Indice S6 ✅ (Bear + `scip-clang`) · Runtime/Test S7 — (`runner_not_observed`) |
| **Sito ufficiale** | [gnu.org/software/automake](https://www.gnu.org/software/automake/) |
| **Versione fissata** | Lettore `daodan/premap/v1`; `autoreconf`/`configure`/`make` dall'immagine base `buildpack-deps:noble`; Bear `3.1.3` + `scip-clang` `v0.4.1` |
| **File trigger** | `configure.ac`, `configure.in` (letti da disco con `disk_text`), `Makefile.am` (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`premap/autotools.py`, `reader`) | Riconosce il progetto Autotools (`AC_INIT`) e i sorgenti candidati (`_SOURCES` nei `Makefile.am`) senza eseguire `configure` | `units` (`autotools-project`), sopprime i falsi gap di `premap/make.py` su `Makefile.am`/`Makefile.in` |
| **6 · `link_calls`** | Container (`indexers/clang.py`) | Genera `configure`, configura fuori dall'albero sorgente (VPATH) e compila sotto Bear per produrre `compile_commands.json` | `compile_commands.json` → `index.scip` (`scip-clang`) |
| **7 · `run_and_observe`** | Container (`dynamic/clang.py`) | Non osserva test Autotools: emette esplicitamente la lacuna `runner_not_observed` | Gap `runner_not_observed` |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa**: nessun comando (solo lettore statico sull'host).
- **Step 6 — Rigenerazione, configurazione VPATH e build sotto Bear** (offline, nel container):
  ```sh
  dpkg -i /daodan/state/clang/bear/*.deb
  autoreconf -fi                                                # nella cartella sorgente
  /work/<root>/configure                                        # in una cartella build separata
  bear --output <build>/compile_commands.json -- make -k -j<jobs>
  bear --append --output <build>/compile_commands.json -- make -k -j<jobs>   # retry su errore
  ```

## File nel codice di Daodan

- [`daodan/core/premap/autotools.py`](../../daodan/core/premap/autotools.py): lettore statico `reader` (`configure.ac`/`configure.in` + `Makefile.am` `_SOURCES`).
- [`daodan/core/premap/make.py`](../../daodan/core/premap/make.py): cede i `Makefile.am`/`Makefile.in` sotto radici Autotools ad `autotools.py`.
- [`daodan/core/premap/origins.py`](../../daodan/core/premap/origins.py): `disk_text` con controllo confinamento symlink per `configure.ac`/`configure.in`.
- [`daodan/core/indexers/clang.py`](../../daodan/core/indexers/clang.py) e [`clang_run.py`](../../daodan/core/indexers/clang_run.py): `BUILDS["autotools-project"] = "autotools"`, Bear e `scip-clang`.
- [`daodan/core/dynamic/clang.py`](../../daodan/core/dynamic/clang.py): segnala `runner_not_observed`.

## Limiti, sicurezza e gap noti

1. **Step 4 approssimato**: i rami condizionali di `Makefile.am` entrano tutti come candidati e i sottoprogetti `AC_CONFIG_SUBDIRS` non creano unità separate.
2. **Solo opzioni di default in Step 6**: `./configure` gira offline senza flag personalizzati; se mancano librerie di sistema o servono flag specifici, Bear mantiene solo i file compilati prima dell'errore.
3. **Nessuna osservazione Step 7 né box**: `dynamic/clang.py` emette `runner_not_observed`; nessun `command_files` emesso.
4. **Sicurezza**: `configure.ac`/`configure.in` sono letti con controllo anti-symlink (`confinement.reject_link_chain`); `autoreconf`/`configure`/`make` girano solo nel container (`EXECUTES["autotools-project"]`).

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_autotools.py`](../../tests/test_codebase_map_premap_autotools.py), [`tests/test_codebase_map_indexers_clang.py`](../../tests/test_codebase_map_indexers_clang.py), [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py).
- Prova reale ([REPORT.md §2](../../benchmarks/tool-coverage/REPORT.md#2-compilazione)): `xiph/ogg` — `autotools-project libogg`, `autoreconf -fi`, `configure` out-of-tree e `make -C ... -j2 check` tutti a codice 0.
