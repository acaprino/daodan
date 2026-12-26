# Piano: la ricetta di avvio

[Decisione](../adr/2026-12-23-build-a-start-recipe-before-every-start-and-record-its-prediction.md) · [Come funziona il modulo](../specs/module-preparation-and-start.md#the-start-recipe) · [Roadmap](../roadmap.md)

**Stato al 24 dicembre 2026 · Approvato dal proprietario. PR 1A, prima misura, PR 1B, fase 2, fase 4 e file mancanti dall'App sono fatti. La fase 3 è da confermare.**

Prima di ogni avvio Daodan costruisce una ricetta: che cosa parte, che cosa serve, da dove viene ogni informazione e
che cosa manca. Dice se l'avvio è pronto, da verificare o incompleto, e poi confronta la previsione con l'esito.

| Passo | Che cosa cambia per la persona | Dipende da | Stato |
|---|---|---|---|
| PR 1A · Osservazione | Nulla. Daodan registra previsione ed esito | Approvazione di questo piano | Fatta |
| Prima misura | Si sa quali avvii falliscono per una causa già nota | PR 1A e una corsa richiesta dal proprietario | Fatta |
| PR 1B · Integrazione | Nulla. L'esecutore usa la ricetta | Prima misura | Fatta |
| Fase 2 · App | Vede e fornisce ciò che manca, prima di partire | PR 1B | Fatta |
| Fase 3 · Dockerfile e Compose | Più variabili trovate da sole | Fase 2 | Da confermare |
| Fase 4 · Kubernetes | Avvii dai manifesti, dove il legame è dimostrato | Fase 2 | Fatta |
| File mancanti dall'App | Sceglie il file che un avvio cerca, come una chiave pubblica | Fase 4 | Fatto |

## PR 1A · Osservazione

1. **Ricetta e stati.** Nuovo `daodan/core/dynamic/recipe.py`: costruisce le otto voci dal piano già pronto, assegna lo
   stato e i motivi. Legge solo ciò che il piano legge già.
2. **Registro.** Nello stesso modulo, le due righe per tentativo in `dynamic-runs/app/attempts.jsonl`.
3. **Aggancio.** In `app.explore`: la previsione subito dopo `plan` e prima del risultato conservato, l'esito al ritorno.
   Riguarda anche il risultato riusato, il guasto dell'intera corsa e gli avvii scartati dal piano, che oggi restano
   solo tra i buchi.
4. **Riepilogo.** `benchmarks/start-recipe/`: uno script che legge i registri e stampa la matrice, le cause e il numero
   di progetti distinti, con il README e la regola di decisione qui sotto.
5. **Documenti.** La specifica entra in [Preparazione e avvio](../specs/module-preparation-and-start.md) e nel
   [passo 7](../architecture/steps/07-run-and-observe.md). L'ADR diventa «Accepted».

Due punti del codice attuale da rispettare:

- Un valore scelto e non fornito si scopre dopo la costruzione delle immagini (`runner.run_processes`) e ferma solo il
  suo avvio: con una scelta privata ogni avvio ha una corsa propria (`recipe.Needs.together`). Si ferma tutta la corsa solo per
  un guasto comune, come il motore dei container assente. Quegli avvii vanno registrati «senza esito conclusivo», non
  «falliti».
- `image_build_failed` nomina il Dockerfile e non la dichiarazione dell'avvio (`runner._build_images`). L'esito va
  collegato all'avvio anche attraverso il suo Dockerfile.

**Accettazione**

- [x] A parità di dati e scelte, piano, comandi effettivi, chiave del risultato conservato ed esiti sono identici con e
  senza registrazione.
- [x] Ogni stato ha un motivo. Ogni «da verificare» dice che cosa è incerto e quale osservazione lo chiarisce.
- [x] Un test mette valori riconoscibili in variabili, argomenti e output del programma: nessuno compare nel registro.
- [x] Nessun programma parte una seconda volta.
- [x] Un registro non scrivibile non cambia la corsa.
- [x] Un test per ogni causa di «incompleto» e di «da verificare», per il risultato riusato, per la corsa interrotta e
  per la verifica fallita dopo l'avvio.

## Prima misura

La matrice e lo script sono in [`benchmarks/start-recipe`](../../benchmarks/start-recipe/README.md). Le analisi fatte nell'App la
riempiono senza costi in più. Una corsa a parte aspetta la [conversione](../backlog.md#8-prove-che-aspettano-la-conversione-da-modal) del pilota
e parte solo su richiesta del proprietario. Proposta: i cinque progetti del
[pilota](../../benchmarks/module-runtime/README.md), solo gruppo base e una ripetizione, più Bank of Anthos. È un primo
sguardo, non una stima su tutti i progetti.

**Regola di decisione, scritta prima della misura.** Si affronta il primo caso che si presenta, in quest'ordine:

1. **Incompleto e avviato, anche una sola volta.** La previsione sbaglia: si corregge prima di usarla per altro.
2. **Pronto e fallito per una causa già conoscibile.** Si parte dalla causa presente in più progetti distinti.
3. **Da verificare e fermato proprio per quel motivo.** Si parte dal motivo presente in più progetti distinti: indica quale
   informazione cercare prima, e quindi quale fonte aggiungere.
4. **Da verificare e sempre avviato.** Il controllo è forse superfluo: si decide se toglierlo.

Se nessun caso indica altro, si procede con la PR 1B. Le cause esterne, come un servizio remoto fermo, non contano.

**Esito del 23 dicembre 2026.** Su 19 avvii in sei progetti, 4 sono partiti e 15 no. I 2 «pronti» sono partiti. Vale il
caso 3: la porta dell'immagine ferma 5 avvii, tutti di Bank of Anthos, e indica Kubernetes come fonte. Le letture una per
una e i limiti sono nel [risultato](../../benchmarks/start-recipe/README.md#result). Il proprietario ha scelto di tenere
l'ordine del piano: prima la PR 1B e l'App, poi le fonti nuove.

## PR 1B · Integrazione

- `runner.py` riceve la ricetta e smette di raccogliere variabili, file e servizi. Restano suoi solo i fatti che si
  scoprono lavorando, come la porta di un'immagine costruita.
- `dynamic.variables_of` diventa un elenco di fonti con lo stesso contratto.
- La scelta dell'avvio predefinito resta scritta una volta sola: `dynamic.preselected`, senza la copia in `app.chosen`.
- `premap._check_rows` controlla anche i campi degli avvii.
- Nessuna fonte nuova.

**Accettazione.** Sugli stessi input coincidono comando o immagine, profilo, porta, fonti delle variabili, file e
servizi. Gli avvii riusciti prima riescono ancora.

**Verifica del 23 dicembre 2026.** Il codice di prima e quello nuovo hanno risposto agli stessi input in due modi: a ogni
chiamata fatta dai test degli avvii e su decine di migliaia di dati casuali. Le risposte coincidono, con due differenze
volute. Di due avvii nella stessa cartella ne parte sempre uno, quello che l'App mostra già scelto. Un benchmark che
osserva un avvio deve dare il progetto al piano, come fa il prodotto. Nessun avvio è stato rieseguito in un container.

## Fase 2 · App

- Accanto a ogni avvio l'App dice «Pronto», «Da verificare» o «Incompleto», prima del consenso. Sotto, in parole, che cosa
  è incerto e che cosa lo chiarisce, oppure che cosa manca.
- Il campo «Porta» c'è anche per le immagini. L'errore che lo suggeriva ora dice il vero.
- Lo stato segue ciò che la persona sceglie e scrive. Lo calcola sempre il motore, anche per ciò che non è ancora
  inviato. Non blocca mai l'avvio.
- Una variabile senza scelta resta un dubbio finché la persona non sceglie una fonte, un valore o «Non impostata».

La specifica è in [Prima dell'approvazione](../specs/module-preparation-and-start.md#before-the-approval).

## Dopo

- **Fase 3 · Dockerfile e Compose.** Le variabili che dichiarano entrano come profili accanto a CI e file di esempio. Un
  segreto resta sempre manuale, anche nei file Compose che oggi lo forniscono da soli: prima si conta quanti avvii
  cambiano. Porta con sé l'ADR sui segreti.
- **Fase 4 · Kubernetes.** Il lettore conserva anche i valori letterali non segreti, oggi persi. Un servizio diventa un
  avvio solo se il legame fra immagine, servizio e configurazione è unico e dimostrato da uno strumento ufficiale.
  Nessuna eccezione per Bank of Anthos. La regola è nel
  [suo ADR](../adr/2026-12-24-give-a-start-what-its-kubernetes-manifests-declare-only-over-an-exact-image-link.md), con ciò che ogni
  esito della [misura](../../benchmarks/kubernetes-starts/README.md) decide.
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
- **Un'analisi rifatta.** Dopo l'aggiornamento la prima analisi di ogni progetto riesegue gli avvii, come a ogni modifica
  di `app.py`.
