# Piano di implementazione di ZAP come proxy passivo in Kiri

**Stato al 13 dicembre 2026** · Proposta in [backlog](../backlog.md). **Proxy disabilitato nel prodotto**.
Z0 verificata. Z1 e Z2 hanno controlli sintetici e protezioni nel motore.
Z3 è verificata con dati sintetici. Z4 è parziale.
La [specifica](../specs/proposed/zap-passive-scan.md) descrive il comportamento atteso e
l'[ADR](../adr/2026-12-13-run-passive-zap-in-kiri.md) motiva la scelta.
Il [piano attivo di refactoring](refactoring.md) resta invariato.

**Cosa si può usare oggi.** La visita ordinaria in Kiri resta disponibile.
Aprendo un progetto `.daodan` con evidenze salvate si possono leggere gli avvisi nella mappa.
L'App e MCP non offrono un comando per avviare ZAP. La lacuna `passive_scan_not_started`
indica che la visita non ha prodotto una scansione. Il numero di avvisi di quella visita
resta sconosciuto.

**Prima scelta da verificare.** Dentro la VM Linux, Kiri avvia Chromium, l'app, HAProxy e ZAP.
HAProxy manda a ZAP solo l'origine HTTP dell'app. Il proxy di Daodan conserva le decisioni
di rete per il resto. Java è nell'immagine di ZAP. Il percorso dal vivo non crea HAR.

La [prova di isolamento su Modal](../../benchmarks/zap-proxy/README.md#kiri-isolation-results)
ha mantenuto le dieci coppie URL/regola e i due rifiuti di rete con tre reti separate.
Il pod condiviso resta come controllo positivo. Nelle [prove estese](../../benchmarks/zap-proxy/README.md#extended-results)
il router iniziale cambia due redirect locali e il lettore ordinario perde i riferimenti al sorgente.
Le [prove di recupero](../../benchmarks/zap-proxy/README.md#recovery-results) conservano le due azioni
su Bun e Vite anche quando ZAP cade prima dell'esplorazione o della lettura dei risultati.
Nelle [nuove prove](../../benchmarks/zap-proxy/README.md#driver-coverage-and-recovery-results)
il lettore del prodotto conserva i riferimenti. La [prova del service worker](../../benchmarks/zap-proxy/README.md#browser-and-restart-results)
riconcilia tutti gli scambi su pagine sintetiche. Il pilota ordinario condivide ancora la rete
dell'app e il registro diagnostico di Chromium resta limitato al benchmark.

| Fase | Dipende da | Cosa deve restare nel repository |
|---|---|---|
| Z0 · Benchmark | Nessuna dipendenza | [Verificata su Modal](../../benchmarks/zap-proxy/README.md#z0-results), 18 test superati |
| Z1 · Rete e isolamento | Z0 | Conservare risposte e riferimenti al sorgente senza allargare gli accessi. Ripetere le misure dopo la correzione |
| Z2 · Esplorazione e copertura | Z1 sulla piattaforma | Esito per app con copertura verificabile e nessun dato grezzo esportato |
| Z3 · Evidenze | Z2 | File di progetto riapribile con riferimenti validi anche nella storia |
| Z4 · Consegna | Z3 | Stessa evidenza in App, MCP e review, misure comparative e decisione di rilascio |

I percorsi del motore sono relativi a `daodan/core/`. Spuntare un'attività dopo la verifica,
indicando accanto il test o il risultato riproducibile e il commit.
Per le prove con gli strumenti reali usare Modal secondo [AGENTS.md](../../AGENTS.md).
Nessuna prova sulla macchina di sviluppo.

## Z0 · Rendere affidabile il benchmark

- [x] In [`benchmarks/zap-proxy/modal_probe.py`](../../benchmarks/zap-proxy/modal_probe.py) confrontare
  le coppie restituite da `import_fixture` con le dieci della [prova di riferimento](../../benchmarks/zap-proxy/results/har-crossplatform.json).
  Richiedere la corrispondenza esatta per la versione fissata.
  Per la prova HAR positiva, `main` deve restituire errore anche con `state=ran` e `passed=false`.
  Verificare a parte il controllo negativo Core, che deve dare `400 no_implementor`.
- [x] Prima di misurare, fissare nel [README del benchmark](../../benchmarks/zap-proxy/README.md)
  versioni e hash, progetti autorizzati e revisioni, risorse, ripetizioni, limiti di RAM e disco temporaneo,
  tempo massimo aggiuntivo per app e criterio di confronto tra esplorazioni. Distinguere il primo avvio
  dagli avvii con strumenti già disponibili. Conservare solo misure e dati sintetici.

**Criterio di accettazione.** La prova passa con i dati attesi. Deve fallire in tre casi distinti,
quando manca una delle otto coppie oltre alle due già controllate, quando ne compare una inattesa
e quando il server riceve una richiesta ripetuta.
I 90 s di avvio e i 60 s di attesa della coda sono limiti della prova sintetica.

**Verifica del 13 dicembre.** Sulla base `15dc7a05` con le [modifiche e le prove di Z0](../../benchmarks/zap-proxy/README.md#z0-results),
Cross Platform ha riprodotto tutte le dieci coppie senza replay. Core ha restituito il rifiuto atteso.
I [test](../../benchmarks/zap-proxy/test_modal_probe.py) coprono anche una sostituzione a conteggio invariato.
Le soglie di costo sono proposte per il confronto successivo. Restano da misurare sull'esplorazione completa.

## Z1 · Verificare rete e isolamento dentro Kiri

- [x] Confrontare nella stessa VM Modal Chromium da solo, Chromium con HAProxy e ZAP nel pod,
  poi Chromium con HAR su un volume privato letto da ZAP offline in Kiri. Verificare l'assenza
  di Java nel sistema della VM, l'accesso all'API con chiave per corsa, il ritorno dei permessi
  di registro a `ask` e la rimozione del volume. Vedi [launcher](../../benchmarks/zap-proxy/modal_handoff.py)
  e [misura](../../benchmarks/zap-proxy/results/kiri-comparison.json) sulla base `15dc7a05`.
- [x] Con il [proxy reale di Daodan](../../benchmarks/zap-proxy/kiri_compare.py) verificare i rifiuti
  HTTP e HTTPS su `other.test`, le risposte 200, 200 e 500 dell'app e una sola richiesta per pagina.
  Il [lettore](../../benchmarks/zap-proxy/read_kiri.py) richiede tre messaggi effettivi, nessuna
  origine estranea, coda vuota due volte e le dieci coppie esatte di Z0.
- [x] [Separare le reti](../../benchmarks/zap-proxy/isolate.py) nella VM sintetica su base
  `15dc7a05`. Confrontare lo stesso controllo TCP nel pod condiviso e con tre reti. Nel primo
  caso app e browser vedono tutte e tre le porte. Nel secondo l'app vede solo la propria e
  il browser solo il router. Il lettore vede l'app tramite il collegamento dedicato e accede
  all'API con la chiave. Il browser e ZAP hanno solo il loopback attivo. I percorsi di chiave,
  sessione, log, configurazione e socket restano assenti nell'app e nel browser.
- [x] In `5384ce0b` provare il [pilota del prodotto nel benchmark](../../benchmarks/zap-proxy/README.md#browser-and-restart-results)
  con 2 CPU e 4 GiB. Durante entrambe le visite isolate, tre reti separate, accesso
  all'API con chiave dal lettore, nessuna porta pubblicata dagli otto container e nessun
  tunnel Modal, verificato anche dal controllore esterno.
- [ ] Ripetere i controlli nel launcher ordinario con i limiti dell'analisi e i servizi
  autorizzati dal progetto. Verificare anche che gli output di Daodan escludano i dati grezzi.
- [x] In `2d9860dd` e `f696a2d5` [tenere nella VM il log dell'app](../../benchmarks/zap-proxy/README.md#errors-and-logs-before-measurement)
  per il gruppo con richiesta passiva e togliere l'output dell'app pronta dal suo record.
  Nel driver scrivere `?[query]` al posto di ogni query inviata dal browser, negli errori,
  nel testo del rapporto e nel log. Verificato in Kiri con Python e Node e con una navigazione
  fallita. Restano percorsi, etichette, corpi, cookie e query stampate in altra forma.
- [x] Confrontare [proxy](../../benchmarks/zap-proxy/results/exercise-routing.json) e
  [HAR](../../benchmarks/zap-proxy/results/exercise-archive.json) su base `15dc7a05`.
  Le visite concorrenti, i due GET identici, il POST, i rifiuti HTTP e HTTPS e l'accesso
  consentito al registro sono verificati. Due redirect passano da 200 a 403 con il proxy.
  La registrazione HAR mantiene le risposte ma conta due volte la risorsa in cache.
- [x] [Confrontare i due redirect](../../benchmarks/zap-proxy/results/exercise-redirects.json) su base
  `15dc7a05`. Con due collegamenti privati verso i servizi dichiarati dalla prova tornano
  entrambi i 200. La combinazione non dichiarata resta a 403. ZAP vede solo i dodici scambi
  dell'origine principale e le tre reti restano separate.
- [x] Su base `15dc7a05`, verificare [Bun](../../benchmarks/zap-proxy/results/resilient-bun-seven.json)
  e [Vite](../../benchmarks/zap-proxy/results/resilient-vite-seven.json) con sette porte diverse
  per app. Incrociare il permesso della prova con pod, servizi e stato rilevato da Kiri. Ricontrollare
  subito prima della visita. In 14 corse, un solo avvio del browser per corsa. Servizio fermo, porta
  precedente o ZAP perso in avvio lasciano utilizzabile il pilota ordinario. La perdita di ZAP dopo
  la visita mantiene i risultati con copertura incompleta. Nella corsa successiva tornano 6/6 e 38/38.
- [x] Su base `15dc7a05`, riprovare la lettura della [coda](../../benchmarks/zap-proxy/README.md#queue-recovery)
  con il limite di 60 s invariato. In caso di errore transitorio, ripetere solo la lettura dello stato
  interno, al massimo due volte. Il controllo interrotto registra due messaggi residui. Nelle nuove
  corse i tempi di svuotamento sono 1,01 s su Bun e 8,03 s su Vite.
- [x] [Ripetere su `develop`](../../benchmarks/zap-proxy/README.md#verification-on-develop)
  con il launcher aggiornato di `01041f43`. L'immagine Modal usa le dipendenze del motore.
  Su Bun e Vite sono passati tutti i 14 casi, compresi i controlli dopo i guasti.
- [x] Riprodurre il timeout [sotto carico controllato](../../benchmarks/zap-proxy/results/driver-pressure-vite.json)
  (`49162818`). A 60 s restano le due azioni e l'ultimo conteggio di due messaggi.
  La corsa successiva chiude a 38/38. Resta ignota la causa del [primo timeout](../../benchmarks/zap-proxy/results/resilient-vite-initial.json).
- [x] In `4d8c3f4c`, per i comandi web verificati, [richiedere che la porta appartenga al gruppo avviato](../../benchmarks/zap-proxy/README.md#ownership-of-the-ready-address-before-measurement)
  prima della richiesta HTTP e dopo la risposta. Con Node e Python il servizio estraneo
  passa da due richieste ricevute a zero. La verifica riguarda l'avvio del processo.
- [ ] Derivare dall'autorizzazione effettiva dell'esplorazione i servizi locali ammessi,
  anche con più app e servizi nella stessa rete. La prova usa due servizi scelti dal controllore.
  Un redirect da solo non autorizza alcuna destinazione. Conservare le risposte
  e la politica di rete. Ricavare l'origine HTTP dall'app pronta. Con app HTTPS
  lasciare invariata l'esplorazione e segnalare il limite senza installare certificati.
  `passive_route.admitted` legge solo le specifiche dei servizi della corsa e le righe di Kiri, pronte e con
  le porte verificate ([prova](../../tests/test_passive_route.py)). Manca la prova in Kiri con il percorso acceso.
  La rete isolata sta nel motore ed è collegata al launcher dal passo di Z2 più sotto (`daodan/core/dynamic/zap.py`,
  [prova](../../tests/test_codebase_map_zap.py)): configurazioni e chiave come file copiati, ricontrollo dei
  servizi subito prima della visita, pulizia verificata con ricevuta propria. Il benchmark la usa.
  Decisione del proprietario del 2026-12-13: il percorso copre ogni app, anche quelle avviate come processo,
  senza perdere la registrazione delle funzioni lato server.
- [x] Interrompere [avvio, visita e lettura](../../benchmarks/zap-proxy/results/exercise-interrupt.json)
  su base `15dc7a05`. Provare separatamente la [coda con due messaggi](../../benchmarks/zap-proxy/results/exercise-pending.json).
  Dopo la terminazione forzata del processo proprietario, Kiri rimuove le risorse registrate
  della prova e conserva il volume dell'altra corsa nella stessa VM.
- [x] [Ripristinare il disco in una seconda VM Linux](../../benchmarks/zap-proxy/README.md#kiri-receipts-across-linux-boots)
  (`49162818`). A parità di PID, l'identità di avvio distingue i due proprietari.
  Kiri libera i due volumi vecchi e conserva quello corrente.
- [x] In `5384ce0b` interrompere la [VM durante una visita sintetica](../../benchmarks/zap-proxy/README.md#interrupting-an-active-visit)
  con Chromium in attesa del corpo della risposta e senza ZAP. Nella seconda VM Linux
  il recupero elimina le risorse abbandonate e preserva la corsa attiva anche al secondo passaggio.
- [x] In `b7655ba5` verificare indipendentemente file e dati temporanei con lo [scanner in esecuzione](../../benchmarks/zap-proxy/README.md#scanner-files-across-linux-boots-before-measurement).
  Il ripristino del disco in una VM diversa non simula un guasto fisico dell'host.
  La prima corsa ha trovato una cartella vuota della prova in `/var/tmp`: la prova non la crea più.
- [x] Misurare sul pilota Chromium di `15dc7a05` una coppia a freddo e tre a caldo sia per
  [Bun](../../benchmarks/zap-proxy/results/exercise-bun-dev.json) sia per
  [Vite](../../benchmarks/zap-proxy/results/exercise-vite-react.json). Le mediane aggiuntive sono
  24,33 s e 25,86 s. Su Vite cambiano URL e numero di letture anche tra avvii senza proxy.
  Con [`vite optimize`](../../benchmarks/zap-proxy/results/exercise-vite-optimized.json) gli URL
  coincidono in quattro coppie su quattro. Il numero di letture varia ancora in due coppie.
- [x] Confrontare gli eventi della pagina e del contesto con un [service worker](../../benchmarks/zap-proxy/results/exercise-worker.json)
  su base `15dc7a05`. La sola pagina conta uno scambio di rete. Il contesto, il server e ZAP
  ne contano tre. La risposta prodotta dal worker resta esclusa.
- [x] Confrontare [riuso degli script e client Playwright](../../benchmarks/zap-proxy/results/exercise-maps.json)
  con il [client HTTP di Node](../../benchmarks/zap-proxy/results/exercise-maps-node.json) per una
  mappa esterna su base `15dc7a05`. Solo Node mantiene i due riferimenti, le sei risposte
  del browser e le quattro letture ausiliarie. La prova copre due URL fissi.
  Su [Vite con Node](../../benchmarks/zap-proxy/results/exercise-vite-node.json) tornano i sette
  riferimenti e le 36 risposte del browser. In tre coppie il lettore fa un GET in più.
- [x] Isolare il [lettore di script senza proxy](../../benchmarks/zap-proxy/results/exercise-script-cache.json)
  su base `15dc7a05`. Due letture simultanee dello stesso script causano quattro GET invece
  di due, contando anche la mappa. Con una sola lettura in corso condivisa tornano a due.
- [x] Riprovare su [Vite con letture condivise](../../benchmarks/zap-proxy/results/exercise-vite-shared.json)
  su base `15dc7a05`. Con la modifica sperimentale da entrambi i lati passano quattro coppie
  su quattro. ZAP vede 36 risposte del browser e due letture del client Node. Tornano tutti
  i sette riferimenti. La mediana aggiuntiva a caldo è 26,53 s.
- [x] In `49162818` il lettore di `dynamic/explore.cjs` condivide le letture in corso per URL
  nella singola esplorazione. [Test](../../tests/test_codebase_map_dynamic_explore.py) su errore,
  timeout, annullamento e lettori distinti. [Quattro coppie su quattro](../../benchmarks/zap-proxy/README.md#driver-coverage-and-recovery-results)
  sia su Bun sia su Vite preparato. Le mediane a caldo sono 24,514 s e 24,648 s.
- [x] Verificare insieme letture ausiliarie, cache e service worker limitato a `/sw/`
  (`49162818`). Le [due prove](../../benchmarks/zap-proxy/README.md#mixed-browser-control) contano
  12/12 scambi, una risposta dalla cache e due dal worker.
- [x] In `5384ce0b` spiegare il [caso alla radice](../../benchmarks/zap-proxy/results/mixed-initial.json).
  Chromium esegue un secondo GET di `/worker.js` assente dagli eventi Playwright.
  Il [confronto dei conteggi](../../benchmarks/zap-proxy/test_exercise.py) conferma 13/13
  scambi alla radice e 12/12 con ambito `/sw/`, incluse due letture ausiliarie in ciascun caso.
- [ ] Contare gli scambi del prodotto senza registrare traffico sensibile. Il NetLog di Chromium
  serve solo per le pagine sintetiche. Ripetere il confronto completo con i [limiti dichiarati](../../benchmarks/zap-proxy/README.md#later-comparisons-z1z4-proposed-limits-set-before-measurement).
  Misurare i massimi effettivi di memoria e spazio temporaneo. Nessuna seconda esecuzione automatica.

**Criterio di arresto.** Senza VM o con isolamento non verificato, mantenere l'esplorazione ordinaria
e produrre `passive_scan_not_started` se richiesto. Prima della prima visita ripulire le risorse
facoltative e verificarne la rimozione. Se resta una risorsa, fermarsi e conservare la registrazione
per il recupero di Kiri. Un annullamento interrompe tutto. Dopo l'avvio del pilota, conservare i
risultati disponibili e segnalare la copertura incompleta senza ripetere azioni. Nessun servizio ZAP sull'host. La
[prova offline su Debian e Alpine](../../benchmarks/zap-proxy/README.md#z1-results) documenta anche
interruzioni e pulizia con la JVM nel guest. Questi risultati valgono solo per quel percorso.

## Z2 · Autorizzare l'esplorazione e verificare ogni scambio

- [x] In `da459f32` la scelta esplicita entra nell'[approvazione locale](../../tests/test_codebase_map_commands.py)
  del comando di avvio. [Prove del piano](../../tests/test_codebase_map_dynamic_app.py) su revoca,
  file importato, proposta, comando cambiato, preselezione, passo saltato, soli test e pilota escluso.
  La [prova Kiri](../../benchmarks/zap-proxy/README.md#ordinary-launcher-control-before-measurement)
  mantiene l'azione e registra `passive_scan_not_started` senza isolamento verificato.
- [x] In `e77bda01` conservare la causa prevista anche se il pilota si interrompe.
  I dieci casi di [`test_interrupted_output_keeps_only_the_planned_passive_gap`](../../tests/test_codebase_map_dynamic_app.py)
  coprono web e desktop. Nessuna visita conteggiata, nessun risultato precedente
  riutilizzato e rimozione della lacuna alla revoca della scelta.
  La verifica su Modal con i benchmark di `5384ce0b` (`ap-aaNjFMEOkMalM0c8Tqx8kH`)
  passa 644 test e 55 sottotest. La suite standard salta sette casi che richiedono
  una VM Kiri e uno specifico di Windows.
- [ ] Offrire la scelta nell'App e in MCP solo dopo la verifica della piattaforma. Nessuna review può autorizzare l'avvio.
- [x] In `dynamic/runner.py` e `container.phase` usare solo il percorso isolato verificato in Z1.
  Conservare il collegamento fra azioni e funzioni osservate. Eseguire i controlli prima di avviare
  il browser.
  Le app immagine (servizi del pod) sono collegate: il piano le segna `passive` su Linux, l'esecuzione lascia
  solo il segno `DAODAN-PASSIVE <n>` dopo i test, e `container.run_once(after_execute=...)` chiama
  [`dynamic/passive_run.py`](../../daodan/core/dynamic/passive_run.py) col pod ancora vivo: porta controllata da Kiri,
  sonda TLS, `zap.route`, browser in una fase propria dietro il router (nessun volume, segreto delle HMAC in un file
  copiato), lettore nello spazio di rete di ZAP, verdetto in `passive-<n>.json` letto da `passive.checked`.
  Se la rotta non si stende resta una sola visita ordinaria con `passive_scan_not_started`; HMAC diverse, coda non
  esaurita o un processo ucciso per memoria danno `passive_scan_not_finished`.
  [Prova](../../tests/test_passive_run.py) con le fasi come doppioni (526 test verdi su Modal,
  `ap-KAy0cZSR6E5GYZyjnC84JZ`; rosso del gancio su `bd2e8335`: `TypeError` su `after_execute`).
  In Kiri su Modal un'app immagine sintetica arriva a copertura `complete` con avvisi ridotti e nessun valore
  della query nei file conservati (`ap-FvSUgGrwlSqDQeCgCOKDBJ`, [quattro corse](../../benchmarks/zap-proxy/README.md#image-app-behind-zap-in-real-kiri-before-measurement)):
  la prima ha trovato che la scelta passiva non valeva per un avvio da immagine, corretto.
  Le app processo sono collegate (decisione del proprietario: ogni app): dopo l'esecuzione lo stesso script le
  riavvia con `DAODAN_SERVE=<n>` in una fase del progetto che entra nel pod, con il pin CPU dell'esecuzione; il
  driver risponde ai segni di ogni pressione su un canale TCP del router separato dalle pagine (`127.0.0.1:8092`),
  così la registrazione lato server resta. In Kiri su Modal Python senza servizi, Python e Node arrivano a copertura
  `complete` ([tre corse](../../benchmarks/zap-proxy/README.md#process-apps-behind-zap-in-real-kiri-before-measurement),
  `ap-4EcdMFu9t2Y4f7c0HkSvmB`, `ap-XJxBfx3ix3rKRLEvjKUzDl`). La revisione avversaria ha trovato dieci difetti, corretti
  prima della seconda corsa (attese limitate con kill del container, nessuna fase di stop, app senza registratore,
  pin CPU, causa della seconda build). Limite residuo: la riga `DAODAN-READY` si può falsificare dal progetto, che
  gira con lo stesso utente; Daodan ne limita gli effetti.
  [Accettazione Z2](../../benchmarks/zap-proxy/README.md#process-apps-behind-zap-pairs-canary-and-faults-before-measurement)
  in Kiri su Modal: Flask ed Express, con e senza un Redis del CI, tre corse con ZAP spento e tre passive ciascuno.
  Ogni corsa passiva: copertura `complete`, funzioni lato server uguali alla corsa senza ZAP, canary che non trova
  nulla, una sola fase `served-0` e una `browser-0`. Tempo in più a caldo mediano 28,9 s (limite 30 s), a freddo
  35-56 s (limite 180 s); picco della VM sotto 1,8 GiB, di ZAP sotto 573 MiB (`zap.peak`, riga `zap-<n>` del
  registro). La prima serie ha trovato che una riga `DAODAN-READY` falsa con la porta di un servizio del CI passava,
  perché quella riga di Kiri non ha porte controllate: ora Daodan chiede `PORT` alla porta dei segni dal pod e la
  seconda serie passa anche quel guasto. Restano due coppie a caldo per fixture invece di tre e una VM da 4 CPU.
- [x] In `4ee5cb2a` [limitare le copie da Kiri](../../benchmarks/zap-proxy/README.md#kiri-output-isolation-before-measurement)
  ai file ordinari previsti per il gruppo con richiesta passiva. Verificare su Python e Node
  le chiamate a `fetch`, i file ricevuti, l'azione osservata e la lacuna di isolamento.
  Il controllo dei nomi lascia aperta la verifica del contenuto dei file ammessi.
- [x] In `9bc9e7bb`, nel [lettore degli script](../../benchmarks/zap-proxy/README.md#auxiliary-script-reads-before-measurement)
  verificare protocollo, host e porta effettiva. Bloccare i redirect automatici del lettore
  e le mappe fuori origine. Una mappa assente può lasciare la funzione senza posizione.
- [x] In `caddea40`, in `dynamic/explore.cjs`, controllare ogni destinazione del browser con il parser URL e distinguere
  risposte dalla rete, cache, service worker ed errori. Contare aperture, chiusure e scambi
  per visita, senza aggiungere richieste. Se il proxy cade, conservare le osservazioni già raccolte.
  I [conteggi](../../benchmarks/zap-proxy/README.md#browser-exchange-accounting-before-measurement)
  coprono ciò che il contesto del browser riporta: non provano che ogni scambio sia stato visto.
- [x] Confrontare in Kiri metodo, URL, stato e molteplicità degli scambi con la cronologia ZAP.
  Escludere i record temporanei e scartare la sessione se contiene un'origine inattesa.
  Verificare che l'analisi passiva sia attiva e la coda esaurita prima di leggere gli avvisi.
  Tenere separati esito dell'esplorazione, copertura e numero di avvisi.
  Il lettore privato sta nel motore (`daodan/core/dynamic/zap_reader.py`, [prova](../../tests/test_passive_reader.py)):
  pagine di cronologia, HMAC per corsa del multinsieme `[metodo, URL, stato]`, avvisi solo su percorsi già
  esportati e con il nome della regola installata, gli altri contati come `withheld`. In Kiri le HMAC del lettore
  sono uguali a quelle del browser in tutte le 24 corse passive dell'[accettazione Z2](../../benchmarks/zap-proxy/README.md#process-apps-behind-zap-pairs-canary-and-faults-before-measurement)
  e nell'app immagine (`ap-FvSUgGrwlSqDQeCgCOKDBJ`); il lettore scarta i record temporanei (tipo 0), rifiuta la
  sessione con un'origine inattesa e controlla regole passive attive e coda esaurita prima degli avvisi.
- [x] In `11d06fd0` ridurre gli indirizzi HTTP nei campi strutturati del pilota e nelle voci della mappa.
  Le [prove di riservatezza](../../benchmarks/zap-proxy/README.md#browser-output-privacy-before-measurement)
  distinguono due visite con query diverse e controllano l'intero JSON di login.
  Restano da proteggere i percorsi sensibili, il testo libero e i log dell'app.
- [ ] Prima dell'uscita dalla VM associare gli scambi a riferimenti opachi per app e visita.
  Esportare solo i campi ammessi dalla specifica. Omettere frammenti dubbi, percorsi sensibili,
  valori di query, cookie, credenziali e corpi anche negli errori. Provare con segreti sintetici
  assenti dai file `.env`. Controllare anche gli output ordinari di esplorazione e i log.
  Con `DAODAN_ZAP_PROXY` il driver esce solo dal proxy e scrive il multinsieme degli scambi come HMAC per
  corsa, uguale a quello del proxy registratore ([prova](../../tests/test_codebase_map_dynamic_explore.py)).
- [x] In `da459f32` una [richiesta esplicita](../../tests/test_codebase_map_dynamic_app.py) esclude il
  riuso della visita in lettura e scrittura. Verificati richiesta ripetuta, revoca, esito contraffatto
  nell'output ordinario e [invalidazione dei collegamenti](../../benchmarks/zap-proxy/test_delivery.py).
- [x] In `6f4146a1` [invalidare gli esiti precedenti](../../benchmarks/zap-proxy/README.md#stale-decisions-across-analyses-before-measurement)
  all'ingresso del passo dinamico. Verificati il passo disabilitato, la scelta assente
  e l'interruzione del launcher con due progetti sintetici sullo stesso snapshot.
- [x] In `935a446d` [evitare il secondo avvio dopo un consenso tardivo](../../benchmarks/zap-proxy/README.md#late-network-decision-before-measurement).
  Per il gruppo con richiesta passiva la preparazione si può ripetere. Dopo l'ingresso
  in esecuzione resta il primo risultato con `execution_not_repeated`.
- [x] In `157f6ccf` e `f696a2d5` [leggere i file del driver con uno schema JSON](../../benchmarks/zap-proxy/README.md#malformed-driver-files-before-measurement)
  (`jsonschema`). Un record o un rapporto con tipi sbagliati, campi del motore o annidamento
  eccessivo vale come assente. Verificati la lacuna pianificata, `app_not_started` e
  l'assenza di pagine illeggibili salvate.
- [x] In `94417e16` [conservare la lacuna pianificata](../../benchmarks/zap-proxy/README.md#refused-copies-and-unstarted-requests-before-measurement)
  quando Kiri rifiuta una copia successiva e quando il piano non avvia la partenza richiesta.
  Nel primo caso nessuna pagina della corsa fallita resta salvata.
- [ ] Verificare il cambio di versione e le sequenze con profilo attivo quando sarà disponibile il percorso isolato.

**Criterio di accettazione.** A funzione spenta, zero preparazione, instradamento o lacune ZAP. Provare due app,
richieste duplicate, GET e POST sulla stessa rotta, origine diversa, proxy interrotto e coda scaduta.
Per dichiarare completa la scansione devono tornare tutti i contesti e tutti gli scambi validi.
Ogni perdita produce `passive_scan_not_finished` anche con risposta OK e coda vuota.

## Z3 · Salvare e riaprire le evidenze

- [x] In `53039946` [ricontrollare le evidenze alla riapertura](../../benchmarks/zap-proxy/README.md#reading-a-received-project-before-measurement)
  nella mappa e nell'elenco dei record. Eliminare campi estranei e ricalcolare i conteggi.
  URL non ammesso o identità incoerente escludono il record e le sue citazioni dalla vista.

- [x] In `5ee9f141` e `7285a455` [ricontrollare i puntatori delle evidenze](../../benchmarks/zap-proxy/README.md#saved-evidence-pointers-before-measurement)
  alla riapertura con la stessa regola della scrittura (`/alerts/<indice>`). Il record intero,
  i conteggi, un puntatore malformato o con zeri iniziali non mostrano avvisi e non interrompono la vista.

- [x] `da459f32` salva un [record di sola lettura per app](../../tests/test_codebase_map_project_rows.py)
  con versione e provenienza dello strumento. La chiave dipende dalla radice dell'app.
- [x] `da459f32` risolve `record_version` e il puntatore JSON nella stessa transazione.
  [Prove di rollback](../../tests/test_codebase_map_project_file.py) sui riferimenti mancanti o superati.
  [Quattro revisioni](../../tests/test_codebase_map_project_rows.py) conservano la storia delle evidenze
  `artifact` accanto a `source`, anche dopo la rimozione dell'ultimo avviso.
- [x] In `da459f32` il [controllo sintetico](../../benchmarks/zap-proxy/test_delivery.py) collega
  cinque avvisi con app, metodo e percorso esatto a un unico gestore. Gli altri 18 restano
  nel record e in `alert_without_entry`. Esclusi percorsi mascherati, ambigui e mai visitati.

**Criterio di accettazione.** Estendere `tests/test_codebase_map_project_file.py` e `tests/test_codebase_map_project_rows.py`.
Salvare, chiudere, riaprire e ripetere l'analisi con avvisi cambiati e poi assenti. Ogni revisione
deve risolvere il proprio avviso. Un riferimento invalido annulla la scrittura senza corrompere la revisione precedente.

## Z4 · Verificare la consegna e decidere il rilascio

- [x] `7abbdb66` mostra conteggi per rischio ed evidenze nei dettagli dell'App e della mappa.
  [Prove di presentazione](../../viewer/test/app-group.test.ts) per analisi incompleta o completa senza avvisi
  e [prova Chromium](../../viewer/test/browser.mjs) sulle due pagine compilate con dati sintetici.
  `da459f32` verifica la [riapertura senza sorgenti](../../benchmarks/zap-proxy/test_delivery.py) nel servizio App.
- [x] `da459f32` documenta la risposta di `codebase_map_flows` e verifica con lo stesso
  [campione](../../benchmarks/zap-proxy/test_delivery.py) copertura, lacune ed evidenze
  `tool-reported` negli ingressi e nella scheda del gestore.
- [x] In `6b61d025`, nella [review](../architecture/services/review.md), consegnare l'avviso solo al revisore del gestore
  identificato. La scheda del flusso e il pacchetto del revisore sono due passaggi distinti.
  La [prova di consegna](../../benchmarks/zap-proxy/README.md#reviewer-delivery-before-measurement) usa link
  sintetici: un gestore cambiato o link non correnti non consegnano nulla e lasciano una lacuna.
- [ ] Seguire un avviso sintetico dal browser al record, all'App, alla risposta MCP e al pacchetto del
  revisore. Confrontare riferimenti e valori ripuliti. Provare una pagina di controllo, un ingresso
  ambiguo e uno mai visitato. Il solo HTTP 500 non dimostra la presenza di un traceback.
  Dal record al pacchetto del revisore lo stesso avviso è verificato su dati sintetici; il passo dal browser
  attende Z1 e Z2.
- [ ] Sul campione autorizzato di Z0 confrontare a parità di condizioni controlli premuti, funzioni
  osservate, tempo totale, picco di memoria della VM, spazio temporaneo e avvisi per regola.
  Registrare anche le corse fallite e motivare ogni differenza. Nessun filtro basato su un solo progetto.

**Decisione.** Pubblicare nel benchmark i risultati per piattaforma e il confronto con le soglie di Z0.
Abilitare la scelta solo dove tutte le prove richieste passano. In caso di regressione disattivare il
proxy ZAP e lasciare intatti esplorazione e storico. Aggiornare stato della proposta, ADR e backlog in base all'esito.
