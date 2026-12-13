## 11. Strategie di integrazione per ogni ecosistema

Questa sezione dice come ogni voce della matrice del §3 entra nel controllo delle dipendenze secondo la regola del
proprietario (`AGENTS.md:27-49` e l'ADR accettato
`docs/adr/2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md`). Il passo 9 non compare
mai come esecutore. Ogni fatto nasce nel passo proprietario, con lo strumento ufficiale della tecnologia. Il passo 9
riceve la riga del registro, lo schema in `daodan/core/versions.py` e, solo se la fonte non arriva come archivio OSV
del bucket, un adattatore del catalogo. Stato attuale, conteggi e dimensioni sono quelli del §3, con le correzioni
D7. Qui si ripetono solo dove decidono la priorità. Gli identificativi `PRB-` e `LAC-` rimandano ai §6 e §5.

### 11.1 Come leggere le schede

Ogni scheda copre la valutazione di copertura in otto punti, che la regola chiama criterio di completamento:

| Punto della regola | Dove sta nella scheda |
|---|---|
| (1) dipendenze che diventano identificabili | «Evidenza prodotta» |
| (2) campi dell'inventario e prova | «Evidenza prodotta»: `kind` e ruolo della versione, origine, ambiente, posizione, produttore `tool@version` |
| (3) identità nel registro `daodan/core/ecosystems.py` | «Identità» |
| (4) schema noto a `versions.py` | «Versioni»: oracolo ufficiale e adattatore |
| (5) fonte degli avvisi con licenza verificata | «Avvisi» |
| (6) estensione del registro | «Lavoro», voce **Reg** |
| (7) adattatore del catalogo | «Lavoro», voce **C** |
| (8) test, App e documentazione | «Lavoro», voce **T** |

Le voci di «Lavoro» sono: **A** analizzatore e integrazione del build tool (passi 3-4), **K** preparazione e
installazione in Kiri, **S** indice SCIP (passo 6), **D** osservatore dinamico (passo 7), **Reg** registro, **V**
motore delle versioni (`daodan/core/versions.py` e i moduli per schema proposti in Appendice A.5), **C** adattatore
del catalogo (`daodan/security/sources.py`, `catalog.py`), **T** test, App, documentazione. «—» vuol dire nessun
lavoro. La scala delle priorità è quella del §3.11.

**Regole comuni.** Valgono per ogni scheda e non si ripetono.

1. **Strumento ufficiale, solo in Kiri (D11).** Ogni comando che può eseguire codice del progetto o delle dipendenze
   (plugin Maven e Gradle, script di Composer, `mix`, `dart pub`, `swift package`, `cargo`, Bundler) gira solo nel
   container e ha un test con un file del progetto che, se eseguito, lascia un segno. Senza container il passo è una
   lacuna con la causa. Il passo 9 non lancia nessuno di questi comandi.
2. **`VERSION_RULES` (D11).** Dove lo strumento si comporta in modo diverso per intervallo di versioni, la regola
   entra nella tabella dell'esperto solo con le quattro condizioni: versione letta dallo strumento ufficiale,
   parametro documentato o letto nel sorgente con il file accanto, comportamento misurato su un progetto reale con il
   log nel benchmark, test. Ogni riga ha la sua riga in `docs/upstream-gaps.md`. Le righe nominate nelle schede sono
   **candidate**: senza misura non entrano. La forma attuale della tabella
   (`daodan/core/preparation/node.py:276-284`, tupla `(package, range, variable, value)`) imposta solo una variabile
   d'ambiente per il dimensionamento. Una riga che sceglie la forma di un comando (per esempio `dotnet list package`
   contro `dotnet package list`) chiede di estendere quella forma: è una decisione aperta, da prendere nella prima
   modifica che ne ha bisogno.
3. **Memoria (D11).** Ogni esperto, launcher o analizzatore nuovo scrive nel suo file tre cose: con che cosa lo
   strumento conta CPU e memoria nel container; quale suo parametro riceve `container.shape`, o perché non serve;
   come un processo chiuso per memoria arriva alla persona come causa. «Da misurare» vuol dire che nessuna fonte letta
   il 2026-12-13 lo stabilisce.
4. **Identità (D5).** `component_id` = hash del PURL con i qualificatori d'origine (`repository_url`, `vcs_url`),
   più ambiente e, per le copie installate, posizione. Un'origine fuori dall'elenco consentito del registro dà
   `unsupported_source` (`git_source`, `path_source`, `private_registry`).
5. **Versione da confrontare (D6).** Valgono solo `installed`, `locked` e `resolved`; una risoluzione fresca
   (`resolved`, ruolo `resolved_fresh` di c2) porta `observed_at` ed è dichiarata come tale (§9.2). SCIP e dinamico
   provano l'uso e servono alla priorità di presentazione. L'adattatore da simbolo SCIP a coordinata del registro
   sta nel passo 6 (PRB-16).
6. **Abilitare un feed.** Servono `osv`, i prefissi accettati per feed (PRB-03), uno `scheme` supportato da
   `versions.py` (PRB-10) e, dove serve, l'ecosistema per release o sotto-namespace (PRB-04). Se ne manca uno, il feed
   resta spento: altrimenti c'è un P0 latente (§6.1).
7. **Preventivo (D1).** Kiri blocca una radice solo se una release esatta, che la preparazione ha già estratto con
   origine pubblica verificata, combacia con un record MAL del catalogo locale. Il confronto usa il matcher centrale,
   con qualunque forma di intervallo OSV, attraverso `security.refuse`. Il comportamento con feed stantio o assente
   e con le vulnerabilità ordinarie è la tabella di decisione del §8.4. Dove la scheda dice
   «n.a.», il feed non ha record MAL o Daodan non installa nulla per quella voce.
8. **T di base.** Test del produttore su un output registrato dello strumento (L0). Test differenziale
   dell'adattatore contro l'oracolo su Modal, mai in Verify. Test del segno per ogni comando nuovo. Benchmark B1
   (schemi) e B3 (progetti reali). Riga aggiornata in `docs/plans/copertura-dipendenze.md`. Sezione di copertura di
   sicurezza nella scheda dello strumento in `docs/reference/build-tools/` (PRB-78). Nell'App e in MCP non entra
   nessun ramo per tecnologia (PRB-42): la copertura per ecosistema arriva dal rapporto v2 (PRB-65). La
   documentazione si rivede leggendola.

### 11.2 JavaScript e TypeScript

#### npm

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | passi 3-4 (`daodan/core/premap/npm_lock.py`, Renovate), Kiri (`npm_installed.cjs` con Arborist `loadActual`), passo 6 (scip-typescript), passo 7 (`daodan/core/dynamic/javascript.py`) |
| Evidenza prodotta | `locked` da `package-lock.json` e `npm-shrinkwrap.json`. `installed` da Arborist con `location`, `alias`, `tag`, `observed_at`. Riferita e osservata solo come uso |
| Identità | `pkg:npm/%40scope/nome@v`. Origine: tarball pubblico del registro (quelli non pubblici sono esclusi a `npm_lock.py:117-120`). Una copia installata porta la sua `location` (D5): due installazioni dello stesso nome@versione in cartelle diverse restano due componenti |
| Versioni | node-semver, già in `versions.py`. La parità con lo strumento npm gira solo su Modal (PRB-46) |
| Avvisi | OSV `npm` (MAL 226.013, GHSA 8.351), nel catalogo |
| Preventivo | **sì, oggi**, ma il lock lo legge `daodan/security/preflight.py`, chiamato da `daodan/core/preparation/node.py:767-776` |
| Oggi | confrontato. Il confine è violato: il passo 9 apre il lock (PRB-23). Senza catalogo il controllo tace (PRB-63) |
| Lavoro | **A**: — (D9: la finestra di freschezza di 900 s resta del produttore, P3 lato produttore). **K**: il parsing del lock passa nella preparazione Node, che chiama `security.refuse` con le coordinate (D1), e le lacune `catalog_missing` e `feed_stale` diventano visibili. **S**, **D**: —. **Reg**: prefissi accettati presi dal registro. **V**: —. **C**: —. **T**: test che fallisce se `daodan/security/` importa un lettore del progetto; un MAL con feed stantio blocca e lascia `feed_stale`; il riepilogo conta il malware (PRB-09) |
| `VERSION_RULES` e memoria | la tabella del Node esiste già (`next <16.5.0`, `node.py:276-284`). Nessuna riga nuova |
| Priorità | **P1** per lo spostamento del parsing (violazione della regola, PRB-23); P2 il resto |

#### pnpm, Yarn, Bun

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | passo 4 per le coordinate dal lock, letto con il gestore del progetto nel container: `pnpm list --lockfile-only --json --depth Infinity` (verificato il 2026-12-13); `bun.lock` testuale, letto da Bun (il formato «JSONC» non compare sulla pagina ufficiale: non accertato); Yarn Berry con il suo comando di elenco (forma JSON stabile: non accertata). Kiri ripristina con il gestore del progetto |
| Evidenza prodotta | `locked` per selezione esatta. `installed` da Arborist solo dove c'è un `node_modules` leggibile (che Arborist legga il layout pnpm: non accertato; Yarn Plug'n'Play non ne ha) |
| Identità | come npm. Origine del registro presa dal lock |
| Versioni | node-semver |
| Avvisi | OSV `npm` |
| Preventivo | **possibile**, ed è il guadagno principale: le coordinate esatte stanno nel lock prima che girino gli script d'installazione. Il feed contiene record MAL |
| Oggi | arriva solo ciò che passa dal modello npm. Nessuna evidenza `locked` (PRB-50) e nessun preventivo (PRB-24) |
| Lavoro | **A**: produttore delle coordinate per gestore (PRB-50). **K**: chiamata a `security.refuse` prima dell'installazione con script. **S**, **D**: —. **Reg**: —. **V**: —. **C**: —. **T**: lock registrato di ciascun gestore; test del segno per lo script `postinstall` di un pacchetto rifiutato |
| `VERSION_RULES` e memoria | candidata: Bun prima della 1.2 usa `bun.lockb` binario, dalla 1.2 `bun.lock` testuale (verificato il 2026-12-13). Per pnpm e Yarn le forme per versione sono da misurare. Memoria: processi Node brevi, con il limite di heap della preparazione Node (`heap_mb`, `node.py`) |
| Priorità | **P1** per il preventivo (PRB-24, LAC-28), P2 per l'evidenza `locked` |

#### Deno e JSR

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | passo 3 (manager Renovate `deno`, che usa i datasource `deno`, `jsr` e `npm`: verificato il 2026-12-13), poi passo 4 con `deno.lock` letto da Deno nel container (formato e `deno info --json`: non accertati) |
| Evidenza prodotta | richieste distinte per datasource: `npm:` (ecosistema npm), `jsr:` (registro JSR), import URL (`https://deno.land/…`) |
| Identità | `npm:` → `pkg:npm`. JSR non ha un tipo PURL (`no_purl_type`) né un ecosistema OSV o GHSA: voce di registro `jsr` senza `osv`. Import URL → `pkg:generic` con l'URL come origine |
| Versioni | node-semver per `npm:`. SemVer per JSR, senza confronto finché manca una fonte |
| Avvisi | npm sì. JSR: **nessuna fonte** |
| Preventivo | per `npm:` come pnpm, quando esisterà il produttore delle coordinate |
| Oggi | `"deno": "npm"` in `daodan/core/premap/renovate.py:1109` manda anche i `jsr:` al modello npm: un pacchetto JSR può ricevere i candidati di un pacchetto npm diverso (PRB-15). Che Renovate 44.239.1 emetta i `jsr:` con quel manager: non accertato |
| Lavoro | **A**: mappatura per `datasource`, non per manager; produttore di `deno.lock`. **K**: preparazione del runtime già presente; `refuse` per le radici `npm:`. **S**, **D**: — (gli osservatori JS valgono anche per Deno solo dove il runner lo prevede). **Reg**: voce `jsr` senza feed. **V**: —. **C**: —. **T**: un `jsr:@std/path` non riceve avvisi npm e diventa `no_feed` |
| `VERSION_RULES` e memoria | candidate sulle versioni del formato di `deno.lock`, da misurare |
| Priorità | **P1** per l'identità (PRB-15); P2 per la copertura (LAC-06, D4), che oggi arriva al massimo a una lacuna `no_feed` corretta |

### 11.3 Python

#### PyPI (pip, requisiti, tox)

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | passi 3-4 (`requirements`, `python_build`, Renovate; `uv pip compile --universal` in `premap/uv_pip.py`), Kiri (ambienti Python, `preparation/tox.py`), passo 6 (`daodan/core/indexers/python.py:596-601`, `installed_packages`), passo 7 (`python_record.py` con `importlib.metadata`) |
| Evidenza prodotta | `installed` dall'ambiente ripristinato. `resolved_fresh` da `uv pip compile`, che oggi ha lo stesso `kind` di un lock (PRB-19). Indice di provenienza dove lo strumento lo dice |
| Identità | `pkg:pypi/<nome PEP 503>`. Origine: l'indice. Un indice privato oggi non si vede (PRB-13) |
| Versioni | PEP 440 con `packaging` 26.4 (comportamento della 26.4 contro la 26.3 sulle prerelease: non accertato) |
| Avvisi | OSV `PyPI` (MAL 12.180, PYSEC 8.029, GHSA 7.057). I 12 record `OSV-` vengono scartati da `sources.py:27` |
| Preventivo | **possibile**: le build di sdist e i backend PEP 517 eseguono codice. Coordinate dal pylock (scheda uv) prima di `uv sync` |
| Oggi | confrontato, ma la risoluzione fresca vale come risolta e l'indice non entra nell'identità |
| Lavoro | **A**: `kind=resolved` con `observed_at` (ruolo `resolved_fresh`, §9.2) per `uv pip compile`; origine nel fatto (D5). **K**: `refuse` prima del ripristino. **S**: —. **D**: identità dell'osservato legata al componente installato (PRB-47). **Reg**: prefisso `OSV` accettato; origini consentite (`https://pypi.org/simple`). **V**: differenziale contro `uv` (PRB-45). **C**: —. **T**: un pacchetto da indice privato con un omonimo pubblico affetto diventa `private_registry`, non `affected` |
| `VERSION_RULES` e memoria | nessuna riga nuova. Memoria: quella degli ambienti Python della preparazione |
| Priorità | **P1** (preventivo e origine dell'indice, PRB-24, PRB-13) |

#### uv

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | passo 4: `uv export --format pylock.toml`, già eseguito a `daodan/core/premap/uv.py:25` |
| Evidenza prodotta | `locked` da `[[packages]]` del pylock con `name`, `version`, `marker` e indice (`packages.index`). Gli archi `[[packages.dependencies]]` esistono nella specifica (c3-verify) |
| Identità | `pkg:pypi`, con l'indice come origine. Secondo la specifica `version` «MUST NOT» comparire per le voci vcs e directory, e un nome può ripetersi con `marker` diversi |
| Versioni | PEP 440 |
| Avvisi | OSV `PyPI` |
| Preventivo | **possibile**: coordinate dal pylock prima di `uv sync` |
| Oggi | il produttore scarta le versioni (`premap/uv.py:74-112`). L'ADR collect-dependencies afferma che uv dà grafi: va corretto con questa modifica (critica §4.1.7) |
| Lavoro | **A**: conservare le versioni. Le voci vcs, directory e archivio restano senza versione (`unresolved_version`, mai `checked`). I `marker` si conservano, e si sceglie la voce valida solo dove un fatto dice quale ambiente si usa; altrimenti restano tutte. **K**: `refuse` prima di `uv sync`. **S**, **D**: —. **Reg**: —. **V**: —. **C**: —. **T**: pylock con una voce vcs e un nome ripetuto per marker |
| `VERSION_RULES` e memoria | candidata: la versione di uv da cui esiste `--format pylock.toml` (intervallo non accertato oggi) |
| Priorità | **P1** (PRB-19, confermato dalle verifiche) |

#### Poetry

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | passo 4: `premap/poetry.py` con `poetry show --format json` (Poetry 2.5; non combinabile con `--tree`, verificato il 2026-12-13) |
| Evidenza prodotta | oggi `resolved` ma è il lock. Mancano indice e `source` |
| Identità | `pkg:pypi` con la `source` del lock come origine |
| Versioni | PEP 440. Le richieste passano da `poetry-core`: è un dialetto di richiesta, non uno schema |
| Avvisi | OSV `PyPI` |
| Preventivo | possibile dal lock |
| Oggi | confrontato senza origine |
| Lavoro | **A**: ruolo `locked` e origine (PRB-13). **K**: `refuse` prima di `poetry install`. Altre voci: — |
| `VERSION_RULES` e memoria | nessuna nota oggi |
| Priorità | **P1** per l'origine (`source` del lock, parte di PRB-13, T-20); P2 per il ruolo `locked` (PRB-48) |

#### Pipenv, PDM, Hatch, conda

| Voce | Proprietario e strumento ufficiale | Evidenza e identità | Versioni | Avvisi | Prev. | Oggi | Lavoro | `VERSION_RULES` e memoria | P. |
|---|---|---|---|---|---|---|---|---|---|
| Pipenv | passo 4: `Pipfile.lock` letto dallo strumento nel container (il comando adatto, per esempio un'esportazione dei requisiti bloccati: non accertato) | `locked`, `pkg:pypi` con le `sources` del lock come origine | PEP 440 | OSV `PyPI` | possibile, dopo il produttore | solo `Pipfile` da Renovate `pipenv` | **A** produttore; **K** `refuse`; **T** lock registrato; riga 51 del piano | da misurare | P2 |
| PDM | passo 4: `pdm.lock` letto da PDM nel container (forma JSON di elenco: non accertata) | `locked`, `pkg:pypi` | PEP 440 | OSV `PyPI` | possibile, dopo il produttore | solo dichiarazioni `pep621` | come Pipenv | da misurare | P2 |
| Hatch | Kiri e passo 6: Hatch non ha un lock proprio (non accertato), quindi la prova è l'ambiente installato dall'indicizzatore Python | `installed`, `pkg:pypi` | PEP 440 | OSV `PyPI` | — | `python_manifests.py:82-83` legge `tool.hatch.envs.*.dependencies` | **A**: —; **K**/**S**: registrare l'ambiente Hatch come ambiente distinto (D5) | — | P3 |
| conda, Mamba | passo 4: `conda-lock.yml` o `conda list --json` nell'ambiente del container | `installed`, `pkg:conda` (`build`, `channel`, `subdir`) | schema conda: nessun adattatore | **nessuna**: conda non è nello schema OSV né nel bucket | no | nessun lettore | **Reg**: voce `conda` senza feed, `no_feed`; il resto solo con una fonte | — | P3 |

### 11.4 Rust e Go

#### crates.io (Cargo)

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | passi 3-4 (`daodan/core/premap/cargo.py` con `cargo metadata --locked --format-version 1`), Kiri (`preparation/rust.py`), passo 6 (rust-analyzer SCIP), passo 7 (`daodan/core/dynamic/callgrind.py:206-211`) |
| Evidenza prodotta | `resolved` con `source` per ogni pacchetto, oggi scartato (`premap/cargo.py:42-65`, usato solo per marcare `local`) |
| Identità | `pkg:cargo/nome@v`. Elenco consentito di due origini: `registry+https://github.com/rust-lang/crates.io-index` e `sparse+https://index.crates.io/`. Cargo dichiara che il valore dopo `+` non è definito e che possono nascere nuovi tipi di sorgente: tutto il resto, compresi i prefissi ignoti, dà `unsupported_source` |
| Versioni | SemVer con il dialetto Cargo (`versions.py:158-173`). Differenziale contro il crate `semver` della versione di Cargo fissata (PRB-45) |
| Avvisi | OSV `crates.io` (GHSA 1.658, RUSTSEC 1.622, MAL 26). Informativi, ritirati esclusi: 272 unmaintained, 244 unsound, 7 notice. RustSec è CC0, con il contenuto importato da GHSA in CC-BY 4.0 |
| Preventivo | possibile, perché `build.rs` e le proc-macro eseguono codice. Che `cargo metadata` non esegua `build.rs` è **non accertato**: test con il segno (D11) |
| Oggi | confrontato senza origine. Una crate git o di un registro alternativo, con lo stesso nome di una crate pubblica, riceve gli avvisi di crates.io |
| Lavoro | **A**: `source` nel fatto ed elenco consentito (PRB-13). **K**: `refuse` prima di `cargo build`. **S**: —. **D**: identità di callgrind legata al componente risolto (PRB-47). **Reg**: origini consentite. **V**: differenziale. **C**: avvisi informativi in `notices`, non come vulnerabilità (PRB-01). **T**: fixture di `cargo metadata` con una crate git omonima di una crate affetta: esito `unsupported_source`; `RUSTSEC-2020-0016` come avviso informativo |
| `VERSION_RULES` e memoria | nessuna riga nota. Memoria: `cargo metadata` non compila; la compilazione di Kiri segue i limiti di parallelismo della preparazione (`WORKERS` in `preparation/base.py`) |
| Priorità | **P1** per l'origine (D3, confermata da c2-verify): falsi positivi e negativi d'identità, limitati alle crate che non vengono dal registro. P1 per gli informativi (PRB-01) |

#### Go (moduli, toolchain e libreria standard)

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | passo 4: `go list -m -json all` nel container (build list di MVS con `Path`, `Version`, `Replace`, `Main`, `Indirect`, verificato il 2026-12-13). Kiri (`preparation/go.py`, `go_modules.py`), passo 6 (scip-go dopo `go mod download`), passo 7 (`daodan/core/dynamic/go.py`, versione `None`) |
| Evidenza prodotta | `resolved` per ogni modulo della build list, con `replace` come origine. Toolchain: `go env GOVERSION` o `go version -m` come componenti `stdlib` e `toolchain` con ruolo distinto (`go1.22` non è `v1.22.0`, r4 E11) |
| Identità | chiave di confronto = percorso del modulo come lo scrive OSV (`affected.package.name`, anche `stdlib` e `toolchain`). `pkg:golang` solo per l'export, perché la definizione PURL dice di abbassare le maiuscole e avverte dei suoi limiti. Un `replace` verso un altro modulo o un percorso locale dà l'identità del sostituto o `path_source` |
| Versioni | adattatore `golang`: prefisso `v`, pseudo-versioni, `+incompatible`. Oracolo `golang.org/x/mod/semver.Compare`, e `go/version.Compare` per le toolchain. Come si comporti `semver` 3.0.4 sulle pseudo-versioni: non accertato, va provato |
| Avvisi | OSV `Go` (GO 4.979, GHSA 5.227, MAL 21), 13,36 MB, CC-BY 4.0, con `modified_id.csv` da 465 KB per l'aggiornamento incrementale. 3.605 record `UNREVIEWED`, 662 con `custom_ranges` |
| Preventivo | basso valore: il download dei moduli non esegue codice e i MAL sono 21. Non necessario |
| Oggi | `unsupported_ecosystem`. `premap/go.py:132-166` registra solo i `require` diretti e ignora `replace`. SCIP porta la stdlib come `github.com/golang/go/src@go1.23` e pseudo-versioni troncate |
| Lavoro | **A**: produttore della build list (PRB-20). **K**: registrare la selezione dopo `go mod download` (c3 P1-08). **S**: adattatore simbolo → modulo (PRB-16); la raggiungibilità di `ecosystem_specific.imports` contro i riferimenti SCIP serve solo alla priorità di presentazione (LAC-31, P3, D6). **D**: identità dell'osservato legata al modulo della build list. **Reg**: `osv=Go`, prefissi `GO`, `GHSA`, `MAL`, `OSV`; `scheme=golang`. **V**: `golang` e `golang_toolchain`. **C**: `review_status` nel record e conteggio dei `custom_ranges` come `uncomparable_record` (PRB-29); ingestione incrementale da `modified_id.csv`. **T**: `golang.org/x/net@v0.17.0` sulla stessa edizione fissata produce gli stessi avvisi di osv-scanner (la query del 2026-12-13 dava 23 GO e 4 GHSA); un `replace` verso un fork non riceve gli avvisi dell'originale; righe 40 e 89 del piano |
| `VERSION_RULES` e memoria | nessuna riga nota per `go list -m -json`. Memoria: che il runtime Go legga i limiti del cgroup per `GOMAXPROCS` dipende dalla versione di Go (dalla 1.25 secondo le note di rilascio, non rilette oggi: non accertato). Parametri candidati: `GOMAXPROCS` e `GOMEMLIMIT` da `container.shape` |
| Priorità | **P1**, il primo da abilitare: un solo comando ufficiale, uno schema vicino a SemVer, un feed incrementale |

### 11.5 JVM

#### Maven

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | passo 4 e Kiri: `dependency:tree` con `outputType=json` e `outputFile` (JSON dalla 3.7.0 del plugin, pagina 3.11.0, verificato il 2026-12-13), oppure `dependency:list`. Daodan fissa la versione del plugin nel comando. Passo 6: `indexers/jvm.py:161-177` esegue già `dependency:build-classpath` ma non registra nulla. Passo 7: `dynamic/jvm.py:143-144` |
| Evidenza prodotta | `resolved` per configurazione e `scope` (cinque scope più `optional`), con il repository di provenienza |
| Identità | `pkg:maven/<groupId>/<artifactId>@v?classifier=…&type=…`. Nome OSV `groupId:artifactId`. Il suffisso `Maven:<URL del repository>` dello schema OSV distingue i repository non centrali. Che OSV `Maven` copra Google Maven e Clojars: non accertato |
| Versioni | adattatore `maven` (ComparableVersion). Oracolo `java -jar maven-artifact-….jar v1 v2`. Candidato: `MavenVersion` di univers, solo sotto parità |
| Avvisi | OSV `Maven` (GHSA 7.320, MAL 2), 10,68 MB |
| Preventivo | parziale e di valore trascurabile: la risoluzione stessa esegue plugin ed estensioni, e i MAL sono 2. Nessuna chiamata a `refuse` finché i MAL restano così pochi |
| Oggi | `unsupported_ecosystem`. Le dichiarazioni arrivano senza versione (`premap/maven.py:13,155`). SCIP dà il nome `maven/<g>/<a>`, l'osservatore il package Java |
| Lavoro | **A**/**K**: produttore delle selezioni risolte (PRB-20, LAC-01). **S**: adattatore simbolo → coordinata (PRB-16). **D**: identità dell'osservato dal jar caricato verso il componente risolto (PRB-47). **Reg**: `osv=Maven`, `scheme=maven`. **V**: `maven`. **C**: —. Jar shaded: lacuna dichiarata (§7.5). **T**: `org.apache.logging.log4j:log4j-core@2.14.1` sulla stessa edizione fissata (la query del 2026-12-13 dava 8 GHSA); test del segno per un plugin del progetto; riga 37 del piano |
| `VERSION_RULES` e memoria | candidata: plugin di dipendenze prima della 3.7.0 senza JSON (serve solo se il progetto impone la sua versione del plugin). Memoria: JVM con heap da `MAVEN_OPTS`. Che la JVM del container legga i limiti del cgroup: da misurare |
| Priorità | **P1** |

#### Gradle (compreso Android)

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | passo 4 e Kiri: script d'inizializzazione su `ResolutionResult` (`getAllDependencies` dalla 1.3, `getAllComponents` dalla 1.10, `getRootComponent` dalla 7.4; Javadoc verificato il 2026-12-13). Lo script init esiste già: oggi registra solo piattaforme e BOM (`premap/gradle.py:198`). `gradle.lockfile` per configurazione, se il progetto lo usa |
| Evidenza prodotta | `resolved` per configurazione (`compileClasspath`, `runtimeClasspath`, varianti Android). `locked` da `gradle.lockfile` |
| Identità | `pkg:maven`, come Maven. Android: artefatti AAR del repository Google Maven |
| Versioni | `maven` |
| Avvisi | OSV `Maven` |
| Preventivo | parziale: la configurazione della build esegue codice. Il controllo vale solo sulle coordinate di `gradle.lockfile` e `verification-metadata.xml`, ed è di valore trascurabile con 2 MAL |
| Oggi | `unsupported_ecosystem` |
| Lavoro | come Maven. **A**: estendere lo script init esistente. **T**: build Android reale con una dipendenza AAR; riga 37 del piano |
| `VERSION_RULES` e memoria | candidata: Gradle prima della 1.10 senza `getAllComponents`. Memoria: `org.gradle.jvmargs` e numero di worker (`org.gradle.workers.max`, predefinito sul numero di processori secondo la documentazione: non riletto oggi) da `container.shape` |
| Priorità | **P1**, con Maven |

#### sbt, Clojure, Ant e Ivy

| Voce | Proprietario e strumento ufficiale | Evidenza e identità | Versioni | Avvisi | Prev. | Oggi | Lavoro | `VERSION_RULES` e memoria | P. |
|---|---|---|---|---|---|---|---|---|---|
| sbt | passo 4 e Kiri (`preparation/sbt.py`): `dependencyTree`. In sbt 1.4+ c'è solo il mini plugin; la versione completa richiede `addDependencyTreePlugin`, da aggiungere come plugin globale dell'utente sbt nel container, mai nel progetto. Il JSON è documentato solo per la 2.x | `resolved`, `pkg:maven` (il suffisso Scala `_2.13` fa parte del nome) | `maven` | OSV `Maven` | parziale | dichiarazioni da Renovate `sbt` | **A**/**K** produttore; riusa registro e adattatore Maven; **T** riga 38 | candidata: sbt 1.x contro 2.x. JVM come Maven | P3 |
| Clojure (CLI, Leiningen) | passo 4 e Kiri (`preparation/clojure.py`): albero di `tools.deps` o di Leiningen (forme stabili: non accertate) | `resolved`, `pkg:maven` per Clojars; coordinate git come `pkg:github` o `pkg:git` (`git_source`) | `maven` | OSV `Maven` (copertura di Clojars: non accertata) | parziale | nessuna dipendenza al passo 9 | come sbt; **T** riga 39 | da misurare | P3 |
| Ant e Ivy | passo 4 e Kiri (`preparation/ant.py`): risoluzione di Ivy con il suo rapporto (formato: non accertato). `ivy.xml` oggi non viene letto | `resolved`, `pkg:maven` | `maven` | OSV `Maven` | parziale | solo target (`premap/ant.py`) | **A**/**K** produttore Ivy; **T** riga 38. `docs/reference/build-tools/ant.md` riceve la sezione di copertura | da misurare | P3 |

### 11.6 .NET

#### NuGet

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | Kiri e passo 6: `dotnet package list --include-transitive --format json --no-restore` dopo il ripristino (`--format json` dall'SDK 7.0.200; la forma `dotnet package list` esiste da .NET 10, prima `dotnet list package`; verificato il 2026-12-13). Daodan porta l'SDK 10.0.404 (`premap/dotnet.py:36`). `packages.lock.json` dove il progetto lo usa. Passo 7: `dynamic/dotnet.py:97-100` |
| Evidenza prodotta | `resolved` per progetto e framework di destinazione, con Requested e Resolved; `locked` da `packages.lock.json` |
| Identità | `pkg:nuget/<id>@v`. Il nome conserva le maiuscole ma il confronto le ignora (nota della definizione PURL): casefold nella chiave del registro |
| Versioni | adattatore `nuget`: quattro segmenti, normalizzazione (zeri iniziali, quarto segmento zero, build tolto), prerelease senza distinzione di maiuscole. Oracolo `NuGet.Versioning`. Candidato: `NugetVersion` di univers, solo sotto parità |
| Avvisi | OSV `NuGet` (GHSA 1.293, MAL 786), 2,93 MB. La base di nuget.org è il GitHub Advisory Database |
| Preventivo | **sì**: i target MSBuild dei pacchetti girano alla build e i MAL sono 786. Coordinate da `packages.lock.json` prima del ripristino, o dall'elenco dopo il ripristino e prima della build (che il ripristino non esegua i target dei pacchetti: non accertato, test del segno) |
| Oggi | `unsupported_ecosystem`. I minimi NuGet passano come versione. SCIP porta la versione dell'assembly (`2.0.0.0`). `preparation/dotnet.py:26-28` ripristina senza `NuGetAudit=false`, quindi l'audit di NuGet (predefinito `all` da `net10.0`) fa un secondo confronto e va in rete (PRB-98) |
| Lavoro | **A**: dichiarazioni con ruolo `minimum` (PRB-44). **K**: produttore delle selezioni (PRB-20); `refuse` prima della build; `-p:NuGetAudit=false`. **S**: adattatore assembly → pacchetto (PRB-16). **D**: identità dell'osservato verso il pacchetto risolto. **Reg**: `osv=NuGet`, `scheme=nuget`, casefold. **V**: `nuget`. **C**: —. **T**: `System.Text.Encodings.Web@4.5.0` sulla stessa edizione fissata (la query del 2026-12-13 dava 1 GHSA); confronto `1.0` contro `1.0.0.0`; riga 41 del piano |
| `VERSION_RULES` e memoria | candidata: SDK precedenti alla 10 usano `dotnet list package` (oggi l'SDK è fissato alla 10, quindi la riga serve solo se il progetto impone il suo SDK con `global.json`). Memoria: GC e numero di nodi MSBuild (`-maxcpucount`) da `container.shape`; lettura dei limiti del cgroup da parte del runtime: da misurare |
| Priorità | **P1** |

Paket (`paket.lock`, formato non accertato) riusa identità, schema e feed di NuGet. Gli serve solo un produttore
nel passo 4: P3.

### 11.7 Ruby e PHP

#### RubyGems (Bundler)

La catena è quella dell'esempio della regola del proprietario: analizzatore Ruby, integrazione Bundler, Kiri, SCIP
Ruby e dinamico Ruby. Il passo 9 confronta soltanto le gem identificate con gli avvisi di RubyGems.

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | passo 3: Renovate `bundler`, che valorizza `lockedVersion` da `Gemfile.lock` (estrattore verificato sul ramo `main` il 2026-12-13; nella 44.239.1 fissata: non accertato). Passo 4: `Gemfile.lock` letto con `Bundler::LockfileParser` nel container (attributi `specs`, `platforms`, `sources`, `checksums`; la stabilità dell'API pubblica non è dichiarata). Kiri: specialista Ruby nuovo (`bundle install` in modalità bloccata). Passo 6: indicizzatore SCIP per Ruby (strumento ufficiale da valutare). Passo 7: osservatore Ruby nuovo |
| Evidenza prodotta | `locked` con gruppo e piattaforma; `installed` dopo il ripristino |
| Identità | `pkg:gem/nome@v?platform=…`. Origine dalle `sources` del lock: rubygems.org, server privato, git o path |
| Versioni | adattatore `gem` (`Gem::Version`). Candidato: `RubygemsVersion` di univers, solo sotto parità |
| Avvisi | OSV `RubyGems` (MAL 4.378, GHSA 1.241), 5,5 MB. RubySec arriva solo attraverso GHSA e OSV |
| Preventivo | **sì**: le estensioni native eseguono `extconf.rb` all'installazione e i MAL sono 4.378 |
| Oggi | `unsupported_ecosystem`. Il registro non ha lettori per `rubygems`. Renovate scarta `lockedVersion` (`premap/renovate.py:1136` tiene solo `currentValue`) |
| Lavoro | **A**: prima la misura di `lockedVersion` (PRB-18), con la regola di decisione scritta nel README del benchmark prima della misura: si accetta come `locked` solo se coincide con il lock letto da Bundler su ogni voce dei progetti misurati, e il numero dei progetti si fissa prima. Se non basta, produttore con `Bundler::LockfileParser`. **K**: specialista Ruby; `refuse` prima di `bundle install`. **S**: indicizzatore Ruby. **D**: osservatore Ruby. **Reg**: lettori per `rubygems`, poi `osv=RubyGems` e `scheme=gem`. **V**: `gem`. **C**: —. **T**: `nokogiri@1.13.0` sulla stessa edizione fissata (la query del 2026-12-13 dava 31 GHSA); gem con estensione nativa rifiutata prima di `extconf.rb` (test del segno); riga 63 del piano |
| `VERSION_RULES` e memoria | candidate: gli intervalli di Bundler in cui cambia il formato del lock (per esempio la sezione `CHECKSUMS`), da misurare. Memoria: parallelismo di `bundle install` e della compilazione delle estensioni native da `container.shape`, da misurare |
| Priorità | **P1** per il produttore del lock (come `copertura-dipendenze.md:104`); feed e adattatore subito dopo il produttore |

#### Packagist (Composer), compreso Drupal

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | passo 3: Renovate `composer` (che l'estrattore valorizzi `lockedVersion`: non accertato). Passo 4 e Kiri: `composer show --locked --format=json` nel container (verificato il 2026-12-13), con i repository del `composer.lock` |
| Evidenza prodotta | `locked` con `packages` e `packages-dev` (`scope`), URL del repository |
| Identità | `pkg:composer/vendor/nome` in minuscolo. Drupal: ecosistema OSV `Packagist:https://packages.drupal.org/8`, cioè un sotto-namespace di repository (PRB-04). Un pacchetto da repository privato con lo stesso nome dà `private_registry` |
| Versioni | adattatore `composer`: normalizzazione a quattro componenti e stabilità di `composer/semver` (MIT), con un port. `ComposerVersion` di univers è solo una sottoclasse SemVer e non basta. `dev-*` è un riferimento mobile (`floating_tag`) |
| Avvisi | OSV `Packagist` (GHSA 6.711, DRUPAL 925, MAL 1), 11,6 MB. FriendsOfPHP Unlicense, Drupal MIT. Avvisi presenti solo nell'API di Packagist e non in OSV: possibile FN, non accertato |
| Preventivo | possibile (gli script di Composer), ma di valore basso con 1 MAL |
| Oggi | `unsupported_ecosystem`, solo dichiarazioni |
| Lavoro | **A**: misura di `lockedVersion` con la stessa regola di RubyGems, poi produttore Composer. **K**: specialista PHP nuovo, ripristino con `--no-scripts` dove basta. **S**, **D**: indicizzatore e osservatore PHP, da valutare dopo il lock (punto 3 del piano). **Reg**: `osv=Packagist` con il sotto-namespace Drupal, `scheme=composer`. **V**: `composer`. **C**: ecosistema con suffisso di repository (PRB-04). **T**: `guzzlehttp/guzzle@7.4.0` sulla stessa edizione fissata (la query del 2026-12-13 dava 14 GHSA); un modulo Drupal; riga 64 del piano |
| `VERSION_RULES` e memoria | candidate: Composer 1 contro 2, se il formato del lock differisce (non accertato). Memoria: limite di memoria di Composer (`COMPOSER_MEMORY_LIMIT`, variabile documentata, non riletta oggi) da `container.shape` |
| Priorità | **P1** per il produttore del lock (`copertura-dipendenze.md:104`, LAC-04). d1 lo dava a P2: il motivo della correzione è nel §3.12, nota 11 |

### 11.8 Ecosistemi con un feed OSV piccolo (D4)

Abilitare il feed costa poco: archivi da 12 KB a 3,7 MB, licenze CC0, CC-BY o Apache-2.0. Per la regola del
proprietario il passo 9 aggiunge valore solo quando il passo proprietario registra release risolte. Fino ad allora un
feed acceso darebbe solo `uncertain` o `unresolved_version`. Per questo l'abilitazione è P2 ed è una task legata alla
task del suo produttore. r5 metteva Hex, Pub, SwiftURL e Julia a P1 senza un produttore: qui scendono per questo
motivo. Nessuno di questi feed ha record MAL, quindi il preventivo non si applica, anche dove le build eseguono
codice. I comandi che eseguono codice restano comunque in Kiri con il loro test del segno.

| Voce | Proprietario e strumento ufficiale | Evidenza e identità | Versioni | Avvisi | Oggi | Lavoro | `VERSION_RULES` e memoria | P. |
|---|---|---|---|---|---|---|---|---|
| Elixir · Mix · Hex | passo 4 e Kiri: `mix.lock` letto da Mix nel container (`mix deps` non ha un output JSON, verificato il 2026-12-13: serve una lettura del lock con l'API di Mix, forma da provare) | `locked`, `pkg:hex/nome@v` (namespace = organizzazione Hex privata, `private_registry`) | `Version` di Elixir (SemVer 2.0) per le release; il dialetto `~>` solo se serve | OSV `Hex` (EEF 387, GHSA 123), 1,38 MB. CC-BY per il contenuto scritto da EEF; i container CNA di terzi seguono i termini di CVE.org. 425 intervalli `GIT` | `mix.exs` in parte | **A**/**K** produttore; **Reg** `osv=Hex`, prefisso `EEF`; **V** `hex`; **C** conteggio degli intervalli `GIT` (PRB-82); **T** riga 68 | da misurare | P2 |
| Erlang · Rebar3 | passo 3: manager Renovate `rebar` mappato su `hex` (PRB-17); passo 4: `rebar.lock` letto da Rebar3 nel container (comando: non accertato) | `locked`, `pkg:hex` | come Hex | OSV `Hex` (l'ambito EEF comprende Erlang) | scartato senza lacuna | **A** mappatura e produttore; il resto riusa Hex; **T** riga nuova nel piano (oggi solo «valutare», riga 68) | da misurare | P2 |
| Gleam | passo 3: Renovate `gleam` → `hex`; passo 4: `manifest.toml` (struttura: non accertata) | `locked`, `pkg:hex` (non esiste un tipo `gleam`) | come Hex | OSV `Hex` (l'ambito EEF comprende Gleam) | scartato senza lacuna | come Rebar3 | da misurare | P2 |
| Runtime Erlang/OTP | Kiri: versione installata della toolchain | `installed`, `pkg:otp` | schema OTP: non accertato | gli avvisi EEF su OTP sono intervalli `GIT` su `github.com/erlang/otp`, oggi scartati (`sources.py:56`) | non registrato | **K** componente di toolchain; nessun confronto finché non c'è un adattatore `GIT` | — | P3 |
| Dart/Flutter · Pub | passo 4 e Kiri (preparazione Dart nuova, con `flutter` per i progetti Flutter): `dart pub deps --json` (verificato il 2026-12-13; campi non documentati) o `pubspec.lock` | `locked`, `pkg:pub`. Origine `hosted` (pub.dev o altro URL), `git`, `path`, `sdk` | `pub_semver`: il build entra nell'ordine, mentre `semver` 3.0.4 lo ignora, quindi serve un port breve | OSV `Pub`: 14 GHSA (2 ritirati), 26 KB | `pubspec.yaml` e `melos.yaml` | **A**/**K** produttore; **Reg** `osv=Pub`; **V** `pub`; **T** riga 65 | da misurare | P2 |
| SDK Dart e Flutter | Kiri e passo 4 (toolchain) | `pkg:generic` | schema del prodotto | nessuna; endoflife.date non ha `flutter` né `dart` (verificato il 2026-12-13) | toolchain dichiarata | **Reg** voce senza feed | — | P3 |
| SwiftPM | passo 4: `Package.resolved` (`pins` con `identity`, `location`, revisione e versione; formato non riletto oggi). Kiri: `swift package resolve` e `show-dependencies --format json` dove la toolchain Linux basta (stabilità del formato: non accertata). I pacchetti solo Apple restano una lacuna | `locked`, `pkg:swift/<host>/<owner>/<nome>` (namespace obbligatorio). Chiave di confronto = URL normalizzato del repository, come in OSV `SwiftURL` (PRB-56) | SemVer dei tag. Il build è ignorato da `semver` 3.0.4: verificare che SwiftPM lo ignori (non accertato) | OSV `SwiftURL`: 68 GHSA (3 ritirati), 122 KB | `Package.swift` in parte | **A**/**K** produttore; i plugin di build girano solo in Kiri; **Reg** `osv=SwiftURL`, chiave per URL; **T** riga 66 | da misurare | P2 |
| Haskell · Cabal | passo 4 e Kiri: `dist-newstyle/cache/plan.json` («intended for integrating cabal with external tooling», senza schema documentato: parser ufficiale `cabal-plan`) o `cabal.project.freeze` | `resolved`, `pkg:hackage` | PVP: `1.0 < 1.0.0`, port breve | OSV `Hackage`: HSEC 42, CC0 | solo una lacuna di manifesto; Renovate `haskell-cabal` scartato | **A** mappatura e produttore; **Reg** `osv=Hackage`, prefisso `HSEC`; **V** `pvp`; **T** riga 70 | candidate: la forma di `plan.json` per versione di cabal, da misurare | P2 |
| Haskell · Stack | passo 4 e Kiri: `stack ls dependencies json` (verificato il 2026-12-13), `stack.yaml.lock` | `resolved`, `pkg:hackage` | PVP | come Cabal | `stack.yaml` come workspace | come Cabal | da misurare | P2 |
| GHC | Kiri: compilatore come toolchain | componente `GHC` dell'ecosistema OSV omonimo | PVP | OSV `GHC`: HSEC 3 | non registrato | **K** componente di toolchain; **Reg** `osv=GHC` | — | P2, con Cabal |
| Julia · Pkg | passo 4 e Kiri: `Manifest.toml` letto da `Pkg` nel container, con nome, UUID, versione, `git-tree-sha1`, `repo-url` | `locked`, `pkg:julia/nome@v?uuid=…`. Chiave `(nome, uuid)` (PRB-52) | `VersionNumber`: il build entra nell'ordine (3.689 confini con `+build`), port breve | OSV `Julia`: JLSEC 2.810 (97% sui `_jll`, CVE in `upstream`), 3,67 MB, CC-BY | `Project.toml` con i nomi, senza UUID | **A**/**K** produttore; **Reg** chiave composta; **V** `julia`; **C** lettura di `upstream` come arricchimento (PRB-05); **T** riga 71 | candidata: `manifest_format` 2.0 da Julia 1.7, 2.1 da Julia 1.13 (verificato il 2026-12-13) | P2 |
| R · CRAN · renv | passo 4 e Kiri: `renv.lock` con `renv::lockfile_read` (verificato il 2026-12-13) | `locked`, `pkg:cran`, con il repository del lock | `numeric_version`: la versione più corta viene prima, port breve | OSV `CRAN`: RSEC 14, Apache-2.0, 12 KB | nessun lettore | **A**/**K** produttore; **Reg** `osv=CRAN`, prefisso `RSEC`; **V** `cran`; **T** riga 73 | da misurare | P2 |
| R · Bioconductor | come CRAN | `pkg:generic`: il tipo `bioconductor` non esiste | `numeric_version` | `Bioconductor` è nello schema OSV ma l'archivio risponde 404. RSEC dichiara di coprirlo ma non ha dati: fonte senza dati | nessuno | **Reg** voce senza feed, `no_feed` | — | P3 |
| OCaml · opam | passo 4 e Kiri: `opam list` nello switch del container o `*.opam.locked` (forma JSON: non accertata) | `resolved`, `pkg:opam` (il tipo esiste) | ordinamento di opam in stile Debian (`~` prima della fine). `DebianVersion` di univers non è garantita equivalente: port dedicato sotto parità | OSV `opam`: OSEC 36, CC0, 102 KB. 55 intervalli `GIT` | `dune-project` con lacuna | **A**/**K** produttore; i comandi `build` dei pacchetti girano solo in Kiri; **Reg** `osv=opam`, prefisso `OSEC`; **V** `opam`; **T** riga 72 | da misurare | P2 |

### 11.9 Linguaggi senza fonte OSV

Per questi ecosistemi il lavoro si ferma all'identità visibile: il registro riceve la voce, il produttore emette il
componente e il passo 9 lo mostra come `no_feed`. Oggi i manager Renovate di CocoaPods, `cpanfile` ed Elm scartano i
pacchetti senza lacuna (PRB-17). La prima correzione è renderli visibili. Senza una fonte non c'è preventivo. Nessuna
riga `VERSION_RULES` è nota e la memoria non conta: i produttori leggono un lock.

| Voce | Proprietario e strumento ufficiale | Identità | Versioni | Avvisi | Oggi | Lavoro | P. |
|---|---|---|---|---|---|---|---|
| CocoaPods | passo 3 (Renovate `cocoapods`), passo 4 (`Podfile.lock`). Build solo su macOS, fuori da Kiri | `pkg:cocoapods` | SemVer | **nessuna**: CocoaPods non è nello schema OSV né in GHSA | scartato senza lacuna | **A** mappatura; **Reg** voce `cocoapods`, `no_feed`; **T** riga 67 | P3 |
| Carthage | passo 4 (`Cartfile.resolved`) | nessun tipo PURL; per le origini GitHub `pkg:github` con il commit | tag o commit | nessuna diretta. Passare da `SwiftURL` con l'URL del repository: non accertato | nessun percorso | **Reg** voce senza feed | P3 |
| LuaRocks | passo 4 (`luarocks list --porcelain`) | `pkg:luarocks` (il tipo esiste) | schema dei rockspec | nessuna | nessuno | **Reg** voce senza feed | P3 |
| Perl · CPAN | passo 3 (Renovate `cpanfile`), passo 4 (`cpanfile.snapshot` di Carton) | `pkg:cpan` | `version.pm` | **CPANSA-DB** (Artistic-2.0), distribuito come pacchetto CPAN, non in formato OSV. 134 record Homebrew usano la strategia `cpansa` | scartato senza lacuna | **A** mappatura; **Reg** voce con `source_available`. Un adattatore del catalogo per CPANSA (**C**) e lo schema `version.pm` (**V**) solo dopo una misura su più progetti | P3 |
| Zig | passo 4 (`build.zig.zon`, con hash del contenuto), Kiri (`zig build --fetch`) | nessun tipo PURL; `pkg:generic` con URL e hash | hash del contenuto | nessuna | solo passi di build | **Reg** voce senza feed | P3 |
| Nim, Crystal, Elm, Unity (UPM) | nessun produttore | nessun tipo PURL | — | nessuna | Renovate `elm` e `unity3d` scartati | fuori ambito con lacuna visibile (§11.14) | P3 |

### 11.10 Build nativi e codice incorporato

#### CMake

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | passo 4 e Kiri (`premap/cmake.py` con il file API, `preparation/cmake.py`); passo 6 (indicizzatore clang). Fonte ufficiale con nome e versione trovata: da CMake 4.1, l'oggetto `configureLog` v1 del file API e il configure log con gli eventi `find_package-v1` (`name`, `version_request`, `found.path`, `found.mode`, `found.version`), più `link.commandFragments` con `role: libraries` per i file collegati. Il proprietario del file si trova con `dpkg-query -S`, `rpm -qf` o `apk info --who-owns` nel container |
| Evidenza prodotta | `resolved` per ogni pacchetto trovato, con versione, percorso, ambiente (immagine di Kiri o del progetto) e pacchetto di sistema proprietario |
| Identità | quella del pacchetto di sistema proprietario (§11.11). Senza proprietario: copia locale con `checksum`, senza confronto |
| Versioni | quella del gestore di sistema |
| Avvisi | i feed della distribuzione |
| Preventivo | n.a. |
| Oggi | gli header di sistema arrivano dal passo 6 con il gestore `.`, la versione sanificata (`:`, `~` e `+` diventano `_`) e il nome del pacchetto binario (`daodan/core/indexers/clang_run.py:198-218`, PRB-21) |
| Lavoro | **A**/**K**: fatto strutturato da `find_package-v1` e da `commandFragments`. **S**: escludere i riferimenti con gestore `.` e la versione sanificata; versione completa, pacchetto sorgente e ambiente. **D**: —. **Reg**: —. **V**: gli schemi delle distribuzioni (§11.11). **C**: —. **T**: un progetto che collega `libssl` dall'immagine di Kiri dà un componente con ambito `daodan-infrastructure`, non del progetto; righe 42 e 90 del piano |
| `VERSION_RULES` e memoria | candidata: CMake prima della 4.1 non ha `configureLog` (va verificata la versione di CMake nel container). Memoria: configure senza compilazione, da misurare |
| Priorità | **P1** (PRB-21): oggi la prova d'uso dei pacchetti di sistema perde identità e ambiente |

#### Conan, vcpkg, Bazel, Meson, Make e Autotools, MSBuild C++, librerie native, codice incorporato

Nessuna di queste voci ha un feed con record MAL, quindi il preventivo non si applica. Le ricette Conan, i portfile
vcpkg, le regole di repository Bazel e i wrap Meson eseguono codice: girano solo in Kiri, con il loro test del segno.

| Voce | Proprietario e strumento ufficiale | Evidenza e identità | Versioni | Avvisi | Oggi | Lavoro | `VERSION_RULES` e memoria | P. |
|---|---|---|---|---|---|---|---|---|
| Conan | passo 4 e Kiri: `conan graph info --format=json` nel percorso CMake (`premap/cmake.py:551-573`); `conan.lock` (formato 0.5, `nome/versione#rrev%timestamp`) | `resolved`, `pkg:conan/nome@v?user=…&channel=…&rrev=…&prev=…`, con il remote come origine (PRB-54) | modello di versione di Conan; `ConanVersion` di univers è un port, solo sotto parità | **nessuna offline**: `ConanCenter` è nello schema OSV ma l'archivio risponde 404. `conan audit` è un servizio remoto con token: escluso, perché richiederebbe di inviare l'inventario a terzi (stesso principio di D8) | grafo con nome, versione e contesto, senza `rrev` | **A**/**K** identità completa; **Reg** voce senza feed; **T** riga 42 | candidata: forme di `graph info` tra Conan 1 e 2, da misurare | P2 identità; P3 avvisi |
| vcpkg | passo 4 e Kiri: `vcpkg list` e `x-package-info` dopo l'installazione (`premap/cmake.py:525-548`), `vcpkg.json` con `builtin-baseline` | `resolved` con ruolo corretto (oggi `version>=` è letto come versione: ruolo `minimum`, PRB-53). `pkg:vcpkg/<port>@v?port_version=…&triplet=…&repository_revision=…&vcs_url=…`. L'SPDX di vcpkg dà una sorgente dedotta in modo euristico dal portfile: provenienza `dedotta`, non prova | quattro schemi che vcpkg non confronta tra loro, più `port-version`. Nessuna libreria Python: port breve dai documenti ufficiali | **nessuna**: `vcpkg` è nello schema OSV, archivio 404 | albero installato con triplet fisso | **A**/**K** ruolo, triplet reale, baseline; **Reg** voce senza feed; **V** solo se nasce una fonte; **T** riga 42 | da misurare | P2 ruolo e triplet; P3 avvisi |
| Bazel | passo 4 e Kiri: `bazel mod graph` (`premap/bazel.py:64-118`). `MODULE.bazel.lock` non dice la versione scelta (registra gli hash di tutti i file letti, anche delle versioni scartate). `maven_install.json` di `rules_jvm_external` | moduli BCR: `pkg:bazel`. Artefatti Maven: `pkg:maven`, quindi componenti dell'ecosistema Maven | BCR (`.bcr.N`) senza comparatore; Maven con `maven` | Maven sì, BCR no | moduli BCR | **A** emettere le coordinate Maven come componenti `maven`: si riusano registro e adattatore senza toccare il passo 9; le regole di repository girano solo in Kiri; **T** riga 43 | da misurare | P2 coordinate Maven; P3 BCR |
| Meson | passo 4 e Kiri: `meson introspect --dependencies` (`intro-dependencies.json` con nome e versione trovata; `--scan-dependencies` dà solo le richieste). Wrap e sottoprogetti (`subprojects/*.wrap`) | `resolved` come CMake; wrap come codice incorporato con URL e hash o revisione | come CMake | come CMake | solo target; i wrap non vengono mai scaricati | **A**/**K** produttore (PRB-55); **T** riga 43 | da misurare | P2 |
| Make, Autotools | passo 4 e Kiri: nessun modello delle dipendenze; la prova passa dalle librerie collegate e da `pkg-config --modversion` nel container | come le librerie native | gestore di sistema | della distribuzione | solo unità di build | nessun produttore proprio: riusa le librerie native; **T** riga 43 | — | P3 |
| MSBuild C++ (Windows) | nessuna build: Kiri gira su Linux. vcpkg in modalità manifest segue la riga vcpkg; `packages.config` nativi seguono NuGet | — | — | — | `*.vcxproj` e `*.vcproj` come unità | lacuna dichiarata; **T** riga 74 | — | P3 |
| Librerie statiche e dinamiche | Kiri (`preparation/libraries.py`, che oggi usa `ldd` solo nella preparazione desktop). La pagina di `ldd` dice di non usarlo mai su un eseguibile non fidato: va preferito `objdump -p` (`NEEDED`), sempre nel container. Proprietà del file come per CMake. Passo 7: librerie caricate (nessun codice oggi) | `installed` o `used` con soname, file risolto e pacchetto proprietario. Una copia senza proprietario diventa un figlio `distributed` con `checksum` | gestore di sistema; la versione a monte solo come `upstream_version` | della distribuzione. OSV `GIT` o `OSS-Fuzz` solo se si conosce il commit | nessun fatto per il passo 9 | **K** fatto di proprietà; ambito `daodan-infrastructure` per ciò che appartiene all'immagine di Kiri (Appendice B); **D** registro delle librerie caricate; **T** riga 90 | da misurare | P2 |
| Codice incorporato (vendor, sottomoduli, `FetchContent`, `ExternalProject`) | passo 4: commit del gitlink con `git ls-tree` (oggi `premap/gitmodules.py` esclude la cartella senza leggerlo). `FetchContent_Declare` ed `ExternalProject` dalla traccia ufficiale di CMake in Kiri (`--trace-format=json-v1`, da provare) | `pkg:github`, `pkg:git` o `pkg:generic` con `vcs_url` e commit, solo con una prova | commit o tag | OSV `GIT` (238 MB) e `OSS-Fuzz`. Gli intervalli `GIT` chiedono la storia dei commit e oggi vengono scartati (`sources.py:56`) | nessuna prova | **A** fatto con `vcs_url` e commit; **C** adattatore `GIT` solo dopo una misura su più progetti; **T** riga 90 | — | P3 |

### 11.11 Sistemi operativi e distribuzioni

Un pacchetto di distribuzione si confronta solo con gli avvisi della sua distribuzione e release, per pacchetto
sorgente, mai con la versione a monte: i backport darebbero falsi positivi certi (§7.4). Il prerequisito comune è il
fatto d'immagine del §11.12, con l'ambiente: l'immagine di Kiri (`buildpack-deps:noble`) è infrastruttura di Daodan,
non software del progetto. Nessun feed di distribuzione ha record MAL, quindi il preventivo non si applica.

#### Debian e Ubuntu

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | Kiri o `docker_build`, sull'immagine del progetto per digest: `/etc/os-release` e `dpkg-query -W` con `binary:Package`, `source:Package`, `source:Version` e architettura. Le richieste APT dei passi 3-4 (`preparation/system_packages.py:173-177`) restano richieste |
| Evidenza prodotta | `installed` con pacchetto binario e sorgente, versione sorgente, architettura, `environment=project-image:<digest>` |
| Identità | `pkg:deb/debian/<sorgente>@<versione>?arch=source&distro=bookworm` (anche `ubuntu`). `distro` non è un qualificatore normato del tipo `deb`: segue OSV e gli esempi della specifica. Chiave `(feed, release, sorgente)`. La mappa binario → sorgente viene dal campo `source:Package` di dpkg, offline. L'enricher di SCALIBR usa l'API di OSV.dev ed è escluso |
| Versioni | adattatore `deb` (epoca, tilde). Oracolo `dpkg --compare-versions` nel container. Candidato: `DebianVersion` di univers, solo sotto parità. `python-debian` (GPL-2.0-or-later) e `python-apt` sono esclusi in un prodotto MIT |
| Avvisi | OSV `Debian:<n>` (DEBIAN 68.223, DSA 6.778, DLA 5.177, DTSA 207), 88 MiB. DSA in CC-BY 4.0; licenza di DEBIAN-CVE e DLA non accertata, quindi classe `local_only`. OSV `Ubuntu:<n>[:LTS]` e `Ubuntu:Pro:*` (UBUNTU 71.121, USN 9.165, LSN 57), 910 MiB compressi, CC-BY-SA 4.0. I record FIPS hanno solo `introduced: 0` |
| Preventivo | n.a. |
| Oggi | non confrontato. Al passo 9 arrivano solo nomi richiesti e versioni sanificate dell'indice clang |
| Lavoro | **A**: —. **K**: fatto dell'immagine (PRB-22), ambiente nel fatto (PRB-14). **S**: vedi CMake. **D**: —. **Reg**: ecosistema per release (`Debian:12`, `Ubuntu:22.04:LTS`) con `osv_release=required` (PRB-04); `Ubuntu:Pro` solo con la prova delle sorgenti ESM. **V**: `deb`. **C**: prefissi `DEBIAN`, `DSA`, `DLA`, `DTSA`, `UBUNTU`, `USN`, `LSN` (PRB-03); limite di trasferimento per feed, perché Ubuntu supera i 768 MiB di `daodan/security/transport.py:24` (PRB-08; la decompressione a 9,35 GiB non è accertata); classe di licenza per feed (PRB-06). **T**: Debian 12 openssh `1:9.2p1-2+deb12u3` non colpito, `…u2` colpito; i pacchetti dell'immagine di Kiri sono esclusi; fine supporto della distribuzione segnalato (PRB-33); righe 82 e 83 del piano |
| `VERSION_RULES` e memoria | nessuna riga nota (da quale versione di dpkg esistano i campi `source:*`: non accertato). Memoria trascurabile |
| Priorità | **P1** |

#### Alpine

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | Kiri o `docker_build` sull'immagine del progetto: `apk info -v` e `/lib/apk/db/installed` (campo `o:` = origine) |
| Evidenza prodotta | `installed` con pacchetto, origine, versione, architettura, ambiente |
| Identità | `pkg:apk/alpine/<origine>@v?arch=…` (`distro` non normato) |
| Versioni | adattatore `apk`. Oracolo `apk version -t`. `AlpineLinuxVersion` di univers usa l'algoritmo di Gentoo e non quello di apk-tools: solo con parità misurata, altrimenti un port dedicato |
| Avvisi | OSV `Alpine:v3.x`, suffisso obbligatorio (ALPINE 12.039), circa 10 MiB, CC-BY-SA 4.0. Nella secdb 32 pacchetti hanno la chiave `"0"`, di significato non accertato: l'adattatore non la legge come «corretto nella versione 0» |
| Preventivo | n.a. |
| Oggi | non confrontato |
| Lavoro | come Debian, con l'adattatore `apk` e il prefisso `ALPINE`. **T**: riga 84 del piano |
| `VERSION_RULES` e memoria | candidate sulle versioni di apk-tools se il formato del database cambia (non accertato) |
| Priorità | P2 (§3, LAC-10). Scende sotto Debian e Ubuntu perché la parità dell'adattatore è incerta e la licenza CC-BY-SA vincola la ridistribuzione. Riusa il produttore di sistema di Debian e Ubuntu (T-53) |

#### Famiglia RPM (AlmaLinux, Rocky, SUSE, openSUSE, Azure Linux, Mageia, Red Hat)

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | Kiri o `docker_build`: `rpm -qa --qf` con nome, epoca, versione, release, architettura e RPM sorgente, eseguito sul rpmdb dell'immagine (sqlite da RPM 4.16 e Fedora 33; percorso del file non accertato). DNF, YUM e Zypper non servono per l'inventario |
| Evidenza prodotta | `installed` con NEVRA e RPM sorgente, ambiente |
| Identità | `pkg:rpm/<vendor>/<nome>@<versione>-<release>?arch=…&epoch=…` (`distro` solo negli esempi). I nomi RPM distinguono le maiuscole (PRB-97). Red Hat usa ecosistemi con lo stream CPE (`Red Hat:enterprise_linux:9::appstream`) e nomi binari o sorgente: ricavare lo stream dal rpmdb è non accertato |
| Versioni | adattatore `rpm` (epoca mancante = 0, `~` e `^`). Oracolo `rpmvercmp` (`rpm --eval '%{lua: print(rpm.vercmp(...))}'` o `rpmdev-vercmp`) nel container. Candidato: `RpmVersion` di univers, solo sotto parità |
| Avvisi | AlmaLinux (MIT, 8 MiB), Rocky (BSD plausibile ma non accertata, quindi `local_only`, 6 MiB), SUSE (CC-BY 4.0, 49 MiB), openSUSE (23 MiB), Azure Linux (MIT, 20 MiB), Mageia (licenza non accertata, 6 MiB), Red Hat (RHSA 26.198, RHBA 374, RHEA 100; CC-BY 4.0; 30 MiB; CSAF con firme `.asc`) |
| Preventivo | n.a. |
| Oggi | registro `rpm`, `dnf`, `yum`, `zypper` senza produttore |
| Lavoro | **K**: fatto dell'immagine. **Reg**: ecosistema per vendor e release; prefissi per vendor, compresi `RHBA` e `RHEA`. **V**: `rpm`. **C**: classi di licenza per feed; verifica delle firme a monte dove esistono (PRB-30). **T**: riga 85 del piano. Ordine: prima AlmaLinux e Rocky (senza stream), poi SUSE e openSUSE, poi Red Hat con la mappa repository → stream |
| `VERSION_RULES` e memoria | candidata: rpmdb Berkeley DB contro sqlite (RPM 4.16), se l'`rpm` del container deve leggere immagini più vecchie |
| Priorità | P2; Red Hat P3 finché la mappa dello stream non è dimostrata |

#### Fedora, altre distribuzioni, Arch, Homebrew, gestori Windows, Nix

Per queste voci il preventivo non si applica. Nessuna riga `VERSION_RULES` è nota. I produttori d'immagine riusano
quelli della famiglia del formato.

| Voce | Proprietario e strumento ufficiale | Identità | Versioni | Avvisi | Oggi | Lavoro | P. |
|---|---|---|---|---|---|---|---|
| Fedora | come la famiglia RPM | `pkg:rpm/fedora/…` | `rpm` | **nessuna** in OSV: Fedora non è nello schema né nel bucket (verificato il 2026-12-13 sui file scaricati quel giorno) | nessun produttore | **K** fatto d'immagine comune agli RPM; **Reg** voce senza feed, `no_feed` | P3 |
| Distribuzioni e immagini curate in OSV (Alpaquita, BellSoft Hardened Containers, CleanStart, Docker Hardened Images, Echo, MinimOS, openEuler, Red Hat Lightwell, Root, TuxCare) | come il loro formato (`apk`, `rpm`, `deb`), con l'`ID` di `os-release` | secondo il formato | secondo il formato | archivi OSV. MIT (BellSoft), Apache-2.0 (CleanStart, DHI), CC-BY 4.0 (Echo, MinimOS, openEuler, Lightwell); Alpaquita, Root e TuxCare non accertate | nessun produttore | **Reg** una voce per distribuzione solo quando immagini di più progetti reali la usano (niente overfitting); classe di licenza; nuova riga nel piano | P3 |
| Wolfi, Chainguard | come Alpine | `pkg:apk` | `apk` | **esclusi** dal catalogo ridistribuito: CC-BY-NC-ND 4.0 / Chainguard License for Commercial Scanners | — | lacuna con la causa di licenza | P3 |
| Arch (pacman) | Kiri sull'immagine: `pacman -Q` | `pkg:alpm/arch/…` | `vercmp` di pacman | tracker Arch in JSON (2.444 voci) senza licenza dichiarata, quindi `local_only`; nessun ecosistema OSV | nessuno | **Reg** voce senza feed; nuova riga nel piano | P3 |
| Homebrew | fuori da Kiri (macOS o Linuxbrew): `brew info --json=v2 --installed`. Renovate `homebrew` scartato | `pkg:brew/<formula>` | `PkgVersion` di Homebrew | `Homebrew/advisory-database`, CC0, 18.023 record su 599 formule, 17.918 `matched` (confidenza da dichiarare). I record sono OSV, ma l'archivio OSV `Homebrew` risponde 404 e l'API JSON è privata: la fonte stabile è il repository | nessuno | **A** mappatura; **C** trasporto da repository Git solo dopo una misura su più progetti; **T** riga 87 | P3 |
| WinGet, Chocolatey, Scoop | nessun produttore (Windows, fuori da Kiri) | nessun tipo PURL | vari | nessuna fonte ufficiale | voci di registro senza lettori | lacuna; **T** riga 88 | P3 |
| Nix | passo 3 (Renovate `nix` scartato), passo 4 (`flake.lock`) | nessun tipo PURL (`pkg:generic`) | derivazioni | nessuna. vulnix confronta i nomi con NVD in modo euristico («coarse heuristic»): escluso dai verdetti | scartato senza lacuna | **A** mappatura; **Reg** voce senza feed; **T** riga 86 | P3 |

### 11.12 Immagini, orchestrazione, infrastruttura e CI

#### Immagini OCI e Compose

| Voce | Contenuto |
|---|---|
| Proprietario e strumento ufficiale | passi 3-4 (`premap/compose.py`, BuildKit, Renovate `dockerfile` e `docker-compose`), `docker_build` e Kiri. Il digest lo dà la distribution API OCI, già usata da `daodan/core/docker_build.py:114` (`pinned`) |
| Evidenza prodotta | riferimento con **digest risolto**, tag come evidenza `tag`, `os-release` e pacchetti dell'immagine attraverso i produttori del §11.11. Lo stadio finale di un Dockerfile multi-stage è `distributed`; gli stadi intermedi sono build |
| Identità | `pkg:oci/<nome>@sha256:…?repository_url=…&tag=…`. Il namespace è proibito dal tipo `oci` |
| Versioni | uguaglianza di digest. Il tag non è una versione |
| Avvisi | nessuno sull'immagine in sé. Bitnami (OSV, Apache-2.0, circa 10 MiB, tipo PURL `bitnami`) e Docker Hardened Images (Apache-2.0) coprono i pacchetti dei loro vendor |
| Preventivo | n.a. |
| Oggi | riferimenti testuali (`postgres:16`) senza verdetto. Il digest risolto non viene registrato (PRB-59) |
| Lavoro | **A**: digest nel fatto; immagine come genitore dei pacchetti di sistema. **K**: inventario per digest dell'immagine del progetto; immagine di Kiri con ambito `daodan-infrastructure`. **Reg**: voce `oci` con `purl`. **V**: digest (uguaglianza; un digest non sha256 è un caso del registro, PRB-59). **C**: feed Bitnami e DHI quando il produttore registra i loro pacchetti. **T**: un'immagine Debian 12 del progetto dà i suoi pacchetti con ambiente `project-image:<digest>`; righe 91 e 92 del piano |
| `VERSION_RULES` e memoria | nessuna riga nota |
| Priorità | **P1** per il fatto «digest + `os-release` + pacchetti dell'immagine distribuita», prerequisito di Debian e Ubuntu; P2 per il solo digest |

#### Kubernetes, Helm, Kustomize, Skaffold, Terraform, Buf, GitHub Actions, GitLab CI, pre-commit

Il preventivo non si applica a nessuna di queste voci: le azioni, gli hook e i provider non girano nel ripristino di
Daodan, e i feed non hanno record MAL. `VERSION_RULES` candidate: le versioni di helm, kustomize e skaffold sono
fissate da Daodan, quindi una riga serve solo se il progetto ne impone un'altra; per Terraform `init` scarica i
provider nel container e la memoria è da misurare.

| Voce | Proprietario e strumento ufficiale | Evidenza e identità | Versioni | Avvisi | Oggi | Lavoro | P. |
|---|---|---|---|---|---|---|---|
| Helm, Kustomize, Skaffold | passo 4: `premap/profiles.py` rende con helm 4.3.2, kustomize 5.8.3 e skaffold 2.25.0 nel container | immagini dei manifesti resi come componenti `oci`, con digest dove si risolve. Chart: nessun tipo PURL (`helm` non esiste), `pkg:generic`; contenuto esatto di `Chart.lock`: non accertato | digest; SemVer dei chart | nessuna per i chart | le immagini in `profiles[].config.images` non entrano nell'inventario (PRB-58); Renovate `helmv3` e `helm-values` scartati | **A** il produttore emette le immagini rese come componenti `oci`; mappatura Renovate; **T** riga 92 | P2 immagini; P3 chart |
| Manifesti Kubernetes | passo 4 (profili), passo 3 (Renovate `kubernetes`, scartato) | immagini `oci` | digest | `Kubernetes` è nello schema OSV senza archivio e riguarda i componenti del progetto Kubernetes, non i manifesti | immagini perse | come Helm; aggiungere i manifesti alla riga 92 | P2 |
| Terraform · provider | passo 4: `.terraform.lock.hcl`, che registra solo i provider (indirizzo, versione selezionata, vincoli, hash `h1:` e `zh:`). È HCL: si legge con l'albero sintattico (tree-sitter), non con espressioni regolari | `locked`, `pkg:generic/terraform/<host>/<namespace>/<nome>` (nessun tipo PURL) | SemVer (`hashicorp/go-version`) | nessuna in OSV. Gli avvisi dei provider arrivano come GHSA del loro modulo Go, ma la mappa provider → modulo non è accertata | Renovate `terraform` scartato; resta `required_version` come toolchain | **A** produttore e mappatura; **Reg** voce senza feed; **T** riga 76 | P2 identità e versione; P3 avvisi |
| Terraform · moduli | Kiri dopo `init`: `.terraform/modules/modules.json` (contenuto: non accertato). I moduli non sono nel lock e Terraform sceglie la versione più nuova ammessa | `resolved`, `pkg:generic` o `pkg:github` con l'origine | SemVer o commit | nessuna | nessuna prova | **K** produttore, solo con una prova; **T** riga 76 | P3 |
| Buf | passo 4: `buf.yaml` e `buf.lock` (struttura del lock: non accertata) | moduli BSR con commit, `pkg:generic` | commit | nessuna | `buf.yaml` come unità | **Reg** voce senza feed; **T** riga 76 | P3 |
| GitHub Actions | passo 4: lockfile ufficiale `.github/workflows/actions.lock` di `gh actions-lock`, che registra il commit esatto di ogni azione, anche transitiva, e secondo GitHub «supersedes SHA pinning» (verificato il 2026-12-13). Renovate `github-actions` registra `uses` così com'è scritto; `currentDigest` nell'estrazione locale: non accertato | `locked` con il commit. Non esiste il tipo `githubactions`: la chiave è il nome OSV `owner/repo` (74 voci `affected` su 65 record non hanno PURL); l'export usa `pkg:github/owner/repo@<sha>` | SemVer dei tag. Uno SHA senza tag dà `unresolved_version`; `@main` dà `floating_tag`. Che il lock porti anche il tag: non accertato | OSV `GitHub Actions`: 65 GHSA, 120 KB | riferimento come scritto (PRB-61) | **A** produttore del lock; **Reg** `osv=GitHub Actions`, chiave per nome OSV; **V** SemVer dei tag; **T** riga 75 | P2 |
| GitLab CI | passo 3 (Renovate `gitlabci`, scartato); `system_packages.py` legge le richieste APT dei job | immagini `oci`; richieste APT come `required` | digest | come le immagini | solo APT | **A** mappatura delle immagini; nuova riga nel piano | P2 |
| pre-commit | passo 3 (Renovate `pre-commit`, scartato) | hook come `pkg:github` o `pkg:git` con `rev`; `additional_dependencies` nell'ecosistema del loro linguaggio | tag o commit | nessuna per gli hook; quelle di npm e PyPI per le dipendenze aggiuntive | scartato senza lacuna | **A** mappatura; nuova riga nel piano. Gli hook girano sulla macchina dello sviluppatore: ambito `required` | P3 |

### 11.13 Toolchain, runtime e SBOM

Toolchain e SBOM non passano dal preventivo. Le versioni delle toolchain le sceglie mise in Kiri, quindi non servono
righe `VERSION_RULES` per l'inventario. La memoria non conta.

| Voce | Proprietario e strumento ufficiale | Evidenza e identità | Versioni | Avvisi | Oggi | Lavoro | P. |
|---|---|---|---|---|---|---|---|
| Node, Python (runtime) | passi 3-4 per le richieste (`.nvmrc`, `.python-version`, Renovate); Kiri per l'installato (mise, `mise ls --json`) | `toolchain_requested`; `installed` con `environment=kiri:<digest>`, che non prova il runtime di produzione. `pkg:generic/node`, `pkg:generic/python` | SemVer, PEP 440 | cicli di endoflife.date (MIT, 490 prodotti di cui 211 con PURL; API v1 in Beta). Nessun feed OSV dedicato alle CVE dei runtime (non accertato) | cicli solo per node e python a tre parti (`daodan/security/scan.py:149-160`) | **K** registrare la versione installata; **C** cicli indicizzati per PURL base dal registro (PRB-43); **T** riga 89 | P2 |
| Go (toolchain e stdlib) | vedi la scheda Go | componenti `stdlib` e `toolchain` dell'ecosistema OSV `Go` | `golang_toolchain` | OSV `Go` | la stdlib arriva da SCIP come modulo inesistente | con Go | P1 |
| JDK, .NET (runtime) | Kiri (mise, SDK .NET), passi 3-4 (`global.json`, Renovate) | `pkg:generic` | schema del prodotto (`jdk_major` in `versions.py`) | cicli di endoflife.date (distribuzioni JDK, `dotnet`). `Liberica JDK` è nello schema OSV senza archivio | toolchain dichiarata | **C** cicli per PURL; **T** riga 89 | P2 |
| Bun, Deno (runtime) | Kiri, passi 3-4 | `pkg:generic` | SemVer | cicli di endoflife.date (`bun`, `deno`); avvisi del runtime non accertati | toolchain dichiarata | come JDK | P3 |
| SDK e NDK Android | passi 3-4 (SDK come toolchain); NDK solo in `daodan/data/system-libraries.tsv` | `pkg:generic` | schema del prodotto | nessuna. OSV `Android` riguarda AOSP, fuori ambito | toolchain dichiarata | **Reg** voce senza feed | P3 |
| SBOM CycloneDX e SPDX del progetto | passi 3-4: lettore nuovo con `cyclonedx-python-lib` 11.14.0 e `spdx-tools` 0.8.5 (Apache-2.0); SPDX 3.0 non riletto oggi | `sbom` con il PURL del documento, validato dal registro; qualità ridotta se l'SBOM non è legato alla revisione; mai `checked` senza versione | lo schema dell'ecosistema del PURL | quelle dell'ecosistema | nessuna importazione | **A** produttore, mai il passo 9; **T** riga 93. L'export CycloneDX del rapporto usa `analysis.state = "in_triage"`; `not_affected` solo da una decisione esplicita registrata dalla persona, mai dedotta (D2) | P2 (§3; LAC-14 la dà P3: va scelto un solo valore) |

### 11.14 Fuori ambito dichiarato

Queste voci restano visibili con `out_of_scope` o `no_feed` e la loro causa, senza codice nel passo 9. La decisione va
scritta in un ADR (critica §6).

| Voce | Motivo |
|---|---|
| Kernel Linux | appartiene all'host, non al progetto. La CNA del kernel emette un CVE per ogni correzione, con i dati sotto CVE-ToU. OSV `Linux`, 61 MiB |
| AOSP (OSV `Android`) | componenti di piattaforma. Le dipendenze di un'app Android passano da Gradle e Maven (§11.5) |
| Yocto, estensioni VS Code e Chrome, plugin WordPress, modelli `huggingface` e `mlflow` | esistono un tipo PURL (`yocto`, `vscode-extension`, `chrome-extension`, `huggingface`, `mlflow`) o un ecosistema OSV (`VSCode`, `WordPress`), ma nessun produttore. Entrano solo con una misura su più progetti |
| Nim, Crystal, Elm, Unity | nessun tipo PURL e nessuna fonte |
| Somiglianza dei nomi (typosquatting) | non è un confronto di versioni. Il malware noto arriva dai record MAL (§7.9, §7.10) |

### 11.15 Ordine consigliato

L'ordine segue `docs/plans/copertura-dipendenze.md:100-108` («Ordine di lavoro proposto»). Si discosta in quattro
punti, motivati nell'ultima colonna. Ogni passo chiude la scheda in otto punti, le righe `VERSION_RULES` e
`docs/upstream-gaps.md`, la voce sulla memoria e il test del segno (D11).

| Ordine | Lavoro | Passi toccati | Criterio di completamento | P. | Rispetto al piano |
|---|---|---|---|---|---|
| 0 | Prerequisiti trasversali: prefissi e `scheme` nel registro, con `ECOSYSTEMS = osv ∧ supports` (PRB-03, PRB-10); ecosistema per release e sotto-namespace (PRB-04); identità con origine, ambiente e posizione (PRB-14, D5); elenco consentito delle origini Cargo e PyPI (PRB-13, D3); `security.refuse` e parsing del lock npm nella preparazione Node (PRB-23, PRB-63); manager Renovate non mappati resi visibili (PRB-17); adattatore SCIP → coordinata (PRB-16) | registro, `sources.py`, produttori esistenti, Kiri, passo 6 | test di coerenza del registro con `ecosystems.txt` vendorizzato; crate git → `unsupported_source`; nessun import di lettori in `daodan/security/`; B2 eseguibile in fase 2 sull'export dei componenti di `security.json` v1, con osv-scanner offline senza risoluzione transitiva via deps.dev, e senza differenze di classe (a) per npm, PyPI e crates (D10) | P1 | **aggiunto**: abilitare un feed prima di questi punti produce un «controllato, nessun avviso» falso (P0 latente, §6.1) |
| 1a | **Go**, poi **Maven e Gradle** (compreso Android), poi **NuGet**: produttore, registro, adattatore, preventivo NuGet | passi 4 e 6, Kiri, `versions.py`, registro | test differenziale per schema su Modal; i quattro casi delle schede sulla stessa edizione fissata; righe in `docs/upstream-gaps.md` per ogni port | P1 | **allineato** (punto 1 del piano). Go va per primo dentro il trio: un comando ufficiale, uno schema vicino a SemVer, un feed incrementale |
| 1b | In parallelo: lock di **RubyGems** e **Composer**. Prima la misura di `lockedVersion` di Renovate con la regola scritta prima; se non basta, Bundler e Composer nel container. Poi feed e adattatori `gem` e `composer` | passi 3-4, poi registro e `versions.py` | regola di decisione nel README del benchmark prima della misura; `nokogiri` e `guzzle` sulla stessa edizione fissata | P1 | **allineato** (punto 1 del piano, «In parallelo»). d1 metteva Composer a P2: corretto (§3.12, nota 11) |
| 1c | In parallelo, ecosistemi già coperti: coordinate pnpm, Yarn e Bun con preventivo; pylock di uv; identità JSR; origine Poetry | passi 3-4, Kiri | preventivo con test del segno per ogni gestore; `jsr:` → `no_feed` | P1/P2 | **aggiunto**: correggono la copertura che esiste già e non chiedono feed nuovi |
| 2 | Sistemi e nativi: fatto d'immagine per digest e ambiente (OCI), poi **Debian e Ubuntu**; CMake strutturato e proprietà delle librerie native; identità di **Conan** e **vcpkg** senza avvisi; poi **Alpine** e la famiglia **RPM** (AlmaLinux e Rocky, SUSE, infine Red Hat) | Kiri, `docker_build`, passi 4 e 6, registro, `transport.py`, `versions.py` | caso openssh Debian 12; immagine di Kiri esclusa; limite di trasferimento per feed | P1 (Debian, Ubuntu, CMake), P2 (gli altri) | **diverge** in due punti. (a) Il piano dice «pacchetti Ubuntu», ma l'Ubuntu di Kiri è infrastruttura: l'obiettivo è la distribuzione dell'immagine del progetto. (b) Per Conan e vcpkg non esiste un feed offline: il lavoro è l'identità, gli avvisi restano lacuna |
| 3 | Gestori fermi alla lettura: catena completa di Bundler e Composer (Kiri, SCIP, dinamico), poi **Pub**, **Mix/Rebar3/Gleam** e **SwiftPM**, con i feed piccoli legati ai loro produttori (Hex, Pub, SwiftURL); poi **Julia**, **Hackage/Stack/GHC**, **CRAN**, **opam** | passi 3-7, Kiri, registro, `versions.py` | per ogni gestore: ripristino isolato, build, indice e una chiamata registrata da un test, come chiede il piano; feed acceso solo con release registrate | P2 | **allineato** (punto 3). Si aggiungono le abilitazioni D4 per Julia, Hackage, CRAN e opam, che il piano non elenca |
| 4 | Immagini rese da Helm, Kustomize, Skaffold e manifesti Kubernetes; GitHub Actions dal lock ufficiale; importazione di SBOM; lock dei provider Terraform; toolchain con cicli per PURL | passi 3-4, Kiri, registro | componenti con identità dimostrabile; divergenze mostrate; casi senza catalogo verificati | P2 | **allineato** (punto 4) |
| 5 | Famiglie restanti: sbt, Clojure, Ant/Ivy, Paket, BCR di Bazel, wrap di Meson, CPAN (adattatore CPANSA), Homebrew, Arch, distribuzioni OSV minori, Fedora, Nix, moduli Terraform, Buf, pre-commit | produttori, registro | per ogni famiglia: casi misurati, costo e passi scoperti; altrimenti solo la riga del registro con `no_feed` | P3 | **allineato** (punto 5) |
