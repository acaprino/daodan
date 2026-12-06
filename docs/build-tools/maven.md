# Apache Maven

Build tool e gestore di dipendenze JVM basato su `pom.xml` e reactor multi-modulo: in Daodan è coperto **end-to-end**, dal POM effettivo (`help:effective-pom`) all'indicizzazione SCIP Java/Kotlin, fino ai test offline sotto agente Java ASM e agli avvii Spring Boot / `exec:java`.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ⚠️ (`FOUND` starts) · Restore ✅ · Indice S6 ✅ (Java/Kotlin) · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [maven.apache.org](https://maven.apache.org/) · [effective-pom](https://maven.apache.org/plugins/maven-help-plugin/effective-pom-mojo.html) |
| **Versione fissata** | Maven `3.10.0` + Temurin JDK `17.0.21+9` (`maven-help-plugin:3.5.1`, `maven-dependency-plugin:3.8.1`); Step 6/7 rispettano `.mvn/wrapper/maven-wrapper.properties` |
| **File trigger** | `pom.xml`, `.mvn/wrapper/maven-wrapper.properties`, `mvnw` (filtrato da Step 3 `build-tools.json`: `"maven": ["maven"]`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `maven` e abilita la sorgente pre-mappa `maven` | Instradamento Step 4 |
| **4 · `find_modules`** | Host (`build_units`, `jvm_files`) + Container (`maven`) | Calcola il POM effettivo per ogni reactor (ereditarietà parent, profili di default, plugin, esclusioni compilatore, registry, `starts`) | `units` (`maven-module`), `workspace`, `packages`, `toolchains`, `starts` |
| **6 · `link_calls`** | Container (`indexers/java.py`, `kotlin.py`) | Ripristina le dipendenze, compila con `scip-java 0.14.2` (fallback `PlainJavac.java`) / `kotlin_analysis` e legge bytecode (`javap`) / `KotlinAsk` | `index.scip`, `index-forward.scip`, `javap.json`, `kotlin-answers.jsonl` |
| **7 · `run_and_observe`** | Container (`dynamic/jvm.py`, `runner.py`) | Compila ed esegue `mvn test` offline sotto `-javaagent` ASM `9.11.1`; avvia `spring-boot:run` o `exec:java` | `calls/*.jsonl` → archi runtime (`dynamic-record-jvm`), avvii live |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa POM effettivo** (`phase="prepare"`, `MAVEN_OPTS=-Xmx512m`, `JAVA_PROXY`):
  ```sh
  mvn -B -ntp -q org.apache.maven.plugins:maven-help-plugin:3.5.1:effective-pom -Dverbose -Doutput="$o" >&2 && cat "$o"
  ```
- **Restore / Prepare**:
  ```sh
  mvn -B -q org.apache.maven.plugins:maven-dependency-plugin:3.8.1:go-offline
  ```
- **Step 6 — Indicizzazione Java e Kotlin**:
  ```sh
  "$SCIP_JAVA" index --output "$OUT/index.scip" --build-tool=maven --targetroot "$WORK/.daodan-scip-targetroot"
  mvn -q --batch-mode dependency:build-classpath -Dmdep.outputFile=target/daodan-classpath.txt -Dmdep.includeScope=test
  "$SCIP_JAVA" aggregate --no-emit-inverse-relationships --output "$OUT/index-forward.scip" "$TARGETROOT"
  ```
- **Step 7 — Test osservati (con pre-fetch provider Surefire) e avvio**:
  ```sh
  mvn -B test-compile
  mvn -B -fae -Dmaven.test.failure.ignore=true test -DforkCount=1 -Djvm=/tmp/daodan-no-jvm/bin/java
  mvn -B -o -fae -Dmaven.test.failure.ignore=true test   # con JAVA_TOOL_OPTIONS="... -javaagent:...agent.jar=..."
  mvn [-f <reactor>] -pl <groupId:artifactId> spring-boot:run   # oppure: compile exec:java
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_pom`), [`premap/jvm_files.py`](../../daodan/core/premap/jvm_files.py) e [`premap/maven.py`](../../daodan/core/premap/maven.py): lettura statica + modello `effective-pom`.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `RESTORES["maven"]`, `JAVA_PROXY`, `TOOLS["maven"]`.
- [`daodan/core/indexers/jvm.py`](../../daodan/core/indexers/jvm.py), [`java.py`](../../daodan/core/indexers/java.py), [`kotlin.py`](../../daodan/core/indexers/kotlin.py): wrapper sicuro `mvnw`, `scip-java`, `PlainJavac.java`, Kotlin classpath + `KotlinAsk`.
- [`daodan/core/dynamic/jvm.py`](../../daodan/core/dynamic/jvm.py), [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py), [`dynamic/app.py`](../../daodan/core/dynamic/app.py): osservatore ASM e runner `family="maven"`.

## Limiti, sicurezza e gap noti

1. **Wrapper sicuro**: `maven-wrapper.properties` accetta solo URL Maven Central (verificati SHA-256/SHA-1) e `mvnw` viene sostituito con uno shim; Step 6/7 limitano la rete agli host `READ_ONLY` + repo approvati.
2. **Profili e targetroot**: `effective-pom` valuta solo i profili attivi di default; `.daodan-scip-targetroot` evita che `mvn clean` cancelli l'indice.
3. **JDK >= 17 per `scip-java`**: progetti con bytecode più vecchio o Error Prone ripiegano su `PlainJavac.java` (`build_edited`); le chiamate Java↔Kotlin restano `not-joined`.
4. **Nessun `command_files`**: Maven emette `starts` (senza porta) e CI `tests`, non nodi di comando liberi; Surefire che filtra `JAVA_TOOL_OPTIONS` dà `not_observed`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_maven.py`](../../tests/test_codebase_map_premap_maven.py), [`tests/test_codebase_map_indexers_jvm.py`](../../tests/test_codebase_map_indexers_jvm.py), [`tests/test_codebase_map_dynamic_jvm.py`](../../tests/test_codebase_map_dynamic_jvm.py), [`tests/test_real_jvm_build_tools.py`](../../tests/test_real_jvm_build_tools.py).
- Prova reale ([REPORT.md §3](../../benchmarks/tool-coverage/REPORT.md#3-jvm-e-net)): `apache/commons-csv` — POM effettivo e `mvn test` con locale UTF-8: **923 casi passati, 11 saltati, 0 falliti**.
