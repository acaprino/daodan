# Daodan · AUAT Windows

## Scegli l’ambiente

**Ogni caso AUAT si esegue a mano, come farebbe una persona, sul desktop della Google VM.** Verifica lo stato delle [macchine del progetto](#macchine-del-progetto) con la skill `windows-vm`. Se l’utente ha indicato un ambiente per questa esecuzione, verifica che sia utilizzabile e usa quello. Se è inadatto o non verificabile, segnala il blocco senza sostituirlo.

Se l’utente non ha indicato l’ambiente, usa il selettore a scelta singola dell’harness. Offri le macchine con desktop interattivo che risultano da `machines desktop --status`, con il loro stato, e **Annulla** anche quando c’è una sola opzione. Se manca il selettore, usa un elenco numerato. Se nessun ambiente è idoneo, segnala il blocco. Attendi la scelta prima di accedere alla VM o accenderla. Se l’utente annulla, fermati. Per un avvio a pagamento verifica anche l’autorizzazione alla spesa.

AWS e GitHub Actions non sono configurati per l’AUAT di questo progetto. I controlli automatici della CI restano separati e non contano come casi eseguiti.

## Prepara Daodan

1. Sulla VM scarica `Daodan-<versione>-windows-x64.zip` dalle [Releases](https://github.com/acaprino/daodan/releases), estrai la cartella, apri `Daodan.exe` e annota la versione. Git deve essere nel `PATH`. Il lavoro di `develop` si prova con la pre-release `dev-<commit>`, se esiste. Se la modifica non è in nessuna delle due, il caso è bloccato.
2. Scarica la mappa pubblica [robot-shop.daodan](../../examples/robot-shop/robot-shop.daodan). Basta ai casi che leggono una mappa già pronta.
3. Per il file illeggibile salva una riga di testo con Blocco note e chiamala `auat-non-valido.daodan`.

Daodan apre una sola finestra alla volta. Se il server non risponde, il registro è in `%APPDATA%\dev.daodan.desktop\server.log`.

## Limiti

- Una nuova analisi richiede un profilo IA e i passi in contenitore richiedono WSL 2. La VM non offre nessuno dei due: questi casi risultano bloccati, non falliti, finché l’utente non autorizza un profilo di prova e una macchina adatta.
- Usa soltanto repository e mappe pubbliche. Niente chiavi, credenziali o mappe di progetti privati sulla VM.
- Chiudere la finestra ferma il server, ma un’analisi già avviata continua fino alla fine. Aspetta che termini prima di chiudere la sessione.

## Prova interattiva

L’[agente AUAT](../../.claude/agents/auat.md) legge i Gherkin pertinenti nel [playbook](../../qa/auat/playbook/) e segue la [skill per il PC remoto](../../.claude/skills/windows-vm/SKILL.md). Nella finestra reale esegui le azioni con mouse e tastiera, osservando il risultato dopo ogni gesto. La [mappa dell’interfaccia](../../qa/auat/ui-map.md) elenca schermate, comandi, casi e coperture mancanti.

Usa Daodan per creare le condizioni richieste dal `Contesto` e dai passi `Dato`. Verificale a schermo. Esegui l’azione (`Quando`) e confronta il risultato visibile con quello atteso (`Allora`). Se manca uno scenario, segnala la lacuna nel verbale. Scrivi nuovi Gherkin solo su richiesta di estendere la copertura.

Registra per ID i gesti, il risultato atteso, quello osservato e le schermate in una nuova cartella `qa/auat/engine/runs/<data-ora>-interactive/`, esclusa da Git. Se manca un prerequisito, indica il blocco e il punto raggiunto.

## Scrivi i casi

Ogni area ha un file `.feature` in `qa/auat/playbook/`, con `# language: it` sulla prima riga. I codici sono unici e stabili: un caso esistente conserva il suo.

| File | Codici | Copertura |
| --- | --- | --- |
| `smoke` | `DAO-001`–`099` | Avvio e percorso essenziale |
| `ui-quality` | `DAO-101`–`199` | Resa, testi tagliati, temi, dimensioni della finestra |
| `navigation-ux` | `DAO-201`–`299` | Viste, ritorno, annullamento, Esc, tastiera |
| `controls-forms` | `DAO-301`–`399` | Comandi, campi, errori, doppio clic |
| `journeys` | `DAO-401`–`499` | Percorsi completi con verifica finale |
| Un file per dominio | da `DAO-501` | Funzioni proprie dell’app |

- Comincia con `Dato` (vale anche il `Contesto`), includi `Quando` e termina con `Allora`.
- Metti un’azione o un controllo in ogni frase. Cita le etichette come appaiono a schermo, senza selettori, attese o codice.
- Scegli un risultato che resti dopo una riapertura o da un’altra vista. Un avviso temporaneo non basta.
- Nei passi non usare tabelle o blocchi di testo. Gli `Esempi` di uno `Schema dello scenario` sono ammessi.
- Aggiorna la mappa dell’interfaccia insieme ai casi.

Controlla la sintassi senza eseguire alcuna prova:

```sh
npm ci --prefix qa/auat/engine --ignore-scripts
node qa/auat/engine/auat.mjs inventory
```

## Macchine del progetto

Se manca il file privato `qa/auat/machines.env`, copialo da [machines.env.example](../../qa/auat/machines.env.example). Imposta `VM_WINDOWS_ENABLED=GOOGLE` e indica progetto, zona e nome della VM. Il file è escluso da Git. In sua assenza aggiungi `--env` per leggere solo le variabili `AUAT_VM_WINDOWS_*` del progetto.

Solo nel file privato puoi indicare un account già autenticato in gcloud con `VM_WINDOWS_GOOGLE_ACCOUNT` e lasciare vuota `VM_WINDOWS_GOOGLE_CHIAVE`. In cloud usa la chiave del progetto.

Esegui `node qa/auat/engine/auat.mjs machines desktop --status` per controllare la VM senza avviarla.
