# Costruire il grafo di un repository: quanto sbaglia, e che cosa regge sopra

**Ricerca del 9 dicembre 2026.** Rassegna mirata, non sistematica: 28 lavori in tabella, 9 letti con meno resa in fondo. Risponde a una domanda: quanto ci si può fidare di un grafo delle chiamate statico, di uno osservato e della loro unione, e quali usi del grafo (moduli, impatto di una modifica, centralità, raccordi fra componenti, aggiornamento a ogni commit) hanno una misura pubblicata.

[Grafi per il contesto](context-graph-literature.md) · [Flussi](flow-reconstruction-literature.md) · [Buchi degli indicizzatori](indexer-upstream-gaps.md) · [Indice](README.md)

## In breve

1. **Nessun grafo statico è insieme completo e preciso, e il divario è misurato.** Java: richiamo mediano 0,884 su 31 programmi (C4); su Batik, con il JDK dentro, la precisione sugli archi è sotto l'1% per CHA e al 21,6% per 0-CFA (C5). Android: in media manca il 61% dei metodi eseguiti (C6). Python: precisione circa 99,2%, richiamo circa 69,9% (C1). JavaScript: richiamo 75,9% prima di ogni aiuto dinamico (D2).
2. **L'implementazione pesa più del nome dell'algoritmo.** La stessa RTA dà da 3.195 a 75.817 metodi raggiungibili secondo il framework (C3). La qualità sugli archi è molto peggiore di quella sui metodi (C5): un numero di qualità deve dire quale delle due misura.
3. **Una traccia è precisa e parziale.** Su moduli Node.js scelti per avere almeno il 75% di copertura, il grafo osservato arriva a circa il 69,5% di richiamo; l'unione con lo statico arriva al 100% con al più il 39,49% di precisione (D1). Dare allo statico i fatti osservati all'avvio rende di più dell'unione: richiamo da 75,9% a 88,1% per 1,5 punti di precisione (D2).
4. **Per scegliere i test dopo una modifica le dipendenze grosse battono il grafo delle chiamate.** La selezione statica a livello di metodo perde test nel 10,6% delle revisioni, quella a livello di classe nello 0,2%, e ne sceglie di più (I2). Per Python un grafo di nomi senza chiamate è sicuro sul 99,6% dei commit (I4).
5. **La centralità sul grafo statico non ha una prova che regga.** Le misure di rete hanno battuto le metriche di complessità su Windows Server 2003 (R1); la replica non trova vantaggio fra un rilascio e il successivo né fra progetti (R2). HITS trova le classi chiave sull'accoppiamento osservato e non su quello statico (R3).
6. **Nei raccordi fra componenti la precisione è alta e il richiamo cede sulle stringhe calcolate.** 86,1% di richiamo sulle chiamate REST, 87,37% di argomenti risolti nel publish/subscribe (L1, L2), sempre con una regola per framework e da uno a cinque sistemi.
7. **Raggruppare le dipendenze non basta a ritrovare i moduli.** I guadagni recenti vengono da segnali aggiunti: testo, cartelle, un LLM che rifinisce (A1, A2), su al più 12 sistemi con un'architettura di riferimento.

## Metodo e qualità dell'evidenza

- Le schede arXiv sono state lette dall'API di arXiv; gli altri lavori da un PDF aperto (sito dell'autore, archivio istituzionale, file aperto dell'editore), con i numeri presi dal testo. Di 22 identificativi arXiv citati, 19 sono stati ricontrollati sull'API (titolo e autori); restano fuori AutoPruner, OriginPruner e The Microservice Dependency Matrix.
- «Abstract», «Sez.», «Tab.» dicono dove sta il numero. Un DOI segnato «da elenco» è stato visto solo in un elenco bibliografico (C3, I3, R1, R2).
- I lavori su grafi delle chiamate sono quasi tutti su Java, JavaScript e Python. Per Go non è stato trovato nessuno studio empirico; per Rust uno, non aperto.
- **Non è stato trovato nessuno studio rivisto da pari che confronti un indice SCIP o LSP con una risoluzione fatta sulla sola sintassi.** È la domanda più vicina a Daodan, ed è senza risposta pubblicata: ci sono solo C10 (senza numeri) e C11 (preprint).
- **[deduzione]** segna ciò che è nostro e non della fonte.

## Lavori

### Grafi delle chiamate statici

| ID | Lavoro | Che cosa misura | Risultato | Limite |
| --- | --- | --- | --- | --- |
| C1 | [PyCG: Practical Call Graph Generation in Python](https://arxiv.org/abs/2103.00587). Salis, Sotiropoulos, Louridas, Spinellis, Mitropoulos. ICSE 2021. | Grafo statico dalle assegnazioni fra identificatori, su micro-benchmark e pacchetti reali. | Precisione circa 99,2%, richiamo circa 69,9%; 0,38 s per mille righe (abstract). | Un lavoro successivo (JARVIS) lo dice insensibile al flusso e incapace di reggere un programma con le sue dipendenze. |
| C2 | [An Empirical Study of Large Language Models for Type and Call Graph Analysis in Python and JavaScript](https://arxiv.org/abs/2410.00603). Venkatesh, Sunil, Sabu, Mir, Reis, Bodden. Empirical Software Engineering 2025. | 24 LLM contro PyCG, Jelly, TAJS su micro-benchmark. | Python, 126 casi: PyCG 84,9% di completezza e 87,3% di correttezza; il miglior LLM 60,3% e 62,6%. JavaScript: Jelly 38,8% di completezza. Gli LLM vincono sull'inferenza dei tipi in Python. | Micro-benchmark, non repository interi. |
| C3 | [Judge: Identifying, Understanding, and Evaluating Sources of Unsoundness in Call Graphs](http://michael-reif.name/publications/RKE+2019_preprint.pdf). Reif, Kübler, Eichberg, Helm, Mezini. ISSTA 2019. | Una suite che prova, costrutto per costrutto, che cosa ogni implementazione sostiene: Soot, WALA, DOOP, OPAL. | La RTA di Soot, WALA e OPAL sullo stesso programma dà da 3.195 a 75.817 metodi raggiungibili, fino a 23 volte (Sez. 1). | Confrontare grafi dello stesso algoritmo fatti da framework diversi è, per gli autori, privo di senso. |
| C4 | [On the Recall of Static Call Graph Construction in Practice](https://ecs.wgtn.ac.nz/foswiki/pub/Main/JensDietrich/recall.pdf). Sui, Dietrich, Tahir, Fourtounis. ICSE 2020. | Richiamo contro un oracolo di esecuzioni, su 31 programmi Java. | Richiamo mediano 0,884; 0,935 con il supporto ai costrutti dinamici, a caro prezzo di tempo. Aggiungere precisione cambia poco il richiamo. I test scritti a mano mostrano più comportamento di quelli generati (abstract). | I buchi vengono da oggetti creati in metodi nativi e da chiamate avviate dalla JVM, non dalla reflection. |
| C5 | [Total Recall? How Good Are Static Call Graphs Really?](https://sse.cs.tu-dortmund.de/storages/sse-cs/r/Publications/Preprints/dyncg-issta-2024.pdf). Helm, Keidel, Kampkötter, Düsing, Roth, Hermann, Mezini. ISSTA 2024. | Precisione e richiamo di 8 implementazioni (CHA, RTA, 0-CFA) contro una base dinamica estesa con fuzzing, su 4 programmi Java. | Batik con il JDK (Tab. 5): CHA, precisione sugli archi 0,7–0,9% con richiamo 81,1–93,1%; 0-CFA, precisione 21,6% con richiamo 58,2% o 30,0% secondo il framework. Sui metodi i numeri sono molto migliori (richiamo CHA 91,6–97,6%). Su Xerces una sola istanziazione per reflection non risolta svuota il grafo di ogni 0-CFA (Sez. 5.4.3). | La base dinamica copre dal 12% all'81% dei metodi; la dimensione del grafo non predice né precisione né richiamo. |
| C6 | [Call Graph Soundness in Android Static Analysis](https://arxiv.org/abs/2407.07804). Samhi, Just, Bissyandé, Ernst, Klein. ISSTA 2024. | Quali metodi eseguiti mancano dai grafi di 13 strumenti, su 1.000 app. | In media manca il 61% dei metodi eseguiti; più precisione va con più buchi; gli approcci per reflection e callback non migliorano in modo significativo (abstract). | Il difficile sono i punti d'ingresso del framework. |
| C7 | [On the Effectiveness of Machine Learning-based Call Graph Pruning](https://arxiv.org/abs/2402.07294). Mir, Keshani, Proksch. MSR 2024. | Potare con un modello gli archi falsi di 0-CFA e 1-CFA, con le tracce dei test come verità. | +25% di precisione per −9% di richiamo; grafi del 69% più piccoli, analisi 3,5 volte più rapida (abstract). | Uno scambio, non una correzione. |
| C8 | [Call Me Maybe: Enhancing JavaScript Call Graph Construction using Graph Neural Networks](https://arxiv.org/abs/2506.18191). Bhuiyan, De Stefano, Pellegrino, Staicu. 2025, preprint. | Una GNN ordina i bersagli possibili delle chiamate rimaste irrisolte, su 50 librerie. | Il bersaglio giusto è primo per oltre il 42% delle chiamate e fra i primi 5 per il 72% (abstract). | Aiuta a ordinare, non risolve. |
| C9 | [Where Does It Go? Refining Indirect-Call Targets with Multi-Layer Type Analysis](https://gts3.org/assets/papers/2019/lu:typedive.pdf). Lu, Hu. CCS 2019. | Puntatori a funzione in C e C++: il bersaglio si sceglie dal tipo a più livelli dell'oggetto che lo tiene. | Toglie dall'86% al 98% di bersagli in più rispetto al confronto dei soli tipi, senza nuovi falsi negativi (abstract). | Lavora sull'IR del compilatore (LLVM), non sul sorgente. |
| C10 | [Stack graphs: Name resolution at scale](https://arxiv.org/abs/2211.01224). Creager, van Antwerpen. EVCS 2023. | Legare i nomi come ricerca di cammini in grafi per file, dalla sola sintassi (tree-sitter), senza build. | Nessun numero di accuratezza nell'abstract. Dichiara indicizzazione incrementale per file e nessun bisogno di eseguire una build non fidata. | Non c'è una misura contro un indice fatto dal compilatore. |
| C11 | [CodeNib: A Multi-View Data System for Serving Repository Context to Coding Agents](https://arxiv.org/abs/2607.25431). Yu e altri 14. 2026, preprint; letto solo l'abstract. | Viste precalcolate di un repository contro la ricostruzione completa e contro un language server vivo. | Le definizioni statiche coincidono con il language server nell'86% delle richieste. La riparazione incrementale «finisce» su ogni modifica ma dà lo stesso risultato della ricostruzione in 13 casi su 24. | Preprint. |

### Statico più dinamico

| ID | Lavoro | Che cosa misura | Risultato | Limite |
| --- | --- | --- | --- | --- |
| D1 | [Is JavaScript Call Graph Extraction Solved Yet?](https://publicatio.bibl.u-szeged.hu/28179/1/Is_JavaScript_Call_Graph_Extraction_Solved_Yet_A_Comparative_Study_of_Static_and_Dynamic_Tools.pdf). Antal, Hegedűs, Herczeg, Lóki, Ferenc. IEEE Access 2023. | Strumenti statici e dinamici su 26 programmi SunSpider e 12 moduli Node.js con almeno il 75% di copertura; 941 archi controllati a mano. | Node.js: gli strumenti dinamici hanno precisione piena e richiamo stimato 69,5%; la migliore precisione statica è 34,20%; l'unione arriva al richiamo pieno con al più il 39,49% di precisione (Sez. I, Tab. 8). | Un solo strumento statico regge progetti di più file; il richiamo è stimato su un campione. |
| D2 | [Reducing Static Analysis Unsoundness with Approximate Interpretation](https://www.cs.au.dk/~amoeller/papers/approx/paper.pdf). Laursen, Xu, Møller. PLDI 2024. | Una pre-analisi esegue in modo approssimato il codice d'avvio delle librerie e passa allo statico (Jelly) ciò che ha visto sugli accessi dinamici alle proprietà; 141 progetti. | Richiamo da 75,9% a 88,1% in media, precisione −1,5 punti; un progetto da 40,1% a 98,0%; da 0,6 a 51 s per programma (abstract, Sez. 1). | I fatti passati sono probabili, non garantiti; il richiamo è misurato contro i test. |
| D3 | [Agentic Root Cause Reasoning and Localization of Unsoundness in Static Call Graph Analysis](https://arxiv.org/abs/2611.29745). Rafieian, Hicks, Wei. 2026, preprint; letto solo l'abstract. | Un agente spiega ogni arco visto solo a runtime e lo conferma con strumentazione e un test. | Su 1.459 archi: 10,3% spiegati direttamente, un altro 84,1% ricondotto a cause già confermate. | Preprint. |

### Recupero dell'architettura

| ID | Lavoro | Che cosa misura | Risultato | Limite |
| --- | --- | --- | --- | --- |
| A1 | [Software Architecture Recovery with Information Fusion](https://arxiv.org/abs/2311.04643). Zhang, Xu, Liu, Chen, Sun, Qiu, Liu. 2023; sede non dichiarata sulla scheda. | Fonde dipendenze, testo del codice e struttura delle cartelle; 9 tecniche precedenti, 9 progetti. | 36,1% più accurato in media della migliore tecnica precedente (abstract). | Guadagno relativo, letto solo nell'abstract. |
| A2 | [Semantic-Enhanced Automatic Refinement of Architecture Recovery Results Using LLMs](https://arxiv.org/abs/2607.23774). Zhang e altri 7. ICSE 2026. | Un LLM e l'analisi delle dipendenze rifiniscono i gruppi di 10 strumenti esistenti. | Miglioramento relativo del 118,57% su MoJoFM (abstract). | La premessa del lavoro è che gli strumenti di partenza sono poco accurati. |

### Impatto di una modifica e scelta dei test

| ID | Lavoro | Che cosa misura | Risultato | Limite |
| --- | --- | --- | --- | --- |
| I1 | [Practical Regression Test Selection with Dynamic File Dependencies](https://users.ece.utexas.edu/~gligoric/papers/GligoricETAL15Ekstazi.pdf) (Ekstazi). Gligoric, Eloussi, Marinov. ISSTA 2015. | Sceglie i test dai file che ogni test ha toccato a runtime; 615 revisioni di 32 progetti Java. | Tempo dei test −32% in media, −54% sulle suite lunghe; più rapido delle tecniche a grana fine benché scelga più test (abstract). | Serve una corsa precedente. |
| I2 | [An Extensive Study of Static Regression Test Selection in Modern Software Evolution](https://www.cs.cornell.edu/~legunsen/pubs/LegunsenETAL16StaticRTSStudy.pdf). Legunsen, Hariri, Shi, Lu, Zhang, Marinov. FSE 2016. | Selezione statica per classe, statica per metodo (grafo delle chiamate) e dinamica; 985 revisioni di 22 progetti. | Test scelti: dinamica 20,6%, classe 29,4%, metodo 43,8%. Revisioni in cui manca un test che la dinamica sceglie: classe 0,2%, metodo 10,6% (Sez. 4, Tab. 3). Il grafo RTA con le librerie dentro è costato l'81.304,2% del tempo di tutti i test in un caso, il 370,8% senza (Sez. 2.4). | Le perdite vengono dalla reflection e dalle librerie escluse. |
| I3 | [Understanding and Improving Regression Test Selection in Continuous Integration](https://par.nsf.gov/servlets/purl/10175678). Shi, Zhao, Marinov. ISSRE 2019. | Selezione per modulo dichiarato dalla build contro selezione per classe; 22 progetti Maven, 935 build. | Tempo della build rispetto a eseguire tutto: modulo 79,7%, classe 76,0% (Sez. I). | In CI i costi fissi mangiano il guadagno della grana fine. |
| I4 | [Names Are All You Need: Effective and Safe Regression Test Selection for Python](https://arxiv.org/abs/2605.25356). Wang, Pradel, Liu. ISSTA 2026. | Raggiungibilità su un grafo bipartito di elementi e nomi (definizioni, riferimenti), senza grafo delle chiamate. | Salta il 69,90% dei file di test; sceglie tutti i test toccati nel 99,6% dei commit, contro il 76,6% della selezione per file (abstract). | Gli autori: in Python il grafo delle chiamate preciso è difficile e fa perdere test. |
| I5 | [Hybrid Source Code Change Impact Analysis](https://arxiv.org/abs/2611.10958). Stengg, Macho, Pinzger. 2026, preprint. | L'insieme d'impatto statico rifinito da un LLM; 1.931 entità etichettate a mano, 22 progetti Java. | F1 al più 33,3% con tre agenti; tempo mediano da 0,570 a 11,214 s, token da 1.235 a 6.462 (abstract). | Predire l'insieme d'impatto resta scarso in assoluto. |

### Centralità

| ID | Lavoro | Che cosa misura | Risultato | Limite |
| --- | --- | --- | --- | --- |
| R1 | [Predicting Defects using Network Analysis on Dependency Graphs](https://thomas-zimmermann.com/publications/files/zimmermann-icse-2008.pdf). Zimmermann, Nagappan. ICSE 2008. | Misure di rete sul grafo delle dipendenze dei binari di Windows Server 2003 come predittori di difetti. | Richiamo 10 punti sopra le metriche di complessità; trovano il 60% dei binari che gli sviluppatori dicono critici, il doppio (abstract). | Un sistema proprietario, a grana di binario. |
| R2 | [Network versus Code Metrics to Predict Defects: A Replication Study](https://www.st.cs.uni-saarland.de/publications/files/premraj-esem-2011.pdf). Premraj, Herzig. ESEM 2011. | Replica di R1 su tre progetti Java, anche fra rilasci e fra progetti. | Concorda con R1 nel campionamento casuale; fra un rilascio e il successivo e fra progetti le misure di rete non danno vantaggio sulle metriche del codice (abstract). | Punteggi esatti non estratti. |
| R3 | [Automatic Identification of Key Classes in a Software System Using Webmining Techniques](https://azaidman.github.io/publications/azaidmanJSME2008b.pdf). Zaidman, Demeyer. Journal of Software Maintenance and Evolution 2008. | HITS sull'accoppiamento fra classi, osservato e statico, contro le classi che i manutentori documentano come importanti. | Osservato: richiamo almeno 90%, precisione poco sotto il 50%. Statico: richiamo al più 50%, precisione 8% o meno (Sez. 5.3, Tab. IX). | Due sistemi; insiemi di riferimento piccoli. |

### Raccordi fra componenti

| ID | Lavoro | Che cosa misura | Risultato | Limite |
| --- | --- | --- | --- | --- |
| L1 | [Advancing Static Code Analysis With Language-Agnostic Component Identification](https://ieeexplore.ieee.org/ielx7/6287639/9668973/09737496.pdf). Schiewe, Curtis, Bushong, Cerny. IEEE Access 2022. | Un lettore per framework estrae endpoint e chiamate HTTP e li abbina; TrainTicket e DeathStarBench. | TrainTicket: 130 chiamate fra servizi su 151, precisione 100%, richiamo 86,1%. DeathStarBench: 14 endpoint su 29 (Tab. 3 e 5). | Sfuggono gli URL costruiti dentro una condizione e gli endpoint definiti in file di un altro linguaggio. |
| L2 | [ROSDiscover: Statically Detecting Run-Time Architecture Misconfigurations in Robotics Systems](https://par.nsf.gov/servlets/purl/10398745). Timperley, Dürschmid, Schmerl, Garlan, Le Goues. ICSA 2022. | Risolve in modo simbolico gli argomenti stringa delle chiamate publish/subscribe; 5 sistemi ROS in C++. | Argomenti risolti per l'87,37% delle chiamate; il 15,19% dei nodi chiede un modello scritto a mano (Tab. III). Contro l'architettura osservata: 6,82% in più, 9,09% in meno (Tab. IV–V). | Sfuggono i plugin caricati a runtime e i nomi calcolati in un ciclo. |

### Aggiornare il grafo a ogni commit

| ID | Lavoro | Che cosa misura | Risultato | Limite |
| --- | --- | --- | --- | --- |
| S1 | [Incrementalizing Production CodeQL Analyses](https://arxiv.org/abs/2308.09660). Szabó. ESEC/FSE 2023. | Un'analisi Datalog di produzione aggiornata a ogni commit, su progetti Ruby. | Incrementale pieno: circa 15 s a commit, ma oltre un'ora di avvio e fino a circa 70 GB di memoria. Senza identificativi stabili dei nodi un commit riscrive più fatti di quanti la base ne contenga: 4 milioni contro 2,76 (Sez. 4). | Prototipo. |
| S2 | [Incremental Call Graph Construction in Industrial Practice](https://seg.nju.edu.cn/uploadPublication/copyright/123-314605847.pdf). Zhao, Wang, Xu, Tang, Li, Di. ICSE-SEIP 2023. | Rattoppo di un grafo CHA: toglie nodi e archi non più validi, rianalizza il codice cambiato e quello toccato dalla gerarchia; 735 aggiornamenti. | 20,0 volte più rapido della costruzione completa; il 72,45% degli aggiornamenti industriali cambia meno di 1.000 righe (abstract, Sez. I). | Solo CHA; una chiamata virtuale non toccata cambia bersagli quando nasce un sottotipo. |

### Letti, con meno resa

- **Python e JavaScript:** [JARVIS](https://arxiv.org/abs/2305.05949) (più preciso e più rapido di PyCG su 135 micro-programmi e 6 applicazioni, abstract). [Chakraborty e altri](https://arxiv.org/abs/2205.06780): gli accessi dinamici alle proprietà sono la prima causa degli archi mancanti in JavaScript, il 70% (Sez. 1).
- **Potatura:** [AutoPruner](https://arxiv.org/abs/2209.03230) (ESEC/FSE 2022) e [OriginPruner](https://arxiv.org/abs/2412.09110): stesso scambio di C7.
- **Moduli:** [ASNER](https://arxiv.org/abs/2610.36894) (2026, preprint): rilevamento di comunità su dipendenze arricchite da un LLM, +19,5% di ARI sul riferimento, 12 progetti. [Sas e Capiluppi](https://arxiv.org/abs/2102.04710) (SANER 2021): Leiden contro Infomap su 412 sistemi Java, senza un'architettura di riferimento.
- **Test:** [Predictive Test Selection](https://arxiv.org/abs/1810.05286) (ICSE-SEIP 2019): un selettore addestrato sopra le dipendenze della build dimezza il costo dei test e segnala oltre il 95% dei fallimenti (abstract).
- **Centralità nei microservizi:** [Bakhtin e altri](https://arxiv.org/abs/2501.13520) (2025, preprint): su 902 correlazioni fra centralità e metriche di qualità, 282 sono da deboli a moderate.
- **Microservizi:** [The Microservice Dependency Matrix](https://arxiv.org/abs/2309.02804) (ESOCC 2023): matrici endpoint–chiamata da analisi statica, casi di studio senza precisione né richiamo.

## Che cosa significa per Daodan

### Che cosa il prodotto fa già, e la letteratura lo sostiene

- **Ogni arco porta chi lo ha risolto e quanto è certo** (`resolver`; `confirmed`, `uncertain`, osservato). È la condizione perché un grafo unito si possa leggere (C3, C5).
- **Un arco osservato si aggiunge, non cancella uno statico** ([passo 7](../architecture/steps/07-run-and-observe.md): il codice non eseguito tiene il suo stato statico). L'assenza da una traccia non dice nulla: anche una base estesa con fuzzing copre dal 12% all'81% dei metodi (C5, D1).
- **I buchi sono dichiarati con la causa**, non riempiti. Gli archi che lo statico perde sono poche classi note per linguaggio (C4, C6), e quelli visti solo a runtime ricadono sotto poche cause (D3).
- **L'unità è il modulo che la build dichiara** (`find_modules`), non un gruppo ricavato dalle dipendenze (I3, A1, A2).
- **Il PageRank sugli import è un ordine di lettura, «mai una prova»** ([architettura](../architecture/README.md)): è il più che la letteratura consente di dirne (R2, R3).
- **La risoluzione dei nomi è dell'indicizzatore ufficiale**, e gli identificativi stabili di SCIP sono ciò che rende possibile un aggiornamento per commit (S1, C11).

### Ipotesi da misurare prima di scrivere codice

Nessuna entra nel prodotto da questa nota: ognuna chiede un benchmark su più progetti con la regola di decisione scritta prima ([`AGENTS.md`](../../AGENTS.md)).

1. **[deduzione] Quanto vale la risoluzione di SCIP rispetto alla sola sintassi, per linguaggio.** Nessuno l'ha pubblicato. Daodan ha i due lettori sugli stessi progetti: la misura è un confronto degli archi, con `run_and_observe` come terza voce.
2. **[deduzione] Passare i fatti osservati alla risoluzione, invece di unirli al grafo.** È lo schema di D2 (codice d'avvio eseguito, ciò che risolve torna allo statico). Si misura sugli archi `uncertain` che una corsa conferma.
3. **[deduzione] L'impatto di una modifica a due grane.** File, classe o modulo per decidere che cosa è toccato; le chiamate inverse per spiegare perché (I1, I2, I4). Il prodotto ha già le due visite (`bfs_importers` sugli import, `build_stale_callers` sulle chiamate inverse): va misurato, sui linguaggi dinamici, quanto la seconda perde rispetto alla prima.
4. **[deduzione] Un raccordo dice se la sua chiave era un letterale o un valore calcolato.** I letterali sono quasi sempre giusti; i calcolati sono il buco dove serve l'osservazione o il modello (L1, L2).
5. **[deduzione] Un aggiornamento incrementale si controlla contro una ricostruzione completa**, a campione: «ha finito» non vuol dire «è uguale» (C11, S1).

### Che cosa la letteratura sconsiglia di costruire

- **Un grafo delle chiamate chiesto a un LLM.** Perde contro uno strumento statico su completezza e correttezza (C2).
- **Una classifica di «importanza» o di rischio dal grafo statico.** Non regge fuori dal progetto su cui è nata (R2), e sull'accoppiamento statico trova male le classi chiave (R3).
- **Moduli ricavati da un rilevamento di comunità presentati come architettura.** Leiden e Louvain non hanno, in questa ricerca, una misura contro un'architettura di riferimento: sono una vista.
- **Una raggiungibilità che attraversa le librerie.** È dove la precisione sugli archi crolla e il costo esplode (C5, I2).
- **Un potatore addestrato sugli archi.** Scambia richiamo con precisione (C7) e chiede dati che un progetto solo non ha.

## Non verificato

- Garcia, Ivkovic, Medvidovic, «A comparative analysis of software architecture recovery techniques» (ASE 2013): nessuna copia leggibile; nessun risultato riportato. Non aperti gli articoli originali di Bunch, ACDC, ARC, LIMBO, WCA.
- Utture e altri, «Striking a Balance: Pruning False-Positives from Static Call Graphs» (ICSE 2022); Feldthaus e altri (ACG, ICSE 2013); l'articolo originale di Jelly: visti solo come citazioni.
- Li e altri, analisi dei puntatori per Rust (CC 2024): solo i metadati.
- Inoue e altri, «Ranking significance of software components based on use relations» (TSE 2005); CodeRank: pagine non leggibili. Nessuno studio verificato misura il PageRank su un grafo delle chiamate statico contro un riferimento umano o di difetti.
- STARTS, FaultTracer, HyRTS: non aperti.
- Respector (ICSE 2024, «100% di precisione e 98,6% di richiamo» sugli endpoint): visto solo in un riassunto di ricerca.
- Raccordi GraphQL, gRPC, frontend–backend, infrastruttura–codice con precisione e richiamo misurati: nulla trovato.
- Doop, Soufflé, Glean: nessun lavoro aperto con misure di aggiornamento.
- La sede di A1 e i DOI «da elenco» di C3, I3, R1, R2.
