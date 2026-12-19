# Daodan: product brief

Bozza del 16 dicembre 2026, dalla discussione di prodotto con Alfio. Raccoglie ciò che Daodan promette, a chi, e con
quale prova. Le voci segnate «aperto» non sono ancora decise.

## In una riga

Daodan costruisce una mappa verificabile del progetto per aiutare le persone a capirlo e gli agenti AI
a risparmiare token, selezionando il codice che serve per ogni compito.

## Per chi

| Chi | Che cosa ci fa | Da dove |
| --- | --- | --- |
| Una persona davanti a un progetto che non ha scritto | Lo legge per moduli, punti d'ingresso, chiamate e flussi, e fa domande | L'App |
| Un agente che scrive codice, e chi lo guida | Riusa la mappa per trovare il codice e chi lo chiama, limitando i token spesi in letture ripetute | Il server MCP |
| Chi rivede una modifica | Rilievi con file e riga, ciascuno messo alla prova da un verificatore | Il plugin `senior-review` |

Resta aperta la priorità tra chi esplora il progetto e chi lavora con un agente. Il [README](../README.md) presenta entrambi.

## Il problema

Per cambiare o rivedere codice altrui serve sapere quali parti esistono, da dove entra una richiesta, che cosa
raggiunge una chiamata e che cosa tocca un archivio. Una persona lo impara leggendo file. Un agente fa lo stesso con
una ricerca e un contesto limitato, non ricorda che cosa ha letto e non distingue una chiamata mancata da una che non
esiste. In più, far girare un progetto sconosciuto sulla propria macchina, o darlo a un modello con i suoi segreti
dentro, è un rischio.

## I cinque pilastri e i loro slogan

### 1. Capire

1. Fatto perché una persona capisca e studi un progetto che non ha scritto.
2. Ogni fatto ha un file e una riga.
3. Daodan dice anche che cosa non sa.
4. Il modello non inventa i collegamenti.

### 2. Sicurezza

5. Usa l'IA sul tuo progetto senza consegnarle i tuoi segreti: Daodan li maschera dove un progetto li tiene.
6. Nessun host raggiunto senza il tuo sì.
7. Niente parte da solo: test, app e modelli restano spenti finché non li accendi tu.

### 3. Container isolati

8. Il codice che non conosci non gira mai sulla tua macchina.
9. Ogni analisi lavora su una copia, in un container usa e getta.

### 4. Analisi completa, da più prospettive

10. Statica, di build, dinamica, di sicurezza delle dipendenze e di review: lo stesso progetto visto da ogni lato.
11. Gli strumenti ufficiali di ogni tecnologia, non regole scritte a mano.
12. Vede l'app girare, non solo il codice.

### 5. Risparmio di token

13. L'agente riusa la mappa per evitare di rileggere gli stessi file a ogni domanda.
14. Un [budget di contesto](reference/mcp-tools.md#before-and-after-an-edit) limita il codice inviato al modello.

L'obiettivo è ridurre i token consumati per completare un compito a parità di qualità.
Per esempio, per capire perché il totale del carrello è sbagliato servono la risposta del servizio
e la riga che legge il totale nel menu. Se manca quella riga, il contesto è insufficiente anche se è breve.
Vedi il [confronto con Repomix](comparison.md#repomix-and-daodan-for-ai-context).

## Il patto sui segreti

Daodan maschera i segreti dove ci si aspetta che stiano: i file di ambiente, gli script di configurazione e di avvio,
la configurazione dei gestori di pacchetti e degli altri strumenti, e i token di formato noto ovunque siano. Un valore
scritto a mano in un file qualunque non è riconoscibile da nessun programma: non è un limite di Daodan (decisione di
Alfio, 15 dicembre 2026). Per questo lo slogan 5 dice «dove un progetto li tiene» e non «in totale sicurezza».

## Che cosa regge ogni pilastro oggi

| Pilastro | Che cosa lo regge | Che cosa manca |
| --- | --- | --- |
| Capire | L'App: Panoramica, Grafo, Codice, i flussi seguiti fino alla riga, le domande in Motore | Nulla di bloccante |
| Sicurezza | Il modello di sicurezza ([`overview/safety-model.md`](overview/safety-model.md)) con una decisione scritta per ogni garanzia | Alcuni canali interni non ancora mascherati, elencati in «Known secret holes» |
| Container isolati | Kiri di Daodan, su una copia del progetto, dietro il proxy d'uscita | Il container c'è su Windows e su Linux come root; su macOS e su Linux senza root no |
| Analisi completa | I passi dell'analisi con gli strumenti ufficiali, il controllo delle dipendenze su un catalogo locale, test e app eseguiti su richiesta | L'avvio e l'esplorazione delle interfacce sono in corso (GUI Python, web) |
| Risparmio di token | Ricerca, lettura per simbolo o intervallo di righe e analisi dei chiamanti via MCP | Un confronto riproducibile [con e senza mappa](#come-misurare-il-risparmio-di-token) |

## Come misurare il risparmio di token

La misura proposta confronta lo stesso compito sullo stesso commit, con lo stesso modello, con e senza
la mappa. Si verifica prima la correttezza della risposta o della modifica e si riportano anche i fallimenti.
Per i compiti riusciti in entrambi i casi si contano i token di ingresso e di uscita di tutti i turni,
comprese le risposte degli strumenti e le richieste successive. Si distinguono il primo utilizzo e il riuso
della mappa, riportando a parte tempi e costi effettivi.

Gli [esperimenti sul recupero del contesto](../benchmarks/context-retrieval/README.md) hanno studiato
quale codice fornire all'agente. Resta da misurare il risparmio complessivo sul compito.

## Come si misura se Daodan ha ragione

Il [corpus di riferimento](reference/reference-corpus.md) (`examples/`, 238 casi) tiene per ogni progetto la risposta
che un'analisi corretta dovrebbe dare, scritta leggendo il sorgente a un commit e mai da Daodan. La distanza tra il
caso e l'analisi è la misura. A ogni nuovo progetto l'agente di intake (`.claude/agents/reference-intake.md`)
costruisce il caso: mappa e flussi, moduli, comandi di build, test e avvio, anagrafica dei segreti (`secrets.json`,
oggi in 2 casi). Restano da aggiungere i risultati attesi dell'esecuzione dinamica (finestre, schermate, click) e la
manutenzione dei casi quando cambia uno schema.

## Domande aperte

- Quale slogan va nella prima riga del README.
- Persona prima dell'agente, o alla pari.
- Come trasformare la distanza dal corpus in un numero per pilastro, mostrato a ogni corsa.
- Quali compiti e modelli includere nel primo confronto riproducibile sui token.
