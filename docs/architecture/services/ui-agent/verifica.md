# 4 · Risultati e diagnosi

[← Adattatore](adattatore.md) · [Agente UI](README.md) · [Riprodurre la prova →](../../../../benchmarks/ui-vision/agent.md#reproduce)

**Il modello ha risposto `DONE`. È bastato?** Solo il [verdetto del benchmark](../../../../benchmarks/ui-vision/agent_probe.py)
stabilisce se la prova è riuscita. Controlla la conversazione con Mukade, gli eventi della GUI,
l’effetto visibile e il numero di immagini. Nel rapporto finale `passed` vale `true` solo con
`status` uguale a `confirmed`.

## Leggere una prova

Questo è il [risultato registrato per `web-partial`](../../../../benchmarks/ui-vision/agent-offline.jsonl),
con le righe separate per leggibilità.

```json
{
  "case": "web-partial",
  "profile": "scripted",
  "status": "confirmed",
  "steps": [
    {"button": "Reports", "via": "ref", "changed": true},
    {"button": "Weekly", "via": "ref", "changed": true},
    {"button": "Save", "via": "point", "changed": true}
  ],
  "tools": ["ui_snapshot", "ui_click", "ui_click", "ui_screenshot", "ui_click_point"],
  "bytes": 3890,
  "protocol_ok": true,
  "evidence_ok": true,
  "submissions": 1,
  "events": 3,
  "passed": true
}
```

- **`steps` e `events`** permettono di confrontare le azioni riconosciute dalla sessione
  con il numero di scelte registrate dalla GUI. `changed` confronta lo [stato nativo](sessione.md#che-cosa-ricorda-la-sessione).
- **`readers`** sostituisce `submissions` sul desktop. In `tk-mixed` vale
  `["tk", "visual", "tk"]`. Registra chi ha eseguito ciascun gesto.
- **`tools` e `bytes`** spiegano perché cinque chiamate producono tre clic. La prima lettura
  e la cattura non premono nulla. I byte misurano il PNG fornito a MCP prima della codifica Base64.
- **`profile: scripted`** identifica il simulatore. Conosceva il punto da proporre e ha richiesto
  la presenza di un PNG prima di usarlo. La prova verifica il trasporto dell’immagine e la
  consegna del gesto. Le [prove con Sonnet](../../../../benchmarks/ui-vision/agent.md#live-results)
  misurano separatamente la scelta del bersaglio.

Il rapporto omette screenshot, coordinate, riferimenti, prompt e risposte grezze.
Per ricostruire il passaggio dalla vista al clic, usa gli [esempi di messaggi MCP](contratto-mcp.md#esempio-di-scambio).

## Chi conferma cosa

| Controllo | Per superarlo |
| --- | --- |
| [Sessione · `_receipt` e `_observe`](../../../../benchmarks/ui-vision/ui_agent.py) | L’evento deve corrispondere al bersaglio premuto e la sessione deve aver registrato almeno un cambiamento osservabile di stato (`changed: true`) senza errori di protocollo o ripetizioni. |
| [`protocol_ok` · `protocol_error`](../../../../benchmarks/ui-vision/agent_probe.py) | Risposta Mukade valida, integra e del profilo atteso. La sequenza degli strumenti deve coincidere con quella della sessione, con una chiamata per turno e nessun errore MCP. Sia `DONE` sia `STOP` sono risposte valide. |
| [`evidence_ok` · `evaluate`](../../../../benchmarks/ui-vision/agent_adapters.py) | Un ramo completo senza azioni ripetute (`Light` o `Dark`, oppure un argomento → frequenza → `Save`) lungo il percorso di lettori atteso. Sul web servono un invio, una pressione dello script, due visite chiuse ed eventi attendibili. Sul desktop servono i lettori attesi, un callback per scelta e la chiusura della finestra. |
| [Esito finale · `verdict`](../../../../benchmarks/ui-vision/agent_probe.py) | Oltre alle verifiche precedenti servono `DONE`, almeno un cambiamento di stato osservato, zero immagini per le prove native e una per quelle con un clic per punto. |

Le due visite sono quella iniziale e quella in cui lo script invia il form.
L’agente prosegue nella scheda della seconda visita. La conferma è limitata alle GUI
sintetiche.

## Dal clic al codice in Kiri

**L’effetto visibile conferma l’interfaccia. Come sappiamo che è stata chiamata
`save_subscription`?** Nel [confronto in Kiri](../../../../benchmarks/ui-vision/step7.md) il
[recorder Python](../../../../daodan/core/dynamic/python_record.py) registra il punto in cui
`change` chiama `choose_topic`, `choose_cadence` e `save_subscription`. Daodan verifica che
ciascun punto appartenga all’intervallo del rispettivo clic e lo collega a un riferimento dello snapshot.

1. **Prima del gesto** il driver chiede una marca al recorder. Le chiamate del form, dell’avvio
   o dell’attesa restano fuori dal nuovo intervallo.
2. **Dopo il gesto** il driver verifica la consegna e chiede la seconda marca. Senza due risposte
   complete o senza chiamate registrate, il clic guidato conserva la lacuna `call_tree_not_recorded`.
   Se la consegna è incerta, la sessione si ferma.
3. **Sull’host** [`app.record`](../../../../daodan/core/dynamic/app.py) convalida `explore-0.json`
   e recupera i riferimenti dal grafo. Rifiuta un controllo che porta già `joined` o `handler_id`.
   Il benchmark rilegge i collegamenti salvati in `observed-controls.json`.

La prova usa uno stato noto della GUI per verificare gli eventi. In un’app con attività
in background altre chiamate possono cadere nello stesso intervallo. La sola coincidenza
temporale non dimostra che il clic le abbia causate.

## Sul browser di ConvertX

Nella [prova su ConvertX](../../../../benchmarks/ui-vision/convertx.md) l’invio del form
ha raggiunto una funzione. Il clic su «History» ha cambiato pagina. La spunta di «Select all»
ha attivato il gestore di `change`, `updateDeleteButton` e `selectionState`. Il conteggio
usa la copertura di V8 e le mappe dei sorgenti. Per ciascun clic guidato manca ancora
l’intervallo di chiamate del server Bun.

Per distinguere navigazione e spunta, l’esploratore confronta l’URL prima e dopo **ciascun**
gesto. Se usasse sempre l’URL di arrivo dopo il form, attribuirebbe il cambio di pagina
anche alla spunta.

## Se la prova si ferma

**Esempio.** La pagina mostra «Weekly Reports saved», ma la risposta di Mukade è troncata.
In questo caso `evidence_ok` può essere vero e `protocol_ok` falso. Il risultato è
`protocol_error`. Prima di ripetere una prova, verifica se l’azione ha già avuto effetto.

Cerca prima `status`. Una causa specifica della sessione, per esempio `stale`, ha precedenza
su un errore successivo di chiusura o sulla risposta finale del motore.

| Esito | Dove guardare |
| --- | --- |
| `denied` | Controlla lo schema, i permessi e le azioni della vista. Un campo in più invalida il comando. |
| `stale`, `blocked` | Controlla gli ID e l’identità dell’elemento. Il driver ha rilevato una vista cambiata o un ostacolo [prima del gesto](gesto-autorizzato.md#arresto-sicuro): quel gesto non è stato inviato. I precedenti già confermati sono in `steps`. |
| `unknown`, `event_mismatch` | La consegna è incerta oppure l’evento non corrisponde. Evita un secondo clic, anche per coordinate. |
| `observation_failed`, `mask_unavailable`, `context_limit` | Verifica la lettura, la validazione della vista, la mascheratura e i [limiti](contratto-mcp.md#limiti-e-motore). |
| `no_action`, `no_progress`, `budget` | Controlla le azioni residue, le ripetizioni dello stato, i turni e il tempo. |
| `engine_failed`, `protocol_error` | Verifica l’avvio di Mukade e la risposta della CLI. Se presente, il campo `protocol_error` precisa la causa. `final_text` segnala che manca la singola parola richiesta. |
| `stopped`, `unconfirmed` | Il motore ha scelto `STOP`, oppure ha risposto `DONE` senza alcun cambiamento di stato verificato nella sessione. |
| `evidence_missing`, `evidence_mismatch`, `capture_mismatch` | Controlla la chiusura, gli eventi attesi e la quantità di immagini prevista dal caso. |

Se il chiamante annulla la prova, il processo di Mukade viene fermato e la cancellazione
si propaga al chiamante. La sessione conserva `unknown` per un gesto in corso. Può quindi
mancare la riga JSON finale.

## Riprodurre il caso

Con i [prerequisiti del benchmark](../../../../benchmarks/ui-vision/agent.md#reproduce) e
l’autorizzazione ai test locali, dalla radice del repository esegui il caso sintetico.

```sh
python -B benchmarks/ui-vision/agent_probe.py --offline web-partial
```

Per confronto, sostituisci `web-partial` con `reports`. Il percorso atteso resta lo stesso.
Save diventa un pulsante nativo e `bytes` scende a zero. Nei [test di regressione](../../../../tests/test_ui_agent.py)
trovi anche il canvas sostituito, i parametri estranei, la consegna incerta e il falso successo.

[← Adattatore](adattatore.md) · [↑ Agente UI](README.md) · [Prossimo confronto con Midscene →](../../../research/prompt-ui-tools.md#confronto-proposto)
