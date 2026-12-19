# Piano di implementazione di Guida e Review

[Specifica e criteri di accettazione](../specs/proposed/guida-e-review.md) · [Roadmap](../roadmap.md) · [Sviluppo](../development.md)

**Stato · Proposto, implementazione da iniziare.** Il primo risultato utilizzabile è leggere un
flusso già salvato, aprire la prova di un passaggio e tornare allo stesso punto. Per arrivarci
bastano la mappa e le schede disponibili. I passi successivi aggiungono stesura, review e decisioni.

| Incremento | Dipende da | Dimostrazione | Criteri |
| --- | --- | --- | --- |
| 1 · Guida locale | Mappa leggibile | Aprire una funzione senza modello, anche da un file portabile | G1, G2 |
| 2 · Stesura incrementale | 1 | Scrivere, interrompere e riprendere la guida senza rigenerare sezioni valide | G3, T1 |
| 3 · Review e Mxplain | 1 per la navigazione, 2 per generazione e salvataggio | Leggere il rapporto e approfondire un solo finding | R1, R2, T1 |
| 4 · Decisioni | 3 | Riaprire una decisione, cambiarla e riesaminarla dopo una modifica | D1, D2, T1 |

L'importazione del rapporto si può sviluppare appena pronta la navigazione. La lettura della review
è indipendente dalla generazione della guida. I nomi dei nuovi servizi e record sono proposte.

## Preparazione

- [ ] Seguire i playbook di [analisi](../architecture/analysis-playbook.md) e
  [Senior Review](../architecture/review-playbook.md). Tenere separati fatti della mappa, spiegazioni
  e giudizi dei revisori. Se manca un fatto, correggere il servizio che lo produce.
- [ ] Scrivere in `benchmarks/project-guide/` i casi, le risposte attese, il metodo di confronto e
  la regola di decisione in fondo a questo piano. Usare le revisioni fissate di
  [Robot Shop](../../examples/robot-shop/system.json) e [Linkding](../../examples/linkding/system.json).
  In Robot Shop distinguere conferma di aggiunta e lettura del totale. In Linkding distinguere
  il controllo dei metadati mentre si digita l'URL dall'invio del modulo che crea il segnalibro.
  Per la review preparare due rapporti sintetici, con esiti verificati e contestati. Etichettare
  ciascuna modifica simulata e tenere separati i fatti delle revisioni originali.
  Tenere le risposte attese fuori dagli input del modello.
- [ ] Leggere le regole e il catalogo della versione installata di Sigrid. Comporre le viste con
  `AppWindow`, pannelli, liste, azioni e inspector esistenti. Se manca una funzione, verificarla
  nel catalogo prima di proporre un componente generico a Sigrid.

## 1 · Leggere la guida dai dati disponibili

- [ ] **Comporre la vista sul servizio.** In [`app_view.py`](../../daodan/core/app_view.py) esporre
  indice e dettaglio del percorso. Isolare la composizione in `daodan/core/project_knowledge.py`.
  Leggere la [mappa della revisione](../architecture/services/views-and-project-file.md) e
  [`project_records.kept`](../../daodan/core/project_records.py). Per l'analisi attiva usare i lettori
  della stessa esecuzione. Non avviare scansioni per riempire i vuoti.
- [ ] **Collegare i dati.** Selezionare per progetto, revisione, riferimento del flusso, variante
  e identità del passo. Associare gli archi con i loro riferimenti e i simboli con le identità
  disponibili. Risolvere una `flow_card` dalla direzione e dall'origine della traccia, controllando
  la corrispondenza dei passi. Il titolo, il file da solo e l'ordine visuale sono insufficienti.
  Se la corrispondenza manca o è multipla, mostrare il dato certo e la lacuna.
- [ ] **Controllare le schede.** Per il progetto attivo usare la freschezza di
  [`semantic_store.py`](../../daodan/core/semantic_store.py) e il controllo delle citazioni di
  [`flows.check_card`](../../daodan/core/flows.py) quando è disponibile la traccia originale.
  Le schede assenti o superate non sostengono conclusioni nuove. Nel solo file salvato mostrare
  origine e revisione della scheda, indicando quali controlli non si possono ripetere.
- [ ] **Collegare l'App.** Far passare le letture per [`app.py`](../../daodan/core/app.py) e
  [`server.ts`](../../viewer/app/server.ts). Registrare `guide` in [`storage.ts`](../../viewer/app/storage.ts)
  e [`main.tsx`](../../viewer/app/main.tsx). Aggiungere `guide-screen.tsx` e «Leggi la guida» in
  [Panoramica](../../viewer/app/overview-screen.tsx) e nel dettaglio del grafo. Usare
  [`model.ts`](../../viewer/app/model.ts) per `showFlow`, `showNode`, `openCode` e il ritorno al passo.
  Scartare risposte di una selezione precedente. Nel browser conservare solo lo stato di navigazione.

**Prova di uscita.** Su entrambi i progetti partire da Panoramica, cambiare passo, aprire la relazione,
risalire alla fonte quando presente e tornare alla stessa variante. Ripetere con una scheda mancante,
un percorso interrotto, due varianti e un file aperto senza sorgente. Contare zero chiamate al modello.
Estendere [i test dell'App](../../tests/test_codebase_map_app.py) e
[quelli del modello della GUI](../../viewer/test/app-model.test.ts).

## 2 · Scrivere e aggiornare le sole sezioni interessate

- [ ] **Avvio.** Lasciare intatti i nove passi. Al termine di `_follow`, se `_record` ha registrato
  la revisione e la persona ha attivato la stesura, accodare il lavoro una volta per quella revisione.
  Un salvataggio fallito lascia leggibile la mappa disponibile e spiega perché la guida non è stata
  salvata. Rendere disponibile «Scrivi questa sezione» anche sulle analisi già registrate.
  Aprire una copia portabile non avvia il lavoro. Una scrittura della guida non richiama `_follow`.
- [ ] **Controlli.** In [Analisi](../../viewer/app/analysis.tsx) collegare l'opzione di stesura
  alla configurazione del motore. Mostrare ambito e limite di token prima dell'avvio. Contabilizzare
  anche i tentativi interrotti. Distinguere le stime dal consumo riportato dal motore.
  Alla soglia fermare le richieste successive e indicare cosa resta da scrivere.
- [ ] **Input minimo.** Preparare la sezione con destinatario, effetto, passi della variante,
  riferimenti delle prove, schede valide e lacune. Riutilizzare il contesto `docs` di
  [Codebase Map](../../plugins/codebase-map/contracts/context.toml) quando applicabile. Leggere
  solo gli intervalli necessari. Se mancano schede essenziali, proporre l'approfondimento mirato
  entro il budget. Il testo parziale resta leggibile se la persona rinuncia.
- [ ] **Stesura.** Applicare i criteri di Project Knowledge alla prosa. Usare il percorso delle
  [attività delegate](../../daodan/core/delegated_tasks/README.md) attraverso Mukade, con motore
  disattivato per impostazione iniziale. Definire schema e controllo della risposta. Una frase
  verificabile porta gli identificativi delle fonti ammesse. Verificare che esistano nella revisione
  e che la frase rispetti il grado della prova. Una citazione valida da sola non prova la frase.
  Segnalare le affermazioni prive di riscontro. Il modello non aggiunge archi o prove di esecuzione.
- [ ] **Validità e riuso.** Tenere separati l'identità della sezione e gli input che ne determinano
  il contenuto. A parità di lingua e metodo confrontare versioni di passi, archi, fonti, schede e
  lacune usate. Considerare anche aggiunte o rimozioni nell'insieme dei passi. Il numero di revisione
  da solo non invalida il testo. Riutilizzare le sezioni invariate e conservare quella precedente
  se la nuova fallisce. Mostrare avanzamento, motivo dell'interruzione e azione «Riprendi».
- [ ] **Persistenza.** Salvare le sezioni nel [file di progetto](#scrittura-nel-file-di-progetto).
  Prima di pubblicare confrontare le dipendenze con lo stato corrente. Se nel frattempo cambia
  una fonte o interviene una modifica manuale, trattenere il risultato e proporre un confronto.
  Aggiornare l'[inventario delle chiamate AI](../architecture/services/ai-touchpoints.md).

**Prova di uscita.** Con un motore simulato cambiare una sola fonte condivisa da due sezioni,
poi una scheda senza cambiare il codice. Verificare l'insieme esatto delle sezioni riesaminate.
Ripetere senza cambiamenti, con risposta tardiva, budget esaurito, annullamento, citazione estranea
e modifica manuale concorrente. Nessuna chiamata a input invariati e nessuna perdita di testo umano.

## 3 · Portare il rapporto nell'App e spiegare un finding

- [ ] **Consegna del rapporto.** Oggi [la fase finale](../../plugins/senior-review/skills/review-consolidation/SKILL.md)
  salva `final-report.json` quando si chiede la vista HTML. Consentire al chiamante di richiedere
  lo stesso record per l'App senza generare HTML. Conservare il Markdown autorevole. Allegare
  identità della review, base, candidato e riferimento verificabile allo snapshot quando disponibili.
  Conservare l'identificativo stabile di ciascun finding o assegnarlo alla consegna se manca.
  `F-01` dipende dall'ordinamento di `review_html.render` e serve solo alla lettura.
  Documentare il passaggio nel [contratto finale](../../daodan/review/contracts/final-report.toml).
- [ ] **Importazione.** Estrarre da [`review_html.py`](../../daodan/core/review_html.py) la lettura
  e il mascheramento comuni al rapporto e all'App. Validare il risultato finale
  e ciascun [finding](../../daodan/review/contracts/evidenced-finding.toml). Distinguere le consegne
  preliminari dei revisori. Usare `retained_findings`, preservando anche gli esiti contestati o
  non verificati e la causa. Non dedurre «verificato» dalla sola presenza del JSON finale.
- [ ] **Collegamenti.** Per un rapporto compatibile risolvere i riferimenti nelle prove del candidato
  e nei passi di quella mappa. Per un diff distinguere base e candidato. Un rapporto senza legame
  verificabile resta in lettura separata, con causa visibile e senza accesso automatico ai file.
  Nessun abbinamento per somiglianza fra titoli.
- [ ] **Interfaccia.** Aggiungere `review` alla navigazione e `review-screen.tsx` con elenco,
  lettura e inspector. Riusare il trasporto dell'App. Selezionare il finding anche dalla Guida.
  Distinguere «Nessuna review», «Copertura incompleta» e «Nessun finding mantenuto».
  Tenere visibili stato e controprove anche mentre Mxplain lavora. Registrare il rapporto e le
  spiegazioni compatibili con la revisione nel file di progetto.
- [ ] **Mxplain.** In `daodan/core/finding_explainer.py` preparare un solo finding con premessa,
  condizione, conseguenza, verifiche, prove citate e alternative. Riutilizzare le attività delegate.
  Richiedere dati strutturati con fonti, incertezze e limiti di ogni simulazione. Ricalcolare gli
  esempi con operazioni definite dall'applicazione. Mostrare solo dati validati in Sigrid.
  Riutilizzare la spiegazione finché finding, verdetto, prove, lingua e metodo restano identici.
- [ ] **Esportazione esplicita.** Produrre una pagina offline separata dalla GUI per quel finding.
  Applicare la [rubrica di Mxplain](https://github.com/acaprino/project-knowledge/blob/068e6be4e2852d522fd7d61ff174b3ee2470bf09/plugins/project-knowledge/skills/single-topic-explainer/references/verification-rubric.md)
  e il validatore dell'export. Preservare licenza e attribuzione per le risorse adattate.
  Usare un modello di pagina controllato, con dati resi inerti. Escludere le motivazioni personali
  dall'export predefinito. In caso di errore trattenere la pagina e lasciare intatta la review.

**Prova di uscita.** Confrontare rapporto, GUI ed export sullo stesso caso. Provare una premessa
contestata, un esito senza verificatore, dati mancanti, un riferimento fuori progetto, una stringa
sensibile e un valore calcolato errato. Aprire due volte la stessa spiegazione costa una generazione.
Il dato alterato non passa per misurato. Estendere [i test del report](../../tests/test_senior_review_html.py)
e aggiungere casi per la navigazione fra finding e passo.

## 4 · Registrare le scelte e riaprirle

- [ ] Associare ogni azione al progetto, alla review e all'identità stabile del finding consolidato.
  Una seconda importazione dello stesso risultato non duplica finding o decisioni. Se lo stesso
  identificativo arriva con prove diverse, conservare la versione precedente e segnalare la differenza.
- [ ] Salvare le [cinque azioni](../specs/proposed/guida-e-review.md#decisioni) con motivazione
  facoltativa, autore disponibile e data. Mostrare la cronologia e consentire una nuova scelta.
  Verdetto, stato di verifica e segnalazione della persona hanno campi e origini distinti.
  Non scrivere in `review_experience`, nelle scelte di rete o nei comandi autorizzati.
- [ ] Fra review diverse confrontare causa, condizione e identità dei riferimenti. Una corrispondenza
  certa mostra la scelta storica con la sua revisione. Prove mutate aprono un riesame. In caso
  ambiguo lasciare le scelte separate. Un finding scomparso resta nella storia.

**Prova di uscita.** Riordinare due finding, inserire un terzo più grave, cambiare la premessa,
poi rimuovere un finding. Verificare scelta e storico dopo ogni riapertura. Provare due scritture
simultanee e un salvataggio interrotto. Nessuna azione modifica il verdetto, avvia una correzione
o sopprime un controllo futuro.

## Scrittura nel file di progetto

Provare per prima la via senza modifiche al DDL. La tabella `technical_records` accetta un tipo e
un contenuto JSON. Aggiungere lettori e validatori specifici in
[`project_records.py`](../../daodan/core/project_records.py) solo quando entra il relativo incremento.

| Record proposto | Identità e dati da conservare |
| --- | --- |
| `guide_section` | Sezione, destinatario, lingua, testo, riferimenti e versioni delle dipendenze |
| `review_report` | Review, candidato, copertura, lacune e finding consolidati con identità stabili |
| `finding_explanation` | Review e finding, lingua, versione del metodo, dati esplicativi verificati e fonti |
| `finding_decision` | Review e finding, scelta e motivazione. Le versioni successive conservano la storia |

Usare [`project_file.commit`](../../daodan/core/project_file.py) con `expected_head` e le revisioni
`import` o `manual` appropriate. Il modello lavora fuori dalla transazione. Se la revisione corrente
è cambiata, rileggere i dati e confrontarli. Mai sovrascrivere una scelta con un risultato tardivo.
Alla rianalisi `_delta` chiude gli oggetti assenti dalle righe in arrivo. Conservare esplicitamente
i record gestiti dall'App durante la riconciliazione e verificare separatamente quali sono ancora attuali.
Provare il passaggio sia dall'App sia da una pubblicazione CLI o MCP.

I record custodiscono testo e riferimenti ridotti, senza sorgenti completi, prompt o HTML attivo.
Rivalidare forma, dimensione e riferimenti anche alla riapertura. Se servisse cambiare lo schema,
isolare la modifica secondo [l'ADR sul formato](../adr/2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md).
Un aumento di versione renderebbe illeggibili i file precedenti, incluse le modifiche manuali.

## Verifica e rilascio

**Regola di decisione proposta prima delle misure.** Confrontare sui due progetti il percorso
attuale e quello nuovo, sulla stessa revisione e con le stesse domande. Per la guida misurare se
la persona trova azione, effetto, fonte e limite della prova. Per la review verificare se distingue
un effetto osservato da un'ipotesi e sa indicare quale prova cambierebbe la scelta. La scelta finale
resta libera. Registrare errori, tempo, richieste e token effettivi quando disponibili, separando
prima lettura e riuso. Una quantità sconosciuta resta tale.

Per valutare la stesura automatica, confrontarla con la guida locale sugli stessi compiti.
Raccomandarla solo se le risposte sono almeno altrettanto corrette e su entrambi i progetti
si riduce il tempo necessario o il consumo complessivo di token, incluse le domande successive.
Un riferimento errato, una certezza inventata, una scelta persa o l'esposizione di un dato protetto
bloccano la funzione interessata. Nessun risultato è ancora misurato.

- [ ] Per ogni incremento provare motore spento, annullamento, cambio progetto durante l'attesa
  e riapertura offline. Applicare il [mascheramento](../architecture/services/secrets-and-masking.md)
  prima dell'invio, del salvataggio e della condivisione. Se il controllo manca, trattenere il testo.
- [ ] Aggiungere i casi di conservazione ai [test del file](../../tests/test_codebase_map_project_file.py)
  e della [riconciliazione](../../tests/test_codebase_map_project_rows.py). Tenere leggeri i controlli
  di `develop`. Verificare nel [percorso browser di release](../../viewer/test/browser.mjs) le due viste,
  tastiera, schermo stretto, ritorno al passo, errori e recupero.
- [ ] Usare i dati del corpus e risposte simulate per le prove ripetibili. Le esecuzioni del progetto
  analizzato restano in Kiri. Prove a pagamento solo su richiesta. Aggiornare documentazione e stato
  della roadmap con i risultati effettivi di ogni incremento.
