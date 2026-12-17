# Da dove viene l’agente UI di Daodan

[← L0 · Piano UI](../esplorazione-ui-guidata-dall-ai.md#in-breve) · [Guida alla lettura](../../README.md#decisions-research-measures) · [L2 · Scelte per progetto →](#l2--scelte-per-progetto)

## L1 · In breve

**Una sessione per app, più lettori, un solo esecutore per azione.** Nel disegno per il passo 7
Daodan avvia l’app in Kiri.
L’adattatore legge la schermata e prova il proprio script. Quando resta una lacuna, il modello
configurato in Daodan può proporre la prossima mossa tramite Mukade. La sessione conserva
l’obiettivo e le prove anche se cambia il lettore.

> **Esempio.** Vogliamo salvare un abbonamento settimanale ai report. Il lettore vede «Annulla».
> «Salva» è disegnato su un canvas. Se passassimo alla visione soltanto con un albero vuoto,
> resteremmo bloccati. Conta se il lettore raggiunge **il controllo che serve**.

```mermaid
flowchart TD
    A["Daodan avvia l’app"] --> B["L’adattatore legge la vista"]
    B --> C{"Lo script può proseguire?"}
    C -->|Sì| D["La sessione controlla una mossa"]
    C -->|Lacuna affrontabile e AI abilitata| E["Mukade e modello configurato"]
    E -->|Riferimento corrente| D
    E -->|Manca il controllo| F["Daodan valuta la richiesta di immagine"]
    F -->|Immagine autorizzata e mascherata| E
    E -->|Punto su immagine corrente| D
    D -->|Ammessa| G["Un adattatore esegue una volta"]
    G --> H["Daodan verifica e registra l’effetto"]
    H -->|Obiettivo ancora aperto| B
    H -->|Concluso o incerto| I["Risultato e prove disponibili"]
    C -->|Nessun percorso disponibile| I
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
| [Alumnium](../../research/prompt-ui-tools.md#alumnium) | Distinguere il risultato desiderato dal singolo passo. | L’obiettivo resta salvare l’abbonamento mentre il modello sceglie la frequenza. | Presente nel [prompt](../../../benchmarks/ui-vision/ui_agent.py). Il contributo della singola idea resta da isolare. |
| [Midscene](../../research/prompt-ui-tools.md#midscene) | Conservare la storia e rivalutare le azioni dopo ogni mossa. Riutilizzare le operazioni del dispositivo. | Nel ciclo diretto `ComputerDevice` cattura lo schermo privato e preme un punto. | Percorso Tk → punto → Tk riuscito. Il pianificatore Midscene resta in una [prova separata](../../../benchmarks/ui-vision/midscene.md#one-planner-with-multiple-readers). |
| [Agent TARS](../../research/prompt-ui-tools.md#agent-tars) | Offrire riferimenti e strumenti visivi nello stesso ciclo. | Il modello può chiedere una cattura anche se vede qualche controllo nativo. | Scelta verificata con Sonnet in `web-partial` e `tk-partial`. |
| [Playwright e Playwright MCP](../../research/prompt-ui-tools.md#playwright-e-playwright-mcp) | Riutilizzare pagina, snapshot accessibile, riferimenti e azioni del browser. | L’esplorazione prosegue nella scheda che ha inviato il form. | Playwright in uso. MCP sullo stesso contesto da provare |
| [Cua Driver](../../research/prompt-ui-tools.md#cua-driver) | Chiedere la struttura della finestra, l’immagine o entrambe. Legare il controllo alla vista che l’ha prodotto. | Su Linux valutare se raggiunge più controlli dei lettori di Daodan. Su Windows studiare UI Automation. | Driver da valutare |
| [Mukade](../../research/prompt-ui-tools.md#mukade) | Usare il motore scelto in Daodan e gli strumenti MCP autorizzati. | Un solo canale per testo e immagini, senza accesso generale al browser o al desktop. | `ask remote` verificato sul web e su finestre Python. Trasporto delle immagini con harness locali da verificare. |

Tra le [alternative in riserva](../../research/prompt-ui-tools.md#alternative-tenute-in-riserva)
ci sono AutoCua per le immagini annotate e OpenAdapt per la verifica del replay.

### Cosa resta a Daodan

- **Sessione e permessi.** Daodan decide quali operazioni esporre e separa i permessi di
  cattura, invio dell’immagine e clic. Nel benchmark la perdita del fuoco ferma la mossa.
  Il passaggio a una modale e il ritorno alla finestra iniziale restano da provare.
- **Lettori e azioni.** Playwright, Tk e AT-SPI mantengono i loro riferimenti privati. Se due lettori
  mostrano «Salva», il nome da solo non identifica un bersaglio. Un dubbio ferma il gesto.
- **Prova dell’effetto.** Daodan distingue «clic inviato», «conferma visibile» e «gestore osservato».
  Per collegare il gesto al codice servono le prove del recorder.

Il [confronto fra i due cicli](../../research/prompt-ui-tools.md#confronto-proposto)
richiede le stesse condizioni di partenza e la stessa verifica finale. I risultati attuali
mostrano quali passaggi funzionano. I costi relativi e la copertura su progetti reali restano aperti.

**[Segui «Salva» dalla lettura alla verifica →](turno-guidato.md)**

[← L1 · In breve](#l1--in-breve) · [Piano UI](../esplorazione-ui-guidata-dall-ai.md) · [L4 · Fonti e misure →](../../research/prompt-ui-tools.md)
