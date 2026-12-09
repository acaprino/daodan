# Grafi del repository per scegliere il contesto di un LLM: che cosa è misurato

**Ricerca del 9 dicembre 2026.** Rassegna mirata, non sistematica: 22 lavori in tabella, 12 letti con meno resa, 5 pagine di fornitori. Risponde a una domanda: dato un grafo del codice, quale algoritmo sceglie che cosa dare al modello (quanti salti, su quali archi, con quale budget), e quando il grafo aiuta meno di una ricerca semplice. I lavori già in [`context-retrieval-literature.md`](context-retrieval-literature.md) (RepoGraph, CodexGraph, LocAgent, RepoHyper, Agentless e gli altri) non sono ripetuti: qui compaiono solo come termini di confronto.

[Recupero del contesto](context-retrieval-literature.md) · [Costo del contesto](context-cost-literature.md) · [Costruzione del grafo](graph-construction-literature.md) · [Indice](README.md)

## In breve

1. **Il segnale utile sta a uno o due salti; ogni salto in più si paga in token.** I file di dipendenza di primo livello portano quasi tutto il valore (W11). Due salti sugli import superano di poco uno e spingono fuori il contesto giusto (W10). Il 74% delle funzioni con il difetto è a due salti dal nodo della issue, nessuna oltre quattro (W1). Passare da profondità 4 a 8 moltiplica per 8,2 i token del filtro (W8).
2. **Il tipo di arco conta più della profondità.** Le chiamate a profondità 2 battono il contenimento a profondità 4 (Recall@20 0,56 contro 0,49) e gli import non aggiungono quasi nulla (0,44 contro 0,42 del solo denso), ma le chiamate costano circa 8 volte i token (W8). Chiamanti e catene di chiamate hanno la resa migliore per token (W12).
3. **A parità di budget una propagazione batte un raggio fisso, ma la sua classifica è rumorosa.** Il Personalized PageRank dai semi batte i soli semi e il miglior raggio k con 15 nodi (W6). Nell'unico lavoro che lo fonde con BM25, toglierlo ha alzato la classifica prima del riordino (W7).
4. **Quasi tutta l'accuratezza la porta chi riordina dopo il grafo.** Un validatore LLM porta il Top-3 dei file da 0,356 a 0,767 (W7); senza riordino un sistema scende da 43,0% a 18,3% (W5); i candidati del solo grafo coprono meno di quelli del solo LLM (W1).
5. **Un budget migliora il risultato, non solo il costo.** Togliere il limite di nodi costa 3,3 punti di successo; aggiornare la vista a ogni chiamata è la variante peggiore (W6). Da 50.000 a 8.000 token con più accuratezza (W11).
6. **Grep in mano a un agente è una base forte.** Un agente con il solo grep supera un recuperatore addestrato su LocBench, e lo stesso agente con un indice denso costa 1,9 volte (W21). Un agente con la sola shell ha la migliore precisione sui file fra cinque scaffold, uno a grafo compreso (W20).
7. **I riassunti si scrivono dalle dipendenze in su.** Ordine topologico con le componenti fortemente connesse condensate (Tarjan): l'esistenza di ciò che il riassunto nomina sale dall'86,75% al 94,64% (W15).

## Metodo e qualità dell'evidenza

- Ogni lavoro è stato aperto su una pagina primaria: la scheda arXiv dall'API e il testo HTML per i numeri. Titolo e autori dei 22 della tabella sono stati ricontrollati sull'API di arXiv.
- La sede è scritta solo dove la dichiara il commento di arXiv, l'intestazione del lavoro, Crossref o la pagina degli atti. Altrove è un **preprint senza revisione verificata**: W6, W7, W18 e W21 sono del 2026 e in questa condizione; W21 aveva un giorno.
- I nomi dei modelli sono quelli che i lavori scrivono.
- I risultati su GraphRAG per testo (W16, W17, W22) non sono su codice: valgono come avvertimenti.
- Quasi tutto è Python su SWE-bench e derivati. Fanno eccezione W8 (Java, JavaScript, TypeScript), W18 e W20 (più linguaggi).
- **[deduzione]** segna ciò che è nostro e non della fonte.

## Lavori

### Grafo e ricerca per trovare dove intervenire

| ID | Lavoro | Grafo e algoritmo | Risultato misurato | Limite |
| --- | --- | --- | --- | --- |
| W1 | [Enhancing repository-level software repair via repository-aware knowledge graphs](https://arxiv.org/abs/2503.21710) (KGCompass). Yang, Ren, Jin, Liu, Liu, Le, Tian. 2025, preprint. | Issue, pull request, file, classi, funzioni; contenimento, chiamate, import. Punteggio di una funzione: somiglianza con la issue smorzata dalla lunghezza del cammino minimo (Dijkstra) dal nodo della issue. 15 candidati dal grafo più 5 dal modello. | Copertura con 20 candidati (Tab. 5): solo grafo 68,7% file e 40,4% funzioni; solo LLM 81,0% e 53,1%; insieme 84,3% e 57,7%. Distanza fra issue e funzione con il difetto (Fig. 8): un salto 10,3%, due 74,0%, tre 14,4%, quattro 1,4%. | Solo Python; serve la storia di issue e pull request. |
| W2 | [OrcaLoca: An LLM Agent Framework for Software Issue Localization](https://arxiv.org/abs/2502.00350). Yu, Zhang, Zhao, Huang, Yao, Ding, Zhao. ICML 2025. | Entità con contenimento e riferimenti. Le azioni dell'agente passano da una coda con priorità; restano nel contesto i 12 risultati più vicini, per cammino minimo, ai candidati correnti. | Su un sottoinsieme di 93 casi (Tab. 3): completo 76,34%; senza coda 73,12%; senza potatura per distanza 72,04%. | Grafo ricostruito a ogni commit; costo per caso 1,77 contro 1,05 di Agentless-1.5. |
| W3 | [Issue Localization via LLM-Driven Iterative Code Graph Searching](https://arxiv.org/abs/2503.22424) (CoSIL). Jiang, Ren, Yan, Jiang, Li, Liu. ASE 2025. | Grafo degli import solo attorno ai file nominati; chiamate espanse a richiesta. Diventano visibili solo i vicini dei nodi già accettati; un LLM accetta o scarta ogni nodo. Nessun indice precostruito. | Su SWE-bench Lite (Tab. IV): senza grafo dei moduli il Top-1 dei file va da 0,613 a 0,540; senza ricerca iterativa quello delle funzioni da 0,433 a 0,320. Più iterazioni non migliorano in modo monotono (Tab. V). | Gli agenti di confronto, LocAgent più di tutti, non localizzano nulla in circa il 20% dei casi con modelli aperti. |
| W4 | [Alibaba LingmaAgent](https://arxiv.org/abs/2406.01422). Ma, Yang, Cao, Li, Huang, Li. FSE 2025. | Albero di file, classi e funzioni più chiamate. Ricerca Monte Carlo ad albero sul grafo, con un LLM che dà la ricompensa. | 21,33% contro 18,00% di SWE-agent; senza grafo delle chiamate 19,67% (Tab. 1 e 4). 50 iterazioni danno quasi tutto il guadagno di 600 (Tab. 6). | 3,99 dollari a caso contro 2,51 di SWE-agent. |
| W5 | [Code Graph Model (CGM)](https://arxiv.org/abs/2505.16901). Tao e altri 14. 2025, preprint. | Sette tipi di nodo, cinque di arco. Nodi àncora per stringa e somiglianza, più i vicini a un salto; un LLM riordina; il lettore è un modello addestrato che usa il grafo come maschera di attenzione. | Richiamo dei file a un salto 94% prima del riordino (Tab. 7). Ablazione (Tab. 10): 43,00% completo; senza riordino 18,33%; il grafo appiattito in testo 5,33%. | Chiede di addestrare un modello; l'ultimo confronto cambia anche il lettore. |
| W6 | [RepoAtlas: Guiding Coding Agents via Evolving Multimodal Repository Views](https://arxiv.org/abs/2609.16936). Zhang e altri 7. 2026, preprint. | Contenimento, ereditarietà, chiamate, import, uso dei simboli. Rilevanza diretta per nodo, poi Personalized PageRank con ripartenza su quella distribuzione; si sceglie una regione connessa entro un budget di nodi; la vista si rifà solo quando è vecchia. | Selezione con 15 nodi su LocBench (Tab. 4), FA@3: soli semi 0,222; miglior raggio k 0,256; senza PageRank 0,290; completo 0,336. Senza budget di nodi il successo va da 63,1% a 59,8%; rifare la vista a ogni chiamata dà 51,0% con più token (Tab. 3). | Circa 909.000 token di input per compito. |
| W7 | [LIDL: LLM Integration Defect Localization](https://arxiv.org/abs/2601.05539). Tan e altri 10. 2026, preprint. | Grafo da tree-sitter con prompt e configurazione; ogni arco candidato ha confidenza 1 diviso il numero di bersagli possibili, e gli archi ambigui restano fuori dall'espansione. Cinque classifiche fuse con Reciprocal Rank Fusion pesata (k = 60); una è il Personalized PageRank seminato dalle altre. Poi un validatore LLM. | Top-3 dei file 0,7671 dopo il validatore, 0,3562 prima. Prima del validatore, togliere il PageRank alza il Top-3 a 0,4247 e togliere BM25 a 0,4452. | Pesi della fusione scelti su 30 casi dell'insieme di valutazione; dominio stretto. |
| W8 | [SpIDER: Spatially Informed Dense Embedding Retrieval](https://arxiv.org/abs/2512.16956). Chaudhari, Jacob, Cao, Rashid, Goswami, Bock. EMNLP 2026. | Contenimento, invocazioni, import, ereditarietà da tree-sitter. I primi 5 del recupero denso sono semi; ricerca in ampiezza fino a profondità d sugli archi scelti; un LLM filtra; il budget resta K. | Recall@20 su Python (Tab. 3): solo denso 0,42; contenimento a profondità 4 0,49 (12.900 token); invocazioni a profondità 2 0,56 (109.900 token); import 0,44; contenimento più invocazioni 0,60. | L'ablazione sugli archi ha un solo seme casuale; i risultati di testa usano solo il contenimento. |

### Grafo per completare e generare codice

| ID | Lavoro | Grafo e algoritmo | Risultato misurato | Limite |
| --- | --- | --- | --- | --- |
| W9 | [GraphCoder](https://arxiv.org/abs/2406.07003). Liu, Yu, Zan, Shen, Zhang, Zhao, Jin, Wang. ASE 2024. | Grafo a livello di istruzione: flusso di controllo, dipendenze di dati e di controllo. La chiave di un'istruzione è la sua fetta a h salti. Prima BM25 sulla fetta, poi riordino per distanza fra sottografi. | +6,06 di exact match sul codice; la sola fase grossolana batte la sola fase fine di 2,34 (Sez. 6.3.2). | Il richiamo cala dove il codice si ripete poco. |
| W10 | [Dataflow-Guided Retrieval Augmentation for Repository-Level Code Completion](https://arxiv.org/abs/2405.19782) (DraCo). Cheng, Wu, Hu. ACL 2024. | Moduli, classi, funzioni, variabili con archi da un'analisi del flusso dei dati. Dagli import del file incompleto si arriva alle definizioni che servono. | +3,43% di exact match su RepoCoder; il prompt si prepara in 40–44 ms contro oltre 4.000. Nel confronto sugli import, due salti superano uno «solo di poco» e troncano il contesto rilevante (Sez. 5.1). | Solo Python. |
| W11 | [Hierarchical Context Pruning](https://arxiv.org/abs/2406.18294). Zhang e altri 9. AAAI 2025. | Livelli di dipendenza dei file dagli import, raccolti in ampiezza. Si tengono i file in ordine topologico, senza i corpi delle funzioni dei file dipendenti. | Input da oltre 50.000 a circa 8.000 token con più accuratezza. Le dipendenze arrivano a quattro livelli ma serve quasi solo il primo (Sez. 4.3). | Solo completamento, modelli preaddestrati sul repository. |
| W12 | [RepoScope: Leveraging Call Chain-Aware Multi-View Context](https://arxiv.org/abs/2507.14791). Liu e altri 8. ICSE 2026. | Grafo eterogeneo con chiamate pesate per numero. Quattro viste: chiamanti, catene di chiamate previste, funzioni simili, frammenti simili; budget di token diviso e poi riassegnato per priorità. Nessuna chiamata a un LLM nel recupero. | Su DevEval 41,56 contro 30,48 di DraCo con circa 3.700 token; un agente con 5.600–5.900 token sta sotto il recupero semplice (Tab. 2, Sez. 5.1). Chiamanti e catene hanno «la più alta utilità per token» (Sez. 5.2). | Benchmark Python. |
| W13 | [RepoMaster](https://arxiv.org/abs/2505.21577). Wang e altri 13. 2025, preprint. | Albero del codice, grafo delle chiamate, grafo dei moduli. Importanza di un modulo come somma di sei segnali, uno dei quali è il Personalized PageRank. | Il 95% di token in meno di OpenHands. Togliere l'analisi strutturale dà «lievi cali» e +9,67% di token; la perdita grande è togliere gli strumenti di esplorazione (Tab. 3). | Pesi tutti a 1, non tarati. |

### Grafo come strumento, e ordine dei riassunti

| ID | Lavoro | Grafo e algoritmo | Risultato misurato | Limite |
| --- | --- | --- | --- | --- |
| W14 | [Codebase-Memory: Tree-Sitter-Based Knowledge Graphs for LLM Code Exploration via MCP](https://arxiv.org/abs/2603.27277). Vogel, Meyer-Eschenbach, Kohler, Grünewald, Balzer. 2026, preprint. | Tree-sitter per 66 linguaggi, nomi risolti con sei strategie e una confidenza; un file SQLite; 14 strumenti MCP (cammini di chiamata, impatto, hub, comunità). | Qualità delle risposte 83% contro 92% di un esploratore di file, con 10 volte meno token. Il grafo vince su hub e chiamanti in 19 linguaggi su 31; l'esploratore sul contesto completo e sulla ricerca esaustiva dei siti di chiamata. | Risposte valutate dal primo autore; domande strutturali. |
| W15 | [DocAgent: A Multi-Agent System for Automated Code Documentation Generation](https://arxiv.org/abs/2504.08725). Yang, Simoulin, Qian, Liu, Cao, Teng, Yang. ACL 2025, dimostrazioni. | Chiamate, ereditarietà, accessi, import; i cicli trovati con Tarjan e condensati. Ordine topologico, dipendenze prima: ogni componente si documenta con la documentazione già scritta delle sue dipendenze a un salto. | Ordine topologico contro casuale: utilità 3,88 contro 3,44; esistenza di ciò che è nominato 94,64% contro 86,75% (Tab. 4 e 5). | Python; giudice LLM; tabella e testo discordano su un punteggio. |

### GraphRAG su testo, non su codice

| ID | Lavoro | Che cosa fa | Risultato misurato | Limite |
| --- | --- | --- | --- | --- |
| W16 | [HippoRAG](https://arxiv.org/abs/2405.14831). Gutiérrez, Shu, Gu, Yasunaga, Su. NeurIPS 2024. | Personalized PageRank seminato dalle entità della domanda su un grafo estratto da un LLM. | Richiamo dei passaggi R@5 (Tab. 5): PageRank 72,9; soli semi 56,2; semi più vicini diretti 59,2. | Il grafo lo costruisce un LLM. |
| W17 | [From Local to Global: A Graph RAG Approach](https://arxiv.org/abs/2404.16130). Edge e altri 9. 2025, preprint. | Comunità gerarchiche (Leiden) e un riassunto LLM per comunità. | Per domande globali i riassunti di radice chiedono da 9 a 43 volte meno token del testo sorgente. | Indicizzare un corpus ha preso 281 minuti; non serve per cercare un dettaglio. |
| W22 | [RAG vs. GraphRAG: A Systematic Evaluation and Key Insights](https://arxiv.org/abs/2502.11371). Han e altri 11. KDD 2026. | RAG vettoriale contro GraphRAG a triple e a comunità, stesso generatore. | Il vettoriale vince sulle domande a un salto e di dettaglio, il grafo su quelle a più salti. Solo il 65,8% delle entità di risposta esiste nel grafo costruito. Costruzione: 135 s contro 5.560 s (Tab. 4). | Corpora di testo. |

### Termini di confronto senza grafo

| ID | Lavoro | Che cosa confronta | Risultato misurato | Limite |
| --- | --- | --- | --- | --- |
| W18 | [Embeddings vs. Grep: Rethinking the Dense Advantage in Code Search](https://arxiv.org/abs/2611.20455). Xue, Zhang, Liao, Qin, Mu, Yu. 2026, preprint. È S1 nella [nota sul costo](context-cost-literature.md). | BM25 a file interi, denso, fusione RRF, identificatori generati e poi cercati, un router per richiesta. | nDCG@10 sull'insieme di sviluppo (Tab. 3): BM25 0,507; denso 0,550; RRF dei due 0,609; RRF del denso con gli identificatori generati 0,638. Sull'insieme tenuto da parte la RRF dei due dà 0,551 contro 0,533 del denso. Un router per richiesta guadagna 0,005 sulla fusione fissa. | Impostazione di BM25 scelta sulle richieste di valutazione. |
| W19 | [SweRank: Software Issue Localization with Code Ranking](https://arxiv.org/abs/2505.07849). Reddy e altri 9. ICLR 2026. | Recupero a due stadi addestrato, senza grafo, contro agenti. | Acc@10 delle funzioni su SWE-bench Lite: BM25 36,86; il recuperatore con il riordino 88,69; LocAgent 77,37, a 0,66 dollari contro 0,011–0,015 per caso. La localizzazione perfetta dei file aggiunge 1,4 punti alla riparazione (Tab. 6). | Chiede modelli addestrati e un indice. |
| W20 | [ContextBench: A Benchmark for Context Retrieval in Coding Agents](https://arxiv.org/abs/2602.05892). Li e altri 9. 2026, preprint. | 1.136 compiti, 8 linguaggi, contesto d'oro annotato a mano; cinque scaffold. | Precisione sui file (Tab. 2): sola shell 0,709; SWE-agent 0,537; OpenHands 0,400; Agentless 0,352; Prometheus, a grafo, 0,336. Il successo è però più alto per Prometheus (0,512 contro 0,472). | Condivide autori con Prometheus; gli agenti differiscono in più del recupero. |
| W21 | [Agentic-Grep](https://arxiv.org/abs/2612.13150). Tao, Araki, Lange. 8 dicembre 2026, preprint. | Grep sull'albero di lavoro, con e senza un riordino addestrato sulle tracce degli agenti. | NDCG@10 delle funzioni su LocBench e costo per compito (Tab. 2): SweRank 70,52; agente con grep 72,69 a 0,293 dollari; con indice denso 71,88 a 0,553; con il riordino 74,18 a 0,118. Gli indici densi dei 560 compiti occupano 53 GB. | Un giorno di vita alla data della ricerca. |

### Letti, con meno resa

- **Selezione:** [CodeRAG](https://arxiv.org/abs/2509.16112) (EMNLP 2025): tre vie di recupero (sparsa, densa, flusso dei dati) e un riordino; il guadagno si appiattisce passando da 5 a 10 elementi tenuti. [Repoformer](https://arxiv.org/abs/2403.10059) (ICML 2024): il contesto di altri file migliora circa il 20% dei completamenti, non cambia oltre il 60% e ne peggiora circa il 20%. [SWE-bench](https://arxiv.org/abs/2310.06770) (ICLR 2024): più contesto BM25 abbassa il successo; ridurre i file alle righe modificate lo alza.
- **Agenti a grafo:** [Prometheus](https://arxiv.org/abs/2507.19942) (preprint): grafo senza archi di chiamata né di import, costruito in 1,99 s; l'ablazione è sulla memoria di lavoro, non sul grafo. [RANGER](https://arxiv.org/abs/2509.25257) (preprint): ricerca Monte Carlo sul grafo, +0,019 di NDCG@10 dopo 500 iterazioni.
- **Language server:** [Does a Language Server Save Tokens for Coding Agents?](https://arxiv.org/abs/2608.13568) (2026, preprint, un solo autore): sulla localizzazione per nome lo strumento LSP costa più token, e i modelli liberi di scegliere lo usano nello 0–6% dei casi; sui riferimenti lo usano nel 45–57% e dà precisione, non risparmio. [SemNav](https://arxiv.org/abs/2609.31176) (2026, preprint): relazioni risolte a richiesta da un language server, con BM25 come seme. [TypeScript Repository Indexing](https://arxiv.org/abs/2604.18413) (2026): indice dall'API del compilatore, 1,2 milioni di righe in meno di 12 minuti.
- **Riassunti:** [RAPTOR](https://arxiv.org/abs/2401.18059): cercare in tutti i livelli insieme rende più che scendere dall'alto. [RepoAgent](https://arxiv.org/abs/2402.16667) (EMNLP 2024, dimostrazioni): ordine topologico dal basso, cicli ignorati. [Core-based Hierarchies for Efficient GraphRAG](https://arxiv.org/abs/2603.05207) (KDD 2026, solo abstract): sostiene che su grafi sparsi le comunità di Leiden non sono riproducibili.
- **Sottografo come ottimizzazione:** [G-Retriever](https://arxiv.org/abs/2402.07630): selezione come albero di Steiner con premi; non è su codice e chiede un codificatore addestrato.

## Rapporti dei fornitori

Non rivisti da pari; chi scrive descrive il proprio prodotto.

- **Aider, mappa del repository** ([documentazione](https://aider.chat/docs/repomap.html), [sorgente](https://github.com/Aider-AI/aider/blob/main/aider/repomap.py)). Tag di definizione e riferimento da tree-sitter; PageRank con un vettore di personalizzazione (file in conversazione, identificatori nominati) e moltiplicatori scritti a mano sugli archi; ricerca binaria sul numero di tag per stare nel budget, 1.000 token di default. Nessuna ablazione né benchmark della mappa sulle pagine lette.
- **Cursor, «Improving agent with semantic search»** ([post](https://cursor.com/blog/semsearch), 6 novembre 2025). Grep più una ricerca a embedding propria contro il solo grep: +12,5% di accuratezza in media su un insieme interno non pubblicato.
- **Sourcegraph** ([post](https://sourcegraph.com/blog/lessons-from-building-ai-coding-assistants-context-retrieval-and-evaluation), 20 febbraio 2025; articolo breve a [RecSys 2024](https://arxiv.org/abs/2408.05344)). Tre recuperatori complementari (parole chiave, embedding, grafo delle dipendenze), poi un ordinatore e una scelta entro un budget di token. Nessun numero.
- **Anthropic, «Effective context engineering for AI agents»** ([post](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), 29 settembre 2025). Glob e grep al momento del bisogno invece di un indice precostruito; sotto-agenti che esplorano e restituiscono un riassunto. Nessun numero.
- **Microsoft Research, LazyGraphRAG** ([post](https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/), 25 novembre 2024). Nessun riassunto al momento dell'indice; costo d'indice dichiarato pari allo 0,1% di GraphRAG. Corpora di testo.

## Che cosa significa per Daodan

### Che cosa il prodotto fa già, e la letteratura lo sostiene

- **Il grafo è uno strumento che il modello interroga, con un raggio esplicito** (`hops` sui chiamanti e sui chiamati), non un contesto iniettato: è la forma che regge nei confronti (W3, W14, W20).
- **Un arco incerto è una barriera, non un vicino** (`flows._bfs_trace`): W7 lascia fuori dall'espansione gli archi ambigui per la stessa ragione.
- **BM25 più embedding con Reciprocal Rank Fusion, k = 60** (`retrieval.py`), con il lessicale di default: W18 misura che la fusione fissa batte ciascuno dei due e che un router per richiesta non la supera.
- **Un digest per ciclo di import, dopo tutto ciò che importa** (`code_graph.dependency_digests`): è l'ordine di W15.
- **Le visite hanno un budget** (`context_packet`, `scope_planner`): W6 e W11 misurano che il budget alza il risultato.

### Ipotesi da misurare prima di scrivere codice

Nessuna entra nel prodotto da questa nota: ognuna chiede un benchmark su più progetti, con la regola di decisione scritta prima e più di una replica ([`AGENTS.md`](../../AGENTS.md); sul perché delle repliche vedi la [nota sul costo](context-cost-literature.md)).

1. **[deduzione] Raggio di default per tipo di arco.** Uno o due salti sulle chiamate, con un tetto di nodi; mai gli import come espansione (W8, W10, W11). Si misura sugli strumenti di grafo che hanno `hops`: token restituiti e successo, a raggio 1, 2 e 3.
2. **[deduzione] BM25 su file interi o su unità più piccole.** In W18 il modo di spezzare decide quasi tutto il vantaggio del denso. Va verificato che cosa indicizza oggi `retrieval.py` e misurata l'alternativa.
3. **[deduzione] Identificatori scritti dal modello e poi cercati.** In W18 aggiungono da 0,11 a 0,19 a BM25 al prezzo di una chiamata. La nostra misura di ottobre sulle riscritture va riletta contro questa forma prima di rifarla.
4. **[deduzione] Personalized PageRank dai risultati della ricerca, come ordine dei vicini entro un budget.** `graph_algorithms.pagerank` c'è già. W6 è a favore, W7 contro: serve una misura nostra, e senza un riordino dopo non va fusa nella classifica.
5. **[deduzione] Su quali domande gli strumenti di grafo battono grep e lettura.** Hub, chiamanti, catene sì; contesto completo e ricerca esaustiva no (W14). È l'ipotesi 5 della nota sul costo, con le classi di domanda da usare.

### Che cosa la letteratura sconsiglia di costruire

- **Un vicinato appiattito in testo e iniettato.** È il risultato peggiore di W5 e coincide con le nostre misure di ottobre.
- **Espansione lungo gli import.** Aggiunge 0,02 di richiamo (W8) e tronca il contesto utile (W10).
- **Ricerca Monte Carlo sul grafo.** In W4 costa circa 1,6 volte SWE-agent per 3,3 punti; in RANGER 500 iterazioni danno +0,019 di NDCG@10.
- **Riassunti di comunità (Leiden, Louvain) come contesto.** Nessuna misura su codice; sul testo sono cari da costruire e deboli sui dettagli (W17, W22).
- **Una classifica propagata fusa senza un riordino dopo** (W7).
- **Un indice denso come default di un agente** (W21, e la nota sul costo).

## Non verificato

- Sedi non confermate su una pagina della sede, quindi lasciate come preprint: CGM (W5), GraphRAG (W17), KGCompass (W1), RepoMaster (W13), G-Retriever, RAPTOR.
- Nessun confronto diretto fra PageRank e un recuperatore addestrato su un benchmark di codice. Nessun uso dell'albero di Steiner con premi su grafi di codice. Nessuna valutazione di riassunti di comunità o di alberi alla RAPTOR su codice.
- Program slicing come contesto di un LLM: letta solo la fetta di GraphCoder (W9).
- GraphCodeAgent ([2504.10046](https://arxiv.org/abs/2504.10046)) e la rassegna di Tao e altri ([2510.04905](https://arxiv.org/abs/2510.04905)): solo metadati o abstract. CORTEXA: non trovato.
- «Sourcegraph ha tolto gli embedding dalla ricerca»: lo diceva un riassunto di ricerca; le pagine aperte non lo dicono.
- I pesi della mappa di Aider sono stati letti dal sorgente, non da una misura.
