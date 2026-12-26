# Stream live dell’esplorazione: specifica

Proposta del **18 dicembre 2026** · stato: **da approvare**, nessun codice scritto ·
[Conversazione con l’esplorazione](../../architecture/services/ui-agent/conversazione.md) ·
[Esplorazione guidata dall’AI](../../plans/esplorazione-ui-guidata-dall-ai.md) · [Passo 7](../../architecture/steps/07-run-and-observe.md)

## In breve

Mentre l’esplorazione lavora, la vista «Esplorazione» dell’App mostra **il video continuo dello schermo dell’app
esplorata**, al posto della «Schermata corrente» fatta di ritagli. La persona guarda, non tocca: i gesti restano
dell’esplorazione. Il video non esce dal computer, non va al modello e non resta dopo la fine.

Tutto ciò che segue è **proposta**. Oggi esistono: lo schermo virtuale `Xvfb` del container
([`display.py`](../../../daodan/core/preparation/display.py)), la cartella di uscita `/daodan/out`, il flusso di eventi
dell’App ([`app.py`](../../../daodan/core/app.py), `stream`) e la vista con chat e ritagli
([`exploration-screen.tsx`](../../../viewer/app/exploration-screen.tsx)).

## Obiettivi e non obiettivi

| | |
| --- | --- |
| **Sì** | Video vero, 10 fotogrammi al secondo o più, ritardo di al più 3 secondi, per ogni superficie che il passo 7 avvia (web, Electron, Tauri, desktop Linux). |
| **Sì** | Un solo meccanismo per tutte le superfici, con strumenti ufficiali (regola d’oro). |
| **Sì** | Nessuna porta aperta dal container: la politica di rete di Kiri non cambia. |
| **No** | Controllo remoto: nessun clic o tasto della persona arriva all’app. Il dato che serve si chiede in chat. |
| **No** | Registrazione: il video non entra nel file `.daodan`, nelle prove o nei log. |
| **No** | Audio. |
| **No** | Video al modello: il modello continua a ricevere solo ciò che la sessione gli dà oggi. |

## Come funziona

```
container Kiri                                   host                         App
┌───────────────────────────────┐
│ app esplorata ─► Xvfb (schermo)│
│                   │            │
│        ffmpeg -f x11grab       │   pezzi di video     server locale        vista «Esplorazione»
│                   └──────────► /daodan/out/live/ ───► /api/app/live ─────► riquadro video (MSE)
└───────────────────────────────┘   (finestra mobile)   (127.0.0.1, token)
```

1. **Schermo.** Ogni app esplorata disegna su `Xvfb`. Desktop, Electron e Tauri lo fanno già. Il web oggi usa
   Chromium `headless` ([`explore.cjs`](../../../daodan/core/dynamic/explore.cjs)): con lo stream attivo si avvia con
   finestra su quello schermo (`headless: false`, opzione di Playwright), a tutto schermo.
2. **Cattura.** `ffmpeg` nel container legge lo schermo con `x11grab` (il suo ingresso per X11) e scrive il video a
   pezzi brevi in `/daodan/out/live/`, tenendo solo gli ultimi (finestra mobile di circa 10 secondi).
3. **Uscita dal container.** I pezzi sono file nella cartella di uscita, che l’host già legge. Nessuna porta, nessun
   processo in ascolto.
4. **Server locale.** Una rotta nuova, `GET /api/app/live`, dà l’intestazione del video e poi i pezzi man mano che
   arrivano, solo su `127.0.0.1` e con il token dell’App come le altre rotte.
5. **Vista.** Il riquadro video sta dove oggi c’è «Schermata corrente» e riproduce con Media Source Extensions,
   l’interfaccia standard del browser per un flusso a pezzi. Fermo lo stream, torna l’ultimo ritaglio.

### Contratto

| Cosa | Proposta |
| --- | --- |
| Stato dell’App | `dialogue.live`: `null`, oppure `{ "state": "running" \| "ended" \| "unavailable", "width", "height", "cause"? }`. |
| Rotta | `GET /api/app/live?token=…`: risposta a pezzi, tipo del contenitore scelto; `404` senza stream, si chiude alla fine. |
| File | `/daodan/out/live/init.*` e `seg-<n>.*`; cancellati alla fine dell’esplorazione e all’avvio della successiva. |
| Interruttore | Spento di default. Si accende per analisi, dalla vista o dalle scelte del passo 7 (`dynamicStep`). |
| Segnale mancante | `unavailable` con la causa (ffmpeg non installato, schermo assente, processo chiuso per memoria): la vista lo dice e mostra i ritagli. |

## Sicurezza e riservatezza

- **Il video non si può mascherare.** I segreti nei log si coprono, in un’immagine no. Per questo: spento di default,
  avviso «Usa solo account e dati di prova» accanto all’interruttore, niente su disco oltre la finestra mobile,
  niente nel `.daodan`, niente al modello.
- **Regola invalicabile rispettata.** `ffmpeg` gira nel container; sull’host il server legge byte e li inoltra senza
  decodificarli. Il test dell’host lo prova su un file della cartella che, se eseguito, lascia un segno.
- **Rete.** Installare `ffmpeg` passa dai registri di pacchetti già ammessi; nessun host nuovo preapprovato.

## Memoria e CPU (regola degli esperti)

Da scrivere nel file del launcher, come per ogni esperto:

- `ffmpeg` conta le CPU della macchina, non quelle del container: riceve `-threads` da `container.shape`.
- La codifica costa CPU all’app osservata. Limite proposto: un thread, 1280×800, 10 fotogrammi al secondo.
- Un `ffmpeg` chiuso per memoria arriva alla persona come `unavailable` con la causa, e l’esplorazione prosegue.
- `Xvfb` ha già la sua nota in `display.py`; con il web sullo schermo si aggiunge il costo di Chromium con finestra.

## Scelte aperte (decide il proprietario)

| Scelta | Opzioni | Cosa raccomando |
| --- | --- | --- |
| Uscita dal container | **A.** File a pezzi in `/daodan/out` (sopra). **B.** Standard output di `ffmpeg` letto dall’host. | **A**: usa un canale che c’è già e non dipende da come Kiri inoltra l’output. B ha meno ritardo ma va verificato che Kiri non lo accumuli. |
| Formato | WebM/VP8 oppure MP4 frammentato/H.264. | Quello che la misura dà con meno CPU e meno ritardo nella WebView della finestra. Da misurare, non da scegliere a tavolino. |
| Web con finestra | Sempre su `Xvfb` quando lo stream è acceso, oppure screencast di Chromium (`Page.startScreencast`) solo per il web. | Sempre `Xvfb`: un meccanismo solo. Lo screencast resta il ripiego se la finestra cambia ciò che l’esplorazione osserva. |
| Componente video | Manca in Sigrid (il catalogo non ha `Video`). | Aggiungere a Sigrid una primitiva generica di video dal vivo; Daodan non ne disegna una sua. |
| Dove gira la sessione | Oggi la sessione guidata dall’AI è solo nel benchmark. | Lo stream non dipende dall’AI: si può accendere anche sull’esplorazione scritta del passo 7. |

## Rischi

| Rischio | Come si vede | Risposta |
| --- | --- | --- |
| La cartella di uscita non è leggibile dall’host mentre il container gira (WSL su Windows) | La misura 1 fallisce | Opzione B |
| Chromium con finestra osserva funzioni diverse da `headless` | Confronto delle funzioni raggiunte su ConvertX | Screencast solo per il web |
| La codifica rallenta l’app e fa scadere i tempi dell’esplorazione | Tempi del passo 7 con e senza stream | Meno fotogrammi, o stream escluso dall’orologio |
| Ritardo oltre i 3 secondi | Misura 2 | Pezzi più corti, opzione B |

## Misure prima del codice di prodotto

In `benchmarks/ui-vision/`, con [prove vere su GitHub Actions](../../development.md#real-proofs) e la regola di decisione scritta nel README **prima** di misurare:

1. **Passaggio.** Un file che cresce in `/daodan/out` si legge dall’host entro un secondo, su Linux e su WSL.
2. **Ritardo e costo.** Un orologio disegnato su `Xvfb`: ritardo dal vetro al riquadro, CPU e memoria di `ffmpeg`,
   per i due formati.
3. **Parità.** Su due progetti reali (ConvertX e un desktop Tk): stesse funzioni raggiunte con e senza stream.

Lo stream entra nel prodotto se 1 riesce, il ritardo della 2 è entro 3 secondi con un thread e la 3 non perde funzioni.

## Piano dei file (dopo le misure)

| File | Cambia |
| --- | --- |
| `benchmarks/ui-vision/live.md`, `live_probe.py` | Le tre misure e i risultati. |
| `daodan/core/preparation/display.py` | Installa `ffmpeg` quando lo stream è scelto; righe di avvio e fine della cattura; nota di CPU e memoria. |
| `daodan/core/dynamic/explore.cjs` | Chromium con finestra su `Xvfb` quando lo stream è acceso. |
| `daodan/core/dynamic/ui_live.py` (nuovo) | Stato dello stream, lettura della finestra mobile, pulizia alla fine. |
| `daodan/core/app.py` | `dialogue.live` nello stato e la rotta `/api/app/live`. |
| `acaprino/sigrid` | La primitiva di video dal vivo, con demo, banco e spec Playwright. |
| `viewer/app/exploration-screen.tsx`, `server.ts`, `model.ts` | Il riquadro al posto del ritaglio, l’interruttore, lo stato `unavailable`. |
| `tests/`, `viewer/test/` | Stato e pulizia dello stream, rotta, test dell’host sul file che lascia un segno, modello della vista. |
| `docs/architecture/services/ui-agent/conversazione.md`, `docs/upstream-gaps.md` | Stato reale dopo la consegna; riga di `ffmpeg` se conta le CPU della macchina. |

Stima: una giornata per le misure, due per prodotto e vista, più la primitiva in Sigrid.
