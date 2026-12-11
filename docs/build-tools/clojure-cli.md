# Clojure CLI

Strumento ufficiale `tools.deps` / `clojure` basato su `deps.edn`: Daodan registra staticamente l'unità `clojure-project` da `deps.edn`, interroga il modello EDN di `clojure-tools` offline nel container per distinguere gli alias eseguibili (`-M:` e `-X:`) e in Step 7 prepara il classpath (`clojure -Srepro -P`) ed esegue gli alias offline tramite `dynamic/runner.py`.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **4/5 — Lettura statica + Modello + Comandi box + Restore (`-P`) + Step 7 (runner offline); manca l'indice Step 6** |
| **Capacità** | Lettura ✅ (`deps.edn`) · Modello container ✅ · Comandi box ✅ · Restore ✅ (`clojure -Srepro -P`) · Indice S6 — (`.clj` fuori dallo snapshot) · Runtime/Test S7 ✅ (famiglia `clojure` offline in `dynamic/runner.py`) |
| **Sito ufficiale** | [clojure.org/reference/clojure_cli](https://clojure.org/reference/clojure_cli) |
| **Versione fissata** | Clojure CLI `1.12.8.1686` (SHA-256) + Temurin JDK `17.0.21+9` |
| **File trigger** | `deps.edn` (`file-formats.json` `manifests`; sempre attivo, anche accanto a `pom.xml`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules` (statico)** | Host (`build_units._clojure`, `module_graph`) | Registra l'unità `clojure-project` dal solo `deps.edn` senza parser EDN scritti a mano, così il modulo esiste anche senza container | `units` (`clojure-project`) |
| **4 · `find_modules` (modello)** | Container (`execute`) | Legge `deps.edn` con `clojure.tools.deps.edn/create-edn-maps` per estrarre solo gli alias invocabili (`-M:` con `:main-opts -m`, `-X:` con `:exec-fn` qualificato) | `units` (`clojure-project`), `command_files` (`clojure -Srepro -M:<alias>` / `-X:<alias>`) |
| **6 · `link_calls`** | — | `.clj` non è tra i linguaggi con indicizzatore SCIP nello snapshot | Gap `no_analyzer` |
| **7 · `run_and_observe`** | Container (`dynamic/runner.py`) + Host (box) | I box espongono gli alias sul modulo proprietario di `deps.edn`; la famiglia `clojure` di `runner.py` prepara le dipendenze con `clojure -Srepro -P <alias>` in `prepare` (proxy Java + `CLJ_ENV`) ed esegue il comando offline in `execute` (con `CLJ_CACHE` e `-Duser.home=$HOME`) | Nodi `NODES` / `CALL:` in `runnable`; esecuzione offline di alias `-M:` / `-X:` |

## Comandi eseguiti da Daodan

- **Step 4 — Lettura modello EDN** (offline, `phase="execute"`, `UNPACK_JDK` + `JAVA_PROXY`, `{:root nil :user nil}`):
  ```sh
  java -cp /daodan/state/tools/clojure/libexec/clojure-tools-1.12.8.1686.jar \
    clojure.main -e '<MODEL che chiama clojure.tools.deps.edn/create-edn-maps>'
  ```
- **Step 7 — Restore ed esecuzione offline** (`preparation.RESTORES["clojure"]` e `dynamic/runner.py`, `family == "clojure"`):
  ```sh
  # prepare (con JAVA_PROXY e clojure.ENV)
  clojure -Srepro -P -M:<alias>
  # execute (offline, CLJ_CACHE="$HOME/.cache/clojure", -Duser.home=$HOME)
  clojure -Srepro -M:<alias>
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_clojure`) e [`daodan/core/premap/module_graph.py`](../../daodan/core/premap/module_graph.py): registrazione statica di `deps.edn` come `clojure-project` senza parser EDN a mano.
- [`daodan/core/premap/clojure.py`](../../daodan/core/premap/clojure.py): pin `1.12.8.1686`, script EDN `MODEL`, sorgente `model` (`COMMAND_NODES = True`).
- [`daodan/core/preparation/clojure.py`](../../daodan/core/preparation/clojure.py) (`VERSION`, `SETUP`, `NEED`, `ENV`, il restore), `RESTORES["clojure"]` in [`daodan/core/preparation/`](../../daodan/core/preparation/) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py) (`TOOLS["clojure"]`).
- [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py): chiede a `preparation/clojure.py` il `prepare` (`-Srepro -P`) e l'ambiente dell'esecuzione offline.
- [`daodan/core/delegated_tasks/commands.py`](../../daodan/core/delegated_tasks/commands.py), [`module_commands.py`](../../daodan/core/delegated_tasks/module_commands.py), [`runnable.py`](../../daodan/core/delegated_tasks/runnable.py): consumo dei nodi `clojure` e proprietà su `deps.edn`.

## Limiti, sicurezza e gap noti

1. **Nessun indice Step 6 (limite esterno)**: `.clj` non dispone di un indicizzatore SCIP integrato (gap `no_analyzer`).
2. **Isolamento config**: usa `{:root nil :user nil}` in lettura e `-Srepro` nelle invocazioni emesse per non dipendere da config di sistema/utente; valida rigidamente intestazione e token in uscita.
3. **Alias esclusi**: i task `-T`, le composizioni multi-alias, gli alias che richiedono argomenti obbligatori e gli alias di sola classpath restano fuori; `line: None` e `runs: []`.
4. **Approvazione egress**: `repo.clojars.org` non è tra i registry canonici, quindi `egress.preflight` chiede approvazione utente prima del restore `-P`.
5. **Riconoscimento stack**: lo `stack-analyser` fissato non emette ancora l'ID `clojure` sui repository misurati.

## Test e prove su Modal

- Test: [`tests/test_clojure_aliases.py`](../../tests/test_clojure_aliases.py).
- Prove reali ([REPORT.md §3](../../benchmarks/tool-coverage/REPORT.md#3-jvm-e-net) · [`lotto4-jvm-systems.json`](../../benchmarks/tool-coverage/results/lotto4-jvm-systems.json)): `cognitect-labs/test-runner` (unità statica `deps.edn` + `family="clojure"` prepara `-Srepro -P -M:test` ed esegue `-M:test` offline, `rc=0`; prova precedente 4 test / 11 asserzioni), `clojure/tools.namespace` (`-X:test`: 26 test / 62 asserzioni), `clojure/tools.deps` (esclude `:test` solo classpath).
