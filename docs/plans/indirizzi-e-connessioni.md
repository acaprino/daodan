# Piano di implementazione di indirizzi e connessioni

**Stato al 15 dicembre 2026** · Proposta. **Nessuna fase è iniziata.**
L'[ADR](../adr/2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md) motiva la scelta
ed è ancora *Proposed*. Le misure fatte finora stanno in [`benchmarks/service-hosts/`](../../benchmarks/service-hosts/README.md).
Il [piano attivo di refactoring](refactoring.md) resta invariato.

**Cosa si può usare oggi.** Gli host scritti per intero e gli indizi del riconoscitore
(`stack-analyzer/src/rules/spec/hosts/`), letti da `stack_recognition._signs`. Un indirizzo configurato o calcolato
a runtime non ha un lettore. Una connessione permessa dal proxy non lascia traccia.

**L'idea in tre righe.** La scansione trova ogni sito che tiene un indirizzo e non decide nulla. Il modello dice che
cosa chiama il sito e da dove viene ogni parte non scritta. Il codice unisce lo schema del sito a un fatto intero:
una rotta dichiarata, un valore dato all'avvio, una connessione osservata con il sito che l'ha aperta.

| Fase | Dipende da | Cosa deve restare nel repository |
|---|---|---|
| I0 · Misure e scelte | Nessuna dipendenza | Le tre misure nel benchmark, con la regola di decisione scritta prima |
| I1 · Siti candidati | I0 | Un record dei siti accanto allo snapshot, senza interpretazione |
| I2 · Giudizio del modello | I1 | Un task delegato che sostituisce `delegated_tasks/hosts.py` |
| I3 · Unione statica | I2 | Archi dalla funzione alla rotta o al servizio, con il loro grado di prova |
| I4 · Riconoscitore senza host | I3 | `stack-analyzer/` e `stack_recognition` tornano alle sole dichiarazioni |
| I5 · Connessioni osservate | I0, I3 | Per ogni connessione: host, porta e sito che l'ha aperta |
| I6 · Correlazione e consegna | I5 | Lo stesso fatto in grafo, flussi, App e MCP. ADR accettato |

**Due passi separati** (deciso dal proprietario il 15 dicembre 2026). La parte statica (I1–I4) è di
`find_entry_points`: ha `snapshot` negli `INPUTS` e la scansione veloce lo esegue. La parte dinamica (I5) è di
`run_and_observe`. L'unione (I3, I6) legge i due record in `flows`, come per le rotte.
Le fasi statiche si costruiscono per prime e reggono da sole: la scansione veloce non esegue niente.
I percorsi del motore sono relativi a `daodan/core/`. Spuntare un'attività dopo la verifica, indicando accanto il
test o il risultato riproducibile e il commit. Le prove con gli strumenti reali girano su Modal secondo
[AGENTS.md](../../AGENTS.md). Nessuna prova sulla macchina di sviluppo.

## I0 · Misurare e scegliere prima di scrivere codice

- [ ] **Giudizio.** Ripetere [`judgement.py`](../../benchmarks/service-hosts/judgement.py) con il gateway attivo:
  l'unica corsa è fallita (`box_engine_failed`, 0 risposte su 20). Aggiungere al [corpus](../../benchmarks/service-hosts/corpus.md)
  siti che chiamano una rotta del progetto: i 20 di oggi sono tutti esterni.
- [ ] **Binding.** La regola A offre la riga d'uso e, in 15 casi su 20, non la riga che lega la variabile.
  Misurare se bastano al modello le righe di dichiarazione dei nomi interpolati, prese dalla risoluzione dei nomi
  che lo snapshot ha già (`flows.Facts.constants`). Il codice porta le righe, non ricostruisce il valore.
- [ ] **Agganci del runtime.** Nuovo benchmark `benchmarks/connection-sites/`, in Kiri dietro il proxy, per Python
  (`sys.audit`) e Node (`diagnostics_channel`). Due domande per ogni chiamata: l'evento porta l'host chiesto dal
  codice o l'indirizzo del proxy? Sulla pila c'è un frame del progetto, anche quando la richiesta parte in una
  callback o dentro un pacchetto? I client HTTP provati sono casi della misura, mai righe di una tabella.
- [ ] **Scelte del proprietario**, da scrivere nell'ADR prima di I1:
  - che cosa vede il modello. Oggi il task degli host non riceve URL né valori del progetto. Dare righe di sorgente,
    anche mascherate da Secretlint, sposta un confine di privacy;
  - se il proxy registra le connessioni permesse in ogni corsa del container o solo in quella dell'app.

**Criterio di accettazione.** Ogni misura ha nel README del benchmark il protocollo e la regola di decisione,
committati prima della corsa, e il risultato con il commit. Una misura fallita o negativa resta scritta: decide se
la fase che ne dipende entra, cambia o resta una lacuna.

## I1 · Trovare i siti candidati dall'albero sintattico

- [ ] Un modulo nuovo (nome proposto `address_sites.py`) seleziona i nodi stringa con le query `strings` di
  [`entry-queries.json`](../../daodan/data/entry-queries.json) (`entries._query`), le undici grammatiche che ci sono
  già, e visita l'albero con `nodes_of_types` di `languages/_treesitter.py`. Nessuna espressione regolare sul sorgente.
- [ ] Un candidato è una stringa fuori dai commenti il cui testo fisso contiene `://` (la
  [regola A](../../benchmarks/service-hosts/candidates.md), tenuta dalla misura). Nessuna regola nomina un servizio,
  una libreria, una funzione o un identificatore.
- [ ] Ogni sito porta file, riga, funzione che lo contiene, schema (il testo scritto, con un segnaposto per ogni
  parte non scritta) e i nomi delle parti non scritte con le righe della loro dichiarazione, se I0 le tiene.
- [ ] `pipeline.FindEntryPoints` scrive un record accanto allo snapshot e lo aggiunge ai suoi `OUTPUTS`. Il record
  è legato al digest dell'inventario come `stack.json` (`stack_recognition.publish_record`, `verified_record`).
  Letterali ripetuti contati una volta.
- [ ] Lacune con la causa: file non letto, grammatica senza query `strings`, file di configurazione (JSON, YAML,
  dotenv) finché non hanno un lettore qui.

**Criterio di accettazione.** Sui 20 progetti di [`cases.json`](../../benchmarks/service-hosts/cases.json) ogni riga
etichettata è un sito, casi 8, 14 e 15 compresi. I 23 siti sintetici e i digest dei progetti reali del benchmark
restano. La scansione dei siti legge solo lo snapshot e non esegue nulla del progetto, anche se il suo passo
(`pipeline.FindEntryPoints`) dichiara `EXECUTES = "container"` per gli strumenti dei framework.

## I2 · Far giudicare ogni sito al modello

- [ ] Un task delegato nuovo in `delegated_tasks/` al posto di `hosts.py`, chiamato da `find_entry_points` dopo la
  scansione. Per ogni sito chiede: host, metodo e path; la fonte di ogni parte non scritta (`constant`,
  `configuration` con il nome della chiave, `computed`); se la destinazione è una rotta del progetto o un indirizzo
  esterno; se il sito è applicazione, test o esempio.
- [ ] Il codice tiene solo la forma (`delegated_tasks.commands._object`): lo schema del task, un sito che esiste
  nell'inventario, un nome o un testo citato che le righe citate contengono. Una risposta scartata è una lacuna con
  il motivo. Il codice non riscrive un giudizio.
- [ ] Le righe passano da Secretlint prima di uscire, come nel benchmark. Senza motore il giudizio è la lacuna
  `box_engine_unavailable`.
- [ ] Il grado di prova di un giudizio è `inferred`. Un letterale intero resta `mentioned` anche senza modello.

**Criterio di accettazione.** La soglia scritta in [`judgement.md`](../../benchmarks/service-hosts/judgement.md)
sui siti etichettati, più i siti interni aggiunti in I0. Un test prova che una risposta con un host non presente
nelle righe citate viene scartata.

## I3 · Unire lo schema del sito a un fatto intero

- [ ] In `flows.link_facts` un sito giudicato chiede una rotta come oggi una chiamata della tabella
  [`http-clients.json`](../../daodan/data/http-clients.json): servizio, metodo e schema del path (`path_schema`, `REST`).
  Vince la destinazione più letterale. Un pareggio è un arco incerto con i candidati.
- [ ] Host scritto in parte (`${tenant}.api.example.com`): confronto con gli host del registro
  (`service_registry.load`, campo `hosts`). Un indirizzo che nessuna voce nomina resta un indirizzo.
- [ ] Parte con fonte `configuration`: ricerca della chiave nei valori che Daodan dà all'avvio
  (`commands.env_values`). Si tiene solo l'hostname.
- [ ] Un sito con l'host non scritto entra nel grafo come indirizzo non risolto, attaccato alla sua funzione.
- [ ] `LINKS_SCHEMA` cambia: `flow-links.json` si ricalcola (`flows.cached_links`).
- [ ] Decidere con una misura che cosa diventa `http-clients.json` e la prova dei wrapper (`http_wrappers.py`):
  confronto degli archi sulle fixture `tests/fixtures/http-wrapper` e `http-wrapper-python`.

**Criterio di accettazione.** Sulle due fixture gli archi di oggi restano. Una fixture nuova con un host calcolato
dà un indirizzo non risolto sulla funzione giusta e nessun servizio inventato. La lacuna «not a literal» di
`flows._not_literal` sparisce dove il giudizio ha risposto.

## I4 · Togliere gli host dal riconoscitore

- [ ] `stack-analyzer/`: via `src/rules/spec/hosts/`, i campi `hostHints`, `hostGaps` e `mentions` di `src/cli.ts`
  e le grammatiche incluse solo per loro. Il [workflow](../../.github/workflows/stack-analyzer.yml) ricostruisce
  `daodan/data/stack-analyzer.tgz`; `SHA256` in `stack_analyser.py` segue.
- [ ] `stack_recognition`: via `_mention`, la lettura di `hostHints` e `hostGaps` in `_signs`, `HOST_SOURCE`,
  `HOST_REASONS` e la lacuna `host_contract_missing`. `SCHEMA` cambia.
- [ ] Via `delegated_tasks/hosts.py`, la sua chiamata in `pipeline.FindModules` (l'output `hosts`) e le parti di
  `technologies.py` che tengono i segni `host`.
- [ ] Gli host del registro restano un dato del catalogo (`registry_build._from_rule`): li legge I3, non un rilevatore.
- [ ] Test (`tests/test_box_hosts.py`, `tests/test_registry_hosts.py`), parole del viewer e la riga del registro in
  [`docs/upstream-gaps.md`](../upstream-gaps.md) seguono la stessa modifica.

**Criterio di accettazione.** Il benchmark service-hosts dà gli stessi siti letterali di prima, ora da I1. La
memoria di Node sulla fixture a grammatiche miste (3,26 GiB nella misura del 13 dicembre) è rimisurata e scritta.

## I5 · Osservare le connessioni e chi le apre

È il lavoro di `run_and_observe`, che scrive il suo record (`observed`) senza leggere né rifare la scansione.
Entra solo se la misura degli agganci in I0 passa. Altrimenti resta una lacuna con la causa.

- [ ] `egress_proxy.py`: un marcatore per la connessione permessa, accanto a `MARK_REFUSED`, `MARK_ASKED`,
  `MARK_GONE` e `MARK_FULL`, letto da `parse_events`. Il proxy resta senza import di Daodan e senza liste proprie.
- [ ] `dynamic/python_record.py`: un aggancio su `sys.audit` scrive `{site, host, port}`, dove il sito è il primo
  frame sotto `DYN_ROOT`, nella forma dei siti che il file scrive già. `VERSION` del registratore cambia.
- [ ] `dynamic/javascript_record.js`: lo stesso con i canali di `diagnostics_channel`.
- [ ] Un aggancio per runtime, mai uno per libreria. Gli eventi e i canali che cambiano tra versioni del runtime
  sono righe di `VERSION_RULES` con la loro riga in `docs/upstream-gaps.md`.
- [ ] Ogni file toccato dice con che cosa conta CPU e memoria, quale parametro riceve `container.shape` e come un
  processo chiuso per memoria arriva alla persona (regola degli esperti in AGENTS.md).
- [ ] Gli altri runtime (Go, JVM, .NET, Rust) dichiarano la lacuna con la causa.

**Criterio di accettazione.** Sulle fixture di `benchmarks/connection-sites/` ogni connessione osservata ha il suo
sito, e il proxy e il registratore nominano lo stesso host. Una chiamata fatta dentro un pacchetto ha come sito
la riga del progetto che chiama il pacchetto.

## I6 · Correlare e consegnare

- [ ] Una connessione osservata verso l'host che un sito nomina conferma quel sito. Un indirizzo non risolto
  riceve l'host dalla riga del registratore per lo stesso sito.
- [ ] Una connessione senza sito non dà nessun arco: è una lacuna con host, porta e causa.
- [ ] I gradi restano distinti nel grafo e nei flussi: `mentioned`, `inferred`, osservato.
- [ ] Lo stesso fatto in App, MCP e file `.daodan`, riapribile. Una fase fallita o assente è una lacuna: non prova
  mai che il progetto non contatta nulla.
- [ ] Documentazione: `docs/specs/pipeline-contract.md`, `docs/architecture/README.md`, e l'ADR passa ad *Accepted*
  con il solo testo in vigore.

**Criterio di accettazione.** Su un progetto reale con un host configurato da variabile e uno calcolato a runtime,
il flusso che passa dalla funzione arriva al servizio con il suo grado di prova, nella scansione completa. Nella
scansione veloce lo stesso sito c'è, come indirizzo non risolto.
