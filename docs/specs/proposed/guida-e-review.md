# Guida del progetto e decisioni di review

[Specifiche](../README.md#proposed) · [Piano di implementazione](../../plans/guida-e-review.md) · [Obiettivi del prodotto](../../product-brief.md)

**Stato · Proposta.** A fine analisi la persona può leggere come funziona il progetto, seguire un
percorso fino al codice e vedere dove si fermano le prove. Se una review segnala un problema, può
capirne le conseguenze, confrontare le alternative e motivare una scelta.

## Un percorso completo

In [Robot Shop](../../../examples/robot-shop/system.json) il cliente aggiunge un prodotto. In
**Panoramica → Flussi → Leggi la guida** trova i sette passaggi, dal pulsante al carrello condiviso.
Al sesto vede dove il servizio salva il carrello e restituisce la risposta
(`cart/server.js:197–199`). Al settimo vede dove la pagina la assegna a `currentUser.cart`
(`web/static/js/controller.js:208`). Può aprire il passo in **Grafo** o, se ha i sorgenti,
in **Codice** e tornare al punto da cui era partito.

Supponiamo che una modifica sostituisca `res.json(cart)` con `res.json({ cart })` e che la review
la segnali. **Esamina il finding → Spiegami con Mxplain** confronta le due risposte. Il messaggio
«Added to cart» può apparire in entrambi i casi. Dopo la modifica il totale si trova un livello più
in basso di quello letto dal menu. La persona sceglie **Verificare prima** e annota la prova da fare.

La modifica è [un esempio ipotetico](../../../README.md). La mappa di riferimento deriva dal sorgente.
La simulazione illustra il rischio. Per verificare l'effetto sul negozio occorre aggiungere due volte
Stan da 67 € a un carrello vuoto e controllare che il menu mostri prima 67 € e poi 134 €.

## Dove entra nel flusso di Daodan

Oggi l'App, dopo un passaggio concluso in stato `fresh`, cerca i collegamenti, tenta la mappa di
sistema e registra il risultato disponibile. Il [file di progetto](../project-file.md) conserva
anche le schede dei simboli e dei flussi. [Senior Review](../../../plugins/senior-review/README.md)
produce un rapporto separato. La vista **Esplorazione** segue l'interazione con l'app analizzata.

La proposta aggiunge due viste alla stessa finestra. Mantiene i [nove passi](../pipeline-contract.md)
e lascia invariato il significato di **Esplorazione**.

| Quando | Risultato per la persona | Lavoro aggiuntivo |
| --- | --- | --- |
| La mappa è leggibile | **Guida** mostra l'indice, i passaggi disponibili e le lacune | Composizione locale dai dati registrati, senza modello |
| Termina l'analisi con «Scrivi la guida a fine analisi» attivo | La guida si arricchisce per sezioni, con avanzamento e annullamento | Solo sezioni mancanti o superate, entro il budget scelto |
| Si richiede una sezione | Si può generare o aggiornare solo quella | Stessi dati e controlli della scrittura a fine analisi |
| Si apre il risultato di Senior Review | **Review** mostra rilievi, verifiche e limiti di copertura | Lettura del rapporto finale, anche senza guida generata |
| Si seleziona «Spiegami con Mxplain» | Si approfondisce un solo finding | Riuso della spiegazione valida o generazione su richiesta |
| Si registra una scelta | La cronologia conserva azione e motivazione | Nessuna modifica al codice, al verdetto o ai permessi |

In **Analisi**, «Scrivi la guida a fine analisi» è inizialmente disattivato. Prima di attivarlo
si vedono il motore scelto, i dati che riceverà e il limite di spesa in token. In assenza del
motore l'App rimanda a **Motore** e mantiene disponibile la guida locale. Aprire un file, cambiare
vista o leggere un finding non autorizza chiamate al modello, test o review.

## Guida

### Cosa si legge

La pagina iniziale descrive a cosa serve il progetto e dà accesso a funzionalità e flussi,
architettura, dati e integrazioni, configurazione e verifiche aperte. Ogni sezione rimanda ai
percorsi pertinenti. L'indice raggruppa i flussi per area quando la mappa la conosce. Per una
libreria può partire da un'API, per un servizio da una richiesta o da un evento. Se mancano flussi,
presenta componenti e collegamenti disponibili, con il motivo per cui manca il percorso.
Le sezioni senza contenuti utili si omettono.

| Fonte | Contributo alla pagina | Limite |
| --- | --- | --- |
| Grafo | Componenti, dipendenze, confini e dati condivisi | Una relazione fra moduli da sola non stabilisce un ordine di esecuzione |
| Flusso, variante e passi | Ingresso, sequenza, condizioni, alternative ed effetti raggiunti | Varianti distinte restano separate. Un'interruzione resta visibile |
| Scheda di flusso | Nome e descrizione dei passaggi con citazioni | Ogni citazione deve corrispondere al percorso selezionato |
| Schede dei simboli | Scopo, precondizioni, invarianti, effetti collaterali e possibili errori | Una scheda è un'interpretazione attribuita. Se superata, resta nella cronologia |
| Esecuzioni e lacune | Passi osservati, controlli mancanti e loro conseguenze | Due osservazioni separate non provano che un'azione abbia causato l'altra |

Ogni percorso risponde in ordine a tre domande.

1. **Cosa posso fare?** Un esempio breve descrive l'azione, le condizioni iniziali e l'esito atteso.
2. **Come funziona?** Un percorso selezionabile segue i dati fra componenti. I dettagli tecnici
   includono configurazione, dipendenze ed errori solo quando pertinenti.
3. **Come lo sappiamo?** Il pannello dei dettagli mostra le fonti della frase selezionata, la
   revisione, le prove disponibili e quelle mancanti. Distingue sorgente, osservazione durante
   l'esecuzione, interpretazione del modello e indicazione di una persona.

Una spiegazione può citare più prove. Per il totale del carrello servono sia la risposta sia la
lettura del menu in `web/static/js/controller.js:162`. Se manca la seconda, la guida si ferma
all'assegnazione. Un requisito approvato in contrasto con il codice rimane visibile accanto al
comportamento rilevato.

La guida distingue **Disponibile**, **Parziale** e **Da aggiornare** per sezione. Durante la
stesura resta leggibile l'ultima versione con la sua data. «Interrompi» ferma il lavoro restante.
«Riprendi» conserva i risultati validi e indica quali sezioni attendono ancora una fonte.

### Navigazione

- **Panoramica** offre «Leggi la guida» sul flusso. **Grafo** offre il percorso inverso sul nodo
  o sul passo. Se un nodo appartiene a più flussi, la persona sceglie quale seguire.
- **Guida** mantiene area, flusso, variante e passo mentre si aprono le prove. «Vedi nel grafo»
  evidenzia la relazione. «Vedi codice» apre l'intervallo citato della stessa versione quando
  il sorgente è disponibile. Un file `.daodan` aperto da solo mostra il riferimento e spiega
  perché il sorgente non si può aprire.
- Un finding compare accanto al passo solo se revisione e prove consentono il collegamento.
  Una corrispondenza ambigua resta consultabile in **Review**. «Torna al flusso» ripristina
  anche selezione e posizione di lettura.

La stesura iniziale appartiene a Daodan. Il metodo di
[Project Knowledge](https://github.com/acaprino/project-knowledge/blob/068e6be4e2852d522fd7d61ff174b3ee2470bf09/plugins/project-knowledge/skills/project-knowledge/SKILL.md)
fornisce i criteri di scrittura, verifica e manutenzione. La skill attuale opera su documenti
esistenti. Generare la guida non crea una directory `docs/` nel progetto analizzato e non modifica
README, istruzioni degli agenti o file generati.

## Review

### Dal rapporto al singolo finding

L'azione **Apri rapporto di review** acquisisce il risultato finale strutturato di Senior Review.
Nella prima versione la review si avvia dal plugin. L'App indica come ottenere il rapporto se manca.
L'assenza del rapporto, una review incompleta e una review conclusa senza rilievi hanno messaggi distinti.
Il [rapporto originale](../../../plugins/senior-review/skills/review-consolidation/SKILL.md)
resta la fonte del giudizio tecnico.

| Regione | Contenuto |
| --- | --- |
| Elenco | Finding mantenuti, filtri per gravità, verifica, componente, flusso e scelta. Copertura, esclusioni e controlli aperti restano consultabili |
| Lettura | Conseguenza concreta, condizione che la innesca, premessa, prove e controprove, riferimenti al codice e collegamento alla Guida |
| Dettagli | Alternative con vincoli e rischi, decisione della persona, motivazione e storia delle scelte |

La gravità indica la portata della conseguenza. La confidenza esprime il giudizio del revisore.
Lo stato di verifica dice se il finding è verificato, contestato o ancora da verificare e perché.
Questi tre dati restano distinti. Se manca una verifica si indica quale prova potrebbe risolverla.
I finding scartati contribuiscono ai conteggi del rapporto, senza diventare decisioni aperte.

### Mxplain

**Spiegami con Mxplain** usa il [metodo per un singolo argomento](https://github.com/acaprino/project-knowledge/blob/068e6be4e2852d522fd7d61ff174b3ee2470bf09/plugins/project-knowledge/skills/single-topic-explainer/SKILL.md).
L'unità della spiegazione è il finding consolidato, anche quando riguarda più flussi.

1. **Conseguenza.** Cosa può vedere o perdere la persona interessata, quando succede e con quale certezza.
2. **Meccanismo.** Un caso concreto segue il dato dalle premesse all'effetto. Si possono confrontare
   prima e dopo quando le prove lo permettono. Simulazioni, valori calcolati e analogie sono
   riconoscibili e indicano i loro limiti. Un finding contestato conserva la controprova.
3. **Scelta.** Le alternative espongono beneficio, costo o complessità motivati, rischi residui,
   conseguenze del rinvio e controllo utile a decidere. In mancanza di dati sufficienti si propone
   la prova che permetterebbe di scegliere. Si evitano percentuali, tempi e costi inventati.

Per Robot Shop, mantenere la risposta attuale tutela i client esistenti. Cambiare il formato richiede
di identificare i consumatori e coordinare gli aggiornamenti. Se il formato richiesto è ignoto,
il primo dato da cercare è il contratto dell'API. La simulazione non decide quale contratto adottare.

La GUI usa componenti Sigrid e dati verificati. L'esportazione facoltativa produce un HTML autonomo
per il solo finding, con fonti, limiti e stato della verifica. L'App non esegue HTML o script
generati. Senza motore si leggono le spiegazioni già disponibili e i dati originali del finding.
Un errore di Mxplain o dell'esportazione lascia disponibili rapporto e azioni.

### Decisioni

Nessuna scelta è preselezionata. **Registra decisione** mostra il finding, la revisione e l'azione.
La persona può aggiungere una motivazione e cambiare scelta in seguito. Ogni salvataggio conserva
autore disponibile, data e scelta precedente. La scelta resta separata dall'esito di Senior Review.

| Scelta | Informazione utile alla decisione |
| --- | --- |
| Verificare prima | Quale prova manca e quale risultato cambierebbe la valutazione |
| Pianificare la correzione | Quale intervento si preferisce e quale prova ne confermerà l'effetto |
| Rinviare | Quale rischio resta aperto e quando riesaminarlo |
| Accettare il rischio | Quale impatto si accetta e a quali condizioni |
| Contestare il finding | Quale premessa si ritiene errata e quale controprova cercare |

«Contestare» non classifica il finding come falso positivo. «Accettare» non concede un `PASS`.
«Pianificare» non avvia un agente. Solo una nuova verifica tecnica può cambiare il verdetto.

## Validità, conservazione e limiti

- Ogni sezione e spiegazione identifica progetto, revisione di origine, fonti usate e loro versioni.
  Per il testo generato si conservano anche lingua, versione del metodo e produttore, quando noto.
  La guida può essere parziale. Un riferimento invalido non autorizza a inventare il collegamento.
- Una nuova analisi conserva le sezioni ancora sostenute dalle stesse prove. Solo quelle interessate
  da cambiamenti diventano **Da aggiornare**. Correzioni manuali e conflitti restano consultabili.
  Un cambio di decisione non invalida la guida.
- La decisione riguarda un finding di una precisa review. Un nuovo rapporto può mostrare una scelta
  precedente come contesto se la corrispondenza è certa. Quando cambiano premessa, prove o verdetto
  la scelta va riesaminata. Un rilievo assente dalla nuova review non è per questo risolto.
- Il file `.daodan` conserva contenuti strutturati, riferimenti e decisioni. Alla riapertura si legge
  la revisione salvata, anche senza motore. I dati del file non concedono accesso a sorgenti locali,
  rete, strumenti o modelli. Un rapporto estraneo resta separato dal progetto.
- Su finestra stretta elenco, lettura e dettagli si aprono in sequenza. Indietro conserva la selezione
  e restituisce il focus. Navigazione da tastiera, etichette testuali e stato leggibile senza colore
  valgono per entrambe le viste. La prima lettura non attende una risposta AI.

## Criteri di accettazione

| Caso | Esito osservabile |
| --- | --- |
| G1 · Prima apertura senza motore | Da Panoramica si segue un flusso fino alla prova e si torna allo stesso passo. Nessuna chiamata AI |
| G2 · Dati parziali | Un percorso interrotto o una scheda superata espone il limite. Con il solo file di progetto il codice assente non viene simulato |
| G3 · Nuova analisi | Cambiare una fonte aggiorna le sole sezioni dipendenti. Un annullamento o un risultato tardivo non copre le modifiche della persona |
| R1 · Rapporto finale | Stato, copertura e lacune coincidono con il rapporto. Una bozza o una revisione diversa non produce collegamenti certi |
| R2 · Spiegazione | Un solo finding alimenta il confronto. Una simulazione resta distinguibile da una prova eseguita. La vista funziona anche se la generazione fallisce |
| D1 · Scelta | Due scelte successive restano leggibili dopo la riapertura. Il verdetto e il codice sono invariati |
| D2 · Riesame | A rapporto riordinato nessuna scelta passa al finding sbagliato. A prove cambiate la scelta precedente viene segnalata per riesame |
| T1 · Confini | Dati sensibili, riferimenti esterni e contenuti attivi non raggiungono il modello, l'interfaccia o l'export senza i controlli previsti |

Il [piano](../../plans/guida-e-review.md) specifica in quale incremento dimostrare ciascun comportamento.
