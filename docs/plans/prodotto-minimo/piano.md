# Daodan: piano completo verso il prodotto minimo

Versione del 20 dicembre 2026. Base: ramo `develop` di `acaprino/daodan` al commit `4bb14d02`.

**Da dove partire.** Consulta il [registro di avanzamento](ciclo/registro.json), i [difetti e le verifiche di W2](#difetti-e-verifiche-di-w2) e il [confronto delle 20 chiamate](#confronto-delle-20-chiamate). La [verifica D03.2b](../../../benchmarks/stack-coverage/ownership.md) distingue i moduli osservati in Kiri dalle attribuzioni della scansione rapida. La sezione 3 riporta la sequenza delle attività principali.

**Modal non si usa più dal 26 dicembre 2026.** Dove una scheda o un prompt chiede una corsa a pagamento su Modal, vale una [prova vera su GitHub Actions](../../development.md#real-proofs), sempre e solo su tua richiesta. Gli script che esistono solo per Modal aspettano la loro [conversione](../../backlog.md#8-prove-che-aspettano-la-conversione-da-modal).

**Avanzamento al 26 dicembre 2026.** Il [registro](ciclo/registro.json) conta tutte e 63 le attività principali del prodotto minimo completate (60 su 60 originali più D07.9, D16.4 e [D28.6](../../../benchmarks/minimum-product/README.md#d286--single-candidate-measurement-at-fa44b825f-24-december-2026)): **anche D28.5 e il cancello di W5 sono chiusi** con la pubblicazione di [v0.1.0](https://github.com/acaprino/daodan/releases/tag/v0.1.0) su `main` (`a66b122b1`, [corsa di release `51794072977`](https://github.com/acaprino/daodan/actions/runs/51794072977) verde) il 25 dicembre e l'avvio verificato dello zip Windows pubblicato il 26 dicembre (giro 123). [W0](../../../benchmarks/minimum-product/w0.md), W1, [W2](../../../benchmarks/minimum-product/w2.md), [W3](../../../benchmarks/minimum-product/w3.md) e [W4](../../../benchmarks/minimum-product/w4.md) sono tutti **passati** al giro 121 (`b01b7dc80`): le PR #236 e #237 e i rilanci mirati `DR-D28` del 25 dicembre hanno chiuso tutti e sette i rilievi `R-0017`–`R-0023` (`actual` `3/3` `18/18` unità `31/31` archi, `javapoet` e `klaxon` statici `fresh` e dinamici `confirmed` con `9/10` dirette, `8/20` osservate, `13/20` unione W4 e `0/20` false certezze, `lldap` `ran` in `1.939,8 s` con Callgrind `170/5`, `paperless-ngx` `ran` su Python `3.14.6` con `3.996` pytest passati, `503/503` suite non-Kiri, `6/6` `DOTENV` e `46/46` `MODULE_RUNTIME`). La [revisione del 24 dicembre](#15-revisione-del-24-dicembre-2026) descrive i criteri di chiusura di D28.5.

**Riepilogo storico del 21 dicembre 2026.** W0 era in attesa della pre-release, poi pubblicata lo stesso giorno. [W1](https://github.com/acaprino/daodan/pull/140) è chiusa con 12 attività su 12 dopo [Verify su `develop`](https://github.com/acaprino/daodan/actions/runs/50785960942). La [scheda](../../../benchmarks/minimum-product/README.md#decision-rule) fissa le soglie per le prossime fasi. W2 ha completato 8 attività principali su 12. La [PR #155](https://github.com/acaprino/daodan/pull/155) documenta i [risultati sui moduli](../../../benchmarks/module-discovery/w2/README.md) e le [prove sui passi 4–6](../../../benchmarks/minimum-product/w2.md). La [PR #158](https://github.com/acaprino/daodan/pull/158) completa D04.6. La [PR #159](https://github.com/acaprino/daodan/pull/159) completa D05.2. Restano quattro verifiche sui moduli. Le correzioni di D04.7 sono nella [PR #142](https://github.com/acaprino/daodan/pull/142). D04.8 applica la definizione di modulo del proprietario. In W6 resta da verificare la prova indipendente dei due casi di D17.1. D17.2 deve poi produrre e verificare i rapporti prima che partano D17.3 e D17.4.

**Che cosa contiene.** Su 110 attività in dodici wave, 60 portano al prodotto minimo (W0–W5) e 50 vengono dopo (W6–W11). Ci sono 61 prompt pronti da incollare e 23 decisioni tue della deep review, di cui quattro ancora aperte. La [revisione del 24 dicembre](#15-revisione-del-24-dicembre-2026) ne aggiunge sette, da DR-D24 a DR-D30, tutte decise il 24 dicembre, e quattro attività nuove con il numero a lettera (41a, 50a, 59a e 69a): D07.9 (41a), D16.4 (50a) e D28.6 (59a) sono nel prodotto minimo e D20.4 (69a) è accettata in W7 dal 25 dicembre. Le attività sono 114, di cui 63 del prodotto minimo; D29.4, in W10, è parcheggiata. La numerazione da 1 a 110 non cambia. D28.3 parte dopo D07.9, senza aspettare il cancello di W3 (DR-D29).

**Fonti.** Il foglio `Daodan-Jira.xlsx` (72 attività, 27 etichette, 65 legami), il rapporto della deep review del 13 dicembre, la [matrice di D03.1](../../../benchmarks/stack-coverage/matrix.json), il repository e il [piano a wave originale](https://claude.ai/artifact/F69TmSJyEkSNrt53bAcnk1). I riferimenti ai passi in Ethel descrivono il [carico iniziale](ethel/LEGGIMI.md). Oggi i criteri e le prove si aggiornano nel registro.

## Indice

1. Il piano in breve: perimetro, promesse, wave e cancelli
2. Decisioni tue
3. Sequenza unica, da 1 a 110
4. Etichette: modulo, wave, funzione e le altre
5. Attività per area
6. W0 · Si pubblica
7. W1 · Metro e misura di base
8. W2 · Struttura corretta
9. W3 · Esecuzione affidabile
10. W4 · Dal gesto all'effetto
11. W5 · Sicuro da consegnare
12. Roadmap dopo il prodotto minimo: W6–W11
13. Che cosa cambia rispetto al foglio Jira
14. Che cosa ho verificato e che cosa no

## 1. Il piano in breve

Il prodotto minimo si raggiunge in sei wave, da W0 a W5, con 60 attività: ogni wave si chiude con un cancello misurabile e lascia un prodotto pubblicabile. Il piano unisce il backlog Jira del 20 dicembre e gli interventi della deep review del 13 dicembre, che il 20 dicembre contavano 92 marcatori `xfail` in 12 dei 13 file `tests/test_findings_*.py`. Il 24 dicembre ne restano tre, uno di F10 e due attribuiti a F10, in `tests/test_findings_model_tasks.py`.

### 1.1 Perimetro del prodotto minimo

Il prodotto minimo copre solo ciò che Daodan esegue già oggi, secondo `docs/technology-support.md`, e lo rende completo e corretto. Nessuna tecnologia nuova entra prima della fine di W5.

| Cosa | Dentro | Fuori, rinviato |
| --- | --- | --- |
| Linguaggi | Python, JavaScript, TypeScript, Rust, C#, Java, Kotlin, Go, C, C++ | F#, Visual Basic, Scala, Clojure, Zig oltre la build; SQL e PL/SQL oltre la lettura |
| Interfacce | Web con Chromium, Electron, Tauri su Linux, desktop Linux con Tk, ttk, Qt 6, GTK 3 e 4 | Android, Windows nativo, iOS, macOS, terminale; Kivy, Dear PyGui e PyQt5 restano «finestra aperta senza controlli» |
| Avvisi sulle dipendenze | npm, PyPI, crates.io | Maven, NuGet, Go e gli altri ecosistemi |
| Funzioni | Pipeline in nove passi, Kiri, App e mappa, file `.daodan`, CLI e MCP, mascheramento dei segreti, mappa del sistema a fine analisi | Piano di avvio dal modello, revisione dello stack dal modello, navigazione UI guidata dal modello, ZAP, accessi, guida e Mxplain |
| Senior Review | Resta nel pacchetto com’è oggi | La misura di efficacia è la prima wave dopo il prodotto minimo |

**Android non è nel perimetro dell’esecuzione.** Oggi Daodan riconosce e indicizza i progetti Android ma non avvia un emulatore: l’esecuzione è allo 0%. Vale il criterio «le tecnologie che abbiamo in essere», quindi nel prodotto minimo Android ha la sola lettura statica. La sezione «[Android](#android)» dopo il prodotto minimo dice perché l’esecuzione resta in W9 e quale misura la sblocca. Le app Python con interfaccia grafica sono dentro, con Tk, Qt 6 e GTK.

**Revisione del 24 dicembre.** Su `develop` ci sono dal 23 e 24 dicembre funzioni che questa tabella mette fuori o non nomina: il piano dei comandi e la revisione dello stack dal modello con un profilo configurato, la conversazione che chiede variabili e accessi, la copia protetta. Con DR-D27 (decisa il 24 dicembre) restano nella release dichiarate senza misura ([elenco](#su-develop-fuori-dalla-scheda)), più la prova D16.4 sui canali protetti dei valori privati.

### 1.2 Quando il prodotto minimo è fatto

Il prodotto minimo è fatto quando cinque promesse sono verificate sullo stesso insieme fisso di progetti. Le soglie numeriche si scrivono in W1, dopo la misura di base e prima di ogni correzione, come chiede la regola del repository sulle regole di decisione.

1. **Si installa.** Una release pubblicata porta wheel e zip Windows della stessa versione, e il test di release passa.
2. **Capisce la struttura.** Moduli, dipendenze, stack, chiamate e punti di ingresso superano le soglie contro i riferimenti di `examples/`.
3. **Esegue in sicurezza.** Build, test e avvio girano in Kiri sui progetti del pilota. Ogni avvio mancato ha una causa. Nessun codice del progetto gira sull’host.
4. **Mostra un flusso vero.** Due flussi reali sono provati dal gesto dell’utente all’effetto sui dati, nella stessa esecuzione.
5. **Non afferma ciò che non sa.** Ogni lacuna ha una causa, nessun segreto esce in chiaro, App, CLI e MCP danno lo stesso esito, e i rilievi della deep review nel perimetro hanno il test verde senza `xfail`.

**Revisione del 24 dicembre.** Con DR-D26 (decisa il 24 dicembre), [Come la release dichiara le promesse](#come-la-release-dichiara-le-promesse) fissa numero assoluto e limite di ognuna. La promessa 4 resta una e si dichiara come prova guidata, non dall’analisi ordinaria; le lacune si contano sui record della corsa di candidatura.

### 1.3 Le wave e i loro cancelli

Ordine: W0 e W1 possono correre insieme; poi W2, W3, W4 e W5, una dopo l'altra; dopo il prodotto minimo W6, W7, W8, W9, W10 e W11, descritte nella sezione 12.

Ogni wave parte solo quando il cancello della precedente è passato, tranne W0 e W1, che possono correre insieme. Le durate sono una mia stima con più sessioni in parallelo, non una misura: il totale è di sei o sette settimane.

| Wave | Aree toccate | Cancello di uscita | Corsa a pagamento |
| --- | --- | --- | --- |
| W0 | Pubblicazione, App | Release su GitHub con wheel e zip della stessa versione; test di release verde | Nessuna |
| W1 | Tutte, sola misura | Scheda del prodotto minimo con regole di decisione; misura di base dei passi 1–6, del passo 9 e dei segreti; rilievi aperti assegnati a una wave. Nessuna modifica al prodotto | Una, per i passi che chiedono Kiri |
| W2 | Inventario, lettura, stack, moduli, chiamate, ingressi | Soglie dei passi 1–6 rispettate, nessuna regressione, test F3 e F7 e nuovi test F12 e F13 verdi senza `xfail`. Sulle 20 chiamate, zero false certezze statiche | Una |
| W3 | Kiri, isolamento, web, desktop Linux | Ogni obiettivo di D07.1 con esito, causa e classe sul profilo automatico; nessuna regressione, nessun difetto comune a più progetti, nessun obiettivo perso senza una decisione scritta (DR-D24); test F2, F4, F5, F6, F11 e nuovo test F15 verdi senza `xfail`. Sulle stesse 20 chiamate, zero osservazioni dichiarate senza traccia | Due, base e ripetizione |
| W4 | Grafo e flussi, web, mappa finale | Due flussi provati con controllo negativo, mappa finale conforme e test F8 e F9 verdi. Sulle stesse 20 chiamate, zero false certezze nel grafo finale | Una |
| W5 | Avvisi, segreti, cronologia, CLI e MCP, App, qualità | Scheda tutta verde; App, CLI e MCP concordi; nessun segreto di prova in chiaro; release del prodotto minimo | Una |

**Revisione del 24 dicembre.** L’ordine seguito davvero e il ritmo misurato sono in [Ordine e ritmo misurati](#ordine-e-ritmo-misurati). Il cancello di W3 è quello deciso il 24 dicembre con DR-D24: il testo intero è nella [sezione di W3](#9-w3--esecuzione-affidabile). Con DR-D25 (decisa il 24 dicembre) W5 esegue la corsa unica di candidatura D28.6 su un commit fermo con Verify verde per giudicare W3 e riconfermare W2 e W4.

#### Scoperta dei comandi e verifica degli esiti

**Decisione del 22 dicembre 2026.** [Strumenti e IA lavorano insieme](../../product-brief.md#strumenti-e-ia-lavorano-insieme).
È normale trovare meno comandi di build, test e avvio senza IA. La parità dei conteggi non è un obiettivo.

- **W3 · D07.3 e D07.4.** Ripeti il profilo `base-1` senza modello per isolare le regressioni.
  Se manca un comando dichiarato da una [fonte supportata](../../adr/2026-12-18-take-programmatic-commands-from-four-sources.md),
  verifica il lettore. Se occorre interpretare il README per scegliere gli argomenti, conserva il caso per il modello.
  Se il comando è corretto e si ferma, individua la causa nella preparazione o nell’esecuzione.
- **W7 · D19.2.** Mantieni fissi i progetti, le revisioni e gli [obiettivi del pilota](../../../benchmarks/module-runtime/README.md#d071--base-pilot-targets-before-execution).
  Misura cosa aggiungono prima le proposte del modello e poi le correzioni basate sui risultati di Kiri.
  Riporta separatamente obiettivi recuperati e persi, prove incomplete, minuti Kiri e caratteri inviati.
  Un recupero con IA lascia visibile l’eventuale regressione nella base.

Ogni obiettivo conta una volta per variante e ripetizione, anche quando più comandi lo raggiungono.
Una proposta [richiede una scelta esplicita](../../adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
per essere eseguita. Per attribuire un successo serve la prova prevista da D07.1.

#### Confronto delle 20 chiamate

**Decisione del 21 dicembre 2026.** In W2, W3 e W4 la soglia è **zero false certezze per fase**.
Misuriamo separatamente quanto sappiamo e quanto è attendibile quello che dichiariamo. Le [20 chiamate](../../../benchmarks/minimum-product/calls.tsv)
sono le dieci dirette e le dieci con più destinazioni possibili di D05.1, alle [revisioni fissate](../../../benchmarks/minimum-product/cases.tsv).
I dieci controlli con documento assente e gli undici ingressi di D06.1 hanno conteggi propri.

| Fase | Domanda per ciascuna chiamata | Prova da conservare |
| --- | --- | --- |
| W2 · D05.2 | A quale dichiarazione arriva la chiamata e quali implementazioni sono possibili? | Destinazione dimostrata, candidati o lacuna motivata. Distinguere la dichiarazione di un’interfaccia dall’implementazione eseguita |
| W3 · D07.3 e D07.4 | Quale implementazione è stata effettivamente chiamata in questa prova? | Scenario, identificativo della corsa e traccia del passaggio. Distinguere sito non raggiunto, osservatore indisponibile e prova non eseguita |
| W4 · D08.2 e D08.3 | Che cosa conserva il grafo delle due prove precedenti? | Fonte e stato di ogni collegamento, alternative ancora aperte ed eventuali divergenze. Un’esecuzione prova una possibilità e lascia aperte le altre |

Conta una falsa certezza per ogni sito in cui almeno un collegamento dichiarato certo è errato o privo della prova richiesta. Per esempio, un metodo dell’interfaccia può essere la dichiarazione corretta. Indicarlo come l’unica implementazione eseguita senza una traccia è una falsa certezza.

Pubblica **20 righe per fase** e il numero di siti coperti su 20, separando i due gruppi da 10. Conta una sola volta un sito con più tracce. Riporta anche le lacune e quanti siti rimasti aperti in W2 hanno ricevuto una prova in W3. Una prova mancante resta aperta. Un rapporto vuoto o senza evidenze verificabili non supera il cancello. Restano validi gli obiettivi di copertura, i controlli negativi e il divieto di regressioni. La [scheda di misura](../../../benchmarks/minimum-product/README.md#same-20-calls-across-w2-w4) definisce i conteggi.

Il pilota di avvio W3 conserva i suoi cinque progetti. I due flussi W4 restano Robot Shop e Linkding. Per il confronto usa le tracce pertinenti e pianifica esplicitamente le prove mancanti sul campione. Ogni esecuzione a pagamento parte solo su richiesta del proprietario.

### 1.4 Come si usano i prompt

Ogni attività nelle schede delle wave ha un prompt da incollare in una sessione nuova di un agente di codice, una attività per sessione. Il prompt dice l’obiettivo e la prova di completamento e lascia la strada all’agente.

- **Le regole del repository prevalgono.** Ogni prompt rimanda ad `AGENTS.md` e `CLAUDE.md`: niente build o test in locale, codice dei progetti solo in Kiri, strumenti ufficiali prima di regole scritte a mano, nessun caso singolo che diventa codice.
- **Le corse a pagamento restano tue.** Un agente prepara il comando `modal run` e si ferma. Ogni wave ha una sola corsa di cancello, che parte quando la chiedi.
- **Le attività di misura non toccano il prodotto.** In W1 si costruiscono casi e confronti; le correzioni iniziano in W2.
- **Un’attività parte solo se quelle da cui dipende sono chiuse.** Dentro una wave, le attività senza dipendenze reciproche vanno in parallelo.
- **Il rapporto della deep review** sta accanto a questo file, in [`fonti/rapporto-deep-review-daodan.md`](fonti/rapporto-deep-review-daodan.md). Un agente che parte da una base senza questa cartella lo riceve come allegato; i test `tests/test_findings_*.py` nominano già ogni rilievo nel motivo dell’`xfail`.

Ogni prompt ha la stessa forma: una prima riga con repository, attività, wave e regole; poi `Obiettivo`, `Contesto`, `Lavoro`, `Fuori perimetro`, `Fatto quando` e `Chiudi con`. Fa eccezione D03.2a, che è il tuo prompt con cinque aggiunte.

### 1.5 Revisione del 24 dicembre 2026

La revisione rilegge gli esiti di W0–W4 su `develop` al commit `9f2a6f36`, contro il codice, i test e i file dei risultati.
Non ha eseguito test, build o corse: ogni numero viene da un file già nel repository.
Ogni esito è stato letto da un lettore e ogni proposta è passata da un secondo lettore incaricato di smentirla: 54 proposte su 55 sono state corrette prima di entrare qui.

**Che cosa cambia e che cosa no.** I fatti sono corretti nel piano e nel registro. Tutte e sette le decisioni da DR-D24 a DR-D30 della [sezione 2](#2-decisioni-tue) sono decise il 24 dicembre: il cancello di W3 si giudica su esiti, cause classificate e conservazione e D07.9 è nel prodotto minimo (DR-D24); D28.3 parte dopo D07.9 e prima della corsa di candidatura (DR-D29); una sola corsa di candidatura D28.6 misura la candidata sui riferimenti di oggi e congela `develop` alle sole correzioni chieste dalla corsa (DR-D25, DR-D28); le funzioni del 23–24 dicembre restano dichiarate senza misura con D16.4 nel prodotto minimo (DR-D27); la release dichiara numero assoluto e limite con la promessa 4 come prova guidata (DR-D26); il driver automatico della finestra Windows torna nel flusso di release (DR-D30). D20.4, in W7, è accettata il 25 dicembre con le scelte del [blocco di W10](#w10--metagrafo-e-mappa-del-flusso). Le altre scelte che riguardano le wave dopo il prodotto minimo sono elencate nel blocco di ogni wave, nella sezione 12.

**Esempio.** Il registro dà W2 «passato». La revisione apre la misura finale e trova 311 unità su 321 al commit `a6e1af6b8`.
Poi conta che cosa è cambiato da allora in `daodan/` e nei riferimenti di `examples/`. Tu leggi nella tabella qui sotto
che il cancello regge per quel commit e che la conferma sul codice di oggi spetta alla corsa di candidatura.

#### Che cosa regge di ogni cancello

| Wave | Nel registro | Che cosa provano le prove | Riserva principale |
| --- | --- | --- | --- |
| W0 | Passato al giro 111 | [Wheel e zip della 0.0.7](../../../benchmarks/minimum-product/w0.md) con la stessa versione, test di release verde, mappa riaperta nella finestra con un solo server nuovo | Vale per il commit `791769c78` del 21 dicembre, che contiene i giri 1–11. La finestra è provata sullo zip della pre-release, con un driver che non è più nel repository. Da allora `daodan/` è cambiato in 305 file e `b487a90e` ha cambiato il recupero della finestra |
| W1 | Passato al giro 1 | Scheda, regole di decisione e misure di base | Le soglie sono di sola conservazione. [`findings.md`](../../../benchmarks/minimum-product/findings.md) conta ancora 92 marcatori. Nessun flusso di GitHub esegue `tests/test_findings_*.py`: gli 89 test tolti dagli `xfail` non hanno una corsa sul codice di oggi |
| W2 | Passato al giro 37 | [311 unità su 321 e 587 legami su 763](../../../benchmarks/module-discovery/w2/README.md), 44 corse su 45, nessuna perdita. Zero false certezze statiche sulle 20 chiamate | Vale per il commit `a6e1af6b8` del 22 dicembre. Dopo sono cambiati 293 file di `daodan/`, i riferimenti dei moduli in `examples/` (da 889 a 1.066 legami su 13 casi) e il metro delle 20 chiamate. Tre `xfail` di F12 sono stati tolti il 24 dicembre senza una corsa registrata |
| W3 | Aperto, giudizio fermo al giro 89 | Le 13 attività sono chiuse. Alla revisione `6b2966fe0` passano [3 suite su 15 e 1 avvio verificato su 6](../../../benchmarks/minimum-product/pilot.md#pilot-on-24-december-2026) | Il profilo che misura il cancello, `base-1`, gira senza modello, senza persona e senza esplorazione: secondo la classificazione proposta qui sotto, gran parte degli obiettivi aperti gli resta fuori per costruzione. Nessuna attività aperta possiede il lavoro che manca. Dopo `6b2966fe0` sono cambiati altri 46 file di `daodan/` |
| W4 | Passato al giro 71 | [Due flussi](../../../benchmarks/minimum-product/web-flows.md) su Robot Shop e Linkding, dalla pressione all’effetto, con il controllo negativo. Test F8 e F9 verdi | È una prova guidata: avvio, utente, gesti, guasto e lettura dell’effetto li dà uno script del benchmark. L’[analisi ordinaria](../../../benchmarks/minimum-product/web-starts.md) delle stesse due app non raggiunge nessuno dei due gesti. Su Linkding la mappa generata ha 0 flussi su 26. Il cancello è passato con W3 aperta |
| W5 | Aperto | Dieci attività su dodici chiuse | Le prove verdi della scheda stanno su sei commit diversi. La riga «100% delle lacune spiegate» non ha numeratore né denominatore. L’accordo fra App, CLI e MCP è provato su due progetti sintetici |

Tre fatti valgono per tutti i cancelli chiusi.

1. **Ogni giudizio vale per il suo commit.** La scheda chiede le cinque promesse [sulla stessa candidata](../../../benchmarks/minimum-product/README.md), e oggi nessun commit le porta tutte.
2. **Il pilota misura una base che cambia.** I record di base dei cinque progetti sono 13, 12 su Modal e uno su WSL 2, contro le 2 corse previste. Il saldo è di due suite in più. L’avvio verificato è sempre uno, ma è cambiato: Healthchecks lo ha perso il 23 dicembre, quando la sua suite Django è entrata nel piano e non gira nell’immagine, e l’interfaccia di Paperless lo ha guadagnato. Il 24 dicembre due modifiche fatte per altro hanno tolto due suite: `e7bbd476` la suite 4 di Alacritty, `2987079d` l’avvio della suite del backend di Paperless.
3. **Il modello non ha recuperato obiettivi.** In sei corse assistite sugli stessi cinque progetti guadagni e perdite sono zero ([D19.3](../../../benchmarks/minimum-product/pilot.md#d193-on-23-december-2026)). Dire che un obiettivo «lo recupera il modello» resta un’ipotesi.

#### I 17 obiettivi aperti del pilota

Questa è la classificazione proposta dalla revisione. Si conferma obiettivo per obiettivo nel primo criterio di D07.9, sui record salvati.

| Classe | Quanti | Quali |
| --- | ---: | --- |
| Difetto di Daodan visto in più progetti | 0 | I difetti comuni trovati dal pilota sono già corretti |
| Solo questo progetto | 5 | I cinque controlli LDAP della CI di LLDAP |
| Conservato per il modello o per una scelta esplicita (decisione del 22 dicembre) | 2 | Le suite 5 e 6 di Alacritty: passano 82 test per variante solo con la scelta esplicita di Cargo |
| Chiede un valore della persona | 2 | L’avvio di LLDAP senza il segreto JWT; l’avvio del backend di Paperless, che risponde HTTP 302 solo con l’extra `webserver` e un valore temporaneo |
| Limite dell’ambiente o del perimetro | 4 | Suite e avvio di Healthchecks (`coverage` saltato: la CI chiede Ubuntu 26.04 e l’immagine fissa di DR-D1 è la 24.04); suite di NormCap (398 passati, 3 falliti, 13 saltati); finestra di Alacritty senza controlli |
| Regressione recente | 2 | Suite 4 di Alacritty, fuori dal piano da `e7bbd476`; suite del backend di Paperless, che non parte su Python 3.15.3. La correzione è entrata dopo la corsa (PR #220) e non è rimisurata: sul 3.12 la suite aveva 142 fallimenti |
| Dipende da come si misura | 2 | Workspace di LLDAP sotto il registratore, [risolto il 26 dicembre](../../../benchmarks/recording-time/README.md#result); avvio di NormCap con l’esplorazione spenta |

Gli obiettivi persi rispetto a una corsa precedente sono due e chiedono una decisione scritta: la suite 4 di Alacritty e l’avvio verificato di Healthchecks. Una sola causa non è scritta per intero in nessuna pagina: i 142 o 143 fallimenti del backend di Paperless, di cui il driver conserva solo i due capi del log.

#### La strada che resta fino alla release

È una proposta. Ogni passo nomina la decisione che lo apre.

1. **Decisioni DR-D24–DR-D30 decise il 24 dicembre.** Restano aperte prima della release solo le quattro della deep review (DR-D11, DR-D13, DR-D19 e DR-D23), che non fermano nessuna attività del prodotto minimo.
2. **[D07.9](#41a--d079--classificare-gli-obiettivi-aperti-del-pilota-e-chiudere-le-cause-comuni) chiude le cause del pilota.** È sbloccata insieme a D16.4. Nessuna corsa intera: una correzione si misura con `--only` sul suo progetto, al massimo due volte, su tua richiesta.
3. **[D28.3](#58--d283--semplificazione) toglie il codice inutile prima della candidata**, dopo D07.9 e da un inventario rifatto (DR-D29, decisa il 24 dicembre).
4. **[D16.4](#50a--d164--i-valori-dati-nella-conversazione-nei-canali-protetti) segue un valore dato nella conversazione** fino ai canali nuovi (DR-D27, decisa il 24 dicembre).
5. **[D28.6](#59a--d286--misurare-la-candidata-al-rilascio) misura la candidata con una sola corsa a pagamento** su un commit fermo con Verify verde, ripetendo anche l’isolamento sul gateway trasparente (DR-D25 e DR-D28, decise il 24 dicembre). Giudica W3 e riconferma W2 e W4.
6. **[D28.5](#60--d285--release-del-prodotto-minimo) pubblica**, con il driver automatico della finestra Windows nel flusso di release (DR-D26 e DR-D30, decise il 24 dicembre).

**Cancello di W3, testo in vigore dal 24 dicembre (DR-D24).** «Sul profilo automatico del pilota ogni obiettivo di D07.1 ha un esito, una causa scritta e una classe: raggiunto, regressione, difetto di Daodan visto in più progetti, limite dell’ambiente o dell’osservatore, fuori dal perimetro della sezione 1.1, chiede la persona, conservato per il modello o per una scelta esplicita (decisione del 22 dicembre), solo questo progetto. Nessun obiettivo resta in regressione, in difetto comune o senza causa. Nessun obiettivo raggiunto in una corsa precedente alle stesse revisioni e con lo stesso profilo è perso senza una decisione scritta. Gli obiettivi nelle altre classi restano nel denominatore come lacune dichiarate e non fermano il cancello.» Il resto del cancello non cambia: test dei rilievi, file sentinella, 20 chiamate, traccia di ogni osservazione. Il costo di questa scelta è che la release dichiara numeri bassi, oggi 3 su 15 e 1 su 6.

**Il registro e questa strada.** Fino al 24 dicembre la wave W5 aspettava nel registro i cancelli di W2, W3 e W4, e la frontiera teneva ferme le sue attività da fare. D28.3, D16.4 e D28.6 sono di W5 e la corsa di D28.6 è quella che giudica W3: l’attesa si chiudeva su sé stessa. Con DR-D29, decisa il 24 dicembre, W3 esce dalle attese di W5. Restano W2 e W4, già passati. Con DR-D25–DR-D28 e DR-D30 decise lo stesso giorno, D07.9 e D16.4 sono libere subito; D28.3 aspetta solo D07.9; D28.6 aspetta D07.9 e D28.3; D28.5 aspetta tutte le precedenti.

#### Come la release dichiara le promesse

Proposta per DR-D26. Le promesse della sezione 1.2 non cambiano. Cambia come la release le scrive: ognuna porta il suo numero assoluto e ciò che non copre.

1. **Si installa.** Versione, commit e impronte dei due pacchetti. La finestra è provata sullo zip di quella versione.
2. **Capisce la struttura.** Le soglie sono di conservazione. La release scrive i numeri assoluti della candidata: unità e legami sui riferimenti, richiamo dello stack sul pannello dei moduli (14 su 26 il 22 dicembre) e pagine Next (0 su 3).
3. **Esegue in sicurezza.** Tutto gira in Kiri, con zero violazioni di isolamento. Sul profilo automatico la release scrive quante suite su 15 e quanti avvii su 6 sono verificati, e la causa di ogni altro obiettivo.
4. **Mostra un flusso vero.** Su Robot Shop e Linkding, con avvio, accesso e gesti dati da uno script, Daodan lega ogni pressione alla sua richiesta e alla sua risposta nella stessa visita. Su un servizio Python la lega anche ai punti del codice eseguiti. L’effetto sul dato lo controlla il benchmark. L’analisi ordinaria non è provata su questi due gesti.
5. **Non afferma ciò che non sa.** Zero false certezze sulle 20 chiamate, con il numero di siti con prova. Cinque controlli di mascheramento e rifiuto, tre dei quali su archivi binari, non escono in chiaro: non è una misura di tutti i segreti. Sul corpus etichettato Daodan trova 39 gruppi di credenziali su 40 e 44 segreti scelti su 116. Le lacune con causa si contano sui record della corsa di candidatura. App, CLI e MCP concordano sulle richieste condivise misurate, e ciò che solo l’App fa è elencato. I tre `xfail` rimasti sono fuori perimetro.

**Esempio.** La release dice «3 suite su 15». Accanto elenca le altre dodici con la causa: cinque sono controlli che la CI di un solo progetto esegue contro un server LDAP. Tu leggi un numero basso e sai da che cosa dipende.

#### Su `develop`, fuori dalla scheda

Su `develop`, e quindi nella release del prodotto minimo, ci sono dal 23 e 24 dicembre funzioni che la scheda non misura. La 0.0.7 pubblicata non le contiene.

- Il modello in ogni passo non meccanico, quando un profilo è configurato ([ADR del 23 dicembre](../../adr/2026-12-27-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)).
- Il [piano dei comandi dal modello](../../adr/2026-12-23-plan-module-commands-with-the-model-and-resolve-tool-versions-in-preparation.md), con la sua correzione, e la [ricetta di avvio](../../adr/2026-12-23-build-a-start-recipe-before-every-start-and-record-its-prediction.md).
- Gli [avvii dai manifesti Kubernetes](../../adr/2026-12-24-give-a-start-what-its-kubernetes-manifests-declare-only-over-an-exact-image-link.md).
- La [conversazione che chiede variabili e accessi](../../adr/2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md), con la [cassaforte](../../adr/2026-12-24-keep-what-a-person-gives-in-one-file-their-password-opens.md), solo nell’App.
- La [copia protetta](../../adr/2026-12-24-protect-a-saved-copy-of-the-project-file-with-a-password.md) del file `.daodan`.

Senza un profilo configurato il prodotto resta meccanico. La sezione 1.1 mette ancora «Piano di avvio dal modello» e «revisione dello stack dal modello» fuori dal perimetro, e la premessa di W7 dice che le funzioni con il modello restano spente di default: il codice ha lasciato quello stato il 23 dicembre. Che cosa farne è DR-D27. Propongo di tenerle nella release dichiarate senza misura, con una sola prova in più: nessun valore dato dalla persona esce in chiaro dai canali nuovi (D16.4).

**Che cosa entra in `develop` prima della release** è DR-D28, senza un testo già scelto. Resta da decidere una cosa: dal commit della candidata alla release entrano in `develop` solo le correzioni che la corsa di candidatura chiede? L’altra metà della domanda è chiusa dai fatti: hai unito la [PR 221](https://github.com/acaprino/daodan/pull/221) il 24 dicembre (merge `f872e6d9`), prima del commit della candidata. La candidata si misura quindi sul gateway trasparente. Il suo [ADR](../../adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md) è Accepted. La [prova senza Kiri](../../../benchmarks/transparent-gateway/README.md) passa 27 casi su 27. Su Kiri 0.3.2 una prima corsa ha 9 prove passate e 2 saltate; nella seconda, senza impostazioni di proxy, Maven ha eseguito i 923 test di `apache/commons-csv`, Gradle il task `test` di un progetto vero e BuildKit una build con il pull dell’immagine base. Un host ammesso si apre solo sulla porta 443; sulla 80 passano solo i file di un archivio apt. Le prove di isolamento di D10.1 e D10.2 valgono per il proxy esplicito e non sono state ripetute sul gateway. Restano non misurati su Kiri vero il container che entra nel pod, Yarn e `apt-get` in una fase di una corsa. Propongo che la corsa di candidatura (D28.6) ripeta le prove di isolamento sul gateway. Una regola d’ingresso per `develop` con un cancello aperto, se la vuoi, sta in `AGENTS.md` e la scrivi tu.

#### Ordine e ritmo misurati

La sezione 1.3 dice che ogni wave parte quando il cancello della precedente è passato. Non è andata così, e il registro lo permette: il testo che propongo descrive ciò che il ciclo fa.

«Un’attività da fare aspetta il cancello delle wave da cui la sua dipende, a meno che il direttore la nomini nel giro: così sono partite W4, dieci attività di W5 e sei di W7 con W3 aperta. Un giudizio porta il commit delle sue prove e vale per quel commit. La corsa di candidatura e la release aspettano i cancelli da W0 a W4.»

La stima di sei o sette settimane lascia il posto al ritmo misurato: 58 attività principali su 60 sono chiuse al 24 dicembre, dieci prima del ciclo e le altre in 112 giri dal 21 al 24. Le attività di W3 sono chiuse dal giro 74 e il cancello, giudicato al giro 89, resta aperto dopo 13 record di base contro le 2 corse previste. Ciò che resta dipende dalle tue decisioni e da una corsa a pagamento, non dal numero di attività.

#### Residui dei cancelli chiusi

Ogni residuo senza proprietario di W0, W1, W2 e W4 ha una destinazione. Le righe viste in più progetti sono domande sul perimetro e restano tue; solo un caso di un solo progetto è una lacuna parcheggiata.

| Residuo | Da | Destinazione proposta |
| --- | --- | --- |
| La riapertura nella finestra non è ripetibile: il driver è stato cancellato | W0 | D28.5, sullo zip della candidata (DR-D30) |
| Nessun controllo dopo il merge in `main`; collaudo dei pacchetti fuori dal flusso di release | W0 | D28.5 |
| Il caso corretto da `b487a90e` ha solo un test Rust | W0 | D28.5, nella prova della finestra |
| 89 test dei rilievi senza una corsa sul codice di oggi | W1–W4 | D28.6 |
| Venti chiamate non rivalutate con il metro del 24 dicembre | W2, W4 | D28.6 |
| Misure di W2 su un commit e su riferimenti superati | W2 | D28.6, con DR-D25 |
| Due flussi non ripetuti sulla candidata | W4 | D28.6 |
| F18 e DR-D19 | W1 | D28.6 per il prodotto minimo; la corsa completa con l’esplorazione resta dopo, su tua richiesta |
| Rilievi della deep review del 24 dicembre senza elenco | W1 | D28.6, come criterio in più: elenco, test e stato di ogni rilievo. D28.2 non si riapre |
| Tre `xfail` in `tests/test_findings_model_tasks.py`, uno di F10 e due attribuiti a F10 | W1 | W7, dichiarati nella release |
| Chiamate al limite di 3.480 secondi su Atuin e GeoLibre | W2–W4 | Due progetti: decisione tua con DR-D25. Propongo nessun altro tentativo e la lacuna dichiarata |
| 725 etichette di comandi CI non verificate (551 confrontabili e 174 fuori dal lettore) e 25 attribuzioni di stack sospese sul pannello dei moduli (12 positive e 13 negative) | W2 | Più progetti: propongo di dichiararle nella release (DR-D26). W7 parte da questi numeri |
| Tre pagine Next sotto la 15.5.0, in due progetti | W2 | Più progetti: è già nel [backlog](../../backlog.md); dichiarate nella release |
| Lua in sei progetti: D03.2e rimanda a D01.2, che è chiusa | W2 | Più progetti: Lua è fuori dalla sezione 1.1. Propongo il backlog, con la riga nella release |
| cJSON, `cJSON.c:200`: una chiamata per puntatore a funzione senza risposta dell’analizzatore, e una traccia che può chiudersi completa sopra un collegamento che manca ([w4.md](../../../benchmarks/minimum-product/w4.md)) | W4 | Lacuna di un solo progetto, parcheggiata |
| nowinandroid, 135 legami (C11); Maven `<parent>` (C09, 21 legami); Gradle senza `.git` (C12, 9 legami) | W2 | Lacune di un solo progetto, parcheggiate. D09.3 parte da questi numeri |
| Avvio ordinario di Robot Shop e Linkding | W4 | Non ha un’attività. Dal 25 dicembre D29.2 non lo aspetta: usa un avvio guidato e lo dichiara |
| 53 assegnazioni «proposte» di `findings.md` mai confermate | W1 | Tolto: ne restano due, entrambi di F10, dichiarati con i tre `xfail` |

#### Dopo il prodotto minimo

La [sezione 12](#12-roadmap-dopo-il-prodotto-minimo) porta, per ogni wave da W6 a W11, un blocco «Revisione del 24 dicembre» con i fatti misurati, il cancello che propongo e le scelte tue prima che la wave parta. Le schede toccate hanno lo stesso paragrafo sopra il loro prompt. Il blocco di W10 viene da una review separata dello stesso giorno, il cui rapporto è in [fonti/review-w10-2026-12-24.md](fonti/review-w10-2026-12-24.md).

Quattro cose valgono per tutte le wave dopo il prodotto minimo.

1. **Nessun cancello dopo W5 è scritto nel registro.** I testi dei cancelli di W6–W11 in questo file sono proposte e non hanno ancora una regola di decisione misurabile. Ogni blocco ne propone una.
2. **Le corse a pagamento erano sottostimate.** Sei schede di W8 e altre di W6, W7 e W9 dicevano «No» dove il lavoro proposto chiede Kiri o un modello a pagamento. Ora dicono «su tua richiesta».
3. **Le decisioni DR-D11, DR-D13 e DR-D23 non aspettano W7.** Riguardano codice che è su `develop` e che esce con la release.
4. **W6 e W7 sono indipendenti fra loro**, entrambe dopo W5. Il lavoro che non costa può procedere; le corse partono su tua richiesta.

## 2. Decisioni tue

Tutte e 30 le decisioni (DR-D1–DR-D23 della deep review e DR-D24–DR-D30 della revisione del 24 dicembre) sono decise al 25 dicembre 2026 (zero decisioni aperte). Quattordici le ha prese la sessione di lavoro del 21 e 22 dicembre su tua delega: DR-D1–DR-D6, DR-D9, DR-D10, DR-D14–DR-D17, DR-D21 e DR-D22; puoi ancora cambiarle, e il [registro](ciclo/registro.json) riporta la risposta di ciascuna. Le sigle DR-D sono le decisioni D1–D23 del rapporto, rinominate per non confonderle con i codici delle attività. Le domande sono copiate dal rapporto, parola per parola.

**Revisione del 24–25 dicembre.** Le righe da DR-D24 a DR-D30 nascono dalla [revisione](#15-revisione-del-24-dicembre-2026), non dal rapporto della deep review: nella colonna «Rilievi» portano il rilievo del registro. Tutte e sette sono decise il 24 dicembre, portando D07.9, D16.4 e D28.6 nel prodotto minimo; il 25 dicembre sono state chiuse anche le ultime quattro decisioni aperte (DR-D11, DR-D13, DR-D19 e DR-D23) e la chiusura definitiva della porta 80 sul gateway trasparente ([ADR](../../adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md#consequences)). Le scelte che riguardano le wave dopo il prodotto minimo stanno nel blocco di ogni wave, nella sezione 12, e diventano righe DR-D quando la wave si apre.

| Sigla | Domanda | Rilievi | Wave | Attività che aspettano | Stato |
| --- | --- | --- | --- | --- | --- |
| DR-D7 | Come ricostruire i workspace pnpm, Yarn e Bun? | F7 | W2 | D04.5 | [ADR del 21 dicembre](../../adr/2026-12-21-query-node-projects-at-their-declared-workspace-scope.md). Usare in Kiri il gestore ufficiale del progetto. |
| DR-D8 | L'inventario registra ogni file visitato? Linguist toglie evidenze di stack e sicurezza o solo statistiche? Disattivare `IGNORED_DIVE_PATHS` del fork è voluto? | F1, F12 | W2 | D01.2 | [ADR del 21 dicembre](../../adr/2026-12-21-keep-bundled-sources-and-their-links-in-the-analysis.md). Conservare i collegamenti e le fonti rilevanti, incluse librerie, CSS e JavaScript in `vendor/` e `cache/`. |
| DR-D18 | Come verificare l’interprete GitLab? | F3, F14 | W2 | D04.6 | [ADR del 21 dicembre](../../adr/2026-12-21-preserve-ci-alternatives-and-report-unread-configuration.md). Misurare su più progetti e segnalare le parti senza prova. |
| DR-D1 | APT: basta verificare i pacchetti dopo l'installazione, o la release del job deve anche scegliere l'immagine? | F2 | W3 | D07.6 | [Immagine Ubuntu fissa](../../adr/2026-12-26-install-a-ci-jobs-apt-names-on-daodans-image-and-check-each-one.md). Verificare ciascuna installazione con `dpkg-query`. Dal 26 dicembre 2026 (scelta del proprietario) il passo di un job scritto per un'altra release gira sull'immagine con i suoi altri comandi, e il suo nome dice la release del job. |
| DR-D2 | «Pronto» deve voler dire «il processo serve» o «l'app è sana»? Le ricevute distinguono `partial`? | F5 | W3 | D07.7 | «Pronto» indica che il servizio risponde. Stato HTTP e percorso restano nella ricevuta. Osservazione parziale se la sonda dà errore o l'esplorazione manca. [ADR](../../adr/2026-12-22-separate-process-outcomes-from-observation-coverage.md) |
| DR-D3 | La verifica dei moduli resta un'esecuzione separata con un cancello sui test, o riusa l'esito degli osservatori? Il test rosso blocca lo start? | F4, F6 | W3 | D07.2 | [Verifica separata per le sole suite selezionate](../../adr/2026-12-21-verify-only-selected-suites-before-application-starts.md). [Il test rosso non blocca il tentativo di avvio](../../adr/2026-12-18-try-a-modules-start-whatever-its-tests-say.md). |
| DR-D4 | Più moduli condividono un container (APT, variabili, servizi) con conflitti segnalati, o girano separati? | F6, F15 | W3 | D10.3 | Condividere l'ambiente solo a parità di preparazione, servizi e variabili. Separare gli avvii che usano configurazioni diverse o dati privati. Ogni servizio segue le cartelle delle suite associate al job. Un job senza associazione resta alla radice. La rete temporanea appartiene alla singola analisi. [ADR](../../adr/2026-12-22-run-ci-and-compose-services-with-their-consuming-modules.md) |
| DR-D5 | Gli start scelti di un progetto (backend e frontend) girano insieme? | F5 | W3 | D07.7 | Avvii di processo sequenziali con lacuna esplicita quando rispondono più server. I servizi gestiti da Kiri conservano il proprio ciclo di vita. [ADR](../../adr/2026-12-22-separate-process-outcomes-from-observation-coverage.md) |
| DR-D6 | CLI e worker sono start con uno stato proprio (`completed`, `running`)? | F5 | W3 | D07.7 | Senza interfaccia o porta richiesta, completed per uscita zero e running se il processo è ancora vivo all'arresto. Nessuna deduzione di salute. [ADR](../../adr/2026-12-22-separate-process-outcomes-from-observation-coverage.md) |
| DR-D9 | `prepares` vuol dire «installare» o «preparare»? Dati, setup e servizi Compose dichiarati diventano passi opzionali? | F11 | W3 | D07.8 | Un requisito può preparare anche dati o ambiente. Lo script locale documentato si offre solo alla cartella interessata e richiede una scelta legata al suo contenuto. La CI conserva i passi del test. I servizi Compose restano dichiarazioni selezionabili gestite da Kiri. Il modello non può autorizzare comandi. [ADR](../../adr/2026-12-22-offer-local-setup-scripts-by-citation-and-content.md) |
| DR-D14 | «Riprova» rigioca l'insieme approvato o quello mostrato? | F6 | W3 | D07.2 | [Solo l’insieme approvato. Un nuovo Sì può comprendere anche le novità.](../../adr/2026-12-21-verify-only-selected-suites-before-application-starts.md) |
| DR-D19 | Rieseguire `module-runtime` completo su `develop` con `explore=True`, risultati committati e regola scritta prima. | F18 | W3 | Nessuna attività del prodotto minimo | Decisa il 25 dicembre: vale D28.6 per il prodotto minimo; la corsa completa con `explore=True` resta rinviata a dopo la release, solo su richiesta del proprietario. |
| DR-D21 | Un solo ambiente Python per unità, condiviso da indice, moduli e osservatore? L'indice solo wheel è ancora voluto? | F4 | W3 | D07.5 | [Stesso interprete nelle verifiche, nella CI e negli avvii del modulo](../../adr/2026-12-23-share-the-prepared-python-environment-within-each-module.md). L’indice conserva l’ambiente separato con sole wheel. |
| DR-D10 | Gli esiti di preparazione ed esecuzione tornano al modello e al passo 9? | F18 | W4 | D08.4 | [Correzione su scelta esplicita e soltanto installazioni provate al passo 9](../../adr/2026-12-22-retry-observation-failures-caused-by-the-environment.md#what-survives-a-retry) |
| DR-D15 | Le righe osservate di una corsa precedente restano nella mappa dopo un «No» o un fallimento, e con quale provenienza? | F9 | W4 | D08.4 | [Conservare la provenienza delle prove storiche senza attribuirle alla nuova corsa](../../adr/2026-12-22-retry-observation-failures-caused-by-the-environment.md#what-survives-a-retry) |
| DR-D16 | `webview` resta «Active» senza un'esecuzione reale riuscita? Tuple DOM e ZAP hanno un consumatore pianificato? | F18, F14 | W4 | D11.3 | Conservare `webview` per i percorsi di Electron e Tauri provati in Kiri. Le tuple DOM misurano la copertura e non provano i gesti. ZAP usa i propri dati per il resoconto passivo. [ADR](../../adr/2026-12-22-bind-web-responses-to-browser-requests-within-one-press.md) |
| DR-D12 | Il fork è uno strumento proprio con ADR, o si torna a differenze puntuali con PR a monte? | F17 | W5 | D28.4 | Già presa: l'ADR del 14 dicembre, «Accepted», tiene il riconoscitore come pacchetto di Daodan in `stack-analyzer/`. |
| DR-D17 | Valutazione scritta di osv-scanner offline contro `daodan/security`. | F14 | W5 | D09.2, D28.3 | [Conservare il catalogo verificato e il confronto centralizzato](../../../benchmarks/minimum-product/README.md#dr-d17--offline-comparison). Valutazione documentale, senza prova di velocità o precisione. |
| DR-D22 | `docker_build.pinned` resta (doppione di `container.pin`, contatto dall'host con il registry)? | F14, F17 | W5 | D28.3, D28.4 | Togliere da `docker_build` la seconda implementazione HTTP e delegare il digest a `container.pin` con l’istanza di Kiri. Un fallimento resta una lacuna, senza ripiego sull’host. [Container e rete](../../architecture/services/container-and-egress.md) |
| DR-D11 | Le regole di link del modello possono valere `confirmed`? | F17 | W7 | Nessuna attività | Decisa il 25 dicembre: tenere l’[ADR del 12 dicembre](../../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md) (`confirmed`, origine `dedotto`, generatore `model`, etichetta «regola proposta da IA») e rivalutare dopo la misura di D20.4, senza modifiche al codice. |
| DR-D13 | Il task `hosts` resta nel passo 4 prima di una misura? `runnable` entra nella pipeline? | F10, F16 | W7 | Nessuna attività | Decisa il 25 dicembre: confermare lo stato attuale su `develop` ([ADR del 23 dicembre](../../adr/2026-12-27-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)): `hosts` e `runnable` restano nel passo 4 con profilo IA configurato, con `hosts` dichiarato non misurato fino a W7 (`runnable` ha 68/72 con Sonnet in [box-context](../../../benchmarks/box-context/README.md)). |
| DR-D20 | Rendere `llm.janura.com:443` raggiungibile da Modal (o dare un endpoint alternativo) per misurare L1-L3 e il costo in token. | F10 | W7 | Nessuna attività del prodotto minimo | Decisa il 21 dicembre. Modal raggiunge il gateway. Janura è attivo dal lunedì al venerdì, dalle 8:30 alle 19:00; il 21 dicembre alle 10:22 `tests/modal_live_llm.py` su Modal ha passato 8 test live su 8. I quattro tentativi falliti del rapporto non hanno un orario: probabilmente cadevano fuori fascia. Misurare L1-L3 e il costo in token resta lavoro di W7. |
| DR-D23 | Chi possiede «qui c'è un'interfaccia»? Il modello può decidere `no_ui` senza conferma? | F10 | W7 | Nessuna attività | Decisa il 25 dicembre, estesa il 27 dicembre 2026 (scelta del proprietario): la risposta del modello decide solo per le cartelle che nomina. Un’app non nominata si avvia e si esplora come senza modello, e `no_ui` non esiste più. Una risposta `ran` senza bersagli lascia anche la lacuna esplicita `ui_no_targets` ([`app.py`](../../../daodan/core/dynamic/app.py), [ADR del 27 dicembre](../../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)); la misura della rilevazione resta lavoro di W7. |
| DR-D24 | Come si giudica il cancello di W3: sugli obiettivi di D07.1 raggiunti, o su esiti, cause classificate e conservazione? D07.9 entra nel prodotto minimo? | R-0002 | W3 | D07.9 | Decisa il 24 dicembre: esiti, cause classificate e conservazione. W3 passa quando ogni obiettivo ha esito e causa e nulla si perde ([testo](#9-w3--esecuzione-affidabile)). D07.9 entra nel prodotto minimo e fa il lavoro, senza corse complete. Scartate: tenere il testo di prima, aggiungere una visita assistita, cambiare i progetti del pilota |
| DR-D25 | Una sola corsa di candidatura su un commit fermo giudica W3 e riconferma W2 e W4? I moduli si misurano sui riferimenti di oggi? D28.6 entra nel prodotto minimo? | R-0003 | W5 | D28.6 | Decisa il 24 dicembre: sì, una sola corsa di candidatura (D28.6) su un commit fermo con Verify verde giudica W3 e riconferma W2 e W4, misura le 45 mappe dei moduli sui riferimenti di oggi e non ripete Atuin e GeoLibre. D28.6 entra nel prodotto minimo |
| DR-D26 | Come dichiara la release la promessa 4, e con quale denominatore la riga «lacune spiegate»? | R-0004 | W5 | D28.5 | Decisa il 24 dicembre: la promessa 4 resta una e si dichiara come prova guidata; ogni promessa porta numero assoluto e limite ([testo](#come-la-release-dichiara-le-promesse)); le lacune si contano sui record della corsa di candidatura |
| DR-D27 | Le funzioni entrate in `develop` il 23 e 24 dicembre restano nella release senza misura, entrano nel perimetro con una prova, o si spengono? D16.4 entra nel prodotto minimo? | R-0005 | W5 | D16.4, D28.5 | Decisa il 24 dicembre: restano nella release dichiarate senza misura ([elenco](#su-develop-fuori-dalla-scheda)), più la prova sui canali nuovi dei valori privati (D16.4, che entra nel prodotto minimo) |
| DR-D28 | Dal commit della candidata alla release che cosa entra in `develop`? La PR 221 entra prima o dopo? | R-0006 | W5 | D28.6 | Decisa il 24 dicembre: dal commit della candidata alla release entrano in `develop` solo le correzioni che la corsa di candidatura chiede; la PR 221 è già unita e la corsa di candidatura ripete le prove di isolamento di D10.1 e D10.2 sul gateway trasparente |
| DR-D29 | D28.3 parte prima della corsa di candidatura, senza aspettare il cancello di W3? | R-0007 | W5 | D28.3 | Decisa il 24 dicembre: sì, dopo D07.9 e da un inventario rifatto. W3 esce dalle attese di W5 nel registro e la candidata si misura una volta sola. Alternative scartate: dopo la release, con F14 dichiarato aperto; dietro il cancello di W3, con la candidata misurata due volte |
| DR-D30 | Il driver della finestra torna nel flusso di release, o la prova resta manuale e tua? | R-0008 | W5 | D28.5 | Decisa il 24 dicembre: il driver automatico di riapertura nella finestra torna nel flusso di release Windows (job `desktop` di `release.yml`) |

Il 21 dicembre il proprietario ha scelto di mostrare i registri delle immagini tra i servizi di preparazione, assumendo un ambiente pulito. D03.2c distingue l’origine esplicita da quella predefinita. D24.1 confronterà le origini previste con i contatti osservati. L’ADR del 13 dicembre sugli indirizzi resta proposto.

D04.8 applica la [definizione di modulo](../../concepts/modules.md) alle cinque domande del passo 4. La [misura](../../../benchmarks/module-discovery/w2/README.md) copre i servizi Compose come unità, le cartelle con solo `requirements*.txt`, le cartelle Terraform, fixture e template con un manifesto, e le famiglie fuori perimetro (CocoaPods, Helm, servizi con solo Dockerfile). La domanda su pnpm, Yarn e Bun della stessa misura è DR-D7.

[D28.2](../../../benchmarks/minimum-product/findings.md) riporta le fonti per le decisioni già prese e quelle parziali.

## 3. Sequenza unica, da 1 a 110

Se porti avanti una sola sessione per volta, segui i numeri da 1 a 60. Ogni numero rispetta tutte le dipendenze: quando arrivi a una riga, ciò che le serve è già chiuso. Il prompt è nella scheda della wave, sotto il titolo con lo stesso codice.

Le decisioni che la sequenza chiedeva prima del 30, del 44 e del 49 sono prese, in gran parte su tua delega (sezione 2). Delle quattro ancora aperte della deep review nessuna ferma un’attività. Le sette decisioni della revisione del 24 dicembre (da DR-D24 a DR-D30) sono tutte decise lo stesso giorno. La PR [#154](https://github.com/acaprino/daodan/pull/154) copre la riga 4. La PR verso `main` per la riga 60 resta al proprietario. Le righe 36 e 41 prevedevano due corse a pagamento del pilota. I record di base dei cinque progetti sono 13, 12 su Modal e uno su WSL 2.

I numeri da 61 a 110 sono le attività dopo il prodotto minimo, nell’ordine delle wave da W6 a W11. L’ordine intero è controllato da uno script: nessuna attività viene prima di una da cui dipende.

Le quattro righe con il numero a lettera (41a, 50a, 59a e 69a) sono le attività nate dalla revisione del 24 dicembre, tutte accettate: 69a il 25 dicembre, le altre il 24. Non spostano i numeri esistenti; con loro le attività sono 114. Nella colonna «Corsa a pagamento» la revisione ha scritto «Su richiesta» dove il lavoro chiede Kiri su Modal o un modello a pagamento e la riga era vuota.

| N. | Attività | Wave | Funzione | Viene dopo | Corsa a pagamento | Stato |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | D18.1 Verificare la correzione di `/orders` | W0 | verifica | Nessuna |  | Fatta |
| 2 | D13.3 Riapertura del progetto nella finestra Windows | W0 | verifica | D18.1 |  | Fatta |
| 3 | D18.2 Collaudare i due pacchetti | W0 | verifica | D13.3 |  | Fatta |
| 4 | D18.3 Controllare la pubblicazione | W0 | rilascio | D18.2 |  | Fatta |
| 5 | D28.1 Scheda del prodotto minimo | W1 | misura | Nessuna |  | Fatta |
| 6 | D28.2 Inventario dei rilievi aperti | W1 | misura | Nessuna |  | Fatta |
| 7 | D01.1 Casi limite dell’inventario | W1 | misura | Nessuna |  | Fatta |
| 8 | D02.1 Casi di lettura completa e parziale | W1 | misura | Nessuna |  | Fatta |
| 9 | D03.1 Tecnologie senza regola | W1 | misura | Nessuna |  | Fatta |
| 10 | D04.1 Moduli attesi e rilevati | W1 | misura | Nessuna |  | Fatta |
| 11 | D05.1 Chiamate con destinazione nota | W1 | misura | Nessuna |  | Fatta |
| 12 | D06.1 Rotte, eventi e funzioni di ingresso | W1 | misura | Nessuna |  | Fatta |
| 13 | D07.1 Obiettivi del pilota di avvio | W1 | misura | Nessuna |  | Fatta |
| 14 | D09.1 Confronto dei tre ecosistemi attivi | W1 | misura | Nessuna |  | Fatta |
| 15 | D10.1 Prove di isolamento e autorizzazione | W1 | misura | Nessuna |  | Fatta |
| 16 | D16.1 Cinque omissioni note dei segreti | W1 | misura | Nessuna |  | Fatta |
| 17 | D01.2 Perimetro e ripetibilità della scansione | W2 | correzione | D01.1, DR-D8 |  | Fatta · #143 |
| 18 | D02.2 Snapshot incrementale e completo | W2 | correzione | D02.1, D01.1 |  | Fatta · #143 |
| 19 | D03.2 Riconoscimento nei moduli corretti | W2 | correzione | D03.1 e sotto-attività |  | Fatta · PR #139, #145, #148, #149, #152 e #153 |
| 20 | D04.2 Il passo 4 unico autore di `premap.json` | W2 | correzione | D04.1 |  | Fatta · #137 |
| 21 | D04.3 Origine e versione delle dipendenze | W2 | correzione | D04.1 |  | Fatta |
| 22 | D04.4 Selezione degli strumenti dallo stack | W2 | correzione | D03.2, D04.1 |  | Fatta |
| 23 | D04.5 Monorepo pnpm, Yarn e Bun | W2 | correzione | D04.1, D28.2, DR-D7 |  | Fatta |
| 24 | D04.6 Lettore CI completo | W2 | correzione | D28.2, DR-D18 |  | Fatta · #158 |
| 25 | D04.7 Tre difetti ricorrenti del passo 4 | W2 | correzione | D04.1 |  | Fatta |
| 26 | D04.8 Contratto del passo 4: cinque domande | W2 | decisione | D04.1 |  | Fatta · #155 |
| 27 | D05.2 Risoluzione delle chiamate e indici parziali | W2 | correzione | D05.1, D02.2 |  | Fatta · PR #159 |
| 28 | D06.2 Ingressi riuniti nel passo 6 | W2 | correzione | D06.1, D04.2 |  | Fatta · #155 |
| 29 | D10.2 Rifiuto sicuro e ripristino del container | W3 | verifica | D10.1 | Su richiesta | Fatta · PR #170 |
| 30 | D07.2 Gira solo ciò che è approvato | W3 | correzione | D28.2, DR-D3, DR-D14 | Su richiesta | Fatta |
| 31 | D07.5 Un solo ambiente per modulo | W3 | correzione | D28.2, DR-D21 | Su richiesta | Fatta |
| 32 | D07.6 Pacchetti di sistema verificati | W3 | correzione | D04.6, DR-D1 | Su richiesta | Fatta |
| 33 | D07.7 Prontezza ed esito dell’avvio | W3 | correzione | D28.2, DR-D2, DR-D5, DR-D6 | Su richiesta | Fatta |
| 34 | D07.8 Requisiti di esecuzione in un solo modello | W3 | correzione | D28.2, DR-D9 | Su richiesta | Fatta |
| 35 | D10.3 Kiri: memoria e ciclo di vita | W3 | correzione | D10.2, DR-D4 | Su richiesta | Fatta |
| 36 | D07.3 Corsa di base del pilota | W3 | misura | D07.1, D10.2, D04.5 | Sì | Fatta |
| 37 | D11.1 Arresti prima della prima schermata | W3 | correzione | D07.7 |  | Fatta |
| 38 | D11.2 Controlli di Chromium, Electron e Tauri | W3 | verifica | Nessuna |  | Fatta |
| 39 | D12.1 Lettori Tk e AT-SPI dopo il primo gesto | W3 | verifica | Nessuna |  | Fatta |
| 40 | D12.2 Finestre cambiate e controlli assenti | W3 | correzione | D12.1 |  | Fatta |
| 41 | D07.4 Ripetere il pilota e chiudere i blocchi ricorrenti | W3 | verifica | D07.3, D07.2, D07.5–D07.8, D10.3 | Sì | Fatta il 22 dicembre · il 24 dicembre 3 suite su 15, 1 avvio verificato su 6 |
| 41a | D07.9 Classificare gli obiettivi aperti del pilota e chiudere le cause comuni (nuova) | W3 | verifica | D07.4, DR-D24 | Su richiesta | Fatta il 24 dicembre |
| 42 | D08.1 Effetti attesi di due flussi reali | W4 | misura | Nessuna |  | Fatta · PR #162 |
| 43 | D08.2 Ingressi e chiamate uniti con la provenienza | W4 | correzione | D05.2, D06.2 |  | Fatta |
| 44 | D11.3 Gesti e risposte nei due flussi web | W4 | correzione | D11.1, D08.1, DR-D16 |  | Fatta · 2/2 flussi guidati |
| 45 | D08.4 Freschezza ed evidenze osservate | W4 | correzione | D28.2, DR-D10, DR-D15 |  | Fatta |
| 46 | D08.3 Dal gesto al risultato | W4 | verifica | D08.1, D08.2, D11.3 | Sì | Fatta · 2/2 controlli negativi |
| 47 | D20.1 Riprodurre le risposte rifiutate dalla mappa | W4 | misura | Nessuna |  | Fatta · PR #160 |
| 48 | D20.2 Recuperare una risposta non valida | W4 | correzione | D20.1 |  | Fatta · PR #160 |
| 49 | D09.2 Inventario allineato al confronto delle versioni | W5 | correzione | D04.3, D09.1, DR-D17 |  | Fatta · PR #167 |
| 50 | D16.2 Formati scoperti nei canali protetti | W5 | correzione | D16.1 |  | Fatta · PR #162 |
| 50a | D16.4 I valori dati nella conversazione nei canali protetti (nuova) | W5 | verifica | D16.2, DR-D27 |  | Fatta il 24 dicembre |
| 51 | D16.3 Confronto ripetuto sui progetti etichettati | W5 | verifica | D16.2 | Su richiesta | Fatta · 39/40, 0/159 falsi positivi |
| 52 | D14.1 Continuità delle identità su revisioni reali | W5 | verifica | Nessuna |  | Fatta · PR #162 |
| 53 | D14.2 Conflitti, note e fonti dopo una nuova analisi | W5 | correzione | D14.1 |  | Fatta |
| 54 | D15.1 Compiti comparabili con e senza mappa | W5 | misura | Nessuna |  | Fatta · PR #162 |
| 55 | D15.2 CLI, MCP e Codebase Map a confronto | W5 | verifica | D15.1 |  | Fatta |
| 56 | D13.1 Limite di disposizione dei grafi densi | W5 | misura | Nessuna | Sì | Fatta · PR #162 |
| 57 | D13.2 Recupero quando il grafo supera il limite | W5 | correzione | D13.1 |  | Fatta · PR #163 e #167 |
| 58 | D28.3 Semplificazione | W5 | correzione | Cancello W2, D07.9, DR-D17, DR-D22 |  | Fatta il 24 dicembre |
| 59 | D28.4 Governo e orchestrazione | W5 | correzione | D10.3, DR-D12, DR-D22 |  | Fatta |
| 59a | D28.6 Misurare la candidata al rilascio (nuova) | W5 | misura | D07.9, D28.3, DR-D25, DR-D28 | Sì | Fatta il 24 dicembre · `fa44b825f` |
| 60 | D28.5 Release del prodotto minimo | W5 | rilascio | Tutte le attività W0–W5 |  | Fatta · [v0.1.0](https://github.com/acaprino/daodan/releases/tag/v0.1.0) |
| 61 | D17.1 Due casi di review con difetti noti | W6 | misura | Nessuna |  | PR #138 unita il 20 dicembre · aspetta la tua risposta sulla prova indipendente |
| 62 | D17.2 Assegnazioni, copertura e costo della review | W6 | misura | D17.1 | Su richiesta | Da fare |
| 63 | D17.3 Difetti rilevati con e senza mappa | W6 | misura | D17.2 | Su richiesta | Da fare |
| 64 | D17.4 Ruoli e lenti di sicurezza della review misurati | W6 | misura | Nessuna |  | Da fare |
| 65 | D15.3 Risparmio di token a parità di qualità | W6 | misura | D15.2 | Su richiesta | Da fare |
| 66 | D19.1 Piano per modulo sui risultati salvati | W7 | misura | Nessuna |  | Fatta · PR #162 |
| 67 | D19.2 Piano nativo, piano IA e correzioni a confronto | W7 | misura | D19.1, D07.3, D07.2 |  | Fatta · tre piani incompleti |
| 68 | D19.3 Decidere se estendere la prova del piano IA | W7 | decisione | D19.2 |  | Fatta · prova estesa rinviata |
| 69 | D20.3 Mappa generata contro due riferimenti indipendenti | W7 | misura | D20.2, D08.2 | Sì | Fatta · 11/47 e 0/55 nodi, su riferimenti poi rivisti |
| 69a | D20.4 Rifare le due mappe con una regola di decisione (nuova) | W7 | misura | D20.3 | Su richiesta | In corso · punteggio e regola |
| 70 | D21.1 Quali errori arrivano al modello | W7 | misura | Nessuna |  | Fatta · PR #162 |
| 71 | D21.2 Varianti di revisione dello stack | W7 | misura | D21.1 | Su richiesta | In corso · controllo degli ingressi |
| 72 | D22.1 Condizioni di un gesto autorizzato | W7 | misura | Nessuna |  | Fatta · PR #163 |
| 73 | D22.2 Navigazione scritta e assistita su app reali | W7 | misura | D22.1, D11.2, D12.2 | Su richiesta | In corso · consegna dei gesti |
| 74 | D22.3 Decidere l’uso della guida IA nell’analisi ordinaria | W7 | decisione | D22.2, D16.2 |  | Da fare |
| 75 | D09.4 Cancelli del motore prima di un nuovo feed | W8 | correzione | D09.2 | Su richiesta |  |
| 76 | D09.3 Avvisi per Go, Maven e NuGet | W8 | estensione | D09.2, D09.4 | Su richiesta |  |
| 77 | D09.5 Avvisi per RubyGems, Composer e pacchetti Debian e Ubuntu | W8 | estensione | D09.3 | Su richiesta |  |
| 78 | D23.1 Blocco all’avvio o barriera di accesso | W8 | estensione | Nessuna | Su richiesta |  |
| 79 | D23.2 Riuso della sessione di test del progetto | W8 | estensione | D23.1, D16.2 |  |  |
| 80 | D24.1 Copertura degli indirizzi variabili | W8 | estensione | Nessuna | Su richiesta |  |
| 81 | D24.2 Connessioni attribuite al punto del codice | W8 | estensione | D24.1, D10.2, D16.2 |  |  |
| 82 | D25.1 Perimetro di acquisizione passiva | W8 | estensione | Nessuna |  |  |
| 83 | D25.2 Isolamento e continuità in caso di guasto | W8 | estensione | D25.1, D10.2, D16.2 | Su richiesta |  |
| 84 | D25.3 Comando esplicito in App e MCP | W8 | estensione | D25.2 |  |  |
| 85 | D25.4 Acquisizione ZAP su consenso, misurata su app reali | W8 | verifica | D25.3, D23.1 | Su richiesta |  |
| 86 | D30.1 Perimetro e regole d'ingaggio dell'analisi white-hat | W8 | decisione | D25.2, D23.1 |  |  |
| 87 | D30.2 Analisi white-hat su app con vulnerabilità note | W8 | misura | D30.1, D10.2 | Su richiesta |  |
| 88 | D30.3 Rilievi white-hat nel rapporto, con la prova che si ripete | W8 | estensione | D30.2, D17.3 |  |  |
| 89 | D12.3 Controlli leggibili per Kivy, Dear PyGui e PyQt5 | W9 | verifica | D12.2 | Su richiesta |  |
| 90 | D12.4 Misure M1–M4 del turno «osserva, agisci, verifica» | W9 | misura | D12.2 | Su richiesta |  |
| 91 | D12.5 Driver AT-SPI: lettore esteso o agent-desktop (M5) | W9 | misura | D12.4 | Su richiesta |  |
| 92 | D22.4 Esplorazione guidata nel passo 7, spenta di default | W9 | correzione | D22.3 | Su richiesta |  |
| 93 | D22.5 Intake di Cua Driver e Playwright MCP | W9 | misura | D22.2 | Su richiesta |  |
| 94 | D27.1 Prima piattaforma per una prova isolata | W9 | decisione | Nessuna | Su richiesta |  |
| 95 | D27.4 Strumenti di prova su dispositivo per la piattaforma scelta | W9 | misura | D27.1 |  |  |
| 96 | D27.2 Prova minima per la piattaforma scelta | W9 | estensione | D27.1, D27.4 |  |  |
| 97 | D27.3 Prova minima eseguita sulla piattaforma scelta | W9 | estensione | D27.2 | Sì |  |
| 98 | D31.1 Modello del metagrafo: prospettive, livelli e incroci | W10 | decisione | D08.3, D20.2 |  |  |
| 99 | D29.1 Modello della mappa del flusso applicativo | W10 | decisione | D31.1, D11.3, D12.2 |  |  |
| 100 | D29.2 Mappa costruita dalle esplorazioni | W10 | estensione | D29.1, D08.3 | Su richiesta |  |
| 101 | D31.2 Livelli logico e dati nello stesso grafo | W10 | estensione | D31.1, D20.4 |  |  |
| 102 | D31.3 Filtro per tipo di flusso, incrocio tecnico e funzionale | W10 | estensione | D31.2 |  |  |
| 103 | D31.4 Schede sui nodi, sintetiche e dettagliate | W10 | estensione | D31.2, D14.2 |  |  |
| 104 | D29.3 Mappa del flusso aperta in una tela nell'App | W10 | estensione | D29.2, D13.2 |  |  |
| 105 | D29.4 Mappa del flusso modificabile e annotata | W10 | estensione | D29.3, D14.2 |  | Parcheggiata il 25 dicembre |
| 106 | D26.1 Lettura locale di un flusso salvato | W11 | estensione | Nessuna |  |  |
| 107 | D26.2 Ripresa della stesura della guida | W11 | estensione | D26.1, D14.2 |  |  |
| 108 | D26.3 Spiegare un singolo rilievo con Mxplain | W11 | estensione | D26.2 |  |  |
| 109 | D26.4 Conservare e riesaminare le decisioni di review | W11 | estensione | D26.3 |  |  |
| 110 | D26.5 Guida esportata come documentazione finale | W11 | estensione | D26.2, D26.3, D16.2 |  |  |

## 4. Etichette

Ogni attività porta quattro etichette fisse (modulo, wave, funzione, perimetro) e, quando serve, altre che dicono a che punto è o che cosa chiede. Sono le stesse nel carico per Ethel.

| Gruppo | Etichette | A che cosa serve |
| --- | --- | --- |
| Modulo | Le 27 del foglio Jira, uguali, più `daodan-mvp`, `daodan-mappa-flusso`, `daodan-whitehat` e `daodan-metagrafo`: l'elenco è nella sezione 5 | Filtrare per area del prodotto. Restano uguali a quelle dei prompt |
| Wave | `w0`, `w1`, `w2`, `w3`, `w4`, `w5`, `w6`, `w7`, `w8`, `w9`, `w10`, `w11` | Vedere solo la wave aperta |
| Funzione | `misura`, `correzione`, `verifica`, `rilascio`, `decisione`, `estensione` | Sapere che tipo di lavoro è prima di aprirla |
| Perimetro | `perimetro-mvp`, `dopo-mvp` | Separare il prodotto minimo dal resto |
| Stato | `pronta`, `in-corso` | Trovare subito che cosa si può lanciare. `pronta` si sposta quando chiudi un'attività |
| Che cosa chiede | `decisione-tua`, `modal`, `modal-su-richiesta` | Vedere dove la sequenza si ferma per te o per una corsa a pagamento |
| Origine | `nuova`, `deep-review`, `sotto-attivita`, `intake` | `nuova`: non era nel foglio Jira. `deep-review`: chiude un rilievo del rapporto. `sotto-attivita`: parte di D03.2. `intake`: valuta un progetto esterno prima di scrivere codice proprio |

Le funzioni:

- Misura: costruisce casi e numeri, non tocca il prodotto.
- Correzione: cambia il prodotto e lascia una prova.
- Verifica: prova un comportamento e corregge solo ciò che fallisce.
- Rilascio: porta una versione fino alla pubblicazione.
- Decisione: chiude con una scelta scritta e la misura che la sostiene.
- Estensione: aggiunge una capacità nuova.

Conteggi: misura 34, correzione 31, estensione 23, verifica 13, decisione 7, rilascio 2. Per wave: W0 4, W1 12, W2 12, W3 13, W4 7, W5 12, W6 5, W7 9, W8 14, W9 9, W10 8, W11 5.

L'etichetta di funzione è una mia classificazione dal titolo e dal prompt di ogni attività: cambiala dove non ti torna.

## 5. Attività per area

Le 110 attività per etichetta di modulo: le 72 del foglio Jira, 13 nate dalla deep review, 23 aggiunte il 20 dicembre su tua richiesta, di cui 4 per l’intake degli strumenti UI e 4 per il metagrafo, e 2 nate dalla misura del passo 4. Le aree 29, 30 e 31 sono nuove. La colonna «Stato dell’area» è quella del tuo foglio.

### 01 Inventario e formati · `daodan-inventario`

Stato dell'area nel foglio: Operativo. Attività: 2, di cui 2 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 7 | D01.1 Casi limite dell’inventario | W1 | misura | Nessuna | Fatta |
| 17 | D01.2 Perimetro e ripetibilità della scansione | W2 | correzione | D01.1, DR-D8 | Fatta · #143 |

### 02 Lettura del codice · `daodan-lettura-codice`

Stato dell'area nel foglio: Operativo. Attività: 2, di cui 2 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 8 | D02.1 Casi di lettura completa e parziale | W1 | misura | Nessuna | Fatta |
| 18 | D02.2 Snapshot incrementale e completo | W2 | correzione | D02.1, D01.1 | Fatta · #143 |

### 03 Riconoscimento dello stack · `daodan-stack`

Stato dell'area nel foglio: Operativo. Attività: 2, di cui 2 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 9 | D03.1 Tecnologie senza regola | W1 | misura | Nessuna | Fatta |
| 19 | D03.2 Riconoscimento nei moduli corretti | W2 | correzione | D03.1 e sotto-attività | Fatta · PR #139, #145, #148, #149, #152 e #153 |

### 04 Moduli e dipendenze · `daodan-moduli`

Stato dell'area nel foglio: Parziale. Attività: 8, di cui 8 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 10 | D04.1 Moduli attesi e rilevati | W1 | misura | Nessuna | Fatta |
| 20 | D04.2 Il passo 4 unico autore di `premap.json` | W2 | correzione | D04.1 | Fatta · #137 |
| 21 | D04.3 Origine e versione delle dipendenze | W2 | correzione | D04.1 | Fatta |
| 22 | D04.4 Selezione degli strumenti dallo stack | W2 | correzione | D03.2, D04.1 | Fatta |
| 23 | D04.5 Monorepo pnpm, Yarn e Bun (nuova) | W2 | correzione | D04.1, D28.2, DR-D7 | Fatta |
| 24 | D04.6 Lettore CI completo (nuova) | W2 | correzione | D28.2, DR-D18 | Fatta · #158 |
| 25 | D04.7 Tre difetti ricorrenti del passo 4 (nuova) | W2 | correzione | D04.1 | Fatta |
| 26 | D04.8 Contratto del passo 4: cinque domande (nuova) | W2 | decisione | D04.1 | Fatta · #155 |

### 05 Collegamento delle chiamate · `daodan-chiamate`

Stato dell'area nel foglio: Operativo. Attività: 2, di cui 2 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 11 | D05.1 Chiamate con destinazione nota | W1 | misura | Nessuna | Fatta |
| 27 | D05.2 Risoluzione delle chiamate e indici parziali | W2 | correzione | D05.1, D02.2 | Fatta · PR #159 |

### 06 Punti di ingresso · `daodan-ingressi`

Stato dell'area nel foglio: Parziale. Attività: 2, di cui 2 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 12 | D06.1 Rotte, eventi e funzioni di ingresso | W1 | misura | Nessuna | Fatta |
| 28 | D06.2 Ingressi riuniti nel passo 6 | W2 | correzione | D06.1, D04.2 | Fatta · #155 |

### 07 Test e avvio in Kiri · `daodan-esecuzione-kiri`

Stato dell'area nel foglio: Parziale. Attività: 9, di cui 9 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 13 | D07.1 Obiettivi del pilota di avvio | W1 | misura | Nessuna | Fatta |
| 30 | D07.2 Gira solo ciò che è approvato | W3 | correzione | D28.2, DR-D3, DR-D14 | Fatta |
| 31 | D07.5 Un solo ambiente per modulo (nuova) | W3 | correzione | D28.2, DR-D21 | Fatta |
| 32 | D07.6 Pacchetti di sistema verificati (nuova) | W3 | correzione | D04.6, DR-D1 | Fatta |
| 33 | D07.7 Prontezza ed esito dell’avvio (nuova) | W3 | correzione | D28.2, DR-D2, DR-D5, DR-D6 | Fatta |
| 34 | D07.8 Requisiti di esecuzione in un solo modello (nuova) | W3 | correzione | D28.2, DR-D9 | Fatta |
| 36 | D07.3 Corsa di base del pilota | W3 | misura | D07.1, D10.2, D04.5 | Fatta |
| 41 | D07.4 Ripetere il pilota e chiudere i blocchi ricorrenti | W3 | verifica | D07.3, D07.2, D07.5–D07.8, D10.3 | Fatta il 22 dicembre · il 24 dicembre 3 suite su 15, 1 avvio verificato su 6 |
| 41a | D07.9 Classificare gli obiettivi aperti del pilota e chiudere le cause comuni (nuova) | W3 | verifica | D07.4, DR-D24 | Fatta il 24 dicembre |

### 08 Grafo e flussi · `daodan-grafo-flussi`

Stato dell'area nel foglio: Parziale. Attività: 4, di cui 4 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 42 | D08.1 Effetti attesi di due flussi reali | W4 | misura | Nessuna | Fatta · PR #162 |
| 43 | D08.2 Ingressi e chiamate uniti con la provenienza | W4 | correzione | D05.2, D06.2 | Fatta |
| 45 | D08.4 Freschezza ed evidenze osservate (nuova) | W4 | correzione | D28.2, DR-D10, DR-D15 | Fatta |
| 46 | D08.3 Dal gesto al risultato | W4 | verifica | D08.1, D08.2, D11.3 | Fatta · 2/2 controlli negativi |

### 09 Sicurezza delle dipendenze · `daodan-sicurezza-dipendenze`

Stato dell'area nel foglio: Parziale. Attività: 5, di cui 2 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 14 | D09.1 Confronto dei tre ecosistemi attivi | W1 | misura | Nessuna | Fatta |
| 49 | D09.2 Inventario allineato al confronto delle versioni | W5 | correzione | D04.3, D09.1, DR-D17 | Fatta · PR #167 |
| 75 | D09.4 Cancelli del motore prima di un nuovo feed (nuova) | W8 | correzione | D09.2 | Da fare |
| 76 | D09.3 Avvisi per Go, Maven e NuGet | W8 | estensione | D09.2, D09.4 | Da fare |
| 77 | D09.5 Avvisi per RubyGems, Composer e pacchetti Debian e Ubuntu (nuova) | W8 | estensione | D09.3 | Da fare |

### 10 Isolamento e rete · `daodan-isolamento-rete`

Stato dell'area nel foglio: Operativo. Attività: 3, di cui 3 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 15 | D10.1 Prove di isolamento e autorizzazione | W1 | misura | Nessuna | Fatta |
| 29 | D10.2 Rifiuto sicuro e ripristino del container | W3 | verifica | D10.1 | Fatta · PR #170 |
| 35 | D10.3 Kiri: memoria e ciclo di vita (nuova) | W3 | correzione | D10.2, DR-D4 | Fatta |

### 11 Web e webview · `daodan-web-webview`

Stato dell'area nel foglio: Parziale. Attività: 3, di cui 3 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 37 | D11.1 Arresti prima della prima schermata | W3 | correzione | D07.7 | Fatta |
| 38 | D11.2 Controlli di Chromium, Electron e Tauri | W3 | verifica | Nessuna | Fatta |
| 44 | D11.3 Gesti e risposte nei due flussi web | W4 | correzione | D11.1, D08.1, DR-D16 | Fatta · 2/2 flussi guidati |

### 12 Desktop Linux · `daodan-desktop-linux`

Stato dell'area nel foglio: Parziale. Attività: 5, di cui 2 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 39 | D12.1 Lettori Tk e AT-SPI dopo il primo gesto | W3 | verifica | Nessuna | Fatta |
| 40 | D12.2 Finestre cambiate e controlli assenti | W3 | correzione | D12.1 | Fatta |
| 89 | D12.3 Controlli leggibili per Kivy, Dear PyGui e PyQt5 (nuova) | W9 | verifica | D12.2 | Da fare |
| 90 | D12.4 Misure M1–M4 del turno «osserva, agisci, verifica» (nuova) | W9 | misura | D12.2 | Da fare |
| 91 | D12.5 Driver AT-SPI: lettore esteso o agent-desktop (M5) (nuova) | W9 | misura | D12.4 | Da fare |

### 13 App e visualizzatore · `daodan-app-viewer`

Stato dell'area nel foglio: Operativo. Attività: 3, di cui 3 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 2 | D13.3 Riapertura del progetto nella finestra Windows | W0 | verifica | D18.1 | Fatta |
| 56 | D13.1 Limite di disposizione dei grafi densi | W5 | misura | Nessuna | Fatta · PR #162 |
| 57 | D13.2 Recupero quando il grafo supera il limite | W5 | correzione | D13.1 | Fatta · PR #163 e #167 |

### 14 File .daodan e cronologia · `daodan-storico-progetto`

Stato dell'area nel foglio: Operativo. Attività: 2, di cui 2 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 52 | D14.1 Continuità delle identità su revisioni reali | W5 | verifica | Nessuna | Fatta · PR #162 |
| 53 | D14.2 Conflitti, note e fonti dopo una nuova analisi | W5 | correzione | D14.1 | Fatta |

### 15 CLI, MCP e Codebase Map · `daodan-mcp-contesto`

Stato dell'area nel foglio: Operativo. Attività: 3, di cui 2 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 54 | D15.1 Compiti comparabili con e senza mappa | W5 | misura | Nessuna | Fatta · PR #162 |
| 55 | D15.2 CLI, MCP e Codebase Map a confronto | W5 | verifica | D15.1 | Fatta |
| 65 | D15.3 Risparmio di token a parità di qualità | W6 | misura | D15.2 | Da fare |

### 16 Protezione dei segreti · `daodan-segreti`

Stato dell'area nel foglio: Parziale. Attività: 4, di cui 4 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 16 | D16.1 Cinque omissioni note dei segreti | W1 | misura | Nessuna | Fatta |
| 50 | D16.2 Formati scoperti nei canali protetti | W5 | correzione | D16.1 | Fatta · PR #162 |
| 50a | D16.4 I valori dati nella conversazione nei canali protetti (nuova) | W5 | verifica | D16.2, DR-D27 | Fatta il 24 dicembre |
| 51 | D16.3 Confronto ripetuto sui progetti etichettati | W5 | verifica | D16.2 | Fatta · 39/40, 0/159 falsi positivi |

### 17 Senior Review · `daodan-senior-review`

Stato dell'area nel foglio: Parziale. Attività: 4, di cui 0 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 61 | D17.1 Due casi di review con difetti noti | W6 | misura | Nessuna | PR #138 unita il 20 dicembre · aspetta la tua risposta sulla prova indipendente |
| 62 | D17.2 Assegnazioni, copertura e costo della review | W6 | misura | D17.1 | Da fare |
| 63 | D17.3 Difetti rilevati con e senza mappa | W6 | misura | D17.2 | Da fare |
| 64 | D17.4 Ruoli e lenti di sicurezza della review misurati (nuova) | W6 | misura | Nessuna | Da fare |

### 18 Pubblicazione · `daodan-release`

Stato dell'area nel foglio: Bloccato. Attività: 3, di cui 3 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 1 | D18.1 Verificare la correzione di `/orders` | W0 | verifica | Nessuna | Fatta |
| 3 | D18.2 Collaudare i due pacchetti | W0 | verifica | D13.3 | Fatta |
| 4 | D18.3 Controllare la pubblicazione | W0 | rilascio | D18.2 | Fatta |

### 19 Piano di avvio con IA · `daodan-piano-ia`

Stato dell'area nel foglio: In prova. Attività: 3, di cui 0 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 66 | D19.1 Piano per modulo sui risultati salvati | W7 | misura | Nessuna | Fatta · PR #162 |
| 67 | D19.2 Piano nativo, piano IA e correzioni a confronto | W7 | misura | D19.1, D07.3, D07.2 | Fatta · tre piani incompleti |
| 68 | D19.3 Decidere se estendere la prova del piano IA | W7 | decisione | D19.2 | Fatta · prova estesa rinviata |

### 20 Mappa automatica con IA · `daodan-mappa-ia`

Stato dell'area nel foglio: In prova. Attività: 4, di cui 2 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 47 | D20.1 Riprodurre le risposte rifiutate dalla mappa | W4 | misura | Nessuna | Fatta · PR #160 |
| 48 | D20.2 Recuperare una risposta non valida | W4 | correzione | D20.1 | Fatta · PR #160 |
| 69 | D20.3 Mappa generata contro due riferimenti indipendenti | W7 | misura | D20.2, D08.2 | Fatta · 11/47 e 0/55 nodi, su riferimenti poi rivisti |
| 69a | D20.4 Rifare le due mappe con una regola di decisione (nuova) | W7 | misura | D20.3 | In corso · punteggio e regola |

### 21 Revisione dello stack con IA · `daodan-verifica-stack-ia`

Stato dell'area nel foglio: In prova. Attività: 2, di cui 0 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 70 | D21.1 Quali errori arrivano al modello | W7 | misura | Nessuna | Fatta · PR #162 |
| 71 | D21.2 Varianti di revisione dello stack | W7 | misura | D21.1 | In corso · controllo degli ingressi |

### 22 Navigazione guidata da IA · `daodan-guida-ui-ia`

Stato dell'area nel foglio: In prova. Attività: 5, di cui 0 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 72 | D22.1 Condizioni di un gesto autorizzato | W7 | misura | Nessuna | Fatta · PR #163 |
| 73 | D22.2 Navigazione scritta e assistita su app reali | W7 | misura | D22.1, D11.2, D12.2 | In corso · consegna dei gesti |
| 74 | D22.3 Decidere l’uso della guida IA nell’analisi ordinaria | W7 | decisione | D22.2, D16.2 | Da fare |
| 92 | D22.4 Esplorazione guidata nel passo 7, spenta di default (nuova) | W9 | correzione | D22.3 | Da fare |
| 93 | D22.5 Intake di Cua Driver e Playwright MCP (nuova) | W9 | misura | D22.2 | Da fare |

### 23 Accessi e credenziali · `daodan-accessi`

Stato dell'area nel foglio: Proposto. Attività: 2, di cui 0 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 78 | D23.1 Blocco all’avvio o barriera di accesso | W8 | estensione | Nessuna | Da fare |
| 79 | D23.2 Riuso della sessione di test del progetto | W8 | estensione | D23.1, D16.2 | Da fare |

### 24 Indirizzi e connessioni · `daodan-connessioni`

Stato dell'area nel foglio: Parziale. Attività: 2, di cui 0 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 80 | D24.1 Copertura degli indirizzi variabili | W8 | estensione | Nessuna | Da fare |
| 81 | D24.2 Connessioni attribuite al punto del codice | W8 | estensione | D24.1, D10.2, D16.2 | Da fare |

### 25 Scansione passiva ZAP · `daodan-zap-passivo`

Stato dell'area nel foglio: In prova. Attività: 4, di cui 0 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 82 | D25.1 Perimetro di acquisizione passiva | W8 | estensione | Nessuna | Da fare |
| 83 | D25.2 Isolamento e continuità in caso di guasto | W8 | estensione | D25.1, D10.2, D16.2 | Da fare |
| 84 | D25.3 Comando esplicito in App e MCP | W8 | estensione | D25.2 | Da fare |
| 85 | D25.4 Acquisizione ZAP su consenso, misurata su app reali (nuova) | W8 | verifica | D25.3, D23.1 | Da fare |

### 26 Guida del progetto e Mxplain · `daodan-guida-mxplain`

Stato dell'area nel foglio: Proposto. Attività: 5, di cui 0 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 106 | D26.1 Lettura locale di un flusso salvato | W11 | estensione | Nessuna | Da fare |
| 107 | D26.2 Ripresa della stesura della guida | W11 | estensione | D26.1, D14.2 | Da fare |
| 108 | D26.3 Spiegare un singolo rilievo con Mxplain | W11 | estensione | D26.2 | Da fare |
| 109 | D26.4 Conservare e riesaminare le decisioni di review | W11 | estensione | D26.3 | Da fare |
| 110 | D26.5 Guida esportata come documentazione finale (nuova) | W11 | estensione | D26.2, D26.3, D16.2 | Da fare |

### 27 Piattaforme native e terminale · `daodan-piattaforme-native`

Stato dell'area nel foglio: Differito. Attività: 4, di cui 0 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 94 | D27.1 Prima piattaforma per una prova isolata | W9 | decisione | Nessuna | Da fare |
| 95 | D27.4 Strumenti di prova su dispositivo per la piattaforma scelta (nuova) | W9 | misura | D27.1 | Da fare |
| 96 | D27.2 Prova minima per la piattaforma scelta | W9 | estensione | D27.1, D27.4 | Da fare |
| 97 | D27.3 Prova minima eseguita sulla piattaforma scelta (nuova) | W9 | estensione | D27.2 | Da fare |

### 28 Prodotto minimo · `daodan-mvp`

Stato dell'area nel foglio: Nuova. Attività: 6, di cui 6 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 5 | D28.1 Scheda del prodotto minimo (nuova) | W1 | misura | Nessuna | Fatta |
| 6 | D28.2 Inventario dei rilievi aperti (nuova) | W1 | misura | Nessuna | Fatta |
| 58 | D28.3 Semplificazione (nuova) | W5 | correzione | Cancello W2, D07.9, DR-D17, DR-D22 | Fatta il 24 dicembre |
| 59 | D28.4 Governo e orchestrazione (nuova) | W5 | correzione | D10.3, DR-D12, DR-D22 | Fatta |
| 59a | D28.6 Misurare la candidata al rilascio (nuova) | W5 | misura | D07.9, D28.3, DR-D25, DR-D28 | Fatta il 24 dicembre · `fa44b825f` |
| 60 | D28.5 Release del prodotto minimo (nuova) | W5 | rilascio | Tutte le attività W0–W5 | Fatta · [v0.1.0](https://github.com/acaprino/daodan/releases/tag/v0.1.0) |

### 29 Mappa del flusso applicativo · `daodan-mappa-flusso`

Stato dell'area nel foglio: Nuova. Attività: 4, di cui 0 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 99 | D29.1 Modello della mappa del flusso applicativo (nuova) | W10 | decisione | D31.1, D11.3, D12.2 | Da fare |
| 100 | D29.2 Mappa costruita dalle esplorazioni (nuova) | W10 | estensione | D29.1, D08.3 | Da fare |
| 104 | D29.3 Mappa del flusso aperta in una tela nell'App (nuova) | W10 | estensione | D29.2, D13.2 | Da fare |
| 105 | D29.4 Mappa del flusso modificabile e annotata (nuova) | W10 | estensione | D29.3, D14.2 | Parcheggiata il 25 dicembre |

### 30 Analisi white-hat · `daodan-whitehat`

Stato dell'area nel foglio: Nuova. Attività: 3, di cui 0 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 86 | D30.1 Perimetro e regole d'ingaggio dell'analisi white-hat (nuova) | W8 | decisione | D25.2, D23.1 | Da fare |
| 87 | D30.2 Analisi white-hat su app con vulnerabilità note (nuova) | W8 | misura | D30.1, D10.2 | Da fare |
| 88 | D30.3 Rilievi white-hat nel rapporto, con la prova che si ripete (nuova) | W8 | estensione | D30.2, D17.3 | Da fare |

### 31 Metagrafo a prospettive e livelli · `daodan-metagrafo`

Stato dell'area nel foglio: Nuova. Attività: 4, di cui 0 nel prodotto minimo.

| N. | Attività | Wave | Funzione | Viene dopo | Stato |
| --- | --- | --- | --- | --- | --- |
| 98 | D31.1 Modello del metagrafo: prospettive, livelli e incroci (nuova) | W10 | decisione | D08.3, D20.2 | Da fare |
| 101 | D31.2 Livelli logico e dati nello stesso grafo (nuova) | W10 | estensione | D31.1, D20.4 | Da fare |
| 102 | D31.3 Filtro per tipo di flusso, incrocio tecnico e funzionale (nuova) | W10 | estensione | D31.2 | Da fare |
| 103 | D31.4 Schede sui nodi, sintetiche e dettagliate (nuova) | W10 | estensione | D31.2, D14.2 | Da fare |

## 6. W0 · Si pubblica

Il [collaudo di W0](../../../benchmarks/minimum-product/w0.md) riguarda la versione 0.0.7.
La pre-release `dev-791769c` e la [release su main](https://github.com/acaprino/daodan/releases/tag/v0.0.7)
hanno gli stessi sorgenti. I controlli del 24 dicembre usano quei pacchetti già pubblicati.
Il rilascio del prodotto minimo resta in D28.5.

**Cancello di uscita.** Su GitHub c’è una release con wheel e zip Windows della stessa versione, scaricabili, e il test di release è verde.

| Attività | Etichetta | Dipende da | Sblocca |
| --- | --- | --- | --- |
| D18.1 Verificare la correzione di `/orders` | `daodan-release` | Nessuna | D13.3 |
| D13.3 Riapertura del progetto nella finestra Windows | `daodan-app-viewer` | D18.1 | D18.2 |
| D18.2 Collaudare i due pacchetti | `daodan-release` | D13.3 | D18.3 |
| D18.3 Controllare la pubblicazione | `daodan-release` | D18.2 | W5, D28.5 |

**W0 chiusa il 24 dicembre 2026 · 4 su 4.** I prompt delle quattro schede descrivono il lavoro previsto in origine.

### 1 · D18.1 · Verificare la correzione di /orders nel flusso di release

| Campo | Valore |
| --- | --- |
| Numero | 1 di 110 (prodotto minimo: 1–60) |
| Wave | W0 · Si pubblica |
| Area | 18 Pubblicazione |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Etichette | `daodan-release`, `w0`, `verifica`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D13.3 |
| Corsa a pagamento | No |
| Stato al 24 dicembre | Fatta. La [corsa su develop](https://github.com/acaprino/daodan/actions/runs/50874371929) include la correzione di `/orders` e supera tutti e quattro i job. |
| Nel foglio Jira | Sì: livello 1, priorità Highest |

**Obiettivo.** Dimostrare che il test di release del viewer passa su develop, oppure correggerlo.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `.github/workflows/release.yml`
- `viewer/test/browser.mjs`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D18.1, wave W0. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: compila e prova solo GitHub Actions.

Obiettivo: dimostrare che il test di release del viewer passa su develop, oppure correggerlo.

Contesto: il job «wheel / build» di .github/workflows/release.yml è fallito tre volte su main (18 e 19 dicembre 2026) in `npm run test:ui`, file viewer/test/browser.mjs, con un timeout di 8 secondi in attesa di «/orders» nella tabella «Punti di ingresso». Il commit 82a0cbdd su develop sposta il controllo dopo la fine del passo e non è mai passato dal flusso di release.

Lavoro: avvia release.yml su develop con workflow_dispatch e leggi la corsa. Pubblica una pre-release dev-<commit>: è previsto. Se un job fallisce, trova la causa nel log, correggila in un ramo breve da develop con PR verso develop e ripeti la corsa.

Fuori perimetro: cambi di versione, tag, merge in main.

Fatto quando: una corsa di release.yml su develop è verde in tutti i job. Riporta il link.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Una corsa di release.yml su develop è verde in tutti i job
- [x] [Esito del test nel browser](https://github.com/acaprino/daodan/actions/runs/50874371929/job/157029577942)

**Scheda originale del foglio Jira.** Titolo: Verificare la correzione di /orders nel flusso Release. Bloccata da: Nessuno. Sblocca: D13.3.

- Lavoro richiesto: Controllare la presenza del commit 82a0cbdd7 su develop. Verificare su GitHub Actions la sequenza completa delle sei viste e il passaggio a Punti di ingresso. Correggere eventuali regressioni in develop.
- Criteri di accettazione: Il test Playwright trova /orders dopo il completamento del passo. I processi di creazione della wheel e dello ZIP Windows terminano con successo. Allegare il collegamento alla corsa.

### 2 · D13.3 · Controllare la riapertura del progetto nella finestra Windows

| Campo | Valore |
| --- | --- |
| Numero | 2 di 110 (prodotto minimo: 1–60) |
| Wave | W0 · Si pubblica |
| Area | 13 App e visualizzatore |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Etichette | `daodan-app-viewer`, `w0`, `verifica`, `perimetro-mvp` |
| Viene dopo | D18.1 Verificare la correzione di `/orders`: serve «pacchetto Windows della prova di rilascio» |
| Sblocca | D18.2 |
| Corsa a pagamento | No |
| Stato al 24 dicembre | Fatta. La [prova su Windows](https://github.com/acaprino/daodan/actions/runs/51536913466) recupera lo stesso progetto con un solo server sostitutivo. Tutte le sei viste si aprono prima e dopo. |
| Nel foglio Jira | Sì: livello 2, priorità Highest |

**Obiettivo.** Sapere se, nello zip Windows della corsa verde di D18.1, la finestra riapre il progetto selezionato dopo il riavvio del server locale.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `apps/desktop/src-tauri/`
- `tests/test_daodan_desktop.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D13.3, wave W0. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale.

Obiettivo: sapere se, nello zip Windows della corsa verde di D18.1, la finestra riapre il progetto selezionato dopo il riavvio del server locale.

Contesto: dalla 0.0.5 l'app desktop (apps/desktop/src-tauri) riapre il progetto dopo il riavvio del server nella stessa finestra. Il job Windows della release esegue tests/test_daodan_desktop.py sul pacchetto.

Lavoro: leggi nel log del job Windows quali casi di tests/test_daodan_desktop.py sono girati. Se la riapertura non è coperta, aggiungi il caso al test e fai ripetere la corsa di release su develop. Scrivi poi, in al più cinque passi, la prova manuale che il proprietario fa sul suo PC con lo zip.

Fuori perimetro: modifiche alla shell di Sigrid; ciò che manca alla shell si segnala.

Fatto quando: il test copre riapertura del progetto giusto e assenza di un secondo server, la corsa è verde, e la prova manuale è scritta.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Il test copre riapertura del progetto giusto e assenza di un secondo server, la corsa è verde, e la prova manuale è scritta

**Prova manuale facoltativa con lo ZIP della 0.0.7**

1. Estrai lo ZIP in una cartella vuota e apri `Daodan.exe`.
2. In Analisi apri un file `.daodan` già salvato. Annota il nome in «File aperto» e controlla il grafo.
3. In Gestione attività individua il solo `python.exe` figlio di Daodan. Verifica il percorso `Daodan\runtime\python.exe` e la riga di comando `-m daodan app --desktop`. Se è ambiguo, fermati.
4. Termina solo quel processo, lasciando aperta la finestra. Attendi che Daodan mostri di nuovo il progetto.
5. Verifica lo stesso file e grafo, nessuna nuova analisi e un solo server della finestra con un nuovo PID.

**Scheda originale del foglio Jira.** Titolo: Controllare la riapertura del progetto nella finestra Windows. Bloccata da: D18.1. Sblocca: D18.2.

- Lavoro richiesto: Verificare l’avvio della finestra, il riavvio controllato del server locale e il recupero del progetto selezionato sul pacchetto di prova.
- Criteri di accettazione: Il progetto riaperto è quello selezionato. Nessun doppio server resta attivo. Il rapporto indica versione del pacchetto e stato delle sei viste.

### 3 · D18.2 · Collaudare i due pacchetti della stessa revisione

| Campo | Valore |
| --- | --- |
| Numero | 3 di 110 (prodotto minimo: 1–60) |
| Wave | W0 · Si pubblica |
| Area | 18 Pubblicazione |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Etichette | `daodan-release`, `w0`, `verifica`, `perimetro-mvp` |
| Viene dopo | D13.3 Riapertura del progetto nella finestra Windows: serve «prova di riapertura sul pacchetto Windows della stessa revisione» |
| Sblocca | D18.3 |
| Corsa a pagamento | No |
| Stato al 24 dicembre | Fatta. La [wheel e lo ZIP di dev-791769c](../../../benchmarks/minimum-product/w0.md#package-checks-on-24-december-2026) aprono e recuperano la mappa senza eseguire il progetto. |
| Nel foglio Jira | Sì: livello 3, priorità Highest |

**Obiettivo.** Provare che wheel e zip Windows della pre-release dev-<commit> prodotta in D18.1 e D13.3 sono installabili e coerenti.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `examples/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D18.2, wave W0. AGENTS.md e CLAUDE.md prevalgono su questo testo. Non compilare nulla: usa solo i pacchetti già costruiti dalla corsa.

Obiettivo: provare che wheel e zip Windows della pre-release dev-<commit> prodotta in D18.1 e D13.3 sono installabili e coerenti.

Lavoro: scarica i due pacchetti dalla pre-release. Installa la wheel in un ambiente Python pulito, controlla la versione che riporta, avvia la CLI e apri una mappa salvata di examples/ (un file .daodan). Verifica che aprire il file non avvii il progetto analizzato. Per lo zip Windows controlla nome, versione e contenuto (Daodan.exe, runtime/), e lascia al proprietario l'avvio sul suo PC con i passi di D13.3.

Fatto quando: i due pacchetti riportano la stessa versione, la CLI apre la mappa, e ogni controllo ha il comando e l'esito scritti.

Chiudi con: corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I due pacchetti riportano la stessa versione, la CLI apre la mappa, e ogni controllo ha il comando e l'esito scritti

**Scheda originale del foglio Jira.** Titolo: Collaudare i due pacchetti della stessa revisione. Bloccata da: D13.3. Sblocca: D18.3.

- Lavoro richiesto: Verificare installazione pulita della wheel, avvio della CLI e apertura di una mappa salvata dalla finestra Windows. Usare gli artefatti della medesima corsa.
- Criteri di accettazione: I due pacchetti riportano la versione prevista. L’apertura del file non avvia il progetto e le verifiche di riapertura sono superate.

### 4 · D18.3 · Controllare la pubblicazione dopo il passaggio a main

| Campo | Valore |
| --- | --- |
| Numero | 4 di 110 (prodotto minimo: 1–60) |
| Wave | W0 · Si pubblica |
| Area | 18 Pubblicazione |
| Funzione | Rilascio: porta una versione fino alla pubblicazione |
| Etichette | `daodan-release`, `w0`, `rilascio`, `perimetro-mvp` |
| Viene dopo | D18.2 Collaudare i due pacchetti: serve «collaudo dei pacchetti superato» |
| Sblocca | W5, D28.5 |
| Corsa a pagamento | No |
| Stato al 24 dicembre | Fatta. La [corsa su main](https://github.com/acaprino/daodan/actions/runs/50876202023) ha pubblicato [v0.0.7](https://github.com/acaprino/daodan/releases/tag/v0.0.7). Verificati tag, note, versione e impronte dei due download. |
| Nel foglio Jira | Sì: livello 4, priorità Highest |

**Obiettivo.** Una release pubblicata su GitHub con tag, note, wheel e zip della stessa versione.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `CHANGELOG.md`
- `.github/scripts/release.mjs`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D18.3, wave W0. AGENTS.md e CLAUDE.md prevalgono su questo testo.

Obiettivo: una release pubblicata su GitHub con tag, note, wheel e zip della stessa versione.

Contesto: main cambia solo con la pull request develop → main, aperta e unita dal proprietario con un merge commit. Il controllo «version and changelog» la rifiuta senza la sezione di CHANGELOG.md. L'ultima release pubblicata è v0.0.3; i file sono alla 0.0.6.

Lavoro: prepara per il proprietario le prove di D18.1, D13.3 e D18.2 e controlla che versione e CHANGELOG.md siano pronti. Dopo il merge fatto dal proprietario, leggi la corsa di release su main e la pagina Releases.

Fuori perimetro: non unire, non creare tag o release, non cambiare versione se non con `node .github/scripts/release.mjs bump` su develop e solo se il proprietario lo chiede.

Fatto quando: la pagina Releases mostra tag, note, wheel e zip della stessa versione, scaricabili, con il link alla corsa.

Chiudi con: corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] La pagina Releases mostra tag, note, wheel e zip della stessa versione, scaricabili, con il link alla corsa

**Scheda originale del foglio Jira.** Titolo: Controllare la pubblicazione dopo il passaggio a main. Bloccata da: D18.2. Sblocca: Nessuna.

- Lavoro richiesto: Preparare le evidenze per il proprietario che gestisce versione, note e PR da develop a main. Dopo il merge autorizzato verificare il flusso automatico e gli allegati pubblici.
- Criteri di accettazione: La pagina GitHub Releases mostra tag, note, wheel e ZIP della stessa versione. I pacchetti sono scaricabili e il registro indica commit e corsa. Nessun tag viene creato a mano.

## 7. W1 · Metro e misura di base

**Chiusa il 21 dicembre 2026.** La [PR #140](https://github.com/acaprino/daodan/pull/140) ha portato in `develop` le misure e i controlli senza modifiche a `daodan/`. Le [soglie](../../../benchmarks/minimum-product/README.md#decision-rule) valgono per i confronti successivi. Le tre fonti private di D09.1 e i tre archivi binari di D16.1 restano da correggere in W5.

**Cancello di uscita.** La scheda del prodotto minimo è nel repository con le regole di decisione; la misura di base dei passi 1–6, del passo 9 e dei segreti è pubblicata; ogni rilievo aperto della deep review ha una wave.

| Attività | Etichetta | Dipende da | Sblocca |
| --- | --- | --- | --- |
| D28.1 Scheda del prodotto minimo | `daodan-mvp` | Nessuna | Tutte le misure, D28.5 |
| D28.2 Inventario dei rilievi aperti | `daodan-mvp` | Nessuna | D04.5, D04.6, D07.5–D07.8, D08.4, D10.3 |
| D01.1 Casi limite dell’inventario | `daodan-inventario` | Nessuna | D01.2, D02.2 |
| D02.1 Casi di lettura completa e parziale | `daodan-lettura-codice` | Nessuna | D02.2 |
| D03.1 Tecnologie senza regola | `daodan-stack` | Nessuna | D03.2 |
| D04.1 Moduli attesi e rilevati | `daodan-moduli` | Nessuna | D04.2–D04.5 |
| D05.1 Chiamate con destinazione nota | `daodan-chiamate` | Nessuna | D05.2 |
| D06.1 Rotte, eventi e funzioni di ingresso | `daodan-ingressi` | Nessuna | D06.2 |
| D07.1 Obiettivi del pilota di avvio | `daodan-esecuzione-kiri` | Nessuna | D07.3 |
| D09.1 Confronto dei tre ecosistemi attivi | `daodan-sicurezza-dipendenze` | Nessuna | D09.2 |
| D10.1 Prove di isolamento e autorizzazione | `daodan-isolamento-rete` | Nessuna | D10.2 |
| D16.1 Cinque omissioni note dei segreti | `daodan-segreti` | Nessuna | D16.2 |

Ogni prompt di questa wave inizia con le stesse quattro regole, riportate una volta qui e ripetute in testa a ciascuno: le regole del repository prevalgono, niente build o test locali, nessuna corsa Modal avviata dall’agente, nessuna modifica a `daodan/`.

Le schede seguono l'ordine della sequenza unica.

### 5 · D28.1 · Scrivere la scheda del prodotto minimo

| Campo | Valore |
| --- | --- |
| Numero | 5 di 110 (prodotto minimo: 1–60) |
| Wave | W1 · Metro e misura di base |
| Area | 28 Prodotto minimo |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-mvp`, `w1`, `misura`, `perimetro-mvp`, `nuova` |
| Viene dopo | Nessuna |
| Sblocca | Tutte le misure, D28.5 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | Fatta. [Scheda e selezione](../../../benchmarks/minimum-product/README.md) su 234 dei 238 progetti. Fissata la soglia di zero false certezze sulle 20 chiamate per ciascuna fase da W2 a W4. Le [soglie per famiglia](../../../benchmarks/minimum-product/README.md#w2-thresholds) conservano i risultati corretti e indicano i difetti da eliminare. |
| Nel foglio Jira | No: attività nuova, nata dai rilievi della deep review |

**Obiettivo.** Una scheda che dice, con misure ripetibili, quando Daodan è un prodotto minimo.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/`
- `docs/technology-support.md`
- `benchmarks/README.md`
- `examples/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D28.1, wave W1, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Nessuna corsa Modal: prepara il comando e fermati. Non modificare daodan/.

Obiettivo: una scheda che dice, con misure ripetibili, quando Daodan è un prodotto minimo.

Perimetro del prodotto: Python, JavaScript, TypeScript, Rust, C#, Java, Kotlin, Go, C, C++; interfacce web, Electron, Tauri su Linux, desktop Linux con Tk, Qt 6, GTK; avvisi npm, PyPI, crates.io (docs/technology-support.md).

Prepara la scheda in benchmarks/minimum-product/ secondo benchmarks/README.md. Scegli fra i 238 casi di examples/ l'insieme fisso nel perimetro con il criterio scritto prima della scelta. Per ciascuna delle cinque promesse indica la misura, la fonte del valore atteso e il benchmark che la produce. Mantieni la soglia di zero false certezze sul campione di D05.1. Fissa le altre soglie a fine W1 sulla misura di base, prima di ogni correzione.

Fuori perimetro: nuove misure eseguite, modifiche a examples/ (solo con l'agente reference-intake).

Fatto quando: il README elenca casi, misure e regole; ogni misura rimanda a un file esistente o a un'attività di W1 che lo crea; benchmarks/README.md ha la nuova riga.

Chiudi con: modifiche, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Il README elenca casi, misure e regole
- [x] Ogni misura rimanda a un file esistente o a un'attività di W1 che lo crea
- [x] Benchmarks/README.md ha la nuova riga
- [x] La scheda distingue copertura e false certezze sulle stesse 20 chiamate in W2, W3 e W4
- [x] Le cinque promesse hanno soglie misurabili per i confronti successivi a W1

### 6 · D28.2 · Inventariare i rilievi aperti della deep review

| Campo | Valore |
| --- | --- |
| Numero | 6 di 110 (prodotto minimo: 1–60) |
| Wave | W1 · Metro e misura di base |
| Area | 28 Prodotto minimo |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-mvp`, `w1`, `misura`, `perimetro-mvp`, `nuova`, `deep-review` |
| Viene dopo | Nessuna |
| Sblocca | D04.5, D04.6, D07.5–D07.8, D08.4, D10.3 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | Fatta. [Inventario](../../../benchmarks/minimum-product/findings.md) di 92 xfail, 21 con Kiri, e delle 23 decisioni. Gli asterischi distinguono le 53 assegnazioni proposte. |
| Nel foglio Jira | No: attività nuova, nata dai rilievi della deep review |

**Obiettivo.** Sapere quali rilievi della deep review del 13 dicembre 2026 sono ancora aperti e in quale wave si chiudono.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/`
- `tests/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D28.2, wave W1, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Non modificare daodan/ né i test.

Obiettivo: sapere quali rilievi della deep review del 13 dicembre 2026 sono ancora aperti e in quale wave si chiudono.

Contesto: i 13 file tests/test_findings_*.py tengono un test `xfail(strict=True)` per ogni rilievo aperto; il motivo nomina il rilievo (F1–F18) e il riferimento (R1–R4). Il rapporto, con gli interventi I0–I12 e le decisioni D1–D23 del proprietario, è nel repository: docs/plans/prodotto-minimo/fonti/rapporto-deep-review-daodan.md. Se non lo hai, chiedilo.

Lavoro: elenca ogni test xfail con file, rilievo, intervento, area e wave del piano (W2 struttura: F3, F7, F12, F13; W3 esecuzione: F2, F4, F5, F6, F11, F15; W4 flussi: F8, F9; W5 qualità: F14, F16, F17; dopo: F10). Segna quali chiedono Kiri. Per le decisioni D1–D23 indica quali hanno già una risposta scritta e dove. Scrivi il risultato in benchmarks/minimum-product/findings.md.

Fatto quando: ogni xfail ha una riga; i conteggi per rilievo tornano con una ricerca nel repository che riporti; le decisioni senza risposta sono elencate per wave.

Chiudi con: modifiche, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Ogni xfail ha una riga
- [x] I conteggi per rilievo tornano con una ricerca nel repository che riporti
- [x] Le decisioni senza risposta sono elencate per wave

### 7 · D01.1 · Fissare i casi limite dell’inventario

| Campo | Valore |
| --- | --- |
| Numero | 7 di 110 (prodotto minimo: 1–60) |
| Wave | W1 · Metro e misura di base |
| Area | 01 Inventario e formati |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-inventario`, `w1`, `misura`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D01.2, D02.2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | Fatta. I 14 casi di inventario corrispondono alle attese, comprese le dieci varianti controllate. [Prove](../../../benchmarks/minimum-product/README.md). |
| Nel foglio Jira | Sì: livello 1, priorità Low |

**Obiettivo.** Un insieme di casi con esito atteso per il passo 1 (docs/architecture/steps/01-list-files.md, daodan/core/file_inventory.py).

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/`
- `docs/architecture/steps/01-list-files.md`
- `daodan/core/file_inventory.py`
- `examples/`
- `docs/reference/reference-corpus.md`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D01.1, wave W1, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Non modificare daodan/.

Obiettivo: un insieme di casi con esito atteso per il passo 1 (docs/architecture/steps/01-list-files.md, daodan/core/file_inventory.py).

Lavoro: fra i casi di examples/ scelti in D28.1, trova esempi di file ignorati da Git, generati, vendored, illeggibili e con estensione ambigua. Aggiungi una configurazione privata con valori finti. Per ogni percorso scrivi esito atteso, motivo e revisione del progetto, letti dal sorgente e mai dall'uscita di Daodan. Rispetta la scelta già presa: una cartella di dipendenze o di build si legge solo se Git vi traccia un file e non è vendored.

Fuori perimetro: correzioni al passo 1 (D01.2). Le aggiunte a examples/ seguono docs/reference/reference-corpus.md.

Fatto quando: i casi stanno accanto alla scheda di D28.1, senza valori privati veri, e un confronto con l'inventario prodotto è pronto come test o driver.

Chiudi con: modifiche, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I casi stanno accanto alla scheda di D28.1, senza valori privati veri, e un confronto con l'inventario prodotto è pronto come test o driver

**Scheda originale del foglio Jira.** Titolo: Fissare i casi limite dell’inventario. Bloccata da: Nessuno. Sblocca: D01.2, D02.2.

- Lavoro richiesto: Selezionare nei riferimenti esempi di file ignorati, generati, rinominati, illeggibili e con estensione ambigua. Includere una configurazione privata fittizia.
- Criteri di accettazione: Ogni percorso ha un esito atteso, il motivo e la revisione del progetto. I riferimenti non contengono valori privati.

### 8 · D02.1 · Definire i casi di lettura completa e parziale

| Campo | Valore |
| --- | --- |
| Numero | 8 di 110 (prodotto minimo: 1–60) |
| Wave | W1 · Metro e misura di base |
| Area | 02 Lettura del codice |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-lettura-codice`, `w1`, `misura`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D02.2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | Fatta. Prima misura 19/21. Corretta l’attesa per le funzioni libere C++ e aggiunti i metodi di classe, 23 letture su 23 corrispondono al contratto. [Prove](../../../benchmarks/minimum-product/README.md). |
| Nel foglio Jira | Sì: livello 1, priorità Low |

**Obiettivo.** Casi con simboli attesi per il passo 2 (docs/architecture/steps/02-read-code.md, daodan/core/languages/).

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/`
- `docs/architecture/steps/02-read-code.md`
- `daodan/core/languages/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D02.1, wave W1, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Non modificare daodan/.

Obiettivo: casi con simboli attesi per il passo 2 (docs/architecture/steps/02-read-code.md, daodan/core/languages/).

Lavoro: per ogni linguaggio del perimetro scegli un file con chiamate risolvibili e uno con sintassi incompleta; aggiungi un caso SQL o PL/SQL. Annota dal sorgente i simboli attesi, quelli fuori dal perimetro del lettore e il motivo di una lettura parziale. Il lettore usa tree-sitter: non proporre espressioni regolari.

Fuori perimetro: correzioni ai lettori (D02.2).

Fatto quando: ogni caso distingue atteso, fuori perimetro e parziale, e il confronto con lo snapshot è pronto come test o driver.

Chiudi con: modifiche, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Ogni caso distingue atteso, fuori perimetro e parziale, e il confronto con lo snapshot è pronto come test o driver

**Scheda originale del foglio Jira.** Titolo: Definire i casi di lettura completa e parziale. Bloccata da: Nessuno. Sblocca: D02.2.

- Lavoro richiesto: Scegliere esempi con chiamate risolvibili, sintassi incompleta e SQL o PL/SQL. Annotare i simboli attesi direttamente dal sorgente.
- Criteri di accettazione: Ogni caso distingue i simboli attesi, quelli fuori dal perimetro del lettore e la ragione di una lettura parziale.

### 9 · D03.1 · Classificare le tecnologie senza regola

| Campo | Valore |
| --- | --- |
| Numero | 9 di 110 (prodotto minimo: 1–60) |
| Wave | W1 · Metro e misura di base |
| Area | 03 Riconoscimento dello stack |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-stack`, `w1`, `misura`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D03.2 |
| Corsa a pagamento | No |
| Stato | 20 dicembre 2026 · Fatta. Audit statico pubblicato in `d9a5dfe68`. |
| Nel foglio Jira | Sì: livello 1, priorità Low |

**Obiettivo.** Una tabella che dice, per ogni tecnologia del perimetro, se Daodan la riconosce davvero nei progetti di riferimento.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/`
- `stack-analyzer/`
- `daodan/core/stack_analyser.py`
- `daodan/data/service-registry.json`
- `.claude/agents/stack-catalog.md`
- `examples/`
- `docs/reference/stack-catalog.md`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D03.1, wave W1, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Non modificare daodan/ né stack-analyzer/.

Obiettivo: una tabella che dice, per ogni tecnologia del perimetro, se Daodan la riconosce davvero nei progetti di riferimento.

Contesto: il passo 3 usa Stack Analyzer (stack-analyzer/, daodan/core/stack_analyser.py, daodan/data/service-registry.json). Segui il profilo .claude/agents/stack-catalog.md. Ogni caso di examples/ ha `frameworks` e `services` attesi in expected.json. La pagina docs/reference/stack-catalog.md pubblica la copertura dichiarata.

Lavoro: confronta registro, regole di riconoscimento e valori attesi dei casi scelti in D28.1. Per ogni tecnologia indica: solo nel registro, con regola, riconosciuta nei casi reali, con lettore dedicato, riconosciuta male. Per le mancanti cita l'indizio ufficiale e i casi interessati. Ordina per numero di casi.

Fuori perimetro: nuove regole (D03.2). Una tecnologia vista in un solo caso resta una lacuna.

Fatto quando: la tabella è un file CSV o JSON accanto alla scheda, rigenerabile con un comando che riporti.

Chiudi con: modifiche, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] La matrice JSON è rigenerabile con il comando documentato.

**Esito.** L’[audit statico](../../../benchmarks/stack-coverage/README.md) copre 238 progetti e 1.880 moduli. D03.2 verifica il riconoscimento effettivo a partire da 126 tecnologie.

**Scheda originale del foglio Jira.** Titolo: Classificare le tecnologie prive di regola. Bloccata da: Nessuno. Sblocca: D03.2.

- Lavoro richiesto: Confrontare il registro con le regole di Stack Analyzer e con le tecnologie dichiarate dai progetti di riferimento. Separare le voci solo descrittive.
- Criteri di accettazione: La tabella riporta tecnologia, indizio ufficiale, progetti interessati e distinzione tra riconoscimento e lettore dedicato.

### 10 · D04.1 · Misurare moduli attesi e rilevati

| Campo | Valore |
| --- | --- |
| Numero | 10 di 110 (prodotto minimo: 1–60) |
| Wave | W1 · Metro e misura di base |
| Area | 04 Moduli e dipendenze |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-moduli`, `w1`, `misura`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D04.2–D04.5, D04.7, D04.8 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Fatta. Chiusa dalla pull request 134: il benchmark `benchmarks/module-discovery/` è su `develop` dal commit `9024a516` e la corsa è stata eseguita. Resta aperta la ripetibilità su polar, dove due corse su tre si sono fermate al limite di tempo. |
| Nel foglio Jira | Sì: livello 1, priorità Medium |

**Obiettivo.** La misura di base del passo 4 contro i riferimenti, caso per caso.

**Contesto e note.**

**Esito della misura.** È su `develop` dal commit `9024a516` (pull request 134), in `benchmarks/module-discovery/`: 15 casi del corpus, tre corse per caso, 26 test del confronto. Con tutti gli strumenti in Kiri (`full`, 45 corse su Modal al commit `5c46b2bf`): unità con precisione 73% e richiamo 79%, file assegnati bene 81%, legami con precisione 84% e richiamo 57%, nessun doppione. È ripetibile su 14 casi su 15: su polar due corse su tre si sono fermate al limite di 3.600 secondi. Con i soli lettori, prima del container (`fast`): richiamo delle unità 33%. Le 21 cause sono in `benchmarks/module-discovery/results/causes.md`. Prima della misura una seconda lettura alla cieca ha corretto 97 punti in 12 casi di `examples/`.

**Che cosa ne segue.** D04.5 è la causa con più perdite (C02). D04.7 raccoglie i tre difetti che ricorrono in due casi. D04.8 porta a te cinque domande di contratto. Le cause viste in un solo caso restano lacune con la causa, per la regola 2 del benchmark. D04.2 si chiude rifacendo questa misura su `develop`.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/`
- `docs/architecture/steps/04-find-modules.md`
- `daodan/core/premap/`
- `daodan/core/modules.py`
- `examples/`
- `tests/references/`
- `benchmarks/`
- `benchmarks/module-discovery/`
- `benchmarks/module-discovery/results/causes.md`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D04.1, wave W1, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Nessuna corsa Modal: prepara il comando e fermati. Non modificare daodan/.

Obiettivo: la misura di base del passo 4 contro i riferimenti, caso per caso.

Contesto: il passo 4 (docs/architecture/steps/04-find-modules.md, daodan/core/premap/, daodan/core/modules.py) scrive premap.json. Ogni caso di examples/ ha già le unità attese in expected.json (`units`, `workspace`, `toolchains`, `dependencies`) e in graph.json (`modules`, `module_edges`), scritte senza leggere l'uscita di Daodan. Gli strumenti di build dei progetti girano solo in Kiri.

Lavoro: scrivi il confronto fra premap.json e i riferimenti sui casi di D28.1, riusando tests/references/ dove già legge quei file. Conta moduli corretti, mancanti, inesistenti e doppi, file assegnati al modulo sbagliato, legami interni mancanti o errati, e la ripetibilità su due corse. Separa i casi senza modello di build. Prepara il driver come gli altri di benchmarks/.

Fuori perimetro: correzioni al rilevatore.

Fatto quando: il driver e il suo README sono nel repository, un test prova il confronto su un caso piccolo senza Kiri, e il comando della corsa è scritto.

Chiudi con: modifiche, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Il driver e il suo README sono nel repository, un test prova il confronto su un caso piccolo senza Kiri, e il comando della corsa è scritto

**Scheda originale del foglio Jira.** Titolo: Misurare le differenze fra moduli attesi e rilevati. Bloccata da: Nessuno. Sblocca: D04.2, D04.3, D04.4.

- Lavoro richiesto: Confrontare i riferimenti di monorepo Node, Python e JVM con i risultati del passo 4. Distinguere moduli mancanti, duplicati e assegnazioni errate.
- Criteri di accettazione: Per ogni errore sono disponibili revisione, radice del modulo, strumento, esito atteso ed esito rilevato. I casi senza modello di build sono distinti.

### 11 · D05.1 · Preparare chiamate con destinazione nota

| Campo | Valore |
| --- | --- |
| Numero | 11 di 110 (prodotto minimo: 1–60) |
| Wave | W1 · Metro e misura di base |
| Area | 05 Collegamento delle chiamate |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-chiamate`, `w1`, `misura`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D05.2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | Fatta. Nei dieci linguaggi Daodan distingue un documento assente da uno vuoto. Conferma 9 chiamate dirette su 10. Per le altre 10 chiamate mancano le alternative in 8 casi e serve una revisione in 2. Recuperata la misura C# dopo aver corretto il confronto sulle chiamate su più righe. [Prove](../../../benchmarks/minimum-product/README.md). |
| Nel foglio Jira | Sì: livello 1, priorità High |

**Obiettivo.** Un campione di chiamate con destinazione attesa per il passo 5 (docs/architecture/steps/05-link-calls.md, daodan/core/indexers/, daodan/core/resolve_edges.py).

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/`
- `docs/architecture/steps/05-link-calls.md`
- `daodan/core/indexers/`
- `daodan/core/resolve_edges.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D05.1, wave W1, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Non modificare daodan/.

Obiettivo: un campione di chiamate con destinazione attesa per il passo 5 (docs/architecture/steps/05-link-calls.md, daodan/core/indexers/, daodan/core/resolve_edges.py).

Lavoro: per ogni linguaggio del perimetro scegli, nei casi di D28.1, una chiamata diretta, una ambigua (più destinazioni possibili) e una in un file senza indice SCIP. Annota dal sorgente posizione, destinazioni ammissibili e stato atteso: provata, candidata, mancante. Tieni separati i casi senza analizzatore.

Fuori perimetro: correzioni agli indicizzatori (D05.2).

Fatto quando: il campione è un file accanto alla scheda e il confronto con il risultato del passo 5 è pronto come test o driver.

Chiudi con: modifiche, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Il campione è un file accanto alla scheda e il confronto con il risultato del passo 5 è pronto come test o driver

**Scheda originale del foglio Jira.** Titolo: Preparare un campione di chiamate con destinazione nota. Bloccata da: Nessuno. Sblocca: D05.2.

- Lavoro richiesto: Scegliere per ogni linguaggio considerato una chiamata diretta, una ambigua e un caso senza indice. Annotare le destinazioni attese sul sorgente.
- Criteri di accettazione: Ogni esempio riporta posizione, destinazioni ammissibili e stato atteso. I casi senza analizzatore restano separati.

### 12 · D06.1 · Annotare rotte, eventi e funzioni di ingresso

| Campo | Valore |
| --- | --- |
| Numero | 12 di 110 (prodotto minimo: 1–60) |
| Wave | W1 · Metro e misura di base |
| Area | 06 Punti di ingresso |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-ingressi`, `w1`, `misura`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D06.2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | Fatta. Robot Shop conserva 5/5 rotte con il rispettivo gestore. Mancano 3/3 pagine di Next Subscriptions e 3/3 eventi di Linkding. Nessun ingresso in più o fuso per errore nei punti annotati. [Prove](../../../benchmarks/minimum-product/README.md). |
| Nel foglio Jira | Sì: livello 1, priorità High |

**Obiettivo.** La misura di base del passo 6 (docs/architecture/steps/06-find-entry-points.md, daodan/core/entry_points/).

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/`
- `docs/architecture/steps/06-find-entry-points.md`
- `daodan/core/entry_points/`
- `examples/`
- `docs/reference/reference-corpus.md`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D06.1, wave W1, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Non modificare daodan/.

Obiettivo: la misura di base del passo 6 (docs/architecture/steps/06-find-entry-points.md, daodan/core/entry_points/).

Contesto: graph.json di ogni caso di examples/ ha già `entry_points` e `routes` attesi.

Lavoro: sui casi di D28.1 scrivi il confronto fra gli ingressi rilevati e quelli attesi. Copri rotte con metodo, pagine senza metodo, gestori di eventi e lo stesso percorso in due moduli. Conta trovati, mancanti, inesistenti e fusi per errore. Dove un riferimento manca, proponi l'aggiunta secondo docs/reference/reference-corpus.md, senza leggere l'uscita di Daodan.

Fuori perimetro: correzioni al passo 6 (D06.2).

Fatto quando: il confronto è nel repository con un test su un caso piccolo, e ogni ingresso atteso riporta modulo, posizione e metodo se noto.

Chiudi con: modifiche, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Il confronto è nel repository con un test su un caso piccolo, e ogni ingresso atteso riporta modulo, posizione e metodo se noto

**Scheda originale del foglio Jira.** Titolo: Annotare rotte, eventi e funzioni di ingresso. Bloccata da: Nessuno. Sblocca: D06.2.

- Lavoro richiesto: Scegliere nei riferimenti rotte con metodo, pagine senza metodo e gestori di eventi. Aggiungere casi con lo stesso percorso in due moduli.
- Criteri di accettazione: Ogni ingresso riporta modulo, posizione, metodo se noto e funzione attesa oppure una motivazione per l’assenza.

### 13 · D07.1 · Fissare gli obiettivi del pilota di avvio

| Campo | Valore |
| --- | --- |
| Numero | 13 di 110 (prodotto minimo: 1–60) |
| Wave | W1 · Metro e misura di base |
| Area | 07 Test e avvio in Kiri |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-esecuzione-kiri`, `w1`, `misura`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D07.3 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | Fatta. Fissati gli obiettivi e i limiti del profilo base per i cinque progetti. Nessuna corsa Modal. [Prove](../../../benchmarks/module-runtime/README.md). |
| Nel foglio Jira | Sì: livello 1, priorità High |

**Obiettivo.** Scrivere, prima di ogni prova, che cosa deve riuscire nel pilota dei cinque progetti.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/`
- `benchmarks/module-runtime/pilot.py`
- `benchmarks/module-runtime/verification/LEGGIMI.md`
- `examples/`
- `benchmarks/module-runtime/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D07.1, wave W1, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Nessuna corsa Modal. Non modificare daodan/.

Obiettivo: scrivere, prima di ogni prova, che cosa deve riuscire nel pilota dei cinque progetti.

Contesto: benchmarks/module-runtime/pilot.py lancia Healthchecks, NormCap, Paperless-ngx, LLDAP e Alacritty in Kiri. L'ultima matrice completa (benchmarks/module-runtime/verification/LEGGIMI.md) ha 117 moduli `ready` in 51 progetti su 238 e 148 comandi di test passati su 597. Ogni caso di examples/ ha i comandi attesi in commands.json.

Lavoro: blocca le revisioni dei cinque progetti. Per ogni modulo elenca suite e avvii attesi, con la fonte. Definisci gli esiti ammessi (ready, not_verified, fallito, saltato, non applicabile), il criterio misurabile di ogni obiettivo e il limite di risorse. Scrivi la regola di decisione nel README del benchmark, prima della misura.

Fuori perimetro: lanciare il pilota (D07.3).

Fatto quando: obiettivi e regola sono nel README di benchmarks/module-runtime, con il comando della corsa di base.

Chiudi con: modifiche, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Obiettivi e regola sono nel README di benchmarks/module-runtime, con il comando della corsa di base

**Scheda originale del foglio Jira.** Titolo: Fissare gli obiettivi del pilota di avvio. Bloccata da: Nessuno. Sblocca: D07.3.

- Lavoro richiesto: Bloccare le revisioni di Healthchecks, NormCap, Paperless-ngx, LLDAP e Alacritty. Elencare per modulo suite e avvii attesi prima della prova.
- Criteri di accettazione: Sono separati gli esiti ready, not_verified, fallito, saltato e non applicabile. Ogni obiettivo ha un criterio misurabile e un limite di risorse.

### 14 · D09.1 · Verificare il confronto dei tre ecosistemi attivi

| Campo | Valore |
| --- | --- |
| Numero | 14 di 110 (prodotto minimo: 1–60) |
| Wave | W1 · Metro e misura di base |
| Area | 09 Sicurezza delle dipendenze |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-sicurezza-dipendenze`, `w1`, `misura`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D09.2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | Fatta. [Verify su `develop`](https://github.com/acaprino/daodan/actions/runs/50785960942) a `82dcf0e05` ha eseguito i [dodici casi](../../../benchmarks/minimum-product/README.md#d091--recorded-component-versions). Nove verdetti corretti. Le tre fonti private producono ancora un falso avviso ciascuna, registrato come errore atteso fino a D09.2. |
| Nel foglio Jira | Sì: livello 1, priorità Medium |

**Obiettivo.** Casi di accettazione per il passo 9 su npm, PyPI e crates.io (docs/architecture/steps/09-check-dependencies.md, daodan/security/).

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/`
- `docs/architecture/steps/09-check-dependencies.md`
- `daodan/security/`
- `daodan/core/versions.py`
- `tests/test_security.py`
- `tests/test_versions.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D09.1, wave W1, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Non modificare daodan/.

Obiettivo: casi di accettazione per il passo 9 su npm, PyPI e crates.io (docs/architecture/steps/09-check-dependencies.md, daodan/security/).

Contesto: il passo 9 non legge il repository né i manifesti: usa l'inventario dei passi precedenti e il catalogo locale. Le versioni si confrontano solo con daodan/core/versions.py. tests/test_security.py e tests/test_versions.py girano in Verify.

Lavoro: per ciascun ecosistema scrivi casi con versione colpita, versione corretta, fonte privata e catalogo mancante, a partire da un inventario già registrato. Aggiungili ai test esistenti come casi che affermano il comportamento corretto; un difetto riprodotto resta `xfail` con la causa.

Fuori perimetro: correzioni a daodan/security (D09.2), nuovi ecosistemi.

Fatto quando: i casi distinguono corrispondenza, nessun avviso e copertura assente, e Verify su develop li esegue.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I casi distinguono corrispondenza, nessun avviso e copertura assente, e Verify su develop li esegue

**Scheda originale del foglio Jira.** Titolo: Verificare il confronto dei tre ecosistemi attivi. Bloccata da: Nessuno. Sblocca: D09.2.

- Lavoro richiesto: Costruire casi per npm, PyPI e crates.io con versione colpita, versione corretta, fonte privata e catalogo mancante. Usare l’inventario già registrato.
- Criteri di accettazione: I risultati distinguono corrispondenza, nessun avviso e copertura assente. Il riesame offline non legge il repository né esegue build.

### 15 · D10.1 · Definire le prove di isolamento e autorizzazione

| Campo | Valore |
| --- | --- |
| Numero | 15 di 110 (prodotto minimo: 1–60) |
| Wave | W1 · Metro e misura di base |
| Area | 10 Isolamento e rete |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-isolamento-rete`, `w1`, `misura`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D10.2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | Fatta. Matrice dei programmi host e sei scenari di isolamento e autorizzazione. Prove non eseguite. [Prove](../../../benchmarks/minimum-product/README.md). |
| Nel foglio Jira | Sì: livello 1, priorità High |

**Obiettivo.** La matrice delle prove che dimostrano la regola invalicabile: il codice del progetto analizzato gira solo in Kiri, mai sull'host.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/`
- `daodan/core/container.py`
- `docs/architecture/services/container-and-egress.md`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D10.1, wave W1, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Nessuna corsa Modal. Non modificare daodan/.

Obiettivo: la matrice delle prove che dimostrano la regola invalicabile: il codice del progetto analizzato gira solo in Kiri, mai sull'host.

Contesto: daodan/core/container.py, kiri_linux.py, egress.py, network_guard.py, confinement.py; docs/architecture/services/container-and-egress.md. Ogni strumento che Daodan lancia sull'host deve avere un test su un file che, se eseguito, lascia un segno.

Lavoro: elenca ogni strumento lanciato sull'host e il test che lo prova; segna quelli senza test. Definisci i casi: file sentinella innocui, Kiri assente, rete negata, «consenti una volta» che scade con l'analisi, risposta salvata del proprietario, arresto durante la preparazione. Per ogni caso scrivi il comportamento atteso su host e container, la decisione di rete e il dato che resta nel registro.

Fuori perimetro: eseguire le prove (D10.2). Nessun host si aggiunge agli elenchi preapprovati.

Fatto quando: la matrice è nel repository e ogni riga rimanda a un test esistente o a uno da scrivere in D10.2.

Chiudi con: modifiche, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] La matrice è nel repository e ogni riga rimanda a un test esistente o a uno da scrivere in D10.2

**Scheda originale del foglio Jira.** Titolo: Definire le prove di isolamento e autorizzazione. Bloccata da: Nessuno. Sblocca: D10.2.

- Lavoro richiesto: Includere file sentinella innocui, assenza di Kiri, rete negata, consenso singolo e risposta persistente del proprietario.
- Criteri di accettazione: La matrice indica per ogni caso il comportamento atteso su host e container, la decisione di rete e il dato da conservare nel registro.

### 16 · D16.1 · Riprodurre le cinque omissioni note dei segreti

| Campo | Valore |
| --- | --- |
| Numero | 16 di 110 (prodotto minimo: 1–60) |
| Wave | W1 · Metro e misura di base |
| Area | 16 Protezione dei segreti |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-segreti`, `w1`, `misura`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D16.2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | Fatta. [Secret catalog sulla PR #140](https://github.com/acaprino/daodan/actions/runs/50758576046) ha confermato i due controlli testuali e i tre fallimenti attesi sugli archivi binari. [Prove](../../../benchmarks/minimum-product/README.md). |
| Nel foglio Jira | Sì: livello 1, priorità High |

**Obiettivo.** Cinque casi sintetici che riproducono le omissioni note del mascheramento.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/`
- `benchmarks/secret-detection/README.md`
- `daodan/core/secret_mask.py`
- `daodan/secrets/`
- `.claude/agents/secret-catalog.md`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D16.1, wave W1, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Non modificare daodan/.

Obiettivo: cinque casi sintetici che riproducono le omissioni note del mascheramento.

Contesto: benchmarks/secret-detection/README.md riporta le omissioni sul campione di 80 progetti: tre archivi binari, una configurazione Kubernetes, un valore in un elenco di proprietà. Componenti: daodan/core/secret_mask.py, daodan/secrets/. Segui il profilo .claude/agents/secret-catalog.md.

Lavoro: crea i cinque esempi con valori finti. Classifica ciascuno per formato e per canale d'uscita (prompt, sorgente via MCP, log, rapporti, esportazioni). Separa i formati che non sono testo. Scrivi i test che affermano il comportamento corretto, marcati `xfail` con la causa finché l'omissione resta.

Fuori perimetro: correzioni (D16.2). Nessuna credenziale vera in prove, allegati o messaggi.

Fatto quando: i cinque test sono nel repository e ciascuno nomina formato e canale.

Chiudi con: modifiche, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I cinque test sono nel repository e ciascuno nomina formato e canale

**Scheda originale del foglio Jira.** Titolo: Riprodurre le cinque omissioni note con dati fittizi. Bloccata da: Nessuno. Sblocca: D16.2.

- Lavoro richiesto: Creare esempi sintetici dei tre archivi binari, della configurazione Kubernetes e del valore in un elenco di proprietà. Separare i formati che non sono testo.
- Criteri di accettazione: I cinque casi sono classificati per formato e canale. Nessuna credenziale reale compare in prove, allegati o messaggi.

## 8. W2 · Struttura corretta

W2 rende corretti i passi da 1 a 6: dodici attività, una o due settimane. È la wave da cui dipende tutto il resto, perché un modulo sbagliato si propaga a chiamate, avvii, flussi e avvisi.

**Cancello di uscita.** I passi 1–6 rispettano le soglie di D28.1. I test F3 e F7 e i nuovi test specifici per F12 e F13 passano senza `xfail`. Sul [campione comune](#confronto-delle-20-chiamate) D05.2 presenta 20 esiti statici e zero false certezze. Nessun caso prima corretto peggiora, incluse le nove chiamate dirette confermate e le cinque rotte distinte.

**Decisioni di W2.** DR-D7, DR-D8 e DR-D18 sono decise. Per D04.8 il criterio è l’autonomia tecnica. I moduli funzionali emergono con flussi di lavoro, card e analisi semantica.

| Scelta | Conseguenza per chi usa Daodan | Decisione o proposta |
| --- | --- | --- |
| DR-D7 · Pacchetti interni | In [Actual](../../../benchmarks/module-discovery/results/causes.md#c02) la lettura con npm perde 14 moduli e 30 legami. Su quattro progetti si perdono 16 moduli e 79 legami. Una libreria interna può sembrare esterna. | **Decisa.** Nella scansione completa interrogare in Kiri il gestore ufficiale che ha scritto il lockfile. Se il modello è indisponibile o incompleto, indicare quali legami restano ignoti e perché. |
| DR-D8 · Dipendenze incluse | La [prova iniziale](https://github.com/acaprino/daodan/actions/runs/50790535609) perde due sorgenti JavaScript in `vendor/`, Readability in Linkding e supports-color in Chalk. Anche una dichiarazione in `internal/cache/` può sparire dalle verifiche. | **Decisa.** Analizzare il codice disponibile delle dipendenze, indipendentemente da chi lo ha scritto. Conservare sia i collegamenti verso la libreria sia quelli che partono dal suo codice, anche verso altre dipendenze. Il solo contrassegno `vendored` non esclude un file. Restano i normali controlli su formati, file ignorati da Git, link simbolici e limiti di lettura. |

Una libreria presente su disco può offrire un indizio. Per attribuirla a un modulo, dichiararla vulnerabile o provarne l’esecuzione servono prove distinte.

### Difetti e verifiche di W2

**22 dicembre · misura finale.** Alla revisione `a6e1af6b8` la [misura comune](../../../benchmarks/module-discovery/w2/README.md#full-comparison-after-the-fixes) dà 311 unità corrette su 321 e 587 legami su 763, con 44 corse complete su 45. Nessuna unità e nessun legame già corretti sono persi. Il paragrafo seguente conserva la misura del 21 dicembre.

**21 dicembre · PR #155.** La [misura comune](../../../benchmarks/module-discovery/w2/README.md) dà 304 moduli corretti su 321 e 542 collegamenti su 763. W1 ne aveva rispettivamente 261 e 452. Mancano sette unità prima corrette. Il lettore aggiornato ritrova quattro dichiarazioni e 44 collegamenti su dati salvati. Per le tre unità rimanenti serve una verifica del contratto sulle sorgenti di Polar. Le correzioni successive alla misura richiedono ancora conferma su una mappa completa.

I [risultati sui comandi e sui passi 5 e 6](../../../benchmarks/minimum-product/w2.md) tengono separati i casi già dimostrati e quelli da verificare. La [matrice di Indicatif](../../../benchmarks/minimum-product/w2.md#matrix-comparison) spiega il comando atteso. I [nuovi indici](../../../benchmarks/minimum-product/w2.md#native-indexes-after-the-edit) conservano le nove destinazioni dirette già dimostrate. Nessuna scelta di implementazione senza prova di esecuzione sul campione. Le tabelle seguenti conservano gli obiettivi iniziali.

**Tre correzioni già motivate su più progetti.** Seguire l’ordine di D04.7, un test e una modifica per causa. I numeri vengono dalla [misura dei moduli](../../../benchmarks/module-discovery/results/causes.md).

| Ordine | Difetto dimostrato | Come riconoscere la correzione |
| --- | --- | --- |
| 1 · C04 | Il solo nome `setup.py` crea un’unità Python anche senza chiamata a `setup()` | Su kotaemon e polar eliminare le 2 unità spurie e verificare la riassegnazione dei 27 file |
| 2 · C16 | Il lettore di `uv tree` salta in silenzio i pacchetti stampati senza versione | Su kotaemon e polar recuperare i 3 legami persi e mantenere esplicita l’eventuale versione ignota |
| 3 · C08 | Maven usa il primo progetto come radice e appiattisce gli aggregatori annidati | Su bank-of-anthos e spring-boot-admin recuperare i 13 legami persi e rimuovere i 13 spuri |

**Altri casi da trattare secondo la prova disponibile.** Un esito mancante segnala dove indagare. Prima di introdurre una regola generale servono la causa e le prove previste da `AGENTS.md`.

| Attività | Evidenza | Intervento |
| --- | --- | --- |
| D03.2b e D04.4 | [GeoLibre e Kuvasz](../../../benchmarks/stack-coverage/ownership.md) riproducono l’errore della radice virtuale. Atuin, Bottom e Kuvasz perdono le dipendenze della documentazione | La [PR #145](https://github.com/acaprino/daodan/pull/145) corregge entrambi i difetti. D04.4 riparte dalle differenze tra strumenti riconosciuti e fonti selezionate |
| D04.5 e D04.6 | I [test F7 e F3](../../../benchmarks/minimum-product/findings.md) documentano membri pnpm e Yarn trattati come esterni o scollegati, suite CI attribuite al job sbagliato e comandi di build scambiati per test | Applicare DR-D7 e DR-D18. Riprodurre i casi e togliere gli `xfail` soltanto dopo la correzione |
| D04.4 e D06.2 | F12 segnala criteri discordanti fra riconoscimento e moduli. F13 segnala avvii dichiarati assenti dagli ingressi e fonti saltate | Scrivere prima i test specifici mancanti. Verificare ogni segnalazione sul codice corrente |
| D05.2 | In [Ardalis](../../../benchmarks/minimum-product/results/native.jsonl) l’indice C# parziale lascia due candidati per `AddLoggerConfigs`. Delle 10 chiamate con più destinazioni possibili, 7 indicano un solo metodo, 1 nessuno e 2 includono candidati ulteriori | Verificare i confini dei moduli e distinguere dichiarazioni, candidati e destinazioni provate. Riesaminare gli insiemi di `chi` e Ardalis. Le otto risposte senza alternative richiedono una valutazione individuale |
| D06.2 | [Linkding e Next Subscriptions](../../../benchmarks/minimum-product/README.md#d061--routes-pages-and-event-handlers) perdono rispettivamente 3 registrazioni e 3 pagine | Riprodurre l’effetto di `.bind(this)` su altri progetti. Acquisire l’esito di `next typegen`, assente nella CLI 14.2.3. Il dato salvato in W1 non basta per attribuire la causa esatta |

Le 14 verifiche di inventario, le 23 letture e i 10 controlli sull’assenza di documenti sono riusciti in W1. Il riferimento di W1 considerava corretta l’assenza di Readability. Con DR-D8, D01.2 richiede la presenza della libreria e aggiunge Chalk. Sugli stessi 15 casi, la [misura iniziale](https://github.com/acaprino/daodan/actions/runs/50790535609) dà 13/15 e la [correzione](https://github.com/acaprino/daodan/actions/runs/50791331324) 15/15. D02.2 confronta gli aggiornamenti con una lettura da zero. D04.8 ha applicato la definizione di modulo alle cinque domande.

### Dipendenze di W2

| Attività | Etichetta | Dipende da | Sblocca |
| --- | --- | --- | --- |
| D01.2 Perimetro e ripetibilità della scansione | `daodan-inventario` | D01.1, DR-D8 | Cancello W2 |
| D02.2 Snapshot incrementale e completo | `daodan-lettura-codice` | D02.1, D01.1 | D05.2 |
| D03.2 Riconoscimento nei moduli corretti | `daodan-stack` | D03.1 | D04.4 |
| D04.2 Il passo 4 unico autore di `premap.json` | `daodan-moduli` | D04.1 | D06.2 |
| D04.3 Origine e versione delle dipendenze | `daodan-moduli` | D04.1 | D09.2 |
| D04.4 Selezione degli strumenti dallo stack | `daodan-moduli` | D03.2, D04.1 | Cancello W2 |
| D04.5 Monorepo pnpm, Yarn e Bun | `daodan-moduli` | D04.1, D28.2, DR-D7 | D07.3 |
| D04.6 Lettore CI completo | `daodan-moduli` | D28.2, DR-D18 | D07.6 |
| D04.7 Tre difetti ricorrenti del passo 4 | `daodan-moduli` | D04.1 | Cancello W2 |
| D04.8 Contratto del passo 4: cinque domande | `daodan-moduli` | D04.1 | Cancello W2 |
| D05.2 Risoluzione delle chiamate e indici parziali | `daodan-chiamate` | D05.1, D02.2 | D08.2 |
| D06.2 Ingressi riuniti nel passo 6 | `daodan-ingressi` | D06.1, D04.2 | D08.2 |

Ogni prompt di W2 inizia con le stesse regole: le regole del repository prevalgono, niente build o test locali, si legge Verify dopo il push, nessuna corsa Modal avviata dall’agente, il playbook dei servizi di analisi va letto prima di toccare la pipeline.

Le schede seguono l'ordine della sequenza unica.

### 17 · D01.2 · Verificare perimetro e ripetibilità della scansione

| Campo | Valore |
| --- | --- |
| Numero | 17 di 110 (prodotto minimo: 1–60) |
| Wave | W2 · Struttura corretta |
| Area | 01 Inventario e formati |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-inventario`, `w2`, `correzione`, `perimetro-mvp`, `decisione-tua`, `deep-review` |
| Viene dopo | D01.1 Casi limite dell’inventario e DR-D8, decisa il 21 dicembre |
| Sblocca | Cancello W2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | Fatta. [PR #143](https://github.com/acaprino/daodan/pull/143) integrata in `develop` con `8f5a2d037`. [15 controlli di inventario su 15](https://github.com/acaprino/daodan/actions/runs/50791953549). |
| Nel foglio Jira | Sì: livello 2, priorità Low |

**Obiettivo.** Due inventari della stessa revisione coincidono, e una rinomina cambia solo le voci coinvolte.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `daodan/core/file_inventory.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D01.2, wave W2. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Nessuna corsa Modal: prepara il comando e fermati. Prima leggi docs/architecture/analysis-playbook.md.

Obiettivo: due inventari della stessa revisione coincidono, e una rinomina cambia solo le voci coinvolte.

Il passo 1 usa daodan/core/file_inventory.py. Parti dai casi D01.1 e dal perimetro unico di F1. DR-D8 richiede di conservare librerie e codice rilevante anche in vendor/ e cache/. Verifica che il solo contrassegno vendored non nasconda JavaScript, CSS e dichiarazioni di dipendenze allo stack o al controllo di sicurezza.

Lavoro: confronta due inventari della stessa revisione e un terzo con un file rinominato. Correggi nel passo 1 le differenze riproducibili su più di un caso; una differenza vista su un solo progetto resta una lacuna con la causa.

Fatto quando: a parità di contenuto coincidono impronte, classificazioni ed esclusioni; i file illeggibili conservano la causa; i casi di D01.1 passano; nessun test prima verde è rosso.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] A parità di contenuto coincidono impronte, classificazioni ed esclusioni
- [x] I file illeggibili conservano la causa
- [x] I casi di D01.1 passano secondo DR-D8
- [x] Nessun test prima verde è rosso nelle verifiche della PR
- [x] I collegamenti in ingresso e in uscita nel grafo degli stili si conservano quando cambia solo l’etichetta `vendored` ([Verify](https://github.com/acaprino/daodan/actions/runs/50831132303)).

**Esito di DR-D8 al passo 5.** Dopo la [#146](https://github.com/acaprino/daodan/pull/146) l’analizzatore degli stili riceveva 4.544 file su 4.597 compatibili. La [#147](https://github.com/acaprino/daodan/pull/147) ripristina i 53 ingressi mancanti su sei degli otto progetti e conserva l’origine della dipendenza sui collegamenti. La [misura](../../../benchmarks/minimum-product/README.md#dr-d8--links-through-bundled-files) conta i file consegnati. La verifica dei collegamenti usa risposte dei parser già registrate.

**Scheda originale del foglio Jira.** Titolo: Verificare il perimetro e la ripetibilità della scansione. Bloccata da: D01.1. Sblocca: Nessuna.

- Lavoro richiesto: Confrontare due inventari della stessa revisione e un terzo con un file rinominato. Correggere le discrepanze riproducibili.
- Criteri di accettazione: A parità di contenuto coincidono impronte, classificazioni ed esclusioni. La rinomina cambia soltanto le voci coinvolte. I file illeggibili conservano la causa.

### 18 · D02.2 · Confrontare lo snapshot incrementale con quello completo

| Campo | Valore |
| --- | --- |
| Numero | 18 di 110 (prodotto minimo: 1–60) |
| Wave | W2 · Struttura corretta |
| Area | 02 Lettura del codice |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-lettura-codice`, `w2`, `correzione`, `perimetro-mvp` |
| Viene dopo | D01.1 Casi limite dell’inventario: serve «casi di rinomina e file esclusi»; D02.1 Casi di lettura completa e parziale: serve «simboli e lacune attesi» |
| Sblocca | D05.2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | Fatta. [PR #143](https://github.com/acaprino/daodan/pull/143) integrata in `develop` con `8f5a2d037`. [72 confronti su 72 e tre interruzioni su tre](https://github.com/acaprino/daodan/actions/runs/50791953549) superati sul ramo. [Verify](https://github.com/acaprino/daodan/actions/runs/50791953415) verde. |
| Nel foglio Jira | Sì: livello 2, priorità Low |

**Obiettivo.** La lettura incrementale e quella completa danno gli stessi fatti.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `daodan/core/snapshot.py`
- `daodan/core/languages/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D02.2, wave W2. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Prima leggi docs/architecture/analysis-playbook.md.

Obiettivo: la lettura incrementale e quella completa danno gli stessi fatti.

Contesto: passo 2, daodan/core/snapshot.py, snapshot_store.py, daodan/core/languages/. I casi sono quelli di D02.1.

Lavoro: dopo una modifica, una cancellazione e una rinomina, confronta simboli, import e siti di chiamata fra le due letture. Correggi le differenze senza giustificazione. Verifica che una lettura interrotta lasci intatto lo snapshot precedente.

Fatto quando: un test afferma l'uguaglianza delle due letture, al netto dei metadati variabili, sui tre cambi; un test copre la lettura interrotta; Verify è verde.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Un test afferma l'uguaglianza delle due letture, al netto dei metadati variabili, sui tre cambi
- [x] Un test copre la lettura interrotta
- [x] Verify è verde

**Scheda originale del foglio Jira.** Titolo: Confrontare lo snapshot incrementale con quello completo. Bloccata da: D02.1, D01.1. Sblocca: D05.2.

- Lavoro richiesto: Dopo una modifica, una cancellazione e una rinomina, confrontare simboli, import e siti di chiamata tra le due letture. Correggere le differenze ingiustificate.
- Criteri di accettazione: I due percorsi danno gli stessi fatti e le stesse lacune al netto dei metadati variabili. Una lettura interrotta conserva lo snapshot precedente.

### 19 · D03.2 · Provare il riconoscimento nei moduli corretti

| Campo | Valore |
| --- | --- |
| Numero | 19 di 110 (prodotto minimo: 1–60) |
| Wave | W2 · Struttura corretta |
| Area | 03 Riconoscimento dello stack |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-stack`, `w2`, `correzione`, `perimetro-mvp` |
| Viene dopo | D03.1 Tecnologie senza regola (fatta): serve «tecnologie e casi prioritari» |
| Sblocca | D04.4 |
| Corsa a pagamento | No |
| Stato | 21 dicembre 2026 · Fatta. Esiti e limiti nelle schede delle sotto-attività. |
| Nel foglio Jira | Sì: livello 2, priorità Low |

**Contesto e note.**

Questa attività è riscritta il 20 dicembre sull’esito di D03.1 ed è il modello per tutte le altre: un’attività, le sue sotto-attività in ordine, e per ciascuna contesto, allegati e prompt.

**Etichetta** `daodan-stack` · **Wave** W2 · **Viene dopo** D03.1 (chiusa come audit statico) · **Sblocca** D04.4

**Esito di D03.1.** `matrix.json` copre i 238 progetti e mette 126 tecnologie in coda. Ho ricontato il file: 68 senza rilevatore, 40 senza identificativo, 10 parziali, 6 lacune dell’inventario, 1 mancato riconoscimento misurato, 1 attribuzione errata. 72 toccano almeno due progetti, 43 hanno prove ancorate in almeno due progetti, 38 non ne hanno nessuna.

**Regola di perimetro.** Riceve codice solo una voce con prove ancorate in almeno due progetti: sono 43. Le 54 che toccano un solo progetto restano lacune con la causa, come chiede la regola del repository sull’overfitting. Le 38 senza prova ancorata si verificano prima di toccare qualcosa.

**Allegati comuni a tutte le sotto-attività.** `matrix.json` di D03.1; `stack-analyzer/CONTRIBUTING.md` (sezione «Add a rule»); `.claude/agents/stack-catalog.md`; `docs/reference/service-registry.md`; `examples/normcap/`.

| Sotto-attività | Oggetto | Viene dopo | Nota |
| --- | --- | --- | --- |
| D03.2a | Prima verifica: uv, Docker Compose, MkDocs, Zensical | D03.1 | È il tuo prompt, con cinque aggiunte |
| D03.2b | Correzioni che la verifica lascia aperte | D03.2a | [Quattro modelli completi e due controlli indipendenti](../../../benchmarks/stack-coverage/ownership.md) |
| D03.2c | Docker Hub e GitHub Container Registry | Decisione del 21 dicembre | [Registri nei servizi di preparazione](../../../benchmarks/stack-coverage/registries.md) |
| D03.2d | pip, Xcode e strumenti di build | D03.2b | [13 dichiarazioni trovate e 10 controlli negativi superati](../../../benchmarks/stack-coverage/build-tools.md) |
| D03.2e | Lacune dell’inventario | Passa a D01.2 | Nella matrice iniziale solo Lua toccava più progetti. Il secondo lotto di D03.2f ha fatto emergere anche i manifesti CocoaPods |
| D03.2f | Tecnologie ricorrenti restanti | D03.2d | 36 esiti su 36 |
| D03.3 | Dieci voci `full` senza regola | Nessuna | Dieci etichette corrette nella PR #153 |

**Decisione del proprietario.** D03.2c espone il registro previsto tra i servizi del progetto. Un’immagine senza registro esplicito conserva l’indicazione dell’origine predefinita. La verifica di un contatto effettivo resta a D24.1.

DR-D12 sul fork non serve più: l’ADR del 14 dicembre, «Accepted», tiene il riconoscitore in `stack-analyzer/` e dice di aggiungere lì le regole mancanti.

#### 19a · D03.2a · Prima verifica dei quattro casi

**Stato · 21 dicembre 2026.** Prima verifica completa nella [PR #139](https://github.com/acaprino/daodan/pull/139). La [matrice per D04.4](../../../benchmarks/stack-coverage/modules.md) confronta sei progetti e quattro controlli. I segnali confermati passano da 27 a 41 su 43. Delle 43 attribuzioni, 24 sono confermate, 18 restano da verificare e una è smentita. La scansione rapida non ha eseguito comandi dei progetti. La verifica del modello completo resta aperta.

**Contesto.** L’audit D03.1 è statico: dice dove un segnale dovrebbe esserci, non dove si perde. Questa sotto-attività lo dimostra su quattro tecnologie e corregge solo ciò che si riproduce su più progetti. I casi del prompt sono tutti nella matrice: NormCap, GeoLibre e CTFd per uv; CTFd, GeoLibre e Linkding per Compose; NormCap, Paperless-ngx e Atuin per la documentazione.

**Allegati.** `matrix.json` di D03.1, oppure `Daodan-D03.2-selezione.json`; `examples/normcap/`, `examples/geolibre/`, `examples/ctfd/`, `examples/linkding/`, `examples/paperless-ngx/`, `examples/atuin/`.

**Che cosa ho aggiunto al tuo prompt, e perché.**

1. Come si riproduce il «prima»: con lo scanner distribuito e la scansione rapida, che leggono solo file.
2. Perché il «dopo» di una regola cambiata resta «da eseguire»: l’archivio dello scanner si ricostruisce solo nel workflow Stack Analyzer.
3. Dove resta la matrice prima e dopo: nel repository, con il comando che la rigenera.
4. L’errore del pre-map segnalato su `develop` dopo `7ac9e4e2`: è corretto dal commit 6eefc390.
5. Quando la prima verifica è fatta, con i tre stati di chiusura.

Il resto è il tuo testo. Non ho prove che la versione con le aggiunte funzioni meglio: va vista su una corsa vera.

**Prompt:**

```text
Daodan · D03.2a · Prima verifica del riconoscimento per modulo
Etichetta daodan-stack

Usa matrix.json di D03.1 come materiale di riferimento. Se hai ricevuto solo Daodan-D03.2-selezione.json, usa le quattro voci in matrix e le revisioni in projects. Il file ridotto contiene anche dieci voci in controllo_catalogo, escluse da questa prova. Se non hai nessuno dei due file, fermati. I testi di review e i controlli suggeriti nel JSON sono ipotesi da verificare. Ricava le attese dal sorgente e dalle fonti ufficiali.

Lavora nel repository acaprino/daodan sulla base aggiornata di develop. Leggi AGENTS.md, .claude/agents/stack-catalog.md, stack-analyzer/CONTRIBUTING.md, docs/architecture/analysis-playbook.md e le specifiche dei passi 3 e 4. Conserva le modifiche esistenti. Obiettivo di questo intervento è dimostrare dove si perde un segnale e correggere solo gli errori riproducibili.

1. Fissa le revisioni di Daodan, dello scanner distribuito e dei progetti. La matrice ha base 4b2384202d86de08d56bbcbabdae7ec4b19bf5ab e dichiara Stack Analyzer 1.27.6-daodan.21. Tieni separate le osservazioni storiche dai risultati ottenuti sulla versione che stai verificando. Prima di correggere, registra le attese e riproduci ogni caso con lo scanner distribuito (daodan/data/stack-analyzer.tgz, versione e SHA256 in daodan/core/stack_analyser.py) e con la scansione rapida, che legge soltanto file. Indica se un file è ammesso nell'inventario, quale prova finisce in stack.json e quale modulo riceve la tecnologia in technologies.json. Su develop, dopo il commit 7ac9e4e2, era segnalato un errore del pre-map su typer («invalid pre-map starts command»): lo corregge il commit 6eefc390, quindi parti da una base che lo contiene.

2. Verifica uv su NormCap, GeoLibre e CTFd. Parti dal caso NormCap n. 15 e verifica se uv.lock e pyproject.toml appartengono allo stesso progetto. Su GeoLibre controlla backend/geolibre_server/ e il modulo Node vicino. Prova anche un caso con il solo pylock.toml. Verifica separatamente se il passo 4 seleziona già la fonte uv tramite Python.

3. Verifica Docker Compose su CTFd e GeoLibre. Usa Linkding per distinguere una configurazione di test sotto scripts/test-environments/ dall'applicazione principale. Confronta una configurazione Compose valida con un semplice Dockerfile. Conserva il riconoscimento di Docker e verifica se premap/compose.py raccoglie già i dati attesi indipendentemente dallo scanner. Evita duplicati fra tecnologie, servizi e comandi.

4. Verifica MkDocs e Zensical su NormCap, Paperless-ngx e Atuin. Riproduci la vecchia attribuzione di MkDocs alla radice di NormCap, caso n. 26. Confronta configurazione, dipendenze dichiarate e comando di generazione della documentazione. La presenza di mkdocs.yml da sola è ambigua. Includi un controllo con MkDocs Material e verifica che la documentazione resti nel modulo corretto.

5. Localizza ogni difetto fra inventario, scanner, costruzione dei moduli, attribuzione e selezione delle fonti. Correggi nel componente responsabile soltanto i problemi generali dimostrati su più progetti, con prove permanenti positive e negative. Segui il profilo stack-catalog, usa le fonti ufficiali e preserva gli identificativi esistenti. Se resta un singolo caso, documentalo con la sua causa. Tieni separati i cambiamenti di selezione previsti per D04.4. Una modifica in stack-analyzer/src entra nello scanner distribuito solo quando il workflow Stack Analyzer ricostruisce l'archivio: fino ad allora la colonna «dopo» di quelle righe è «da eseguire».

Consegna una matrice prima/dopo per D04.4 con progetto e revisione, modulo, tecnologia, prova e posizione, atteso, osservato, valore di stack.json.tools, fonte del passo 4 effettivamente scelta ed eventuale causa residua. Distingui tools=null, elenco vuoto e strumenti riconosciuti. Per ogni prova dichiara se è confermata, smentita o ancora da eseguire. Segnala a parte eventuali regressioni nei moduli di controllo. Salva la matrice nel repository, accanto al materiale di D03.1, con il comando che la rigenera. Se matrix.json e il suo script non sono su develop, dillo e proponi dove metterli.

Non eseguire codice dei progetti esaminati né build o test locali. Rispetta le responsabilità del profilo stack-catalog. Per le verifiche di CI e Modal consegna alla sessione responsabile i comandi e i riferimenti alle esecuzioni disponibili. Riporta soltanto misure ottenute.

La prima verifica è fatta quando ogni riga dei quattro casi ha atteso, osservato e stato; ogni difetto ha il componente responsabile; ogni correzione ha una prova positiva e una negativa; ogni riga non misurata dice quale corsa manca. Chiudi con lo stato di questa prima verifica (completa, incompleta, bloccata) e, a parte, ciò che resta per chiudere l'intera D03.2.
```

#### 19b · D03.2b · Correzioni che la verifica lascia aperte

**Viene dopo** D03.2a. Riparti dai [risultati per modulo](../../../benchmarks/stack-coverage/modules.md) e usa le stesse revisioni. D03.2 resta aperta.

**Esito del 21 dicembre 2026.** La [PR #145](https://github.com/acaprino/daodan/pull/145) conserva la [matrice per sito e modulo](../../../benchmarks/stack-coverage/module-comparison.json).
Una scansione Kiri per progetto, prima delle correzioni, conferma 11 delle 14 attribuzioni aperte. GeoLibre assegna uv al backend e tiene separato il desktop. Il tema di CTFd resta separato. A Linkding i cinque servizi di test si identificano tramite i due file Compose. I quattro controlli senza modulo restano distinti.

Per Atuin il modello trova `atuin-cli-docs`, ma il filtro della documentazione nasconde le dichiarazioni. La [scheda di verifica](../../../benchmarks/stack-coverage/ownership.md) distingue le tre righe originali dal controllo che riusa le associazioni tra file e moduli salvate in Kiri. Nessuna seconda corsa a pagamento.

Dopo le correzioni, la scansione rapida conferma 43 attese su 43 per i segnali nei file e 12 su 12 nei controlli aggiuntivi. Per le attribuzioni rapide si passa da 24 a 25 conferme su 43, con 18 righe senza modulo corrispondente e nessuna attribuzione smentita. La selezione delle fonti resta a D04.4.

**Prompt**

```text
Daodan · D03.2b · Verificare attribuzione ed esclusioni
Etichetta daodan-stack

Leggi AGENTS.md e le specifiche dei passi 1, 3 e 4. Confronta module-before.json e module-after.json con i modelli completi disponibili alle stesse revisioni. Una nuova corsa su Modal richiede l’autorizzazione del proprietario.

1. GeoLibre. Il passo 3 cita backend/geolibre_server/uv.lock, ma technologies.owned_files lo attribuisce alla radice virtuale. Confronta le unità fisiche del backend e del desktop con la radice. Cerca un secondo caso indipendente prima di cambiare l’attribuzione.
2. Atuin. L’inventario ammette i tre file in docs/ e li classifica come documentazione. Verifica il perimetro di stack_recognition prima di cambiare una regola. Confronta Material fuori da docs/ e cerca una seconda riproduzione.
3. Controlla le 14 attribuzioni rimaste senza unità nei quattro progetti, compresi il tema CTFd e le configurazioni di test di Linkding. Tieni distinti i quattro controlli senza modulo. Per ogni riga aggiorna prove e stato. Consegna a D04.4 le variazioni di strumenti e fonti senza cambiare la selezione.
```

#### 19c · D03.2c · Docker Hub e GitHub Container Registry

**Esito del 21 dicembre 2026.** La [PR #145](https://github.com/acaprino/daodan/pull/145) aggiunge i registri delle immagini ai Servizi della mappa preliminare. [Sette controlli su sette in cinque progetti](../../../benchmarks/stack-coverage/image-registries.json). Il [protocollo](../../../benchmarks/stack-coverage/registries.md) comprende un’immagine che GeoLibre costruisce dal sorgente.

**Presupposto fissato dal proprietario, 21 dicembre 2026.** Si parte da un ambiente pulito, senza immagini locali. [Linkding](https://github.com/sissbruecker/linkding/blob/27b7303baf41bb28babc610ac8eaa486e1ddfab5/scripts/test-environments/postgres/compose.yml#L7) dichiara `image: 'postgres:16'` nei test. Sappiamo già che i test prevedono PostgreSQL 16. Per preparare l’ambiente, [`container.qualified`](../../../daodan/core/container.py) completa il nome in `docker.io/library/postgres:16`. Docker Hub è quindi l’origine prevista del download. Se il file scrive `ghcr.io`, il registro è esplicito.

**Cosa mostra Daodan.** Il servizio riporta il file, la posizione quando disponibile e il motivo dell’attribuzione. Un download durante la preparazione non prova che l’applicazione contatti il registro durante l’uso. La decisione sull’uso di un modello remoto rimane aperta.

#### 19d · D03.2d · pip, Xcode e strumenti di build

**Esito · 21 dicembre 2026.** Completata nella [PR #148](https://github.com/acaprino/daodan/pull/148). Nei [12 progetti](../../../benchmarks/stack-coverage/build-tools.md) la versione interna `.22` perdeva nove dichiarazioni nello scanner e quattro nell’inventario. La `.23` rileva tutte e 13 e supera i dieci controlli negativi. La regola di pip è stata estesa. Xcode, Nix, SwiftPM e MSBuild hanno regole proprie. Entrano 17 file e restano invariate le 1.468 dichiarazioni di pacchetti. La misura riguarda la scansione statica rapida. L’esecuzione degli strumenti e l’attribuzione tramite modelli nativi restano fuori perimetro.

**Contesto iniziale.** Nell’audit D03.1 pip toccava 27 progetti senza prove ancorate. Anche uv legge `requirements.txt`. Xcode toccava 22 progetti con 10 ancorati. Nix, SwiftPM e MSBuild partivano da zero prove ancorate.

**Allegati.** Le righe `pip`, `candidate:xcode`, `candidate:nix`, `candidate:swiftpm`, `candidate:msbuild` di `matrix.json`.

**Prompt:**

```text
Daodan (acaprino/daodan), attività D03.2d, wave W2. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Nessuna corsa Modal. Segui .claude/agents/stack-catalog.md. Allegato: matrix.json di D03.1. Parti dopo D03.2b.

Obiettivo: decidere con una prova, voce per voce, se pip, Xcode, Nix, SwiftPM e MSBuild meritano una regola.

Contesto: regola di perimetro di D03.2: codice solo con prove ancorate in almeno due progetti. pip: stack-analyzer/src/rules/tool/pip.ts chiede la distribuzione pip; positivo un python -m pip install -r esplicito, negativo requirements.txt da solo. Xcode: positivo project.pbxproj in un bundle .xcodeproj; riconoscerlo non significa saper costruire per Apple in Kiri. SwiftPM e MSBuild hanno già una sorgente al passo 4 in build_units.py.

Lavoro: per ogni voce cerca nel corpus due progetti con il segnale positivo ufficiale e uno con il negativo. Con la prova, aggiungi o correggi la regola. Senza, lascia la lacuna con la causa nel registro.

Fuori perimetro: capacità di build Apple o Windows; voci fuori da queste cinque.

Fatto quando: ogni voce ha una riga con esito (regola aggiunta, regola corretta, lacuna) e la prova che lo sostiene; ogni regola ha positivo e negativo.

Chiudi con: tabella degli esiti, corse, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

#### 19e · D03.2e · Lacune dell’inventario

**Oggetto.** Lacune dell’inventario · **Viene dopo** Passa a D01.2 · **Nota.** È ammissione dei file, cioè passo 1. Solo Lua tocca più progetti (sei)

Non ha ancora un prompt: vedi la nota qui sopra.

#### 19f · D03.2f · Tecnologie ricorrenti restanti

**Viene dopo D03.2d.** Delle 43 voci con prove in almeno due progetti nella [matrice iniziale](../../../benchmarks/stack-coverage/matrix.json), sette sono già passate per D03.2a, c e d. Sono uv, Docker Compose, MkDocs, Zensical, Docker Hub, GitHub Container Registry e Xcode. Le 36 rimanenti costituiscono D03.2f. Le altre quattro tecnologie di D03.2d hanno acquisito le prove solo dopo l’audit iniziale.

**[Primo lotto](../../../benchmarks/stack-coverage/recurring-1.md) · [PR #149](https://github.com/acaprino/daodan/pull/149).** Sass, PostCSS, Radix UI, PyPI e FFmpeg. Sugli stessi nove progetti lo scanner passa da 2 a 16 dichiarazioni riconosciute su 16. Tutti e dieci i controlli negativi restano corretti. Invariati i 4.200 file e le 816 dichiarazioni di pacchetti. La scansione rapida mostra PyPI come servizio e FFmpeg come strumento richiesto. Non misura connessioni, esecuzioni o attribuzione con i modelli nativi.

**[Secondo lotto](../../../benchmarks/stack-coverage/recurring-2.md) · [PR #152](https://github.com/acaprino/daodan/pull/152).** Il passo 1 recupera sette file di CocoaPods in tre progetti. A inventario uguale, su dieci progetti lo scanner passa da 0 a 12 dichiarazioni riconosciute su 12 per jsdom, CocoaPods, Uvicorn, Google Fonts e reqwest. Cinque controlli negativi corretti. Una pagina di documentazione resta esclusa. Le 1.257 dichiarazioni di pacchetti restano invariate.

La scansione rapida conferma cinque attribuzioni. Per le altre sette mostra la radice del progetto. Mancano `ui` in Bootzooka, `ios` in Jellyfin e Flutter Wonderous, `src-tauri` in Codex Monitor, `app` e `server` in LLDAP e `src/js/web` in Litestar. D04.8 resta responsabile dei criteri per distinguere i moduli. L’attribuzione con i modelli nativi resta da misurare.

**[Lotti 3–8](../../../benchmarks/stack-coverage/recurring-rest.md) · [PR #153](https://github.com/acaprino/daodan/pull/153).** Tutte le 36 voci hanno un esito. Sui 38 progetti degli ultimi lotti il passo 1 recupera cinque file rilevanti e porta da zero a una le dichiarazioni riconosciute. La .26 arriva a 42 su 48. Due siti citano Jina Reader. Su altri quattro manca una seconda prova indipendente per intervenire. Tutti i 26 controlli negativi restano corretti.

La scansione rapida conferma il modulo atteso per 33 delle 42 dichiarazioni. In nove casi il modello mostra la radice e manca il sottomodulo atteso. Il rapporto conserva separatamente la posizione di riferimento e la riga fornita dal lettore, disponibile per 11 delle 42 dichiarazioni.

```text
Daodan (acaprino/daodan), W2 D03.2f. Segui AGENTS.md, CLAUDE.md e il profilo stack-catalog. Niente build o test locali e nessuna corsa Modal.

Segui l’ordine D03.2 di benchmarks/stack-coverage/matrix.json. Tieni le righe con anchored_projects >= 2 e salta le sette già trattate e i lotti conclusi. Prendi al massimo cinque voci per lotto.

Per ciascuna scegli due progetti indipendenti e un controllo negativo vicino. Prima di misurare, scrivi quale dichiarazione ufficiale cerchi e quale caso sarebbe ambiguo. Verifica file, prova dello scanner distribuito e modulo destinatario separatamente. Distingui un registro previsto da una connessione osservata.

Correggi solo difetti riprodotti su almeno due progetti. Per ogni modifica ripeti gli stessi casi agli stessi commit, verifica i pacchetti e la copertura di sicurezza. Se manca la prova, registra il limite e la causa.

Riporta per voce siti, esito prima e dopo, controlli negativi, prove mancanti e corse. Aggiorna il registro dopo ogni lotto. Chiudi D03.2f quando tutte le 36 voci hanno un esito.
```

#### 19g · D03.3 · Dieci voci dichiarate complete senza regola

**Oggetto.** Dieci voci `full` senza regola · **Viene dopo** Nessuna · **Nota.** Dieci etichette corrette nella PR #153

La [PR #153](https://github.com/acaprino/daodan/pull/153) porta da `full` a `none` le dieci voci che lo scanner conserva per compatibilità. Gli identificativi sono `apple.maps`, `fabric`, `meilisearchcloud`, quattro `railway.*`, `replit.postgres`, `typesensecloud`, `vialink`. Nove non compaiono in nessun progetto del corpus. Il registro conserva i 2.698 identificativi precedenti. Su 1.373 nomi forniti dallo scanner, 1.363 hanno un rilevamento attivo.

**Chiusura di D03.2.** Segui le dipendenze nel [registro](ciclo/registro.json). D03.2e è parcheggiata perché il lavoro sull’inventario è passato a D01.2.

**Scheda originale del foglio Jira.** Titolo: Provare il riconoscimento nei moduli corretti. Bloccata da: D03.1. Sblocca: D04.4.

- Lavoro richiesto: Per le omissioni ricorrenti usare le fonti ufficiali e l’agente di catalogo previsto dal progetto. Controllare anche un modulo vicino che non usa la tecnologia.
- Criteri di accettazione: Sui casi selezionati ogni attribuzione conserva file e riga. I moduli di controllo restano invariati. Ogni omissione residua ha una causa.

### 20 · D04.2 · Fare del passo 4 l’unico autore di premap.json

| Campo | Valore |
| --- | --- |
| Numero | 20 di 110 (prodotto minimo: 1–60) |
| Wave | W2 · Struttura corretta |
| Area | 04 Moduli e dipendenze |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-moduli`, `w2`, `correzione`, `perimetro-mvp` |
| Viene dopo | D04.1 Moduli attesi e rilevati (fatta): serve «casi di controllo sulle radici e sul modello» |
| Sblocca | D06.2 |
| Corsa a pagamento | No |
| Stato | 21 dicembre 2026 · Fatta. [PR #137](https://github.com/acaprino/daodan/pull/137) integrata in `develop` con `955da3278`. [Verify su `08c7b4978`](https://github.com/acaprino/daodan/actions/runs/50865311471/job/156997800792) conferma i test di ripresa. |
| Nel foglio Jira | Sì: livello 2, priorità Medium |

**Obiettivo.** Solo il passo 4 scrive premap.json; gli altri passi lo leggono senza effetti.

**Contesto e note.**

La [misura fast di D04.1](../../../benchmarks/module-discovery/README.md) ripetuta a `d9a5dfe68` ha restituito le stesse 135 firme di `5c46b2bf` su 15 progetti e 45 esecuzioni. La misura `full` resta quella originale. Il passo 8 ricontrolla il modello alla ripresa. Il [test di ripresa](../../../tests/test_premap_ownership.py) è passato in [Verify su Linux](https://github.com/acaprino/daodan/actions/runs/50678173211/job/156377531324).

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `docs/specs/pipeline-contract.md`
- `daodan/core/premap/__init__.py`
- `benchmarks/module-discovery/run.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D04.2, wave W2. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Prima leggi docs/architecture/analysis-playbook.md e docs/specs/pipeline-contract.md.

Obiettivo: solo il passo 4 scrive premap.json; gli altri passi lo leggono senza effetti.

Contesto: premap.json è nominato in daodan/core/premap/__init__.py, pipeline/__init__.py, pipeline_tree.py, snapshot.py, profile_flows.py, mcp_service.py e in delegated_tasks/ (stack_review.py, module_commands.py). I passi 5 e 6 hanno percorsi di ripiego che possono rigenerarlo.

Lavoro: censisci ogni punto che scrive o rigenera il file. Lascia la scrittura al solo passo 4. Negli altri passi, un modello assente, scaduto rispetto allo snapshot o corrotto diventa una lacuna con la causa e l'indicazione di come recuperarlo dal passo 4.

Fatto quando: un test dimostra che con modello valido, assente e scaduto nessun passo oltre il 4 scrive il file, anche in una ripresa parziale della pipeline; la misura di D04.1 non peggiora; la documentazione del passo dice chi scrive.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Un test dimostra che con modello valido, assente e scaduto nessun passo oltre il 4 scrive il file, anche in una ripresa parziale della pipeline
- [x] La misura di D04.1 non peggiora nel confronto `fast`
- [x] La documentazione del passo dice chi scrive

**Scheda originale del foglio Jira.** Titolo: Assegnare al passo 4 la scrittura del modello preliminare. Bloccata da: D04.1. Sblocca: D06.2.

- Lavoro richiesto: Rivedere i percorsi di ripiego dei passi 5 e 6 che possono rigenerare premap.json. Usare il risultato del proprietario o esporre una lacuna recuperabile.
- Criteri di accettazione: Con modello valido, assente e scaduto, solo il passo 4 lo scrive. I passi successivi non leggono dati obsoleti e indicano come recuperarli.

### 21 · D04.3 · Conservare origine e versione delle dipendenze per modulo

| Campo | Valore |
| --- | --- |
| Numero | 21 di 110 (prodotto minimo: 1–60) |
| Wave | W2 · Struttura corretta |
| Area | 04 Moduli e dipendenze |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-moduli`, `w2`, `correzione`, `perimetro-mvp` |
| Viene dopo | D04.1 Moduli attesi e rilevati (fatta): serve «esempi di moduli con dipendenze condivise» |
| Sblocca | D09.2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | [Moduli](../../../benchmarks/module-discovery/w2/README.md) · PR #155. Risoluzioni npm distinte, fonti private e versioni assenti coperte dai test. Su Bruno le tre firme restano identiche. Il confronto comune perde sette unità in altri due progetti. |
| Esito | Fatta il 22 dicembre 2026. La misura finale conserva tutti i moduli e i legami già corretti. Su 15 progetti sono confrontabili 44 mappe complete su 45 tentativi e 45 rapide. In Polar due mappe identiche, un tentativo e una ripetizione separata interrotti dal trasporto. [Prove](../../../benchmarks/module-discovery/w2/README.md) |
| Nel foglio Jira | Sì: livello 2, priorità Medium |

**Obiettivo.** Ogni dipendenza mantiene modulo, ecosistema, identità, versione richiesta, risolta e installata, con la prova di ciascun valore.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `daodan/core/premap/`
- `daodan/core/ecosystems.py`
- `daodan/core/versions.py`
- `daodan/security/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D04.3, wave W2. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Prima leggi docs/architecture/analysis-playbook.md e la regola «Evoluzione coordinata del controllo delle dipendenze» di AGENTS.md.

Obiettivo: ogni dipendenza mantiene modulo, ecosistema, identità, versione richiesta, risolta e installata, con la prova di ciascun valore.

Contesto: produttori in daodan/core/premap/ (origins.py, npm_lock.py, npm_installed.py, uv.py, poetry.py, cargo.py e gli altri). Identità in daodan/core/ecosystems.py, confronto solo in daodan/core/versions.py. Il passo 9 è un consumatore: un fatto che manca si aggiunge al passo che lo produce, mai in daodan/security/.

Lavoro: segui una dipendenza dalla dichiarazione all'inventario letto dal passo 9. Dove un'aggregazione perde il modulo utilizzatore o la versione effettiva, correggi il produttore. Copri dipendenze condivise con versioni diverse fra moduli, workspace, fonti private e dati incompleti.

Fatto quando: un test mostra che una dipendenza condivisa da due moduli conserva le due risoluzioni; una fonte privata o una versione mancante resta incerta con la causa; la misura di D04.1 non peggiora.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Un test mostra che una dipendenza condivisa da due moduli conserva le due risoluzioni
- [x] Una fonte privata o una versione mancante resta incerta con la causa
- [x] La misura di D04.1 non peggiora

**Scheda originale del foglio Jira.** Titolo: Conservare origine e versione delle dipendenze per modulo. Bloccata da: D04.1. Sblocca: D09.2.

- Lavoro richiesto: Separare versioni richieste, risolte e installate. Collegare ogni valore al gestore, al modulo e alla prova che lo ha prodotto.
- Criteri di accettazione: Una dipendenza condivisa da due moduli mantiene le rispettive risoluzioni. Una fonte privata o una versione mancante non diventa una release pubblica certa.

### 22 · D04.4 · Scegliere gli strumenti del passo 4 dallo stack

| Campo | Valore |
| --- | --- |
| Numero | 22 di 110 (prodotto minimo: 1–60) |
| Wave | W2 · Struttura corretta |
| Area | 04 Moduli e dipendenze |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-moduli`, `w2`, `correzione`, `perimetro-mvp`, `deep-review` |
| Viene dopo | D04.1 Moduli attesi e rilevati (fatta): serve «differenze iniziali sui moduli»; D03.2 Riconoscimento nei moduli corretti: serve «attribuzioni verificate per tecnologia» |
| Sblocca | Cancello W2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | [Moduli](../../../benchmarks/module-discovery/w2/README.md) · PR #155. F12 verde. Su 690 combinazioni lettore e progetto il router ne salta 133. W1 non conserva i conteggi completi. Le [45 scansioni rapide](../../../benchmarks/module-discovery/w2/README.md#fast-scans) recuperano 17 moduli senza perdite. Le richieste di strumenti in attesa passano da 81 a 82. Rimane il vincolo sulle perdite nella scansione completa. |
| Esito | Fatta il 22 dicembre 2026. Ripetuta W1 per i lettori effettivamente eseguiti. Le quindici firme di W1 coincidono con quelle storiche. Restano 4 lettori in errore e 1 in attesa in entrambe le revisioni. [Prove](../../../benchmarks/module-discovery/w2/README.md) |
| Nel foglio Jira | Sì: livello 3, priorità Medium |

**Obiettivo.** Il passo 4 sceglie i lettori dei moduli da ciò che il passo 3 ha riconosciuto, con un motivo per ogni scelta ed esclusione.

**Ingresso da D03.2b.** Confronta `base.tools`, `base.sources`, `fixed_changes` e `native.sources` nella [matrice per sito](../../../benchmarks/stack-coverage/module-comparison.json). Per Atuin la fonte uv era già attiva grazie a Python. Distingui sempre una fonte scelta da un comando eseguito.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `daodan/core/router.py`
- `daodan/core/premap/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D04.4, wave W2. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Nessuna corsa Modal: prepara il comando e fermati. Prima leggi docs/architecture/analysis-playbook.md.

Obiettivo: il passo 4 sceglie i lettori dei moduli da ciò che il passo 3 ha riconosciuto, con un motivo per ogni scelta ed esclusione.

Contesto: la selezione passa da daodan/core/router.py (CatalogRouter) e da build-tools.json; alcuni lettori di daodan/core/premap/ cercano ancora da soli i propri file. Il rilievo F12 della deep review dice che dichiarazioni e struttura dei moduli vengono da regole divergenti; non ha ancora un test nel repository. Servono la matrice di D03.2 e la misura di D04.1.

Lavoro: scrivi prima il test che afferma il comportamento corretto di F12. Censisci per ogni lettore tecnologia, condizione di attivazione, fonte e comportamento attuale. Porta alla selezione comune i lettori che scansionano da soli, tenendo le fonti trasversali che servono davvero. Gestisci stack assente, incompleto, scaduto e progetti misti.

Fuori perimetro: regole per un singolo repository.

Fatto quando: il test di F12 è verde; la misura di D04.1 prima e dopo riporta strumenti eseguiti, scansioni evitate, moduli e dipendenze recuperati o persi; nessun caso prima corretto è perso.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Il test di F12 è verde
- [x] La misura di D04.1 prima e dopo riporta strumenti eseguiti, scansioni evitate, moduli e dipendenze recuperati o persi
- [x] Nessun caso prima corretto è perso

**Scheda originale del foglio Jira.** Titolo: Riconciliare la selezione degli strumenti con lo stack. Bloccata da: D03.2, D04.1. Sblocca: Nessuna.

- Lavoro richiesto: Individuare quali strumenti cercano ancora i propri file fuori dal registro comune. Risolvere i casi ripetuti senza perdere progetti prima riconosciuti.
- Criteri di accettazione: Per ogni strumento esaminato la scelta o l’esclusione ha un motivo. La prova prima e dopo riporta i moduli recuperati e le eventuali regressioni.

### 23 · D04.5 · Riconoscere i monorepo pnpm, Yarn e Bun

| Campo | Valore |
| --- | --- |
| Numero | 23 di 110 (prodotto minimo: 1–60) |
| Wave | W2 · Struttura corretta |
| Area | 04 Moduli e dipendenze |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-moduli`, `w2`, `correzione`, `perimetro-mvp`, `decisione-tua`, `nuova`, `deep-review` |
| Viene dopo | D28.2 Inventario dei rilievi aperti; D04.1 Moduli attesi e rilevati (fatta); DR-D7 pnpm, Yarn e Bun (decisa il 21 dicembre) |
| Sblocca | D07.3 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | [Moduli](../../../benchmarks/module-discovery/w2/README.md) · PR #155. pnpm, Yarn e Bun usano i modelli ufficiali. Il lettore aggiornato ritrova quattro delle sette dichiarazioni perse e 44 legami sui dati salvati. Mancano tre unità di Polar e la conferma sul grafo completo. |
| Esito | Fatta il 22 dicembre 2026. Il confronto finale sui monorepo conserva le identità tecniche. In Hono tornano i tre moduli mancanti al primo tentativo. Polar supera la misura iniziale. [Prove](../../../benchmarks/module-discovery/w2/README.md) |
| Nel foglio Jira | No: attività nuova, nata dai rilievi della deep review |

**Obiettivo.** Chiudere il rilievo F7 della deep review: un monorepo JavaScript non npm ha i suoi moduli e i legami interni.

**Contesto e note.**

**Origine del problema.** Il [lettore del 15 novembre](https://github.com/acaprino/daodan/commit/22524b57b) interroga npm nelle cartelle con `package.json`. Anche pnpm, Yarn e Bun usano quel file. I rispettivi lockfile descrivono i legami che npm non può confermare. Dal [14 dicembre](https://github.com/acaprino/daodan/commit/13904cab8) il lettore segnala il gestore mancante. DR-D7 richiede di interrogarlo direttamente in Kiri.

**Dalla misura di D04.1.** È la causa C02 di `benchmarks/module-discovery/results/causes.md`, quella con più perdite: in quattro casi (actual, full-stack-fastapi, hono, polar) si perdono 16 unità, 79 legami e 2.807 file. In nx-examples è una seconda causa, dietro C15.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `tests/test_findings_premap.py`
- `daodan/core/preparation/node.py`
- `benchmarks/module-discovery/results/causes.md`
- `docs/upstream-gaps.md`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D04.5, wave W2. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Nessuna corsa Modal: prepara il comando e fermati. Prima leggi docs/architecture/analysis-playbook.md.

Obiettivo: chiudere il rilievo F7 della deep review: un monorepo JavaScript non npm ha i suoi moduli e i legami interni.

Contesto: è l'intervento I7 del rapporto. I test aperti sono in tests/test_findings_premap.py, con F7 nel motivo dell'xfail. Il codice scritto a mano da togliere è in daodan/core/preparation/node.py (`_workspaces`, `_lerna`). Nella misura di D04.1 è la causa C02 (benchmarks/module-discovery/results/causes.md): i casi actual, full-stack-fastapi, hono e polar danno il prima e il dopo. DR-D7 è decisa. Ricava il modello dal gestore ufficiale del progetto in Kiri. Un package.json da solo non identifica il gestore. Se mancano le prove, segnala la lacuna senza attribuire a npm il workspace di un altro gestore.

Usa il comando ufficiale del gestore che ha scritto il lockfile per ottenere membri e legami interni. Evita di classificare i riferimenti `workspace:` come dipendenze esterne. Togli poi il codice a mano che diventa inutile e unifica la scelta del gestore Node. Aggiorna docs/upstream-gaps.md se resta un limite dello strumento.

Fatto quando: i test F7 passano senza xfail; la misura di D04.1 sui monorepo migliora o resta uguale; nessun progetto npm cambia risultato.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I test F7 passano senza xfail
- [x] La misura di D04.1 sui monorepo migliora o resta uguale
- [x] Nessun progetto npm cambia risultato

### 24 · D04.6 · Completare il lettore della CI

| Campo | Valore |
| --- | --- |
| Numero | 24 di 110 (prodotto minimo: 1–60) |
| Wave | W2 · Struttura corretta |
| Area | 04 Moduli e dipendenze |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-moduli`, `w2`, `correzione`, `perimetro-mvp`, `decisione-tua`, `nuova`, `deep-review` |
| Viene dopo | D28.2 Inventario dei rilievi aperti; DR-D18 interprete GitLab (decisa il 21 dicembre) |
| Sblocca | D07.6 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | [Comandi, chiamate e ingressi](../../../benchmarks/minimum-product/w2.md) · Fatta nelle PR #155 e #158. F3 e GitLab verificati. Restano visibili tutte le 197 dichiarazioni iniziali. Due sono condizionali. Su 1.874 etichette, 223 hanno un riscontro tipizzato e 1.317 almeno una prova, comprese 14 aggiunte dalle matrici. Dal 24 dicembre, tolti i due progetti fuori perimetro, le etichette confrontabili sono 1.864 e quelle con almeno una prova [1.313](../../../benchmarks/minimum-product/w2.md#matrix-comparison): 551 confrontabili e 174 fuori dal lettore restano senza verifica. |
| Nel foglio Jira | No: attività nuova, nata dai rilievi della deep review |

**Obiettivo.** Chiudere il rilievo F3 della deep review: il lettore della CI non scarta in silenzio ciò che non sa valutare.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `tests/test_findings_ci.py`
- `tests/test_findings_ci_conditions.py`
- `daodan/core/premap/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D04.6, wave W2. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Nessuna corsa Modal: prepara il comando e fermati. Prima leggi docs/architecture/analysis-playbook.md.

Obiettivo: chiudere il rilievo F3 della deep review: il lettore della CI non scarta in silenzio ciò che non sa valutare.

Contesto: è l'intervento I6 del rapporto. I test aperti sono in tests/test_findings_ci.py e tests/test_findings_ci_conditions.py, con F3 nel motivo dell'xfail. Il lettore sta in daodan/core/premap/ (workflow_linux.mjs, renovate.py). La lacuna `ci_not_read` va costruita sui gestori CI di Renovate e sui loro pattern di file, mai su un elenco scritto a mano. DR-D18 è decisa. Misura l'interprete GitLab su più progetti e segnala le parti senza prova.

Prima della misura usa le revisioni di benchmarks/minimum-product/cases.tsv. In examples/opengym/commands.json cerca i due comandi di build alle righe 395 e 396 di .gitlab-ci.yml. Devono restare due alternative distinte. In examples/apache-answer/commands.json il riferimento a .deploy-helm.yml è esterno al repository. Segnala il limite senza attribuire comandi non letti. Riporta per ciascun progetto comandi corretti, mancanti, spuri e parti non verificabili.

Lavoro: servizi indipendenti dalla piattaforma; `cd` di primo livello; ogni comando CI distinto come alternativa, senza precedenza per la build; `uses` con `with` come toolchain con la sua working-directory; una sola funzione che avvia il runner. Ciò che non si sa valutare diventa una lacuna con la causa.

Fatto quando: i test F3 passano senza xfail; nessun test prima verde è rosso; i comandi attesi in commands.json dei casi di D28.1 non peggiorano.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I test F3 passano senza xfail
- [x] Il confronto GitLab distingue i due comandi di OpenGym e segnala il modello esterno di Apache Answer senza inventarne i comandi
- [x] Nessun test prima verde è rosso
- [x] I comandi attesi in commands.json dei casi di D28.1 non peggiorano

### 25 · D04.7 · Correggere i tre difetti ricorrenti del passo 4

| Campo | Valore |
| --- | --- |
| Numero | 25 di 110 (prodotto minimo: 1–60) |
| Wave | W2 · Struttura corretta |
| Area | 04 Moduli e dipendenze |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-moduli`, `w2`, `correzione`, `perimetro-mvp`, `nuova`, `pronta` |
| Viene dopo | D04.1 Moduli attesi e rilevati (fatta) |
| Sblocca | Cancello W2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | [PR #142](https://github.com/acaprino/daodan/pull/142) integrata in `develop` con `3c49e55cb`. [Tre test falliti](https://github.com/acaprino/daodan/actions/runs/50787131185) prima delle correzioni. [Verify verde](https://github.com/acaprino/daodan/actions/runs/50787730261) dopo le correzioni. [Moduli](../../../benchmarks/module-discovery/w2/README.md) · PR #155. C04 elimina due unità spurie. C08 recupera 13 appartenenze. C16 recupera due legami su tre nella misura iniziale. Il [confronto in Kiri su Polar e Dagster](../../../benchmarks/module-discovery/w2/README.md#local-python-targets) riproduce e corregge la perdita della cartella risolta da uv. Il risultato sulle mappe complete resta da verificare. |
| Esito | Fatta il 22 dicembre 2026. Risolte tutte le tre cause. Nessuna modifica alle etichette dei progetti. [Prove](../../../benchmarks/module-discovery/w2/README.md) |
| Nel foglio Jira | No: attività nuova, nata dalla misura del passo 4 (pull request 134) |

**Obiettivo.** Correggere i tre difetti del passo 4 che la misura di D04.1 trova in due casi ciascuno, una modifica per difetto.

**Contesto e note.**

**Prove del 21 dicembre.** I tre test di regressione in `tests/test_module_discovery_readers.py` fallivano su `6545035b6`. Le correzioni sono `33517e8ea` per C04, `b3f763117` per C16 e `2508350c7` per C08. Sul terzo commit il gruppo Linux che li esegue ha superato 83 test. I conteggi nella tabella sono quelli iniziali. Per misurare il recupero, ripetere la [misura di D04.1](../../../benchmarks/module-discovery/README.md) in modalità rapida e completa su `develop` con le correzioni. Il [registro](ciclo/registro.json) conserva il comando Kiri per i soli quattro casi, da usare su richiesta del proprietario.

**Nuova, nata dalla misura di D04.1.** La regola 2 del benchmark ammette lavoro sul rilevatore solo per una causa che ricorre in almeno due casi, e in una modifica a sé. Tre difetti la superano. L’attività è una mia proposta: difetti e numeri vengono da `benchmarks/module-discovery/results/causes.md`.

| Causa | Difetto | Casi | Effetto misurato |
| --- | --- | --- | --- |
| C04 | Ogni file chiamato `setup.py` diventa un’unità, anche senza una chiamata `setup()` | kotaemon, polar | 2 unità in più, 27 file al modulo sbagliato |
| C16 | Il lettore di `uv tree` salta un pacchetto stampato senza versione | kotaemon, polar | 3 legami persi, senza una lacuna |
| C08 | Il reactor Maven è un solo workspace piatto, con la radice nel primo progetto | bank-of-anthos, spring-boot-admin | 13 legami persi e 13 in più |

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `benchmarks/module-discovery/README.md`
- `benchmarks/module-discovery/results/causes.md`
- `daodan/core/build_units.py`
- `daodan/core/python_manifests.py`
- `daodan/core/premap/uv.py`
- `daodan/core/premap/maven.py`
- `examples/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D04.7, wave W2. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Nessuna corsa Modal: prepara il comando e fermati. Prima leggi docs/architecture/analysis-playbook.md.

Obiettivo: correggere i tre difetti del passo 4 che la misura di D04.1 trova in due casi ciascuno, una modifica per difetto.

Contesto: benchmarks/module-discovery/README.md ha la regola di decisione e benchmarks/module-discovery/results/causes.md le cause. C04: ogni file setup.py diventa un'unità Python anche quando il suo albero sintattico non contiene una chiamata setup() (daodan/core/build_units.py, daodan/core/python_manifests.py). C16: i legami fra unità uv vengono da `uv tree`, letto con un'espressione scritta a mano che pretende la versione dopo il nome; un pacchetto con versione dinamica è saltato senza lacuna (daodan/core/premap/uv.py). C08: il lettore Maven mette la radice del workspace nel primo progetto stampato da help:effective-pom e rende membri tutti gli altri, così sbaglia quando l'aggregatore non è il primo e quando c'è un aggregatore annidato (daodan/core/premap/maven.py).

Lavoro: una modifica e un commit per difetto, in quest'ordine: C04, C16, C08. Per ognuno scrivi prima il test che fallisce su un caso minimo, poi la correzione nel lettore condiviso. Per C16 cerca prima un'uscita strutturata dello strumento ufficiale al posto dell'espressione; se non esiste, scrivi accanto quale è stata valutata e perché non si presta. Per C08 segui il contratto scritto in testa a daodan/core/premap/maven.py: i membri sono le cartelle che i <modules> della radice elencano. Non aggiungere regole sulla forma di un singolo progetto.

Fuori perimetro: le cause viste in un solo caso, che restano lacune con la causa; le domande di contratto di D04.8; pnpm, Yarn e Bun (D04.5); i riferimenti in examples/.

Fatto quando: ogni difetto ha un test che prima falliva e ora passa; la misura di D04.1 rifatta sui casi toccati (kotaemon, polar, bank-of-anthos, spring-boot-admin) migliora su quelle cause e non peggiora altrove; la documentazione degli strumenti toccati dice il comportamento nuovo.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Ogni difetto ha un test che prima falliva e ora passa
- [x] La misura di D04.1 rifatta sui casi toccati (kotaemon, polar, bank-of-anthos, spring-boot-admin) migliora su quelle cause e non peggiora altrove
- [x] La documentazione degli strumenti toccati dice il comportamento nuovo

### 26 · D04.8 · Decidere il contratto del passo 4 sulle domande della misura

| Campo | Valore |
| --- | --- |
| Numero | 26 di 110 (prodotto minimo: 1–60) |
| Wave | W2 · Struttura corretta |
| Area | 04 Moduli e dipendenze |
| Funzione | Decisione: chiude con una scelta scritta e la misura che la sostiene |
| Etichette | `daodan-moduli`, `w2`, `decisione`, `perimetro-mvp`, `decisione-tua`, `nuova` |
| Viene dopo | D04.1 Moduli attesi e rilevati (fatta) |
| Sblocca | Cancello W2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | [Moduli](../../../benchmarks/module-discovery/w2/README.md) · PR #155. Applicata la definizione del proprietario. La misura riguarda i moduli tecnici. Le funzionalità potranno coincidere con essi o attraversarli. Elenco per la revisione indipendente dei riferimenti pubblicato senza modificare examples/. |
| Nel foglio Jira | No: attività nuova, nata dalla misura del passo 4 (pull request 134) |

**Obiettivo.** Su ogni domanda di contratto che la misura di D04.1 ha aperto, documenti, test, codice e corpus dicono la stessa cosa, secondo la risposta del proprietario.

**Contesto e note.**

**Decisione del proprietario del 21 dicembre.** Un [modulo tecnico](../../concepts/modules.md) può essere costruito, eseguito o utilizzato come unità, anche se è una libreria. Un modulo funzionale raggruppa moduli tecnici o parti di essi. I perimetri possono coincidere. Si identificano le funzionalità con i flussi anche di lavoro, le card e l’analisi semantica. L’[ADR sui moduli tecnici](../../adr/2026-12-21-preserve-technical-module-identity-across-nested-builds.md) descrive come un modulo può contenerne altri. Il [confronto delle appartenenze dirette](../../../benchmarks/module-discovery/w2/README.md#technical-parents) verifica i legami tra padre e figli separatamente dalle dipendenze e dalla proprietà dei file. La tabella riporta il punto di partenza di W1. Il proprietario ha autorizzato una sola misura finale condivisa in W2 sui 15 progetti, tre esecuzioni per progetto.

| Domanda | Causa | In W1 | Casi | Effetto misurato |
| --- | --- | --- | --- | --- |
| 1. I servizi Compose sono unità di build? | C01 | Il codice e un test dicono sì, `docs/concepts/modules.md` dice no | 6 | 56 unità e 22 legami in più |
| 2. Una cartella con solo `requirements*.txt` è un modulo? | C05 | Il codice e l’ADR del 12 dicembre dicono no, `docs/reference/build-tools/pip.md` dice sì | 2 | 14 unità perse |
| 3. Una cartella Terraform è un’unità anche se non chiama un modulo locale? | C06 | Il codice e un test dicono no, i documenti non mettono condizioni | 2 | 4 unità perse |
| 4. Fixture, template e manifesti annidati sono unità, o dati dell’unità che li contiene? | C03 | Codice e documenti dicono unità, il corpus dice dati | 4 | 24 unità in più, 171 file |
| 5. CocoaPods, Helm e i servizi con solo Dockerfile rientrano nel passo 4? | C22 | Nessun lettore; il corpus li conta come unità | 4 | 6 unità perse, 84 file |

Tre domande minori stanno nello stesso file e si possono chiudere insieme: una chiamata a un modulo Terraform è anche un’appartenenza (C07), i progetti padre impliciti di Gradle sono unità (C13), un `pom.xml` fuori da ogni reactor non dichiara nulla (C10). La domanda su pnpm, Yarn e Bun (C02) è DR-D7 e resta in D04.5.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `docs/concepts/modules.md`
- `benchmarks/module-discovery/results/causes.md`
- `examples/`
- `docs/reference/build-tools/pip.md`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D04.8, wave W2. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Nessuna corsa Modal: prepara il comando e fermati. Prima leggi docs/architecture/analysis-playbook.md e docs/concepts/modules.md.

Obiettivo: su ogni domanda di contratto che la misura di D04.1 ha aperto, documenti, test, codice e corpus dicono la stessa cosa, secondo la risposta del proprietario.

Contesto: le domande sono le cause C01, C05, C06, C03 e C22 di benchmarks/module-discovery/results/causes.md, ciascuna con il codice e i documenti che si contraddicono. Le risposte seguono il criterio del proprietario in docs/concepts/modules.md.

Lavoro: per ogni risposta, una modifica a sé. Scrivi la regola una volta in docs/concepts/modules.md e allinea i documenti degli strumenti che dicono altro. Se la risposta conferma il codice, correggi solo i documenti. Se lo cambia, scrivi prima il test e poi la correzione nel lettore condiviso. Se la risposta cambia la convenzione del corpus, non toccare examples/: elenca i casi da rivedere e consegnali all'agente reference-intake, perché un riferimento non si scrive leggendo l'uscita di Daodan. Adegua il confronto del benchmark solo dove la risposta cambia che cosa è atteso.

Fuori perimetro: i tre difetti di D04.7; pnpm, Yarn e Bun (D04.5); le cause viste in un solo caso.

Fatto quando: per ogni domanda la regola è scritta in un solo punto e nessun documento o test la contraddice; la misura di D04.1 rifatta riporta il prima e il dopo per causa; i casi del corpus da rivedere sono elencati con il motivo.

Chiudi con: modifiche, corse ed esiti, domande rimaste senza risposta, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Per ogni domanda la regola è scritta in un solo punto e nessun documento o test la contraddice
- [x] La misura di D04.1 rifatta riporta il prima e il dopo per causa
- [x] I casi del corpus da rivedere sono elencati con il motivo

### 27 · D05.2 · Misurare e correggere la risoluzione delle chiamate

| Campo | Valore |
| --- | --- |
| Numero | 27 di 110 (prodotto minimo: 1–60) |
| Wave | W2 · Struttura corretta |
| Area | 05 Collegamento delle chiamate |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-chiamate`, `w2`, `correzione`, `perimetro-mvp` |
| Viene dopo | D05.1 Chiamate con destinazione nota: serve «destinazioni annotate»; D02.2 Snapshot incrementale e completo: serve «snapshot coerenti dopo le modifiche» |
| Sblocca | D08.2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | [Comandi, chiamate e ingressi](../../../benchmarks/minimum-product/w2.md) · PR #155. Valutate 20 chiamate in dieci linguaggi. Nove destinazioni concrete dimostrate sulle dieci dirette e zero sulle dieci a più destinazioni. Nessuna certezza aggiunta senza prova. La [PR #159](https://github.com/acaprino/daodan/pull/159) conserva tutti i collegamenti provati dopo la modifica, anche con copertura parziale. Kotlin distingue la dichiarazione di interfaccia dai 17 candidati. |
| Nel foglio Jira | Sì: livello 3, priorità Low |

**Obiettivo.** Sul campione di D05.1 ogni chiamata ha lo stato giusto, e un indice parziale non rende certa una destinazione ambigua.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `daodan/core/indexers/`
- `daodan/core/resolve_edges.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D05.2, wave W2. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Nessuna corsa Modal: prepara il comando e fermati. Prima leggi docs/architecture/analysis-playbook.md.

Obiettivo: sul campione di D05.1 ogni chiamata ha lo stato giusto, e un indice parziale non rende certa una destinazione ambigua.

Contesto: passo 5, daodan/core/indexers/ (gli indicizzatori SCIP girano nel container), daodan/core/resolve_edges.py, edge_grading.py. Serve la lettura corretta di D02.2.

Confronta il passo 5 sulle venti chiamate di D05.1, anche dopo una modifica e dopo un ripristino incompleto delle dipendenze. Segui la sezione «Confronto delle 20 chiamate» del piano. Per linguaggio distingui la dichiarazione trovata dall’implementazione e registra prove, candidati, lacune ed errori. Verifica gli omonimi di Ardalis e i candidati aggiuntivi di chi. Tratta separatamente i dieci controlli con documento assente. Correggi gli errori ricorrenti. Chi crea o tocca un indicizzatore documenta come conta CPU e memoria nel container.

Per chiudere, pubblica il rapporto con 20 esiti, zero false certezze e copertura separata. Prova con un test che un indice parziale conserva l’incertezza. Mantieni ogni collegamento prima corretto.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Il rapporto per linguaggio è nel benchmark
- [x] Un test afferma che un indice parziale lascia «candidata» una destinazione ambigua
- [x] Nessun collegamento prima corretto è perso
- [x] Le 20 chiamate di D05.1 hanno un esito statico motivato, con zero false certezze e copertura separata per gruppo

**Scheda originale del foglio Jira.** Titolo: Misurare la risoluzione e la gestione degli indici parziali. Bloccata da: D05.1, D02.2. Sblocca: D08.2.

- Lavoro richiesto: Confrontare i risultati SCIP con i casi annotati dopo una modifica e dopo un ripristino incompleto delle dipendenze.
- Criteri di accettazione: Il rapporto distingue collegamenti provati, candidati, mancanti ed errati per linguaggio. Un indice parziale non rende certa una destinazione ambigua.

### 28 · D06.2 · Riunire gli ingressi nel risultato del passo 6

| Campo | Valore |
| --- | --- |
| Numero | 28 di 110 (prodotto minimo: 1–60) |
| Wave | W2 · Struttura corretta |
| Area | 06 Punti di ingresso |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-ingressi`, `w2`, `correzione`, `perimetro-mvp`, `deep-review` |
| Viene dopo | D06.1 Rotte, eventi e funzioni di ingresso: serve «insieme di ingressi atteso»; D04.2 Il passo 4 unico autore di `premap.json`: serve «modello preliminare gestito dal passo 4» |
| Sblocca | D08.2 |
| Corsa a pagamento | No |
| Stato al 21 dicembre | [Comandi, chiamate e ingressi](../../../benchmarks/minimum-product/w2.md) · PR #155. Il passo 6 conserva gli avvii. Il confronto dei dati salvati mantiene cinque rotte distinte. Linkding recupera tre eventi. Next 14.2.3 non offre typegen. Le tre pagine restano senza prova e la causa esatta della corsa W1 è ignota. |
| Nel foglio Jira | Sì: livello 3, priorità Medium |

**Obiettivo.** Il risultato del passo 6 contiene tutti gli ingressi, compresi gli avvii dichiarati, e il grafo li legge da lì.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `daodan/core/entry_points/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D06.2, wave W2. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Prima leggi docs/architecture/analysis-playbook.md.

Obiettivo: il risultato del passo 6 contiene tutti gli ingressi, compresi gli avvii dichiarati, e il grafo li legge da lì.

Contesto: passo 6, daodan/core/entry_points/, entries.py, observed_entries.py. Oggi una parte degli ingressi si ricostruisce durante l'unione dei flussi. Il rilievo F13 della deep review dice che gli avvii dichiarati non diventano ingressi e che alcune fonti vengono saltate per identificativo; non ha ancora un test nel repository. Serve D04.2: premap.json scritto solo dal passo 4.

Scrivi prima il test specifico di F13. Riunisci ingressi e avvii dichiarati con fonte e incertezza. Per Linkding confronta i gestori prima e dopo il collegamento del ricevitore. Per Next Subscriptions conserva versione, disponibilità del comando, esito e diagnostica mascherata. Distingui fonte indisponibile, pagina assente e gestore irrisolto. Mantieni separate le cinque rotte di Robot Shop.

Fatto quando: la lettura diretta e il grafo restituiscono gli stessi ingressi; percorsi omonimi in moduli diversi restano distinti; un metodo sconosciuto resta esplicito; la misura di D06.1 non peggiora.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] La lettura diretta e il grafo restituiscono gli stessi ingressi
- [x] Percorsi omonimi in moduli diversi restano distinti
- [x] Un metodo sconosciuto resta esplicito
- [x] La misura di D06.1 non peggiora
- [x] Restano distinte le cinque rotte di Robot Shop. Per ciascuna delle tre pagine e dei tre eventi è documentato il recupero oppure la lacuna con la prova disponibile

**Scheda originale del foglio Jira.** Titolo: Riunire i candidati nel risultato del passo 6. Bloccata da: D06.1, D04.2. Sblocca: D08.2.

- Lavoro richiesto: Ricondurre al risultato del passo le informazioni oggi ricostruite durante l’unione dei flussi. Conservare fonti e incertezze senza duplicare gli ingressi.
- Criteri di accettazione: La lettura diretta e il grafo restituiscono gli stessi ingressi. I percorsi omonimi restano distinti e un metodo sconosciuto resta esplicito.

## 9. W3 · Esecuzione affidabile

W3 rende affidabili build, test e avvio in Kiri e l’esplorazione di web e desktop Linux: tredici attività, circa due settimane. È la wave con più rilievi aperti della deep review e con più decisioni tue.

**Cancello di uscita**, deciso il 24 dicembre con DR-D24. Sul profilo automatico del pilota ogni obiettivo di D07.1 ha un esito, una causa scritta e una classe: raggiunto, regressione, difetto di Daodan visto in più progetti, limite dell’ambiente o dell’osservatore, fuori dal perimetro della sezione 1.1, chiede la persona, conservato per il modello o per una scelta esplicita (decisione del 22 dicembre), solo questo progetto. Nessun obiettivo resta in regressione, in difetto comune o senza causa. Nessun obiettivo raggiunto in una corsa precedente alle stesse revisioni e con lo stesso profilo è perso senza una decisione scritta. Gli obiettivi nelle altre classi restano nel denominatore come lacune dichiarate e non fermano il cancello. I test dei rilievi F2, F4, F5, F6 e F11 sono verdi senza `xfail` e F15 riceve un test verde. Nessun file sentinella è stato eseguito sull’host. Il [confronto delle 20 chiamate](#confronto-delle-20-chiamate) documenta la copertura dinamica, con zero false certezze. Ogni osservazione rimanda alla traccia della sua corsa.

**Che cosa è cambiato il 24 dicembre.** Fino a quel giorno il cancello chiedeva che il pilota raggiungesse gli obiettivi scritti in D07.1. Il profilo automatico non ci arriva: passano 3 suite su 15 e un avvio verificato su 6, e degli altri 17 obiettivi nessuno ha una causa comune a due progetti. Hai scelto di giudicare su esiti, cause classificate e conservazione. Il costo è che la release dichiara numeri bassi. Il lavoro che chiude il cancello è [D07.9](#41a--d079--classificare-gli-obiettivi-aperti-del-pilota-e-chiudere-le-cause-comuni); il giudizio si dà sul commit della candidata, se accetti D28.6.

**Esempio.** Nel negozio d’esempio la suite dei pagamenti chiede una chiave che solo la persona può dare, e non passa. Prima fermava il cancello. Ora è un obiettivo con esito «non passa», causa scritta e classe «chiede la persona»: resta nel denominatore come lacuna dichiarata, e il cancello può passare.

**Prima di partire.** DR-D1, DR-D2, DR-D3, DR-D4, DR-D5, DR-D6, DR-D9, DR-D14 e DR-D21 sono decise su tua delega.

**Corse a pagamento.** Ne erano previste due: la base (D07.3) prima delle correzioni e la ripetizione (D07.4) dopo. I record di base dei cinque progetti sono 13: 12 su Modal e uno su WSL 2. La revisione del 24 dicembre non ne propone altre per W3: D07.9 lavora sui record salvati e rifà un solo obiettivo con `--only`, su tua richiesta.

| Attività | Etichetta | Dipende da | Sblocca |
| --- | --- | --- | --- |
| D10.2 Rifiuto sicuro e ripristino del container | `daodan-isolamento-rete` | D10.1 | D07.3 |
| D07.3 Corsa di base del pilota | `daodan-esecuzione-kiri` | D07.1, D10.2, D04.5 | D07.4 |
| D07.2 Gira solo ciò che è approvato | `daodan-esecuzione-kiri` | D28.2, DR-D3, DR-D14 | D07.4 |
| D07.5 Un solo ambiente per modulo | `daodan-esecuzione-kiri` | D28.2, DR-D21 | D07.4 |
| D07.6 Pacchetti di sistema verificati | `daodan-esecuzione-kiri` | D04.6, DR-D1 | D07.4 |
| D07.7 Prontezza ed esito dell’avvio | `daodan-esecuzione-kiri` | D28.2, DR-D2, DR-D5, DR-D6 | D07.4, D11.1 |
| D07.8 Requisiti di esecuzione in un solo modello | `daodan-esecuzione-kiri` | D28.2, DR-D9 | D07.4 |
| D10.3 Kiri: memoria e ciclo di vita | `daodan-isolamento-rete` | D10.2, DR-D4 | D07.4 |
| D07.4 Ripetere il pilota e chiudere i blocchi ricorrenti | `daodan-esecuzione-kiri` | D07.3, D07.2, D07.5–D07.8, D10.3 | Cancello W3 |
| D07.9 Classificare gli obiettivi aperti del pilota e chiudere le cause comuni (nuova) | `daodan-esecuzione-kiri` | D07.4, DR-D24 | Cancello W3, D28.6 |
| D11.1 Arresti prima della prima schermata | `daodan-web-webview` | D07.7 | D11.3 |
| D11.2 Controlli di Chromium, Electron e Tauri | `daodan-web-webview` | Nessuna | D11.3 |
| D12.1 Lettori Tk e AT-SPI dopo il primo gesto | `daodan-desktop-linux` | Nessuna | D12.2 |
| D12.2 Finestre cambiate e controlli assenti | `daodan-desktop-linux` | D12.1 | Cancello W3 |

Ogni prompt di W3 inizia con le stesse regole: le regole del repository prevalgono, niente build o test locali, il codice dei progetti gira solo in Kiri, nessuna corsa Modal avviata senza la tua richiesta, il playbook va letto prima di toccare la pipeline.

Le schede seguono l'ordine della sequenza unica.

### 29 · D10.2 · Verificare il rifiuto sicuro e il ripristino del container

| Campo | Valore |
| --- | --- |
| Numero | 29 di 110 (prodotto minimo: 1–60) |
| Wave | W3 · Esecuzione affidabile |
| Area | 10 Isolamento e rete |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Etichette | `daodan-isolamento-rete`, `w3`, `verifica`, `perimetro-mvp`, `modal-su-richiesta` |
| Viene dopo | D10.1 Prove di isolamento e autorizzazione: serve «matrice delle condizioni di isolamento» |
| Sblocca | D07.3, D30.2 (dopo il prodotto minimo) |
| Corsa a pagamento | Possibile: i test con Kiri vero girano su Modal, solo su tua richiesta |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026. [PR #170](https://github.com/acaprino/daodan/pull/170). Rifiuto, arresto e ripristino provati su Linux e su Windows con WSL 2, accanto a una distribuzione dell’utente. Corretti due difetti: il controllo della revisione poteva avviare sull’host un `rg` del progetto e su Windows restavano sul disco le copie di Git già scaricate. Non provati su Windows lo Stack Analyzer reale e Windows 11. [Prove su Linux](../../../benchmarks/minimum-product/isolation.md#d102-results-on-linux) e [su Windows](../../../benchmarks/minimum-product/isolation.md#d102-results-on-windows) |
| Nel foglio Jira | Sì: livello 2, priorità High |

**Obiettivo.** Ogni riga della matrice di D10.1 ha un test che passa.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/core/container.py`
- `tests/modal_engine_pytest.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D10.2, wave W3. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. I test con Kiri girano solo su Modal e solo se il proprietario lo chiede in questa richiesta: altrimenti prepara il comando e fermati.

Obiettivo: ogni riga della matrice di D10.1 ha un test che passa.

Contesto: daodan/core/container.py, kiri_linux.py, egress.py, network_guard.py. I test con Kiri vero sono marcati `real_kiri` e partono con `modal run tests/modal_engine_pytest.py`.

Lavoro: scrivi i test che mancano: file sentinella per ogni strumento lanciato sull'host, Kiri assente, rete negata, «consenti una volta» che scade con l'analisi, arresto durante la preparazione. Correggi i difetti che i test mostrano.

Fuori perimetro: host aggiunti agli elenchi preapprovati; eccezioni alla regola invalicabile.

Fatto quando: nessun file sentinella viene eseguito sull'host; senza Kiri il passo registra la causa; dopo un arresto non restano processi del progetto né permessi aggiunti; ogni esito ha il comando e il log.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Nessun file sentinella viene eseguito sull'host
- [x] Senza Kiri il passo registra la causa
- [x] Dopo un arresto non restano processi del progetto né permessi aggiunti
- [x] Ogni esito ha il comando e il log

**Scheda originale del foglio Jira.** Titolo: Verificare il rifiuto sicuro e il ripristino del container. Bloccata da: D10.1. Sblocca: D07.3, D24.2, D25.2.

- Lavoro richiesto: Eseguire le prove controllate, compreso un arresto durante la preparazione. Verificare che un’approvazione singola scada con l’analisi.
- Criteri di accettazione: Nessun file sentinella viene eseguito sull’host. Senza Kiri il passo registra la causa. Dopo l’arresto non restano processi del progetto né permessi aggiunti.

### 30 · D07.2 · Far girare solo ciò che la persona ha approvato

| Campo | Valore |
| --- | --- |
| Numero | 30 di 110 (prodotto minimo: 1–60) |
| Wave | W3 · Esecuzione affidabile |
| Area | 07 Test e avvio in Kiri |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-esecuzione-kiri`, `w3`, `correzione`, `perimetro-mvp`, `modal-su-richiesta`, `decisione-tua`, `deep-review` |
| Viene dopo | D28.2 Inventario dei rilievi aperti; DR-D3 verifica dei moduli e test rosso (decisa su tua delega); DR-D14 cosa rigioca «Riprova» (decisa su tua delega) |
| Sblocca | D07.4 |
| Corsa a pagamento | Possibile: i test con Kiri vero girano su Modal, solo su tua richiesta |
| Stato al 20 dicembre | Da fare. Aspetta le tue decisioni DR-D3, DR-D14. |
| Esito | Fatta il 21 dicembre 2026. La verifica prende le sole suite selezionate e rispetta la scelta vuota. Nessuna variabile del passo di test raggiunge automaticamente gli avvii. Riprova conserva la selezione. Una suite pytest annidata senza corsa autonoma ha una lacuna. [Prove](../../../benchmarks/minimum-product/w3.md#command-selection) |
| Nel foglio Jira | Sì: livello 1, priorità High |

**Esempio.** Nel negozio Cedar due varianti di un test sono dichiarate sulla stessa riga della CI.
La persona sceglie la seconda. Il registratore riceve solo gli argomenti di quella variante.

**Controllo del 22 dicembre, giro 79.** I [membri di un workspace Cargo](../../../benchmarks/module-runtime/README.md#checking-an-explicit-suite-selection)
mantengono cartella e argomenti del test. Ora sono selezionabili le tre varianti prima perse tra
Alacritty e Axum. Restano escluse le proposte senza una scelta esplicita. Su Kiri superati 29 controlli.

**Controllo del 23 dicembre, giro 81.** Il secondo passaggio della scelta, prima dell’avvio, includeva
ancora due varianti al posto di una. I [controlli con Cargo e Vitest](../../../tests/test_findings_selection.py)
ora consegnano al modulo solo quella scelta. Se gli stessi argomenti dell’interprete Python corrispondono
a due script diversi nella stessa posizione, la verifica resta irrisolta.

**Esempio.** Due varianti della CI del negozio Cedar condividono la stessa riga. La persona
sceglie la seconda e una variabile necessaria. Se gli argomenti cambiano deve rivedere la scelta.

**Controllo del 23 dicembre, giro 82.** Il selettore distingue le due varianti per argomenti.
Le [variabili di un job senza una suite identificata](../../adr/2026-12-23-offer-unbound-ci-job-settings-only-for-explicit-test-selections.md)
sono disponibili nella cartella del passo Linux, solo per i test e solo con scelta esplicita.
I profili e gli avvii non le ricevono automaticamente.

**Esempio.** Dal terminale scelgo una prova proposta per il negozio Cedar. Il terminale dice
come l’ho scelta. La dichiarazione e gli argomenti identificano che cosa ho autorizzato.

**Controllo del 23 dicembre, giro 87.** Nelle [scelte esplicite del pilota](../../../benchmarks/module-runtime/README.md#one-approved-test-before-one-start)
il controllo prima dell’avvio legge l’origine selezionata anche quando l’autorizzazione arriva
da riga di comando. Una dichiarazione di un’altra fonte nello stesso punto rimane esclusa.

**Controllo del 23 dicembre, giro 90.** La [prova con build esplicita](../../../benchmarks/module-runtime/README.md#a-selected-build-test-and-start-in-one-visit)
verifica anche la cartella, la riga dichiarata e gli argomenti di ciascuna scelta prima di eseguire il piano.
Se due build della CI condividono una riga, una scelta della prima esclude la seconda.

**Controllo del 23 dicembre, giro 95.** Su QBit la [visita completa](../../../benchmarks/module-runtime/README.md#recovering-a-live-benchmark)
conserva la build 8, la suite 4 e l’avvio 17. La build e i 360 test passano. Il server
risponde con HTTP 404. Il recupero del processo già attivo lascia intatta la prova.

**Controllo del 23 dicembre, giro 96.** Quando manca il tipo di interfaccia, il benchmark
accetta e registra la scelta predefinita del motore. Rimane escluso qualsiasi cambiamento
del tipo dichiarato. Il confronto riguarda 627 avvii privi di questo dato in 119 progetti.

**Obiettivo.** Chiudere il rilievo F6 della deep review: ciò che gira coincide con ciò che la persona ha approvato.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `docs/specs/module-preparation-and-start.md`
- `tests/test_findings_selection.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D07.2, wave W3. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push e leggi Verify. I test `real_kiri` girano solo su Modal, su richiesta del proprietario. Prima leggi docs/architecture/analysis-playbook.md e docs/specs/module-preparation-and-start.md.

Obiettivo: chiudere il rilievo F6 della deep review: ciò che gira coincide con ciò che la persona ha approvato.

Contesto: è parte dell'intervento I4. I test aperti sono in tests/test_findings_selection.py, con F6 nel motivo dell'xfail: uno slot mostrato spuntato non gira in una ripetizione; test mai offerti né scelti girano nella verifica del modulo; un test rosso mai scelto blocca l'avvio scelto. Decisioni del proprietario: DR-D3 (la verifica dei moduli resta separata o riusa l'esito degli osservatori; il test rosso blocca l'avvio) e DR-D14 (che cosa rigioca «Riprova»). Se mancano, fermati e chiedile.

Lavoro: la verifica prende solo le righe scelte. Una proposta non confermata non entra nella preselezione. Il modo senza scelta non avvia app né test. Allinea codice e contratto.

Fatto quando: i test F6 passano senza xfail; ogni scelta ha una decisione tracciata; nessun test prima verde è rosso.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I test F6 passano senza xfail
- [x] Ogni scelta ha una decisione tracciata
- [x] Nessun test prima verde è rosso

**Scheda originale del foglio Jira.** Titolo: Verificare il consenso sui comandi proposti. Bloccata da: Nessuno. Sblocca: D19.2.

- Lavoro richiesto: Confrontare i modi chosen, preselected e none. Chiarire il passaggio da selezione a conferma esplicita e allineare il comportamento al contratto.
- Criteri di accettazione: Una proposta non confermata non entra nella preselezione. Il caso selezionato ha una decisione tracciata. La modalità none non avvia app o test.

### 31 · D07.5 · Dare a ogni modulo un solo ambiente

| Campo | Valore |
| --- | --- |
| Numero | 31 di 110 (prodotto minimo: 1–60) |
| Wave | W3 · Esecuzione affidabile |
| Area | 07 Test e avvio in Kiri |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-esecuzione-kiri`, `w3`, `correzione`, `perimetro-mvp`, `modal-su-richiesta`, `decisione-tua`, `nuova`, `deep-review` |
| Viene dopo | D28.2 Inventario dei rilievi aperti; DR-D21 un solo ambiente Python (decisa su tua delega) |
| Sblocca | D07.4 |
| Corsa a pagamento | Possibile: i test con Kiri vero girano su Modal, solo su tua richiesta |
| Stato al 20 dicembre | Da fare. Aspetta le tue decisioni DR-D21. |
| Esito | Fatta il 21 dicembre 2026. Un solo calcolo dell’ambiente di esecuzione per suite selezionate, CI collegata e avvii. Resta separata la preparazione con sole wheel per l’indice. Chiusi anche i casi su intervalli Python, manifesti e condizioni CI. [Prove](../../../benchmarks/minimum-product/w3.md#python-environments) |
| Nel foglio Jira | No: attività nuova, nata dai rilievi della deep review |

**Esempio.** La cassa di Cedar e il magazzino richiedono due versioni diverse di Node.
La CI prepara i dati della cassa nella sua cartella. Daodan usa lì la stessa versione
che servirà per i test e per l’avvio.

**Controllo del 23 dicembre, giro 92.** I [passi selezionati della CI](../../../benchmarks/module-runtime/README.md#the-ci-shell-in-the-module-environment)
vedono gli strumenti della propria cartella anche nella preparazione prima dell’avvio.
Risolti tre errori su QBit e uno su ConvertX. I 360 e 561 test dei due progetti restano verdi,
come i 775 di Mealie. Il controllo con due versioni di Node e pnpm passa in Kiri.

**Controllo del 23 dicembre, giro 96.** Per [Paperless e Mealie](../../../benchmarks/module-runtime/README.md#choosing-an-optional-python-dependency-for-one-launch)
misuriamo cosa cambia aggiungendo un solo gruppo facoltativo con `uv`. L’installazione
vale per l’avvio scelto e richiede una dichiarazione nell’ambiente corrispondente
e il suo file di blocco. Il prodotto mantiene le scelte predefinite.

**Controllo del 23 dicembre, giro 99.** Nel [confronto in Kiri](../../../benchmarks/module-runtime/README.md#two-optional-python-dependencies-in-kiri)
il gruppo `webserver` rende Granian disponibile a Paperless. Poi manca una chiave di Django.
Mealie imposta `UV_FROZEN` e il ripristino chiede `--locked`. uv rifiuta la combinazione
con e senza il gruppo `pgsql`. Nel secondo caso manca anche un file di sviluppo per LDAP.

**Esempio.** Il gestionale di Cedar usa le versioni delle librerie indicate nel file di blocco.
Prima di avviarlo Daodan controlla che quelle versioni siano ancora compatibili con la lista delle dipendenze.
Se le due indicazioni non concordano, la preparazione deve fermarsi.

**Controllo del 23 dicembre, giro 100.** Durante i [ripristini gestiti da Daodan](../../../benchmarks/module-runtime/README.md#checking-a-lock-with-an-inherited-frozen-setting)
uv esegue il controllo anche se il progetto ha scelto `UV_FROZEN` per l’avvio. Rimossi i conflitti su
Mealie e nella prova che riproduce la stessa impostazione su Paperless. Il controllo con un file
obsoleto dà ancora l’errore previsto. Resta distinta la compilazione di `python-ldap`.

**Obiettivo.** Chiudere il rilievo F4 della deep review: l'ambiente del modulo è uno solo.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `tests/test_findings_execution.py`
- `tests/test_findings_requirements.py`
- `daodan/core/preparation/`
- `daodan/core/dynamic/module_runtime.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D07.5, wave W3. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push e leggi Verify. I test `real_kiri` girano solo su Modal, su richiesta del proprietario. Prima leggi docs/architecture/analysis-playbook.md.

Obiettivo: chiudere il rilievo F4 della deep review: l'ambiente del modulo è uno solo.

Contesto: è parte dell'intervento I4. I test aperti sono in tests/test_findings_execution.py e tests/test_findings_requirements.py, con F4 nel motivo dell'xfail. Componenti: daodan/core/preparation/, daodan/core/dynamic/module_runtime.py. Decisione DR-D21: un solo ambiente Python per unità, condiviso da indice, moduli e osservatore.

Lavoro: una sola funzione calcola l'ambiente del modulo (PATH, VIRTUAL_ENV, UV_PROJECT_ENVIRONMENT, UV_FROZEN, dipendenze) e lo passa a righe di verifica, step della CI e avvii. Le variabili dello step CI di un modulo non raggiungono gli avvii di un altro.

Fatto quando: i test F4 passano senza xfail; lo stesso calcolo serve i tre usi; nessun test prima verde è rosso.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I test F4 passano senza xfail
- [x] Lo stesso calcolo serve i tre usi
- [x] Nessun test prima verde è rosso

### 32 · D07.6 · Verificare i pacchetti di sistema e confinarli al loro step

| Campo | Valore |
| --- | --- |
| Numero | 32 di 110 (prodotto minimo: 1–60) |
| Wave | W3 · Esecuzione affidabile |
| Area | 07 Test e avvio in Kiri |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-esecuzione-kiri`, `w3`, `correzione`, `perimetro-mvp`, `modal-su-richiesta`, `decisione-tua`, `nuova`, `deep-review` |
| Viene dopo | D04.6 Lettore CI completo; DR-D1 verifica APT (decisa su tua delega) |
| Sblocca | D07.4 |
| Corsa a pagamento | Possibile: i test con Kiri vero girano su Modal, solo su tua richiesta |
| Stato al 20 dicembre | Da fare. Aspetta le tue decisioni DR-D1. |
| Esito | Fatta il 22 dicembre 2026. Chiusi gli otto casi F2. Su Ubuntu 24.04 la fase di preparazione verifica i nomi richiesti con dpkg-query. Se la release è incompatibile o l'ordine della CI conta, la causa resta accanto alla richiesta. Un errore non impedisce i controlli indipendenti. Rimangono visibili le offerte Dockerfile, solo su scelta. [Prove](../../../benchmarks/minimum-product/w3.md#dockerfile-package-declarations) |
| Nel foglio Jira | No: attività nuova, nata dai rilievi della deep review |

**Obiettivo.** Chiudere il rilievo F2 della deep review: i prerequisiti di sistema presi dalla CI restano nel loro contesto e sono verificati.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `tests/test_findings_system_packages.py`
- `tests/test_findings_ci.py`
- `tests/test_findings_requirements.py`
- `daodan/core/preparation/system_packages.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D07.6, wave W3. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push e leggi Verify. I test `real_kiri` girano solo su Modal, su richiesta del proprietario. Prima leggi docs/architecture/analysis-playbook.md.

Obiettivo: chiudere il rilievo F2 della deep review: i prerequisiti di sistema presi dalla CI restano nel loro contesto e sono verificati.

Contesto: è l'intervento I1. I test aperti sono in tests/test_findings_system_packages.py, tests/test_findings_ci.py e tests/test_findings_requirements.py, con F2 nel motivo dell'xfail. Componente: daodan/core/preparation/system_packages.py. Serve il lettore CI di D04.6. Decisione DR-D1: basta verificare i pacchetti dopo l'installazione, o la release del job sceglie anche l'immagine.

Lavoro: dopo l'installazione verifica con `dpkg-query`. Un fallimento resta dello step, senza un'uscita globale. Un pacchetto si solleva fuori dal suo job solo se il job non ha comandi precedenti diversi da APT.

Fatto quando: i test F2 passano senza xfail; un pacchetto non installato arriva alla persona come causa; nessun test prima verde è rosso.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I test F2 passano senza xfail
- [x] Un pacchetto non installato arriva alla persona come causa
- [x] Nessun test prima verde è rosso

### 33 · D07.7 · Distinguere «il processo serve», «l’app è sana» e «osservato»

| Campo | Valore |
| --- | --- |
| Numero | 33 di 110 (prodotto minimo: 1–60) |
| Wave | W3 · Esecuzione affidabile |
| Area | 07 Test e avvio in Kiri |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-esecuzione-kiri`, `w3`, `correzione`, `perimetro-mvp`, `modal-su-richiesta`, `decisione-tua`, `nuova`, `deep-review` |
| Viene dopo | D28.2 Inventario dei rilievi aperti; DR-D2 significato di «pronto» (decisa su tua delega); DR-D5 avvii insieme (decisa su tua delega); DR-D6 stato di CLI e worker (decisa su tua delega) |
| Sblocca | D07.4, D11.1 |
| Corsa a pagamento | Possibile: i test con Kiri vero girano su Modal, solo su tua richiesta |
| Stato al 20 dicembre | Da fare. Aspetta le tue decisioni DR-D2, DR-D5, DR-D6. |
| Esito | Fatta il 22 dicembre 2026. Distinti risposta del processo, copertura dell'osservazione e verifica dei test. Resta esplicito quando più avvii non girano insieme. Un wrapper fallito conserva le chiamate se vi sono una registrazione e una prova che i test sono partiti. [Prove](../../../benchmarks/minimum-product/w3.md#startup-outcomes) |
| Nel foglio Jira | No: attività nuova, nata dai rilievi della deep review |

**Esempio.** Lo script del negozio Cedar deve caricare le impostazioni prima di lanciare i test.
Se manca la configurazione lo script termina con errore. Daodan mostra la causa e indica che manca la prova di esecuzione dei test.

**Controllo del 23 dicembre, giro 80.** Per [tre progetti Python](../../../benchmarks/module-runtime/README.md#distinguishing-setup-errors-from-tests-that-ran)
il codice 1 dello script nascondeva un arresto iniziale. Il registratore e i riepiloghi di pytest o unittest
permettono di distinguere i due casi. Con la stessa selezione e due valori della CI inseriti esplicitamente,
Wger conclude 2.512 test, 36 dei quali saltati.

**Controllo del 23 dicembre, giro 82.** Le [fonti proposte](../../../benchmarks/module-runtime/README.md#choosing-an-unbound-jobs-settings)
passano da 0 a 3 su 3 in due progetti, tutte deselezionate. Con i due valori scelti dalla CI Wger
ripete lo stesso risultato. Con il valore scelto in Bakerydemo le dipendenze restano da ripristinare.

**Obiettivo.** Chiudere il rilievo F5 della deep review: prontezza ed esito del passo 7 dicono cose distinte.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `docs/architecture/steps/07-run-and-observe.md`
- `tests/test_findings_execution.py`
- `daodan/core/dynamic/module_runtime.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D07.7, wave W3. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push e leggi Verify. I test `real_kiri` girano solo su Modal, su richiesta del proprietario. Prima leggi docs/architecture/analysis-playbook.md e docs/architecture/steps/07-run-and-observe.md.

Obiettivo: chiudere il rilievo F5 della deep review: prontezza ed esito del passo 7 dicono cose distinte.

Contesto: è l'intervento I5. I test aperti sono in tests/test_findings_execution.py, con F5 nel motivo dell'xfail. Componenti: daodan/core/dynamic/module_runtime.py, app.py, runner.py. Decisioni del proprietario: DR-D2 («pronto» vuol dire che il processo serve o che l'app è sana; le ricevute distinguono `partial`), DR-D5 (gli avvii scelti di un progetto girano insieme), DR-D6 (CLI e worker hanno uno stato proprio).

Lavoro: metti nel record stato e percorso della sonda; aggiungi la ricevuta `partial`; gestisci gli stati `completed` e `running` per ciò che non serve HTTP; avvia insieme i backend scelti oppure registra una lacuna.

Fatto quando: i test F5 passano senza xfail; un avvio partito con i test falliti resta «non verificato»; nessun test prima verde è rosso.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I test F5 passano senza xfail
- [x] Un avvio partito con i test falliti resta «non verificato»
- [x] Nessun test prima verde è rosso

### 34 · D07.8 · Riunire i requisiti di esecuzione in un solo modello

| Campo | Valore |
| --- | --- |
| Numero | 34 di 110 (prodotto minimo: 1–60) |
| Wave | W3 · Esecuzione affidabile |
| Area | 07 Test e avvio in Kiri |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-esecuzione-kiri`, `w3`, `correzione`, `perimetro-mvp`, `modal-su-richiesta`, `decisione-tua`, `nuova`, `deep-review` |
| Viene dopo | D28.2 Inventario dei rilievi aperti; DR-D9 significato di `prepares` (decisa su tua delega) |
| Sblocca | D07.4 |
| Corsa a pagamento | Possibile: i test con Kiri vero girano su Modal, solo su tua richiesta |
| Stato al 20 dicembre | Da fare. Aspetta le tue decisioni DR-D9. |
| Esito | Fatta il 22 dicembre 2026. F11. I dati e il setup documentati si offrono per cartella con conferma vincolata al contenuto. I servizi restano sotto la gestione di Kiri. Nessuna estensione ai comandi del modello. [Prove](../../../benchmarks/minimum-product/w3.md) |
| Nel foglio Jira | No: attività nuova, nata dai rilievi della deep review |

**Obiettivo.** Chiudere il rilievo F11 della deep review: dati, installatori fuori lista e servizi locali che un avvio richiede stanno in un solo modello.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `tests/test_findings_requirements.py`
- `tests/test_findings_model_tasks.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D07.8, wave W3. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push e leggi Verify. I test `real_kiri` girano solo su Modal, su richiesta del proprietario. Prima leggi docs/architecture/analysis-playbook.md.

Obiettivo: chiudere il rilievo F11 della deep review: dati, installatori fuori lista e servizi locali che un avvio richiede stanno in un solo modello.

Contesto: è parte dell'intervento I9. I test aperti sono in tests/test_findings_requirements.py e tests/test_findings_model_tasks.py, con F11 nel motivo dell'xfail. Decisione del proprietario DR-D9: `prepares` vuol dire «installare» o «preparare», e se dati, setup e servizi Compose dichiarati diventano passi opzionali. Se manca, fermati e chiedila.

Lavoro: secondo DR-D9, rappresenta ogni requisito come comando citato da eseguire prima, con la sua fonte. Un requisito che Daodan non sa soddisfare è una lacuna con la causa. Tocca solo la parte senza modello: il giudizio del modello (rilievo F10) è fuori dal prodotto minimo.

Fatto quando: i test F11 che non dipendono dal modello passano senza xfail; gli altri restano xfail con la causa aggiornata; nessun test prima verde è rosso.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I test F11 che non dipendono dal modello passano senza xfail
- [x] Gli altri restano xfail con la causa aggiornata
- [x] Nessun test prima verde è rosso

### 35 · D10.3 · Kiri: memoria, container condiviso e ciclo di vita

| Campo | Valore |
| --- | --- |
| Numero | 35 di 110 (prodotto minimo: 1–60) |
| Wave | W3 · Esecuzione affidabile |
| Area | 10 Isolamento e rete |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-isolamento-rete`, `w3`, `correzione`, `perimetro-mvp`, `modal-su-richiesta`, `decisione-tua`, `nuova`, `deep-review` |
| Viene dopo | D10.2 Rifiuto sicuro e ripristino del container; DR-D4 container condiviso (decisa su tua delega) |
| Sblocca | D07.4 |
| Corsa a pagamento | Possibile: i test con Kiri vero girano su Modal, solo su tua richiesta |
| Stato al 20 dicembre | Da fare. Aspetta le tue decisioni DR-D4. |
| Esito | Fatta il 22 dicembre 2026. Kiri usa il limite del progetto anche nel percorso generico e nella build. Una fase fallita legge la segnalazione OOM del motore prima della rimozione. Un comando nel runner conserva il confronto dei contatori del kernel. Il codice 137 da solo resta senza attribuzione. [Prove](../../../benchmarks/minimum-product/w3.md) |
| Nel foglio Jira | No: attività nuova, nata dai rilievi della deep review |

**Obiettivo.** Chiudere il rilievo F15 della deep review: forma del container, condivisione fra moduli e fine dei processi hanno una regola sola.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/services/container-and-egress.md`
- `daodan/core/container.py`
- `daodan/core/preparation/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D10.3, wave W3. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push e leggi Verify. I test `real_kiri` girano solo su Modal, su richiesta del proprietario. Prima leggi docs/architecture/services/container-and-egress.md.

Obiettivo: chiudere il rilievo F15 della deep review: forma del container, condivisione fra moduli e fine dei processi hanno una regola sola.

Contesto: è parte dell'intervento I12. Il rilievo non ha ancora un test nel repository. Componenti: daodan/core/container.py (`container.shape`), kiri_linux.py, daodan/core/preparation/. AGENTS.md chiede a ogni esperto e launcher di scrivere con che cosa conta CPU e memoria, quale parametro riceve la forma del container e come un processo chiuso per memoria arriva alla persona. Decisione DR-D4: più moduli condividono un container con i conflitti segnalati, oppure girano separati.

Lavoro: scrivi prima i test che affermano il comportamento corretto. Una sola forma del container, letta da `memory.events`; servizi per cartella del modulo; sessione di rete per identificativo di analisi; un tempo limite sulle attese dei passaggi staccati.

Fatto quando: un processo chiuso per memoria arriva alla persona come causa; due analisi insieme non si scambiano permessi di rete; i test nuovi sono verdi.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Un processo chiuso per memoria arriva alla persona come causa
- [x] Due analisi insieme non si scambiano permessi di rete
- [x] I test nuovi sono verdi

### 36 · D07.3 · Eseguire la corsa di base del pilota

| Campo | Valore |
| --- | --- |
| Numero | 36 di 110 (prodotto minimo: 1–60) |
| Wave | W3 · Esecuzione affidabile |
| Area | 07 Test e avvio in Kiri |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-esecuzione-kiri`, `w3`, `misura`, `perimetro-mvp`, `modal` |
| Viene dopo | D07.1 Obiettivi del pilota di avvio: serve «obiettivi e limiti del pilota»; D04.5 Monorepo pnpm, Yarn e Bun; D10.2 Rifiuto sicuro e ripristino del container: serve «controlli di isolamento per la prova» |
| Sblocca | D07.4 |
| Corsa a pagamento | Sì: l'attività è una corsa su Modal, parte solo su tua richiesta |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026. Misura Linux base-1 a6e1af6b8. Risponde solo Healthchecks, passa solo la suite Angular completa di Paperless. Ripetuta per perdita del flusso solo la riga Paperless. Restano separati i limiti Windows di D10.2 e gli scenari delle 20 chiamate da esercitare in D07.4. [Prove](../../../benchmarks/module-runtime/README.md#planning-failures-exposed-by-the-base-pilot) |
| Nel foglio Jira | Sì: livello 3, priorità High |

**Obiettivo.** La misura di base dei cinque progetti del pilota sul codice corrente, prima delle correzioni di W3.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `benchmarks/module-runtime/`
- `benchmarks/module-runtime/pilot.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D07.3, wave W3. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. La corsa su Modal è a pagamento: parte solo se il proprietario la chiede in questa richiesta.

Obiettivo: la misura di base dei cinque progetti del pilota sul codice corrente, prima delle correzioni di W3.

Contesto: obiettivi e regola di decisione sono nel README di benchmarks/module-runtime (D07.1). Comando: `uv run --with 'modal[api-proxy-support]' python benchmarks/module-runtime/pilot.py --out <cartella>`. Politica di rete ordinaria: a ogni richiesta di Kiri per un host pubblico rispondi «consenti una volta» e registra la decisione.

Lancia il pilota senza piano dal modello. Registra per modulo preparazione, build, suite e avvii, con log mascherati, minuti e costo. Un caso perso si rifà da solo con `--only`. Committa i risultati nel benchmark.

Prepara separatamente gli scenari per le 20 chiamate di D05.1 con le revisioni di W2. Per ciascuna indica come raggiungerla, l’osservatore disponibile e la traccia attesa. Se manca un prerequisito, registra quale. Riusa le prove del pilota solo quando coincidono revisione, sito e scenario. Esplicita nella richiesta della corsa quali altri progetti servono. Avvia solo gli scenari autorizzati in Kiri.

Fatto quando: ogni obiettivo di D07.1 ha un esito o una causa; un processo partito con i test falliti non conta come verificato; i risultati sono nel repository con il commit di Daodan usato.

Chiudi con: corse ed esiti, costo, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Ogni obiettivo di D07.1 ha un esito o una causa
- [x] Un processo partito con i test falliti non conta come verificato
- [x] I risultati sono nel repository con il commit di Daodan usato
- [x] Il piano delle 20 chiamate indica per ciascuna scenario, osservatore e prova attesa o impedimento, separatamente dal pilota di avvio

**Scheda originale del foglio Jira.** Titolo: Eseguire il confronto di base sui cinque progetti. Bloccata da: D07.1, D10.2. Sblocca: D07.4, D19.2.

- Lavoro richiesto: Con la politica di rete ordinaria, registrare in Kiri preparazione, build, suite e avvii per il piano senza modello. Conservare log mascherati e costi.
- Criteri di accettazione: Ogni obiettivo ha un esito o una causa esplicita. Un processo partito con test falliti non conta come verificato. Il confronto identifica le regressioni.

### 37 · D11.1 · Spiegare gli arresti prima della prima schermata

| Campo | Valore |
| --- | --- |
| Numero | 37 di 110 (prodotto minimo: 1–60) |
| Wave | W3 · Esecuzione affidabile |
| Area | 11 Web e webview |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-web-webview`, `w3`, `correzione`, `perimetro-mvp` |
| Viene dopo | D07.7 Prontezza ed esito dell’avvio |
| Sblocca | D11.3 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026. Causa o pagina documentata per tutti gli otto casi. Astro Paper si apre con HTTP 200 dopo il controllo del gestore. SvelteKit conserva i 16 gesti. Tre siti originari su sei mostrano controlli con l’ultimo tentativo disponibile. I due flussi W4 restano privi di avvio utile. [Prove](../../../benchmarks/minimum-product/web-starts.md) |
| Nel foglio Jira | Sì: livello 1, priorità High |

**Obiettivo.** Ogni progetto web che non arriva alla prima pagina ha una causa ripetibile, distinta fra impedimento del progetto e difetto di Daodan.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/steps/07-run-and-observe.md`
- `benchmarks/project-model/`
- `daodan/core/dynamic/app.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D11.1, wave W3. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Nessuna corsa Modal senza la richiesta del proprietario.

Obiettivo: ogni progetto web che non arriva alla prima pagina ha una causa ripetibile, distinta fra impedimento del progetto e difetto di Daodan.

Contesto: superfici attive in docs/architecture/steps/07-run-and-observe.md; misura in benchmarks/project-model (pagine su avvio ed esplorazione). Componenti: daodan/core/dynamic/app.py, app.cjs, explore.cjs, premap/npm_start.py. Robot Shop e Linkding sono i due flussi di riferimento di W4: verifica che partano.

Lavoro: riprendi dai risultati salvati i casi web non esplorati e classificali per comando, porta, preparazione e disponibilità del servizio. Correggi i difetti di Daodan che ricorrono in più casi, dopo D07.7.

Fatto quando: ogni caso ha una causa o una pagina iniziale raggiunta; Robot Shop e Linkding hanno un avvio ripetibile o una causa scritta.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Ogni caso ha una causa o una pagina iniziale raggiunta
- [x] Robot Shop e Linkding hanno un avvio ripetibile o una causa scritta

**Scheda originale del foglio Jira.** Titolo: Riprodurre gli arresti prima della prima schermata. Bloccata da: Nessuno. Sblocca: D11.3.

- Lavoro richiesto: Riprendere i sei casi non esplorati nel benchmark web e classificare comando, porta, preparazione e disponibilità del servizio. Verificare anche la fattibilità dei due flussi di riferimento.
- Criteri di accettazione: Ogni caso ha una causa ripetibile o una pagina iniziale raggiunta. Sono distinti gli impedimenti del progetto da quelli di Daodan.

### 38 · D11.2 · Verificare i controlli di Chromium, Electron e Tauri

| Campo | Valore |
| --- | --- |
| Numero | 38 di 110 (prodotto minimo: 1–60) |
| Wave | W3 · Esecuzione affidabile |
| Area | 11 Web e webview |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Etichette | `daodan-web-webview`, `w3`, `verifica`, `perimetro-mvp`, `deep-review` |
| Viene dopo | Nessuna |
| Sblocca | D11.3 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 21 dicembre 2026. Chromium, Electron e Tauri hanno eseguito il gesto e mostrato il risultato in Kiri. Prove circoscritte alla pagina predisposta. Per Tauri resta la sola prima finestra senza frame e shadow root. [Prove](../../../benchmarks/minimum-product/w3.md#web-and-webviews) |
| Nel foglio Jira | Sì: livello 1, priorità High |

**Obiettivo.** Per ogni driver un percorso minimo provato: un controllo azionato e un esito osservato.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/core/dynamic/explore.cjs`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D11.2, wave W3. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Nessuna corsa Modal senza la richiesta del proprietario.

Obiettivo: per ogni driver un percorso minimo provato: un controllo azionato e un esito osservato.

Contesto: Chromium ed Electron con Playwright (daodan/core/dynamic/explore.cjs, playwright_controls.cjs), Tauri con WebKitGTK (webkit.cjs), che vede solo la prima finestra, senza frame né shadow root. La deep review chiede (decisione DR-D16) se `webview` resti «attiva» senza un'esecuzione reale riuscita.

Lavoro: definisci per ciascun driver una fixture minima e la prova in Kiri. Riporta controllo, azione, esito e limiti. Un elemento invisibile o fuori perimetro non conta come azionato.

Fatto quando: tre prove ripetibili, una per driver, sono nel repository come test `real_kiri`; i limiti di Tauri sono scritti nella pagina del passo 7.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Tre prove ripetibili, una per driver, sono nel repository come test `real_kiri`
- [x] I limiti di Tauri sono scritti nella pagina del passo 7

**Scheda originale del foglio Jira.** Titolo: Verificare i controlli di Chromium, Electron e Tauri. Bloccata da: Nessuno. Sblocca: D22.2.

- Lavoro richiesto: Definire un percorso minimo per ogni driver con un controllo attivabile e un esito osservabile. Per Tauri indicare il limite della prima finestra.
- Criteri di accettazione: Ogni driver riporta controllo, azione, esito e motivazione dei limiti. Un elemento invisibile o fuori perimetro non viene contato come azionato.

### 39 · D12.1 · Provare i lettori Tk e AT-SPI dopo il primo gesto

| Campo | Valore |
| --- | --- |
| Numero | 39 di 110 (prodotto minimo: 1–60) |
| Wave | W3 · Esecuzione affidabile |
| Area | 12 Desktop Linux |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Etichette | `daodan-desktop-linux`, `w3`, `verifica`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D12.2 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. Parte da una base nuova: la pull request 133, su `develop` dal 20 dicembre, dà ai due lettori `complete` e `unread`, gli stati `enabled` e `showing` e un banco di prova (`benchmarks/gui-atspi/turn.py`). Non è provata sul corpus né in Kiri. |
| Esito | Fatta il 21 dicembre 2026. Tre fixture in Kiri, due passaggi di misura. La visita guidata rifiuta il riferimento scaduto, poi raggiunge Salva sulla seconda finestra. Qt 6 continua a elencare Apri. La scansione ordinaria usa la prima lettura. [Prove](../../../benchmarks/gui-atspi/README.md#results-of-the-native-sequence) |
| Nel foglio Jira | Sì: livello 1, priorità Medium |

**Obiettivo.** Sapere, per Tk, Qt 6 e GTK, che cosa leggono i lettori dopo che la finestra è cambiata.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/core/dynamic/window_reader.py`
- `docs/architecture/services/desktop-windows.md`
- `benchmarks/gui-atspi/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D12.1, wave W3. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Nessuna corsa Modal senza la richiesta del proprietario.

Obiettivo: sapere, per Tk, Qt 6 e GTK, che cosa leggono i lettori dopo che la finestra è cambiata.

Contesto: daodan/core/dynamic/window_reader.py, window_tk.py, window_probe.py; docs/architecture/services/desktop-windows.md; prove precedenti in benchmarks/gui-atspi, gui-python e ui-vision. Oggi il giro ordinario usa la prima lettura.

Lavoro: scegli una finestra per toolkit con un cambio di stato (un dialogo, una seconda finestra). Rileggi i controlli dopo il gesto. Riporta per toolkit se la nuova finestra appartiene al processo, quali controlli espone e quali chiamate Python sono state osservate.

Fuori perimetro: Kivy, Dear PyGui, PyQt5; il clic guidato da un'immagine.

Fatto quando: le tre prove sono fixture ripetibili in Kiri con il risultato scritto nel benchmark.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Le tre prove sono fixture ripetibili in Kiri con il risultato scritto nel benchmark

**Scheda originale del foglio Jira.** Titolo: Provare i lettori Tk e AT-SPI dopo il primo gesto. Bloccata da: Nessuno. Sblocca: D12.2.

- Lavoro richiesto: Scegliere finestre Tk, Qt e GTK con un cambio di stato. Rileggere i controlli dopo l’apertura di un dialogo o di una seconda finestra.
- Criteri di accettazione: Per ogni toolkit risulta se la nuova finestra appartiene al processo, quali controlli espone e quali chiamate sono state osservate.

### 40 · D12.2 · Gestire finestre cambiate e controlli non disponibili

| Campo | Valore |
| --- | --- |
| Numero | 40 di 110 (prodotto minimo: 1–60) |
| Wave | W3 · Esecuzione affidabile |
| Area | 12 Desktop Linux |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-desktop-linux`, `w3`, `correzione`, `perimetro-mvp` |
| Viene dopo | D12.1 Lettori Tk e AT-SPI dopo il primo gesto: serve «sequenze e casi limite osservati» |
| Sblocca | Cancello W3, D12.3, D12.4, D29.1 (dopo il prodotto minimo) |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. La pull request 133 ha già portato nei lettori il passo 1 del turno «osserva, agisci, verifica»: attesa per eventi dopo la pressione ed esito di consegna e di effetto. Qui resta l'arresto con una causa quando il bersaglio è cambiato. La risoluzione dei doppioni e il filtro di azionabilità aspettano le misure M2 e M4, in D12.4. |
| Esito | Fatta il 21 dicembre 2026. La scansione ordinaria verificava il controllo ma poteva premere nella vecchia finestra. Dopo il primo gesto richiede che la finestra iniziale resti la sola visibile. La visita guidata può rinnovare il riferimento. Resta la distinzione tra consegna ed effetto della PR 133. Doppioni e azionabilità aspettano M2 e M4 in D12.4. [Prove](../../../benchmarks/gui-atspi/README.md#remaining-actions-from-a-previous-window) |
| Nel foglio Jira | Sì: livello 2, priorità Medium |

**Esempio.** Nel negozio Cedar il terzo pulsante apre una finestra di conferma.
Daodan mostra le tre pressioni e spiega perché ha saltato il quarto pulsante.

**Controllo del 23 dicembre, giro 85.** Nella [prova desktop](../../../benchmarks/minimum-product/pilot.md#reading-and-using-a-desktop-window-on-23-december-2026)
la seconda finestra ferma 44 e poi 48 azioni su CTk Theme Builder e 72 in entrambe le prove su Fluent-M3U8.
Daodan riporta i conteggi. Su Alacritty e Neovide riporta la lettura vuota senza attribuirla a una libreria.

**Obiettivo.** La seconda azione su una finestra desktop raggiunge il bersaglio attuale, oppure si ferma con una causa precisa.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/services/desktop-windows.md`
- `docs/plans/esplorazione-ui-guidata-dall-ai.md`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D12.2, wave W3. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push e leggi Verify. Nessuna corsa Modal senza la richiesta del proprietario. Prima leggi docs/architecture/services/desktop-windows.md e docs/plans/esplorazione-ui-guidata-dall-ai.md.

Obiettivo: la seconda azione su una finestra desktop raggiunge il bersaglio attuale, oppure si ferma con una causa precisa.

Contesto: risultati di D12.1. Il piano dell'esplorazione UI registra già, come proposte, che una visita rilegge e continua dopo un riferimento scaduto e che altri gesti oltre il clic aspettano un bisogno misurato.

Lavoro: invalida i riferimenti scaduti e limita la seconda azione alla finestra verificata. Segnala i toolkit senza controlli utilizzabili. Una finestra soltanto aperta resta `window_not_explored`.

Fatto quando: sulle fixture di D12.1 la seconda azione riesce o si ferma con la causa; nessuna finestra soltanto aperta conta come esplorata; i test sono nel repository.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Sulle fixture di D12.1 la seconda azione riesce o si ferma con la causa
- [x] Nessuna finestra soltanto aperta conta come esplorata
- [x] I test sono nel repository

**Scheda originale del foglio Jira.** Titolo: Gestire finestre cambiate e controlli non disponibili. Bloccata da: D12.1. Sblocca: D22.2.

- Lavoro richiesto: Invalidare i riferimenti obsoleti e limitare la seconda azione alla finestra verificata. Segnalare i toolkit senza controlli utilizzabili.
- Criteri di accettazione: La seconda azione raggiunge il bersaglio attuale oppure si ferma con causa precisa. Una finestra soltanto aperta non conta come esplorata.

### 41 · D07.4 · Ripetere il pilota e chiudere i blocchi ricorrenti

| Campo | Valore |
| --- | --- |
| Numero | 41 di 110 (prodotto minimo: 1–60) |
| Wave | W3 · Esecuzione affidabile |
| Area | 07 Test e avvio in Kiri |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Etichette | `daodan-esecuzione-kiri`, `w3`, `verifica`, `perimetro-mvp`, `modal` |
| Viene dopo | D07.2 Gira solo ciò che è approvato; D07.5 Un solo ambiente per modulo; D07.6 Pacchetti di sistema verificati; D07.7 Prontezza ed esito dell’avvio; D07.8 Requisiti di esecuzione in un solo modello; D10.3 Kiri: memoria e ciclo di vita; D07.3 Corsa di base del pilota: serve «esiti e cause del piano di base» |
| Sblocca | Cancello W3 |
| Corsa a pagamento | Sì: l'attività è una corsa su Modal, parte solo su tua richiesta |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026. Il proprietario conta l’interfaccia di Paperless come [avvio recuperato](../../../benchmarks/minimum-product/pilot.md#the-recovered-start), anche se non verificata. Il [confronto delle quattro prove](../../../benchmarks/minimum-product/pilot.md#d074--independent-comparison-of-the-saved-starts) conferma il recupero della risposta HTTP di Paperless nella [PR #170](https://github.com/acaprino/daodan/pull/170). Due suite su 15 e due risposte su 6, senza perdite. Solo Healthchecks ha anche lo stato `ready`. La suite browser di Paperless richiede `uv` e il backend Python. La [prova desktop separata](../../../benchmarks/minimum-product/pilot.md#supplementary-desktop-check) mostra una pressione registrata per NormCap e nessuna per Alacritty. Gli avvii verificati restano 1 su 6 e gli obiettivi mancanti passano al cancello di W3. I due progetti partono anche nel [`Daodan.exe` su Windows](../../../benchmarks/minimum-product/pilot.md#two-of-the-projects-in-daodanexe-on-windows). Tracce per 9 chiamate su 20, zero false certezze. |
| Nel foglio Jira | Sì: livello 4, priorità High |

**Controllo del 22 dicembre, giro 78.** La [ripetizione su Modal](../../../benchmarks/minimum-product/pilot.md#evening-control-on-22-december-2026)
conserva gli obiettivi precedenti. Superate 2 suite su 15, rispondono 2 avvii su 6 e uno ha anche lo stato
`ready`. La variante di avvio documentata di NormCap apre la finestra con tre test falliti.

**Esempio.** Un test di Cedar apre un altro programma e controlla la risposta. Se il programma
riceve la configurazione del registratore può tentare di avviarlo di nuovo e fallire.

**Controllo del 23 dicembre, giro 84.** Con il [runner limitato a Cargo](../../../benchmarks/module-runtime/README.md#what-recording-changes-in-cargo-tests)
Bottom supera 68 test su 68 e assert_cmd 6 su 6. Indicatif e Bandwhich conservano i 104 successi.
I due test del server LLDAP che scadono con la registrazione riescono senza. Escludere i processi
figli perderebbe 389 posizioni su 724. Si mantiene la registrazione completa. Nelle
[prove isolate](../../../benchmarks/module-runtime/README.md#checking-one-start-on-its-own) il server risponde con
HTTP 200 usando tre valori temporanei. A Paperless manca Granian, ad Alacritty una prova di interazione.
Le prove isolate non cambiano i totali del pilota.

**Controllo del 23 dicembre, giro 87.** Con una [suite esplicita nell’ambiente dell’avvio](../../../benchmarks/module-runtime/README.md#one-approved-test-before-one-start)
CTk supera 24 test e NormCap 340. Il test di NormCap che simula l’assenza di Tesseract
trova il programma e fallisce. Entrambe le finestre si aprono. I test prima dell’avvio
non danno prove di chiamate registrate dall’osservatore autonomo.

**Esempio.** Un test del negozio Cedar si blocca dopo aver aperto il carrello.
Se la macchina si spegne prima del registratore, si perde anche la traccia del carrello.

**Controllo del 23 dicembre, giro 88.** La macchina può terminare prima della singola suite.
Una [prova separata](../../../benchmarks/module-runtime/README.md#leaving-time-to-collect-a-partial-run)
limita ogni suite a 900 secondi per poter raccogliere l’esito parziale. Le soglie del prodotto
e i risultati della prova completa restano invariati.

**Controllo di uscita del 23 dicembre, giro 89.** Passano i [63 casi dei 52 test di W3](../../../benchmarks/minimum-product/w3.md#exit-check-on-23-december-2026)
senza esclusioni. La [nuova misura delle chiamate](../../../benchmarks/minimum-product/pilot.md#recorded-calls-on-23-december-2026)
prova 4 siti diretti e 4 a scelta dinamica. Copre 4 degli 11 siti lasciati aperti da W2,
con una traccia per ciascuna delle 29 destinazioni. Una suite di Ardalis non parte per un avviso
di sicurezza che il progetto tratta come errore. Nella prova dei cinque progetti restano
2 obiettivi di test superati su 15 e 1 avvio verificato su 6. Il cancello resta aperto.

**Controllo del 23 dicembre, giro 90.** Con [tre scelte nella stessa visita](../../../benchmarks/module-runtime/README.md#a-selected-build-test-and-start-in-one-visit)
Healthchecks prepara i file statici, supera la suite di 1.786 test e risponde con HTTP 400.
NormCap completa la build e registra una pressione con chiamate, ma fallisce due test.
Paperless compila e risponde con HTTP 200. La shell non trova `ng` per avviare i test.
Le tre visite restano separate dalle scelte automatiche del pilota.

**Controllo del 23 dicembre, giro 93.** Nella [prova di 900 secondi per suite](../../../benchmarks/module-runtime/README.md#outcomes-with-the-shorter-timer)
Axum e pywebview restituiscono il codice 124 prima dello spegnimento della macchina.
Nel [campione separato](../../../benchmarks/minimum-product/results/observed-calls-2026-12-23-900s.jsonl)
chi conserva le due destinazioni. Atuin non registra chiamate. GeoLibre registra 7.937 siti
senza raggiungere i due di riferimento. Il limite breve rimane un’opzione diagnostica.

**Controllo del 23 dicembre, giro 95.** Il [confronto su singole suite](../../../benchmarks/module-runtime/README.md#checking-calls-in-a-selected-suite)
richiede che la traccia provenga dal comando scelto. Prima di contare una destinazione
in più servono i due riscontri di chi. Le misure complete restano separate.

**Controllo del 23 dicembre, giro 97.** Le [cinque scelte](../../../benchmarks/module-runtime/README.md#recorded-calls-from-individual-suites)
conservano entrambe le destinazioni di chi. Su Atuin è la suite della riga di comando
a raggiungere la chiamata diretta nel client. Confermata la destinazione statica di W2
alla riga 499. Dei 950 test eseguiti, sette falliscono. La suite del client scade e
quella di GeoLibre osserva 5.957 siti, senza le due chiamate cercate.
A NormCap manca `libGL.so.1` prima della raccolta. I risultati del campione completo restano separati.
Nel controllo di Atuin senza registrazione passano tutti i 1.370 test. Registrare solo
il processo principale lascia gli stessi sette errori. Resta attiva la registrazione dei figli.

**Controllo del 23 dicembre, giro 99.** Il [backend di Paperless](../../../benchmarks/module-runtime/README.md#two-optional-python-dependencies-in-kiri)
risponde con HTTP 302 sulla porta 8000 in quattro secondi con Granian e una chiave temporanea.
La prova dura 192,5 secondi compresa la preparazione. Il processo di importazione si ferma anche con la chiave.
Mancano ancora la verifica del backend con i test e la prova del browser. Il pilota rimane invariato.

**Esempio.** La CI di Cedar avvia una copia del negozio per le prove degli ordini.
Il servizio risponde già prima dell’avvio che abbiamo chiesto. Il secondo avvio
può usare la stessa porta soltanto quando la prima copia è assente.

**Controllo del 23 dicembre, giro 101.** La [prova per singolo servizio](../../../benchmarks/module-runtime/README.md#visiting-a-service-during-a-selected-launch)
mostra che Mealie, preparato con le tre librerie della CI, risponde sulla porta 9000
se togliamo dal piano la copia per i test. Togliere solo PostgreSQL lascia la porta occupata.
Daodan ha fatto bene a fermarsi. La risposta HTTP 404 lascia da verificare la pagina.
In Paperless rispondono separatamente l’interfaccia sulla porta 4200 e il server
per il browser sulla 8001. Tramite npm il secondo non trova `uv`. Nessuna esclusione automatica.

**Controllo di uscita del 23 dicembre, giro 102.** Ripetuti i [52 test di W3](../../../benchmarks/minimum-product/w3.md#exit-check-on-23-december-2026)
dopo la modifica del ripristino Python. Passano 41 casi fuori da Kiri e 23 in Kiri. Nessun caso saltato.
Il caso in più verifica che l’applicazione conservi la sua impostazione per uv. Restano da raggiungere
gli obiettivi del pilota sui cinque progetti prima di aprire D28.3.

**Esempio.** Un test di Cedar manda una funzione al browser per leggere uno scontrino.
La pagina può leggere lo scontrino, ma non ha le funzioni che Daodan ha caricato nel processo di test.
Se la registrazione aggiunge una chiamata a quelle funzioni, il test si ferma per colpa della misura.

**Controllo del 23 dicembre, giro 103.** Nella [prova Playwright](../../../benchmarks/module-runtime/README.md#running-the-selected-playwright-command-in-kiri)
di Paperless l’ambiente Python nella visita di Node sblocca l’avvio. Senza registrazione passano 31 test.
Con il registratore ne fallisce uno. Il primo prototipo recupera tutti i test, ma il codice generato per
500 chiamate a metodi cresce da 28.940 a 101.940 byte. Il secondo agisce una volta per pagina.
Passano 30 test subito e uno dopo una ripetizione. La misura delle interazioni resta parziale.
Su Full Stack FastAPI compaiono tre osservazioni, anche se la preparazione dell’accesso scade.
Prima di modificare il prodotto occorre provare separatamente il lettore della pagina e la correzione
per le funzioni trasferite al browser. I totali del pilota restano invariati.

**Controllo del 23 dicembre, giro 104.** Ripetuto il [pilota automatico](../../../benchmarks/minimum-product/pilot.md#automatic-recheck-on-23-december-2026)
su `da98aa101` con le stesse revisioni dei cinque progetti. Nessuna scelta manuale. Come prima,
si aprono due finestre e rispondono due servizi. Solo Healthchecks risponde con stato `ready`,
ma restituisce HTTP 400 e manca la suite Django. Paperless UI risponde HTTP 200, mentre
Playwright si ferma perché manca `uv`. Manca l’avvio del backend. Il comando del server LLDAP
esce con codice 2 senza il sottocomando. Restano due obiettivi di test superati su 15.
Nella [prova attiva](../../../benchmarks/minimum-product/pilot.md#active-desktop-recheck)
si registra una pressione su NormCap. Alacritty non espone controlli.
Nessuna perdita o recupero. W3 resta aperta.

**Controllo del 23 dicembre, giro 105.** La [revisione del catalogo](../../../benchmarks/module-runtime/README.md#resolving-pilot-labels-after-a-catalogue-review)
ha spostato 39 comandi di Paperless. Il pilota riconosce le 101 dichiarazioni originali e le tre build
di supporto in base alla revisione, al modulo, alla fonte e al comando completo. Usa anche i dati
di interfaccia disponibili. Si ferma prima di avviare le macchine se una voce è cambiata o ambigua.
Passano 174 test. I comandi di riferimento restano separati dalle scelte automatiche.

**Controllo del 23 dicembre, giro 106.** Nel [pilota automatico su `a0b26b36f`](../../../benchmarks/minimum-product/pilot.md#pilot-after-the-catalogue-review)
passano quattro obiettivi di test su 15. Si aggiungono i 132 test del terminale di Alacritty
e i 31 del browser di Paperless. Restano validi entrambi gli obiettivi della mattina.
Si osservano quattro avvii su sei. Solo Paperless UI risponde con stato `ready` (HTTP 200).
Healthchecks risponde ancora HTTP 400. La suite Django ora riconosciuta non parte nell’immagine.
Nella prova separata manca `coverage`. Nessuno dei cinque progetti soddisfa tutti i criteri di W3.

Nei [due controlli esterni](../../../benchmarks/minimum-product/pilot.md#django-controls-outside-the-pilot)
Wger usa il comando diretto e si ferma perché manca `DJANGO_DB_ENGINE`. NetBox raggiunge
il limite di tempo senza restituire il piano. Manca una seconda conferma del problema con `coverage`.
Passano 176 test di regressione, compreso il confronto dei singoli moduli nelle due modalità.

**Controllo del 23 dicembre, giro 107.** Per [Healthchecks](../../../benchmarks/minimum-product/pilot.md#when-a-service-starts-from-an-image)
l’immagine si avvia senza eseguire i test richiesti. La prova Python separata trova il comando Django.
Il passaggio che installa `coverage` chiede pacchetti APT per Ubuntu 26.04, mentre Kiri prepara Ubuntu 24.04.
Daodan lo salta. Su Full Stack FastAPI mancano le informazioni sulla versione di Bun per i tre avvii
selezionati. Nessuna immagine viene provata.

Un [difetto distinto del lettore Compose](../../../benchmarks/tool-coverage/task-runners-and-containers.md#compose-build-arguments)
si riproduce su Full Stack FastAPI e Pocket ID. Con la libreria ufficiale di Compose, BuildKit ritrova
le fasi dei due Dockerfile anche se gli argomenti sono elencati in una lista. Un valore di `.env`
resta simbolico. Nessun avvio aggiuntivo dimostrato. W3 resta aperta.

**Controllo del 23 dicembre, giro 108.** Fuori dal pilota, [Flower](../../../benchmarks/minimum-product/pilot.md#a-ready-service-with-no-suite-in-the-plan)
risponde HTTP 200 in Kiri. Nel piano manca il comando di test dichiarato in CI e in tox.
Healthchecks ha il comando nel piano e lo lascia ineseguito. Manca una seconda conferma del limite
delle immagini. Sul merge della PR #200 passano [288 controlli](https://modal.com/apps/alfio-caprino/main/ap-fZFwEfh5um5c5acATVg2jU),
inclusi i riferimenti spostati e la lettura delle schede con risposte simulate.
La [prova con Janura](https://modal.com/apps/alfio-caprino/main/ap-Va5jeeFzqh8TDmeRH4xzwG) conserva la suite
di un progetto minimo. I conteggi dei cinque progetti restano quelli del giro 106.

**Controllo del 24 dicembre, giro 112.** Nel [pilota automatico su `6b2966fe0`](../../../benchmarks/minimum-product/pilot.md#pilot-on-24-december-2026)
passano tre obiettivi di test su 15, uno in meno del giro 106. Restano un avvio verificato e quattro osservati su sei.
Il server di LLDAP supera il messaggio d’uso con il sottocomando del suo servizio systemd e si ferma perché manca il
segreto JWT. Nella build della sua immagine il proxy non rifiuta più nulla. Si perdono due suite per modifiche precedenti.
Quella del terminale di Alacritty esce dal piano, perché la CI la lancia solo su Windows e macOS. Quella del backend
di Paperless non parte: dove uv sceglie l’interprete, il registratore dei test ignora la versione di Python dichiarata.
W3 resta aperta.

**Obiettivo.** Dimostrare sul pilota che le correzioni di W3 recuperano avvii e non ne perdono.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `benchmarks/module-runtime/`
- `docs/upstream-gaps.md`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D07.4, wave W3. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. La corsa su Modal è a pagamento: parte solo se il proprietario la chiede in questa richiesta.

Obiettivo: dimostrare sul pilota che le correzioni di W3 recuperano avvii e non ne perdono.

Contesto: base in benchmarks/module-runtime (D07.3). Correzioni: D07.2, D07.5, D07.6, D07.7, D07.8, D10.3. Regola di decisione scritta in D07.1.

Lavoro: ripeti il pilota sugli stessi cinque progetti alle stesse revisioni. Raggruppa gli arresti rimasti per fase. Intervieni solo sui difetti comuni a più progetti, con lo strumento ufficiale; una regola per versione entra in `VERSION_RULES` solo con le quattro prove chieste da AGENTS.md e la sua riga in docs/upstream-gaps.md. I problemi di un solo progetto restano classificati con la causa.

Segui «Scoperta dei comandi e verifica degli esiti». Un comando ricavato dal modello grazie al contesto non giustifica da solo una nuova regola nel motore.

Per il confronto delle 20 chiamate usa gli scenari di D07.3 e il risultato statico di D05.2. Registra il sito eseguito e la destinazione osservata con la traccia della stessa corsa. Conta i recuperi tra i siti rimasti aperti in W2. Se manca la traccia, indica se il sito è rimasto fuori dal percorso, manca lo strumento o la prova non è partita.

Per chiudere dimostra gli avvii recuperati e conserva tutte le suite e i moduli già pronti. Riporta ogni esito o causa di D07.1, la copertura dinamica delle 20 chiamate e zero false certezze. Committa le prove.

Chiudi con: modifiche, corse ed esiti, costo, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Il confronto con la base mostra avvii recuperati e nessuna suite o modulo pronto perso
- [x] Ogni obiettivo di D07.1 ha esito o causa
- [x] I risultati sono committati
- [x] Per le 20 chiamate sono pubblicati copertura, recuperi rispetto a W2 e cause delle mancate osservazioni. Zero false certezze nelle tracce

**Scheda originale del foglio Jira.** Titolo: Risolvere i blocchi di avvio ricorrenti. Bloccata da: D07.3. Sblocca: Nessuna.

- Lavoro richiesto: Raggruppare gli arresti per fase e intervenire sui difetti comuni confermati. Usare lo strumento ufficiale e la regola di versione solo quando giustificata.
- Criteri di accettazione: Il confronto sugli stessi casi mostra quali avvii sono recuperati e se si perdono suite o moduli pronti. I problemi specifici dei progetti restano classificati.

### 41a · D07.9 · Classificare gli obiettivi aperti del pilota e chiudere le cause comuni

| Campo | Valore |
| --- | --- |
| Numero | 41a. Nata dalla revisione del 24 dicembre e accettata lo stesso giorno con DR-D24: è nel prodotto minimo |
| Wave | W3 · Esecuzione affidabile |
| Area | 07 Test e avvio in Kiri |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Etichette | `daodan-esecuzione-kiri`, `w3`, `verifica`, `perimetro-mvp`, `modal` |
| Viene dopo | D07.4 Ripetere il pilota e chiudere i blocchi ricorrenti; DR-D24 (decisa il 24 dicembre) |
| Sblocca | Cancello W3; D28.6; D28.3 (DR-D29, decisa il 24 dicembre) |
| Corsa a pagamento | Su richiesta. Nessuna corsa completa: un obiettivo si rifà da solo con `--only`, al massimo due volte per correzione |
| Stato | Fatta il 24 dicembre 2026 |
| Esito | Fatta il 24 dicembre 2026. [Tabella dei 21 obiettivi](../../../benchmarks/minimum-product/pilot.md#d079--classification-of-the-21-pilot-targets-and-candidate-run-profile) compilata dai record salvati con esito, causa, classe e record per riga. Nessuna causa comune a due progetti: ogni lacuna di un solo progetto è registrata con `casi: 1`. Decisioni scritte per Healthchecks (`not_verified` per il contratto di `verify=True` di DR-D3, server HTTP 400 in 1 s invariato) e per la suite 4 di Alacritty (`ci.yml:21` solo Windows/macOS, esclusa per contratto Linux). Per il backend di Paperless-ngx i log completi non sono nei record proiettati: scritto «non leggibile dai due capi del log» con il comando `--only paperless-ngx` pronto. Versioni di `uv`, `rustc` e `cargo` aggiunte ai record del pilota e verificate con test in Verify (`tests/test_w3_critical_fixes.py`). |
| Origine | Rilievo R-0002 del registro, nato dalla [revisione del 24 dicembre](#i-17-obiettivi-aperti-del-pilota). Una scheda nata da un rilievo non ha un prompt |

**Obiettivo.** Dare a ognuno dei 21 obiettivi del pilota un esito, una causa e una classe letti dai record salvati, correggere solo le cause viste in due progetti e scrivere il profilo della corsa di candidatura prima che parta.

**Che cosa c’è già.** I record della [corsa del 24 dicembre](../../../benchmarks/minimum-product/pilot.md#pilot-on-24-december-2026) e la classificazione proposta nella sezione 1.5: nessuna causa comune a due progetti, cinque obiettivi solo di LLDAP, due suite di Alacritty che il modello o una scelta esplicita conservano, due obiettivi che chiedono un valore della persona, quattro limiti di ambiente o di perimetro, due regressioni recenti e due che dipendono da come si misura. Quella tabella è una lettura mia: questa attività la verifica riga per riga.

**Esempio.** Nel negozio d’esempio la suite delle spedizioni fallisce perché chiede un servizio esterno di prova. Se nessun altro progetto del pilota ha la stessa causa, resta una lacuna con `casi: 1` e non riceve codice. Se la stessa causa compare in un secondo progetto, diventa una correzione con il suo test.

**Lavoro.**

1. Compila la tabella dei 21 obiettivi (esito, causa, classe, record) dai record salvati, senza nuove corse.
2. Leggi dai log salvati la causa dei fallimenti del backend di Paperless-ngx. Se i log non bastano, scrivi «non leggibile dai due capi del log» e prepara il comando `--only paperless-ngx`.
3. Decidi per iscritto i due obiettivi persi: l’avvio verificato di Healthchecks, perso il 23 dicembre e con la causa già in [«When a service starts from an image»](../../../benchmarks/minimum-product/pilot.md#when-a-service-starts-from-an-image), e la suite 4 di Alacritty, che è un job dichiarato solo per Windows e macOS oppure una suite che il lettore deve dichiarare di nuovo.
4. Correggi con un test ogni causa vista in due progetti. Una causa di un solo progetto resta una lacuna.
5. Scrivi il profilo della corsa di candidatura: `base-1` identico a quello dei 13 record, più una visita desktop separata con l’esplorazione, fuori dai totali, e le versioni degli strumenti nel record.

**Regola di arresto.** Dopo il secondo `--only` senza esito l’obiettivo resta una lacuna con la causa, e non si rifà.

**Fuori perimetro.** Una corsa completa del pilota (è D28.6); codice per una causa vista su un solo progetto; cambiare i progetti del pilota.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] La tabella dei 21 obiettivi ha esito, causa, classe e record per ogni riga
- [x] I fallimenti del backend di Paperless-ngx hanno la causa letta dai log, oppure «non leggibile dai due capi del log» con il comando `--only paperless-ngx` pronto
- [x] L’avvio perso di Healthchecks e la suite 4 di Alacritty hanno una decisione scritta
- [x] Ogni causa vista in due progetti ha una correzione e un test; ogni causa di un solo progetto è una lacuna con `casi: 1`
- [x] Il profilo della corsa di candidatura è scritto prima della corsa, con le versioni degli strumenti nel record

## 10. W4 · Dal gesto all'effetto

W4 dimostra la promessa centrale di Daodan: seguire un’azione dell’utente fino all’effetto sui dati. Sette attività, circa una settimana.

**Cancello di uscita.** Robot Shop e Linkding sono provati dal gesto all’effetto nella stessa esecuzione, con un controllo negativo che resta una lacuna. La mappa a fine analisi accetta le risposte valide del modello. I test dei rilievi F8 e F9 sono verdi senza `xfail`. Il grafo conserva fonte e stato dei collegamenti sulle [stesse 20 chiamate](#confronto-delle-20-chiamate), con zero false certezze e copertura finale misurata.

**Prima di partire.** DR-D10, DR-D15 e DR-D16 sono decise su tua delega.

| Attività | Etichetta | Dipende da | Sblocca |
| --- | --- | --- | --- |
| D08.1 Effetti attesi di due flussi reali | `daodan-grafo-flussi` | Nessuna | D11.3, D08.3 |
| D11.3 Gesti e risposte nei due flussi web | `daodan-web-webview` | D11.1, D08.1, DR-D16 | D08.3 |
| D08.2 Ingressi e chiamate uniti con la provenienza | `daodan-grafo-flussi` | D05.2, D06.2 | D08.3 |
| D08.4 Freschezza ed evidenze osservate | `daodan-grafo-flussi` | D28.2, DR-D10, DR-D15 | Cancello W4 |
| D08.3 Dal gesto al risultato | `daodan-grafo-flussi` | D08.1, D08.2, D11.3 | Cancello W4 |
| D20.1 Riprodurre le risposte rifiutate dalla mappa | `daodan-mappa-ia` | Nessuna | D20.2 |
| D20.2 Recuperare una risposta non valida | `daodan-mappa-ia` | D20.1 | Cancello W4 |

Le schede seguono l'ordine della sequenza unica.

### 42 · D08.1 · Definire gli effetti attesi di due flussi reali

| Campo | Valore |
| --- | --- |
| Numero | 42 di 110 (prodotto minimo: 1–60) |
| Wave | W4 · Dal gesto all'effetto |
| Area | 08 Grafo e flussi |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-grafo-flussi`, `w4`, `misura`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D11.3, D08.3 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026 · [PR #162](https://github.com/acaprino/daodan/pull/162). [Due flussi etichettati](../../../benchmarks/minimum-product/README.md#d081--two-flows-from-the-gesture-to-the-effect) con un controllo negativo ciascuno. Nessuno è ancora stato eseguito. |
| Nel foglio Jira | Sì: livello 1, priorità High |

**Obiettivo.** Per Robot Shop e Linkding, la catena attesa azione, chiamata, gestore, effetto, scritta prima di ogni prova.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/`
- `examples/robot-shop/`
- `examples/linkding/`
- `docs/reference/reference-corpus.md`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D08.1, wave W4, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Non modificare daodan/.

Obiettivo: per Robot Shop e Linkding, la catena attesa azione, chiamata, gestore, effetto, scritta prima di ogni prova.

Contesto: i due casi sono in examples/robot-shop e examples/linkding, con system.json e graph.json di riferimento. Il README del repository percorre Robot Shop: un aggiornamento del carrello seguito fino allo storefront. Il codice dei progetti non si esegue: i riferimenti si scrivono leggendo il sorgente, mai l'uscita di Daodan (docs/reference/reference-corpus.md).

Lavoro: scegli un flusso per progetto con una scrittura osservabile. Per ogni passaggio indica il riferimento nel sorgente e la condizione di successo. Distingui ciò che si prova dal sorgente da ciò che richiede un'osservazione durante la corsa. Aggiungi un controllo negativo: la conferma appare ma l'effetto finale manca.

Fatto quando: i due flussi attesi e il controllo negativo sono accanto alla scheda di D28.1, ogni passaggio con riferimento e condizione.

Chiudi con: modifiche, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I due flussi attesi e il controllo negativo sono accanto alla scheda di D28.1, ogni passaggio con riferimento e condizione

**Scheda originale del foglio Jira.** Titolo: Definire gli effetti attesi di due flussi reali. Bloccata da: Nessuno. Sblocca: D08.3, D11.3.

- Lavoro richiesto: Usare Robot Shop e Linkding per identificare azione, chiamata, gestore ed effetto. Distinguere prove dal sorgente e osservazioni necessarie durante la corsa.
- Criteri di accettazione: Ogni passaggio ha un riferimento e una condizione di successo. In Robot Shop il totale passa da 67 € a 134 € aggiungendo due volte lo stesso articolo.

### 43 · D08.2 · Unire ingressi e chiamate senza perdere la provenienza

| Campo | Valore |
| --- | --- |
| Numero | 43 di 110 (prodotto minimo: 1–60) |
| Wave | W4 · Dal gesto all'effetto |
| Area | 08 Grafo e flussi |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-grafo-flussi`, `w4`, `correzione`, `perimetro-mvp` |
| Viene dopo | D05.2 Risoluzione delle chiamate e indici parziali: serve «destinazioni e incertezze misurate»; D06.2 Ingressi riuniti nel passo 6: serve «ingressi normalizzati» |
| Sblocca | D08.3 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026. Il grafo conserva 16 legami statici e le alternative aperte in dieci siti. Collegamenti concreti sostenuti in 14/20, prove di esecuzione in 9/20. Nessuna divergenza reale osservata. I due flussi web restano da provare in D08.3. [Prove](../../../benchmarks/minimum-product/w4.md) |
| Nel foglio Jira | Sì: livello 4, priorità High |

**Obiettivo.** Nel grafo ogni arco mostra fonte e stato, e un collegamento ambiguo non diventa certo.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `docs/architecture/steps/08-assemble-graph.md`
- `daodan/core/flows.py`
- `daodan/core/graph_algorithms.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D08.2, wave W4. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push e leggi Verify. Prima leggi docs/architecture/analysis-playbook.md e docs/architecture/steps/08-assemble-graph.md.

Obiettivo: nel grafo ogni arco mostra fonte e stato, e un collegamento ambiguo non diventa certo.

Contesto: passo 8, daodan/core/flows.py, flow_evidence.py, flow_paths.py, code_graph.py, edge_grading.py. Gli ingressi vengono dal passo 6 (D06.2) e le chiamate dal passo 5 (D05.2). Gli algoritmi sui grafi si prendono da daodan/core/graph_algorithms.py: nessuna visita riscritta.

Componi le destinazioni delle chiamate con gli ingressi. Tieni separati dati statici, regole proposte e passaggi osservati. Mantieni distinti gli ingressi omonimi di moduli diversi. Sulle 20 chiamate di D05.1 affianca le prove statiche di D05.2, le osservazioni di D07.4 e gli archi del grafo. Verifica che una traccia su una destinazione lasci visibili le alternative e che una divergenza conservi entrambe le fonti.

Fatto quando: un test mostra fonte e stato per ogni arco di un caso piccolo; un collegamento ambiguo resta candidato; il grafo di riferimento dei casi di D28.1 non peggiora.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Un test mostra fonte e stato per ogni arco di un caso piccolo
- [x] Un collegamento ambiguo resta candidato
- [x] Il grafo di riferimento dei casi di D28.1 non peggiora
- [x] Il grafo conserva fonti, stati e divergenze sulle 20 chiamate, senza estendere una traccia a percorsi mai osservati

**Scheda originale del foglio Jira.** Titolo: Unire ingressi e chiamate senza perdere la provenienza. Bloccata da: D05.2, D06.2. Sblocca: D08.3, D20.3.

- Lavoro richiesto: Comporre le destinazioni delle chiamate con gli ingressi rilevati. Conservare separatamente dati statici, regole proposte e passaggi osservati.
- Criteri di accettazione: Il grafo mostra per ogni arco fonte e stato. Un collegamento ambiguo non diventa certo e gli ingressi omonimi non si fondono.

### 44 · D11.3 · Registrare gesti e risposte nei due flussi web

| Campo | Valore |
| --- | --- |
| Numero | 44 di 110 (prodotto minimo: 1–60) |
| Wave | W4 · Dal gesto all'effetto |
| Area | 11 Web e webview |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-web-webview`, `w4`, `correzione`, `perimetro-mvp`, `decisione-tua` |
| Viene dopo | D11.1 Arresti prima della prima schermata: serve «diagnosi degli avvii»; D08.1 Effetti attesi di due flussi reali: serve «passi e risultati da osservare»; DR-D16 stato di `webview` (decisa su tua delega) |
| Sblocca | D08.3, D29.1 (dopo il prodotto minimo) |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. Aspetta le tue decisioni DR-D16. |
| Esito | Fatta il 22 dicembre 2026. Il [registro dei gesti](../../../benchmarks/minimum-product/web-flows.md) associa i due clic sul carrello a due GET e il salvataggio del segnalibro al POST e al reindirizzamento. Nel controllo concorrente il primo clic conserva lo stato `unanswered` perché la risposta arriva fuori intervallo. [83 test superati](https://modal.com/apps/alfio-caprino/main/ap-u51q6TmncZz6bWhWVtDfPF). |
| Nel foglio Jira | Sì: livello 2, priorità High |

**Obiettivo.** Per Robot Shop e Linkding un registro che permette di seguire il gesto fino al risultato, o fino al primo punto senza prova.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/steps/07-run-and-observe.md`
- `daodan/core/dynamic/app.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D11.3, wave W4. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Nessuna corsa Modal senza la richiesta del proprietario. Prima leggi docs/architecture/steps/07-run-and-observe.md.

Obiettivo: per Robot Shop e Linkding un registro che permette di seguire il gesto fino al risultato, o fino al primo punto senza prova.

Contesto: avvii resi ripetibili in D11.1; flussi attesi in D08.1. Componenti: daodan/core/dynamic/app.py, explore.cjs, observed_entries.py. Decisione del proprietario DR-D16: se le tuple DOM hanno un consumatore pianificato.

Lavoro: acquisisci azione, richiesta, risposta e stato finale con un identificatore di esecuzione comune. Una risposta mascherata resta mascherata: non si ricostruisce.

Fatto quando: sui due casi il registro lega ogni gesto alla sua richiesta e al suo esito nella stessa esecuzione; i test sono `real_kiri`; nessun valore privato compare nei log.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Sui due casi il registro lega ogni gesto alla sua richiesta e al suo esito nella stessa esecuzione
- [x] I test sono `real_kiri`
- [x] Nessun valore privato compare nei log

**Scheda originale del foglio Jira.** Titolo: Registrare i gesti e le risposte nei due flussi web. Bloccata da: D11.1, D08.1. Sblocca: D08.3.

- Lavoro richiesto: Rendere ripetibili gli avvii compatibili di Robot Shop e Linkding. Acquisire azione, richiesta, risposta e stato finale con un identificatore di esecuzione.
- Criteri di accettazione: Per ciascun caso il registro consente di seguire il gesto fino al risultato o al primo punto senza prova. Nessuna risposta mascherata viene ricostruita.

### 45 · D08.4 · Dare una regola a freschezza ed evidenze osservate

| Campo | Valore |
| --- | --- |
| Numero | 45 di 110 (prodotto minimo: 1–60) |
| Wave | W4 · Dal gesto all'effetto |
| Area | 08 Grafo e flussi |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-grafo-flussi`, `w4`, `correzione`, `perimetro-mvp`, `decisione-tua`, `nuova`, `deep-review` |
| Viene dopo | D28.2 Inventario dei rilievi aperti; DR-D10 esiti al modello e al passo 9 (decisa su tua delega); DR-D15 vita delle righe osservate (decisa su tua delega) |
| Sblocca | Cancello W4 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. Aspetta le tue decisioni DR-D10, DR-D15. |
| Esito | Fatta il 22 dicembre 2026. F8 e F9 chiusi. Se test e applicazione hanno osservato la stessa destinazione in momenti diversi, il resoconto conserva entrambe le date e conta il collegamento una sola volta. Restano distinti i dati vecchi. Su input identici si riusano modelli, indici, suite e risposte valide. I passi di rendicontazione e controllo selezionati continuano a rileggere i dati come da contratto. [Prove](../../../docs/adr/2026-12-22-retry-observation-failures-caused-by-the-environment.md) |
| Nel foglio Jira | No: attività nuova, nata dai rilievi della deep review |

**Obiettivo.** Chiudere i rilievi F8 e F9 della deep review: esiti transitori e deterministici sono distinti, e le evidenze osservate hanno provenienza e una regola di vita.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `docs/architecture/services/pipeline-orchestration.md`
- `tests/test_findings_model_tasks.py`
- `tests/test_findings_pipeline.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D08.4, wave W4. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push e leggi Verify. Prima leggi docs/architecture/analysis-playbook.md e docs/architecture/services/pipeline-orchestration.md.

Obiettivo: chiudere i rilievi F8 e F9 della deep review: esiti transitori e deterministici sono distinti, e le evidenze osservate hanno provenienza e una regola di vita.

Contesto: è l'intervento I8. I test aperti sono in tests/test_findings_model_tasks.py (F8: una revisione parziale degli host fa ripartire il passo 4 a ogni scansione veloce) e tests/test_findings_pipeline.py (F9). Decisioni del proprietario: DR-D15 (le righe osservate in una corsa precedente restano nella mappa dopo un «No» o un fallimento, e con quale provenienza) e DR-D10 (gli esiti di preparazione ed esecuzione tornano al passo 9).

Lavoro: una sola classificazione transitorio o deterministico per record, cache degli osservatori e interfaccia; `hosts` fuori dalla freschezza del passo 4; `observed_at` fuori dal digest; le righe osservate portano la corsa che le ha prodotte.

Fatto quando: i test F8 e F9 passano senza xfail; una rilettura identica non fa ripartire passi; nessun test prima verde è rosso.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I test F8 e F9 passano senza xfail
- [x] Una rilettura identica non fa ripartire passi
- [x] Nessun test prima verde è rosso

### 46 · D08.3 · Provare il percorso completo dal gesto al risultato

| Campo | Valore |
| --- | --- |
| Numero | 46 di 110 (prodotto minimo: 1–60) |
| Wave | W4 · Dal gesto all'effetto |
| Area | 08 Grafo e flussi |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Etichette | `daodan-grafo-flussi`, `w4`, `verifica`, `perimetro-mvp`, `modal` |
| Viene dopo | D08.1 Effetti attesi di due flussi reali: serve «effetti e condizioni attese»; D08.2 Ingressi e chiamate uniti con la provenienza: serve «grafo con fonti distinte»; D11.3 Gesti e risposte nei due flussi web: serve «tracce di azione e risposta» |
| Sblocca | Cancello W4, D31.1, D29.2 (dopo il prodotto minimo) |
| Corsa a pagamento | Sì: l'attività è una corsa su Modal, parte solo su tua richiesta |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026. [Due flussi e due controlli negativi](../../../benchmarks/minimum-product/web-flows.md). Le conferme restano visibili quando manca il segnalibro o il secondo articolo. Il [grafo finale](../../../benchmarks/minimum-product/w4-calls.md) copre 14 siti su 20 senza false certezze. I [controlli di W4](https://modal.com/apps/alfio-caprino/main/ap-34o8TOUBlYfacPHmtscdTb) includono F8, F9 e le risposte alla mappa finale. |
| Nel foglio Jira | Sì: livello 5, priorità High |

**Obiettivo.** Su Robot Shop e Linkding, ogni effetto provato appartiene alla stessa esecuzione dell'azione che lo ha causato.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D08.3, wave W4. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. La corsa su Modal è a pagamento: parte solo se il proprietario la chiede in questa richiesta.

Obiettivo: su Robot Shop e Linkding, ogni effetto provato appartiene alla stessa esecuzione dell'azione che lo ha causato.

Contesto: flussi attesi in D08.1, registro dei gesti in D11.3, grafo con provenienza in D08.2.

Riconcilia le tracce del browser e del servizio con il grafo. Esegui anche il controllo negativo di D08.1. Pubblica separatamente il confronto di D08.2 con 20 righe, una per chiamata, e tre colonne di risultati per W2, W3 e W4. Verifica che ogni prova riguardi la stessa revisione del progetto e che ogni passaggio osservato rimandi alla sua corsa. Committa il risultato come benchmark ripetibile, con la regola di decisione scritta prima.

Fatto quando: i due flussi risultano provati passaggio per passaggio; il controllo negativo conserva la lacuna e non dichiara il flusso verificato; i risultati sono nel repository con il commit di Daodan.

Chiudi con: corse ed esiti, costo, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I due flussi risultano provati passaggio per passaggio
- [x] Il controllo negativo conserva la lacuna e non dichiara il flusso verificato
- [x] I risultati sono nel repository con il commit di Daodan
- [x] Il confronto W2–W4 sulle 20 chiamate riporta la copertura finale e zero false certezze nel grafo

**Scheda originale del foglio Jira.** Titolo: Provare il percorso completo dal gesto al risultato. Bloccata da: D08.1, D08.2, D11.3. Sblocca: Nessuna.

- Lavoro richiesto: Riconciliare le tracce del browser e del servizio con il grafo. Verificare anche un caso in cui appare la conferma ma manca l’effetto finale.
- Criteri di accettazione: Per entrambi i flussi ogni effetto provato appartiene alla stessa esecuzione dell’azione. Il controllo negativo conserva la lacuna e non dichiara il flusso verificato.

### 47 · D20.1 · Riprodurre le risposte rifiutate dalla mappa

| Campo | Valore |
| --- | --- |
| Numero | 47 di 110 (prodotto minimo: 1–60) |
| Wave | W4 · Dal gesto all'effetto |
| Area | 20 Mappa automatica con IA |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-mappa-ia`, `w4`, `misura`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D20.2 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 21 dicembre 2026 · [PR #160](https://github.com/acaprino/daodan/pull/160). I [test](../../../tests/test_map_refused_answers.py) ripetono i cinque casi senza rete. La risposta del primo non era conservata ed è ricostruita dalla causa. |
| Nel foglio Jira | Sì: livello 1, priorità High |

**Obiettivo.** Riprodurre senza modello i cinque arresti della mappa su Bank of Anthos.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `benchmarks/blind-discovery/README.md`
- `daodan/core/app.py`
- `benchmarks/blind-discovery/results/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D20.1, wave W4, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Nessuna chiamata a un modello.

Obiettivo: riprodurre senza modello i cinque arresti della mappa su Bank of Anthos.

Contesto: benchmarks/blind-discovery/README.md, corse del 19 dicembre 2026: 0 nodi su 47 e 0 flussi su 26 in cinque corse. In quattro l'App ha chiuso la mappa a una delle prime risposte che non poteva accettare (un JSON tra recinti, una nota dopo il JSON, un motivo oltre 400 caratteri). Nella quinta la mappa ha rivisto 105 ingressi su 131 senza provare flussi, perché la sessione dei legami non aveva scritto regole. Il codice è in daodan/core/app.py (`link`, `map`, `_follow`) e le sessioni salvate in benchmarks/blind-discovery/results.
Lavoro: dalle sessioni salvate ricava una risposta registrata per ciascun tipo di arresto. Scrivi i test che la passano all'App e affermano il comportamento corretto, marcati xfail con la causa.

Fatto quando: ogni arresto è un test ripetibile senza rete; il quinto caso identifica l'assenza di regole dei legami come causa separata.

Chiudi con: modifiche, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Ogni arresto è un test ripetibile senza rete
- [x] Il quinto caso identifica l'assenza di regole dei legami come causa separata

**Scheda originale del foglio Jira.** Titolo: Riprodurre le risposte rifiutate su Bank of Anthos. Bloccata da: Nessuno. Sblocca: D20.2.

- Lavoro richiesto: Usare le cinque sessioni salvate per distinguere testo aggiuntivo, JSON incompatibile, motivazione oltre limite e assenza di collegamenti ai dati.
- Criteri di accettazione: Ogni arresto è ripetibile senza chiamate al modello. La quinta prova identifica i 105 ingressi esaminati su 131 e l’assenza di prove di scrittura.

### 48 · D20.2 · Recuperare una risposta di mappatura non valida

| Campo | Valore |
| --- | --- |
| Numero | 48 di 110 (prodotto minimo: 1–60) |
| Wave | W4 · Dal gesto all'effetto |
| Area | 20 Mappa automatica con IA |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-mappa-ia`, `w4`, `correzione`, `perimetro-mvp` |
| Viene dopo | D20.1 Riprodurre le risposte rifiutate dalla mappa: serve «risposte rifiutate e cause riproducibili» |
| Sblocca | Cancello W4, D31.1 (dopo il prodotto minimo) |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 21 dicembre 2026 · [PR #160](https://github.com/acaprino/daodan/pull/160). Una domanda rifiutata due volte [resta aperta](../../adr/2026-12-21-leave-a-refused-answer-open-and-go-on-with-the-map.md) e la mappa prosegue. Nessuna nuova corsa su Bank of Anthos. |
| Nel foglio Jira | Sì: livello 2, priorità High |

**Obiettivo.** Una risposta non valida del modello non chiude più la mappa a fine analisi.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/core/app.py`
- `daodan/core/system_map.py`
- `docs/architecture/analysis-playbook.md`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D20.2, wave W4. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push e leggi Verify. Nessuna chiamata a un modello: il prodotto resta spento di default e i test usano risposte registrate.

Obiettivo: una risposta non valida del modello non chiude più la mappa a fine analisi.

Contesto: test di D20.1; daodan/core/app.py (`link`, `map`, `_follow`), daodan/core/system_map.py. I contratti degli scambi con il modello sono nel playbook docs/architecture/analysis-playbook.md.

Lavoro: restituisci al modello la violazione precisa, entro il numero di tentativi previsto. Conserva l'ultimo stato valido. Indica gli ingressi rimasti senza risposta. Distingui «mappa incompleta» da «nessun flusso». Se la sessione dei legami non ha scritto regole, dillo come causa.

Fuori perimetro: accettare fatti senza prova; ripetere la corsa a pagamento su Bank of Anthos (attività D20.3, dopo il prodotto minimo).

Fatto quando: i test di D20.1 passano senza xfail; una risposta corretta successiva viene accettata; nessun test prima verde è rosso.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I test di D20.1 passano senza xfail
- [x] Una risposta corretta successiva viene accettata
- [x] Nessun test prima verde è rosso

**Scheda originale del foglio Jira.** Titolo: Rendere recuperabile una risposta di mappatura non valida. Bloccata da: D20.1. Sblocca: D20.3.

- Lavoro richiesto: Restituire al modello la violazione precisa entro il numero di tentativi previsto. Conservare l’ultimo stato valido e indicare gli ingressi rimasti senza risposta.
- Criteri di accettazione: Il controllo accetta una risposta corretta successiva, scarta quella invalida e distingue mappa incompleta da assenza di flussi. Non produce fatti privi di prova.

## 11. W5 · Sicuro da consegnare

W5 chiude il prodotto minimo: le superfici dicono la stessa cosa, nessun segreto esce in chiaro, il codice inutile sparisce e la versione si pubblica. Dodici attività, circa una settimana.

**Cancello di uscita.** La scheda di D28.1 è tutta verde. App, CLI e MCP danno lo stesso esito sugli stessi dati. Nessun segreto di prova esce in chiaro da prompt, MCP, log, rapporti ed esportazioni. La release del prodotto minimo è pubblicata con wheel e zip della stessa versione.

**Revisione del 24 dicembre.** Resta solo D28.5 (D16.4, D28.3 e D28.6 sono chiuse il 24 dicembre; D16.4 e D28.6 sono accettate nel prodotto minimo con DR-D27 e DR-D25; D28.5 attende il lotto correttivo `DR-D28` sui rilievi `R-0017`–`R-0023` emersi da D28.6). Corse a pagamento: una, la corsa di candidatura (D28.6); D13.1 ha misurato nella sessione cloud, senza corsa a pagamento. D28.3 passa dopo D07.9 e prima della corsa di candidatura (DR-D29, decisa il 24 dicembre): così la candidata si misura una volta sola, sul codice che esce. La release (D28.5) viene dopo D16.4 e D28.6, con il driver automatico della finestra Windows nel flusso di release (DR-D30). La sequenza è nella [strada che resta](#la-strada-che-resta-fino-alla-release).

**Prima di partire.** DR-D17 e DR-D22 sono decise su tua delega. DR-D12 è già presa con l’ADR del 14 dicembre. D28.3 riusa anche DR-D16 e DR-D18, già date in W4 e W2.

| Attività | Etichetta | Dipende da | Sblocca |
| --- | --- | --- | --- |
| D09.2 Inventario allineato al confronto delle versioni | `daodan-sicurezza-dipendenze` | D04.3, D09.1, DR-D17 | D28.5, D09.3 (dopo) |
| D16.2 Formati scoperti nei canali protetti | `daodan-segreti` | D16.1 | D16.3 |
| D16.4 I valori dati nella conversazione nei canali protetti (nuova) | `daodan-segreti` | D16.2, DR-D27 | D28.5 |
| D16.3 Confronto ripetuto sui progetti etichettati | `daodan-segreti` | D16.2 | D28.5 |
| D14.1 Continuità delle identità su revisioni reali | `daodan-storico-progetto` | Nessuna | D14.2 |
| D14.2 Conflitti, note e fonti dopo una nuova analisi | `daodan-storico-progetto` | D14.1 | D28.5, D26.2 (dopo) |
| D15.1 Compiti comparabili con e senza mappa | `daodan-mcp-contesto` | Nessuna | D15.2 |
| D15.2 CLI, MCP e Codebase Map a confronto | `daodan-mcp-contesto` | D15.1 | D28.5, D15.3 (dopo) |
| D13.1 Limite di disposizione dei grafi densi | `daodan-app-viewer` | Nessuna | D13.2 |
| D13.2 Recupero quando il grafo supera il limite | `daodan-app-viewer` | D13.1 | D28.5 |
| D28.3 Semplificazione | `daodan-mvp` | Cancello W2, D07.9, DR-D17, DR-D22 | D28.5 |
| D28.4 Governo e orchestrazione | `daodan-mvp` | D10.3, DR-D12, DR-D22 | D28.5 |
| D28.6 Misurare la candidata al rilascio (nuova) | `daodan-mvp` | D07.9, D28.3, DR-D25, DR-D28 | D28.5 |
| D28.5 Release del prodotto minimo | `daodan-mvp` | Tutte le attività W0–W5 | Wave successive |

D14, D15, D13 e D16 non dipendono tra loro: quattro sessioni possono lavorare in parallelo. D28.3 e D28.4 toccano molti file e partono una alla volta. D28.4 è fatta. Dal 24 dicembre D28.3 parte dopo D07.9, senza aspettare il cancello di W3 (DR-D29).

Le schede seguono l'ordine della sequenza unica.

### 49 · D09.2 · Inventario allineato al confronto delle versioni

| Campo | Valore |
| --- | --- |
| Numero | 49 di 110 (prodotto minimo: 1–60) |
| Wave | W5 · Sicuro da consegnare |
| Area | 09 Sicurezza delle dipendenze |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-sicurezza-dipendenze`, `w5`, `correzione`, `perimetro-mvp`, `decisione-tua`, `deep-review` |
| Viene dopo | D09.1 Confronto dei tre ecosistemi attivi: serve «casi di confronto di riferimento»; D04.3 Origine e versione delle dipendenze: serve «versioni con origine per modulo»; DR-D17 osv-scanner offline (decisa su tua delega) |
| Sblocca | D28.5, D09.3 (dopo), D09.4 (dopo il prodotto minimo) |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. Aspetta le tue decisioni DR-D17. |
| Esito | Fatta il 22 dicembre 2026 · [PR #167](https://github.com/acaprino/daodan/pull/167). La fonte di un pacchetto è quella del file che lo sceglie o del suo lockfile. Chi non viene dal registro pubblico resta nell’inventario con la sua origine, senza avvisi pubblici. [Regola e limiti](../../architecture/services/security.md#packages-from-another-source). |
| Nel foglio Jira | Sì: livello 3, priorità Medium |

**Obiettivo.** Il passo 9 confronta solo identità e versioni con provenienza sufficiente, e App, CLI e MCP danno lo stesso esito.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `docs/architecture/analysis-playbook.md`
- `docs/architecture/steps/09-check-dependencies.md`
- `daodan/security/`
- `daodan/core/versions.py`
- `daodan/core/ecosystems.py`
- `tests/test_security.py`
- `tests/test_versions.py`
- `viewer/app/dependency-security.tsx`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D09.2, wave W5. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Nessuna corsa Modal: prepara il comando e fermati. Prima leggi docs/architecture/analysis-playbook.md, docs/architecture/steps/09-check-dependencies.md e la sezione «Evoluzione coordinata del controllo delle dipendenze» di AGENTS.md.

Obiettivo: il passo 9 confronta solo identità e versioni con provenienza sufficiente, e App, CLI e MCP danno lo stesso esito.

Contesto: daodan/security/ (inventory.py, matching.py, catalog.py, service.py, cli.py), daodan/core/versions.py, daodan/core/ecosystems.py, tests/test_security.py, tests/test_versions.py, viewer/app/dependency-security.tsx. Risultato di D09.1 (misura di base) e di D04.3 (origine delle dipendenze). La deep review del 13 dicembre segnala: npm con lock e installazione perde dichiarazione e modulo; «installato» significa il ripristino dell'indice e non quello dell'esecuzione; security.json non ha lettori; catalogo e matching reimplementati (F14, F16). Decisione DR-D17 (valutazione di osv-scanner offline): se manca, fermati e chiedila.

Lavoro: passa al motore centrale solo le identità con ecosistema, nome e versione provati. Verifica alias, origini alternative (git, file, registro privato) e dati incompleti. Un fatto che manca si aggiunge al passo che lo produce, mai in daodan/security/. Ogni confronto di versione passa da daodan/core/versions.py.

Fuori perimetro: nuovi ecosistemi oltre npm, PyPI e crates.io (attività D09.3); rileggere manifesti o lockfile nel passo 9; nuove fonti di avvisi.

Fatto quando: sullo stesso inventario e catalogo App, CLI e MCP restituiscono lo stesso esito, provato da un test; ogni componente escluso conserva la causa; un componente unsupported_ecosystem resta visibile; Verify è verde.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Sullo stesso inventario e catalogo App, CLI e MCP restituiscono lo stesso esito, provato da un test
- [x] Ogni componente escluso conserva la causa
- [x] Un componente unsupported_ecosystem resta visibile
- [x] Verify è verde

**Scheda originale del foglio Jira.** Titolo: Allineare l’inventario al confronto delle versioni. Bloccata da: D04.3, D09.1. Sblocca: D09.3.

- Lavoro richiesto: Passare al motore centrale solo identità e versioni con provenienza sufficiente. Verificare alias, origini alternative e dati incompleti.
- Criteri di accettazione: L’App, la CLI e MCP restituiscono lo stesso esito sul medesimo inventario e catalogo. I componenti esclusi conservano la causa.

### 50 · D16.2 · Formati scoperti nei canali protetti

| Campo | Valore |
| --- | --- |
| Numero | 50 di 110 (prodotto minimo: 1–60) |
| Wave | W5 · Sicuro da consegnare |
| Area | 16 Protezione dei segreti |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-segreti`, `w5`, `correzione`, `perimetro-mvp` |
| Viene dopo | D16.1 Cinque omissioni note dei segreti: serve «casi sintetici e classificazione» |
| Sblocca | D16.3 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026 · [PR #162](https://github.com/acaprino/daodan/pull/162). [Ogni formato in ogni canale](../../../benchmarks/secret-detection/README.md#each-format-at-each-channel-21-december-2026). I formati ancora scoperti sono elencati con la causa. |
| Nel foglio Jira | Sì: livello 2, priorità High |

**Obiettivo.** I formati che la misura ha trovato scoperti non escono in chiaro da nessun canale protetto.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `.claude/agents/secret-catalog.md`
- `daodan/secrets/README.md`
- `benchmarks/secret-detection/README.md`
- `daodan/secrets/`
- `daodan/core/secret_mask.py`
- `docs/architecture/services/secrets-and-masking.md`
- `tests/`
- `tests/test_codebase_map_secret_mask.py`
- `tests/test_codebase_map_secret_files.py`
- `examples/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D16.2, wave W5. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Nessuna corsa Modal. Il valore di un segreto non si scrive mai, nemmeno in un test: usa valori sintetici del formato. Segui il profilo .claude/agents/secret-catalog.md e daodan/secrets/README.md (sezione Maintenance).

Obiettivo: i formati che la misura ha trovato scoperti non escono in chiaro da nessun canale protetto.

Contesto: benchmarks/secret-detection/README.md (80 progetti su 238; mancati: tre archivi di chiavi PKCS#12, un PEM in base64 dentro un Secret Kubernetes di bank-of-anthos, una chiave API Google in un plist). Risultato di D16.1. Codice: daodan/secrets/ (catalog.py, engine.py, patterns.py, secretlint.py), daodan/core/secret_mask.py, docs/architecture/services/secrets-and-masking.md. Test: tests/test_secrets_*.py, tests/test_codebase_map_secret_mask.py, tests/test_codebase_map_secret_files.py.

Lavoro: per i casi leggibili applica le regole del catalogo ufficiale prima di scriverne di proprie. Per i casi non ispezionabili (archivi binari) definisci quando trattenere l'intero contenuto e quando indicare il limite. Controlla ogni canale: prompt al modello, sorgente via MCP, log, rapporti, esportazioni e file .daodan.

Fuori perimetro: una regola nata su un solo progetto senza formato riconoscibile (resta una lacuna con la causa); modifiche ai casi di examples/, che cambiano solo con l'agente reference-intake.

Fatto quando: un test per formato e per canale mostra che l'esempio sintetico non esce in chiaro; i formati ancora non coperti sono elencati nel README del benchmark con la causa; nessun test dei falsi positivi prima verde è rosso.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Un test per formato e per canale mostra che l'esempio sintetico non esce in chiaro
- [x] I formati ancora non coperti sono elencati nel README del benchmark con la causa
- [x] Nessun test dei falsi positivi prima verde è rosso

**Scheda originale del foglio Jira.** Titolo: Gestire i formati scoperti nei canali protetti. Bloccata da: D16.1. Sblocca: D16.3, D22.3, D23.2, D24.2, D25.2.

- Lavoro richiesto: Applicare le regole del catalogo per i casi leggibili. Per i casi non ispezionabili definire quando trattenere il contenuto o indicare il limite.
- Criteri di accettazione: Il controllo copre prompt, sorgente MCP, log, rapporti ed esportazioni interessate. Nessun esempio protetto esce in chiaro e i formati non coperti sono espliciti.

### 50a · D16.4 · I valori dati nella conversazione nei canali protetti

| Campo | Valore |
| --- | --- |
| Numero | 50a. Nata dalla revisione del 24 dicembre e accettata lo stesso giorno con DR-D27: è nel prodotto minimo |
| Wave | W5 · Sicuro da consegnare |
| Area | 16 Protezione dei segreti |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Etichette | `daodan-segreti`, `w5`, `verifica`, `perimetro-mvp` |
| Viene dopo | D16.2 Formati scoperti nei canali protetti; DR-D27 (decisa il 24 dicembre) |
| Sblocca | D28.5 |
| Corsa a pagamento | No |
| Stato | Fatta il 24 dicembre 2026 |
| Esito | Fatta il 24 dicembre 2026. `tests/test_secrets_channels.py` esteso con `test_a_value_given_in_the_conversation_never_leaves_any_channel_or_sealed_file_in_clear` (in Verify): segue i tre canarini di D16.2 e una chiave opaca data nella conversazione lungo `start_dialogue`, cassaforte cifrata, `ui-dialogue.json`, log e record di Kiri, `attempts.jsonl`, prompt, rapporto HTML, `.daodan`, copia in chiaro, `visual.json` e copia protetta con password. Le cinque suite in Verify sono citate nella [scheda del prodotto minimo](../../../benchmarks/minimum-product/README.md#d164--values-given-in-the-conversation-across-the-protected-channels). |
| Origine | Rilievo R-0005 del registro, nato dalla [revisione del 24 dicembre](#su-develop-fuori-dalla-scheda). Una scheda nata da un rilievo non ha un prompt |

**Obiettivo.** Provare che un valore privato dato nella conversazione non esce in chiaro da nessuno dei canali che D16.2 protegge, né dai due file nuovi che lo conservano.

**Che cosa c’è già.** Dal 24 dicembre la conversazione chiede variabili e accessi che un avvio richiede, li conserva in un file che la password della persona apre e può proteggere con una password la copia salvata del file di progetto. Quattro test in Verify coprono le singole parti: `tests/test_vault.py`, `tests/test_app_dialogue.py`, `tests/test_start_dialogue.py` e `tests/test_protected_copy.py`. Il test dei canali di D16.2 (`tests/test_secrets_channels.py`) non segue ancora un valore che entra da qui.

**Esempio.** La persona scrive nella conversazione la password del database di prova del negozio. Daodan la passa al container per l’avvio. La prova cerca quel valore in prompt, log, record, rapporti e file salvati: deve trovarlo solo nel file protetto, cifrato.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Il test dei canali di D16.2 segue con gli stessi canarini un valore dato nella conversazione fino a prompt, log, record, `attempts.jsonl`, rapporti, file `.daodan` e copia protetta
- [x] I quattro test già in Verify restano verdi e sono citati nella scheda del prodotto minimo

### 51 · D16.3 · Confronto ripetuto sui progetti etichettati

| Campo | Valore |
| --- | --- |
| Numero | 51 di 110 (prodotto minimo: 1–60) |
| Wave | W5 · Sicuro da consegnare |
| Area | 16 Protezione dei segreti |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Etichette | `daodan-segreti`, `w5`, `verifica`, `perimetro-mvp`, `modal-su-richiesta` |
| Viene dopo | D16.2 Formati scoperti nei canali protetti: serve «regole e protezioni aggiornate» |
| Sblocca | D28.5 |
| Corsa a pagamento | Possibile: i test con Kiri vero girano su Modal, solo su tua richiesta |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026. [Confronto sugli 80 progetti](../../../benchmarks/secret-detection/README.md#d163--detection-after-the-key-store-change-22-december-2026). Da 36 a 39 gruppi su 40 grazie a tre archivi PKCS#12. Il gruppo residuo duplica un valore già trovato. Nessun falso positivo sui 159 valori innocui. Tempo mediano di 0,325 s per progetto. |
| Nel foglio Jira | Sì: livello 3, priorità High |

**Obiettivo.** Sapere se D16.2 ha migliorato il rilevamento senza aggiungere falsi positivi.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `benchmarks/secret-detection/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D16.3, wave W5, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Se il confronto chiede Modal, prepara il comando e fermati: una corsa a pagamento parte solo su richiesta del proprietario. Il valore di un segreto non si scrive mai nel rapporto.

Obiettivo: sapere se D16.2 ha migliorato il rilevamento senza aggiungere falsi positivi.

Contesto: benchmarks/secret-detection/ (README con regola di decisione e campione di 80 progetti: 40 gruppi di credenziali e 159 valori innocui). Versione di Daodan dopo D16.2.

Lavoro: ripeti il confronto sullo stesso campione con la stessa regola di decisione. Separa credenziali dei fornitori, altri segreti, segnaposto e valori innocui. Esamina uno per uno i nuovi falsi positivi. Riporta il costo del controllo (tempo per progetto).

Fuori perimetro: cambiare la regola di decisione dopo aver visto i numeri; correggere il rilevatore in questa attività.

Fatto quando: il README riporta prima e dopo sui 40 gruppi e sui 159 innocui, il costo e le cause residue; ogni nuovo falso positivo ha una riga con la causa.

Chiudi con: numeri, comando usato o da lanciare, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Il README riporta prima e dopo sui 40 gruppi e sui 159 innocui, il costo e le cause residue
- [x] Ogni nuovo falso positivo ha una riga con la causa

**Scheda originale del foglio Jira.** Titolo: Ripetere il confronto sui progetti etichettati. Bloccata da: D16.2. Sblocca: Nessuna.

- Lavoro richiesto: Confrontare la versione corretta con il campione di 80 progetti. Separare credenziali dei fornitori, altri segreti, segnaposto e valori innocui.
- Criteri di accettazione: Il confronto riporta i risultati sui 40 gruppi di credenziali e 159 innocui, il costo del controllo e le cause residue. Ogni nuovo falso positivo è esaminato.

### 52 · D14.1 · Continuità delle identità su revisioni reali

| Campo | Valore |
| --- | --- |
| Numero | 52 di 110 (prodotto minimo: 1–60) |
| Wave | W5 · Sicuro da consegnare |
| Area | 14 File .daodan e cronologia |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Etichette | `daodan-storico-progetto`, `w5`, `verifica`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D14.2 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026 · [PR #162](https://github.com/acaprino/daodan/pull/162). [Tre coppie di revisioni reali](../../../benchmarks/project-history/README.md#identities-on-real-revisions): nessuna identità persa o scambiata, 21 chiamate ambigue separate. |
| Nel foglio Jira | Sì: livello 1, priorità Low |

**Obiettivo.** Provare su due progetti reali che una nuova analisi riconosce gli stessi nodi e le stesse chiamate.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `benchmarks/project-history/README.md`
- `daodan/core/project_file.py`
- `docs/specs/project-file.md`
- `docs/architecture/services/views-and-project-file.md`
- `tests/test_codebase_map_project_file.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D14.1, wave W5. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Nessuna corsa Modal: prepara il comando e fermati. Il codice dei progetti analizzati non si esegue mai sull'host.

Obiettivo: provare su due progetti reali che una nuova analisi riconosce gli stessi nodi e le stesse chiamate.

Contesto: benchmarks/project-history/README.md (411 archi su 536 e 417 passi su 545 mantengono l'identità; nel caso da 2.000 schede uno spostamento aggiunge 1.204.224 byte). Codice: daodan/core/project_file.py (`analyse`), `project_rows.reconcile`; docs/specs/project-file.md (sezione «Recognising the same node at re-analysis»), docs/architecture/services/views-and-project-file.md. Test: tests/test_codebase_map_project_file.py.

Lavoro: confronta due revisioni di Actual e due di Linkding che contengono spostamenti di riga e chiamate ambigue. Tieni il test sintetico come riferimento separato. Scrivi i casi come test che si rieseguono.

Fuori perimetro: cambiare la regola di riconciliazione prima di avere i numeri; ridurre la crescita del file (lacuna separata, con la misura).

Fatto quando: le corrispondenze univoche mantengono l'identità; le ambigue restano separate e visibili; posizione precedente e corrente sono entrambe consultabili; i numeri stanno nel README del benchmark.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Le corrispondenze univoche mantengono l'identità
- [x] Le ambigue restano separate e visibili
- [x] Posizione precedente e corrente sono entrambe consultabili
- [x] I numeri stanno nel README del benchmark

**Scheda originale del foglio Jira.** Titolo: Provare la continuità delle identità su revisioni reali. Bloccata da: Nessuno. Sblocca: D14.2.

- Lavoro richiesto: Confrontare due revisioni di Actual e Linkding con spostamenti di riga e chiamate ambigue. Usare il test sintetico come riferimento separato.
- Criteri di accettazione: Le corrispondenze univoche mantengono l’identità. Le ambigue restano separate. La posizione precedente e quella corrente sono entrambe consultabili.

### 53 · D14.2 · Conflitti, note e fonti dopo una nuova analisi

| Campo | Valore |
| --- | --- |
| Numero | 53 di 110 (prodotto minimo: 1–60) |
| Wave | W5 · Sicuro da consegnare |
| Area | 14 File .daodan e cronologia |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-storico-progetto`, `w5`, `correzione`, `perimetro-mvp` |
| Viene dopo | D14.1 Continuità delle identità su revisioni reali: serve «coppie di revisioni verificate» |
| Sblocca | D28.5, D26.2 (dopo), D31.4, D29.4 (dopo il prodotto minimo) |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026. Ripetere la stessa pubblicazione completa non crea revisioni vuote. Una nuova analisi conserva la propria identità anche a valori uguali. Il controllo locale rifiuta modifiche manuali e motivazioni con segreti e maschera i record importati prima della scrittura. Quattro gruppi di verifica terminati con codice zero e cinque controlli mirati superati. [Prove](../../../benchmarks/project-history/README.md) |
| Nel foglio Jira | Sì: livello 2, priorità Low |

**Obiettivo.** Una correzione fatta a mano sopravvive a una nuova analisi e resta distinguibile dal dato letto.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/core/project_file.py`
- `docs/specs/project-file.md`
- `docs/architecture/services/views-and-project-file.md`
- `tests/test_codebase_map_project_file.py`
- `benchmarks/package-security/README.md`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D14.2, wave W5. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Nessuna corsa Modal.

Obiettivo: una correzione fatta a mano sopravvive a una nuova analisi e resta distinguibile dal dato letto.

Contesto: risultato di D14.1; daodan/core/project_file.py, docs/specs/project-file.md, docs/architecture/services/views-and-project-file.md (righe `confirm` e `pair`), tests/test_codebase_map_project_file.py, benchmarks/package-security/README.md (235 file .daodan, nessun segreto).

Lavoro: modifica a mano una scheda, cambia il valore di origine nella revisione successiva, rianalizza, chiudi e riapri il file portabile. Verifica la cronologia. Scrivi il caso come test.

Fuori perimetro: nuove funzioni di modifica nell'App; unione automatica dei conflitti.

Fatto quando: fonte, autore, motivazione e valore precedente restano distinguibili; un conflitto irrisolto è visibile; una rilettura identica non crea revisioni spurie; nessun segreto entra nel file.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Fonte, autore, motivazione e valore precedente restano distinguibili
- [x] Un conflitto irrisolto è visibile
- [x] Una rilettura identica non crea revisioni spurie
- [x] Nessun segreto entra nel file

**Scheda originale del foglio Jira.** Titolo: Verificare conflitti, note e fonti dopo una nuova analisi. Bloccata da: D14.1. Sblocca: D26.2.

- Lavoro richiesto: Modificare manualmente una scheda e cambiare il valore di origine nella revisione successiva. Riaprire il file portabile e verificare la cronologia.
- Criteri di accettazione: Fonte, autore, motivazione e valore precedente rimangono distinguibili. Un conflitto irrisolto è visibile e una rilettura identica non crea revisioni spurie.

### 54 · D15.1 · Compiti comparabili con e senza mappa

| Campo | Valore |
| --- | --- |
| Numero | 54 di 110 (prodotto minimo: 1–60) |
| Wave | W5 · Sicuro da consegnare |
| Area | 15 CLI, MCP e Codebase Map |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-mcp-contesto`, `w5`, `misura`, `perimetro-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D15.2 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026 · [PR #162](https://github.com/acaprino/daodan/pull/162). [Tre compiti su Linkding](../../../benchmarks/map-tasks/README.md) con riferimento, giudice automatico e regola di decisione. Nessuna corsa con un modello. |
| Nel foglio Jira | Sì: livello 1, priorità Medium |

**Obiettivo.** Tre compiti con soluzione di riferimento, pronti per confrontare un agente con e senza la mappa.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `benchmarks/context-retrieval/README.md`
- `daodan/core/mcp_server.py`
- `daodan/core/mcp_service.py`
- `daodan/core/context_packet.py`
- `daodan/core/retrieval.py`
- `tests/test_codebase_map_mcp.py`
- `tests/test_codebase_map_mcp_wire.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D15.1, wave W5, sola preparazione. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Nessuna chiamata a un modello e nessuna corsa Modal in questa attività.

Obiettivo: tre compiti con soluzione di riferimento, pronti per confrontare un agente con e senza la mappa.

Contesto: benchmarks/context-retrieval/README.md (stato «stopped»: la ricerca lessicale ha risolto 21 compiti privati su 23, la ibrida e il pacchetto statico 19 ciascuno). Codice: daodan/core/mcp_server.py, daodan/core/mcp_service.py, daodan/core/context_packet.py, daodan/core/retrieval.py. Test: tests/test_codebase_map_mcp.py, tests/test_codebase_map_mcp_wire.py.

Lavoro: scegli su un progetto del corpus una ricerca di chiamanti, una modifica e una verifica di impatto. Fissa commit, modello, limite di contesto e rubrica di correttezza. Scrivi il protocollo: conta prima indicizzazione, richieste, letture e tentativi falliti. Scrivi la regola di decisione prima di ogni misura.

Fuori perimetro: eseguire il confronto con un modello (attività D15.3, dopo il prodotto minimo); nuovi strumenti MCP.

Fatto quando: ogni compito ha soluzione di riferimento e prova di riuscita verificabile senza giudizio umano; protocollo e regola di decisione sono nel README del benchmark.

Chiudi con: file scritti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Ogni compito ha soluzione di riferimento e prova di riuscita verificabile senza giudizio umano
- [x] Protocollo e regola di decisione sono nel README del benchmark

**Scheda originale del foglio Jira.** Titolo: Preparare compiti comparabili con e senza mappa. Bloccata da: Nessuno. Sblocca: D15.2.

- Lavoro richiesto: Scegliere una ricerca di chiamanti, una modifica e una verifica di impatto. Fissare commit, modello, limite di contesto e rubriche di correttezza.
- Criteri di accettazione: Ogni compito ha una soluzione di riferimento e una prova di riuscita. Il protocollo conta prima indicizzazione, richieste, letture e tentativi falliti.

### 55 · D15.2 · CLI, MCP e Codebase Map a confronto

| Campo | Valore |
| --- | --- |
| Numero | 55 di 110 (prodotto minimo: 1–60) |
| Wave | W5 · Sicuro da consegnare |
| Area | 15 CLI, MCP e Codebase Map |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Etichette | `daodan-mcp-contesto`, `w5`, `verifica`, `perimetro-mvp`, `deep-review` |
| Viene dopo | D15.1 Compiti comparabili con e senza mappa: serve «compiti con risultati attesi» |
| Sblocca | D28.5, D15.3 (dopo) |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026. Confrontati i dati comuni tra superfici. Il confronto dei chiamanti ora chiede di aggiornare la mappa corrente dopo la modifica. La prima lettura della CLI rinvia i comandi al passaggio completo previsto. Con --no-engine conserva gli strumenti sincroni. Nessun nuovo pulsante nell’App o invio al modello. [Prove](../../../benchmarks/map-tasks/README.md) |
| Nel foglio Jira | Sì: livello 2, priorità Medium |

**Obiettivo.** Sulla stessa revisione CLI, MCP e App rispondono con gli stessi dati, e una mappa scaduta non passa per aggiornata.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `daodan/__main__.py`
- `daodan/core/mcp_server.py`
- `daodan/core/mcp_service.py`
- `daodan/core/app.py`
- `daodan/core/context_packet.py`
- `tests/`
- `tests/test_codebase_map_index_cli.py`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D15.2, wave W5. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Nessuna corsa Modal: prepara il comando e fermati.

Obiettivo: sulla stessa revisione CLI, MCP e App rispondono con gli stessi dati, e una mappa scaduta non passa per aggiornata.

Contesto: compiti di D15.1. Codice: daodan/__main__.py (CLI), daodan/core/mcp_server.py, daodan/core/mcp_service.py, daodan/core/app.py, daodan/core/context_packet.py. La deep review segnala che App e MCP usano `fast_scan` e la CLI no (F16): verifica se dopo D08.4 è ancora vero. Test: tests/test_codebase_map_mcp*.py, tests/test_codebase_map_index_cli.py.

Lavoro: sulla stessa revisione confronta differenze, simboli, chiamanti e impatto restituiti dalle tre superfici. Includi una mappa scaduta e una risposta oltre il limite di contesto. Dove le superfici divergono, correggi nel nucleo applicativo comune e non nell'adattatore.

Fuori perimetro: misurare il vantaggio per un agente (D15.3); cambiare il formato delle risposte MCP senza una divergenza provata.

Fatto quando: un test mostra risposte uguali sui dati comuni; il contesto dichiara le informazioni omesse; una mappa scaduta è marcata come tale su tutte e tre le superfici.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Un test mostra risposte uguali sui dati comuni
- [x] Il contesto dichiara le informazioni omesse
- [x] Una mappa scaduta è marcata come tale su tutte e tre le superfici

**Scheda originale del foglio Jira.** Titolo: Confrontare i risultati di CLI, MCP e Codebase Map. Bloccata da: D15.1. Sblocca: D15.3.

- Lavoro richiesto: Usare la stessa revisione per verificare differenze, simboli, chiamanti e impatto. Includere una mappa scaduta e una risposta oltre il limite di contesto.
- Criteri di accettazione: Gli strumenti concordano sui dati comuni. Il contesto segnala informazioni omesse e una mappa scaduta non viene presentata come aggiornata.

### 56 · D13.1 · Limite di disposizione dei grafi densi

| Campo | Valore |
| --- | --- |
| Numero | 56 di 110 (prodotto minimo: 1–60) |
| Wave | W5 · Sicuro da consegnare |
| Area | 13 App e visualizzatore |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-app-viewer`, `w5`, `misura`, `perimetro-mvp`, `modal` |
| Viene dopo | Nessuna |
| Sblocca | D13.2 |
| Corsa a pagamento | Sì: l'attività è una corsa su Modal, parte solo su tua richiesta |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026 · [PR #162](https://github.com/acaprino/daodan/pull/162). [Misura sui grafi reali](../../../benchmarks/codebase-explorer/README.md#real-graphs-on-the-page) nella sessione cloud, senza Modal. Nessun primo grafo dei 238 riferimenti arriva al limite. Conta il numero di archi per nodo, non solo quello dei nodi. |
| Nel foglio Jira | Sì: livello 1, priorità Medium |

**Obiettivo.** Sapere dove un grafo reale supera il limite di disposizione e quale parte del tempo lo causa.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `benchmarks/codebase-explorer/modal_page_scale.py`
- `benchmarks/codebase-explorer/README.md`
- `viewer/src/layoutClient.ts`
- `viewer/src/layout.worker.ts`
- `viewer/src/elkGraph.ts`
- `viewer/src/useLayout.ts`
- `viewer/src/projection.ts`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D13.1, wave W5, sola misura. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. La misura della pagina gira su Modal (benchmarks/codebase-explorer/modal_page_scale.py): prepara il comando e fermati, parte solo su richiesta del proprietario.

Obiettivo: sapere dove un grafo reale supera il limite di disposizione e quale parte del tempo lo causa.

Contesto: benchmarks/codebase-explorer/README.md (soglie: 300 nodi disegnati entro 2 s, selezione p95 entro 100 ms, disposizione entro 5.000 ms; sei casi densi superano il limite e non vengono disegnati). Codice: viewer/src/layoutClient.ts, viewer/src/layout.worker.ts, viewer/src/elkGraph.ts, viewer/src/useLayout.ts, viewer/src/projection.ts.

Lavoro: confronta i sei casi sintetici con grafi reali del corpus. Separa risposta del servizio, disposizione, disegno e selezione. Registra lo stato che la pagina mostra quando supera il limite.

Fuori perimetro: cambiare il limite o l'algoritmo; correggere in questa attività.

Fatto quando: il README riporta nodi, archi, tempi, configurazione e stato mostrato dalla pagina; un caso riuscito e uno oltre il limite sono riproducibili con il comando scritto accanto.

Chiudi con: numeri o comando pronto, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Il README riporta nodi, archi, tempi, configurazione e stato mostrato dalla pagina
- [x] Un caso riuscito e uno oltre il limite sono riproducibili con il comando scritto accanto

**Scheda originale del foglio Jira.** Titolo: Riprodurre il limite di disposizione dei grafi densi. Bloccata da: Nessuno. Sblocca: D13.2.

- Lavoro richiesto: Confrontare i sei casi sintetici oltre i cinque secondi con grafi reali. Separare risposta del servizio, disposizione, disegno e selezione.
- Criteri di accettazione: Il rapporto riporta nodi, archi, tempi, configurazione e stato mostrato dalla pagina. Sono riproducibili sia un caso riuscito sia uno oltre il limite.

### 57 · D13.2 · Recupero quando il grafo supera il limite

| Campo | Valore |
| --- | --- |
| Numero | 57 di 110 (prodotto minimo: 1–60) |
| Wave | W5 · Sicuro da consegnare |
| Area | 13 App e visualizzatore |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-app-viewer`, `w5`, `correzione`, `perimetro-mvp` |
| Viene dopo | D13.1 Limite di disposizione dei grafi densi: serve «grafi critici e misure iniziali» |
| Sblocca | D28.5, D29.3 (dopo il prodotto minimo) |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026 · [PR #163](https://github.com/acaprino/daodan/pull/163) e [#167](https://github.com/acaprino/daodan/pull/167). Oltre il limite la mappa e l’App offrono «Mostra una parte del grafo». [Misura sui cinque grafi critici](../../../benchmarks/codebase-explorer/README.md), nel browser 55 parti su 55 senza ricaricare. |
| Nel foglio Jira | Sì: livello 2, priorità Medium |

**Obiettivo.** Quando un grafo supera il limite la persona può proseguire senza ricaricare il progetto.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `viewer/src/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D13.2, wave W5. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Prima leggi viewer/node_modules/@acaprino/sigrid/AGENTS.md (dopo npm ci in CI, o nel repository acaprino/sigrid) e la sezione «Un solo aspetto per tutta la suite» di AGENTS.md: solo componenti di Sigrid, nessuna classe o stile propri. Ciò che manca si aggiunge a Sigrid, generico.

Obiettivo: quando un grafo supera il limite la persona può proseguire senza ricaricare il progetto.

Contesto: casi riproducibili di D13.1. Codice: viewer/src/ (projection.ts, useLayout.ts, layoutClient.ts, states.tsx, explorer.tsx), componente `GraphCanvas` di Sigrid (`@acaprino/sigrid/graph`). ADR del 12 dicembre sulla mappa costruita dal servizio e disegnata con GraphCanvas ed ELK.

Lavoro: mostra una vista ridotta navigabile, oppure permetti di restringere il grafo, mantenendo selezione, gruppi e prove degli archi. La logica sta in un modulo senza interfaccia con il suo test. Lo stato oltre il limite ha un'azione successiva visibile.

Fuori perimetro: un secondo motore di disposizione; alzare il limite per far passare i casi.

Fatto quando: sui casi critici di D13.1 si prosegue senza ricaricare; espandendo un gruppo le prove conservano i riferimenti originari; sigrid-check è pulito su src, app, start e pipeline; Verify è verde.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Sui casi critici di D13.1 si prosegue senza ricaricare
- [x] Espandendo un gruppo le prove conservano i riferimenti originari
- [x] Sigrid-check è pulito su src, app, start e pipeline
- [x] Verify è verde

**Scheda originale del foglio Jira.** Titolo: Offrire un recupero quando il grafo supera il limite. Bloccata da: D13.1. Sblocca: Nessuna.

- Lavoro richiesto: Mostrare una vista ridotta navigabile o consentire di restringere il grafo mantenendo selezione, gruppi e prove degli archi.
- Criteri di accettazione: Sui casi critici si può proseguire senza ricaricare il progetto. Espandendo un gruppo, le prove conservano i riferimenti originari.

### 58 · D28.3 · Semplificazione

**Esempio.** Il negozio Cedar ha già dimostrato due flussi, ma un suo servizio
non si avvia ancora. La prova dei flussi lascia aperta la verifica degli avvii.

**Giro 89.** La chiusura anticipata di W4 faceva apparire pronta D28.3.
Il registro di W5 esplicita ora anche i cancelli W2 e W3 richiesti dalla scheda.
Le attività già concluse conservano il loro esito.

| Campo | Valore |
| --- | --- |
| Numero | 58 di 110 (prodotto minimo: 1–60) |
| Wave | W5 · Sicuro da consegnare |
| Area | 28 Prodotto minimo |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-mvp`, `w5`, `correzione`, `perimetro-mvp`, `decisione-tua`, `nuova`, `deep-review` |
| Viene dopo | Cancello W2; D07.9 (DR-D29, decisa il 24 dicembre: il cancello di W3 non si aspetta); DR-D17 osv-scanner offline (decisa su tua delega); DR-D22 `docker_build.pinned` (decisa su tua delega) |
| Sblocca | D28.5 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. Aspetta le tue decisioni DR-D17, DR-D22. |
| Esito | Fatta il 24 dicembre 2026. [Inventario rifatto su `develop` dopo la PR #221](../../../benchmarks/minimum-product/findings.md#d283--refreshed-simplification-inventory-at-bd184b6bb-24-december-2026): 9 commit atomici (`327f166ea`..`0eb2d1492`) rimuovono `sandbox_factory.py`, il pacchetto di compatibilità `daodan/core/boxes/` e gli alias `DAODAN_BOX*`, il mirror sull'host e gli installer `npm_*` di `indexers/runtime.py` (nessun `npm` gira più sull'host), il ramo morto di installazione wheel sull'host in `engine_tools.python_environment`, `secrets.find_env_shell`, `entries.residual`, `analyzer_strategy.ContainerPolicy` e i parametri morti `declarations`, `exists` e `step.get("root")` (`-608 / +150` = `-458` righe nette in `daodan/`, `-1.060 / +331` = `-729` righe nette totali). Rimozioni rimandate elencate con la decisione che le blocca (`DR-D16`, `DR-D17`, `DR-D18`, `DR-D28`, `DR-D13`). |
| Nel foglio Jira | No: attività nuova, nata dai rilievi della deep review |

**Obiettivo.** Togliere il codice che la deep review ha indicato come certamente inutile, senza cambiare alcun comportamento.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `benchmarks/`
- `docs/architecture/README.md`

**Revisione del 24 dicembre.** Tre cose sono cambiate dal 13 dicembre. Con DR-D29, decisa il 24 dicembre, l’attività parte dopo D07.9 e prima della corsa di candidatura, senza aspettare il cancello di W3, così la candidata si misura una volta sola sul codice che esce. L’elenco delle circa 1.525 righe è del 13 dicembre: da allora `daodan/` è cambiato in 537 file, 305 dei quali dopo la 0.0.7 del 21 dicembre, e l’inventario va rifatto prima della prima rimozione. `module_commands` e `module_graph` restano dove sono: la pipeline li usa. La PR 221 è in `develop` dal 24 dicembre e ha riscritto i file di rete e del container: l’inventario rifatto li rilegge da lì. I test dei rilievi che non chiedono Kiri girano nella sessione cloud o in Verify prima della prima rimozione e dopo l’ultima; Modal serve solo per i test in Kiri, su tua richiesta. La corsa a pagamento resta «No».

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D28.3, wave W5. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Nessuna corsa Modal: prepara il comando e fermati. Parti solo dopo la chiusura del cancello W2 e di D07.9; il cancello di W3 non si aspetta (DR-D29).

Obiettivo: togliere il codice che la deep review ha indicato come certamente inutile, senza cambiare alcun comportamento.

Contesto: intervento I10 e rilievo F14 della deep review del 13 dicembre (il rapporto è in docs/plans/prodotto-minimo/fonti/rapporto-deep-review-daodan.md; se non lo hai, chiedilo al proprietario). Certe: circa 1.525 righe tra codice morto, codice usato solo dai test, `sandbox_factory`, `module_commands` e `module_graph` da spostare in benchmarks/, alias. Poi: `ecosystems.py` come unica tabella, una sola lista degli ingressi, le `starts` come righe d'ingresso. Inventario aggiornato in benchmarks/minimum-product/findings.md (D28.2). Le rimozioni condizionate dipendono da DR-D16, DR-D17, DR-D18 e DR-D22: senza la risposta, quella parte resta fuori.

Lavoro: una rimozione per commit. Prima di cancellare, cerca ogni chiamante con grep e verifica che il test di comportamento del percorso esista. Per ogni sostituzione scrivi un test di equivalenza. Aggiorna gli elenchi di docs/architecture/README.md («Graph algorithms», «Syntax tree walks») se una variante sparisce.

Fuori perimetro: riscritture di architettura (R1-15); rimozioni condizionate senza la decisione; nuove astrazioni.

Fatto quando: le righe certe sono rimosse o spostate con il conteggio nel messaggio finale; nessun test prima verde è rosso; Verify è verde; le rimozioni rimandate sono elencate con la decisione che le blocca.

Chiudi con: righe tolte per voce, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Le righe certe sono rimosse o spostate con il conteggio nel messaggio finale
- [x] Nessun test prima verde è rosso
- [x] Verify è verde
- [x] Le rimozioni rimandate sono elencate con la decisione che le blocca

### 59 · D28.4 · Governo e orchestrazione

| Campo | Valore |
| --- | --- |
| Numero | 59 di 110 (prodotto minimo: 1–60) |
| Wave | W5 · Sicuro da consegnare |
| Area | 28 Prodotto minimo |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Etichette | `daodan-mvp`, `w5`, `correzione`, `perimetro-mvp`, `decisione-tua`, `nuova`, `deep-review` |
| Viene dopo | D10.3 Kiri: memoria e ciclo di vita; DR-D12 fork dell'analyzer (già presa); DR-D22 `docker_build.pinned` (decisa su tua delega) |
| Sblocca | D28.5 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. Aspetta le tue decisioni DR-D22. |
| Esito | Fatta il 22 dicembre 2026. Le immagini degli stage passano per il motore come quelle dei servizi. Via la duplicazione HTTP e la gestione dei token nell’host. Kiri ha risolto e ispezionato due tag reali. Resta documentato il limite del proxy sui pull del motore. Scelta del comando, conferma e autorizzazione di rete distinte. Verificati anche l’isolamento e il limite di attesa di D10.3. [Prove](../../../docs/adr/2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md) |
| Nel foglio Jira | No: attività nuova, nata dai rilievi della deep review |

**Obiettivo.** Chiudere i rilievi di governo e di orchestrazione che restano dopo W3 e W4.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `tests/test_findings_pipeline.py`
- `docs/upstream-gaps.md`
- `docs/adr/`
- `daodan/core/egress.py`
- `daodan/core/pipeline/`

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D28.4, wave W5. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale: push sul ramo e leggi Verify. Nessuna corsa Modal: prepara il comando e fermati.

Obiettivo: chiudere i rilievi di governo e di orchestrazione che restano dopo W3 e W4.

Contesto: intervento I12, rilievi F17 e F16 della deep review (F15 è chiuso da D10.3). Fatti segnalati: il fork di Stack Analyzer ha 1.015 file modificati da v1.27.6, tre righe nel registro e nessuna PR a monte; due ADR danno due nozioni di approvazione (5 e 13 dicembre); `docker_build.pinned` contatta il registry dall'host ed è un doppione di `container.pin`; il passo 9 non gira se `link_calls` solleva; `egress.begin/end` agiscono per progetto senza un id di analisi; un pass in attesa di una risposta di rete attende senza limite. Test: tests/test_findings_pipeline.py (F16). File: docs/upstream-gaps.md, docs/adr/, daodan/core/egress.py, daodan/core/pipeline/. Decisioni DR-D12 (fork) e DR-D22 (pinned): se mancano, fermati e chiedile.

Lavoro: applica DR-D12 e aggiorna il registro in docs/upstream-gaps.md. Riscrivi l'ADR superato e dichiara quale vale. Applica DR-D22. Dai alla sessione di egress un id di analisi. Metti un timeout alle attese dei pass staccati, con la causa mostrata alla persona. Rendi il passo 9 indipendente dall'esito dei passi 6-8.

Fuori perimetro: regole di link confermate dal modello (DR-D11, dopo il prodotto minimo); memoria e ciclo di vita di Kiri (D10.3).

Fatto quando: i test di F16 passano senza xfail; un test di concorrenza mostra due analisi dello stesso progetto con sessioni di egress distinte; gli ADR non si contraddicono; il registro è aggiornato con la data.

Chiudi con: modifiche, corse ed esiti, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] I test di F16 passano senza xfail
- [x] Un test di concorrenza mostra due analisi dello stesso progetto con sessioni di egress distinte
- [x] Gli ADR non si contraddicono
- [x] Il registro è aggiornato con la data

### 59a · D28.6 · Misurare la candidata al rilascio

| Campo | Valore |
| --- | --- |
| Numero | 59a. Nata dalla revisione del 24 dicembre e accettata lo stesso giorno con DR-D25: è nel prodotto minimo |
| Wave | W5 · Sicuro da consegnare |
| Area | 28 Prodotto minimo |
| Funzione | Misura: produce numeri e non cambia il prodotto |
| Etichette | `daodan-mvp`, `w5`, `misura`, `perimetro-mvp`, `modal` |
| Viene dopo | D07.9; D28.3; DR-D25 e DR-D28 (decise il 24 dicembre) |
| Sblocca | D28.5; il giudizio dei cancelli di W2, W3 e W4 sul commit della candidata |
| Corsa a pagamento | Sì: una corsa su Modal, che parte solo su tua richiesta. Girano su Modal solo i lanci che chiedono Kiri |
| Stato | Fatta il 24 dicembre 2026 (accettata lo stesso giorno con DR-D25 e DR-D28) |
| Esito | Fatta il 24 dicembre 2026 sul commit candidato `fa44b825fc433c6ef55349ce79f1f63f29440716` (Verify `51672056225` verde, 17 corse Modal, `20.344,93 s` di VM Kiri e `325,99 min` interni in Kiri, zero chiamate LLM): compilata l'[intera scheda](../../../benchmarks/minimum-product/README.md#d286--single-candidate-measurement-at-fa44b825f-24-december-2026) (`827/827` lacune strutturate spiegate), rigiudicati W2, W3 e W4 al giro 119 e aperti i rilievi `R-0017`–`R-0023` per il lotto correttivo `DR-D28` prima di D28.5 |
| Origine | Rilievo R-0003 del registro, nato dalla [revisione del 24 dicembre](#la-strada-che-resta-fino-alla-release). Una scheda nata da un rilievo non ha un prompt |

**Obiettivo.** Misurare una volta sola, su un commit fermo di `develop`, tutto ciò che la scheda del prodotto minimo dichiara, così che ogni riga abbia numeratore, denominatore, commit e corsa della stessa candidata.

**Perché serve.** Ogni cancello chiuso vale per il commit su cui è stato giudicato, e da allora `develop` è cambiato: il 24 dicembre due modifiche fatte per altro hanno tolto due suite al pilota, e la misura dei moduli non è stata ripetuta dopo il 22 dicembre. La scheda di D28.1 chiede le cinque promesse sulla stessa candidata.

**Esempio.** La riga «moduli» della scheda dice 311 unità su 321, misurate il 22 dicembre su `a6e1af6b8`. La release esce da un commit più recente. Senza questa corsa la scheda mette insieme numeri di commit diversi; con questa corsa ogni riga porta lo stesso commit.

**Condizioni prima della richiesta.**

- Verify è verde sul commit della candidata. Il 24 dicembre due pre-release (`dev-f409bfe` e `dev-9e0dd35`) sono nate da commit senza un Verify verde.
- I comandi `modal run` di ogni lancio sono scritti qui sotto, uno per riga, con il costo atteso:
  - Pilota dei cinque progetti (`base-1`, ~2.747 s di VM e ~43 min di Kiri): `uv run --with 'modal[api-proxy-support]' python benchmarks/module-runtime/pilot.py --groups base-1 --out <cartella-candidata>/pilot`
  - Visita desktop separata del pilota con esplorazione (fuori dai totali `base-1`, ~240 s di VM): `KIRI_VERIFY=1 KIRI_EXPLORE=1 KIRI_AUTO_APPROVE=1 KIRI_PLANNER=0 KIRI_CORPUS_LLM=0 uv run --with 'modal[api-proxy-support]' modal run benchmarks/module-runtime/modal_corpus.py --only alacritty,normcap --parallel 2 --out <cartella-candidata>/pilot-desktop.json`
  - Prove di isolamento sull'host e sul gateway trasparente (`D10.1`/`D10.2`, ~420 s totali): `modal run tests/modal_pytest.py --args "tests/test_codebase_map_host_programs.py tests/test_codebase_map_host_tools.py tests/test_codebase_map_egress.py tests/test_egress_proxy.py tests/test_codebase_map_kiri_linux.py tests/test_codebase_map_python_newer.py tests/test_codebase_map_dynamic.py::test_without_a_container_engine_the_step_states_the_gap_and_the_pipeline_goes_on tests/test_codebase_map_premap_react_router.py::test_no_engine_carries_the_reason_and_nothing_of_the_project_runs_on_this_machine tests/test_xray_snapshot.py tests/test_senior_review_guard.py tests/test_codebase_map_docker_build.py tests/test_codebase_map_app.py::test_a_checkout_runs_nothing_the_user_s_configuration_or_the_repository_names tests/test_codebase_map_app.py::test_the_mcp_command_imports_nothing_from_the_folder_it_is_started_in tests/test_ui_pipeline_and_runner.py::test_ui_runtime_downloads_verified_binary_and_gguf_and_runs_managed_server tests/test_ui_pipeline_and_runner.py::test_ui_runtime_pins_official_llama_assets_and_never_runs_project_trap -q --tb=short -rs"` e `modal run tests/modal_engine_pytest.py --smoke CONTAINER --args "tests/test_codebase_map_container.py -k RealEngineSmokeTest -q --tb=short -rs"`
  - Test dei rilievi in Kiri (`W3`, ~946 s di VM): `modal run tests/modal_engine_pytest.py --smoke MODULE_RUNTIME --args "tests/test_findings_ci.py tests/test_findings_execution.py tests/test_findings_requirements.py tests/test_findings_selection.py tests/test_w3_controls.py -k real_kiri -q --tb=short -rs"` e `modal run tests/modal_engine_pytest.py --smoke CI_PACKAGES --args "tests/test_ci_prerequisites.py -k 'test_actions_evaluates_ or normcap or healthchecks' -q --tb=short -rs"` e `modal run tests/modal_engine_pytest.py --smoke DOTENV --args "tests/test_kiri_dotenv.py -q --tb=short -rs"`
  - Test dei rilievi senza Kiri (`W2`–`W5`, ~9 s di pytest, misurati con `--durations=0`): `modal run tests/modal_pytest.py --args "tests/test_findings_perimeter.py tests/test_findings_premap.py tests/test_findings_ci.py tests/test_findings_ci_conditions.py tests/test_findings_system_packages.py tests/test_findings_environment.py tests/test_findings_outcomes.py tests/test_findings_reuse.py tests/test_findings_selection.py tests/test_findings_pipeline.py -k 'not real_kiri' -q --durations=0"`
  - Due flussi web guidati con controlli negativi (`W4`, ~265 s di VM): `modal run tests/modal_engine_pytest.py --command "env W4_FLOW=linkding python -B -m pytest --noconftest -p no:cacheprovider -s -q benchmarks/minimum-product/test_flow_probe.py -k linkding"` e `modal run tests/modal_engine_pytest.py --command "env W4_FLOW=robot-shop python -B -m pytest --noconftest -p no:cacheprovider -s -q benchmarks/minimum-product/test_flow_probe.py -k robot-shop"`
  - Chiamate osservate e dopo la modifica (`W1`/`W2`/`W4`, ~1.800 s di VM): `uv run --no-project --no-build --with 'modal[api-proxy-support]' modal run benchmarks/minimum-product/modal_gate.py --observed --out <cartella-candidata>/gate` e `uv run --no-project --no-build --with 'modal[api-proxy-support]' modal run benchmarks/minimum-product/modal_gate.py --edited --out <cartella-candidata>/gate`
  - 45 mappe dei moduli (`W2`, ~14.490 s di VM, esclusi i tentativi ripetuti su Atuin e GeoLibre): `modal run benchmarks/module-discovery/modal_discovery.py --out <cartella-candidata>/modules --repeat 1 --parallel 4`
- Il profilo della corsa è quello scritto in [D07.9](../../../benchmarks/minimum-product/pilot.md#candidate-run-profile-criterion-5-for-d286).

**Che cosa gira dove.**

- Su Modal, su tua richiesta, solo ciò che chiede Kiri: il pilota dei cinque progetti, i test in Kiri, le prove di isolamento di D10.1 e D10.2, i due flussi guidati con i controlli negativi, le chiamate osservate e le 45 mappe dei moduli. Ordine di costo noto: pilota 2.747 secondi di VM e 43 minuti di Kiri, test in Kiri 946 secondi, 45 mappe circa 14.490 secondi.
- Nella sessione cloud o in Verify, senza costo, i test dei rilievi che non chiedono Kiri: i 31 nomi di W3 girano in 8,98 secondi.
- Atuin e GeoLibre non si ripetono: due tentativi sono finiti al limite di 3.480 secondi.

**Regola di arresto.** Una corsa completa. Un caso perso si rifà da solo con `--only`, al massimo due volte. Una seconda corsa completa parte solo se il commit della candidata cambia in avvio, preparazione, rete o moduli.

**Fuori perimetro.** Correggere ciò che la corsa trova (torna nell’attività che lo possiede); riaprire D28.2; l’esplorazione completa di DR-D19.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Ogni riga della scheda ha numeratore, denominatore, commit e corsa ([scheda D28.6 a `fa44b825f`](../../../benchmarks/minimum-product/README.md#d286--single-candidate-measurement-at-fa44b825f-24-december-2026))
- [x] I cancelli di W2, W3 e W4 sono giudicati sul commit della candidata (`giro: 119` in [`registro.json`](ciclo/registro.json), con i rilievi `R-0017`–`R-0023` aperti per le correzioni `DR-D28` prima di `D28.5`)
- [x] Il tempo dei test dei rilievi senza Kiri è scritto, per decidere se entrano in Verify (`24,72 s` per i 273 test dei 10 file W2–W5 in [`ap-0hdZCQNDFnpf8Dte1FL4Rt`](https://modal.com/apps/alfio-caprino/main/ap-0hdZCQNDFnpf8Dte1FL4Rt))
- [x] Il costo è scritto in secondi di VM e minuti di Kiri (`20.344,93 s` di VM Kiri e `19.559,44 s` = `325,99 min` interni in Kiri su 12 lanci, di cui `85,32 min` nel pilota `base-1` + retry `lldap`; `21.051,62 s` totali inclusi i 5 container regolari)
- [x] Ogni rilievo della deep review del 24 dicembre ha elenco, test e stato, senza riaprire D28.2 ([`findings.md`](../../../benchmarks/minimum-product/findings.md#d286--candidate-execution-of-d282-and-24-december-review-tests-at-fa44b825f): `79/89` marcatori `D28.2` in perimetro verdi + `3` `F10` `xfail` W7, `111/115` test aggiunti il 24 dicembre verdi)

### 60 · D28.5 · Release del prodotto minimo

| Campo | Valore |
| --- | --- |
| Numero | 60 di 110 (prodotto minimo: 1–60) |
| Wave | W5 · Sicuro da consegnare |
| Area | 28 Prodotto minimo |
| Funzione | Rilascio: porta una versione fino alla pubblicazione |
| Etichette | `daodan-mvp`, `w5`, `rilascio`, `perimetro-mvp`, `nuova` |
| Viene dopo | Tutte le attività W0–W5 |
| Sblocca | Wave successive |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 26 dicembre 2026 · [v0.1.0](https://github.com/acaprino/daodan/releases/tag/v0.1.0) pubblicata il 25 dicembre su `main` (`a66b122b1`) con [corsa di release `51794072977`](https://github.com/acaprino/daodan/actions/runs/51794072977) verde (wheel `daodan-0.1.0-py3-none-any.whl` e zip `Daodan-0.1.0-windows-x64.zip`, incluso `window-recovery.mjs`), [scheda completa](../../../benchmarks/minimum-product/README.md#d285--release-010-scorecard-25-december-2026) e avvio di `Daodan.exe` dallo zip pubblicato verificato su Windows il 26 dicembre. |
| Nel foglio Jira | No: attività nuova, nata dai rilievi della deep review |

**Obiettivo.** Preparare la release che dichiara il prodotto minimo, con la scheda a prova.

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`
- `CLAUDE.md`
- `.github/scripts/release.mjs`
- `.github/release.json`
- `CHANGELOG.md`
- `docs/technology-support.md`
- `docs/roadmap.md`
- `tests/`

**Revisione del 24 dicembre.** La release viene dopo D28.6 (tutte le decisioni da DR-D24 a DR-D30 sono decise il 24 dicembre). La scheda si compila dai numeri di D28.6, con numero assoluto e limite per ogni promessa ([testo deciso con DR-D26](#come-la-release-dichiara-le-promesse)). Il prompt qui sotto dice di avviare la pre-release: per le regole del ciclo l’attività prepara il comando `gh workflow run release.yml --ref develop` e si ferma, perché la pre-release la avvii tu. I `checks` di `.github/release.json` installano la wheel in un ambiente pulito e aprono una mappa salvata (`tests/test_daodan_desktop.py`); la riapertura nella finestra si prova nel flusso di release Windows con il driver automatico (DR-D30). Dei tre `xfail` rimasti uno è di F10 e due sono attribuiti a F10 (C05.2): vanno assegnati a W7 con il nome di chi li possiede. La sezione 0.0.7 di `CHANGELOG.md` torna al testo pubblicato prima di aggiungere la sezione nuova. Criteri aggiunti con DR-D26 e DR-D30:

- La scheda porta per ogni promessa numero assoluto, denominatore, limite e commit della candidata
- Il flusso di release Windows esegue il driver automatico di riapertura nella finestra
- Dopo il merge: il tag, le note, i due file scaricati con il loro digest e lo zip stabile avviato una volta

**Prompt** (da incollare in una sessione nuova, una attività per sessione):

```text
Daodan (acaprino/daodan), attività D28.5, wave W5. AGENTS.md e CLAUDE.md prevalgono su questo testo. Niente build o test in locale. Non creare tag o release a mano, non toccare main, non unire la pull request: lo fa il proprietario. La versione cambia solo con node .github/scripts/release.mjs bump su develop.

Obiettivo: preparare la release che dichiara il prodotto minimo, con la scheda a prova.

Contesto: scheda benchmarks/minimum-product/ (D28.1) con le soglie fissate a fine W1; inventario benchmarks/minimum-product/findings.md (D28.2); flusso di release della sezione «Git e rilasci» di AGENTS.md; .github/release.json; CHANGELOG.md; docs/technology-support.md; docs/roadmap.md.

Lavoro: compila la scheda con l'esito di ogni promessa e il link alla prova (test, benchmark, corsa). Se una riga è rossa fermati e riportala: non si rilascia. Se tutto è verde: conta i test ancora xfail in tests/test_findings_*.py e spiega ogni residuo; esegui il bump (minor); scrivi la sezione di CHANGELOG.md su cosa cambia per chi usa Daodan; aggiorna docs/technology-support.md e docs/roadmap.md ai numeri misurati; avvia la pre-release su develop con gh workflow run release.yml --ref develop e leggi l'esito; prepara il testo della pull request develop verso main.

Fuori perimetro: correggere difetti scoperti qui (tornano nell'attività che li possiede); aprire o unire la pull request verso main senza il proprietario.

Fatto quando: la scheda è tutta verde con una prova per riga; la pre-release dev-<commit> contiene wheel e zip della stessa versione; il testo della pull request è pronto; il controllo «version and changelog» passerebbe.

Chiudi con: scheda, link alla corsa, ciò che non hai verificato, stato (completo, incompleto, bloccato).
```

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] La scheda è tutta verde con una prova per riga
- [x] La pre-release dev-<commit> contiene wheel e zip della stessa versione
- [x] Il testo della pull request è pronto
- [x] Il controllo «version and changelog» passerebbe
- [x] La scheda porta per ogni promessa numero assoluto, denominatore, limite e commit della candidata (DR-D26)
- [x] Il flusso di release Windows esegue il driver automatico di riapertura nella finestra (DR-D30) e lo zip stabile pubblicato è stato avviato una volta

## 12. Roadmap dopo il prodotto minimo

Dopo il prodotto minimo ci sono 51 attività in sei wave, di cui una parcheggiata (D29.4). 27 vengono dal foglio Jira, 23 le ho aggiunte il 20 dicembre, per le voci che hai chiesto di avere in roadmap, e una, D20.4, nasce dalla revisione del 24 dicembre. Hanno ordine, dipendenze e cancello. I prompt si scrivono quando la wave si apre, con i numeri misurati in W1–W5: scriverli oggi vorrebbe dire inventare il contesto.

### Le tue richieste del 20 dicembre e dove stanno

| Richiesta | Già nel piano | Aggiunte ora | Wave |
| --- | --- | --- | --- |
| Scanner di sicurezza e vulnerabilità CVE | D09.1 (W1), D09.2 (W5), D09.3 | D09.4, D09.5; D17.4 per i ruoli di sicurezza della review | W8, W6 |
| Analisi di sicurezza con ZAP | D25.1, D25.2, D25.3 | D25.4 | W8 |
| Analisi white-hat, con Decepticon da valutare (dal 24 dicembre anche ARTEX) | Nessuna | D30.1, D30.2, D30.3 | W8 |
| Finire gli esploratori UI | D11.1–D11.3, D12.1–D12.2 (prodotto minimo), D22.1–D22.3, D27.1–D27.2 | D12.3, D22.4, D27.3 | W3, W4, W7, W9 |
| Mappa del flusso applicativo in un editor o visualizzatore | Nessuna | D29.1, D29.2, D29.3 (D29.4 parcheggiata) | W10 |
| Metagrafo unico, a più prospettive e più livelli di dettaglio, dove tecnico e funzionale si incrociano | Nessuna attività. Nel prodotto ci sono già cinque nature, apertura sul posto e filtro per natura | D31.1, D31.2, D31.3, D31.4 | W10 |
| Valutazione e intake delle repo per esplorazione UI, device testing e computer use | Nessuna: l'intake è scritto nel repository, in `docs/plans/esplorazione-ui-guidata-dall-ai/intake.md` | D12.4, D12.5, D22.5, D27.4 | W9 |
| Creazione della documentazione finale | D26.1, D26.2 | D26.5 | W11 |
| Spiegazione di ogni errore trovato dal revisore | D26.3, D26.4 | Nessuna | W11 |

Le 23 attività nuove hanno un lavoro e un criterio di completamento scritti da me a partire dai documenti del repository che cito in ogni scheda. Sono proposte: confermale o cambiale prima che la wave si apra.

**Ordine delle wave.** W8, W9, W10 e W11 dipendono quasi solo dal prodotto minimo. Fanno eccezione D22.4 e D22.5, che aspettano D22.3 e D22.2 di W7, D31.2, che aspetta D20.4 di W7, e D30.3, che aspetta D17.3 di W6. L'ordine fra le quattro è una mia proposta: puoi scambiarle.

**Revisione del 24 dicembre.** Le dipendenze restano sulle attività, e nel registro ogni wave da W6 a W11 viene dopo W5. W6 e W7 non dipendono l’una dall’altra: nessuna attività di W7 aspetta W6. Sei delle dieci attività di W7 sono chiuse, e D22.4, D22.5 e D31.2 la aspettano; W6 la aspetta solo D30.3. In tutte e due il lavoro senza costo può procedere, e le corse a pagamento partono solo su tua richiesta. W11 non dipende né da W9 né da W10: puoi scegliere l’ordine W8, W9, W11, W10. Due fatti misurati spostano due dipendenze. Il 22 dicembre l’analisi ordinaria non ha avviato né Robot Shop né Linkding: D29.2 usa quindi un avvio guidato e lo dichiara. D20.3 è chiusa su riferimenti poi rivisti: D31.2 aspetta la misura rifatta di D20.4. Le due scelte sono tue, del 25 dicembre. Ogni wave qui sotto ha il suo paragrafo di revisione, con i fatti cambiati, il cancello che propongo e le scelte tue prima che parta. I cancelli proposti restano proposte: nel registro quelli da W6 a W11 non sono ancora scritti. Il blocco di W10 viene da una review separata dello stesso giorno.

**Quattro scelte tue che queste wave aprono.** La prima è decisa.

1. Mappa del flusso (D29.1): una tela dentro l'App di Daodan, fatta con i componenti di Sigrid, oppure un file per un editor esterno. E se la tela è solo da guardare o anche da modificare. Il 24 dicembre hai chiesto una lente dello stesso grafo, per capire il flusso e non per progettarlo, e la [roadmap](../../roadmap.md) tiene la vista nell'App con i componenti di Sigrid. Il 25 dicembre hai scelto: la mappa si guarda soltanto. L'alternativa del file per un editor esterno si chiude con questa scelta ([la mia lettura](#w10--metagrafo-e-mappa-del-flusso)).
2. Analisi white-hat (D30.1): quale strumento provare per primo. Propongo Decepticon: nella 2.2.2 nessuno dei servizi che avvia di norma usa il socket di Docker. ARTEX, di norma, crea i suoi container da quel socket. In Daodan il codice del progetto gira solo in Kiri. D30.1 deve dire, per ciascuno dei due, se può starci.
3. Prima piattaforma nativa (D27.1): Android o Windows.
4. Metagrafo (D31.1): quali livelli di dettaglio e quali incroci fra tecnico e funzionale servono per primi.

### W6 · Senior Review misurata

Senior Review esce nel prodotto minimo così com'è oggi, dichiarata come non misurata. W6 dà il primo numero di richiamo e misura anche i ruoli di sicurezza della review.

**Cancello di uscita.** Su due casi con difetti noti il richiamo è misurato con e senza mappa, con costo e copertura. Il risparmio di token del contesto è misurato a parità di qualità. Ogni ruolo e ogni lente di sicurezza ha un valore misurato, oppure esce dal catalogo.

I [due casi di D17.1](../../../benchmarks/review-recall/README.md) hanno chiavi nuove. Le prove su `typer` verificano il metodo. Le misure della PR #136 riguardano un’edizione precedente di `ethel-app-core` e restano separate.

**Revisione del 24 dicembre.** Nessuna misura di W6 è partita. D17.1 aspetta la tua risposta sulla prova indipendente, D17.2 e D17.3 aspettano D17.1, D15.3 aspetta W5. Tre fatti cambiano la wave.

1. **Tre attività chiedono corse a pagamento** e la scheda diceva «No»: D17.2, D17.3 e D15.3. Quattro configurazioni per tre corse per due casi sono 24 corse, ciascuna con una VM Modal e i token del modello. Sull’edizione precedente di `ethel-app-core` una corsa valeva fra 18,92 e 20,34 dollari a prezzo di listino: l’ordine di grandezza è fra 450 e 490 dollari, prima di contare Rental Desk al rigore `deep`.
2. **Il lanciatore non è pronto.** Due difetti di `flow-groups` sono aperti e la prova 19 si è fermata nel lanciatore. Si chiudono con un test prima di pagare una corsa.
3. **D17.4 non dipende da D17.2.** Misura ruoli e lenti su difetti di sicurezza, non sui due casi di D17.1: può partire per prima.

**Cancello che propongo**, in tre parti.

1. Review con e senza mappa. Sui due casi di D17.1, con tre difetti confermati ciascuno, ogni configurazione misurata ha tre corse valide. Il richiamo è riportato come minimo, mediana e massimo, con precisione, costo e copertura. A ogni passo si applica la [regola di decisione](../../../benchmarks/review-recall/README.md#decision-rule) scritta prima delle misure. Un passo che non la supera torna su richiesta e resta una lacuna con la causa: la parte è passata anche così, e il brief lo dice.
2. Ogni ruolo e ogni lente di sicurezza ha un valore misurato su difetti veri e su esche. L’uscita dal catalogo è una proposta che decidi tu.
3. Il risparmio di token di D15.3 è misurato con la [regola di `map-tasks`](../../../benchmarks/map-tasks/README.md#decision-rule) su un progetto, e dichiarato come valido per quel progetto.

**Scelte tue prima che la wave parta.** La prova indipendente di D17.1: eseguire tu i test privati di regressione, oppure accettare l’ispezione come limite della misura. Gli elenchi dei revisori: fissi a `955da3278`, come chiede il README, oppure ricalcolati dopo i cambi del catalogo del 21 e 22 dicembre. La chiave API e il tetto di spesa di ogni corsa, prima della prima. Per un caso con i difetti scritti nel suo tracker, la rete delle sessioni va ridotta all’API del modello, come dice il README nei limiti.

| N. | Attività | Etichetta | Funzione | Viene dopo | Sblocca |
| --- | --- | --- | --- | --- | --- |
| 61 | D17.1 Due casi di review con difetti noti | `daodan-senior-review` | misura | Nessuna | D17.2 |
| 62 | D17.2 Assegnazioni, copertura e costo della review | `daodan-senior-review` | misura | D17.1 | D17.3 |
| 63 | D17.3 Difetti rilevati con e senza mappa | `daodan-senior-review` | misura | D17.2 | D30.3 |
| 64 | D17.4 Ruoli e lenti di sicurezza della review misurati (nuova) | `daodan-senior-review` | misura | Nessuna | Nessuna |
| 65 | D15.3 Risparmio di token a parità di qualità | `daodan-mcp-contesto` | misura | D15.2 | Nessuna |

#### 61 · D17.1 · Costruire due casi di review con difetti noti

| Campo | Valore |
| --- | --- |
| Numero | 61 di 110 (dopo il prodotto minimo) |
| Wave | W6 · Senior Review misurata |
| Area | 17 Senior Review |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-senior-review`, `w6`, `misura`, `dopo-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D17.2 |
| Corsa a pagamento | No |
| Stato | 24 dicembre 2026 · Aspetta la tua risposta. I due casi sono fissati, con tre difetti confermati e tre controlli ciascuno ([README](../../../benchmarks/review-recall/README.md)), e la [PR #138](https://github.com/acaprino/daodan/pull/138) è unita in `develop` con `86f28abe0`. Resta il criterio della prova indipendente. I difetti sono confermati per ispezione del sorgente. I test privati di regressione non sono girati, e le chiavi stanno fuori dal repository: li puoi eseguire solo tu. Scegli: eseguirli sui due casi, oppure accettare l’ispezione e scriverla come limite della misura. |
| Nel foglio Jira | Sì: livello 1, priorità High |

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] I difetti hanno posizione, comportamento atteso, rilevanza e prova indipendente
- [x] Typer senza difetti annotati resta una prova del processo

`ethel-app-core-d17` e `rental-desk-py-d17` hanno ciascuno tre difetti confermati per ispezione e tre controlli corretti. Le [impronte degli archivi](../../../benchmarks/review-recall/d17-1.sha256) identificano gli ingressi e il materiale privato del giudice. I test privati di regressione non sono stati eseguiti.

**Scheda originale del foglio Jira.** Titolo: Costruire due casi di review con difetti noti. Bloccata da: Nessuno. Sblocca: D17.2.

- Lavoro richiesto: Scegliere due progetti diversi con difetti documentati e casi corretti di controllo. Tenere le risposte attese fuori dal contesto dei revisori.
- Criteri di accettazione: I difetti hanno posizione, comportamento atteso, rilevanza e prova indipendente. Typer senza difetti annotati resta una prova del processo.

#### 62 · D17.2 · Verificare assegnazioni, copertura e costo della review

| Campo | Valore |
| --- | --- |
| Numero | 62 di 110 (dopo il prodotto minimo) |
| Wave | W6 · Senior Review misurata |
| Area | 17 Senior Review |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-senior-review`, `w6`, `misura`, `dopo-mvp` |
| Viene dopo | D17.1 Due casi di review con difetti noti: serve «casi e controlli annotati» |
| Sblocca | D17.3 |
| Corsa a pagamento | Su richiesta: ogni corsa usa una VM Modal e i token del modello |
| Stato | 20 dicembre 2026 · Da fare dopo la chiusura di D17.1. Produrre i rapporti dei due nuovi casi mantenendo le chiavi del giudice separate dai revisori. Restano da risolvere i due problemi di `flow-groups` della PR #136, l’elenco `light` su un solo incarico e l’interpretazione di `--no-map-tools` come mappa negata. |
| Nel foglio Jira | Sì: livello 2, priorità High |

**Revisione del 24 dicembre.** Da fare dopo D17.1. Prima di ogni corsa: chiudere con un test ciascuno i due difetti aperti di `flow-groups` (l’elenco `light` su un solo incarico e `--no-map-tools` letto come mappa negata) e provare che il lanciatore supera il punto dove la prova 19 si è fermata (`invalid pre-map starts command`). Gli elenchi dei revisori sono calcolati a Daodan `955da3278` e il catalogo è cambiato il 21 e 22 dicembre: decidi tu se tenerli fissi, come chiede il README, o ricalcolarli, con nuovi ingressi privati e nuove impronte.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] I rapporti distinguono lavori incompleti, limiti di costo, prove mancanti e rilievi effettivamente verificati
- [ ] Ogni incarico ha un solo esito valido
- [ ] Per entrambi i casi di D17.1 sono indicati i riferimenti ai rapporti verificati con assegnazioni effettive, copertura e costi

**Scheda originale del foglio Jira.** Titolo: Verificare assegnazioni, copertura e costo della review. Bloccata da: D17.1. Sblocca: D17.3.

- Lavoro richiesto: Riprodurre i casi con gruppi per flusso e verificare specialisti necessari, letture ai due estremi dei collegamenti e consegne dei revisori.
- Criteri di accettazione: I rapporti distinguono lavori incompleti, limiti di costo, prove mancanti e rilievi effettivamente verificati. Ogni incarico ha un solo esito valido.

#### 63 · D17.3 · Misurare difetti rilevati con e senza mappa

| Campo | Valore |
| --- | --- |
| Numero | 63 di 110 (dopo il prodotto minimo) |
| Wave | W6 · Senior Review misurata |
| Area | 17 Senior Review |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Risponde alla tua richiesta | scanner di sicurezza |
| Etichette | `daodan-senior-review`, `w6`, `misura`, `dopo-mvp` |
| Viene dopo | D17.2 Assegnazioni, copertura e costo della review: serve «rapporti con assegnazioni e costi attendibili» |
| Sblocca | D30.3 |
| Corsa a pagamento | Su richiesta: 24 corse, ciascuna con una VM Modal e i token del modello |
| Stato | 20 dicembre 2026 · Da fare. Attende i rapporti verificati di D17.2 per `ethel-app-core-d17` e `rental-desk-py-d17`. |
| Nel foglio Jira | Sì: livello 3, priorità High |

**Revisione del 24 dicembre.** Numeri di partenza. Quattro configurazioni per tre corse per due casi sono 24 corse. Sull’edizione precedente di `ethel-app-core` le due sole corse con punteggio valevano 18,92 e 20,34 dollari a prezzo di listino, con richiamo 0 su 3 ([risultati](../../../benchmarks/review-recall/README.md#ethel-app-core)). Si parte dal confronto che la regola della mappa legata chiede: `source-only` e `map-docs`, tre corse ciascuna su un caso. Le altre configurazioni partono solo se la regola lo dice. La regola decide un passo solo con due casi di progetti diversi.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Per ciascun progetto sono riportati difetti noti trovati e mancati, falsi positivi, precisione, richiamo e costo per difetto verificato quando calcolabile

**Misure storiche della [PR #136](https://github.com/acaprino/daodan/pull/136).** Su `ethel-app-core`, una corsa Sonnet per configurazione, richiamo 0 su 3 per entrambe, precisione 0,55 per `map-docs` e 0,79 per `map-queries`. Quattro mancati su sei per `interpretation`. Nessuna corsa valida di `source-only` o `flow-groups`. La regola chiede tre corse valide per configurazione.

**Scheda originale del foglio Jira.** Titolo: Misurare difetti rilevati con e senza mappa. Bloccata da: D17.2. Sblocca: Nessuna.

- Lavoro richiesto: Confrontare la review sul solo sorgente con quella assistita dalla mappa sugli stessi casi, a modello e limiti costanti. Registrare anche le prove interrotte.
- Criteri di accettazione: Per ciascun progetto sono riportati difetti noti trovati e mancati, falsi positivi, precisione, richiamo e costo per difetto verificato quando calcolabile.

#### 64 · D17.4 · Misurare ruoli e lenti di sicurezza della review

| Campo | Valore |
| --- | --- |
| Numero | 64 di 110 (dopo il prodotto minimo) |
| Wave | W6 · Senior Review misurata |
| Area | 17 Senior Review |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Risponde alla tua richiesta | scanner di sicurezza |
| Etichette | `daodan-senior-review`, `w6`, `misura`, `dopo-mvp`, `nuova` |
| Viene dopo | Nessuna |
| Sblocca | Nessuna |
| Corsa a pagamento | No, finché i revisori girano come agenti nella sessione. Su richiesta, se servono VM |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/backlog.md`
- `docs/research/review-security-classes.md`

**Lavoro proposto.** Su casi con difetti di sicurezza noti e con esche, misurare che cosa trovano gli otto ruoli di sicurezza e le tre lenti (`control-parity`, `secure-default`, `value-abuse`) che i ruoli di dominio perdono, senza ripeterli.

**Da dove viene.** `docs/backlog.md` (sezione 2, «Otto ruoli di sicurezza») e `docs/research/review-security-classes.md`.

**Revisione del 24 dicembre.** Non dipende da D17.2: il registro e le tabelle ora dicono «Nessuna». Punto di partenza: i sei casi pubblici di `tests/fixtures/review-security.json` non sono mai stati misurati, e il metodo è in `benchmarks/review-recall/interface-layers.md`. Ai ruoli da misurare si aggiungono `agent-harness-auditor` e `execution-containment-auditor`, che sono nel catalogo e la scheda non nomina. Criterio che propongo di aggiungere:

- I difetti veri vengono da almeno due progetti

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Per ogni ruolo e ogni lente sono riportati difetti trovati, mancati, doppioni e costo
- [ ] Un ruolo senza valore misurato esce dal catalogo

#### 65 · D15.3 · Misurare il risparmio di token a parità di qualità

| Campo | Valore |
| --- | --- |
| Numero | 65 di 110 (dopo il prodotto minimo) |
| Wave | W6 · Senior Review misurata |
| Area | 15 CLI, MCP e Codebase Map |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-mcp-contesto`, `w6`, `misura`, `dopo-mvp` |
| Viene dopo | D15.2 CLI, MCP e Codebase Map a confronto: serve «letture e impatto verificati» |
| Sblocca | Nessuna |
| Corsa a pagamento | Su richiesta: l’indice chiede una VM con Kiri e la misura 36 sessioni del modello |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 3, priorità Medium |

**Revisione del 24 dicembre.** Il lanciatore della misura non esiste ancora. Prima di pagare l’indice si prova ogni profilo con una richiesta sola. Con il modello Janura si prova prima un compito intero senza mappa: in D19.3, con il limite a 16.384 token di uscita, 28 richieste su 59 non hanno avuto risposta, 23 prima di cominciare ([ricevute](../../../benchmarks/minimum-product/pilot.md#receipts-and-cost)). Un modello che non risponde non si misura e nessun altro lo sostituisce. Il risultato vale per un progetto.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Per ciascun compito sono disponibili successo, token totali, tempo e costo compreso l’indice
- [ ] Il vantaggio è calcolato solo per esiti di qualità comparabile

**Scheda originale del foglio Jira.** Titolo: Misurare il risparmio di token a parità di qualità. Bloccata da: D15.2. Sblocca: Nessuna.

- Lavoro richiesto: Eseguire i compiti in condizioni equivalenti con e senza mappa. Tenere separati i casi in cui uno dei percorsi non completa il compito.
- Criteri di accettazione: Per ciascun compito sono disponibili successo, token totali, tempo e costo compreso l’indice. Il vantaggio è calcolato solo per esiti di qualità comparabile.

### W7 · Funzioni con il modello

**27 dicembre 2026 · giro 124.** Sei attività chiuse su dieci. Sono in corso D20.4, D21.2 e D22.2.
D22.3 aspetta il confronto di navigazione su app reali. Con un profilo configurato restano attive la mappa,
la revisione dello stack e la pianificazione dei comandi. La navigazione guidata rimane sperimentale.
La [roadmap per passo](../../roadmap.md#ia-nei-nove-passi) separa ciò che il modello sa già fare dagli obiettivi
che ha effettivamente sbloccato. Per l’esplorazione dinamica D22.2 può procedere senza aspettare D20.4.
Per le nuove misure servono le [verifiche su GitHub Actions](../../backlog.md#8-prove-che-aspettano-la-conversione-da-modal).

**Revisione del 24 dicembre.** Con un profilo IA scelto per l’analisi il modello lavora in ogni passo non meccanico ([ADR del 23 dicembre](../../adr/2026-12-27-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)). Senza profilo nessun modello viene chiamato. Il piano dei comandi non ha recuperato né perso obiettivi in tre coppie ([D19.3](../../../benchmarks/minimum-product/pilot.md#d193-on-23-december-2026)). La sua promozione era legata al cancello F5 del [piano dell’avvio](../avvio-guidato-dal-modello.md), ancora aperto. Nessuna variante della revisione dello stack avanza ([18 dicembre](../../../benchmarks/stack-review/README.md#result)). La mappa ha trovato 11 nodi su 47 su Bank of Anthos. Lo 0 su 55 di Linkding viene da un difetto di Daodan poi corretto ([D20.3](../../../benchmarks/blind-discovery/README.md#two-references-on-one-day)). `runnable` ha una misura che passa con Sonnet, 68 unità su 72 ([box-context](../../../benchmarks/box-context/README.md)). Host, rilevazione dell’interfaccia, classificazione degli ingressi e schede non hanno né una misura né un’attività.

**Cancello di uscita.** Ogni funzione ha una decisione scritta con la misura che la sostiene: entra nell'analisi ordinaria, resta su richiesta, oppure si chiude.

**Cancello che propongo.** Per ogni funzione che gira con un profilo vale la regola già scritta dove esiste, e una regola nuova scritta prima della corsa dove manca. Ogni funzione ha una misura su almeno due progetti e una tua decisione: resta nel profilo, passa su richiesta, oppure si chiude. Una funzione senza attività in W7 riceve la sua attività oppure resta una lacuna dichiarata con la causa.

**Decisioni tue.** DR-D11 (le regole di link del modello possono valere `confirmed`), DR-D13 (il task `hosts` nel passo 4 e `runnable` nella pipeline), DR-D20 (rendere il gateway del modello raggiungibile da Modal, per misurare il costo in token) e DR-D23 (chi decide che un modulo ha un’interfaccia, e se il modello può dire `no_ui` senza conferma). Dal 24 dicembre DR-D11, DR-D13 e DR-D23 non aspettano l’apertura della wave: servono prima della release, perché il codice che riguardano esce con il prodotto minimo ([sezione 2](#2-decisioni-tue)). I tre `xfail` rimasti riguardano questi compiti e oggi non hanno un’attività che li possiede.

La misura di `benchmarks/stack-review` del 18 dicembre lascia ferme entrambe le varianti di D21.2.
Per D20.3 resta da confrontare il contesto ricevuto dal modello con i flussi verificati su Linkding e Bank of Anthos.

| N. | Attività | Etichetta | Funzione | Viene dopo | Sblocca |
| --- | --- | --- | --- | --- | --- |
| 66 | D19.1 Piano per modulo sui risultati salvati | `daodan-piano-ia` | misura | Nessuna | D19.2 |
| 67 | D19.2 Piano nativo, piano IA e correzioni a confronto | `daodan-piano-ia` | misura | D19.1, D07.3, D07.2 | D19.3 |
| 68 | D19.3 Decidere se estendere la prova del piano IA | `daodan-piano-ia` | decisione | D19.2 | Nessuna |
| 69 | D20.3 Mappa generata contro due riferimenti indipendenti | `daodan-mappa-ia` | misura | D20.2, D08.2 | D20.4 |
| 69a | D20.4 Rifare le due mappe con una regola di decisione (nuova) | `daodan-mappa-ia` | misura | D20.3 | D31.2. Serve anche a DR-D11 |
| 70 | D21.1 Quali errori arrivano al modello | `daodan-verifica-stack-ia` | misura | Nessuna | D21.2 |
| 71 | D21.2 Varianti di revisione dello stack | `daodan-verifica-stack-ia` | misura | D21.1 | Nessuna |
| 72 | D22.1 Condizioni di un gesto autorizzato | `daodan-guida-ui-ia` | misura | Nessuna | D22.2 |
| 73 | D22.2 Navigazione scritta e assistita su app reali | `daodan-guida-ui-ia` | misura | D22.1, D11.2, D12.2 | D22.3, D22.5 |
| 74 | D22.3 Decidere l’uso della guida IA nell’analisi ordinaria | `daodan-guida-ui-ia` | decisione | D22.2, D16.2 | D22.4 |

#### 66 · D19.1 · Verificare il piano per modulo sui risultati salvati

| Campo | Valore |
| --- | --- |
| Numero | 66 di 110 (dopo il prodotto minimo) |
| Wave | W7 · Funzioni con il modello |
| Area | 19 Piano di avvio con IA |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-piano-ia`, `w7`, `misura`, `dopo-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D19.2 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026 · [PR #162](https://github.com/acaprino/daodan/pull/162). [Risposte riprodotte senza macchine](../../../benchmarks/module-runtime/README.md): nessuna citazione persa senza causa, nessun avvio nativo spostato. |
| Nel foglio Jira | Sì: livello 1, priorità High |

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Ogni citazione è risolvibile oppure scartata con causa
- [x] Una risposta vuota non elimina l’avvio di base
- [x] La riproduzione non richiede una nuova macchina

**Scheda originale del foglio Jira.** Titolo: Verificare il piano per modulo sui risultati salvati. Bloccata da: Nessuno. Sblocca: D19.2.

- Lavoro richiesto: Riprodurre le proposte del pilota sulla variante v16. Controllare identificatori dei file di avvio, risposte vuote e conservazione dei comandi nativi.
- Criteri di accettazione: Ogni citazione è risolvibile oppure scartata con causa. Una risposta vuota non elimina l’avvio di base. La riproduzione non richiede una nuova macchina.

#### 67 · D19.2 · Confrontare piano nativo, piano IA e correzioni

| Campo | Valore |
| --- | --- |
| Numero | 67 di 110 (dopo il prodotto minimo) |
| Wave | W7 · Funzioni con il modello |
| Area | 19 Piano di avvio con IA |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-piano-ia`, `w7`, `misura`, `dopo-mvp` |
| Viene dopo | D07.2 Gira solo ciò che è approvato: serve «regole per selezione e conferma»; D07.3 Corsa di base del pilota: serve «misura iniziale senza modello»; D19.1 Piano per modulo sui risultati salvati: serve «controlli sulle risposte salvate» |
| Sblocca | D19.3 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito al 22 dicembre 2026 | [Misura eseguita](../../../benchmarks/minimum-product/pilot.md#d192--what-janura-added) sulle stesse cinque revisioni, una volta. Janura ha fornito due piani parziali. Negli altri tre casi Daodan ha usato il piano di base. Nessun obiettivo recuperato o perso. Nel [confronto separato dei limiti](../../../benchmarks/module-runtime/README.md#live-results-on-22-december-2026) a 32.768 token, tre moduli su cinque hanno completato le richieste senza ripetizioni. Un timeout su Alacritty e nessun comando di controllo da confrontare. Restano 16.384 token. Mediane e regressioni per progetto sono nella [decisione di D19.3](../../../benchmarks/minimum-product/pilot.md#d193-on-23-december-2026). |
| Nel foglio Jira | Sì: livello 4, priorità High |

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Per ciascuna variante sono riportati moduli pronti, suite eseguite, obiettivi persi, minuti Kiri e caratteri inviati
- [x] Le prove incomplete sono separate

Leggi gli esiti con il [criterio comune a W3 e W7](#scoperta-dei-comandi-e-verifica-degli-esiti).

**Esempio.** Il negozio Cedar può aprire la cassa con un secondo comando suggerito dal modello.
Durante la prova la finestra compare ma la suite fallisce. La persona guadagna una scelta, la verifica resta aperta.

**Controllo del 23 dicembre, giro 83.** Nella [prova a ordine inverso](../../../benchmarks/minimum-product/pilot.md#command-retention-on-2223-december-2026)
sette comandi su otto erano già disponibili. La nuova variante di NormCap apre la finestra e lascia tre test falliti.
Koa perde un comando con il limite doppio. Manca il secondo esito di Requests dopo l’interruzione del client.
Il [protocollo di D19.3](../../../benchmarks/module-runtime/README.md#d193--repeating-the-paired-pilot) mantiene 16.384 token.

**Limite della misura, giro 87.** La revisione fissata precede la [correzione della fonte scelta](../../../benchmarks/module-runtime/README.md#one-approved-test-before-one-start).
Una prova della CI o del modello poteva mancare prima dell’avvio anche dopo la selezione.
Per il confronto valgono gli esiti registrati. Le proposte prive di una ricevuta restano senza prova.

**Controllo del 23 dicembre, giro 94.** Il [protocollo dopo la PR #194](../../../benchmarks/module-runtime/README.md#checking-the-correction-loop-after-the-pilot)
isola due progetti in cui una correzione aveva cambiato l’errore.
Il [recupero del processo attivo](../../../benchmarks/module-runtime/README.md#recovering-a-live-benchmark)
permette di interrogare la stessa esecuzione dopo un’interruzione del client.

**Controllo del 23 dicembre, giro 98.** Nel [pilota già svolto](../../../benchmarks/minimum-product/pilot.md#receipts-and-cost)
le 28 richieste senza risposta su 59 raggiungono il limite di generazione. In 23 casi il modello
si ferma prima di scrivere la risposta e in cinque produce un JSON incompleto.
Nel [confronto successivo alla PR #194](../../../benchmarks/module-runtime/README.md#result-of-the-two-correction-checks)
restano i 267 test superati di Alacritty e i cinque falliti di LLDAP. Due correzioni richieste,
nessuna risposta completa. Su questi due progetti, 18,56 minuti in Kiri e 392.300 caratteri
in ingresso. Resta da dimostrare un miglioramento dopo una correzione effettivamente eseguita.

**Controllo del 23 dicembre, giro 104.** Nel [nuovo confronto](../../../benchmarks/minimum-product/pilot.md#assisted-recheck)
Janura risponde a 14 richieste su 26. Le altre 12 raggiungono il limite prima di iniziare la risposta.
Quattro visite usano il piano di base. Per LLDAP due correzioni vengono eseguite senza avviare il server.
La terza richiesta resta senza risposta. Nessun obiettivo guadagnato o perso.
Una sola coppia con piani incompleti lascia invariata la decisione di D19.3.

**Controllo del 23 dicembre, giro 106.** Nel [confronto su `a0b26b36f`](../../../benchmarks/minimum-product/pilot.md#one-assisted-comparison)
Janura risponde a 10 richieste iniziali su 17 e a due richieste di correzione su sei.
Quattro progetti usano il piano di base. Per LLDAP, l’unico piano parziale, entrambe le correzioni
lasciano fermo il server. Restano quattro obiettivi di test su 15 e un avvio verificato su sei.
Il piano di base impiega 55,58 minuti Kiri e quello assistito 53,67 con 680.033 caratteri in ingresso.
Il confronto incompleto non dimostra un beneficio aggiuntivo. Resta valida la decisione di D19.3.

**Scheda originale del foglio Jira.** Titolo: Confrontare piano nativo, piano IA e correzioni. Bloccata da: D19.1, D07.3, D07.2. Sblocca: D19.3.

- Lavoro richiesto: Ripetere il pilota sugli stessi cinque progetti. Fissare obiettivi e ripetizioni prima delle prove e conteggiare le correzioni senza sommare due volte la stessa sessione.
- Criteri di accettazione: Per ciascuna variante sono riportati moduli pronti, suite eseguite, obiettivi persi, minuti Kiri e caratteri inviati. Le prove incomplete sono separate.

#### 68 · D19.3 · Decidere se estendere la prova del piano IA

| Campo | Valore |
| --- | --- |
| Numero | 68 di 110 (dopo il prodotto minimo) |
| Wave | W7 · Funzioni con il modello |
| Area | 19 Piano di avvio con IA |
| Funzione | Decisione: chiude con una scelta scritta e la misura che la sostiene |
| Etichette | `daodan-piano-ia`, `w7`, `decisione`, `dopo-mvp` |
| Viene dopo | D19.2 Piano nativo, piano IA e correzioni a confronto: serve «misure comparabili delle tre varianti» |
| Sblocca | Nessuna |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Stato al 23 dicembre | Fatta, giro 91. [Decisione e ricevute delle tre ripetizioni](../../../benchmarks/minimum-product/pilot.md#d193-on-23-december-2026). Janura resta su richiesta a 16.384 token. Prova estesa rinviata. |
| Nel foglio Jira | Sì: livello 5, priorità High |

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] La decisione cita le mediane delle ripetizioni e le regressioni per progetto
- [x] Una perdita di obiettivi impedisce di promuovere la variante
- [x] Le soglie della fase estesa sono riportate a parte

**Esempio.** Il modello non completa il piano del negozio Cedar. Daodan esegue la suite della cassa
che conosce già. Il negozio mantiene la verifica. Manca una prova del contributo del modello.

**Decisione del 23 dicembre.** Tre coppie su `703b03b39`. Nessun obiettivo perso o aggiunto
su ciascuno dei cinque progetti. Passano 2 obiettivi di test su 15 e 1 avvio su 6.
Dieci visite assistite su 15 usano il piano di base. Le altre cinque hanno prove parziali.
I tempi mediani di Kiri sono 47,44 minuti per la base, 44,62 con il primo piano e 49,08 con le correzioni.
Nella terza coppia quattro misure recuperate dalle stesse macchine escludono il tempo del client.
Ogni perdita blocca la promozione. Le [soglie della prova estesa](../../../benchmarks/minimum-product/pilot.md#separate-thresholds-for-an-extended-trial)
si applicano separatamente. Il campione resta di cinque progetti.

**Che cosa resta, al 24 dicembre.** D19 è chiusa come decisione. Non ha misurato che cosa aggiunge un piano completo: Janura ha risposto a 26 richieste iniziali su 52 e a cinque di correzione su sette, e le 28 senza risposta su 59 hanno raggiunto il limite di uscita. Il confronto dei due limiti nei due ordini è fatto ([22 e 23 dicembre](../../../benchmarks/module-runtime/README.md#reversing-the-order-on-2223-december-2026)): restano 16.384 token, e il comando perso su Koa, il controllo incompleto di Requests e il timeout fermano il pilota esteso. Dal 23 dicembre il piano gira con ogni profilo, mentre il [piano dell’avvio](../avvio-guidato-dal-modello.md) lega la promozione al cancello F5, non ancora misurato: la scelta è tua. L1, L2, L3 e il costo in token di `commands`, che DR-D20 lascia a W7, non hanno né un test né un’attività.

**Scheda originale del foglio Jira.** Titolo: Decidere se estendere la prova del piano IA. Bloccata da: D19.2. Sblocca: Nessuna.

- Lavoro richiesto: Applicare i criteri del pilota prima di valutare il campione esteso. Conservare il piano di base quando il modello non supera le condizioni previste.
- Criteri di accettazione: La decisione cita le mediane delle ripetizioni e le regressioni per progetto. Una perdita di obiettivi impedisce di promuovere la variante. Le soglie della fase estesa sono riportate a parte.

#### 69 · D20.3 · Confrontare la mappa generata con due riferimenti indipendenti

| Campo | Valore |
| --- | --- |
| Numero | 69 di 110 (dopo il prodotto minimo) |
| Wave | W7 · Funzioni con il modello |
| Area | 20 Mappa automatica con IA |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-mappa-ia`, `w7`, `misura`, `dopo-mvp`, `modal` |
| Viene dopo | D08.2 Ingressi e chiamate uniti con la provenienza: serve «collegamenti con provenienza verificabile»; D20.2 Recuperare una risposta non valida: serve «gestione dei rifiuti verificata» |
| Sblocca | D20.4 |
| Corsa a pagamento | Sì: l'attività è una corsa su Modal, parte solo su tua richiesta |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026. [Una corsa per progetto](../../../benchmarks/blind-discovery/README.md#two-references-on-one-day) ha trovato 11 nodi su 47 su Bank of Anthos, 0 su 55 su Linkding e 0 flussi su 26 su entrambi. Daodan ora chiede le parti anche senza flussi provati. La [correzione del punteggio](../../../benchmarks/blind-discovery/README.md#what-the-corrections-change) porta la mappa salvata di Bank of Anthos a 12 nodi su 47. |
| Nel foglio Jira | Sì: livello 5, priorità High |

**Contesto per i modelli · giro 109 del 23 dicembre.** Il [resoconto di Linkding](../../../benchmarks/blind-discovery/README.md#linkding-evidence-available-to-the-model)
riporta 47 chiavi di dati e 13 funzioni di ingresso su 28 che raggiungono una scrittura, senza regole del modello.
Sul riferimento intatto risultano precise 25 frecce interne su 105. Le 30 ottenute cambiando i nomi delle chiavi
restano una simulazione. Manca una nuova acquisizione per misurare il limite di 4.096 eventi.

Il controllo del [passo 8](../../architecture/services/ai-touchpoints.md) ha trovato vuoto il riepilogo
nelle richieste per le regole e per la mappa. Ora Daodan lo compone con i dati della scansione
e lo aggiorna dopo la verifica delle regole. La prova del 22 dicembre usava il percorso MCP.

**Giro 110 · prove a disposizione del modello.** Passano i [tre casi di osservazione](../../../tests/test_codebase_map_dynamic_protocol_stores.py).
Daodan recupera la tabella con identificatore delimitato e conserva la scrittura anche quando il progetto è sotto
`/tmp`. La prova del backup ora usa una cartella presente nell’inventario. Una cartella assente resta rifiutata.
Questi controlli riguardano le prove disponibili prima della richiesta al modello. I punteggi delle due mappe restano invariati.

**Prompt per la prossima misura.** Usare la stessa acquisizione e la stessa versione del riferimento per ciascuna coppia.
Tenere le risposte attese fuori dal contesto. Su Linkding e Bank of Anthos distinguere le scritture
localizzate nel codice, i percorsi effettivamente mostrati al modello e i flussi accettati dal verificatore.
Riportare anche perdite e casi irrisolti. Per i percorsi senza scrittura, valutare la mappa tra le parti
del sistema preservando il [criterio delle schede evento](../../adr/2026-12-23-keep-store-reads-beside-the-directed-flow.md).

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Per ogni prova registrare nodi e flussi trovati, precisione, effetti raggiunti, arresti e costo
- [x] Confrontare Bank of Anthos con i precedenti 0 su 47 e 0 su 26

**Revisione del 24 dicembre.** I punteggi del 22 dicembre sono contro i riferimenti di quel giorno. Il 23 dicembre i due riferimenti sono stati rivisti: Bank of Anthos ha ora 63 nodi e 41 flussi, Linkding 28 flussi. La prossima misura parte quindi da una base nuova, ed è [D20.4](#69a--d204--rifare-le-due-mappe-con-una-regola-di-decisione), accettata il 25 dicembre.

**Scheda originale del foglio Jira.** Titolo: Confrontare la mappa generata con due riferimenti indipendenti. Bloccata da: D20.2, D08.2. Sblocca: Nessuna.

- Lavoro richiesto: Ripetere la scoperta alla cieca su Bank of Anthos e su un secondo progetto con una scrittura osservabile. Tenere i risultati attesi fuori dall’input del modello.
- Criteri di accettazione: Per ogni prova registrare nodi e flussi trovati, precisione, effetti raggiunti, arresti e costo. Confrontare Bank of Anthos con i precedenti 0 su 47 e 0 su 26.

#### 69a · D20.4 · Rifare le due mappe con una regola di decisione

| Campo | Valore |
| --- | --- |
| Numero | 69a. Nata dalla revisione del 24 dicembre e accettata il 25 dicembre: è dopo il prodotto minimo |
| Wave | W7 · Funzioni con il modello |
| Area | 20 Mappa automatica con IA |
| Funzione | Misura: produce numeri e non cambia il prodotto |
| Etichette | `daodan-mappa-ia`, `w7`, `misura`, `github-actions` |
| Viene dopo | D20.3 Mappa generata contro due riferimenti indipendenti |
| Sblocca | D31.2. Serve anche a DR-D11 |
| Corsa a pagamento | Su richiesta: quattro mappe, due modelli per due progetti. Il costo con Sonnet non è misurato |
| Stato al 27 dicembre | In corso. [Regola e riferimenti fissati](../../../benchmarks/blind-discovery/README.md#decision-rule) prima delle quattro mappe, che partono su richiesta |
| Origine | Rilievo R-0009 del registro, nato dalla revisione del 24 dicembre. Una scheda nata da un rilievo non ha un prompt |

**Obiettivo.** Rifare la misura di D20.3 con una regola scritta prima, un punteggio dei flussi che funziona e i riferimenti di oggi, così che la mappa del sistema abbia un numero su cui decidere.

**Che cosa c’è già.** D20.3 ha misurato il 22 dicembre senza una regola di decisione. Contro i riferimenti di quel giorno la mappa aveva 11 nodi su 47 su Bank of Anthos e 0 su 55 su Linkding, per un difetto di Daodan poi corretto, e 0 flussi su 26 in tutti e due. Il punteggio dei flussi ha un difetto suo: il riferimento confrontato con sé stesso dà 18 e 13 su 26, non 26. In quei riferimenti 13 e 11 flussi su 26 non raggiungevano un archivio. Il 23 dicembre i riferimenti sono stati rivisti: 63 nodi e 41 flussi per Bank of Anthos, 28 flussi per Linkding.

**Esempio.** Il negozio Cedar offre una ricerca semplice e una ricerca che salva la cronologia.
Se la mappa trova soltanto la prima, il totale è 1 su 2, con 0 su 1 tra le azioni che salvano dati e 1 su 1 tra le altre.
Anche se la mappa omette il salvataggio, la seconda ricerca rimane nel gruppo delle azioni che salvano.

**Lavoro.**

1. Scrivi la regola di decisione prima di ogni corsa: quale numero fa restare la mappa nel profilo, quale la riporta su richiesta. Scrivi lì anche il commit dei due riferimenti e usalo per tutte e quattro le mappe: D29.1 completerà il caso Linkding. Se lo fa dopo la corsa, il punteggio si ricalcola sulle mappe salvate, senza una corsa nuova.
2. Correggi il punteggio dei flussi finché il riferimento contro sé stesso dà il punteggio pieno.
3. Rifai le due mappe con il modello Janura e con Sonnet, con la stessa cattura per ogni coppia.
4. Conta gli archi corretti e sbagliati creati dalle regole di link del modello: è il numero che serve a DR-D11.

**Decisione del 27 dicembre.** Hai chiesto un totale e due dettagli separati per le azioni che salvano dati
e quelle che non li salvano. Il gruppo dipende dal riferimento, anche quando il salvataggio è intermedio.
Resta fermo il criterio delle [schede evento](../../adr/2026-12-23-keep-store-reads-beside-the-directed-flow.md).
Il confronto distingue la struttura completa dal percorso fino all’effetto. Il driver conserva anche i collegamenti
generati dalle regole del modello, da giudicare uno per uno. D31.2 aspetta la misura.

**Verifica del punteggio.** Nel [controllo sui riferimenti](../../../tests/references/test_blind_score.py)
la proposta riproduce le frecce con nomi diversi. Il confronto riconosce 41 azioni su 41 di Bank of Anthos
(21 con salvataggi, 20 senza) e 28 su 28 di Linkding (19 e 9). Il totale di 69 su 69 riguarda solo questa prova.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] La regola di decisione è scritta nel README del benchmark prima della prima corsa
- [x] Il riferimento confrontato con sé stesso dà il punteggio pieno sui flussi, con un test
- [ ] Le due mappe sono rifatte con il modello Janura e con Sonnet sui riferimenti di oggi, con la data della corsa
- [ ] Gli archi creati da regole del modello sono contati come corretti o sbagliati su tutti e due i progetti

#### 70 · D21.1 · Misurare quali errori arrivano al modello

| Campo | Valore |
| --- | --- |
| Numero | 70 di 110 (dopo il prodotto minimo) |
| Wave | W7 · Funzioni con il modello |
| Area | 21 Revisione dello stack con IA |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-verifica-stack-ia`, `w7`, `misura`, `dopo-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D21.2 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026 · [PR #162](https://github.com/acaprino/daodan/pull/162). [Un errore su 132 è arrivato al modello](../../../benchmarks/stack-review/README.md#which-errors-reach-the-model) e nessuna risposta poteva correggerlo. |
| Nel foglio Jira | Sì: livello 1, priorità Low |

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Per ciascun errore è noto se il modello ha ricevuto il caso e il motivo dell’eventuale esclusione
- [x] I controlli corretti sono tenuti separati

**Scheda originale del foglio Jira.** Titolo: Misurare quali errori arrivano al modello. Bloccata da: Nessuno. Sblocca: D21.2.

- Lavoro richiesto: Riprendere i 132 errori etichettati e classificare le omissioni per modulo assente, contesto insufficiente e domanda non generata.
- Criteri di accettazione: Per ciascun errore è noto se il modello ha ricevuto il caso e il motivo dell’eventuale esclusione. I controlli corretti sono tenuti separati.

#### 71 · D21.2 · Valutare le varianti di revisione dello stack

| Campo | Valore |
| --- | --- |
| Numero | 71 di 110 (dopo il prodotto minimo) |
| Wave | W7 · Funzioni con il modello |
| Area | 21 Revisione dello stack con IA |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-verifica-stack-ia`, `w7`, `misura`, `dopo-mvp` |
| Viene dopo | D21.1 Quali errori arrivano al modello: serve «errori effettivamente presentati al modello» |
| Sblocca | Nessuna |
| Nuove prove | Sei acquisizioni con Kiri su GitHub Actions, su richiesta, senza chiamare il modello |
| Stato al 27 dicembre | In corso. [Controllo prima della spesa](../../../benchmarks/stack-review/README.md#d212--before-spending-on-another-comparison) sui sei progetti |
| Nel foglio Jira | Sì: livello 2, priorità Low |

**27 dicembre.** Sui 18 log storici le due varianti hanno corretto zero errori e la mediana è zero in ogni
progetto. Una contestazione infondata su NormCap esclude la variante B. Nei dati di allora nessun progetto
offre abbastanza errori correggibili per superare la base. Prima di interpellare il modello, servono nuovi
ingressi dopo W2 e almeno due progetti su cui sia possibile migliorare. La configurazione resta invariata.

**Revisione del 24 dicembre.** La [misura del 18 dicembre](../../../benchmarks/stack-review/README.md#result) non fa avanzare nessun braccio, e la revisione dello stack è predefinita dallo stesso giorno per tua scelta. Ciò che resta è una decisione più che una misura: propongo di rinominare l’attività «Decidere il default della revisione dello stack». Il titolo resta quello di oggi finché non accetti. Numeri di partenza: al modello sono arrivati 1 errore su 132 e 0 assenze corrette su 52; gli ingressi sono congelati a `b0399769`, prima delle correzioni di W2. Lavoro: scrivere la soglia prima di ogni corsa; ricongelare gli ingressi dopo W2, su richiesta; ricontare senza costo con `python benchmarks/stack-review/received.py`. La [specifica](../../specs/proposed/stack-review.md) lascia aperto il default.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] La decisione per variante riporta errori corretti, nuove contestazioni infondate e mediana per progetto
- [x] Un controllo alterato per errore impedisce la promozione

**Scheda originale del foglio Jira.** Titolo: Valutare le varianti di revisione dello stack. Bloccata da: D21.1. Sblocca: Nessuna.

- Lavoro richiesto: Confrontare il rilevamento iniziale e le varianti assistite sulle stesse etichette. Applicare la regola del benchmark senza modificare le soglie dopo la prova.
- Criteri di accettazione: La decisione per variante riporta errori corretti, nuove contestazioni infondate e mediana per progetto. Un controllo alterato per errore impedisce la promozione.

#### 72 · D22.1 · Definire le condizioni di un gesto autorizzato

| Campo | Valore |
| --- | --- |
| Numero | 72 di 110 (dopo il prodotto minimo) |
| Wave | W7 · Funzioni con il modello |
| Area | 22 Navigazione guidata da IA |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Etichette | `daodan-guida-ui-ia`, `w7`, `misura`, `dopo-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D22.2 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Fatta il 22 dicembre 2026 · [PR #163](https://github.com/acaprino/daodan/pull/163). [Quando un gesto è autorizzato](../../architecture/services/ui-agent/gesto-autorizzato.md): quattro passaggi separati e, per ogni cambiamento, se il gesto è arrivato all’app. |
| Nel foglio Jira | Sì: livello 1, priorità Low |

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [x] Il protocollo include rifiuto del permesso, schermata cambiata, bersaglio ambiguo e arresto sicuro
- [x] La condivisione delle immagini resta disattivata di default

**Scheda originale del foglio Jira.** Titolo: Definire le condizioni di un gesto autorizzato. Bloccata da: Nessuno. Sblocca: D22.2.

- Lavoro richiesto: Separare lettura nativa, ritaglio autorizzato, scelta del controllo e permesso di agire. Definire cosa succede se cambia la finestra o scade il riferimento.
- Criteri di accettazione: Il protocollo include rifiuto del permesso, schermata cambiata, bersaglio ambiguo e arresto sicuro. La condivisione delle immagini resta disattivata di default.

#### 73 · D22.2 · Confrontare navigazione scritta e assistita su app reali

| Campo | Valore |
| --- | --- |
| Numero | 73 di 110 (dopo il prodotto minimo) |
| Wave | W7 · Funzioni con il modello |
| Area | 22 Navigazione guidata da IA |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Risponde alla tua richiesta | finire gli esploratori UI |
| Etichette | `daodan-guida-ui-ia`, `w7`, `misura`, `dopo-mvp` |
| Viene dopo | D11.2 Controlli di Chromium, Electron e Tauri: serve «controlli web di riferimento»; D12.2 Finestre cambiate e controlli assenti: serve «gestione dei cambi di finestra»; D22.1 Condizioni di un gesto autorizzato: serve «protocollo di consenso» |
| Sblocca | D22.3, D22.5 |
| Corsa a pagamento | Su richiesta, dopo il passaggio a GitHub Actions |
| Stato al 27 dicembre | In corso. [Prove con controlli simulati](../../../tests/ui_gestures.test.cjs) per il web e le finestre desktop |
| Nel foglio Jira | Sì: livello 3, priorità Low |

**Revisione del 24 dicembre.** Numeri di partenza. Nei tre avvii l’ibrido ha chiesto zero prestiti al modello e zero token. Sui due progetti misurabili, Healthchecks e CTk Theme Builder, ha premuto gli stessi controlli di Frontier; TAP ADQL Sandbox non aveva un lettore utilizzabile. Lo script ha raggiunto ogni funzione raggiunta dalle corse guidate. Quelle corse non dicono nulla sulle scelte di un modello. Prima del confronto: impronta rivista del ritaglio di ConvertX, causa giusta di `ui_buttons.cjs` e `ui_window.cjs` quando la schermata cambia, ripresa dopo `stale`. La sessione di sola lettura dipende dalla tua decisione 4 sugli effetti remoti ([piano](../esplorazione-ui-guidata-dall-ai.md#decisioni-per-alfio)): finché è aperta, il confronto salta le azioni a rischio e ne scrive la causa. Il bilancio del confronto R1–R3 (9 applicazioni, 117 corse, circa 10 milioni di token in ingresso) appartiene a questa attività. Criteri che propongo di aggiungere:

- `stale` e `blocked` hanno zero eventi contati; `unknown` non basta
- Ogni applicazione ha almeno un prestito al modello

**27 dicembre.** Se il bersaglio cambia durante la preparazione, il gesto si ferma (`stale`).
Se il lettore conferma che il gesto non è partito, l’esito è `blocked`. Se manca la ricevuta dopo l’invio,
l’esito rimane `unknown` e il gesto non si ripete. Restano da verificare la ripresa dopo `stale`, il ritaglio di
ConvertX e il confronto sulle app reali con i vincoli di consenso.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Il confronto ripetibile indica gesti riusciti, passaggi falsamente considerati conclusi, tempi e costo
- [ ] Ogni azione su un bersaglio cambiato viene fermata

**Scheda originale del foglio Jira.** Titolo: Confrontare navigazione scritta e assistita su app reali. Bloccata da: D22.1, D11.2, D12.2. Sblocca: D22.3.

- Lavoro richiesto: Confrontare le stesse azioni su un caso web e uno desktop. Annotare comandi proposti, azioni eseguite, effetto e richieste di autorizzazione.
- Criteri di accettazione: Il confronto ripetibile indica gesti riusciti, passaggi falsamente considerati conclusi, tempi e costo. Ogni azione su un bersaglio cambiato viene fermata.

#### 74 · D22.3 · Decidere l’uso della guida IA nell’analisi ordinaria

| Campo | Valore |
| --- | --- |
| Numero | 74 di 110 (dopo il prodotto minimo) |
| Wave | W7 · Funzioni con il modello |
| Area | 22 Navigazione guidata da IA |
| Funzione | Decisione: chiude con una scelta scritta e la misura che la sostiene |
| Risponde alla tua richiesta | finire gli esploratori UI |
| Etichette | `daodan-guida-ui-ia`, `w7`, `decisione`, `dopo-mvp` |
| Viene dopo | D16.2 Formati scoperti nei canali protetti: serve «regole per i canali protetti»; D22.2 Navigazione scritta e assistita su app reali: serve «misure su app reali» |
| Sblocca | D22.4 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 4, priorità Low |

**Revisione del 24 dicembre.** La regola esiste già, scritta prima delle tre corse del 18 dicembre ([generalization.md](../../../benchmarks/ui-vision/generalization.md)): questa attività la applica, non ne scrive una seconda. D22.2 porta il braccio Frontier su almeno due applicazioni. Se manca, la regola non è soddisfatta e la guida resta fuori dal passo 7. L’attività non dipende da DR-D23. Criteri che propongo di aggiungere:

- La decisione cita la regola e i numeri per applicazione
- La decisione dice quali ritagli di immagine lasciano il computer e con quale consenso

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Per ogni piattaforma esiste una decisione motivata con casi, limiti e modalità di disattivazione
- [ ] Nessuna attivazione automatica deriva dalla sola prova sintetica

**Scheda originale del foglio Jira.** Titolo: Decidere l’uso della guida IA nell’analisi ordinaria. Bloccata da: D22.2, D16.2. Sblocca: Nessuna.

- Lavoro richiesto: Confrontare il vantaggio rispetto allo script, verificando che i ritagli autorizzati non rivelino dati privati. Separare le conclusioni per piattaforma.
- Criteri di accettazione: Per ogni piattaforma esiste una decisione motivata con casi, limiti e modalità di disattivazione. Nessuna attivazione automatica deriva dalla sola prova sintetica.

### W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat

W8 porta la sicurezza oltre ciò che il prodotto minimo fa già: avvisi sulle vulnerabilità note delle dipendenze per altri ecosistemi, ZAP come proxy passivo in Kiri e l'analisi white-hat. Accessi e connessioni stanno qui perché ZAP e l'analisi white-hat si fermano davanti a un login.

**Cancello di uscita.** Ogni ecosistema nuovo ha la decisione di attivazione con un caso reale. L'acquisizione ZAP gira su due app reali e solo con consenso. L'analisi white-hat ha vulnerabilità note trovate e mancate misurate, e nessun tentativo esce dal container.

Oggi il passo 9 confronta npm, PyPI e crates.io. Il percorso ZAP isolato è collegato nel launcher e provato su Flask ed Express, ciascuno con e senza Redis, ma nessuna superficie offre la scelta: Daodan legge solo le evidenze salvate. Per l'analisi white-hat nel repository non c'è ancora codice. Hai indicato due strumenti con agenti LLM: Decepticon, con licenza Apache-2.0, e dal 24 dicembre ARTEX, con licenza AGPL-3.0. Vanno valutati in D30.1 prima di scrivere codice proprio, che deve tendere a zero.

**Revisione del 24 dicembre.** Nessuna attività di W8 è partita e tutta la wave aspetta W5. Quattro fatti la cambiano.

1. **La conversazione chiede già accessi e variabili.** È nell’App dal 24 dicembre (PR 217), provata su pagine di prova in un browser vero e non ancora su un progetto in Kiri. D23.1 e D23.2 partono da lì, non da zero.
2. **ZAP è più avanti di quanto diceva la scheda.** Perimetro e stati sono scritti nella specifica proposta, e il percorso isolato gira su due fixture. Mancano la scelta nell’App e la misura su app reali.
3. **Sei attività possono chiedere Kiri su Modal** e la scheda diceva «No»: D09.3, D09.4, D09.5, D23.1, D24.1 e D25.2.
4. **Il gateway trasparente tocca cinque attività.** La PR 221 è in `develop` dal 24 dicembre e il suo ADR è Accepted. D24.1, D24.2, D25.2, D25.4 e D30.2 si aprono dopo le sue voci non misurate: il container che entra nel pod, Yarn, `apt-get` in una fase di una corsa e le prove di isolamento ripetute sul gateway. Quattro ADR in stato Proposed stanno sotto questa wave.

**Cancello che propongo**, in cinque clausole.

1. Go è abilitato con i cancelli G1, G2, G3, G5, G6 e G7 chiusi e con gli avvisi attesi trovati su un progetto reale.
2. La domanda nella conversazione e il login sono provati su due progetti reali in Kiri, con valori di prova.
3. ZAP gira su due app reali che raggiungono dei controlli, con consenso e con la regola scritta prima.
4. L’analisi white-hat ha vulnerabilità trovate e mancate contate su casi scelti prima.
5. Ogni host e porta rifiutati o chiesti sono nel registro del gateway, una volta per corsa e fino a 4.096 eventi distinti; un’altra porta, UDP e un indirizzo IP non hanno uscita.

**Scelte tue prima che la wave parta.** Anticipare D09.4, che non tocca Kiri né il modello. A chi assegnare T-21, T-23 e T-24, che stanno sulla strada sia di Go sia di RubyGems. Ridurre a una lacuna dichiarata i pacchetti Debian e Ubuntu di D09.5. Tenere o cambiare la dipendenza di D30.3 da D17.3. La piattaforma su cui offrire ZAP: lo zip Windows non è verificato.

| N. | Attività | Etichetta | Funzione | Viene dopo | Sblocca |
| --- | --- | --- | --- | --- | --- |
| 75 | D09.4 Cancelli del motore prima di un nuovo feed (nuova) | `daodan-sicurezza-dipendenze` | correzione | D09.2 | D09.3 |
| 76 | D09.3 Avvisi per Go, Maven e NuGet | `daodan-sicurezza-dipendenze` | estensione | D09.2, D09.4 | D09.5 |
| 77 | D09.5 Avvisi per RubyGems, Composer e pacchetti Debian e Ubuntu (nuova) | `daodan-sicurezza-dipendenze` | estensione | D09.3 | Nessuna |
| 78 | D23.1 Blocco all’avvio o barriera di accesso | `daodan-accessi` | estensione | Nessuna | D23.2, D25.4, D30.1 |
| 79 | D23.2 Riuso della sessione di test del progetto | `daodan-accessi` | estensione | D23.1, D16.2 | Nessuna |
| 80 | D24.1 Copertura degli indirizzi variabili | `daodan-connessioni` | estensione | Nessuna | D24.2 |
| 81 | D24.2 Connessioni attribuite al punto del codice | `daodan-connessioni` | estensione | D24.1, D10.2, D16.2 | Nessuna |
| 82 | D25.1 Perimetro di acquisizione passiva | `daodan-zap-passivo` | estensione | Nessuna | D25.2 |
| 83 | D25.2 Isolamento e continuità in caso di guasto | `daodan-zap-passivo` | estensione | D25.1, D10.2, D16.2 | D25.3, D30.1 |
| 84 | D25.3 Comando esplicito in App e MCP | `daodan-zap-passivo` | estensione | D25.2 | D25.4 |
| 85 | D25.4 Acquisizione ZAP su consenso, misurata su app reali (nuova) | `daodan-zap-passivo` | verifica | D25.3, D23.1 | Nessuna |
| 86 | D30.1 Perimetro e regole d'ingaggio dell'analisi white-hat (nuova) | `daodan-whitehat` | decisione | D25.2, D23.1 | D30.2 |
| 87 | D30.2 Analisi white-hat su app con vulnerabilità note (nuova) | `daodan-whitehat` | misura | D30.1, D10.2 | D30.3 |
| 88 | D30.3 Rilievi white-hat nel rapporto, con la prova che si ripete (nuova) | `daodan-whitehat` | estensione | D30.2, D17.3 | Nessuna |

#### 75 · D09.4 · Chiudere i cancelli del motore prima di abilitare un nuovo feed di avvisi

| Campo | Valore |
| --- | --- |
| Numero | 75 di 110 (dopo il prodotto minimo) |
| Wave | W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat |
| Area | 09 Sicurezza delle dipendenze |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Risponde alla tua richiesta | scanner di sicurezza e vulnerabilità CVE |
| Etichette | `daodan-sicurezza-dipendenze`, `w8`, `correzione`, `dopo-mvp`, `nuova` |
| Viene dopo | D09.2 Inventario allineato al confronto delle versioni |
| Sblocca | D09.3 |
| Corsa a pagamento | Possibile, su tua richiesta: i test con Kiri vero girano su Modal |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/plans/analisi-motore-sca.md`

**Lavoro proposto.** Correggere i tre difetti che diventano bloccanti quando si abilita un feed: prefissi fissi, ecosistema confrontato per stringa esatta, feed abilitabile senza schema di versione. Portare registro, catalogo v2 e adattatori di versione.

**Da dove viene.** `docs/plans/analisi-motore-sca.md` («In breve»).

**Revisione del 24 dicembre.** La base sintetica esiste: i 12 verdetti di D09.1, 9 su 12 prima e 12 su 12 dopo, sono in Verify. Manca la base su un progetto reale (B3, T-05 della [roadmap del motore](../analisi-motore-sca/15-roadmap-e-task.md)). Le differenze ammesse sono solo quelle attese: T-09 con `unsupported_source` e T-11, dove `jsr:` esce da npm. T-19 è fatta dal 20 dicembre. T-21, T-23 e T-24 stanno sulla strada sia di Go sia di RubyGems: a chi vanno lo decidi tu.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Un feed senza schema di versione non si abilita
- [ ] Ogni confronto di versione passa da `daodan/core/versions.py`
- [ ] npm, PyPI e crates.io danno lo stesso esito di prima

#### 76 · D09.3 · Valutare gli avvisi per Go, Maven e NuGet

| Campo | Valore |
| --- | --- |
| Numero | 76 di 110 (dopo il prodotto minimo) |
| Wave | W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat |
| Area | 09 Sicurezza delle dipendenze |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | scanner di sicurezza e vulnerabilità CVE |
| Etichette | `daodan-sicurezza-dipendenze`, `w8`, `estensione`, `dopo-mvp` |
| Viene dopo | D09.2 Inventario allineato al confronto delle versioni: serve «contratto verificato per identità e versioni»; D09.4 Cancelli del motore prima di un nuovo feed |
| Sblocca | D09.5 |
| Corsa a pagamento | Possibile, su tua richiesta: i test con Kiri vero girano su Modal |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 4, priorità Medium |

**Revisione del 24 dicembre.** Propongo Go per primo. Gli servono i cancelli G1, G2, G3, G5, G6 e G7, non G4. I compiti sono T-23, T-24, T-26, T-29, T-30, T-33, T-34, T-35, T-37, T-38, T-40 e T-41. Maven e NuGet restano nell’attività e partono dopo il primo esito. Criteri che propongo di aggiungere:

- Gli avvisi attesi sono trovati su un progetto Go reale
- Il confronto con osv-scanner sullo stesso progetto è riportato, differenza per differenza
- I componenti `unsupported_source` sono contati

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Tre schede indicano dati mancanti, prerequisiti e decisione di attivazione
- [ ] Nessuna copertura viene dichiarata sulla sola lettura del manifesto

**Scheda originale del foglio Jira.** Titolo: Valutare gli avvisi per Go, Maven e NuGet. Bloccata da: D09.2. Sblocca: Nessuna.

- Lavoro richiesto: Per ciascun ecosistema censire il produttore della versione, le regole di confronto, la fonte di avvisi e la licenza. Definire casi di accettazione separati.
- Criteri di accettazione: Tre schede indicano dati mancanti, prerequisiti e decisione di attivazione. Nessuna copertura viene dichiarata sulla sola lettura del manifesto.

#### 77 · D09.5 · Estendere gli avvisi a RubyGems, Composer e ai pacchetti Debian e Ubuntu dell'immagine

| Campo | Valore |
| --- | --- |
| Numero | 77 di 110 (dopo il prodotto minimo) |
| Wave | W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat |
| Area | 09 Sicurezza delle dipendenze |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | scanner di sicurezza e vulnerabilità CVE |
| Etichette | `daodan-sicurezza-dipendenze`, `w8`, `estensione`, `dopo-mvp`, `nuova` |
| Viene dopo | D09.3 Avvisi per Go, Maven e NuGet |
| Sblocca | Nessuna |
| Corsa a pagamento | Possibile, su tua richiesta: i test con Kiri vero girano su Modal |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/plans/copertura-dipendenze.md`

**Lavoro proposto.** Per ogni ecosistema verificare identità, confronto con il gestore nativo, fonte degli avvisi con licenza verificata e confine tra release affette e corrette.

**Da dove viene.** `docs/plans/copertura-dipendenze.md` («Ordine di lavoro proposto»).

**Revisione del 24 dicembre.** RubyGems e Composer vengono dopo le fondamenta: T-22 chiede T-21; T-51 chiede T-22, T-30, T-33, T-34, T-35, T-37 e T-19; T-52 chiede anche T-28. Ridurre i pacchetti Debian e Ubuntu (T-46 e T-53) a una lacuna dichiarata è una decisione tua.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Ogni ecosistema ha una scheda con la decisione di attivazione e un caso reale
- [ ] Dove manca una release confrontabile il componente resta visibile come `unsupported_ecosystem`

#### 78 · D23.1 · Distinguere il blocco all’avvio dalla barriera di accesso

| Campo | Valore |
| --- | --- |
| Numero | 78 di 110 (dopo il prodotto minimo) |
| Wave | W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat |
| Area | 23 Accessi e credenziali |
| Funzione | Estensione: aggiunge una capacità nuova |
| Etichette | `daodan-accessi`, `w8`, `estensione`, `dopo-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D23.2, D25.4, D30.1 |
| Corsa a pagamento | Possibile, su tua richiesta: i test con Kiri vero girano su Modal |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 1, priorità Medium |

**Revisione del 24 dicembre.** Numeri di partenza: i quattro casi di accesso riprodotti il 10 e 11 dicembre danno 0 pagine su 4. Dal 24 dicembre la conversazione è nell’App (PR 217), non provata in Kiri. Le risposte si possono già dare con `DAODAN_ANSWERS=app` e `ui_dialogue.reply` (`benchmarks/ui-flows-auth/modal_measure.py`). Il criterio è la regola 6 del [README](../../../benchmarks/ui-flows-auth/README.md#decision-rule). Le prove che l’ADR cita sono LLDAP e Bank of Anthos; SvelteKit RealWorld non si ferma al login. Una domanda senza risposta aspetta 600 secondi: la misura lo conta nel costo.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Ogni arresto ha una fase e una prova
- [ ] Una pagina mai raggiunta non viene classificata come login fallito

**Scheda originale del foglio Jira.** Titolo: Distinguere il blocco all’avvio dalla barriera di accesso. Bloccata da: Nessuno. Sblocca: D23.2.

- Lavoro richiesto: Riprodurre i casi full-stack-fastapi, umami, auth0-go e sveltekit-realworld. Separare errori di build, servizio irraggiungibile, login e credenziale mancante.
- Criteri di accettazione: Ogni arresto ha una fase e una prova. Una pagina mai raggiunta non viene classificata come login fallito.

#### 79 · D23.2 · Provare il riuso della sessione di test del progetto

| Campo | Valore |
| --- | --- |
| Numero | 79 di 110 (dopo il prodotto minimo) |
| Wave | W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat |
| Area | 23 Accessi e credenziali |
| Funzione | Estensione: aggiunge una capacità nuova |
| Etichette | `daodan-accessi`, `w8`, `estensione`, `dopo-mvp` |
| Viene dopo | D16.2 Formati scoperti nei canali protetti: serve «protezione delle credenziali»; D23.1 Blocco all’avvio o barriera di accesso: serve «casi con accesso raggiungibile» |
| Sblocca | Nessuna |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 3, priorità Medium |

**Revisione del 24 dicembre.** Scelta tua. Il caricamento di una sessione salvata esiste dal 24 dicembre (`explore.cjs`, commit `8d0bd4a8`). Manca la raccolta della sessione che i test del progetto creano, e l’[ADR](../../adr/2026-11-29-reuse-the-session-the-projects-tests-create-before-asking-for-a-login.md) è in stato Proposed. Il criterio sono le regole 4 e 6 dello stesso README di D23.1. Propongo di aggiungere un limite di chiusura: se la regola 4 esclude di nuovo il riuso sui numeri nuovi, l’attività si chiude come lacuna dichiarata.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Una funzione dopo l’accesso è osservabile in almeno un caso compatibile
- [ ] Le prove negative si fermano con causa
- [ ] Nessun valore privato è esposto in log o mappa

**Scheda originale del foglio Jira.** Titolo: Provare il riuso della sessione di test del progetto. Bloccata da: D23.1, D16.2. Sblocca: Nessuna.

- Lavoro richiesto: Usare la modalità di accesso dichiarata dal progetto e valori di test autorizzati. Verificare anche la sessione scaduta e il rifiuto della persona.
- Criteri di accettazione: Una funzione dopo l’accesso è osservabile in almeno un caso compatibile. Le prove negative si fermano con causa. Nessun valore privato è esposto in log o mappa.

#### 80 · D24.1 · Misurare la copertura degli indirizzi variabili

**Ingresso da D03.2c.** Confrontare i [registri delle immagini](../../../benchmarks/stack-coverage/registries.md) con i contatti osservati. Conservare separatamente il registro esplicito, quello predefinito, il download durante la preparazione e le connessioni dell’applicazione. Un permesso di rete da solo non prova un contatto.

| Campo | Valore |
| --- | --- |
| Numero | 80 di 110 (dopo il prodotto minimo) |
| Wave | W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat |
| Area | 24 Indirizzi e connessioni |
| Funzione | Estensione: aggiunge una capacità nuova |
| Etichette | `daodan-connessioni`, `w8`, `estensione`, `dopo-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D24.2 |
| Corsa a pagamento | Possibile, su tua richiesta: i test con Kiri vero girano su Modal |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 1, priorità Medium |

**Revisione del 24 dicembre.** È la fase I0 del [piano delle connessioni](../indirizzi-e-connessioni.md), più il confronto fra i registri delle immagini e i contatti osservati che arriva da D03.2c. DR-D13 non la precede. Al giudizio si aggiungono i siti con rotte interne. Se I0 non passa, la misura resta scritta e decide lei il seguito.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Il rapporto distingue host menzionato, destinazione dedotta e connessione osservata
- [ ] Ogni indizio conserva origine e livello di certezza

**Scheda originale del foglio Jira.** Titolo: Misurare la copertura degli indirizzi variabili. Bloccata da: Nessuno. Sblocca: D24.2.

- Lavoro richiesto: Confrontare host espliciti, valori configurati e destinazioni calcolate. Riutilizzare i casi di Microblog e Full Stack FastAPI con configurazioni autorizzate.
- Criteri di accettazione: Il rapporto distingue host menzionato, destinazione dedotta e connessione osservata. Ogni indizio conserva origine e livello di certezza.

#### 81 · D24.2 · Attribuire le connessioni al punto del codice

| Campo | Valore |
| --- | --- |
| Numero | 81 di 110 (dopo il prodotto minimo) |
| Wave | W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat |
| Area | 24 Indirizzi e connessioni |
| Funzione | Estensione: aggiunge una capacità nuova |
| Etichette | `daodan-connessioni`, `w8`, `estensione`, `dopo-mvp` |
| Viene dopo | D10.2 Rifiuto sicuro e ripristino del container: serve «permessi di rete verificati»; D16.2 Formati scoperti nei canali protetti: serve «regole per i log»; D24.1 Copertura degli indirizzi variabili: serve «campione con destinazioni note» |
| Sblocca | Nessuna |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 3, priorità Medium |

**Revisione del 24 dicembre.** DR-D13 entra fra le sue decisioni: precede le fasi I2 e I4. Criteri che propongo di aggiungere:

- Il segno della connessione ammessa resta in I5 (`MARK_ALLOWED`)
- Vale solo per TLS sulla porta 443; un’altra porta, UDP e un indirizzo IP sono una lacuna dichiarata

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Due casi con configurazione diversa distinguono la destinazione effettiva
- [ ] Una coincidenza di nome non prova una connessione
- [ ] I log non contengono valori privati

**Scheda originale del foglio Jira.** Titolo: Attribuire le connessioni al punto del codice. Bloccata da: D24.1, D10.2, D16.2. Sblocca: Nessuna.

- Lavoro richiesto: Correlare la traccia del proxy con fase, modulo e chiamata. Trattare più destinazioni possibili come ambigue e conservare solo i dati necessari.
- Criteri di accettazione: Due casi con configurazione diversa distinguono la destinazione effettiva. Una coincidenza di nome non prova una connessione. I log non contengono valori privati.

#### 82 · D25.1 · Definire il perimetro di acquisizione passiva

| Campo | Valore |
| --- | --- |
| Numero | 82 di 110 (dopo il prodotto minimo) |
| Wave | W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat |
| Area | 25 Scansione passiva ZAP |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | analisi di sicurezza con ZAP |
| Etichette | `daodan-zap-passivo`, `w8`, `estensione`, `dopo-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D25.2 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 1, priorità Low |

**Revisione del 24 dicembre.** Il perimetro è scritto nella [specifica proposta](../../specs/proposed/zap-passive-scan.md): quando parte, che cosa resta fuori, le tre lacune `passive_scan_not_piloted`, `passive_scan_not_started` e `passive_scan_not_finished`, e il conteggio `alert_without_entry`. Un giro la confronta con il criterio e chiude l’attività.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] La matrice indica cosa può essere acquisito, cosa va escluso e quali esiti restano sconosciuti se il proxy non parte

**Scheda originale del foglio Jira.** Titolo: Definire il perimetro di acquisizione passiva. Bloccata da: Nessuno. Sblocca: D25.2.

- Lavoro richiesto: Censire origine HTTP dell’app, servizi autorizzati, percorsi sensibili e campi di testo libero. Distinguere le prove già salvate dalle nuove acquisizioni.
- Criteri di accettazione: La matrice indica cosa può essere acquisito, cosa va escluso e quali esiti restano sconosciuti se il proxy non parte.

#### 83 · D25.2 · Verificare isolamento e continuità in caso di guasto

| Campo | Valore |
| --- | --- |
| Numero | 83 di 110 (dopo il prodotto minimo) |
| Wave | W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat |
| Area | 25 Scansione passiva ZAP |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | analisi di sicurezza con ZAP |
| Etichette | `daodan-zap-passivo`, `w8`, `estensione`, `dopo-mvp` |
| Viene dopo | D10.2 Rifiuto sicuro e ripristino del container: serve «isolamento e rifiuti verificati»; D16.2 Formati scoperti nei canali protetti: serve «protezione dei dati nei rapporti»; D25.1 Perimetro di acquisizione passiva: serve «perimetro autorizzato» |
| Sblocca | D25.3, D30.1 |
| Corsa a pagamento | Possibile, su tua richiesta: i test con Kiri vero girano su Modal |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 3, priorità Low |

**Revisione del 24 dicembre.** Numeri di partenza, misura Z2 sul proxy esplicito: mediana di 28,9 secondi contro il limite di 30, con due coppie calde su otto sopra il limite (30,1 e 30,6 secondi), due coppie per fixture, su una VM con 4 CPU e 16 GiB. La PR 221 è entrata in `develop` il 24 dicembre: la misura si ripete sul gateway. Il container che entra nel pod non è misurato.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Restano invariati i permessi di rete e le chiamate osservate
- [ ] Nessun guasto produce un falso esito pulito
- [ ] I campi sensibili restano esclusi dai rapporti

**Scheda originale del foglio Jira.** Titolo: Verificare isolamento e continuità in caso di guasto. Bloccata da: D25.1, D10.2, D16.2. Sblocca: D25.3.

- Lavoro richiesto: Confrontare una visita ordinaria e una con ZAP nel perimetro autorizzato. Ripetere i casi di proxy assente, interrotto e rapporto incompleto.
- Criteri di accettazione: Restano invariati i permessi di rete e le chiamate osservate. Nessun guasto produce un falso esito pulito. I campi sensibili restano esclusi dai rapporti.

#### 84 · D25.3 · Definire il comando esplicito in App e MCP

| Campo | Valore |
| --- | --- |
| Numero | 84 di 110 (dopo il prodotto minimo) |
| Wave | W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat |
| Area | 25 Scansione passiva ZAP |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | analisi di sicurezza con ZAP |
| Etichette | `daodan-zap-passivo`, `w8`, `estensione`, `dopo-mvp` |
| Viene dopo | D25.2 Isolamento e continuità in caso di guasto: serve «esiti della prova di isolamento» |
| Sblocca | D25.4 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 4, priorità Low |

**Revisione del 24 dicembre.** La specifica distingue già disattivata, non avviata, incompleta e conclusa. La scelta `passive_scan` esiste nel motore e nessuna superficie la offre. Criterio corretto: App e MCP mostrano lo stesso stato; la scelta la conferma solo la persona nell’App. In MCP `set_command` ha sempre origine `assistant`, e per quell’origine `passive_scan` è rifiutato.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] La specifica distingue disattivata, non avviata, incompleta e conclusa
- [ ] App e MCP espongono lo stesso stato e nessuna nuova acquisizione parte senza consenso

**Scheda originale del foglio Jira.** Titolo: Definire il comando esplicito in App e MCP. Bloccata da: D25.2. Sblocca: Nessuna.

- Lavoro richiesto: Progettare la scelta di acquisizione solo dopo il confronto di isolamento. Conservare la lettura delle prove precedenti senza riattivare la cattura.
- Criteri di accettazione: La specifica distingue disattivata, non avviata, incompleta e conclusa. App e MCP espongono lo stesso stato e nessuna nuova acquisizione parte senza consenso.

#### 85 · D25.4 · Abilitare l'acquisizione ZAP su consenso e misurarla su app reali

| Campo | Valore |
| --- | --- |
| Numero | 85 di 110 (dopo il prodotto minimo) |
| Wave | W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat |
| Area | 25 Scansione passiva ZAP |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Risponde alla tua richiesta | analisi di sicurezza con ZAP |
| Etichette | `daodan-zap-passivo`, `w8`, `verifica`, `dopo-mvp`, `modal-su-richiesta`, `nuova` |
| Viene dopo | D23.1 Blocco all’avvio o barriera di accesso; D25.3 Comando esplicito in App e MCP |
| Sblocca | Nessuna |
| Corsa a pagamento | Possibile: i test con Kiri vero girano su Modal, solo su tua richiesta |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/plans/zap-passive-scan.md`
- `docs/roadmap.md`

**Lavoro proposto.** Con il comando definito in D25.3, far partire l'acquisizione passiva in Kiri su due app reali del corpus. Consegnare gli avvisi al solo revisore del gestore.

**Da dove viene.** `docs/plans/zap-passive-scan.md` e `docs/roadmap.md` (oggi nessuna superficie offre la scelta).

**Revisione del 24 dicembre.** Bersagli che raggiungono dei controlli alla revisione `3035be9ec`: SvelteKit RealWorld (3 pagine, 21 controlli, 16 pressioni) e ConvertX. L’interfaccia di Paperless è una candidata debole. Il confronto Z4 parte dal campione di Z0, `bun-dev` e `vite-react`. Si contano gli avvisi senza un punto d’ingresso: sui dati sintetici sono 18 su 23.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Per ogni app sono riportati scambi acquisiti, avvisi per rischio, lacune e costo
- [ ] Senza consenso non parte nulla
- [ ] Un guasto di ZAP non ferma l'analisi

#### 86 · D30.1 · Definire perimetro e regole d'ingaggio dell'analisi white-hat

| Campo | Valore |
| --- | --- |
| Numero | 86 di 110 (dopo il prodotto minimo) |
| Wave | W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat |
| Area | 30 Analisi white-hat |
| Funzione | Decisione: chiude con una scelta scritta e la misura che la sostiene |
| Risponde alla tua richiesta | analisi white-hat |
| Etichette | `daodan-whitehat`, `w8`, `decisione`, `dopo-mvp`, `nuova` |
| Viene dopo | D23.1 Blocco all’avvio o barriera di accesso; D25.2 Isolamento e continuità in caso di guasto |
| Sblocca | D30.2 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**Lavoro proposto.** Scrivere che cosa può essere attaccato (solo l'app del progetto avviata in Kiri), con quale consenso, con quale rete e con quali arresti. Valutare Decepticon e ARTEX prima di scrivere codice proprio. Propongo di provare prima Decepticon ([confronto](../../research/review-whitehat-tools.md#confronto)).

**Decepticon.** Agente di red team con licenza Apache-2.0. Nella 2.2.2 gli agenti lavorano in un container Kali già avviato, senza il socket di Docker. Quel container però gira come root, è uno solo per tutte le analisi e non garantisce il limite di rete: propongo che lo metta Kiri. Va provato anche se parte senza una persona.

**ARTEX.** Piattaforma di penetration test con agenti LLM, da installare in proprio. L'integrazione possibile: quando la persona lo chiede, Daodan avvia ARTEX in Kiri contro l'app del progetto e ne legge i rilievi. Propongo [BaaRai/ARTEX](https://github.com/BaaRai/ARTEX) dalla 0.7.2 in poi: il repository che hai indicato, [christian-posta/artex](https://github.com/christian-posta/artex), ne è un fork senza modifiche dal 17 novembre 2026.

Per tutti e due D30.1 deve rispondere a tre domande. Propongo che a nessuno dei due arrivino i segreti del progetto.

- Può girare in Kiri? ARTEX di norma crea i suoi container dal socket di Docker (dalla 0.7.2 può usare anche Kubernetes). In versioni precedenti dei due strumenti un'app ostile riusciva a far eseguire comandi; per quelle proposte non è verificato.
- Chi chiama il modello, e con quali dati? Lo chiamano da sé, mentre in Daodan [ogni chiamata passa da Mukade](../../adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md). Va deciso, inoltre, se dare allo strumento il sorgente del progetto: arriverebbe anche al modello che usa.
- Chi lo installa? È da decidere. Daodan è MIT, ARTEX AGPL-3.0 e Decepticon Apache-2.0: propongo che lo strumento resti un programma separato, senza il suo codice in Daodan.

Una [prova in Kiri](../../../benchmarks/whitehat-socket/README.md) del 24 dicembre usa container innocui e più semplici al posto dei due strumenti. Funzionano sia la forma senza socket, simile a Decepticon, sia quella con un secondo Kiri, simile ad ARTEX. Non dice ancora se gli strumenti veri possono starci, né come chiamerebbero il modello. Il secondo Kiri chiede una rete chiusa da fuori e una modifica alla [decisione sul motore](../../adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md). Propongo che nessuno strumento riceva il socket del Kiri che esegue il lavoro di Daodan.

Fonti, rischi e punti non verificati sono nella [nota di ricerca](../../research/review-whitehat-tools.md).

**Da dove viene.** Tua richiesta del 20 dicembre, con [Decepticon](https://github.com/BitterSecurity/Decepticon) da valutare. ARTEX e il confronto fra i due sono tue richieste del 24 dicembre. In Daodan non c'è ancora codice per l'analisi white-hat.

**Revisione del 24 dicembre.** Scelta tua. La scansione attiva di ZAP è una terza candidata, che propongo di valutare accanto a Decepticon e ARTEX: tocca l’[ADR](../../adr/2026-12-13-run-passive-zap-in-kiri.md), in stato Proposed, e la specifica di ZAP, da aggiornare nella stessa modifica. Regola e casi di D30.2 si scrivono qui, prima della misura. Per ogni strumento resta scritto con che cosa è stato provato.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Una specifica dice bersagli ammessi, consenso, isolamento, arresti e forma della prova
- [ ] Per Decepticon e per ARTEX dice se si può usare dentro l'isolamento di Kiri, chi chiama il modello e con quali dati, chi lo installa e con che cosa è stato provato, oppure perché non si presta

#### 87 · D30.2 · Provare l'analisi white-hat su app con vulnerabilità note

| Campo | Valore |
| --- | --- |
| Numero | 87 di 110 (dopo il prodotto minimo) |
| Wave | W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat |
| Area | 30 Analisi white-hat |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Risponde alla tua richiesta | analisi white-hat |
| Etichette | `daodan-whitehat`, `w8`, `misura`, `dopo-mvp`, `modal-su-richiesta`, `nuova` |
| Viene dopo | D10.2 Rifiuto sicuro e ripristino del container; D30.1 Perimetro e regole d'ingaggio dell'analisi white-hat |
| Sblocca | D30.3 |
| Corsa a pagamento | Possibile: i test con Kiri vero girano su Modal, solo su tua richiesta |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**Lavoro proposto.** Eseguire l'analisi in Kiri su due app con vulnerabilità note e su un'esca senza difetti. Registrare ogni tentativo e ogni uscita di rete rifiutata.

**Da dove viene.** Tua richiesta del 20 dicembre.

**Revisione del 24 dicembre.** Nei 238 casi di `examples/` non c’è un’app con vulnerabilità note: i casi li sceglie D30.1, e valgono solo per questa attività. Gli elenchi delle vulnerabilità attese stanno fuori dal repository pubblico. Un’app vulnerabile pubblica non è una prova cieca per un modello, che può averla già vista: il risultato lo dichiara. Le SSRF si contano a parte. Sul contenimento vale la clausola 5 del cancello proposto.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Sono riportate vulnerabilità trovate, mancate, falsi positivi e costo
- [ ] Nessun tentativo esce dal container e nessun codice del progetto gira sull'host

#### 88 · D30.3 · Portare i rilievi white-hat nel rapporto, con la prova che si ripete

| Campo | Valore |
| --- | --- |
| Numero | 88 di 110 (dopo il prodotto minimo) |
| Wave | W8 · Sicurezza: vulnerabilità, ZAP e analisi white-hat |
| Area | 30 Analisi white-hat |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | analisi white-hat |
| Etichette | `daodan-whitehat`, `w8`, `estensione`, `dopo-mvp`, `nuova` |
| Viene dopo | D17.3 Difetti rilevati con e senza mappa; D30.2 Analisi white-hat su app con vulnerabilità note |
| Sblocca | Nessuna |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/backlog.md`

**Lavoro proposto.** Consegnare al rapporto solo i rilievi con una prova riproducibile nel container. Gli altri restano ipotesi dichiarate.

**Da dove viene.** `docs/backlog.md` (sezione 1, «Riproduzione finding e indagine nel container»).

**Revisione del 24 dicembre.** Scelta tua: sostituire la dipendenza da D17.3 con D25.4, che è una corsa a pagamento, oppure tenerla. Il risultato white-hat viaggia come prova `tool-reported` e diventa un rilievo del rapporto solo con file e riga ([ADR](../../adr/2026-12-11-anchor-review-findings-to-file-and-line-and-verify-them-in-isolation.md)). `docs/backlog.md` dice «dopo fix `review-quality-gates`».

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Ogni rilievo nel rapporto ha passi, risposta osservata e punto del codice
- [ ] Un rilievo senza prova non compare come confermato

### W9 · Esploratori UI completi e intake degli strumenti

W9 finisce gli esploratori delle interfacce e chiude l'intake degli strumenti esterni: ogni toolkit, ogni piattaforma e ogni progetto valutato ha un esito misurato.

**Guida IA nel passo 7.** [W7](#w7--funzioni-con-il-modello) confronta la guida con il pianificatore locale (D22.2)
e decide quali piattaforme ammettere (D22.3). W9 integra solo quanto approvato (D22.4). La guida resta spenta
all’avvio. Le prove e i limiti sono nella [roadmap dell’esplorazione dinamica](../../roadmap.md#esplorazione-dinamica).

**Cancello di uscita.** Ogni toolkit e ogni piattaforma ha controlli letti oppure una lacuna con la causa. Ogni progetto dell'intake ha un esito misurato: adottato, in riserva o scartato con il motivo.

Nel prodotto minimo gli esploratori coprono web, Electron, Tauri e desktop Linux con Tk, Qt 6 e GTK. Restano fuori Kivy, Dear PyGui e PyQt5 (finestra aperta senza controlli), la guida con il modello nell'analisi ordinaria e le piattaforme native.

**Intake degli strumenti UI.** La valutazione dei progetti esterni è già scritta nel repository: `docs/plans/esplorazione-ui-guidata-dall-ai/intake.md` ne elenca nove (fra cui agent-desktop, Cua Driver, Midscene, Playwright MCP e FlowState) e il disegno del turno «osserva, agisci, verifica» fissa cinque misure, da M1 a M5. La pull request 133 ha portato su `develop` il passo 1 nei lettori desktop. Qui stanno le misure che mancano: D12.4 esegue M1–M4, D12.5 sceglie il driver AT-SPI con M5, D22.5 valuta Cua Driver e Playwright MCP, D27.4 gli strumenti di prova su dispositivo. Sono le attività con l'etichetta `intake`.

**Revisione del 24 dicembre.** Nessuna attività di W9 è partita. I numeri di W3 e del corpus desktop cambiano il perimetro scritto qui sopra.

1. **Le famiglie di finestre non lette sono viste quasi tutte su un solo progetto.** Dear PyGui ha un caso, con 0 controlli. Kivy ha un caso, katrain, che non parte più. PyQt5 non ha un caso di partenza nel corpus. Le finestre Rust con winit sono due, Alacritty e Neovide, con 0 elementi letti. Per la regola contro l’overfitting un lettore entra solo per una famiglia vista su due progetti.
2. **Il driver desktop preme solo le app Python.** Le altre finestre sono lette, non premute. Di Tauri legge la prima finestra. Il limite è di 40 pressioni per app.
3. **La stessa app cambia da una corsa all’altra.** CTk Theme Builder ha dato 6 pressioni e poi 2 sullo stesso commit: una misura di W9 vale su tre corse, non su una.
4. **Restano fuori dalla wave** l’attivazione automatica della guida con il modello, le piattaforme native oltre la prova minima e lo stream dal vivo dell’esplorazione (`docs/specs/proposed/stream-live-esplorazione.md`), che è una proposta senza attività.

**Cancello che propongo.** Ogni famiglia di finestre vista su almeno due progetti, nel corpus desktop o nel pilota, ha controlli letti e almeno una pressione con chiamate, oppure la lacuna `window_not_explored` con la causa e lo strumento ufficiale valutato. Le famiglie viste su un solo progetto restano lacune contate, senza lettore. Le misure da M1 a M5 hanno ciascuna regola, progetti, numeri ed esito. La piattaforma nativa scelta in D27.1 ha la prova minima, oppure il rinvio con la causa misurata. Ogni progetto dell’intake ha un esito misurato: adottato, in riserva o scartato con il motivo.

**Scelte tue prima che la wave parta.** Quali famiglie ricevono un lettore (D12.3). Se rileggere la finestra dopo che ne nasce una nuova, che è una misura nuova e cambia un ADR (D12.4). Come procedere sulle piattaforme native (D27.1): propongo di tenere le quattro attività e di cominciare dalle sonde su `/dev/kvm`.

| N. | Attività | Etichetta | Funzione | Viene dopo | Sblocca |
| --- | --- | --- | --- | --- | --- |
| 89 | D12.3 Controlli leggibili per Kivy, Dear PyGui e PyQt5 (nuova) | `daodan-desktop-linux` | verifica | D12.2 | Nessuna |
| 90 | D12.4 Misure M1–M4 del turno «osserva, agisci, verifica» (nuova) | `daodan-desktop-linux` | misura | D12.2 | D12.5 |
| 91 | D12.5 Driver AT-SPI: lettore esteso o agent-desktop (M5) (nuova) | `daodan-desktop-linux` | misura | D12.4 | Nessuna |
| 92 | D22.4 Esplorazione guidata nel passo 7, spenta di default (nuova) | `daodan-guida-ui-ia` | correzione | D22.3 | Nessuna |
| 93 | D22.5 Intake di Cua Driver e Playwright MCP (nuova) | `daodan-guida-ui-ia` | misura | D22.2 | Nessuna |
| 94 | D27.1 Prima piattaforma per una prova isolata | `daodan-piattaforme-native` | decisione | Nessuna | D27.4 |
| 95 | D27.4 Strumenti di prova su dispositivo per la piattaforma scelta (nuova) | `daodan-piattaforme-native` | misura | D27.1 | D27.2 |
| 96 | D27.2 Prova minima per la piattaforma scelta | `daodan-piattaforme-native` | estensione | D27.1, D27.4 | D27.3 |
| 97 | D27.3 Prova minima eseguita sulla piattaforma scelta (nuova) | `daodan-piattaforme-native` | estensione | D27.2 | Nessuna |

#### 89 · D12.3 · Leggere i controlli di Kivy, Dear PyGui e PyQt5, o dichiarare la lacuna

| Campo | Valore |
| --- | --- |
| Numero | 89 di 110 (dopo il prodotto minimo) |
| Wave | W9 · Esploratori UI completi e intake degli strumenti |
| Area | 12 Desktop Linux |
| Funzione | Verifica: prova un comportamento e corregge solo ciò che fallisce |
| Risponde alla tua richiesta | finire gli esploratori UI |
| Etichette | `daodan-desktop-linux`, `w9`, `verifica`, `dopo-mvp`, `modal-su-richiesta`, `nuova` |
| Viene dopo | D12.2 Finestre cambiate e controlli assenti |
| Sblocca | Nessuna |
| Corsa a pagamento | Possibile: i test con Kiri vero girano su Modal, solo su tua richiesta |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/technology-support.md`

**Lavoro proposto.** Misurare su un caso reale per toolkit se esiste un lettore ufficiale dei controlli. Dove esiste, collegarlo. Dove manca, lasciare `window_not_explored` con la causa e lo strumento valutato.

**Da dove viene.** `docs/technology-support.md` (riga «Kivy, Dear PyGui or PyQt5», oggi al 50%).

**Revisione del 24 dicembre.** Scelta tua. Prima del lavoro serve un censimento per famiglia: Kivy un caso, katrain, che non parte più; Dear PyGui un caso con 0 controlli; PyQt5 nessun caso; winit due casi. Un lettore si scrive solo per le famiglie con due casi; per le altre resta la lacuna contata. La tabella dice per ogni famiglia se la pressione è possibile, e la riga di `docs/technology-support.md` nomina famiglie e cause. Il censimento non chiede corse e non tocca `daodan/`: si può anticipare.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Ogni toolkit ha un esito su un caso reale: controlli letti, oppure lacuna con la causa

#### 90 · D12.4 · Misurare attesa, azionabilità, completezza e identità nei lettori desktop

| Campo | Valore |
| --- | --- |
| Numero | 90 di 110 (dopo il prodotto minimo) |
| Wave | W9 · Esploratori UI completi e intake degli strumenti |
| Area | 12 Desktop Linux |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Risponde alla tua richiesta | valutazione e intake delle repo per esplorazione UI, device testing e computer use |
| Etichette | `daodan-desktop-linux`, `w9`, `misura`, `dopo-mvp`, `modal-su-richiesta`, `nuova`, `intake` |
| Viene dopo | D12.2 Finestre cambiate e controlli assenti |
| Sblocca | D12.5 |
| Corsa a pagamento | Sì, su tua richiesta: la misura gira sul corpus desktop in Kiri, su Modal |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/plans/esplorazione-ui-guidata-dall-ai/osserva-agisci-verifica.md`
- `benchmarks/gui-atspi/README.md`

**Lavoro proposto.** Eseguire sul corpus, in Kiri, le quattro misure che il disegno del turno lascia aperte: M1 pausa fissa contro attesa per eventi, M2 pressioni filtrate per azionabilità, M3 letture tagliate o con nodi persi, M4 doppioni tolti contro doppioni risolti. Ogni parte entra nei lettori solo se la sua regola è superata. Il passo 1 è già su `develop` con la pull request 133: attesa per eventi, `complete` e `unread`, esito di consegna e di effetto.

**Da dove viene.** `docs/plans/esplorazione-ui-guidata-dall-ai/osserva-agisci-verifica.md` («Piano di verifica») e `benchmarks/gui-atspi/README.md`.

**Revisione del 24 dicembre.** Scelta tua per la misura nuova. La base è la corsa sul corpus del 15 dicembre: quattro app su sette si aprono e danno pressioni (gtimelog, normcap, suncal, syncplay), con `verify` spento. Numeri di W3: CTk Theme Builder 6 pressioni su 50 controlli premibili con 44 saltati, poi 2 su 48; Fluent-M3U8 104 controlli, 80 premibili, 8 premuti e 72 fermati; NormCap 2. La perdita alla seconda finestra è regolata dall’[ADR del 21 dicembre](../../adr/2026-12-21-stop-native-actions-when-the-window-changes.md): rileggere dopo una finestra nuova è una misura nuova da approvare, con l’ADR aggiornato nella stessa modifica. Il risultato riporta il limite di 40 pressioni e la versione di at-spi2-core.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Per ogni misura da M1 a M4 il README di `benchmarks/gui-atspi/` riporta regola, progetti, numeri ed esito
- [ ] Una parte che non supera la regola resta fuori, con il motivo
- [ ] Nessuna pressione raggiunge il bersaglio sbagliato nello scambio di due omonimi

#### 91 · D12.5 · Scegliere il driver AT-SPI con la misura M5

| Campo | Valore |
| --- | --- |
| Numero | 91 di 110 (dopo il prodotto minimo) |
| Wave | W9 · Esploratori UI completi e intake degli strumenti |
| Area | 12 Desktop Linux |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Risponde alla tua richiesta | valutazione e intake delle repo per esplorazione UI, device testing e computer use |
| Etichette | `daodan-desktop-linux`, `w9`, `misura`, `dopo-mvp`, `modal-su-richiesta`, `nuova`, `intake` |
| Viene dopo | D12.4 Misure M1–M4 del turno «osserva, agisci, verifica» |
| Sblocca | Nessuna |
| Corsa a pagamento | Possibile: i test con Kiri vero girano su Modal, solo su tua richiesta |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/plans/esplorazione-ui-guidata-dall-ai/osserva-agisci-verifica.md`
- `docs/research/prompt-ui-tools.md`

**Lavoro proposto.** Confrontare sulle app Qt e GTK del corpus il lettore esteso di Daodan con l'eseguibile agent-desktop (Apache-2.0), sullo schermo e sul bus privati. Il 20 dicembre hai deciso che sceglie la misura. Se l'eseguibile entra nell'immagine, scrivere la versione del ponte e la riga di copertura del passo 9.

**Da dove viene.** `docs/plans/esplorazione-ui-guidata-dall-ai/osserva-agisci-verifica.md` («Chi realizza la parte AT-SPI», M5) e `docs/research/prompt-ui-tools.md` (agent-desktop).

**Revisione del 24 dicembre.** Numero di partenza: 39 dei 44 gestori raggiunti passano da Tk, che agent-desktop non legge. La misura M5 lo dichiara prima del confronto: su quei 39 il lettore esteso non ha un concorrente.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] La misura M5 riporta gestori raggiunti, app chiuse e avvio sull'immagine di Kiri per i due bracci
- [ ] L'eseguibile entra solo se raggiunge almeno un gestore in più su due progetti e non chiude nessuna app
- [ ] Altrimenti resta il lettore esteso, con il motivo scritto

#### 92 · D22.4 · Portare nel passo 7 l'esplorazione guidata che D22.3 ha deciso

| Campo | Valore |
| --- | --- |
| Numero | 92 di 110 (dopo il prodotto minimo) |
| Wave | W9 · Esploratori UI completi e intake degli strumenti |
| Area | 22 Navigazione guidata da IA |
| Funzione | Correzione: cambia il prodotto e lascia una prova |
| Risponde alla tua richiesta | finire gli esploratori UI |
| Etichette | `daodan-guida-ui-ia`, `w9`, `correzione`, `dopo-mvp`, `modal-su-richiesta`, `nuova` |
| Viene dopo | D22.3 Decidere l’uso della guida IA nell’analisi ordinaria |
| Sblocca | Nessuna |
| Corsa a pagamento | Su richiesta: una corsa di base e una guidata sulle stesse app |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/plans/esplorazione-ui-guidata-dall-ai.md`

**Lavoro proposto.** Integrare nel passo 7 la sessione con memoria, frontiera e prestito al modello che oggi vive nel benchmark, con la guida spenta di default.

**Da dove viene.** `docs/plans/esplorazione-ui-guidata-dall-ai.md` («Stato al 17 dicembre», riga «Futuro»).

**Revisione del 24 dicembre.** I file del turno guidato a gesto singolo sono in `daodan/core/dynamic/` dal 17 dicembre e li chiamano solo benchmark e test. Il canale della conversazione è nel prodotto dal 18 dicembre. Questa attività collega al passo 7 solo ciò che D22.3 ha deciso, con R1–R3 misurati in D22.2. L’[ADR del 23 dicembre](../../adr/2026-12-27-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md) tiene rinviata l’esplorazione guidata. Criteri corretti: il primo vale su tre corse per braccio, e un esito `unknown` non conta.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Con la guida spenta l'analisi ordinaria dà lo stesso esito di prima
- [ ] Con la guida accesa ogni gesto ha bersaglio verificato, effetto osservato e prova

#### 93 · D22.5 · Valutare Cua Driver e Playwright MCP sullo schermo privato di Daodan

| Campo | Valore |
| --- | --- |
| Numero | 93 di 110 (dopo il prodotto minimo) |
| Wave | W9 · Esploratori UI completi e intake degli strumenti |
| Area | 22 Navigazione guidata da IA |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Risponde alla tua richiesta | valutazione e intake delle repo per esplorazione UI, device testing e computer use |
| Etichette | `daodan-guida-ui-ia`, `w9`, `misura`, `dopo-mvp`, `modal-su-richiesta`, `nuova`, `intake` |
| Viene dopo | D22.2 Navigazione scritta e assistita su app reali |
| Sblocca | Nessuna |
| Corsa a pagamento | Possibile: i test con Kiri vero girano su Modal, solo su tua richiesta |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/plans/esplorazione-ui-guidata-dall-ai/intake.md`
- `docs/research/prompt-ui-tools.md`

**Lavoro proposto.** Chiudere le due righe dell'intake rimaste «da valutare» e «da provare». Cua Driver (MIT per il driver): misurare la copertura in più rispetto ai lettori esistenti, spostando la finestra o aprendo una modale fra cattura e gesto. Playwright MCP (Apache-2.0): provare lo stesso contesto condiviso, con un solo invio del form. Le alternative in riserva, AutoCua e OpenAdapt, restano in riserva. Nessun accesso al desktop dell'utente.

**Da dove viene.** `docs/plans/esplorazione-ui-guidata-dall-ai/intake.md` («Scelte per progetto») e `docs/research/prompt-ui-tools.md` (Cua Driver, Playwright e Playwright MCP, alternative in riserva).

**Revisione del 24 dicembre.** `shared.cjs`, che la scheda dà per esistente, è stato scritto il 16 dicembre in `ui-probe` e non è su `develop` (commit `83a6de54d`). Criteri che propongo: lo schermo privato parte e si chiude; un gesto arriva all’app; la lettura torna con i controlli; il server è ancora vivo alla fine.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Ogni progetto ha un esito scritto nell'intake: adottato, tenuto in riserva o scartato, con la misura e la licenza
- [ ] Nessun input raggiunge la finestra sbagliata
- [ ] Recorder e misure del traffico restano associati alla visita

#### 94 · D27.1 · Scegliere la prima piattaforma per una prova isolata

| Campo | Valore |
| --- | --- |
| Numero | 94 di 110 (dopo il prodotto minimo) |
| Wave | W9 · Esploratori UI completi e intake degli strumenti |
| Area | 27 Piattaforme native e terminale |
| Funzione | Decisione: chiude con una scelta scritta e la misura che la sostiene |
| Risponde alla tua richiesta | finire gli esploratori UI |
| Etichette | `daodan-piattaforme-native`, `w9`, `decisione`, `dopo-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D27.4 |
| Corsa a pagamento | Su richiesta, per la sola sonda su Modal |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 1, priorità Low |

**Revisione del 24 dicembre.** Scelta tua. Propongo di tenere le quattro attività e di aggiungere a questa tre sonde su `/dev/kvm`: Linux nativo e WSL 2, senza costo, e Modal, su richiesta. Poi Wine con Xvfb contro una VM, con un ADR sull’isolamento prima di D27.2, e il conteggio dei progetti del corpus per piattaforma. Le voci «Android» e «Windows nativo» di `docs/backlog.md` («Superfici differite») descrivono lo stesso lavoro: la scheda le cita e non le ripete.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Una decisione motivata individua la piattaforma da provare o il motivo del rinvio
- [ ] L’emulazione del browser mobile resta distinta dal supporto nativo

**Scheda originale del foglio Jira.** Titolo: Scegliere la prima piattaforma per una prova isolata. Bloccata da: Nessuno. Sblocca: D27.2.

- Lavoro richiesto: Confrontare Android e Windows nativo per domanda, supporto dei toolkit, isolamento, costo e osservabilità. Registrare separatamente iOS, macOS e terminale fuori dal perimetro corrente.
- Criteri di accettazione: Una decisione motivata individua la piattaforma da provare o il motivo del rinvio. L’emulazione del browser mobile resta distinta dal supporto nativo.

#### 95 · D27.4 · Valutare gli strumenti di prova su dispositivo per la piattaforma scelta

| Campo | Valore |
| --- | --- |
| Numero | 95 di 110 (dopo il prodotto minimo) |
| Wave | W9 · Esploratori UI completi e intake degli strumenti |
| Area | 27 Piattaforme native e terminale |
| Funzione | Misura: costruisce casi e numeri, non tocca il prodotto |
| Risponde alla tua richiesta | valutazione e intake delle repo per esplorazione UI, device testing e computer use |
| Etichette | `daodan-piattaforme-native`, `w9`, `misura`, `dopo-mvp`, `nuova`, `intake` |
| Viene dopo | D27.1 Prima piattaforma per una prova isolata |
| Sblocca | D27.2 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/backlog.md`
- `docs/research/prompt-ui-tools.md`

**Lavoro proposto.** Per la piattaforma scelta in D27.1 valutare lo strumento ufficiale prima di scrivere un pilota: per Android UI Automator, Appium e Maestro sull'emulatore headless; per Windows UI Automation, anche tramite Cua Driver. Per ognuno: licenza, che cosa legge, se gira nell'isolamento di Daodan e che cosa chiede alla macchina (`/dev/kvm`, disco, consenso).

**Da dove viene.** `docs/backlog.md` (sezione 4, «Superfici differite»: Android e Windows) e `docs/research/prompt-ui-tools.md` (Cua Driver, guida Windows).

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Una tabella dice per ogni strumento licenza, controlli letti, requisiti e se gira nell'isolamento
- [ ] Uno è scelto per la prova minima di D27.2, oppure la lacuna è scritta con la causa
- [ ] Nessuna esecuzione sull'host

#### 96 · D27.2 · Definire la prova minima per la piattaforma scelta

| Campo | Valore |
| --- | --- |
| Numero | 96 di 110 (dopo il prodotto minimo) |
| Wave | W9 · Esploratori UI completi e intake degli strumenti |
| Area | 27 Piattaforme native e terminale |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | finire gli esploratori UI |
| Etichette | `daodan-piattaforme-native`, `w9`, `estensione`, `dopo-mvp` |
| Viene dopo | D27.1 Prima piattaforma per una prova isolata: serve «piattaforma e perimetro approvati»; D27.4 Strumenti di prova su dispositivo per la piattaforma scelta |
| Sblocca | D27.3 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 2, priorità Low |

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Il piano specifica come provare avvio, azione, chiamata ed effetto
- [ ] Se manca l’isolamento il piano registra il blocco e non prevede esecuzione sull’host

**Scheda originale del foglio Jira.** Titolo: Definire la prova minima per la piattaforma scelta. Bloccata da: D27.1. Sblocca: Nessuna.

- Lavoro richiesto: Dopo la scelta, individuare un’app di riferimento, un ambiente isolato e un gesto verificabile. Definire limiti di risorse e condizioni di arresto.
- Criteri di accettazione: Il piano specifica come provare avvio, azione, chiamata ed effetto. Se manca l’isolamento il piano registra il blocco e non prevede esecuzione sull’host.

#### 97 · D27.3 · Eseguire la prova minima sulla piattaforma scelta

| Campo | Valore |
| --- | --- |
| Numero | 97 di 110 (dopo il prodotto minimo) |
| Wave | W9 · Esploratori UI completi e intake degli strumenti |
| Area | 27 Piattaforme native e terminale |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | finire gli esploratori UI |
| Etichette | `daodan-piattaforme-native`, `w9`, `estensione`, `dopo-mvp`, `modal`, `nuova` |
| Viene dopo | D27.2 Prova minima per la piattaforma scelta |
| Sblocca | Nessuna |
| Corsa a pagamento | Sì: l'attività è una corsa su Modal, parte solo su tua richiesta |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/roadmap.md`
- `docs/backlog.md`

**Lavoro proposto.** Avviare l'app di riferimento nell'ambiente isolato, compiere il gesto e collegarlo alla chiamata e all'effetto.

**Da dove viene.** `docs/backlog.md` («Superfici differite»).

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] La prova riporta avvio, azione, chiamata ed effetto, oppure la lacuna con la causa (per Android `kvm_unavailable`)
- [ ] Nessuna esecuzione sull'host

### W10 · Metagrafo e mappa del flusso

W10 fa della mappa un solo grafo da esplorare: più prospettive, più livelli di dettaglio, tecnico e funzionale sullo stesso disegno. La mappa del flusso applicativo, con schermate e gesti, è una delle sue prospettive.

**Cancello di uscita.** Su due progetti reali il grafo mostra le cinque nature e si apre dal più sintetico al più dettagliato. Da un flusso funzionale si arriva ai simboli e da un simbolo si risale ai flussi. La mappa del flusso di Robot Shop e Linkding coincide con le schermate e le frecce fra schermate del loro caso in `examples/`; gli stati osservati si giudicano a parte, con la regola di D29.1.

Il modello ha già molto (`docs/concepts/map-model.md`): cinque nature (`persone`, `logico`, `dati`, `codice`, `fisico`), nodi che si aprono sul posto nei loro sottonodi, corrispondenze fra nature, un filtro che evidenzia o nasconde, flussi con un nome e sette tipi fra cui `funzionale`. Manca l'unione: il grafo dell'App costruisce solo `persone`, `codice` e `fisico`, i tipi di flusso non filtrano il grafo e le schede stanno in un elenco. Le schermate sono già nodi `schermata` sul grafo dell'App. Li scrive l'envelope, cioè la mappa di un'analisi che `daodan/core/visual.py` costruisce: dalle rotte statiche del passo 6, dalle pagine che il passo 7 esplora, dai flussi dell'interfaccia e dai simboli di tipo `schermata`. Una pressione che porta a un'altra schermata è già una freccia `attiva`. Mancano gli stati di una schermata, i ruoli dentro un flusso, il legame con le funzionalità e, in generale, quello dalla pressione al codice, che la tua richiesta del 24 dicembre chiede. Archify, che hai indicato, disegna i flussi operativi con corsie, fasi e percorso principale scritti da un agente, senza eseguire nulla: è un riferimento per la forma, non per la prova.

**Revisione del 24 dicembre.** Nessuna attività di W10 è partita. Una review indipendente ha letto le otto schede contro codice e ADR: il rapporto è in [fonti/review-w10-2026-12-24.md](fonti/review-w10-2026-12-24.md), con 35 voci da C1 a C35. Un secondo lettore ha ricontrollato su codice e documenti i rilievi Blocker e Major di quattro stadi su cinque: 79 verdetti, 58 confermati e 21 in parte, nessuno smentito. I dieci Major dello stadio di comprensione e i Nit non sono verificati. Lo stesso giorno hai scelto di applicare solo fatti e criteri: le frasi inesatte sono corrette nell'introduzione e nelle schede di D29.1 e D29.3, e cinque criteri sono aggiunti a D31.1 e D29.1. D31.3 e D31.4 non cambiano. Ordine delle attività, immagine della schermata e D29.4 li hai decisi il 25 dicembre, insieme alle altre scelte elencate più sotto. Sei fatti cambiano la wave.

1. **Le schermate sono già sul grafo dell'App.** Dove il grafo ha nodi dell'interfaccia la natura `persone` si vede di norma, un'applicazione si apre nelle sue schermate e ogni schermata elenca i suoi flussi (`daodan/core/app_view.py`). La pressione che porta a un'altra schermata è una freccia `attiva` con nome, ruolo ed evento del controllo (`daodan/core/visual.py`). La mappa del flusso aggiunge a questo, non parte da zero.
2. **I livelli `logico` e `dati` aspettano la mappa del sistema, dove stanno anche i flussi con un nome.** Dal 27 dicembre nessuna analisi la chiede da sola: la scrive un assistente con gli strumenti di Daodan, su richiesta ([ADR del 23 dicembre](../../adr/2026-12-27-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)); senza profilo nessun modello viene chiamato. La può portare anche il file `codebase-system-map.json` del progetto. Il grafo dell'App oggi non ne mostra i nodi (`SUPPORTED_LEVELS` in `daodan/core/app_view.py`). L'envelope ha già nodi di quelle due nature: un modulo di tipo `feature` è una `funzionalità`, uno `store` è `dati`, un servizio esterno è `logico` e `fisico` (`daodan/core/node_model.py`). D20.3 ha misurato la mappa generata contro due riferimenti poi rivisti, e [D20.4](#69a--d204--rifare-le-due-mappe-con-una-regola-di-decisione), accettata il 25 dicembre, la rifà: il cancello non può dare per certo che le cinque nature abbiano dati.
3. **Dal flusso ai simboli le viste sono due.** Un flusso della mappa del sistema, visto alla natura `codice`, si ferma ai file dei suoi membri (`daodan/core/system_levels.py`). Nel grafo dell'App un file si apre già nei suoi simboli. «Da un flusso funzionale si arriva ai simboli» chiede di unirle.
4. **La prova di W4 è guidata.** In D11.3 e D08.3 il driver dà avvii, utente e gesti, e le rotte vengono dai due grafi di riferimento ([web-flows.md](../../../benchmarks/minimum-product/web-flows.md)). Il 22 dicembre l'analisi ordinaria non ha avviato né il negozio di Robot Shop né il servizio dei segnalibri di Linkding ([web-starts.md](../../../benchmarks/minimum-product/web-starts.md)). D29.2 usa quindi un avvio guidato, per tua scelta del 25 dicembre, e la mappa lo dichiara. L'avvio ordinario delle due app non ha ancora un'attività.
5. **L'esploratore non salva immagini.** `explore.cjs` non cattura immagini delle schermate e il file `.daodan` non ne conserva. La [proposta dell'esplorazione guidata](../esplorazione-ui-guidata-dall-ai.md) le tiene fuori dal file, con una sola eccezione dal 25 dicembre: la foto delle schermate nella mappa del flusso. Ricorda anche che le maschere lavorano sul testo e non proteggono i pixel. L'immagine che D29.2 e D29.3 chiedono è un dato nuovo: formato, peso massimo, posto nel file e controllo dei segreti li scrive D29.2.
6. **L'esplorazione copre tre superfici, ciascuna entro i suoi tetti.** Sono `web`, `webview` e `desktop`; le altre sono rinviate con una lacuna. Per il contenuto web i tetti sono 25 pagine, 300 pressioni più altre 100 sui controlli che una pressione rivela, 900 secondi e profondità 3 (`docs/architecture/steps/07-run-and-observe.md` e `LIMITS` in `daodan/core/dynamic/explore.cjs`). Sul desktop sono 40 pressioni o 240 secondi, il driver preme solo le app Python sotto il registratore e ciò che una pressione rivela resta per una visita successiva (`docs/architecture/services/desktop-windows.md`).

**Cancello che propongo.** I progetti del cancello hanno un nome, scritto nel documento di D31.1; per la mappa del flusso il criterio di D29.2 nomina già Robot Shop e Linkding. Il grafo si apre dal più sintetico al più dettagliato, come nel cancello scritto sopra. Le nature che mostra vengono da un'analisi di Daodan su quei progetti e non da un file di riferimento; una natura senza dati è una lacuna con la causa. Il confronto con il riferimento conta a parte ciò che è giusto, ciò che manca e ciò che è in più. La regola la scrive D31.1 prima della misura e chiede almeno questo: nessuna falsa certezza su ciò che è dichiarato certo, e la parte non esplorata è una lacuna, non un errore. Da un flusso funzionale si arriva ai simboli e da un simbolo si risale ai flussi, con la prova di ogni passo oppure il segno «da provare».

**Scelte tue, decise il 25 dicembre.** Ognuna è scritta anche nella sua scheda. Quando la wave si apre diventano righe DR-D già decise. Nessuna corsa a pagamento parte per queste scelte: ognuna aspetta una tua richiesta.

1. **La mappa si guarda soltanto** (D29.1). Mostra ciò che Daodan ha osservato. D29.4 esce dalla wave ed è parcheggiata. Leggo questa scelta anche come la chiusura dell'alternativa di un file per un editor esterno: se la vuoi tenere, la riapri tu.
2. **Con la foto di ogni schermata, da subito** (D29.2, D29.3). D29.2 scrive formato, peso massimo e posto nel file, e prova che nessun segreto finisce in un'immagine. D29.3 mostra la foto.
3. **Prima la mappa, poi i legami** (D29.3, D31.2). L'ordine è D31.1, D29.1, D29.2, D29.3. D29.3 non aspetta più D31.2, e il legame fra schermate e funzionalità arriva con D31.2: la scheda può partire dopo D31.1 e D20.4, il legame si fa dopo D29.3. I numeri delle attività non cambiano.
4. **Il confronto usa i casi che ci sono** (D31.1, D29.1). D29.1 completa Robot Shop e Linkding in `examples/`. Nessun disegno a mano nuovo, neanche in D31.1. Ho adeguato a questa scelta il testo del cancello di uscita, che prima nominava un riferimento disegnato a mano: se lo vuoi diverso, lo cambi tu.
5. **Il nodo di stato si misura insieme alla mappa** (D29.1, D29.2). È un nodo per ogni stato osservato di una schermata, come un menu aperto. D29.1 scrive prima la regola, D29.2 misura nella corsa che ha già. Se la misura non la supera, il nodo di stato esce da D29.2.
6. **Avvio guidato, poi Daodan esplora da solo** (D29.2). Avvio e accesso delle due app li prepara un copione, sul modello di quello di W4. Le schermate le trova Daodan, e la mappa dichiara che l'avvio era guidato.
7. **La mappa dell'IA si rimisura prima di D31.2.** [D20.4](#69a--d204--rifare-le-due-mappe-con-una-regola-di-decisione) è accettata in W7 e D31.2 la aspetta.

**Che cosa aspetta l'apertura della wave.** Le cinque schede di estensione (D29.2, D31.2, D31.3, D31.4 e D29.3) non hanno ancora file da cambiare, test e livello di prova per criterio (voce C4 del rapporto). I loro criteri non hanno soglie, e quelli di D31.2 e D31.3 dicono «due progetti reali» senza nominarli (C12). All'apertura si scrivono anche il lessico di «livello», «natura» e «lente» (C13), il contratto del filtro di D31.3 (C19), il posto della scheda di D31.4 (C20), limiti e rischi (C23) e ciò che resta fuori (C24). Entrano nei prompt, che il piano scrive quando la wave si apre. Questo elenco non copre tutte le 35 voci: di ciascuna il rapporto dice che cosa chiedeva.

| N. | Attività | Etichetta | Funzione | Viene dopo | Sblocca |
| --- | --- | --- | --- | --- | --- |
| 98 | D31.1 Modello del metagrafo: prospettive, livelli e incroci (nuova) | `daodan-metagrafo` | decisione | D08.3, D20.2 | D29.1, D31.2 |
| 99 | D29.1 Modello della mappa del flusso applicativo (nuova) | `daodan-mappa-flusso` | decisione | D31.1, D11.3, D12.2 | D29.2 |
| 100 | D29.2 Mappa costruita dalle esplorazioni (nuova) | `daodan-mappa-flusso` | estensione | D29.1, D08.3 | D29.3 |
| 101 | D31.2 Livelli logico e dati nello stesso grafo (nuova) | `daodan-metagrafo` | estensione | D31.1, D20.4 | D31.3, D31.4 |
| 102 | D31.3 Filtro per tipo di flusso, incrocio tecnico e funzionale (nuova) | `daodan-metagrafo` | estensione | D31.2 | Nessuna |
| 103 | D31.4 Schede sui nodi, sintetiche e dettagliate (nuova) | `daodan-metagrafo` | estensione | D31.2, D14.2 | Nessuna |
| 104 | D29.3 Mappa del flusso aperta in una tela nell'App (nuova) | `daodan-mappa-flusso` | estensione | D29.2, D13.2 | D29.4 (parcheggiata) |
| 105 | D29.4 Mappa del flusso modificabile e annotata (nuova, parcheggiata) | `daodan-mappa-flusso` | estensione | D29.3, D14.2 | Nessuna |

#### 98 · D31.1 · Scrivere il modello del metagrafo a prospettive e livelli

| Campo | Valore |
| --- | --- |
| Numero | 98 di 110 (dopo il prodotto minimo) |
| Wave | W10 · Metagrafo e mappa del flusso |
| Area | 31 Metagrafo a prospettive e livelli |
| Funzione | Decisione: chiude con una scelta scritta e la misura che la sostiene |
| Risponde alla tua richiesta | metagrafo unico a più prospettive e più livelli di dettaglio |
| Etichette | `daodan-metagrafo`, `w10`, `decisione`, `dopo-mvp`, `nuova` |
| Viene dopo | D08.3 Dal gesto al risultato; D20.2 Recuperare una risposta non valida |
| Sblocca | D29.1, D31.2 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/concepts/map-model.md`
- `daodan/core/app_view.py`
- `daodan/core/system_map.py`
- `daodan/core/system_levels.py`

**Lavoro proposto.** Scrivere in un documento di disegno che cosa manca perché la mappa sia un solo grafo da esplorare. Il modello ha già cinque nature, apertura sul posto, corrispondenze e filtro per natura, ma il grafo dell'App costruisce solo `persone`, `codice` e `fisico`: `logico` e `dati` stanno nella mappa del sistema, i tipi di flusso non filtrano il grafo e le schede stanno in un elenco. Definire i livelli di dettaglio dal più sintetico al più dettagliato, come un flusso funzionale si legge sui nodi tecnici che attraversa e che cosa si vede a ogni livello.

**Da dove viene.** Tua richiesta del 20 dicembre. Il modello attuale è in `docs/concepts/map-model.md`; il limite dei livelli è in `daodan/core/app_view.py` (`SUPPORTED_LEVELS`).

**Revisione del 24 dicembre.** Tre criteri sono aggiunti qui sotto (rilievo R-0010 del registro). Il primo chiede al documento di dire da dove vengono le cinque nature. Oggi le entità e i flussi con un nome stanno nella mappa del sistema, e il grafo dell'App non ne mostra i nodi né costruisce i livelli `logico` e `dati`; nodi di quelle due nature ci sono già anche nell'envelope. Il secondo chiede di decidere come i nodi della mappa del sistema entrano nel grafo. Tre fatti di oggi ne fanno una scelta: una schermata può stare sia nell'envelope sia nella mappa del sistema; un nodo ha un solo genitore; un file sta già nel suo modulo e può realizzare anche nodi della mappa del sistema. D31.2 oggi dà questa decisione per presa. Il terzo chiede di nominare i progetti del cancello e di scrivere, prima della misura, la regola con cui il cancello si giudica.

**Scelta del 25 dicembre.** Il confronto usa i casi che ci sono già. Escono da questa scheda i due disegni a mano e il criterio che li chiedeva: nessun criterio di D31.2, D31.3 e D31.4 li usava. Il riferimento della mappa del flusso lo prepara D29.1 nei casi di `examples/`.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Il documento dice, per ogni natura e ogni livello, quali nodi si vedono, in che cosa si aprono e quali frecce restano
- [ ] Dice come si incrociano un flusso funzionale e i nodi tecnici
- [ ] Ogni scelta aperta è scritta come domanda per te
- [ ] Dice da dove vengono le cinque nature e che cosa mostra il grafo quando la mappa del sistema manca
- [ ] Decide come un nodo della mappa del sistema entra nel grafo quando un file che lo realizza ha già un genitore e può realizzare anche altri nodi, e come envelope e mappa del sistema condividono l'identità di un nodo
- [ ] Nomina i progetti del cancello e scrive, prima della misura, la regola con cui il cancello si giudica

#### 99 · D29.1 · Definire il modello della mappa del flusso applicativo

| Campo | Valore |
| --- | --- |
| Numero | 99 di 110 (dopo il prodotto minimo) |
| Wave | W10 · Metagrafo e mappa del flusso |
| Area | 29 Mappa del flusso applicativo |
| Funzione | Decisione: chiude con una scelta scritta e la misura che la sostiene |
| Risponde alla tua richiesta | mappa del flusso in un editor o visualizzatore tipo FigCraft |
| Etichette | `daodan-mappa-flusso`, `w10`, `decisione`, `dopo-mvp`, `nuova` |
| Viene dopo | D12.2 Finestre cambiate e controlli assenti; D11.3 Gesti e risposte nei due flussi web; D31.1 Modello del metagrafo: prospettive, livelli e incroci |
| Sblocca | D29.2 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/architecture/steps/07-run-and-observe.md`
- `docs/comparison.md`
- `docs/concepts/map-model.md`
- `docs/adr/2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md`
- `daodan/core/visual.py`

**Lavoro proposto.** Dentro il modello del metagrafo di D31.1, come prospettiva `persone` e non come grafo separato, definire schermate, gesti e transizioni a partire da ciò che esiste già: i nodi `schermata` e le frecce `attiva` dell'envelope, e le pressioni con i loro effetti, che il passo 7 conserva in `observed-controls.json`. La mappa si guarda soltanto e sta nel file `.daodan` dell'analisi: decidere che cosa il file conserva in più. Completare i casi Robot Shop e Linkding di `examples/` con le schermate e le frecce fra schermate che il sorgente dichiara, come riferimento. Scrivere la regola con cui D29.2 giudica il nodo di stato. Valutare come forma del flusso le corsie per attore, le fasi e il percorso principale del tipo «Workflow» di Archify (Apache-2.0): lì li scrive un agente e nessuno li osserva, in Daodan verrebbero dalle esplorazioni.

**Una lente del grafo globale, richiesta del proprietario del 24 dicembre.** Il flusso di stati e azioni dell'app sta nello stesso grafo di moduli, servizi e dati, con nodi propri, riconoscibili e collegati a ciò che li realizza: funzionalità (la parte astratta), moduli e sorgente. La lente mostra ingressi, nodi intermedi e arrivi.

Proposta del 24 dicembre, da verificare qui:

- Una schermata si apre nei suoi stati osservati (menu o dialogo aperto) come un modulo si apre nei suoi file, così la vista d'insieme resta leggibile. Oggi nella mappa una pressione entra almeno per queste vie: come freccia `attiva`, se porta a un'altra schermata; come `triggers` dalla schermata al suo gestore, se il gestore è osservato; come ingresso «controllo dell'interfaccia» di un flusso, se l'esplorazione ha individuato la funzione del progetto che il clic chiama; sulla freccia di rotta, che conserva il controllo, se la sua richiesta incontra una rotta dichiarata. Una pressione senza effetto resta in `observed-controls.json`. Lì resta anche il fatto che una pressione rivela altri controlli: nella mappa ne arriva solo `opened_by`.
- Ingresso, intermedio e arrivo sono ruoli dentro un flusso, non tipi di nodo: la stessa schermata può chiudere un flusso e aprirne un altro. Un nodo senza uscite osservate è un arrivo solo con una prova. Altrimenti è un punto non ancora esplorato.
- Le azioni restano frecce, come dice l'[ADR](../../adr/2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md). Il nodo per lo stato è nuovo e chiede di aggiornare l'ADR. L'ADR dà una regola di misura solo per i tipi di freccia, in `benchmarks/ui-flows-auth` con almeno 4 progetti esplorati: per il nodo di stato la regola va scritta prima della misura. Quella misura gira su Modal e questa scheda è senza corsa: la fa D29.2.
- Il grafo dell'App costruisce già le nature di moduli e sorgente, ma il legame dalla pressione al codice manca. Nell'envelope dalla schermata al codice oggi c'è solo `triggers`, verso i suoi gestori e senza il nome del controllo; nella mappa del sistema una `schermata` elenca in `members` i file e i simboli che la realizzano. Le funzionalità della mappa del sistema sono di natura `logico` e arrivano nel grafo con D31.2, che la tela non aspetta; il loro legame con le schermate si aggiunge dopo la tela.
- Restano da decidere quando due stati sono lo stesso e come collegare in generale l'azione al codice. D08.3 l'ha provato su due flussi web con visite guidate: avvii e gesti li dava il driver, e le rotte venivano dai due grafi di riferimento ([web-flows.md](../../../benchmarks/minimum-product/web-flows.md)). Nella quinta misura dell'ADR, l'11 dicembre su quattro progetti esplorati senza guida, nessuna pressione era legata al suo gestore.
- Vie da confrontare prima di aggiungere un nodo. Per lo stato due esistono già e una è nuova: `opened_by`, che oggi sta sulla freccia `attiva`, sull'ingresso osservato e sul controllo della freccia di rotta; una `schermata` dentro una `schermata`, che la mappa del sistema non vieta e l'envelope oggi non scrive; una specie nuova. L'elenco delle specie di nodo è chiuso a 24 (`docs/concepts/map-model.md`) e l'ADR ha respinto una specie per i controlli. Per i ruoli: `entries` ed `effects` dei flussi della mappa del sistema e il tipo di flusso `ui_ux`.

**Da dove viene.** Tue richieste del 20 e del 24 dicembre. I nodi `schermata` li scrive l'envelope (`daodan/core/visual.py`, `_collect_screens`): dalle rotte statiche del passo 6, dalle pagine che il passo 7 esplora (`docs/architecture/steps/07-run-and-observe.md`), dai flussi dell'interfaccia e dai simboli di tipo `schermata`. Di Archify `docs/comparison.md` nomina i diagrammi di architettura, i walkthrough e la deriva dei diagrammi. Corsie, fasi, percorso principale e licenza non sono lì: vengono dalla lettura del repository di Archify al suo commit `93151de4` ([sezione 14](#14-che-cosa-ho-verificato-e-che-cosa-no)).

**Revisione del 24 dicembre.** La review ha corretto qui sopra le frasi sullo stato di oggi e ha aggiunto le vie da confrontare, tre file da avere davanti e due criteri (rilievo R-0011 del registro). «Tipo FigCraft», «il formato del file» e «dove sta il file» venivano dalla richiesta del 20 dicembre: il 24 hai chiesto una lente dello stesso grafo, per capire il flusso e non per progettarlo.

**Scelte del 25 dicembre.**

- **La mappa si guarda soltanto.** Le due frasi sul file per un editor sono uscite dal lavoro e dal criterio. «Tipo FigCraft» resta solo nella riga che riporta la tua richiesta. Nome e descrizione di un nodo si cambiano già oggi a mano, e questo non cambia.
- **Questa attività aspetta D31.1**, che resta la prima della wave: decide come envelope e mappa del sistema condividono l'identità di una schermata.
- **Il riferimento sono i casi Robot Shop e Linkding di `examples/`.** Hanno 8 nodi `schermata` ciascuno e 43 e 28 flussi con ingressi ed effetti, ma poche transizioni: 8 frecce `attiva` fra due schermate in Robot Shop e nessuna in Linkding. Li completa l'agente `reference-intake`, che legge il sorgente e non esegue il progetto. Il limite resta: uno stato osservato non lo può scrivere, quindi questi casi non bastano a giudicare il nodo di stato.
- **Il nodo di stato ha qui la sua regola, scritta prima della corsa di D29.2.** La regola dice su quali progetti si misura e quale esito fa uscire il nodo. Per i tipi di freccia l'ADR chiede almeno 4 progetti esplorati e D29.2 ne apre due: la regola dice se bastano, e perché. Se non bastano, prima della corsa è una domanda per te: aggiungere progetti, oppure lasciare il nodo di stato fuori da D29.2.

Resta una proposta: alla chiusura di questa scheda riscrivere lavoro e criteri di D29.2 e D29.3 con ciò che la specifica decide su stati e ruoli, e dire che cosa si apre da un file `.daodan` senza sorgenti.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra: le scelte del 25 dicembre sono decise, il resto è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Una specifica dice che cosa è una schermata, quando due schermate sono la stessa, che cosa porta una freccia e che cosa il file `.daodan` conserva in più
- [ ] I casi Robot Shop e Linkding di `examples/` hanno le schermate e le frecce fra schermate che il sorgente dichiara, ognuna con la sua riga del sorgente
- [ ] Ogni punto dell'elenco «Proposta del 24 dicembre» è deciso oppure scritto come domanda per te
- [ ] Per stati e ruoli la specifica confronta le vie che esistono già e dice quale prova fa di un nodo un arrivo
- [ ] La regola che giudica il nodo di stato è scritta prima della corsa di D29.2, con i progetti su cui si misura e l'esito che lo fa uscire

#### 100 · D29.2 · Costruire la mappa del flusso dalle esplorazioni

| Campo | Valore |
| --- | --- |
| Numero | 100 di 110 (dopo il prodotto minimo) |
| Wave | W10 · Metagrafo e mappa del flusso |
| Area | 29 Mappa del flusso applicativo |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | mappa del flusso in un editor o visualizzatore tipo FigCraft |
| Etichette | `daodan-mappa-flusso`, `w10`, `estensione`, `dopo-mvp`, `modal-su-richiesta`, `nuova` |
| Viene dopo | D08.3 Dal gesto al risultato; D29.1 Modello della mappa del flusso applicativo |
| Sblocca | D29.3 |
| Corsa a pagamento | Possibile: i test con Kiri vero girano su Modal, solo su tua richiesta |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**Lavoro proposto.** Un copione prepara avvio e accesso di Robot Shop e Linkding, poi l'esploratore trova da solo le schermate. Per ogni schermata osservata salvare immagine, controlli e ingresso. Per ogni gesto salvare la freccia verso la schermata raggiunta, con le funzioni eseguite. Nella stessa corsa misurare il nodo di stato con la regola di D29.1.

**Da dove viene.** Tua richiesta del 20 dicembre.

**Revisione del 24 dicembre.** Una parte di questo lavoro esiste già: il nodo `schermata` e la freccia `attiva` verso la schermata raggiunta, con nome, ruolo ed evento del controllo e, dove c'è, `opened_by`. Sono nuovi l'immagine, i controlli salvati nel file, l'ingresso come dato della schermata e le funzioni eseguite scritte sulla freccia. Ciò che una pressione esegue il passo 7 lo conserva già in `observed-controls.json`, e dalla schermata al codice oggi c'è solo `triggers`, verso il gestore riconosciuto. Nella quinta misura dell'[ADR](../../adr/2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md), l'11 dicembre su quattro progetti esplorati, nessuna pressione era legata al suo gestore. Lo stesso ADR tiene fuori dal file una pressione senza effetto e ha respinto una specie per i controlli.

Con l'analisi ordinaria del 22 dicembre non sono partiti né il negozio di Robot Shop né il servizio dei segnalibri di Linkding, di cui è stato esplorato solo il sito della documentazione ([web-starts.md](../../../benchmarks/minimum-product/web-starts.md)). Un avvio ordinario non ha ancora un'attività.

**Scelte del 25 dicembre.**

- **Avvio guidato, poi esplorazione da sola.** Avvio e accesso li prepara un copione, sul modello di quello di W4. Per Robot Shop quello di W4 non basta: avvia solo catalogo, utenti e carrello, con un carrello anonimo. Per passare da «Shipping information» a «Review your order» serve anche la spedizione, la cui immagine base il 22 dicembre non si è risolta: il copione la aggiunge, oppure ciò che manca è una lacuna con la causa. In W4 il driver dava anche i gesti, e le rotte venivano dai casi di riferimento ([web-flows.md](../../../benchmarks/minimum-product/web-flows.md)): qui schermate e gesti li trova Daodan. La mappa dichiara che l'avvio era guidato, e il risultato non dice nulla sull'avvio ordinario. Su queste due app l'esplorazione dopo un avvio guidato non risulta ancora provata.
- **Con la foto di ogni schermata.** L'esploratore oggi non cattura immagini, il file `.daodan` non ne conserva e le maschere lavorano sul testo, non sui pixel. Prima del codice la scheda scrive in un ADR formato, peso massimo, posto nel file e come si evita un segreto in un'immagine. Se cambia lo schema del file, la versione del formato sale e i `.daodan` scritti prima sono rifiutati ([ADR](../../adr/2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)).
- **Il nodo di stato si misura qui**, su Modal e su tua richiesta, con la regola che D29.1 scrive prima. Se non la supera, esce da questa scheda e la mappa resta con le sole schermate.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra: le scelte del 25 dicembre sono decise, il resto è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Su Robot Shop e Linkding la mappa generata è confrontata con il riferimento di D29.1: schermate e frecce giuste, mancanti e in più sono contate
- [ ] Una schermata non raggiunta è una lacuna con la causa
- [ ] Ogni schermata osservata ha la sua foto nel file, entro il peso massimo scritto prima; una foto che manca è una lacuna con la causa
- [ ] Nessun segreto finisce in un'immagine, con un test
- [ ] La mappa dichiara che avvio e accesso erano guidati; schermate e gesti li ha trovati l'esploratore
- [ ] Il nodo di stato è misurato con la regola di D29.1 e resta solo se la supera

#### 101 · D31.2 · Portare i livelli logico e dati nel grafo dell'App

| Campo | Valore |
| --- | --- |
| Numero | 101 di 110 (dopo il prodotto minimo) |
| Wave | W10 · Metagrafo e mappa del flusso |
| Area | 31 Metagrafo a prospettive e livelli |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | metagrafo unico a più prospettive e più livelli di dettaglio |
| Etichette | `daodan-metagrafo`, `w10`, `estensione`, `dopo-mvp`, `nuova` |
| Viene dopo | D20.4 Rifare le due mappe con una regola di decisione; D31.1 Modello del metagrafo: prospettive, livelli e incroci |
| Sblocca | D31.3, D31.4 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/concepts/map-model.md`
- `daodan/core/system_levels.py`

**Lavoro proposto.** Far costruire al servizio della mappa anche le nature `logico` e `dati`, con i nodi della mappa del sistema (funzionalità, servizi, entità) nello stesso grafo dei moduli. Un nodo logico si apre in ciò che lo realizza, con le corrispondenze che il modello ha già. Collegare le schermate della mappa del flusso alle funzionalità. Vista e filtro restano calcolati in un solo punto, sul servizio.

**Da dove viene.** `docs/concepts/map-model.md` («Natures», «Depth», «Correspondences») e `daodan/core/system_levels.py`.

**Revisione del 24 dicembre.** Il lavoro proposto qui sopra dà per presa la decisione che un criterio nuovo di D31.1 chiede: come un nodo della mappa del sistema entra nel grafo.

**Scelte del 25 dicembre.** Questa attività aspetta [D20.4](#69a--d204--rifare-le-due-mappe-con-una-regola-di-decisione), che rifà la misura di D20.3 sui riferimenti di oggi. La mappa del flusso non la aspetta più: D29.3 può aprire la tela prima, e il legame fra una schermata e le sue funzionalità si aggiunge qui, dopo D29.3. Il resto della scheda può partire prima; la scheda si chiude solo con quel legame.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra: le scelte del 25 dicembre sono decise, il resto è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Su due progetti reali il grafo mostra le cinque nature, e un nodo logico si apre nei file e nei simboli che lo realizzano
- [ ] Con le sole nature di oggi la vista è identica a prima
- [ ] Un nodo senza prova resta dichiarato, oppure è una lacuna con la causa
- [ ] Da una schermata si arriva alle funzionalità collegate e da una funzionalità alle sue schermate; un legame che manca è una lacuna con la causa

#### 102 · D31.3 · Filtrare il grafo per tipo di flusso e incrociare tecnico e funzionale

| Campo | Valore |
| --- | --- |
| Numero | 102 di 110 (dopo il prodotto minimo) |
| Wave | W10 · Metagrafo e mappa del flusso |
| Area | 31 Metagrafo a prospettive e livelli |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | metagrafo unico a più prospettive e più livelli di dettaglio |
| Etichette | `daodan-metagrafo`, `w10`, `estensione`, `dopo-mvp`, `nuova` |
| Viene dopo | D31.2 Livelli logico e dati nello stesso grafo |
| Sblocca | Nessuna |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/concepts/map-model.md`
- `daodan/core/system_map.py`

**Lavoro proposto.** Aggiungere al filtro i tipi di flusso della mappa del sistema (`funzionale`, `operativo`, `tecnico`, `dati` e gli altri). Scelto un flusso con un nome, il grafo accende i nodi che attraversa a ogni livello aperto, e da un nodo tecnico si vedono i flussi funzionali che lo usano. Il flusso si segue passo per passo anche attraverso i gruppi chiusi, come già fa la vista di un flusso.

**Da dove viene.** `docs/concepts/map-model.md` («Flows», «Nature filter», «Following a flow across groups») e `daodan/core/system_map.py` (`FLOW_TYPES`).

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Su due progetti reali, da un flusso funzionale si arriva ai simboli che lo realizzano e da un simbolo si risale ai flussi che lo attraversano, con la prova di ogni passo
- [ ] Un tratto senza prova è segnato come da provare
- [ ] Il tempo di risposta della vista è misurato sul progetto più denso

#### 103 · D31.4 · Mostrare le schede sui nodi a ogni livello di dettaglio

| Campo | Valore |
| --- | --- |
| Numero | 103 di 110 (dopo il prodotto minimo) |
| Wave | W10 · Metagrafo e mappa del flusso |
| Area | 31 Metagrafo a prospettive e livelli |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | metagrafo unico a più prospettive e più livelli di dettaglio |
| Etichette | `daodan-metagrafo`, `w10`, `estensione`, `dopo-mvp`, `nuova` |
| Viene dopo | D14.2 Conflitti, note e fonti dopo una nuova analisi; D31.2 Livelli logico e dati nello stesso grafo |
| Sblocca | Nessuna |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/overview/surfaces.md`
- `docs/concepts/map-model.md`

**Lavoro proposto.** Portare sul nodo la sua scheda: una riga di sintesi quando il nodo è chiuso, la scheda intera quando è aperto, con la data e chi l'ha scritta o confermata. Vale per le schede legate ai simboli e per i nodi, i flussi e le aree della mappa del sistema. Solo componenti di Sigrid: ciò che manca si aggiunge a Sigrid, generico.

**Da dove viene.** `docs/overview/surfaces.md` («Read a project's history», le schede) e `docs/concepts/map-model.md` («Compact view»).

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Ogni nodo con una scheda la mostra ai due livelli, e da lì si arriva alla sua cronologia
- [ ] Una scheda il cui simbolo è cambiato è segnata come da rivedere
- [ ] Nessun segreto compare in una scheda

#### 104 · D29.3 · Aprire la mappa del flusso in una tela nell'App

| Campo | Valore |
| --- | --- |
| Numero | 104 di 110 (dopo il prodotto minimo) |
| Wave | W10 · Metagrafo e mappa del flusso |
| Area | 29 Mappa del flusso applicativo |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | mappa del flusso in un editor o visualizzatore tipo FigCraft |
| Etichette | `daodan-mappa-flusso`, `w10`, `estensione`, `dopo-mvp`, `nuova` |
| Viene dopo | D13.2 Recupero quando il grafo supera il limite; D29.2 Mappa costruita dalle esplorazioni |
| Sblocca | D29.4 (parcheggiata) |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `AGENTS.md`

**Lavoro proposto.** Mostrare le schermate come riquadri e i gesti come frecce sulla stessa tela del metagrafo, con gli stessi livelli e lo stesso filtro e con i soli componenti di Sigrid. La mappa si guarda soltanto: ogni riquadro mostra la foto della schermata e da una freccia si apre la prova del passo.

**Antidraw, valutato il 24 dicembre.** È un riferimento per l'esperienza della tela, non la base della vista. Ho letto nel sorgente la sua tela e il suo formato, senza eseguirlo; la review dello stesso giorno non l'ha ricontrollato. [Antidraw](https://github.com/AntidrawHQ/antidraw) (MIT, 0.0.27-alpha, solo macOS) è un'app Electron: ogni riquadro è un componente React del suo spazio di lavoro. Il suo [`canvas.json`](https://github.com/AntidrawHQ/antidraw/blob/v0.0.27-alpha/packages/shell/src/renderer/canvas/canvas-file.ts) versione 1 conserva nomi dei componenti, posizioni e misure, senza frecce né prove. Qui servono invece schermate osservate nelle app che Daodan esplora e leggibili da un file `.daodan`. Oggi l'esplorazione copre le superfici `web`, `webview` e `desktop`. La base proposta resta `GraphCanvas` di Sigrid, già usata dall'App. In Sigrid 0.0.73 un suo nodo mostra solo un'immagine di 16 px. Sigrid ha già la scheda `details` del nodo scelto, che accetta contenuto dell'app, e la primitiva `Picture`: un nodo con l'anteprima della schermata si aggiunge a Sigrid, in forma generica, solo se queste parti non bastano. Sigrid Canvas, ispirata ad Antidraw, è una pagina dello showcase: il pacchetto non la esporta come componente; di Canvas distribuisce il comando `sigrid-canvas-mcp` e la guida `docs/design-canvas.md`. Il proprietario ha confermato lo stesso giorno che la vista serve a capire il flusso di un'app, non a progettarlo: un'esportazione verso Antidraw resta fuori.

**Da dove viene.** Tua richiesta del 20 dicembre; regola «Un solo aspetto per tutta la suite» di `AGENTS.md`.

**Revisione del 24 dicembre.** La review ha corretto il paragrafo su Antidraw qui sopra: come è stato valutato, quali superfici Daodan esplora e che cosa Sigrid ha già. Punto di partenza: le schermate sono già nodi sul grafo dell'App e una freccia si può già selezionare. Questa attività aggiunge ciò che D29.1 decide su stati, ruoli e legami, e la prova del passo. Oggi il file `.daodan` conserva, per ogni freccia `attiva`, nome, ruolo ed evento del controllo e, dove c'è, `opened_by`. Non ha una prova collegata: il record completo di una pressione resta in `observed-controls.json`, e nessuna scheda dice che cosa si apre da un file senza sorgenti. Un nodo con l'anteprima, se serve, chiede una modifica in Sigrid, la sua release e il pin in Daodan prima del lavoro nel viewer, e questa catena non è in «Viene dopo».

**Scelte del 25 dicembre.**

- **La tela mostra la foto di ogni schermata nel suo riquadro**, quella che D29.2 salva nel file, perché si riconosca a colpo d'occhio. In Sigrid 0.0.73 un nodo mostra solo un'immagine di 16 px e la scheda `details` si vede per il nodo scelto. Se all'apertura è ancora così, il nodo con l'anteprima si aggiunge prima a Sigrid, in forma generica.
- **La tela non aspetta D31.2.** Si apre con le nature che il grafo dell'App ha già, e i legami con le funzionalità arrivano con D31.2. Il lavoro proposto chiede la stessa tela del metagrafo, con gli stessi livelli e lo stesso filtro. Che solo quei legami chiedano D31.2 è una deduzione della review: si verifica all'apertura di questa scheda.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra: le scelte del 25 dicembre sono decise, il resto è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] La tela si apre da un file `.daodan` senza i sorgenti
- [ ] Da ogni freccia si arriva alla prova e si torna alla stessa posizione
- [ ] La tela mostra la foto di ogni schermata, o la causa se manca, e dichiara quando l'avvio era guidato
- [ ] Ciò che manca a Sigrid è aggiunto a Sigrid, generico

#### 105 · D29.4 · Modificare e annotare la mappa del flusso

| Campo | Valore |
| --- | --- |
| Numero | 105 di 110 (dopo il prodotto minimo) |
| Wave | W10 · Metagrafo e mappa del flusso |
| Area | 29 Mappa del flusso applicativo |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | mappa del flusso in un editor o visualizzatore tipo FigCraft |
| Etichette | `daodan-mappa-flusso`, `w10`, `estensione`, `dopo-mvp`, `nuova` |
| Viene dopo | D14.2 Conflitti, note e fonti dopo una nuova analisi; D29.3 Mappa del flusso aperta in una tela nell'App |
| Sblocca | Nessuna |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Esito | Parcheggiata il 25 dicembre 2026: hai scelto una mappa solo da guardare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**Lavoro proposto.** Rinominare schermate, unire doppioni, aggiungere note e flussi con un nome. Conservare le modifiche dopo una nuova analisi.

**Da dove viene.** Tua richiesta del 20 dicembre.

**Revisione del 24 dicembre.** Una parte esiste già: nome e descrizione di un nodo si cambiano a mano e restano nel file `.daodan` dopo una nuova analisi, con il conflitto visibile (D14.2, chiusa il 22 dicembre). «Unire doppioni» dipende dalla regola d'identità che D29.1 deve scrivere. Oggi la chiave di una schermata, dentro la sua applicazione, è il percorso della sua pagina, senza query né frammento, quando viene da una rotta o da una pagina esplorata, ed è il suo file quando viene da un flusso dell'interfaccia o da un simbolo. Le due forme non si confrontano fra loro.

**Scelta del 25 dicembre.** La mappa si guarda soltanto: questa attività esce dalla wave e resta scritta qui. Si riapre solo se chiedi di modificare la mappa.

**Prompt.** Nessuno, finché l'attività è parcheggiata.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Dopo una nuova analisi le modifiche valide restano e quelle su schermate scomparse sono segnalate
- [ ] Ciò che è scritto a mano è distinto da ciò che è osservato

### W11 · Guida finale e spiegazione dei rilievi

W11 trasforma ciò che Daodan sa del progetto in una guida che si legge, in una spiegazione per ogni rilievo del revisore e in una documentazione finale che si esporta.

**Cancello di uscita.** Da un file `.daodan` si apre la guida. Ogni rilievo della review ha la sua spiegazione con le fonti. La documentazione finale si esporta senza segreti e si apre senza Daodan.

Nel repository la guida è una proposta con specifica e piano (`docs/specs/proposed/guida-e-review.md`, `docs/plans/guida-e-review.md`). D26.3 apre la spiegazione su un rilievo alla volta, per ciascun rilievo del rapporto: è la tua richiesta di spiegare ogni errore trovato dal revisore.

**Revisione del 24 dicembre.** Nessuna attività di W11 è partita. W11 non dipende né da W9 né da W10. Tre fatti la cambiano.

1. **I due file di riferimento esistono, come bozze.** `examples/robot-shop/robot-shop.daodan` (43 flussi, 239 passi) e `examples/linkding/linkding.daodan` (28 flussi, 156 passi) sono generati da `project_files.py` dal JSON del caso, in stato «draft, not confirmed by the owner». Ogni arco è `dichiarato`, ogni prova è una riga di sorgente, nessun flusso ha una scheda. Le prove osservate di W4 stanno in `benchmarks/minimum-product/results/web-flows.jsonl`, fuori dal file.
2. **Con un profilo il passo 8 scrive già le schede** (`flow-cards.json` e `cards.sqlite`). La guida parte da lì.
3. **L’esportazione dipende da tre attività**, non da una: D26.2, D26.3 e D16.2. Il registro e le tabelle ora lo dicono.

**Cancello che propongo.** La guida si apre dal file `.daodan` di due progetti reali, e ogni passo mostra la sua prova oppure dice che manca. Su due rapporti di review con rilievi provati e contestati, ogni rilievo che la persona apre ha la spiegazione con le fonti, salvata sulla revisione e riaperta senza rigenerarla. Il benchmark riporta quanti rilievi sono spiegati, e tempo e token per rilievo quando il motore li riporta. La documentazione finale si apre senza Daodan e passa il controllo dei segreti di D16.2 su un progetto con segreti di prova. Nei rapporti di `typer` i rilievi vanno da 25 a 95 per rapporto: il costo si dichiara su quei numeri.

**Scelte tue prima che la wave parta.** Confermare i due file di riferimento, oggi bozze. L’ordine fra W8, W9, W11 e W10.

| N. | Attività | Etichetta | Funzione | Viene dopo | Sblocca |
| --- | --- | --- | --- | --- | --- |
| 106 | D26.1 Lettura locale di un flusso salvato | `daodan-guida-mxplain` | estensione | Nessuna | D26.2 |
| 107 | D26.2 Ripresa della stesura della guida | `daodan-guida-mxplain` | estensione | D26.1, D14.2 | D26.3, D26.5 |
| 108 | D26.3 Spiegare un singolo rilievo con Mxplain | `daodan-guida-mxplain` | estensione | D26.2 | D26.4, D26.5 |
| 109 | D26.4 Conservare e riesaminare le decisioni di review | `daodan-guida-mxplain` | estensione | D26.3 | Nessuna |
| 110 | D26.5 Guida esportata come documentazione finale (nuova) | `daodan-guida-mxplain` | estensione | D26.2, D26.3, D16.2 | Nessuna |

#### 106 · D26.1 · Realizzare la lettura locale di un flusso salvato

| Campo | Valore |
| --- | --- |
| Numero | 106 di 110 (dopo il prodotto minimo) |
| Wave | W11 · Guida finale e spiegazione dei rilievi |
| Area | 26 Guida del progetto e Mxplain |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | creazione della documentazione finale |
| Etichette | `daodan-guida-mxplain`, `w11`, `estensione`, `dopo-mvp` |
| Viene dopo | Nessuna |
| Sblocca | D26.2 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 1, priorità Low |

**Revisione del 24 dicembre.** Il punto di partenza sono i due file di riferimento del blocco qui sopra, bozze da confermare. Criteri che propongo:

- `benchmarks/project-guide/` esiste, con la regola scritta prima della misura
- Aprire una prova e tornare indietro riporta alla stessa posizione
- La guida dice per ogni passo se la prova è dichiarata o osservata, e le conta
- La stessa lettura è ripetuta sul file di un’analisi reale

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Da un file portabile si apre la prova di un passaggio e si torna alla stessa posizione della guida
- [ ] Le parti senza prova sono esplicite

**Scheda originale del foglio Jira.** Titolo: Realizzare la lettura locale di un flusso salvato. Bloccata da: Nessuno. Sblocca: D26.2.

- Lavoro richiesto: Comporre la guida da grafo, flussi e schede già presenti. Provare Robot Shop e Linkding senza motore IA.
- Criteri di accettazione: Da un file portabile si apre la prova di un passaggio e si torna alla stessa posizione della guida. Le parti senza prova sono esplicite.

#### 107 · D26.2 · Consentire la ripresa della stesura della guida

| Campo | Valore |
| --- | --- |
| Numero | 107 di 110 (dopo il prodotto minimo) |
| Wave | W11 · Guida finale e spiegazione dei rilievi |
| Area | 26 Guida del progetto e Mxplain |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | creazione della documentazione finale |
| Etichette | `daodan-guida-mxplain`, `w11`, `estensione`, `dopo-mvp` |
| Viene dopo | D14.2 Conflitti, note e fonti dopo una nuova analisi: serve «gestione di modifiche e conflitti»; D26.1 Lettura locale di un flusso salvato: serve «navigazione e fonti della guida» |
| Sblocca | D26.3, D26.5 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 3, priorità Low |

**Revisione del 24 dicembre.** Va provato che una nuova analisi non chiude i record della guida (`_delta`). Il 22 dicembre, con il limite a 16.384 token, nessuna delle cinque prime richieste del pianificatore ha avuto risposta: la stesura dichiara il limite di ogni sezione prima di partire.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Dopo interruzione e ripresa le sezioni valide rimangono identiche
- [ ] Le sezioni superate indicano la fonte cambiata

**Scheda originale del foglio Jira.** Titolo: Consentire la ripresa della stesura della guida. Bloccata da: D26.1, D14.2. Sblocca: D26.3.

- Lavoro richiesto: Associare le sezioni alle fonti della revisione. Aggiornare le sole sezioni interessate da modifiche e preservare le note manuali.
- Criteri di accettazione: Dopo interruzione e ripresa le sezioni valide rimangono identiche. Le sezioni superate indicano la fonte cambiata.

#### 108 · D26.3 · Spiegare un singolo rilievo con Mxplain

| Campo | Valore |
| --- | --- |
| Numero | 108 di 110 (dopo il prodotto minimo) |
| Wave | W11 · Guida finale e spiegazione dei rilievi |
| Area | 26 Guida del progetto e Mxplain |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | spiegazione di ogni errore trovato dal revisore |
| Etichette | `daodan-guida-mxplain`, `w11`, `estensione`, `dopo-mvp` |
| Viene dopo | D26.2 Ripresa della stesura della guida: serve «salvataggio e ripresa delle sezioni» |
| Sblocca | D26.4, D26.5 |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 4, priorità Low |

**Revisione del 24 dicembre.** La dipendenza da D26.2 resta. L’importazione e la lettura di un rilievo possono partire dopo D26.1, su due rapporti sintetici; la spiegazione con Mxplain aspetta il salvataggio di D26.2.

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Il lettore distingue fatto, valutazione e dubbio
- [ ] La spiegazione si riapre sulla stessa revisione e non rigenera l’intero rapporto

**Scheda originale del foglio Jira.** Titolo: Spiegare un singolo rilievo con Mxplain. Bloccata da: D26.2. Sblocca: D26.4.

- Lavoro richiesto: Importare un rapporto con rilievi provati e contestati. Aprire una spiegazione legata a un solo rilievo e alle sue fonti.
- Criteri di accettazione: Il lettore distingue fatto, valutazione e dubbio. La spiegazione si riapre sulla stessa revisione e non rigenera l’intero rapporto.

#### 109 · D26.4 · Conservare e riesaminare le decisioni di review

| Campo | Valore |
| --- | --- |
| Numero | 109 di 110 (dopo il prodotto minimo) |
| Wave | W11 · Guida finale e spiegazione dei rilievi |
| Area | 26 Guida del progetto e Mxplain |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | spiegazione di ogni errore trovato dal revisore |
| Etichette | `daodan-guida-mxplain`, `w11`, `estensione`, `dopo-mvp` |
| Viene dopo | D26.3 Spiegare un singolo rilievo con Mxplain: serve «rilievo persistente e collegato alle fonti» |
| Sblocca | Nessuna |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | Sì: livello 5, priorità Low |

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale la scheda del foglio Jira qui sotto.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Riaprendo il progetto si vedono la decisione attuale e quelle precedenti
- [ ] Una modifica estranea non invalida la decisione

**Scheda originale del foglio Jira.** Titolo: Conservare e riesaminare le decisioni di review. Bloccata da: D26.3. Sblocca: Nessuna.

- Lavoro richiesto: Registrare scelta, autore, motivazione e prove per il rilievo. Segnalare le decisioni da riesaminare dopo una modifica pertinente.
- Criteri di accettazione: Riaprendo il progetto si vedono la decisione attuale e quelle precedenti. Una modifica estranea non invalida la decisione.

#### 110 · D26.5 · Esportare la guida come documentazione finale del progetto

| Campo | Valore |
| --- | --- |
| Numero | 110 di 110 (dopo il prodotto minimo) |
| Wave | W11 · Guida finale e spiegazione dei rilievi |
| Area | 26 Guida del progetto e Mxplain |
| Funzione | Estensione: aggiunge una capacità nuova |
| Risponde alla tua richiesta | creazione della documentazione finale |
| Etichette | `daodan-guida-mxplain`, `w11`, `estensione`, `dopo-mvp`, `nuova` |
| Viene dopo | D26.2 Ripresa della stesura della guida; D26.3 Spiegare un singolo rilievo con Mxplain; D16.2 Formati scoperti nei canali protetti |
| Sblocca | Nessuna |
| Corsa a pagamento | No |
| Stato al 20 dicembre | Da fare. |
| Nel foglio Jira | No: attività nuova, aggiunta il 20 dicembre su tua richiesta |

**File da avere davanti** (esistono su `develop`):

- `docs/specs/proposed/guida-e-review.md`

**Lavoro proposto.** Produrre dalla guida un documento autonomo del progetto, con le fonti di ogni sezione e i rilievi spiegati.

**Da dove viene.** `docs/specs/proposed/guida-e-review.md` (esportazione facoltativa).

**Revisione del 24 dicembre.** L’esportazione dell’intera guida è la tua richiesta del 20 dicembre, e la specifica si aggiorna nella stessa attività. Criteri che propongo:

- La documentazione esportata si apre senza Daodan
- Passa il controllo dei segreti di D16.2 su un progetto con segreti di prova
- Contiene le spiegazioni dei rilievi salvate in D26.3

**Prompt.** Si scrive quando la wave si apre, con i numeri misurati in W1–W5: scriverlo oggi vorrebbe dire inventare il contesto. Fino ad allora vale il lavoro proposto qui sopra, che è una mia proposta da confermare.

**Fatto quando** (i punti diventano i passi dell'attività in Ethel):

- [ ] Il documento si apre senza Daodan
- [ ] Ogni sezione cita la sua fonte, le parti senza prova sono esplicite e nessun segreto compare

### Android

Hai nominato Android tra le tecnologie «in essere». Oggi Daodan legge il codice Kotlin e Java (copertura dichiarata 80%), ma l’esecuzione di un’app Android è allo 0% in `docs/technology-support.md`: non c’è un emulatore dentro Kiri. Per questo Android entra nel prodotto minimo solo come lettura statica (moduli, chiamate, ingressi, dipendenze) e l’esecuzione sta in D27.1, D27.4, D27.2 e D27.3, in W9.

Il passo è descritto in `docs/backlog.md` («Superfici differite»): un emulatore senza finestra dentro il container. Chiede `/dev/kvm` esposto dal motore e il tuo consenso per i termini dell’SDK e circa 4 GB di download. Dove `/dev/kvm` manca resta la lacuna `kvm_unavailable`.

**Revisione del 24 dicembre.** Non propongo più di portare l’esecuzione Android dentro il prodotto minimo: W3 è aperta, la disponibilità di `/dev/kvm` su Modal, in WSL 2 e su Linux nativo non è mai stata misurata (`docs/backlog.md` la elenca fra le misure da fare) e la stima di due o tre settimane non ha una misura sotto. Si può anticipare solo la sonda: le due prove senza costo su Linux nativo e WSL 2, e quella su Modal su tua richiesta. Con quei tre esiti D27.1 sceglie su un numero.

### Che cosa può anticipare

Al 24 dicembre delle attività che non dipendono dal prodotto minimo restano queste. D19.1 e D21.1 sono fatte con la [PR #162](https://github.com/acaprino/daodan/pull/162). D17.1 aspetta la tua risposta sulla prova indipendente. D19.2, D19.3, D20.3 e D22.1 sono state chiuse in anticipo.

Per W9 e W11 tre preparazioni non chiedono corse a pagamento e non toccano `daodan/`:

1. `benchmarks/project-guide/` per D26.1, sui due file di riferimento in bozza, che devi ancora confermare.
2. Le due sonde senza costo su `/dev/kvm` e il conteggio dei progetti per piattaforma, per D27.1.
3. Il censimento per famiglia di finestre, per D12.3.

D17.4 non dipende più da D17.2 e può partire quando vuoi. W10 qui non è contata: l'ha rivista una review separata dello stesso giorno, e ciò che aspetta l'apertura della wave è nel [blocco di W10](#w10--metagrafo-e-mappa-del-flusso).

## 13. Che cosa cambia rispetto al foglio Jira

- Tredici attività nuove: D04.5, D04.6, D07.5, D07.6, D07.7, D07.8, D08.4, D10.3 e D28.1–D28.5.
- Quattro dipendenze aggiunte: D07.3 aspetta D04.5, perché il pilota contiene monorepo pnpm. D07.4 aspetta le correzioni D07.5–D07.8 e D10.3. D11.1 aspetta D07.7. D09.2 aspetta la decisione DR-D17.
- Le priorità del foglio non servono più all’ordine: decide la wave. Dentro una wave parte prima ciò che non dipende da nulla.

- Quindici attività aggiunte il 20 dicembre su tua richiesta, tutte dopo il prodotto minimo: D09.4, D09.5, D12.3, D17.4, D22.4, D25.4, D26.5, D27.3, D29.1–D29.4 e D30.1–D30.3. Due aree nuove: 29 Mappa del flusso applicativo e 30 Analisi white-hat. L'ex W8 è divisa in quattro: W8, W9, W10 e W11.
- Quattro attività per il metagrafo aggiunte il 20 dicembre su tua richiesta, in W10: D31.1–D31.4, nell'area nuova 31 Metagrafo a prospettive e livelli. La mappa del flusso (D29.1–D29.4) passa da W9 a W10 e diventa una prospettiva del metagrafo. La guida (D26.1–D26.5) passa da W10 a W11.
- Quattro attività di intake aggiunte il 20 dicembre su tua richiesta, in W9: D12.4, D12.5, D22.5 e D27.4. Portano nel piano le misure M1–M5 e i progetti che l'intake del repository lascia «da valutare». D12.1 e D12.2 dicono ora da dove partono dopo la pull request 133.
- Due attività nate dalla misura del passo 4 (pull request 134), nel prodotto minimo: D04.7 con i tre difetti che ricorrono in due casi e D04.8 con cinque domande di contratto. D04.1 è chiusa.
- D03.2 ha sette sotto-attività nate dall'esito di D03.1. Le altre attività si dividono allo stesso modo quando la loro misura esiste: dividerle prima vorrebbe dire inventare i casi.
- DR-D12 non è più aperta: l'ha chiusa l'ADR del 14 dicembre.

## 14. Che cosa ho verificato e che cosa no

Verificato:

- I prompt del prodotto minimo hanno tutti obiettivo, lavoro, criterio di completamento e forma del rapporto finale.
- I percorsi di file citati nei prompt esistono su `develop`, tranne tre che le attività stesse devono creare.
- La sequenza intera non mette mai un'attività prima di una da cui dipende.
- I conteggi di `matrix.json` che D03.2 cita li ho ricontati sul file.
- Le domande delle 23 decisioni sono copiate dal rapporto della deep review.

Non verificato:

- Nessun prompt è stato provato in una sessione vera, tranne D03.1, che hai lanciato tu. Non ho prove che le cinque aggiunte a D03.2a migliorino il tuo testo.
- Le durate delle wave sono una mia stima, non una misura.
- Della misura di D04.1 ho letto il README del benchmark, il rapporto e le cause su `develop`: non l'ho rifatta e non ho aperto le 97 correzioni al corpus. Della correzione di D04.2 ho letto il commit e il suo test e ho visto Verify verde su `develop`.
- D04.7 e D04.8 sono mie proposte, scritte dalle cause della misura: i loro prompt non sono stati provati.
- Della misura di Senior Review (pull request 136) ho letto il README del benchmark: il caso sta fuori dal repository e non l'ho visto.
- Niente è stato compilato, provato o lanciato su Modal per scrivere questo piano, tranne la prova in Kiri del 24 dicembre per D30.1.
- Le 23 attività aggiunte il 20 dicembre sono mie proposte, scritte dai documenti del repository. Di Decepticon e di ARTEX ho letto il 24 dicembre documentazione, avvisi di sicurezza e articoli: non li ho provati. La prova in Kiri dello stesso giorno usa container innocui al loro posto.
- Dell'intake degli strumenti UI ho letto i documenti su `develop` e la pull request 133: non ho rifatto nessuna misura e non ho provato nessuno dei progetti. Di Archify ho letto README, riferimento degli schemi e un esempio di workflow al commit `93151de4`.
- Del metagrafo ho letto il modello su `develop` (`docs/concepts/map-model.md`) e il limite dei livelli in `daodan/core/app_view.py`: non ho aperto l'App.

I passi «Fatto quando» sono ricavati in automatico dal criterio di completamento di ogni prompt, spezzato alle pause: qualcuno è lungo.

**Revisione del 24 dicembre.**

Verificato:

- Gli esiti di W0, W1, W2, W3 e W4 sono stati riletti su `develop` a `9f2a6f36` da sei lettori indipendenti, contro codice, test e misure.
- Ognuna delle 55 proposte di modifica è passata da un secondo lettore che ha provato a smentirla: 54 sono entrate nella versione corretta, una com’era, nessuna è stata scartata.
- I link nuovi a benchmark, ADR e specifiche puntano a file e intestazioni che esistono.
- `registro.py controlla` passa sul registro con il giro 116.

Non verificato:

- Niente è stato compilato, provato o lanciato su Modal per questa revisione.
- La classificazione dei 17 obiettivi aperti del pilota è una lettura dei record salvati: D07.9 la verifica riga per riga.
- I costi sono ordini di grandezza presi da corse passate, non preventivi.
- I criteri proposti nelle schede dopo il prodotto minimo non sono nel registro: entrano quando la wave si apre e li confermi. Fanno eccezione i cinque criteri che la review di W10 ha aggiunto a D31.1 e D29.1 con la tua scelta del 24 dicembre, nel registro dal giro 116 (R-0010, R-0011), e quelli che le tue scelte del 25 dicembre cambiano in D31.1, D29.1, D29.2, D31.2 e D29.3, nel registro dal giro 120.
- La PR 221 è in `develop` dal 24 dicembre (merge `f872e6d9`). Stato dell’ADR, prove e voci non misurate sono letti dal repository: le corse su Kiri non le ho ripetute.
- W10 non è stata rivista qui: l'ha rivista una review separata dello stesso giorno. Il suo rapporto, in [fonti/review-w10-2026-12-24.md](fonti/review-w10-2026-12-24.md), dice che cosa ha verificato e che cosa no. Fra ciò che non ha ricontrollato c'è quello che la scheda di D29.3 dice di Antidraw.
