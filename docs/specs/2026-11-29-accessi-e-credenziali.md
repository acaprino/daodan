# Accessi e credenziali

**Stato:** proposta, 29 novembre 2026, allineata a `develop`. Applicato e verificato su Modal il solo riconoscimento web (`daodan/core/dynamic/login_wall.cjs`, lacuna `login_not_passed`, passo `T3.B.38` del [piano](../plans/refactoring.md), 114/114 test verdi su `ap-bdqbknWNuypULbnk9Zv1Fo` e misura su progetti pubblici reali in `benchmarks/project-model/README.md`). Il resto è fuori dal piano attivo e non è un requisito dell'[architettura](architettura.md): la voce che lo tiene è nel [backlog](../backlog.md). Si innesta sull'esplorazione di `run_and_observe` e sul passo dinamico dei test, e cambia una regola decisa dell'architettura («solo dati e credenziali di prova già preparati dalla CI del progetto», «Superfici attive e regole comuni»): la cambia su richiesta del proprietario del 29 novembre (sezione 9), e la modifica va approvata.

## 1. Contesto

Daodan analizza un progetto di cui ha il sorgente: lo legge in modo statico, poi lo esegue nel suo container per vedere che cosa gira davvero. Le esecuzioni oggi sono due.

- **Il passo dinamico** (`daodan/core/dynamic/`): un osservatore per tecnologia esegue i test che il progetto dichiara (pytest, JUnit, Go, .NET, Rust, i test JavaScript, Playwright), con i servizi e i passi che la sua CI avvia prima (`dynamic.services`, `dynamic.ci_steps`), e registra le funzioni che partono.
- **L'esplorazione** (`dynamic/app.py`, `explore.cjs`): avvia l'app web del progetto, apre un browser senza interfaccia, legge i controlli di ogni pagina dall'albero di accessibilità e li preme uno a uno, registrando le funzioni del progetto che ogni pressione fa partire.

Entrambe girano **nel container** (regola invalicabile di `AGENTS.md`: il codice del progetto non gira mai sull'host), **dietro il proxy della corsa** (`egress`, «Servizi comuni» dell'architettura): passano senza chiedere i registri dei pacchetti e gli host approvati; ogni altro host tiene la connessione e chiede alla persona con un popup nell'App («Sempre», «Solo questa volta», «No», «Blocca»). L'esplorazione riceve i servizi, le variabili e i passi della CI (migrazioni, dati di prova; `T3.B.12`) e gli `.env` d'esempio. Ogni pressione parte da un contesto del browser pulito, come una prima visita; le pressioni di una pagina girano in 4 schede insieme; prima di premere il bottone di un modulo l'esploratore lo compila con un valore per tipo HTML (`fillForm`: la password è `Test-password-1`), quindi un modulo di accesso riceve un tentativo che l'app rifiuta.

Le superfici `desktop` Linux, GUI Python, `android` e `windows` sono differite (lacuna `ui_execution_deferred:<superficie>`; pianificate in `T4.A`). macOS e iOS sono fuori perimetro.

## 2. Il problema

Un'esecuzione si ferma spesso davanti a un accesso, e oggi in parte lo fa in silenzio.

- **Nell'esplorazione**: dietro una schermata di login non si vede nulla. Su phazly (22 novembre 2026), `react-app` e `admin-app` mostrano solo la schermata di accesso: 6 e 3 controlli, nessuna pagina dell'app vera. Prima di `login_wall.cjs` il risultato non lo diceva.
- **Nei test**: un test che chiama un'API con un token che la CI prende dai suoi segreti non riceve quel valore. Fallisce, o salta, e oggi la causa sta in una nota di testo (`dynamic.services`, `dynamic.ci_steps`: «the tests do not get KEY, which the CI computes»).
- **Nelle superfici future**: un'app Android o desktop ha gli stessi accessi, con altri strumenti per vederli.

Gli accessi sono molti e diversi: utente e password, codice monouso (OTP, TOTP), passkey, token Bearer, chiave API, HTTP Basic, certificato client, fornitore esterno (OAuth, OpenID Connect, SAML), link magico per email, SMS, captcha.

## 3. Obiettivi e non obiettivi

**Obiettivi.**

1. Nessun accesso passa in silenzio: ogni adattatore, di oggi e di domani, dice quale accesso lo ha fermato, dove e che cosa servirebbe.
2. Daodan supera l'accesso **nel modo del progetto** ogni volta che il progetto ne ha uno (i suoi test, la sua CI, i suoi dati di prova).
3. Quando il progetto non basta, Daodan chiede alla persona **solo ciò che manca**, con una finestra nell'app, e riprende da solo.
4. Un progetto che non prova il proprio accesso lo sa: è una segnalazione della review, non solo un ostacolo.

**Non obiettivi.**

- Superare un accesso pensato per fermare un automa (captcha, SMS, chiave hardware).
- Indovinare o generare credenziali.
- Provare la sicurezza dell'accesso (forza delle password, attacchi): Daodan lo attraversa per vedere il resto.
- Un lettore per un'app di cui non si ha il sorgente.

## 4. Principi

1. **Materiale ufficiale** (regola d'oro di `AGENTS.md`): ogni segnale viene da uno standard o dallo strumento della piattaforma (HTTP, attributi HTML, OAuth e SAML, l'albero di accessibilità, il parser ufficiale delle espressioni della CI), mai da una parola della schermata o dalla forma di un framework.
2. **Prima il progetto, poi la persona**: il modo in cui il progetto passa il proprio accesso vale più di ogni credenziale data a mano.
3. **Dire, non scegliere**: dove un segnale non basta a decidere (un campo password da solo può essere un login o una chiave API) il record lo dice (`marked: false`) e non sceglie.
4. **Un segreto non si scrive mai**: né nella cartella di lavoro, né nel manifesto, né in un rapporto, né in un prompt al modello. L'app dice `set` o `missing`.
5. **La rete resta quella del proxy**: un host per un accesso si approva come ogni altro, con il popup che c'è (sezione 10).

## 5. Che cosa c'è oggi

| Pezzo | Dove | Stato |
|---|---|---|
| Riconoscimento dell'accesso web | `dynamic/login_wall.cjs` (`observe`, `judge`, `provider`) | Nel codice e verificato su Modal (`T3.B.38`, `ap-bdqbknWNuypULbnk9Zv1Fo`: 114/114 verdi; progetti pubblici reali `real-app-memos` e `real-stack-spring-petclinic`) |
| Lacuna `login_not_passed` | `explore.cjs` | Scritta, stessi test |
| Rotta che rinvia: non premuta, si esplora l'arrivo | `explore.cjs` | Scritto, stessi test |
| Valori che la CI calcola | `dynamic.services`, `dynamic.ci_steps` (`computed`) | In uso, solo come nota di testo |
| Servizi, variabili e passi della CI nell'esplorazione | `dynamic/app.py` dentro `container.beside` (`T3.B.12`) | In uso |
| Compilazione dei moduli prima del bottone | `explore.cjs`, `fillForm` | In uso, un valore per tipo HTML |
| Approvazione degli host a corsa in corso | `egress`, `container.Asked`, `viewer/app/hosts-dialog.tsx` | In uso (`T0.C`) |
| Lettura dei progetti Playwright e delle loro dipendenze | `dynamic/playwright_prepare.cjs` | In uso (installazione dei browser) |
| Aggancio a ogni contesto del browser nei test Playwright | `dynamic/playwright_controls.cjs` (`newContext`, `addInitScript`) | In uso (copertura dei controlli) |
| Deposito dei segreti del sistema | `engines.kept`, `engines.recalled` (`keyring`) | In uso per la chiave del motore |
| Mascheramento dei segreti nelle uscite | `secret_mask.py` (Secretlint) | In uso |
| Finestra nell'App aperta da un'azione del piano | `hosts-dialog.tsx`, da un'azione `awaiting_approval` (`plan.ACTION_STATES`) | In uso |
| Risposte che restano, per progetto, senza valori | tabella `network_answers` del file `.daodan` (`egress.load`) | In uso |
| Fornitori di identità nel registro | `daodan/data/service-registry.json`, 41 voci `type: "autenticazione"` | Senza host; segni `env` su 6 voci |

## 6. Tassonomia: dove sta l'accesso e chi lo può passare

| Caso | Esempio | Chi lo passa |
|---|---|---|
| Accesso che il test fa da sé | fixture che crea l'utente, `force_login`, utente fittizio | Il progetto, già oggi |
| Accesso simulato nei test | mock del livello di accesso, MSW | Il progetto; nessuna sessione da riusare |
| Test e2e con un setup di login | progetto Playwright `setup` che salva `storageState` | Il progetto; la sessione si raccoglie (8.2) |
| Valore nei segreti della CI | `${{ secrets.E2E_PASSWORD }}`, chiave API di prova | La persona, con la finestra |
| Servizio di accesso avviato dalla CI | Keycloak in Compose, database con utenti di prova | Il progetto, se il servizio parte nel container |
| Accesso verso un fornitore remoto | Auth0, Firebase, Cognito, un'API REST esterna | La persona, con l'host approvato dal popup (sezione 10) |
| Accesso contro un automa | captcha, SMS, chiave hardware | Nessuno |
| Nessun test passa dall'accesso | l'app ha il login e nessun test lo prova | Nessuno; è una segnalazione (8.5) |

## 7. Il contratto comune a ogni adattatore

1. **Ogni adattatore che esegue il progetto** (osservatori dei test, esplorazione web, e domani webview, desktop, Android) dice l'accesso che non ha passato con una lacuna, mai con un silenzio. Un adattatore nuovo non entra senza il suo lettore di accessi e un test che lo provi su un caso che mostra un accesso e su uno che non lo mostra.
2. **Il record di un accesso** è lo stesso per ogni superficie:

   ```json
   {"kind": "form", "asks": ["password"], "marked": true, "refused": 1, "unanswered": 0}
   ```

   - `kind`: `form` (campi da compilare), `http` (il documento risponde 401, con `challenge`, il `WWW-Authenticate` così come arriva), `external` (un fornitore di identità, con `origin` e `protocol`: `oauth` o `saml`).
   - `asks`: `password`, `one-time-code`, `webauthn`, `username`.
   - `marked`: un attributo o un token dice che è un accesso; falso per un campo password da solo o per un modulo che chiede solo `username`.
   - Le prove: `refused` e `unanswered` (indirizzi distinti che hanno risposto 401 o 403, o nulla), senza parametri di query, che possono portare un token.

   Un adattatore aggiunge al più le prove della sua superficie, non campi nuovi.
3. **Il giudizio è uno**: le regole di `judge` valgono per ogni superficie. Si giudica modulo per modulo; due password sono un'iscrizione o un cambio; i frame e i campi nascosti non contano. Ogni adattatore fornisce solo i campi visti come `{password, tokens, form}`. Quando un secondo adattatore lo usa da un'altra lingua, il giudizio passa nel nucleo Python lato host, che giudica dati e non esegue nulla del progetto.
4. **Le lacune**, ognuna con la sua causa e il suo rimedio:

   | Lacuna | Quando | Rimedio |
   |---|---|---|
   | `login_not_passed` | un'interfaccia mostra un accesso che Daodan non ha passato | la sessione del progetto (8.2) o la finestra (9) |
   | `login_rejected` | Daodan ha dato una credenziale e l'accesso resta | la persona corregge il valore |
   | `secret_not_given` | un'esecuzione non riceve un valore che la CI prende dai suoi segreti | la finestra |
   | `session_not_harvested` | i test e2e del progetto fanno un login che Daodan non sa raccogliere (Cypress, Selenium) | un aggancio per quel corridore |
   | `access_not_readable` | la superficie non espone campi leggibili (Tkinter) | nessuno |

## 8. Le soluzioni, in ordine

### 8.1 Riconoscere l'accesso, superficie per superficie

Ogni lettore usa lo strumento ufficiale della piattaforma.

| Superficie | Lettore | Campi per il giudizio | Stato |
|---|---|---|---|
| `web` | Playwright | `type=password`, token `autocomplete` (`current-password`, `new-password`, `one-time-code`, `webauthn`, `username`) | Scritto |
| `webview` (Electron, Tauri, Wails) | lo stesso, via CDP o WebDriver | come `web` | Con l'esecuzione webview (`T3.B`) |
| `android` | `uiautomator dump` | `password="true"`, autofill hints di AndroidX (`password`, `newPassword`, `username`, `smsOTPCode`) | Con l'emulatore |
| `desktop` (Qt, GTK) | albero AT-SPI | ruolo `password text`, senza token: sempre `marked: false` | Con l'esecuzione desktop |
| `windows` | UI Automation | `IsPassword`, come AT-SPI | Con l'esecuzione Windows |
| Tkinter e toolkit senza accessibilità | nessuno | nessuno: `access_not_readable` | Lacuna |

Per il web i segnali sono tre (`login_wall.cjs`): la risposta HTTP del documento e delle richieste della pagina; i campi visibili in ogni frame visibile, con un limite di 2 s per frame; una navigazione verso un'altra origine con i parametri di OAuth 2.0 (RFC 6749, 4.1.1: `response_type` e `client_id`) o SAML (`SAMLRequest`), anche da un collegamento o da un click.

### 8.2 Passare l'accesso nel modo del progetto

1. **Test senza interfaccia.** Si autenticano da soli (fixture, utenti di prova, mock). Daodan li esegue già: deve solo dar loro l'ambiente che la CI dà, servizi compresi. Niente da aggiungere, se non `secret_not_given` (8.3).
2. **Raccolta della sessione dai test Playwright.** Il preload `playwright_controls.cjs` si aggancia già a ogni contesto che i test aprono. Si aggiunge un controllo: quando una pagina di quel contesto, che `judge` giudicava un accesso, smette di esserlo e mostra altro dell'app, il contesto ha passato l'accesso. Il preload ne salva lo stato (`context.storageState({ indexedDB: true })`: cookie, `localStorage` e IndexedDB, dove Firebase tiene la sessione) in un file della corsa, accanto all'origine. Funziona qualunque sia il modo del login (un progetto `setup` con le `dependencies`, un login in ogni test, un'API chiamata da `request`), perché lo fa il codice del progetto.
3. **Un setup dichiarato.** Dove la configurazione di Playwright dichiara un `storageState` prodotto da un progetto di setup (letto dal reporter di `playwright_prepare.cjs`, che vede già i progetti e le loro dipendenze), si esegue quel solo progetto prima dell'esplorazione.
4. **L'esplorazione con la sessione.** Ogni contesto pulito parte da quello stato invece che da una prima visita. Così l'esploratore vede le pagine di chi ha fatto l'accesso, nello stesso modo per ogni pressione.
5. **Cypress, Selenium e altri corridori** chiedono ciascuno il proprio aggancio: finché manca, la lacuna è `session_not_harvested`, con il corridore.

### 8.3 Dire con precisione che cosa manca

1. **Dalla CI**: i valori che un job calcola sono già noti (`computed`). Per distinguere un segreto (`${{ secrets.X }}`) da un valore qualunque (`${{ matrix.python }}`, `${{ github.sha }}`) si usa il parser ufficiale di GitHub, `@actions/expressions` (MIT, `actions/languageservices`), nel comando che legge già i workflow nel container con la libreria YAML di Renovate (`premap/renovate.py`). Un riferimento al contesto `secrets` è `secret_not_given`; gli altri restano note. Per GitLab, una variabile che il file non definisce è una variabile del progetto o del gruppo: `secret_not_given` con `source: gitlab_variable`, perché il file non dice se è protetta.
2. **Dal registro**: le voci `autenticazione` dicono quale fornitore usa il modulo, prima di eseguire. Gli mancano gli host e quasi tutti i segni `env`: si aggiungono come dati, ciascuno con il caso reale accanto.
3. **Dalla rete**: il proxy di `egress` registra già ogni host chiesto (`{host, port}`, approvato o rifiutato). Il registro dice quali sono fornitori di identità: «i test di `api/` hanno chiesto `login.microsoftonline.com`, rifiutato». Non si leggono le eccezioni dei test (`requests.ConnectionError`, `httpx.ConnectError`): sarebbe una regola per libreria.

### 8.4 Usare la sessione senza perderla

Rischi noti di una sessione riusata, con la loro risposta:

| Rischio | Risposta |
|---|---|
| Una pressione di «Esci» invalida la sessione sul server | Dopo ogni pressione si giudica la pagina: se torna un accesso, la pressione è marcata `ended_session`, e la sessione si raccoglie di nuovo (8.2) prima della pressione seguente. Un tetto di nuove raccolte per corsa; superato, la lacuna dice quante pressioni restano senza sessione |
| Il server ruota i token di aggiornamento: riusare lo stesso stato in 300 contesti è letto come furto | Stessa risposta: il giudizio dopo la pressione vede l'accesso tornato |
| La sessione scade durante una corsa di 15 minuti | Stessa risposta |
| La sessione sta in `sessionStorage`, che `storageState` non salva | Il preload salva anche `sessionStorage` dell'origine e l'esploratore lo rimette con `addInitScript`, come dice la documentazione di Playwright |
| Una pagina risponde 403 dopo l'accesso (ruolo insufficiente) | Non è un accesso: `judge` dà `http` solo per 401; il 403 resta tra i `refused` della pagina |

### 8.5 Il progetto che non prova il proprio accesso

L'esploratore registra il gestore del click di ogni controllo premuto (`handler`, dal punto di interruzione di Chrome sul `click`), compreso il pulsante del modulo di accesso, premuto a campi vuoti. Il passo dinamico registra le funzioni che i test fanno partire. Se il gestore dell'accesso non compare tra quelle, nessun test passa dall'accesso: è la segnalazione `login_not_tested`, con file e riga del gestore. Non usa nessuna regola sul framework: incrocia due osservazioni.

## 9. La richiesta alla persona

1. **Quando.** A corsa finita. Un canale a metà corsa esiste per gli host (il proxy tiene la connessione, la risposta entra nel suo container: `container.Asked`), ma un valore va nell'ambiente prima che il processo parta, e l'esplorazione ripresa costa poco. Come per gli host, l'azione del piano passa a uno stato di attesa, `awaiting_credential`, che porta i soli nomi di ciò che manca; l'App apre la finestra da quell'azione e dalla palette, come `hosts-dialog.tsx`. Si apre solo se la via del progetto (8.2) non ha chiuso le lacune `login_not_passed`, `login_rejected` e `secret_not_given`. Dove nessuno risponde (MCP, riga di comando) la richiesta resta, come per gli host; si risponde solo dalla GUI.
2. **Che cosa mostra.** Per app o modulo, che cosa manca e perché, con le parole delle lacune:
   - «`react-app`: la radice mostra un accesso (utente e password). Nessun test del progetto lo passa.»
   - «I test di `api/` non ricevono `STRIPE_KEY`, che la CI prende dai suoi segreti (`.github/workflows/ci.yml`, job `test`).»
   - «`admin-app`: l'accesso usa `https://id.example.com` (OAuth); l'host è da approvare (popup degli host).»

   Un campo per voce, dal tipo di `asks`: testo per `username`, password per `password`, per un codice e per ogni variabile.
3. **Le risposte.** Per voce: dai il valore; salta per questa volta; non chiedere più per questo progetto. In fondo: «Usa solo account e chiavi di prova: il valore entra nel container, dove gira il codice del progetto.»
4. **Il deposito.** Il deposito dei segreti del sistema, come la chiave del motore (`engines.kept`): una voce per progetto (l'indirizzo del repository) e per nome (la variabile, o `login:<app>`). Mai nel file `.daodan`, che è del progetto e si può condividere. «Non chiedere più» si conserva nel file `.daodan` come le risposte di rete (una tabella `credential_answers` accanto a `network_answers`: nome, risposta, autore, istante, senza valore).
5. **La ripresa.** Si ripete solo il passo fermato: i test di quel modulo, l'esplorazione di quell'app.
6. **L'uso.**
   - Una variabile entra nell'ambiente del container come quelle dei file `.env` d'esempio (`dotenv_env`), solo per la corsa che la chiede.
   - Utente e password entrano nell'esplorazione al posto dei valori per tipo di `fillForm`, solo nei campi che il giudizio ha trovato (dal loro `asks`): l'esploratore li scrive, invia il modulo, giudica di nuovo la pagina. Se l'accesso è passato, salva lo stato come in 8.2 e prosegue; se resta, `login_rejected`. Un codice monouso si chiede solo se la persona dà il segreto TOTP da cui si genera.
7. **L'interfaccia.** Un componente accanto a `hosts-dialog.tsx`, con i componenti e i token di Imago, dal suo design file (`viewer/node_modules/@acaprino/imago/docs/design-file.md`), con `npx imago-check` e `npm run test:ui` nella CI del viewer.

## 10. Rete e accessi remoti

Un accesso remoto (Auth0, Firebase, Cognito, un'API REST esterna, un ambiente di staging) si verifica solo se la richiesta esce dal container. Con il proxy di `egress` l'host del fornitore si chiede come ogni altro: il popup degli host c'è già, e la lacuna di un host rifiutato pure (`host_denied`). Non serve una lacuna nuova.

Resta un rischio che il popup degli host non dice: con l'host approvato e una credenziale data, l'esploratore preme ogni controllo **sul servizio vero**, con quell'account, e quattro schede lo fanno insieme. Un «Elimina», un «Paga» o un «Invia» agisce lì.

**Proposta:**
- la finestra delle credenziali lo dice accanto a ogni voce il cui accesso è su un host esterno: «le pressioni agiranno su `id.example.com` con questo account»;
- con una credenziale data su un accesso remoto, l'esplorazione di quell'app gira in una scheda sola, perché lo stato è sul server;
- solo account di prova, come per ogni altra voce.

**Alternativa per il proprietario:** con un accesso remoto, l'esplorazione si riduce alla sola lettura (nessuna pressione, solo le pagine delle rotte e dei collegamenti).

## 11. Sicurezza

| Minaccia | Risposta |
|---|---|
| Il codice del progetto legge la credenziale | Inevitabile: solo account di prova, detto nella finestra. Esce solo verso host approvati, ma un host approvato per il fornitore può riceverla |
| La credenziale finisce in un'uscita (log, copertura, stringhe registrate, il file dell'esplorazione) | Ogni valore dato si aggiunge alle maschere di `secret_mask` prima che un'uscita lasci il container |
| Lo stato della sessione raccolto è un segreto | Resta nella cartella della corsa, non entra nel manifesto né in un rapporto, si cancella a fine analisi |
| Un indirizzo con un token (`?code=`, `?token=`) nei risultati | Le prove e gli esempi delle lacune non tengono la query (già così in `explore.cjs`) |
| Un testo del progetto nella finestra (un host, un nome di variabile) | Si mostra come testo, con `esc`, come il resto dell'app |
| Il modello vede le lacune | Le lacune non hanno valori; i nomi di variabile non sono segreti |

## 12. Limiti

1. Un accesso con captcha, SMS o chiave hardware non si passa.
2. Il popup di Firebase verso Google (`signInWithPopup`) non porta parametri standard: non si vede come `external`.
3. Un accesso e un'iscrizione mostrati fuori da un `form` si leggono come un modulo unico che imposta una password.
4. Un campo password da solo resta `marked: false`: può essere un accesso o una chiave.
5. La raccolta della sessione vale solo per i test Playwright; gli altri corridori sono `session_not_harvested`.
6. Senza test e2e e senza credenziali di prova, l'esplorazione resta sulla schermata di accesso: la lacuna lo dice, la finestra lo chiede.
7. Le superfici non web leggono un accesso solo quando la loro esecuzione esiste.
8. Un accesso remoto chiede l'host e agisce sul servizio vero (sezione 10).

## 13. Alternative valutate

| Alternativa | Perché no |
|---|---|
| Mozilla Fathom, ruleset dei moduli di accesso | Modello addestrato da mantenere; entra solo se la misura su progetti veri mostra pagine mancate dagli attributi standard |
| OWASP ZAP, rilevamento dell'autenticazione | Un proxy in Java, troppo grande come dipendenza; ne resta l'idea della verifica dopo l'accesso |
| `@buttercup/locust`, `credential-field-detector` | Liste di parole su etichette e nomi: regole scritte a mano |
| Test dell'interfaccia fatti dalla persona, con il browser sul suo desktop | Scartato dal proprietario: deve farlo Daodan |
| Registrazione automatica di un account | Moduli con campi arbitrari, email di conferma, scritture nel database dell'app; fragile e non generale |
| Credenziali di prova lette dai file `.env` d'esempio | Sono segnaposto, e capire quale variabile è un utente chiede una regola sui nomi |
| Una pausa a metà corsa per chiedere | Il canale degli host c'è, ma un valore va nell'ambiente prima che il processo parta; la ripresa del solo passo fermato costa poco |
| Leggere le eccezioni dei test | Una regola per libreria |

## 14. Scelte aperte del proprietario

1. Accessi remoti con una credenziale: una scheda sola e l'avviso nella finestra (proposta) o la sola lettura (sezione 10).
2. La regola dell'architettura «solo dati e credenziali di prova già preparati dalla CI del progetto»: si estende alle credenziali date dalla persona nella finestra (richiesta del 29 novembre), da approvare come modifica di una regola decisa.
3. `login_not_tested` come segnalazione della review o solo come lacuna del passo dinamico.
4. Durata del deposito: per progetto finché la persona non lo rimuove (proposta), o per analisi.

## 15. Ordine dei lavori e prove

Ogni passo porta il suo test; quelli con container e browser girano su Modal, quelli della finestra in `npm run test:ui` nella CI del viewer. Niente si compila sulla macchina di sviluppo.

1. **Prova del riconoscimento web** (`T3.B.38`): `modal run tests/modal_pytest.py --args "tests/test_codebase_map_dynamic_explore.py tests/test_codebase_map_dynamic_app.py -q"`; poi la corsa di `benchmarks/project-model/modal_explore.py` su phazly, con i conteggi di falsi positivi e falsi negativi nel README.
2. **Raccolta della sessione dai test Playwright** (8.2) e l'esplorazione con quella sessione, con le risposte di 8.4. Prova: un'app di prova con un progetto `setup` che fa il login e un backend nel container; l'esplorazione deve vedere le pagine dopo l'accesso.
3. **`secret_not_given` dalla CI** con `@actions/expressions` (8.3.1). Prova: workflow di prova con `secrets.X`, `matrix.Y` e `github.sha`; solo il primo è una voce.
4. **Il deposito per progetto e la finestra** per le variabili, con la ripresa dei test (9). Prova: test del nucleo sul deposito con un `keyring` finto; `test:ui` sulla finestra.
5. **Utente e password nell'esplorazione** e `login_rejected` (9.6), su un backend nel container.
6. **`login_not_tested`** (8.5), incrociando il gestore dell'accesso con le funzioni dei test.
7. **Host del registro e lettura delle richieste del proxy** (8.3.2, 8.3.3).
8. **I lettori delle altre superfici** (8.1), ciascuno con la sua esecuzione in `T4.A`.

**Misura del successo**, su un insieme di progetti veri con un accesso (da scegliere: almeno uno con test Playwright che fanno il login, uno con un servizio di accesso in Compose, uno con un fornitore remoto, uno senza test di accesso): quante pagine dietro l'accesso l'esplorazione raggiunge prima e dopo; quante lacune di accesso restano e con quale causa; quante richieste la finestra fa per progetto (meno sono, meglio è).
