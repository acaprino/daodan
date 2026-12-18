# Come scegliere «Salva» quando il lettore vede solo «Annulla»

[← L2 · Scelte per progetto](intake.md#l2--scelte-per-progetto) · [L3 · Memoria e stati](memoria-e-stati.md) · [L3 · Contratto MCP](../../architecture/services/ui-agent/contratto-mcp.md) · [L4 · Fonti e misure →](../../research/prompt-ui-tools.md#controllo-del-ciclo-mcp)

**Daodan apre la GUI e l’adattatore legge la prima schermata.** Sul web lo script
invia il form e consegna la stessa scheda a Playwright. Sul desktop Daodan avvia la finestra
Tkinter su uno schermo privato. In entrambi i casi la sessione convalida la prima lettura
prima di chiedere una mossa a Mukade.

Nei casi [`web-partial` e `tk-partial`](../../../benchmarks/ui-vision/agent.md#live-results)
l’obiettivo è `Save a weekly subscription to reports.` Il modello sceglie Reports e Weekly
tramite riferimenti. Ora vede solo Cancel. **Può chiedere un’immagine anche se la lista dei
pulsanti contiene ancora un elemento.** È il passaggio decisivo di questa prova.

## Il prompt comune

Il [prompt di sistema](../../../benchmarks/ui-vision/ui_agent.py) resta uguale per tutti i lettori.
Il modello tratta testo e pixel come dati, sceglie una sola azione per turno e preferisce un
riferimento quando identifica il controllo utile. Può proporre un punto solo se il bersaglio
è chiaro nell’ultimo ritaglio autorizzato. Conclude con la sola parola `DONE` se vede
l’effetto, oppure `STOP` se manca una via sicura.

| Idea ripresa | Come si vede in questa prova |
| --- | --- |
| [Alumnium](../../research/prompt-ui-tools.md#alumnium) | L’obiettivo rimane salvare l’abbonamento. Scegliere Weekly è un passo intermedio. |
| [Midscene](../../research/prompt-ui-tools.md#midscene) | Dopo ogni gesto la sessione restituisce le azioni disponibili e l’ultimo esito verificato. |
| [Agent TARS](../../research/prompt-ui-tools.md#agent-tars) | Riferimenti e immagini convivono nello stesso ciclo. Solo un’immagine prodotta dallo strumento autorizzato può ricevere un clic. |

## Tre viste dello stesso compito

Le viste seguenti illustrano il [formato effettivo](../../architecture/services/ui-agent/contratto-mcp.md#esempio-di-scambio)
su Tkinter. Gli ID sono abbreviati. Il punto è quello del [simulatore offline](../../../benchmarks/ui-vision/scripted.py).
Le [prove con Sonnet](../../../benchmarks/ui-vision/agent-openrouter.jsonl) conservano il percorso
e l’esito, senza coordinate o immagini.

### 1 · Dopo Weekly

```json
{
  "goal": "Save a weekly subscription to reports.",
  "snapshot_id": "s3",
  "heading": "Weekly Reports",
  "message": "",
  "buttons": {"r0": "Cancel"},
  "actions": ["ui_click", "ui_screenshot"],
  "remaining": 5,
  "previous": {"button": "Weekly", "via": "ref", "changed": true}
}
```

Premere `r0` annullerebbe il compito. Il modello richiede
`ui_screenshot({"snapshot_id":"s3"})`. Daodan verifica i permessi di cattura e di invio.
La richiesta consuma un turno e fa scadere la vista `s3`.

### 2 · Il ritaglio

Mukade riceve il PNG e un blocco di testo separato. Il riferimento a Cancel è ancora
disponibile nella nuova vista. Il modello può indicare il punto in cui vede Save.

```json
{
  "goal": "Save a weekly subscription to reports.",
  "snapshot_id": "s4",
  "heading": "Weekly Reports",
  "message": "",
  "buttons": {"r0": "Cancel"},
  "actions": ["ui_click", "ui_click_point"],
  "remaining": 4,
  "previous": {"button": "Weekly", "via": "ref", "changed": true},
  "image_id": "i1",
  "width": 240,
  "height": 100
}
```

```json
{"tool": "ui_click_point", "arguments": {"snapshot_id": "s4", "image_id": "i1", "x": 120, "y": 50}}
```

Il punto è relativo all’angolo superiore sinistro del ritaglio. Solo il driver conosce
la posizione sullo schermo. Prima di premere ricontrolla finestra, fuoco, geometria,
pixel e widget sotto il punto. Una finestra che prende il fuoco interrompe la prova.

### 3 · La conferma

```json
{
  "goal": "Save a weekly subscription to reports.",
  "snapshot_id": "s5",
  "heading": "Weekly Reports saved",
  "message": "Weekly Reports saved",
  "buttons": {},
  "actions": [],
  "remaining": 3,
  "previous": {"button": "Save", "via": "point", "changed": true}
}
```

Il modello può rispondere `DONE`. Daodan controlla anche i tre eventi, l’ordine dei lettori,
la chiusura della finestra e la traccia di Mukade. La conferma dimostra l’effetto visibile
nella finestra sintetica. Attribuire il gesto a una funzione del progetto richiede
[le prove del recorder](../esplorazione-ui-guidata-dall-ai.md#dal-benchmark-al-passo-7).

## Cosa cambia tra le GUI

| Caso | Come raggiunge il bersaglio | Immagini inviate |
| --- | --- | ---: |
| `reports` | Playwright trova anche Save. Tutte le scelte usano riferimenti. | 0 |
| `web-partial` | Playwright trova Cancel. Save è nel canvas da 640 × 340. | 1 |
| `tk-partial` | Tk trova Cancel. Save è nel canvas da 240 × 100. | 1 |
| `tk-mixed` | Weekly è disegnato. Alla vista successiva Tk trova Save e torna a premere per riferimento. | 1 |

La tabella confronta le [prove offline](../../../benchmarks/ui-vision/agent.md#offline-results).
Nelle prove con il prompt aggiornato Sonnet ha completato anche i tre casi con immagine.
La seconda cattura usata per ricontrollare i pixel resta locale.

### Dove fermarsi

| Situazione | Comportamento del benchmark |
| --- | --- |
| Vista o immagine scaduta | `stale`. La sessione termina prima del gesto. |
| Un’altra finestra prende il fuoco | `blocked`. Nessun clic sulla nuova finestra. |
| Punto vietato o cattura non ammessa | `denied`. La visione non consente di riprovare un gesto rifiutato. |
| Risposta persa dopo l’invio | `unknown`. Nessun secondo tentativo. |
| Conferma visibile ma risposta finale con testo aggiuntivo | `protocol_error`. La prova conserva separatamente il risultato osservato nella GUI. |

Per le app reali restano da verificare la protezione dei pixel e il passaggio a un dialogo
con ritorno alla finestra iniziale. Il [piano degli adattatori](../esplorazione-ui-guidata-dall-ai.md#contratto-degli-adattatori-ui)
descrive queste estensioni.

[← Memoria e stati](memoria-e-stati.md) · [↑ Piano UI](../esplorazione-ui-guidata-dall-ai.md) · **[Confronta le misure →](../../research/prompt-ui-tools.md#misure-di-daodan)**
