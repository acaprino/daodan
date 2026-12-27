# Daodan · Analisi in due passate e revisione con IA

**Specifica architetturale proposta · v0.1 · 27 dicembre 2026**

Riferimento per il codice esistente · [`develop` a 6c28eb5c](https://github.com/acaprino/daodan/commit/6c28eb5c46c6f283659771fc6fa93a9ba9af807a)

**Obiettivo.** Daodan costruisce una prima rappresentazione del progetto con gli strumenti. Nella seconda passata può verificare, completare e correggere il risultato di ogni passo alla luce di tutto ciò che ha già raccolto. Alla fine riconcilia i risultati tra loro e produce una mappa con prove, deduzioni e lacune distinguibili.

**Esempio.** Nel negozio Cedar il passo 4 riconosce il sito pubblico. Il passo 6 trova anche le pagine di amministrazione e il 7 registra che si aprono dalla radice del progetto. Durante la seconda passata il passo 4 può recuperare il pannello omesso e associarlo all’avvio giusto. Nel consolidamento finale Daodan ricostruisce quali operazioni del pannello raggiungono il servizio ordini e quali restano da verificare.

**Indice**

1. [Perimetro e decisioni](#1-perimetro-e-decisioni)
2. [Sequenza di esecuzione](#2-sequenza-di-esecuzione)
3. [Revisione intermedia e consolidamento finale](#3-due-contratti-per-due-scopi)
4. [Matrice dei nove passi](#4-applicazione-ai-nove-passi)
5. [Organizzazione del codice e responsabilità](#5-organizzazione-del-codice-e-responsabilità)
6. [Protocollo di comunicazione](#6-protocollo-di-comunicazione)
7. [Esempio completo con richieste e risposte JSON](#7-esempio-completo--il-pannello-ordini-di-cedar)
8. [Convalida, pubblicazione e riuso](#8-convalida-pubblicazione-e-riuso)
9. [Verifica e criteri di adozione](#9-verifica-e-criteri-di-adozione)
10. [Ordine di adozione proposto](#10-ordine-di-adozione-proposto)

## 1. Perimetro e decisioni

La specifica riguarda l’analisi completa dei nove passi. Oggi, con un profilo configurato, i passi 4, 6, 7 e 8 possono già interrogare un modello durante l’analisi. Le due passate, i contratti di revisione qui illustrati e la loro attivazione selettiva sono una proposta di evoluzione.

- **La prima passata produce il riferimento di confronto.** Ogni risultato conserva la revisione del progetto, la provenienza e la copertura effettiva.
- **La revisione intermedia ha valore autonomo.** Una correzione del passo è utile anche quando nessun passo successivo ne cambia il comportamento.
- **Il consolidamento finale riguarda il sistema.** Correla i risultati dei diversi passi e mette in evidenza i conflitti ancora aperti.
- **L’IA è facoltativa.** Ogni passo può avere zero, uno o più compiti, intermedi, finali o entrambi. Ogni richiesta al modello transita da Mukade.
- **Le prove restano consultabili.** Una proposta accettata può cambiare la vista usata dal consumatore. Il dato originale, la motivazione e la precedente attribuzione restano disponibili.

## 2. Sequenza di esecuzione

```text
Passata 1 · strumenti, nessuna inferenza
    1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9
    └── risultati, osservazioni e lacune della stessa revisione ──┐
                                                               │
Passata 2 · strumenti e revisioni selettive                      ↓
    per ogni passo, nell’ordine della pipeline
        riusa o ricalcola il risultato degli strumenti
        esamina le prove disponibili da entrambe le passate
        esegui le revisioni intermedie pertinenti
        valida e pubblica il risultato per i consumatori
    al termine
        consolida le relazioni tra passi sulla vista stabilizzata
        pubblica la mappa, le lacune e il confronto con la passata 1
```

### 2.1 Prima passata

L’orchestratore disabilita tutte le chiamate al modello, incluse quelle degli adattatori dedicati e del grafo. Esclude anche le proposte IA rimaste in cache da analisi precedenti. Conserva le scelte esplicite della persona, registrandole separatamente dai risultati automatici.

I primi due passi acquisiscono inventario e sorgenti. I successivi rispettano dipendenze, perimetro, autorizzazioni e regole di arresto della pipeline. Il passo 7 osserva soltanto ciò che è consentito eseguire in Kiri. Un risultato parziale conserva la sua causa. Una prova mancante lascia aperta la domanda.

La passata si chiude con una vista immutabile dei prodotti disponibili e dei relativi identificativi di revisione. Daodan può conservarla per riferimento, senza duplicare i dati voluminosi.

### 2.2 Seconda passata

Per ogni passo l’orchestratore distingue tre fonti.

| Fonte | Uso ammesso |
| --- | --- |
| Risultato degli strumenti del passo corrente | Oggetto della verifica. Si riusa se ancora valido secondo il contratto del passo. |
| Prima passata, inclusi i passi successivi | Contesto per formulare e verificare ipotesi. Ogni prova conserva le dipendenze che ne determinano la validità. |
| Risultati già validati nella seconda passata | Input aggiornati per i consumatori che il contratto autorizza a usarli. |

L’orchestratore verifica la validità delle prove, applica prima gli incroci deterministici disponibili e seleziona le domande residue. Un compito può controllare anche un risultato apparentemente completo, per esempio confrontandolo con una prova indipendente. L’assenza di una lacuna esplicita non esclude la revisione.

Il passo pubblica la propria vista consolidata prima di passare al successivo. Si ricalcolano soltanto i prodotti interessati, rispettando le regole di riuso esistenti, comprese le verifiche che devono sempre essere eseguite. Le dipendenze tra prodotti determinano cosa cambia.

**Esempio.** La prima passata collega un import a un pacchetto del modulo A. Se nella seconda cambia il confine fra A e B, il riferimento nel sorgente può restare valido mentre la sua attribuzione va ricalcolata. Fino a quel controllo l’attribuzione precedente resta visibile come storica.

### 2.3 Chiusura della seconda passata

Il consolidamento finale legge una revisione stabile dei risultati validati. Può completare la mappa, spiegare conflitti e registrare richieste di verifica. Un rilievo che richieda nuovi input, comandi o osservazioni resta pendente con il passo responsabile e la prova mancante. Non si apre automaticamente una terza passata.

Senza profilo IA, la vista degli strumenti rimane utilizzabile. Nelle analisi parziali si rispettano i passi selezionati. Un compito privo di prerequisiti registra la lacuna senza ampliare da sé il perimetro.

## 3. Due contratti per due scopi

| Aspetto | Revisione intermedia | Consolidamento finale |
| --- | --- | --- |
| Domanda | Il risultato di questo passo è corretto, completo e coerente? | Quali responsabilità, relazioni e flussi emergono dai risultati combinati? |
| Input | Prodotto corrente, riferimenti di confronto, prove pertinenti anche da passi successivi della prima passata, eventuali contestazioni | Vista stabilizzata, osservazioni, provenienza, cambiamenti rispetto alla prima passata, contraddizioni e lacune residue |
| Istruzioni | Controllare elementi identificabili, cercare omissioni, motivare ogni modifica e chiedere la prova mancante quando disponibile | Correlare entità fra passi, distinguere percorsi possibili e osservati, spiegare divergenze e delimitare le conclusioni |
| Risultato | Conferma motivata, integrazione, deduzione, correzione, contestazione o incertezza per singolo elemento | Relazioni motivate, sintesi funzionali, conflitti, copertura e verifiche ancora necessarie |
| Controllo | Identità, revisione, pertinenza delle prove, coerenza con il dominio, effetti ammessi | Esistenza e direzione dei collegamenti, continuità del percorso, compatibilità fra fonti e grado di prova |
| Destinatari | Vista del passo e consumatori autorizzati | Mappa, schede, flussi, spiegazioni e rapporto delle lacune |

### Che cosa significa correggere

**Esempio.** Se il modello propone che una dipendenza appartenga al modulo di test, Daodan verifica le dichiarazioni, i percorsi e l’indice. Se le prove confermano l’attribuzione, la vista aggiornata indica il modulo di test e conserva quella precedente. Se due moduli restano plausibili, la mappa espone il conflitto.

| Azione del modello | Decisione di Daodan |
| --- | --- |
| Confermare | Registra l’accordo e le prove. Il solo accordo del modello non aumenta il grado di certezza. |
| Integrare | Controlla l’identità dell’elemento mancante, evita duplicati e verifica la relazione proposta. |
| Ampliare | Espone una deduzione motivata, distinguendola da un fatto dichiarato o osservato. |
| Correggere | Richiede il valore precedente, il valore proposto e le prove discriminanti. Il proprietario del dato valida la sostituzione nella vista. |
| Contestare | Conserva il dato contestato, la prova contraria e il motivo del disaccordo. |
| Segnalare incertezza | Registra ciò che manca e l’eventuale strumento in grado di verificarlo. |
| Chiedere approfondimenti | Richiede prove ammesse dal contratto. Daodan decide quali recuperare, con quali limiti e quando fermarsi. |

Un errore del lettore deterministico richiede una correzione del lettore o una nuova verifica da parte dello strumento competente. Una risposta IA non può cambiare il contenuto acquisito di un file, un’osservazione, un’autorizzazione, una versione risolta o un verdetto di sicurezza.

## 4. Applicazione ai nove passi

Le tabelle indicano i compiti candidati. Ciascuna riga identifica il passo responsabile dei dati. L’orchestratore decide se attivare un compito. Il riconoscimento di base, l’indicizzazione e il controllo delle dipendenze restano deterministici.

### 4.1 Revisioni intermedie

| Passo | Prove e istruzione | Risultato ammesso e controllo |
| --- | --- | --- |
| 1 · Elenco file | Confrontare inventario, esclusioni e riferimenti a file mancanti. | Segnalare incongruenze di perimetro. Il lettore verifica l’esistenza e rispetta le esclusioni. Nessuna chiamata dedicata prevista inizialmente. |
| 2 · Lettura codice | Confrontare errori di lettura, simboli e riferimenti irrisolti. | Localizzare una lacuna da riesaminare con il parser competente. Nessuna ricostruzione di codice assente. Nessuna chiamata dedicata prevista inizialmente. |
| 3 · Stack | Confrontare dichiarazioni, dipendenze risolte e usi indicizzati. Distinguere le tecnologie rilevate dal ruolo che svolgono. | Segnalare un conflitto da riesaminare al passo 4. Il passo 3 conserva `stack.json` e rimane senza chiamate proprie. |
| 4 · Moduli e interfacce | Verificare confini, ruoli, tecnologie e UI con manifesti, indice, ingressi e osservazioni. | Proporre attribuzioni e bersagli con prove. Verificare separatamente build, test e avvio. Un’omissione preserva le opzioni esistenti. |
| 5 · Collegamento chiamate | Confrontare candidati statici e tracce della prima passata. | Formulare un’ipotesi sui casi ambigui da verificare nei passi 6–8. Il grafo prodotto dall’indicizzatore rimane distinto dalle ipotesi. |
| 6 · Punti di ingresso | Interpretare registrazioni, gestori e destinazioni ambigue con i riferimenti del codice. | Proporre una regola o un candidato. Daodan ne verifica i riferimenti e prova la regola sugli ingressi pertinenti. |
| 7 · Avvio e osservazione | Esaminare piano di base, avvii mancanti, selezioni e diagnostica mascherata. | Proporre comandi o correzioni. Un nuovo comando richiede selezione. Solo Kiri può produrre una nuova osservazione. |
| 8 · Grafo | Verificare relazioni locali mancanti o in conflitto con indici e osservazioni. | Proporre collegamenti e regole con estremi esistenti, direzione e prove controllabili. |
| 9 · Dipendenze | Confrontare copertura, versioni e identificativi mancanti con i prodotti a monte. | Segnalare al passo proprietario il dato mancante. Il catalogo e il motore delle versioni determinano il verdetto. Nessuna chiamata propria. |

### 4.2 Consolidamenti finali

Un solo compito finale può coprire più righe. Le domande seguenti si formulano dopo la stabilizzazione delle viste.

| Prove di partenza | Istruzione finale | Risultato per la persona |
| --- | --- | --- |
| 1 · Inventario ed esclusioni | Collegare le parti escluse alle funzionalità che dipendono da esse. | Limiti del perimetro che incidono sulla mappa. |
| 2 · File e simboli leggibili | Individuare quali percorsi si interrompono per errori di lettura. | Spiegazione della copertura incompleta. |
| 3 · Tecnologie e dichiarazioni | Correlare stack, moduli e uso osservato. | Ruoli di sviluppo, build, test e produzione con fonti. |
| 4 · Moduli e UI | Ricostruire responsabilità e relazioni tra interfacce, componenti e servizi. | Schede funzionali, attribuzioni contese e interfacce ancora da esplorare. |
| 5 · Chiamate | Riconciliare risoluzione statica, alternative e percorsi osservati. | Destinazioni dimostrate, possibili o irrisolte. |
| 6 · Ingressi | Collegare azioni, rotte, eventi e gestori ai flussi. | Ingressi coperti e percorsi privi di conferma. |
| 7 · Osservazioni | Confrontare quanto atteso, avviato e realmente raggiunto. | Funzioni esercitate, ostacoli e verifiche pendenti. |
| 8 · Grafo | Controllare la continuità dei flussi fra moduli e spiegare le responsabilità del sistema. | Mappa consolidata e schede con riferimenti navigabili. |
| 9 · Dipendenze | Contestualizzare i risultati del controllo nei moduli e nei flussi interessati. | Spiegazione con riferimenti al verdetto originale. L’assenza di una traccia non esclude un rischio. |

## 5. Organizzazione del codice e responsabilità

Il disegno riusa il [contratto della pipeline](https://github.com/acaprino/daodan/blob/6c28eb5c46c6f283659771fc6fa93a9ba9af807a/docs/specs/pipeline-contract.md) e il [protocollo dei compiti IA](https://github.com/acaprino/daodan/blob/6c28eb5c46c6f283659771fc6fa93a9ba9af807a/docs/architecture/services/ai-task-protocol.md). I nomi di nuovi compiti e campi negli esempi sono proposti.

| Responsabile | Compito |
| --- | --- |
| Orchestratore in `daodan/core/pipeline/` | Seleziona passata, passi e modalità. Tiene separati gli input di riferimento e la vista corrente. Gestisce dipendenze, arresto e pubblicazione. |
| Produttore deterministico | Raccoglie i fatti con gli strumenti ufficiali. Ricalcola ciò che serve e descrive la copertura. |
| Compito di dominio | Definisce ammissibilità, dati, istruzioni, schemi versionati, richieste aggiuntive, controlli delle citazioni e regola di arresto. |
| Esecutore comune in `daodan/core/delegated_tasks/` | Fornisce `ask(system, schema, text)`, applica la mascheratura e i controlli strutturali, gestisce riuso, annullamento, errori e metriche. |
| Adattatore del motore in `daodan/core/engines.py` | Comunica esclusivamente con Mukade. Gestisce il trasporto e gli eventuali nuovi tentativi. |
| Consumatore del risultato | Verifica che la proposta sia ancora applicabile, decide come rappresentarla e quali prodotti rivalutare. |

### Una sola definizione per ogni contratto

Registrare i compiti per **passo, funzione, modalità e versione**. Tenere vicini al dominio lo schema locale, lo schema inviato, lo schema di risposta, le istruzioni e i test. Creare moduli separati quando le due modalità hanno controlli o dipendenze distinti.

```text
daodan/core/
  pipeline/                  ordine, revisioni, dipendenze
  delegated_tasks/           esecutore e registro comuni
    ...                      compiti già presenti
    ui_review.py             proposta per la revisione intermedia
    ui_consolidation.py      proposta per il consolidamento finale
  ui_context.py              adattatore e mascheratura per file
  graph_consolidation.py     regole e controlli del grafo
  engines.py                 trasporto tramite Mukade
daodan/ui/                   contratto UI autonomo
```

Per ogni compito documentare il consumatore, le condizioni di attivazione, le prove consentite, gli esempi di ogni turno, i limiti, la validazione, l’effetto dell’astensione e il criterio di efficacia. Riutilizzare le responsabilità già presenti in `given`, `asked`, `check` ed `ensure`. Il pacchetto autonomo `daodan.ui` mantiene l’indipendenza da `daodan.core`.

## 6. Protocollo di comunicazione

Il contratto `daodan/analysis/v1` regola l’invocazione dei passi. Il dialogo qui descritto riguarda Daodan che interroga un modello. La chiamata comune passa da `engine.run` a `mukade ask --json`. L’adattatore legge `mukade.ask/1` e consegna al compito l’oggetto controllato o una causa di mancata risposta.

### 6.1 Dati locali e dati trasmessi

| Sede | Contenuto |
| --- | --- |
| Locale, gestito da Daodan | Identificativo di analisi, passata, revisione, compito, modalità, versioni, profilo, limiti, autorizzazioni e corrispondenza fra identificativi e prove originali. |
| Istruzione di sistema | Obiettivo del turno, operazioni ammesse, condizioni di astensione e regole sulle citazioni. Proviene dal codice del compito. |
| Richiesta mascherata | Domanda, soggetti ammessi, valori da controllare, prove numerate, lacune ed eventuali riferimenti richiedibili. |
| Risposta del modello | Risultato tipizzato del compito oppure richiesta motivata di ulteriore contesto previsto dal contratto. |
| Esito locale | Risposta validata, esito per elemento, provenienza, modifiche ammesse, cause degli scarti e costi disponibili. |

La disponibilità dell’intera prima passata è una proprietà di Daodan. A Mukade arriva solo il contesto pertinente al turno. Tutti i contenuti del progetto, inclusi nomi, commenti e log, sono dati non fidati. Mascherare per file prima di ritagliare il testo quando il percorso conta, poi verificare il pacchetto completo a ogni turno. Se il controllo fallisce, bloccare l’invio.

### 6.2 Turni e regole di arresto

1. Il compito prepara la domanda e verifica che le prove possano sostenere almeno un esito utile. Se uno strumento risolve già la domanda, registra il risultato localmente.
2. L’esecutore convalida il pacchetto, applica i limiti e interroga Mukade in isolamento, senza accesso diretto del modello al progetto o agli strumenti.
3. Il modello può rispondere, astenersi o chiedere altre prove fra quelle offerte. L’adattatore traduce gli stati nel formato del singolo compito.
4. Daodan verifica identità, perimetro e disponibilità. Può allegare nuove prove o richiedere un approfondimento allo strumento competente entro le autorizzazioni esistenti. Ogni richiesta di nuova esecuzione segue le regole del passo 7.
5. Il compito chiude il dialogo quando riceve un esito terminale, non ottiene nuove prove, raggiunge un limite o riceve un annullamento. Conserva gli esiti indipendenti già validi e segnala le domande rimaste aperte.

I limiti di turni, dimensioni, durata e costo sono definiti per compito prima dell’esecuzione. Un nuovo tentativo di trasporto ripete la stessa richiesta. Un turno ulteriore contiene informazioni nuove. Entrambi concorrono al consumo registrato. È vietato ripetere una domanda immutata per ottenere un verdetto preferito.

## 7. Esempio completo · Il pannello ordini di Cedar

**Esempio.** Cedar avvia due app dallo stesso workspace. Il piano contiene già un avvio per il pannello ordini, ma il rilevatore lo ha classificato come documentazione. L’osservazione della prima passata consente di riesaminare questa attribuzione. I dati seguenti sono fittizi. I JSON illustrano i contenuti applicativi proposti, prima della codifica di trasporto.

### 7.1 Revisione intermedia del passo 4

**Istruzione.** Verifica il tipo di interfaccia e il collegamento al comando esistente. Distingui la radice dell’app dalla directory di esecuzione. Cita le prove che distinguono un’app da un esempio o dalla documentazione. Se manca una prova, chiedila fra quelle offerte o dichiara l’incertezza. Conserva gli altri bersagli.

**Prima richiesta di Daodan**

```json
{
  "contract": "ui.review/v1",
  "question": "q4",
  "subject": {"id": "admin", "root": "apps/admin", "kind": "docs"},
  "evidence": [
    {"id": "e1", "step": 4, "start": "s2", "cwd": ".", "workspace": "apps/admin"},
    {"id": "e2", "step": 6, "module": "admin", "page": "/orders"}
  ],
  "available": [{"ref": "r7", "kind": "observed_controls", "start": "s2"}]
}
```

**Richiesta di approfondimento del modello**

```json
{
  "question": "q4",
  "status": "need_context",
  "requests": [{"ref": "r7", "reason": "distinguish_app_from_docs"}]
}
```

Daodan controlla che `r7` appartenga alla domanda e che l’osservazione sia ancora valida. In questo esempio il contratto consente un solo approfondimento. Il secondo turno ripete il contesto necessario e aggiunge la prova mascherata. Il modello non legge direttamente il registro degli avvii.

**Seconda richiesta di Daodan**

```json
{
  "contract": "ui.review/v1",
  "question": "q4",
  "subject": {"id": "admin", "root": "apps/admin", "kind": "docs"},
  "evidence": [
    {"id": "e1", "step": 4, "start": "s2", "cwd": ".", "workspace": "apps/admin"},
    {"id": "e2", "step": 6, "module": "admin", "page": "/orders"},
    {"id": "e3", "step": 7, "start": "s2", "page": "/orders",
     "controls": ["Filtra ordini", "Apri ordine"], "event": "order_opened"}
  ],
  "available": []
}
```

**Risposta intermedia**

```json
{
  "question": "q4",
  "status": "proposal",
  "subject": "admin",
  "action": "correct",
  "field": "kind",
  "before": "docs",
  "after": "app",
  "start": "s2",
  "evidence": ["e1", "e2", "e3"]
}
```

**Controllo.** Daodan verifica che il soggetto sia ancora classificato come `docs`, che il comando corrisponda al workspace e che pagina e azione siano attribuibili allo stesso avvio. Il tipo `app` rimane un’interpretazione attribuita al modello. Il gesto registrato resta un’osservazione. Se l’avvio serve anche un esempio indistinguibile, la correzione resta da verificare.

### 7.2 Consolidamento finale della stessa interfaccia

**Istruzione.** Ricostruisci l’operazione dal controllo al servizio usando gli identificativi forniti. Specifica fin dove arriva la traccia e quali collegamenti sono soltanto possibili. Segnala il primo tratto privo di prova. Non proporre comandi o modifiche ai moduli.

**Richiesta finale di Daodan**

```json
{
  "contract": "ui.consolidation/v1",
  "question": "q8",
  "subject": {"id": "admin", "kind": "app", "origin": "review:q4"},
  "evidence": [
    {"id": "e4", "step": 7, "trace": "t1", "from": "admin.open", "to": "client.load"},
    {"id": "e5", "step": 7, "trace": "t1", "from": "client.load", "to": "GET /orders/{id}"},
    {"id": "e6", "step": 6, "route": "GET /orders/{id}", "handler": "orders.read"}
  ],
  "gaps": ["server_execution_unobserved"]
}
```

**Risposta finale**

```json
{
  "question": "q8",
  "status": "proposal",
  "flow": "Apertura di un ordine",
  "links": [
    {"from": "admin.open", "to": "client.load", "evidence": ["e4"]},
    {"from": "client.load", "to": "GET /orders/{id}", "evidence": ["e5"]},
    {"from": "GET /orders/{id}", "to": "orders.read", "evidence": ["e6"]}
  ],
  "open_checks": [{"target": "orders.read", "missing": "server_execution"}]
}
```

**Controllo.** Daodan ricostruisce il grado di prova di ogni tratto dagli originali. I primi due condividono la traccia `t1`. Il terzo è una registrazione di rotta. La mappa mostra la richiesta di apertura dell’ordine inviata dal pannello e il gestore dichiarato dal servizio. L’esecuzione del gestore resta da verificare.

La risposta intermedia aggiorna un attributo del componente. La risposta finale descrive un flusso tra componenti. Invertire i due schemi deve produrre uno scarto prima di modificare la vista.

## 8. Convalida, pubblicazione e riuso

Per ogni elemento conservare localmente soggetto, domanda, modalità, revisione, valore iniziale, proposta, riferimenti, esito, motivazione e consumatori interessati. Risolvere gli identificativi contro le prove concesse a quella domanda. Due citazioni concordi non sostengono una contestazione solo perché sono due.

| Evento | Comportamento richiesto |
| --- | --- |
| Proposta valida e pertinente | Pubblicare nella vista ammessa dal contratto. Una deduzione resta identificabile come tale. |
| Astensione esplicita | Conservare il risultato disponibile e il motivo dell’incertezza. |
| Risposta parziale o elemento omesso | Convalidare gli elementi indipendenti. Registrare gli identificativi rimasti senza risposta. Il silenzio non prova un’assenza. |
| Citazione esterna, duplicato, soggetto estraneo o contraddizione | Scartare l’effetto dell’elemento, registrare la causa e preservare la prova originale. |
| Risposta troncata o struttura principale illeggibile | Chiudere il turno come inutilizzabile. Conservare solo esiti già convalidati nei turni precedenti secondo il contratto. |
| Motore assente, errore, blocco di riservatezza o limite raggiunto | Distinguere le cause. Conservare i risultati indipendenti e rendere visibili le lacune. |
| Annullamento della persona | Fermare i turni e il lavoro restante. Non pubblicare risultati incompleti come definitivi. |

**Esempio.** Se il modello propone `kind: cli` e `runnable: false`, la risposta originale resta consultabile. La variante proposta mantiene il modulo tra quelli da esaminare e segnala il conflitto. Le proposte di test per una libreria seguono un criterio separato dall’avvio autonomo.

**Riuso.** La chiave comprende modalità, versione del compito, schemi, istruzioni, profilo e modello noto, prove effettive, limiti e versione del validatore. Esclude i segreti. Una prova aggiunta al passo 6 può rendere superata una classificazione del passo 4. Registrare la causa del ricalcolo ed evitare una seconda chiamata quando le prove pertinenti sono identiche. Fallimenti e risposte parziali seguono le regole di validità del rispettivo compito.

**Conflitti.** La risposta più recente non prevale automaticamente. Una proposta che contraddice una prova verificata richiede una verifica del proprietario. Se il conflitto rimane, si mostrano le alternative. L’IA non può autorizzare traffico, modificare le versioni degli strumenti, approvare esecuzioni o promuovere una semplice menzione a connessione osservata.

## 9. Verifica e criteri di adozione

### Prove prima di nuove chiamate

| Caso | Esito atteso |
| --- | --- |
| Prima passata con profilo configurato e cache IA popolata | Zero chiamate al modello e nessuna proposta precedente usata come fatto di partenza. |
| Correzione del passo 4 senza effetti a valle | La vista del passo migliora, con valore precedente e prova conservati. Nessun ricalcolo superfluo. |
| Due app avviate dalla stessa radice, risposta vuota o parziale | Nessuna app già esplorabile viene esclusa per omissione. Restano visibili le pagine osservate. |
| Richiesta di una prova estranea o ripetuta | Nessuna divulgazione. Il dialogo si ferma se manca nuovo contesto utile. |
| Input modificato, schema o profilo cambiato | Una risposta superata non viene applicata alla nuova revisione. |
| Ruolo incompatibile con l’avviabilità | Il conflitto è visibile, i comandi di base e le opportunità di test sono preservati. |
| Menzione di servizio classificata come candidata | Nessun nuovo permesso di rete e nessuna connessione dichiarata osservata. |
| Traccia client senza evento del server | La mappa distingue la richiesta inviata dal gestore effettivamente eseguito. |
| Risultato finale in conflitto con una revisione locale | Si registra la verifica pendente senza riscrivere gli originali o avviare un ciclo automatico. |

### Come misurare il contributo dell’IA

Confrontare le stesse revisioni, gli stessi strumenti, le stesse autorizzazioni e obiettivi indipendenti. Distinguere il risultato degli strumenti, il risultato ottenibile incrociando i dati deterministici di tutti i passi e il contributo ulteriore delle due modalità IA. Questo confronto aggiuntivo appartiene solo al benchmark.

- **Qualità locale.** Errori presenti, presentati e correggibili, correzioni verificate, omissioni recuperate, false aggiunte, false contestazioni e copertura dei controlli.
- **Qualità globale.** Flussi verificati in più, collegamenti infondati, contraddizioni risolte, osservazioni perse e lacune ancora aperte.
- **Costo e affidabilità.** Turni, tentativi, riusi, durata, caratteri, token e costo quando disponibili. Indicare come ignoto ciò che Mukade non comunica. Separare il tempo di Kiri.
- **Decisione.** Fissare prima di ogni prova le soglie del compito, i controlli negativi e i motivi di arresto. Mostrare guadagni e perdite per progetto. Una risposta corretta deve poter superare il validatore con le prove realmente inviate.

**Esempio.** Nel [campione storico di Stack Review](https://github.com/acaprino/daodan/blob/6c28eb5c46c6f283659771fc6fa93a9ba9af807a/benchmarks/stack-review/README.md#which-errors-reach-the-model), su 132 errori uno solo è arrivato al modello e nessuno era correggibile. Su NormCap, il ricalcolo effettuato sui [dati della corsa del 26 dicembre](https://github.com/acaprino/daodan/actions/runs/51933760359) mostra che l’incrocio tra dichiarazioni e riferimenti del passo 5 recupera 6 omissioni su 14 senza modello. Il risultato riguarda un solo progetto Python. Per D21.2 servono almeno due progetti migliorabili rispetto alla base. Si propone di verificare anche il vantaggio rispetto all’incrocio deterministico prima di ripetere l’inferenza.

## 10. Ordine di adozione proposto

1. **Rendere confrontabili le passate.** Isolare il risultato senza IA, la provenienza delle prove e le modifiche della seconda passata. Verificare che disattivare l’IA ripristini la vista di riferimento.
2. **Condividere un turno tramite Mukade.** Riprodurre le risposte registrate nei diversi adattatori e verificare mascheratura, annullamento, risposte parziali e diagnostica.
3. **Provare entrambe le modalità su una UI.** Verificare il caso Cedar con risposte simulate, quindi misurare su progetti con zero, una e più interfacce. Separare il riconoscimento dall’esecuzione in Kiri.
4. **Valutare ogni altro compito separatamente.** Per `runnable` separare classificazione e scelta delle attività. Per `stack_review` verificare prima le prove indicizzate. Per `hosts` distinguere il ruolo del file dalla destinazione e coordinarsi con il lavoro I2 del passo 6.

Restano da fissare per ciascun compito il budget numerico, le soglie di adozione e l’attivazione predefinita. Il completamento del protocollo comune non comporta l’attivazione automatica delle integrazioni.

## Riferimenti

- [Roadmap · IA nei nove passi](https://github.com/acaprino/daodan/blob/6c28eb5c46c6f283659771fc6fa93a9ba9af807a/docs/roadmap.md#ia-nei-nove-passi)
- [Contratto dei nove passi](https://github.com/acaprino/daodan/blob/6c28eb5c46c6f283659771fc6fa93a9ba9af807a/docs/specs/pipeline-contract.md#the-nine-steps) e [registro della pipeline](https://github.com/acaprino/daodan/blob/6c28eb5c46c6f283659771fc6fa93a9ba9af807a/daodan/core/pipeline/__init__.py)
- [Protocollo IA](https://github.com/acaprino/daodan/blob/6c28eb5c46c6f283659771fc6fa93a9ba9af807a/docs/architecture/services/ai-task-protocol.md) e [inventario delle chiamate](https://github.com/acaprino/daodan/blob/6c28eb5c46c6f283659771fc6fa93a9ba9af807a/docs/architecture/services/ai-touchpoints.md#inventory)
- [Proposta di condivisione della singola chiamata](https://github.com/acaprino/daodan/blob/6c28eb5c46c6f283659771fc6fa93a9ba9af807a/docs/adr/2026-12-27-share-structured-model-calls-across-analysis-tasks.md)
- [Proposta di comando e autorizzazione all’esecuzione](https://github.com/acaprino/daodan/blob/6c28eb5c46c6f283659771fc6fa93a9ba9af807a/docs/adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
- [Piano I2 · Indirizzi e connessioni](https://github.com/acaprino/daodan/blob/6c28eb5c46c6f283659771fc6fa93a9ba9af807a/docs/plans/indirizzi-e-connessioni.md#L139-L155)
- [Misure e prove mancanti per le quattro integrazioni del passo 4](../../roadmap.md#come-misurare-il-passo-4)
