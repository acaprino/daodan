# GNU Autotools

Suite storica di build per C/C++ (`configure.ac` / `configure.in` + `Makefile.am`, Autoconf/Automake/Libtool): Daodan legge i manifest staticamente sull'host (fallback senza container), esegue `autoconf --trace`, `autoreconf -fi`, `configure` out-of-tree e `make -pnk` nel container (Step 4), genera `compile_commands.json` con Bear per `scip-clang` (Step 6) e osserva `make check` in Debug sotto Callgrind oltre ad avviare i binari `bin_PROGRAMS` (Step 7).

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo (Step 4, 6, 7)** |
| **Capacità** | Lettura ✅ (`autotools` reader) · Modello container ✅ (`autotools.MODEL`: `autoconf --trace` + VPATH `configure` + `make -pnk`) · Comandi box ✅ (`all`, `check`, `install`, `clean`) · Restore — · Indice S6 ✅ (Bear + `scip-clang`) · Runtime/Test S7 ✅ (`CFLAGS="-g -O0"` + `make check` Callgrind + famiglia `autotools` in `runner.py`) |
| **Sito ufficiale** | [gnu.org/software/automake](https://www.gnu.org/software/automake/) |
| **Versione fissata** | `autotools` + `autotools-model` `daodan/premap/v1`; `autoconf`/`automake`/`libtool`/`make` dall'immagine `buildpack-deps:noble`; Bear `3.1.3` + `scip-clang` `v0.4.1` + Valgrind `3.22.0` |
| **File trigger** | `configure.ac`, `configure.in` (letti da disco con `disk_text`), `Makefile.am` (sempre attivo, non filtrato da Step 3) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Host (`autotools`, `reader`) + Container (`autotools.MODEL`, `model`) | Il reader statico riconosce `AC_INIT` e `_SOURCES` anche offline; il modello container interroga `autoconf --trace`, `autoreconf -fi`, VPATH `configure` e `make -pnk` per goal, sottoprogetti `AC_CONFIG_SUBDIRS` e `bin_PROGRAMS` | `units` (`autotools-project`), `command_files`, `builds`, `starts`, `tests` (`make check`) |
| **6 · `link_calls`** | Container (`indexers/clang.py`) | Genera `configure`, configura fuori dall'albero sorgente (VPATH) e compila sotto Bear per produrre `compile_commands.json` | `compile_commands.json` → `index.scip` (`scip-clang`) |
| **7 · `run_and_observe`** | Container (`dynamic/clang.py`, `dynamic/runner.py`) | Configura out-of-tree con `CFLAGS="-g -O0" CXXFLAGS="-g -O0"`, compila `make all` ed esegue `make check` sotto Valgrind Callgrind (con `MADE` per tracciare `$(MAKE)` ricorsivi); la famiglia `autotools` avvia i `bin_PROGRAMS` | Siti di chiamata C/C++ osservati via Callgrind + build/avvio programmi |

## Comandi eseguiti da Daodan

- **Step 4 — Modello container (`autotools-model`, offline, `phase="execute"`)**:
  ```sh
  autoconf --trace='AC_INIT:$1|$2'
  autoconf --trace='AC_CONFIG_SUBDIRS:$1'
  autoreconf -fi && b=$(mktemp -d) && (cd "$b" && "$src/configure") && make -C "$b" -pnk
  ```
- **Step 6 — Rigenerazione, configurazione VPATH e build sotto Bear** (offline, nel container):
  ```sh
  dpkg -i /daodan/state/clang/bear/*.deb
  autoreconf -fi
  /work/<root>/configure
  bear --output <build>/compile_commands.json -- make -k -j<jobs>
  ```
- **Step 7 — Osservazione `make check` sotto Callgrind (`dynamic/clang.py`)**:
  ```sh
  autoreconf -fi && mkdir -p <build> \
    && (cd <build> && /work/<root>/configure CFLAGS="-g -O0" CXXFLAGS="-g -O0") \
    && make -C <build> -j "$(nproc)" all \
    && valgrind <SHELL_OPTIONS> make -C <build> check
  ```

## File nel codice di Daodan

- [`daodan/core/premap/autotools.py`](../../daodan/core/premap/autotools.py): reader statico `autotools` + modello container `autotools.MODEL` (`autotools-model`).
- [`daodan/core/premap/make.py`](../../daodan/core/premap/make.py): cede i `Makefile.am`/`Makefile.in` sotto radici Autotools ad `autotools.py`.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["autotools-model"]`.
- [`daodan/core/indexers/clang.py`](../../daodan/core/indexers/clang.py) e [`clang_run.py`](../../daodan/core/indexers/clang_run.py): `BUILDS["autotools-project"] = "autotools"`, Bear e `scip-clang`.
- [`daodan/core/dynamic/clang.py`](../../daodan/core/dynamic/clang.py) e [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py): osservazione Callgrind VPATH Debug (`make check`) e famiglia `autotools`.

## Limiti, sicurezza e gap noti

1. **Opzioni di default**: `./configure` gira offline senza flag personalizzati; se mancano librerie di sistema o servono flag specifici, Step 4 emette `model_failed` (preservando il fallback statico `autotools` reader) e Step 6/7 riportano il log del configure.
2. **Sicurezza**: `configure.ac`/`configure.in` sono letti con controllo anti-symlink (`confinement.reject_link_chain`); `autoconf`/`autoreconf`/`configure`/`make` girano solo nel container (`EXECUTES["autotools-project"]`).

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_autotools.py`](../../tests/test_codebase_map_premap_autotools.py), [`tests/test_codebase_map_dynamic_clang.py`](../../tests/test_codebase_map_dynamic_clang.py), [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py).
- Prove reali ([REPORT.md §2](../../benchmarks/tool-coverage/REPORT.md#2-compilazione), [`lotto3-compiled.json`](../../benchmarks/tool-coverage/results/lotto3-compiled.json)): `xiph/ogg` (`be05b13e`) — `autotools-model` scopre `libogg` e `['all', 'check', 'clean', 'install']`; Step 7 osserva `make check` sotto Callgrind con **498 siti di chiamata C registrati** (`exit 0`).
