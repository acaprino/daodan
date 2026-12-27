# Piano verso il prodotto minimo

[Roadmap](../../roadmap.md) · [Backlog differito](../../backlog.md)

**Riprendi da [ciclo/registro.json](ciclo/registro.json).** Il registro tiene traccia dell’avanzamento delle
110 attività, delle 7 sotto-attività e delle 23 decisioni della deep review. Dal giro 113 contiene anche le quattro attività e le sette decisioni nate dalla revisione del 24 dicembre: oggi le attività sono tutte accettate e le decisioni tutte prese. Per ogni avanzamento, anche fuori dal ciclo, aggiorna
la voce con stato, data, prove, eventuale PR e ciò che manca. Riporta l’esito nella scheda del piano.
Le dipendenze in `dopo` e `decisioni` determinano che cosa può partire.

**27 dicembre 2026 · giro 124.** [W7](piano.md#w7--funzioni-con-il-modello) ha sei attività chiuse su dieci.
D20.4 ora distingue le azioni con e senza salvataggio nel totale dei flussi. D21.2 controlla quanti errori il modello
può correggere prima di spendere per una prova. D22.2 distingue i gesti fermati da quelli inviati senza ricevuta.
Mancano le nuove misure su GitHub Actions. D22.3 attende il confronto di D22.2.

**26 dicembre 2026 · giro 123.** Sono chiuse tutte e 63 le attività principali su 63 del prodotto minimo (60 su 60 originali più D07.9, D16.4 e D28.6; le sette sotto-attività di D03.2 si contano a parte, con solo D03.2e parcheggiata per Lua), **tutti i cancelli W0–W5 sono passati** e **tutte e 30 le decisioni (DR-D1–DR-D30) sono decise**.
[W0 è chiusa](../../../benchmarks/minimum-product/w0.md) con quattro verifiche sulla 0.0.7, che è il commit `791769c78` del 21 dicembre e contiene i giri 1–11; il driver automatico di riapertura nella finestra Windows (`viewer/test/window-recovery.mjs`) è rimesso in `.github/workflows/release.yml` (DR-D30).
D07.9 ([tabella dei 21 obiettivi e profilo della candidata](../../../benchmarks/minimum-product/pilot.md#d079--classification-of-the-21-pilot-targets-and-candidate-run-profile)), D16.4 ([valori della conversazione nei canali protetti](../../../benchmarks/minimum-product/README.md#d164--values-given-in-the-conversation-across-the-protected-channels)), D28.3 ([inventario rifatto e 9 rimozioni atomiche](../../../benchmarks/minimum-product/findings.md#d283--refreshed-simplification-inventory-at-bd184b6bb-24-december-2026)) e D28.6 ([misura unica della candidata `fa44b825f`](../../../benchmarks/minimum-product/README.md#d286--single-candidate-measurement-at-fa44b825f-24-december-2026), `20.344,93 s` di VM Kiri e `325,99 min` di Kiri) sono chiuse; il lotto correttivo `DR-D28` (PR [#236](https://github.com/acaprino/daodan/pull/236) e [#237](https://github.com/acaprino/daodan/pull/237)) e i rilanci mirati su Modal (PR [#238](https://github.com/acaprino/daodan/pull/238), giro 121) hanno chiuso tutti i rilievi `R-0017`–`R-0023` e passato i cancelli di W2, W3 e W4.
Il 25 dicembre (giro 122) sono chiuse anche le ultime quattro decisioni aperte (`DR-D11`, `DR-D13`, `DR-D19`, `DR-D23`, con `DR-D23` applicata in `daodan/core/dynamic/app.py`) e la chiusura definitiva della porta 80 sul gateway trasparente, ed è uscita [v0.1.0](https://github.com/acaprino/daodan/releases/tag/v0.1.0) su `main` (`a66b122b1`, [corsa di release `51794072977`](https://github.com/acaprino/daodan/actions/runs/51794072977) verde). Il 26 dicembre (giro 123), verificato l'avvio di `Daodan.exe` dallo zip Windows pubblicato, sono chiusi anche **D28.5** e il cancello di **W5**.

**Revisione del 24 dicembre.** Ogni esito di W0–W4 è stato riletto contro codice, test e misure, senza nuove corse.
La [sezione 1.5 del piano](piano.md#15-revisione-del-24-dicembre-2026) dice che cosa regge, propone la strada fino al rilascio
e aggiorna le attività dopo il prodotto minimo. Le scelte che cambiano un cancello, il perimetro o l’ordine sono
[decisioni tue](piano.md#2-decisioni-tue), da DR-D24 a DR-D30.
**DR-D24–DR-D30 sono tutte decise il 24 dicembre:** il cancello di W3 si giudica su esiti, cause classificate e conservazione, e D07.9 è nel prodotto minimo ed è la prima attività libera di partire (DR-D24); D28.3 parte dopo D07.9 e prima della corsa di candidatura, senza aspettare il cancello di W3 (DR-D29); una sola corsa di candidatura D28.6 misura la candidata sui riferimenti di oggi e ripete l’isolamento sul gateway trasparente, congelando `develop` alle sole correzioni chieste dalla corsa (DR-D25, DR-D28); le funzioni del 23–24 dicembre restano nella release dichiarate senza misura con la prova D16.4 sui canali protetti (DR-D27); la release dichiara numero assoluto e limite per promessa con la promessa 4 come prova guidata (DR-D26); il driver automatico della finestra Windows torna nel flusso di release (DR-D30).
Delle quattro attività nate dalla revisione, D07.9, D16.4 e D28.6 sono accettate nel prodotto minimo; D20.4 (rifare le due mappe con una regola scritta prima) è accettata in W7 dal 25 dicembre.
Il registro porta le nuove attività dal giro 113, le risposte al giro 117 e le chiusure di D07.9, D16.4 e D28.3 al giro 118.
Lo stesso giorno una [review di W10](fonti/review-w10-2026-12-24.md) ha letto le otto schede del metagrafo e della mappa del flusso.
Ha corretto le frasi inesatte nell'introduzione della wave e nelle schede di D29.1 e D29.3 e aggiunto cinque criteri a D31.1 e D29.1 (giro 116).
Il 25 dicembre hai deciso le sette scelte della wave, scritte nel [blocco di W10](piano.md#w10--metagrafo-e-mappa-del-flusso) (giro 120): la mappa del flusso si guarda soltanto, con la foto di ogni schermata, e D29.4 è parcheggiata.

Dopo [D03.2a](../../../benchmarks/stack-coverage/modules.md) nella PR #139,
[D03.2b](../../../benchmarks/stack-coverage/ownership.md) confronta quattro modelli Kiri e corregge due difetti nella [PR #145](https://github.com/acaprino/daodan/pull/145).
[D03.2c](../../../benchmarks/stack-coverage/registries.md) include i registri delle immagini nei servizi di preparazione. Sette controlli su sette in cinque progetti.
[D03.2d](../../../benchmarks/stack-coverage/build-tools.md) nella [PR #148](https://github.com/acaprino/daodan/pull/148)
riconosce 13 dichiarazioni su 13 e supera i 10 controlli negativi su 12 progetti.
Il [primo lotto di D03.2f](../../../benchmarks/stack-coverage/recurring-1.md) nella [PR #149](https://github.com/acaprino/daodan/pull/149)
porta da 2 a 16 su 16 le dichiarazioni riconosciute in nove progetti. Tutti e dieci i controlli negativi restano corretti.
Il [secondo lotto](../../../benchmarks/stack-coverage/recurring-2.md) nella [PR #152](https://github.com/acaprino/daodan/pull/152)
recupera sette file CocoaPods su dieci progetti. Sugli stessi file, Stack Analyzer passa da 0 a 12 dichiarazioni
riconosciute su 12, con cinque controlli negativi corretti. Cinque attribuzioni coincidono con il modulo atteso.
Per le altre sette la scansione rapida mostra la radice e manca il sottomodulo previsto.
**[Lotti 3–8](../../../benchmarks/stack-coverage/recurring-rest.md) · [PR #153](https://github.com/acaprino/daodan/pull/153).** Tutte le 36 voci hanno un esito. Sui 38 progetti degli ultimi lotti il passo 1 recupera cinque file rilevanti e porta da zero a una le dichiarazioni riconosciute. La .26 arriva a 42 su 48. Due siti citano Jina Reader. Su altri quattro manca una seconda prova indipendente per intervenire. Tutti i 26 controlli negativi restano corretti. D03.3 corregge le dieci voci senza rilevamento. D03.2 è chiusa.

D04.2 ([#137](https://github.com/acaprino/daodan/pull/137)) è chiusa. Solo il passo 4 scrive il modello preliminare.
La [verifica della ripresa](https://github.com/acaprino/daodan/actions/runs/50865311471/job/156997800792) è verde.
D06.2 conserva nel passo 6 anche gli avvii dichiarati. Le cinque rotte del campione restano distinte.
In W6 D17.1 aspetta la tua risposta sulla prova indipendente dei difetti: la [PR #138](https://github.com/acaprino/daodan/pull/138) è unita dal 20 dicembre.
Dopo D17.1 tocca a D17.2 produrre i rapporti necessari a D17.3. D17.4 non dipende da D17.2.

**W0 e W1 · 21 dicembre 2026.** Alla sospensione iniziale di W0 è seguita la [pre-release dev-791769c](https://github.com/acaprino/daodan/actions/runs/50874371929).
[W1](https://github.com/acaprino/daodan/pull/140) è chiusa con 12 attività su 12. La scheda fissa le
[soglie](../../../benchmarks/minimum-product/README.md#decision-rule) e assegna i [rilievi](../../../benchmarks/minimum-product/findings.md) alle fasi.
[Verify su `develop`](https://github.com/acaprino/daodan/actions/runs/50785960942) chiude D09.1 con 9 verdetti corretti su 12.
D09.2 toglie i tre falsi positivi sulle fonti private.
L’inventario e la lettura corrispondono alle attese. Mancano tre eventi di Linkding.
La [scheda W1](../../../benchmarks/minimum-product/README.md) riporta le misure con Kiri su 12 progetti.
Daodan conferma 9 chiamate dirette su 10. Per le chiamate con più destinazioni possibili, 8 non mostrano
alternative e 2 richiedono revisione. Trova 5 rotte su 5 e nessuna delle 3 pagine attese.

**W2 · 21 dicembre.** La [PR #142](https://github.com/acaprino/daodan/pull/142) ha portato in `develop` le tre correzioni di D04.7 con `3c49e55cb`.
Per D04.5 il proprietario ha scelto il gestore ufficiale di ogni progetto per ricostruire i workspace in Kiri.
Per D04.6 il proprietario ha scelto di misurare GitLab CI su più progetti e segnalare le parti senza prova.
Per D01.2 la [PR #143](https://github.com/acaprino/daodan/pull/143) conserva i file utili in `vendor/` e `cache/`,
inclusi JavaScript e CSS. Nella stessa PR, D02.2 dà [72 confronti concordi su 72 e tre interruzioni sicure](https://github.com/acaprino/daodan/actions/runs/50791953549).
D01.2 e D02.2 sono chiuse dopo il merge in `develop` con `8f5a2d037`.
Per D04.8 il proprietario distingue [moduli tecnici e funzionali](../../concepts/modules.md).
La misura di W2 conta le unità tecniche. Flussi di lavoro, card e analisi semantica servono
a riconoscere le funzionalità, che possono anche coincidere con una singola unità tecnica.
Per DR-D8 la [PR #147](https://github.com/acaprino/daodan/pull/147) conserva nel grafo degli stili i collegamenti in ingresso e in uscita dalle dipendenze incluse.
Il [confronto su otto progetti](../../../benchmarks/minimum-product/README.md#dr-d8--links-through-bundled-files) misura 4.597 file consegnati al posto di 4.544.

**W2–W4 · decisione del 21 dicembre.** Sulle [stesse 20 chiamate](piano.md#confronto-delle-20-chiamate)
misuriamo separatamente copertura e attendibilità. Ogni fase richiede zero false certezze.
L’[elenco operativo di W2](piano.md#difetti-e-verifiche-di-w2) distingue le tre correzioni già motivate
dalle verifiche su CI, moduli, chiamate e ingressi.

**W2 · misura finale del 22 dicembre.** Alla revisione `a6e1af6b8` la [misura dei moduli](../../../benchmarks/module-discovery/w2/README.md#full-comparison-after-the-fixes) trova 311 unità attese su 321 e 587 legami su 763, con 44 corse complete su 45. Nessuna unità e nessun legame già corretti sono persi. Le perdite su Hono e Polar descritte qui sotto sono chiuse.

**W2 · [PR #155](https://github.com/acaprino/daodan/pull/155), 21 dicembre.** D04.8 e D06.2 completate.
La [misura dei moduli](../../../benchmarks/module-discovery/w2/README.md) trova 304 unità attese su 321 e 542 legami su 763.
Il miglioramento complessivo lascia aperta la verifica di sette perdite su Hono e Polar.
Le [tre scansioni complete](../../../benchmarks/module-discovery/w2/README.md#three-full-scans-before-the-scope-change) confermano il recupero di quattro dichiarazioni e 44 legami. Su Polar mancano ancora tre moduli presenti in W1. Il [confronto dei comandi pnpm](../../../benchmarks/module-discovery/w2/README.md#local-and-recursive-pnpm-queries) distingue il singolo progetto dal workspace dichiarato.
Il [confronto su Polar e Dagster](../../../benchmarks/module-discovery/w2/README.md#local-python-targets) ripristina entrambi i collegamenti uv selezionando fra gli omonimi il pacchetto nella cartella indicata dal gestore. Restano da verificare tre unità e i risultati sul grafo completo.
La [scansione rapida](../../../benchmarks/module-discovery/w2/README.md#fast-scans) sale da 106 a 123 moduli attesi. Conserva i 130 legami. Su 15 progetti ci sono 82 richieste di strumenti in attesa, una in più. I conteggi della scansione completa restano separati.
La [PR #158](https://github.com/acaprino/daodan/pull/158) completa D04.6. Le [matrici CI](../../../benchmarks/minimum-product/w2.md#matrix-comparison) spiegano altre 14 dichiarazioni e conservano tutte le 197 iniziali, due delle quali sono condizionali.
La [PR #159](https://github.com/acaprino/daodan/pull/159) completa D05.2. I [nuovi indici](../../../benchmarks/minimum-product/w2.md#native-indexes-after-the-edit) conservano tutte le nove destinazioni dirette dimostrate. La scelta tra implementazioni richiede ancora prove di esecuzione.

**W4 · [PR #160](https://github.com/acaprino/daodan/pull/160).** D20.1 e D20.2 completate in anticipo, perché non dipendono da W2 e W3.
Una risposta non valida del modello lascia aperta la sua domanda e la [mappa prosegue](../../adr/2026-12-21-leave-a-refused-answer-open-and-go-on-with-the-map.md).

**W4, W5 e W7 · 22 dicembre · [PR #162](https://github.com/acaprino/daodan/pull/162).** Otto attività che non aspettano W3.
D08.1 etichetta [due flussi](../../../benchmarks/minimum-product/README.md#d081--two-flows-from-the-gesture-to-the-effect) dal gesto al dato.
D08.2 tiene nel grafo le [destinazioni che una chiamata lascia aperte](../../../benchmarks/minimum-product/w4.md).
D13.1 misura la [pagina sui grafi reali](../../../benchmarks/codebase-explorer/README.md#real-graphs-on-the-page). Nessun primo grafo dei 238 riferimenti arriva al limite.
D14.1 conserva l’[identità degli oggetti](../../../benchmarks/project-history/README.md#identities-on-real-revisions) quando la loro riga si sposta.
D15.1 prepara [tre compiti](../../../benchmarks/map-tasks/README.md) per confrontare un agente con e senza mappa.
D16.2 segue i [tre formati di segreti mancati](../../../benchmarks/secret-detection/README.md#each-format-at-each-channel-21-december-2026) in ogni canale.
D19.1 e D21.1 anticipano W7 con due misure sui dati salvati. D21.1 trova che [un solo errore su 132](../../../benchmarks/stack-review/README.md#which-errors-reach-the-model) arriva al modello, quindi D21.2 va ripensata prima di partire.

**W7 · 22 dicembre.** D20.3 mette la mappa generata [contro due riferimenti](../../../benchmarks/blind-discovery/README.md#two-references-on-one-day).
Trova 11 nodi su 47 su Bank of Anthos e nessuno su 55 su Linkding. Nessun flusso su 26 in entrambi. Ora Daodan chiede le parti del sistema anche quando nessun flusso è provato.
Dei [quattro problemi](../../../benchmarks/blind-discovery/README.md#what-the-two-runs-lost), resta da misurare come chiedere i flussi tra le parti del sistema.

**W7 · 23 dicembre · giri 109–110.** Il [resoconto di Linkding](../../../benchmarks/blind-discovery/README.md#linkding-evidence-available-to-the-model)
riporta 13 funzioni di ingresso su 28 con un percorso verso una scrittura. Il passo 8 ora invia al modello
il riepilogo del progetto per i collegamenti e lo aggiorna per la mappa. Passano i controlli sulle
scritture SQL, sui file e sull’attribuzione del backup. Restano da misurare i flussi
verificati sulle due mappe. I risultati storici di D20.3 e il pilota W3 restano invariati.

**W3 · 23 dicembre · 13 attività su 13, cancello aperto.** Nel [pilota dopo la revisione del catalogo](../../../benchmarks/minimum-product/pilot.md#pilot-after-the-catalogue-review)
passano quattro obiettivi di test su 15, due in più grazie al terminale di Alacritty e al browser di Paperless.
Si osservano ancora quattro avvii su sei. Solo Paperless UI risponde con stato `ready` (HTTP 200).
Healthchecks risponde HTTP 400 e perde lo stato `ready` perché la suite Django non parte.
Nessuno dei cinque progetti raggiunge tutti i suoi obiettivi.
La [prova attiva separata](../../../benchmarks/minimum-product/pilot.md#active-desktop-recheck) registra un’interazione su NormCap.
Nel [confronto assistito](../../../benchmarks/minimum-product/pilot.md#one-assisted-comparison) Janura risponde a 12 richieste su 23.
Le due correzioni eseguite su LLDAP lasciano fermo il server.
La [verifica dei riferimenti](../../../benchmarks/module-runtime/README.md#resolving-pilot-labels-after-a-catalogue-review)
dopo la PR #199 ritrova tutti i 101 comandi del pilota, inclusi i 39 spostati in Paperless.
Il [controllo sulle immagini](../../../benchmarks/minimum-product/pilot.md#when-a-service-starts-from-an-image)
distingue l’avvio di Healthchecks dalla preparazione della suite. Fuori dal pilota, il
[lettore di Compose](../../../benchmarks/tool-coverage/task-runners-and-containers.md#compose-build-arguments)
recupera gli argomenti di build di Full Stack FastAPI e Pocket ID. I conteggi degli avvii restano invariati.
Su [Flower](../../../benchmarks/minimum-product/pilot.md#a-ready-service-with-no-suite-in-the-plan)
l’immagine risponde HTTP 200. Nel piano manca la suite dichiarata in CI e in tox.

**W3 · 24 dicembre · pilota ripetuto, cancello ancora aperto.** Nella [nuova corsa](../../../benchmarks/minimum-product/pilot.md#pilot-on-24-december-2026)
passano tre obiettivi di test su 15, uno in meno, e resta un avvio verificato su sei.
Il server di LLDAP parte con il sottocomando del suo servizio systemd e si ferma perché manca il segreto JWT.
La build della sua immagine supera i download con `wget` e si ferma dopo, dal codice di uscita alle chiavi di `gpg`.
Per due modifiche precedenti la suite del terminale di Alacritty esce dal piano e quella del backend di Paperless non parte.
Il registratore dei test ignorava la versione di Python che Paperless dichiara e prendeva la 3.15.3. Ora la rispetta, ma manca una nuova misura.

D10.2 è completata con le [prove su Windows](../../../benchmarks/minimum-product/isolation.md#d102-results-on-windows).
D07.4 si chiude con un [avvio recuperato ma non verificato](../../../benchmarks/minimum-product/pilot.md#the-recovered-start), l’interfaccia di Paperless, per decisione del proprietario. Il [confronto delle quattro prove](../../../benchmarks/minimum-product/pilot.md#d074--independent-comparison-of-the-saved-starts)
conserva le suite e i moduli pronti. Il 22 dicembre Paperless rispondeva con HTTP 200 su Modal e WSL 2,
ma falliva il test del browser. Rispondevano due avvii su sei. Solo Healthchecks aveva sia risposta sia stato `ready`.
La [ripetizione serale](../../../benchmarks/minimum-product/pilot.md#evening-control-on-22-december-2026)
conferma gli stessi risultati. Le due esecuzioni dei 1.785 test di Angular valgono una suite.
Con la [selezione esplicita di Cargo](../../../benchmarks/module-runtime/README.md#checking-an-explicit-suite-selection)
si possono eseguire le due varianti di Alacritty nella cartella del modulo. Entrambe superano 82 test.
La misura delle scelte automatiche rimane separata.
Anche i [controlli prima dell’avvio](../../../tests/test_findings_selection.py) rispettano gli argomenti scelti
quando più varianti condividono la stessa riga della CI.
Nelle [prove con selezione da riga di comando](../../../benchmarks/module-runtime/README.md#one-approved-test-before-one-start)
la verifica mantiene anche l’origine del comando. CTk supera 24 test. A NormCap ne fallisce uno su 341 eseguiti.
Nella [prova con build, test e avvio](../../../benchmarks/module-runtime/README.md#a-selected-build-test-and-start-in-one-visit)
riescono tutte e tre le build. Solo Healthchecks supera anche la suite e risponde. La pagina restituisce HTTP 400.
La [verifica dei test Python](../../../benchmarks/module-runtime/README.md#distinguishing-setup-errors-from-tests-that-ran)
distingue tre arresti in preparazione dai test falliti. Con scelta esplicita, Healthchecks conclude 1.786 test.
Daodan offre le [impostazioni di due job della CI](../../../benchmarks/module-runtime/README.md#choosing-an-unbound-jobs-settings)
solo su scelta esplicita. Wger conclude 2.512 test, 36 dei quali saltati. Bakerydemo si ferma al ripristino.
Nella [preparazione della CI](../../../benchmarks/module-runtime/README.md#the-ci-shell-in-the-module-environment)
QBit e ConvertX trovano la propria versione di Bun. Quattro errori risolti. Con Mealie restano verdi 1.696 test.
Nella [visita con build e test di QBit](../../../benchmarks/module-runtime/README.md#recovering-a-live-benchmark)
passano 360 test. Il server risponde con HTTP 404. Resta da verificare la pagina.
Nella [prova separata sul backend](../../../benchmarks/module-runtime/README.md#two-optional-python-dependencies-in-kiri)
Paperless risponde con HTTP 302 dopo la scelta del gruppo `webserver` e di una chiave temporanea.
Il processo di importazione non parte. Il [ripristino di uv](../../../benchmarks/module-runtime/README.md#checking-a-lock-with-an-inherited-frozen-setting)
ora controlla il file di blocco anche quando l’applicazione imposta `UV_FROZEN`.
Il conflitto è risolto su Mealie e nella prova controllata su Paperless.
Nella [prova sui servizi](../../../benchmarks/module-runtime/README.md#visiting-a-service-during-a-selected-launch)
la copia di Mealie per i test occupa la porta 9000 prima che parta quella scelta.
Su Paperless il server per il browser risponde con `uv` diretto, mentre passando da npm manca `uv`.
Preparando anche Python, la [suite del browser](../../../benchmarks/module-runtime/README.md#running-the-selected-playwright-command-in-kiri)
supera 31 test senza registrazione. Il registratore fa fallire una funzione inviata alla pagina.
Due prototipi recuperano il caso. Resta da separare il loro costo dall’effetto sulle interazioni.
Con il [registratore configurato solo da Cargo](../../../benchmarks/module-runtime/README.md#what-recording-changes-in-cargo-tests)
Bottom passa da 2 a 68 test superati su 68 e assert_cmd da 5 a 6 su 6. LLDAP risponde con HTTP 200
in una prova separata con valori temporanei. Due test del server scadono ancora sotto registrazione.
Nella [prova desktop separata](../../../benchmarks/minimum-product/pilot.md#supplementary-desktop-check) NormCap registra una pressione con chiamate collegate.
Alacritty supera 267 test e apre la finestra, ma manca la prova di interazione.
Il [controllo su altre finestre](../../../benchmarks/minimum-product/pilot.md#reading-and-using-a-desktop-window-on-23-december-2026)
distingue una lettura vuota da una visita interrotta dopo alcune azioni. Nessun nuovo avvio verificato nel pilota.
Paperless e Healthchecks partono anche nel [`Daodan.exe` su Windows](../../../benchmarks/minimum-product/pilot.md#two-of-the-projects-in-daodanexe-on-windows).
Il [controllo di uscita di W3](../../../benchmarks/minimum-product/w3.md#exit-check-on-23-december-2026)
rimane aperto. A ogni progetto del pilota manca almeno un obiettivo. Passano i 52 test di W3
con 64 casi eseguiti, incluso il nuovo controllo su uv. Sulle [20 chiamate](../../../benchmarks/minimum-product/pilot.md#recorded-calls-on-23-december-2026)
rimangono 29 destinazioni documentate su 30. In Ardalis un avviso di sicurezza ferma una suite
anche sulla revisione precedente. D28.3 attende il superamento di W3 anche dopo la chiusura anticipata di W4.
La [prova a tempo ridotto](../../../benchmarks/module-runtime/README.md#outcomes-with-the-shorter-timer)
conserva le due chiamate di chi. Nessuna delle quattro cercate su Atuin e GeoLibre.
Nel [controllo per singola suite](../../../benchmarks/module-runtime/README.md#recorded-calls-from-individual-suites)
chi mantiene entrambe le destinazioni. I test della riga di comando di Atuin raggiungono
`save_raw` nel modulo client. La suite del client, presa da sola, scade.
Il [fix JavaScript](../../../benchmarks/module-runtime/README.md#standalone-javascript-suites) ha fatto partire i test
di altri tre progetti con il loro gestore. Restano fuori dai cinque del pilota.

**W4 · 22 dicembre · 7 attività su 7.** D11.3 e D08.3 completano le [prove guidate](../../../benchmarks/minimum-product/web-flows.md).
In entrambi i controlli la schermata conferma l’operazione anche quando manca il dato atteso.
Il [confronto W2–W4](../../../benchmarks/minimum-product/w4-calls.md) conta 14 siti con prova su 20, sei aperti e zero false certezze.
La [ripetizione su Kiri](../../../benchmarks/minimum-product/web-flows.md#repeat-after-the-example-refresh) conferma entrambi i flussi e i controlli negativi.

**W5 · 22 dicembre · [PR #167](https://github.com/acaprino/daodan/pull/167).** D09.2 e D13.2 completate.
D09.2 prende la [fonte di ogni pacchetto](../../architecture/services/security.md#packages-from-another-source) dal file che lo sceglie o dal suo lockfile.
D13.2 disegna [una parte dei grafi oltre il limite](../../../benchmarks/codebase-explorer/README.md#part-of-a-graph-past-the-limit), anche nel browser.

D16.3 ripete la [misura sugli 80 progetti](../../../benchmarks/secret-detection/README.md#d163--detection-after-the-key-store-change-22-december-2026). I tre archivi PKCS#12 portano le credenziali rilevate da 36 a 39 gruppi su 40. Nessun falso positivo sui 159 valori innocui.

**W7 · D19.2 anticipata il 22 dicembre.** Nella [prova con Janura](../../../benchmarks/minimum-product/pilot.md#d192--what-janura-added)
nessun obiettivo guadagnato o perso. Tre piani incompleti su cinque hanno lasciato in uso i comandi della base.
Dieci richieste di pianificazione su 13 sono rimaste senza risposta. Nel [confronto separato su cinque moduli](../../../benchmarks/module-runtime/README.md#live-results-on-22-december-2026)
il limite doppio ha dato 13 comandi verificati sui file. Un timeout e l’assenza di comandi nel gruppo di controllo
impediscono di promuoverlo.

**23 dicembre.** Con [l’ordine invertito](../../../benchmarks/module-runtime/README.md#reversing-the-order-on-2223-december-2026)
il limite doppio restituisce otto comandi. Cinque erano già selezionati, due erano alternative note
e uno aggiunge una variante di avvio di NormCap. Nessun nuovo avvio verificato. Nel controllo
su Koa si perde una suite. Il limite resta a 16.384 token.

**W7 · D19.3 conclusa il 23 dicembre.** Nelle [tre ripetizioni](../../../benchmarks/minimum-product/pilot.md#d193-on-23-december-2026)
nessun progetto perde o guadagna obiettivi verificati. In 10 visite su 15 Daodan torna
al piano di base. Le altre cinque hanno prove parziali. Janura resta su richiesta.
La prova estesa attende risposte complete e confrontabili.
Nei dati salvati, 23 risposte hanno esaurito lo spazio prima di iniziare a scrivere
e cinque durante la scrittura. Nel [controllo dopo la PR #194](../../../benchmarks/module-runtime/README.md#result-of-the-two-correction-checks)
Janura risponde a nove richieste iniziali su undici. Su LLDAP le due richieste di correzione
esauriscono lo spazio prima della risposta. Nessuna nuova esecuzione da confrontare.

Il piano parte da `4bb14d02`. Le prime 60 attività portano al prodotto minimo sulle tecnologie già supportate
(W0–W5), le altre 50 vengono dopo (W6–W11).

| File | Che cosa contiene |
| --- | --- |
| [piano.md](piano.md) | Sequenza da 1 a 110, wave con il loro cancello, attività per area, una scheda per attività con contesto, dipendenze, prompt e criteri, le decisioni aperte del proprietario |
| [ciclo/registro.json](ciclo/registro.json) | Stato corrente, dipendenze, criteri, prove, decisioni e storia dei giri |
| [ethel/](ethel/) | Archivio del carico iniziale delle 140 voci. Il ciclo ordinario lascia Ethel disattivato |
| [fonti/rapporto-deep-review-daodan.md](fonti/rapporto-deep-review-daodan.md) | Rapporto della deep review del 13 dicembre: rilievi F1–F18, interventi I0–I12 e decisioni D1–D23, che il piano cita come DR-D |
| [fonti/review-w10-2026-12-24.md](fonti/review-w10-2026-12-24.md) | Review di W10 del 24 dicembre: 35 voci da C1 a C35 sulle otto schede del metagrafo e della mappa del flusso, con l’esito della verifica dei fatti |
| [ciclo/README.md](ciclo/README.md) | Il ciclo di lavoro a più agenti che esegue il piano: registro delle attività, script del giro, un contratto per ruolo, come si lancia |

## Che cosa non è qui

- L’audit statico di D03.1, la matrice e lo script per rigenerarla sono in [benchmarks/stack-coverage](../../../benchmarks/stack-coverage/).
- Il foglio `Daodan-Jira.xlsx`. Ogni scheda del piano riporta in fondo la sua scheda originale.

## Limiti

- Resta al proprietario l'ordine delle wave; tutte e 30 le decisioni (DR-D1–DR-D30) sono decise al 25 dicembre 2026 (quattordici prese su sua delega il 21–22 dicembre, sette il 24 dicembre e le ultime quattro il 25 dicembre).
- Le 23 attività aggiunte il 20 dicembre (sicurezza, esploratori UI e intake degli strumenti, metagrafo e mappa del
  flusso, guida finale, analisi white-hat) hanno lavoro e criteri proposti, senza una specifica. D04.7 e D04.8 sono proposte nate dalla misura del
  passo 4 in `benchmarks/module-discovery/`.
- Le durate delle wave sono stime.
- La chiusura di W1 è registrata con `registro.py applica`. L’orchestrazione a più agenti è stata provata solo
  con agenti finti e con un giro a secco.
