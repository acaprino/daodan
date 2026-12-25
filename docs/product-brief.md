# Daodan · Product brief

[← Indice](README.md#find-a-topic) · [Funzionalità](../README.md#what-you-get) · [Tecnologie](technology-support.md) · [Confronto](comparison.md) · [Roadmap](roadmap.md)

## In una riga

Daodan collega il codice alle azioni dell'utente e alle chiamate registrate. La stessa mappa aiuta
le persone a capire il progetto e gli agenti AI a risparmiare token.

## Strumenti e IA lavorano insieme

Daodan raccoglie i comandi di build, test e avvio dalle dichiarazioni del progetto e dai suoi
strumenti ufficiali. Se attivi l’IA, il modello parte da questi dati e usa il contesto per
proporre altri comandi o completare quelli trovati.

Per esempio, Daodan può trovare uno script di avvio. Solo il README spiega quale parametro
passargli per avviare il servizio che ti interessa. L’IA può proporti il comando completo
citando quel passaggio. Tu scegli se eseguirlo in Kiri e puoi verificare se il servizio risponde.

**Le versioni degli strumenti le determina Daodan.** Il modello può usare le versioni già rilevate
per spiegare un errore. La ricerca e la scelta spettano agli strumenti di preparazione, anche dopo
un errore. Vale il vincolo del progetto. Quando il progetto richiede uno strumento senza indicare una
versione, [la preparazione](adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md) installa l’ultima stabile disponibile in Kiri.
Se la ricerca o il download fallisce, Daodan segnala quale strumento manca.

**Esempio.** Il negozio richiede Node 22. Daodan cerca la versione più recente di quella serie.
Se la build fallisce, l’IA può suggerire un comando diverso. La serie resta 22.
Per il catalogo, che non dichiara alcuna versione di Node, Daodan installa la stabile più recente.

**È normale che senza IA Daodan trovi meno comandi.** Il valore della collaborazione si misura
su ciò che riesci a verificare nel progetto. Se tre comandi avviano tutti lo stesso servizio,
hai verificato un solo obiettivo.

## Per chi

| Chi | Domanda | Da dove parte |
| --- | --- | --- |
| Chi entra in un progetto | Quale funzione gestisce questo pulsante? | [App e mappa](overview/surfaces.md#the-app), flussi e schede |
| Chi lavora con un agente AI | Quali righe servono per modificare questa funzione senza rompere chi la chiama? | [Strumenti MCP](reference/mcp-tools.md#navigate-and-read) |
| Chi revisiona o rilascia il codice | Quali problemi hanno prove sufficienti e cosa devo ancora testare? | [Senior Review](../plugins/senior-review/README.md) e [controlli prima del rilascio](../README.md#before-you-ship-a-vibe-coded-app) |

## Il problema

Il negozio conferma che un articolo è stato aggiunto, ma il totale nel menu resta invariato.
Per capire dove intervenire occorre trovare il punto in cui il servizio risponde, la riga in cui
l'interfaccia legge il totale e una prova del comportamento dopo la modifica.
L'[esempio Robot Shop](../README.md#quick-start) mostra come risalire ai file. Per verificare
il risultato bisogna aggiungere due volte l'articolo da 67 € e controllare che il totale passi da 67 € a 134 €.

## I cinque pilastri e i loro slogan

### 1. Capire

**Dal clic alla riga di codice.** La mappa collega moduli, funzioni, dati e interfacce.
I [flussi](concepts/flows-and-links.md) mostrano il percorso. Le [schede e la cronologia](overview/surfaces.md#read-a-projects-history)
conservano spiegazioni e correzioni fra revisioni. Quando mancano prove, Daodan segnala dove si interrompe la ricostruzione.

### 2. Sicurezza

**Controlla quali dati arrivano all'agente.** Daodan maschera i segreti riconosciuti nei canali protetti.
Separatamente, confronta le versioni delle dipendenze con gli avvisi del catalogo locale e indica
le lacune di copertura. Una corrispondenza di versione da sola non dimostra che l'app usi la funzione interessata.

### 3. Container isolati

**Analizza il progetto su una copia.** Le operazioni che possono eseguire il codice del progetto
passano da Kiri. In una nuova analisi, test e app possono partire automaticamente in base alle scelte locali
o alla preselezione. [Disattivare l'osservazione](overview/safety-model.md#what-runs-by-default)
lascia attive le operazioni di build necessarie. Il proxy consente le destinazioni già autorizzate,
tra cui i registri dei pacchetti, e gestisce le altre secondo i [permessi di rete](overview/safety-model.md#network).

### 4. Analisi completa, da più prospettive

**Confronta il sorgente con ciò che è stato eseguito.** L'analisi statica individua percorsi possibili.
I registratori raccolgono le chiamate dei test e delle app compatibili. La review cerca problemi di
correttezza, concorrenza, prestazioni e sicurezza, con riferimenti al codice e un esito di verifica.
Una traccia completa può derivare dal solo sorgente. Per dimostrare che una richiesta ha prodotto
un effetto, occorre [correlare le prove nella stessa esecuzione](concepts/gaps.md#what-can-i-conclude).

### 5. Risparmio di token

**Riusa la mappa a ogni domanda.** L'agente può individuare simboli e chiamanti, chiedere intervalli di righe
e usare un [budget di contesto](reference/mcp-tools.md#before-and-after-an-edit). Nel caso del carrello,
una risposta che omette la riga in cui il menu legge il totale è insufficiente anche se è breve.
L'obiettivo è ridurre i token consumati per completare il compito a parità di qualità.
Vedi il [confronto con Repomix](comparison.md#repomix-and-daodan-for-ai-context).

## Il patto sui segreti

Le letture del sorgente via MCP omettono le assegnazioni dei file di ambiente privati.
Se il controllo non riesce a verificare o a mascherare una risposta in sicurezza, la trattiene.
Un comando autorizzato può ricevere [valori selezionati in Kiri](reference/configuration.md#project-settings-in-kiri).
Questa autorizzazione non concede all'agente la lettura delle credenziali.

Un segreto in un formato sconosciuto può sfuggire ai controlli. Usare credenziali di prova e controllare
i [limiti del mascheramento](overview/safety-model.md#remaining-risks) prima di condividere risultati.

## Che cosa regge ogni pilastro oggi

| Pilastro | Dove verificare | Limite da ricordare |
| --- | --- | --- |
| Capire | [Mappa di esempio](../README.md#quick-start) e [documentazione del progetto](reference/plugins/codebase-map.md#phases) | Una mappa salvata descrive la revisione analizzata. |
| Sicurezza | [Controllo dipendenze](architecture/services/security.md) e [prove sui segreti](../benchmarks/secret-detection/README.md) | Gli avvisi locali coprono npm, PyPI e crates.io. Controllare la data del catalogo. |
| Isolamento | [Piattaforme compatibili](overview/safety-model.md#in-the-container) | Kiri richiede WSL 2 su Windows oppure Linux compatibile con privilegi di root. |
| Analisi | [Interfacce e dispositivi](technology-support.md#interfaces-and-devices) e [lettori provati](architecture/services/ui-agent/lettori.md#copertura-per-interfaccia) | L'emulazione del browser mobile non esegue app native. L'automazione nativa di Windows e Android resta da implementare. |
| Token | [Contesto per una modifica](reference/mcp-tools.md#before-and-after-an-edit) | Manca una misura riproducibile del risparmio sull'intero compito. |

## Come misurare il risparmio di token

1. Ripetere lo stesso compito sullo stesso commit con lo stesso modello, con e senza mappa.
2. Verificare la correttezza con lo stesso criterio e riportare anche i fallimenti.
3. Per i compiti riusciti in entrambi i casi, confrontare i token di ingresso e di uscita di tutti i turni,
   incluse le risposte degli strumenti. Distinguere il primo utilizzo dal riuso della mappa e riportare
   separatamente tempi, cache e costi effettivi.

Gli [esperimenti sul recupero del contesto](../benchmarks/context-retrieval/README.md) hanno studiato
quale codice fornire all'agente. Resta da misurare il risparmio complessivo sul compito.
I [compiti con e senza mappa](../benchmarks/map-tasks/README.md) fissano progetto, modelli, soluzioni di
riferimento e regola di decisione del primo confronto, ancora da eseguire.

## Come si misura se Daodan ha ragione

Il [corpus di riferimento](reference/reference-corpus.md) descrive i risultati attesi per progetti a una
revisione precisa. I riferimenti derivano dalla lettura del sorgente. I [benchmark](../benchmarks/README.md)
documentano separatamente i casi eseguiti, i risultati e i limiti. Una previsione sul codice e
un'osservazione durante un test rispondono a domande diverse.

## Domande aperte

- Quale compito mettere al centro della prima esperienza per una persona e per un agente?
- Quali misure del corpus rappresentano meglio ciascun pilastro?
