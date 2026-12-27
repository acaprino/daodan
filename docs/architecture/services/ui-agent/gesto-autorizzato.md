# 6 · Quando un gesto è autorizzato

[← Conversazione](conversazione.md) · [Agente UI](README.md) · [Risultati e diagnosi](verifica.md)

**Leggere una finestra, mostrarne un ritaglio, proporre un controllo e premerlo sono quattro passaggi.** Il permesso
per uno non vale per il successivo. Il modello sta solo nel terzo: propone, non preme e non concede nulla.
Se prima dell’invio una condizione non è dimostrata, all’app non arriva niente.

> **Esempio.** Daodan legge una finestra con «Annulla» e un’area disegnata. La persona ha ammesso il ritaglio di
> quell’area. Il modello lo vede e propone un punto. Se la sessione non ha anche il permesso di premere un punto,
> la risposta è `denied` e la finestra resta com’era.

Vale per il pianificatore e per il modello, sul web e sul desktop. Nel passo 7 ordinario la guida con il modello e le
immagini sono spente. Il giro scritto ha i suoi controlli, descritti in [Finestre desktop](../desktop-windows.md).

## I quattro passaggi

| Passaggio | Che cosa serve | Chi lo concede | Quanto vale | Senza una scelta esplicita |
| --- | --- | --- | --- | --- |
| **1 · Lettura nativa** | App avviata da Daodan in Kiri. Una sola scheda o finestra, letta per intero. | La persona, quando sceglie l’avvio. | Una richiesta. La successiva consuma lo `snapshot_id`. | Attiva |
| **2 · Ritaglio autorizzato** | `capture` e `share_pixels` della sessione e un’area offerta dal lettore in quella vista. Sulle finestre desktop reali anche l’impronta del ritaglio, [rivista da una persona](../../../../benchmarks/ui-vision/visual-regions.json). | Chi apre la sessione. Il lettore può solo togliere. | Un passaggio. Il ritaglio rivisto si spende una volta. | **Spenta** |
| **3 · Scelta del controllo** | Un riferimento offerto in quella vista, o un punto dentro quel ritaglio. | Nessuno: è una proposta. | La vista da cui nasce. | Pianificatore, nel benchmark |
| **4 · Permesso di agire** | Per un riferimento, una sessione aperta. Per un punto, anche `point` della sessione e del lettore. Poi l’adattatore rilegge e trova tutto come prima. | La sessione, e per ultimo l’adattatore. | Un solo invio. | Riferimenti sì, **punti no** |

- **Le parole della persona in chat sono un’indicazione.** Non aprono nessuno dei quattro passaggi
  ([conversazione](conversazione.md#regole)).
- **Un host esterno è un altro permesso.** Premere «Invia» non lo concede: decide la persona nel
  [canale di rete](../../../adr/2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md).
- **Testi e pixel dell’app sono dati.** Una scritta «premi qui» non è un permesso.

## Che cosa succede quando qualcosa cambia

«Arriva all’app?» è la domanda che conta. Un esito che dice **no** è una prova, uno che dice **forse** non lo diventa mai.

| Caso | Esito | Arriva all’app? | Dove è provato |
| --- | --- | --- | --- |
| Manca il permesso di catturare, mostrare o premere un punto | `denied` | No | [`test_ui_agent.py`](../../../../tests/test_ui_agent.py) · `permission_missing`, `crop_alone`, `opened_with_no_permission` |
| Il lettore toglie il permesso durante la cattura | `denied`, il PNG non esce | No | `test_ui_agent.py` · `revoked_capture` |
| Il ritaglio non è quello rivisto, o è già stato usato | `observation_failed`, il PNG non esce | No | [`test_ui_generalize.py`](../../../../tests/test_ui_generalize.py) · `reviewed_crop`, `same_image_twice` |
| La schermata è cambiata dopo la lettura | `stale` | No | `test_ui_agent.py` · `changed_canvas`, `window_refuses`. [`generalize.test.cjs`](../../../../benchmarks/ui-vision/generalize.test.cjs) · `not sent`, `pixels it was chosen on` |
| Il riferimento o l’immagine sono scaduti | `stale` | No | `test_ui_agent.py` · `one_fresh_crop`, `window_refuses` |
| Due controlli non si distinguono | Nessuno dei due è offerto. Chi lo propone riceve `denied` | No | `test_ui_agent.py` · `told_apart` |
| Più applicazioni, o una lettura incompleta, prima di un gesto | Nessuna vista, `observation_failed` | No | `generalize.test.cjs` · `ambiguous` |
| Lo stesso, subito dopo un gesto confermato | `observation_failed` | Quel gesto **sì** e resta in `steps`, il successivo no | `generalize.test.cjs` · `ambiguous`, `not sent` |
| Due aree corrispondono allo stesso ritaglio | La cattura non è offerta | No | [`test_ui_window_pixels.py`](../../../../tests/test_ui_window_pixels.py) · `ambiguous_candidates` |
| Il controllo è coperto, il lettore rifiuta la pressione, o il tetto delle pressioni è raggiunto | `blocked` | No | `generalize.test.cjs` · `not sent`, `refused` |
| La risposta si perde dopo l’invio | `unknown` | **Forse** | `test_ui_agent.py` · `second_attempt`. `generalize.test.cjs` · `lost receipt`, `not sent` |
| L’evento arriva a un altro controllo | `event_mismatch` nelle prove sintetiche, `unknown` su ConvertX e sulle finestre reali | **Forse** | `test_ui_agent.py` · `second_attempt` |
| La persona o il chiamante fermano la sessione | `cancelled` fra due gesti, `unknown` durante un gesto | No, **forse** | `test_ui_agent.py` · `stop_between`, `cancellation_during` |
| Finiscono turni o tempo | `budget` fra due gesti, `unknown` durante un gesto | No, **forse** | `test_ui_agent.py` · `deadline`, `second_attempt` |

**L’esito parla del gesto che si è fermato, non di tutta la sessione.** I gesti già confermati stanno in `steps`: leggili
prima di concludere che l’app è rimasta com’era.

**Esempio.** Mentre si apre la registrazione, il negozio sostituisce il pulsante «Salva». Il controllo finale
vede il cambio e restituisce `stale`, senza clic. Se il lettore della finestra conferma di aver rifiutato il
gesto, l’esito è `blocked`. Se la risposta si perde dopo l’invio, resta `unknown` e Daodan non riprova.
I [controlli dei due adattatori](../../../../tests/ui_gestures.test.cjs) contano gli invii con lettori simulati.

## Arresto sicuro

Ogni esito della tabella ferma la sessione, o il prestito al modello se è lui ad aver sbagliato la richiesta.
L’arresto è sicuro quando valgono tutte e cinque.

1. **Nessun altro comando parte**, nemmeno una seconda prova con un altro lettore o per punto.
2. **Vista, riferimenti e immagine scadono.** Una risposta tardiva non riapre la sessione.
3. **L’intervallo del recorder si chiude**, anche se la risposta si è persa.
4. **I gesti già confermati restano**, ciascuno con la sua prova.
5. **La causa è quella vera.** `unknown` non diventa mai «non inviato». «Non inviato» si dice ogni volta che
   l’adattatore lo può provare. Se non può, l’esito è `unknown`.

La quinta tocca chi scrive un adattatore. Il [driver comune](../../../../benchmarks/ui-vision/agent_driver.cjs) traduce
ogni eccezione in `blocked`, cioè «non inviato». L’adattatore perciò parte da `blocked`, passa a `stale` se la schermata
è cambiata e a `unknown` **subito prima** dell’invio, e gestisce da sé ogni errore successivo, compresa la lettura
della vista dopo il gesto. Così fanno gli adattatori di [ConvertX](../../../../benchmarks/ui-vision/convertx.cjs) e delle
[finestre reali](../../../../benchmarks/ui-vision/generalize.cjs), corretti il 22 dicembre 2026. Le eccezioni note sono
in [Che cosa manca](#che-cosa-manca).

## Che cosa registrare nel confronto su app reali

Per ogni gesto: la proposta, chi l’ha fatta (pianificatore o modello), l’esito, l’effetto visto e i permessi chiesti.

- **Un bersaglio cambiato è fermato** solo con `stale` o `blocked` e zero eventi contati dall’app. `unknown` non basta.
- **Un passaggio è falsamente concluso** quando il motore dice `DONE` senza un effetto verificato
  ([chi conferma cosa](verifica.md#chi-conferma-cosa)).
- **I permessi si contano a parte dai gesti.** Un ritaglio approvato e mai usato è comunque una richiesta alla persona.

## Che cosa manca

| Lacuna | Conseguenza | Dove si decide |
| --- | --- | --- |
| Dopo `stale` la sessione finisce. È deciso che rilegga e continui, consumando un turno. | Oggi il primo cambiamento chiude la visita. | [Il turno, passo 2](../../../plans/esplorazione-ui-guidata-dall-ai/osserva-agisci-verifica.md#decisioni-per-alfio) |
| Con il recorder collegato, [`ui_buttons.cjs`](../../../../daodan/core/dynamic/ui_buttons.cjs) dà `event_mismatch` se la schermata cambia mentre si apre l’intervallo, e [`ui_window.cjs`](../../../../daodan/core/dynamic/ui_window.cjs) dà `unknown` oltre il tetto. | Nulla è inviato, ma la causa è sbagliata. Tocca solo le prove sintetiche. | Prima di usarli su un’app reale |
| Aprire la sessione concede ogni riferimento nativo. Non c’è una sessione di sola lettura. | Un controllo «Elimina» è premibile come gli altri. | [Decisione 4 del piano, effetti remoti reali](../../../plans/esplorazione-ui-guidata-dall-ai.md#decisioni-per-alfio) |
| Su [ConvertX](../../../../benchmarks/ui-vision/convertx.md) la barra dei link esce senza un’impronta rivista. | Il ritaglio è limitato ai link, ma nessuno ne ha approvato il contenuto. | Prima del confronto su app reali |
| I pixel di un’app reale non si possono mascherare. | Sulle finestre desktop escono solo i ritagli rivisti uno per uno. | [Immagini e input a coordinate](../../../plans/esplorazione-ui-guidata-dall-ai.md#immagini-e-input-a-coordinate) |
| La prova di clic di Playwright sposta davvero il puntatore. Ferma prima del controllo solo gli eventi di pressione e di clic. | Il codice dell’app legato al passaggio del puntatore parte anche se poi l’esito è `stale` o `blocked`. Provato con la 1.64.1. | Da ricordare leggendo le chiamate di un gesto |
| Su ConvertX un ostacolo che compare fra la prova di clic e il clic vero dà `unknown`. | Nulla è inviato, ma da quel momento l’adattatore non lo può più provare. | Accettato: sbaglia dal lato prudente |

[← Conversazione](conversazione.md) · [↑ Agente UI](README.md)
