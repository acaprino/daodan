# sbt

Build tool standard per Scala e progetti JVM (`build.sbt` + `project/build.properties`): Daodan legge `build.sbt` staticamente, interroga il launcher `sbt` nel container in Step 4 per sottoprogetti, dipendenze, nodi comando e facet `builds`/`tests`, ed esegue in Step 7 build/avvio e test osservati sotto l'agente JVM in modalità offline dopo il restore in `prepare`.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **4/5 — Lettura + Modello + Comandi box + Restore + Step 7 (build/avvio e test osservati); manca l'indice Step 6** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ✅ · Restore ✅ · Indice S6 — (`scip-java >= 0.13`: Scala/sbt rimossi) · Runtime/Test S7 ✅ (runner `sbt` per build/avvio; test osservati sotto agente JVM) |
| **Sito ufficiale** | [scala-sbt.org](https://www.scala-sbt.org/) |
| **Versione fissata** | Launcher `sbt` `1.13.1` (SHA-256) + Temurin JDK `17.0.21+9` (il launcher carica la `sbt.version` del progetto) |
| **File trigger** | `build.sbt`, `project/build.properties` (riconosciuto da Step 3 come `sbt`, ma `premap/sbt.py` non è filtrato in `build-tools.json` e gira sempre) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `sbt` nello stack | Metadati stack |
| **4 · `find_modules`** | Host (`build_units`, `renovate`) + Container (`sbt`) | Compila e carica la build definition per ricavare sottoprogetti (inclusi `extraProjects`), dipendenze `ResolvedClasspathDependency` e task standard (`compile`, `test`, `run`) | `units` (`sbt-project`), `workspace` (`tool: "sbt"`), `command_files`, `builds`, `tests` (`runner: "sbt"`), `toolchains` (`scala`, `sbt`), `packages` (`maven`) |
| **6 · `link_calls`** | Container (`indexers/jvm.py`) | Scala non ha analizzatore (`no_analyzer`) e `scip-java >= 0.13` ha rimosso Scala/sbt; per Java/Kotlin sotto `sbt-project` emette gap esplicito (`unavailable`) | Gap esplicito con causa |
| **7 · `run_and_observe`** | Container (`dynamic/jvm.py`, `dynamic/runner.py`) + Host (box) | Prepara dipendenze e classi in `prepare` (`update Test/compile` o `update compile`), poi esegue offline `sbt` in `execute`: nei test con `-javaagent` e parsing del riepilogo sbt (`Passed: Total ...`), negli avvii/build tramite famiglia `sbt` (`SBT_ENV` con `-Duser.home=$HOME`) | Siti di chiamata e conteggi test osservati; build/avvio con porta osservata |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa** (`phase="prepare"`, `SBT_OPTS=-Xmx1g JAVA_OPTS=-Xmx1g`, 3 GB RAM, `UNPACK_JDK` + `JAVA_PROXY`):
  ```sh
  sbt -batch -no-colors -Dsbt.server.forcestart=false -Dsbt.supershell=false projects > /tmp/sbt-projects.txt
  # per ogni progetto estratto:
  sbt -batch -no-colors -Dsbt.server.forcestart=false -Dsbt.supershell=false "show <id>/thisProject" ...
  ```
- **Step 7 — Test osservati** (`dynamic/jvm.py`: `prepare` online + `execute` offline con `-javaagent`):
  ```sh
  # prepare
  sbt -batch -no-colors -Dsbt.server.forcestart=false -Dsbt.supershell=false update Test/compile
  # execute (offline, JAVA_TOOL_OPTIONS con -javaagent)
  sbt -batch -no-colors -Dsbt.server.forcestart=false -Dsbt.supershell=false test
  ```
- **Step 7 — Runner build/avvio** (`dynamic/runner.py`, `family == "sbt"`):
  ```sh
  # prepare: sbt -batch -no-colors -Dsbt.server.forcestart=false -Dsbt.supershell=false update compile
  # execute (offline, sbt.ENV con -Duser.home=$HOME): sbt ... <task>
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_sbt`) e [`daodan/core/premap/sbt.py`](../../daodan/core/premap/sbt.py): lettura statica di `build.sbt`, sorgente `model` `sbt@1.13.1` (`COMMAND_NODES = True`, `MODEL_FACETS`), `command_files`/`builds`/`tests`.
- [`daodan/core/premap/renovate.py`](../../daodan/core/premap/renovate.py): estrae dipendenze (`maven`) e toolchain `scala`/`sbt`.
- [`daodan/core/preparation/sbt.py`](../../daodan/core/preparation/sbt.py) (pin `VERSION = "1.13.1"`, `UNPACK`, `NEED`, `ENV`, il restore) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["sbt"]` (3 GB RAM, host `repo.scala-sbt.org`, `scala.jfrog.io`).
- [`daodan/core/test_runners.py`](../../daodan/core/test_runners.py), [`daodan/core/dynamic/jvm.py`](../../daodan/core/dynamic/jvm.py) e [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py): `SBT_RUNNER`, esecuzione due-fasi dei test sotto agente JVM, famiglia `sbt` in `runner.py`.
- [`daodan/core/indexers/jvm.py`](../../daodan/core/indexers/jvm.py): tiene `sbt-project` in `OTHER_BUILDS` per il gap esplicito di Step 6.

## Limiti, sicurezza e gap noti

1. **Nessun indice Step 6 (limite esterno)**: `scip-java >= 0.13` ha rimosso il supporto per Scala e sbt, e Daodan non include un indicizzatore semantico per `.scala` (gap `no_analyzer` / `unavailable`).
2. **Approvazione egress richiesta**: `scala.jfrog.io` non è tra i registry canonici, quindi `egress.preflight` chiede approvazione utente prima di avviare `sbt`.
3. **Solo nel container**: sbt compila ed esegue codice Scala della build definition (`EXECUTES["sbt-project"]`).
4. **Test senza dichiarazione**: un `sbt-project` privo di voci `tests` nel pre-map resta `no_tests` (stessa guardia di Ant).

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_sbt.py`](../../tests/test_codebase_map_premap_sbt.py), [`tests/test_codebase_map_dynamic_jvm.py`](../../tests/test_codebase_map_dynamic_jvm.py), [`tests/test_real_jvm_build_tools.py`](../../tests/test_real_jvm_build_tools.py).
- Prove reali ([REPORT.md §3](../../benchmarks/tool-coverage/REPORT.md#3-jvm-e-net) · [`lotto4-jvm-systems.json`](../../benchmarks/tool-coverage/results/lotto4-jvm-systems.json)): `scala/scala-java8-compat` — `premap.sbt` emette `builds=1, tests=1, nodes=3`; Step 7 `dynamic/jvm.py` prepara `update Test/compile` ed esegue offline `testOnly scala.compat.java8.FutureConvertersTest` sotto agente JVM (**25 test, 2 JVM, 289 siti di chiamata**, `rc=0`; suite intera precedente 115/116, 1 bloccato dal proxy su `git.io`).
