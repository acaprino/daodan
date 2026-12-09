# Ricerca

Note di ricerca: letteratura letta, strumenti valutati, misure fatte in casa. Nessuna è una spec. Ciò che il prodotto fa oggi sta in [`docs/architecture/`](../architecture/README.md); ciò che resta da fare, nel [backlog](../backlog.md).

## Regole della cartella

- **Nome del file:** `<tema>-<argomento>[-<tipo>].md`. Il tema ordina la cartella: `context`, `flow`, `graph`, `indexer`, `prompt`, `review`, `stack`. Il tipo dice che cosa c'è dentro: `literature` è una rassegna di lavori pubblicati, `experiments` un diario di misure nostre, `tools` un confronto di strumenti. La data non sta nel nome: sta nella prima riga della nota e nella tabella qui sotto.
- **Una nota, una domanda.** Una rassegna nuova sullo stesso tema entra nella nota che c'è, con la data dell'aggiunta, non in un file accanto.
- **Ogni nota separa tre cose:** ciò che una fonte misura, ciò che ne deduciamo, ciò che il prodotto fa. Un numero porta la sua fonte; ciò che non è stato riletto alla fonte è scritto «non verificato».
- **Una nota non diventa codice da sola.** Un'ipotesi entra nel prodotto dopo una misura in `benchmarks/`, su più progetti, con la regola di decisione scritta prima ([`AGENTS.md`](../../AGENTS.md), «Niente overfitting»).
- **Lingua:** quella in cui la nota è nata. Le due note di ottobre sul contesto e quella sui prompt sono in inglese, le altre in italiano.

## Indice

| Tema | Nota | Che cosa contiene | Data | Stato |
| --- | --- | --- | --- | --- |
| Contesto | [`context-retrieval-literature.md`](context-retrieval-literature.md) | 12 lavori sul recupero di codice per una richiesta: riscrittura della domanda, unità da consegnare, un solo salto nel grafo | ottobre 2026; bibliografia ricontrollata il 9 dicembre | Alla base di `codebase_map_search` |
| Contesto | [`context-retrieval-experiments.md`](context-retrieval-experiments.md) | Diario delle misure: packet statico, embedder, riscritture, prova end-to-end su 23 compiti privati | 23–28 ottobre 2026 | Chiuso: ricerca lessicale di default, embedding a richiesta, packet statico non adottato |
| Contesto | [`context-graph-literature.md`](context-graph-literature.md) | 22 lavori su come un grafo del codice sceglie il contesto di un LLM: salti, tipi di arco, PageRank personalizzato, budget, riordino; quando grep basta | 9 dicembre 2026 | Ipotesi da misurare, nulla nel prodotto |
| Contesto | [`context-cost-literature.md`](context-cost-literature.md) | Quanto costa il contesto di un agente e che cosa lo riduce: ricerca contro indice, file di contesto, gestione della cronologia, compressione, cache | 9 dicembre 2026 | Ipotesi da misurare, nulla nel prodotto |
| Flussi | [`flow-reconstruction-literature.md`](flow-reconstruction-literature.md) | Rassegna a 38 lavori su come si ricostruiscono i flussi di un sistema, più i 15 della prima rassegna in appendice | 11 novembre 2026; appendice del 9 novembre | Non normativa; citata da [`concetti-e-definizioni.md`](../concetti-e-definizioni.md) |
| Flussi | [`flow-connection-points.md`](flow-connection-points.md) | Catalogo dei modi in cui due parti senza un simbolo in comune si collegano: tre coppie di ruoli, tipi, chiavi | 14 novembre 2026 | Catalogo valido; la sezione sullo stato è di quel giorno |
| Grafo | [`graph-construction-literature.md`](graph-construction-literature.md) | 28 lavori: quanto sbagliano i grafi delle chiamate statici e osservati, recupero dei moduli, impatto di una modifica, centralità, raccordi fra componenti, aggiornamento per commit | 9 dicembre 2026 | Ipotesi da misurare, nulla nel prodotto |
| Indicizzatori | [`indexer-upstream-gaps.md`](indexer-upstream-gaps.md) | Occorrenze che scip-clang e scip-dotnet non scrivono; stato a monte e testi pronti per contribuire | 16 novembre 2026; stato a monte del 9 dicembre | In uso: un buco dichiarato, una patch; due commenti a monte pubblicati, una PR pronta sul fork |
| Prompt | [`prompt-design-literature.md`](prompt-design-literature.md) | 18 lavori su istruzioni, vincoli, autocorrezione e citazioni; cinque pratiche per riordinare le istruzioni | 28 ottobre 2026; bibliografia ricontrollata il 9 dicembre | Raccomandazioni, non validate su misure nostre |
| Review | [`review-model-tiering.md`](review-model-tiering.md) | Come qualificare un modello per una famiglia di review: catalogo, probe, benchmark, livelli | 7 novembre 2026 | Proposta; nessun modello qualificato |
| Review | [`review-model-routing.md`](review-model-routing.md) | Come scegliere modello ed effort per un job senza un altro LLM; segue la nota sul tiering | 7 novembre 2026 | Proposta; router non implementato |
| Review | [`review-security-classes.md`](review-security-classes.md) | Le classi d'attacco di `cloudflare/security-audit-skill` nei ruoli di senior-review: che cosa è entrato e chi lo possiede | 28 novembre 2026 | In uso; otto ruoli senza misura (backlog) |
| Stack | [`stack-project-model-tools.md`](stack-project-model-tools.md) | Strumenti esistenti che danno la pre-mappa di un progetto senza eseguirne il codice; cinque adozioni da misurare | 14 novembre 2026 | Storica nella sezione 1; il seguito è nel passo `find_modules` e in `benchmarks/project-model` |
| Stack | [`stack-service-catalogs.md`](stack-service-catalogs.md) | Cataloghi pubblici di servizi e tecnologie per il registro; prova di stack-analyser su un caso reale | 12 novembre 2026 | Adottato: `registry_build.py` |

## Che cosa regge, in dieci righe

Le conclusioni che più note condividono, ognuna con la nota che la sostiene. Sono letture della letteratura e di misure piccole, non garanzie.

1. **Prima cercare, poi leggere il codice intero.** Con un modello forte e richieste precise, la ricerca lessicale più la lettura dei file ha risolto quanto la ricerca ibrida e quanto un packet statico, costando meno ([experiments](context-retrieval-experiments.md#2026-10-27-end-to-end-gate-on-modal)).
2. **Il codice si consegna com'è scritto.** Entità o file interi battono frammenti e compressione, perché la patch deve citare le righe ([retrieval](context-retrieval-literature.md), [cost](context-cost-literature.md)).
3. **Il grafo filtra e ordina, non riempie.** Il segnale sta a uno o due salti sulle chiamate; gli import come espansione aggiungono quasi nulla e i vicini usati come riempitivo hanno tolto da 8 a 21 punti nelle nostre misure. Un budget alza il risultato, non solo il costo ([retrieval](context-retrieval-literature.md), [graph](context-graph-literature.md)).
4. **La qualità degli archi pesa più dell'algoritmo sopra.** La stessa analisi dà grafi diversi fino a 23 volte secondo chi la implementa; una traccia è precisa ma parziale, e non cancella un arco statico; una centralità sul grafo statico non è una prova ([flow](flow-reconstruction-literature.md#appendice-a), [graph construction](graph-construction-literature.md)).
5. **Un raccordo senza simbolo è un candidato, non una prova.** Stessa rotta, stesso topic o stessa tabella non dicono stesso dato né stesso momento ([flow](flow-reconstruction-literature.md#collegamenti-indiretti), [connection points](flow-connection-points.md)).
6. **L'LLM etichetta e naviga il grafo; non lo sostituisce** ([flow](flow-reconstruction-literature.md#contributo-llm)).
7. **Ogni istruzione in più costa obbedienza alle altre, e ogni token del contesto fisso si paga a ogni turno** ([prompt](prompt-design-literature.md), [cost](context-cost-literature.md)).
8. **Senza una prova esterna un modello non si corregge da solo**: test, compilatore, un verificatore che non ha visto la traccia ([prompt](prompt-design-literature.md), [routing](review-model-routing.md)).
9. **Si qualifica una configurazione, non un nome di modello**, e il prezzo sceglie solo fra le configurazioni idonee ([tiering](review-model-tiering.md)).
10. **Uno strumento ufficiale prima di un lettore nostro**, e dove ha un buco il buco si dichiara ([project model](stack-project-model-tools.md), [indexer](indexer-upstream-gaps.md)).
