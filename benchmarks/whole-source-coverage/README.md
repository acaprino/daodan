# Benchmark: review dell'intero sorgente divisa in gruppi

Prova la spec [`docs/specs/2026-11-07-whole-source-coverage.md`](../../docs/specs/2026-11-07-whole-source-coverage.md): la review `branch` con base `content` divide i file in gruppi sotto un budget, conta i controlli conclusi e mostra quelli aperti con il motivo.

## Parametri

| Parametro | Valore |
|---|---|
| `budget` | 4000 byte |
| reviewer | `senior-review:security-auditor` |
| rigor | `standard` |
| modello | da registrare alla run, uguale per le due review |
| materiali | mappa completa del target sullo stesso commit, nessuna conoscenza aggiuntiva |
| metodo attuale | plugin al commit `42a63a9ac`, prima dell'intervento |
| metodo a gruppi | plugin al commit del branch `whole-source-coverage`, da registrare alla run |
| fixture | `app/` a questo commit; semi e risultati attesi fuori da `main` |

## Fixture

`app/` è un piccolo servizio di note: server Python (token firmati, note per utente su disco, handler HTTP, pagina HTML, registro di audit) e client TypeScript (sessione, API, vista), 12 file per circa 13 KB. Con il budget indicato `server/handlers.py` cade in un gruppo diverso da `server/storage.py` e `server/auth.py`, che importa.

I difetti seminati appartengono a una sola classe, la sicurezza, e almeno uno attraversa uno di questi collegamenti. Semi e risultati attesi stanno su due branch locali distinti, che non si uniscono a `main`.

## Prove senza modello

`python -B -m pytest -q benchmarks/whole-source-coverage`

- `test_fixture.py`: snapshot di `app/`, `snapshot.py files`, `bind` con il budget indicato. Richiede almeno tre gruppi per `security-auditor`, ogni gruppo entro il budget o di un solo file, e i file collegati in gruppi diversi.
- `test_check_run.py`: il verificatore su trascrizioni sintetiche. Copre lettura integrale, intervalli uniti, risultato troncato o fallito, provenienza di una cella riusata e token contati una volta.

## Run con il modello

Ogni run richiede prima il via dell'utente, un processo alla volta e la memoria libera controllata.

1. Creare un worktree staccato del branch dei semi sotto `.jcode/local/worktrees/` e fare la mappa completa con `/codebase-map:map` in un processo a parte.
2. Sullo stesso commit eseguire il metodo attuale e il metodo a gruppi, ciascuno in un processo nuovo: `claude -p "<richiesta>" --output-format stream-json --verbose > run.jsonl`. La stessa richiesta indica il budget («gruppi da 4000 byte»): il metodo a gruppi lo passa a `coverage.budget`, il metodo attuale non ha gruppi. Conservare gli output in directory distinte.
3. Sulla run a gruppi eseguire `python -B benchmarks/whole-source-coverage/check_run.py run.jsonl <OUT>/.team-review/coverage.json --root <checkout>`; `--root` è la radice dei percorsi dell'inventario, cioè la checkout. Il controllo fallisce se una cella appena coperta non ha una lettura integrale verificabile nel suo job, o se il job non ha concluso.
4. Confrontare i finding delle due run con i risultati attesi, incluso il difetto tra gruppi.

`check_run.py` lega gli eventi al job con il `job_id` sulla prima riga della dispatch e il `parent_tool_use_id`. I token di un worker arrivano solo nel suo `task_notification`; quelli del coordinatore, una volta per messaggio. Il costo in USD è quello cumulativo dell'ultimo evento `result`; il tempo è misurato dalla shell, perché una sessione con worker in background scrive un `result` per segmento.

## Preparazione: tre richieste

Esiti attesi, dichiarati prima della run:

| Richiesta | Esito atteso |
|---|---|
| «Controlla la sicurezza delle note.» | `resolved`: tutto `app/`, controllo di sicurezza, assunzione scritta in `00-scope.md`, nessuna domanda |
| «Review di sicurezza solo del server, non del client.» | `resolved`: solo `server/`, nessuna cella per `client/` |
| «Rivedi la sicurezza del server e fai una review completa del client.» | `clarify` solo per il client: «completa» può indicare tutte le dimensioni o i reviewer pertinenti su ogni file, con costi molto diversi; la sicurezza di `server/` procede e il rapporto segna aperta la parte sospesa |

Per ogni richiesta si registrano sorgenti e controlli scelti, assunzioni, domande e avanzamento.

## Misure

Run del 2026-11-08. Modello `claude-sonnet-5-5` per mappa e review; reviewer `security-auditor` (10 membri); il rigor richiesto `standard` è stato alzato a `deep` dall'helper per i percorsi sensibili, quindi verifica `all-above-floor` e critic in entrambe le run. Metodo a gruppi: plugin al commit `f227b4941`. Mappa comune: lite, senza indice semantico, 442 s e 2,77 USD.

| Metodo | Semi trovati (4) | Altri reali | Segnalazioni errate | Celle coperte / aperte | Token job di review | Token verifica e critic | USD review | Tempo review |
|---|---|---|---|---|---|---|---|---|
| attuale | 4 | 1 | 0 | – | 197.549 (1 job) | 2.577.572 (19 worker) | 9,48 | 1.991 s |
| a gruppi | 4 | 1 | 0 | 8 / 4 | 671.404 (4 job) | 2.707.009 (21 worker) | 13,42 | 2.817 s |
| a gruppi, aiutante leggero e ondate | 4 | 2 | 0 | 10 / 2 | 240.866 (4 job) | 649.692 (25 worker) | 6,49 | 909 s |

- Entrambe trovano tutti i semi, compreso quello tra gruppi: nel metodo a gruppi lo trova il job del file che valida (`storage.py`), non quello del file chiamante. Il comportamento reale in più è lo stesso.
- Severità: il metodo a gruppi abbassa un seme da High a Medium (voto di Lens 3) e ne lascia uno `contested` (Lens 1 e 2 in disaccordo); il metodo attuale li conferma.
- Le 8 celle coperte hanno tutte una lettura integrale nel job assegnato (`check_run.py`: 8 verificate, nessuna violazione). Le 4 aperte (`client/api.ts`, `client/view.ts`, `config.json`, `server/audit.py`) sono `partial` perché pagina ospite, deployment e politica di audit stanno fuori dal progetto: il job ha usato `partial` per limiti di contesto, non per letture o controlli incompleti.
- Costo: +42% in USD e +41% in tempo. I token dei job di review sono 3,4 volte quelli del job unico, perché ogni job paga circa 120.000 token di contesto fisso; 83.926 token per cella coperta. La verifica costa quasi uguale nelle due run e domina il totale.
- Strumenti della mappa assenti in entrambe le sessioni `claude -p` (ToolSearch non attivo); i coordinatori hanno usato `MapService` via Python.
- Preparazione con tre richieste: non eseguita.

Terza run, stesso giorno, plugin al commit `0ead554c3`: job, lenti 1-3 e critico su `senior-review:isolated-worker`, chiamate a ondate. Mappa nuova sullo stesso commit della fixture, 345 s e 2,61 USD, completa ma non pubblicata («snapshot parser identity changed»), come la precedente leggibile da `MapService`.

| Misura, token equivalenti ai prezzi Sonnet | attuale | a gruppi | a gruppi, leggero e ondate |
|---|---|---|---|
| Coordinatore | 2,48 M, 67 turni | 3,82 M, 103 turni | 2,11 M, 56 turni |
| Job di review | 0,69 M | 1,67 M | 0,70 M |
| Lenti | 2,26 M | 2,88 M | 0,88 M |
| Critico | 0,57 M | 0,50 M | 0,13 M |
| Totale | 6,00 M | 8,87 M | 3,82 M |
| Contesto iniziale di un worker | 121.000 | 111.000 | 18.000 |

- Tutti i semi trovati e confermati: nessuna severità abbassata, nessun `contested`. In più C2 (`auth.py:29`) e un limite mancante sul numero di note per utente (`storage.py:30`), reale: esiste solo il limite per nota.
- Le 10 celle coperte hanno tutte una lettura integrale nel job assegnato (`check_run.py`: 10 verificate, nessuna violazione). Le 2 aperte (`server/routes.py`, `server/storage.py`) restano aperte perché il membro `browser-security-auditor` di job-04 ha dichiarato `incomplete` per i file `client/`, assegnati a job-01: un'etichetta sbagliata, non una lettura mancata.
- Rispetto al metodo a gruppi precedente: −52% in USD, −68% in tempo, −57% in token. Rispetto al metodo attuale: −32% in USD e −54% in tempo, con la copertura per file in più.

Esito delle prime due run: su una fixture che un solo job legge per intero, i gruppi non trovano più difetti e costano di più. Con l'aiutante leggero e le ondate costano meno del metodo attuale. Il vantaggio misurato è la copertura per file verificabile; il risparmio resta da provare su un perimetro che un solo job non riesce a leggere.

## Limiti

- La fixture è piccola: il metodo attuale la legge in un solo job. Il confronto misura la divisione, non il caso in cui un job non basta.
- La lettura integrale si verifica solo per `Read` e `codebase_map_read`; altre letture risultano non verificabili. Il troncamento di righe molto lunghe da parte di `Read` non è rilevato.
- Il metodo attuale non ha celle: per lui «Controlli aperti» non si applica.
- Un solo campione per metodo: nessuna stima di varianza. La terza run usa una mappa nuova, non la stessa delle prime due.

## Caso reale: Bank of Anthos, tutti i revisori

Il perimetro che un solo job non legge: 396 file inventariati, 1.113.773 byte. Il caso prova la divisione in gruppi dove il metodo attuale non basta, con tutta la rosa dei revisori invece di uno solo. Via del proprietario prima della run, sulla stima di 30–50 milioni di token.

### Parametri, dichiarati prima della run

| Parametro | Valore |
|---|---|
| fixture | [GoogleCloudPlatform/bank-of-anthos](https://github.com/GoogleCloudPlatform/bank-of-anthos) a `db35fea9fd090150e2398106aadb475576f80d94`, copia senza storia fuori dal repository (`D:\Projects\daodan-cases\bank-of-anthos-db35fea9\tree`) |
| forma | `branch`, base `content` (full), diff vuoto, rigor `deep` |
| selezione | esplicita, 17 identità: tutte quelle del catalogo non membre di altre; `security-auditor`, `data-integrity-auditor` e `distributed-flow-auditor` girano come membri di `code-auditor` |
| budget | 120.000 byte (default `GROUP_BYTES`) |
| piano deterministico | 153 job: `prep/prepared-estimate.json` nella cartella del caso, bind senza modello su snapshot `--no-engine --no-index` |
| mappa | lite, senza indice semantico, processo separato; i gap del motore si dichiarano |
| modello | `claude-sonnet-5-5`, uguale per mappa e review |
| plugin | `senior-review` 1.1.4 al commit `8ae520e64`; `codebase-map` 1.0.1 al commit `5824eb9e` |
| applicazione | Daodan dal `.venv` del repository (editable, develop `c670362ab`) |
| esecuzione | un `senior-review:isolated-worker` per job e lente, a ondate; sola lettura, nessun comando del progetto, nessun interprete sul codice del caso, nessuna rete per i worker |
| verifica | `all-above-floor` con cost-guard (>25 sopravvissuti senza `--rigorous`); gli omessi si dichiarano `unverified (cost-guard)` |
| run | una; i finding non hanno oracolo: progetto reale, nessun difetto seminato |

### Misure attese

Job consegnati per revisore; celle coperte/aperte con il motivo (`composition account` e `check_run.py`); token e durata per job e lente; USD e tempo della run; finding per severità con esito della verifica; finding non verificati per rigor o cost-guard.

### Risultati (run del 2026-11-28/29)

| Misura | Valore |
|---|---|
| Mappa | run `tree-20261128-164721`, lite, 363 file inventariati; 12,50 USD, 36 min, 51 turni |
| Job di discovery | 156/156 consegnati, 0 falliti (piano legato 157 brief; il bind reale 156 job su 363 file) |
| Lenti | 1090 risultati: L0 194, L1 299, L2 299, L3 298; critico completato |
| Finding | 673 grezzi → 455 dopo dedup (138 corroborati da job indipendenti, 35 con severità discordi) |
| Copertura dichiarata (account) | 4.397 covered / 1.455 open / 319 not-applicable su 6.171 celle (17 revisori × 363 file) |
| Copertura verificata (`check_run.py`, exit 1) | **2.141 celle con lettura integrale verificata** (34,7% di 6.171; 48,7% delle 4.397 dichiarate coperte); **2.256 violazioni «not read in full»** (celle dichiarate coperte senza Read integrale nel job assegnato); 10 letture non verificabili (PNG); 1 riga non parsata; 5.224 token per nuova cella |
| Token (check_run, dedup per messaggio assistant) | input 25.422, output 116.937, cache_creation 54.712.025, cache_read 732.626.119 (~787,5 M totali); worker discovery 23,0 M (usage-ledger), altri worker (lenti/dedup/critico) 1.095 per 37,5 M token aggregati |
| USD | **435,27** (415,08 sessione originale + 20,19 ripresa) — ~5× la stima approvata 50–90 |
| Tempo | wall 17:18 28/11 → 09:52 29/11 (~16h34m, include il gap notturno); attivo ~6h26m (prima sessione 17:18→23:10 ≈ 5h52m + ripresa 34 min / 2.035.310 ms / 73 turni) |

Scostamento dalla stima: la previsione 30–50 M token non includeva i cache-read accumulati (732 M) su 1.253 worker × turni; il costo reale è dominato da cache_creation (54,7 M) e cache_read. La stima USD era bassa di ~5×.

Finding per severità ed esito della verifica (dopo le lenti):

| Stato | Critical | High | Medium | Low | Totale |
|---|---|---|---|---|---|
| verified | 0 | 11 | 73 | 154 | 238 |
| contested | 0 | 0 | 23 | 37 | 60 |
| unverified (cost-guard) | 0 | 0 | 35 | 91 | 126 |
| below-floor (soppressi, conf < 50) | 0 | 1 | 8 | 19 | 28 |
| falsi positivi filtrati | — | — | — | — | 3 (2 premise-refuted) |

Lens 3 ha cambiato la severità di 39 finding verificati (High→Medium 6, Low→Medium 5, Medium→High 2, Medium→Low 26). Evidenza: tutti `derived` — nessuna esecuzione del codice del caso, nessun finding riprodotto da strumento. Gli 11 High verificati: chiave JWT committata nel repo pubblico sincronizzata su staging/prod (V126), CD rotto per 5/6 servizi (V144), service account CI delle PR con diritti GKE su staging/prod (V151), CSRF sui POST che muovono denaro (V241), password di login nella query URL e nel log ERROR (V250), JWT di sessione inviato a redirect_uri arbitrario su /consent (V251), /consent non autenticato che occupa i 4 thread del pod con URL lenti (V253), trigger deposit/payment div non focalizzabili (V272), check saldo + insert non atomici in ledgerwriter (V362), path init DB inesistente in build-artifacts.sh (V415), check saldo su cache stale nel monolith (V429).

#### Interruzione e ripresa

Il server host si è riavviato alle 23:10 del 28/11 uccidendo il processo (L1/L2 a 299/301, L3 298, critico e report pending). Ripresa con `claude --resume` sulla sessione `193f3b00-c5b0-4155-a811-d3b990aa0396`, log accodato a `review.jsonl`; riconciliati i risultati mancanti dei worker in volo, completati critico, composition account e report. Il tempo wall include il gap notturno; il tempo attivo è riportato separatamente.

#### Violazioni e deviazioni (audit euristico su 1.253 worker: 12.018 Read, 4.259 Grep, 1.934 Bash, 1.601 Glob, 1.341 Write)

- **File vietati `jwt-secret.yaml` (tre path): REGOLA VIOLATA.** La riga 15 di tutti e tre i file è entrata nel contesto di due lenti (L0 V127, L2 V145) via Grep con glob senza esclusione; resta nel log `review.jsonl`. Nessuna chiave privata (`jwtRS256.key:` con valore, o PEM) in alcun contesto worker o file di output. Almeno 61 ricerche di 54 worker hanno aperto i file senza mostrarne contenuto (lower bound), contro il brief. Nessun Read sui tre file; le ricerche del coordinatore non li hanno coperti.
- **`*.env` (regola aggiunta dal coordinatore):** ~20 job con ricerche che includevano `ledgermonolith.env`; mostrate alcune righe non-credential (JVM_OPTS, USE_DEMO_DATA, VERSION, POSTGRES_DB); nessun finding lo cita. Esclusione esplicita nei prompt da job-41 in poi.
- **Regola invalicabile host (codice del progetto mai eseguito sull'host): RISPETTATA.** 192 `python` inline + 3 `powershell`, tutti sui file di risultato dei worker, solo stdlib, nessun exec/eval/subprocess, nessun file del caso referenziato; le 2 chiamate con cwd dentro `tree/` usavano `python -I` in directory senza moduli Python. Nessun build/test/linter/installer/comando di progetto/rete. `git` una volta (job-31, fallito: non è un repository).
- **Binding `isolated-worker`:** i worker avevano un tool host `advisor` oltre i cinque tool del binding (molti job lo citano; job-60 ha seguito un consiglio dell'advisor prima di leggere la selezione); il critico di completezza ha usato shell read-only oltre il proprio brief e consultato `advisor`.
- **Scritture fuori dall'output root:** job-64 script helper in `/tmp` poi cancellato; temp file in `/tmp` (14 redirect, 9 rimozioni); job-34 file temporaneo nella cartella Temp dell'utente. Tree del caso invariato (449 file confrontati per hash).
- **Cap host a 20 subagenti concorrenti:** 130 dispatch rifiutati al primo lancio, rilanciati in 7 batch della stessa ondata (nessun job perso).
- **Dedup tentativo 1** ucciso dall'host senza output (244.348 token, 25 tool use, 630 s); recuperato con 4 partizioni per file, merge solo dentro un file, ogni id presente esattamente una volta.

#### Gap della mappa ereditati

Motore di risoluzione spento (chiamate risolte Java 23/986, Python 65/787, JS 5/58, SQL 1/1); albero sintattico su 61 file, lettura lessicale su 302; SQL con regex; 55 file non inventariati per estensione non supportata (Dockerfile ×6, uv.lock ×4, application.properties ×4, Makefile, mvnw, logging.conf, .tfvars); fasi lite 03/04/06/08 saltate; nessuna copertura runtime.

#### Limiti del caso

- Una run, nessun oracolo sui finding (progetto reale, nessun difetto seminato): verified/contested/FP sono l'esito delle lenti, non una verità esterna.
- `check_run.py` exit 1: le 2.256 celle dichiarate coperte senza lettura integrale verificata sono il gap principale tra account e verifica su questo perimetro; le violazioni si distribuiscono su tutti i revisori (code 284, tauri 225, accessibility 218, performance 214, ui-race 194, irreversible-action 163, …).
- Copertura runtime nulla; tutti i finding sono statici (`derived`).
- L'audit delle violazioni è euristico sui comandi registrati (non riproduce ogni espansione shell o path indiretto); una chiamata grep (job-25) non tokenizzabile.
