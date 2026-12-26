# Il turno dell’esplorazione: osserva, agisci, verifica

[← L3 · Memoria e stati](memoria-e-stati.md) · [L3 · Prompt e azioni](turno-guidato.md) · [↑ Piano UI](../esplorazione-ui-guidata-dall-ai.md) · [L4 · Scheda di agent-desktop →](../../research/prompt-ui-tools.md#agent-desktop)

- **Autore:** Alfio (`acaprino`)
- **Stato:** Proposta. Le quattro decisioni sono prese. Del passo 1 sono scritti stati, completezza, consegna e attesa ([che cosa c’è e che cosa aspetta](#passo-1--lettori-anche-senza-modello))
- **Data:** 20 dicembre 2026

## In breve

Il ciclo di avvio e riscontro c’è già: Daodan avvia l’app, un lettore elenca i controlli, il pianificatore
o il modello sceglie una mossa, l’host la esegue e guarda quale codice è girato. Questo documento disegna
**un solo turno** di quel ciclo, cioè che cosa succede fra «ho letto la finestra» e «so che cosa è successo».

L’ispirazione è [agent-desktop](../../research/prompt-ui-tools.md#agent-desktop). Sul web Playwright
controlla già da solo che un pulsante sia visibile e abilitato e aspetta l’effetto. Sulle finestre desktop
Daodan oggi preme e aspetta 400 ms fissi. Il disegno porta il desktop allo stesso livello del web e dà ai
due la stessa lingua per dire com’è andata.

> **Esempio.** Daodan preme «Esporta» in una finestra Qt. Il gestore lavora un secondo, poi apre il dialogo.
> Con la pausa fissa di 400 ms l’intervallo si chiude a metà del gestore: il dialogo non viene letto e le
> chiamate successive finiscono fuori. Con il turno proposto Daodan aspetta che l’app sia libera e quieta,
> entro un limite, e chiude l’intervallo dopo.

## Il problema

Il [piano UI](../esplorazione-ui-guidata-dall-ai.md#validità-di-unazione) dice già che cosa è valido prima,
durante e dopo un’azione. Sul desktop il codice ne realizza una parte. Sei punti restano scoperti.

| N. | Oggi nel codice | Che cosa si perde |
| --- | --- | --- |
| 1 | Dopo ogni pressione [`app.cjs`](../../../daodan/core/dynamic/app.cjs) aspetta `WINDOW_LIMITS.settle`, 400 ms fissi. | Un’app lenta perde l’effetto e le sue chiamate. Un’app veloce spreca tempo a ogni pressione. |
| 2 | [`window_reader.py`](../../../daodan/core/dynamic/window_reader.py) chiama controllo ogni nodo con un’azione. Non legge se è abilitato o mostrato. | Pressioni su controlli spenti o nascosti consumano il tetto di 40 pressioni senza eseguire nulla. |
| 3 | Un nodo che lascia il bus durante la lettura viene saltato in silenzio e la lettura resta `cut: false`. Lo stesso per i controlli oltre il trecentesimo. | Una lettura monca passa per completa. Un controllo non letto sembra inesistente. |
| 4 | Con `cut: true` [`ui_window.cjs`](../../../daodan/core/dynamic/ui_window.cjs) rifiuta tutta la finestra. | Una finestra con più di 3.000 nodi non è esplorabile dalla sessione guidata. |
| 5 | Due controlli con lo stesso nome vengono tolti entrambi dalla vista guidata. | «Elimina» ripetuto su ogni riga di una lista non è mai offerto. |
| 6 | [`ui_session.py`](../../../daodan/core/dynamic/ui_session.py) chiude la visita a ogni esito diverso da `executed`. | Un riferimento scaduto, dove nulla è stato inviato, costa la visita intera come una risposta persa. |

I punti 1, 2 e 3 valgono anche per il giro scritto, senza modello. I punti 4, 5 e 6 solo per la sessione guidata.

## Obiettivi

- **Un turno con sei fasi dichiarate**, uguale per Playwright, Tk e AT-SPI: osserva, risolvi, controlla, consegna, verifica, registra.
- **Nessuna attesa fissa.** Ogni attesa finisce su una condizione osservata o su un limite, e dice quale delle due.
- **Ogni esito dice due cose separate:** se l’input è arrivato all’app e se un effetto è stato visto.
- **Nessun secondo invio alla cieca.** Si riprova solo quando è provato che nulla è arrivato.
- **Una lettura dice se è completa.** Ciò che manca è «non letto», mai «assente».
- **Ogni parte entra nel prodotto con la sua misura**, su almeno due progetti del corpus, con la regola scritta qui prima.

## Fuori obiettivo

- Sostituire il grafo degli stati, la frontiera o il pianificatore: restano quelli di [memoria e stati](memoria-e-stati.md).
- Input fisico (puntatore, tastiera sintetica, appunti). Il clic su un punto resta l’esperimento separato del [piano](../esplorazione-ui-guidata-dall-ai.md#immagini-e-input-a-coordinate).
- Controllo di copertura da altre finestre. Lo schermo di Daodan è privato e contiene solo l’app.
- Windows e macOS. Il progetto gira in Kiri su Linux.
- Dare al modello gli strumenti di agent-desktop. Il modello vede solo i verbi `ui_*` della sessione.
- Nuovi verbi (scrivere, scegliere, spuntare). Il vocabolario è definito sotto, ma un verbo entra dopo una necessità misurata su due progetti, come dice già il piano.

## Domande aperte

- **Eventi AT-SPI per toolkit.** Qt 6, GTK 3 e GTK 4 emettono tutti `object:state-changed` e `object:children-changed` dopo una pressione? Lo dice la misura M1.
- **Attività di fondo.** Un’app che cambia da sola (un orologio, un timer) produce eventi senza gesto. Basta sottrarre il fondo misurato prima della pressione?
- **Versione del ponte.** agent-desktop avverte che il ponte `at-spi2-core` precedente alla correzione `dc0dc33` può chiudere l’app su `GetActions`. Quale versione porta l’immagine di Kiri?
- **Costo di una lettura per regioni.** Quante chiamate sul bus costa leggere prima lo scheletro e poi una regione, rispetto alla lettura unica?

## Percorsi critici

### 1 · L’effetto arriva tardi

- **Dato:** una finestra Qt con «Esporta», il cui gestore lavora un secondo e poi apre un dialogo.
- **Quando:** la sessione preme «Esporta».
- **Allora:** il turno aspetta che l’app torni libera e che gli eventi di apertura finiscano, chiude l’intervallo del recorder dopo e la vista successiva contiene il dialogo. L’esito è `executed`, effetto `observed`.

### 2 · Due pulsanti con lo stesso nome

- **Dato:** una lista GTK con «Elimina» su ogni riga, righe con nomi diversi.
- **Quando:** la sessione prepara la vista.
- **Allora:** ogni «Elimina» è offerto con la sua riga come contesto. Se due righe hanno lo stesso nome, nessuno dei due è offerto e la causa resta scritta.

### 3 · Una finestra troppo grande

- **Dato:** una finestra con 8.000 nodi.
- **Quando:** il lettore arriva al limite.
- **Allora:** la vista contiene le regioni lette per intero e segna le altre come non lette. La sessione può chiedere una regione. Nessun controllo di una regione non letta è offerto.

### 4 · La risposta si perde

- **Dato:** una pressione inviata, il lettore non risponde entro il limite.
- **Quando:** scade l’attesa.
- **Allora:** la consegna è `uncertain`. Daodan legge in sola lettura, non preme di nuovo e chiude il ramo con la causa.

### 5 · Il riferimento è scaduto

- **Dato:** la finestra cambia fra la lettura e la mossa.
- **Quando:** la sessione prova a premere.
- **Allora:** nulla è inviato, la consegna è `not_delivered`. La sessione rilegge, consuma un turno del budget e sceglie di nuovo.

## Piano tecnico

### Il turno

```mermaid
flowchart TD
    O["1 · Osserva<br/>vista, completezza, stato dei controlli"] --> S["Sessione, pianificatore o modello<br/>scelgono un riferimento"]
    S --> R["2 · Risolvi<br/>ritrova quel controllo, uno solo"]
    R -->|nessuno o più di uno| N["not_delivered · stale"]
    R --> C["3 · Controlla<br/>mostrato, abilitato, azione offerta"]
    C -->|non diventa azionabile entro il limite| F["not_delivered · failed"]
    C --> M1["Marca di apertura del recorder<br/>e ascolto degli eventi"]
    M1 --> D["4 · Consegna<br/>una sola azione semantica"]
    D -->|risposta persa| U["uncertain · unknown"]
    D --> W["5 · Verifica<br/>aspetta eventi o quiete, entro il limite"]
    W --> M2["Marca di chiusura del recorder"]
    M2 --> G["6 · Registra<br/>consegna, effetto GUI, codice eseguito"]
    N --> O
    F --> O
    G --> O
    U --> X["Lettura di sola verifica, poi fine del ramo"]
```

La regola che tiene insieme il turno: **ciò che è stato letto senza esclusiva si rilegge prima di agire.**
La fase 2 ritrova il controllo subito prima dell’invio, anche se la lettura è di un attimo prima.

### 1 · Osserva

Una lettura porta, oltre ai controlli:

| Campo | Valori | Significato |
| --- | --- | --- |
| `complete` | `true`, `false` | `false` se il lettore ha raggiunto un limite o se un nodo non ha risposto. |
| `regions` | elenco | Per ogni contenitore di primo livello: letto per intero oppure no, con il numero di figli quando è noto. |
| `states` per controllo | `enabled`, `showing`, ciascuno `yes`, `no` o `unknown` | Tre valori, mai due. Una lettura fallita è `unknown`, non `no`. |
| `id` per controllo | testo o assente | L’identificatore dato dallo sviluppatore, quando il toolkit lo espone. |
| `scope` per controllo | percorso del contenitore | L’antenato più vicino che è unico nella finestra. |

Un nodo che lascia il bus a metà lettura non si salta più: segna il suo ramo come non letto e porta `complete: false`.

**Lettura per regioni.** Quando la finestra supera il limite, il lettore restituisce lo scheletro: i contenitori
con il loro conteggio, senza i discendenti. La sessione chiede poi una regione per percorso. Una regione letta
sostituisce i riferimenti di quel ramo e lascia validi gli altri.

### 2 · Risolvi

Un riferimento vale per una lettura e si ritrova per **prova di cattura**, mai per posizione sola.

1. Il controllo è offerto solo se la sua regione è stata letta per intero.
2. La sua identità è ruolo, nome stabile e `id`. Il valore di un campo e i confini sullo schermo non sono identità.
3. Deve essere unico nella finestra, oppure unico dentro il suo `scope`.
4. Prima dell’invio il lettore riconta: se trova zero o più di un controllo con quella identità, non preme.

Il percorso per indici resta come scorciatoia per arrivare al nodo, e la verifica dell’identità resta obbligatoria.
È la regola di `not_found_again` di oggi, estesa ai doppioni e al contenitore.

### 3 · Controlla

Prima dell’invio, sul controllo ritrovato:

| Controllo | Tipo | Se fallisce |
| --- | --- | --- |
| Offre l’azione richiesta | definitivo | `failed` subito, senza attesa |
| La politica della sessione ammette l’azione | definitivo | `denied` subito |
| È mostrato | transitorio | si riprova fino al limite |
| È abilitato | transitorio | si riprova fino al limite |

Il limite proposto è 5 secondi per azione, dentro i 240 secondi della finestra. Un controllo `unknown` su
«mostrato» o «abilitato» non blocca: l’esito della consegna lo giudica. Un `no` blocca.

### 4 · Consegna

Una sola azione semantica per turno, quella che il toolkit chiama predefinita, come oggi. Nessun ripiego
automatico su un’azione diversa o su un altro lettore. L’ascolto degli eventi parte **prima** dell’invio,
nello stesso processo del lettore: un’attesa avviata dopo può perdere un effetto già avvenuto.

### 5 · Verifica

L’attesa fissa è sostituita da una condizione, corretta dopo la [prova sulle app di prova](../../../benchmarks/gui-atspi/README.md#the-turn-of-a-press):

1. Il lettore ascolta gli eventi dell’app da prima dell’azione.
2. Dopo 0,4 s senza eventi fa all’app una domanda a cui risponde solo il suo ciclo. Un’app occupata dal gestore risponde tardi, e l’attesa riparte da quella risposta.
3. L’attesa finisce quando l’app è libera e muta, oppure al limite di 2 s.

La prima stesura aspettava il limite intero quando non arrivava nessun evento. Costava il limite a ogni
pressione senza effetto visibile, e la sola quiete degli eventi non copriva un gestore lento: per questo c’è la domanda.

Il risultato dice come è finita: `silent`, `quiet` o `limit`. Poi il recorder chiude l’intervallo e il lettore rilegge. L’effetto ha tre testimoni,
tenuti separati come nel [riscontro a doppia novità](../esplorazione-ui-guidata-dall-ai.md#il-ciclo-di-esplorazione):

| Testimone | Chi lo dà | Che cosa prova |
| --- | --- | --- |
| Eventi dell’app | il bus, durante l’attesa | Qualcosa nella GUI ha reagito. |
| Vista diversa | la lettura dopo | Lo stato della GUI è cambiato. |
| Chiamate nell’intervallo | il recorder | Codice del progetto è girato. |

Per Tk la consegna è sincrona: `send` risponde quando il comando è finito. L’attesa serve solo dove il comando
programma lavoro successivo, e si misura a parte.

### 6 · Registra

Ogni pressione porta due campi nuovi accanto allo stato di oggi.

| Esito di oggi | `delivery` | `effect` | Dopo |
| --- | --- | --- | --- |
| `denied` | `not_delivered` | assente | Nessun nuovo tentativo di quella mossa. |
| `stale` | `not_delivered` | assente | Nuova lettura, nuova scelta, un turno consumato. |
| `failed` | `not_delivered` | assente | Nuova lettura, nuova scelta, un turno consumato. |
| `executed` | `delivered` | `observed`, `not_observed` o `indeterminate` | Il ciclo continua. |
| `unknown` | `uncertain` | assente | Lettura di sola verifica, poi fine del ramo. |

`indeterminate` vale quando l’app cambia anche senza gesti e il cambiamento visto non si distingue dal fondo.
`not_observed` non prova che nulla sia successo: il recorder può aver visto chiamate comunque.
Solo `not_delivered` permette di continuare sullo stesso ramo.

### Che cosa cambia per il modello

Il [contratto MCP](../../architecture/services/ui-agent/contratto-mcp.md) resta. La vista aggiunge `complete`
e, per l’ultima mossa, `delivery` ed `effect`. Il prompt riceve tre regole, da scrivere e provare con il
metodo dei prompt del progetto:

1. Scegli solo fra i controlli offerti. Una vista incompleta non prova che un controllo manchi.
2. Dopo una mossa leggi l’esito prima di sceglierne un’altra. `not_observed` non è un fallimento.
3. Non chiedere di ripetere una mossa il cui esito è incerto.

### Stessa lingua per ogni lettore

| Fase | Playwright | Tk | AT-SPI |
| --- | --- | --- | --- |
| Osserva | Snapshot accessibile, già in uso | `winfo` e configurazione dei widget | Albero sul bus, con stati e completezza |
| Risolvi | Riferimento dello snapshot | Nome del widget, unico per costruzione, o voce del suo menu | Prova di cattura con contenitore |
| Controlla | Controlli di azionabilità di Playwright | `-state` e `winfo viewable` | Stati `SENSITIVE` e `SHOWING` |
| Consegna | `click` | `invoke` tramite `send` | Azione predefinita sul bus |
| Verifica | Attese di Playwright e intervalli inattivi | Risposta di `send` | Eventi del bus |

Per Playwright il lavoro è solo tradurre i suoi esiti in `delivery` ed `effect`. Il lavoro vero è su AT-SPI.

### Chi realizza la parte AT-SPI

Il contratto non dipende da chi lo realizza. Le vie sono due. **Deciso da Alfio il 20 dicembre 2026: sceglie la misura M5.**

- **Lettore di Daodan esteso.** `window_reader.py` resta su libatspi, il client ufficiale del bus, e riceve stati, completezza, risoluzione e attesa per eventi.
- **Eseguibile agent-desktop in Kiri.** Un relay chiama `snapshot`, `click` e `wait` dell’eseguibile nell’immagine e traduce le risposte. Daodan non scrive quelle regole.

## Alternative considerate

Le ragioni sotto sono la proposta di chi ha steso la bozza. Lo scarto è di Alfio.

### A · Adottare subito agent-desktop come unico driver desktop

- **Pro:** meno codice scritto a mano, regole già collaudate su molti toolkit.
- **Contro:** non legge Tk, Kivy e Dear PyGui, quindi i lettori di Daodan restano. È un eseguibile in più nell’immagine, con la sua riga di copertura al passo 9. La versione 1.4.1 cambia in fretta. Chiede un ponte `at-spi2-core` recente.
- **Proposta:** non scartata. È il braccio B della misura M5.

### B · Dare al modello il server MCP di agent-desktop tramite Mukade

- **Pro:** zero codice di sessione.
- **Contro:** il modello riceverebbe 57 comandi, fra cui appunti, notifiche e avvio di programmi. Salta il controllo della singola azione, il budget e il collegamento al codice, che sono la ragione del passo 7.
- **Proposta di scarto:** contraddice il [canale chiuso](../../adr/2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md) e la regola «solo l’host esegue».

### C · Lasciare il turno com’è e alzare la pausa fissa

- **Pro:** una riga.
- **Contro:** una pausa più lunga costa a ogni pressione e non copre comunque l’app più lenta. Non tocca i punti 2–6.
- **Proposta di scarto:** risolve un sintomo del punto 1.

## Requisiti non funzionali

- **Sicurezza.** Nessun input fisico e nessun accesso agli appunti. I campi con ruolo password restano senza valore nella lettura. Ruoli, nomi e stati sono dati non fidati del progetto. Il lettore gira nel container, come oggi.
- **Tempo.** L’attesa per azione ha un limite e sta dentro i limiti di `WINDOW_LIMITS`. Una visita non può durare più di oggi.
- **Risorse.** Chi modifica un lettore scrive nel file con che cosa conta CPU e memoria nel container, come chiede [AGENTS.md](../../../AGENTS.md).
- **Rilascio.** La guida con il modello resta spenta per default. I campi nuovi sono facoltativi nello schema: una lettura senza di essi resta valida.

## Piano di implementazione

In tre passi. Ogni passo si ferma alla sua misura.

### Passo 1 · Lettori, anche senza modello

**Scritto il 20 dicembre 2026**, con la prova sulle app di prova di [`benchmarks/gui-atspi`](../../../benchmarks/gui-atspi/README.md#the-turn-of-a-press) (GTK 3, GTK 4, Qt 5 e Qt 6), non sul corpus:

- **Lettura.** `complete` e `unread` nei due lettori. `states` per controllo nel lettore AT-SPI. Gli stati sono detti e non usati: nessun controllo è escluso finché M2 non lo misura.
- **Consegna.** Ogni pressione risponde `delivered`, `not_delivered` o `uncertain`. Il giro la scrive sulla voce del controllo.
- **Attesa.** Il lettore AT-SPI ascolta gli eventi da prima dell’azione e poi fa all’app una domanda a cui risponde solo il suo ciclo. Sulle app di prova la sola quiete degli eventi non bastava: il gestore parte dopo che l’azione ha già risposto. La regola di [Verifica](#5--verifica) cambia di conseguenza: senza eventi e con l’app libera l’attesa dura quanto la pausa di prima, 0,4 s, e non il limite intero.
- **Effetto.** `observed`, `not_observed`, `indeterminate` dalla fine dell’attesa.

**Aspettano la loro misura:** lettura per regioni (M3), `id`, `scope` e risoluzione dei doppioni (M4), controllo di azionabilità con limite ed esclusione dei controlli spenti (M2), la corsa sul corpus dell’attesa (M1).
Un effetto che parte dopo 0,4 s con l’app libera e muta, per esempio un timer, resta fuori dall’attesa come restava fuori dalla pausa.

Elenco di partenza del passo:

1. `daodan/core/dynamic/window_reader.py` (modifica). La lettura aggiunge `complete`, `regions`, e per controllo `states`, `id`, `scope`. Un errore del bus su un nodo segna il ramo come non letto. Nuovo modo `read --root PERCORSO` per una regione. `press` ritrova per identità e contenitore, controlla gli stati con un limite, registra gli ascoltatori di eventi prima dell’azione, aspetta quiete o limite e risponde con `delivery`, `effect` e il motivo della fine dell’attesa.
2. `daodan/core/dynamic/window_tk.py` (modifica). Stessi campi dove Tk li dice: `-state` per `enabled`, `winfo viewable` per `showing`. `press` risponde con `delivery`.
3. `daodan/core/dynamic/app.cjs` (modifica). `pressWindow` toglie `sleep(WINDOW_LIMITS.settle)` e usa la risposta del lettore. Ogni voce di controllo riceve `delivery` ed `effect`. `readWindow` passa `complete`. Il giro scritto salta i controlli con `enabled: no` e li segna `skipped` con il motivo.
4. `daodan/core/dynamic/app.py` (modifica). `EXPLORATION` accetta i campi facoltativi nuovi. I campi riservati all’host restano tali.
5. `tests/test_codebase_map_dynamic_app.py` e `tests/ui_gestures.test.cjs` (modifica). Casi: nodo che lascia il bus, controllo spento, doppione in due contenitori, doppione senza contenitore unico, attesa che finisce per evento e per limite.
6. `benchmarks/gui-atspi/` (modifica). App di prova con effetto ritardato, controllo spento e lista con doppioni, per Qt 6, GTK 3 e GTK 4. Il README riceve regole e risultati di M1–M4.
7. `docs/architecture/services/desktop-windows.md` e `docs/architecture/services/ui-agent/lettori.md` (modifica). Campi nuovi e limiti.

### Passo 2 · Sessione guidata, nel benchmark

8. `daodan/core/dynamic/ui_window.cjs` (modifica). Accetta una lettura incompleta e offre solo i controlli di regioni complete. I doppioni con contenitore unico restano. Traduce la risposta del lettore negli esiti della tabella.
9. `daodan/core/dynamic/ui_session.py` (modifica). Dopo `stale` o `failed` con `not_delivered` rilegge e continua, consumando un turno. `unknown` resta terminale. Il contesto per il modello aggiunge `complete`, `delivery`, `effect`.
10. `benchmarks/ui-vision/ui_agent.py` e `benchmarks/ui-vision/agent_driver.cjs` (modifica). Stessi campi nella sessione sperimentale e nel prompt.
11. `tests/test_ui_guided.py` e `tests/test_ui_agent.py` (modifica). Ripresa dopo `stale`, nessuna ripresa dopo `unknown`, budget consumato.
12. `docs/architecture/services/ui-agent/contratto-mcp.md`, `adattatore.md` e `turno-guidato.md` (modifica). Vista ed esiti nuovi.

### Passo 3 · Scelta del driver AT-SPI

13. `benchmarks/gui-atspi/agent_desktop.py` (nuovo). Relay minimo verso l’eseguibile nell’immagine del benchmark, solo `snapshot`, `click`, `wait`.
14. `benchmarks/gui-atspi/README.md` (modifica). Regola e risultato di M5.
15. `docs/upstream-gaps.md` e `docs/plans/copertura-dipendenze.md` (modifica), solo se M5 porta l’eseguibile nel prodotto: versione del ponte, riga di copertura.

## Piano di verifica

Le regole sono scritte prima delle corse. Le corse usano le app Qt e GTK del [corpus desktop](../../../benchmarks/gui-python/README.md)
(`normcap`, `suncal`, `syncplay`, `fluent-m3u8`, `gtimelog`, `dialect`, `gaphor`) in Kiri su GitHub Actions, **solo su richiesta di Alfio**.

| Misura | Confronto | Regola per entrare nel prodotto |
| --- | --- | --- |
| M1 · Attesa | Pausa fissa contro attesa per eventi | Nessun gestore perso rispetto alla pausa fissa, e tempo totale non superiore del 10%, su almeno due progetti di due toolkit. |
| M2 · Azionabilità | Pressioni di oggi contro pressioni filtrate | Toglie pressioni senza chiamate e non toglie nessuna pressione che ne aveva, su almeno due progetti. |
| M3 · Completezza | Letture di oggi | La lettura per regioni entra solo se almeno due progetti hanno una lettura tagliata o un nodo perso. Altrimenti resta solo il campo `complete`. |
| M4 · Identità | Doppioni tolti contro doppioni risolti | Almeno un controllo in più offerto su due progetti e zero pressioni sul bersaglio sbagliato nello scambio di due omonimi. |
| M5 · Driver | Lettore esteso contro eseguibile agent-desktop | L’eseguibile entra solo se raggiunge almeno un gestore in più su due progetti, gira sull’immagine di Kiri e non chiude nessuna app. Altrimenti resta il lettore esteso. |

- **Verify su `develop`:** i test del passo 1 e 2 sono Python e Node senza strumenti veri, quindi restano veloci.
- **Nulla si compila in locale.** I test si scrivono e aspettano la CI.
- **Un caso visto su un solo progetto resta una lacuna con la causa**, senza codice proprio.

## Decisioni per Alfio

Decise il 20 dicembre 2026:

- **Chi realizza la parte AT-SPI lo sceglie la misura M5**, fra lettore di Daodan esteso ed eseguibile agent-desktop.
- **Dopo un riferimento scaduto (`stale`) la visita rilegge e continua**, consumando un turno del budget.
- **Dopo un controllo che non diventa azionabile in tempo (`failed`) la visita rilegge e continua**, come per `stale`.
- **I verbi oltre il clic entrano dopo una necessità misurata su due progetti.** Il turno parte con il solo clic.

Nessuna decisione resta aperta. Il testo delle sezioni aspetta ancora la lettura di Alfio.

## Fonti

- agent-desktop `5cea3a7`, Apache-2.0: [concetti di affidabilità delle azioni](https://github.com/vercel-labs/agent-desktop/blob/5cea3a7d4a06193191602e34b11f61e2d70ddbd6/CONCEPTS.md#action-reliability), [identità dei riferimenti](https://github.com/vercel-labs/agent-desktop/blob/5cea3a7d4a06193191602e34b11f61e2d70ddbd6/CONCEPTS.md#refs-and-identity), [esiti di lettura](https://github.com/vercel-labs/agent-desktop/blob/5cea3a7d4a06193191602e34b11f61e2d70ddbd6/CONCEPTS.md#read-outcomes), [valori di consegna](https://github.com/vercel-labs/agent-desktop/blob/5cea3a7d4a06193191602e34b11f61e2d70ddbd6/docs/json-output.md#disposition-values), [ciclo osserva, agisci, verifica](https://github.com/vercel-labs/agent-desktop/blob/5cea3a7d4a06193191602e34b11f61e2d70ddbd6/skills/agent-desktop/SKILL.md#observe-act-verify) e [guida Linux](https://github.com/vercel-labs/agent-desktop/blob/5cea3a7d4a06193191602e34b11f61e2d70ddbd6/skills/agent-desktop-linux/SKILL.md). Letti, non eseguiti.
- Daodan: [piano UI](../esplorazione-ui-guidata-dall-ai.md), [finestre desktop](../../architecture/services/desktop-windows.md), [AT-SPI](../../../benchmarks/gui-atspi/README.md) e [finestre Python](../../../benchmarks/gui-python/README.md).

Nessun testo o codice di agent-desktop è copiato qui. Un estratto futuro conserva intestazione Apache-2.0,
revisione, file d’origine e modifiche.
