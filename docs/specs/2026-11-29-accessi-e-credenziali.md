# Esplorazione UI/UX, flussi d'interfaccia e riconoscimento degli accessi

*   **Author:** Alfio Caprino
*   **Status:** Proposed *(2026-12-09 — espansione della proposta del 2026-11-29, allineata a `develop`. Applicato e verificato su Modal il solo riconoscimento web `daodan/core/dynamic/login_wall.cjs`, lacuna `login_not_passed`, passo `T3.B.38` del [piano](../plans/refactoring.md), 114/114 test verdi su `ap-bdqbknWNuypULbnk9Zv1Fo`; il resto è nel [backlog](../backlog.md))*
*   **Date:** 2026-12-09
*   **Lavori:** congelati dal proprietario il 9 dicembre 2026. In `develop` c'è il solo vocabolario (i 10 verbi dei passi, `ui_ux`, `EDGE_FAMILY`). La misura della Fase A ([`benchmarks/ui-flows-auth`](../../benchmarks/ui-flows-auth/README.md)) non vale: sei app su otto non partono. Si riprende dopo il lavoro sull'avvio delle app, con una nuova misura. Dopo la quinta misura è in `develop` l'arco `schermata --attiva--> schermata` (`observed`, da `navigated`); l'arco `schermata --attiva--> simbolo` da `handler_id` resta una lacuna (`calls_unmapped`).
*   **Riferimenti normativi:** [`architettura.md`](architettura.md) · [`daodan/core/project_schema.sql`](../../daodan/core/project_schema.sql) · [`daodan/core/pipeline/plan.py`](../../daodan/core/pipeline/plan.py) · [`daodan/core/engines.py`](../../daodan/core/engines.py) · [`daodan/core/llm_orchestrator.py`](../../daodan/core/llm_orchestrator.py) · [`2026-12-09-motori-vago-mukade.md`](2026-12-09-motori-vago-mukade.md)

> **Guida alla lettura a livelli espansivi**
>
> Questo documento si legge dall'alto verso il basso fermandosi al livello di dettaglio che serve:
> - **Livello 0 — Sintesi in 60 secondi (`Overview`, `The Problem`):** cosa fa il modulo, perché serve e che cosa cambia rispetto a `develop`.
> - **Livello 1 — Perimetro e scenari (`Goals`, `Non-Goals`, `Open Questions`, `Critical User Journeys`):** confini rigidi, decisioni aperte e viaggi concreti da verificare.
> - **Livello 2 — Architettura e contratti (`Technical Plan`, `Alternatives Considered`, `Non-Functional Requirements`):** diagramma della pipeline, contratti dati, rilevamento programmatico multi-strato, spider IA live, validazione dei flussi, alternative scartate e sicurezza.
> - **Livello 3 — Piano operativo (`Detailed Implementation Plan`):** ogni file creato o modificato in ordine di dipendenza, responsabilità, schemi e piano di verifica su Modal e CI (zero esecuzioni locali).

--------------------------------------------------------------------------------

## Overview

### Livello 0 — In 60 secondi

Questo modulo espande l'osservazione dinamica di Daodan (`run_and_observe`, pipeline a 8 step e azioni esistenti `observe` ed `explore` invariate) e la costruzione della mappa e dei flussi (`assemble_graph` / `visual` / `system_map`) con tre capacità collegate, senza cambiare le 24 specie chiuse dei nodi né le colonne di `edges` e `steps`:

1.  **Riconoscimento programmatico esteso di accessi e autenticazioni:** rileva con segnali standard di protocollo ogni barriera di autenticazione non solo sulle pagine web (`login_wall.cjs`), ma anche su richieste API HTTP/gRPC, servizi backend, database, code/storage autenticati e variabili segrete della CI — senza regole scritte a mano per singola libreria o framework.
2.  **Esplorazione UI/UX ibrida dentro l'azione `explore` di `run_and_observe` (Modello C):** la Passata 1 programmatica (`web`, `webview` oggi; stesso contratto per `desktop` Linux, `android` e `windows` domani) materializza archi `attiva` in `edges` (sostituendo `triggers`) con grado dell'involucro `observed` per le transizioni viste davvero (`schermata -> schermata` da `navigated`, `schermata -> simbolo` da `handler_id`), lasciando i controlli senza effetto in `observed-controls.json`. Una Passata 2 opzionale via **canale IA live** (interfaccia I/O generica verso una qualsiasi IA su `engines.py` / Mukade CLI) interviene solo dove il crawler cieco si blocca (form di dominio, flussi multi-step) sotto gli stessi registratori nel container.
3.  **Flussi UI/UX nei flussi del sistema, validati sul canale di orchestrazione esistente:** ogni passo di flusso mantiene lo schema attuale (il verbo di un passo è il tipo del suo arco in `step_edges`, uno dei 10 verbi chiusi, pensati per valere su qualsiasi progetto; `steps.label` resta testo; diramazioni e loop stanno su `step_transitions`), modellando «Login» come flusso composto legato al nodo `autenticazione` (arco `inferred`). La validazione finale passa dal canale già usato da Daodan per i flussi (`llm_orchestrator.py` + `codebase_map_flows`), dove le proposte citano il `ref` dell'arco nella corsa e la macchina controlla ogni proposta contro le prove osservate.

### Livello 1 — Che cosa esiste oggi su `develop` e che cosa si aggiunge

| Area | Già presente su `develop` | Estensione definita da questa specifica |
| --- | --- | --- |
| **Lato statico (Step 4–6)** | Step 4 (`find_modules`: `premap`, `ui.json`, servizi/CI); Step 5 (`find_entry_points`: rotte/pagine/controlli da tool ufficiali e tree-sitter); Step 6 (`link_calls`) | Aggiunta in Step 4 del parser CI `@actions/expressions` (`secret_not_given`) e DSN/servizi autenticati; in Step 5 degli schemi auth dichiarati (OpenAPI `securitySchemes`, gRPC) |
| **Accessi web / GUI** | `daodan/core/dynamic/login_wall.cjs` (`T3.B.38`): HTTP `401` documento, `type=password` + `autocomplete`, redirect OAuth/SAML, lacuna `login_not_passed` | Raccolta sessione dai test Playwright (`storageState` + `sessionStorage`), ri-raccolta su logout/scadenza, finestra credenziali nell'App, lettori per superfici future (`android`, `desktop`, `windows`), giudice unificato `[nuovo]` `daodan/core/dynamic/auth_judge.py` |
| **Accessi API, backend e DB** | Nota testuale `computed` in `dynamic.services` / `dynamic.ci_steps`; `refused` (401/403) solo sui fetch della pagina | Riconoscimento programmatico unificato su chiamate HTTP/gRPC (`WWW-Authenticate`, `Authorization`, gRPC `16`/`7`, mTLS), log strutturati DB (`jsonlog` Postgres, JSON MongoDB) + lettore mirato sui soli codici di protocollo standard dove manca uscita JSON ufficiale, DSN RFC 3986 e host del registro servizi osservati dal proxy `egress` |
| **Script di preparazione, build e avvio** | `premap` (tool ufficiali) + interfaccia IA `commands` (`daodan/core/delegated_tasks/commands.py`, `ASKED = ("starts", "tests")`, `KINDS` include anche `builds`, `prepares`, `debug`) + `commands.py` (conferma utente) | Estensione di `ASKED` a `("prepares", "builds", "starts", "tests")` (`debug` resta escluso da `ASKED`), associando `prepares` come pre-passo della build/avvio confermata senza toccare la tabella `commands` di `project_schema.sql` |
| **Esplorazione UI/UX (`explore`)** | `pipeline/plan.py:191` espone già `observe` ed `explore` dentro `run_and_observe`; `explore.cjs` (Chromium, `_electron`, Tauri `webkit.cjs`) registra già `navigated`, `handler_id` e `revealed` in `observed-controls.json` | Condivisione del pod servizi Compose/CI fra `observe` ed `explore`, stato `awaiting_credential` su ciascuna azione; Passata 1 emette archi `attiva` (`observed`) lasciando i controlli senza effetto in `observed-controls.json` + Passata 2 opzionale via canale IA spider live |
| **Modello nodi, archi e flussi UI/UX** | 24 specie chiuse in `node_model.py` / `project_schema.sql`; `visual.py:781` emette `triggers` (solo se `ui.json == "ran"`) e `uses`; `app_view.py:935` tratta `attiva` e `triggers` come equivalenti; `project_rows.py:149` scrive il tipo del passo in `steps.label` (nel corpus `label` è testo libero); `system_map.ARROW_KINDS` chiude i 7 tipi delle frecce di flusso (`chiama`, `attiva`, `scrive`, `legge`, `usa`, `trasferisce`, `stessa informazione`) e `system_map.py:177` rifiuta gli altri; `step_edges` indicizzato da `steps_using_edge` | Nessuna 25ª specie, nessuna nuova colonna in `edges` né in `steps`: un solo verbo `attiva` (al posto di `triggers`), `uses` (involucro) e `usa` (frecce della mappa di sistema) invariati; `EDGE_FAMILY` completa su tutti i tipi esistenti + canale `ui` derivato; verbo del passo ricavato dal tipo del suo arco (10 verbi: i tipi di `ARROW_KINDS` tranne `stessa informazione`, più `invia`, `riceve`, `ascolta`, `trasforma`), `steps.label` testo, rami/loop su `step_transitions`; validazione in `llm_orchestrator` / `codebase_map_flows` citando il `ref` della corsa |

### Decisioni architetturali chiuse dall'autore

1.  **Modello C + 4 vincoli su nodi e archi:** `nodes` resta alle 24 specie chiuse (nessun nodo `azione`); `visual.py` sostituisce `triggers` con `attiva` (e mantiene `uses`; `usa` resta il tipo delle frecce della mappa di sistema, `system_map.ARROW_KINDS`); famiglia e canale si ricavano in codice senza nuove colonne in `edges`; i controlli senza effetto restano in `observed-controls.json` (mai in `technical_records`, riservato a `identity_match` in `project_rows.py:269`); il grado `observed` spetta solo a `navigated` (`schermata -> schermata`) e `handler_id` (`schermata -> simbolo`), mentre i legami verso `autenticazione` portano grado `inferred` (o `declared` se da OpenAPI/Compose). `dispositivo` è `attore` solo se inizia o riceve da solo (sensore, POS, IoT), altrimenti `fisico`; punto d'ingresso e destinazione restano `variant_endpoints` (`entry`/`outcome`).
2.  **Verbo del passo dal tipo del suo arco (`steps` invariata, zero passi senza arco):** la tabella `steps` resta com'è (`variant_id`, `display_order`, `label`). Il verbo di un passo non si scrive: è `edges.kind` dell'arco che il passo attraversa in `step_edges`. L'elenco dei verbi è chiuso ed è pensato per qualsiasi progetto, non per i casi visti finora: un passo passa il controllo (`attiva`, `chiama`, `invia`, `riceve`, `ascolta`), sposta dati (`legge`, `scrive`, `trasferisce`), cambia dati sul posto (`trasforma`) o si appoggia a qualcosa senza muovere nulla (`usa`). Sono 10 verbi: sei dei 7 tipi di oggi in `system_map.ARROW_KINDS` (`chiama`, `attiva`, `scrive`, `legge`, `usa`, `trasferisce`), che `system_map.py:177` fa già rispettare, più `invia`, `riceve`, `ascolta` e `trasforma`. `stessa informazione` resta un tipo d'arco della mappa (lo stesso dato tenuto in due posti) ma non è il verbo di un passo: non è un'azione, e in un flusso lì non si mette nulla. `label` resta testo: l'app vi scrive oggi il tipo del passo (`project_rows.py:149`), il corpus la descrizione, e la lettura preferisce `edges.attributes_json["data"]` (`project_rows.py:606`). Rami condizionali e loop sono espressi da `step_transitions` (`project_schema.sql:130-136`). Ogni passo ha almeno un arco in `step_edges`, preservando la firma di identità di `project_rows.py:240` e la regola unica di rifiuto.
3.  **Pipeline a 8 step con azioni esistenti `observe` ed `explore`:** la parte statica resta negli Step 4–6; la parte dinamica riusa le azioni `observe` (test) ed `explore` (UI) già definite in `pipeline/plan.py:191-194` dentro `run_and_observe`, indipendenti per pausa (`awaiting_credential`) e ripresa, ma con pod Compose/CI condiviso quando girano nella stessa corsa.
4.  **Interfacce IA senza nuovi sottosistemi «box»:** ogni chiamata a una generica IA usa il contratto unico di `engines.py` (Mukade CLI + Secretlint fail-closed). I canali I/O a schema chiuso servono solo dove occorre una risposta puntuale (`commands` per gli script e il canale live dello spider in `explore`); la validazione dei flussi UI/UX e degli accessi ambigui passa dal canale di orchestrazione esistente (`llm_orchestrator.py` + `codebase_map_flows`).
5.  **Cancello anti-overfitting prima del codice:** prima di implementare la materializzazione degli archi `attiva`, una misura in `benchmarks/` con regola di decisione scritta in anticipo verifica su più progetti reali quante pressioni producono `navigated` o `handler_id` e quante nessun effetto.

## The Problem

Oggi Daodan esegue codice e interfacce del progetto nel container, ma l'osservazione si spezza in quattro punti concreti che rendono incompleti sia il grafo del sistema sia le review sui flussi reali:

1.  **Le interfacce restano bloccate dietro l'accesso e dietro form non banali.**
    Su progetti reali (come `phazly`, 22 novembre 2026: 6 controlli su `react-app`, 3 su `admin-app`), l'esploratore vede solo la pagina di login. Anche superato il login, `explore.cjs` compila ogni modulo con un valore generico per tipo HTML (`fillForm`: `Test-password-1`, testo fisso): un wizard multi-step, un form con vincoli di dominio o uno stato che richiede una sequenza ordinata di azioni resta irraggiungibile.
2.  **Le autenticazioni di API, servizi backend e database non sono identificate né modellate.**
    Quando i test dinamici o il backend avviato nel container falliscono perché manca un token Bearer, una chiave API esterna, un certificato client mTLS, una credenziale di connessione a Postgres/Redis/MongoDB o un segreto della CI (`${{ secrets.STRIPE_KEY }}`), Daodan non produce un record strutturato di autenticazione né una lacuna tipizzata: la causa resta dispersa in righe di log grezze o in una nota generica (`computed`). Di conseguenza, l'utente non sa quale accesso ha fermato un servizio o un database, e la mappa non registra i nodi `autenticazione` che proteggono API e dati.
3.  **I dati di navigazione raccolti da `explore.cjs` non diventano grafo né flussi UI/UX.**
    `explore.cjs` raccoglie già `navigated`, `handler_id` e `revealed` in `observed-controls.json`, ma `visual.py` ne materializza solo un arco `triggers` per coppia schermata–gestore (senza nome del controllo, senza transizioni `schermata -> schermata`, e solo se `ui.json` ha `state == "ran"`, oggi stub). Le sequenze reali d'interfaccia restano invisibili nei flussi.
4.  **Manca un passaggio di validazione IA governato da contratto sui dati UI e sugli accessi.**
    Un crawler programmatico produce rumore (toggle di tema/lingua che ridisegnano la pagina, schermate parametriche duplicate `/orders/1` e `/orders/2`, campi password ambigui con `marked: false` che potrebbero essere chiavi API in impostazioni). Senza portare queste evidenze nel canale di validazione dei flussi (`llm_orchestrator` + `codebase_map_flows`), Daodan non può raggruppare varianti, chiarire accessi ambigui e comporre i flussi UI/UX senza scrivere euristiche fragili nel codice.

**Soluzione in sintesi:** tenere tutto ciò che è deterministico e a costo zero token nel **motore programmatico** (statico in Step 4–6, dinamico in `observe`/`explore` dentro il container) e delegare a **una generica IA** (via `engines.py` / Mukade CLI + Secretlint) solo i tre punti dove serve giudizio semantico: (a) completare `prepares`/`builds`/`starts`/`tests` nel canale script `commands`, (b) decidere le azioni interattive della Passata 2 in `explore` sulle sole lacune della Passata 1, e (c) validare flussi UI/UX e accessi ambigui dentro il giro esistente di `llm_orchestrator` + `codebase_map_flows`, preservando sempre la distinzione tra prove `observed` e legami `inferred`/`declared`.

## Goals

Ogni obiettivo ha un criterio di verifica misurabile su progetti reali nel container (Modal / CI):

1.  **Zero accessi silenziosi su tutti gli strati (UI, API, backend, database, CI):** ogni barriera di autenticazione incontrata da un adattatore di test, da un servizio avviato o dall'esploratore UI produce un record conforme allo stesso contratto canonico e una lacuna esplicita (`login_not_passed`, `login_rejected`, `api_auth_required`, `service_auth_failed`, `db_auth_failed`, `secret_not_given`, `session_not_harvested`, `access_not_readable`), con causa, protocollo/standard rilevato e rimedio.
2.  **Riconoscimento programmatico conforme alla Regola d'oro:** 100% dei segnali programmatici di autenticazione per UI, API, backend, database e CI deriva da standard di protocollo, parser ufficiali (`@actions/expressions`, OpenAPI/gRPC, URI/DSN RFC 3986, `WWW-Authenticate`, log strutturati DB / codici di protocollo standard con fonte valutata documentata, attributi HTML/ARIA/AndroidX/AT-SPI/UIA) o osservazione del proxy `egress` — zero liste di parole o regole scritte a mano per singola libreria/framework.
3.  **Superamento automatico degli accessi tramite il progetto prima di chiedere alla persona:** dove i test del progetto (Playwright, fixture backend, Compose) effettuano già un login o avviano un servizio di identità/database di prova, Daodan raccoglie e riusa sessione e ambiente nel container, misurando l'aumento di schermate e funzioni raggiunte dietro l'accesso senza input umano.
4.  **Grafo e flussi UI/UX nel Modello C con misura preventiva in `benchmarks/`:** dopo la misura multi-progetto (pressioni con `navigated`/`handler_id` vs nessun effetto), ogni app esplorata materializza archi `attiva` (`observed`) per `schermata -> schermata` e `schermata -> simbolo`, archi `inferred`/`declared` verso `autenticazione` (`attiva` da schermata, `uses` da servizi/moduli/DB), controlli senza effetto in `observed-controls.json`, e flussi UI/UX con passi legati via `step_edges` ad archi di tipo `ARROW_KINDS` e rami/loop su `step_transitions`, senza nuove specie né nuove colonne in `edges` o `steps`.
5.  **Due passate in `explore` + validazione su `llm_orchestrator`:**
    - Passata 1 programmatica a 0 token per la copertura di base e le prove esatte (`observed`).
    - Passata 2 via canale IA live opzionale con budget rigido (turni/azioni/token) sulle sole lacune superabili della Passata 1, eseguita nello stesso container e sotto gli stessi registratori.
    - Validazione tramite `llm_orchestrator` + `codebase_map_flows` (citando il `ref` d'arco della corsa) che disambigua accessi `marked: false`, consolida schermate parametriche e compone i flussi UI/UX, senza mai promuovere a `observed` fatti `inferred`.
6.  **Sicurezza fail-closed su credenziali e segreti:** nessun segreto, token, cookie di sessione o DSN con password viene mai scritto in `.daodan`, nel manifesto, nei report, nei log o in un prompt IA (mascheramento Secretlint fail-closed + registrazione dinamica di ogni credenziale inserita in `secret_mask`).
7.  **Copertura completa degli script di esecuzione (`prepares`, `builds`, `starts`, `tests`):** il canale `commands` copre anche preparazione e build necessarie prima di avviare un'app o un servizio nel container, sempre con grado `proposto` fino a conferma umana.

## Non-Goals

Questi elementi restano esplicitamente fuori dal perimetro della specifica:

*   **Superare meccanismi anti-automa:** nessuna risoluzione o aggiramento di CAPTCHA, sfide SMS/email esterne non intercettabili nel container, chiavi hardware WebAuthn/FIDO2 o prove di lavoro anti-bot.
*   **Test di sicurezza offensivi o indovinare credenziali:** Daodan non fa brute-force, fuzzing di password, bypass di autorizzazione o tentativi di registrazione automatica di nuovi account su form arbitrari.
*   **Regole ad hoc per singolo progetto o libreria:** nessuna scansione con regex su sorgenti/eccezioni specifiche di una libreria (`requests.ConnectionError`, nomi di campi in lingua naturale, selettori CSS di un framework).
*   **Modifiche alle 24 specie di `nodes` o nuove colonne in `edges`, `steps` o `commands`:** il modello grafo/flussi resta invariato in `project_schema.sql`.
*   **Rinominare la cartella `daodan/core/boxes/` in questa specifica:** il refactor del nome del modulo esistente è fuori perimetro; qui si usa il contratto di `engines.py` parlando di «canali IA».
*   **Esecuzione di codice del progetto sull'host:** nessuna deroga alla regola invalicabile di `AGENTS.md`; sia il crawler programmatico sia le azioni decise dal canale spider IA girano esclusivamente nel container di Daodan dietro il proxy `egress`.
*   **Implementazione immediata dei piloti nativi Android / Desktop / Windows:** questa specifica definisce il contratto comune di archi, accessi e flussi che tali superfici dovranno rispettare quando verranno realizzate in `T4.A`, ma non include l'implementazione dell'emulatore Android o dei piloti AT-SPI/UI Automation.
*   **Supporto macOS e iOS:** restano fuori perimetro Linux (emettono `ui_execution_deferred:ios` dove dichiarato).
*   **Promozione silenziosa di inferenze IA a fatti `observed` o `confirmed`:** l'IA non può mai marcare come `observed` o `confirmed` un arco, un nodo o un comando privo di prova osservata o conferma esplicita della persona.

## Open Questions

Le 4 scelte di politica ereditate dalla proposta del 2026-11-29 restano aperte e vanno decise dal proprietario prima dell'implementazione delle relative fasi (in particolare Fase E):

*   **Q1 — Politica su accessi remoti con credenziale fornita dalla persona:** su un'app che parla con un fornitore o servizio remoto reale (Auth0, Firebase, API esterna), dopo approvazione dell'host e inserimento della credenziale di prova, l'esplorazione gira in una sola scheda con avviso esplicito sui click reali oppure passa a sola lettura (solo navigazione di rotte e link, nessun click mutante)?
*   **Q2 — Modifica della regola architetturale sulle credenziali:** approvare formalmente la modifica in [`architettura.md`](architettura.md) da «solo dati e credenziali di prova già preparati dalla CI del progetto» a «prima il progetto/CI; dove manca, credenziali di prova fornite dalla persona tramite finestra nell'App, conservate nel portachiavi di sistema»?
*   **Q3 — Durata del deposito credenziali nel `keyring` di sistema:** conservare le credenziali per progetto finché la persona non le rimuove oppure cancellarle automaticamente a fine analisi?
*   **Q4 — Collocazione di `login_not_tested`:** esporre un accesso non coperto da alcun test come segnalazione diretta della review oppure solo come lacuna del passo dinamico?

## Critical User Journeys (CUJs)

### CUJ 1: Esplorazione di una web app con login (`observe` + `explore`) e costruzione del flusso UI/UX fino al backend

*   **Given**: Un progetto full-stack (frontend web + API backend + Postgres dichiarato in Compose/CI) i cui test Playwright hanno un progetto `setup` che effettua login contro il backend nel container, e un utente che abilita l'esplorazione da Daodan App.
*   **When**: Daodan avvia il pod di servizi condiviso nel container, esegue l'azione `observe` (test + setup Playwright raccogliendo `storageState` + `sessionStorage`) e poi l'azione `explore` (Passata 1 programmatica su Chromium con `explore.cjs` + `login_wall.cjs` e registratori server).
*   **Then**:
    1. Daodan riconosce il muro di autenticazione su `/login`, verifica il superamento con la sessione raccolta dal progetto (senza chiedere credenziali alla persona) e raggiunge le schermate protette.
    2. `visual.py` materializza archi `attiva` con grado dell'involucro `observed` (`osservato` nel `.daodan`) per `schermata -> schermata` (`navigated`) e `schermata -> simbolo` (`handler_id`), con nome ed evento del controllo nella chiave dell'arco, e un arco `attiva` di grado `inferred` verso il nodo `autenticazione`; i controlli senza effetto restano in `observed-controls.json`.
    3. Se un click esegue logout o fa scadere il token, Daodan marca la pressione `ended_session`, ri-raccoglie la sessione (entro il tetto per corsa) e prosegue senza falsi negativi.
    4. Nei flussi UI/UX, ogni passo cita il `ref` di un arco della corsa, il cui tipo (uno dei 10 verbi dei passi) è il verbo del passo (tradotto in `edge_id` da `project_rows.assign` dentro `step_edges`, interrogabile via `steps_using_edge`); rami e loop vivono su `step_transitions`; «Login» resta un flusso composto. `llm_orchestrator` + `codebase_map_flows` consolida schermate parametriche e nomina i flussi lasciando separati i gradi `observed` e `inferred`.

### CUJ 2: Rilevamento programmatico di autenticazioni mancanti su API, servizi backend e database

*   **Given**: Un progetto con un servizio backend Python/Node/Go, chiamate verso un'API esterna protetta da Bearer token/OAuth, un database Postgres o Redis che richiede credenziali e un workflow GitHub Actions che passa `${{ secrets.STRIPE_KEY }}` e `${{ secrets.DB_PASSWORD }}`.
*   **When**: Daodan esegue Step 4–5 (parser `@actions/expressions`, OpenAPI/gRPC, DSN RFC 3986, servizi Compose) e poi l'azione `observe` nel container dietro il proxy `egress`.
*   **Then**:
    1. Già negli step statici Daodan identifica `STRIPE_KEY` e `DB_PASSWORD` come `secret_not_given` (separati da `${{ matrix.* }}` o `${{ github.sha }}`) e rileva gli schemi auth dichiarati in OpenAPI/gRPC e nei DSN (senza esporre valori).
    2. Durante `observe`, risposte `401`/`403` con `WWW-Authenticate` verso API producono `api_auth_required`, rifiuti auth DB letti dal canale strutturato del motore (`jsonlog` Postgres `28P01`, JSON MongoDB `18`, o codice di protocollo standard dove manca JSON nativo) producono `db_auth_failed`, e host di identità rifiutati dal proxy vengono incrociati col registro servizi (`service_auth_failed`).
    3. Nella mappa compaiono i nodi `autenticazione` legati alle API, ai servizi e ai database tramite archi `uses` (grado `declared` o `inferred`); l'App porta l'azione `observe` in stato `awaiting_credential` mostrando solo i nomi mancanti, salva i valori di prova inseriti nel `keyring` (mascherandoli in `secret_mask`) e ripete solo il modulo fermato.

### CUJ 3: Superamento mirato di un flusso UI complesso via canale IA live (`explore`) e validazione dei flussi

*   **Given**: Un'app web o webview (Electron/Tauri) già esplorata dalla Passata 1 dell'azione `explore`, in cui un flusso multi-step (es. creazione fattura con campi interdipendenti o login a due passi con campo ambiguo `marked: false`) non è stato superato da `fillForm`, e un motore IA configurato tramite Mukade CLI.
*   **When**: Si attiva la Passata 2 sul canale spider IA con budget rigido (max turni e azioni per app).
*   **Then**:
    1. Daodan invia al canale solo l'albero di accessibilità compatto, le lacune della Passata 1 e lo stato della schermata corrente (mascherato da Secretlint, senza HTML grezzo né segreti).
    2. Il modello restituisce un'azione JSON a schema chiuso (`fill`/`select`/`press`/`back`/`done`/`give_up`); Daodan la esegue nel container sotto gli stessi registratori (`DOMDebugger`, V8, server), così ogni nuova transizione `navigated` o `handler_id` ottiene un arco `attiva` di grado `observed` reale.
    3. Dopo Step 8, il canale di validazione esistente (`llm_orchestrator` + `codebase_map_flows`) riceve gli archi `attiva` (con i loro `ref`), `observed-controls.json` e i record di accesso (UI, API, DB) e registra i flussi UI/UX (verbo dal tipo dell'arco, archi via `ref` → `step_edges`, rami/loop su `step_transitions`) e la disambiguazione degli accessi `marked: false`, con rifiuto meccanico di ogni proposta priva di prova.

### CUJ 4: Estensione a una superficie futura (Android / Desktop Linux) senza cambiare contratto

*   **Given**: Un'app Android (emulatore in container `T4.A`) o Desktop Linux (Qt/GTK su `Xvfb`) dotata di schermata di login, schermate principali e chiamate a un backend autenticato.
*   **When**: Il relativo pilota nativo (`uiautomator dump` con autofill hints AndroidX o albero AT-SPI) osserva la UI ed esegue azioni nel container durante l'azione `explore`.
*   **Then**:
    1. Il pilota emette esattamente lo stesso formato di schermate, transizioni `attiva`, controlli senza effetto (`observed-controls.json`) e record di accesso (`AuthRecord`) della superficie web.
    2. Il nuovo giudice lato host (`[nuovo]` `daodan/core/dynamic/auth_judge.py`), il costruttore di archi/flussi (`visual.py` + `project_rows.py`), il canale spider IA e la finestra credenziali nell'App funzionano senza biforcazioni per piattaforma.
    3. Finché il pilota della superficie non è implementato, Daodan dichiara `ui_execution_deferred:<superficie>` invece di fallire in silenzio.

--------------------------------------------------------------------------------

## Technical Plan (Architecture)

> **Lettura a livelli della Sezione 2:** la sezione **2.1** dà la mappa completa dell'architettura in un solo diagramma; le sezioni **2.2–2.6** espandono ciascun componente con schemi JSON, protocolli standard e interfacce esatte.

### 2.1 Vista d'insieme: pipeline a 8 step, azioni `observe`/`explore` e canali IA

```text
=========================== LATO STATICO (Step 4-6, zero esecuzione app) ===========================

  Step 4: find_modules                         Step 5: find_entry_points         Step 6: link_calls
  +-------------------------------------+      +---------------------------+     +----------------+
  | premap (tool ufficiali):            |      | rotte/pagine/controlli    |     | SCIP +         |
  |  builds, starts, tests, services,   |----->| (tool framework, Noir,    |---->| tree-sitter    |
  |  ci_steps                           |      |  entry-queries.json)      |     | (grafo statico)|
  | + @actions/expressions (CI secrets) |      | + OpenAPI securitySchemes |     +-------+--------+
  | + DSN RFC 3986 / Compose auth envs  |      | + gRPC auth metadata      |             |
  +------------------+------------------+      +-------------+-------------+             |
                     |                                       |                           |
=====================|=== STEP 7: run_and_observe (opt-in, SOLO CONTAINER + egress) =====|==========
                     v                                       v                           v
  +------------------------------------------------------------------------------------------------+
  | 7.0 Canale IA script (`commands`, ASKED: prepares/builds/starts/tests, grado `proposto`)       |
  |     + Conferma/scelta umana nell'App (`daodan/core/commands.py` -> `.daodan`)                  |
  +-----------------------------------------------+------------------------------------------------+
                                                  | Pod servizi condiviso (`container.start_pod`)
                     +----------------------------+----------------------------+
                     v                                                         v
  +----------------------------------------+                +--------------------------------------+
  | Azione `observe` (plan.py:191)         |  storageState  | Azione `explore` (plan.py:191)       |
  | - runner test per linguaggio           | + sessionStor. | - runner.py (prepare/build/start)    |
  | - Playwright setup -> raccolta sessione|--------------->| - Passata 1 programmatica (0 token): |
  | - osservazione auth API/gRPC/DB/proxy  |                |   explore.cjs / webkit.cjs / (T4.A)  |
  |   -> AuthRecord + lacune tipizzate     |                |   + login_wall.cjs + registratori    |
  | - se mancano segreti -> awaiting_cred. |                | - Passata 2 opzionale (canale IA     |
  +-------------------+--------------------+                |   live `ui_spider` su Mukade CLI):   |
                      |                                     |   solo su lacune superabili, budget  |
                      |                                     |   chiuso, stessi registratori        |
                      |                                     | - se login bloccato -> awaiting_cred.|
                      +------------------+------------------+--------------------------------------+
                                         |
                                         v (solo dati verso l'host: nessun codice eseguito)
                      +-----------------------------------------------+
                      | Giudice unico lato host [nuovo]               |
                      | (`daodan/core/dynamic/auth_judge.py`)         |
                      | unifica UI + API + Backend + DB + CI + proxy  |
                      +----------------------+------------------------+
                                             |
===================== STEP 8: assemble_graph + visual.py (deterministico) ==========================
                                             v
  +------------------------------------------------------------------------------------------------+
  | - involucro: archi `attiva` (`observed` per navigated/handler_id; `inferred` verso `autentic.`) |
  |   + `uses` verso `autenticazione` per API/servizi/DB (`declared`/`inferred`)                   |
  |   (EDGE_FAMILY e canale `ui` derivati; 24 specie invariate; controlli muti in observed-ctrl.)  |
  | - `gaps`: lacune di accesso + `login_not_tested` (incrocio handler login vs funzioni `observe`)|
  +-----------------------------------------------+------------------------------------------------+
                                                  |
===================== VALIDAZIONE POST-PIPELINE (canale esistente) =================================
                                                  v
  +------------------------------------------------------------------------------------------------+
  | `system_brief.py` -> `llm_orchestrator.py` (engines.py / Mukade CLI) -> `codebase_map_flows`   |
  | - raggruppa schermate parametriche, chiarisce `marked: false` (UI/API/DB)                      |
  | - propone flussi UI/UX (passi che citano il `ref` di un arco di tipo `ARROW_KINDS`,            |
  |   + `step_transitions` per rami e loop)                                                        |
  | - verifica meccanica: rifiuta ogni passo privo di `ref` valido (`capture_refusals`)            |
  | - salvataggio `.daodan`: `project_rows.assign` risolve ogni `ref` in `edge_id` (`step_edges`)  |
  +------------------------------------------------------------------------------------------------+
```

**Invariante sui canali IA:** Daodan usa un solo contratto di trasporto verso qualsiasi modello ([`daodan/core/engines.py`](../../daodan/core/engines.py) tramite Mukade CLI, [`2026-12-09-motori-vago-mukade.md`](2026-12-09-motori-vago-mukade.md)) con mascheramento Secretlint fail-closed prima di ogni invio. Non si introduce alcun nuovo sottosistema «box» per compiti offline:
- **Canale script (`commands`):** interfaccia I/O puntuale a schema chiuso (estensione del modulo esistente `daodan/core/delegated_tasks/commands.py`).
- **Canale spider live (`ui_spider`):** interfaccia I/O puntuale a schema chiuso richiamata dal driver durante l'azione `explore` a container acceso.
- **Validazione flussi UI/UX e accessi:** usa il canale di orchestrazione già presente in [`daodan/core/llm_orchestrator.py`](../../daodan/core/llm_orchestrator.py) + `codebase_map_flows`.

---

### 2.2 Script di preparazione, build e avvio (`commands` + `runner.py`)

Un'app non può essere esplorata nell'azione `explore` se prima non si sa come prepararla, compilarla e avviarla nel container. La catena a tre livelli è già parzialmente presente e viene completata così:

1.  **Livello 1 — Strumenti ufficiali (`find_modules` / `premap`):** estraggono `builds`, `starts`, `tests`, `services` e `ci_steps` dai manifest e dagli strumenti nativi (`npm query`, `cargo`, `go`, `gradle`, `maven`, `dotnet`, `make`, `just`, `mise`, `task`, `docker compose config`, BuildKit, Renovate).
2.  **Livello 2 — Canale IA `commands` ([`daodan/core/delegated_tasks/commands.py`](../../daodan/core/delegated_tasks/commands.py)):**
    - Estendere `ASKED` da `("starts", "tests")` a `("prepares", "builds", "starts", "tests")`. `KINDS` include anche `debug`, che resta fuori da `ASKED` perché `run_and_observe` non avvia sessioni di debug.
    - **Scelta unica per `prepares` (zero modifiche alla tabella `commands` di `project_schema.sql:211`):** la tabella `commands` mantiene `CHECK (kind IN ('tests','starts','builds'))`; un comando `prepares` prodotto dal canale IA viene allegato come pre-comando del relativo `build` o `start` nella proposta e confermato insieme ad esso (o eseguito come `prepare` della cartella prima della build/avvio confermata).
    - Ogni comando prodotto dal canale IA entra sempre con grado `proposto` e citazione verificata (`declared_in` + `has` entro `NEAR = 3` righe, oppure `rests_on` + `why`), mai preselezionato.
3.  **Livello 3 — Conferma umana e avvio nel container (`runner.py`):**
    - L'App elenca le alternative per modulo/slot (`confermato` utente > `dichiarato` CI/progetto/convenzione > `proposto` IA).
    - [`daodan/core/dynamic/runner.py`](../../daodan/core/dynamic/runner.py) esegue preparazione, eventuale `build` (o BuildKit per `image`) e `start` dentro il container, condividendo il pod di servizi Compose/CI (`container.start_pod`) tra le azioni `observe` ed `explore` quando entrambe sono selezionate nella stessa corsa.

---

### 2.3 Riconoscimento programmatico esteso degli accessi (UI, API, backend, DB, CI)

#### Contratto canonico unico (`AuthRecord`)

Ogni adattatore (statico o dinamico, UI o backend) produce evidenze normalizzate nello stesso schema, giudicate da un solo modulo puro lato host **`[nuovo]` `daodan/core/dynamic/auth_judge.py`** che non esegue mai codice del progetto:

```json
{
  "layer": "ui | api | service | database | ci",
  "kind": "form | http | external | token | mtls | dsn | db_protocol | ci_secret",
  "protocol": "http-basic | bearer | oauth | saml | oidc | grpc | tls-client | postgres | mysql | redis | mongodb | amqp | sasl | null",
  "target": "url/rotta senza query, host:porta o nome servizio/db",
  "asks": ["password", "username", "one-time-code", "webauthn", "api-key", "bearer-token", "client-cert", "env-secret"],
  "marked": true,
  "provenance": "static | runtime | proxy",
  "evidence": {
    "status": 401,
    "challenge": "Bearer realm=\"api\", error=\"invalid_token\"",
    "code": "28P01",
    "channel": "postgres_jsonlog | mongodb_json | protocol_stderr | http_header | egress_proxy | ci_ast | openapi | dsn_uri",
    "header_names": ["Authorization"],
    "env_vars": ["STRIPE_KEY"],
    "refused": 1,
    "unanswered": 0,
    "declared_in": ".github/workflows/ci.yml:42"
  }
}
```

**Regola di non invenzione:** i valori dei segreti, dei token e dei parametri di query (`?code=`, `?token=`, password nei DSN) non entrano mai in `AuthRecord`. Dove il segnale non distingue con certezza un accesso da un altro segreto (es. un singolo campo `type=password` senza token `autocomplete`), `marked` resta `false`.

#### Matrice dei segnali programmatici conformi alla Regola d'oro

| Strato | Momento | Fonte / canale ufficiale | Segnale estratto | Cosa NON si fa (vietato) |
| --- | --- | --- | --- | --- |
| **UI web / webview** | `explore` runtime | Playwright / CDP / WebKitGTK (`login_wall.cjs`, RFC 9110, HTML spec, RFC 6749, SAML) | Documento `401` + `WWW-Authenticate`; campi visibili `type=password` e `autocomplete` (`current-password`, `new-password`, `one-time-code`, `webauthn`, `username`) giudicati per singolo `<form>`; navigazione cross-origin con `response_type`+`client_id` o `SAMLRequest` | Nessuna lista di parole su etichette/placeholder («Accedi», «Sign in»), nessun selettore per framework |
| **UI future (`T4.A`)** | `explore` runtime | `uiautomator dump` + AndroidX autofill hints; AT-SPI (`password text`); Windows UI Automation (`IsPassword`) | Campi normalizzati in `{password, tokens, form}` verso `[nuovo]` `auth_judge.py` (AT-SPI e UIA senza token → `marked: false`; Tkinter senza accessibilità → `access_not_readable`) | Nessun OCR o euristica su testi dello schermo |
| **API HTTP & gRPC (statico)** | Step 5 | OpenAPI 3.x / Swagger 2.0 (`components.securitySchemes`, `security`), letti con parser YAML/JSON ufficiale; file `.proto` / metadati gRPC letti con parser ufficiale | `kind: "http" | "token"`, `protocol` (`bearer`, `http-basic`, `oauth`, `oidc`, `grpc`), nomi header/cookie (`in: header`, `name: X-API-Key`), mai valori | Nessuna regex su file sorgenti per indovinare middleware custom |
| **API HTTP & gRPC (runtime)** | `observe` & `explore` | RFC 9110 (`401`/`403` + header `WWW-Authenticate` RFC 6750/7617), gRPC status codes (`16 UNAUTHENTICATED`, `7 PERMISSION_DENIED`), errori TLS (`certificate_required` / `bad_certificate`) | `AuthRecord` con `layer: "api"`, `challenge` troncato a 80 char e privo di segreti, `target` senza query, conteggio `refused` per indirizzo distinto; rilevamento nome schema header `Authorization` / `Proxy-Authorization` (es. `Bearer`, mai credenziale) | Nessun parsing di stacktrace/eccezioni specifiche di librerie client (`requests`, `httpx`, `axios`) |
| **Servizi backend & IdP remoti** | Step 4 + `observe`/`explore` | `daodan/data/service-registry.json` (`type: "autenticazione"`, arricchito con `hosts` canonici e `env` da casi reali) + log strutturato del proxy `egress` (`{host, port}`, stato) | Incrocio tra host richiesto/rifiutato dal proxy e catalogo IdP/servizi: identifica esattamente quale modulo ha contattato `login.microsoftonline.com`, `*.auth0.com`, `identitytoolkit.googleapis.com` ecc. | Nessun sniffing del payload TLS cifrato |
| **Database, code e storage (statico)** | Step 4 | RFC 3986 (`urllib.parse.urlsplit`) su URI in Compose/config/esempi (`.env.example`, `docker compose config`) + chiavi `environment` dichiarate sui servizi DB del pod | Presenza di `userinfo` (`scheme://user:pass@host/db`) o parametri auth standard (`authSource`, `sslmode`, `sasl.mechanism`) → `layer: "database"`, `kind: "dsn"`, `env_vars` referenziati (password sempre scartata) | Nessuna lista arbitraria di parole sui nomi di variabili fuori dalle definizioni di servizio Compose/CI |
| **Database, code e storage (runtime)** | `observe` & `explore` | **Canale primario (strutturato nativo dei server nel pod):** PostgreSQL 15+ avviato con `log_destination=jsonlog` (`sql_state_code` classe `28*`, es. `28P01`, `28000`); MongoDB 4.4+ log JSON nativo (`attr.code` in `{13, 18}`). **Canale secondario (deroga motivata Regola d'oro):** vedi nota sotto | `AuthRecord` con `layer: "database"`, `kind: "db_protocol"`, `protocol`, `code` standard, `channel` dichiarato e `target` (servizio del pod o host:porta); indipendente dal linguaggio/driver del progetto | Nessun matching su frasi libere localizzate o messaggi custom dell'app |
| **Segreti CI** | Step 4 (`premap/renovate.py`) | Parser ufficiale GitHub `@actions/expressions` (MIT, `actions/languageservices`) eseguito nel container accanto al parser YAML di Renovate; regole ufficiali variabili GitLab CI | Riferimento al contesto `secrets` (`${{ secrets.X }}`) → `layer: "ci"`, `kind: "ci_secret"`, `asks: ["env-secret"]`; valori calcolati (`${{ matrix.* }}`, `${{ github.sha }}`) restano note non segrete; variabili non definite in `.gitlab-ci.yml` → `source: gitlab_variable` | Nessuna regex sulle espressioni YAML dei workflow |

> **Nota Regola d'oro sui codici di protocollo DB dove manca un'uscita JSON ufficiale (`channel: "protocol_stderr"`):**
> L'intercettazione L4 sul loopback del pod è stata valutata e scartata (richiederebbe un proxy wire-protocol per ciascun DB dentro il pod). I server **MySQL/MariaDB** (senza JSON error log uniforme in tutte le immagini), **Redis** (emette errori RESP `NOAUTH`/`WRONGPASS` al client, non in JSON sul server), **AMQP** (`403 ACCESS_REFUSED`), **Kafka/SASL** (`SASL_AUTHENTICATION_FAILED`) e **PostgreSQL < 15** non garantiscono un'uscita JSON strutturata nativa. Per questi soli casi, `auth_judge.py` applica un lettore minimo sullo stderr/stdout del servizio nel pod e del processo fallito che riconosce **esclusivamente i token numerici/codici canonici di protocollo** (`SQLSTATE 28*`, `ERROR 1044/1045/1698`, `NOAUTH`, `WRONGPASS`, `ACCESS_REFUSED`, `SASL_AUTHENTICATION_FAILED`), annotando nel codice le fonti strutturate valutate e perché non coprono il caso (come richiesto da `AGENTS.md`). Se nessun codice standard compare, il fallimento resta la lacuna generica (`service_unavailable` o `tests_not_started`).

#### Tabella unificata delle lacune di accesso

| Lacuna | Stato su `develop` | Strato | Quando scatta | Rimedio | Apre finestra credenziali? |
| --- | --- | --- | --- | --- | --- |
| `login_not_passed` | Nel codice (`explore.cjs`) | UI | Una schermata mostra un accesso che Daodan non ha superato | Sessione dal progetto (`observe`) o finestra credenziali | Sì (se `observe` non basta) |
| `login_rejected` | Proposta 2026-11-29 | UI | Daodan ha inserito una credenziale di prova ma la pagina resta un accesso | La persona corregge il valore nella finestra | Sì |
| `api_auth_required` | **Nuova** | API | Chiamate HTTP/gRPC ricevono `401`/`16` (o `WWW-Authenticate` / mTLS) senza credenziale valida | Variabile token/chiave API/certificato di prova | Sì |
| `service_auth_failed` | **Nuova** | Servizio / IdP | Il proxy registra un host di identità rifiutato o un servizio esterno rigetta l'autenticazione | Approvazione host (`egress`) + credenziale di prova | Sì (dopo approvazione host) |
| `db_auth_failed` | **Nuova** | Database / coda | Un database o broker restituisce un codice auth standard dal canale strutturato o di protocollo | Variabili/credenziali di prova del servizio nel container | Sì |
| `secret_not_given` | Proposta 2026-11-29 | CI | Un job CI usa `${{ secrets.X }}` (o variabile GitLab non definita) non presente nell'ambiente | Valore di prova della variabile nella finestra | Sì |
| `session_not_harvested` | Proposta 2026-11-29 | UI (`observe`) | I test e2e del progetto fanno login con un runner privo di aggancio sessione (Cypress, Selenium) | Aggiungere aggancio per quel runner o dare credenziale di prova | Facoltativo |
| `access_not_readable` | Proposta 2026-11-29 | UI | La superficie non espone campi leggibili (es. Tkinter) | Nessuno (limite della piattaforma) | No |
| `login_not_tested` | Proposta 2026-11-29 | Cross (`observe`∩`explore`) | Il gestore `handler_id` osservato sul pulsante di login in `explore` non compare tra le funzioni eseguite dai test in `observe` | Aggiungere un test che copra il percorso di accesso *(collocazione: `Q4`)* | No |

---

### 2.4 Superamento degli accessi e gestione credenziali (Prima il progetto, poi la persona)

#### Priorità 1 — Via del progetto (zero input umano)

1.  **Servizi e ambiente della CI:** le azioni `observe` ed `explore` condividono lo stesso pod (`container.start_pod`) con servizi Compose/CI, variabili scelte (`T3.B.35`) e `ci_steps` (migrazioni, utenti seed).
2.  **Raccolta della sessione dai test Playwright (`playwright_controls.cjs` + `playwright_prepare.cjs`):**
    - Se `playwright_prepare.cjs` legge un progetto `setup` dichiarato con dipendenza e `storageState`, `observe` può eseguire quel solo progetto prima di `explore`.
    - Il preload `playwright_controls.cjs` si aggancia a ogni `BrowserContext`: quando una pagina valutata come login da `judge` smette di esserlo e mostra un'altra schermata della stessa origine, salva `context.storageState({ indexedDB: true })` (cookie, `localStorage`, IndexedDB) più un dump di `sessionStorage` per origine in un file effimero dentro la cartella della corsa.
3.  **Uso e resilienza della sessione in `explore`:**
    - Ogni contesto pulito di `explore.cjs` carica lo stato raccolto (e re-inietta `sessionStorage` tramite `addInitScript`).
    - **Gestione invalidazione:** dopo ogni pressione si riesegue `judge`. Se torna un login (es. click su «Esci», rotazione di refresh token su contesti paralleli, scadenza dopo 15 minuti), la pressione viene marcata `ended_session` e la sessione viene ri-raccolta eseguendo di nuovo il setup (fino a `MAX_REHARVEST = 3` per corsa; oltre il tetto, la lacuna conta quante pressioni restano senza sessione).
    - **Distinzione `403` post-login:** una pagina `403` dopo l'accesso indica ruolo insufficiente, non un muro di login; `judge` emette `kind: "http"` solo per `401`, mentre il `403` resta registrato in `refused`.

#### Priorità 2 — Richiesta alla persona (finestra nell'App, solo su lacune residue)

1.  **Quando si apre:** a fine corsa dell'azione `observe` o `explore` (non in pausa a metà processo, perché variabili d'ambiente e `storageState` vanno iniettati all'avvio del processo e ripetere il solo modulo fermato ha costo basso). L'azione passa allo stato `awaiting_credential` in `pipeline/plan.py` (`ACTION_STATES`, parallelo ad `awaiting_approval` della rete), portando i soli nomi e le descrizioni delle lacune. Su MCP/CLI, dove nessuno risponde, la richiesta resta come lacuna senza bloccare.
2.  **Che cosa mostra (componenti Imago/Sigrid accanto a `viewer/app/egress.ts` e `viewer/app/requests-drawer.tsx`):** elenco per app/modulo con causa tratta dalla lacuna (es. «`api/`: i test non ricevono `STRIPE_KEY`, letto da `.github/workflows/ci.yml`» oppure «`db`: Postgres ha rifiutato l'accesso (`28P01`) su `DATABASE_URL`»); input tipizzato da `asks` (testo per `username`, campo mascherato per `password`, `api-key`, `bearer-token`, segreto TOTP, variabili); scelte per voce: *Inserisci valore*, *Salta questa volta*, *Non chiedere più per questo progetto*. Avviso fisso: «Usa solo account e chiavi di prova: il valore entra nel container dove gira il codice del progetto.»
3.  **Deposito e risposte:**
    - I **valori** stanno solo nel `keyring` di sistema (come la chiave del motore in `engines.kept`), indicizzati per `(repository_uri, chiave)` — mai nel file `.daodan`, mai nei log, mai nel manifesto. *(Durata: decisione aperta `Q3`.)*
    - Le sole scelte **«Non chiedere più»** (senza alcun valore segreto) si conservano per progetto in `.daodan` nella nuova tabella `credential_answers(scope, name, answer, author, answered_at)` simmetrica a `network_answers` (`project_schema.sql:204-209`). **Conseguenza sul DDL:** poiché `project_file.open_project` verifica l'uguaglianza esatta dello schema SQLite (`project_file.py:82-85`), introdurre `credential_answers` in `project_schema.sql` invalida tutti i `.daodan` preesistenti (inclusi i 238 del corpus) fino a rigenerazione (ammesso in formato v1 pre-rilascio da `T2.E.13`, non retrocompatibile; si introduce solo nel passo della finestra credenziali, così i passi precedenti non toccano il DDL).
4.  **Uso alla ripresa:**
    - **Variabili/segreti API/DB/CI:** iniettati nell'ambiente del solo container del modulo ripreso (come `dotenv_env`), e immediatamente aggiunti alle maschere runtime di `secret_mask` prima che qualsiasi uscita lasci il container.
    - **Credenziali UI (`username`/`password`/TOTP):** usate al posto di `fillForm` solo nei campi individuati da `asks`; dopo l'invio del form, `judge` rivaluta la pagina: se superato, salva la sessione e procede; se resta un login, emette `login_rejected`.
    - **Accessi remoti:** il flusso `egress` (`viewer/app/egress.ts` + `requests-drawer.tsx`) approva l'host remoto (`host_denied` se rifiutato); la finestra credenziali avvisa esplicitamente su quale host esterno agiranno le richieste. *(Modalità su host remoto: decisione aperta `Q1`; estensione formale della regola in `architettura.md`: `Q2`.)*

---

### 2.5 Esplorazione UI/UX ibrida nell'azione `explore` (Passata 1 + Passata 2 canale spider IA)

#### Passata 1 — Esplorazione programmatica deterministica (0 token)

Riusa e completa `explore.cjs` (Chromium/Playwright, `_electron`) e `webkit.cjs` (Tauri su Xvfb), con limiti dichiarati (`LIMITS`: 25 pagine, 300 pressioni, 900 s, profondità 3, 4 worker oppure 1 con recorder server o accesso remoto):
- **Seed delle pagine:** unisce la radice `/` con le rotte statiche di Step 5 (`find_entry_points`) prive di parametri obbligatori.
- **Per ogni pagina visitata:** raccoglie `ariaSnapshotJSON({ mode: 'ai' })`, esegue `login_wall.observe`/`read`, preme ciascun controllo interattivo da un contesto pulito (dotato della sessione se raccolta), registra `handler` (`DOMDebugger` breakpoint su `click`/`submit` + blackbox dipendenze), V8 coverage, chiamate server nell'intervallo del click (`server_sites`), richieste HTTP/gRPC e risposte `401`/`403`, `navigated`, `left_the_app`, `login` esterno e controlli `revealed` (filtrando i ridisegni di tema/lingua tramite allineamento dei ruoli).
- **Uscita grezza:** `explore-<app>.json` → aggregato in `observed-controls.json` accanto al manifesto. I controlli che non producono né `navigated` né `handler_id` restano qui e **non** entrano in `.daodan`.

#### Passata 2 — Canale IA spider live (opzionale, mirata sulle sole lacune)

Interviene **solo** se un motore IA è configurato per il canale spider (`engines.py` / Mukade CLI) **e** la Passata 1 lascia almeno una lacuna superabile (form rifiutato per validazione di dominio, flusso multi-step con campi obbligatori, login a due passi non marcato). Non parte mai su CAPTCHA, SMS, WebAuthn hardware o `host_denied`.

**Schema I/O chiuso del singolo turno (`ui_spider`):**

```json
// INPUT (passato al motore dopo secret_mask fail-closed; nessun HTML grezzo)
{
  "app": "react-app",
  "surface": "web",
  "url": "/invoices/new",
  "goal": "reach screen or submit blocked form on /invoices/new",
  "known_routes": ["/dashboard", "/invoices", "/invoices/new"],
  "a11y_tree": [
    {"ref": "e12", "role": "textbox", "name": "Partita IVA", "required": true, "invalid": true},
    {"ref": "e15", "role": "button", "name": "Crea fattura", "disabled": false}
  ],
  "recent_steps": [
    {"action": "press", "ref": "e15", "outcome": "validation_error", "message": "Formato P.IVA non valido"}
  ],
  "budget_left": {"turns": 6, "actions": 28}
}

// OUTPUT (validato via Draft202012Validator; ogni elemento fuori schema scartato)
{
  "action": "fill | select | press | back | done | give_up",
  "ref": "e12",
  "value": "01234567890",
  "reason": "Il campo richiede 11 cifre numeriche per sbloccare il modulo"
}
```

**Garanzie di esecuzione e limiti:**
1.  **Stessi registratori, stesse prove:** l'azione decisa dal modello viene eseguita dal driver **dentro il container** su Playwright/pilota con gli stessi breakpoint `DOMDebugger`, V8 coverage e recorder server della Passata 1. Pertanto, se l'azione riesce e raggiunge una nuova schermata o un nuovo handler, l'arco risultante ha grado `observed` autentico (il modello guida la mano, la prova resta del runtime).
2.  **Nessun salto fuori origine né esecuzione arbitraria:** il driver accetta solo `ref` presenti nell'`a11y_tree` del turno corrente, blocca qualsiasi navigazione verso origini esterne non approvate dal proxy `egress` e non accetta mai codice JS o selettori arbitrari dal modello.
3.  **Budget rigidi e stop deterministico:** `MAX_TURNS_PER_GAP = 8`, `MAX_SPIDER_ACTIONS_PER_APP = 40`, `MAX_A11Y_CHARS = 12_000`; interruzione immediata se due turni consecutivi non mutano né l'URL né l'impronta dell'`a11y_tree`, oppure su errore di mascheramento Secretlint (fail-closed).

---

### 2.6 Grafo UI/UX nel Modello C e validazione dei flussi (`visual.py` + `llm_orchestrator.py`)

#### 1. Materializzazione deterministica degli archi UI e dei nodi di autenticazione

In [`daodan/core/visual.py`](../../daodan/core/visual.py) e nel collegamento verso `.daodan` (`project_rows.py`):

- **Specie invariate (24):** `dispositivo`, `applicazione`, `schermata`, `autenticazione`, `simbolo`, `servizio o API`, `database`, `coda`, `attore`... Nessuna 25ª specie `azione`.
  - Regola per `dispositivo`: se avvia o riceve autonomamente (sensore, POS, IoT) ha specie `attore`; se ospita un'app usata da una persona resta `dispositivo` (`fisico`) e l'attore è la persona.
- **Sblocco rispetto a `ui.json`:** oggi `visual._ui_nodes` ritorna subito se `ui.json` è `stub` (`visual.py:728`). Viene aggiornato per materializzare `dispositivo`, `applicazione` e `schermata` anche quando `observed-controls.json` contiene esplorazioni fresche sullo snapshot corrente (senza attendere il modello GGUF `daodan.ui`).
  - *In `develop`:* senza `ui.json` `ran`, ogni cartella esplorata sullo snapshot corrente è un'`applicazione` con le sue `schermata`; nessun `dispositivo`, perché `observed-controls.json` non registra la superficie. Una schermata vista dal browser ha stato `confirmed` (lo stato di un nodo non ammette `observed`: `project_rows.STATUS`); `observed` resta il grado dei suoi archi.
- **Verbi (`attiva`, `uses`, `usa`) e convenzione dei gradi:**
  - Nell'involucro (`visual.py`), i gradi usano l'inglese canonico del codice (`observed`, `inferred`, `declared`, `confirmed`, `uncertain`), mappato in italiano solo nel `.daodan`/corpus tramite `project_rows.GRADE_BACK` (`project_rows.py:27`).
  - `visual.py:781` sostituisce `triggers` con **`attiva`** (già mappato come equivalente in `app_view.py:935`). *Non ancora:* `viewer/src/words.ts` conta `triggers` («attivazione») e non `attiva`, e la voce chiede di ricostruire le pagine committate del viewer; `triggers` resta, senza famiglia in `node_model.EDGE_FAMILY`.
  - Per i legami verso `autenticazione` da servizi/moduli/DB si riusa **`uses`** (già emesso da `visual.py:286, 313, 760`), il tipo dell'involucro. `usa` è il tipo delle frecce della mappa di sistema (`system_map.ARROW_KINDS`, presente negli archi del corpus) e resta com'è: i due nomi vivono in due archivi diversi, e unificarli è una migrazione fuori da questa specifica.
  - **Archi `observed` (solo ciò che l'esploratore vede davvero):**
    - `schermata A --(attiva, status="observed")--> schermata B` per ogni pressione con `navigated`, anche di un controllo rivelato (`revealed`). *In `develop`.* B è la schermata del percorso di `navigated` (senza query, come le pagine osservate); un percorso che nessuna pagina esplorata né rotta statica nomina diventa la sua schermata. Nessun arco se B è A (cambia solo la query), per `left_the_app` né per `redirected` (una pagina, non una pressione). Le schermate parametriche (`/orders/1`) non si allineano alla rotta statica: resta al canale di validazione (2.6, parte 2).
    - `schermata A --(attiva, status="observed")--> simbolo H` per ogni pressione con `handler_id` risolto nello snapshot. *Non entra* (quinta misura: nessun progetto esplorato lo dava): lacuna `calls_unmapped`.
  - **Archi `inferred` / `declared` per autenticazione:**
    - `schermata A --(attiva, status="inferred")--> autenticazione` quando `auth_judge.py` rileva un accesso sulla schermata (o su un controllo che rinvia a un IdP).
    - `servizio o API | modulo | database --(uses, status="declared"|"inferred")--> autenticazione` quando gli step statici (OpenAPI/Compose/registro) o runtime (`api_auth_required`, `db_auth_failed`, `service_auth_failed`) individuano una barriera di autenticazione.
- **Famiglia e canale derivati in codice (zero nuove colonne in `edges`):**
  - Tabella esaustiva `EDGE_FAMILY` (accanto a `node_model.NATURE_OF`) su tutti i tipi di arco emessi dal codice e presenti nei 238 file del corpus:
    - `Struttura`: `contains`, `defines`, `member`, `on`, `workspace-member`, `realizzato da`
    - `Dipendenza`: `imports`, `dependency`, `dev-dependency`, `build-dependency`, `project-reference`, `assets`, `codegen`, `embeds`, `config`, `docs`, `tests`, `stessa informazione`
    - `Comunicazione`: `http`, `rpc`, `ipc`, `message`, `database`, `shared-storage`, `launches`, `uses`, `route`
    - `Flusso`: `attiva`, `calls`, `reads`, `writes`, `chiama`, `invia`, `riceve`, `ascolta`, `legge`, `scrive`, `trasferisce`, `trasforma`, `usa`
    - `stessa informazione` sta in `Dipendenza` e non in `Flusso`: non è un'azione, è un legame fra due copie dello stesso dato, e cambiarne una chiede di allineare l'altra.
  - **Regola per un tipo senza famiglia:** `edge_family(kind)` solleva `ValueError` nei test di contratto (impedendo l'introduzione di nuovi tipi non classificati) e, alla lettura di un file importato da un'altra versione, restituisce `None` emettendo un gap esplicito `unknown_edge_kind` — mai silenzio né famiglia indovinata.
  - Il canale `ui` è derivato automaticamente quando `source` o `target` ha specie `schermata`.
- **Chiave di identità degli archi UI paralleli:**
  - Per impedire il collasso di due pulsanti diversi sulla stessa `schermata A` che portano entrambi a `schermata B` (o allo stesso `simbolo H`), il `ref` dell'arco `attiva` include `(source_ref, target_ref, "attiva", control_name, event)` e salva `{control_name, control_role, event, opened_by?, revealed_count?}` negli attributi. *In `develop`:* `ref` `attiva:<A>-><B> click:<nome>` (l'evento è sempre `click`, la pressione di `explore.cjs`); attributi `control_name`, `control_role`, `event`, `opened_by` (`revealed_count` no: nessun uso); `project_rows._signature` aggiunge `control_name` ed `event` ai soli archi `attiva`.
  - **Limite noto esplicito:** se il nome accessibile del controllo cambia tra due revisioni, l'arco ha una nuova identità e gli edit manuali sul vecchio arco non lo seguono automaticamente.

#### 2. Flussi UI/UX (verbo dal tipo dell'arco) e validazione tramite il canale esistente

- **Rappresentazione nei flussi di `.daodan` ([`daodan/core/project_schema.sql`](../../daodan/core/project_schema.sql)):**
  - Un flusso UI/UX è una riga in `flows` (con `"ui_ux"` nella lista `types`, la chiave che `system_map.py:200-202` valida già contro `FLOW_TYPES`; a quella costante Python, priva di `CHECK` SQL, si aggiunge il valore, senza chiavi nuove), con le sue `variants`, `variant_endpoints` (`entry`/`outcome`), `steps`, `step_edges` e `step_transitions`.
  - **Verbo dal tipo dell'arco (zero modifiche alla tabella `steps`):** il verbo di un passo è `edges.kind` dell'arco che attraversa in `step_edges` e non si scrive una seconda volta in `steps.label`. L'elenco è chiuso e vale per qualsiasi progetto, 10 verbi:
    - *Passa il controllo:* `attiva` (una persona o un evento fa partire), `chiama` (chiede e aspetta la risposta), `invia` (manda e non aspetta), `riceve` (prende ciò che è arrivato), `ascolta` (resta in attesa). Nessun tipo di legame di `flows` prova `invia`, `riceve` o `ascolta`: fra due nodi con codice una freccia di questi tipi sta sui legami e afferma solo ciò che dicono (come ogni freccia provata, `_check_arrow` non legge `kind`); con un estremo senza codice è dichiarata con `cite`.
    - *Sposta dati:* `legge`, `scrive`, `trasferisce`
    - *Cambia dati sul posto:* `trasforma` (calcola, valida, converte dentro un nodo: l'arco parte e arriva sullo stesso nodo). Il file `.daodan` lo ammette: né `project_schema.sql` né `project_file._checks` vietano un arco con gli stessi estremi. `system_map._check_arrow` invece prova una freccia cercando i legami fra due nodi, e nessun legame fra due nodi prova `trasforma`: è una freccia dichiarata, come `stessa informazione`. `system_map._arrow` rifiuta una `trasforma` con estremi diversi; `_declared` chiede `cite`, un `path:line` che esiste in un file del nodo quando ha codice.
    - *Si appoggia senza muovere nulla:* `usa`
    - *Fuori dai verbi dei passi:* `stessa informazione` resta un tipo d'arco della mappa (lo stesso dato tenuto in due posti) ma non è il verbo di un passo: non è un'azione, e in un flusso lì non si mette nulla. Nel corpus di oggi 257 passi attraversano un arco di questo tipo, perché il generatore (`tests/references/project_files.py`) faceva un passo per ogni freccia: ora ne tiene l'arco senza passo, e i passi spariscono alla rigenerazione. `project_rows.from_envelope` rifiuta un passo su un arco `stessa informazione`; la lettura di un `.daodan` non lo rifiuta.
  - **Testo umano e controllo:** `steps.label` resta testo (l'app vi scrive oggi il tipo del passo, `project_rows.py:149`; il corpus la descrizione) e la lettura preferisce `edges.attributes_json["data"]` (`project_rows.py:606`). Diramazioni condizionali e cicli vivono in `step_transitions(from_step_version, ordinal, to_step_id, condition)` (`project_schema.sql:130-136`), senza creare passi privi di arco; così resta invariata anche la firma di identità del passo per primo arco in `project_rows.py:240`.
  - **Azioni composte e riuso:** «Login» resta un flusso composto di passi atomici (es. `attiva` → `chiama` → `legge` → `scrive` → `attiva`), mai un verbo atomico. Ogni passo referenzia gli `edge_id` reali tramite `step_edges` (`steps_using_edge`), quindi la domanda «quali flussi condividono questa azione UI?» è una query diretta sull'`edge_id`.
- **Validazione IA nel canale esistente ([`daodan/core/llm_orchestrator.py`](../../daodan/core/llm_orchestrator.py) + `codebase_map_flows`):**
  1. [`daodan/core/system_brief.py`](../../daodan/core/system_brief.py) estende il brief deterministico con una sezione compatta `UI & Accessi`: riepilogo degli archi `attiva` osservati (ciascuno con il proprio **`ref`** della corsa), elenco degli accessi `AuthRecord` (marcando esplicitamente i `marked: false` da disambiguare) e le lacune di accesso UI/API/DB/CI.
  2. Il motore configurato dell'App (`engines.py` via Mukade CLI) o l'assistente MCP esterno lavora nel ciclo `llm_orchestrator.run_task` usando `codebase_map_flows` (stessi `ROUNDS = 3` e `capture_refusals`) per:
     - consolidare schermate parametriche (`/orders/1`, `/orders/2` → schermata `/orders/{id}` allineata alla rotta statica di Step 5);
     - disambiguare gli accessi con `marked: false` (es. confermare se un campo password isolato è un login oppure una chiave API in impostazioni, citando il file del componente letto tramite i tool MCP mascherati);
     - comporre e nominare i flussi UI/UX (`steps` che citano il **`ref`** di un arco della corsa, di tipo `ARROW_KINDS`, con eventuali `step_transitions` condizionali e nodi `autenticazione` collegati).
  3. **Verifica meccanica lato macchina e salvataggio `.daodan`:** `flows.py` / `system_map.py` rifiuta qualsiasi passo che citi un `ref` inesistente nella corsa, qualsiasi freccia di tipo fuori da `ARROW_KINDS` (lo fa già `system_map.py:177`), qualsiasi tentativo di promuovere un arco da `inferred` a `observed` e qualsiasi classificazione di accesso priva di citazione `path:line` valida nello snapshot. Al salvataggio del `.daodan`, `project_rows.assign` traduce ogni `ref` nel corrispondente `edge_id` stabile dentro `step_edges`.

---

## Alternatives Considered

Questa sezione raccoglie le scelte architetturali scartate durante la progettazione del modulo e gli strumenti/approcci già valutati e scartati nella proposta iniziale del 2026-11-29.

### Alternative architetturali valutate per grafo UI, pipeline e canali IA

#### Alternativa A: Azione UI solo come passo di flusso (`steps`), senza archi `attiva` in `edges`

*   **Pro:** schema `nodes` e `edges` invariato; zero lavoro su chiavi di archi paralleli in `visual.py`.
*   **Contro:** nessun grafo di navigazione `schermata -> schermata` o `schermata -> simbolo` finché un flusso non viene costruito; azioni condivise tra più schermate o flussi (es. «Esci») duplicate in ogni variante.
*   **Motivo del rifiuto:** Rifiutata dall'autore: non produce il grafo di navigazione UI prima dei flussi, mentre i dati (`navigated`, `handler_id`, `revealed`) sono già raccolti da `explore.cjs` e il Modello C li espone subito in `edges`.

#### Alternativa B: Azione / controllo UI come 25ª specie in `nodes`

*   **Pro:** ogni controllo osservato (anche privo di transizione uscente) avrebbe un proprio `node_id` selezionabile e modificabile a mano nel `.daodan`.
*   **Contro:** rompe l'elenco chiuso delle 24 specie in `node_model.py` e `project_schema.sql` (`CHECK (species IN (...))`), gonfia la mappa strutturale con centinaia di controlli foglia e lega l'identità di un nodo a un nome accessibile letto a runtime.
*   **Motivo del rifiuto:** Rifiutata dall'autore: un controllo UI non risponde alla domanda strutturale «dov'è?» e `step_edges` (`steps_using_edge`) risolve già la condivisione di un'azione tra più flussi interrogando l'`edge_id`, togliendo a questa alternativa il suo vantaggio principale.

#### Alternativa C: Nuovo Step 8 dedicato (`explore_ui`, pipeline a 9 step)

*   **Pro:** separazione visibile come step di primo livello in `pipeline.IDS` e nella barra di avanzamento dell'App.
*   **Contro:** rompe il contratto a 8 step di `docs/specs/architettura.md` (`pipeline.IDS`, `events`, UI `T1.E`, test della pipeline) e obbliga a riavviare i servizi Compose/CI fra Step 7 e Step 8 oppure a introdurre un handoff di pod vivo tra step.
*   **Motivo del rifiuto:** Rifiutata dall'autore: `pipeline/plan.py:191` espone già le azioni distinte `observe` ed `explore` dentro `run_and_observe`, permettendo pausa/ripresa separate e pod di servizi condiviso senza toccare gli 8 step.

#### Alternativa D: Nuovi «box» dedicati per la validazione offline dei flussi UI/UX e degli accessi (`ui_flows` / `auth_review` / `ui_analysis`)

*   **Pro:** configurazione separata per singolo compito di classificazione/validazione tramite `DAODAN_TASK_*`.
*   **Contro:** duplica il meccanismo di orchestrazione e verifica già presente in `llm_orchestrator.py` + `codebase_map_flows`, introduce ulteriori record su disco e tratta un «box» (che è solo un'interfaccia I/O verso una generica IA) come un sottosistema di analisi separato.
*   **Motivo del rifiuto:** Rifiutata dall'autore: i canali a schema chiuso servono solo come interfaccia I/O puntuale verso una generica IA (`commands` per gli script e il canale live dello spider in `explore`); la validazione dei flussi UI/UX e degli accessi ambigui entra nel canale di orchestrazione già esistente (`llm_orchestrator.py` + `codebase_map_flows`).

#### Alternativa E: Nuova colonna `steps.verb` in `project_schema.sql` o passi di controllo (`decide`/`ripete`/`attende`/`termina`) privi di `step_edges`

*   **Pro:** separa formalmente verbo chiuso e descrizione testuale in `steps`, e consente passi di controllo indipendenti da un arco.
*   **Contro:** una nuova colonna in `steps` cambia il DDL e fa rifiutare subito tutti i 238 `.daodan` esistenti del corpus (`project_file.open_project` verifica l'uguaglianza esatta dello schema); ammettere passi senza `step_edges` rompe inoltre la firma di identità per primo arco in `project_rows.py:240` e sdoppia la regola di validazione. Chiudere `steps.label` su un elenco di verbi, senza colonne nuove, è scartato per lo stesso motivo di fondo: nel corpus `label` è testo libero e il verbo starebbe scritto due volte, in `label` e in `edges.kind`.
*   **Motivo del rifiuto:** Scartata: il verbo si ricava già dal tipo dell'arco del passo (`step_edges` → `edges.kind`, chiuso da `system_map.ARROW_KINDS`), `steps.label` e `edges.attributes_json["data"]` portano la descrizione e `step_transitions` gestisce già rami condizionali e loop (`project_schema.sql:130-136`).

#### Alternativa F: Solo spider IA dall'inizio (senza Passata 1 programmatica)

*   **Pro:** un solo driver di navigazione per form semplici e flussi multi-step.
*   **Contro:** consuma token e latenza su ogni pulsante e link che `explore.cjs` raggiunge già a costo zero in modo deterministico, rende i risultati non ripetibili tra corse e non funziona quando l'utente non configura un motore IA.
*   **Motivo del rifiuto:** Scartata sul piano tecnico e per i principi di `AGENTS.md` (minimalismo e token saving): la Passata 1 programmatica garantisce copertura deterministica a 0 token, mentre il canale spider IA interviene solo sulle lacune residue con budget chiuso.

#### Alternativa G: Proxy wire-protocol L4 sul loopback del pod per intercettare errori di autenticazione DB

*   **Pro:** catturerebbe pacchetti di errore auth di Postgres, MySQL, Redis, MongoDB e AMQP indipendentemente dal formato di log del server o del client.
*   **Contro:** richiede di mantenere un proxy/parser di protocollo binario L4 per ciascun motore DB dentro il pod, riscrivendo porte/endpoint delle connessioni e introducendo complessità operativa e rischi di incompatibilità TLS.
*   **Motivo del rifiuto:** Scartata sul piano tecnico (minimalismo e Regola d'oro): PostgreSQL 15+ (`jsonlog`) e MongoDB 4.4+ espongono già log JSON strutturati ufficiali; per i motori privi di uscita JSON nativa resta sufficiente un lettore minimo sui soli codici di protocollo canonici con motivazione esplicita.

---

### Strumenti e approcci valutati e scartati per il riconoscimento e il superamento degli accessi

| Alternativa | Pro | Contro | Motivo del rifiuto |
| --- | --- | --- | --- |
| **Mozilla Fathom** (ruleset per moduli di login) | Riconosce pagine prive di attributi HTML standard | Modello addestrato da mantenere e distribuire | Scartata: entra in valutazione solo se una misura su progetti reali mostra falsi negativi rilevanti con gli attributi standard |
| **OWASP ZAP** (rilevamento autenticazione) | Rilevamento maturo su traffico HTTP | Proxy Java pesante come dipendenza nel container | Scartata come dipendenza (resta solo l'idea della rivalutazione dopo il tentativo di accesso) |
| **`@buttercup/locust` / `credential-field-detector`** | Copre molti nomi comuni di campi | Basati su liste di parole su etichette e nomi | Scartata: viola la Regola d'oro di `AGENTS.md` (regole scritte a mano su parole) |
| **Test dell'interfaccia fatti dalla persona sul browser dell'host** | Supera qualsiasi login o CAPTCHA a mano | Richiede intervento manuale continuo e viola l'automazione nel container | Rifiutata dall'autore (proposta 2026-11-29): l'esplorazione deve farla Daodan nel container |
| **Registrazione automatica di un nuovo account** | Non richiede credenziali preesistenti | Moduli arbitrari, email di conferma, scritture imprevedibili nel DB dell'app | Scartata: fragile, non generale e fonte di effetti collaterali |
| **Credenziali lette dai file `.env` d'esempio** | Zero input umano | Sono segnaposto fittizi; riconoscere quale chiave è utente/password richiede regole sui nomi | Scartata: non affidabile e in violazione della Regola d'oro |
| **Pausa a metà corsa per chiedere credenziali (come il popup host)** | Evita di riavviare il container | Variabili d'ambiente e `storageState` vanno iniettati prima dell'avvio del processo | Scartata: ripetere il solo modulo/app fermato a fine corsa è più semplice ed economico |
| **Parsing delle eccezioni delle librerie HTTP (`requests.ConnectionError`, `httpx.ConnectError`)** | Intercetta errori lato client nei test | Richiede una regola per ogni libreria di ogni linguaggio | Scartata: sostituita dall'incrocio del log strutturato del proxy `egress` con gli host del registro servizi |

--------------------------------------------------------------------------------

## Non-Functional Requirements

### Sicurezza e gestione segreti

| Minaccia | Controllo obbligatorio |
| --- | --- |
| Il codice analizzato legge le credenziali inserite nel container | Inevitabile per definizione: la finestra impone «solo account e chiavi di prova»; l'uscita verso rete resta bloccata dal proxy `egress` salvo host approvati esplicitamente |
| Fuga di credenziali/token in log, `observed-controls.json`, coverage o `AuthRecord` | Ogni valore inserito dalla persona viene registrato nelle maschere dinamiche di `secret_mask` prima dell'avvio del container; query string e `userinfo` dei DSN vengono sempre rimossi prima della persistenza |
| Fuga di segreti nei prompt del canale spider live o della validazione flussi | Ogni input testuale (`a11y_tree`, `system_brief`, risposte tool MCP) passa da `secret_mask` fail-closed: se il mascheramento non è disponibile o fallisce, la chiamata IA non parte |
| Persistenza impropria dello stato di sessione Playwright (`storageState` / `sessionStorage`) | Conservato solo nella cartella effimera della corsa, mai nel manifesto né in `.daodan` né nei report; eliminato al termine dell'analisi |
| Azioni distruttive su servizi remoti reali (Auth0, Firebase, staging) | Doppia barriera: approvazione host via `egress` + avviso esplicito nella finestra credenziali + politica di esecuzione decisa in `Q1` |
| Prompt injection dall'albero di accessibilità della pagina analizzata verso lo spider IA | Lo spider può emettere **solo** JSON conforme allo schema chiuso con `ref` presenti nella lista del turno corrente; nessun testo libero diventa comando di shell o JS eseguito nel browser |

### Prestazioni e budget token

- **Passata 1 programmatica (`explore`):** 0 token IA; limiti controllati di `explore.cjs` (25 pagine, 300 pressioni, 900 s, profondità 3) con pod di servizi condiviso fra `observe` ed `explore` per evitare doppi avvii di Postgres/Redis/Keycloak.
- **Passata 2 canale spider IA (`explore`):** spenta di default se non è configurato un motore; quando attiva, capped a `MAX_TURNS_PER_GAP = 8`, `MAX_SPIDER_ACTIONS_PER_APP = 40`, `MAX_A11Y_CHARS = 12_000` (solo accessibilità, mai HTML completo).
- **Riuso e invalidazione:** [`daodan/core/dynamic/execution_cache.py`](../../daodan/core/dynamic/execution_cache.py) riusa le corse completate (`ran`) a parità di snapshot, scelte di comandi, stato `egress` e stato delle risposte credenziali (includendo nella chiave di cache solo il digest delle risposte/presenza nel `keyring`, mai i valori segreti).

### Rollout, impatto DDL e cancello anti-overfitting

- **Impatto reale su `project_schema.sql` (`project_file.open_project`):**
  - Tutti i passi su grafo UI, archi `attiva`, `EDGE_FAMILY`, flussi UI/UX (verbo dal tipo dell'arco), riconoscimento accessi e spider IA **non toccano `project_schema.sql`**: i 238 file `.daodan` del corpus restano validi.
  - Il solo passo che introduce la tabella `credential_answers` modifica il DDL di formato v1: per il controllo di uguaglianza esatta in `project_file.py:82-85`, **non è retrocompatibile** e richiede la rigenerazione dei `.daodan` esistenti (inclusi i 238 del corpus), consentita in v1 pre-rilascio (`T2.E.13`). Per isolare l'impatto, questa modifica DDL resta confinata al solo incremento della persistenza «Non chiedere più».
- **Cancello di misura prima del codice (`AGENTS.md`, «Niente overfitting»):** prima di scrivere codice per gli archi `attiva` o per i rilevatori DB/API, si definisce ed esegue su Modal in `benchmarks/` la misura multi-progetto con regola di decisione scritta in anticipo:
  1. *Grafo UI:* su almeno 4 progetti web/webview reali del corpus, contare per progetto quante pressioni di `explore.cjs` danno `navigated`, quante `handler_id`, quante entrambi e quante nessun effetto, verificando l'utilità degli archi prima di materializzarli.
  2. *Accessi API/DB/UI:* su almeno 4 progetti reali (1 con setup Playwright, 1 con servizio auth/DB in Compose, 1 con IdP remoto, 1 senza test di login), misurare schermate raggiunte prima/dopo, lacune emesse con causa corretta e numero di richieste alla persona (meno sono, meglio è).
- **Opt-in e rollback:** `run_and_observe` resta spento di default (`run_commands = "none"`); la Passata 2 spider IA resta disattivata se nessun motore è configurato; ogni adattatore fallito emette una lacuna senza bloccare il grafo statico.

--------------------------------------------------------------------------------

### Additional Resources

*   [`architettura.md`](architettura.md) — Contratto della pipeline a 8 step, superfici attive/differite e modello dei nodi.
*   [`2026-12-09-motori-vago-mukade.md`](2026-12-09-motori-vago-mukade.md) — Contratto del motore unico via Vago CLI e Mukade CLI.
*   [`../architecture/steps/04-find-modules.md`](../architecture/steps/04-find-modules.md) e [`../architecture/steps/07-run-and-observe.md`](../architecture/steps/07-run-and-observe.md) — Contratti correnti degli step 4 e 7.
*   [`../architecture/services/ai-touchpoints.md`](../architecture/services/ai-touchpoints.md) — Inventario dei punti di contatto IA e dei confini Secretlint.
*   [`../../daodan/core/project_schema.sql`](../../daodan/core/project_schema.sql) — Schema SQLite formato v1 del file `.daodan`.

### Future Improvements

*   **Piloti nativi delle superfici differite (`T4.A`):** Android (`uiautomator dump` + autofill hints AndroidX in emulatore), Desktop Linux (AT-SPI su `Xvfb`) e Windows (UI Automation), che si innesteranno direttamente sul contratto `AuthRecord` + `observed-controls.json` senza cambiare `auth_judge.py`, `visual.py` né `ui_spider.py`.
*   **Raccolta sessioni per altri runner e2e:** estendere la raccolta sessioni oltre Playwright a Cypress e Selenium (oggi lacuna `session_not_harvested`).
*   **Corrispondenza automatica (`identity_match`) su controlli rinominati:** se la misura sul corpus mostra frequenti rinomine di etichette accessibili tra revisioni con edit manuali sugli archi `attiva`, aggiungere una proposta `identity_match` in `project_rows.py` per riconciliare gli archi paralleli rinominati.
*   **Consolidamento del nome storico `daodan/core/boxes/`:** il refactor separato ha introdotto `daodan/core/delegated_tasks/`.

--------------------------------------------------------------------------------

## Detailed Implementation Plan

> **Ordine vincolante di esecuzione:** la Fase A (`benchmarks/ui-flows-auth/`) gira e fissa i numeri su Modal **prima** di scrivere il codice di materializzazione degli archi (`Fase D`) e dei rilevatori API/DB (`Fase B`). La modifica del DDL (`project_schema.sql`, elemento 26) è isolata nella Fase E in modo da non invalidare i 238 `.daodan` del corpus durante le fasi precedenti. Nessuna compilazione, build o test si esegue sulla macchina locale (`AGENTS.md`).

### Target Files to Create/Modify

#### Fase A — Cancello anti-overfitting (misura preventiva su Modal)

#### 1. `benchmarks/ui-flows-auth/README.md` (Crea)
*   **Type / Scope:** Benchmark specification & decision rule.
*   **Proposed Changes:** Definisce il corpus di prova (≥ 4 app web/webview reali + ≥ 4 progetti con setup Playwright, servizio auth/DB in Compose, IdP remoto e login non testato), i parametri misurati (pressioni con `navigated`, con `handler_id`, con entrambi e senza effetto; schermate raggiunte prima/dopo; falsi positivi/negativi sugli accessi; richieste per progetto) e la regola di decisione scritta prima di eseguire la misura.

#### 2. `benchmarks/ui-flows-auth/modal_measure.py` (Crea)
*   **Type / Scope:** Modal benchmark runner (Python).
*   **Proposed Changes:** Esegue `explore.cjs` e le corse di osservazione sul corpus dentro Modal, aggregando i conteggi per progetto in JSON riproducibili e verificando le soglie fissate nel README prima che entri il codice di produzione.

#### Fase B — Riconoscimento programmatico esteso degli accessi (UI, API, backend, DB, CI)

#### 3. `daodan/core/dynamic/auth_judge.py` (Crea)
*   **Type / Scope:** Python core module (puro lato host, zero esecuzione di codice del progetto).
*   **Proposed Changes:** Implementa lo schema canonico `AuthRecord`, il giudice unificato `judge_ui(evidence)` (portando in Python le regole pure di `login_wall.cjs` per riuso da tutte le superfici), `judge_api(evidence)` (`401`/`403` + `WWW-Authenticate` RFC 6750/7617, gRPC `16`/`7`, mTLS, OpenAPI `securitySchemes`), `judge_service(proxy_events, registry)`, `judge_database(dsn_records, structured_logs, protocol_stderr)` (priorità a Postgres `jsonlog` `sql_state_code` e MongoDB JSON `attr.code`; deroga documentata per soli codici canonici di protocollo dove manca JSON nativo), `judge_ci(ci_facts)` e il mapper verso le lacune tipizzate (`login_not_passed`, `login_rejected`, `api_auth_required`, `service_auth_failed`, `db_auth_failed`, `secret_not_given`, `session_not_harvested`, `access_not_readable`), garantendo la rimozione di query string e `userinfo` da ogni record.

#### 4. `daodan/core/premap/renovate.py` (Modifica)
*   **Type / Scope:** Python pre-map adapter + container command (Step 4).
*   **Proposed Changes:** Nel comando container che legge già `.github/workflows` con il pacchetto `yaml` di Renovate, integra il parser ufficiale `@actions/expressions` (MIT) per distinguere riferimenti al contesto `secrets` (`secret_not_given` con `declared_in`) da espressioni non segrete (`matrix.*`, `github.*`). Su `.gitlab-ci.yml` emette `secret_not_given` con `source: "gitlab_variable"` per variabili referenziate e non definite nel file.

#### 5. `daodan/core/premap/compose.py` (Modifica)
*   **Type / Scope:** Python pre-map adapter (Step 4).
*   **Proposed Changes:** Analizza gli URI/DSN dichiarati nei servizi Compose e nei file `.env` d'esempio tramite `urllib.parse.urlsplit` (RFC 3986) per estrarre `AuthRecord` (`layer: "database"`, `kind: "dsn"`, `protocol`, `env_vars` referenziati) scartando sempre qualsiasi valore di password; raccoglie i nomi delle variabili auth dichiarate nelle definizioni `environment` dei servizi DB/broker del pod.

#### 6. `daodan/core/entry_points/__init__.py` (Modifica)
*   **Type / Scope:** Python Step 5 orchestrator.
*   **Proposed Changes:** Aggiunge l'estrazione statica (via parser YAML/JSON ufficiale, zero regex) degli schemi `components.securitySchemes` / `security` da specifiche OpenAPI 3.x / Swagger 2.0 presenti nel progetto e dei metadati di autenticazione gRPC dove dichiarati, salvandoli nel record di Step 5 come `AuthRecord` (`provenance: "static"`).

#### 7. `daodan/data/registry-additions.json` e `daodan/data/service-registry.json` (Modifica)
*   **Type / Scope:** Global service catalog data.
*   **Proposed Changes:** Arricchisce le voci `type: "autenticazione"` con `hosts` canonici (es. `login.microsoftonline.com`, `identitytoolkit.googleapis.com`, pattern di dominio IdP ufficiali) e segni `env` ciascuno documentato con il caso reale, rigenerando `service-registry.json` tramite `daodan/core/registry_build.py`.

#### 8. `daodan/core/container.py` (Modifica)
*   **Type / Scope:** Container & pod runtime orchestration (Python).
*   **Proposed Changes:** Supporta l'abilitazione opzionale di `log_destination=jsonlog` sui container Postgres 15+ avviati in `beside`/`start_pod` (senza sovrascrivere config utente incompatibili); raccoglie i log strutturati dei servizi DB del pod e gli eventi host del proxy `egress` (`{host, port, state}`) a fine esecuzione per `auth_judge.py`; consente il riuso di uno stesso pod vivo fra le azioni `observe` ed `explore` nella stessa corsa.

#### 9. `daodan/core/dynamic/login_wall.cjs` (Modifica)
*   **Type / Scope:** Container Node.js Playwright helper.
*   **Proposed Changes:** Estende `observe()` per registrare su fetch/XHR `401`/`403` lo schema `WWW-Authenticate` (troncato a 80 char, privo di segreti), il solo nome dello schema `Authorization` inviato (es. `Bearer`, `Basic`, mai il token) e l'eventuale header `grpc-status` (`16`/`7`), restituendo evidenze compatibili con `auth_judge.py`.

#### 10. `daodan/core/dynamic/__init__.py` (Modifica)
*   **Type / Scope:** Step 7 (`run_and_observe`) coordinator (Python).
*   **Proposed Changes:** Coordina il ciclo di vita del pod condiviso fra `observe` ed `explore`; invoca `auth_judge.py` sui risultati di Step 4–5, sugli esiti dei runner test, sui log strutturati dei servizi pod e sugli eventi del proxy `egress`; incrocia l'`handler_id` del pulsante di login osservato in `explore` con le funzioni eseguite in `observe` per emettere `login_not_tested`; espone le richieste credenziali residue per lo stato `awaiting_credential`.

#### Fase C — Canale `commands` (`prepares`/`builds`), sessioni Playwright e spider IA live (`explore`)

#### 11. `daodan/core/delegated_tasks/commands.py` (Modifica)
*   **Type / Scope:** Generic AI channel for execution scripts (Python).
*   **Proposed Changes:** Aggiorna `ASKED` da `("starts", "tests")` a `("prepares", "builds", "starts", "tests")` (lasciando `debug` fuori da `ASKED`) e aggiorna `_schema()`, `SYSTEM` e `check()` per associare un comando `prepares` come pre-passo della build o dell'avvio corrispondente, mantenendo il grado `proposto` e nessuna modifica alla tabella `commands` di `project_schema.sql`.

#### 12. `daodan/core/dynamic/runner.py` (Modifica)
*   **Type / Scope:** Container process lifecycle runner (Python).
*   **Proposed Changes:** Accetta un pod servizi già avviato (condiviso con `observe`) ed esegue l'eventuale pre-passo `prepares` confermato prima della `build` o dello `start` nel container, iniettando le variabili d'ambiente fornite per la sola corsa corrente.

#### 13. `daodan/core/dynamic/playwright_prepare.cjs` e `daodan/core/dynamic/playwright_controls.cjs` (Modifica)
*   **Type / Scope:** Container Node.js Playwright preload & inspector.
*   **Proposed Changes:** `playwright_prepare.cjs` espone eventuali progetti `setup` dichiarati con dipendenza e `storageState`. `playwright_controls.cjs` aggancia ogni `BrowserContext` e, quando una pagina giudicata login da `login_wall.judge` diventa una schermata autenticata della stessa origine, salva `context.storageState({ indexedDB: true })` e un dump di `sessionStorage` per origine in un file effimero nella cartella della corsa.

#### 14. `daodan/core/dynamic/explore.cjs` (Modifica)
*   **Type / Scope:** Container Node.js UI explorer driver.
*   **Proposed Changes:** Carica `storageState` + `sessionStorage` (`addInitScript`) in ogni contesto pulito; dopo ogni pressione rivaluta la pagina con `login_wall.judge` marcando `ended_session` e attivando la ri-raccolta fino a `MAX_REHARVEST = 3`; applica credenziali di prova nei soli campi di `asks` (emettendo `login_rejected` se il muro resta); rispetta la modalità remota scelta in `Q1`; aggiunge un canale JSON-lines su stdio per eseguire singole azioni validate della Passata 2 (`fill`/`select`/`press`/`back`) sotto gli stessi breakpoint `DOMDebugger`, V8 coverage e recorder server.

#### 15. `daodan/core/dynamic/ui_spider.py` (Crea)
*   **Type / Scope:** Live AI spider channel adapter (Python, su `engines.py` / Mukade CLI).
*   **Proposed Changes:** Implementa il loop interattivo della Passata 2 in `explore`: costruisce il payload compatto (`url`, `goal`, `known_routes`, `a11y_tree` ≤ `MAX_A11Y_CHARS = 12_000`, `recent_steps`, `budget_left`), passa tutto a `secret_mask` fail-closed, invoca `engines.py` con JSON Schema chiuso (`action`, `ref`, `value`, `reason`), valida con `Draft202012Validator` che `ref` esista nell'albero del turno, impone i tetti (`MAX_TURNS_PER_GAP = 8`, `MAX_SPIDER_ACTIONS_PER_APP = 40`, stop dopo 2 turni identici) e registra ogni turno e scarto nel record della corsa.

#### 16. `daodan/core/dynamic/app.py` (Modifica)
*   **Type / Scope:** Python UI exploration planner & orchestrator (`explore`).
*   **Proposed Changes:** Esegue il solo progetto Playwright `setup` prima di `explore` quando dichiarato; passa sessione e credenziali a `explore.cjs`; avvia opzionalmente `ui_spider.py` solo quando è configurato un motore e la Passata 1 lascia lacune superabili (escludendo CAPTCHA/SMS/WebAuthn/`host_denied`); garantisce la cancellazione dei file di sessione in un blocco `finally` al termine della corsa.

#### 17. `daodan/core/dynamic/execution_cache.py` (Modifica)
*   **Type / Scope:** Dynamic run caching & retry policy (Python).
*   **Proposed Changes:** Integra nella chiave di cache il digest delle risposte credenziali (`credential_answers` + soli nomi delle chiavi presenti nel `keyring`, mai valori) e inserisce `awaiting_credential`, `login_rejected`, `api_auth_required`, `service_auth_failed` e `db_auth_failed` tra le lacune che invalidano il riuso quando cambia lo stato delle credenziali.

#### Fase D — Grafo UI/UX nel Modello C e validazione flussi nel canale esistente

#### 18. `daodan/core/node_model.py` (Modifica)
*   **Type / Scope:** Core graph taxonomy & derived properties (Python).
*   **Proposed Changes:** Aggiunge `EDGE_FAMILIES` (`Struttura`, `Dipendenza`, `Comunicazione`, `Flusso`), la mappa esaustiva `EDGE_FAMILY` su tutti i tipi d'arco emessi (`contains`, `defines`, `member`, `on`, `workspace-member`, `imports`, `dependency`, `dev-dependency`, `build-dependency`, `project-reference`, `assets`, `codegen`, `embeds`, `config`, `docs`, `tests`, `http`, `rpc`, `ipc`, `message`, `database`, `shared-storage`, `launches`, `uses`, `route`, `attiva`, `calls`, `reads`, `writes`, `chiama`, `invia`, `riceve`, `ascolta`, `legge`, `scrive`, `trasferisce`, `trasforma`, `usa`, `stessa informazione`), `edge_family(kind)` (con controllo stretto nei test e `None` + gap `unknown_edge_kind` su file importati), `edge_channel(source_species, target_species)` (`"ui"` per estremi `schermata`). I verbi dei passi sono `system_map.ARROW_KINDS`: nessuna costante nuova.

#### 19. `daodan/core/visual.py` (Modifica)
*   **Type / Scope:** Envelope graph builder (Python).
*   **Proposed Changes:** Aggiorna `_ui_nodes` perché materializzi `dispositivo`, `applicazione` e `schermata` anche con `ui.json` `stub` quando `observed-controls.json` è fresco sullo snapshot corrente; sostituisce `relation("triggers", ...)` con `relation("attiva", ...)` (`uses` e `usa` invariati); emette archi `attiva` con `status="observed"` per `schermata -> schermata` (`navigated`) e `schermata -> simbolo` (`handler_id`) con `ref` univoco su `(source, target, "attiva", control_name, event)` e attributi del controllo; emette nodi `autenticazione` e archi `attiva` (`inferred`) / `uses` (`declared` o `inferred`) da `AuthRecord`; applica la regola `dispositivo` (`attore` vs `fisico`); lascia i controlli senza effetto fuori dall'involucro (solo in `observed-controls.json`). *In `develop` dopo la quinta misura:* lo sblocco (senza `dispositivo`) e gli archi `schermata -> schermata`; restano fuori la sostituzione di `triggers`, `schermata -> simbolo`, `autenticazione` e la regola `dispositivo`.

#### 20. `daodan/core/project_rows.py` (Modifica)
*   **Type / Scope:** Envelope-to-`.daodan` row projection & identity (Python).
*   **Proposed Changes:** Include `(control_name, event)` dagli attributi nella firma di identità degli archi `attiva` paralleli (`_signature`) per evitare collisioni; non modifica lo schema SQL di `steps`, `edges` o `nodes` e lascia `steps.label` testo; mantiene la traduzione `ref -> edge_id` in `assign` e la firma dei passi per primo arco. *In `develop`.*

#### 21. `daodan/core/system_map.py` e `daodan/core/flows.py` (Modifica)
*   **Type / Scope:** Flow model & mechanical validator (Python).
*   **Proposed Changes:** Aggiunge `"ui_ux"` a `system_map.FLOW_TYPES` ed estende `system_map.ARROW_KINDS` con `invia`, `riceve`, `ascolta` e `trasforma`; un passo di flusso accetta ogni tipo tranne `stessa informazione`, che resta solo arco della mappa; estende il validatore meccanico dietro `codebase_map_flows` per accettare consolidamento schermate parametriche, disambiguazione `marked: false` (richiedendo citazione `path:line` valida nello snapshot) e flussi UI/UX (`steps` ciascuno legato a un `ref` d'arco esistente nella corsa, di tipo `ARROW_KINDS`, `step_transitions` valide per rami/loop), rifiutando ogni passo senza `ref` valido o tentativo di promuovere `inferred` a `observed`.

#### 22. `daodan/core/system_brief.py` e `daodan/core/llm_orchestrator.py` (Modifica)
*   **Type / Scope:** Deterministic brief & existing AI flow-validation orchestrator (Python).
*   **Proposed Changes:** `system_brief.py` aggiunge la sezione compatta `UI & Accessi` (archi `attiva` osservati con i loro `ref`, nodi `autenticazione`, `AuthRecord` con `marked: false` e lacune UI/API/DB/CI). `llm_orchestrator.py` integra nei prompt canonici `LINKS`/`MAP` le istruzioni di consolidamento schermate, disambiguazione accessi e composizione dei flussi UI/UX dentro il ciclo `run_task` esistente (`ROUNDS = 3`, `capture_refusals`).

#### Fase E — Deposito credenziali, mascheramento dinamico, API e UI Imago/Sigrid

#### 23. `daodan/core/secret_mask.py` (Modifica)
*   **Type / Scope:** Fail-closed secret masking (Python).
*   **Proposed Changes:** Aggiunge un registro temporaneo per corsa (`register_runtime_secret` / `clear_runtime_secrets`, solo in RAM) così che ogni credenziale di prova inserita dalla persona venga mascherata in tutte le uscite del container, nei log, nei report e nei prompt IA prima che lascino il processo.

#### 24. `daodan/core/credentials.py` (Crea)
*   **Type / Scope:** Credential store & request coordinator (Python).
*   **Proposed Changes:** Gestisce salvataggio/lettura/rimozione nel `keyring` di sistema (indicizzato per `(repository_uri, chiave)`, politica durata da `Q3`, mai scritto in `.daodan` o su disco in chiaro), integra le risposte «Non chiedere più» e costruisce l'elenco di richieste pendenti `awaiting_credential` dalle lacune di `auth_judge.py`.

#### 25. `daodan/core/pipeline/plan.py` (Modifica)
*   **Type / Scope:** Pipeline plan model (Python).
*   **Proposed Changes:** Aggiunge `"awaiting_credential"` ad `ACTION_STATES` (accanto ad `"awaiting_approval"`) e popola i metadati non segreti delle credenziali mancanti (`scope`, `name`, `asks`, `reason`, `remote_host?`) sulle azioni `observe` ed `explore`.

#### 26. `daodan/core/project_schema.sql` e `daodan/core/project_file.py` (Modifica — *passo isolato per impatto DDL*)
*   **Type / Scope:** SQLite project schema v1 & project file manager.
*   **Proposed Changes:** Aggiunge a `project_schema.sql` la tabella `credential_answers(scope TEXT, name TEXT, answer TEXT CHECK (answer IN ('never')), author TEXT, answered_at TEXT, PRIMARY KEY (scope, name))` simmetrica a `network_answers`, e i metodi `credential_answers`, `reply_credential` e `adopt_credentials` in `project_file.py`. **Impatto:** invalida i `.daodan` esistenti (inclusi i 238 del corpus) per il controllo esatto in `_expected_schema()`; rigenerazione del corpus eseguita insieme a questo commit.

#### 27. `daodan/core/app.py` (Modifica)
*   **Type / Scope:** Local App HTTP service (Python).
*   **Proposed Changes:** Espone `GET /api/app/credentials` (sole richieste e stati `set`/`missing`/`never`, mai valori) e `POST /api/app/credentials` (salva nel `keyring` o in `credential_answers`, registra in `secret_mask` e rilancia in modo mirato il solo modulo/app fermato in `observe` o `explore`).

#### 28. `viewer/app/credentials.ts` (Crea) e `viewer/app/requests-drawer.tsx`, `viewer/app/requests.ts`, `viewer/app/plan.ts`, `viewer/app/server.ts`, `viewer/app/model.ts` (Modifica)
*   **Type / Scope:** TypeScript / React UI (solo componenti `@acaprino/sigrid` e `@acaprino/imago`, nessuna classe o stile proprio).
*   **Proposed Changes:** Aggiunge il modulo logica pura `credentials.ts` (tipizzazione delle richieste, mapping da `asks` a tipo di input, avvisi per host remoto) e integra nel cassetto richieste (`requests-drawer.tsx`) accanto a `egress.ts` la gestione dello stato `awaiting_credential` con campi tipizzati, avviso «Solo account e chiavi di prova», scelte *Inserisci / Salta / Non chiedere più* e pulsante di ripresa.

#### Fase F — Test automatici e documentazione normativa

#### 29. `tests/test_codebase_map_auth_judge.py` (Crea)
*   **Type / Scope:** Unit tests (Python, Modal).
*   **Proposed Changes:** Copre tutti gli strati di `auth_judge.py`: UI (`form`/`http`/`external`/`marked: false`), OpenAPI/gRPC statico, HTTP `401`/`403` + `WWW-Authenticate`, Postgres `jsonlog`, MongoDB JSON, `protocol_stderr`, DSN RFC 3986, incrocio proxy `egress` + registro, `@actions/expressions`, casi negativi (nessun falso positivo su form di cambio password o `403` post-login) e rimozione segreti/query.

#### 30. `tests/test_codebase_map_credentials.py` (Crea)
*   **Type / Scope:** Unit tests (Python, Modal).
*   **Proposed Changes:** Copre `credentials.py` con `keyring` finto, `secret_mask.py` con segreti registrati a runtime, `project_file.py` (`credential_answers` e adozione da altro autore) e rotte `/api/app/credentials` (verificando che nessun valore compaia mai nelle risposte o nei log).

#### 31. `tests/test_codebase_map_ui_spider.py` (Crea)
*   **Type / Scope:** Unit tests (Python, Modal).
*   **Proposed Changes:** Copre `ui_spider.py` con motore finto: validazione schema chiuso, rifiuto `ref` assente da `a11y_tree`, stop dopo 2 turni senza variazione, rispetto `MAX_TURNS_PER_GAP`/`MAX_SPIDER_ACTIONS_PER_APP`, fail-closed senza Secretlint e neutralizzazione di istruzioni di prompt injection inserite nei nomi accessibili.

#### 32. `tests/test_codebase_map_dynamic_explore.py`, `tests/test_codebase_map_dynamic_app.py`, `tests/test_codebase_map_dynamic_services.py`, `tests/test_boxes.py` (Modifica)
*   **Type / Scope:** Container integration tests (Modal).
*   **Proposed Changes:** Aggiunge fixture reali nel container per: raccolta sessione Playwright (`setup` + `storageState` + `sessionStorage`) e ri-raccolta su `ended_session`; login con credenziale iniettata + `login_rejected`; `login_not_tested`; errore auth Postgres (`jsonlog` `28P01`) e Redis (`WRONGPASS`) nel pod; `@actions/expressions` su workflow di prova (`secrets.X` vs `matrix.Y`/`github.sha`); `prepares`/`builds` in `delegated_tasks/commands.py`.

#### 33. `tests/test_codebase_map_visual.py`, `tests/test_codebase_map_project_rows.py`, `tests/test_codebase_map_flows.py`, `tests/test_codebase_map_project_file.py` (Modifica)
*   **Type / Scope:** Core graph, projection & validation tests (Modal).
*   **Proposed Changes:** Verifica `EDGE_FAMILY` su ogni tipo emesso dal codice e presente nei file del corpus (fallimento automatico se appare un tipo non classificato), sostituzione di `triggers` con `attiva`, archi `attiva` paralleli distinti per `(control_name, event)`, materializzazione `_ui_nodes` con `ui.json` `stub`, ogni passo con almeno un arco di tipo `ARROW_KINDS`, validazione `ref -> edge_id` in `codebase_map_flows` e rifiuto di promozioni da `inferred` a `observed`.

#### 34. `viewer/test/app-credentials.test.ts` (Crea) e `viewer/test/app-plan.test.ts`, `viewer/test/app-requests.test.ts`, `viewer/test/browser.mjs` (Modifica)
*   **Type / Scope:** Viewer unit tests (`Verify`) & Playwright UI tests (`release.yml`).
*   **Proposed Changes:** Verifica logica `credentials.ts`, stato `awaiting_credential` in `plan.ts`, rendering e invio del cassetto richieste su Imago/Sigrid e flusso end-to-end in `browser.mjs`.

#### 35. `docs/specs/architettura.md`, `docs/backlog.md`, `docs/architecture/steps/07-run-and-observe.md` (Modifica)
*   **Type / Scope:** Normative & architecture documentation.
*   **Proposed Changes:** Aggiorna la regola sulle credenziali in `architettura.md` (in base a `Q2`), aggiorna il riferimento in `backlog.md`, documenta `EDGE_FAMILY`, `auth_judge.py`, `ui_spider.py` e lo stato `awaiting_credential` in `07-run-and-observe.md`.

### Verification Plan

> **Vincolo operativo (`AGENTS.md`):** nessuna build, compilazione, linter o suite di test viene eseguita sulla macchina di sviluppo locale; tutte le verifiche girano su GitHub Actions (`Verify` / `release.yml`) e su container remoti Modal.

*   **Benchmark gate preventivo (Modal, prima del codice di Fase B/D):**
    - `modal run tests/modal_pytest.py --args "benchmarks/ui-flows-auth/modal_measure.py"` (o lancio diretto su Modal del driver di misura) con registrazione dei risultati misurati e verifica della regola di decisione in `benchmarks/ui-flows-auth/README.md`.
*   **Unit & container integration tests (Modal):**
    - Mirati per fase: `modal run tests/modal_pytest.py --args "tests/test_codebase_map_auth_judge.py tests/test_codebase_map_credentials.py tests/test_codebase_map_ui_spider.py tests/test_codebase_map_dynamic_explore.py tests/test_codebase_map_dynamic_app.py tests/test_codebase_map_dynamic_services.py tests/test_codebase_map_visual.py tests/test_codebase_map_project_rows.py tests/test_codebase_map_flows.py tests/test_boxes.py -q"`
    - Suite completa a fine integrazione (su albero pulito): `gh workflow run modal.yml --ref develop -f run=suite` (0 fallimenti su tutti gli shard).
*   **CI `Verify` su `develop` (`.github/verify.json` — GitHub Actions Linux + Windows):**
    - `viewer/`: `npm run typecheck`, `npm test`, `npx --no sigrid-check src`, `npx --no sigrid-check app`, `npx --no sigrid-check start`, `npx --no sigrid-check pipeline`, `npx --no imago-check`.
    - `tests/references/`: inclusi `test_project_files.py` e `test_verify_corpus.py` (verifica rigenerazione corpus dopo il solo commit della Fase E su `project_schema.sql`).
    - `apps/desktop/src-tauri`: `cargo fmt --check`, `cargo clippy --locked --all-targets -- -D warnings`.
*   **UI E2E (`release.yml` — GitHub Actions Ubuntu):**
    - `npm run test:ui` (`viewer/test/browser.mjs` con Playwright) sul flusso `awaiting_credential` e invio credenziali di prova.
*   **Metriche di successo misurate sul corpus reale:**
    1. Incremento misurato delle schermate e degli archi `attiva` (`observed`) raggiunti dietro il login rispetto alla baseline senza sessione/credenziali.
    2. 100% delle barriere di accesso incontrate sui 4+ progetti del corpus classificate con lacuna esplicita e causa corretta (0 accessi silenziosi, 0 falsi positivi sui controlli non di login).
    3. 0 valori segreti, token o query `?code=`/`?token=` presenti nei log, in `observed-controls.json`, nel manifesto, in `.daodan` o nei prompt catturati.
    4. Numero di richieste credenziali alla persona per progetto minimizzato (0 quando il progetto ha già setup Playwright / servizi Compose completi).

--------------------------------------------------------------------------------

<!-- Provenance: Indicates initial structural drafting via EGM. -->

*Drafted with EGM*
