# Il costo del contesto di un agente di codice: che cosa lo riduce e che cosa no

**Ricerca del 9 dicembre 2026.** Rassegna mirata, non sistematica: 25 lavori letti nel testo, 12 letti solo nell'abstract, 9 pagine di fornitori. Risponde a una domanda: dato che un agente forte con ricerca lessicale e lettura dei file ha risolto quanto la ricerca ibrida e quanto un packet statico ([prova del 27 ottobre](context-retrieval-experiments.md#2026-10-27-end-to-end-gate-on-modal)), che cosa conviene costruire, smettere di costruire e misurare per spendere meno.

[Recupero del contesto](context-retrieval-literature.md) · [Grafi per il contesto](context-graph-literature.md) · [Prompt](prompt-design-literature.md) · [Indice](README.md)

## In breve

1. **Con un modello forte il motore di ricerca conta poco; conta il modello.** Shell con grep, indice lessicale, indice denso e router stanno entro 0,04 di exact-match; cambiare modello sposta da 0,03 a 0,30 (S1). Coincide con la nostra misura.
2. **Il contesto iniettato in un colpo solo fa danno se è impreciso.** Sotto una precisione di circa 0,4 sui file peggiora l'agente; sopra 0,65 fa risparmiare il 19% dei token (S4). Un ciclo con strumenti batte il recupero in un passo di 20–35 punti (S2).
3. **I file di contesto non alzano il successo e alzano il costo.** Quelli generati da un modello: successo invariato, costo +20–23%. Quelli scritti a mano: +2,4% non significativo, costo fino a +19% (C1).
4. **Togliere i vecchi risultati degli strumenti vale quanto riassumerli, e costa meno.** Il riassunto fatto da un modello perde ciò che esiste solo nella conversazione: tiene al più il 16% dei dettagli ricorrenti, contro il 79% di un'estrazione meccanica (M1, M4).
5. **Meno token non vuol dire meno spesa.** Con la cache del prefisso il costo lo fanno i turni (84% della varianza) e l'input nuovo, non la dimensione delle osservazioni vecchie (4%) (E1). Un compressore ha tolto il 38% dei token degli strumenti e la fattura è salita del 6,8% (P3).
6. **La compressione generica rompe il codice.** LLMLingua-2, RAG a frammenti e riassunti tolgono da 6 a 12 punti di successo; regge solo una potatura addestrata sul compito, e non in ogni pipeline (P1, P2).

## Metodo e qualità dell'evidenza

- Ogni lavoro accademico è entrato solo dopo l'apertura della sua scheda arXiv; titolo e autori dei 25 della tabella principale sono stati ricontrollati sull'API di arXiv. I numeri vengono dal testo letto, con la sezione o la tabella dove è stato possibile.
- La sede è scritta solo dove la dichiara una pagina aperta. Dove manca, il lavoro è un **preprint senza revisione verificata**: è il caso di quasi tutto il 2026.
- Quasi tutti i confronti hanno uno scaffold, uno o due modelli, un benchmark Python e una sola replica. Vanno letti come indizi concordi, non come stime.
- **[deduzione]** segna ciò che è nostro e non della fonte.
- Le pagine dei fornitori stanno in una sezione a parte: non sono riviste da pari e chi scrive vende ciò che descrive.

## Lavori

### Cercare o indicizzare

| ID | Lavoro | Che cosa confronta | Risultato misurato | Limite |
| --- | --- | --- | --- | --- |
| S1 | [Embeddings vs. Grep: Rethinking the Dense Advantage in Code Search](https://arxiv.org/abs/2611.20455). Xue, Zhang, Liao, Qin, Mu, Yu. 2026, preprint. | Recupero denso contro BM25 su 91 repository e 6 linguaggi; SWE-agent con quattro strumenti di ricerca. | Il vantaggio denso (0,1–0,2 nDCG@10) c'è solo contro un BM25 spezzato come il denso; contro BM25 a file interi resta poco. Identificatori scritti dal modello e poi cercati con grep pareggiano il denso in ogni insieme Python. Con il modello fisso l'agente sta entro circa 0,04 di exact-match con qualunque strumento; fra modelli va da 0,03 a 0,30. | Solo localizzazione dei file, nessun test eseguito; 30 richieste nel confronto fra modelli. |
| S2 | [SWE-Explore: Benchmarking How Coding Agents Explore Repositories](https://arxiv.org/abs/2606.07297). Zhang, Wang, Liang e altri. 2026, preprint. | Recuperatori, agenti generici e localizzatori dedicati; 848 issue, 10 linguaggi; chi corregge vede solo ciò che l'esploratore restituisce. | Risolti: oracolo 59,7%, CoSIL 59,3%, Codex 50,3%, Mini-SWE-Agent 50,0%, Claude Code 48,0%, LocAgent 44,7%, TF-IDF 26,0%, RAG con embedding statici 23,3%, BM25 12,7%. Gli agenti generici hanno profili quasi uguali. | Solo issue risolte da almeno un agente; il recuperatore denso è un modello leggero. |
| S3 | [ContextBench: A Benchmark for Context Retrieval in Coding Agents](https://arxiv.org/abs/2602.05892). Li, Zhu, Zhang e altri. 2026, preprint. | Cinque scaffold con GPT-5 su 1.136 compiti annotati a mano, 8 linguaggi. | Pass@1 da 0,452 a 0,512; l'agente con sola shell è a 0,472. «Uno scaffold più elaborato non porta per forza a un recupero migliore.» Molto del contesto esplorato non viene usato. | Altre metriche della tabella non ricopiate. |
| S4 | [CodeGrep: An RL-Trained Retrieval Agent for LLM Coding Agents](https://arxiv.org/abs/2608.05886). Chen, Yang, Cao, Lin. 2026, preprint. | File candidati iniettati in un agente OpenHands fisso, da BM25, embedding o un sotto-agente che usa grep. | Precisione sui file 0,375 (BM25): l'agente peggiora. 0,445 (embedding): neutro. 0,677 (sotto-agente): 19% di token e 15% di giri in meno sui risolti, successo da 25,8% a 27,0%. | Modello a valle debole; il guadagno è sul costo, non sul successo. |
| S5 | [Deep Agentic Search for Repository-Level Code Question Answering](https://arxiv.org/abs/2608.01507). Rafiei Oskooei e altri. 2026, preprint. | Un agente con indice vettoriale contro un pianificatore che delega la ricerca con grep a un sotto-agente isolato; 720 domande per condizione. | 65,2% contro 46,2%; il delegato usa più token con ogni modello; il 41,8% dei suoi errori nasce nel passaggio fra pianificatore e sotto-agente, quasi sempre in silenzio. | Due pacchetti confrontati, non un fattore: manca un agente singolo con grep. Solo domande su Python. |
| S6 | [Codebase-Memory: Tree-Sitter-Based Knowledge Graphs for LLM Code Exploration via MCP](https://arxiv.org/abs/2603.27277). Vogel e altri. 2026, preprint. | Un grafo tree-sitter già costruito, offerto via MCP, contro lettura e grep; 31 linguaggi. | Circa 1.000 token e 2,3 chiamate per domanda contro circa 10.000 e 4,8; qualità 0,83 contro 0,92. Il grafo vince su hub e chiamanti (19 linguaggi su 31), perde dove servono le righe del sorgente e sul C pieno di macro (0,58 contro 1,00). | Un modello, un repository per linguaggio, risposte valutate dal primo autore. |
| S7 | [What Context Does a Coding Agent Actually Need to Act?](https://arxiv.org/abs/2607.09691). Sam-Bodden. 2026, preprint, un solo autore. | Con la localizzazione data da un oracolo: file interi, sorgente compresso, scheletri con firme, niente. | I riassunti in linguaggio naturale rispondono a 4 domande di comportamento su 45, il sorgente a 27. Sostituire il resto di un file con scheletri e firme non risolve più issue che cancellarlo (N=70, p=0,75). A temperatura 0 due corse identiche cambiano il 9% degli esiti. | Un colpo solo, non un ciclo d'agente; N piccolo. |

### File di contesto

| ID | Lavoro | Che cosa confronta | Risultato misurato | Limite |
| --- | --- | --- | --- | --- |
| C1 | [Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?](https://arxiv.org/abs/2602.11988). Gloaguen, Mündler-Sasahara, Müller, Raychev, Vechev. 2026; poster a un workshop di ICLR 2026. | Nessun file, file generato da un modello, file scritto dagli sviluppatori; quattro agenti; SWE-bench Lite e 138 compiti di 12 repository che hanno un file committato. | File generati: successo −0,5% e −2% (non significativo), costo +20% e +23% (p<0,001), da 2,5 a 3,9 passi in più. File degli sviluppatori: +2,4% (p=0,21), costo fino a +19%. Il file non accorcia la strada verso il primo file rilevante. Tolta ogni altra documentazione, il file generato aiuta di +2,7%. | Solo Python; misura solo la risoluzione, non convenzioni o sicurezza. |
| C2 | [On the Impact of AGENTS.md Files on the Efficiency of AI Coding Agents](https://arxiv.org/abs/2601.20404). Lulla e altri. 2026, preprint. | 124 pull request piccole, con e senza il file; Codex. | Tempo mediano −28,6%, token d'uscita mediani −16,6%. | **Non misura se il cambiamento è corretto.** Un agente, un modello. |
| C3 | [Do Context Files Help Coding Agents? A Two-Agent Ablation Study on Real Repositories](https://arxiv.org/abs/2607.27250). Khatri. Workshop REALM 2026. | Nessun contesto, file sempre presente, file letti a richiesta; 17 compiti, 288 corse. | Nessun effetto sulla correttezza, entro 10–15 punti; chiamate e token invariati. Gli errori sono di implementazione, non di conoscenza del repository. | N piccolo: l'effetto minimo rilevabile supera i 30 punti. |

### Gestire la cronologia di una corsa lunga

| ID | Lavoro | Che cosa confronta | Risultato misurato | Limite |
| --- | --- | --- | --- | --- |
| M1 | [The Complexity Trap: Simple Observation Masking Is as Efficient as LLM Summarization for Agent Context Management](https://arxiv.org/abs/2508.21433). Lindenbauer e altri (JetBrains). Workshop DL4C a NeurIPS 2025. | Nascondere i vecchi risultati degli strumenti contro riassumerli con un modello; SWE-agent, cinque configurazioni. | Tutti e due dimezzano il costo senza perdita significativa. Nascondere costa meno in 4 casi su 5. Il riassunto allunga le corse (52 turni contro 44) e costa fino al 7,2% della corsa. | La finestra va ritarata per ogni scaffold: quella di SWE-agent ha peggiorato OpenHands. |
| M2 | [Reducing Cost of LLM Agents with Trajectory Reduction](https://arxiv.org/abs/2509.23586) (AgentDiet). Xiao, Gao, Peng, Xiong. FSE 2026. | Un modello piccolo toglie dalla cronologia ciò che è inutile, ripetuto o scaduto. | Input −39,9% fino a −59,7%; costo totale −21,1% fino a −35,9%; successo fra −1,0% e +2,0%. Un agente a cui si dà uno strumento per cancellare non lo usa da solo. | Un solo agente; prompt tarati su 100 istanze dello stesso benchmark. |
| M3 | [Beyond Token Savings: A Systematic Study of Context Compression in LLM Agents](https://arxiv.org/abs/2609.32961). Satish e altri. 2026, preprint. | Troncamento, pulizia dei risultati, riassunto intero o parziale; circa 35.000 corse, tre repliche. | La pulizia dei risultati tiene il successo del contesto pieno a 0,57 dei token e 0,71 del costo fatturato. Su Terminal-Bench 11 politiche su 12 perdono 5–13 punti. Compattare più tardi aiuta: soglia da 10.000 a 20.000 token, successo da 50,7% a 62,7%. | Modelli aperti e soglie piccole; prezzo della cache ipotizzato. |
| M4 | [Compact-Bench: Measuring What Context Compaction Costs Long-Horizon Coding Agents](https://arxiv.org/abs/2610.31710). Sun e altri. 2026, preprint. | Che cosa si perde quando un riassunto sostituisce la cronologia; 14 modelli riassuntori, 5 prompt di compattazione di prodotti reali. | Dal 5% al 64% delle riparazioni altrimenti riuscite si guasta, secondo il riassuntore. I riassunti tengono al più il 16,0% dei dettagli ricorrenti (percorsi, identificatori); un'estrazione meccanica il 79,1%. | 22 casi validati; continuazione di 8 passi. |
| M5 | [Benchmarks Are Surprisingly Compaction-Friendly](https://arxiv.org/abs/2610.31778). Salle e altri. 2026, preprint; numeri dall'abstract. | Cinque strategie di compattazione, tre modelli di frontiera. | Il primo riassunto perde circa un terzo delle regole del compito; nelle sessioni reali le istruzioni su «come lavorare e che cosa non fare» cadono circa sei volte più spesso delle specifiche. | I benchmark nascondono il danno perché il progresso resta su disco. |
| M6 | [Turning Interaction History into Execution State](https://arxiv.org/abs/2608.00808) (Ledger). Wang e altri. 2026, preprint. | Un registro deterministico di ciò che è stato letto, cambiato e provato, senza chiamate in più a un modello. | Pass@1 da 56,2% a 64,2% e da 75,8% a 81,0%, con costo −28,9% e −31,8%. Il guadagno di successo viene dal restituire un risultato ancora valido invece di rieseguire. | Due modelli, un benchmark. |

### Comprimere

| ID | Lavoro | Che cosa confronta | Risultato misurato | Limite |
| --- | --- | --- | --- | --- |
| P1 | [SWE-Pruner: Self-Adaptive Context Pruning for Coding Agents](https://arxiv.org/abs/2601.16746). Wang e altri. 2026, preprint. | Potatura a righe guidata dall'obiettivo, con un modello da 0,6 miliardi di parametri. | Le letture sono il 76,1% dei token dell'agente. Successo da 70,6% a 72,0% con il 23,1% di token in meno. Su 50 istanze: base 62%, LLMLingua-2 54%, RAG 50%, riassunto 56%, LongCodeZip 54%, SWE-Pruner 64%. | Solo Python; P2 lo trova instabile in un'altra pipeline. |
| P2 | [Compressing Code Context for LLM-based Issue Resolution](https://arxiv.org/abs/2603.28119) (SWEzze). Jia, Barr, Mechtaev. 2026, preprint. | Un compressore addestrato a tenere solo ciò che serve alla correzione, in Agentless. | Compressione circa 6 volte; successo +2,0 fino a +4,6 punti. LLMLingua-2 dà «miglioramenti marginali o peggioramenti». | Pipeline a un colpo con contesti da 16.000 token, senza cache; addestramento per modello. |
| P3 | [Token Reduction Is Not Cost Reduction](https://arxiv.org/abs/2607.12161). Weinberger, Hozez. 2026, preprint. | Compressori dei risultati degli strumenti in Claude Code, con il costo fatturato dal fornitore; 2.908 corse. | Token degli strumenti −38,4%, fattura +6,8%. Scomposizione del costo: prefisso fisso (istruzioni di sistema e definizioni degli strumenti) 74,7%, ragionamento nascosto 19,4%, risultati degli strumenti 3,3%. Su un sottoinsieme Go le patch applicabili scendono da 27 a 15 su 40. | Un harness, compiti brevi **[deduzione: in sessioni lunghe le quote cambiano]**; gli autori lavorano per un'azienda di ottimizzazione dei costi. |

In [`context-retrieval-literature.md`](context-retrieval-literature.md), riga 12, c'è il lavoro che chiude il confronto: a parità di token, scegliere quali file interi mostrare batte sia potare sia recuperare frammenti.

### Dove va il denaro

| ID | Lavoro | Che cosa misura | Risultato misurato | Limite |
| --- | --- | --- | --- | --- |
| E1 | [TurnCost: Turns, Not Observations: Cache-Aware Loop Engineering for Coding Agents](https://arxiv.org/abs/2610.15093). Kumar, Pandey. 2026, preprint. | 600 traiettorie pubblicate, ricalcolate con il prezzo della cache. | Il 98,6% dei token d'ingresso è letto dalla cache: il prezzo pieno sovrastima il costo di circa 7 volte. Il numero di turni spiega l'84% della varianza del costo, la dimensione media delle osservazioni il 4%. Delegare un turno a un modello più economico alza il costo in metà dei casi. | Escluse le corse che toccano il limite; cache quasi ideale ipotizzata. |
| E2 | [How Do AI Agents Spend Your Money?](https://arxiv.org/abs/2604.22750). Bai e altri. 2026; workshop a NeurIPS 2026. | OpenHands, 8 modelli, 4 corse per problema. | Lo stesso compito varia fino a 30 volte in token fra una corsa e l'altra. L'accuratezza satura a costo intermedio; le corse care rileggono e rimodificano lo stesso file. Un modello sottostima sempre la propria spesa. | Uno scaffold, un benchmark. |
| E3 | [SWE-Effi: Re-Evaluating Software AI Agent System Effectiveness Under Resource Constraints](https://arxiv.org/abs/2509.09853). Fan e altri. 2025, preprint. | Cinque scaffold per tre modelli economici, 50 issue. | Un tentativo fallito costa più di uno riuscito: 8,8 milioni di token contro 1,8 in un caso. L'efficacia è della coppia scaffold e modello. | 50 issue, modelli vecchi. |
| E4 | [Don't Break the Cache: An Evaluation of Prompt Caching for Long-Horizon Agentic Tasks](https://arxiv.org/abs/2601.06007). Lumer e altri. 2026, preprint. | La cache del prompt in un agente a molti turni, quattro modelli. | Risparmio del 78–81% sui modelli di punta, del 28–48% sugli altri. Sotto la lunghezza minima del fornitore la cache non fa nulla. | Agente di ricerca web, non di codice. |

Letti solo nell'abstract: la cache integrata male fallisce in silenzio, 32 casi in 571 progetti di agenti ([2610.34817](https://arxiv.org/abs/2610.34817), accettato a ICSE 2027); in 4.300 sessioni reali di Claude Code e Codex la cache colpisce il 95,7% delle volte e manca dopo le pause umane ([2606.30560](https://arxiv.org/abs/2606.30560)); togliere dettagli alla richiesta alza la spesa del 29,7% ([2608.25399](https://arxiv.org/abs/2608.25399)); in un sistema a più agenti il ciclo di review prende il 59,4% dei token ([2601.14470](https://arxiv.org/abs/2601.14470)); sopra 32.000 token di codice la comprensione cala bruscamente ([2503.04359](https://arxiv.org/abs/2503.04359)).

### Strumenti dell'agente

| ID | Lavoro | Che cosa misura | Risultato misurato | Limite |
| --- | --- | --- | --- | --- |
| T1 | [SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](https://arxiv.org/abs/2405.15793). Yang e altri. 2024. | Ablazioni dell'interfaccia su SWE-bench Lite. | Rispetto al 18,0% della configurazione piena: modifica senza controllo di sintassi 15,0; una ricerca a passi successivi 12,0, peggio di nessuna ricerca (15,7); vista del file a 30 righe 14,3, file intero 12,7, 100 righe la migliore; tutta la cronologia 15,0 contro le ultime cinque osservazioni 18,0. | Modelli del 2024. |
| T2 | [Model Context Protocol (MCP) Tool Descriptions Are Smelly!](https://arxiv.org/abs/2602.14878). Hasan e altri. 2026, preprint. | 856 strumenti di 103 server MCP; effetto di riscriverne le descrizioni. | Il 97,1% delle descrizioni ha almeno un difetto. Descrizioni complete: +5,85 punti di successo ma +67,46% di passi, e peggioramenti nel 16,67% dei casi. Descrizioni brevi e mirate danno un risultato statisticamente uguale. | Nessuna combinazione vince in ogni dominio. |

## Rapporti dei fornitori

Non rivisti da pari; ognuno vende ciò che descrive. Utili per i meccanismi di prezzo e per le dichiarazioni di progetto, non come misure.

- **Prezzo della cache.** Anthropic: scrittura a 1,25 volte l'input (5 minuti) o 2 volte (1 ora), lettura a 0,1 volte o meno; l'ordine del prefisso è strumenti, sistema, messaggi; cambiare una definizione di strumento invalida tutta la cache ([documentazione](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)). OpenAI: cache automatica, prefisso identico, sconto fino al 95% ([documentazione](https://developers.openai.com/api/docs/guides/prompt-caching)).
- **Ricerca.** Anthropic dichiara che Claude Code naviga con glob e grep invece di un indice, e che la pulizia dei risultati degli strumenti è la forma più sicura di compattazione ([Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)). Cursor, che vende un indice semantico, misura in un test A/B +0,3% di codice conservato con la ricerca semantica, +2,6% sopra i 1.000 file ([post](https://cursor.com/blog/semsearch)). Augment nel 2025 scrive che su SWE-bench grep e find bastavano; nel 2026 attribuisce al proprio indice 1,6–2,1 punti su SWE-Bench Pro, senza costi ([2025](https://www.augmentcode.com/blog/1-open-source-agent-on-swe-bench-verified-by-combining-claude-3-7-and-o1), [2026](https://www.augmentcode.com/blog/auggie-tops-swe-bench-pro)).
- **Strumenti.** Claude Code limita a 25.000 token la risposta di uno strumento; in un esempio una risposta «concisa» usa 72 token contro 206 ([Writing effective tools](https://www.anthropic.com/engineering/writing-tools-for-agents)). 58 strumenti occupano circa 55.000 token di definizioni prima che la conversazione cominci ([Advanced tool use](https://www.anthropic.com/engineering/advanced-tool-use)).
- **Più agenti.** Un sistema a più agenti usa circa 15 volte i token di una chat; «la maggior parte dei compiti di codice ha poche parti davvero parallele» ([Multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)).
- **File di contesto.** La guida di Claude Code dice ora ciò che C1 misura: tenere solo «ciò che il modello non può ricavare dal codice» ([Best practices](https://code.claude.com/docs/en/best-practices)).

## Che cosa significa per Daodan

### Che cosa il prodotto fa già, e la letteratura lo sostiene

- La ricerca lessicale è il default di `codebase_map_search` e gli embedding sono a richiesta: S1, S2 e S3 dicono lo stesso con altri dati.
- Il packet statico non è il default: S4 spiega la nostra misura, perché un packet con poca precisione sui file non può aiutare.
- Le black box usano il giro a indice, in cui il modello sceglie che cosa leggere e riceve solo quello ([`benchmarks/box-context`](../../benchmarks/box-context/README.md)): è un ciclo con strumenti, la forma che S2 trova migliore.

### Ipotesi da misurare prima di scrivere codice

Ognuna entra in `benchmarks/` con la regola di decisione scritta prima, su più progetti, con almeno tre repliche: una corsa sola non distingue nulla, perché lo stesso compito varia fino a 30 volte in token (E2) e il 9% degli esiti cambia da solo (S7).

1. **Unità di misura.** Costo fatturato per compito risolto, con scrittura in cache, lettura da cache e output separati, e il numero di turni accanto. I token contati a prezzo pieno ingannano (E1, P3).
2. **Prefisso fisso.** In `mcp_server.py` compaiono 29 nomi `codebase_map_*`. Quanti token di definizioni portano in ogni sessione, e se un insieme più piccolo o descrizioni più brevi cambiano successo e turni, non è misurato (T2, P3).
3. **Forma delle risposte degli strumenti.** Finestre di righe limitate e risposte brevi di default (T1). Da verificare sugli strumenti di lettura e di grafo, non da assumere.
4. **Review a più agenti.** Per senior-review: quota di errori nati nel passaggio al lavoratore isolato e token per revisore (S5, E1). Otto ruoli di sicurezza sono circa 4.000 parole in più per review ([`review-security-classes.md`](review-security-classes.md)): è prefisso che si paga a ogni job.
5. **Grafo come strumento a richiesta.** Su quali classi di domanda (hub, chiamanti, catene) gli strumenti di grafo battono grep e lettura, e su quali perdono (S6). Mai come contesto iniettato.

### Che cosa la letteratura sconsiglia di costruire

- Panoramiche del repository generate da un modello e messe nel contesto di ogni compito (C1, C3).
- Riassunti in linguaggio naturale o scheletri del codice come contesto per modificare (S7). Vale per l'uso delle card come contesto di una modifica; non dice nulla sul loro uso per spiegare o per la mappa.
- Compressione generica del codice (P1, P3) e riassunto con un modello come compattazione di default (M1, M4, M5).
- Un indice a embedding come default per un modello forte (S1, S2, S3).
- Delegare a un modello più economico solo per il prezzo: alza il costo in metà dei casi (E1).

## Non verificato

- Sedi viste solo nei risultati di ricerca e quindi non scritte: LongCodeBench a COLM 2025, SWE-agent a NeurIPS 2024, C2 a un workshop di ICSE 2026.
- FastContext ([2606.14066](https://arxiv.org/abs/2606.14066)) è ritirato su arXiv; l'abstract precedente dichiarava fino al 60% di token in meno con un sotto-agente di esplorazione.
- Non trovati o non aperti: il post di Amp sul non indicizzare, Moatless, uno studio di JioHotstar visto solo in un riassunto di InfoQ.
- I numeri di ContextBench oltre il Pass@1 e la classifica completa di SWE-Effi non sono stati ricopiati.
