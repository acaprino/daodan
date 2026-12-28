# Daodan — Come integrare l’IA nella pipeline

**Da dove ripartire · Passo 3, stack del progetto.** Definire quali segnali bastano per riconoscere una tecnologia prima di conoscere i moduli. L’attribuzione a un modulo e il ruolo della tecnologia sono domande successive.

Appunti di lavoro · 28 dicembre 2026 · La sequenza proposta qui sotto resta da verificare sulle dipendenze tra i passi.

## 1. La decisione presa

**L’integrazione dell’IA è decisa. Studiamo quali dati passarle, in quale forma e quando, per ottenere risultati affidabili con il minor costo possibile.**

```text
Risultati consolidati dei passi precedenti
                ↓
Strumenti deterministici del passo corrente
                ↓
Selezione delle prove per la domanda specifica
                ↓
IA → conferma, corregge o amplia il risultato
                ↓
Daodan verifica e consolida
                ↓
Passi successivi, sia deterministici sia IA
```

Dove è prevista una revisione IA, avviene **subito dopo l’analisi deterministica corrispondente e prima di chi usa quel risultato**. I passi puramente meccanici pubblicano direttamente i loro fatti.

**Esempio.** Il negozio dichiara il client Redis. L’import compare nei test dell’API e un servizio Redis compare nella relativa configurazione CI. Daodan conserva la dichiarazione e può indicare l’uso nei test. Quando prepara l’avvio dell’API, lascia aperta la necessità di Redis in produzione.

I fatti originali restano disponibili con la loro fonte. Ogni giudizio cita le prove che lo sostengono. Se mancano o si contraddicono, Daodan trasmette anche il dubbio e la sua causa. Solo il codice determina gli archi verificati, le versioni e il grado di certezza. La persona autorizza le esecuzioni.

## 2. Cosa passa da un passo all’altro

**Proposta di lavoro.** I numeri sono quelli dei nove passi di Daodan. Le righe del passo 4 distinguono decisioni diverse all’interno dello stesso passo.

### Prima di conoscere i moduli

| Passo | Cosa raccolgono gli strumenti | Cosa trasmettere |
|---|---|---|
| 1 · Inventario | File, percorsi, lingue, esclusioni e problemi di lettura | Perimetro dell’analisi e file disponibili ai lettori |
| 2 · Sorgente | Alberi sintattici, simboli, import, riferimenti e siti di chiamata | Identificativi e posizioni nel codice, distinguendo legami certi e riferimenti aperti |
| 3 · Stack globale | Stack Analyzer rileva tecnologie, strumenti e prove nei file inventariati | Per la revisione proposta, raggruppare per tecnologia dichiarazioni, menzioni e import già leggibili. Al passo 4 passano tecnologie documentate, fonti e lacune |

**Limite del passo 3.** Mancano ancora i confini dei moduli, gli indici dei compilatori e le rotte. Una possibile tecnologia segnalata dall’IA va verificata. Solo una dichiarazione riconosciuta dagli strumenti può guidare la selezione dei lettori di build.

### Dopo aver identificato i moduli tecnici

| Analisi del passo 4 | Prove da raccogliere e selezionare | Risultato per chi segue |
|---|---|---|
| Moduli tecnici | Stack globale e modelli ufficiali di build, workspace, unità e dipendenze | Moduli con identità, file di appartenenza, comandi e relazioni dichiarate |
| Stack del modulo · `stack_review` | Per modulo e pacchetto, unire dichiarazione, configurazione, file proprietario e import disponibile | Tecnologie attribuibili al modulo, ruolo documentato e domande ancora aperte |
| Eseguibilità · `runnable` | Per modulo, passare stack consolidato, tipo di artefatto, comandi, dipendenze e avvii dichiarati | Distinzione tra applicazione, libreria, test o esempio e possibili avvii da verificare |
| Interfacce · `daodan.ui` | Per interfaccia candidata, passare modulo, stack, avvii e frammenti di codice pertinenti | Interfaccia candidata, modulo e prove per cercare gli ingressi e guidare l’osservazione |

`runnable` e `daodan.ui` richiedono entrambi moduli e stack. L’ordine in tabella non implica che l’uno debba aspettare il verdetto dell’altro. La domanda su quale modulo avvii ciascun servizio Compose resta distinta.

### Quando diventano disponibili le prove sulle chiamate

| Passo | Prove e richiesta | Risultato per chi segue |
|---|---|---|
| 5 · Chiamate | I compilatori e gli indici SCIP collegano riferimenti e definizioni | Destinazioni risolte, candidati, pacchetti referenziati e copertura dell’indice |
| 6 · Ingressi | I lettori dei framework estraggono rotte, pagine e gestori. Per le forme ambigue, fornire all’IA il costrutto e i simboli pertinenti | Ingressi collegati al codice. I percorsi verificati possono chiarire il ruolo rimasto aperto al passo 4 |
| Servizi · `hosts` | Per sito di chiamata, seguire i valori fino alla configurazione, escludere i segreti e confrontare le rotte disponibili | Destinazione candidata, interna o esterna, con prove e parti irrisolte. L’osservazione successiva può confermare il contatto |
| 7 · Esecuzione | Partire dai comandi e dagli avvii disponibili. Per i casi incompleti passare all’IA dichiarazioni operative ed eventuali errori reali | Proposte da autorizzare. Solo Kiri esegue il codice del progetto e registra chiamate, interfacce e servizi osservati |
| 8 · Grafo | Collegare moduli, chiamate, ingressi e tracce. Per i collegamenti ambigui mostrare i due estremi e la chiave comune | Percorsi verificabili con provenienza, alternative e lacune. Una traccia parziale conserva anche i legami statici non osservati |

**9 · Sicurezza delle dipendenze.** Usa esclusivamente inventario tecnico, versioni raccolte dagli strumenti e catalogo locale. Le interpretazioni IA restano fuori dal confronto.

## 3. Come progettare ogni richiesta

1. **Decisione a valle.** Quale passo userà la risposta e che cosa potrà fare diversamente?
2. **Prove disponibili.** Quali nodi, relazioni, file e risultati consolidati esistono già? Quale prova arriverà solo più avanti?
3. **Selezione.** Da quale elemento partire, quali relazioni seguire e dove fermarsi? Conservare le contraddizioni e togliere i duplicati solo dalla richiesta.
4. **Forma.** Numerare le prove una volta, con fonte e posizione. Raggruppare le domande che condividono le stesse prove. Separare quelle che richiedono dati o verifiche diversi.
5. **Verifica e riuso.** Chiedere il giudizio, gli identificativi delle prove e ciò che resta ignoto. Controllare che le fonti sostengano la risposta. Riutilizzarla solo finché dati, domanda e configurazione rilevante restano validi.

**Esempio.** Al passo 4 è disponibile una dichiarazione di dipendenza. Al 5 l’indice identifica il file che la usa. Al 6 una rotta raggiunge quel file. Ogni passo conserva quanto già accertato e completa solo la relazione diventata verificabile.

## 4. Quali algoritmi valutare e perché

Il grafo conserva tutte le prove raccolte. **Ogni richiesta IA riceve la parte del grafo utile alla propria decisione.** Le ricerche già svolte indicano metodi da confrontare. Le misure pubblicate su altri compiti non stabiliscono quale funzioni meglio per Daodan.

### Costruire il grafo

| Problema | Indicazione per Daodan | Ricerca già raccolta |
|---|---|---|
| Definire i moduli | Usare i modelli di build per i confini tecnici. Usare PageRank per ordinare la lettura | [Modelli di progetto](../../research/stack-project-model-tools.md) · [Recupero dell’architettura, A1–A2](../../research/graph-construction-literature.md) |
| Risolvere una chiamata | Conservare per ogni arco lo strumento che lo ha prodotto, le prove e l’incertezza. Distinguere il risultato statico dalla traccia osservata | [PyCG, Judge, Total Recall? e studi D1–D2](../../research/graph-construction-literature.md) |
| Attraversare un confine tra servizi | Collegare gli estremi su una chiave condivisa e verificabile. Usare Dijkstra per cercare il percorso con meno legami incerti quando la vista li ammette | [Ricostruzione dei flussi](../../research/flow-reconstruction-literature.md) · [Punti di connessione](../../research/flow-connection-points.md) |

### Selezionare e presentare le prove all’IA

| Quando | Metodo da confrontare | Paper e note |
|---|---|---|
| Si conosce il simbolo o il pacchetto | Selezione per identità e modulo. Se serve cercare nel testo indicizzato, BM25 su entità intere | [Recupero del contesto](../../research/context-retrieval-literature.md) |
| Serve il valore usato da una chiamata | Seguire le dipendenze del dato a ritroso (*program slicing*). Partire da un collegamento ed estendere se manca la definizione | [DraCo e GraphCoder, W9–W10](../../research/context-graph-literature.md) |
| Ci sono troppi percorsi | Confrontare la visita in ampiezza (BFS) su tipi di arco scelti con PageRank personalizzato a partire dai nodi della domanda | [RepoAtlas, LIDL e SpIDER, W6–W8](../../research/context-graph-literature.md) |
| Le dipendenze sono cicliche | Raggruppare le componenti fortemente connesse con Tarjan, poi leggere in ordine topologico dalle dipendenze a chi le usa | [DocAgent, W15](../../research/context-graph-literature.md) |
| Il contesto supera il limite | Riservare lo spazio alle prove indispensabili. Scegliere le altre per fatti distinti coperti per token (*Budgeted Maximum Coverage*). Verificare ordine, vincoli e citazioni | [Lost in the Middle, FollowBench e ALCE](../../research/prompt-design-literature.md) · [Costi](../../research/context-cost-literature.md) |

**Come scegliere.** Sugli stessi casi cambiare una variabile alla volta, per esempio selezione delle prove oppure formulazione. Controllare prima completezza, correttezza e decisioni dei passi successivi. A parità di qualità e stabilità, preferire meno token, chiamate e tempo. Registrare separatamente le risposte interrotte.

## 5. Le due guide per le prossime specifiche

Questa guida descrive **come si costruisce la conoscenza**, passo per passo. [Daodan semantico](./daodan-semantico.md) descrive **come interpretare e consultare il grafo** nelle sue quattro lenti tecniche e funzionali.

**Proposta da discutere.** Quando arriva una prova nuova, seguire i collegamenti tra quella prova e le conclusioni che la utilizzano. Riesaminare solo le domande interessate. Se una correzione cambia un dato già consumato, segnalare quali risultati richiedono una nuova verifica. Evitare di ripetere l’intera analisi.

**Oggi in `develop`.** Il [passo 3](../../architecture/steps/03-recognize-stack.md) è deterministico. La revisione IA dello stack globale è una proposta. Il [passo 4](../../architecture/steps/04-find-modules.md) include `runnable`, `compose_services` e `daodan.ui`. Le richieste `stack_review` e `hosts` si avviano separatamente su richiesta.

### Misure già disponibili

| Analisi | Risultato sul campione | Indicazione per la prossima scelta |
|---|---|---|
| [Stack per modulo](../../../benchmarks/step4-value/README.md#janura-bd-results) | Janura, 28 dicembre 2026. Su 8 coppie complete, B assegna 84 ruoli corretti su 144 e D 86. D usa il 79,8% di token in più e contesta 6 assegnazioni corrette | Fissare prove e raggruppamenti prima di confrontare le domande |
| [Eseguibilità e interfacce](../../../benchmarks/step4-value/README.md) | Tipo corretto nell’87–89% dei casi appaiati. Interfacce riconosciute 33–35 su 40 | Conservare i dati dei modelli di build e distinguere gli esempi dalle applicazioni |
| [Destinazioni](../../../benchmarks/service-hosts/README.md) | Con prove selezionate a mano, 20/20 e 7/7 su due campioni distinti | Verificare se il grafo recupera automaticamente le prove necessarie |

I campioni misurano compiti diversi. Restano rinviati insieme **[moduli semantici](../../../benchmarks/semantic-modules/README.md) e [nuove prove di sintesi IA della mappa](../../../benchmarks/map-synthesis/README.md)** fino al consolidamento dei passi 1–8. I 30 commit dei lavori rinviati sono conservati in un archivio locale esterno al repository.

## 6. Prima domanda da risolvere

**Quali prove del passo 3 possono cambiare una decisione del passo 4?**

Partire da una tecnologia e seguire tre dati distinti. Al passo 3 cerchiamo le prove della sua presenza nel progetto. Al passo 4 possiamo attribuirla a un modulo. Ai passi 5 e 6 possiamo collegarne l’uso a un ingresso, se gli indici e le rotte lo consentono.
