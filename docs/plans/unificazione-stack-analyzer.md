# Unificare in Mercury la lettura delle dipendenze

**Stato al 2 gennaio 2027.** Il pacchetto interno si chiama **Mercury**. La migrazione ha usato
`1.27.6-daodan.37`. La [versione inclusa in Daodan](../../daodan/core/stack_analyser.py) è `1.27.6-daodan.45`.
L'identificatore storico `stack-analyser` resta nelle mappe e nelle chiavi dei servizi.
La [revisione di partenza](https://github.com/acaprino/daodan/tree/22ec9e842f4d2cc70a8eaa97b824e7ce779dd5fb) usava `.35`.

## Esito della migrazione

**Esempio.** Un repository contiene un preset privato e due applicazioni che scelgono versioni diverse
di React tramite cataloghi. La mappa conserva il catalogo e i consumatori di ciascuna versione.
Il preset resta un indizio della tecnologia usata dal cliente e non provoca una richiesta di rete.

Con i lotti B–F è stato rimosso il processo esterno. Daodan usa l’inventario di Mercury,
i lettori statici della copia verificata e i modelli nativi di Daodan. Il [lettore dei manifesti](../../daodan/core/premap/mercury_manifests.py)
copre anche i vincoli quando manca il risultato del passo 3. Il [lettore Node](../../daodan/core/premap/npm_lock.py)
sceglie il lock della radice e collega origini, gruppi e cataloghi. Il controllo immediatamente prima
del ripristino continua a leggere il lock effettivo. Il [ponte](../../daodan/core/premap/stack_packages.py)
collega le dipendenze condivise di Cargo ai membri.

**[Confronto in Kiri sui 254 progetti](../../benchmarks/mercury-kiri/README.md).** Tra `.35` e `.37`
il tempo cumulato dei passi 1–4 passa da 21 h 26 min a 15 h 42 min (−26,7%). Su 213 progetti AWS e
41 progetti GitHub Actions le due versioni leggono lo stesso commit di ogni progetto. Il risparmio è del
28,6% sui 205 casi con i lettori attivi, gli stessi conteggi degli errori principali per fonte e le stesse
radici con installazione Node parziale. Le prove si fermano prima della ricerca degli avvisi di sicurezza.

**Confronto originale in Kiri.** In 41 progetti il vecchio lettore riportava 2.444 dipendenze
indirette Go assenti dopo la migrazione, contate una volta per nome e progetto. Per npm mancano 82
associazioni tra libreria risolta e unità, con 65 combinazioni distinte di progetto, nome, versione
e lockfile ancora leggibili. Coincidono tutte le 50.831 selezioni npm confrontate per posizione.
La [verifica della correzione Rust](../../benchmarks/mercury-kiri/README.md#cargo-minimum-and-workspace-discovery)
recupera le 3.155 associazioni Cargo perse su `hoppscotch` e `axum`, insieme al modulo e ai tre
comandi mancanti in `hoppscotch`. I totali del corpus restano quelli della migrazione originale.

**Esempio.** Il negozio cita un modulo come indiretto in due file `go.mod`. Mercury conserva entrambe
le dichiarazioni. Nel confronto dei nomi per progetto quel modulo conta una volta.

**Go, verifica statica su `.42`.** Rileggendo i [79 manifesti dei 41 progetti](../../benchmarks/mercury-kiri/README.md#go-indirect-requirements)
Mercury recupera 2.814 richieste indirette e tutte le 2.444 coppie progetto e modulo mancanti.
Il dato riguarda i file salvati e lascia invariati i totali della prova in Kiri.

**Esempio.** Un’applicazione usa un modulo nella cartella accanto. Se il suo `go.work` include
`../lib`, i due lettori considerano quel modulo locale. Su `.43` le 2.814 richieste indirette
dei 79 manifesti restano invariate.

**Go e Cargo, prova in Kiri su una `.44` provvisoria mai pubblicata.** Il comando `go` conferma le regole dei workspace su
otto casi costruiti e dà le stesse richieste indirette di Mercury in dodici progetti pubblici. Cargo risponde per 20 dei 22
lock di dieci progetti e non seleziona nulla che manchi al lock. Gli altri due li rifiuta per regole sue
([prova](../../benchmarks/mercury-kiri/README.md#cargo-minimum-and-workspace-discovery)).

**Esempio.** Il negozio impone una versione di una libreria usata da un pacchetto npm.
Nella stessa cartella c’è anche un progetto Python. Solo l’unità npm riceve il collegamento
alla copia che il pacchetto può usare secondo il lockfile.

**Node, verifica statica su `.44`.** Mercury collega le regole alle copie del lockfile con le classi di npm
([decisione](../adr/2027-01-02-relate-overrides-with-the-package-managers-own-readers.md)). La
[prova sugli override](../../benchmarks/mercury-kiri/README.md#node-overrides) usa le unità registrate nella corsa in Kiri
e confronta ogni copia con la risposta di npm. Restano identiche le 50.831 selezioni npm del corpus, di cui 22.062 nei 14
progetti interessati. Delle 82 associazioni storiche 62 sono recuperate. Altre 19 erano sbagliate: 17 attribuivano a
un'unità Python, Ruby o Rust, o a una regola che npm non legge, una copia che non la riguarda, e 2 indicavano una copia
che nessuna regola governa. Resta una riga, di un'unità Maven che lancia npm nella sua cartella con un plugin. La prova la
segna come mancante. Un'altra lettura dello stesso giorno la contava fra le sbagliate, perché il pacchetto resta all'unità npm:
62 e 20. Quale dei due conti vale è da decidere.

**Node, prova in Kiri su `.44`.** Il 2 gennaio 2027 [i 14 progetti](../../benchmarks/mercury-kiri/README.md#node-overrides-in-kiri)
hanno dato lo stesso esito con il grafo reale dei moduli: 82 associazioni su 82 come nella tabella. Nelle 74 posizioni
confrontate con i pacchetti installati da npm la versione è quella del lockfile. Per altre 35 manca un'installazione da
confrontare. Su `primer-react` Python si chiude spesso con un errore di memoria sul runner Windows, con entrambe le
versioni di Daodan: un solo giro su 11 è arrivato alla fine. La causa probabile è [un difetto di tree-sitter
0.26.0](../upstream-gaps.md#register-of-forks-and-gaps), che Daodan evita da `d248b6f3`.

**Da decidere.** Gli altri pacchetti di un lockfile npm arrivano ancora a ogni unità che ne divide la cartella: 3.041 righe
in 29 progetti, prima e dopo la migrazione. La regola scelta per gli override varrebbe anche per loro.

**Review dell’architettura, 2 gennaio 2027, `.43`.** L’analisi rapida e quella completa usano lo stesso risultato di
Mercury. Renovate non è incluso, installato né eseguito. I 122 gestori restano un dizionario: 109 hanno criteri
predefiniti e sono tutti riconosciuti su un campione, 13 aspettano una configurazione. Su quel campione 25 danno
pacchetti nell’analisi rapida, 12 solo la versione di uno strumento, 23 solo una tecnologia e 49 solo il nome del file.
Gli avvisi esistono per npm, PyPI e crates.io. Le versioni nei Dockerfile vengono ora dalle sole immagini lette da
Mercury ([esempio](../upstream-gaps.md#mercury)). «Un solo produttore per fatto statico» resta aperto per i manifesti:
su 51 nomi di file letti, 26 hanno una risposta sia da Mercury sia da un lettore del passo 4. Le righe si uniscono e
tengono entrambe le fonti. La revisione ha trovato righe con due valori: lo stesso digest di un’immagine scritto in due
modi, una versione di `Package.swift` a cui Mercury toglie l’operatore, lo stesso vincolo di `pyproject.toml` in un altro
ordine. Il 2 gennaio 2027 le tre cause sono chiuse. L’etichetta e il digest di un’immagine sono due campi con una sola
regola (erano 95 immagini), Mercury tiene il tipo di vincolo di `Package.swift` e un vincolo Python scritto in due modi è
uno solo. Sui pacchetti dei manifesti non resta nessun conflitto (erano 27). Ne restano due sulle unità Python di due
librerie, `customtkinter-lib` e `requests`, fra due lettori del passo 4. Nessuno dei due produttori contiene tutte le
righe dell’altro: toglierne uno prima di colmare le differenze farebbe perdere fatti.

**Archivio distribuito.** Il 2 gennaio 2027 il confronto in CI ha trovato 22 mappe `.js.map` in più nell'archivio
di `.43` e due changelog che il confronto escludeva. Il programma, i lettori WASM e le licenze erano identici.
L'archivio non veniva dalla CI. Impacchettando subito dopo `npm ci` si riottengono gli stessi file in più, perché
npm prende anche quelli che i pacchetti inclusi escludono. Daodan distribuisce ora l'archivio costruito dalla CI,
con la stessa versione e un nuovo SHA-256 ([registro](../upstream-gaps.md#register-of-forks-and-gaps)).

**Prove in Kiri, 2 gennaio 2027.** Node, Python, Go, Cargo, Maven, NuGet e la copertura hanno ciascuno un test, un caso
per voce ([`native/`](../../benchmarks/mercury-kiri/native/)). Gli esiti sono nel
[benchmark](../../benchmarks/mercury-kiri/README.md). Restano da provare la versione della piattaforma di Quarkus che
Maven importa in otto POM, le versioni dei pacchetti NuGet e tre casi della copertura (`nowinandroid`, `polar`,
`anything-llm`). Gli avvisi del passo 9 si confrontano con
[un’unica edizione del catalogo](../../benchmarks/mercury-kiri/README.md#step-9-on-the-same-pairs): fatto su tre
coppie di `.43`, da rifare sulla candidata. Per gli override di Node il confronto copre anche i 254 progetti, sui soli file
([risultati](../../benchmarks/mercury-kiri/README.md#dependency-check)), e resta da fare sulle installazioni. Restano da
verificare le varianti non coperte dai campioni.

**Prova sul pacchetto.** In Cloud la wheel è stata estratta in una cartella vuota con Node già disponibile.
Il primo avvio ha verificato l’archivio incluso e letto una versione npm e un vincolo Node senza caricare
il preset privato o avviare lo script del progetto. Nel [confronto offline](../../benchmarks/dependency-check/lockfiles/mercury-results.json)
con OSV-Scanner 2.8.1 coincidono le 3.594 coppie npm esterne sommate sugli otto campioni. Le altre sei di OSV
sono membri locali dei workspace. Il controllo locale usa 3.593 coppie perché una ha una patch.
Le due origini Git di Hoppscotch restano una lacuna esplicita.

## Registro interno e manutenzione

**Esempio.** Un file `package.json` può interessare due gestori. Per dire quale versione di una libreria
è stata selezionata occorre un lockfile. Per dichiararla installata serve la prova di un'installazione.

| Componente | Disponibile | Resta da fare |
|---|---|---|
| [Registro dei gestori](../../mercury/src/managers.json) | Tutti i 122 identificatori di Renovate 44.239.1 e le categorie. [Selettori interni](../../mercury/src/managerFiles.ts) per i 109 gestori con criteri predefiniti. I 13 che richiedono contesto o configurazione restano inattivi | Verificare per ogni famiglia le varianti di percorso e l'estrazione effettiva. Un gestore censito da solo non dà copertura |
| [Agente stack-catalog](../../.claude/agents/stack-catalog.md) | [Matrice delle fonti](../../mercury/upstream/README.md), archivi verificati, confronto offline di registrazioni, criteri e implementazioni. 216 cartelle di Scalibr alla revisione compilata, 22 delle quali fuori dai lettori | Ad ogni aggiornamento esaminare anche i test, il codice che i gestori di Renovate prendono da fuori e i nuovi formati. Rivedere gli algoritmi interessati e rieseguire le prove |
| [Inventario](../../mercury/src/inventory.ts) | Candidati, vincoli di versione anche senza pacchetti, selezioni npm v2/v3, pnpm v9, Yarn e Bun testuale. [Ponte Python](../../daodan/core/mercury.py) e controllo di sicurezza | Ampliare i casi indipendenti della fase 3 |
| [CI e Yarn](../../daodan/core/premap/mercury_readers.py) | [Workflow](../../daodan/core/premap/mercury_ci.py) e [origini Yarn](../../daodan/core/premap/mercury_yarn.py) con comandi e risultati indipendenti. I parser arrivano dall’archivio verificato di Mercury | Nel confronto in Kiri il lettore CI ha lavorato su 225 progetti e il lettore Yarn su 19. Verificare le varianti di configurazione non coperte |
| [Confronto indipendente](../../benchmarks/dependency-check/lockfiles/mercury_compare.py) | Le cinque fixture passano da 5 a 12 coppie esterne esatte, con 3 aggiunte da pnpm, 2 da Yarn e 2 da Bun | Ripetere per le altre famiglie e misurare il prodotto completo sullo stesso runner storico |

**Obiettivo.** Mercury legge una volta i file del progetto e descrive pacchetti, versioni richieste,
selezioni dei lockfile, strumenti e CI. Daodan elimina installazione, esecuzione e dati operativi di Renovate.
Da OSV-Scalibr riprendiamo il modo di estrarre e verificare i fatti. Il prodotto continua a funzionare
senza un secondo scanner, senza Go aggiuntivo e senza inviare l'inventario all'esterno. I suoi lettori dei lockfile che
Mercury non legge da sé [stanno nell'archivio di Mercury](../adr/2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md)
come WebAssembly. Go serve solo ad Actions, quando li compila.

| Ordine | Risultato verificabile | Condizione per passare oltre |
|---|---|---|
| 1 · [Integrare](#1-integrare-e-verificare-il-registro) | Registro di Renovate in Mercury e verifica per file, dipendenza e consumatore | Ogni fatto oggi usato ha un esempio verificabile e una destinazione |
| 2 · [Unificare](#2-unificare) | Un'uscita statica di Mercury per scansione rapida e completa | Anche un progetto con sola CI o solo vincoli di versione conserva i dati |
| 3 · [Trasferire](#3-trasferire) | Migrazione per famiglia, comprese CI e origini Yarn | Ogni famiglia passa le prove senza l'aiuto di Renovate |
| 4 · [Rimuovere](#4-rimuovere) | Eliminazione del programma, del lettore e dei dati derivati | Prodotto confezionato verificato da cache vuota, zero dipendenze operative |
| 5 · [Estendere](#5-estendere) | Grafi dai lockfile con dipendenze transitive e gruppi di sviluppo | Ogni nuova selezione ha una prova e un'origine esplicita o ignota |

La fase 4 conclude la sostituzione. La copertura aggiuntiva della fase 5 può procedere per formato appena
il relativo lettore è autonomo. Una funzione nuova di Scalibr non deve ritardare la rimozione.

## 1. Integrare e verificare il registro

**Esempio.** Nel negozio, il sito e il pannello ordini chiedono la stessa libreria. Un solo catalogo ne
indica la versione. La persona vede una dichiarazione condivisa e i due usi, anche se il conteggio dei
pacchetti distinti resta uno.

[Mercury](../../daodan/core/stack_recognition.py) produce dichiarazioni al passo 3.
Al passo 4 [le fonti registrate](../../daodan/core/premap/__init__.py) le combinano con i dati
dei modelli. Il [runner](../../daodan/core/container_runner.py) prepara il solo archivio verificato di
Mercury per i lettori CI e Yarn. Le prove storiche qui sotto descrivono la base del confronto.

| Prova già disponibile | Che cosa dimostra | Uso nella migrazione |
|---|---|---|
| [Passo 4, revisione `57c49bbcd`](../../benchmarks/step4-baseline/cases) | Su 252 casi in container, 251 riportano `ran` per Renovate e 248 anche per la fonte `stack-analyser` del passo 4. Mediana della fonte Renovate 83,173 s, p95 113,702 s | Leggere `meta.premap_sources` per `scan_mode=container`, tempi dei 251 `ran`, p95 al rango superiore. Comprendono setup e lavoro accessorio. Il risparmio netto va misurato |
| [62 estrazioni registrate](../../tests/fixtures/benchmarks/project-model/results/premap-runs) | Nei report compaiono, tra gli altri, npm in 21 casi, GitHub Actions in 20, Dockerfile in 16 | Elencare anche i gestori senza fatti conservati da `read`. Verificare a parte le famiglie assenti dalle registrazioni |
| [Cinque fixture Node, revisione `271432078`](../../benchmarks/dependency-check/lockfiles/README.md) | Il solo lettore statico `npm-files` passa al controllo 5 coppie esterne esatte contro 12 di OSV-Scanner 2.8.1. Delle 7 in più, 5 figurano già nei report storici Renovate | Due controlli npm, poi pnpm +3, Yarn Berry +2, Bun +2. È un confronto isolato, senza l'intera pipeline né installazioni |

Lo stato `ran` indica che la fonte ha risposto. Non misura la correttezza né il contributo esclusivo.
In `monitorcontrol`, `clojure-test-runner` e `cppitertools` la proiezione `stack_packages` risultava
`not_needed` mentre Renovate risultava `ran`. Ispezionare per primi questi casi e `gin-vue-admin`, dove
Renovate non è partito. La proiezione delle dichiarazioni è distinta dall'esecuzione del passo 3.

**Verifica restante.** Riutilizzare il confronto per fonte dell'[audit dei 23 progetti](../../benchmarks/box-context/dependency-sources/README.md)
per produrre una tabella delle differenze in `benchmarks/box-context/dependency-sources/`. Affiancare le
[prove dei lockfile](../../benchmarks/dependency-check/lockfiles/compare.py) e la [riproduzione dei workflow](../../benchmarks/minimum-product/ci_replay.py).
L'audit storico usava versioni precedenti del riconoscitore. Riprendere i casi, misurare di nuovo il contributo
esclusivo di ciascuna fonte sulla revisione di partenza e separare tre insiemi di risultati.

- **Atteso.** Annotare dai file originali con hash, specifiche e, dove necessario, risposte del gestore ufficiale
  in Kiri. Indicare il file, la posizione, il proprietario, la richiesta, la selezione, l'origine e il gruppo.
  Sostituire l'uso di `recorded()` per ottenere i siti diretti. Procurare anche i manifesti mancanti
  nei campioni grandi alla medesima revisione. Conservare separatamente i dati storici.
- **Prima.** A parità di input distinguere l'uscita di ogni fonte, i fatti rimasti dopo `premap.join` e ciò
  che raggiunge strumenti, comandi, servizi, preparazione e sicurezza. Usare le registrazioni per il confronto.
- **Dopo.** Nelle prove escludere la fonte rimossa prima di unire i dati. Confrontare rapido con rapido e
  completo con completo. Per ogni differenza indicare perso, aggiunto, duplicato o corretto, con prova,
  effetto sul consumatore e test. Nessun doppio avvio nel prodotto per fare il confronto.

I primi controlli puntuali sono le 59 posizioni di Express e Solid Hacker News, le due condizioni di
`packaging` in `markers` e, in `mix-dotnet-central`, il riferimento a `Microsoft.AspNetCore.App` e i tre
collegamenti `used_in`. Sono casi dell'audit in cui il solo conteggio dei nomi nasconde una differenza.

## 2. Unificare

**Esempio.** Il negozio richiede Axios `1.19.0`, una regola della radice impone `1.20.0` e il lock seleziona
`1.20.0`. La persona può risalire ai tre file. Prima dell'installazione la versione selezionata resta
distinta da quella installata. [Caso reale riproducibile](../../benchmarks/dependency-check/lockfiles/README.md#larger-examples).

| Proprietario | Cosa produce o consuma |
|---|---|
| **Mercury, passo 3** | Un solo passaggio `--evidence-only` sulla copia verificata dell'inventario. I lettori in `mercury/src/rules/` associano dichiarazioni, vincoli, lock e dati CI ai file. Registrare gli input in `reads` o [`readerInputs.ts`](../../mercury/src/readerInputs.ts). Nessun secondo giro sul disco |
| **Ponte Python, passi 3–4** | [`stack_recognition`](../../daodan/core/stack_recognition.py) valida il contratto. `stack_packages` proietta i fatti in `premap` senza riaprire i file. Il passo 4 associa moduli e usi, applica le regole di preparazione e lega i job ai test già noti |
| **Gestori ufficiali in Kiri** | Producono membri effettivi dei workspace, modelli di build, risoluzioni per ambiente e installazioni. Arricchiscono gli stessi fatti. Il passo 3 resta indipendente da questi risultati, così può scegliere i gestori da eseguire |
| **Indici, osservazione e passo 9** | Conservano riferimenti ed esecuzioni osservate come prove distinte. Il controllo usa i fatti registrati, [`versions.py`](../../daodan/core/versions.py), [`ecosystems.py`](../../daodan/core/ecosystems.py) e il catalogo locale. Nessun nuovo lettore, comando o accesso al progetto al passo 9 |

### Contratto minimo

**Esempio.** Un repository contiene solo un workflow e `.nvmrc`. Daodan mostra il job e Node anche
con zero pacchetti. Se il workflow è illeggibile, la versione Node resta disponibile e il file ha una causa.

- Conservare `packages` per le richieste esplicite, con `declared_in`, riga quando disponibile, nome effettivo,
  alias, ruolo, gruppo, marker, target, catalogo, `used_in` e `use_sites` quando pertinenti. Una menzione o un
  vincolo ereditato non crea una dichiarazione locale. Un pacchetto può esistere fuori dal catalogo tecnologie.
- Conservare `toolchains`, `package_origins`, `node_declarations`, `package_graphs` e `node_installations`
  secondo il loro significato. Identificare un nodo del lock per radice, file e chiave nativa completa.
  Rappresentare gli archi con il consumatore e la condizione. Unire solo prove compatibili per sito, identità,
  origine e ambiente. Una divergenza resta visibile con entrambe le fonti.
- Conservare i percorsi previsti dal lock npm in `node_declarations.locked`. Per pnpm, Yarn e Bun usare chiavi native
  e un collegamento esplicito al manifesto quando dimostrato. Adeguare insieme `versions.npm_lock_slot`,
  la proiezione di [`security/inventory.py`](../../daodan/security/inventory.py) e la copertura. Oggi ricavano
  informazioni da `node_modules/`. Inventare quel percorso attribuirebbe alias e consumatori errati.
- Estendere `stack.json` e `stack_inputs` a tutti i fatti e agli errori, anche senza `packages`. Validare
  percorsi, righe, tipi, versione e impronta. Contare le nuove liste nei limiti del [launcher](../../daodan/core/stack_analyser.py)
  di 16 MiB, 100.000 elementi e, per i lock e le regole che li cambiano, 200.000 righe. Un limite raggiunto va segnalato.
  Un formato ignoto lascia una lacuna localizzata.
- Aggiornare le versioni dei contratti incompatibili, le ricevute e `premap._inputs`. Provare il cambio di un
  solo lock, workflow o lettore a tecnologie immutate. Una vecchia mappa resta consultabile, la cache di lavoro
  va ricostruita. Se il riconoscimento fallisce, conservare `tools = null`, la causa e i modelli nativi disponibili.

**Un solo produttore per fatto statico.** [`module_graph.package_facts`](../../daodan/core/premap/module_graph.py)
oggi affianca a Mercury sette lettori. Per ciascun lotto confrontare anche `module_graph`,
`python_build`, `requirements`, `npm_lock`, `jvm_files`, `project_files` e `vcpkg`. Portare sotto il contratto
di Mercury le dichiarazioni che producono. Conservare il parser ufficiale già valido, per esempio
quello dei requirements pip, tramite il ponte se serve Python. Lasciare al passo 4 radici, unità, comandi,
modelli e collegamenti. Rimuovere la produzione duplicata appena il nuovo percorso supera le prove.
Verificare anche la scansione rapida, la ripresa con Kiri e il recupero da cache corrotta.

Si mantengono le decisioni su [una scansione](../adr/2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)
e [raccolta nei passi proprietari](../adr/2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md).
Con la prima modifica del contratto registrare la decisione, l'indice ADR e i passi [3](../architecture/steps/03-recognize-stack.md)
e [4](../architecture/steps/04-find-modules.md). Questo piano descrive il lavoro proposto.

## 3. Trasferire

**Esempio.** Nel negozio un job prepara PostgreSQL, richiede un pacchetto di sistema e lancia i test in
`api/`. Dopo la migrazione la persona vede lo stesso servizio, lo stesso prerequisito e la stessa directory.
Una variabile calcolata che non si riesce a interpretare rimane segnalata sullo step interessato.

**Implementato in Cloud il 31 dicembre 2026.** Il lotto A ha ora un lettore dedicato. Il registro dei file CI
usa l’inventario dello snapshot per segnalare le pipeline non supportate, anche senza container. I riferimenti
a un’azione e la versione dello strumento configurato nello step hanno siti distinti. I consumatori delle mappe
precedenti riconoscono ancora le lacune CI storiche. Per il lotto B sono indipendenti le origini Yarn e i controlli
sui percorsi locali prima del ripristino. Le [prove di isolamento](../../tests/test_mercury_readers.py) usano
esempi sintetici e i parser inclusi nel pacchetto. Il confronto in Kiri dei passi 1–4 è riportato all’inizio di questo piano.

La tabella conserva il piano per famiglia e le prove da estendere. Per ogni famiglia partire dai
lettori interni esistenti, provare il parser ufficiale, poi una libreria mantenuta con licenza compatibile.
Per sorgente e markup usare gli alberi sintattici. Documentare una lettura manuale solo dove le alternative
non danno il dato. Incorporare i dati del registro secondo la matrice delle fonti. Ricostruire gli algoritmi dai contratti pubblici e dai parser dei fornitori.
Per ogni estensione provare il lettore da solo e insieme ai modelli. Il processo esterno è stato eliminato anche in Kiri.

| Lotto | Cosa trasferire in Mercury | Prova di uscita specifica |
|---|---|---|
| A · CI | Separare `_workflows` e la classificazione dei file dal report esterno. Usare i parser e [il valutatore](../../mercury/workflow_linux.mjs) già trasferiti nel pacchetto. Coprire GitHub, Forgejo, Gitea, GitLab e SourceHut | Provare trigger, `uses` e riferimenti multipli, setup, servizi, matrici, defaults, `!reference`, job condizionali, shell, directory, APT, Docker e Compose. Un file CI riconosciuto ma non letto conserva `ci_not_read` |
| B · Yarn e Node | Il parser Yarn è già in Mercury. Accorpare in `rules/spec/nodejs` i fatti statici duplicati di `npm_lock`, cataloghi pnpm e Yarn, alias tramite `npm-package-arg`, sezioni di sviluppo, dipendenze locali, origini e lock npm. Includere Bun e distinguere Deno, JSR e `npm:` | Classic e Berry, `__archiveUrl`, registri per scope, `portal:`, `file:`, `link:`, workspace, override, alias omonimi e lock annidati. Provare rifiuto dei percorsi fuori copia prima del ripristino |
| C · Strumenti e immagini | Trasferire `VERSION_MANAGERS`, `TOOL_DEPTYPES`, `PACKAGE_TOOLS` e vincoli da asdf, mise, proto, nvm, nodenv, pyenv, Rust, wrapper Maven e Gradle, Bazelisk, Ruby, Bun, Terraform, manifesti, CI, Dockerfile, Compose e devcontainer | Distinguere runtime, gestore, wrapper e libreria. `engines`, `packageManager`, Volta, `global.json`, Python, Go, SDK e compilatori devono avere un sito. Separare tag, variante e digest delle immagini |
| D · Python, Rust e Go | Completare i lettori di PEP 621, Poetry, requirements, Pipenv, `setup.cfg`, parti letterali di `setup.py`, Cargo e Go Modules. Conservare marker, extras, gruppi, rinomina crate, `workspace.dependencies`, `replace` e vincoli di toolchain | Due target incompatibili restano separati. Un file eseguibile o una build dinamica richiede Kiri per ogni valutazione. Una sostituzione locale resta locale |
| E · JVM e .NET | Coprire Maven, Gradle, Gradle Lite, sbt e NuGet. Conservare ruoli parent e BOM, cataloghi, proprietà, plugin Kotlin, Scala, versioni centrali e framework | Confrontare dichiarazioni con modelli Maven, Gradle e MSBuild per configurazione. Il BOM mantiene il ruolo e una proprietà irrisolta rimane tale: vero per Maven nei lettori statici e in Mercury. La versione in vigore viene solo dal POM effettivo: la [prova in Kiri](../../benchmarks/mercury-kiri/native/test_04_maven.py) la chiede per 13 importazioni di due progetti, con il sito e la versione attesi (@@MAVEN_RUN@@). Dove il modello non la prova, Maven non è fra le fonti della riga |
| F · Altri gestori | Coprire Pub e Flutter, Mix e Hex, SwiftPM, Bundler, Composer, Conan e le dichiarazioni di vcpkg. Verificare anche i gestori presenti solo nel report grezzo. Estendere la mappa `ECOSYSTEMS` del ponte dove manca, ad esempio per Conan | Separare SDK e piattaforma PHP dalle librerie scaricate. Ogni ramo di `manager_ecosystems`, `_constraints`, `_central` e `_uses` ha prova positiva e negativa o una motivazione verificata di esclusione |

### Due passaggi delicati

**Esempio.** Un workflow del negozio richiama uno script npm che prepara Docker Compose. Il passo 3 registra
il richiamo. Il passo 4 lo collega al test e al servizio giusto prima che Compose scelga cosa leggere.

Conservare nel passaggio tra i due passi i soli dati CI necessari, con valori sensibili protetti. Nessun dump
dei documenti YAML, segreti o URL con credenziali. Il ponte usa `context.stated` dopo i lettori dei test e
prima di Compose e BuildKit. Oggi `premap.derive` aggiorna `context.stated` per le fonti native selezionate.
Rendere esplicito l'aggiornamento anche per chi collega i dati CI statici. Provare che un cambio d'ordine
non faccia perdere i test. Preservare `workflow_triggers`, `ci_jobs`, `ci_steps`, `ci_builds`, `services`,
`compose`, `prepares`, `tests`, toolchain e pacchetti di sistema. La scelta dei comandi ammessi resta a Daodan.
Eliminare la dipendenza di `flow_entries` dall'ordine e dal numero di comandi del vecchio lettore.
In `security/coverage.py` distinguere una lacuna sui comandi da una che nasconde dipendenze.

**Esempio.** Il negozio contiene sia `npm-shrinkwrap.json` sia `package-lock.json`. Se il primo seleziona
una release pubblica già classificata come malware, Daodan salta il ripristino di quella radice.
Con un lock illeggibile mostra invece che il controllo preventivo è indisponibile.

Conservare il [controllo preventivo](../adr/2026-12-19-refuse-known-malicious-releases-through-the-producer-before-dependency-code-runs.md)
in `preparation/node.py::npm_refusal` prima di `npm ci` e del rebuild. Mantenere precedenza di shrinkwrap fino a npm 11,
selezione pubblica esatta, esclusione dei link e causa del formato v1. Verificare che lock e impronta siano
quelli del ripristino. Se la scansione manca o è obsoleta, il produttore preventivo deve ancora funzionare
sul lock effettivo. Mantenere questa lettura di sicurezza indipendente senza produrre un secondo inventario.
Nessuna nuova regola di blocco per altri gestori in questa migrazione.

## 4. Rimuovere

**Esempio.** Un cliente usa Renovate e nel suo repository un preset punta a un host irraggiungibile.
Daodan riconosce la tecnologia, legge normalmente il progetto e non richiede accesso a quell'host.

| Superficie | Stato della rimozione |
|---|---|
| Esecuzione | Rimossi il lettore esterno, la registrazione, il setup npm del bot, i parametri, le richieste di preset e la cache dedicata. Aggiornati albero della pipeline, routing e messaggi |
| Chiamanti | Migrati i lettori CI in `commands.py`, `delegated_tasks/{commands,module_commands}.py`, `container.py`, `entry_points/flow_entries.py`, `preparation/base.py`, `system_brief.py` e `security/coverage.py`. Conservare la compatibilità con le mappe precedenti fino alla loro invalidazione |
| Dati operativi | Ritirati il vecchio elenco CI, il suo generatore e la configurazione del bot. Eliminata la seconda visita del progetto per i file CI |
| Prodotto e prove | Convertite le prove correnti in letture dei file. Verificati pacchetto, wheel e dipendenze di produzione. Restano le registrazioni storiche, la provenienza del registro e il [riconoscimento nei progetti](../../mercury/src/rules/ci/renovate.ts). Provati i passi 1–4 in Kiri. Sul caso `gin-vue-admin` la preparazione resta bloccata dalla risoluzione dei file di ambiente di Compose |

### Criteri di verifica per il rilascio

- **Copertura.** Tutti i fatti validati della fase 1 ritrovati, zero perdite inspiegate e zero falsi abbinamenti
  nei casi negativi. Ogni correzione ha una fonte indipendente. Verificare anche comando, directory, servizio,
  vincolo, versione, decisione di ripristino e causa mostrata. Una lacuna nuova su un fatto prima corretto blocca il lotto.
- **Isolamento.** Con cache vuota e prodotto confezionato, zero installazioni, import, processi, richieste
  di rete o letture di dati operativi di Renovate. Prova con file sentinella per ogni strumento sull'host,
  link fuori radice, plugin, configurazione eseguibile e timeout. Il codice del progetto gira solo in Kiri.
- **Costo.** Misurare sulle stesse revisioni, runner e opzioni prima e dopo, a cache vuota e calda.
  Registrare mediana e p95 dei passi 3–4 insieme e separati, memoria massima, byte prodotti e scaricati,
  errori e timeout. Indagare ogni regressione ripetibile del percorso rapido prima del rilascio.
- **Consegna.** Eseguire i test di contratto e dei consumatori in CI, inclusi `test_stack_package_declarations`,
  `test_ci_prerequisites`, `test_codebase_map_local_deps` e `test_security_sources`. Per ogni modifica al pacchetto
  usare [Mercury su GitHub Actions](../../.github/workflows/mercury.yml), CLI confezionata, versioni,
  archivio e SHA allineati. Rigenerare criteri file e cataloghi interessati, verificare gli ID e la copertura
  dei segreti. Registrare versioni, licenze, prove e limiti in [upstream-gaps](../upstream-gaps.md#version-support).
  Le prove reali in Kiri partono su GitHub Actions su richiesta del proprietario.

**Ripristino.** Tenere separati i lotti. Se una prova fallisce, fermare il passaggio della famiglia e
ripristinare insieme codice, contratti, archivio, pin e dati generati della revisione compatibile. Dopo
la rimozione, tornare all'ultima versione autonoma verificata o dichiarare la lacuna del lettore guasto.
Nessun ripiego automatico su Renovate.

## 5. Estendere

**Esempio.** Nel negozio il pannello usa una libreria per sviluppo e il sito la usa per servire le
richieste. La persona vede entrambi i percorsi. La libreria nel suo insieme non è esclusiva dello sviluppo.
Un'altra voce presente solo nel lock resta elencata con uso sconosciuto.

### Cosa prendere da OSV-Scalibr

Riferimento fisso [`49ec7913b240`](https://github.com/google/osv-scalibr/tree/49ec7913b240),
la revisione inclusa in [OSV-Scanner 2.8.1](https://github.com/google/osv-scanner/blob/v2.8.1/go.mod).
Mercury compila e sorveglia `51620443f66a`. Le 194 cartelle dei lettori sono uguali nelle due.
Usare il binario ufficiale offline sui campioni per trovare differenze. Risolverle sul formato e con
lo strumento nativo. Una coincidenza tra due scanner da sola non certifica la copertura.

| Comportamento verificato nel sorgente Google | Applicazione in Daodan |
|---|---|
| [Selezione dei file ed estrazione separate](https://github.com/google/osv-scalibr/blob/49ec7913b240/extractor/filesystem/filesystem.go#L54-L85) | Applicare già in fase 2 le regole del catalogo al perimetro inventariato. Condividere il documento interpretato tra lettori dello stesso formato |
| [Fonte, durata ed errori per file](https://github.com/google/osv-scalibr/blob/49ec7913b240/extractor/filesystem/filesystem.go#L621-L645) | Conservare i fatti validi degli altri file, distinguere vuoto, escluso, parziale e illeggibile. Misurare il costo per lettore nel benchmark |
| [Lock pnpm formato 9, visite separate](https://github.com/google/osv-scalibr/blob/49ec7913b240/extractor/filesystem/language/javascript/pnpmlock/pnpmlock.go#L260-L338) | Mercury estrae nodi e archi. Il ponte applica [`reachable`](../../daodan/core/graph_algorithms.py) per workspace dalle radici ordinarie e opzionali e poi da quelle di sviluppo. Conservare varianti peer e opzionalità fino all'aggregazione. Con archi mancanti l'uso rimane incerto |
| [Cargo locale e Git](https://github.com/google/osv-scalibr/blob/49ec7913b240/extractor/filesystem/language/rust/cargolock/cargolock.go#L97-L124), [sostituzioni Go](https://github.com/google/osv-scalibr/blob/49ec7913b240/extractor/filesystem/language/golang/gomod/gomod.go#L154-L186) e [gruppi uv](https://github.com/google/osv-scalibr/blob/49ec7913b240/extractor/filesystem/language/python/uvlock/uvlock.go#L110-L151) | Registrare origine, revisione, gruppo e sostituzione effettiva. Verificare contro Cargo, Go e uv nell'ambiente pertinente prima di attribuire una selezione a un modulo |

**Esempio.** Il negozio scarica `prezzi@2.0.0` da `npm.interno.example`. Daodan conserva l'origine
privata e mostra il limite della verifica. Un pacchetto pubblico omonimo non dimostra che un avviso si applichi.

Mantenere [le regole di origine](../../daodan/core/premap/origins.py). La presenza di
[`npm` nell'URL](https://github.com/google/osv-scalibr/blob/49ec7913b240/extractor/filesystem/language/javascript/packagelockjson/packagelockjson.go#L234-L250)
è insufficiente. Separare repository Git, registri alternativi, archivi, patch e workspace anche a parità di nome
e versione. Solo il catalogo locale decide gli avvisi per le identità supportate, oggi npm, PyPI e crates.io.
Gli altri componenti restano visibili con la causa. Nuovi feed, SBOM, immagini e analisi di binari seguono
la [roadmap di copertura](copertura-dipendenze.md).

### Prima prova sui lockfile

**Esempio.** Nell'app del negozio `catalog:` rimanda a TypeScript `^5.6.2`. Il lock pnpm indica
`5.6.3` per lo sviluppo e collega il modulo condiviso a una cartella. Daodan mostra quella selezione
e il collegamento locale, senza trasformare la cartella in una release pubblica.

| Ordine | Lavoro e prove |
|---|---|
| pnpm | Partire da [`locked_direct`](../../daodan/core/preparation/node.py) come confronto sulle dirette. Provare le librerie ufficiali pnpm per versione del formato. Separare lock dell'ambiente e progetto. Collegare `importers` → `snapshots` → `packages`, mantenendo peer, cicli, link, scope e override. In Kiri valutare [`pnpm list --lockfile-only --json --depth Infinity`](https://pnpm.io/10.x/cli/list#--lockfile-only) dove disponibile, ricorsivo per workspace. Il comando è da provare |
| Yarn e Bun | Dalle origini Yarn del lotto B passare da descrittore a risoluzione e archi, coprendo Classic, Berry, patch e PnP senza caricare `.pnp.cjs`. Per `bun.lock` verificare un parser JSONC e il risultato di Bun nella copia privata. Tenere separati lock originale e rigenerato. Per `bun.lockb` usare solo il gestore compatibile in Kiri o esplicitare la lacuna |
| Altri formati | Dare precedenza ai lock PyPI e Cargo per cui esiste il catalogo. Confrontare poi Go, Gradle e [NuGet per framework](https://github.com/google/osv-scalibr/blob/49ec7913b240/extractor/filesystem/language/dotnet/packageslockjson/packageslockjson.go#L69-L83). Per ogni formato registrare versione, origine, ambiente, prove disponibili e limiti |

**Obiettivo statico sulle [cinque fixture](../../benchmarks/dependency-check/lockfiles/results.json).**
Confermare le 5 coppie npm e recuperare le 7 seguenti dopo verifica indipendente. Zero dei quattro
workspace locali conteggiati come release esterne. Verificare anche catalogo, gruppo e sito di ciascun uso.

| Fixture | Selezioni esterne da recuperare |
|---|---|
| `js-pnpm-workspace` | `clsx@2.1.1`, `ms@2.1.3`, `typescript@5.6.3` |
| `js-yarn-berry` | `clsx@2.1.1`, `ms@2.1.3` |
| `js-bun` | `typescript@5.6.3`, `zod@3.23.8` |

**Prova di scala.** Su Memos distinguere le 54 coppie dirette dalle 314 complessive del lock viste da OSV.
Esaminare le 260 aggiuntive, di cui 127 classificate di solo sviluppo da OSV. Su Hoppscotch verificare
il caso Axios, i lock annidati e le varianti. Sul template FastAPI verificare i due riferimenti locali Bun.
Misurare separatamente voci del lock, collegamenti provati, installazioni e versioni verificabili dal catalogo.
Nessuno di questi conteggi da solo misura le vulnerabilità o il codice eseguito in produzione.
