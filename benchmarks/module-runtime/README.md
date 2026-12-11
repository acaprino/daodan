# Avvio dinamico su tutto il catalogo

Ogni riga corrisponde a un `examples/*/source.json` e al suo commit. La prova clona il progetto in una VM Modal, ricava i piani con la pre-mappa di Daodan e usa Kiri per le verifiche di funzionamento e di avvio. Il progetto può dichiarare più moduli. Per ciascun modulo viene usata la preselezione di Daodan, con le build, le dipendenze e i servizi associati. Gli osservatori eseguono le suite che scoprono per i moduli privi di avvio o rimasti senza verifica in quella corsa.

Il campo `declared_toolchains` conserva i requisiti di versione con i file da cui provengono. La riga conserva le dichiarazioni rilevate, gli avvii tentati, gli esiti delle suite, le versioni effettive e le lacune. Un progetto che non dichiara un’app è comunque misurato. Un checkout fallito, un limite di tempo o un requisito indisponibile producono un esito con la fase e la causa.

Con `approve_network=true`, quando Kiri apre una richiesta per un host pubblico, il benchmark risponde «consenti una volta». Il permesso scade al termine dell’analisi di quel progetto. Una nuova analisi richiede nuovamente il permesso se usa lo stesso host. Il proxy verifica che la destinazione sia pubblica. Il campo `network_decisions` e il report `kiri-host.csv` riportano le decisioni con fase, strumento, host e porta. Con `approve_network=false` si applica la normale gestione delle richieste di Daodan.

Con `memory_gb` ogni container che costruisce, prova e avvia un progetto riceve quei GB, come quando una persona li imposta prima dell’avvio (`commands.set_memory_gb`); vuoto, Daodan dimensiona ogni container dalla memoria libera della VM (`runner.automatic`). La VM di un progetto ha 16 GB: un valore che supera la memoria libera produce la lacuna del container, con la causa. Il file della corsa riporta il valore in `memory_gb`.

## Le CPU dei moduli

Parametro: le CPU su cui girano build, test e avvii dei moduli. Prima: tutte quelle che la macchina mostra (nella VM della misura circa venti, da «using 19 workers» di una build Next.js). Da provare: le quattro di un runner di CI (`javascript.CPUS`, il pin di `runner.build_scripts`), come già i test sotto il registratore.

Regola, scritta prima della misura: sugli otto progetti che a 4 GB avevano un passo chiuso dal kernel o `rustc` chiuso (chakra-ui, heroui, koel, paperless-ngx, umami, halloy, czkawka, lapce), con gli stessi 4 GB, il pin resta se almeno quattro non hanno più un passo chiuso per memoria e nessuno perde un modulo pronto o un test passato rispetto alla misura senza pin (corsa `48639616617` a 12 GB esclusa: lì cambia la memoria). Altrimenti si toglie.

Risultato (corsa `48657302907`, `7cfe1b5c`, 4 GB, pin a quattro CPU; il confronto è con la misura a 4 GB senza pin del catalogo a `117b77a`): cinque degli otto non hanno più un passo chiuso per memoria (heroui, koel, paperless-ngx, halloy, lapce) e nessuno perde un modulo pronto o un test passato; il pin resta. paperless-ngx passa due test, che senza pin non passava nemmeno a 12 GB (corsa `48639616617`). Restano chiuse per memoria, ora dette come `memory_limit_reached`, tre build di un solo processo: `apps/www` di chakra-ui e la radice di umami (build Next.js), `krokiet` di czkawka (`rustc`).

## La memoria dei moduli dalla macchina

Parametro: memoria e CPU del container dei moduli quando la persona non ne imposta. Prima: 4 GB fissi, con quattro CPU. Da provare: la forma che i test sotto il registratore già prendono dalla memoria libera (`javascript.shape`, `runner.automatic`): quattro CPU e 16 GB, o meno CPU a 2,5 GB l'una.

Regola, scritta prima della misura: sugli stessi otto progetti, senza `memory_gb`, la forma automatica resta se almeno due delle tre build ancora chiuse per memoria a 4 GB (`apps/www` di chakra-ui, la radice di umami, `krokiet` di czkawka) non lo sono più e nessun progetto perde un modulo pronto o un test passato rispetto alla corsa `48657302907`. Altrimenti tornano i 4 GB.

Risultato (corsa `48664368662`, `b1a7cc44`, senza `memory_gb`: nella VM da 16 GB la forma è di quattro CPU e 10 GB): due delle tre build non sono più chiuse per memoria (la radice di umami, `krokiet` di czkawka) e nessun progetto perde un modulo pronto o un test passato (umami ne passa uno in più); la forma automatica resta. Resta chiusa a 10 GB la build di `apps/www` di chakra-ui, che a 12 GB senza pin passava, e con lei due avvii dello stesso progetto (`packages/charts`, `packages/cli`).

La causa della build, letta dal suo log della stessa corsa: «Generating static pages using 19 workers», con il pin a quattro CPU attivo. I moduli girano uno alla volta e il driver chiude ogni app prima della successiva (`app.cjs`, `stopApp`): non sono processi rimasti accesi. Next.js 16.4.6, quello del progetto, conta le CPU con `os.cpus()`, che legge quelle della macchina e non l'affinità (`dist/server/config-shared.js` del pacchetto pubblicato); dalla 16.5.0 usa `os.availableParallelism()`, che la rispetta. Un container non nasconde a `os.cpus()` le CPU della macchina, e Node non ha un parametro che lo faccia. Lo script scrive le CPU date al passo e quelle della macchina (`DAODAN-CPUS`, da `nproc` e `nproc --all`) e `memory_limit_reached` le dice entrambe quando la macchina ne mostra di più. La causa dei due avvii non è nota: i loro log finiscono a «Watching source files...».

## Che cosa vede ogni strumento

Misurato nel Kiri reale (corsa `48741325750`, `6f5b48bb`), in un passo con il pin a quattro CPU su una macchina che ne mostra venti:

| Chi conta | Vede |
| --- | --- |
| `nproc` | 4 |
| Python, `os.sched_getaffinity` | 4 |
| Node, `os.availableParallelism()` | 4 |
| `nproc --all` | 20 |
| Python, `os.cpu_count()` | 20 |
| Node, `os.cpus().length` | 20 |

Non misurati nel container: JVM, .NET, Go e Rust, che per la loro documentazione contano l'affinità. Chi tocca il loro esperto li misura qui (AGENTS.md «Regole per versione degli esperti»).

## La regola per versione di Next.js

Parametro: i processi della build di Next.js prima della 16.5.0, che li conta con `os.cpus()`. Prima: quelli della macchina meno uno (19 nella VM della misura). Da provare: la regola per versione dell'esperto Node (`VERSION_RULES` in `daodan/core/preparation/node.py`, AGENTS.md «Regole per versione degli esperti»), che per un modulo con `next` in quell'intervallo imposta `CIRCLE_NODE_TOTAL` alle CPU date al passo più una: la variabile che `dist/server/config-shared.js` legge prima di `os.cpus()`, togliendone una.

Regola, scritta prima della misura: su chakra-ui, senza `memory_gb`, la riga resta se il log della build di `apps/www` dice tanti processi quante le CPU date al passo (`DAODAN-CPUS`) e la build non è più chiusa per memoria, senza che il progetto perda un modulo pronto o un test passato rispetto alla corsa `48664368662`. Altrimenti si toglie, con la sua riga del registro.

Risultato (corsa `48741901576`, `809b0672`, senza `memory_gb`): la build di `apps/www` dice «Generating static pages using 4 workers», finisce le 281 pagine e l'app è pronta; nessun passo del progetto è più chiuso per memoria, nemmeno i due avvii di `packages/charts` e `packages/cli`, che ora hanno la loro lacuna vera (`port_not_declared`: sono build in ascolto, senza porta). I moduli pronti passano da nove a dieci e i due test passati restano; la corsa dura 968 secondi invece di 1257. La riga resta.

## Le app desktop Python

Parametro: i pacchetti di sistema di un'app desktop Python (`DESKTOP["python"]` in `daodan/core/preparation/display.py`) e la prova di «pronta» (`daodan/core/dynamic/window_probe.py`: la prima finestra visibile). Prima: provati solo sugli script di un file dei test, con l'interprete di sistema. Da provare: tre progetti veri del corpus, uno per toolkit, con l'avvio che i riferimenti danno (`examples/*/commands.json`) e la scoperta con il modello: `fluent-m3u8` (PySide6, `python Fluent-M3U8.py`), `pyfa` (wxPython, `uv run python pyfa.py`), `ctk-theme-builder` (CustomTkinter, `ctk-theme-builder`).

Regola, scritta prima della misura. Ogni progetto ha un esito fra tre: pronta con la sua finestra; libreria di sistema mancante, con il nome nel log; altra causa, del progetto (un dato che manca, la rete, un errore suo) o di Daodan.

- Una libreria che manca a due progetti entra nella tabella della famiglia; a uno solo resta una lacuna con la causa.
- La conferma della finestra (una seconda lettura dopo un secondo, senza le finestre che il gestore non governa) entra solo se due progetti risultano pronti con una finestra che non è la loro: uno splash o un dialogo d'errore, dal titolo e dal log.
- La lista resta com'è se nessun progetto la contraddice.

Risultato (corse `48807078262` a `834a60a8` e `48810429330` a `90861107`, con la scoperta):

| Progetto | Esito | Causa |
|---|---|---|
| `ctk-theme-builder` | pronta, finestra «CTk Theme Builder»; `pytest` passa | Il modello conferma lo script dichiarato su `desktop`. Sulla superficie `web` (corsa `48808952550`) `python3-tk` non c'è e i test finiscono con `No module named 'tkinter'`: l'ambiente di Poetry usa l'interprete di sistema. |
| `fluent-m3u8` | libreria di sistema mancante | `ImportError: libdbus-1.so.3` all'import di `PySide6.QtGui` (corsa `48807078262`). Nelle altre due corse il modello dà l'avvio e il controllo delle citazioni lo scarta: in `has` c'è un'etichetta (`starts[0] (desktop)`, `line`), non il testo della riga (`delegated_tasks/commands.py`, «does not hold»). |
| `pyfa` | altra causa, del progetto | `uv` sceglie Python 3.14, per cui wxPython 4.3.1 non ha un pacchetto pronto: la sua build dal sorgente fallisce (`restore_failed`). |

Per la regola: `libdbus-1` manca a un solo progetto e resta una lacuna con la causa (la dice `app_not_started`), finché un secondo progetto Qt non la mostra. Una sola app è pronta, con la sua finestra: la conferma della finestra non entra. La lista resta: `python3-tk` è confermato da `ctk-theme-builder`; le librerie di Qt non sono state raggiunte, perché `fluent-m3u8` si ferma prima.

## Le librerie di sistema

Parametro: le librerie di sistema di un avvio desktop. Prima: una lista per famiglia scritta a mano (`DESKTOP["python"]`, con le librerie del plugin `xcb` di Qt), senza alcun controllo dopo i restore. A `fluent-m3u8` mancava `libdbus-1.so.3`, che `libQt6DBus` chiede e la lista non aveva (corsa `48807078262`). Da provare: la scansione di `daodan/core/preparation/libraries.py`. Dopo i restore, `ldd` dice che cosa chiedono gli oggetti condivisi del progetto e degli ambienti Python e il loader non trova. La tabella `daodan/data/system-libraries.tsv` ne dà i pacchetti, e `apt-get` li installa. La tabella viene dagli indici `Contents` dell'archivio Ubuntu (`noble`, `-updates`, `-security`) e dal loader dell'immagine di Daodan; `.github/workflows/libraries.yml` la ricostruisce ogni settimana. `DESKTOP["python"]` tiene solo Tk e il nome `python`, che nessun oggetto dell'ambiente chiede.

Regola, scritta prima della misura, sui quattro progetti desktop Python del catalogo (`fluent-m3u8`, `normcap`, `pyfa`, `ctk-theme-builder`), con la scoperta:

- La scansione resta se si verificano tre condizioni: nessun progetto si ferma più su una libreria che la tabella conosce; `ctk-theme-builder` resta pronta con la sua finestra; la preparazione di nessun progetto dura più di tre minuti oltre quella delle corse `48807078262` e `48810429330`.
- Una libreria che manca e che la tabella non conosce, o per cui ne conosce più di un pacchetto, resta una lacuna con la causa (la riga `DAODAN-LIBRARIES` del log), finché due progetti non la mostrano. Fra queste ci sono le librerie che arrivano nel percorso del loader solo con `update-alternatives` (`libblas.so.3`), che nessun indice elenca.
- Se la scansione non resta, si toglie e torna la lista, con la regola della sezione precedente.

La scoperta scarta l'avvio di `fluent-m3u8` in due corse su tre (sezione precedente): conta la corsa in cui l'avvio parte.

Risultato (corsa `48852140626` a `a25c5513`, scoperta con `openrouter-sonnet`; la corsa `48835746333` a `4b4a6c7d` con `janura-bench` non decide, il gateway non risponde in tre progetti su quattro):

| Progetto | Esito | Secondi (prima: `48807078262` / `48810429330`) |
|---|---|---|
| `fluent-m3u8` | pronta | 157 (161 / 74) |
| `ctk-theme-builder` | pronta | 132 (185 / 164) |
| `normcap` | `app_not_started`: il test dichiarato esce con 1 (368 passati, 26 falliti, 28 errori), quasi tutti per «No Tesseract binary found!»; Qt6 e PySide6 si caricano | 349 (non misurato) |
| `pyfa` | `restore_failed`, come prima | 227 (349 / 238) |

`fluent-m3u8` non si ferma più su `libdbus-1.so.3` e `ctk-theme-builder` resta pronta; nessuna durata sale di tre minuti. A `normcap` manca un eseguibile di sistema non dichiarato (`tesseract`), non una libreria: `ldd` e la tabella non lo vedono, e resta una lacuna con la causa finché un secondo progetto non mostra lo stesso. Le tre condizioni valgono: la scansione resta. Il modello non è quello della base: la regola delle librerie non dipende dal modello, che qui sceglie solo l'avvio.

## La citazione dei comandi del modello

Parametro: come `SYSTEM` di `daodan/core/delegated_tasks/commands.py` dice il campo `has`, il pezzo della riga citata che il controllo cerca in quella riga. Prima, versione 5 del task («has the text of that line that holds it»). Nella corsa completa a `117b77a4` il controllo scarta 307 comandi in 91 progetti. Fra questi:

- 255 hanno in `has` altro che un pezzo della riga: un'etichetta o un testo che la riga non ha (99), una spiegazione (60), niente (52), il percorso (34), il comando su una riga che non lo scrive (10);
- 43 non hanno parole.

I comandi scartati sono 213 test, per lo più comandi dello strumento (`cargo test` citando `Cargo.toml`), e 94 avvii. Il controllo resta com'è. Da provare: la versione 6, che dice `has` un pezzo della riga copiato carattere per carattere (per un comando dello strumento la riga del manifesto, come `[package]`), il motivo in `why` su ogni comando, e una lacuna al posto di un comando senza parole.

Regola, scritta prima della misura. Il campione sono i quattordici progetti con più scarti nelle quattro parti della corsa che il gateway ha servito senza interruzioni: lldap, antennapod, atuin, navidrome, pdfsam, jellyfin, auto-dark-mode, clash-verge-rev, czkawka, actual, auth0-go, paperless-ngx, quarkus-super-heroes, jasontaylor-cleanarchitecture. Si confrontano due colonne del CSV, `citazioni_scartate` e `comandi_llm`, contro la corsa completa. La versione 6 resta se:

- gli scarti `does not hold` del campione scendono almeno alla metà (da 89);
- i comandi tenuti non scendono di più del 5% (da 113).

I progetti in cui il gateway non risponde si tolgono da entrambe le parti del confronto. Altrimenti si torna alla versione 5.

Risultato (corsa `48853784847` a `a25c5513`, con `openrouter-sonnet`: il gateway Janura era giù). Sul campione gli scarti `does not hold` sono 1 (da 89) e i comandi tenuti 219 (da 113); il modello risponde in tutti i 14 progetti (372 chiamate, nessun retry). I numeri passano la regola, ma la base è stata misurata con `janura-bench` e qui cambiano insieme il prompt e il modello: la versione 6 resta in via provvisoria, e la regola si chiude con una corsa dello stesso campione con `janura-bench`.

## Le immagini che nessuno costruisce

Parametro: l'avvio di un Dockerfile che nessun file del progetto costruisce (né un servizio di Compose né un passo della CI). Prima: Daodan lo costruisce come `docker build -f <file> <sua cartella>`, senza argomenti. Nella corsa completa a `117b77a4` 40 di queste build in 25 progetti falliscono perché un `COPY` nomina un file che la cartella non ha («failed to calculate checksum … not found», `"/.jar"`): il progetto le costruisce con un altro contesto o con argomenti che Daodan non legge (`priorities.md`, P1 n. 1). Da provare: prima della build, il Dockerfile letto da BuildKit (`premap/dockerfile.py`) e i file della cartella; un `COPY` o un `ADD` del contesto con una sorgente che la cartella non ha, o che ne esce, rende l'avvio una lacuna `image_build_unstated` con la riga e la sorgente, e la build non parte.

Regola, scritta prima della misura, su una corsa a `develop` dei 25 progetti (`actual`, `anything-llm`, `beekeeper-studio`, `epic-stack`, `fastapi-forge`, `gin-vue-admin`, `glances`, `gotify`, `huginn`, `kuvasz`, `lapce`, `linkding`, `litestar-fullstack`, `mall`, `mediamtx`, `memos`, `opengym`, `otel-demo`, `petclinic-microservices`, `pocket-id`, `teslamate`, `tilt-example-microservices`, `uptime-kuma`, `vaultwarden`, `wger`) contro la stessa corsa senza il controllo. Il controllo resta se:

- le build fallite per una sorgente del `COPY` assente scendono a zero, e ognuna diventa una lacuna `image_build_unstated`;
- nessuna immagine pronta nella corsa senza il controllo diventa una lacuna;
- i secondi di avvio delle immagini scendono.

Altrimenti si toglie, e l'avvio torna una build che fallisce.

Risultato: da misurare.

## Esecuzione

Il workflow **Modal** in modalità `corpus` esegue build, test e avvii in VM separate. Con `wide=true` e la scoperta LLM, fino a quattro gruppi di trenta progetti possono preparare e verificare le app in parallelo. Ogni gruppo invia a Janura una sola richiesta alla volta. Il limite complessivo è quattro richieste simultanee per corsa. La modalità nativa può usare tutti i gruppi disponibili. `corpus_revision` seleziona un commit nella storia del ramo. Le revisioni precedenti al limite per Janura eseguono la scoperta su un progetto alla volta, con le quattro chiamate interne del lettore originale. Con `only` prova i progetti elencati. `endpoint` sceglie il profilo di `.mukade/endpoints.json` del lettore dei comandi: `janura-bench` (predefinito) o `openrouter-sonnet` (Sonnet attraverso OpenRouter), che chiede `OPENROUTER_API_KEY` nel secret Modal `daodan-llm`; il JSON lo registra in `endpoint`. Un risultato con un altro modello non si confronta con una base misurata con `janura-bench`. I file `kiri-corpus-*.json` sono salvati come artefatti. Il lavoro `corpus-summary` verifica i commit e unisce i risultati in `kiri-corpus.csv`. Ogni riga del riepilogo è pubblicata man mano che termina, con prefisso `KIRI_CASE`.

Per scaricare il CSV durante il benchmark, avvia lo stesso workflow con `run=report` e `corpus_run` uguale all’ID della corsa. L’artefatto riporta i risultati dei gruppi già caricati e contrassegna gli altri progetti con `in_attesa`. Con `supplement_run` include anche i progetti misurati da una seconda corsa sullo stesso commit con la stessa politica di rete. Per i progetti misurati da entrambe, usa il risultato della prima corsa e li elenca nel JSON.

Per ripetere una parte direttamente su Modal.

```sh
modal run benchmarks/module-runtime/modal_corpus.py --out kiri-corpus-0.json --shard 0 --shards 8
modal run benchmarks/module-runtime/modal_corpus.py --out smoke.json --only solid-hackernews,spring-petclinic
```

Il risultato del catalogo è completo quando gli artefatti contengono una sola riga per ciascun progetto, con il commit corrispondente alla fonte. Un avvio conta come riuscito quando il modulo ha esito `ready`. La misura conserva a parte i progetti senza avvio dichiarato e quelli bloccati, con la causa.

Nel CSV `avvii_tentati` conta i moduli per cui Kiri ha preso in carico il comando. Un test fallito può fermare il modulo prima che il processo parta. Il riepilogo JSON conta per progetto sia le lacune della pre-mappa quando manca un avvio atteso, sia quelle di esecuzione quando Kiri ha preso in carico almeno un modulo e nessuno è pronto. Uno stesso progetto può presentare più lacune.

## Verifica con il modello

Con `discovery=true` Kiri prepara l’ingresso del box di produzione `commands` dalla pre-mappa e dal grafo dei moduli. Un processo Modal separato legge lo stesso commit con Secretlint e Mukade sul profilo di benchmark. Il modello riceve solo le fonti della sua analisi. Il confronto con `commands.json` avviene dopo la risposta.

Il runner mantiene gli avvii già selezionati. In una directory senza avvio seleziona la prima proposta con directory e argomenti identici a una dichiarazione del catalogo. In una directory con un avvio dichiarato senza superficie seleziona al suo posto la proposta con le stesse parole che gli dà la superficie scritta nel catalogo: come la persona che sceglie l’alternativa nell’App. Il CSV riporta gli avvii nativi, lo stato del modello, le sue proposte e quante sono state selezionate. Il JSON conserva anche le citazioni, i test proposti e i motivi degli scarti.

Nel log, le righe `KIRI_PHASE` distinguono la scoperta, l’attesa del lettore del gruppo (`waiting_for_model`), l’inferenza e le verifiche. Il lettore dispone di 30 minuti per la scoperta assistita, con un timeout di 300 secondi per richiesta. Alla scadenza interrompe l’eventuale chiamata, controlla le citazioni delle risposte raccolte e segnala `inference_budget_exhausted` se ha interrotto la lettura. Modal riserva due minuti per restituire il risultato. Il runner lo attende fino a 32 minuti e 30 secondi dall’invio. Anche la scoperta nella VM e le verifiche successive hanno ciascuna un limite di 30 minuti.

Il report conserva lo stato della box e indica in `completezza_llm` le risposte parziali anche quando la box ha proseguito. `errori_llm` riporta i timeout del client o del lavoro Modal. Il JSON conserva il profilo e i tempi delle chiamate. Nel CSV, `chiamate_llm` conta le richieste logiche di scoperta e `risposte_llm` quelle per cui Daodan ha ottenuto una risposta JSON utilizzabile dopo il controllo dello schema. La verifica delle citazioni e la selezione degli avvii avvengono successivamente.

La scoperta dei comandi può ripetere una richiesta di sola lettura dopo un timeout, un errore di trasporto o una risposta HTTP 408, 409, 429 o 5xx. Attende 2–5 secondi e fa al massimo due tentativi complessivi, anche se la causa cambia. Il log `KIRI_LLM_REQUEST` registra il retry e il JSON conserva il numero di tentativi per chiamata. Il CSV riporta quanti retry sono stati eseguiti e quante risposte sono arrivate dopo un retry. Se anche il secondo tentativo fallisce per una di quelle cause, il gateway è giù: la scoperta non manda altre chiamate. Il log registra l’evento `unreachable`, il JSON la causa in `gateway.unreachable`, il CSV in `gateway_irraggiungibile`. Il riepilogo conta questi progetti in `progetti_gateway_irraggiungibile`, separati dagli errori del modello. Nella corsa completa a `117b77a4` il gateway non ha risposto in 77 progetti, tutti nelle quattro parti più tarde. Sui suoi dati, fermarsi dopo la prima chiamata fallita due volte avrebbe tolto 11.811 secondi di chiamate in 42 progetti, senza perdere una risposta.

Il CSV riporta anche, per progetto, i comandi del modello tenuti (`comandi_llm`) e quelli scartati perché la riga citata non contiene `has` (`citazioni_scartate`).

Nel riepilogo JSON, `progetti_con_chiamate_misurate` indica quanti progetti contribuiscono ai totali `chiamate_llm` e `risposte_llm`. In `progetti_per_errore_llm` ogni causa conta una volta per progetto. Uno stesso progetto può aver incontrato più cause.
