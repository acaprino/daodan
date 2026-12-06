# sbt

Build tool standard per Scala e progetti JVM (`build.sbt` + `project/build.properties`): Daodan legge `build.sbt` staticamente e interroga il launcher `sbt` nel container in Step 4 per ottenere sottoprogetti reali e archi di dipendenza tra moduli.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **2/5 — Modello nativo nel container** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box — · Restore — · Indice S6 — · Runtime/Test S7 — |
| **Sito ufficiale** | [scala-sbt.org](https://www.scala-sbt.org/) |
| **Versione fissata** | Launcher `sbt` `1.13.1` (SHA-256) + Temurin JDK `17.0.21+9` (il launcher carica la `sbt.version` del progetto) |
| **File trigger** | `build.sbt`, `project/build.properties` (riconosciuto da Step 3 come `sbt`, ma `premap/sbt.py` non è filtrato in `build-tools.json` e gira sempre) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `sbt` nello stack | Metadati stack |
| **4 · `find_modules`** | Host (`build_units`, `renovate`) + Container (`sbt`) | Compila e carica la build definition per ricavare tutti i sottoprogetti (inclusi `extraProjects`) e le dipendenze `ResolvedClasspathDependency` | `units` (`sbt-project`), `workspace` (`tool: "sbt"`), `toolchains` (`scala`, `sbt`), `packages` (`maven`) |
| **6 · `link_calls` / 7 · `run_and_observe`** | Container (`indexers/jvm.py`, `dynamic/jvm.py`) | Scala non ha analizzatore (`no_analyzer`); per Java/Kotlin sotto `sbt-project` emette lacune esplicite (`unavailable` / `no_tests`) | Gap espliciti con causa |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa** (`phase="prepare"`, `SBT_OPTS=-Xmx1g JAVA_OPTS=-Xmx1g`, 3 GB RAM, `UNPACK_JDK` + `JAVA_PROXY`):
  ```sh
  sbt -batch -no-colors -Dsbt.server.forcestart=false -Dsbt.supershell=false projects > /tmp/sbt-projects.txt
  # per ogni progetto estratto:
  sbt -batch -no-colors -Dsbt.server.forcestart=false -Dsbt.supershell=false "show <id>/thisProject" ...
  ```
- **Step 6 / Step 7**: nessun comando nella pipeline di produzione.

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_sbt`) e [`daodan/core/premap/sbt.py`](../../daodan/core/premap/sbt.py): lettura statica di `build.sbt` e sorgente `model` `sbt@1.13.1`.
- [`daodan/core/premap/renovate.py`](../../daodan/core/premap/renovate.py): estrae dipendenze (`maven`) e toolchain `scala`/`sbt`.
- [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `TOOLS["sbt"]` (3 GB RAM, host `repo.scala-sbt.org`, `scala.jfrog.io`).
- [`daodan/core/indexers/jvm.py`](../../daodan/core/indexers/jvm.py) e [`daodan/core/dynamic/jvm.py`](../../daodan/core/dynamic/jvm.py): elencano `sbt-project` in `OTHER_BUILDS` per gap espliciti.

## Limiti, sicurezza e gap noti

1. **Approvazione egress richiesta**: `scala.jfrog.io` non è tra i registry canonici, quindi `egress.preflight` chiede approvazione utente prima di avviare `sbt`.
2. **Solo nel container**: sbt compila ed esegue codice Scala della build definition (`EXECUTES["sbt-project"]`).
3. **Nessun `command_files`, `starts`, `tests` né Step 6/7**: non esiste `RESTORES["sbt"]`, `NEEDS["sbt"]`, retry JDK o indicizzatore/observer dedicato.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_sbt.py`](../../tests/test_codebase_map_premap_sbt.py), [`tests/test_real_jvm_build_tools.py`](../../tests/test_real_jvm_build_tools.py).
- Prova reale ([REPORT.md §3](../../benchmarks/tool-coverage/REPORT.md#3-jvm-e-net)): `scala/scala-java8-compat` — modello nativo `sbt@1.13.1` + 25 test mirati verdi (suite intera 115/116; 1 bloccato dal proxy su `git.io`).
