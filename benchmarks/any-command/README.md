# Un comando di test qualsiasi sotto il registratore

Il registratore di ogni osservatore di `daodan/core/dynamic/` entra dall'ambiente del comando e segue i processi che il
comando avvia: uno script che lancia i test (`./scripts/check.sh`) dà le stesse righe del comando diretto? Passo `T3.B.28` di
`docs/plans/refactoring.md`; ne dipende il codice dello stesso passo. Daodan non apre lo script e non lo interpreta.

## Parametri

| Parametro | Valore |
|---|---|
| Motore | Docker 29.10.0 in una VM Sandbox di Modal (4 CPU, 16 GiB), una per caso, come `benchmarks/project-model/modal_engine.py` |
| Corsa | `OBSERVERS[caso].observe` del prodotto, attraverso `container.run_in_container`: preparazione ed esecuzione dietro il proxy; un host chiesto ha la risposta «solo questa volta», al massimo `ROUNDS` (3) volte |
| `direct` | il comando dell'osservatore, com'è oggi |
| Variante | la stessa esecuzione con la riga che avvia il runner sostituita da `./scripts/check.sh` (`driver.VARIANTS`); preparazione e ambiente restano quelli dell'osservatore |
| Fixture | `fixtures/<caso>`: un progetto con tre test (uno in C) e `scripts/check.sh` scritto nel modo del progetto (`python -m pytest -q`, `node --test`, `go test ./...`, `cargo test`, `cmake` e `ctest`, `mvn -B test`, `gradle test`, `dotnet test`) |
| Righe | i siti dell'osservazione con i loro destinatari, confrontati uno per uno (`modal_any_command.judged`) |
| Comando | `modal run benchmarks/any-command/modal_any_command.py --cases <caso>`, un caso per corsa; risultato in `results/<caso>.json` |

## Regola di decisione (scritta prima della corsa)

**[deciso dal proprietario, 28 novembre 2026]** Si collega un linguaggio solo se dà le stesse righe; dove no, resta la lacuna
`runner_not_observed` con la causa.

## Risultati misurati

29 novembre 2026, su `fe12a47d`. Stati e test uguali in ogni variante (i test girano e passano); cambiano solo le righe.

| Caso | Come entra il registratore | Righe, diretto e script | Stesse righe | Minuti, diretto e script | Corsa |
|---|---|---|---|---|---|
| Python | `PYTHONPATH` con `sitecustomize.py`, e l'ambiente ripristinato per primo sul `PATH` | 10, 10 | sì | 0,10, 0,06 | `ap-lyAVC3qIMindAkLvDcdtdE` |
| JavaScript | `NODE_OPTIONS` | 16, 16 | sì | 0,24, 0,09 | `ap-0JKszIDabSX36sKOxPqGuo` |
| Go | i sorgenti della copia già riscritti | 7, 7 | sì | 0,27, 0,14 | `ap-vROKdt32H92Y2UV7MxceQU` |
| Rust | `CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUNNER`, la variabile che l'osservatore esporta già | 7, 7 | sì | 0,32, 0,17 | `ap-EI2oEM3OXZ0dJCVC9zE2nu` |
| Rust | `valgrind --trace-children=yes` sullo script | 7, 0 | no | 0,32, 0,16 | stessa |
| C, C++ | `CMAKE_CROSSCOMPILING_EMULATOR`, la variabile di CMake, letta da una cartella di build nuova | 4, 4 | sì | 0,43, 0,07 | `ap-cJF1iWhJPgrrYSCNGRvhKB` |
| C, C++ | `valgrind --trace-children=yes` sullo script | 4, 0 | no | 0,43, 0,07 | stessa |
| Maven | `JAVA_TOOL_OPTIONS` | 11, 11 | sì | 0,71, 0,26 | `ap-B9BCJ8pkR6y8w9YUOfJLPf` |
| Gradle | `JAVA_TOOL_OPTIONS` | 11, 11 | sì | 0,55, 0,29 | `ap-qnGGXHcqm6y93RiuLy1Kbs` |
| .NET | `DOTNET_STARTUP_HOOKS` | 13, 0 | no | 0,68, 0,26 | `ap-b2KI7xSYt46ywMNqqqnfF8` |

- .NET: lo script fa `dotnet test`, che ricompila e disfa la riscrittura degli assembly (l'osservatore esegue con `--no-build`
  per questo); tre test passati, nessun processo registrato (`not_observed`).
- `valgrind --trace-children=yes` sullo script: un solo processo lascia il suo profilo, la shell, e nessuna chiamata è del
  progetto («made outside the project», 673 in Rust e 676 in C). Le opzioni dell'osservatore (`callgrind.OPTIONS`) escludono i
  programmi di sistema e quelli di Daodan (`--trace-children-skip`): `cargo`, `cmake` e `ctest` girano fuori da Valgrind, e con
  loro i test che avviano (letto dalle opzioni). Le altre due vie di Rust e C passano perché lo strumento di build mette lui
  Valgrind davanti al test.
- La preparazione dello script è quella dell'osservatore: i minuti dello script sono minori perché la copia e l'immagine ci
  sono già dalla corsa diretta.

## Esito della regola

Passano Python, JavaScript, Go, Rust, C e C++, Java e Kotlin (Maven e Gradle). .NET no: resta `runner_not_observed` con la
causa qui sopra.

## Non misurato

- Uno script che svuota l'ambiente, cambia utente o lancia un altro container: ne esce senza righe, come un processo che
  svuota l'ambiente con il comando diretto.
- Uno script in C o C++ che riusa una cartella di build già configurata: CMake legge la variabile solo alla prima
  configurazione.
- Uno script con un `PATH` proprio per Python.
- Il codice di ritorno 126: lo script senza il bit di esecuzione. Il prodotto lo prende dal disco su POSIX e da Git su
  Windows; il driver lo dà alla fixture, che un client su Windows carica senza.
