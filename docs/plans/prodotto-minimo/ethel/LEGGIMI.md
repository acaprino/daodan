# Archivio del carico iniziale di Daodan in Ethel

L’avanzamento è in [ciclo/registro.json](../ciclo/registro.json). Il file di carico fotografa il piano iniziale.
La procedura seguente serve solo se il proprietario chiede esplicitamente di ricreare la copia in Ethel.

Per caricarlo: collega Ethel a Claude, apri una sessione nuova e scrivi «Carica in Ethel `docs/plans/prodotto-minimo/ethel/ethel-load.json` seguendo `docs/plans/prodotto-minimo/ethel/LEGGIMI.md`».

Il collegamento si aggiunge in Claude da Impostazioni, Connettori, «Aggiungi connettore personalizzato», con l'indirizzo del tuo server Ethel seguito da `/mcp`. Una sessione legge i connettori quando parte: per questo serve una sessione nuova.

## Che cosa c'è nel file

`ethel-load.json` contiene 140 voci, pronte per un solo progetto «Daodan».

| Tipo | Quante | Titolo | Esempio |
| --- | --- | --- | --- |
| Attività | 110 | Numero di sequenza, codice, titolo breve | `19 · D03.2 Riconoscimento nei moduli corretti` |
| Sotto-attività di D03.2 | 7 | Numero con una lettera | `19a · D03.2a Prima verifica: uv, Docker Compose, MkDocs, Zensical` |
| Decisioni tue | 23 | Sigla della deep review | `DR-D07 · Decidere: pnpm, Yarn e Bun` |

Tre voci nascono già completate: D03.1, D04.1 e DR-D12.

Ogni voce ha: titolo, note, priorità, etichette, passi, allegati e, per le 72 attività del foglio Jira, un commento con la scheda originale.

## Come si carica

1. Leggere i posti con `list_places` e trovare il progetto «Daodan». Se non c'è, chiedere prima di crearlo.
2. Leggere le attività del vecchio progetto, mostrarne il numero e le prime cinque, e aspettare il tuo sì prima di cancellarle. Salvare gli identificativi cancellati in un file: `restore_task` le riporta indietro una per una.
3. Creare le 140 voci nell'ordine del file con `create_task`: `title`, `notes`, `priority`, `tags` e il progetto come `placement`.
4. Per ogni voce aggiungere i passi con `add_subtask`, gli allegati con `add_attachment` (sono link), il commento con `add_comment`, e chiudere con `complete_task` quelle che hanno `done: true`.
5. Rileggere il progetto: devono esserci 140 voci, di cui 3 completate. Controllarne tre a caso contro il file.

Sono circa 770 chiamate: 140 voci, 271 passi, 288 allegati, 72 commenti. Per un carico più leggero bastano voci e passi, 411 chiamate: le note contengono già i file da leggere e il link al piano.

## Come sono mappati i campi

| Nel piano | In Ethel |
| --- | --- |
| Numero di sequenza e codice | Inizio del titolo, così l'elenco si ordina da solo |
| Wave, area, funzione | Etichette |
| Dipendenze («Viene dopo», «Sblocca») | Nelle note, perché Ethel non ha un campo per le dipendenze. L'etichetta `pronta` dice che cosa si può lanciare |
| Contesto e prompt | Note |
| Criterio «Fatto quando» | Passi, uno per punto |
| File da leggere e link al piano | Allegati (link) e note |
| Scheda del foglio Jira | Commento |
| Stato | `done` per le chiuse, etichetta `in-corso` per quelle avviate |

Priorità: 1 per ciò che si può lanciare oggi o è in corso, 2 per il resto di W0–W2, 3 per W3–W5, 4 per ciò che viene dopo il prodotto minimo.

## Etichette

| Gruppo | Etichette |
| --- | --- |
| Modulo | Le 27 del foglio Jira, uguali, più `daodan-mvp`, `daodan-mappa-flusso`, `daodan-whitehat`, `daodan-metagrafo` |
| Wave | `w0` … `w11` |
| Funzione | `misura`, `correzione`, `verifica`, `rilascio`, `decisione`, `estensione` |
| Perimetro | `perimetro-mvp`, `dopo-mvp` |
| Stato | `pronta`, `in-corso` |
| Che cosa chiede | `decisione-tua`, `modal`, `modal-su-richiesta` |
| Origine | `nuova`, `deep-review`, `sotto-attivita`, `intake` |

Quando chiudi un'attività, l'etichetta `pronta` va messa su quelle che sblocca: il campo «SBLOCCA» nelle note dice quali.

## Limiti da sapere prima

- Ethel non ha uno strumento per cancellare un progetto né per creare sezioni: il vecchio progetto si svuota e si riusa, e le wave sono etichette.
- Ethel tiene gli ultimi 50 annullamenti per dieci minuti. Un carico di 140 voci non si annulla in blocco: si torna indietro cancellando le voci create.
- Un passo ha solo il titolo. Per questo le sotto-attività di D03.2 sono voci a parte.
- Le note più lunghe arrivano a circa 6.300 caratteri. Non so se Ethel ha un limite: la prima voce lunga lo dice.
- I link ai file puntano al ramo `develop` di `acaprino/daodan`, che è privato: si aprono solo con il tuo accesso a GitHub.
- Il file è stato generato il 20 dicembre 2026 sul commit `4bb14d02`. Non è stato caricato nulla: la sessione che l'ha scritto non aveva il collegamento a Ethel.
