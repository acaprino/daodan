# Agente UI di Daodan

[← Passo 7](../../steps/07-run-and-observe.md) · [L3 · Servizi](../../README.md#services) · [Scelte per progetto →](../../../plans/esplorazione-ui-guidata-dall-ai/intake.md)

**Come si prosegue nella finestra già aperta quando lo script si ferma?** L’agente UI
ha il compito di scegliere una mossa, farla eseguire una sola volta e verificare che
abbia avvicinato l’app all’obiettivo.

[`daodan.ui`](../../../../daodan/ui/README.md) individua le interfacce e i possibili comandi
di avvio. Qui partiamo dall’app che il passo 7 ha già avviato in Kiri. Il codice della sessione
è in [`daodan/core/dynamic/`](../../../../daodan/core/dynamic/).

## Dove siamo

| Percorso | Cosa fa | Stato |
| --- | --- | --- |
| Passo 7 ordinario | Esegue gli script di esplorazione. Sul web può osservare la scheda raggiunta dopo l’invio di un form con password. Sul desktop usa i lettori della finestra. | In uso |
| [Sessione testuale](../../../../benchmarks/ui-vision/session.md) | Mukade chiede al modello di scegliere un pulsante tra quelli ammessi. Playwright verifica il clic nella stessa scheda. | Prototipo su pagine simulate |
| [Sessione Midscene](../../../../benchmarks/ui-vision/midscene.md#one-planner-with-multiple-readers) | Lo stesso agente alterna controlli nativi e immagini fra schermate successive, su web e Tkinter. | Benchmark separato |
| [Sessione tramite MCP](../../../../benchmarks/ui-vision/agent.md) | Il lettore vede «Annulla». La sessione può fornire una cattura per raggiungere «Salva» e poi leggere la conferma nativa. | Quattro prove web con Mukade e risposte programmate |

Configurare un motore in Daodan lascia disattivata la guida automatica del passo 7.
Ogni richiesta di AI, immagini comprese, passa da Mukade. La sessione conserva le autorizzazioni.

## Seguire un clic nel codice

Nel [caso dei report](../../../../benchmarks/ui-vision/openrouter-session.jsonl) lo script invia
il form una volta. Il modello sceglie in successione `Reports`, `Weekly` e `Save`.
Per capire cosa dimostra l’ultimo clic, segui la sessione testuale.

| Passaggio | Dove leggere | Responsabilità |
| --- | --- | --- |
| 1. Riprendere la pagina | [`explore.cjs`](../../../../daodan/core/dynamic/explore.cjs) → [`session.cjs`](../../../../benchmarks/ui-vision/session.cjs) | Dopo aver misurato l’invio, l’esploratore può consegnare la scheda a `pilot.onArrival`. Il benchmark fornisce questa funzione. |
| 2. Osservare | [`ui_buttons.cjs` · `attach`, `observe`](../../../../daodan/core/dynamic/ui_buttons.cjs) | Playwright conserva i riferimenti reali. L’adattatore restituisce ID della vista, titolo, pulsanti e stato dell’obiettivo. |
| 3. Scegliere | [`ui_session.py` · `guide`, `_choice`](../../../../daodan/core/dynamic/ui_session.py) | L’host maschera il contesto, esclude nomi ambigui e tentativi già fatti nello stesso stato, poi valida la risposta del modello. |
| 4. Eseguire | [`ui_buttons.cjs` · `act`](../../../../daodan/core/dynamic/ui_buttons.cjs) | Consuma la vista, ricontrolla pagina e bersaglio, preme una volta e osserva quale elemento ha ricevuto l’evento. |
| 5. Concludere | [`session.cjs` · `confirmed`](../../../../benchmarks/ui-vision/session.cjs) → [`ui_guided.py` · `run_case`](../../../../benchmarks/ui-vision/ui_guided.py) | La pagina di prova confronta la scelta salvata con la conferma visibile. Il runner confronta gli eventi con i passi verificati e controlla che le visite siano chiuse. |

### Contratto del prototipo testuale

```python
report = await ui_session.guide(adapter, engine, goal=goal, allowed=allowed)
```

- `adapter(None)` legge la prima vista. `engine` riceve il contesto mascherato, senza strumenti.
- Il modello restituisce soltanto `snapshot_id` e `ref`. Con `ref: null` chiede di fermarsi.
  Solo l’host può inviare la scelta convalidata ad `adapter(command)`.
- L’adattatore restituisce l’esito e, dopo l’esecuzione, il bersaglio raggiunto e la nuova vista.
  Il rapporto contiene `status` e `steps`. Il limite è di otto turni con 120 secondi predefiniti.

### Come interpretare il risultato

| Dato | Cosa sappiamo |
| --- | --- |
| Passo con `"status": "executed"` | Il driver ha completato il comando. Occorre ancora verificare il destinatario. |
| Passo con `"verified": true` | L’adattatore ha osservato un singolo clic del browser sul pulsante scelto (`event.isTrusted`). |
| Rapporto con `"status": "confirmed"` | La verifica indipendente dell’obiettivo è riuscita. Per collegare il gesto al codice servono le prove del recorder. |
| `stale` o `denied` | Vista superata o azione fuori dall’insieme ammesso. La sessione termina senza inviare altri clic. |
| `unknown` o `event_mismatch` | Consegna incerta o evento diverso da quello atteso. La sessione termina senza ripetere il gesto. |

## Se lavori su un lettore

Parti dal [contratto degli adattatori](../../../plans/esplorazione-ui-guidata-dall-ai.md#interfaccia-interna).
Tieni separati lettura dei controlli, cattura, invio dei pixel e input a coordinate. Il lettore
conserva l’identità del bersaglio. Un cambio di finestra richiede una nuova lettura.

- **Web.** [Consegna della scheda](../../../../tests/test_ui_arrival.py) e [rifiuto di riferimenti scaduti o inventati](../../../../tests/test_ui_guided.py).
- **Desktop.** [Lettori Tk e AT-SPI](../desktop-windows.md) e [scelta del lettore in `readWindow`](../../../../daodan/core/dynamic/app.cjs).
- **Visione.** [Cambio del lettore e divieto di un secondo clic](../../../../benchmarks/ui-vision/readers.test.cjs) e [verifica delle immagini inviate](../../../../tests/test_midscene_probe.py).

## Nucleo MCP nel benchmark

1. [Playwright](../../../../benchmarks/ui-vision/agent.cjs) legge la scheda lasciata dallo script.
2. [La sessione](../../../../benchmarks/ui-vision/ui_agent.py) conserva obiettivo, azioni già provate,
   ultimo effetto e budget. Offre i riferimenti correnti e valuta separatamente cattura, invio e clic per punto.
3. [Il server MCP](../../../../benchmarks/ui-vision/agent_mcp.py) presenta gli strumenti a Mukade.
   La sessione usa gli stessi schemi per controllare i parametri originali. Se un campo è
   estraneo, rifiuta l’intero comando. Ogni gesto consuma la vista prima dell’invio.
4. [Il benchmark](../../../../benchmarks/ui-vision/agent_probe.py) assegna `confirmed` solo se
   la traccia di Mukade, gli eventi del browser e la conferma visibile concordano.
   Nel [caso web-partial](../../../../benchmarks/ui-vision/agent-offline.jsonl) è bastata una sola immagine.
   Se il canvas cambia o viene sostituito da una copia identica, [il test](../../../../tests/test_ui_agent.py)
   verifica che il clic venga rifiutato.

Il simulatore conosceva la posizione di «Salva». La [prossima prova](../../../research/prompt-ui-tools.md#confronto-proposto)
misura se il modello configurato riconosce la lacuna da solo e trova il pulsante quando cambia posizione.

[↑ Piano UI](../../../plans/esplorazione-ui-guidata-dall-ai.md) · [Prompt ed esempi](../../../plans/esplorazione-ui-guidata-dall-ai/turno-guidato.md) · [Fonti, licenze e prove →](../../../research/prompt-ui-tools.md)
