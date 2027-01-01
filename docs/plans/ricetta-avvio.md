# Ricetta di avvio

[Decisione](../adr/2026-12-23-build-a-start-recipe-before-every-start-and-record-its-prediction.md) · [Come funziona il modulo](../specs/module-preparation-and-start.md#the-start-recipe) · [Roadmap](../roadmap.md)

**Resta da confermare la fase 3.** Prima di aggiungere Dockerfile e Compose alle fonti delle
variabili, misurare quanti avvii cambierebbero se ogni segreto richiedesse una scelta esplicita.
Le [misure di partenza](#misure-di-partenza) contano la disponibilità delle variabili.

**Esempio.** Nel negozio un’immagine non dichiara la porta del server. L’App mostra «Da verificare».
Se i manifesti Kubernetes identificano proprio quell’immagine e indicano la porta, Daodan può
proporla prima dell’avvio. Il [benchmark](../../benchmarks/kubernetes-starts/README.md)
misura quante porte si recuperano.

## PR 1A · Osservazione

La ricetta registra previsione ed esito in `dynamic-runs/app/attempts.jsonl`.
Il registro esclude i valori privati. Un errore di scrittura lascia proseguire l’analisi.
Un arresto comune a più avvii, come il motore assente, lascia gli avvii senza esito conclusivo.
Un errore nella costruzione dell’immagine risale invece all’avvio interessato tramite il Dockerfile.

## Prima misura

Il [benchmark della ricetta](../../benchmarks/start-recipe/README.md#decision-rule) conserva
la regola fissata prima della misura. Il campione comprendeva i cinque progetti del pilota
e Bank of Anthos, una ripetizione del gruppo base.

**Esito del 23 dicembre 2026.** Su 19 tentativi in sei progetti, 4 programmi sono partiti,
compresi i 2 classificati come pronti. In Bank of Anthos la porta dell’immagine ha fermato
5 avvii. Il [risultato](../../benchmarks/start-recipe/README.md#result) ha indicato Kubernetes
come fonte da aggiungere dopo l’integrazione e l’App.

## PR 1B · Integrazione

L’esecutore riceve la ricetta e aggiunge solo le informazioni scoperte all’avvio,
come la porta esposta dall’immagine appena costruita.

**Verifica del 23 dicembre 2026.** Il codice di prima e quello nuovo hanno risposto agli stessi input in due modi: a ogni
chiamata fatta dai test degli avvii e su decine di migliaia di dati casuali. Le risposte coincidono, con due differenze
volute. Di due avvii nella stessa cartella ne parte sempre uno, quello che l'App mostra già scelto. Un benchmark che
osserva un avvio deve dare il progetto al piano, come fa il prodotto. Nessun avvio è stato rieseguito in un container.

## Fase 2 · App

[Prima dell’approvazione](../specs/module-preparation-and-start.md#before-the-approval) la persona
vede «Pronto», «Da verificare» o «Incompleto» con il motivo. Le scelte aggiornano la previsione.
Lo stato da solo non blocca un avvio.

## Dopo

- **Fase 3 · Dockerfile e Compose, proposta.** Valutare profili aggiuntivi accanto alla CI e ai file
  di esempio. Se la proposta passa, aggiornare la decisione sui segreti.
- **Fase 4 · Kubernetes, completata.** La [decisione](../adr/2026-12-24-give-a-start-what-its-kubernetes-manifests-declare-only-over-an-exact-image-link.md)
  richiede un legame univoco e dimostrato fra immagine, servizio e configurazione.
  **Esito del 24 dicembre 2026.** Il legame c'è in 4 progetti su 16: 11 avvii, 8 dei quali ricevono la porta che
  mancava. Nessuna porta e nessun valore smentito, nessuna credenziale in chiaro. In Bank of Anthos il frontend ha la
  porta 8080 e undici variabili già scelte. Restano alla persona le password, quattro valori che i manifesti danno in più
  versioni e il file della chiave. Nessun avvio è stato eseguito in questa misura.
- **File mancanti dall'App.** Accanto a ogni file che i manifesti nominano la persona sceglie quello da usare. Daodan lo
  tiene nella [cassaforte](../reference/configuration.md#the-vault), lo mette solo nel container dell'avvio e ne registra
  solo il percorso. La regola è nel
  [suo ADR](../adr/2026-12-24-give-a-start-the-file-a-person-chooses-for-a-path-its-manifests-name.md).
  **Esito del 24 dicembre 2026.** Nella [prova con un avvio vero](../../benchmarks/start-recipe/README.md#24-december-2026-the-frontend-of-bank-of-anthos-with-the-file-a-person-supplies)
  il frontend di Bank of Anthos risponde sulla porta 8080 con la chiave, `PUB_KEY_PATH`, i tre indirizzi del ledger e
  `ENABLE_TRACING=false`. Con `ENABLE_TRACING=true`, il valore dei manifesti, non risponde. Gli altri servizi non sono
  stati avviati.

La classificazione dei segreti è quella di Daodan. Il campo `secret` dei riferimenti in `examples/` serve solo a
verificarla. Il motore riconosce la forma di una credenziale e lascia fuori quelle deboli, come
`POSTGRES_PASSWORD: shop`: per gli avvii conta anche l'ultima parola del nome della variabile (`secret_mask.credential`).

## Misure di partenza

Conteggio del proprietario su `examples/*/commands.json` a `2914c76b`, confermato da un ricalcolo indipendente:
455 variabili usate per l'avvio, obbligatorie e senza valore predefinito, in 82 progetti e 208 gruppi.

| Fonti, una dopo l'altra | Gruppi completi | Di cui senza segreti |
|---|---|---|
| CI e file di esempio | 44 | 17 |
| Con Compose | 59 | 18 |
| Con i Dockerfile | 72 | 28 |
| Con i Deployment YAML | 74 | 30 |

Restano 56 gruppi incompleti senza segreti e 78 incompleti con segreti. È la disponibilità delle variabili, non la prova
che gli avvii riescano. Le 149 voci di avvio già salvate nei risultati del prodotto minimo non bastano a ricostruire i
tre stati: mancano la porta prevista e le fonti delle variabili.

## Rischi

- **Troppi «da verificare».** Molti processi web non dichiarano la porta. Se quasi tutto è giallo lo stato non aiuta: la
  misura ne riporta la quota su tutte le scelte iniziali.
- **Pronto non vuol dire completo.** Daodan non registra quali variabili legge un programma. Una variabile che nessuna
  fonte nomina si scopre solo dal fallimento. La misura dice se serve un lettore.
