# Daodan e sette alternative per capire e revisionare il codice

**Confronto aggiornato al 10 dicembre 2026.** Fra i sette strumenti, **Gortex è il concorrente più diretto di Daodan** per chi vuole passare dalla mappa del codice alla revisione di una modifica. Gortex segue l’impatto tra servizi e aiuta a gestire le pull request (PR). Daodan documenta come si arriva a un rilievo, quali prove lo sostengono e quali parti restano da verificare. Per chi vuole soprattutto trovare codice, ricordare decisioni o spiegare un’app a un collega, il confronto cambia.

## Confronto a colpo d’occhio

| Progetto | Quando sceglierlo | Cosa si ottiene |
| --- | --- | --- |
| [Daodan](#daodan) | Verificare un possibile difetto in un progetto | Mappa con riferimenti alle righe, tracce opzionali di esecuzione e rapporto di revisione con stato dei rilievi |
| [Sourcegraph](#sourcegraph) | Trovare e aggiornare gli usi di una libreria in tutta l’organizzazione | Ricerca tra repository e branch, navigazione tra simboli e PR coordinate |
| [Trail-code](#trail-code) | Evitare che un agente perda le decisioni prese dal team | Mappa delle chiamate e note versionate che l’agente può richiamare e confrontare con il diff |
| [SocratiCode](#socraticode) | Cercare un comportamento senza conoscere il nome della funzione | Ricerca per significato e parole esatte, estesa a progetti collegati, schemi e specifiche |
| [Graphify](#graphify) | Ricostruire il legame tra una scelta progettuale, i documenti e il codice | Grafo interrogabile che riunisce sorgenti, documenti e media |
| [Floorplan](#floorplan) | Spiegare cosa succede dietro una schermata o discutere un’app da costruire | Mappa visuale navigabile, percorsi guidati e progetto preliminare da una specifica |
| [Gortex](#gortex) | Valutare gli effetti di una modifica sui servizi che dipendono da un’API | Contratti tra repository, anteprima della modifica e review con commenti sulle righe |
| [Sourcebot](#sourcebot) | Dare a persone e agenti un unico punto di accesso ai repository aziendali | Ricerca self-hosted, navigazione e risposte condivisibili con citazioni |

## Daodan

Daodan combina due strumenti. **Codebase Map** ricostruisce moduli, punti d’ingresso e chiamate e permette all’agente di risalire al file e alla riga. **senior-review** usa la mappa per assegnare una modifica a revisori specializzati. Un verificatore indipendente esamina i rilievi ammessi dal livello di rigore e dal budget. Il rapporto distingue rilievi verificati, contestati, ancora da verificare e aree rimaste scoperte. [Codebase Map](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/plugins/codebase-map/README.md) · [Metodo di revisione](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/plugins/senior-review/README.md)

| Punto di forza | Limite pratico |
| --- | --- |
| Le descrizioni sono legate a una versione delle sorgenti. L’agente può riconoscere una descrizione superata e tornare al codice. | La revisione richiede una mappatura completa precedente. Questo passaggio pesa anche quando il diff da esaminare è piccolo. |
| Su richiesta, Daodan esegue test o avvia l’app e registra chiamate e interazioni osservate. È utile quando il comportamento dipende dal framework. | La copertura dipende dai percorsi esercitati. Il motore Kiri esegue il codice su Windows con WSL 2 e su Linux con privilegi root. Su macOS e Linux senza root, Daodan segnala una lacuna per le fasi che richiedono l’esecuzione. |

[Repository Daodan](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/README.md) · [Osservazione dinamica](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/docs/architecture/steps/07-run-and-observe.md)

## Sourcegraph

Piattaforma aziendale per cercare, navigare e cambiare codice su più repository e servizi Git. **Deep Search** risponde a domande sul codice e cita le fonti. **Batch Changes** prepara modifiche coordinate, ne mostra l’anteprima e segue le PR fino al merge. Il riferimento qui è la piattaforma dell’organizzazione Sourcegraph indicata nel link originale. [Organizzazione GitHub](https://github.com/sourcegraph) · [Documentazione del prodotto](https://github.com/sourcegraph/docs/blob/d363491eea32e42f4019fa3af43df1a018968ae5/docs/index.mdx)

- **Pro rispetto a Daodan.** Per sostituire un’API deprecata in decine di servizi, il team può trovare gli utilizzi, aprire le PR e seguirne l’avanzamento da un unico punto. [Batch Changes](https://github.com/sourcegraph/docs/blob/d363491eea32e42f4019fa3af43df1a018968ae5/docs/batch-changes/index.mdx)
- **Contro.** Batch Changes richiede il piano Enterprise. Anche la navigazione precisa con SCIP richiede la generazione e il caricamento di indici per i repository interessati. [Requisiti di Batch Changes](https://github.com/sourcegraph/docs/blob/d363491eea32e42f4019fa3af43df1a018968ae5/docs/batch-changes/index.mdx) · [Navigazione precisa](https://github.com/sourcegraph/docs/blob/d363491eea32e42f4019fa3af43df1a018968ae5/docs/code-navigation/precise-code-navigation.mdx)
- **Dove prevale Daodan.** Quando il risultato richiesto è un giudizio su un singolo difetto, Daodan conserva la premessa, la prova nel codice, l’esito della controverifica e le lacune residue. [senior-review](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/plugins/senior-review/README.md)

## Trail-code

Strumento locale per dare continuità al lavoro degli agenti. Aggiorna la mappa delle funzioni e delle chiamate anche durante le modifiche locali. Il team può salvare in Git le decisioni tecniche, le alternative già scartate e i motivi della scelta. [Repository Trail-code](https://github.com/trailhq/trail-code/blob/d8a59c17cf58abdbbaa2ba310c103b2fb38ca802/README.md)

- **Pro rispetto a Daodan.** Se il team ha già deciso di limitare i tentativi di una chiamata, una sessione successiva può recuperarne il motivo. Prima della PR, `trail check` segnala se il diff contraddice la decisione e indica chi l’ha presa. [Memoria delle decisioni](https://github.com/trailhq/trail-code/blob/d8a59c17cf58abdbbaa2ba310c103b2fb38ca802/README.md#part-2-learnings)
- **Contro.** Il controllo dipende dalle decisioni registrate e pertinenti al codice modificato. Durante il lavoro l’agente salva una nuova nota su richiesta. Le note condivise seguono i commit del repository. [Salvataggio delle note](https://github.com/trailhq/trail-code/blob/d8a59c17cf58abdbbaa2ba310c103b2fb38ca802/README.md#your-agent-does-the-saving)
- **Dove prevale Daodan.** Per scoprire un difetto che il team non aveva ancora previsto, può selezionare revisori per classe di rischio e far contestare il rilievo da un agente indipendente. [senior-review](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/plugins/senior-review/README.md)

## SocratiCode

Motore di ricerca per agenti che combina corrispondenze lessicali BM25 e somiglianza semantica in Qdrant. Indicizza il codice per funzione o classe dove il linguaggio lo consente. Espone anche dipendenze, chiamanti, cicli e impatto di una modifica. [Funzioni di SocratiCode](https://github.com/giancarloerra/socraticode/blob/09797716c86346ea2592900d508e170078823046/README.md#features)

- **Pro rispetto a Daodan.** La ricerca ibrida è disponibile nella configurazione standard. Una domanda può attraversare più progetti collegati. Schemi SQL, specifiche API e manifest infrastrutturali possono avere un proprio indice interrogabile. Daodan documenta gli embedding locali come opzione da attivare. [Progetti collegati e artefatti](https://github.com/giancarloerra/socraticode/blob/09797716c86346ea2592900d508e170078823046/README.md) · [Ricerca in Daodan](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/plugins/codebase-map/README.md)
- **Contro.** La configurazione locale standard usa Docker, Qdrant e Ollama. Il grafo statico delle chiamate ha limiti dichiarati su reflection, dispatch dinamico e dependency injection. Il conteggio dei chiamanti può quindi essere incompleto. [Installazione e limiti del grafo](https://github.com/giancarloerra/socraticode/blob/09797716c86346ea2592900d508e170078823046/README.md)
- **Dove prevale Daodan.** Se un framework sceglie a runtime quale metodo invocare, un test che attraversa quel percorso può aggiungere alla mappa la chiamata effettivamente osservata. [Osservazione dinamica](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/docs/architecture/steps/07-run-and-observe.md)

## Graphify

CLI e server MCP che costruiscono un grafo di conoscenza. Permettono di interrogare un concetto, individuare sottosistemi e seguire il percorso tra due elementi. Le decisioni architetturali citate nel codice possono diventare nodi collegati all’implementazione. [Funzioni di Graphify](https://github.com/Graphify-Labs/graphify/blob/10e7522ede1b4ddd1421bdc6c710988dfe9bc35a/README.md#what-it-does)

- **Pro rispetto a Daodan.** Riunisce in un unico grafo codice, documenti, PDF, immagini e trascrizioni audio o video. È adatto a ricostruire il motivo di una scelta quando le informazioni sono distribuite tra il repository e il materiale di progetto. [Formati ed estrazione](https://github.com/Graphify-Labs/graphify/blob/10e7522ede1b4ddd1421bdc6c710988dfe9bc35a/README.md)
- **Contro.** Il codice si può indicizzare interamente in locale. Per estrarre il significato da documenti e media occorre configurare un modello o usare quello dell’assistente. Il grafo multi-repo aggiornato in continuo e la review sull’intero ciclo di sviluppo appartengono all’offerta hosted. [Elaborazione dei dati e servizio hosted](https://github.com/Graphify-Labs/graphify/blob/10e7522ede1b4ddd1421bdc6c710988dfe9bc35a/README.md)
- **Dove prevale Daodan.** Quando un collegamento deve sostenere un rilievo di review, Daodan può affiancargli l’osservazione dell’esecuzione e documentare il risultato della verifica indipendente. [Repository Daodan](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/README.md)

## Floorplan

Genera con Claude Code o Codex una mappa interattiva dell’app. Da una schermata si possono seguire le richieste web verso endpoint, dati e servizi esterni, anche quando frontend e backend vivono in repository separati. [Funzioni di Floorplan](https://github.com/haydenschmitty/floorplan/blob/94f81b463b7617e06d873ac71323ce71644c8399/README.md#features)

- **Pro rispetto a Daodan.** La vista usa descrizioni comprensibili anche a chi non legge codice. Si può condividere la mappa come singolo file HTML o partire dai requisiti per disegnare schermate, componenti ed endpoint prima di scriverli. [Blueprint ed esportazione](https://github.com/haydenschmitty/floorplan/blob/94f81b463b7617e06d873ac71323ce71644c8399/README.md#features)
- **Contro.** Gli script ricavano import e rotte, mentre l’agente interpreta lo scopo dei componenti. La precisione dei collegamenti dipende dai framework riconosciuti. Il controllo di salute copre specifiche configurazioni e problemi comuni. [Come viene costruita la mappa](https://github.com/haydenschmitty/floorplan/blob/94f81b463b7617e06d873ac71323ce71644c8399/docs/how-it-works.md)
- **Dove prevale Daodan.** Per stabilire quale gestore viene attivato da un controllo dell’interfaccia, Daodan può avviare l’app nel container e registrare l’interazione nei percorsi supportati. [Osservazione delle interazioni](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/docs/architecture/steps/07-run-and-observe.md)

## Gortex

Motore per IDE e agenti, distribuito come binario con CLI, interfaccia web e server MCP. Il grafo persistente collega simboli e contratti tra servizi. Include analisi d’impatto, anteprima degli effetti di un edit, ordinamento delle PR per rischio e review con commenti sulle righe. [Repository Gortex](https://github.com/zzet/gortex/blob/47bb90480c4541191a6b58d4b6b583fe3322b3d0/README.md) · [Comandi di review](https://github.com/zzet/gortex/blob/47bb90480c4541191a6b58d4b6b583fe3322b3d0/docs/cli.md)

- **Pro rispetto a Daodan.** Collega chi offre un’API a chi la usa anche tra repository, per esempio per HTTP, gRPC, GraphQL e messaggistica. Prima di cambiare un contratto si possono individuare i consumatori interessati e simulare la modifica. [Contratti tra servizi](https://github.com/zzet/gortex/blob/47bb90480c4541191a6b58d4b6b583fe3322b3d0/README.md#cross-repo-api-contracts)
- **Contro.** Per collegare i contratti occorre riunire i repository nello stesso workspace. Una configurazione che separa produttore e consumatore può far apparire un contratto privo di controparte. [Confini del workspace](https://github.com/zzet/gortex/blob/47bb90480c4541191a6b58d4b6b583fe3322b3d0/docs/multi-repo.md)
- **Dove prevale Daodan.** Entrambi fanno review. Gortex offre un verdetto sul diff e strumenti per la coda delle PR. Daodan permette di ricostruire come uno specialista ha motivato un rilievo, come il contro-revisore lo ha messo alla prova e cosa resta scoperto. [Review di Gortex](https://github.com/zzet/gortex/blob/47bb90480c4541191a6b58d4b6b583fe3322b3d0/docs/cli.md) · [Metodo di Daodan](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/plugins/senior-review/README.md)

## Sourcebot

Piattaforma self-hosted per cercare codice aziendale da un’interfaccia web o da un agente. Indicizza repository e branch di più servizi Git, espone ricerca e navigazione via MCP e consente di condividere le risposte di **Ask Sourcebot** con diagrammi e citazioni dei file. [Repository Sourcebot](https://github.com/sourcebot-dev/sourcebot/blob/44d84fe66672c25a45c48fb8bc5f29fd6ed26808/README.md)

- **Pro rispetto a Daodan.** Un team può cercare gli usi di un’API su GitHub, GitLab, Bitbucket e Azure DevOps senza clonare ogni servizio. La sincronizzazione dei permessi consente di rispettare l’accesso assegnato sui sistemi di origine. [Ricerca e permessi](https://github.com/sourcebot-dev/sourcebot/blob/44d84fe66672c25a45c48fb8bc5f29fd6ed26808/README.md#code-context-for-agents)
- **Contro.** Il team deve gestire l’istanza, configurare le connessioni e indicizzare i repository. La funzione conversazionale richiede inoltre un provider di modelli configurato dall’operatore. [Installazione](https://github.com/sourcebot-dev/sourcebot/blob/44d84fe66672c25a45c48fb8bc5f29fd6ed26808/README.md#get-started) · [Ask Sourcebot](https://github.com/sourcebot-dev/sourcebot/blob/44d84fe66672c25a45c48fb8bc5f29fd6ed26808/README.md#ask-sourcebot)
- **Dove prevale Daodan.** Dopo aver trovato il codice, Daodan può verificare un’ipotesi sul comportamento con test selezionati e produrre un rapporto che separa i difetti dimostrati dai dubbi ancora aperti. [Mappa e review di Daodan](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/README.md)

## Base del confronto

Il confronto riguarda le funzionalità documentate nelle revisioni collegate. Pro e contro descrivono conseguenze pratiche per gli scenari indicati. Prestazioni, precisione e costi non sono stati misurati su un progetto comune.
