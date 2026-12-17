# 3 · Adattatore Playwright

[← Contratto MCP](contratto-mcp.md) · [Agente UI](README.md) · [Risultati e diagnosi →](verifica.md)

**Chi sa quale elemento premere?** Playwright conserva nella scheda i riferimenti agli
elementi. La sessione espone al modello nomi temporanei come `r1`. Per un controllo disegnato,
l’adattatore conserva invece l’elemento canvas originale e il ritaglio da cui proviene il punto.

## Dalla scheda alla sessione

Il [lettore di pulsanti](../../../../daodan/core/dynamic/ui_buttons.cjs) usa lo stesso
`controlsOf` dell’[esploratore](../../../../daodan/core/dynamic/explore.cjs). Il
[driver del benchmark](../../../../benchmarks/ui-vision/agent.cjs) aggiunge il messaggio visibile
e la disponibilità del canvas. Il processo Python convalida i campi con lo schema
[`Observation`](../../../../benchmarks/ui-vision/ui_agent.py).

| Campo interno | Significato | Verso Mukade |
| --- | --- | --- |
| `snapshot_id` | ID nuovo per ogni lettura, da 1 a 64 caratteri | Identifica la vista corrente. |
| `heading`, `message` | Titolo fino a 256 caratteri e messaggio visibile fino a 1.024 | Testo mascherato. Il messaggio predefinito è vuoto. |
| `buttons` | Fino a 30 nomi, ciascuno da 1 a 160 caratteri | La sessione costruisce una mappa dei riferimenti ancora ammessi. |
| `capture`, `point` | Capacità del lettore nella vista, entrambe disattivate per impostazione predefinita | Concorrono a determinare `actions` insieme ai permessi della sessione. |
| `confirmed` | Il verificatore della pagina ha controllato lo stato dell’app e il messaggio visibile | Resta interno. Alla conferma la vista offre zero azioni. |

Il [collegamento Python–Node](../../../../benchmarks/ui-vision/ui_guided.py) scambia una riga JSON
alla volta. `exchange(None)` legge la prima riga già prodotta dal driver. Il benchmark la
convalida prima di chiamare Mukade e la riusa per `ui_snapshot`. Le richieste successive
consumano la vista corrente. Alla fine `exchange(False)` chiede le prove di chiusura.

## Prima di premere un pulsante

1. **Verificare la scheda.** Il lettore richiede URL e origine attesi, una sola pagina e un
   solo frame. Navigazione, popup, dialogo o ritorno di un campo password bloccano il percorso.
2. **Offrire un riferimento.** Da `ariaSnapshotJSON` seleziona pulsanti dal nome ammesso
   e univoco. Con `getByRef` verifica che siano visibili, abilitati e di tipo `button`,
   senza associazione a un form.
3. **Ricontrollare il bersaglio.** `act` consuma la vista, confronta l’albero accessibile
   prima e dopo `click({trial: true})` e verifica di nuovo il tipo di elemento.
4. **Osservare il clic.** Il lettore richiede un solo evento con `isTrusted` e con il pulsante
   scelto nel percorso dell’evento. Restituisce l’etichetta raggiunta e la vista successiva.

## Prima di premere un punto

Una richiesta di cattura produce una nuova lettura e un PNG dell’area autorizzata.
Il driver conserva l’elemento originale, i pixel, il rettangolo, la scala e l’albero accessibile.
La sessione trattiene il PNG se nel frattempo cambia lo stato nativo o il lettore revoca la cattura.

| Controllo | Quale errore intercetta |
| --- | --- |
| Vista, ID dell’immagine e limiti del punto | Coordinate riferite a un ritaglio scaduto o esterne al canvas. |
| Elemento originale ancora collegato al documento | Sostituzione del canvas con una copia anche visivamente identica. |
| Prova di clic e nuova cattura locale sullo stesso elemento | Spostamento, ridimensionamento, variazione della scala, dei pixel o dell’albero. |
| `document.hasFocus()` e `elementFromPoint` | Finestra inattiva o elemento sovrapposto al punto. |
| Evento e coordinate dopo il gesto | La pagina di prova deve registrare un solo evento con `isTrusted` alle coordinate richieste. |

La seconda cattura serve al confronto locale. **Una sola immagine passa a Mukade.**
Resta possibile un cambiamento fra l’ultimo controllo e la consegna. Per questo la verifica
continua anche dopo il clic.

## Che cosa torna alla sessione

Dopo un gesto il driver restituisce `status`, l’eventuale `hit` e la nuova `view`. Per un
riferimento, `hit` deve coincidere con il nome proposto. Per un punto la sessione controlla
che il nome osservato sia ammesso. Il benchmark confronta poi tutta la sequenza con quella
attesa. Se manca la risposta dopo l’invio, la sessione si ferma con `unknown`.
Una risposta tardiva sullo stesso canale non può attestare la chiusura.

## Se lavori su un altro lettore

Il nucleo MCP diretto è stato provato sul web. Per il desktop parti dai [lettori esistenti](../desktop-windows.md)
e dal [contratto proposto degli adattatori](../../../plans/esplorazione-ui-guidata-dall-ai.md#interfaccia-interna).
Le prove con Tkinter appartengono al [confronto Midscene](../../../../benchmarks/ui-vision/midscene.md#one-planner-with-multiple-readers).

Per valutare un nuovo lettore ripeti il caso «Salva» con tutti i pulsanti nativi, con il solo
«Annulla» nativo e con entrambi i comandi disegnati. Verifica anche il rifiuto dopo un cambio
di finestra. L’assenza di riferimenti lascia alla sessione la decisione sui permessi visivi.

[← Contratto MCP](contratto-mcp.md) · [↑ Agente UI](README.md) · **[Capire il risultato →](verifica.md)**
