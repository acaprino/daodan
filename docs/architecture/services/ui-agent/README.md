# Agente UI di Daodan

[← Passo 7](../../steps/07-run-and-observe.md) · [L3 · Servizi](../../README.md#services) · [Segui una sessione →](sessione.md)

**Daodan apre l’app. L’adattatore legge la schermata.** Sul web lo script invia il form
e mantiene aperta la scheda. Sul desktop il lettore cerca i pulsanti nella finestra attiva.
Nel benchmark, dopo questa prima osservazione, l’agente può chiedere una mossa a Mukade.

| Domanda | Risposta breve |
| --- | --- |
| Chi legge e preme? | Playwright sul web, Tk e AT-SPI sul desktop Linux. Il [registro dei lettori](lettori.md) distingue copertura nativa e visiva per toolkit. |
| Se manca un pulsante? | Il percorso alternativo è visivo, anche se altri pulsanti sono leggibili. Nel benchmark desktop Midscene opera sulle finestre sintetiche e X11 su ritagli autorizzati di app reali. Nel passo 7 ordinario il percorso visivo è disattivato. |
| Cambia il modello? | Il prompt e l’obiettivo restano gli stessi. Testo e immagini passano da Mukade al motore selezionato. |
| È attivo nelle analisi? | La guida tramite modello funziona nel [benchmark](../../../../benchmarks/ui-vision/agent.md). Il passo 7 ordinario usa il giro scritto. Il codice dei progetti analizzati gira soltanto in Kiri. |

## Cosa prende l’UI Explorer dai diversi progetti

| Progetto | Cosa prendiamo | Dove funziona oggi |
| --- | --- | --- |
| Alumnium | Separare l’obiettivo dalla scelta del singolo gesto. | [Prompt e sessione di Daodan](contratto-mcp.md) nel benchmark. |
| Midscene | Mantenere la stessa sessione tra le mosse. | Daodan conserva la storia. Nel [benchmark desktop](adattatore.md) usa anche `ComputerDevice` per cattura e clic. |
| Agent TARS | Alternare riferimenti nativi e punti su un’immagine. | [Ciclo MCP di Daodan](sessione.md) provato su web e Tkinter. |
| Playwright | Leggere la pagina e interagire con il browser. | [Passo 7 ordinario](../../steps/07-run-and-observe.md) e benchmark. Il server MCP del benchmark è di Daodan. |
| **FlowState** | **Codice per riconoscere una vista e logica per esplorare il grafo.** | Il benchmark usa [funzioni adattate dal sorgente MIT](../../../../benchmarks/ui-vision/flowstate_identity.py). [La memoria](../../../../benchmarks/ui-vision/ui_memory.py) conserva le prove e [il pianificatore](../../../../benchmarks/ui-vision/ui_planner.py) ordina le azioni senza IA. |
| Daodan | Collegare i gesti al codice e verificare la copertura. | [Prova Python](../../../../benchmarks/ui-vision/step7.md) e [confronto per clic su ConvertX](../../../../benchmarks/ui-vision/convertx.md#open-exploration). Le chiamate del server Bun restano da verificare. |

Alumnium e Agent TARS restano riferimenti di progetto. Il [confronto con FlowState originale](../../../../benchmarks/ui-vision/upstream-reuse.md)
mostra quali parti riusiamo e perché la sessione mantiene il controllo dei gesti.
L’IA passa sempre dal motore selezionato tramite Mukade.
La [scheda di ciascun progetto](../../../plans/esplorazione-ui-guidata-dall-ai/intake.md#l2--scelte-per-progetto)
rimanda alle fonti e alle prove.

## In breve

Vogliamo salvare un abbonamento settimanale ai report. Playwright riconosce «Annulla»
come pulsante. «Salva» è disegnato su un canvas, un’area grafica della pagina.
**Il lettore vede un pulsante, ma manca proprio quello che serve.** La sessione può offrire
sia il riferimento ad «Annulla» sia la richiesta di un’immagine del canvas.

```mermaid
flowchart TD
    A["Daodan avvia la GUI"] --> B["L’adattatore osserva ed esegue lo script disponibile"]
    B --> C{"Obiettivo ancora aperto?"}
    C -->|No| V["Daodan verifica il risultato"]
    C -->|Sì, nel benchmark| D["La sessione prepara la vista e le azioni ammesse"]
    D --> E["Mukade chiede una mossa al motore selezionato"]
    E --> F{"Cosa propone?"}
    F -->|Cattura| G["La sessione controlla i permessi e rinnova la vista"]
    G -->|Ritaglio autorizzato| E
    F -->|Riferimento o punto| H["La sessione valida la proposta"]
    H -->|Ammessa| I["L’adattatore preme una volta e osserva l’effetto"]
    I -->|Nuova vista| D
    F -->|Conclusione o arresto| V
    H -->|Rifiutata| X["Arresto con la causa"]
    G -->|Rifiutata| X
    I -->|Consegna incerta| X
```

Nelle [prove con il modello configurato](../../../../benchmarks/ui-vision/agent.md#live-results)
sono serviti **tre clic e un’immagine** sia su Chromium sia su Tkinter. In un’altra finestra Tk
era disegnata solo la scelta della frequenza. Dopo aver premuto «Weekly» per punto, l’agente
è tornato ai riferimenti nativi per «Save». Le posizioni erano fisse.

## Guida alla lettura

Per una prima lettura, segui la sessione e salta al risultato. Per modificare il codice,
approfondisci anche il contratto MCP e l’adattatore.

| Se vuoi capire… | Apri |
| --- | --- |
| Quando interviene l’agente e chi possiede la scheda | [1 · La sessione, dal form alla conferma](sessione.md) |
| Che cosa riceve il modello e quali richieste può fare | [2 · Contratto MCP e permessi](contratto-mcp.md) |
| Quali toolkit hanno un lettore nativo e dove è provato il fallback visivo | [Registro dei lettori UI](lettori.md#copertura-per-interfaccia) |
| Come verificare il destinatario del gesto sul web e sul desktop | [3 · Adattatori e controlli prima del clic](adattatore.md) |
| Quando una prova passa e come indagare un arresto | [4 · Risultati e diagnosi](verifica.md) |
| Come si passa da «Salva» alla funzione eseguita | [Il clic e il codice in Kiri](verifica.md#dal-clic-al-codice-in-kiri) |
| Come l’esplorazione mostra i passi e chiede un dato alla persona | [5 · La conversazione con la persona](conversazione.md) |
| Quali permessi servono per premere e che cosa succede se la finestra cambia | [6 · Quando un gesto è autorizzato](gesto-autorizzato.md) |

## Dove siamo

| Percorso | Cosa copre |
| --- | --- |
| [Rilevamento UI](../../../../daodan/ui/README.md) | Al passo 4 individua le interfacce e i possibili comandi di avvio. |
| [Esplorazione ordinaria](../../steps/07-run-and-observe.md) | Al passo 7 può leggere la scheda dopo l’invio di un form. Sul desktop usa i [lettori della finestra](../desktop-windows.md). |
| [Prototipo testuale](../../../../benchmarks/ui-vision/session.md) | Il modello sceglie un pulsante alla volta tramite Mukade, con gli strumenti disabilitati. |
| [Confronto con Midscene](../../../../benchmarks/ui-vision/midscene.md#one-planner-with-multiple-readers) | Un pianificatore alterna controlli e immagini in prove separate su web e Tkinter. |
| [Nucleo MCP diretto](../../../../benchmarks/ui-vision/ui_agent.py) | Il Model Context Protocol (MCP) espone strumenti nativi e visivi nello stesso ciclo. Nove casi offline riusciti. Con Sonnet, tre tentativi iniziali respinti dal controllo del protocollo e cinque riusciti con il prompt aggiornato. |
| [Registrazione in Kiri](../../../../benchmarks/ui-vision/step7.md) | Su Chromium e Tkinter, Daodan ha collegato tre clic nativi a tre funzioni Python distinte. La prova usa Mukade con risposte simulate. |
| [Finestra senza controlli nativi](../../../../benchmarks/ui-vision/window-vision.md) | Su Dear PyGui il primo clic ha aperto il menu. Nella [prova con due ritagli](../../../../benchmarks/ui-vision/window-sequence.md) il secondo clic ha raggiunto una nuova funzione Python, `showSimbadIDsWindow`. Ogni ritaglio conteneva un solo comando. |
| [ConvertX in Kiri](../../../../benchmarks/ui-vision/convertx.md) | Una funzione nel browser dopo la sola configurazione, quattro con il pianificatore locale. Nelle prove finali con Mukade si raggiungono le stesse quattro sia con i riferimenti nativi sia partendo da un ritaglio. |

Per risalire alle scelte di progetto, leggi [cosa riprendiamo da Alumnium, Midscene, Agent TARS e FlowState](../../../plans/esplorazione-ui-guidata-dall-ai/intake.md)
e il [disegno rivisto della memoria e del grafo degli stati](../../../plans/esplorazione-ui-guidata-dall-ai/memoria-e-stati.md).
Il [piano UI](../../../plans/esplorazione-ui-guidata-dall-ai.md) descrive anche le estensioni future.

[↑ Servizi](../../README.md#services) · **[Segui il caso «Salva» →](sessione.md)**
