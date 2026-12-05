# Alizer per i moduli di interesse

Valutiamo se la rilevazione dei componenti di Alizer trova le cartelle che si avviano e si osservano. La base di confronto è il grafo statico di Daodan. Il candidato a quattro segnali è descritto nella [sezione 5 di box-context](../box-context/README.md#5-gli-avvii-e-i-test-che-servono-al-passo-dinamico-da-misurare).

## Regola di decisione

- Se un cancello (a–e) fallisce, Alizer non si presta: si scrive quale e perché, e la misura si ferma lì.
- Il giudizio sui moduli non si dà a occhio. Le uscite grezze restano nel repository e si valutano con le etichette
  needed/ quando ci saranno, con la stessa soglia della regola a mano: almeno il 90% dei moduli di interesse
  etichettati riconosciuti sui tredici casi; i componenti in più si contano come costo.
- Fino ad allora valgono solo i tre controlli su actual e i conteggi del passo 5.

## Parametri

| Parametro | Valore |
| --- | --- |
| Alizer | `v1.10.0`, ultimo rilascio con un binario Linux, asset ufficiale `alizer-v1.10.0-linux-amd64`. |
| Cancelli | a) nessuna esecuzione del codice del progetto, controllata prima nel sorgente, b) `component` e `analyze` con rete disabilitata, c) licenza adatta e attività negli ultimi 12 mesi, d) binario Linux ufficiale, e) JSON identico in due esecuzioni con gli stessi argomenti e input. |
| Prova dei cancelli b/e | Prima del corpus, fixture con un pacchetto npm, sorgenti di pari peso e più servizi Compose associati alla stessa cartella. Stesso percorso nel container per ogni corsa. Si confrontano i byte di stdout senza normalizzarli. Si conservano due uscite per comando, scegliendo la prima coppia diversa se compare entro 32 corse. |
| Corsa sul corpus | `alizer component /project` con la strategia porte predefinita, rete disabilitata. Una corsa cronometrata per caso, con stdout grezzo in `results/<caso>.json`. |
| Daodan | Commit di `examples/<caso>/source.json`, clone e grafo statico ottenuti con [cases.py](../box-context/cases.py), senza container per il grafo. |

Casi fissati da `cases.CASES`: `actual`, `biff`, `czkawka`, `fiber-go-template`, `healthchecks`, `javapoet`, `linkding`, `mealie`, `otel-demo`, `python-semver`, `simplenote-electron`, `tududi`, `zls`.

Per ogni caso si confrontano cartelle relative alla radice, deduplicate. Si riportano moduli Daodan, componenti Alizer, intersezione e differenze. Per «solo Daodan» si legge la fonte al commit fissato e si indica se la cartella contiene qualcosa che si avvia oppure una libreria o altro contenuto escluso. Per le porte si confrontano gli insiemi per progetto: porte di Alizer e porte numeriche (`port` e voci di `ports`) negli avvii di `examples/<caso>/commands.json`. Si riportano intersezione, mancanti ed extra. Il controllo dedicato ad Actual verifica anche l'associazione porta–cartella.

1. In Actual devono comparire `packages/sync-server`, `packages/desktop-client` (web), `packages/desktop-electron` e il client mobile.
2. In Actual devono essere assenti `api`, `crdt`, `vite-plugin-peggy`, `eslint-plugin` e `ci-actions`.
3. Il server di sincronizzazione deve avere la porta 5006 e il client web la 3001.
