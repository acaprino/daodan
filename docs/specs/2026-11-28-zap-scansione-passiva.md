# ZAP come proxy passivo dell'esplorazione

**Stato:** proposta, 28 novembre 2026, allineata il 29 novembre a `develop`. Nulla è applicato e nulla è stato provato nel container. È fuori dal piano attivo ([`docs/plans/refactoring.md`](../plans/refactoring.md)) e non è un requisito dell'[architettura](architettura.md): la voce che la tiene è nel [backlog](../backlog.md). Si innesta sull'esplorazione dell'app avviata, parte dello step `run_and_observe`, e usa le parole (scambio, ingresso, lacuna) di due spec rimosse il 25 novembre, leggibili nella storia di git: `git show 614c940:docs/specs/2026-11-19-interfacce-del-progetto.md` (7.4) e `git show 614c940:docs/specs/2026-11-19-esecuzione-del-programma.md` (sezione 5).

Daodan deve dare ai ruoli di sicurezza la risposta effettiva del programma: intestazioni, cookie e ciò che arriva al client in caso di errore. Oggi `browser-security-auditor` e `secret-exposure-auditor` la dichiarano lacuna, perché dal codice non si legge.

## Comportamento attuale

- `dynamic/explore.cjs` avvia Chromium senza proxy (`chromium.launch`) e di ogni richiesta `fetch` o `xhr` tiene metodo e URL. Non tiene intestazioni né cookie della risposta.
- Nessun controllo sulle intestazioni esiste in Daodan, né a mano né con uno strumento.
- `reviewer-common.md` ha già la classe di evidenza `tool-reported`: ciò che uno strumento del pacchetto di evidenze ha riportato.

## Proposta

### 1. ZAP accanto all'app, nel pod

Motivo 1.

- L'immagine ufficiale `ghcr.io/zaproxy/zaproxy`, fissata per digest, parte come servizio del pod dell'esplorazione (`container.beside`), con `zap.sh -daemon -silent -host 127.0.0.1 -port <porta>`. `-silent` impedisce a ZAP ogni richiesta non chiesta, controllo degli aggiornamenti compreso; dal pod si esce comunque solo attraverso il proxy di `egress`, che chiede l'approvazione per ogni host fuori dalla whitelist.
- La porta la sceglie Daodan fuori da quelle che l'app dichiara. L'API di ZAP ascolta solo nel pod: nessuna porta è pubblicata sull'host.
- ZAP non esegue codice del progetto: riceve gli scambi del browser. Gira comunque nel container, mai sull'host.

### 2. Il browser dell'esplorazione passa da ZAP

Motivo 2.

- Con ZAP presente, `explore.cjs` avvia Chromium con l'opzione `proxy` di Playwright sul suo indirizzo. L'esplorazione non cambia: stessi semi, stessi controlli, stesso tetto di passi.
- ZAP scansiona in modo passivo ogni messaggio che lo attraversa, senza modificarlo: è il suo comportamento predefinito. Nessuno spider, nessuno spider AJAX, nessuna scansione attiva.

### 3. Gli avvisi come fatti riportati da uno strumento

Motivo 3.

- A esplorazione finita Daodan aspetta che la coda della scansione passiva sia vuota (`/JSON/pscan/view/recordsToScan/`), entro un limite, poi legge gli avvisi (`/JSON/alert/view/alerts/`) e li scrive in `zap-<n>.json`, accanto a `explore-<n>.json`. Oltre il limite è una lacuna `passive_scan_not_finished` con il numero di messaggi rimasti.
- Di ogni avviso si tengono: riferimento della regola, nome, rischio, confidenza, URL, parametro, evidenza, CWE. Nessun corpo di richiesta o di risposta. I valori dei `.env` tracciati sono mascherati come nel registro della corsa (`container.masker`).
- Nessun filtro di Daodan sulle regole: l'elenco è quello delle regole `release` di ZAP. Un avviso che su `http://localhost` non ha senso si toglie solo dopo averlo misurato (sezione «Prova»), con la regola e il motivo scritti accanto.

### 4. Chi li legge

Motivo 4.

- **Review:** gli avvisi entrano nel pacchetto di evidenze del revisore il cui perimetro contiene il gestore dell'ingresso. L'ingresso viene dall'URL dello scambio; il gestore, dalla radice dell'albero delle chiamate, quando l'albero c'è. Classe di evidenza `tool-reported`. Un avviso è un indizio: il ruolo deve ancora mostrare il contesto che espone dati o permette l'azione, come già chiede `browser-security-auditor`.
- **Lacune:** un ingresso non esercitato non ha avvisi, e l'assenza di avvisi non lo assolve. Lo dicono le lacune che l'esplorazione già scrive (`explore_cap`, `explore_page_failed`, `page_without_controls`).
- Nessuna classe di evidenza nuova, nessun contratto nuovo.

## Limiti

- Si vedono le intestazioni del programma, non quelle di proxy, CDN o edge che stanno dopo.
- Su HTTP in chiaro le regole che riguardano TLS non dicono nulla del rilascio.
- Pagine dietro un accesso senza credenziale di prova non passano da ZAP, come non passano dall'esplorazione.
- La scansione passiva non prova che un difetto è sfruttabile.
- ZAP è Java: memoria e tempo di avvio si sommano a quelli dell'app nello stesso pod.

## Prova

Parametri e soglie nel README del benchmark, scritti prima di ogni misura. Girano su Modal.

0. **Prima del codice, nel container:** i fatti che la documentazione ufficiale letta non dà.
   - Chromium manda al proxy anche le richieste a `localhost`? La documentazione di Playwright non lo dice.
   - Il nome delle chiavi di un avviso nella risposta JSON dell'API.
   - L'avvio di ZAP senza rete con `-silent`, e se l'API chiede una chiave quando chi chiama sta nello stesso pod.
   - Dimensione dell'immagine `stable` e dell'immagine `bare`, e se la `bare` basta.
   - Da dove arriva l'immagine: `ghcr.io` non è fra gli host canonici di `egress`, quindi il primo scaricamento chiede l'approvazione dell'utente (`approval_required` senza risposta).
   - La licenza di ZAP e delle sue regole, dalla sua distribuzione.
1. **Fedeltà:** un'app di prova scritta per questo, con semi (nessuna CSP, cookie di sessione senza `HttpOnly`, traccia dell'errore nella risposta) ed esche (la stessa pagina con l'intestazione corretta). Ogni seme ha il suo avviso e nessuna esca ne ha uno.
2. **L'esplorazione non cambia:** stessi controlli premuti e stesse funzioni osservate con e senza il proxy.
3. **Costo:** secondi di avvio di ZAP, RAM di picco del pod, durata dell'esplorazione con e senza.
4. **Rumore:** sugli stessi progetti di `benchmarks/project-model` che l'esplorazione già apre, avvisi per regola; quelli senza senso su `http://localhost` si contano prima di decidere se toglierli.
5. **Isolamento:** nessuna richiesta di ZAP arriva al proxy di `egress`; sull'host non compare nessun file e nessuna porta.
6. **Review:** su una review con la lacuna «politica effettiva della risposta» dichiarata, lacune che gli avvisi chiudono e finding confermati o smentiti.

## Motivi delle scelte

Nessuna è misurata.

1. **ZAP, e nel pod** (1). Perché: è la regola d'oro di `AGENTS.md`. Le regole passive di ZAP sono materiale ufficiale e mantenuto; un controllo delle intestazioni scritto a mano varrebbe per i casi su cui è nato. Scartato: leggere le intestazioni da Playwright e giudicarle con regole di Daodan.
2. **Proxy dell'esplorazione, non spider di ZAP** (2). Perché: l'esplorazione legge i controlli dall'albero di accessibilità e dice quali funzioni partono; lo spider AJAX segue i collegamenti e non dà né l'uno né l'altro. Scartato: sostituire l'esplorazione con lo spider; far girare lo spider in più.
3. **Gli avvisi dall'API, senza filtri** (3). Perché: una chiamata sola a esplorazione finita, e ogni filtro è una regola di Daodan da mantenere. Da confrontare, nella prova 0, con il job `report` dell'Automation Framework (modelli `traditional-json` e `sarif-json`).
4. **`tool-reported`, come indizio** (4). Perché: la classe esiste, e i ruoli dicono già che un'intestazione mancante da sola non è un finding.

## Da decidere

- **La scansione attiva.** Fuori da questa spec: attacca davvero l'app. Nel pod senza rete e su dati di prova agisce solo lì, ma chiede una decisione esplicita del proprietario e una spec sua.
- **L'import OpenAPI di ZAP** per gli ingressi con parametri o corpo, che la spec rimossa dell'esecuzione del programma proponeva come lacuna `entry_not_exercised`: si valuta dopo la prova 1.
- **Quando gira:** a ogni esplorazione, o solo quando la review ha un ruolo di sicurezza nel roster.
- **API o Automation Framework** per leggere gli avvisi (motivo 3).

**Per modificare questa spec:** un requisito in più solo per un'esigenza obbligatoria o un esito sbagliato riproducibile.
