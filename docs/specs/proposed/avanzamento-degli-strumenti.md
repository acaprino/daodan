# Avanzamento dichiarato dagli strumenti

[Specifiche](../README.md#proposed) · [Regola e contratto](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool) · [Decisione](../../adr/2026-12-25-make-every-integration-check-and-return-the-tools-progress.md) · [Roadmap](../../roadmap.md#stato-generale-dei-filoni)

**Stato · 25 dicembre 2026.** La regola e il contratto sono decisi. Il codice che li esegue non c'è ancora e va approvato.

## In breve

Ogni integrazione di uno strumento verifica se lo strumento dice a un programma quanto ha fatto sul totale, e lo
restituisce in una riga sempre uguale. La regola, i cinque stati e la forma della riga stanno nella
[guida di integrazione](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool). Lo stato di ogni
strumento sta nella sua [scheda](../../reference/build-tools/README.md#capability-matrix) o tra gli
[strumenti senza scheda](../../reference/languages.md#progress-of-the-tools-without-a-card).

Questa pagina dice che cosa serve nel codice perché la pagina mostri «Test: 612 di 1.840», e in che ordine.

**Esempio.** I test del negozio sono 1.840 e durano sei minuti. Oggi il passo 7 dice che la suite è in corso, con le
misure del container. Con il primo lettore dice anche «Test: 612 di 1.840».

## Che cosa manca nel codice

- **La lettura della riga.** `module_runtime.Progress` accetta solo i segni di Daodan che c'erano prima, e solo dalle fasi
  `prepare` ed `execute`. Ogni segno accettato diventa un evento del giornale: per questo il contratto chiede all'host di
  tenere l'ultimo valore e aggiornare la pagina al più una volta al secondo.
- **Chi ascolta nel passo 7.** Il campo `within`, che la pagina mostra sotto l'azione in corso, lo scrive solo il passo 5
  (`engine_pass._phases_said`). Serve lo stesso intorno a `_observe_tests`, e gli osservatori devono passare
  `phase_listener()` invece di `None`, come fa già [`indexers/jvm.py`](../../../daodan/core/indexers/jvm.py).
- **Gli avvii dei moduli** scrivono eventi `log`, che la pagina mostra al posto di `within`.
- **I reindirizzamenti.** Gli strumenti scrivono in file dentro il container (`tests-<n>.log`, i log dell'installazione):
  la riga deve uscire dallo standard output della fase, prima di quel reindirizzamento.
- **I passi 4 e 6** contano le fonti finite sul totale, ma non riportano le fasi del container, e la loro
  pagina non mostra `within`.
- **Le esecuzioni con valori privati** fanno uscire l'output solo a fase finita: lì il conteggio non si vede.
- **La pagina.** La barra di oggi conta fonti e osservatori. Il conteggio dello strumento va sotto, con la parola della sua
  unità, e non la sostituisce.

## In che ordine

1. **pytest.** Costruisce il percorso intero, dalla riga nel container alla pagina, con un plugin sui suoi
   [hook](https://docs.pytest.org/en/stable/reference/reference.html). È tra gli strumenti con i test più lunghi già
   misurati.
2. **Gradle e Ninja.** Costano meno: Daodan passa già uno script di init a Gradle, e a Ninja basta una variabile.
3. **Gli altri `total` e `percent`**, uno alla volta, quando si tocca la loro integrazione.

Ogni lettore si prova prima con l'output registrato, poi su un motore vero quando il proprietario chiede la corsa.

## Che cosa dicono le misure che abbiamo

- **Test.** Una suite di due minuti o più c'è in 10 progetti misurati. Con pytest sono 4:
  [paperless-ngx](../../../benchmarks/minimum-product/pilot.md), linkding, otel-demo (123 secondi) e
  [pywebview](../../../benchmarks/module-runtime/README.md), che però è stata fermata dal limite di 900 secondi.
- **Preparazione ed esecuzione.** L'unica misura per fase è quella del
  [16 novembre](../../../tests/fixtures/benchmarks/project-model/results/pipeline/2026-11-16-finale.json), su 122 casi:
  8 fasi su 785 durano due minuti o più, in 6 casi. Le più lunghe sono di 486 secondi in esecuzione e 193 in preparazione.
- **Indici.** Nella stessa misura solo 3 superano i due minuti (156, 149 e 123 secondi).
- **Che cosa manca.** Una misura recente, e quanto di una fase è scarico, compilazione o altro. Il codice registra la
  durata di ogni fase (`duration_seconds` in [`container.py`](../../../daodan/core/container.py)), ma i risultati in
  `benchmarks/` non la conservano: conviene tenerla alla prima corsa decisa per altri motivi.

## Scelta aperta (decide il proprietario)

| Scelta | Che cosa raccomando |
| --- | --- |
| Mostrare il conteggio nelle esecuzioni con valori privati | No all'inizio. La riga porta solo numeri, ma oggi nessun output esce prima del controllo |

## Limiti

- **Lo scarico delle dipendenze resta senza percentuale.** Tranne APT, per i pacchetti di sistema, nessun
  gestore che Daodan avvia documenta, mentre scarica, quanto ha fatto sul totale dell'installazione. Lì
  restano le misure del container.
- Un conteggio fermo non vuol dire bloccato: un test o un file possono durare minuti. Per quello ci sono le misure del
  container e «Nessuna attività da N min».
- Le misure del container esistono solo su Windows. Il conteggio degli strumenti varrebbe ovunque ci sia il container:
  su Windows, e su Linux con Daodan avviato da root.
