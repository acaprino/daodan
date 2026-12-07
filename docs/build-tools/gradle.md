# Gradle

Build tool JVM/Android programmabile (`build.gradle` / `build.gradle.kts`, Groovy o Kotlin DSL): in Daodan è coperto **end-to-end**, dal modello via `--init-script` (`gradle_model.gradle`) all'indicizzazione SCIP Java/Kotlin (con Android SDK), fino a test offline sotto agente Java ASM e avvii `bootRun`/`run`.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ⚠️ (`FOUND` starts) · Restore ✅ · Indice S6 ✅ (Java/Kotlin/Android) · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [gradle.org](https://gradle.org/) · [Understanding Tasks](https://docs.gradle.org/current/userguide/more_about_tasks.html) |
| **Versione fissata** | Gradle `9.9.1` + Temurin JDK `17.0.21+9` + Android `cmdline-tools` `15859902`; Step 6/7 usano `gradle-wrapper.properties` e JDK via `mise` |
| **File trigger** | `settings.gradle[.kts]`, `build.gradle[.kts]`, `gradle-wrapper.properties`, `gradle-daemon-jvm.properties`, `*.versions.toml` (filtrato da Step 3 `build-tools.json`: `"gradle": ["gradle"]`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `gradle` e abilita la sorgente pre-mappa `gradle` | Instradamento Step 4 |
| **4 · `find_modules`** | Host (`build_units`, `jvm_files`) + Container (`gradle`) | Esegue `gradle help --init-script` (`gradle_model.gradle`) per estrarre sottoprogetti, `includeBuild`, `buildSrc`, BOM, toolchain Java/Kotlin/Android, repo e `starts` | `units` (`gradle-project`), `workspace`, `toolchains`, `packages`, `starts` |
| **6 · `link_calls`** | Container (`indexers/java.py`, `kotlin.py`) | Ripristina dipendenze (e Android SDK via `sdkmanager`), compila con `scip-java` + `SCIP_GRADLE`/`ANDROID_GRADLE` e indicizza Java/Kotlin | `index.scip`, `index-forward.scip`, `javap.json`, `kotlin-answers.jsonl` |
| **7 · `run_and_observe`** | Container (`dynamic/jvm.py`, `runner.py`) | Scopre i task di test con `tests.gradle`, li esegue `--offline` sotto `-javaagent` ASM; avvia `:bootRun` / `:run` | `calls/*.jsonl` → archi runtime (`dynamic-record-jvm`), avvii live |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa con init script** (`phase="prepare"`, `GRADLE_OPTS=-Xmx512m LC_ALL=C.UTF-8`, retry JDK via `mise`):
  ```sh
  gradle --no-daemon --console=plain -q --init-script "$i" help
  ```
- **Restore / Prepare** (+ eventuale Android SDK `sdkmanager --licenses` e `sdkmanager 'platforms;android-X'`):
  ```sh
  gradle --no-daemon --console=plain -q dependencies
  ```
- **Step 6 — Indicizzazione Java/Kotlin**:
  ```sh
  "$SCIP_JAVA" index --output "$OUT/index.scip" --build-tool=gradle -- \
    clean scipPrintDependencies scipCompileAll [daodanAndroidCompile] --init-script /tmp/daodan-scip.gradle
  "$SCIP_JAVA" aggregate --no-emit-inverse-relationships --output "$OUT/index-forward.scip" build/scip-targetroot
  ```
- **Step 7 — Scoperta + esecuzione test offline e avvio** (`-Dorg.gradle.daemon=false`):
  ```sh
  DAODAN_TESTS="$OUT/test-tasks.txt" gradle --no-daemon --console=plain --init-script /daodan/state/in/dynamic-jvm/tests.gradle daodanTests
  gradle --no-daemon --offline --continue --console=plain <test-tasks...>   # con -javaagent:...agent.jar
  gradle --no-daemon --console=plain classes && gradle [<path>]:bootRun    # oppure :run
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py), [`premap/jvm_files.py`](../../daodan/core/premap/jvm_files.py), [`premap/gradle.py`](../../daodan/core/premap/gradle.py) e [`gradle_model.gradle`](../../daodan/core/premap/gradle_model.gradle): lettura statica e modello container.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `RESTORES["gradle"]`, `android()`/`sdkmanager`, `TOOLS["gradle"]` (3 GB RAM, retry JDK).
- [`daodan/core/indexers/jvm.py`](../../daodan/core/indexers/jvm.py), [`java.py`](../../daodan/core/indexers/java.py), [`kotlin.py`](../../daodan/core/indexers/kotlin.py): wrapper `gradlew` sicuro, `SCIP_GRADLE`, `ANDROID_GRADLE`, `RAISE_LEVELS`.
- [`daodan/core/dynamic/jvm.py`](../../daodan/core/dynamic/jvm.py), [`tests.gradle`](../../daodan/core/dynamic/jvm_record/tests.gradle), [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py): osservatore ASM e runner `family="gradle"`.

## Limiti, sicurezza e gap noti

1. **Wrapper e toolchain controllati**: `gradle-wrapper.properties` accetta solo `services.gradle.org/distributions/` verificati SHA-256; `org.gradle.java.installations.auto-download=false` e `toolchainUrl` è ignorato (JDK solo via `mise`).
2. **Nessun `command_files`**: `gradle tasks --all` è ancora un'estensione aperta ([benchmarks/tool-coverage/README.md](../../benchmarks/tool-coverage/README.md#fonti-native-ed-estensioni)); Step 4 usa Gradle `9.9.1` (il wrapper entra da Step 6).
3. **Repository custom in `settings.gradle`**: mai aperti automaticamente (`approval_required` / `host_denied`).
4. **Limiti Step 6**: `buildSrc` e `.gradle.kts` non sono indicizzati da `scip-kotlin`; `google-services.json` assente → `build_input_missing`, `.proto` non generati → `ungenerated`.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_premap_versions.py`](../../tests/test_codebase_map_premap_versions.py), [`tests/test_codebase_map_indexers_jvm.py`](../../tests/test_codebase_map_indexers_jvm.py), [`tests/test_codebase_map_dynamic_jvm.py`](../../tests/test_codebase_map_dynamic_jvm.py), [`tests/test_real_jvm_build_tools.py`](../../tests/test_real_jvm_build_tools.py).
- Prova reale ([REPORT.md §3](../../benchmarks/tool-coverage/REPORT.md#3-jvm-e-net)): `gradle/gradle-build-scan-quickstart` — modello nativo `gradle@9.9.1` e `gradle --no-daemon --no-scan --console=plain test` verdi.
