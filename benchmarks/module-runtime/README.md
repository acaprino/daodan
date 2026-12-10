# Avvio dinamico su tutto il catalogo

Ogni riga corrisponde a un `examples/*/source.json` e al suo commit. La prova clona il progetto in una VM Modal, ricava i piani con la pre-mappa di Daodan e usa Kiri per le verifiche di funzionamento e di avvio. Il progetto può dichiarare più moduli. Per ciascun modulo viene usata la preselezione di Daodan, con le build, le dipendenze e i servizi associati. Gli osservatori eseguono le suite che scoprono per i moduli privi di avvio o rimasti senza verifica in quella corsa.

La riga conserva le dichiarazioni rilevate, gli avvii tentati, gli esiti delle suite, le versioni effettive e le lacune. Un progetto che non dichiara un’app è comunque misurato. Un checkout fallito, un limite di tempo o un requisito indisponibile producono un esito con la fase e la causa. Le richieste ai registri delle immagini elencati dal benchmark si aggiungono alla politica di rete di Daodan.

## Esecuzione

Il workflow **Modal** in modalità `corpus` suddivide la lista in otto parti. Con `only` prova i progetti elencati. I file `kiri-corpus-*.json` sono salvati come artefatti. Il lavoro `corpus-summary` verifica i commit e unisce i risultati in `kiri-corpus.csv`. Ogni riga del riepilogo è pubblicata man mano che termina, con prefisso `KIRI_CASE`.

Per ripetere una parte direttamente su Modal.

```sh
modal run benchmarks/module-runtime/modal_corpus.py --out kiri-corpus-0.json --shard 0 --shards 8
modal run benchmarks/module-runtime/modal_corpus.py --out smoke.json --only solid-hackernews,spring-petclinic
```

Il risultato del catalogo è completo quando gli otto file contengono una sola riga per ciascun progetto, con il commit corrispondente alla fonte. Un avvio conta come riuscito quando il modulo ha esito `ready`. La misura conserva a parte i progetti senza avvio dichiarato e quelli bloccati, con la causa.
