# Registro dei lettori UI

[← Agente UI](README.md) · [Passo 7](../../steps/07-run-and-observe.md#active-surfaces) · [Come si verifica un clic →](adattatore.md)

Il [catalogo di Stack Analyzer](../../../reference/stack-catalog.md#interfaces) elenca le tecnologie
associate a ciascuna interfaccia. La [tabella di supporto](../../../technology-support.md#interfaces-and-devices)
indica quali interfacce si possono avviare e pilotare. Qui trovi le prove sui singoli controlli.

## In breve

**Nell'analisi ordinaria** il passo 7 usa i lettori dei controlli. La guida tramite immagini è disattivata.

**Nel benchmark** l'agente può chiedere un ritaglio autorizzato quando il lettore non trova un controllo.
Per esempio, può vedere «Annulla» attraverso il lettore e cercare «Salva» nell'immagine.
Il modello interpreta il ritaglio tramite Mukade. Serve un'autorizzazione separata per premere un punto.

## Copertura per interfaccia

Le due colonne si leggono separatamente. **Provato** vale per il caso collegato.
**Da provare** indica il fallback previsto quando manca il comando nativo.
**Differito** significa che il passo 7 non avvia ancora quella superficie.

| Interfaccia | Percorso nativo | Percorso visivo | Evidenza e limite |
| --- | --- | --- | --- |
| Web, Chromium | Playwright | **Provato** | [Canvas con pulsanti nativi](../../../../benchmarks/ui-vision/agent.md#live-results) e [barra di ConvertX](../../../../benchmarks/ui-vision/convertx.md). Nel secondo caso la prova nasconde i riferimenti dei link. |
| Electron | Playwright `_electron` | Da provare | Il [pilota webview](../../steps/07-run-and-observe.md#active-surfaces) apre l’app. |
| Tauri su Linux | Web Inspector di WebKitGTK | Da provare | [Prima finestra](../../../../daodan/core/dynamic/webkit.cjs), esclusi frame e shadow root. |
| Tkinter e ttk | Tk | **Provato** | [Tk → punto → Tk e solo immagine](../../../../benchmarks/ui-vision/agent.md#live-results) su finestre sintetiche. |
| CustomTkinter | Tk, parziale | Da provare sui controlli disegnati | [CTk Theme Builder](../../../../benchmarks/ui-vision/automatic-vision.md) ha esposto 50 controlli. La scansione visiva non ha prodotto una lettura utilizzabile. Dopo il primo clic nativo una seconda applicazione Tk ha fermato la prova. |
| PyQt6 e PySide6 | AT-SPI con accessibilità Qt attiva | Da provare | [Suncal, NormCap e Syncplay](../../../../benchmarks/gui-python/README.md) hanno prodotto clic con chiamate registrate. |
| GTK 3 | AT-SPI | Da provare | [GTimeLog](../../../../benchmarks/gui-python/README.md) e [finestra sintetica](../../../../benchmarks/ui-vision/agent.md#live-results). |
| GTK 4 | AT-SPI | Da provare | [Pulsante di prova](../../../../benchmarks/gui-atspi/README.md#result) letto e premuto. |
| PyQt5 | AT-SPI solo in alcune installazioni | Da provare | [Pacchetto Ubuntu](../../../../benchmarks/gui-atspi/README.md#result) sensibile all’ordine di avvio. La wheel provata non espone l’albero. |
| Dear PyGui | Nessun controllo nel caso provato | **Provato** | [TAP ADQL Sandbox](../../../../benchmarks/ui-vision/window-sequence.md) ha aperto il menu e poi una finestra con due ritagli autorizzati. La [ricerca senza coordinate predefinite](../../../../benchmarks/ui-vision/automatic-vision.md) con risposte simulate via Mukade ha confermato gli stessi due clic e la stessa nuova funzione Python. |
| Kivy | Nessun lettore nativo verificato | Da provare | [KaTrain](../../../../benchmarks/gui-python/cases/katrain/source.json) è nel corpus. Le chiamate di avvio non dimostrano un clic. |
| wxPython e Flet | Lettura da verificare | Da provare | [pyfa e iBackep](../../../../benchmarks/gui-python/corpus.json) sono censiti nel corpus. |
| Windows, inclusi gli `.exe` generici | UI Automation e Win32 da valutare tramite pywinauto | Differito | L’estensione non identifica il toolkit. Serve un ambiente Windows isolato. |
| Android | UI Automator tramite Appium da valutare | Differito | Da verificare isolamento, emulatore e input. |
| iOS e terminali interattivi | Da definire | Differito | Il [passo 7](../../steps/07-run-and-observe.md#active-surfaces) registra la superficie differita. |

## Quale lettore interviene

| Lettore e ambito | Capacità e dipendenze | Dove viene scelto |
| --- | --- | --- |
| [Playwright](../../../../daodan/core/dynamic/explore.cjs) · prodotto | Scheda, albero accessibile e azioni. [playwright-core 1.64.1](../../../../daodan/core/dynamic/passive_run.py) e Chromium. | Il [lettore dei pulsanti](../../../../daodan/core/dynamic/ui_buttons.cjs) riusa la scheda aperta. Nel benchmark il [driver web](../../../../benchmarks/ui-vision/agent.cjs) aggiunge ritaglio e clic su canvas. |
| [WebKitGTK](../../../../daodan/core/dynamic/webkit.cjs) · prodotto | Web Inspector HTTP da WebKitGTK 2.38. Il clic emulato ha `isTrusted=false`. | Pilota Tauri, sulla prima finestra disponibile. |
| [Tk](../../../../daodan/core/dynamic/window_tk.py) · prodotto | Tk di sistema 8.6, `python3-tk`, X11 e `xauth`. Interroga con `send` e attiva con `invoke`. | Primo tentativo desktop. Se fornisce controlli, resta il lettore dell’avvio. |
| [AT-SPI](../../../../daodan/core/dynamic/window_reader.py) · prodotto | D-Bus privato, libatspi e PyGObject. Legge ruolo, nome, azioni e stati (abilitato, mostrato), dice se la lettura è completa, esegue l’azione predefinita e [aspetta l’app](../desktop-windows.md#after-a-press). | Secondo tentativo se Tk non dà controlli. [Versioni e risultati](../../../../benchmarks/gui-atspi/README.md#result) per Qt e GTK. |
| [Midscene ComputerDevice](../../../../benchmarks/ui-vision/agent_desktop.cjs) · benchmark sintetico | [Midscene 1.20.1](../../../../benchmarks/ui-vision/midscene.md), Xvfb e `sharp`. Cattura e preme un punto. | La finestra di prova permette di verificare il widget e l’evento. Può alternare riferimenti e pixel. |
| [X11](../../../../benchmarks/ui-vision/window_pixels.py) · benchmark su app reali | Xvfb, python-xlib e Pillow. XTEST muove il puntatore e invia il clic, X RECORD verifica la consegna. | Il [driver in Kiri](../../../../benchmarks/ui-vision/generalize.cjs) usa ritagli fissi se mancano i controlli. Con [`--automatic`](../../../../benchmarks/ui-vision/automatic-vision.md) cerca anche accanto ai controlli nativi. Per mostrare il ritaglio serve una sola corrispondenza autorizzata. |

## Quando fermarsi

Una lettura completa con zero controlli consente di valutare il percorso visivo.
Con `--automatic` una lettura completa può esporre solo parte dei comandi disegnati.
In questo caso il pianificatore continua a preferire i riferimenti nativi utilizzabili.
Una lettura fallita, un albero troncato o più applicazioni lasciano incerto il bersaglio.
In questi casi il benchmark desktop si ferma. Anche la sola cattura rinnova la vista.
Il [controllo del punto](adattatore.md#prima-di-premere-un-punto) precede ogni gesto.
Se la consegna è incerta, la sessione evita di ripetere il clic con un altro lettore.

Il passaggio al visivo con **lettura parziale** resta da generalizzare sulle finestre reali.
Daodan verifica separatamente l’effetto sulla GUI e [le funzioni eseguite](verifica.md#dal-clic-al-codice-in-kiri).

## Aggiornare il registro

Per ogni nuovo caso annotare toolkit e versione o revisione, lettore scelto, operazioni riuscite,
vincoli e prova ripetibile. Aggiornare la colonna visiva solo dopo una prova visiva su quel bersaglio.
Per aggiungere un lettore desktop seguire la [procedura del servizio](../desktop-windows.md#a-reader-for-another-toolkit).
La scelta eseguibile resta in [`readWindow`](../../../../daodan/core/dynamic/app.cjs) per Tk e AT-SPI
e nei rispettivi driver per web, webview e prove visive.
