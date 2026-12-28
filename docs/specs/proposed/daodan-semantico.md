# Daodan semantico

*Proposta di lavoro · 28 dicembre 2026*

La [guida alla pipeline](daodan-pipeline.md) descrive come raccogliere e consolidare le prove a ogni passo.

**Un unico grafo di conoscenza, quattro lenti per comprenderlo e più modi per rappresentarlo.** La persona e l’agente di coding devono poter partire da una funzione del prodotto, raggiungere il codice che la realizza e percorrere la strada inversa per capire le conseguenze di una modifica.

**Esempio.** Nel negozio Bottega si vuole introdurre il rimborso parziale. Partendo da «Rimborso», la persona trova chi lo richiede, quali regole si applicano e quali servizi intervengono. Partendo dal metodo che aggiorna il pagamento, l’agente ritrova i flussi interessati e le prove disponibili per ciascun collegamento.

## 1. Ontologia e topologia

| Concetto | Domanda | Esempio in Bottega |
|---|---|---|
| **Ontologia** | Quali tipi di elementi e relazioni esistono? Che cosa significano e quali vincoli hanno? | Un modulo può contenere una classe. Una classe può contribuire a più funzionalità. |
| **Topologia** | Quali elementi concreti sono collegati in questo progetto e in quale direzione? | Il modulo Ordini contiene `OrderService`, che invoca `PaymentService`. |
| **Dimensioni** | Come si possono classificare e raggruppare gli elementi? | Area Vendite, modulo Ordini, livello di dominio. |
| **Lenti** | A quale domanda si vuole rispondere? | Come avviene un rimborso dal punto di vista del cliente? |
| **Rappresentazioni** | Come si vuole consultare la risposta? | Grafo base, scheda descrittiva, diagramma di attività o di sequenza. |
| **Evidenze** | Su quali riscontri si fonda ogni affermazione? | Una dichiarazione nel sorgente, una chiamata osservata o un’interpretazione dell’IA motivata da entrambe. |

Il vocabolario comprende anche le relazioni. `Contiene`, `implementa`, `invoca`, `legge`, `scrive`, `pubblica`, `consuma` e `viene eseguito su` rispondono a domande diverse. La stessa coppia di nodi può avere più relazioni.

## 2. Come si costruisce la conoscenza

1. **Analisi deterministica.** Gli strumenti ufficiali raccolgono i fatti e producono il grafo di base. A parità di input e condizioni, il risultato è riproducibile. Possono restare omissioni ed errori.
2. **Interventi intermedi dell’IA, in particolare al passo 4.** Il modello usa i fatti disponibili per disambiguare elementi, descriverne le responsabilità e proporre legami tra codice e dominio. Le interpretazioni restano distinguibili dai fatti di partenza.
3. **Osservazione dell’esecuzione.** Le prove dinamiche documentano ciò che è accaduto negli scenari esplorati. Un percorso rimasto inesplorato resta una lacuna.
4. **Schede e flussi.** Le schede spiegano gli elementi e le loro responsabilità. I flussi collegano i passaggi di un processo, con ordine, condizioni e alternative quando sono conosciuti.

Per ogni nodo, proprietà, relazione e passaggio di un flusso occorre poter risalire a ciò che è **dichiarato**, **ricavato dagli strumenti**, **osservato** o **interpretato dall’IA**. Più evidenze possono coesistere. Se divergono, la divergenza resta visibile.

**Esempio.** Compose dichiara un servizio per i rimborsi. Daodan può mostrarlo nella configurazione di distribuzione. Per indicarlo come avviato serve un riscontro di esecuzione riferito allo scenario osservato.

## 3. Le quattro lenti

Le lenti nascono dall’incrocio tra **prospettiva** (tecnica o funzionale) e **oggetto della comprensione** (struttura o comportamento).

| | Tecnica | Funzionale |
|---|---|---|
| **Struttura** | **Scheda tecnica** · Da cosa è composto il sistema? Moduli, classi, interfacce e dipendenze. | **Scheda funzionale** · Che cosa rappresenta ogni elemento? Attori, concetti, responsabilità e regole di dominio. |
| **Comportamento** | **Flusso tecnico** · Come si svolge l’operazione nel software? Chiamate, messaggi, letture e scritture. | **Flusso funzionale** · Come si raggiunge un obiettivo? Azioni, decisioni, alternative ed esiti. |

**Esempio.** La scheda funzionale del rimborso spiega chi può richiederlo e per quale importo. La scheda tecnica di `PaymentService` descrive metodi e dipendenze. Il flusso funzionale segue la richiesta fino alla conferma. Il flusso tecnico collega la chiamata al servizio di pagamento, la risposta e l’aggiornamento dell’ordine.

Statico e dinamico descrivono **come si ottiene un’informazione**. Anche l’analisi statica può ricostruire un comportamento possibile. L’osservazione dinamica documenta quale percorso è stato seguito in una determinata esecuzione.

## 4. Il grafo base come punto di incontro

Nel grafo base, moduli e altri nodi sono collegati da archi orientati ed etichettati. Si può cambiare prospettiva mantenendo selezionato lo stesso elemento.

```text
[Modulo Ordini · Area Vendite]
          │
       contiene
          ▼
[Classe OrderService] ── contribuisce a ──▶ [Funzionalità Rimborso]
          │
        invoca
          ▼
[Classe PaymentService]
```

| Dimensione | Esempio per `OrderService` |
|---|---|
| Tipo e genere | Simbolo · classe |
| Appartenenza | Modulo Ordini · area Vendite |
| Livello architetturale | Dominio |
| Livello di astrazione | Implementazione |
| Flussi a cui partecipa | Acquisto, annullamento, rimborso |

La partecipazione a un flusso riguarda anche gli archi. Il ruolo e l’ordine appartengono al singolo passaggio, perché lo stesso servizio può intervenire più volte nello stesso flusso.

La persona può filtrare per tipo o livello, raggruppare per area o modulo, espandere i dettagli ed evidenziare uno o più flussi. L’agente può usare le stesse dimensioni per selezionare il contesto pertinente alla modifica.

## 5. Dal grafo ai diagrammi

Ogni rappresentazione seleziona gli elementi e le relazioni utili alla domanda. Le viste condividono l’identità degli elementi e rimandano alle stesse evidenze.

| Rappresentazione | Che cosa mette in evidenza |
|---|---|
| Grafo generico | Connessioni tra elementi di ogni tipo, anche attraverso più livelli |
| UML delle classi e dei componenti | Struttura del codice, interfacce e dipendenze architetturali |
| UML dei casi d’uso e delle attività | Attori, obiettivi, azioni, decisioni e percorsi alternativi |
| UML di sequenza e degli stati | Ordine delle interazioni, eventi e transizioni |
| UML di deployment | Distribuzione dei componenti sull’infrastruttura |
| Entità-relazioni (ER) | Entità, relazioni e cardinalità conosciute |

**Esempio.** Il grafo mostra che `OrderService` può invocare sia il servizio di pagamento sia quello di notifica. Questi due archi da soli non stabiliscono quale chiamata avvenga prima. Il diagramma di sequenza può indicare l’ordine solo quando il flusso lo documenta.

## 6. Vocabolario iniziale dei nodi

La colonna «Riconosciuto oggi» riporta una valutazione iniziale da verificare sul codice di Daodan. I tipi elencati costituiscono una prima tassonomia.

| Ambito | Tipi di nodo | Che cosa rappresenta | Riconosciuto oggi · valutazione iniziale |
|---|---|---|---|
| 👤 Attori | Attore | Chi compie un’azione o riceve qualcosa | 🟡 Solo dal modello |
| 🖥️ Interfaccia | Applicazione, schermata | Ciò che una persona vede e usa | 🟡 Pagine dei framework e interfacce osservate nel browser |
| 🎯 Funzioni | Funzionalità, autenticazione | Che cosa fa il sistema nel linguaggio del dominio | 🟡 Funzionalità dal modello, autenticazione per servizi noti |
| 🧩 Codice | Cartella, file, simbolo | Dove è scritto il software | ✅ Manca il genere del simbolo |
| 📦 Architettura | Modulo, tecnologia, gruppo | Le parti del progetto e i suoi strumenti | ✅ Riconoscimento automatico |
| 🔌 Comunicazione | Servizio o API, gateway, coda | Chi scambia richieste e messaggi | 🟡 Servizi esterni noti, interni dal modello |
| 🗄️ Dati | Entità, store, database, filesystem | I dati del dominio e dove sono conservati | 🟡 Store e database noti, entità dal modello |
| ⚙️ Esecuzione | Container, servizio in esecuzione, rete | Infrastruttura dichiarata e componenti osservati in attività | ❌ Kubernetes e Compose letti senza produrre i nodi corrispondenti |
| ⏱️ Automazioni | Lavoro pianificato | Ciò che parte automaticamente a un orario | 🟡 Orario letto come inizio di un flusso, nodo dal modello |
| 🔧 Hardware | Dispositivo | Dove gira un’app o da dove arriva un segnale | 🟡 Dispositivo dell’app, sensori dal modello |

Per valutare i progressi conviene distinguere la creazione del nodo, la correttezza dei suoi collegamenti e la disponibilità di prove. Il criterio pratico è riuscire a passare da una richiesta come «aggiungi il rimborso parziale» ai punti di codice coinvolti e risalire da ogni modifica ai comportamenti che potrebbero cambiare.
