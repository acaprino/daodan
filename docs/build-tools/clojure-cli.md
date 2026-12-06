# Clojure CLI

Strumento ufficiale `tools.deps` / `clojure` basato su `deps.edn`: Daodan interroga il modello EDN di `clojure-tools` offline nel container per distinguere gli alias eseguibili (`-M:` e `-X:`) da quelli di sola classpath e portarli nei box dei comandi.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **2/5 — Modello nativo nel container** |
| **Capacità** | Lettura — · Modello container ✅ · Comandi box ✅ · Restore — · Indice S6 — · Runtime/Test S7 — |
| **Sito ufficiale** | [clojure.org/reference/clojure_cli](https://clojure.org/reference/clojure_cli) |
| **Versione fissata** | Clojure CLI `1.12.8.1686` (SHA-256) + Temurin JDK `17.0.21+9` |
| **File trigger** | `deps.edn` (`file-formats.json` `manifests`; sempre attivo, anche accanto a `pom.xml`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | Legge `deps.edn` con `clojure.tools.deps.edn/create-edn-maps` per estrarre solo gli alias invocabili (`-M:` con `:main-opts -m`, `-X:` con `:exec-fn` qualificato) | `units` (`clojure-project`), `command_files` (`clojure -Srepro -M:<alias>` / `-X:<alias>`) |
| **7 · Box comandi** | Host (v4 / v6 / `runnable`) | Fornisce i comandi Clojure associati al modulo proprietario di `deps.edn` (anche quando convive con `pom.xml`) | Nodi `NODES` / `CALL:` e nomi in `runnable` |

## Comandi eseguiti da Daodan

- **Step 4 — Lettura modello EDN** (offline, `phase="execute"`, `UNPACK_JDK` + `JAVA_PROXY`, `{:root nil :user nil}`):
  ```sh
  java -cp /daodan/state/tools/clojure/libexec/clojure-tools-1.12.8.1686.jar \
    clojure.main -e '<MODEL che chiama clojure.tools.deps.edn/create-edn-maps>'
  ```
- **Invocazioni emesse nei nodi** (isolate da config esterne con `-Srepro`):
  ```sh
  clojure -Srepro -M:<alias>
  clojure -Srepro -X:<alias>
  ```

## File nel codice di Daodan

- [`daodan/core/premap/clojure.py`](../../daodan/core/premap/clojure.py): pin `1.12.8.1686`, script EDN `MODEL`, sorgente `model` (`COMMAND_NODES = True`).
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["clojure"]` (installa JDK 17 + `clojure-tools` in `/daodan/state/tools/clojure`).
- [`daodan/core/boxes/commands.py`](../../daodan/core/boxes/commands.py), [`module_commands.py`](../../daodan/core/boxes/module_commands.py), [`runnable.py`](../../daodan/core/boxes/runnable.py): consumo dei nodi `clojure` e proprietà su `deps.edn`.

## Limiti, sicurezza e gap noti

1. **Isolamento config**: usa `{:root nil :user nil}` in lettura e `-Srepro` nelle invocazioni emesse per non dipendere da config di sistema/utente; valida rigidamente intestazione e token in uscita.
2. **Alias esclusi**: i task `-T`, le composizioni multi-alias, gli alias che richiedono argomenti obbligatori e gli alias di sola classpath restano fuori; `line: None` e `runs: []`.
3. **Nessun lettore statico, Step 6 o Step 7**: Clojure non ha analizzatore SCIP (`no_analyzer`), nessun `preparation.RESTORES` e nessun observer/runner in Step 7.
4. **Riconoscimento stack**: lo `stack-analyser` fissato non emette ancora l'ID `clojure` sui repository misurati.

## Test e prove su Modal

- Test: [`tests/test_clojure_aliases.py`](../../tests/test_clojure_aliases.py).
- Prove reali ([REPORT.md §3](../../benchmarks/tool-coverage/REPORT.md#3-jvm-e-net)): `cognitect-labs/test-runner` (`-M:test`: 4 test / 11 asserzioni), `clojure/tools.namespace` (`-X:test`: 26 test / 62 asserzioni), `clojure/tools.deps` (esclude `:test` solo classpath).
