# Da dove viene l’agente UI di Daodan

[← L0 · Piano UI](../esplorazione-ui-guidata-dall-ai.md#in-breve) · [Guida alla lettura](../../README.md#decisions-research-measures) · [L2 · Scelte per progetto →](#l2--scelte-per-progetto)

## L1 · In breve

**Una sessione per app, più lettori, un solo esecutore per azione.** Daodan avvia l’app in Kiri.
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

**Dove siamo.** Il cambio di lettore fra schermate successive ha funzionato nel
[benchmark Midscene](../../../benchmarks/ui-vision/midscene.md#one-planner-with-multiple-readers).
Il caso «Annulla» e «Salva» **insieme** è riuscito nella [prova web con risposte programmate](../../../benchmarks/ui-vision/agent.md).
Resta da misurare la scelta autonoma del modello. La guida tramite modello e il
clic per punto restano sperimentali. Senza motore configurato si conserva il giro scritto.

## L2 · Scelte per progetto

Per **intake** intendiamo scegliere cosa riusare di un progetto e indicare come verificarlo.
La colonna «Stato» riguarda Daodan. I nomi portano ai sorgenti, alle licenze e ai limiti della prova.

| Progetto | Cosa prendiamo | Dove serve | Stato |
| --- | --- | --- | --- |
| [Alumnium](../../research/prompt-ui-tools.md#alumnium) | Distinguere il risultato desiderato dal singolo passo da tentare. | Il prompt mantiene «salvare un abbonamento settimanale» mentre la mossa corrente è scegliere la frequenza. | Presente nel [prompt](../../../benchmarks/ui-vision/ui_agent.py), effetto da misurare |
| [Midscene](../../research/prompt-ui-tools.md#midscene) | Mostrare al modello le azioni disponibili, conservare la storia e rivalutare il risultato dopo ogni mossa. | Lo stesso agente passa dai pulsanti al canvas e torna ai pulsanti. | SDK provato su UI simulate |
| [Agent TARS](../../research/prompt-ui-tools.md#agent-tars) | Offrire strumenti strutturati e visivi nello stesso ciclo. Distinguere una cattura della UI da un’immagine presente nella pagina. | Quando il controllo manca, il modello può chiedere una vista più utile senza ricominciare il compito. | Strumenti provati insieme con risposte programmate |
| [Playwright e Playwright MCP](../../research/prompt-ui-tools.md#playwright-e-playwright-mcp) | Riutilizzare pagina, snapshot accessibile, riferimenti e azioni del browser. | L’esplorazione prosegue nella scheda che ha inviato il form. | Playwright in uso. MCP sullo stesso contesto da provare |
| [Cua Driver](../../research/prompt-ui-tools.md#cua-driver) | Chiedere la struttura della finestra, l’immagine o entrambe. Legare il controllo alla vista che l’ha prodotto. | Su Linux valutare se raggiunge più controlli dei lettori di Daodan. Su Windows studiare UI Automation. | Driver da valutare |
| [Mukade](../../research/prompt-ui-tools.md#mukade) | Usare il motore scelto in Daodan e gli strumenti MCP autorizzati. | Un unico canale per testo e immagini. Il modello non riceve accesso generale al browser o al desktop. | Ciclo MCP verificato sul web con un simulatore |

Tra le [alternative in riserva](../../research/prompt-ui-tools.md#alternative-tenute-in-riserva)
ci sono AutoCua per le immagini annotate e OpenAdapt per la verifica del replay.

### Cosa resta a Daodan

- **Sessione e permessi.** Daodan riconosce pagina, finestra e modale, decide quali operazioni esporre
  e separa i permessi di cattura, invio dell’immagine e clic. Il modello non concede permessi.
- **Lettori e azioni.** Playwright, Tk e AT-SPI mantengono i loro riferimenti privati. Se due lettori
  mostrano «Salva», il nome da solo non identifica un bersaglio. Un dubbio ferma il gesto.
- **Prova dell’effetto.** Daodan distingue «clic inviato», «conferma visibile» e «gestore osservato».
  Per collegare il gesto al codice servono le prove del recorder.

La scelta fra mantenere Midscene e usare direttamente il ciclo MCP di Mukade resta aperta.
Possiamo confrontarli sullo stesso compito senza cambiare il contratto degli adattatori.

**[Segui «Salva» dalla lettura alla verifica →](turno-guidato.md)**

[← L1 · In breve](#l1--in-breve) · [Piano UI](../esplorazione-ui-guidata-dall-ai.md) · [L4 · Fonti e misure →](../../research/prompt-ui-tools.md)
