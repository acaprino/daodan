# Piano di implementazione di indirizzi e connessioni

Per riprendere il lavoro in una nuova sessione, consulta il [piano operativo e i prompt per Cloud](daodan-cloud-piano-e-prompt.md).

**Stato al 1° gennaio 2027** · I1 ha trovato tutte le 20 righe etichettate. Il grafo statico recupera
16 insiemi di host esatti senza indice. Applicando SCIP ai quattro casi rimasti si arriva a 17
([caso 13](https://github.com/acaprino/daodan/actions/runs/52856615070), `8b89afacc`).
La misura degli agganci di I0 ha escluso entrambi i registratori. Restano aperti il giudizio
sul contesto, la revisione IA e la correlazione a runtime.
Il proprietario ha approvato il prerequisito di Kiri e le due scelte di I0.
**Prerequisito Kiri verificato.** Due progetti si autenticano leggendo il file autorizzato. Se stampano
l'URL, nel log resta `[.env:DATABASE_URL]`. I0 ha misurato quali righe del sorgente dare al modello.
L'[ADR](../adr/2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md)
resta *Proposed*. Le misure sugli indirizzi stanno in [`benchmarks/service-hosts/`](../../benchmarks/service-hosts/README.md).

**Cosa si può usare oggi.** Oltre agli host e agli indizi del riconoscitore letti da `stack_recognition._signs`,
`find_entry_points` registra le stringhe candidate in `address-sites.json`. Al passo 8, `flows` usa le
dichiarazioni dimostrate, compreso l'eventuale indice del passo 5. Il lettore ora copre
[23 riferimenti sintetici su 23](../../benchmarks/service-hosts/README.md#extending-step-6-to-the-remaining-formats).
Il passo 3 resta attivo. Manca ancora il confronto di memoria per sostituire lo scanner.

**Esempio.** Nel negozio, `paga` prepara un indirizzo e lo restituisce. Il flusso mostra la destinazione
e la dichiarazione che la determina. Nessun arco afferma che `paga` si sia connessa a quel servizio.

**Obiettivo.** Collegare la funzione all'indirizzo che chiama, distinguendo ciò che è scritto, dedotto e osservato.
La scansione con Tree-sitter raccoglie i siti. Il modello indica la destinazione e la fonte delle parti mancanti.
`flows` confronta lo schema con una rotta, un host ricavato dalla configurazione autorizzata o una connessione
attribuita al sito.

**Decisioni del proprietario**

1. Il modello, anche remoto, può leggere la chiamata e le sole dichiarazioni necessarie, dopo la sostituzione
   dei valori privati e il controllo dei segreti. Frammenti di codice proprietario possono uscire.
2. Il proxy registra le connessioni consentite in tutte le corse di Kiri, distinguendo le fasi. Le autorizzazioni
   di rete restano quelle di Daodan.

| Fase | Dipende da | Cosa deve restare nel repository |
|---|---|---|
| Prerequisito Kiri | Nessuna dipendenza | Configurazione autorizzata fedele nei file, nei processi e nei servizi. Uscite protette |
| I0 · Misure | Prerequisito Kiri | Le tre misure nel benchmark, con la regola di decisione scritta prima |
| I1 · Siti candidati | I0 | Un record dei siti accanto allo snapshot, senza interpretazione |
| I2 · Giudizio del modello | I1 | Un task delegato che sostituisce `delegated_tasks/hosts.py` |
| I3 · Unione statica | I2 | Archi dalla funzione alla rotta o al servizio, con il loro grado di prova |
| I4 · Riconoscitore senza host | I3 | `stack-analyzer/` e `stack_recognition` tornano alle sole dichiarazioni |
| I5 · Connessioni osservate | I0, I3 | Host, porta e fase per ogni connessione. Sito di origine quando dimostrabile |
| I6 · Correlazione e consegna | I5 | Lo stesso fatto in grafo, flussi, App e MCP. ADR accettato |

**Due passi separati.** `find_entry_points` legge lo snapshot e raccoglie i siti (I1–I4). Kiri registra le
connessioni in ogni fase e `run_and_observe` raccoglie i siti che le aprono (I5). `flows` unisce i fatti
disponibili (I3, I6), come per le rotte.
Il prerequisito riguarda l'ordine di sviluppo. La scansione veloce resta autonoma e non avvia il progetto.
I percorsi del motore sono relativi a `daodan/core/`. Per ogni modifica al codice, scrivere il test che riproduce il caso,
osservarne il fallimento e ripeterlo dopo la correzione. Spuntare l'attività con la prova e il commit solo dopo
la verifica. Le prove con gli strumenti reali seguono
[Real proofs](../development.md#real-proofs). Nessuna prova sulla macchina di sviluppo.

## Prima di I0 · Riprodurre la configurazione autorizzata in Kiri

**Specifica.** [File di ambiente in Kiri](../specs/module-preparation-and-start.md#environment-files-in-kiri) ·
[Come configurare file e processo](../reference/configuration.md#project-settings-in-kiri).
La scelta locale `file_env` indica le chiavi autorizzate per ciascun file. Senza questa scelta, l'app può
ancora leggere un segnaposto mentre il servizio riceve la password vera. `real_env=True` resta un controllo
di prova con dati generati.

**Interfacce.** `dynamic.variables_of` e `dynamic.resolve_env` danno la scelta per comando e provenienza.
`container.dotenv_values` usa il lettore Compose isolato. Daodan tiene per la durata della corsa la corrispondenza
privata fra riferimento e valore, distinta per modulo, fonte, chiave, destinatario e fase. In I6 il runner
dovrà registrare solo l'eventuale nome host divulgabile e la sua provenienza prima di eliminare la corrispondenza.

- [x] **Riprodurre prima della modifica.** [Protocollo e risultati](../../benchmarks/module-runtime/README.md#does-replacing-the-environment-file-change-what-the-app-can-connect-to)
  su Modal. Regola fissata in `a6a71f3b6`, [prova confermata](https://modal.com/apps/alfio-caprino/main/ap-rDjHLEhsgr9CJqjjOBFf0N)
  in `486c01d4b`. In Kiri, se il file è l'unica fonte di `DATABASE_URL`, il segnaposto blocca Microblog e Full Stack
  FastAPI. Entrambi si autenticano su PostgreSQL con il valore di prova fornito dal processo o dal file integro.
  La prova riguarda la configurazione dei due progetti e il database. Non avvia i loro server web.
- [x] **Controllare i file.** In `eb440db27` e `5eeebabc5` [i test](../../tests/test_codebase_map_secret_mask.py)
  coprono `.env`, `service.env`, un esempio con un segreto, la cache, i frammenti per il modello e un controllo
  fallito. La verifica del file intero precede le proposte e la copia. Gli originali restano intatti. Su Modal
  sono passati [200 test](https://modal.com/apps/alfio-caprino/main/ap-wYLGpfMswRfvqXAQoUhEe8) e
  [il test di preparazione ed esecuzione in Kiri](https://modal.com/apps/alfio-caprino/main/ap-OpdmeEeSrmgRzhv6ALCiSM).
  A questo punto, prima della consegna dei valori, [entrambi i progetti](https://modal.com/apps/alfio-caprino/main/ap-JVU5oFL0biPBJ3gNdk2mnF)
  riproducevano ancora la divergenza.
- [x] **Consegnare i valori.** In `1e9d7c69c`, `dynamic/runner.py` e `container.py` separano i moduli con scelte
  private e consegnano i valori dopo la build e i test. L'API dei comandi permette di scegliere separatamente
  quali chiavi lasciare nel file e quali esportare nel processo. L'interfaccia grafica permette ancora di
  scegliere solo le variabili del processo.
  In `6a9b31bd0` i valori predefiniti della CI e degli esempi non sovrascrivono le chiavi selezionate solo
  per il file. Se cambiano gli argomenti di un test, serve una nuova autorizzazione. Se la verifica condivisa
  non può isolare i valori, si ferma solo il modulo interessato. Gli stage di test di BuildKit rifiutano
  questi ingressi.
  [391 test superati](https://modal.com/apps/alfio-caprino/main/ap-5yLmK868oKXMtDUgDpD5K7) coprono anche i servizi,
  le chiavi mancanti, l'interpolazione, le virgolette, i valori vuoti e la pulizia dopo un errore o un annullamento.
  [Tre prove in Kiri](https://modal.com/apps/alfio-caprino/main/ap-VKa5w9W50eFCpt18sJldgr) verificano l'accesso
  a PostgreSQL con l'URL letto solo dal file in entrambi i progetti e l'avvio HTTP di due moduli Node con la stessa chiave.
- [x] **Proteggere le uscite.** In `648c9314b` Daodan sostituisce i valori privati conosciuti, anche PIN e booleani,
  prima di chiamare `secret_mask.tool_result`. Se il controllo fallisce trattiene il testo e segnala
  `output_withheld`. Le [prove su Modal](https://modal.com/apps/alfio-caprino/main/ap-gMIbLutZK3apEpnRnU4StB) coprono log,
  errori, interruzione, timeout e un errore dell'App salvato nel grafo, esportato e letto via MCP.
  Lo schema rifiuta le scelte di ambiente proposte dal modello, anche con riferimenti inventati o scaduti.
  In `30ea01422` le [prove sui casi limite](https://modal.com/apps/alfio-caprino/main/ap-pIYqMjUdcRIXfztSqEWiSv)
  coprono anche JSON UTF-16 e UTF-32 e le richieste di rete che esporrebbero un valore privato.
- [x] **Ripetere le prove.** [Kiri su Modal](https://modal.com/apps/alfio-caprino/main/ap-tTUZT14FEdl7Zejpeq22dP) senza modello.
  Microblog e Full Stack FastAPI usano l'URL vero e ne stampano solo il riferimento nel log conservato.
  Nella [ripetizione finale](https://modal.com/apps/alfio-caprino/main/ap-OcSzqUeOs9m91Hg8E8HeDS) entrambi i moduli
  Node superano build, test e avvio anche con `DEBUG=0` e la porta privata. Un errore lungo conserva il
  riferimento alla password. [Risultati e limiti](../../benchmarks/module-runtime/README.md#does-replacing-the-environment-file-change-what-the-app-can-connect-to).

**Criterio di accettazione.** L'app che legge il file si autentica sul servizio con il valore di prova autorizzato.
Il processo rispetta la precedenza dichiarata. Una chiave riservata all'avvio resta assente da installazione,
build, test e altri moduli. Nessun valore privato né corrispondenza inversa resta nelle uscite, nelle immagini
o nelle cache riusabili. Una corsa senza modello funziona alle stesse condizioni.

## I0 · Misurare prima di implementare la scansione

**Esempio.** Nel negozio, `paga` e `rimborsa` passano due indirizzi diversi allo stesso client.
Per `paga` il grafo deve collegare l'argomento al parametro e poi alla chiave dei pagamenti.
La persona vede l'host dei pagamenti con la sua provenienza. Se il valore dipende da un profilo
sconosciuto, vede i candidati condizionati al profilo o la chiave irrisolta.

- [x] **Contesto del sorgente.** Nelle [tre ripetizioni su Janura del 27 dicembre 2026](../../benchmarks/service-hosts/README.md#which-lines-should-accompany-a-call)
  (`50355a6d0`, `1cd87aff9`) la riga d'uso con tre righe per lato e le definizioni o gli argomenti
  annotati dà tutti gli host e la classe corretta in 20 casi su 20 ogni volta. Senza le prove lontane
  si ferma a 10. Togliendo le righe vicine si perde due volte il caso con due destinazioni.
  La [prova isolata sulla firma della funzione](../../benchmarks/service-hosts/README.md#does-the-parameter-list-help-when-a-caller-supplies-the-subdomain)
  suggerisce di verificare su altri casi il legame tra parametri e argomenti.
- [x] **Valore della configurazione.** Su [sette casi separati](../../benchmarks/service-hosts/README.md#what-does-the-configuration-value-add)
  (`533d6a4bc`, Janura, 27 dicembre 2026) aggiungere il valore della chiave selezionata a mano
  porta da 0 a 7 le risposte con host e tipo d'uso entrambi corretti, in tutte e tre le coppie.
  Costa 98 token d'ingresso in più per il gruppo. Per ogni URL il valore contiene già l'host.
- [x] **Rotte interne.** Nella [prova statica](https://github.com/acaprino/daodan/actions/runs/53137775780)
  (`781037862`) due POST incontrano il gestore dichiarato. Il GET con due candidati e il percorso
  calcolato restano senza arco.
- [x] **Contesto statico dal grafo.** In `781037862` la [misura a freddo](../../benchmarks/service-hosts/README.md#lexical-replay--1-january-2027)
  trova 4 pacchetti su 4 siti irrisolti senza indice, 2 completi contro 1 con la sola finestra.
  Mancano due chiamate nel caso 8 e una definizione nel 13. I test separano chiamanti, chiavi
  e profili, con mascheratura del file intero e del pacchetto.
- [ ] **Giudizio sul contesto (I2).** Raggruppare le prove per meccanismo di risoluzione.
  La regola A offre la riga d'uso e in 15 casi su 20 omette la riga che lega la variabile.
  Partire dalla funzione e dall'espressione dell'indirizzo. Risalire alle definizioni
  (`flows.Facts.constants` dove disponibile), agli argomenti di ciascun chiamante e alle chiavi
  con il loro profilo. Tenere separati i percorsi dei chiamanti. A richiesta invariata confrontare
  le righe scelte dal grafo con quelle annotate a mano. Contare a parte le prove mancanti nel
  contesto, le risposte errate a prove presenti e le attribuzioni alla funzione sbagliata.
  A contesto invariato provare la richiesta che esige i riferimenti alle prove per ogni host
  e consente di lasciare una destinazione irrisolta. Includere due host plausibili, una chiave
  senza valore e un profilo sconosciuto. A parità di fatti verificati e falsi preferire meno token.
- [x] **Agganci del runtime.** Il [benchmark](../../benchmarks/connection-sites/README.md)
  in [Kiri su Windows](https://github.com/acaprino/daodan/actions/runs/53137893677) a `827f6027e`
  ha verificato otto connessioni. Python 3.12.3 e Node 24.22.3 danno host, porta e riga
  nello stesso evento in 3 casi su 4 ciascuno, inclusa la callback e la libreria.
  Con TLS asincrono Python vede la destinazione e la riga in eventi separati.
  A Node mancano host e porta. Serviva 4/4 per ciascun runtime.

**Criterio di accettazione.** Ogni misura ha nel README del benchmark il protocollo e la regola di decisione,
committati prima della corsa, e il risultato con il commit. Una misura fallita o negativa resta scritta: decide se
la fase che ne dipende entra, cambia o resta una lacuna.

## I1 · Trovare i siti candidati dall'albero sintattico

- [x] [`address_sites.py`](../../daodan/core/address_sites.py) seleziona i nodi stringa con le query `strings` di
  [`entry-queries.json`](../../daodan/data/entry-queries.json) (`entries._query`) per le undici grammatiche
  iniziali e per Dart, Elixir, PHP, Ruby, Swift e attributi Vue. Nessuna espressione regolare sul sorgente.
- [x] Un candidato è una stringa fuori dai commenti il cui testo fisso contiene `://` (la
  [regola A](../../benchmarks/service-hosts/candidates.md), tenuta dalla misura). Nessuna regola nomina un servizio,
  una libreria, una funzione o un identificatore.
- [x] Un sito è un indirizzo, senza il testo che lo circonda nella stringa. Una stringa con più indirizzi, anche
  separati solo da una virgola, dà più siti alla stessa posizione, in ordine (`nth`).
- [x] Ogni sito conserva la posizione e la funzione quando disponibile. Lo schema pubblico del sorgente ha un
  segnaposto per parte variabile, con i nomi e le dichiarazioni dimostrate dallo snapshot. I nomi comprendono le
  proprietà: per `process.env.API_HOST` sono `process`, `env` e `API_HOST`. Se la riga contiene segreti, o l'indirizzo
  può contenere un pezzo di password o viene dopo il nome di una credenziale e `=`, lo schema resta nascosto. Se nelle
  stringhe unite dopo l'indirizzo la `@` arriva prima di `/`, `?` e `#`, ciò che la precede è un nome utente con la sua
  password, e resta solo il protocollo (`https://`). Se l'indirizzo ha già un percorso, la `@` può essere del percorso.
  Quando l'host ha un punto e nessuna porta l'indirizzo resta: in `"https://cdn.example.org/npm/" + name + "@" + version`
  la `@` è della versione. Negli altri casi lo schema resta nascosto.
- [x] `pipeline.FindEntryPoints` pubblica accanto allo snapshot un record verificabile legato al digest
  dell'inventario, allo snapshot e al lettore. Conta una volta lo stesso indirizzo sulla stessa riga nella stessa
  funzione. Se il record supera il limite segnala la lacuna e conserva le rotte.
- [x] [`address_settings.py`](../../daodan/core/address_settings.py) registra l'origine degli URL nei valori
  JSON, YAML e negli esempi dotenv pubblici. Un esempio resta separato dalla configurazione in uso.
  Le variabili restano irrisolte. I file dotenv privati restano esclusi.
- [x] Il lettore segnala i percorsi illeggibili, le grammatiche senza query `strings` e i file senza lettore.
  Ogni causa dà una sola lacuna, con il numero dei file. Vale anche per i file che l'inventario ha lasciato fuori.

**Criterio di accettazione.** Sui 20 progetti di [`cases.json`](../../benchmarks/service-hosts/cases.json) ogni riga
etichettata è un sito, casi 8, 14 e 15 compresi. I 23 siti sintetici e i digest dei progetti reali del benchmark
restano. La scansione dei siti legge solo lo snapshot e non esegue nulla del progetto, anche se il suo passo
(`pipeline.FindEntryPoints`) dichiara `EXECUTES = "container"` per gli strumenti dei framework.

**Verifica del 30 dicembre 2026.** In `9b538ddb4` la [prova sui file reali](https://github.com/acaprino/daodan/actions/runs/52848250490)
trova 20 righe su 20, incluse 8, 14 e 15, senza lacune. In `66f7990a7` lo [scanner](https://github.com/acaprino/daodan/actions/runs/52847533725)
conserva i 23 siti sintetici e tutti e tre i digest reali. Il [benchmark](../../benchmarks/service-hosts/README.md#i1-candidate-sites)
riporta conteggi, limiti e prove delle correzioni, compresa la conservazione delle rotte.

**Verifica del 31 dicembre 2026.** In `884b0db42` il nuovo lettore trova
[23 riferimenti sintetici su 23](https://github.com/acaprino/daodan/actions/runs/52924716807), senza aggiunte.
Sui [20 file reali](https://github.com/acaprino/daodan/actions/runs/52924839722) trova tutte le righe e il grafo
identifica 16 destinazioni esatte senza SCIP. Restano irrisolte 7, 8, 9 e 13. I tre digest dello scanner coincidono.

**Correzioni del 31 dicembre 2026.** Il testo prima di un indirizzo ne nascondeva l'host, di
`process.env.API_HOST` restava solo `process`, una password divisa in due stringhe restava nel record e ogni file
senza lettore dava una lacuna sua. Una seconda lettura ha trovato altri casi: due indirizzi separati da una virgola
contavano come uno, un `<token>` dentro l'indirizzo ne nascondeva l'host, e una password con `?` o `#`, o quella di un
secondo indirizzo, restava nel record. Ognuno di questi casi ha un test in
[`test_address_sites.py`](../../tests/test_address_sites.py). Sui 20 file etichettati candidati, host e gradi
[sono gli stessi di prima](../../benchmarks/service-hosts/README.md#results-on-30-december-2026). Le forme che ancora
sfuggono sono tra i [buchi dichiarati](../architecture/services/secrets-and-masking.md#known-secret-holes).

## I2 · Far giudicare ogni sito al modello

[Prova statica](https://github.com/acaprino/daodan/actions/runs/53148048737) in `e12658ff5`.
Le due serie hanno 22 siti ciascuna. Mancano ancora prove automatiche negli esempi 8 e 13.
Il risultato di qualità con motore è una misura separata.

- [x] Un task delegato nuovo in `delegated_tasks/` al posto di `hosts.py`, chiamato da `find_entry_points` dopo la
  scansione. Per ogni sito chiede: host, metodo e path; la fonte di ogni parte non scritta (`constant`,
  `configuration` con il nome della chiave, `computed`); se la destinazione è una rotta del progetto o un indirizzo
  esterno; se il sito è applicazione, test o esempio.
- [x] Il codice tiene solo la forma (`delegated_tasks.commands._object`): lo schema del task, un sito che esiste
  nell'inventario, un nome o un testo citato che le righe citate contengono. Una risposta scartata è una lacuna con
  il motivo. Il codice non riscrive un giudizio.
- [x] In `tests/test_box_hosts.py` catturare il testo dato al motore. Deve contenere solo la chiamata e le
  dichiarazioni necessarie, con riferimenti al posto dei valori privati. Usare le protezioni del prerequisito
  in `delegated_tasks/__init__.py`. Se il controllo fallisce, zero invii e `box_prompt_withheld`. Senza motore
  il giudizio è la lacuna `box_engine_unavailable`.
- [x] Il grado di prova di un giudizio è `inferred`. Un letterale intero resta `mentioned` anche senza modello.

**Criterio di accettazione.** La soglia scritta in [`judgement.md`](../../benchmarks/service-hosts/judgement.md)
sui siti etichettati, più i siti interni aggiunti in I0. Un test prova che una risposta con un host non presente
nelle righe citate viene scartata.

## I3 · Unire lo schema del sito a un fatto intero

**Parte deterministica già verificata.** La [misura del grafo](../../benchmarks/service-hosts/README.md#does-the-flow-graph-retain-the-evidence)
in `0716f611a` e `7bb7003d3` ha recuperato 5 host scritti e 11 dedotti, senza attribuzioni errate
sulle righe etichettate. In `8b89afacc` la [prova sulle chiavi e sui wrapper](https://github.com/acaprino/daodan/actions/runs/52856618723)
conserva la chiave e la posizione di una lettura standard riconosciuta dall'indice, senza leggere il valore privato.
Il confronto col registro richiede un host intero. La selezione per profilo è verificata sui dati
di Compose descritti qui sotto. Restano aperti gli altri modelli di distribuzione e il giudizio sulle rotte.

**Esempio.** Nel negozio, `checkout` legge `PAY_HOST`, assegna il valore a una variabile e la passa a
`endpoint`. Anche `refund` chiama `endpoint`, con un altro host. La traccia di `checkout` mostra la riga
di Compose, la lettura, la variabile, il parametro e il solo host di quel chiamante e profilo.

- [x] [`address_bindings.py`](../../daodan/core/address_bindings.py) conserva gli argomenti distinti per
  chiamata diretta. Usa una lettura lessicale univoca o quella dell'indice. Rifiuta una riassegnazione
  e richiede una prova del punto in cui termina l'host.
  [Prova con due metodi TypeScript e indice simulato](https://github.com/acaprino/daodan/actions/runs/52932937118)
  in `3e028294d`.
- [x] Il passo 8 distingue il parametro omesso da un argomento di valore sconosciuto. Legge
  i valori letterali predefiniti in Python, JavaScript e TypeScript, gli argomenti per nome
  in Python e le chiamate dirette dal modulo. Per `process.env` richiede la prova del simbolo
  globale di Node. [Regole e misure sui casi già noti](../../benchmarks/service-hosts/README.md#general-binding-rules).
- [x] Il passo 8 collega la chiave pubblica di un lettore d'ambiente indicizzato alla dichiarazione
  letterale in `services.<unità>.environment` (mappa o elenco `- CHIAVE=VALORE`) se concordano il
  modello del passo 4, il contesto di build univoco più vicino (senza conflitto con un contesto
  padre che dichiari la stessa chiave) e il profilo. Con più candidati la chiave resta irrisolta.
  Il filtro del profilo si conserva riaprendo la mappa. [Prova](https://github.com/acaprino/daodan/actions/runs/52932208942)
  in `7c776370c` e [varianti](https://github.com/acaprino/daodan/actions/runs/52932468472) in `07c81f24b`.
- [x] Il passo 8 risolve importazioni cross-file (dirette, alias, default, namespace, re-export,
  CommonJS `require`/`module.exports`, configurazioni centralizzate non mutate, catene di assegnazioni,
  fallback logici `||`/`??`/`or` senza promuovere il fallback a host, porte dinamiche nell'autorità e
  catene di chiamanti fino a 4 salti verificate in `reached()`).
  [Unit suite e siti](https://github.com/acaprino/daodan/actions/runs/53053279479) (`7a66b788a`: 372 test
  + 128 sottocasi, 47/47 siti), [regressione 9 repository](../../benchmarks/service-hosts/repositories.md#regression-after-step-8-cross-file-consolidation--31-december-2026)
  (5/5 misurabili completi, importazioni `0/3 -> 3/3`, 3/3 controlli su indice parziale completi, 0 errori)
  e [validazione indipendente su 30 repository nuovi](../../benchmarks/service-hosts/validation30.md)
  (4.935 file, 0 falsi positivi; `15/17` freschi/syntax-only completi, `10/11` su indice parziale separati,
  `2` non misurabili per assenza di build/modulo SCIP).
- [x] [Review della PR 312 e seconda verifica indipendente](../../benchmarks/service-hosts/evidence30.md)
  su 30 progetti completi, 4.869 file e una posizione per progetto. In `1bda41fe6`
  il passo 8 soddisfa tutte le attese in 13/14 casi con indice fresco e 6/11 con indice
  parziale. Sei casi sono incompleti. Nessuna attribuzione errata osservata sui 25
  misurabili. Quattro timeout al passo 5 e un indice TypeScript mancante restano fuori
  dal punteggio. Il recupero dei record SCIP sicuri conserva lo stato parziale.

- [x] In `flows.link_facts` un sito giudicato chiede una rotta come oggi una chiamata della tabella
  [`http-clients.json`](../../daodan/data/http-clients.json): servizio, metodo e schema del path (`path_schema`, `REST`).
  Vince la destinazione più letterale. Un pareggio è un arco incerto con i candidati.
- [x] **Host parziale.** `781037862` confronta il suffisso fisso completo dopo la prima etichetta
  variabile con `service_registry.load` (`hosts`). La [prova](https://github.com/acaprino/daodan/actions/runs/53137775780)
  conserva i candidati separati, anche in caso di parità. Nessuna promozione a servizio o host.
- [x] Per `configuration`, conservare la chiave e la sua provenienza nel grafo anche senza un valore
  pubblico verificabile. [Prova senza file privati](https://github.com/acaprino/daodan/actions/runs/52932962218)
  in `3e028294d`. La correlazione con una connessione osservata resta in I6.
- [x] Un sito con host sconosciuto resta sulla funzione univoca, senza un arco di chiamata.
  [Prova su ingressi variabili](https://github.com/acaprino/daodan/actions/runs/52855502208) in `815249861`
  e [funzioni omonime](https://github.com/acaprino/daodan/actions/runs/52856214763) in `7bb7003d3`.
- [x] `LINKS_SCHEMA` v5 in `815249861` tiene conto del record e della ricevuta.
  [Prova di invalidazione](https://github.com/acaprino/daodan/actions/runs/52855502208).
- [x] **Client e wrapper.** Il [confronto](../../benchmarks/service-hosts/README.md#first-cold-reading--1-january-2027)
  confermato in `781037862` conserva entrambi i lettori. Dei 12 archi, 1 resta senza wrapper e
  nessuno senza entrambi. La [prova I2](https://github.com/acaprino/daodan/actions/runs/53148048737) in `e12658ff5` copre anche la rotta dedotta e il pareggio.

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

**Verifica parziale.** In `815249861` la [prova del proxy](https://github.com/acaprino/daodan/actions/runs/52855502208)
mostra due trasporti aperti verso lo stesso host. In `7e33b5df0` il risultato del container distingue
la build dell'immagine dalla fase ignota quando il proxy è condiviso. La [prova della mascheratura](https://github.com/acaprino/daodan/actions/runs/52856738962)
in `31a6eb5be` è passata nella corsa che ha rilevato un errore nella fixture delle rotte. Nessuna di queste
prove attribuisce il contatto al codice dell'applicazione. La [prova isolata della rotta](https://github.com/acaprino/daodan/actions/runs/52856917097)
è passata in `b29a5886d` mantenendo gli stessi lettori di ingresso nelle due scansioni.

**Esempio.** Il negozio contatta lo stesso dominio durante build e avvio. Il risultato
conserva due righe con fasi diverse. Se il contatto coincide con il passaggio da una
fase all'altra, la fase rimane ignota. In tutti e tre i casi manca la riga di origine.

- [x] Il proxy mantiene `MARK_ALLOWED` per ogni apertura riuscita fino al limite dichiarato.
  Conserva le ripetizioni. Un permesso, un rifiuto o un tentativo fallito non contano.
- [x] Il [runner dei moduli](../architecture/services/container-and-egress.md#wire-protocol)
  distingue installazione, build, test, avvio ed esplorazione nella stessa rete.
  Restano solo host, porta e fase dopo la mascheratura. Una finestra incompleta,
  sovrapposta o assente lascia `contact_phase_unknown`. Vale anche per i comandi
  senza marcatori e per l'avvio esterno di un servizio.
  La [prova Kiri](https://github.com/acaprino/daodan/actions/runs/53139037312)
  a `7e8b3a675` ha distinto 5 aperture su 5 allo stesso host, oltre a tre degli
  strumenti in installazione. Il [primo tentativo](../../benchmarks/connection-sites/phases-first.jsonl)
  aveva rilevato solo quattro aperture verso il dominio scelto.

**Condizione per proseguire.** I0 ha dato esito negativo su entrambi i runtime.
`contact_origin_unknown` segnala che il proxy non dimostra il chiamante. I punti
seguenti restano sospesi finché la misura non supera la soglia.

- [ ] `dynamic/python_record.py`: un aggancio su `sys.audit` scrive `{site, host, port}`, dove il sito è il primo
  frame sotto `DYN_ROOT`, nella forma dei siti che il file scrive già. `VERSION` del registratore cambia.
- [ ] `dynamic/javascript_record.js`: lo stesso con i canali di `diagnostics_channel`.
- [ ] Un aggancio per runtime, mai uno per libreria. Gli eventi e i canali che cambiano tra versioni del runtime
  sono righe di `VERSION_RULES` con la loro riga in `docs/upstream-gaps.md`.
- [ ] Ogni file toccato dice con che cosa conta CPU e memoria, quale parametro riceve `container.shape` e come un
  processo chiuso per memoria arriva alla persona (regola degli esperti in AGENTS.md).
- [ ] Gli altri runtime (Go, JVM, .NET, Rust) dichiarano la lacuna con la causa.

**Criterio di accettazione.** In `benchmarks/connection-sites/` lo stesso host contattato durante build e avvio
produce due eventi distinti anche senza registratore. Una sola autorizzazione senza contatto non ne produce.
Per i runtime ammessi, proxy e registratore concordano sull'host e ogni chiamata di prova ha il suo sito.
Per una chiamata dentro un pacchetto è la riga del progetto che chiama il pacchetto.

## I6 · Correlare e consegnare

La [riapertura del flusso](https://github.com/acaprino/daodan/actions/runs/52855975334) in `bce1ed09f`
conserva l'indirizzo statico nel file `.daodan` e nell'API dell'App. La prova non copre la visualizzazione
nella finestra né la correlazione di una connessione con la riga del sorgente.

- [ ] In `tests/test_codebase_map_flows_observed.py` provare due moduli con la stessa chiave e un URL con
  credenziali. In `flows.link_facts` unire la chiave di I3 al solo host divulgabile della corsa, a parità di
  modulo, destinatario e fase. Se l'host manca o è ambiguo, lasciare il sito irrisolto in assenza di altre prove.
  Un valore configurato non prova una connessione.
- [ ] Confermare una chiamata solo con la connessione attribuita allo stesso sito, nella stessa corsa e fase.
  Un contatto di build o test non conferma una chiamata dell'app allo stesso host. Senza sito univoco restano
  l'evento e la lacuna con la causa, senza arco. Un sito calcolato può ricevere l'host dal registratore.
- [ ] I gradi restano distinti nel grafo e nei flussi: `mentioned`, `inferred`, osservato.
- [ ] Lo stesso fatto in App, MCP e file `.daodan`, riapribile. Una fase fallita o assente è una lacuna: non prova
  mai che il progetto non contatta nulla.
- [ ] Aggiornare `docs/specs/pipeline-contract.md`, `docs/architecture/README.md` e l'ADR, che passa ad *Accepted*
  con il solo testo in vigore.

**Criterio di accettazione.** Su un progetto reale con un host configurato da variabile e uno calcolato a runtime,
il flusso che passa dalla funzione arriva al servizio con il suo grado di prova, nella scansione completa. Nella
scansione veloce lo stesso sito c'è, come indirizzo non risolto.
