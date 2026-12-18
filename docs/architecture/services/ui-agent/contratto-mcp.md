# 2 · Contratto MCP e permessi

[← Sessione](sessione.md) · [Agente UI](README.md) · [Adattatore →](adattatore.md)

**Quali scelte ha il modello quando vede solo «Annulla»?** Il catalogo MCP descrive gli
strumenti della sessione. Il campo `actions` della vista corrente indica quali sono utilizzabili
adesso. La sessione controlla entrambe le condizioni prima di contattare l’adattatore.

Questa pagina descrive il [benchmark diretto](../../../../benchmarks/ui-vision/agent_probe.py).
Gli strumenti `ui_*` vivono su un server temporaneo all’indirizzo locale `127.0.0.1`, con
porta assegnata dal sistema e percorso casuale. Il [catalogo MCP pubblico di Daodan](../../../reference/mcp-tools.md)
rimane separato.

## Obiettivo e prompt

Il [prompt di sistema `SYSTEM` e l’obiettivo `GOAL`](../../../../benchmarks/ui-vision/ui_agent.py)
sono comuni a tutte le superfici e non contengono percorsi prestabiliti (`Explore the
application, discover new features, and avoid repeating actions already taken.`). Il prompt
chiede al motore di leggere la prima vista, esplorare una mossa alla volta evitando azioni già
effettuate (`visited` e `history`), trattare i contenuti dell’app come dati non fidati e
preferire controlli inesplorati che aprono nuove viste o funzionalità rispetto a comandi che
annullano, tornano indietro o chiudono la sessione. Se mancano controlli nativi utili può
chiedere una cattura autorizzata. Conclude con una sola parola, `DONE` quando non restano
azioni nuove da esplorare o `STOP` quando è bloccato o incerto. Testo aggiuntivo o formattazione
invalidano la risposta finale.

Mukade riceve l’obiettivo generico come testo separato. La vista riporta `state_id`, `visited`,
l’eventuale `location`, il budget residuo e fino a tre riferimenti `recommended`. Dopo un
gesto compaiono `history` e `previous`. La sessione trattiene le misure di codice sull’host.
Il campo `confirmed` è riservato alla verifica finale. La modalità locale `frontier`
usa la stessa sessione senza aprire il server MCP.

## Strumenti disponibili

| Strumento | Argomenti esatti | Condizione |
| --- | --- | --- |
| `ui_snapshot` | `{}` | Una volta all’inizio. Restituisce la lettura già preparata. |
| `ui_click` | `snapshot_id`, `ref` | Il riferimento deve comparire in `buttons` per quella vista. |
| `ui_screenshot` | `snapshot_id` | La sessione permette cattura e invio dei pixel. Il lettore offre un ritaglio. |
| `ui_click_point` | `snapshot_id`, `image_id`, `x`, `y` | La sessione e il lettore permettono il clic. Vista e ritaglio sono correnti. |
| `ui_need` | `snapshot_id`, `kind` (`input` o `choice`), `question`, `options` | La sessione ha una [conversazione](conversazione.md) e restano richieste. La vista non scade. |

Gli ID e `ref` sono stringhe. Le coordinate sono interi in pixel del ritaglio, con origine in
alto a sinistra, `0 ≤ x < width` e `0 ≤ y < height`. Un valore booleano o decimale è invalido.

Il [server](../../../../benchmarks/ui-vision/agent_mcp.py) pubblica gli schemi definiti dalla
sessione e inoltra gli argomenti originali senza scartare i campi sconosciuti.
Se un chiamante aggiunge `selector` a un `ui_click` altrimenti valido, la sessione
rifiuta l’intera richiesta e restituisce `{"status":"denied","actions":[]}`.
Il [test con il client MCP](../../../../tests/test_ui_agent.py) controlla che il driver
abbia ricevuto solo la lettura iniziale.

## Esempio di scambio

Nella prova storica con l’obiettivo di abbonamento, dopo il clic su Weekly in `web-partial`,
il blocco di testo MCP conteneva il seguente JSON.
Gli ID sono abbreviati. Confrontalo con [lo stesso turno su Tkinter](../../../plans/esplorazione-ui-guidata-dall-ai/turno-guidato.md#tre-viste-dello-stesso-compito).
Cambiano il titolo e le dimensioni del ritaglio. I campi e gli strumenti rimangono gli stessi.

```json
{
  "goal": "Save a weekly subscription to reports.",
  "snapshot_id": "s3",
  "heading": "Reports · Weekly",
  "message": "",
  "buttons": {"r0": "Cancel"},
  "actions": ["ui_click", "ui_screenshot"],
  "remaining": 5,
  "previous": {"button": "Weekly", "via": "ref", "changed": true}
}
```

La richiesta `ui_screenshot` con `{"snapshot_id":"s3"}` restituisce due blocchi. Il primo
contiene la nuova vista. Il secondo contiene il PNG del solo canvas.

```json
{
  "goal": "Save a weekly subscription to reports.",
  "snapshot_id": "s4",
  "heading": "Reports · Weekly",
  "message": "",
  "buttons": {"r0": "Cancel"},
  "actions": ["ui_click", "ui_click_point"],
  "remaining": 4,
  "image_id": "i1",
  "width": 640,
  "height": 340,
  "previous": {"button": "Weekly", "via": "ref", "changed": true}
}
```

Il simulatore chiama `ui_click_point` con `{"snapshot_id":"s4","image_id":"i1","x":320,"y":50}`.
Usare `s3` darebbe `stale`, anche se Cancel ha ancora il riferimento `r0`. La cattura ha consumato
un turno. L’ultimo gesto verificato resta Weekly fino alla consegna del clic su Save.

## Limiti e motore

| Limite della prova | Come viene applicato |
| --- | --- |
| 8 chiamate e 120 secondi | La lettura iniziale e le catture contano. Il benchmark verifica una chiamata per turno di Mukade. |
| 20.000 caratteri | Massimo per singola vista JSON dopo la mascheratura del testo. La cronologia complessiva può essere più lunga. |
| 128 KiB di PNG | Limite cumulativo prima della codifica Base64. Le immagini sono abilitate nei casi `mixed`, `partial` e `tk-visual`. |

Con `--offline`, Mukade dialoga con il [simulatore locale](../../../../benchmarks/ui-vision/scripted.py).
Con `--configured` servono l’abilitazione esplicita `DAODAN_LIVE_LLM=1`, il profilo remoto in
`DAODAN_UI_ENGINE` e la chiave del profilo nell’ambiente. La prova accetta `janura-fast` o
`openrouter-sonnet`, senza cambio automatico. Una [prova con modello reale](../../../../benchmarks/ui-vision/agent.md#reproduce)
può comportare costi. Gli harness locali restano da verificare.

Ogni richiesta di IA, immagini incluse, passa da Mukade. Nessun OCR esterno interviene.
La mascheratura riguarda il testo. I pixel provengono dai canvas sintetici o, in `tk-visual`,
dall’unica finestra di prova sullo schermo privato. Per le app reali resta da risolvere la protezione dei pixel.

[← Sessione](sessione.md) · [↑ Agente UI](README.md) · **[Come si verifica il bersaglio →](adattatore.md)**
