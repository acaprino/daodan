# Da dove viene l’agente UI di Daodan

[← L0 · Piano UI](../esplorazione-ui-guidata-dall-ai.md#in-breve) · [Guida alla lettura](../../README.md#decisions-research-measures) · [L2 · Scelte per progetto](#l2--scelte-per-progetto) · [L3 · Memoria e stati →](memoria-e-stati.md)

## L1 · In breve

**Una sessione per app, un grafo degli stati sull’host, più lettori e un solo esecutore per azione.** Nel disegno per il passo 7
Daodan avvia l’app in Kiri.
L’adattatore osserva la schermata; la sessione riconosce localmente lo stato della GUI a zero token, aggiorna la memoria delle azioni
e ordina la frontiera combinando percorsi aperti dell’interfaccia e codice del progetto ancora inesplorato. Quando serve una scelta semantica
o visiva, il modello configurato in Daodan propone la prossima mossa tramite Mukade. La sessione conserva obiettivo, grafo degli stati
e prove di codice anche se cambia il lettore o se l’URL resta invariato.

> **Esempio.** Vogliamo salvare un abbonamento settimanale ai report. Il lettore vede «Annulla».
> «Salva» è disegnato su un canvas. Se passassimo alla visione soltanto con un albero vuoto,
> resteremmo bloccati. Conta se il lettore raggiunge **il controllo che serve**.

```mermaid
flowchart TD
    A["Daodan avvia la GUI in Kiri"] --> B["L’adattatore osserva la vista"]
    B --> G0["Grafo degli stati e memoria delle azioni<br/>(riconoscimento locale, zero token)"]
    G0 --> P["Frontiera di esplorazione<br/>(percorsi GUI + codice inesplorato)"]
    P -->|Passo deterministico disponibile| D["La sessione controlla una mossa"]
    P -->|Lacuna semantica o visiva e AI abilitata| E["Mukade e modello configurato"]
    E -->|Riferimento corrente| D
    E -->|Manca il controllo| F["Daodan valuta la richiesta di immagine"]
    F -->|Immagine autorizzata e mascherata| E
    E -->|Punto su immagine corrente| D
    D -->|Ammessa| G["Un adattatore esegue una volta tra due marche"]
    G --> H["Daodan verifica novità della GUI e novità del codice"]
    H --> U["Aggiornamento del grafo, delle famiglie e degli esiti"]
    U -->|Frontiera aperta e budget residuo| B
    U -->|Frontiera chiusa o limite| I["Grafo osservato, prove di codice e lacune"]
    P -->|Nessun percorso disponibile| I
    D -->|Azione vietata| I
    F -->|Nessuna via sicura| I
```

**Dove siamo.** Nel [ciclo MCP diretto](../../../benchmarks/ui-vision/agent.md#live-results)
Sonnet ha chiesto il ritaglio di «Salva» anche in presenza di «Annulla», sia sul web sia
su Tkinter. Con GTK ha usato AT-SPI senza immagini. Sono interfacce sintetiche a posizione
fissa. Il passo 7 ordinario mantiene il giro scritto anche quando è configurato un motore.

## L2 · Scelte per progetto

Per **intake** intendiamo scegliere cosa riusare di un progetto e indicare come verificarlo.
La colonna «Stato» riguarda Daodan. I nomi portano ai sorgenti, alle licenze e ai limiti della prova.

| Progetto | Cosa prendiamo | Dove serve | Stato |
| --- | --- | --- | --- |
| [Alumnium](../../research/prompt-ui-tools.md#alumnium) | Obiettivi e pianificazione: distinguere il risultato desiderato dal singolo gesto. | L’obiettivo resta salvare l’abbonamento mentre il modello sceglie la frequenza. | Presente nel [prompt](../../../benchmarks/ui-vision/ui_agent.py). Il contributo della singola idea resta da isolare. |
| [Midscene](../../research/prompt-ui-tools.md#midscene) | Continuità della sessione: conservare la storia, rivalutare le azioni dopo ogni mossa e riusare le operazioni del dispositivo. | Nel ciclo diretto `ComputerDevice` cattura lo schermo privato e preme un punto. | Percorso Tk → punto → Tk riuscito. Il pianificatore Midscene resta in una [prova separata](../../../benchmarks/ui-vision/midscene.md#one-planner-with-multiple-readers). |
| [Agent TARS](../../research/prompt-ui-tools.md#agent-tars) | Alternanza fra strumenti nativi e visivi nello stesso ciclo. | Il modello può chiedere una cattura anche se vede qualche controllo nativo. | Scelta verificata con Sonnet in `web-partial` e `tk-partial`. |
| [Playwright e Playwright MCP](../../research/prompt-ui-tools.md#playwright-e-playwright-mcp) | Osservazione ed esecuzione web: pagina, snapshot accessibile, riferimenti e azioni del browser. | L’esplorazione prosegue nella scheda che ha inviato il form. | Playwright in uso. MCP sullo stesso contesto da provare. |
| [FlowState](../../research/prompt-ui-tools.md#flowstate) | Codice di riconoscimento degli stati e criteri per l’esplorazione autonoma. | Distinguere più stati alla stessa URL, distribuire i gesti tra percorsi, campionare righe ripetute e registrare gli esiti. | [Codice MIT adattato](../../../benchmarks/ui-vision/flowstate_identity.py) nel benchmark. [Il grafo e il pianificatore](memoria-e-stati.md) restano di Daodan. |
| [Daodan](../../architecture/services/ui-agent/README.md) | Correlazione con il codice, verifica della copertura e una sola sessione per pianificatore e modello. | Confrontare dopo ogni gesto lo stato della GUI e le funzioni osservate; prestare la sessione al modello solo dove il pianificatore non sceglie. | [Test della sessione ibrida](../../../tests/test_ui_hybrid.py) e misure nel browser su ConvertX. Il server Bun resta senza attribuzione nel prodotto. |
| [Cua Driver](../../research/prompt-ui-tools.md#cua-driver) | Chiedere la struttura della finestra, l’immagine o entrambe. Legare il controllo alla vista che l’ha prodotto. | Su Linux valutare se raggiunge più controlli dei lettori di Daodan. Su Windows studiare UI Automation. | Driver da valutare. |
| [agent-desktop](../../research/prompt-ui-tools.md#agent-desktop) | Regole AT-SPI per toolkit, risoluzione rigorosa dei riferimenti e testo del ciclo osserva, agisci, verifica. | Confrontare il lettore AT-SPI e i riferimenti di Daodan sulle finestre Qt e GTK. Valutare l’eseguibile per scrittura e selezione. | Fonte registrata. [Disegno del turno](osserva-agisci-verifica.md): passo 1 scritto nei lettori e [misurato sulle app di prova](../../../benchmarks/gui-atspi/README.md#the-turn-of-a-press), non sul corpus. Nessun codice o testo copiato. |
| [Mukade](../../research/prompt-ui-tools.md#mukade) | Usare il motore scelto in Daodan e gli strumenti MCP autorizzati. | Un solo canale per testo e immagini, senza accesso generale al browser o al desktop. | `ask remote` verificato sul web e su finestre Python. Trasporto delle immagini con harness locali da verificare. |

Tra le [alternative in riserva](../../research/prompt-ui-tools.md#alternative-tenute-in-riserva)
ci sono AutoCua per le immagini annotate e OpenAdapt per la verifica del replay.

### FlowState idea per idea

Abbiamo [provato in Kiri](../../../benchmarks/ui-vision/upstream-reuse.md) il modulo `engine/identity.py` al commit
[`9fe9ea5`](https://github.com/AnujanKopu/wsm-browser-agent/tree/9fe9ea5b3e034807689f430628a46c70f08eca8c).
Gli estratti conservano la [licenza MIT di Anujan Kopu](../../../benchmarks/ui-vision/LICENSE.flowstate).

| Idea di FlowState | In Daodan | Perché |
| --- | --- | --- |
| Indice degli stati per URL, modale e contesto di autenticazione | **Adattato** a percorso o finestra e tipo di vista. Contano anche lo stato dei controlli e la precedenza delle corrispondenze esatte. | Una prima somiglianza può nascondere la vista esatta. L’autenticazione resta da integrare. |
| SimHash, dHash e distanza di Hamming | **Codice adattato**, con soglie iniziali di 6 e 8 bit. Pillow legge il ritaglio e lo riduce a 9 × 8 celle. | Il testo conserva anche le etichette non latine. La sessione verifica dimensioni e integrità del PNG prima della decodifica. |
| Frontiera: prima modali e menu aperti, poi equità fra percorsi | **Adottata**, con il codice statico non ancora osservato come seconda chiave | La copertura del codice è l’obiettivo del passo 7. |
| Campioni di URL ripetuti e confronto della struttura | **Logica adattata.** Daodan prova due estremi e un terzo controllo se divergono. | FlowState cerca una coppia compatibile dopo almeno tre campioni se disponibili. Daodan considera anche i controlli desktop e il codice eseguito. |
| Archi dedotti verso stati con URL già noto | **Parziale.** Diventano `known_route` alla chiusura del registro, mai archi | Un link non premuto non ha misura di codice. |
| `noop` scartato a GUI invariata | **Respinta** | Un gesto può eseguire codice nuovo senza cambiare la schermata. |
| Replay per percorso e GET diretta | **Respinta** | Solo archi che l’adattatore dichiara ripetibili. Una GET può cambiare lo stato del server. |
| Barra di navigazione globale deduplicata, categorie di sicurezza per parola, contesto di autenticazione nell’identità, ritorni con «Indietro» verificati | **Mancanti** | Ognuna vale per i siti visti da FlowState. Senza misura su più progetti resta una lacuna, non una regola. Login e azioni pericolose li filtra oggi l’adattatore. |
| Strato LLM via LiteLLM | **Escluso** | Ogni chiamata AI passa da Mukade. |

### Cosa resta a Daodan (correlazione con il codice e verifica della copertura)

- **Sessione e permessi.** Daodan decide quali operazioni esporre e separa i permessi di
  cattura, invio dell’immagine e clic. Nel benchmark la perdita del fuoco ferma la mossa.
  Il passaggio a una modale e il ritorno alla finestra iniziale restano da provare.
- **Lettori e azioni.** Playwright, Tk e AT-SPI mantengono i loro riferimenti privati. Se due lettori
  mostrano «Salva», il nome da solo non identifica un bersaglio. Un dubbio ferma il gesto.
- **Prova dell’effetto.** Daodan conserva un gesto anche a schermata invariata se osserva nuove funzioni.
  Quando conosce i punti di ingresso, il pianificatore usa anche la copertura per ordinare le azioni.
  Un gruppo di righe riceve la conferma di equivalenza solo con vista e profilo di codice coincidenti.
  Se la prova di codice manca o è vuota, l’equivalenza resta presunta.

Il [confronto fra i due cicli](../../research/prompt-ui-tools.md#confronto-proposto)
richiede le stesse condizioni di partenza e la stessa verifica finale. I risultati attuali
mostrano quali passaggi funzionano. I costi relativi e la copertura su progetti reali restano aperti.

**[Disegno della memoria e del grafo degli stati →](memoria-e-stati.md)** · **[Segui «Salva» dalla lettura alla verifica →](turno-guidato.md)**

[← L1 · In breve](#l1--in-breve) · [Piano UI](../esplorazione-ui-guidata-dall-ai.md) · [L4 · Fonti e misure →](../../research/prompt-ui-tools.md)
