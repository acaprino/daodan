# Apache Ant

Build tool Java basato su `build.xml`: Daodan esegue l'API ufficiale di Ant nel container (`AntModel.java`) per configurare `<import>`/`<include>` ed estrarre target citabili nei box comandi, legge i target del file con la grammatica `xml` quando il modello manca, e in Step 7 esegue build/avvio di target Ant e i test JUnit del target che li dichiara, sotto l'agente JVM.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **4/5 — Lettura + Modello + Comandi box + Step 7 (build/avvio e test osservati); manca l'indice Step 6** |
| **Capacità** | Lettura ✅ (grammatica `xml`) · Modello container ✅ · Comandi box ✅ · Restore — · Indice S6 — (scip-java: Ant ❌) · Runtime/Test S7 ✅ (runner `ant` per build/avvio; test `<junit>`/`<junitlauncher>` sotto l'agente JVM) |
| **Sito ufficiale** | [ant.apache.org](https://ant.apache.org/) |
| **Versione fissata** | Apache Ant `1.10.18` (SHA-256) + Temurin JDK `17.0.21+9` |
| **File trigger** | `build.xml` (`file-formats.json` `manifests`; sempre attivo, non ancora emesso dallo `stack-analyser` fissato) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **4 · `find_modules`** | Container (`execute`) | `ProjectHelper.configureProject` risolve `<import>`, `<include>`, dipendenze, file/riga esatti e nomi dei task propri di ogni target senza eseguirli | `units` (`ant-project`), `command_files` (`ant <target>`), `tests` (il primo target, nell'ordine di Ant, con `junit` o `junitlauncher`) |
| **4 · box (fallback)** | Host (`command_nodes._ant`) | Senza modello (o modello parziale) legge `<target>` ed `<extension-point>` del file con la grammatica tree-sitter `xml`: riga, `depends`, task come righe del corpo; `<import>`/`<include>` restano gap | Nodi `static` dei box |
| **7 · `run_and_observe`** | Container (`dynamic/runner.py`, `dynamic/jvm.py`) + Host (box) | I box espongono `ant <target>`; se un avvio/build usa `runner="ant"`, `runner.py` prepara Ant e lo esegue. Il target di test gira come scritto (`dynamic.scripted`): la preparazione scompatta Ant e compila l'agente, l'esecuzione lancia `ant <target>` offline con l'agente in `JAVA_TOOL_OPTIONS`, che i fork di `<junit>` ereditano | Build/avvio con porta osservata; siti di chiamata dei test, conteggi dai report `TEST-*.xml` |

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
- **Step 7 — test** (esecuzione, offline):
  ```sh
  JAVA_TOOL_OPTIONS="... -javaagent:/daodan/state/in/dynamic-jvm/agent.jar=out=$OUT/calls,root=$WORK" \
    timeout -k 30 3600 ant <target con junit>
  ```

## File nel codice di Daodan

- [`daodan/core/premap/ant.py`](../../daodan/core/premap/ant.py) e [`AntModel.java`](../../daodan/core/premap/AntModel.java): sorgente `model` (`COMMAND_NODES = True`) ed estrattore XML dei target Ant.
- [`daodan/core/preparation/`](../../daodan/core/preparation/) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): pin `ANT_VERSION = "1.10.18"`, `NEEDS["ant"]`, `TOOLS["ant"]`.
- [`daodan/core/premap/command_nodes.py`](../../daodan/core/premap/command_nodes.py) (`_ant`) e [`daodan/core/languages/_treesitter.py`](../../daodan/core/languages/_treesitter.py) (grammatica `xml`): lettore statico di fallback.
- [`daodan/core/dynamic/jvm.py`](../../daodan/core/dynamic/jvm.py): build Ant (`ant-project`) e tool `ant` nell'osservatore JVM.
- [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py) e [`daodan/core/module_derive.py`](../../daodan/core/module_derive.py): `family == "ant"` e mapping `ant-project`.
- [`daodan/core/delegated_tasks/module_commands.py`](../../daodan/core/delegated_tasks/module_commands.py), [`commands.py`](../../daodan/core/delegated_tasks/commands.py), [`runnable.py`](../../daodan/core/delegated_tasks/runnable.py): consumo dei nodi `ant`.

## Limiti, sicurezza e gap noti

1. **Solo nel container**: `configureProject` esegue i task di top-level del `build.xml` (`AntModel.java` ridireziona `System.out` su `stderr` e chiude `stdin`); target fuori dallo snapshot vengono scartati (`command_origin_missing`).
2. **Nessun indice Step 6**: la tabella ufficiale di scip-java (`docs/getting-started.md`, «Supported build tools») dà Ant ❌ per Java e Kotlin (issue scip-code/scip-java#305); la configurazione manuale chiede `-Xplugin:scip` nelle opzioni di ogni `<javac>`, che Ant non riceve da fuori senza toccare il `build.xml`. Non provato su Modal.
3. **Test Step 7**: un solo target per cartella (il primo, nell'ordine di Ant, che esegue `junit` o `junitlauncher` tra i suoi task diretti: un `<junit>` dentro `<sequential>`, `<parallel>`, una `<macrodef>` o raggiunto con `<antcall>` non è visto, e il gap `no_tests` lo dice); un passo CI `ant <target>` è anch'esso un comando di test (`test_runners.ANT_RUNNER`) e, per precedenza, quello che gira; l'esecuzione è offline e la preparazione non compila, quindi un build che scarica librerie (Ivy, `<get>`) non le trova, un target di test che non dipende dalla compilazione (es. `junit.nodeps` di jdom) fallisce, e un `<junit newenvironment="true">` esclude l'agente (gap `not_observed`). Nessun restore Ivy. I sorgenti devono compilare sul JDK dell'immagine (17): dumbster (`javax.activation`) e jdom (`source="1.5"`) no.
4. **Lettore statico**: solo `build.xml`, solo il file stesso; i target con prefisso `-` (non CLI) sono esclusi; gli attributi con `${…}` restano aperti (`open`).
5. **Riconoscimento stack**: la regola Ant in Stack Analyser attende il prossimo aggiornamento del pin.

## Test e prove su Modal

- Test: [`tests/test_ant_command_nodes.py`](../../tests/test_ant_command_nodes.py), [`tests/test_codebase_map_dynamic_jvm.py`](../../tests/test_codebase_map_dynamic_jvm.py), [`tests/test_real_jvm_build_tools.py`](../../tests/test_real_jvm_build_tools.py).
- Prove reali ([REPORT.md §3](../../benchmarks/tool-coverage/REPORT.md#3-jvm-e-net) · [README.md](../../benchmarks/tool-coverage/README.md#risultato-di-inventario)): `apache/ant` (`ant@1.10.18` trova `jars` e costruisce `ant.jar`, fixture XML invalide conservano l'errore del parser) + prova build+avvio con porta pronta.
- Prova test ([`ant-junit.json`](../../benchmarks/tool-coverage/results/ant-junit.json)): `norkator/cryptography@d5dd097` — il modello sceglie `Cryptography` (`<junit fork="yes">`), `ant Cryptography` sotto l'agente: 117 test JUnit (3 errori del progetto) in 39 JVM, 1982 siti di chiamata collocati.
