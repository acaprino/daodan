# Sicurezza dei pacchetti di esempio Daodan

**3 dicembre 2026 · 235 pacchetti verificati.** Il rischio con l’impatto maggiore riguarda l’apertura di un esempio quando Daodan conserva già il lavoro locale sullo stesso repository. In due schede di accompagnamento sono presenti password di esempio in chiaro. [Risultati per pacchetto](results.csv)

## Rilievi e correzioni

| Priorità | Dove | Riscontro | Correzione proposta |
|---|---|---|---|
| Alta · integrità del lavoro locale | Comando **Apri**, comune ai 235 esempi | Il lettore sceglie la destinazione in base al proprietario e al nome del repository. Se il relativo file di progetto esiste, la copia lo sostituisce senza confronto della cronologia né conferma di sovrascrittura. Si possono perdere revisioni, scelte e permessi locali. I 235 esempi hanno destinazioni distinte tra loro. | Aprire il file ricevuto in una copia isolata. Rendere esplicita la sostituzione di un progetto esistente e conservarne una copia recuperabile. |
| Bassa · credenziali di esempio | **Hoppscotch**, **Voting App** · `URI_PASSWORD` | `expected.json` contiene un URI PostgreSQL con utente e password in chiaro. Ogni URI coincide con il sorgente alla revisione dichiarata. Hoppscotch punta a localhost, Voting App al servizio interno `db`. Nessun URI con password è emerso dalle tabelle dei 235 file binari. | Nelle schede e nei dati derivati sostituire le credenziali con segnaposto, mantenendo host, ruolo della connessione e citazione del sorgente. |
| Bassa · dati ambigui | **HeroUI** · `DUPLICATE_KEY` | In `graph.json` la chiave `localStorage/heroui-theme` compare due volte. Solo la descrizione `holds` cambia. Il lettore Python conserva la seconda versione. | Unificare le descrizioni e intercettare le chiavi duplicate prima del confezionamento. |
| Bassa · tracciabilità | **IceCubesApp** · `GRAPH_DRIFT` | Il pacchetto cita la riga 54 per la chiamata dall’estensione Safari. Il JSON cita la 55. Al commit fissato la 54 chiude un blocco e la chiamata inizia alla 55. Cambia anche il riferimento a quel collegamento nel passo del flusso. | Rigenerare il pacchetto dal riferimento corretto e confrontare il grafo risultante. |
| Informativa · comandi documentati | **CTFd**, **LocalSend**, **Plausible**, **Polar** · `COMMAND_ROOT` | 17 comandi nei JSON citano directory assolute del container, rispettivamente 5, 1, 4 e 7. Le tabelle eseguibili dei quattro pacchetti sono vuote. | Conservare il contesto del container quando si riutilizzano questi esempi. |

Per il primo rilievo sono stati letti la scelta della destinazione, la copia e il testo mostrato all’apertura. La review ha aperto i database in sola lettura. [Scelta della destinazione](https://github.com/acaprino/daodan/blob/cefe516469a3f586c23c1a7b157b97b008ee3b9b/daodan/core/app.py#L720) · [Sostituzione del file](https://github.com/acaprino/daodan/blob/cefe516469a3f586c23c1a7b157b97b008ee3b9b/daodan/core/project_file.py#L991) · [Interfaccia di apertura](https://github.com/acaprino/daodan/blob/cefe516469a3f586c23c1a7b157b97b008ee3b9b/viewer/app/project-screen.tsx#L137)

Le due stringhe di connessione provengono dai progetti di esempio. La review ha verificato la corrispondenza testuale, senza tentare accessi. [Hoppscotch, ambiente di sviluppo](https://github.com/hoppscotch/hoppscotch/blob/55908a76a1d0555c9bbb5d74244c14173df95b06/devenv.nix#L43) · [Voting App, servizio dei risultati](https://github.com/dockersamples/example-voting-app/blob/63e9150ca17af4ed05880d4245e486481f73fcb4/result/server.js#L21)

La doppia chiave e la citazione di Safari sono verificabili nei rispettivi riferimenti. [HeroUI, prima definizione](https://github.com/acaprino/daodan/blob/cefe516469a3f586c23c1a7b157b97b008ee3b9b/examples/heroui/graph.json#L249) · [IceCubesApp, riferimento](https://github.com/acaprino/daodan/blob/cefe516469a3f586c23c1a7b157b97b008ee3b9b/examples/icecubesapp/system.json#L400) · [IceCubesApp, chiamata nel sorgente](https://github.com/Dimillian/IceCubesApp/blob/98098b9c4b5928f89f338203193c2bf40ab7f38c/IceCubesActionExtension/ActionRequestHandler.swift#L55)

## Copertura

I 209 pacchetti pubblicati provengono dal commit `cefe516469a3f586c23c1a7b157b97b008ee3b9b` di `develop`, verificato sul remoto. Altri 26 esistevano solo nel workspace. Complessivamente sono stati letti 193.310.720 byte di pacchetti e 1.176 JSON associati. Il CSV riporta provenienza, commit dichiarato, SHA-256 del binario e impronta cumulativa dei JSON per ogni progetto. Il confronto con le copie locali dei pacchetti già pubblicati ha trovato binari identici. Ventisei JSON locali meno recenti di 21 progetti sono stati controllati separatamente per segreti e chiavi duplicate. In essi ricorre lo stesso URI di Voting App.

| Controllo | Esito |
|---|---|
| Formato e integrità | 235/235 riconosciuti dal lettore Daodan. Schema identico al DDL atteso, integrità SQLite completa, chiavi esterne e invarianti delle revisioni verificate. Zero pagine libere e zero byte oltre la dimensione dichiarata. |
| Stato e permessi incorporati | 235/235 con una revisione di riferimento. Zero comandi salvati, selezioni di esecuzione, decisioni di rete, record tecnici, modifiche manuali o conflitti. I JSON descrivono 8.644 comandi. |
| Provenienza e percorsi | 235/235 con URL GitHub HTTPS e commit coerenti con le schede. Nessun percorso assoluto, di risalita o riservato nei localizzatori delle prove e nei percorsi identitari dei file. |
| Corrispondenza dei grafi | 234/235 riproducono gli oggetti dei riferimenti con il generatore Daodan. Il confronto conserva la distinzione file/directory registrata nel pacchetto e considera i vecchi prefissi dei 51 casi rinominati. La differenza residua è quella di IceCubesApp. |
| Ricerca di segreti | Gitleaks 8.30.1 ha esaminato JSON, righe logiche di tutte le tabelle e sequenze ASCII stampabili nel file fisico. Tutti i 13 segnali automatici sono stati riclassificati leggendo il campo d’origine. Un controllo separato degli URI ha rilevato le due password documentate sopra. |

I 13 segnali di Gitleaks si ripartiscono in quattro nomi di variabili d’ambiente in Apache Answer, DocuSeal, GeoLibre e SaaSKit Deno, sette occorrenze di percorsi in Hono, JasonTaylor CleanArchitecture, LLDAP e NetBox, la dicitura Prometheus/Grafana in Flower e l’indirizzo di una metrica in Petclinic Microservices. Le coordinate sono nella colonna `signal_locations`. Il rapporto omette i valori sensibili.

La valutazione riguarda i file distribuiti e il percorso di apertura in Daodan. I conteggi dei segreti dipendono dalle regole e dai formati controllati. I risultati non attestano la sicurezza del codice, delle dipendenze o delle installazioni dei 235 progetti a monte.

## Riesecuzione

Da un checkout fidato di Daodan, usare Python 3.13 o successivo con le dipendenze del lettore installate e Gitleaks 8.30.1 nel PATH. Il primo argomento è uno snapshot fidato di Daodan con `daodan/`, `tests/references/` ed `examples/`. Il secondo è un CSV in una directory esistente con spazio sufficiente per un caso alla volta. Gli argomenti successivi limitano la scansione ai nomi di caso indicati. Con uno snapshot misto, un file facoltativo `audit-snapshot.json` nella radice elenca in `local` i nomi delle aggiunte locali. Per confrontare una riesecuzione con questa misura, verificare entrambe le impronte del caso nel CSV.

```powershell
python -B benchmarks/package-security/audit.py . risultati-sicurezza.csv
```

Il controllo termina con errore se il lettore o lo scanner falliscono. Un’esecuzione completata produce i risultati anche in presenza di rilievi. Le colonne `checks_to_review` e `signal_locations` indicano rispettivamente le anomalie da valutare e le corrispondenze dello scanner. Il rischio comune al comando **Apri** è documentato sopra per tutti i casi. [Controlli SQLite](https://www.sqlite.org/pragma.html#pragma_integrity_check) · [Gitleaks](https://github.com/gitleaks/gitleaks)
