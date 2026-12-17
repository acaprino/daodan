# Agente UI di Daodan

[← Passo 7](../../steps/07-run-and-observe.md) · [L3 · Servizi](../../README.md#services) · [Segui una sessione →](sessione.md)

**Daodan apre l’app. L’adattatore legge la schermata.** Sul web lo script invia il form
e mantiene aperta la scheda. Sul desktop il lettore cerca i pulsanti nella finestra attiva.
Nel benchmark, dopo questa prima osservazione, l’agente può chiedere una mossa a Mukade.

| Domanda | Risposta breve |
| --- | --- |
| Chi legge e preme? | Playwright sul web, Tk per Tkinter, AT-SPI per GTK quando espone i controlli. |
| Se manca un pulsante? | L’agente può chiedere un ritaglio autorizzato. Su desktop Midscene fornisce la cattura e il clic per punto. Alla vista successiva il driver riprova la lettura nativa, se abilitata. |
| Cambia il modello? | Il prompt e l’obiettivo restano gli stessi. Testo e immagini passano da Mukade al motore selezionato. |
| È attivo nelle analisi? | La guida tramite modello funziona nel [benchmark](../../../../benchmarks/ui-vision/agent.md). Il passo 7 ordinario usa il giro scritto. Il codice dei progetti analizzati gira soltanto in Kiri. |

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
| Come verificare il destinatario del gesto sul web e sul desktop | [3 · Adattatori e controlli prima del clic](adattatore.md) |
| Quando una prova passa e come indagare un arresto | [4 · Risultati e diagnosi](verifica.md) |
| Come si passa da «Salva» alla funzione eseguita | [Il clic e il codice in Kiri](verifica.md#dal-clic-al-codice-in-kiri) |

## Dove siamo

| Percorso | Cosa copre |
| --- | --- |
| [Rilevamento UI](../../../../daodan/ui/README.md) | Al passo 4 individua le interfacce e i possibili comandi di avvio. |
| [Esplorazione ordinaria](../../steps/07-run-and-observe.md) | Al passo 7 può leggere la scheda dopo l’invio di un form. Sul desktop usa i [lettori della finestra](../desktop-windows.md). |
| [Prototipo testuale](../../../../benchmarks/ui-vision/session.md) | Il modello sceglie un pulsante alla volta tramite Mukade, con gli strumenti disabilitati. |
| [Confronto con Midscene](../../../../benchmarks/ui-vision/midscene.md#one-planner-with-multiple-readers) | Un pianificatore alterna controlli e immagini in prove separate su web e Tkinter. |
| [Nucleo MCP diretto](../../../../benchmarks/ui-vision/ui_agent.py) | Il Model Context Protocol (MCP) espone strumenti nativi e visivi nello stesso ciclo. Nove casi offline riusciti. Con Sonnet, tre tentativi iniziali respinti dal controllo del protocollo e cinque riusciti con il prompt aggiornato. |
| [Registrazione in Kiri](../../../../benchmarks/ui-vision/step7.md) | Su Chromium e Tkinter, Daodan ha collegato tre clic nativi a tre funzioni Python distinte. La prova usa Mukade con risposte simulate. |
| [ConvertX in Kiri](../../../../benchmarks/ui-vision/convertx.md) | Con il modello reale, da una a quattro funzioni osservate nel browser. Nascondendo il riferimento a «History» si ottiene lo stesso risultato con un ritaglio. Le chiamate del server Bun restano da verificare. |

Per risalire alle scelte di progetto, leggi [cosa riprendiamo da Alumnium, Midscene, Agent TARS e FlowState](../../../plans/esplorazione-ui-guidata-dall-ai/intake.md)
e il [disegno rivisto della memoria e del grafo degli stati](../../../plans/esplorazione-ui-guidata-dall-ai/memoria-e-stati.md).
Il [piano UI](../../../plans/esplorazione-ui-guidata-dall-ai.md) descrive anche le estensioni future.

[↑ Servizi](../../README.md#services) · **[Segui il caso «Salva» →](sessione.md)**
