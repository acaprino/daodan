# Revisione del corpus del 23 dicembre 2026

[← Roadmap di Daodan](../roadmap.md) · [Corpus di riferimento](../reference/reference-corpus.md) · [Elenco dei casi](../real-cases/README.md)

**Revisione conclusa sui 238 progetti presenti il 23 dicembre 2026.** Il controllo incrociato e il terzo
passaggio riguardano quella versione del corpus. Per i casi aggiunti in seguito vale il
[protocollo di acquisizione](../reference/reference-corpus.md).

Per ciascun progetto la fonte è il codice alla revisione indicata da `source.json`. La revisione è statica. I progetti di esempio non sono stati eseguiti. Le verifiche sui registri, la rigenerazione dei file `.daodan` e i controlli da L1 a L4 sono passati su tutti i casi. La ricerca di valori delle credenziali censite non ha lasciato segnalazioni aperte nei registri.

Il terzo passaggio ha riguardato archivi e relativi accessi, dipendenze fra moduli, flussi, variabili e lacune. Sono stati ricontrollati anche i comandi proposti, le assenze di deploy e debug, i flussi con parti separate e i servizi senza frecce.

## Confronto con la base `da98aa10`

| Misura | Prima | Dopo |
|---|---:|---:|
| Moduli tecnici | 1.932 | 2.061 |
| Archivi | 3.437 | 4.321 |
| Flussi funzionali | 6.204 | 11.215 |
| Comandi | 10.064 | 15.097 |
| Avvii | 2.094 | 2.886 |
| Comandi di debug, proposte incluse | 429 | 498 |
| Comandi di test | 1.985 | 2.478 |
| Deploy e pubblicazioni | 745 | 1.245 |
| Variabili | 9.668 | 14.474 |
| Comandi proposti | 443 | 301 |
| Progetti senza deploy documentato | 56 | 45 |
| Progetti senza debug dichiarato | 162 | 138 |
| Flussi con parti separate | 44 | 0 |
| Servizi senza frecce | 177 | 44 |

Un servizio senza frecce può essere la piattaforma che ospita un componente, un’opzione disattivata o una destinazione scelta a runtime. Le lacune dei singoli casi indicano le ragioni e i limiti delle prove.

## Due controlli indipendenti a campione

I due campioni contengono 16 progetti ciascuno, senza sovrapposizioni. Il secondo è stato estratto con il seme 2 dai 160 progetti già chiusi alla ripresa, mantenendo le stesse fasce di dimensione. Una verifica controlla le voci estratte dai registri e l’altra cerca fatti individuati nei sorgenti prima di consultare il caso.

| Prima di correggere i rilievi del rispettivo campione | Voci interamente esatte | Fatti ritrovati |
|---|---:|---:|
| Campione 1 | 1.489 su 1.673 (89,0%) | 2.082 su 2.142 (97,2%) |
| Campione 2 | 1.400 su 1.659 (84,4%) | 1.019 su 1.149 (88,7%) |

Nel secondo campione, prima delle correzioni, solo 12 flussi su 96 erano esatti in ogni passaggio, contro 62 su 96 nel primo. Il controllo segnala l’intero flusso anche quando il rilievo riguarda una sola freccia. Sono emersi errori e omissioni, fra cui percorsi alternativi, condizioni dei workflow e distinzione tra configurazione e chiamata. Le correzioni sono state seguite dalla rigenerazione e dai controlli. Cambiano i progetti e il dettaglio dei fatti esaminati. I risultati non stimano la completezza finale del corpus.

## Progetti chiusi

Il [confronto dei 238 progetti prima e dopo la revisione](https://github.com/acaprino/daodan/blob/1e8ce5a3b747ec2479db9b8b9c5b5abb86a5e785/docs/plans/revisione-corpus.md#progetti-chiusi)
riporta aggiunte, correzioni, rimozioni, flussi, comandi, deploy e lacune alla data del controllo.
Un cambio di identificatore può contare come rimozione e aggiunta della stessa voce.
L’[elenco dei casi](../real-cases/README.md) segue invece l’evoluzione del corpus.
