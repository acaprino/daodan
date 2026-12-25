# Avanzamento dichiarato dagli strumenti

[Specifiche](../README.md#proposed) · [Come va un passo lungo](../../architecture/services/container-and-egress.md#how-a-long-step-goes) · [Decisione in vigore](../../adr/2026-12-25-say-how-a-long-step-goes-with-the-figures-of-its-container.md) · [Roadmap](../../roadmap.md#stato-generale-dei-filoni)

**Stato · Proposta del 25 dicembre 2026, da approvare.** Nessun codice scritto.

## In breve

Oggi il passo in corso conta le fonti, gli analizzatori e gli osservatori finiti sul totale, e mostra le **misure del
container**, uguali per ogni strumento: CPU, memoria, byte scaricati e scritti, e da quanto non si muove nulla. Manca il
conteggio **dentro** uno strumento che lavora per minuti.

La proposta lo aggiunge dove è lo strumento stesso a dirlo, in una forma ufficiale e leggibile da un programma. Lo
dichiara l'esperto dello strumento, come fa già con `WORKERS` e `VERSION_RULES`
([`base.py`](../../../daodan/core/preparation/base.py)). Dove lo strumento non lo dice restano le misure del container.

La ricerca nelle documentazioni ufficiali ha dato due risultati che decidono la forma della proposta:

- **Lo scarico delle dipendenze resta senza percentuale.** Nessun gestore delle dipendenze che Daodan avvia documenta,
  mentre scarica, quanto ha fatto sul totale dell'installazione. [pip](https://pip.pypa.io/en/stable/reference/installation-report/)
  e [Conan](https://docs.conan.io/2/reference/commands/graph/build_order.html) sanno dare l'elenco prima, con un comando
  a parte, ma non i fatti. Lì servono le misure del container.
- **Test e compilazioni possono averla.** pytest, Playwright, Gradle, Ninja, Bazel e pochi altri danno i due numeri.

**Esempio.** I test del negozio sono 1.840 e durano sei minuti. Oggi il passo 7 dice che la suite è in corso. Con
questa proposta dice «Test: 612 di 1.840» e la barra avanza. Quando il negozio scarica una libreria da 800 MB con uv,
invece, la pagina resta com'è: «Scaricati 412MB», senza percentuale, perché uv non dice quanto manca.

## Che cosa dichiara un esperto

Una riga per strumento e intervallo di versioni, nel file dell'esperto:

| Campo | Che cosa contiene |
| --- | --- |
| Strumento e versioni | Come in `VERSION_RULES`: la versione letta dallo strumento ufficiale, mai dedotta |
| Unità | Una parola di un elenco chiuso: test, attività, passi, moduli, target |
| Come si accende | La variabile, l'argomento o il file che lo strumento documenta |
| Lettore | Il pezzo che, nel container, traduce ciò che dice lo strumento nella riga di Daodan |

La riga è una sola per tutti: `DAODAN-PROGRESS <numero> <unità> <fatti> <totale>`. Il numero è quello della suite o del
modulo, come nei segni che Daodan scrive già: una fase può eseguire più suite, e ognuna ha il suo conteggio. La legge
`module_runtime.Progress`, che oggi accetta solo i segni di Daodan. L'host e l'interfaccia non conoscono quindi nessuno
strumento che lavora in una fase del container: aggiungerne uno tocca solo il suo esperto.

- **Solo numeri.** Dal container escono tre interi e una parola dell'elenco. Nomi di test, indirizzi e comandi restano
  dentro: molti di questi flussi portano URL, ambiente o output dei test.
- **Numeri controllati.** Il lettore scrive al più una riga al secondo, e sempre l'ultima. L'host scarta una riga con
  altre parole o con più fatti che totale, tiene il valore più recente e aggiorna la pagina al più una volta al secondo.
  Il codice del progetto può scrivere una riga falsa: ottiene al più una barra sbagliata.
- **Nessun tempo residuo.** Le unità non durano tutte uguale, e la pagina non lo promette.

## Quando una riga entra

Servono tutte:

1. **Documentata dal fornitore**, campi compresi, non solo vista nel sorgente. Una barra o una frase scritta per le
   persone non conta.
2. **Di un lavoro intero che la pagina nomina**: una suite, un modulo, una compilazione. Un totale che riparte a ogni
   file non dice quanto manca.
3. **Provata nel container**, senza terminale, con il log conservato nel benchmark.
4. **Senza effetti sul resto**: i lettori che Daodan ha già, per esempio quello che cerca la causa di un errore,
   continuano a funzionare.
5. **Utile su più progetti**: quel lavoro dura almeno 120 secondi in almeno 3 progetti misurati.
6. **Vera**: a metà del lavoro, la quota di unità fatte dista al più 25 punti da quella del tempo trascorso. Altrimenti
   si mostra il conteggio senza barra.
7. **Con un test**, e la sua riga nel registro di [`upstream-gaps.md`](../../upstream-gaps.md).

I numeri dei punti 5 e 6 sono una proposta: li fissa il proprietario prima di contare.

## Che cosa danno oggi gli strumenti

Ricerca del 25 dicembre 2026 sulle documentazioni e sui sorgenti, con un secondo controllo indipendente di ogni voce.
**Nessuna è stata provata nel container di Daodan.**

### Candidati: forma documentata, fatti e totale

| Strumento | Come | Che cosa conta | Limite |
| --- | --- | --- | --- |
| pytest | Un plugin con gli [hook](https://docs.pytest.org/en/stable/reference/reference.html) `pytest_report_collectionfinish` e `pytest_runtest_logfinish` | Test di una suite | Nulla durante la raccolta. Con `pytest-xdist` il totale viene da un hook suo |
| Playwright | Un [reporter](https://playwright.dev/docs/api/class-reporter) con `onBegin` e `onTestEnd` | Test | `--add-reporter` esiste dalla 1.63. Uno script che concatena comandi non passa l'argomento |
| JUnit Platform (Gradle, Maven, Ant, sbt) | Un [`TestExecutionListener`](https://docs.junit.org/current/api/org.junit.platform.launcher/org/junit/platform/launcher/TestExecutionListener.html) | Test di un processo | Riparte a ogni processo di test. Va messo nel class path del progetto. I test dinamici fanno crescere il totale |
| Gradle | Script di init: `taskGraph.whenReady` e [`BuildEventsListenerRegistry`](https://docs.gradle.org/current/javadoc/org/gradle/build/event/BuildEventsListenerRegistry.html), dalla 6.1 | Attività | Non copre lo scarico delle dipendenze. Con la configuration cache il totale può mancare |
| Maven | Un'estensione con [`EventSpy`](https://maven.apache.org/ref/current/maven-core/apidocs/org/apache/maven/eventspy/EventSpy.html) | Moduli | Con un modulo solo passa da 0 a 1 |
| Ninja (Meson; CMake solo se il progetto sceglie Ninja) | [`NINJA_STATUS`](https://ninja-build.org/manual.html) con `%f` e `%t` | Passi di compilazione | Senza un generatore dichiarato, CMake in Daodan usa make, che non dà nulla. Il prefisso deve iniziare con `[`, perché chi cerca la causa di un errore salta quelle righe |
| Bazel | [`--build_event_json_file`](https://bazel.build/remote/bep) | Target e test | Un solo target grande passa da 0 a 1 |

### Quasi: manca una condizione

| Strumento | Che cosa dà | Che cosa manca | Che cosa raccomando |
| --- | --- | --- | --- |
| `go test`, `meson test`, CTest | Un evento per ogni pacchetto o test finito | Il totale viene da un secondo comando ufficiale, che Daodan esegue già nel passo 4. CTest dà gli eventi dalla CMake 4.3, Daodan usa la 3.28.3 | Valutarli dopo pytest, con la stessa regola. Per Go il conteggio è di pacchetti, e cambia le righe che legge il suo osservatore |
| APT | Percentuale, con [formato documentato](https://salsa.debian.org/apt-team/apt/-/raw/main/doc/progress-reporting.md) (`APT::Status-Fd`) | Non dà i due numeri, e va da 0 a 100 due volte: scarico, poi installazione | Solo con un'unità «percentuale» e i due lavori mostrati separati |
| Cargo | Percentuale delle unità compilate, con [`term.progress`](https://doc.rust-lang.org/cargo/reference/config.html): `when=always`, `width` e `term-integration`, dalla 1.87 | Il manuale non descrive i byte che scrive. Non copre lo scarico dei crate da un registro | No, finché il formato non è documentato |
| mise | Percentuale per il terminale, [documentata](https://mise.jdx.dev/configuration/settings.html) (`terminal_progress`) | Serve uno pseudo-terminale e il nome di un terminale supportato | No |
| BuildKit | Passi e byte dei livelli, con [`rawjson`](https://docs.docker.com/reference/cli/docker/buildx/build/) | È dichiarato per i programmi, ma i nomi dei campi stanno solo nel sorgente. Il totale dei passi può crescere | No, finché i campi non sono documentati |
| Scarico di un'immagine | Byte di un livello alla volta ([API del motore](https://docs.docker.com/reference/api/engine/version/v1.52.yaml)) | Il totale dell'immagine c'è solo con un campo che aggiunge Kiri. Il comando `docker pull` non dà nulla | No |
| Zig | Passi di `zig build`, con [`ZIG_PROGRESS`](https://andrewkelley.me/post/zig-new-cli-progress-bar-explained.html) | La specifica pubblicata vale fino alla 0.15. Daodan usa la 0.16, dove la misura dei messaggi è cambiata e sta solo nel sorgente | No, finché la specifica non è aggiornata |

### Non bastano

| Che cosa danno | Strumenti |
| --- | --- |
| Byte di un file alla volta | pip (`--progress-bar=raw`, che Daodan usa solo come installatore di tox), scarichi di Gradle e di Maven |
| Numeri veri, ma in campi non documentati | pnpm (`--reporter=ndjson`), Yarn 1 (`--json`), apk, npm (solo dentro il suo processo), Nx (solo nel suo terminale), `cargo fetch` delle dipendenze git |
| Eventi senza totale | `go build -v -json` (solo l'inizio di ogni pacchetto), MSBuild, `dotnet test`, Conan, sbt, Ant, tox |
| JSON senza nessun conteggio | Yarn Berry, Turborepo |
| Solo testo per le persone, o nulla | uv, Poetry, Bun, `go mod download`, `cargo fetch` da un registro, `dotnet restore`, vcpkg, make, Lerna, `tsc`, `docker compose config` (il solo comando di Compose che Daodan avvia), Noir, rust-analyzer e tutti gli indicizzatori `scip-*` |
| Solo su una versione instabile | I test di Rust in JSON (`-Z unstable-options`) |

## Che cosa dicono le misure che abbiamo

- **Test.** Una suite di due minuti o più c'è in 10 progetti misurati. Con pytest sono 4:
  [paperless-ngx](../../../benchmarks/minimum-product/pilot.md), linkding, otel-demo (123 secondi) e
  [pywebview](../../../benchmarks/module-runtime/README.md), che però è stata fermata dal limite di 900 secondi.
- **Preparazione ed esecuzione.** L'unica misura per fase è quella del
  [16 novembre](../../../tests/fixtures/benchmarks/project-model/results/pipeline/2026-11-16-finale.json), su 122 casi:
  8 fasi su 785 durano due minuti o più, in 6 casi. Le più lunghe sono di 486 secondi in esecuzione e 193 in preparazione.
- **Indici.** Nella stessa misura solo 3 superano i due minuti (156, 149 e 123 secondi), e nessun indicizzatore dà un
  conteggio.
- **Che cosa manca.** Una misura recente, e quanto di una fase è scarico, compilazione o altro. Il codice registra la
  durata di ogni fase (`duration_seconds` in [`container.py`](../../../daodan/core/container.py)), ma i risultati in
  `benchmarks/` non la conservano.

## Che cosa manca nel codice

- **Nel passo 7 nessuno ascolta gli osservatori.** Il campo `within`, che la pagina mostra sotto l'azione in corso, lo
  scrive solo il passo 5 (`engine_pass._phases_said`). Serve lo stesso intorno a `_observe_tests`, e gli osservatori
  devono passare `phase_listener()` invece di `None`, come fa già [`indexers/jvm.py`](../../../daodan/core/indexers/jvm.py).
- **Gli avvii dei moduli** scrivono eventi `log`, che la pagina mostra al posto di `within`.
- **Gli strumenti scrivono in file** dentro il container (`tests-<n>.log`, i log dell'installazione): la riga di Daodan
  deve uscire dallo standard output della fase, prima di quel reindirizzamento.
- **I passi 4 e 6** contano le fonti finite sul totale, ma non riportano le fasi del container.
- **Le esecuzioni con valori privati** fanno uscire l'output solo a fase finita: lì il conteggio non si vede.
- **Una sola barra.** Quella di oggi conta fonti e osservatori. Il conteggio dello strumento va sotto, con il suo nome,
  e non la sostituisce.

## In che ordine

1. **Fissare le soglie**, prima di contare di nuovo i progetti.
2. **Conservare la durata di ogni fase** nei risultati, alla prima corsa decisa per altri motivi. Nessuna corsa a
   pagamento solo per questo.
3. **pytest**, se passa le soglie: è il primo candidato, e costruisce il percorso intero, dalla riga nel container alla
   pagina.
4. **Gli altri uno alla volta**, solo se le misure dicono che il loro lavoro è lungo. Gradle e Ninja costano meno:
   Daodan passa già uno script di init a Gradle, e a Ninja basta una variabile.

## Scelte aperte (decide il proprietario)

| Scelta | Che cosa raccomando |
| --- | --- |
| Le soglie: 120 secondi, 3 progetti, 25 punti | Fissarle prima di contare, anche con altri numeri |
| Mostrare il conteggio nelle esecuzioni con valori privati | No all'inizio. La riga porta solo numeri, ma oggi nessun output esce prima del controllo |
| Accettare chi manca di una condizione (tabella «Quasi») | Solo le voci che lo dicono. La regola d'oro chiede materiale ufficiale, e un campo non documentato cambia senza avviso |

## Limiti

- Una barra ferma non vuol dire bloccato: un test o un file possono durare minuti. Per quello restano le misure del
  container e «Nessuna attività da N min».
- Le misure del container esistono solo su Windows. Il conteggio degli strumenti varrebbe ovunque ci sia il container:
  su Windows, e su Linux con Daodan avviato da root.
- Ogni riga è manutenzione: si ricontrolla a ogni versione dello strumento, e comunque una volta al mese, come le altre
  [regole per versione](../../upstream-gaps.md).
