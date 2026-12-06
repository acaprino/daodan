# Apache Ant

Build tool Java basato su `build.xml`: Daodan esegue l'API ufficiale di Ant nel container (`AntModel.java`) per configurare `<import>`/`<include>` ed estrarre target citabili nei box comandi, e supporta build/avvio di target Ant in Step 7.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **4/5 — Modello + Comandi box + Runner build/avvio (Step 7 parziale)** |
| **Capacità** | Lettura — · Modello container ✅ · Comandi box ✅ · Restore — · Indice S6 — · Runtime/Test S7 ⚠️ (runner `ant` per build/avvio, nessun test observer) |
| **Sito ufficiale** | [ant.apache.org](https://ant.apache.org/) |
| **Versione fissata** | Apache Ant `1.10.18` (SHA-256) + Temurin JDK `17.0.21+9` |
| **File trigger** | `build.xml` (`file-formats.json` `manifests`; sempre attivo, non ancora emesso dallo `stack-analyser` fissato) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | `ProjectHelper.configureProject` risolve `<import>`, `<include>`, dipendenze e file/riga esatti di ogni target senza eseguirli | `units` (`ant-project`), `command_files` (`ant <target>`) |
| **7 · `run_and_observe`** | Container (`dynamic/runner.py`) + Host (box) | I box espongono `ant <target>`; se un avvio/build usa `runner="ant"`, `runner.py` prepara Ant e lo esegue | Nodi `NODES` / `CALL:`, build/avvio live con porta osservata |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa con helper Java** (offline, `phase="execute"`, `UNPACK_JDK` + `JAVA_PROXY`):
  ```sh
  java -Dant.home=/daodan/state/tools/ant -Dant.library.dir=/daodan/state/tools/ant/lib \
    --class-path "/daodan/state/tools/ant/lib/*" /daodan/state/in/AntModel.java build.xml
  ```
- **Invocazione emessa nei nodi / Step 7 runner**:
  ```sh
  ant <target_name>
  ```

## File nel codice di Daodan

- [`daodan/core/premap/ant.py`](../../daodan/core/premap/ant.py) e [`AntModel.java`](../../daodan/core/premap/AntModel.java): sorgente `model` (`COMMAND_NODES = True`) ed estrattore XML dei target Ant.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): pin `ANT_VERSION = "1.10.18"`, `NEEDS["ant"]`, `TOOLS["ant"]`.
- [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py) e [`daodan/core/module_derive.py`](../../daodan/core/module_derive.py): `family == "ant"` e mapping `ant-project`.
- [`daodan/core/boxes/module_commands.py`](../../daodan/core/boxes/module_commands.py), [`commands.py`](../../daodan/core/boxes/commands.py), [`runnable.py`](../../daodan/core/boxes/runnable.py): consumo dei nodi `ant`.

## Limiti, sicurezza e gap noti

1. **Solo nel container**: `configureProject` esegue i task di top-level del `build.xml` (`AntModel.java` ridireziona `System.out` su `stderr` e chiude `stdin`); target fuori dallo snapshot vengono scartati (`command_origin_missing`).
2. **Nessun indicizzatore Step 6 né test observer Step 7**: `scip-java` e `dynamic/jvm.py` coprono solo Maven e Gradle; nessun restore Ivy.
3. **Solo `build.xml` e nessun lettore statico**: i target con prefisso `-` (non CLI) sono esclusi; i nodi non portano righe di corpo (`runs: []`).
4. **Riconoscimento stack**: la regola Ant in Stack Analyser attende il prossimo aggiornamento del pin.

## Test e prove su Modal

- Test: [`tests/test_ant_command_nodes.py`](../../tests/test_ant_command_nodes.py), [`tests/test_real_jvm_build_tools.py`](../../tests/test_real_jvm_build_tools.py).
- Prove reali ([REPORT.md §3](../../benchmarks/tool-coverage/REPORT.md#3-jvm-e-net) · [README.md](../../benchmarks/tool-coverage/README.md#risultato-di-inventario)): `apache/ant` (`ant@1.10.18` trova `jars` e costruisce `ant.jar`, fixture XML invalide conservano l'errore del parser) + prova build+avvio con porta pronta.
