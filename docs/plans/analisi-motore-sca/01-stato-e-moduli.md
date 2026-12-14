## 1. Stato attuale verificato sul codice

### 1.1 Perimetro e metodo

- Codice letto: `/home/user/daodan` al commit `ca66dcc4`, in sola lettura. Nessuna build e nessun test eseguito.
  La sezione «Evoluzione coordinata del controllo delle dipendenze» di `AGENTS.md:27-49` e l'ADR
  `docs/adr/2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md` nascono nella stessa
  modifica di questa analisi: `git status` li mostra come non committati (`M AGENTS.md`, `?? docs/adr/…evolve…md`).
  Il testo della regola è quello del proprietario e qui fa da metro. Non se ne propone una riscrittura.
- Righe e conteggi di questa sezione sono stati ricontrollati sul codice. `wc -l`, la lettura AST del registro e i
  `grep` dei marcatori dei test sono stati rifatti per questa sezione. I numeri sui dati pubblici vengono dai rapporti
  c1/r1 come li hanno corretti le verifiche avversarie (verificato il 2026-12-13).
- Le priorità sono quelle finali, dopo le verifiche. Scala: **P0** verdetto sbagliato o mancante che inganna, oppure
  falla di integrità; **P1** lacuna rilevante di correttezza, copertura o resilienza; **P2** manutenibilità,
  prestazioni, UX; **P3** rifinitura.

### 1.2 Che cosa fa oggi il motore, da un capo all'altro

Il passo 9 è `CheckDependencies` (`daodan/core/pipeline/__init__.py:465-478`). Dichiara come ingressi
`snapshot`, `premap`, `technologies` ed `edges`, come uscita `security` e `EXECUTES = "no"`. Chiama `scan.run`
(`daodan/security/scan.py:199-214`), che scrive `security.json` accanto al manifest e manda al giornale solo un
riassunto. Il riassunto contiene al più 5 `alerts`.

1. **Lettura delle prove** (`scan.snapshot`, `scan.py:217-234`). La funzione rifiuta le catene di link e carica
   `premap.load_record`. Prosegue solo se `premap.binding_matches` è vero **e** `technologies.state(...) == "fresh"`.
   Altrimenti risponde `unavailable: stale dependency evidence…` (riga 230-231). `_analyze` (`:179-196`) chiede
   `"modules"` nello stack e poi chiama `engine_pass.indexed_dependencies` (`daodan/core/engine_pass.py:276-306`).
   Da lì arrivano i riferimenti esterni dei simboli SCIP, compresi gli archi osservati del passo 7, e le
   distribuzioni Python installate. La lettura non apre manifesti e non avvia analizzatori. Il docstring lo dice:
   «A cache miss must never start another analyzer».
2. **Inventario** (`daodan/security/inventory.py:73-155`, `components` a `:193-217`). È una proiezione di fatti
   già registrati e unisce, nell'ordine:
   - `referenced`, tranne `python-stdlib` e `std`;
   - `installed` npm da `node_installations`;
   - `resolved` da `modules[].resolved_libraries`;
   - `declared`, soppresse quando una selezione compatibile le copre;
   - `_remaining`, cioè grafi e dichiarazioni senza modulo e immagini;
   - `toolchain`;
   - `locked` npm;
   - `installed` PyPI.

   I componenti si raggruppano per `key = eco, name, requested, identity` (`inventory.py:210`).
   `requested` vale vero solo per `declared` e `toolchain` (`:199`). Ogni altra prova, `referenced` compresa,
   diventa una release confrontabile se `versions.release_key` la accetta (`:200-207`).
3. **Copertura dei lettori** (`daodan/security/coverage.py:14-36`). `coverage_gaps` trasforma in lacune i
   fallimenti dei lettori elencati a mano in `PACKAGE_READERS` (`:5-7`). `summarize` conta i bucket per componente.
4. **Edizione del catalogo** (`daodan/security/catalog.py:111-124`, `edition`). È uno snapshot WAL in sola lettura
   del catalogo SQLite locale. Una cache della validazione si lega a `database_stamp`. `_validate` (`:95-109`)
   esegue `PRAGMA quick_check` e controlla i conteggi per fonte. Il catalogo contiene 6 fonti: gli archivi OSV di
   npm, PyPI e crates.io, KEV, EPSS e i cicli di endoflife.date (`daodan/security/sources.py:11-24`).
5. **Confronto** (`scan.report`, `scan.py:87-171`). Ogni componente prende uno di questi stati:
   - `unsupported_ecosystem` se l'ecosistema non è in `catalog.ECOSYSTEMS`. La lacuna si ripete per sito, `:100-109`;
   - `unresolved_version`, con candidati da `_uncertain` (`:62-84`), se il componente non è confrontabile;
   - `missing_feed`;
   - `checked`, `stale_feed` o `uncomparable_advisories`.

   Il confronto vero è `match_package` (`:24-42`). Prima `matching.affected`, che unisce le versioni esplicite e gli
   intervalli OSV tradotti da `_intervals` (`daodan/security/matching.py:10-62`). Poi `groups`, che raggruppa gli
   alias con le SCC di Tarjan prese da `daodan/core/graph_algorithms.py` (`matching.py:87-108`). Infine KEV ed EPSS
   per ogni CVE del gruppo. Esistono due rami specifici:
   - dist-tag npm (`scan.py:133-148`);
   - cicli di supporto solo per le toolchain `node` e `python` a tre componenti (`:149-160`).
6. **Rapporto** `daodan/security/v1` (`scan.py:165-171`). Contiene `components`, `coverage`, `state`, i digest di
   ingresso, `feeds`, `attribution`, `coverage_gaps`, `gaps`, `tags`, `unresolved`, `findings` e `releases`.
   `state` è `partial` se c'è una lacuna qualsiasi **o** se una qualsiasi delle 6 fonti non è `ready` (`:168`).
   `_unavailable` (`:174-176`) restituisce una busta ridotta con lo stesso `schema`.
7. **Superfici**:
   - App: la pagina del passo mostra il riassunto salvato (`viewer/app/dependency-security.tsx`). Il ricontrollo
     passa da `GET /api/app/security` (`daodan/core/app.py:512-514,1413`) a `MapService.security`
     (`daodan/core/mcp_service.py:786-793`).
   - MCP: `codebase_map_security` (`daodan/core/mcp_server.py:311-315`) usa lo stesso servizio.
   - CLI: `daodan security scan [--watch]` (`daodan/security/cli.py:12-25,66-72`), con codici d'uscita 1 se ci sono
     findings, 0 se `ready`, 2 negli altri casi. I comandi di catalogo sono `update`, `status`, `verify`, `backup`,
     `restore`, `public-key`, `serve`, `sync` ed `ecosystems`.
   - Servizio: `daodan security serve` pubblica l'edizione firmata su loopback e non riceve inventari
     (`service.py`, `access.py`).
8. **Controllo preventivo in Kiri**. `preparation/node.py:766-776` chiama `preflight.npm_preflight(rel, read)` solo
   sulle radici gestite con `npm` (riga 770). La funzione legge e analizza `package-lock.json`
   (`daodan/security/preflight.py:16-19`). Blocca il ripristino se una voce pubblica bloccata coincide con un
   avviso `MAL`. Senza catalogo restituisce `None` e non lascia alcuna lacuna (`:14-15`). Con il feed `stale`
   procede in silenzio: solo `missing` solleva (`:21-22`).

### 1.3 Che cosa è solido (confermato dalle verifiche)

| Proprietà | Dove | Perché è solida |
|---|---|---|
| Uno scrittore per directory, lettori a snapshot | `catalog.py:40-74` (`connect`, `writer` con `confinement.project_lock(timeout=0)`) | Il SO rilascia il lock anche dopo un crash. I lettori usano `mode=ro` più `BEGIN` e una prima `SELECT` che fissa lo snapshot WAL. Nessuna transazione SQL resta aperta durante l'HTTP |
| Sostituzione atomica per fonte | `catalog.py:134-189` (`replace`, `_refresh`, `update`) | Ogni fonte si aggiorna in una transazione propria. Una fonte che fallisce conserva l'edizione precedente con `error`, e le altre non sono toccate. Il 304 e l'ETag sono gestiti |
| Cache della validazione sicura rispetto agli scrittori | `catalog.py:95-124` | Lo stamp si misura prima e dopo l'apertura dello snapshot, sotto `_gate`. Le tre interleaving con uno scrittore sono coperte. Rischio residuo P3: un riavvio del WAL con la stessa dimensione entro la granularità del timestamp |
| Firma e integrità della distribuzione | `distribution.py:101-128,182-210` | La firma Ed25519 si verifica **prima** del parsing. Il manifesto vale 24 h con tolleranza di −300 s. Ogni bundle ha il suo SHA-256 e il conteggio delle righe. Il commit è unico (`BEGIN IMMEDIATE`). Chiave e `issued` restano fissati in `replica`. L'anti-rollback vale per `issued` e per `checked`/`updated` di ogni fonte |
| Generazioni immutabili e servizio degradato onesto | `distribution.py:66-94`, `service.py:59-107` | Si conservano due generazioni per riferimento. Un client indietro di due rilegge una volta il manifesto (`_EditionChanged`). `/readyz` risponde 503 se una fonte è in errore e continua a servire l'ultima generazione firmata |
| Copia e ripristino | `catalog.py:192-214` | Backup online dentro una lettura validata, validazione della copia, `os.link` atomico verso una destinazione nuova |
| Bucket di copertura e lacune per sito | `scan.py:100-131`, `coverage.py:28-36` | Ciò che non si confronta resta visibile come `unsupported_ecosystem`, `unresolved_version`, `missing_feed` o `uncomparable_advisories`. Una lacuna onesta non diventa mai «pulito» |
| Ricontrollo offline senza codice del progetto | `scan.snapshot`. Test `test_offline_pipeline_and_cached_modules_recheck_the_feed` e `test_bound_external_dependency_is_checked_without_running_a_resolver` | La scansione non importa `transport` né `cryptography` e non manda nomi di pacchetto in rete |
| Rete confinata | `transport.py:41-80,120-155` | Redirect e connessioni passano da `network_guard` ed `egress_proxy`. Ci sono 3 tentativi con `Retry-After` ≤ 30 s, limiti di byte e il token solo verso il mirror |
| Visualizzazione senza segreti | `inventory.py:159-175` (`_display`) | Allowlist di caratteri: URL con credenziali e percorsi non arrivano nel rapporto (testato) |

### 1.4 Che cosa manca o è difettoso

Ogni riga riporta l'ID del rapporto d'origine e la priorità finale.

| Area | Difetto verificato | Dove | Priorità |
|---|---|---|---|
| Semantica degli avvisi | Gli informativi RustSec (`affected[].database_specific.informational`) diventano findings di vulnerabilità e portano il codice d'uscita a 1. Record non ritirati il 2026-12-13: **272 `unmaintained`, 244 `unsound`, 7 `notice`** (C1-01) | `sources.py:47-56`, `scan.py:24-42`, `cli.py:72` | P1 |
| Ingestione | Un solo record che `encode` rifiuta, o senza `affected` (campo facoltativo nello schema OSV), ferma l'intera fonte. Dopo 24 h tutto l'ecosistema è `stale_feed`, MAL compresi (C1-02). Misurati 0 casi su PyPI e crates.io. npm non è stato misurato per intero | `sources.py:42-56`, `catalog.py:179-186` | P1 |
| Compatibilità del feed firmato | Un manifesto con una fonte sconosciuta viene rifiutato (`feeds.keys() <= FEEDS.keys()`). Il primo ecosistema aggiunto al publisher blocca la sync dei client vecchi. Il comportamento è voluto e testato come fail-closed (`tests/test_security.py:345-370`): la correzione deve cambiare quel test (C1-03) | `distribution.py:107` | P1 |
| Limiti di trasferimento | `DOWNLOAD_LIMIT` di 768 MiB e una scadenza di 240 s per l'intero trasferimento. `Ubuntu/all.zip` pesa 954.527.818 B e non entra. npm, 224.276.209 B, richiede almeno 0,93 MB/s con altri due download in parallelo (C1-06). I 9,35 GiB decompressi di Ubuntu sono **non accertati** | `transport.py:24,131`, `sources.py:33` | P1 |
| Prefissi degli avvisi | `ADVISORIES = {GHSA, MAL, PYSEC, RUSTSEC}` scarta senza traccia gli altri prefissi. Oggi sono 14 record: PyPI `OSV-*` 12, npm `EEF` 1 e `GSD` 1. Con Go scarterebbe tutti i `GO-*` (C1-12, A-2) | `sources.py:27,38` | P1 oggi; P0 al primo ecosistema nuovo con prefissi propri |
| Abilitazione non vincolata | Il docstring del registro promette «An OSV archive is enabled only with a matching version adapter»: nulla lo impone. Un `osv=` senza schema produce lacune `unresolved_version` dal nome fuorviante (C1-12, V-01) | `daodan/core/ecosystems.py:3-5`, `versions.py:28-37` | P1 |
| Origine del componente | Crate git e di registri alternativi confrontati per nome con crates.io: il produttore scarta `source` (V-03). Possibili FP e FN di identità, limitati alle crate fuori dal registro. `uv_pip.py:61` non porta l'indice | `premap/cargo.py:55-63` | P1 |
| Identità del componente | La chiave d'identità non contiene origine, ambiente né posizione (`inventory.py:210`). Una crate git e una di crates.io con lo stesso nome e versione collassano in un solo componente. Lo stesso vale per due installazioni npm in posizioni diverse | `inventory.py:193-217` | P1 |
| Prove `used` come versioni | Ogni prova non `declared`/`toolchain` è confrontabile (V-14), anche i riferimenti SCIP. Le loro versioni non sono affidabili fuori da npm, PyPI e crates: versione d'assembly NuGet `2.0.0.0`, stdlib Go, `maven/g/a`, rumore `@HEAD`/`@None` (r4 E3, E13; campioni del fixture non riaperti dal verificatore: **non accertato**) | `inventory.py:74-82,199-207` | P1, bloccante per abilitare NuGet, Go e Maven |
| Dipendenze scartate senza lacuna | I manager Renovate fuori dalla tabella `manager_ecosystems` (26 voci, `premap/renovate.py:1104-1110`) non producono `packages` (c3 P1-03). Esempi: `haskell-cabal`, `terraform`, `helm*`, `kubernetes`, `pre-commit`. Un `ready` è possibile con componenti invisibili. Anche `lockedVersion` di Renovate viene scartato: si tiene solo `currentValue`, `renovate.py:1120` | `renovate.py:1104-1124` | P1 |
| PyPI senza lock | `uv export --format pylock.toml` viene letto, ma si tengono solo i pacchetti locali (c3 P1-04, V-02). La specifica pylock definisce `[[packages.dependencies]]` (c3-verify). Che uv 0.11.28 lo compili è **non accertato**. `uv pip compile` risolve di nuovo con i registri aperti e la sua prova risulta `resolved` | `premap/uv.py:74-112`, `premap/uv_pip.py` | P1 |
| Controllo preventivo | Copre solo il manager npm e solo MAL (c3 P1-05). Senza catalogo non lascia lacuna; con il feed `stale` procede senza segnalarlo (c3 P1-06 → P2, A-4) | `preparation/node.py:770`, `preflight.py:14-22` | P1 per la copertura; P2 per la traccia |
| Selezioni del passo 6 | Solo l'indicizzatore Python registra le selezioni installate (`installed_packages`, `indexers/python.py:601`). Go (`go mod download`), JVM (`dependency:build-classpath`), .NET e Rust no (c3 P1-08) | `engine_pass.py:300-303` | P1, prerequisito dell'estensione |
| GUI | Il gate `needs_refresh` (`snapshot.py:1406-1408`) arriva senza `findings` e fa cadere il render del ricontrollo con un TypeError non intercettato (c4 P1-1). Il conteggio `possible` ignora i candidati malevoli (c4 P1-5) | `viewer/app/dependency-security.tsx:83-94`, `viewer/app/security.ts:67-72`, `scan.py:214` | P1 |
| Segnale `partial` | `partial` nasce anche da fonti estranee al progetto (crates per un progetto solo npm, EPSS orario, cicli) e da un inventario vuoto (C1-10, A-11) | `scan.py:161-168` | P2 |
| Avvisi non confrontabili spuri | Lo state machine solleva dove lo pseudocodice OSV ignora. Una versione esplicita illeggibile rende l'avviso incomparabile. Misure PyPI: 25 range, 214 righe, 42 range. Nessun falso negativo (C1-09) | `matching.py:29-30,41-49` | P2 |
| Severità | Si legge solo `database_specific.severity`, presente solo nei record GHSA. PyPI: 14.900 righe senza severità su 31.810 (C1-08) | `sources.py:51` | P2 |
| Aggiornamento sempre completo | Ogni nuovo ETag fa DELETE più INSERT dell'intera fonte (circa 234 mila righe per npm), anche se esiste `modified_id.csv` (C1-07) | `catalog.py:134-160` | P2 |
| Validazione serializzata | `quick_check` e `GROUP BY` su tutto il database sotto il lock globale `_gate`. Un feed incoerente rende indisponibile l'edizione per tutti (C1-14) | `catalog.py:95-124` | P2 |
| Schema SQLite | Nessun `PRAGMA user_version`. L'`INSERT` posizionale si rompe alla prima colonna nuova (C1-16) | `catalog.py:20-29,143-144` | P2 |
| Contratto del rapporto | Non c'è un file di schema, `_unavailable` ha una busta ridotta, mancano id stabili, edizione e `generated_at` (c4 P2-1, P1-4 → P2). Esistono due `checked` con significati diversi (c4 P3-3) | `scan.py:165-176` | P2 |
| Resilienza nella pipeline | Il passo 9 non gira se `find_modules` o `link_calls` falliscono (c3 P1-01 → P2: eccezione documentata nell'ADR nine-steps). Diventa `unavailable` se `technologies.json` non è fresco (c3 P1-02 → P2) | `pipeline/__init__.py:609-624`, `scan.py:230` | P2 |
| Provenienza | Gli archi osservati del passo 7 risultano `referenced` con `source` uguale all'engine. `setdefault` nasconde la seconda provenienza. JVM usa il package Java come nome, .NET l'assembly, JS `node` per i builtin (c3 P1-07 → P2) | `engine_pass.py:260-265,299` | P2 |
| Freschezza npm del produttore | Le `node_installations` più vecchie di 900 s rendono stantio l'intero pre-map (`premap/__init__.py:911-913`, `npm_installed.py:14`). Il fatto è del produttore (passo 4), fuori dal perimetro del passo 9 | produttore | P3, lato produttore |

### 1.5 Conformità alla regola del proprietario

| Vincolo di `AGENTS.md:33-49` | Stato | Prova |
|---|---|---|
| Il passo 9 non scansiona il repository, non installa, non risolve di nuovo, non esegue build né avvia il progetto | **conforme** | `scan.snapshot` legge solo `premap.json`, `technologies.json` e lo store degli archi (`scan.py:217-234`). `inventory.py` non contiene `open`, `read_text`, `subprocess` né `glob` (c4-verify) |
| Non legge manifesti o lockfile | **non conforme in un punto** | `preflight.py:16-19` fa `json.loads(read(path))` e `npm_lock.locked(...)` dentro `daodan/security/`. L'estrazione riusa `premap.npm_lock.locked`, quindi non è un secondo interprete (c3-verify P2-01). L'ADR «evolve» lo riconosce come compito aperto e rimanda a `docs/plans/analisi-motore-sca.md`, ora presente. Correzione decisa: la preparazione Node passa le coordinate già estratte a una funzione pura del catalogo |
| Usa solo fatti registrati e catalogo | **conforme nei dati, parziale nella responsabilità** | `inventory.py` ricostruisce relazioni che sono fatti dei produttori: lock npm → `package.json` accanto (`:85-89`), radice dell'ambiente Python `Path(path).parent` (`:108`), `STDLIB` scritto a mano (`:10`), immagini Docker. Usa tre funzioni private di altri moduli: `stack_recognition._left_out`, `service_registry._is_excluded`, `technologies._resolved_libraries` (`:31-44`). In più `scan.py:201` usa `run_store._write_json_atomic`. È debito di progetto, non violazione del divieto di lettura: due ADR del 2026-12-13 mettono l'inventario in `daodan/security/` (C1-05 → P2, C1-20 → P3) |
| Le versioni si confrontano solo con `daodan/core/versions.py` | **conforme in `daodan/security/`, non conforme nel resto di Daodan** | Il passo 9 usa solo `parse_version`, `release_key`, `in_interval`, `in_cycle`, `requirement` e `admits`. `_intervals` traduce gli eventi OSV in limiti per `in_interval`. Fuori dal passo 9 ci sono 12 comparatori indipendenti (c2 §3.2), elencati sotto |
| Un ecosistema già coperto si riusa senza toccare il passo 9 | **parziale** | Restano rami per tecnologia nel consumatore: dist-tag npm e cicli solo `node`/`python` (`scan.py:133-160`), pseudo-pacchetti stdlib (`inventory.py:10`), PURL costruito per concatenazione (`scan.py:117`), prefissi PURL dei cicli scritti a mano (`sources.py:74-75`). Un lettore nuovo deve comparire in `PACKAGE_READERS` (`coverage.py:5-7`), altrimenti il suo fallimento non rende parziale il risultato |
| Il supporto mancante è una lacuna esplicita | **conforme per ciò che entra**, **non conforme per ciò che viene scartato a monte** | `unsupported_ecosystem` per componente e per sito (`scan.py:100-109`). Spariscono invece senza lacuna i manager Renovate non mappati e i transitivi di `uv.lock` (§1.4) |
| Le versioni di ogni tecnologia nuova seguono le «Regole per versione degli esperti» | **non applicabile oggi** | Nessun produttore di sicurezza ha una riga `VERSION_RULES`. I produttori nuovi dovranno averla, con la riga in `docs/upstream-gaps.md` e la voce su memoria e `container.shape` |

I 12 comparatori indipendenti fuori da `versions.py` (c2 §3.2, confermati da c2-verify V-06/V-07):

| # | File:riga | Natura |
|---|---|---|
| 1 | `daodan/core/premap/tox.py:99-115` | Tupla `(major, minor)` dai fattori `pyNNN` confrontata con `(3, 12)` |
| 2 | `daodan/core/dynamic/python.py:120-125` | `tuple(int(...))` confrontata con `MONITORING` |
| 3 | `daodan/core/dynamic/python.py:463` | `numeric_release(...)[:2] not in VERIFIED` |
| 4 | `daodan/core/premap/renovate.py:195-216` | Regex `TAG_VERSION`, `TAG_HASH` e `NUMBER`, più la tabella `DEV_CONTAINERS` |
| 5 | `daodan/core/versions.py:103-127` | `python_series` sui tag d'immagine: secondo parser, diverso dal n. 4 |
| 6 | `daodan/core/container.py:1564-1568` | Versione di Kiri con `tuple(map(int, …))`. Eccezione dichiarabile: il modulo è solo stdlib per scelta (`:1557`) |
| 7 | `daodan/core/indexers/go.py:322` | Tag `go1.N` contro il minor di `GO_VERSION`. Eccezione dichiarabile |
| 8 | `daodan/core/indexers/java.py:106-107` | Regex sul `pom.xml` nel container. Eccezione dichiarabile |
| 9 | `daodan/core/preparation/node.py:419-468` | `_locked_lerna_version` rilegge tre formati di lock, yarn riga per riga |
| 10 | `daodan/core/stack_recognition.py:170-173` | Normalizzazione PyPI con `str(SpecifierSet(...))`: libreria ufficiale, ma fuori dal motore |
| 11 | `daodan/core/premap/uv_pip.py:61` | Primo specificatore, qualunque sia l'operatore. Oggi `uv pip compile` scrive sempre `==`: rischio teorico |
| 12 | `daodan/core/indexers/clang_run.py:198-199`, `clang.py:1116-1126` | `clean()` sostituisce epoca, `+` e `~` delle versioni dpkg/apk con `_` (V-08, P2). La causa «SCIP» è **non accertata** |

Nessuno è in `daodan/security/`. Per la lettera della regola sono comunque difetti: P1 di conformità, P2 di impatto
sui verdetti.

### 1.6 Ecosistemi confrontati e prove che arrivano al passo 9

Il registro (`daodan/core/ecosystems.py:21-48`) ha **34 namespace**: 23 voci esplicite più 11 di sistema generate.
Solo **3** hanno `osv` e quindi un catalogo: `npm`, `pypi` (`PyPI`) e `crates` (`crates.io`).
`sources.ECOSYSTEMS` (`sources.py:11`) deriva da quel campo. Il motore delle versioni copre **tre famiglie**
(`versions.py:28-43,218-230`):
- PEP 440 per `pypi` e `python`, con il ripiego Poetry come dialetto di richiesta, non come schema di ordinamento;
- SemVer/node-semver per gli strumenti Node;
- SemVer con dialetto Cargo per `crates`.

Ogni altro ecosistema solleva `ValueError`.

Gli archivi OSV del 2026-12-13 (HEAD e directory centrale, verificato il 2026-12-13):

| Archivio | Compresso | Voci | Prefissi presenti |
|---|---:|---:|---|
| npm | 224.276.209 B | 234.366 | MAL 226.013, GHSA 8.351, EEF 1, GSD 1 |
| PyPI | 38.690.800 B | 27.278 | MAL 12.180, PYSEC 8.029, GHSA 7.057, OSV 12 |
| crates.io | 4.117.851 B | non misurato | GHSA, RUSTSEC (informativi non ritirati: 272/244/7) |

I cicli vengono da endoflife.date: 490 prodotti, 211 con almeno un PURL (c1-verify). Si usano solo i prefissi PURL
`generic`, `npm`, `pypi` e `cargo`, scritti a mano.

Legenda: **D** dichiarata, **L** bloccata (`locked`), **R** risolta (`resolved`), **I** installata, **Rf** riferita
(SCIP, passo 6), **O** osservata (passo 7, che nel rapporto risulta come `referenced`), **P** controllo preventivo in
Kiri. Tabella di c3 §4 con le correzioni di c3-verify, c2-verify e r4-verify.

| Ecosistema | D | L | R | I | Rf | O | P | Catalogo | Note |
|---|---|---|---|---|---|---|---|---|---|
| `npm` | sì: `npm_lock`, Renovate npm/bun/deno, scanner | sì, solo `package-lock.json`/`npm-shrinkwrap.json` (`premap/npm_lock.py:90-128`). pnpm/Yarn/Bun: no | solo le selezioni dirette dal lock come `pins` (`technologies.py:349-353`) | sì, `npm-installed` in Kiri. Layout pnpm con Arborist: **non accertato** | sì, scip-typescript, con rumore `@HEAD`/`@None` (r4 E13) | sì (`dynamic/javascript.py:130-134`). I builtin con manager `node` diventano un ecosistema sconosciuto | sì: MAL, solo radici `npm` | **sì** | Voci di lock con registro non pubblico scartate e contate (`ignored_lock_entries`). Renovate `deno` → `npm` (`renovate.py:1109`): import JSR e deno.land etichettati npm, `_uncertain` propone candidati npm sbagliati (r4 E2, difetto d'identità P1) |
| `pypi` | sì: `requirements`, `python_build`, `module_graph`, Renovate, scanner | **no**. `uv.lock` letto ma scartato (`premap/uv.py:74-112`). `Pipfile.lock` e `pdm.lock` senza produttore | sì: `poetry show` (lock) e `uv pip compile` (risoluzione al momento), entrambe con lo stesso `kind` | sì, solo dall'indicizzatore Python del passo 6 (`indexers/python.py:596-601`) | sì, scip-python | sì: distribuzione e versione da `importlib.metadata` (`dynamic/python_record.py:302-318`). Il modulo di primo livello è solo il ripiego per il codice `other`, senza versione (c3-verify P1-07) | **no** | **sì** | In solo scoperta un progetto uv ha soltanto dichiarazioni |
| `crates` | sì: Renovate cargo, `module_graph` | no | sì, `cargo metadata --locked` (`premap/cargo.py`), ma **senza `source`** (V-03) | **no** | sì, rust-analyzer | sì, callgrind, spesso senza versione (`dynamic/callgrind.py:206-211`, V-15) | **no** | **sì** | Gli script di build delle dipendenze girano al passo 6 senza controllo preventivo. Che `cargo metadata` non esegua `build.rs` è **non accertato** |
| `maven` | sì: `jvm_files`, effective-pom, piattaforme Gradle, Renovate | no | **no** | no | sì, scip-java. Nome `maven/g/a` (r4 E3, **non accertato**) | sì, ma con il package Java come nome (`dynamic/jvm.py:143-144`) | no | no | |
| `go` | sì: `go mod edit -json` (`premap/go.py:160-166`), Renovate gomod. Un `replace` con versione registra il nome originale (V-05, P2) | no | **no**: nessun `go list -m -json all` | no | sì, scip-go: stdlib e pseudo-versioni troncate (r4 E3) | sì, senza versione (`dynamic/go.py:54-56`) | no | no | Le voci di `go.mod` vengono trattate come richieste |
| `nuget` | sì: versioni centrali MSBuild (`premap/dotnet.py:140-153`), Renovate | no | no | no | scip-dotnet: versione d'assembly `2.0.0.0` (r4 E3, **non accertato**) | sì, con l'assembly al posto del package id (`dynamic/dotnet.py:97-100`) | no | no | |
| `rubygems`, `composer`, `pub`, `swiftpm`, `hex` | solo Renovate (più `module_graph` per alcuni) | no (`lockedVersion` di Renovate scartato) | no | no | no | no | no | no | |
| `hackage`, `opam`, `cran`, `julia`, `terraform` | Renovate `haskell-cabal` e `terraform` non mappati: **scartati senza lacuna**. `module_graph` dà solo i nomi per julia. opam e cran senza produttore | no | no | no | no | no | no | no | |
| `github-actions` | Renovate | no | no | no | no | no | no | no | OSV ha l'ecosistema «GitHub Actions». Il tipo PURL `githubactions` non esiste |
| `bazel` | no | no | sì, `bazel mod graph` | no | no | no | no | no | |
| `conan` | Renovate | no | sì, `conan graph` via cmake (`premap/cmake.py:551-573`) | no | no | no | no | no | OSV «ConanCenter» |
| `vcpkg` | sì (`premap/vcpkg.py:26-33`: `version>=` e override nello stesso campo, `port-version` ignorato, V-04 P2) | no | registrato come `resolved`, ma è l'albero **installato** (`vcpkg list`, `premap/cmake.py:525-548`) | etichettata male | no | no | no | no | OSV «vcpkg» |
| `docker` | compose, buildkit, Renovate, `services` | no | no (nessun digest risolto) | no | no | no | no | no | Le immagini nei manifest Kubernetes e Helm vanno perse con i manager non mappati |
| `toolchain` | sì, `toolchains` | no | no | no (versione mise effettiva non registrata) | no | no | no | solo cicli `node`/`python` | Ogni toolchain dichiarata produce `unsupported_ecosystem` |
| `apt` | dai comandi CI, senza versione (`preparation/system_packages.py:173-177`) | no | no | no | no | no | no | no | |
| `deb`, `dpkg`, `apk`, `rpm`, `dnf`, `yum`, `zypper`, `homebrew`, `winget`, `chocolatey`, `scoop` | nessun produttore | | | | | | | no | Registrati, mai prodotti |
| sconosciuti (`node`, `jdk`, `rust`, `system`, …) | | | | | | dagli osservatori | | `external` | Una lacuna `unsupported_ecosystem` per sito |

Delta rispetto alle decisioni di questo documento:
- **D6**: oggi `Rf` e `O` entrano come versioni da confrontare (`inventory.py:199-207`). Il progetto le riduce a
  prova di uso per presentazione e priorità.
- **D5**: oggi l'identità non ha origine né posizione (`inventory.py:210`).
- **D1**: oggi il preventivo con un feed `stale` procede senza lacuna, e senza catalogo non lascia traccia. Il
  progetto blocca se un record MAL presente corrisponde alla release esatta già estratta dalla preparazione, anche
  con il feed vecchio, e aggiunge la lacuna `feed_stale`. Senza corrispondenza e con il feed vecchio o assente
  procede con una lacuna esplicita, mai «verificato».

### 1.7 Test e documentazione oggi

| File | Funzioni | In Verify (`-m "not security_integration"`, `.github/verify.json:18`) | Note |
|---|---:|---|---|
| `tests/test_security.py` (1.119 righe) | 52 | 34. Le altre **18** sono `security_integration` e girano solo su Modal (conteggio dei decoratori rifatto il 2026-12-13; d2 F5 diceva 10) | Tutti e tre i test del preflight (`test_npm_preflight_*`, `test_preflight_reports_unknown_ranges…`) sono `security_integration`: **in Verify il controllo preventivo non ha alcun test** |
| `tests/test_security_transport.py` (117 righe) | 7 | 7 | Il `Retry-After` in formato data non è testato |
| `tests/test_versions.py` (144 righe) | 11 | 10 | `test_native_version_semantics` ha **22** casi. Il differenziale npm (394 richieste × 384 release) gira solo su Modal. Mancano differenziali per PEP 440, Cargo e Poetry |
| `viewer/test/app-security.test.ts` (42 righe) | — | sì (`npm test`) | Copre solo `receipt` e `securityRows`. Nessun test di `needs_refresh` |
| `viewer/test/browser.mjs:815-836` | — | release (Playwright) | Salvato → ricontrollo → ricerca → ritorno, più lo stato `unavailable` |

Comportamenti non testati (C1-26, c1-verify):
- `informational` RustSec;
- un record senza `affected`;
- un `fixed` ridondante;
- `groups` con più CVE;
- `_refresh` con 200 ed ETag identico;
- lo stato con una fonte estranea `stale`;
- l'esaurimento dei 16 slot del publisher;
- l'azzeramento orario delle quote.

Documentazione: `docs/architecture/services/security.md` (308 righe) e `docs/architecture/steps/09-check-dependencies.md`
(54 righe). Sono accurate nei numeri di oggi («six sources», «seven requests»), che diventeranno falsi con il primo
ecosistema in più. Sono imprecise su tre punti: la tabella `resolved` dice «Python and Rust» ma include npm
(`security.md:209` contro `inventory.py:116-129`); il codice d'uscita 1 include gli informativi RustSec; «`ready`»
richiede tutte e sei le fonti (C1-24, P3). Questi testi si correggono leggendoli, senza controlli automatici.

---

## 2. Inventario dei moduli

### 2.1 Modulo → responsabilità → componente richiesto

| Modulo | Righe | Responsabilità effettiva | Componente richiesto | Test principali |
|---|---:|---|---|---|
| `daodan/core/ecosystems.py` | 65 | `REGISTRY` di 34 namespace: categoria, alias dei gestori, `readers`, `osv`, `purl`. Funzioni `canonical`, `describe`, `key` (normalizza solo PyPI, con `packaging.utils.canonicalize_name`) | **Ecosystem Registry** | `test_catalog_free_ecosystem_registry`, `test_unknown_coordinates_and_distribution_versions_cannot_borrow_a_matching_feed`. Nessun test di coerenza tra `osv` e `versions` |
| `daodan/core/versions.py` | 297 | Motore condiviso per tre famiglie: `parse_version`, `release_key`, `in_interval`, `in_cycle`, `requirement`, `admits`, più le funzioni di Kiri e mise (`tool_request`, `constrain_tool`, `python_specs` e altre). Usa `packaging`, `semver` 3.0.4, `node-semver` 0.9.2 e `poetry-core` 2.5.0 | **Version Matcher** (motore) | `tests/test_versions.py` (11 funzioni, differenziale npm solo su Modal) |
| `daodan/security/matching.py` | 108 | `_intervals` (eventi OSV → limiti), `affected` (versioni esplicite più intervalli), `possible` (un testimone per le richieste), `groups` (alias con Tarjan) | **Advisory Matching**, più l'adattatore OSV del **Version Matcher** | `test_osv_boundaries_and_disjoint_ranges` (parametrico), `test_resolutions_and_installations_are_distinct_and_grouped_by_cve`, `test_bridge_aliases_normalized_python_versions_and_incomparable_bounds`, `test_stale_advisories_keep_positive_matches_without_claiming_full_coverage` |
| `daodan/security/inventory.py` | 217 | Proiezione dei fatti (premap, technologies, riferimenti e installati del passo 6) in `Component` raggruppati per `(eco, nome, requested, release_key)`. `_remaining` ripete l'attribuzione ai moduli con tre funzioni private. `_display` è un'allowlist | **Dependency Inventory** (oggi dentro il consumatore) | `test_component_buckets_keep_sites_versions_and_distinct_advisory_counts`, `test_equivalent_releases_are_checked_once…`, `test_python_observation_refines_only_its_own_environment`, `test_lib_ciao_only_selected_versions_are_findings`, `test_tag_moves_do_not_relabel_a_kiri_installation`. Su Modal: `test_conflicting_groups…`, `test_projection_of_one_workspace_member…`, `test_external_inventory_without_a_catalog…` |
| `daodan/security/coverage.py` | 36 | `coverage_gaps` (fallimenti dei lettori di `PACKAGE_READERS`, lacune d'inventario), `summarize` (bucket globali) | **Security Engine** (modello di copertura) | `test_failed_readers_do_not_leave_a_false_complete_result`, `test_missing_reader_and_independent_marker_are_visible…`. Su Modal: `test_unassigned_declarations_outside_supported_feeds_limit_coverage` |
| `daodan/security/scan.py` | 234 | `report` (orchestrazione del verdetto, stati, tag npm, cicli), `match_package`, `_uncertain`, `_release`, `_analyze` (ripiego su `report(None)` con un catalogo rotto), `run` (scrive `security.json` più il riassunto), `snapshot` (gate di freschezza) | **Security Engine**, **Security Scanner** e la parte di **integrazione nella pipeline** | `test_explicit_cold_start_and_toolchain_release`, `test_watch_reports_added_and_cleared_findings_once…`. Su Modal: `test_offline_pipeline…`, `test_declaration_only_scan…`, `test_bound_external_dependency_is_checked_without_running_a_resolver` |
| `daodan/security/preflight.py` | 41 | `npm_preflight(path, read)`: legge il lock npm, estrae le voci pubbliche e blocca su MAL. Restituisce `None` senza catalogo | **Integrazione con Kiri** | 3 test, **tutti solo su Modal** |
| `daodan/security/catalog.py` | 214 | Schema SQLite WAL, `connect`/`writer`, `edition` con cache di validazione, `status`/`availability` (24 h → `stale`), `replace`/`record`/`_refresh`, `update` (pool di 3 thread), `verify`, `copy_catalog`, `is_replica` | **Catalog Manager**, più l'orchestrazione del **Feed Updater** | `test_failed_update_keeps_previous_edition_and_marks_age`, `test_two_sources_have_independent_refreshes…`, `test_verify_repair_and_partial_mirror`, `test_overlapping_cycles_are_refused_and_writer_is_released`, `test_catalog_isolation`, `test_a_replica_cannot_replace_the_publishers_database`, `test_private_catalog_copy_and_fresh_restore…`. Su Modal: `test_a_changed_catalog_is_verified_before_reuse` |
| `daodan/security/sources.py` | 133 | `ECOSYSTEMS`/`FEEDS`/`SOURCES` derivati in parte dal registro. `ADVISORIES` e `HOURLY` scritti a mano. `_advisories` (lettura degli archivi OSV, filtro dei prefissi, solo `SEMVER`/`ECOSYSTEM`), `rows` (KEV, EPSS, cicli), `bounded_lines`, `_valid_payload`, `encode` | **Feed Updater** (formati delle fonti) | Indiretti (`test_failed_update…`, `test_explicit_cold_start…`). Nessun test per record malformati o informativi |
| `daodan/security/transport.py` | 175 | HTTPS pubblico confinato, `_Redirect`, retry e backoff, `download` (768 MiB, 240 s), `subscriber`/`mirror` (loopback e token) | **Feed Updater** (trasporto), più il trasporto di **distribuzione/sync** | `tests/test_security_transport.py` (7) |
| `daodan/security/distribution.py` | 210 | `signing_key`, `publish` (bundle gzip in memoria, manifesto Ed25519 `daodan/security-feed/v1`, due generazioni), `sync`/`_apply`/`_changes`/`_validate` (replica one-way atomica, chiave fissata, anti-rollback) | **Distribuzione e sync del catalogo** | `test_signed_sync_no_project_requests_and_no_rollback_or_tampering`, `test_signed_but_invalid_manifest_never_starts_a_transfer` (7 varianti), `test_no_sql_lock_during_transfers_and_signer_pinning_survives_restart`, `test_bad_row_rolls_back_every_source…` (3 varianti), `test_replacement_during_sync_retains_the_signed_generation`, `test_legacy_mirror_retries_once…` |
| `daodan/security/service.py` | 121 | `Publisher` (worker di refresh, scambio atomico di `files`, 16 slot), `Handler` (`/healthz`, `/readyz`, `/metrics`, `/v1/...`), `serve` | **Advisory Server** | `test_loopback_service_and_client`, `test_publisher_readiness_last_good_and_recovery`, `test_cli_publishes_last_edition_during_an_outage` |
| `daodan/security/access.py` | 71 | Grant bearer da file (token SHA-256), quote orarie per processo, revoca a ogni richiesta | **Advisory Server** (accesso) | `test_access_quota_revocation_and_token_file` |
| `daodan/security/cli.py` | 128 | Sottocomandi, codici d'uscita, `_watch` (ogni 10 s, emette il rapporto intero), SIGTERM | **CLI** | `test_watch_reports…`, `test_unattended_update_retries_after_failure_and_stops_cleanly`, `test_catalog_free_ecosystem_registry` |
| `daodan/security/runtime.py`, `__main__.py`, `NOTICE.txt` | 28, 5, — | Righe JSON (`emit`, `failure`), `repeat`. Ingresso `python -m`. Attribuzioni delle fonti | **CLI** (servizio) | indiretti |
| `daodan/core/pipeline/__init__.py:465-478`, `:587-628` | — | `CheckDependencies`. In `_run_steps` il passo 9 gira dopo un guasto del solo passo 8 | **Integrazione nella pipeline** | Su Modal: `test_check_runs_once_after_assembly_without_http_links`, `test_a_fatal_graph_error_survives_the_independent_check`, `test_graph_failure_keeps_its_remedy…`, `test_a_failed_security_write_leaves_the_graph_usable`. In Verify: `test_catalog_failure_does_not_break_module_discovery` |
| `daodan/core/engine_pass.py:236-306` | — | `_status_inventory` e `indexed_dependencies`: riferimenti esterni (scarta `uncertain` e righe senza `reference_id`), installati Python, lacuna se lo store è legato a un'altra revisione | **Dependency Inventory** (prove del passo 6 e del passo 7) | Su Modal: `test_python_installations_come_from_the_bound_index_without_route_cache` |
| `daodan/core/preparation/node.py:766-776` | — | Chiama il preflight sulle radici `npm` prima del ripristino e del rebuild | **Integrazione con Kiri** | Su Modal: i test del preflight |
| `daodan/core/mcp_service.py:786-793`, `mcp_server.py:311-315`, `app.py:512-514,1413` | — | `MapService.security`: `query_gate`, poi `scan.snapshot`. Strumento MCP senza paginazione. Endpoint HTTP dell'App | **MCP** e HTTP della GUI | Su Modal: `test_bound_service_uses_active_project_and_offline_catalog` |
| `viewer/app/dependency-security.tsx`, `viewer/app/security.ts`, `viewer/app/plan.ts:59-64` | 114, 92, — | Riassunto salvato, ricontrollo, righe filtrabili (`securityRows`, id = indice, `security.ts:91`), badge del passo | **GUI** | `viewer/test/app-security.test.ts`, `browser.mjs:815-836` |

Mappa inversa dei componenti richiesti:
- **Security Engine**: `scan` più `coverage` (più `inventory`).
- **Advisory Server**: `service` più `access`.
- **Catalog Manager**: `catalog`.
- **Feed Updater**: `catalog.update`/`_refresh` più `sources` più `transport` più `cli update --watch` (`runtime.repeat`).
- **Version Matcher**: `versions` più `matching._intervals`.
- **Ecosystem Registry**: `ecosystems`, con le derivazioni in `sources`.
- **Dependency Inventory**: `inventory` più `engine_pass.indexed_dependencies` più `technologies`.
- **Advisory Matching**: `matching` più `scan.match_package`/`_uncertain`/`_release`.
- **Security Scanner**: `scan.snapshot`, `cli scan`, MCP `security`, `/api/app/security`.
- **Distribuzione/sync**: `distribution` più `transport.subscriber`/`mirror`.
- **Integrazione con Kiri**: `preflight` più `preparation/node.py`.
- **Integrazione nella pipeline**: `CheckDependencies` più `_run_steps`.
- **GUI/CLI/MCP**: come sopra.

Nessun componente manca del tutto. Due stanno nel posto sbagliato secondo la regola: l'inventario, che è nel
consumatore, e la lettura del lock, che è nel preflight.

### 2.2 Valutazione sui 13 criteri

Scala: **A** solido; **B** adeguato, con difetti minori; **C** difetti rilevanti verificati; **D** inadeguato o in
contrasto con la regola del proprietario. Colonne:
- Cor correttezza; Cmp completezza; Res resilienza; Man manutenibilità; Mod modularità ed estendibilità;
- Sep separazione delle responsabilità; Dup duplicazione; Err gestione degli errori; Conc concorrenza e coerenza;
- Perf prestazioni e risorse; Fut compatibilità futura; Test copertura dei test; Doc qualità della documentazione.

| Modulo | Cor | Cmp | Res | Man | Mod | Sep | Dup | Err | Conc | Perf | Fut | Test | Doc |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `ecosystems.py` | B | C | A | B | C | C | B | B | A | A | C | B | C |
| `versions.py` | B | C | B | B | C | B | C | B | A | A | C | B | B |
| `matching.py` | C | C | B | B | B | A | A | C | A | B | B | C | B |
| `inventory.py` | C | C | B | C | C | C | C | B | A | B | C | B | C |
| `coverage.py` | B | C | B | C | C | C | B | B | A | A | C | B | B |
| `scan.py` | C | C | C | C | C | C | B | B | B | B | C | B | C |
| `preflight.py` | B | D | C | C | D | D | B | B | A | A | D | D | B |
| `catalog.py` | A | B | B | B | B | B | A | B | A | C | C | A | B |
| `sources.py` | C | C | C | C | C | C | B | C | A | B | C | C | B |
| `transport.py` | A | B | B | B | B | A | A | B | B | C | C | B | B |
| `distribution.py` | A | B | A | B | B | A | A | A | A | C | C | A | B |
| `service.py` + `access.py` | A | B | B | B | B | A | A | B | B | B | B | A | B |
| `cli.py` + `runtime.py` | B | B | B | B | B | B | A | B | B | C | C | B | B |
| Pipeline (`CheckDependencies`, `_run_steps`) | B | B | C | B | B | A | A | B | A | A | B | B | B |
| `engine_pass.indexed_dependencies` | C | C | B | B | B | B | B | C | A | B | C | C | C |
| MCP/HTTP (`MapService.security`) | C | C | B | B | B | B | A | C | A | C | C | C | B |
| GUI (`dependency-security.tsx`, `security.ts`) | C | C | C | B | B | B | B | C | B | B | C | C | B |

Note per modulo, con le priorità finali:

- **`ecosystems.py`**. Il docstring promette un vincolo che nessuno applica (`:3-5`, A-6/C1-12, P1). `readers`
  mescola i nomi dei produttori nell'identità: `cmake` compare per conan e per vcpkg. Mancano `scheme`,
  `advisory_sources`, origini consentite e limiti per fonte. `key` arriva per tre strade (`ecosystems.key`, la
  ri-esportazione in `sources`, quella in `catalog`) ed è usato in modo misto (C1-21, P3).
- **`versions.py`**. Sono tre famiglie, non quattro. Il ripiego Poetry è un dialetto di richiesta. Altri limiti:
  - il build metadata SemVer entra in `release_key` (V-12, P3);
  - Cargo è tradotto in node-semver e provato solo con esempi (V-09, P2);
  - la parità con lo strumento ufficiale è misurata solo per npm, e solo su Modal;
  - `node-semver` 0.9.2 non ha una riga in `docs/upstream-gaps.md` (V-10, P2: proposta, non obbligo violato).

  La colonna Dup misura il perimetro della regola: 12 comparatori vivono fuori dal motore (§1.5).
- **`matching.py`**. Lo state machine solleva «without introduction» dove lo pseudocodice OSV ignora. Una versione
  esplicita non PEP 440 rende l'avviso incomparabile (C1-09, P2). `limit` chiude il tratto attivo: le conseguenze
  sono perdita di copertura dichiarata o un possibile FP, mai un FN (V-11, P3). Mancano i range `GIT` e
  `database_specific.custom_ranges` di Go. Il primario del gruppo è scelto in ordine lessicografico (C1-22, P3).
  Mancano test per un `fixed` ridondante e per gruppi con più CVE.
- **`inventory.py`**. È corretto nel raggruppamento e nella prudenza: un'installazione impone la grafia osservata.
  I difetti:
  - l'identità non ha origine né posizione (D5);
  - i riferimenti SCIP e osservati diventano versioni confrontabili (V-14, in contrasto con D6);
  - rifà la proiezione di `technologies.derive` con funzioni private (c3 P2-02, C1-20);
  - contiene regole per ecosistema (C1-05, P2 dopo la verifica);
  - lock e installazioni npm hanno due vie (c3 P3-01).
- **`coverage.py`**. `PACKAGE_READERS` è scritto a mano (C1-13, P2): oggi copre tutti i lettori, che però non
  dichiarano da sé se possono nascondere dipendenze. Il riepilogo è solo globale (c4 P1-3 → P2).
- **`scan.py`**. Difetti:
  - `state` aggregato su tutte le 6 fonti (C1-10, P2);
  - informativi RustSec come findings (C1-01, P1);
  - `stale_feed` anche per un feed in `error` (C1-11, P3);
  - `possible` non conta i candidati malevoli (c4 P1-5, P1);
  - rami npm e toolchain (C1-19, P2);
  - PURL costruito per concatenazione (`:117`);
  - `_unavailable` con la busta ridotta;
  - due `checked` (c4 P3-3);
  - gate su `technologies` (c3 P1-02 → P2).

  È buono il ripiego su `report(None)` con un catalogo rotto, che conserva l'inventario.
- **`preflight.py`**. Il comportamento di oggi è corretto e confinato. È però l'unico punto di `daodan/security/`
  che legge un lockfile (D nella separazione). Copre solo npm e MAL (D nella completezza). Non lascia traccia
  senza catalogo, e con il feed `stale` resta muto (P2 per la traccia). In Verify non ha test.
- **`catalog.py`**. È il modulo più solido per concorrenza e atomicità. I costi: `quick_check` sotto `_gate`
  globale e un feed incoerente che blocca tutti (C1-14, P2); DELETE più INSERT completi (C1-07, P2); nessun
  `user_version` (C1-16, P2); l'ETag di un archivio rifiutato non viene memorizzato (C1-17, P3); file temporanei
  aperti in anticipo (C1-18, P3); lo stesso lock per lo scrittore e per la chiave di firma (C1-25, P3).
- **`sources.py`**. Il punto debole dell'ingestione:
  - tutto o niente per archivio (C1-02, P1);
  - `informational` non letto (C1-01, P1);
  - severità solo GHSA (C1-08, P2);
  - prefissi e PURL dei cicli scritti a mano (C1-12, P1/P2);
  - un feed in errore etichettato come vecchio (C1-11).
- **`transport.py`**. Il codice è corretto e confinato. I limiti globali (768 MiB, 240 s sul tempo totale e non
  sull'inattività) bloccano Ubuntu e rendono fragile npm sulle connessioni lente (C1-06, P1). Manca
  l'incrementale.
- **`distribution.py`**. Integrità e anti-rollback sono di livello alto. Due difetti: la compatibilità in avanti
  rifiuta le fonti sconosciute (C1-03, P1, oggi voluta e testata); i bundle stanno in memoria, due generazioni
  (C1-15, P3: sono normalizzati e compressi, non i 9,35 GiB grezzi).
- **`service.py` + `access.py`**. Readiness onesta. Oltre 16 trasferimenti la connessione si chiude senza 503
  (P3). I grant si rileggono a ogni richiesta (C1-23, P3). Le quote sono contatori per processo. La modalità
  centrale fuori dal loopback non esiste ed è una decisione aperta (D-scope, §8.15).
- **`cli.py` + `runtime.py`**. Il codice 2 vale per `partial`, per un'eccezione e per un errore di argomenti
  (c4 P2-2). Il watch ha un intervallo fisso di 10 s, rilegge lo store degli archi e emette il rapporto intero
  (c4 P2-3). Non c'è un export (c4 P2-7).
- **Pipeline**. L'indipendenza del passo 9 vale solo dopo un guasto del passo 8. È documentata nell'ADR nine-steps
  (c3 P1-01 → P2). I test di questo comportamento girano solo su Modal.
- **`engine_pass.indexed_dependencies`**. Lo store assente non produce lacune (c3 P2-08). L'osservato non si
  distingue dall'indicizzato e resolver e confidenza si perdono (c3 P1-07 → P2). Solo Python porta gli installati
  (c3 P1-08).
- **MCP/HTTP**. Il gate `needs_refresh` arriva senza schema: è la causa diretta di c4 P1-1. Non c'è paginazione
  (c4 P2-4). Freschezza diversa da quella della CLI: MCP e HTTP applicano `query_gate`, la CLI no (c4 P2-6). MCP
  **non** espone `security.json` (c3-verify P2-07).
- **GUI**. Crash su `needs_refresh` (c4 P1-1, P1). Il dettaglio salvato è limitato a 5 avvisi e nessuna
  superficie apre `security.json` per intero (c4 P1-2, P1). Le righe hanno come id l'indice. Le ragioni restano
  in inglese (c4 P3-1). Tono `danger` per ogni finding (c4 P3-4, contrasto con Sigrid discutibile).

### 2.3 Grafo delle dipendenze (import)

Frecce piene: import a livello di modulo. Frecce tratteggiate: import pigri dentro una funzione. Le etichette
`priv` indicano l'uso di funzioni private di un altro modulo. Gli import verso le librerie esterne sono annotati
nei nodi.

```mermaid
flowchart LR
  subgraph core["daodan/core"]
    ECO["ecosystems<br/>(packaging.utils)"]
    VER["versions<br/>(packaging, semver,<br/>nodesemver, poetry.core)"]
    GA["graph_algorithms"]
    CONF["confinement"]
    DBI["database_identity"]
    SH["shared"]
    NG["network_guard"]
    EP["egress_proxy"]
    ENG["engine_pass"]
    PRE["premap / premap.npm_lock"]
    TEC["technologies"]
    SR["service_registry"]
    STK["stack_recognition"]
    RS["run_store"]
    PIPE["pipeline.CheckDependencies"]
    NODE["preparation/node.py"]
    MCP["mcp_service / mcp_server / app"]
  end
  subgraph sec["daodan/security"]
    SRC["sources"]
    CAT["catalog"]
    TRN["transport"]
    MAT["matching"]
    INV["inventory"]
    COV["coverage"]
    SCAN["scan"]
    PF["preflight"]
    DIST["distribution<br/>(cryptography Ed25519)"]
    ACC["access"]
    SVC["service"]
    CLI["cli"]
    RT["runtime"]
  end
  SRC --> ECO
  CAT --> CONF & DBI & SH & SRC
  CAT -.update.-> TRN
  TRN --> NG & EP & SRC
  MAT --> GA & VER
  INV --> ECO & VER & CAT
  INV -.priv _is_excluded.-> SR
  INV -.priv _left_out.-> STK
  INV -.priv _resolved_libraries.-> TEC
  COV --> ECO
  SCAN --> CONF & ECO & VER & CAT & MAT & COV & INV
  SCAN -.-> ENG & PRE & TEC
  SCAN -.priv _write_json_atomic.-> RS
  PF --> CAT & SCAN
  PF -.npm_lock.-> PRE
  DIST --> CONF & CAT & SRC & TRN
  ACC --> CONF
  SVC --> CAT & DIST & RT & ACC
  CLI --> CAT & RT & SCAN
  CLI -.-> ECO & DIST & SVC & ACC
  PIPE -.-> SCAN
  NODE -.-> PF
  MCP -.-> SCAN
```

Osservazioni sul grafo, verificate sugli import di ogni file:

1. Il percorso di scansione (`scan`, `inventory`, `matching`, `coverage`, `catalog`) non importa `transport` né
   `cryptography`. `catalog` carica `transport` solo dentro `update`. La scansione quindi non può fare rete.
2. Non ci sono cicli tra i moduli di `daodan/security/`. `preflight` dipende da `scan`, non il contrario.
3. Ci sono quattro dipendenze da funzioni private di altri moduli: tre in `inventory`, una in `scan`. Sono i punti
   d'attrito della proiezione che va spostata in `daodan/core/` (C1-05, C1-20).
4. `preflight` è l'unico modulo di `daodan/security/` che importa un lettore del pre-map (`premap.npm_lock`). È il
   segno nel grafo della non conformità del §1.5.
5. `key` arriva per tre strade: `ecosystems.key`, la ri-esportazione in `sources` e quella in `catalog`
   (`catalog.py:17`). `inventory.py` le usa in modo misto (C1-21).
6. I chiamanti esterni sono quattro: `pipeline.CheckDependencies` → `scan.run`; `mcp_service`/`app` →
   `scan.snapshot`; `preparation/node.py:768` → `preflight`; `daodan/__main__.py:37` → `cli`. Nessun chiamante
   esterno usa `matching` o `catalog` direttamente. È il confine naturale per la funzione pura di confronto
   proposta nel resto del documento.
