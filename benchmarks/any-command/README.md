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
| `product` | il codice di Daodan: il `plan` dell'osservatore su un record con la voce `tests` della persona per lo script (`dynamic.scripted`), quella corsa sola |
| Altre varianti | le vie che il prodotto non prende: l'esecuzione dell'osservatore con la riga che avvia il runner sostituita dallo script (`driver.VARIANTS`) |
| Fixture | `fixtures/<caso>`: un progetto con tre test (uno in C) e `scripts/check.sh` scritto nel modo del progetto (`python -m pytest -q`, `node --test`, `go test ./...`, `cargo test`, `cmake` e `ctest`, `mvn -B test`, `gradle test`, `dotnet test`) |
| Righe | i siti dell'osservazione con i loro destinatari, confrontati uno per uno (`modal_any_command.judged`) |
| Comando | `modal run benchmarks/any-command/modal_any_command.py --cases <caso>`, un caso per corsa; risultato in `results/<caso>.json` |

## Regola di decisione (scritta prima della corsa)

**[deciso dal proprietario, 28 novembre 2026]** Si collega un linguaggio solo se dà le stesse righe; dove no, resta la lacuna
`runner_not_observed` con la causa.

## Risultati misurati

29 novembre 2026. Prima del codice, su `fe12a47d`, ogni via con la sostituzione di una riga: gli stessi esiti della tabella, che è
della corsa col codice del prodotto, su `d6cad9f9`. In ogni variante i test girano e passano; cambiano solo le righe.

| Caso | Come entra il registratore | Righe, diretto e script | Stesse righe | Minuti, diretto e script | Corsa |
|---|---|---|---|---|---|
| Python, `product` | `PYTHONPATH` con `sitecustomize.py`, e l'ambiente ripristinato per primo sul `PATH` | 10, 10 | sì | 0,14, 0,07 | `ap-JINy3fGw7otj3yyE1bUQZk` |
| JavaScript, `product` | `NODE_OPTIONS` | 16, 16 | sì | 0,19, 0,08 | `ap-BNi5dDaEzmQUsMXUQpIIjt` |
| Go, `product` | i sorgenti della copia già riscritti | 7, 7 | sì | 0,28, 0,14 | `ap-bbRmsIDRm9SioY5s4YGUdg` |
| Rust, `product` | `CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUNNER`, la variabile che l'osservatore esporta già | 7, 7 | sì | 0,38, 0,17 | `ap-2XURQj1viDHdBAkHyRCLkw` |
| Rust | `valgrind --trace-children=yes` sullo script | 7, 0 | no | 0,38, 0,17 | stessa |
| C e C++, `product` | `CMAKE_CROSSCOMPILING_EMULATOR`, la variabile di CMake, letta da una cartella di build nuova | 4, 4 | sì | 0,26, 0,06 | `ap-MyVeM37gl0fGDtA8PnunZU` |
| C e C++ | `valgrind --trace-children=yes` sullo script | 4, 0 | no | 0,26, 0,06 | stessa |
| Maven, `product` | `JAVA_TOOL_OPTIONS` | 11, 11 | sì | 0,71, 0,28 | `ap-8Xmw7vX9O2HtYK2dzlaYQX` |
| Gradle, `product` | `JAVA_TOOL_OPTIONS` | 11, 11 | sì | 0,53, 0,34 | `ap-d0rAwPVp3ouGCArnzsquEg` |
| .NET | `DOTNET_STARTUP_HOOKS`, lo script fa `dotnet test` | 13, 0 | no | 0,69, 0,27 | `ap-Xkr1bPqvjprHsyMgJPOZDK` |
| .NET | lo stesso, lo script fa `dotnet test --no-build` | 13, 13 | sì | 0,69, 0,25 | stessa |

- .NET: un `dotnet test` senza opzioni ricompila e disfa la riscrittura degli assembly: tre test passati, nessun processo registrato
  (`not_observed`). Con `--no-build` le righe tornano tutte, quindi la causa è la ricompilazione; ma Daodan non legge lo script e non
  sa se la fa.
- `valgrind --trace-children=yes` sullo script: un solo processo lascia il suo profilo, la shell, e nessuna chiamata è del
  progetto («made outside the project», 673 in Rust e 676 in C). Le opzioni dell'osservatore (`callgrind.OPTIONS`) escludono i
  programmi di sistema e quelli di Daodan (`--trace-children-skip`): `cargo`, `cmake` e `ctest` girano fuori da Valgrind, e con
  loro i test che avviano (letto dalle opzioni). Le altre due vie di Rust e C passano perché lo strumento di build mette lui
  Valgrind davanti al test.
- La preparazione dello script è quella dell'osservatore: i minuti dello script sono minori perché la copia e l'immagine ci
  sono già dalla corsa diretta.

## Esito della regola

Passano Python, JavaScript, Go, Rust, C e C++, Java e Kotlin (Maven e Gradle): `dynamic.scripted`. .NET no, per lo script che
ricompila: resta `runner_not_observed`.

## Non misurato

- Uno script che svuota l'ambiente, cambia utente o lancia un altro container: ne esce senza righe, come un processo che
  svuota l'ambiente con il comando diretto.
- Uno script in C o C++ che riusa una cartella di build già configurata (CMake legge la variabile solo alla prima
  configurazione), o che usa un CMake precedente al 3.28 (la variabile d'ambiente non c'è).
- Uno script alla radice di un workspace virtuale, o in una cartella dentro un build Gradle o Maven: non è la cartella di
  un'unità dell'osservatore, quindi `runner_not_observed`.
- Uno script con un `PATH` proprio per Python, o un progetto Python che non dichiara il suo runner: la corsa dello script non porta
  pytest (quella diretta sì, `runner_brought`). La fixture ha `requirements.txt` con pytest dalla seconda misura.
- Una cartella che è un'unità di due linguaggi: lo script gira una volta per osservatore.
- Il codice di ritorno 126: lo script senza il bit di esecuzione. Il prodotto lo prende dal disco su POSIX e da Git su
  Windows; il driver lo dà alla fixture, che un client su Windows carica senza.
