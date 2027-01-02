# Daodan · mappa dell’interfaccia

Le schermate sono in [viewer/app](../../viewer/app/), la mappa dei flussi in [viewer/src](../../viewer/src/). Qui ci sono i punti da coprire e i casi che li provano. Un trattino indica una copertura ancora da scrivere.

## Schermate

| Schermata | Come si apre | Pronta quando | Comandi e stati da provare | Casi |
| --- | --- | --- | --- | --- |
| Prima schermata, «Analisi» | Avvio | Compare «Analizza una repository GitHub» | «URL GitHub», «Branch da analizzare», «Esegui i test e le app del progetto», «Verifica accesso», «Apri un file .daodan», trascinamento di un file | `DAO-001`, `DAO-002`, `DAO-005` |
| «Panoramica» | Barra laterale o apertura di un file | Compare il riquadro «Flussi» | «Flussi», «Relazioni», «Linguaggi», «Snodi», «Tecnologie», «Da guardare» | `DAO-003` |
| «Grafo» | Barra laterale | Il grafo mostra i gruppi | Ricerca, «Azzera filtri», flussi, «Direzione», «Profondità», «Relazioni», «Minimappa», «Altro» | `DAO-003`, `DAO-004` |
| «Codice» | Barra laterale | Compare l’elenco dei file | «Cerca un file» | — |
| «Modifiche», «Problemi» | Barra laterale | Compare l’elenco o lo stato vuoto | Apertura di una voce e ritorno | — |
| «Esplorazione» | Barra laterale | Compare la schermata o il motivo del blocco | Richiede un’analisi | — |
| «Motore» | Barra laterale | Compare «Motore e domande» | «Profili IA», «Domanda», «Server MCP» | — |
| «Macchine» | Barra laterale | Compare lo stato delle macchine | Stato senza WSL 2 | — |

## Comandi comuni

| Comando | Gesto | Effetto che resta | Casi |
| --- | --- | --- | --- |
| Barra laterale | Parte ridotta alle icone e si allarga | Resta allargata al riavvio | — |
| Tavolozza | Ctrl+K apre «Digita un comando» | Porta alla schermata scelta | — |
| Secondo avvio | Doppio clic con Daodan già aperto | Una sola finestra | `DAO-006` |

## Percorsi

| Percorso | Errori e ritorni | Casi |
| --- | --- | --- |
| File → «Panoramica» → flusso → «Prova» | File illeggibile | `DAO-003`, `DAO-005` |
| Repository → accesso → analisi → grafo | Indirizzo errato, repository privata, profilo IA assente | `DAO-002` solo per l’indirizzo |
