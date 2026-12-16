# Daodan: product brief

Bozza del 16 dicembre 2026, dalla discussione di prodotto con Alfio. Raccoglie ciò che Daodan promette, a chi, e con
quale prova. Le voci segnate «aperto» non sono ancora decise.

## In una riga

Daodan costruisce una mappa verificabile di un progetto software, perché una persona lo capisca e lo studi, e perché
un agente lo interroghi invece di rileggerlo.

## Per chi

| Chi | Che cosa ci fa | Da dove |
| --- | --- | --- |
| Una persona davanti a un progetto che non ha scritto | Lo legge per moduli, punti d'ingresso, chiamate e flussi, e fa domande | L'App |
| Un agente che scrive codice, e chi lo guida | Trova il codice di un compito, lo legge, vede che cosa tocca una modifica | Il server MCP |
| Chi rivede una modifica | Rilievi con file e riga, ciascuno messo alla prova da un verificatore | Il plugin `senior-review` |

Aperto: se la persona viene prima dell'agente o stanno alla pari. Oggi il README li mette insieme: «so you and your
coding agent can follow a change across files and services».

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

13. L'agente interroga la mappa invece di leggere l'albero.
14. Prima di modificare, sai che cosa tocchi.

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
| Risparmio di token | Gli strumenti MCP che restituiscono pacchetti limitati e verificati | Una misura «stesso compito, token con e senza mappa» |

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
- Come misurare il risparmio di token.
