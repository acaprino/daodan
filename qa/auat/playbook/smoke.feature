# language: it
@manual @windows @smoke @p0
Funzionalità: Prova rapida di Daodan

  Contesto:
    Dato il desktop di test libero, con Daodan estratto e la mappa pubblica Robot Shop già scaricata

  Scenario: DAO-001 Aprire Daodan
    Dato nessuna finestra di Daodan aperta
    Quando apro Daodan con un doppio clic da Esplora file
    Allora vedo «Analizza una repository GitHub» con il campo «URL GitHub»
    E trovo il riquadro «Apri un file .daodan»

  Scenario: DAO-002 Rifiutare un indirizzo che non è una repository
    Dato Daodan aperto su «Analizza una repository GitHub»
    Quando scrivo «Robot Shop» nel campo «URL GitHub»
    E premo «Verifica accesso»
    Allora sotto il campo un errore chiede l’indirizzo GitHub con proprietario e repository
    E il campo contiene ancora «Robot Shop»

  Scenario: DAO-003 Seguire un flusso della mappa Robot Shop
    Dato Daodan aperto sulla prima schermata
    Quando scelgo il file robot-shop dal riquadro «Apri un file .daodan»
    Allora si apre «Panoramica» con il riquadro «Flussi»
    Quando apro il flusso «Product addition to the cart»
    E premo «Prova» sul passo 6
    Allora la prova indica il file server.js del carrello alla riga 197
    Quando premo «Prova» sul passo 7
    Allora la prova indica il file controller.js alla riga 208

  Scenario: DAO-004 Azzerare una ricerca senza risultati nel grafo
    Dato la mappa Robot Shop aperta sulla schermata «Grafo»
    Quando cerco «auat-inesistente» in «Cerca gruppo o file…»
    Allora leggo «Nessun gruppo trovato»
    Quando premo «Azzera filtri»
    Allora il campo di ricerca è vuoto e il grafo mostra di nuovo i gruppi

  Scenario: DAO-005 Rifiutare un file .daodan illeggibile
    Dato Daodan aperto sulla prima schermata
    E il file di testo sintetico «auat-non-valido.daodan»
    Quando scelgo «auat-non-valido.daodan» dal riquadro «Apri un file .daodan»
    Allora leggo che «auat-non-valido.daodan» non è un file .daodan leggibile
    Quando scelgo il file robot-shop dallo stesso riquadro
    Allora si apre «Panoramica» con il riquadro «Flussi»

  Scenario: DAO-006 Avviare Daodan una seconda volta
    Dato la mappa Robot Shop aperta e la finestra di Daodan coperta da Esplora file
    Quando apro di nuovo Daodan con un doppio clic
    Allora torna in primo piano la stessa finestra con la mappa Robot Shop
    E nella barra delle applicazioni c’è una sola finestra di Daodan
