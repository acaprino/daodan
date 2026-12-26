# Avanzamento dichiarato dagli strumenti

[Specifiche](../README.md#proposed) · [Regola e contratto](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool) · [Decisione](../../adr/2026-12-25-return-the-finest-progress-each-tool-gives.md) · [Roadmap](../../roadmap.md#stato-generale-dei-filoni)

**Stato · 26 dicembre 2026.** Il percorso intero è nel codice, dalla riga nel container alla pagina. Hanno un lettore
Gradle, Maven, Go, Cargo, Meson e CTest e, per i test, pytest, unittest, Django, JUnit Platform, VSTest, Vitest, Jest,
Playwright e il test runner di Node. Su Windows i loro conteggi sono arrivati tutti da un container vero, e la
pagina li ha mostrati durante l'analisi di sei progetti, con Maven, Gradle, Go, Cargo, `dotnet test` e pytest
([prove](../../adr/2026-12-25-return-the-finest-progress-each-tool-gives.md#evidence)). Mancano gli altri strumenti e
alcuni passi.

## In breve

La pagina mostra il livello più fine che c'è: il passo lavora o è fermo, quanto ha fatto finora, quanto ha fatto sul
totale con la percentuale. La regola, i livelli e la forma della riga stanno nella
[guida di integrazione](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool). Lo stato di ogni
strumento sta nella sua [scheda](../../reference/build-tools/README.md#capability-matrix) o tra gli
[strumenti senza scheda](../../reference/languages.md#progress-of-the-tools-without-a-card).

Questa pagina dice che cosa manca, e in che ordine.

**Esempio.** I 60 test del `web` del negozio usano Mocha: finché non finiscono, la pagina dice «Sta lavorando». Mocha dice
a un reporter quanti test ci sono e quando finisce ognuno, ma quel lettore non c'è ancora. Con il lettore la pagina
direbbe «14 di 60 test, 23%», senza altre modifiche: né il server né la pagina conoscono lo strumento.

## I lettori che mancano

Un lettore si scrive quando si tocca l'integrazione del suo strumento, non prima: tra quelli dei test che mancano,
ognuno servirebbe al massimo a 3 dei 228 progetti di [`examples/`](../../reference/reference-corpus.md) con un comando
di test (contati il 26 dicembre 2026 da `runner` e `argv` in `commands.json`).

- **Microsoft.Testing.Platform**: 3 progetti (eShop, Files e ILSpy) dei 16 con `dotnet test`. Per gli altri c'è il
  lettore di VSTest.
- **`bun test`**: 3 progetti, e dà solo quanto ha fatto finora.
- **Mocha, Bazel e sbt**: 2 ciascuno. **Ant**: 1.
- **Il resto**, non contato: gli ambienti di tox, Conan, Autotools e ogni altro strumento che, nella sua scheda o tra
  gli strumenti senza scheda, dà un conteggio non ancora restituito: APT, webpack, Vite, Karma con Jasmine.

Ogni lettore si prova con l'output registrato o con lo strumento stesso, poi su un motore vero quando il proprietario
chiede la corsa.

## I passi e le esecuzioni che non dicono a che punto sono

- **I passi 4 e 6** contano le fonti finite sul totale, ma non riportano le fasi dei loro container.
- **Le esecuzioni con valori privati** fanno uscire l'output solo a fase finita.
- **I test dei moduli sotto tox**: il comando non passa agli ambienti le variabili che servono al lettore di pytest.
- **I test di unittest e Django avviati da un altro programma**, come `make`, tox o uno script: il lettore entra solo nel
  comando che avvia Daodan.
- **I test di una build della JVM con più moduli, o in più JVM**: la pagina conta i moduli di
  [Maven](../../reference/build-tools/maven.md#progress) o i task di
  [Gradle](../../reference/build-tools/gradle.md#progress), dove ci sono, e non i test.
- **Una parte dei test JavaScript**: quelli affidati a Turborepo, Nx o Lerna, e gli
  [altri casi](../../reference/languages.md#progress-of-the-tools-without-a-card) in cui il lettore non può entrare senza
  cambiare la corsa.

## Che cosa dicono le misure che abbiamo

- **Test.** Una suite di due minuti o più c'è in 10 progetti misurati. Con pytest sono 4:
  [paperless-ngx](../../../benchmarks/minimum-product/pilot.md), linkding, otel-demo (123 secondi) e
  [pywebview](../../../benchmarks/module-runtime/README.md), che però è stata fermata dal limite di 900 secondi.
  In Rust `cargo test` di [LLDAP](../../../benchmarks/minimum-product/pilot.md) dura 525 secondi, compilazione compresa:
  quanta parte sia non è misurato.
- **Preparazione ed esecuzione.** L'unica misura per fase è quella del
  [16 novembre](../../../tests/fixtures/benchmarks/project-model/results/pipeline/2026-11-16-finale.json), su 122 casi:
  8 fasi su 785 durano due minuti o più, in 6 casi. Le più lunghe sono di 486 secondi in esecuzione e 193 in preparazione.
- **Indici.** Nella stessa misura solo 3 superano i due minuti (156, 149 e 123 secondi).
- **Che cosa manca.** Una misura recente, e quanto di una fase è scarico, compilazione o altro. Il codice registra la
  durata di ogni fase (`duration_seconds` in [`container.py`](../../../daodan/core/container.py)), ma i risultati in
  `benchmarks/` non la conservano: conviene tenerla alla prima corsa decisa per altri motivi.

## Scelte aperte (decide il proprietario)

| Scelta | Che cosa raccomando |
| --- | --- |
| Usare anche i numeri che nessuna pagina ufficiale descrive: npm, pnpm, Yarn, BuildKit, Zig | No: possono cambiare senza avviso. Per npm, pnpm e Yarn sarebbe però l'unico modo di dire quanto manca a un'installazione |
| Mostrare il conteggio nelle esecuzioni con valori privati | No all'inizio. La riga porta solo numeri, ma oggi nessun output esce prima del controllo |

## Limiti

- **Lo scarico delle dipendenze resta senza percentuale.** Tranne APT, per i pacchetti di sistema, nessun
  gestore che Daodan avvia documenta, mentre scarica, quanto ha fatto sul totale dell'installazione. Lì
  restano le misure del container.
- Un conteggio che non cambia non vuol dire bloccato: un test o un file possono durare minuti. Per questo accanto resta
  «Sta lavorando», o «Fermo da N min».
- «Sta lavorando» e le misure del container esistono solo su Windows. Il conteggio degli strumenti vale ovunque ci sia
  il container: su Windows, e su Linux con Daodan avviato da root.
