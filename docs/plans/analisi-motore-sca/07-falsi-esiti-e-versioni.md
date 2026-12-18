## 7. Analisi dei falsi positivi e negativi

### 7.1 Definizioni e lettura delle tabelle

- **Falso positivo (FP)**: un avviso mostrato come applicabile a un componente che non ne è colpito.
- **Falso negativo (FN)**: un componente colpito che il rapporto dichiara `checked` senza finding.
- **Lacuna onesta**: un componente in `unsupported_ecosystem`, `unresolved_version`, `stale_feed`,
  `uncomparable_advisories` o `missing_feed`. Alla persona non si dice «pulito», quindi non è un FN.
- **FN silenzioso**: il caso più grave. La lacuna c'è ma non si vede: un record scartato prima della validazione,
  un componente che sparisce a monte, un'identità sbagliata che porta a `checked`.

Colonne di ogni tabella: caso ed esempio; effetto (FP/FN); esposizione oggi, con `file:riga` del codice al
2026-12-13; mitigazione; componente proprietario della correzione; priorità. Le priorità sono quelle finali: dove la
verifica avversaria ha corretto il rapporto, vale la verifica. Per la regola del proprietario (AGENTS.md, «Evoluzione
coordinata del controllo delle dipendenze») quasi ogni mitigazione sta **a monte del passo 9**: il passo 9 consuma
fatti e catalogo, e qui cambia solo il modo in cui li legge e li riporta.

Scala: **P0** verdetto sbagliato o mancante che inganna, oppure falla d'integrità; **P1** lacuna rilevante di
correttezza o copertura; **P2** manutenibilità, UX, rischio latente; **P3** rifinitura.

### 7.2 Identità del componente

| # | Caso ed esempio | Effetto | Esposizione oggi | Mitigazione | Proprietario | Priorità |
|---|---|---|---|---|---|---|
| ID-1 | Crate da git o da un registro alternativo con lo stesso nome di una crate di crates.io (`serde` da un fork git) | FP (avvisi della crate omonima) e FN (`checked` su una crate che nessun feed copre) | Il nodo porta solo `name` e `version`. `source` serve solo a marcare i locali (`daodan/core/premap/cargo.py:62`) e il grafo è sempre `crates` | Il produttore Cargo conserva `source`. Il registro accetta come `crates` solo `registry+https://github.com/rust-lang/crates.io-index` e `sparse+https://index.crates.io/`, come elenco consentito: Cargo dichiara che il valore dopo `+` può cambiare (r4-verify C2). Ogni altra origine diventa `unsupported_source` | produttore Cargo (passo 4), registro | **P1** (D3, confermato da c2-verify V-03): FP e FN d'identità limitati alle crate fuori dal registro; `security.md:202-203` chiede già il controllo manuale di fork e mirror |
| ID-2 | Pacchetto PyPI da un indice privato con un nome pubblico | FP o FN come ID-1 | `daodan/core/premap/uv_pip.py:59-62` e `premap/poetry.py:72-81` non portano l'indice | Il produttore registra l'origine (`index` di `pylock.toml`, indice di uv/Poetry) come classe pubblico/privato, senza URL con credenziali | produttori PyPI (passo 4) | P1, fuso con ID-1 in PRB-13 (r4 E16 dava P2 perché i nomi PyPI sono globali; resta però invisibile un caso di dependency confusion) |
| ID-3 | Collasso di componenti distinti: crate git e crate di crates.io con lo stesso `nome@versione`; due installazioni npm in `location` diverse | FN (un solo verdetto per due oggetti), provenienza persa | La chiave è `eco, name, requested, identity` (`daodan/security/inventory.py:210`): niente origine, ambiente né posizione | `component_id` = hash del PURL con i qualificatori d'origine (`repository_url`, `vcs_url`) più ambiente più posizione dove serve (D5) | contratto d'inventario, consumatore | P1 |
| ID-4 | Go con `replace` modulo→modulo@versione | FP sul modulo sostituito, FN sul sostituto | `daodan/core/premap/go.py:133-135` mette `replace` solo in `config`; il `require` resta con nome e versione originali (`:143-165`) | Identità e versione dalla build list `go list -m -json all` nel container (campo `Replace`). Un sostituto locale diventa `unsupported_source` | produttore Go (passo 4, Kiri) | P2 oggi (Go non ha `osv`), P1 con l'abilitazione di Go |
| ID-5 | Import JSR o deno.land trattati come npm | FP: candidati npm di un pacchetto diverso nella lista `possible` | `daodan/core/premap/renovate.py:1109` mappa il manager `deno` su `npm`. Renovate dichiara per `deno` i datasource `deno`, `jsr`, `npm` (r4-verify #19) | Mappare per `datasource`: `npm`→npm, `jsr`→ecosistema `jsr` nel registro (senza feed: `unsupported_ecosystem`), `deno`→non supportato | lettore Renovate (passo 3-4), registro | **P1** per l'identità (D4); la copertura degli avvisi JSR è P2 perché OSV non ha un ecosistema JSR (r4-verify #2) |
| ID-6 | Debian/Ubuntu: pacchetto binario contro pacchetto sorgente (`libssl3` contro `openssl`) | FN (il record OSV ha il nome sorgente) o FP | Nessun confronto di distribuzione oggi. La mappa dpkg di clang usa il gestore `.` e sanifica la versione (`daodan/core/indexers/clang_run.py:198-199`) | Il produttore porta `${source:Package} ${source:Version}` da `dpkg-query -W` nel container. Chiave di confronto `(feed, release, sorgente)`. Per Red Hat il nome può essere binario o sorgente (r6-verify #2): lo dice il record | Kiri/`docker_build`, registro | P1 all'abilitazione delle distribuzioni |
| ID-7 | Julia: identità data da nome e UUID; tutti i 3634 PURL degli avvisi hanno `?uuid=` | FP tra pacchetti omonimi di registri diversi | Nessun produttore Julia | `name_key = (nome, uuid)` nel registro. Un avviso senza uuid vale solo per il registro General | produttore Julia futuro, registro | P2 |
| ID-8 | Drupal: 925 record con ecosistema `Packagist:https://packages.drupal.org/8` | FN se si confronta solo `Packagist`; FP se i due repository si fondono | Composer non ha `osv` | Ecosistema OSV con sotto-namespace di repository nel registro; il produttore Composer porta l'URL del repository dal lock | produttore Composer futuro, registro | P2 |
| ID-9 | GitHub Actions: 74 voci `affected` su 65 record senza PURL (misura del critico su `osv/GitHub_Actions.zip`); tipo PURL `githubactions` inesistente | FN se la chiave è un PURL | Nessun produttore | Chiave dal nome OSV `owner/repo`; export con `pkg:github` | produttore CI futuro, registro | P2 |
| ID-10 | Osservatore JVM che usa il package Java come nome «maven» | FP o FN per nome sbagliato | `daodan/core/dynamic/jvm.py:144` (c2-verify V-15) | L'osservatore registra la coordinata (`META-INF/maven/**/pom.properties` o percorso del JAR) oppure nessun nome di pacchetto | osservatore JVM (passo 7) | P2 |
| ID-11 | Alias npm (`"x": "npm:y@1"`), scope, maiuscole | gestito | `npm_lock.py` e `npm_installed.cjs` portano `alias` | Normalizzazione solo nel registro (`name_key`), con la funzione ufficiale dove esiste (`packaging.utils.canonicalize_name` per PyPI). Non `packageurl-python`: abbassa i nomi npm e normalizza PyPI in modo diverso da PEP 503 (r3 §4.5) | registro | — |
| ID-12 | Toolchain o pacchetto di sistema chiamato come un pacchetto di linguaggio (`python` in apt) | corretto oggi | `daodan/core/ecosystems.py` tiene distinti i namespace sconosciuti | Nessun ponte per nome | registro | — |

### 7.3 Versioni e semantica degli intervalli

| # | Caso ed esempio | Effetto | Esposizione oggi | Mitigazione | Proprietario | Priorità |
|---|---|---|---|---|---|---|
| VR-1 | Ecosistema abilitato senza adattatore di versione | lacuna con un nome sbagliato (`unresolved_version`/`unsupported_version`), non un FN silenzioso (c2-verify V-01) | `parse_version` accetta solo `pypi`/`python`, strumenti Node e `crates` (`daodan/core/versions.py:28-37`); `ECOSYSTEMS` dipende solo da `osv` (`daodan/security/sources.py:11`) | Campo `scheme` nel registro; `ECOSYSTEMS = osv ∧ versions.supports(scheme)` (Appendice A.5) | registro, motore | P1 |
| VR-2 | Risoluzione fresca presentata come risolta: `requests>=2` risolto oggi a 2.32.x, installato 2.25.x | FN (verdetto `checked` sulla release di oggi) | `uv pip compile --universal` con i registri aperti, prova `resolved` senza `observed_at` (`daodan/core/premap/uv_pip.py:1-10`, `:94`); `pylock.toml` già esportato ma scartato (`premap/uv.py:74-112`) | Il produttore proietta `pylock.toml` come `locked`, lasciando senza versione le voci vcs/directory (la specifica dice «MUST NOT», r4-verify C3); la risoluzione fresca porta `kind=resolved` più `observed_at` (§9.2) e il rapporto la marca | produttore uv (passo 4) | P1 (c2 V-02 confermato) |
| VR-3 | Un minimo letto come release: Go `require v1.2.0` con MVS che seleziona v1.4.1; vcpkg `version>=` | FN o FP | Il ruolo si deduce dal tipo di prova: ogni prova non `declared`/`toolchain` è confrontabile (`daodan/security/inventory.py:199`). Oggi Go e vcpkg registrano i minimi come `declared` e non hanno `osv`, quindi il caso è latente | Campo `role` obbligatorio scritto dal produttore; il matcher confronta solo `installed`, `locked`, `resolved` (A.4) | contratto d'inventario, produttori | P2 (c2-verify V-14), P1 con Go o vcpkg abilitati |
| VR-4 | Evento OSV `limit` trattato come `fixed`; `limit: "*"` illeggibile | FP possibile (un `introduced` dopo il `limit` riapre un tratto che lo schema esclude) o copertura persa dichiarata; **mai FN** | `daodan/security/matching.py:10-32` | Matcher scritto alla lettera dallo pseudocodice dello schema OSV 1.9.3: `limit` come tetto globale, `"*"` come infinito | matcher | P3 (c2-verify V-11) |
| VR-5 | Build metadata e lista esplicita: installato `1.2.3+b`, record con `versions: ["1.2.3"]` | FN raro (solo avvisi senza intervalli) | `release_key` SemVer conserva il build (`versions.py:40-43`); `affected` confronta per chiave (`matching.py:37-47`) | Uguaglianza di precedenza per gli schemi SemVer nel confronto con la lista OSV; `release_key` resta per il raggruppamento | motore, matcher | P3 (c2 V-12) |
| VR-6 | Build ordinato: Julia `Bzip2_jll` corretto in `1.0.7+0` (JLSEC-2025-10); 3689 confini con `+build` su 6728 | FN se si riusa SemVer 2.0: `semver` 3.0.4 ignora il build (`compare` su `to_tuple()[:3]`, r5-verify #12) e `1.0.7` risulta uguale al confine | Julia e Pub non abilitati | Adattatori `julia` e `pub` con l'ordinamento ufficiale (`Base.VersionNumber`, `pub_semver`) e test differenziale; mai il parser SemVer generico | motore | P2 (latente) |
| VR-7 | Zeri finali: PEP 440 normalizza (`1.0 == 1.0.0`); PVP, R `numeric_version` e vcpkg `version` no («A version with the smallest set of sections takes precedence») | FP o FN ai confini di lunghezza diversa | Nessuno di questi schemi abilitato | Un adattatore per schema; nessun riuso di PEP 440 per schemi «numerici» | motore | P2 (latente) |
| VR-8 | Uguaglianza testuale contro uguaglianza di precedenza nella lista `versions` (Maven `1.0` contro `1.0.0`) | FN se testuale dove lo schema definisce l'uguaglianza | Oggi prima testo esatto, poi `release_key` (`matching.py:37-47`) | Uguaglianza dichiarata per schema nel registro | motore | P2 |
| VR-9 | Range `SEMVER` in un avviso PyPI letto con PEP 440 (`1.0.0-rc.1` → `1.0.0rc1`) | nessun effetto misurato | `sources.py:56` perde il tipo di range | Regola scritta per schema: il tipo `SEMVER` usa lo schema dell'ecosistema solo dove ordina SemVer allo stesso modo, altrimenti lo schema `semver` | registro, matcher | P3 |
| VR-10 | Dialetto Cargo tradotto in node-semver; port `node-semver` 0.9.2 sull'host | divergenze non osservate | Cargo provato solo con esempi (`tests/test_versions.py:7-23`, 22 casi); la parità npm gira solo su Modal ed è esclusa da Verify (`.github/verify.json:18`) | Test differenziali Cargo e PEP 440 su Modal; riga del port in `docs/upstream-gaps.md` (proposta, non obbligo: c2-verify V-10) | motore | P2 |
| VR-11 | `fixed` mostrato come «correzione disponibile» anche se la release non esiste o è ritirata | consiglio sbagliato, non un verdetto | `matching.py:55-58` | `fix.boundary` marcato «dal record»; disponibilità solo da un fatto `registry_available` osservato a monte | rapporto | P3 (c2 V-18) |
| VR-12 | Toolchain Python in prerelease (`3.13.0rc1`) classificato `range`; cicli EOL solo per node/python a tre parti | lacuna dichiarata | `tool_request` (`versions.py:67-77`); `daodan/security/scan.py:146-160` | Classificazione per strumento nel motore; cicli dalla toolchain **installata** registrata da Kiri | motore, Kiri | P3 (V-16, V-17) |

### 7.4 Backport delle distribuzioni

Le distribuzioni correggono versioni a monte vecchie senza cambiarle. Esempi letti dal bucket OSV (r6, verificato il
2026-12-13):

| Pacchetto | Distribuzione | Correzione della distribuzione | Intervallo a monte | Confronto a monte |
|---|---|---|---|---|
| `openssh` (CVE-2024-6387) | Debian 12 | `1:9.2p1-2+deb12u3` (DEBIAN-CVE-2024-6387) | 8.5p1 ≤ v < 9.8p1 | **FP permanente** |
| `curl` (CVE-2023-38545) | Debian 12 | `7.88.1-10+deb12u4` | 7.69.0 ≤ v < 8.4.0 | **FP permanente** |
| `openssh` (CVE-2024-6387) | Ubuntu 22.04 | `1:8.9p1-3ubuntu0.10` | 8.5p1 ≤ v < 9.8p1 (8.9p1 colpita anche a monte) | **FP permanente** (r6-verify 3 corregge l'esempio originale, che parlava di FN) |

Altri casi della stessa causa:

- **Ubuntu Pro/ESM**: le correzioni `+esm` esistono solo con le sorgenti ESM attive. Un'immagine senza Pro con la
  stessa versione resta colpita. Lo dice un'evidenza delle sorgenti APT dell'immagine (`docker_build.sourced`), mai
  una supposizione. I record FIPS hanno solo `introduced: 0`.
- **Release sbagliata**: un record `Debian:11` applicato a un pacchetto di Debian 12 dà FP o FN.
- **CVE senza correzione** (`<unfixed>`, «no-dsa»): un intervallo `introduced: 0` senza `fixed` vale «tutte le
  versioni». `matching._intervals` lo tratta già così (`matching.py:31-32`): corretto.
- **Ricette e port con patch**: Conan applica patch dichiarate in `conandata.yml`, vcpkg nei port. Confrontare con la
  versione a monte dà FP sulle correzioni già applicate e FN sulle ricette private (r5 §3.1).
- **Homebrew**: 17918 record su 18023 di `advisories.json` sono `database_specific.source = "matched"`, cioè frutto
  di una corrispondenza automatica con avvisi a monte (r6-verify 1). La confidenza va dichiarata nel finding.

Esposizione oggi: nessuna. Le distribuzioni non sono confrontate e l'unica prova di sistema (la mappa dpkg/apk di
clang) ha la versione corrotta (§7.11, SC-3). Mitigazione: un file posseduto dal gestore della distribuzione ha come identità
il pacchetto della distribuzione; si confronta **solo** con il feed della stessa distribuzione e release
(`Debian:12`, `Ubuntu:22.04:LTS`, `Alpine:v3.22`) con il comparatore della distribuzione; un classificatore binario
che legge «OpenSSH 8.9p1» sullo stesso file aggiunge solo un'evidenza `upstream_version`, mai un secondo componente
confrontato a monte. Proprietari: Kiri/`docker_build` (inventario installato), registro (feed per release), motore
(dpkg, rpm, apk). **P1** all'abilitazione dei feed di distribuzione: oggi c'è il rischio, non il difetto.

### 7.5 Vendoring, shading, incorporazione

| # | Caso ed esempio | Effetto | Esposizione oggi | Mitigazione | Proprietario | Priorità |
|---|---|---|---|---|---|---|
| VE-1 | Libreria C dentro una wheel (`Pillow.libs/libjpeg-*.so`, FFmpeg in `opencv-python`) | FN | Nessun inventario dei file distribuiti | Componente figlio `distributed` con file e checksum; senza feed nello stesso namespace resta `unsupported_ecosystem` con la causa, mai `checked` | osservatore o indicizzatore nativo (passi 6-7), Kiri | P2 |
| VE-2 | Jar *shaded* o *fat jar* Maven | FN | Nessuno | Evidenza da `META-INF/maven/**/pom.properties` letta nel container da uno strumento ufficiale; senza strumento ufficiale, lacuna dichiarata | produttore Maven futuro | P2 |
| VE-3 | Copie `vendor/` di Go (con `modules.txt`) e di PHP; copia modificata | FN, o FP se la copia è modificata | Nessuno | Go: `go list -mod=vendor` nel container; una copia modificata o un `replace` locale è `unsupported_source` | produttori Go e Composer futuri | P2 |
| VE-4 | Sottomoduli git, CMake `FetchContent`/`ExternalProject`, `make install` in un Dockerfile | FN | Nessuno | Lacuna «copia senza origine verificabile»; OSV `GIT` resta citato come possibilità, con commit verificato dal produttore | analizzatori CMake/Docker (passo 4) | P2 |
| VE-5 | Binari scaricati (Chromium di Playwright, `ffmpeg-static`) | FN | Nessuno | Figlio `pkg:generic` del pacchetto che li porta, confidenza `low`, stato `unsupported_ecosystem` | Kiri, osservatori | P3 |
| VE-6 | npm `bundleDependencies` e tarball non pubblici | gestito | `npm_lock.py:117-120` esclude i tarball non pubblici | Mantenere | — | — |
| VE-7 | Julia `_jll`: librerie native con avvisi per versione di pacchetto (97,8% dei range JLSEC) | caso positivo: il CVE nativo arriva per versione di pacchetto | Julia non abilitato | Usare `upstream` per KEV/EPSS, senza fondere i gruppi di alias (`upstream` non è simmetrico, schema OSV 1.9.3) | registro, catalogo | P2 |

### 7.6 Piattaforma, ambiente e ambito

| # | Caso ed esempio | Effetto | Esposizione oggi | Mitigazione | Proprietario | Priorità |
|---|---|---|---|---|---|---|
| PA-1 | Varianti per marker: due nodi uv con marker diversi | FP (avviso di una variante Windows mostrato per un deploy Linux) | Nodi tenuti separati per `marker` (`inventory.py:133-134`): corretto | Campo `platform` dell'evidenza (`marker`, `os`, `arch`, `libc`) mostrato e raggruppato, senza scartare nulla | rapporto | P2 |
| PA-2 | Ambiente di Kiri contro ambiente del progetto: ImageMagick di `buildpack-deps:noble` attribuito al progetto | FP, e verdetti su un glibc che la produzione non usa | Nessun campo `environment` nei componenti; l'immagine di Kiri è a `daodan/core/preparation/__init__.py:146` | `environment` obbligatorio (`project`, `project-image:<digest>`, `kiri:<digest>`, `sbom:<file>`) e ambito `daodan-infrastructure` escluso dal conteggio del progetto | contratto d'inventario, Kiri | P1 |
| PA-3 | Dipendenze `dev`, `test`, `build`, `optional` | esposizione diversa, non FP | `direct` e `kind dev` portati da alcuni produttori (Cargo); npm conta un opzionale mancante come non buco (`npm_installed.cjs:46-48`) | `scope` come lista, filtro nel rapporto; nessuno scarto | produttori, rapporto | P2 |
| PA-4 | Avvisi limitati per sistema o architettura: Go `imports[].goos/goarch`, RustSec `ecosystem_specific.affects` | FP sulla piattaforma non colpita | Il catalogo non conserva questi campi | Conservarli nel record e mostrarli come condizione accanto al finding, senza filtrare (il passo 9 non conosce la piattaforma di produzione) | catalogo, rapporto | P3 |
| PA-5 | Varianti di piattaforma dell'artefatto: gem `nokogiri-…-x86_64-linux`, pacchetti NuGet per RID, profili Conan, triplet vcpkg, multi-arch dpkg | FN se una sola variante è inventariata | vcpkg installato solo per `x64-linux` (r5 P2-3) | Qualificatori PURL (`platform`, `triplet`, `arch`) e un componente per variante osservata | produttori nativi e di sistema | P2 |

### 7.7 Dati vecchi

| # | Caso ed esempio | Effetto | Esposizione oggi | Mitigazione | Proprietario | Priorità |
|---|---|---|---|---|---|---|
| DV-1 | Catalogo più vecchio di 24 h | FN possibile, dichiarato | `STALE = 86400` (`daodan/security/catalog.py:19`), stato `stale_feed` (`scan.py:127`) | Mantenere; mostrare `issued` ed età per feed | catalogo, rapporto | — |
| DV-2 | Un record malformato o senza `affected` ferma l'intera fonte: dopo 24 h tutto l'ecosistema è `stale_feed`, MAL compresi | FN dichiarato su tutto l'ecosistema | `sources.py:42-56` (`record["affected"]`), `catalog.py:179-186` (C1-02) | Scartare e contare il record (`rejected`); il feed fallisce solo oltre una soglia dichiarata | ingestione | P1 |
| DV-3 | Inventario salvato, catalogo nuovo | il verdetto invecchia finché non si rifà l'analisi | `snapshot` richiede `technologies` fresco (`scan.py:230`) | Ricontrollo dei componenti neutri salvati con ogni nuova edizione (§9.7) | consumatore | P2 (c3-verify P1-02; PRB-38) |
| DV-4 | Feed fermo senza errore (ETag invariato per settimane) | FN dichiarato come pulito | Non controllato | Monitorare il `modified` massimo per feed e l'età di `modified_id.csv` | servizio di pubblicazione | P2 |
| DV-5 | Fonte con ritardo strutturale (GitLab advisories-community, 30 giorni) | FN per 30 giorni | Non usata | Non adottarla come fonte primaria | — | — |
| DV-6 | Freschezza npm a 900 s nel produttore | ricostruzione forzata, non un FP | `premap/__init__.py:911-913` | Fuori dal perimetro di sicurezza (D9) | produttore npm (passo 4) | P3, lato produttore |

Il caso «feed vecchio durante il controllo preventivo» sta in §7.10.

### 7.8 Fonti mancanti o filtrate

| # | Caso ed esempio | Effetto | Esposizione oggi | Mitigazione | Proprietario | Priorità |
|---|---|---|---|---|---|---|
| FM-1 | Prefissi filtrati: `ADVISORIES = {"GHSA","MAL","PYSEC","RUSTSEC"}`. Oggi spariscono 12 `OSV-` di PyPI, 1 `GSD-` e 1 `EEF-` di npm. Abilitando Go sparirebbero i 4979 `GO-`, con Hex 387 `EEF-` su 510, con Hackage, Julia, CRAN, opam tutti i record (HSEC, JLSEC, RSEC, OSEC) | **FN silenzioso**: feed `ready`, componente `checked` senza avvisi | `sources.py:27`, filtro a `:38`, validazione a `:107` | Fonti accettate per ecosistema nel registro, validate sul pattern dell'identificativo dello schema OSV; un prefisso ignoto si conta (`source_prefix_ignored`, §5.0) e si mostra | registro, ingestione | P1 oggi (14 record); **P0** nella modifica che abilita un ecosistema con prefissi propri |
| FM-2 | Go `ecosystem_specific.custom_ranges` in **662 record**: intervalli su pseudo-versioni non esprimibili come `SEMVER` | FN per i moduli selezionati a una pseudo-versione | Go non abilitato; il catalogo tiene solo `ranges` `SEMVER`/`ECOSYSTEM` (`sources.py:56`) e non legge `ecosystem_specific` | Conservare `custom_ranges` e confrontarli con lo schema `golang` (pseudo-versioni secondo `golang.org/x/mod/semver`); in mancanza, `uncomparable_record` contato, mai ignorato | ingestione, motore | P2 oggi, **P1** con l'abilitazione di Go |
| FM-3 | Go `review_status = UNREVIEWED` (3605 record, generati da CVE o GHSA) | FP possibile (intervalli automatici) | Go non abilitato | `review_status` nel finding, mostrato come «non revisionato» | catalogo, rapporto | P2 |
| FM-4 | Red Hat: oltre ai 26.198 RHSA, l'archivio contiene **374 RHBA e 100 RHEA** | FN se l'elenco dei prefissi Red Hat contiene solo RHSA | Red Hat non abilitato | L'elenco viene dall'archivio dell'ecosistema, non scritto a mano. Che RHBA/RHEA portino correzioni di sicurezza è **non accertato**: si includono e si contano | registro | P2 |
| FM-5 | Range `GIT` scartati: Hex 425 range GIT su 1085, kernel Linux solo GIT, un range GIT nel campione PyPI di django | FN per le versioni coperte solo da commit | `sources.py:56` | Contare i range scartati per tipo nel catalogo (r5 P3-2); il confronto per commit resta fuori ambito finché un produttore non registra commit verificati | ingestione | P3 |
| FM-6 | `database_specific.last_known_affected_version_range` di GHSA «may appear in addition to or in place of» gli eventi OSV | FN potenziale | 0 occorrenze negli 8 archivi misurati (r1); campo «for internal use only» | Contatore di monitoraggio; nessuna lettura finché il campo non è normato | ingestione | P3 |
| FM-7 | Avvisi senza intervalli né versioni (20 PYSEC) | lacuna dichiarata | `matching.py:60-61`, contati in `uncomparable_advisories` | Mantenere | — | — |
| FM-8 | Voci EEF senza `package` (419, su OTP o repository GitHub) | FN per Erlang/OTP | Scartate da `sources.py:48-50` | Associarle al runtime OTP (tipo PURL `otp` esistente) quando un produttore registra la versione di OTP | registro, Kiri | P3 |
| FM-9 | Ecosistemi letti senza feed (Maven, Go, NuGet, RubyGems, Composer, Hex, Pub…) | lacuna dichiarata | `osv` solo per npm, PyPI e crates (`daodan/core/ecosystems.py`) | Abilitare per ecosistema quando il produttore registra le release (D4) | registro | P1 per Maven, Go, NuGet, RubyGems e Composer; P2 per gli altri (D4) |
| FM-10 | CocoaPods: assente dallo schema OSV e da GHSA. CPAN: CPANSA-DB esiste (Artistic-2.0), ma non come archivio OSV | lacuna; per CPAN fonte esistente non usata | Nessuno | CocoaPods: `unsupported_ecosystem` con causa «nessuna fonte». CPAN: fonte da valutare con la sua licenza | registro | P3 |
| FM-11 | Avvisi solo Packagist (FriendsOfPHP) assenti dal campione OSV | FN possibile, **non accertato**: GHSA importa da FriendsOfPHP (r1-verify #8) | Composer non abilitato | Misura all'abilitazione | — | P3 |
| FM-12 | Severità letta solo da `database_specific.severity` | ordinamento e soglie sbagliati, non FN | `sources.py:51`; PyPI 14.900 righe senza severità | Leggere la `severity` normativa OSV | ingestione | P2 |

### 7.9 Somiglianza dei nomi e CPE

- **CPE** identifica un prodotto, non un pacchetto. Daodan oggi non lo usa e non deve mai usarlo per un verdetto
  certo. Al massimo un `possible_match`, come già fanno i candidati delle dichiarazioni non risolte
  (`scan.py:62-84`).
- **Candidati per nome**: `_uncertain` propone candidati solo dentro lo stesso ecosistema e con un intervallo che si
  sovrappone alla richiesta. Il rischio è che il nome appartenga a un altro ecosistema (JSR come npm, ID-5): l'origine
  va corretta nel produttore, non nel passo 9.
- **Corrispondenze vietate** perché sono regole per nome: WinGet, Chocolatey e Scoop verso il prodotto a monte; Nix
  verso NVD (vulnix dichiara una «coarse heuristic»); i classificatori binari di Syft come produttori (81 classi
  scritte per prodotto). Restano `unsupported_ecosystem` con la causa.
- **Typosquatting**: fuori ambito, lacuna dichiarata. I record MAL coprono solo i nomi già segnalati.
- **Gruppi di alias**: `matching.py:87-108` raggruppa con Tarjan e sceglie il primario in ordine lessicografico.
  Va bene per la deduplicazione. `upstream` non entra nei gruppi.

### 7.10 Malware e controllo preventivo

| # | Caso ed esempio | Effetto | Esposizione oggi | Mitigazione | Proprietario | Priorità |
|---|---|---|---|---|---|---|
| MW-1 | Record MAL mai rimossi, che possono contenere falsi positivi (r1) | FP sul blocco | Il controllo preventivo blocca su ogni finding MAL di una release npm bloccata e pubblica (`daodan/security/preflight.py:9-37`) | Blocco solo per la release che la preparazione ha già estratto (esatta, bloccata o selezionata, con origine pubblica verificata) che combacia con un record MAL, con lo stesso matcher centrale e ogni forma di range OSV (D1). Il messaggio porta il link al record e la via d'uscita | preparazione Kiri, matcher | P2 |
| MW-2 | Feed MAL vecchio con il record presente | FN se si procedesse | Oggi blocca, perché lo stato `stale` non è controllato in `preflight.py`, ma non lascia la lacuna | Un record MAL è prova positiva qualunque sia l'età del feed: blocco più lacuna `feed_stale` (D1) | preparazione Kiri | P2 (manca solo la traccia) |
| MW-3 | Feed vecchio o assente, nessuna corrispondenza | FN possibile, oggi senza traccia | Catalogo assente: `return None`, nessuna lacuna (`preflight.py:14-15`); feed `stale`: si procede senza segnalarlo (c3 P1-06 → P2) | Si procede (fail-open) con una lacuna esplicita, mai riportata come «verificato» (D1) | preparazione Kiri, rapporto | P2 |
| MW-4 | Ecosistemi senza controllo preventivo (PyPI, crates…) | FN preventivo: il ripristino gira prima del rapporto | Solo il manager npm (`daodan/core/preparation/node.py:768-772`) | Ogni preparazione passa le coordinate già estratte alla stessa funzione pura del catalogo; la lettura del lock esce da `daodan/security/preflight.py` e va nella preparazione Node (D1) | preparazioni Kiri | P1 per la copertura |
| MW-5 | Vulnerabilità ordinarie nel preventivo | — | Non bloccano | Nessun blocco: vanno nel rapporto finale (D1) | — | — |
| MW-6 | Il conteggio `possible` ignora i candidati malevoli | candidato MAL poco visibile | `viewer/app/security.ts:67-72`, `scan.py:214` (c4 P1-5) | Contare e mettere in testa i candidati MAL (l'ordine c'è già, `scan.py:83`) | GUI | P1 |

### 7.11 Versioni derivate da SCIP e dall'osservazione

Regola (D6): la nozione «usata» (riferimenti SCIP del passo 6, osservazioni del passo 7) non è mai la versione da
confrontare. Serve solo per presentare e dare priorità.

| # | Caso ed esempio | Effetto | Esposizione oggi | Mitigazione | Proprietario | Priorità |
|---|---|---|---|---|---|---|
| SC-1 | Riferimenti SCIP trattati come release selezionate: NuGet con la versione d'assembly `2.0.0.0`, Go `stdlib` come modulo inesistente e pseudo-versioni troncate, Maven `maven/g/a` | FP e FN appena NuGet, Go o Maven hanno un feed | Ogni prova `referenced` diventa confrontabile (`inventory.py:74-82`, `:199-207`); r4 E3. I campioni del fixture non sono stati riaperti dal verificatore: **non accertato** | Adattatore nel passo 6 (proprietario dei simboli): nome canonico e «versione affidabile sì/no». Il matcher non usa mai `used` (D6); una versione affidabile diversa da quella selezionata è il conflitto `used_differs` | indicizzatori (passo 6), contratto d'inventario | **P1**, bloccante per abilitare NuGet, Go e Maven |
| SC-2 | Rumore: `npm …@HEAD`, `npm tailwindcss@None`, `cargo std@https://…`, `gomod …@.` | righe `possible` gonfiate; un workspace locale cercato su npm | Filtro per i locali e la stdlib assente per indicizzatore (`inventory.py:10`, r4 E13) | Locali e stdlib marcati nello stesso adattatore di SC-1 | indicizzatori | P2 |
| SC-3 | Versioni dpkg/apk corrotte nella mappa di clang: `1:2.3+dfsg-1~bpo` → `1_2.3_dfsg-1_bpo` | identità e ordinamento persi | `clang_run.py:198-199`, `clang.py:1116-1126` (V-08). La causa «formato SCIP» è **non accertata** | Conservare la terna originale `(gestore, nome, versione)` accanto alla mappa; il simbolo porta solo una chiave | indicizzatore clang | P2 (P1 quando dpkg/apk hanno un adattatore) |
| SC-4 | Osservatori dinamici senza versione (`dynamic/go.py:56`, `jvm.py:144`, `dotnet.py:100`, `callgrind.py:206-211` anche per `cargo`) | nessun FP; «usato a runtime» non si lega a una release | `version: None` | Dove il runtime lo sa (`debug.ReadBuildInfo`, manifesto del JAR, percorso del pacchetto NuGet) la versione entra come evidenza d'uso, non come `compare` | osservatori (passo 7) | P2 |

### 7.12 Avvisi informativi

| # | Caso ed esempio | Effetto | Esposizione oggi | Mitigazione | Proprietario | Priorità |
|---|---|---|---|---|---|---|
| IN-1 | Avvisi informativi RustSec (`affected[].database_specific.informational`): **272 `unmaintained`, 244 `unsound`, 7 `notice`**, ritirati esclusi. Esempio RUSTSEC-2020-0016 («`net2` crate has been deprecated»), range `introduced: 0.0.0-0` | FP di categoria: diventano finding di vulnerabilità e portano il codice d'uscita a 1 | `sources.py:47-56` non legge `informational`; `cli.py:72` esce con 1 se ci sono finding (C1-01) | Campo `kind` nel record (`vulnerability`, `malware`, `unmaintained`, `unsound`, `notice`); gli informativi in una sezione propria, fuori da `findings`, dal codice d'uscita e da `affected` | ingestione, rapporto | P1 |

### 7.13 Esposizione oggi e condizioni per dire «pulito»

FN silenzioso oggi possibile, in ordine di peso: prefissi filtrati (FM-1, 14 record); identità d'origine Cargo e
collasso dei componenti (ID-1, ID-3); risoluzione fresca uv (VR-2); manager Renovate non mappati e transitivi di
`uv.lock`, che spariscono a monte senza lacuna (§1.4). Tutto il resto è latente: diventa reale nella modifica che
abilita l'ecosistema, che deve contenere la mitigazione.

Un componente è `checked` solo con tutte e tre le condizioni:

1. identità da gestore o da lock con origine nell'elenco consentito dal registro;
2. versione con ruolo confrontabile (`installed`, `locked`, `resolved` con data): mai una dichiarazione, un minimo o
   una versione `used`;
3. feed `ready` per quell'ecosistema e quella release, con tutte le sue fonti accettate.

Un record illeggibile non è una quarta condizione: rende il componente `uncomparable_advisories` per quell'avviso,
come oggi (`scan.py:128-129`); nel modello v2 è lo stato `possible` con `uncomparable_record` (§9.6). Il matcher e ogni adattatore di versione hanno un test differenziale contro l'oracolo
(Appendice A.3).

---

## Appendice A. Analisi del confronto delle versioni

### A.1 Esiste un solo motore condiviso?

**Verdetto: sì per tre famiglie e per il passo 9, no per il resto di Daodan.**

Prove:

- `daodan/core/versions.py` (297 righe) è la sola porta usata da `daodan/security/`: `parse_version`,
  `release_key`, `in_interval`, `in_cycle`, `requirement`, `admits` (`matching.py:7`, `scan.py:11-12`,
  `inventory.py:26`). L'unico accesso strutturale è `selected.release` a `scan.py:157` (c2-verify, controllo 1).
- Le famiglie sono **tre**, non quattro (c2-verify punto 5): PEP 440 (`pypi`, `python`, con `packaging`), SemVer con
  la grammatica node-semver (`node`, `deno`, `bun`, `pnpm`, `npm`, con `semver` 3.0.4 e `node-semver` 0.9.2) e SemVer
  con il dialetto Cargo (`crates`, tradotto da `_cargo` a `versions.py:158-173`). Poetry è un dialetto di richiesta
  dentro PEP 440 (`python_specs`, `versions.py:130-155`), non uno schema di ordinamento. Ogni altro ecosistema
  solleva `ValueError("unsupported version ecosystem")`.
- In Kiri i giudici sono gli strumenti ufficiali: npm `semver` per `engines` e `VERSION_RULES`
  (`preparation/node.py:43-57`, `:276-300`), `uv python list` per i Python (`preparation/python.py:119-154`), mise per
  i canali. È coerente con la regola d'oro.
- La parità host/ufficiale è provata solo per npm: `test_offline_constraints_against_npm_on_modal`
  (`tests/test_versions.py:114-144`, 394 richieste × 384 release), marcato `security_integration` ed escluso da
  Verify (`.github/verify.json:18`). PEP 440 e Cargo hanno solo esempi: `test_native_version_semantics` ha **22**
  casi.
- Il registro non lega l'ecosistema allo schema: il docstring promette «An OSV archive is enabled only with a matching
  version adapter» (`daodan/core/ecosystems.py:3-5`), ma nulla lo impone (V-01).
- Dentro il motore, `numeric_release` (`versions.py:87-92`) ordina Go e CMake con PEP 440: `1.21rc1` → `(1, 21)`,
  mentre Go ordina `1.21 < 1.21rc1 < 1.21.0` (V-13, P3). `tool_request` classifica i Python con regole SemVer (V-16, P3).

I 12 comparatori indipendenti fuori da `versions.py` (c2 §3.2, confermati da c2-verify V-06/V-07), con la proposta:

| # | File:riga | Che cosa fa | Proposta |
|---|---|---|---|
| 1 | `daodan/core/premap/tox.py:99-115` | tupla `(major, minor)` dai fattori `pyNNN` contro `(3, 12)` | `python_series` più `python_at_least`; il nome del fattore resta di tox |
| 2 | `daodan/core/dynamic/python.py:120-125` | `tuple(int(...))` contro `MONITORING` | `python_at_least` o `in_interval` |
| 3 | `daodan/core/dynamic/python.py:463` | `numeric_release(...)[:2] not in VERIFIED` | `in_cycle("python", …)` |
| 4 | `daodan/core/premap/renovate.py:195-216` | regex `TAG_VERSION`, `TAG_HASH`, `NUMBER` e tabella `DEV_CONTAINERS` | un solo adattatore `oci-tag` nel motore (tag → versione e variante; digest → solo uguaglianza), oppure il modulo di versioning `docker` di Renovate nel container con test di parità (presenza **non accertata**) |
| 5 | `daodan/core/versions.py:103-127` | `python_series("3.11-slim")`: secondo parser di tag | lo stesso adattatore del n. 4 |
| 6 | `daodan/core/container.py:1564-1568` | versione di Kiri con `tuple(map(int, …))` | **eccezione** dichiarata: confronta lo strumento di Daodan, non il progetto; il modulo è solo stdlib per scelta (`:1557`) |
| 7 | `daodan/core/indexers/go.py:322` | tag `go1.N` contro il minor di `GO_VERSION` | **eccezione** dichiarata: semantica dei vincoli di build di Go; valore basso |
| 8 | `daodan/core/indexers/java.py:106-107` | regex `1\.[0-7]\|[1-7]` sul `pom.xml` nel container | **eccezione da dichiarare o sostituire**: è anche una regex su markup, che AGENTS.md ammette solo su testo senza grammatica |
| 9 | `daodan/core/preparation/node.py:419-468` | `_locked_lerna_version` rilegge `package-lock.json`, `pnpm-lock.yaml` e yarn riga per riga | leggere il fatto `node_declarations[].locked` già prodotto da `premap/npm_lock` |
| 10 | `daodan/core/stack_recognition.py:170-173` | normalizzazione PyPI con `str(SpecifierSet(...))` | `versions.normalize("pypi", …)`: libreria ufficiale, ma dentro il motore |
| 11 | `daodan/core/premap/uv_pip.py:61` | primo specificatore qualunque sia l'operatore | `versions.pinned_release(dialect, spec)` che accetta solo `==`/`===`; oggi il rischio è teorico perché `uv pip compile` scrive sempre `==` |
| 12 | `daodan/core/indexers/clang_run.py:198-199`, `clang.py:1116-1126` | `clean()` sostituisce `:`, `+`, `~` con `_` nelle versioni dpkg/apk | conservare la versione originale e confrontarla con lo schema `deb`/`apk` del motore (SC-3) |

Euristiche fuori dal motore da marcare come tali, non comparatori: `indexers/css.py:77-81` (banner, percorso
`bootstrap-5.3.0`, URL CDN; il riferimento `npm` da jsdelivr/unpkg resta un fatto legittimo, marcato `from: url`) e
`dynamic/callgrind.py:70` (nome-versione dal percorso del registro Cargo).

Priorità: P1 di conformità alla regola («Un confronto scritto altrove è un difetto»), P2 per l'impatto sui verdetti
(nessuno tocca `daodan/security/`). Ogni eccezione resta con un commento accanto e una riga nell'elenco delle
eccezioni del motore.

### A.2 Casi di versione per ecosistema: comportamento attuale e richiesto

#### A.2.1 Ecosistemi confrontati oggi

Legenda: ✔ gestito dal motore; ↷ delegato allo strumento ufficiale in Kiri; ✖ rifiutato con `None` o lacuna
esplicita; ⚠ gestito con un limite.

| Caso | npm | PyPI | crates | Toolchain (node/bun/deno, python) | Comportamento richiesto |
|---|---|---|---|---|---|
| Esatta | ✔ `SemVer.parse`, `v` tolto (`versions.py:34`) | ✔ PEP 440 | ✔ SemVer stretto, `v` rifiutato | ✔ `pin` | invariato |
| Incompleta (`20`, `3.12`) | come release ✖; come richiesta = `20.x` | release `1.2 == 1.2.0`; richiesta Poetry `==1.2` | richiesta = `^1.2` | `pin` di serie; mise risolve (`constrain_tool`) | una versione incompleta non è mai una release confrontabile per gli schemi SemVer (`role=declared`) |
| Intervalli aperti e chiusi | ✔ node-semver | ✔ `SpecifierSet` | ✔ via `_cargo` | ↷ npm `semver`, `uv` | solo per `possible`; il dialetto è dichiarato dal produttore, non dedotto |
| Wildcard `x`/`*` | ✔ | `==1.2.*` ✔; `1.2.*` nudo via Poetry | ✔ | ✔ `range` | come sopra |
| Caret | ✔ | via Poetry | ✔ (implicito in Cargo) | Poetry `^3.9` ✔ | dialetto esplicito: `pep440` contro `poetry` (V-09) |
| Tilde | ✔ (`~1.2` = `<1.3.0`) | `~=` PEP 440; `~` via Poetry | ✔ | ✔ | idem |
| Prerelease/rc | ✔ regola npm (`versions.py:189-192`), differenziale | ✔ (su `packaging` 26.3 `>=1.0` contiene `2.0rc1` già selezionato; 26.4 **non accertato**) | ⚠ regola npm usata per Cargo, senza differenziale | ⚠ `3.13.0rc1` classificato `range` e poi escluso da `uv` | test differenziale Cargo e PEP 440 su Modal; classificazione per strumento |
| Build metadata | ⚠ ignorato nella precedenza, distingue l'identità (`release_key`) | versione locale `+abc` distingue | come npm | — | uguaglianza di precedenza nel confronto con la lista OSV (VR-5) |
| Alias e tag (`latest`, `next`, `stable`) | ✔ solo con dist-tag osservati nella stessa corsa (`admits`, `scan.py:131-145`); alias `npm:` ✖ | ✖ | ✖ | nvm `node`/`stable` → `latest`, `lts/*` → `lts` | un tag è una richiesta mobile: `floating_tag` finché un fatto con `observed_at` non lo lega a una release |
| Snapshot/dev | `-dev` come prerelease | `.devN` ✔ | prerelease | — | invariato |
| Git (branch, tag, commit) | ✖ in richiesta; escluse dall'installato senza contarle (`npm_installed.cjs:43`) | ✖; `uv pip compile` senza specificatore → versione `None` | ⚠ la versione del crate git è registrata come crates.io (ID-1) | — | `unsupported_source` con `vcs_url` e commit; mai confronto per nome |
| Locali/path | ✖ (`file:`, `link:`, `workspace:`) | ✖ | `local: True` escluso (`cargo.py:62`) | — | `unsupported_source` (`path_source`), visibile |
| Epoca e revisioni | n/a | ✔ epoca PEP 440; `in_cycle` esclude epoca ≠ 0 | n/a | — | invariato |
| Backport di distribuzione | n/a | n/a | n/a | — | n/a |
| Architettura e piattaforma | installato osservato in Kiri (linux-x64) | marker conservati, più nodi in `uv --universal` | `target` conservato | mise sceglie per l'immagine; `uv` filtra `variant == default` | `platform` nell'evidenza, mostrato (PA-1) |
| Più versioni installate | ✔ per `location` (`npm_installed.cjs:61-66`), ma la chiave d'identità collassa (ID-3) | per radice d'ambiente | per nodo del grafo | — | un componente per `(origine, ambiente, posizione)` (D5) |
| Diretta/transitiva/opzionale | `direct` ✔; un opzionale mancante non conta come buco | `direct` dal grafo | `direct` e `kind` dev | — | `direct` e `scope` per evidenza |
| Lockfile, workspace, monorepo | `package-lock`/`npm-shrinkwrap` v2/v3 (`npm_lock.py:103-128`), workspace per radice; pnpm/Yarn/Bun solo richieste (r4 E10, P2) | `poetry.lock` via `poetry show` ✔; **`uv.lock` non proiettato** (VR-2); requisiti via `uv pip compile` (risoluzione fresca); Pipfile.lock e pdm.lock senza produttore | `cargo metadata --locked` ✔ | — | lock come `locked` per ogni gestore che ha un lock ufficiale; risoluzione fresca marcata |

Le toolchain JDK, .NET e Go sono l'ecosistema `toolchain`, oggi `unsupported`; i cicli EOL coprono solo node e
python a tre parti (V-17).

#### A.2.2 Ecosistemi dell'estensione

Oggi tutti questi ecosistemi finiscono in `unsupported_ecosystem` (nessun `osv` nel registro o nessun feed). La
colonna «Oggi» dice che cosa registrano già i produttori; le altre il comportamento richiesto. «Kiri» indica che la
selezione la fa lo strumento ufficiale nel container (regola invalicabile), con una riga `VERSION_RULES` dove il
comportamento cambia per versione dello strumento (D11). Dove non c'è una fonte letta oggi, la cella dice
**non accertato**.

| Ecosistema | Oggi | Esatta, incompleta | Intervalli, wildcard, caret, tilde (dialetto) | Prerelease, build, snapshot | Alias/tag, git, locali | Epoca, revisioni, backport | Piattaforma, più versioni, ambito, lock/workspace |
|---|---|---|---|---|---|---|---|
| **Maven** | dichiarazioni dai lettori; riferimenti SCIP `maven/g/a` senza versione affidabile (SC-1) | `1.0` nel POM è un requisito **morbido**, non un pin: la selezione viene da `dependency:tree`/`dependency:list` in Kiri. Ordinamento `ComparableVersion`: zeri e `final`/`ga` finali rimossi | `[1.0,2.0)`, unioni `(,1.0],[1.2,)`; nessun caret o tilde | qualificatori `alpha < beta < milestone < rc = cr < snapshot < "" = final = ga = release < sp`, senza distinzione di maiuscole. SNAPSHOT non è speciale nell'ordinamento ma è un artefatto mobile: `floating_tag` salvo una release con timestamp registrata (forma del timestamp **non accertata** nelle fonti lette) | nessun tag; dipendenze `system` e repository locali → `unsupported_source`; origine (Central, Google Maven, Clojars) come `repository_url`, coerente con il suffisso OSV `:<REMOTE-REPO-URL>` | nessuna; jar shaded in VE-2 | `classifier` come qualificatore; una versione per modulo (nearest wins); multi-modulo per modulo; scope `compile/runtime/test/provided/system` e `optional`; JSON di `dependency:tree` dalla 3.7.0 (`VERSION_RULES`) |
| **Gradle** | dichiarazioni (`premap/gradle.py`); SDK Android come toolchain | versione nuda = `require` (può salire per risoluzione dei conflitti); per gli avvisi vale l'ordinamento **Maven** di OSV, non quello di Gradle | `[1.0,2.0)`, `1.+`, `latest.release`, rich versions `strictly`/`require`/`prefer`/`reject` | ordinamento Gradle (`dev` più basso, `rc < snapshot < final < ga < release < sp`) solo per la preparazione | versioni dinamiche risolte solo in Kiri (script init con `ResolutionResult`; `getAllComponents` dalla 1.10: `VERSION_RULES`); `project(...)`, `files()`, `includeBuild` → locali | — | configurazioni diverse possono risolvere versioni diverse: un'evidenza per configurazione; `gradle.lockfile` per configurazione (`g:a:v=conf1,conf2`) → `locked` |
| **NuGet** | dichiarazioni (`premap/dotnet.py:146-148`); `dotnet restore` in Kiri; SCIP con versione d'assembly `2.0.0.0` (SC-1) | `1.0` = **minimo inclusivo** risolto alla più bassa accettabile; `[1.0]` esatta. Normalizzazione: `1 == 1.0.0.0`, zeri iniziali rimossi, quarto segmento `Revision` | `[1.0,2.0)`, flottanti `6.*` | SemVer 2 con prerelease senza distinzione di maiuscole; build metadata ignorato | flottanti risolti dal ripristino; `ProjectReference` e feed locali o privati → origine | — | per TFM (`net8.0`, `net48`) e per RID; pacchetti impliciti `(A)`; `dotnet package list --include-transitive --format json` solo da .NET 10, prima `dotnet list package` (`VERSION_RULES`); lock `packages.lock.json` (non riletto oggi: **non accertato**) |
| **RubyGems** | dichiarazioni Renovate; `lockedVersion` scartato (`renovate.py:1120`) | `1.0 == 1.0.0` (zeri finali ignorati) | `~>` pessimistico, `>=`; `~> 2.2` = `>=2.2 <3.0` | una lettera rende prerelease; segmenti stringa sotto i numerici | sezioni `GIT` e `PATH` del `Gemfile.lock` → `unsupported_source` | — | piattaforma della gem (`-x86_64-linux`) come qualificatore `platform`, una variante per piattaforma; `Gemfile.lock` con `Bundler::LockfileParser` (stabilità **non accertata**) o `lockedVersion` di Renovate (popolamento in 44.239.1 **non accertato**) |
| **Composer** | dichiarazioni Renovate | normalizzazione a quattro parti `1.2.3.0` | `~1.2` = `>=1.2 <2.0.0` (**diverso da npm**), `^`, `\|\|`, trattino inclusivo, `1.0.*` | stabilità `dev < alpha < beta < RC < stable`; flag `@dev` | `dev-main`, `1.x-dev` sono riferimenti git mobili: confronto solo con il commit del lock; repository `path` → locali; pacchetti piattaforma `php`, `ext-*` = toolchain, non pacchetti | — | `composer.lock` (`composer show --locked --format=json` in Kiri); repository Drupal come sotto-namespace (ID-8) |
| **Go** | `require` come dichiarazione, `Indirect` saltati, `replace` fuori dall'identità (`premap/go.py:143-165`); dinamico senza versione | `v1.2.3`; OSV senza `v` | nessun intervallo: `require` = **minimo** MVS; la selezione è la build list `go list -m -json all` in Kiri | tre forme di pseudo-versione, ordinate sopra la base e sotto il tag successivo; `+incompatible` per v2+ senza `go.mod` è build metadata, ignorato in precedenza (coerente con Go). Comportamento di `semver` 3.0.4 sulle pseudo-versioni **non accertato**: test contro `golang.org/x/mod/semver` | `@latest`, branch, commit diventano pseudo-versioni nel `go.mod`; `replace` verso una cartella → `unsupported_source`; `replace` modulo→modulo → identità del sostituto | toolchain distinta: `go 1.21`, `toolchain go1.21.3` con schema `golang-toolchain` (`1.21 < 1.21rc1 < 1.21.0`, r4 E11); `stdlib` confrontata con la toolchain installata | `custom_ranges` (FM-2); `imports[].goos/goarch` (PA-4); `vendor/modules.txt`; workspace `go.work` |
| **Hex** | `mix.exs` letto con tree-sitter; nessun ripristino | SemVer 2.0 stretto (2 valori non conformi su 37.439) | `~> 2.0` = `<3.0.0`, `~> 2.0.0` = `<2.1.0`; `and`/`or`; requisiti lasciati `unsupported_version` finché un produttore non ne ha bisogno | Hex usa `allow_pre: false`; trattamento del build in `Version.compare` **non accertato** | dipendenze `git:`/`path:` → `unsupported_source` | — | `mix.lock` (struttura **non accertata**), `rebar.lock`; umbrella per app |
| **Pub** | nessuno | SemVer 2.0.0-rc.1 | `^1.2.3` = `<2.0.0`, `^0.1.2` = `<0.2.0`; `any` | **build confrontato** (`pub_semver`, osv-scalibr `ParsePubVersion`): adattatore dedicato (VR-6) | sorgenti `hosted`/`git`/`path`/`sdk` nel `pubspec.lock`: solo `hosted` confrontabile; `sdk: flutter` = toolchain | — | `pubspec.lock`, `dart pub deps --json` in Kiri |
| **SwiftPM** | nessuno | tag git SemVer 2.0 (1 valore non conforme su 113: `1.20`); identità per URL (OSV `SwiftURL`) | `from:`, `.upToNextMajor`, branch, revisione (**non accertato** su fonte ufficiale) | SemVer | pin con solo `revision` (branch o commit) → solo confronto `GIT` | — | `Package.resolved` v2/v3 (formato **non accertato** oggi); pacchetti solo Apple non risolvibili su Linux: lacuna |
| **Hackage (PVP)** | nessuno | `A.B` major, `C` minor; confronto numerico lessicografico, **niente normalizzazione degli zeri** (`2.0.1.0 > 2.0.1`) | Cabal `>=`, `&&`, `\|\|`, `==1.1.4.*`, `^>=` (semantica non presente nella pagina PVP: **non accertata**) | nessun prerelease in PVP | `source-repository-package` git → `unsupported_source` | revisioni dei metadati Hackage: **non accertato** | `plan.json` senza schema documentato; `stack.yaml.lock`; GHC come toolchain (OSV `GHC`) |
| **CRAN** | nessuno | almeno due interi, `.` e `-` equivalenti; non è un decimale; a parità di prefisso più componenti = maggiore (osv-scalibr `ParseCRANVersion`) | `(>= 3.1-20)` in `Depends` | nessuno | `Remotes` GitHub → `unsupported_source` | — | `renv.lock` (`renv::lockfile_read`); Bioconductor senza tipo PURL e senza dati OSV (404) |
| **Julia** | nessuno | `VersionNumber`: solo il major obbligatorio (`v"2" == v"2.0.0"`) | `[compat]` di Pkg (caret implicito **non accertato**) | **build ordinato sopra la base** (VR-6); ordine tra due build diversi **non accertato** | `repo-url`/`path` nel `Manifest.toml` → origine; identità nome+UUID (ID-7) | — | `Manifest.toml` (`manifest_format` 2.0 da Julia 1.7, 2.1 da 1.13); `_jll` = librerie native (VE-7) |
| **opam** | nessuno | ordine «Debian-like», `~` prima della fine; epoche non nominate dalla pagina | formule `{>= "1.0"}` | `~` come prerelease | pin git/path → `unsupported_source` | nessuna epoca (**non accertato** l'equivalenza con dpkg) | lock opam, switch export; 494 valori su 1530 non SemVer |
| **Conan 2** | grafo da Conan in Kiri (`cmake.py:525-573`), solo nome e versione | SemVer esteso a N parti numeriche, lettere minuscole | `[>=1.0 <2.0]`, `~`, `^`, `include_prerelease` | prerelease < release; **build metadata ordinato** (diverso da SemVer) | `user/channel` e ricette private → origine | revisioni `#rrev` (ricetta) e `:prev` (pacchetto) come qualificatori `rrev`/`prev`; patch delle ricette (§7.4) | profili (`os`, `arch`, `build_type`) = piattaforma; `conan.lock` 0.5 `name/version#rrev%timestamp`; ConanCenter senza dati OSV (404) |
| **vcpkg** | `version>=` e override fusi in `version`, `port-version` ignorata, schema perso (`premap/vcpkg.py:26-33`, V-04 P2); risoluzione `x#port` (`cmake.py`) | quattro schemi: `version` (meno sezioni prima: `0 < 0.1 < 0.1.0 < 1`), `version-semver`, `version-date`, `version-string` (non ordinabile). **Schemi diversi non si confrontano**: errore `incomparable_schemes` | `version>=` = minimo; `overrides` = pin; baseline | secondo lo schema | registri git alternativi → origine (`vcs_url`) | `#port-version` come spareggio a parità di versione; qualificatore `port_version`; patch del port (§7.4) | `triplet` (oggi solo `x64-linux`, PA-5); baseline = lock (`repository_revision`); OSV `vcpkg` definito senza dati (404) |
| **dpkg** (Debian, Ubuntu) | mappa dpkg di clang con versione corrotta (SC-3) | `[epoch:]upstream[-revision]` | `>=`, `<<`, `>>`, `=` nelle dipendenze: solo `possible` | `~` ordina prima di tutto, anche della fine | — | epoca numerica; backport `+deb12u3`, rebuild `+b1`, Ubuntu `-3ubuntu0.10`, `~22.04.1`, ESM `+esm1`; confronto **solo** con il feed della stessa release, per pacchetto sorgente (§7.4, ID-6) | multi-arch: un componente per architettura; inventario da `dpkg-query -W` in Kiri/`docker_build` |
| **rpm** (Red Hat, Alma, Rocky, SUSE) | nulla | `[EPOCH:]VERSION[-RELEASE]`, epoca omessa = 0; Red Hat scrive `0:` esplicito, AlmaLinux no | `>=`, `=`; una capacità senza release combacia con ogni release | `~` più vecchio, `^` più nuovo; `.`, `_`, `+` non confrontati | — | stream Red Hat (`Red Hat:enterprise_linux:9::appstream`) parte dell'identità; come ricavarlo offline dal rpmdb **non accertato** | multilib (`x86_64` e `i686`) come componenti distinti; `rpm -qa --qf` in Kiri |
| **apk** (Alpine) | `/lib/apk/db/installed` letto solo nella mappa clang | `number{.number}{letter}{_suffix{number}}{~hash}{-rN}` | `>=`, `~` | suffissi `alpha < beta < pre < rc < (nessuno) < cvs < svn < git < hg < p` | — | revisione `-rN`; avvisi per origine (`o:`); suffisso `:v<release>` obbligatorio; chiave secdb `"0"` di semantica **non accertata** (non leggerla come «corretto in 0») | `apk info` in Kiri |
| **pacman** | nessuno | `[epoch:]pkgver-pkgrel` | `>=` | — | — | epoca > pkgver > pkgrel | tracker senza licenza e senza OSV: `unsupported_ecosystem` |
| **Homebrew** | manager Renovate scartato | classe `Version` di Homebrew | — | — | tap di terzi → origine | revisione `_N` (`PkgVersion`) | bottle per tag di sistema; riguarda soprattutto macchine macOS dove Kiri non gira: di solito solo dichiarato |
| **Nix** | nessuno | `builtins.compareVersions` | — | regola `pre` non descritta nella pagina letta | — | identità = revisione nixpkgs + attributo + versione + patch | `flake.lock` per revisione; nessuna fonte di avvisi: `unsupported_ecosystem` |
| **OCI** | riferimenti testuali; due parser di tag a mano (A.1 n. 4-5); digest risolto per le build ma non registrato | il tag non ha ordinamento; l'identità è il digest (`sha256:` 64 esadecimali minuscoli) | — | — | tag mobile (`3.12-slim`, `latest`) → `floating_tag` finché il produttore non registra il digest | si confronta solo l'inventario contenuto (pacchetti di distribuzione e di linguaggio), mai il nome dell'immagine | l'indice multi-piattaforma ha un digest diverso dai manifest per piattaforma; `pkg:oci/<nome>@sha256:…?repository_url=…&tag=…` (namespace vietato) |
| **Terraform** | `required_version` come toolchain; manager Renovate `terraform` scartato | provider SemVer | `~>` (cresce solo il componente più a destra), `,` = AND | i range **non selezionano mai** prerelease, solo l'uguaglianza esatta | moduli da git con `?ref=` → `unsupported_source` | — | `.terraform.lock.hcl` solo per i provider (`version`, `constraints`, hash `h1:`/`zh:`); i moduli non sono bloccati; nessun ecosistema OSV; tipo PURL assente (`pkg:generic`) |
| **GitHub Actions** | nessuno | `uses: owner/repo@ref` | — | — | tag spostabile, branch o SHA completo. Lo SHA si confronta con un avviso solo se un fatto osservato lo lega a un tag; altrimenti `floating_tag` o `unsupported_source`. `.github/workflows/actions.lock` (`gh actions-lock`) registra il commit di ogni azione, anche transitiva → `locked` | — | azioni composite e Docker portano inventari figli; chiave dal nome OSV (ID-9); forma dei range OSV per questo ecosistema **non accertata** |

### A.3 Semantica ufficiale e librerie usabili da Python

Principio (c2 §7.1, r3 §6.2): il passo 9 gira sull'host, anche in `security scan --watch`, e confronta offline. Per
questo serve un'implementazione Python per schema. Vale solo se un test di parità contro lo strumento ufficiale la
tiene allineata.

| Schema | Riferimento ufficiale (oracolo) | Opzione Python | Licenza | Valutazione |
|---|---|---|---|---|
| PEP 440 | `packaging` (riferimento PyPA), `pip`/`uv` | `packaging` 26.4 (già in uso) | Apache-2.0 OR BSD-2-Clause | mantenere; aggiungere il differenziale contro `uv` |
| npm (node-semver) | npm `semver` del Node fissato | `node-semver` 0.9.2 (già in uso), port di `isaacs/node-semver` senza versione JS dichiarata | MIT | mantenere; riga del port in `docs/upstream-gaps.md`; differenziale già presente |
| SemVer 2.0 | specifica SemVer | `semver` 3.0.4 (già in uso; ignora il build nel confronto) | BSD-3-Clause | solo dove l'ordinamento ufficiale ignora il build; **mai** per Julia, Pub, Conan |
| Cargo | crate `semver` della versione di Cargo fissata | traduzione `_cargo` esistente | — | differenziale con un binario Rust preso da una release a hash fissato, su Modal |
| Poetry | `poetry` | `poetry-core` 2.5.0 (già in uso) | MIT (non riverificata oggi) | dialetto dichiarato dal produttore |
| Maven | `maven-artifact` `ComparableVersion` (`java -jar maven-artifact.jar v1 v2 …`) | univers `MavenVersion` (da `pymaven` incorporato) | Apache-2.0 (univers: Apache-2.0 AND BSD-3-Clause AND MIT) | candidato, sotto parità |
| NuGet | `NuGet.Versioning` | univers `NugetVersion` | Apache-2.0 | candidato, sotto parità |
| Go | `golang.org/x/mod/semver.Compare`, `go/version.Compare` | SemVer dopo aver tolto `v` | BSD-3-Clause (oracolo) | candidato: forme valide SemVer 2.0; da provare sulle pseudo-versioni |
| RubyGems | `Gem::Version` | univers `RubygemsVersion` | licenza di RubyGems non riverificata oggi | candidato, sotto parità |
| Composer | `composer/semver` (`VersionParser::normalize`, `Comparator`) | univers `ComposerVersion` è solo una sottoclasse SemVer che toglie `v` | MIT (oracolo) | **non adatto**: serve un port della normalizzazione a quattro parti e delle stabilità |
| Hex | `Version` di Elixir | SemVer stretto per le release | Apache-2.0 (oracolo) | riuso SemVer per le release; dialetto `~>` solo se serve |
| Pub | `pub_semver` | nessuna in univers | BSD-3 (non verificata oggi) | port breve con il build ordinato |
| Julia | `Base.VersionNumber` | nessuna in univers | MIT (oracolo) | port breve con il build ordinato |
| Hackage | `Distribution.Version` di Cabal | tupla di interi | BSD-3 (oracolo) | port breve |
| CRAN | `utils::compareVersion`, `package_version` | tupla di interi | GPL (oracolo, usato solo come processo) | port breve |
| opam | `OpamVersionCompare` | univers `DebianVersion` non garantito equivalente | LGPL con eccezione (non verificata oggi) | port dedicato sotto parità |
| Conan 2 | `conans.model.version.Version` | univers `ConanVersion` (port) | MIT (`conan` intero) | port di univers sotto parità; il pacchetto `conan` intero è troppo pesante come dipendenza |
| vcpkg | vcpkg | nessuna (né univers né osv-scalibr) | MIT (oracolo) | port breve dai documenti ufficiali, casi presi dagli esempi ufficiali |
| dpkg | `dpkg --compare-versions` | univers `DebianVersion` (da debian_inspector, MIT) | Apache-2.0/MIT | candidato sotto parità. **Evitare** `python-debian` 1.1.1 (GPL-2.0-or-later) e `python-apt` (binding GPL, solo Debian/Ubuntu) in-process in un prodotto MIT |
| rpm | `rpmvercmp`, `rpmdev-vercmp`, `rpm --eval '%{lua: print(rpm.vercmp(...))}'` | univers `RpmVersion` (da python-rpm-vercmp/antlir, MIT AND Apache-2.0); il binding `rpm.labelCompare` richiede la libreria rpm (GPL/LGPL) | — | univers sotto parità |
| apk | `apk version -t` | univers `AlpineLinuxVersion`, che usa l'algoritmo di **Gentoo** (pkgcore, BSD-3), non quello di apk-tools | — | solo con parità misurata; se diverge, port dedicato |
| pacman | `vercmp` | univers `ArchLinuxVersion` (da msys2-web, MIT) | — | nessun feed: non prioritario |
| Homebrew | classe `Version` di Homebrew | nessuna | BSD-2 (non verificata oggi) | P3 |
| Nix | `builtins.compareVersions` | nessuna | LGPL-2.1 | nessun feed |
| OCI | specifica OCI `descriptor.md` | uguaglianza di digest | — | nessun ordinamento |
| Terraform | `hashicorp/go-version` | SemVer | MPL-2.0 (non verificata oggi) | nessun feed |

Librerie trasversali:

- **univers 32.0.1** (Apache-2.0 AND BSD-3-Clause AND MIT; dipende da `attrs`, `packaging`, `semantic-version`,
  `semver` non fissato). È un'implementazione di riferimento di vers, non lo strumento ufficiale di nessun ecosistema.
  Le classi sono reimplementazioni; la loro presenza identica nel tag 32.0.1 è **non accertata** (viste su `main`).
  `semantic-version` aggiungerebbe un secondo motore SemVer: va confinato perché il motore unico resti `versions.py`.
  Si adotta adattatore per adattatore, con parità e una riga in `docs/upstream-gaps.md`; mai per npm, PyPI e Cargo,
  che Daodan copre meglio.
- **vers**: sintassi `vers:<schema>/<vincoli>`, forma canonica obbligatoria, licenza MIT. Lo stato normativo è
  **non accertato**: non è uno standard Ecma pubblicato (r3-verify correzione 6) e compare come «Annex A (normative)
  Version Range (VERS) specification (inlined)» nel testo di lavoro della specifica CLE sul sito di TC54 (ECMA-428 è pubblicato, 1ª edizione dicembre 2025;
  che contenga l'allegato VERS è non accertato). purl è ECMA-427, 2ª
  edizione. Uso in Daodan: solo forma di stampa ed esportazione degli intervalli (CycloneDX `versionRange`), mai chiave
  di confronto.
- **osv-scalibr `semantic`** (Apache-2.0): comparatori riscritti in Go per gli ecosistemi elencati in `semantic/parse.go` (34 rami
  `case`); `ErrUnsupportedEcosystem` per opam e vcpkg. Non si usa nel prodotto (comparatori fuori da `versions.py`). I vettori
  `semantic/testdata/<eco>-versions.txt` sono riusabili come casi di prova; come sono generati è **non accertato**.
- **`osv` su PyPI** 0.1.3: archiviato e con dipendenze Google Cloud. Non usabile.

Strategia dei test di parità:

1. **Adattatore contro oracolo.** Un test `security_integration` per schema in `tests/test_versions.py`, costruito
   come `test_offline_constraints_against_npm_on_modal`. La griglia unisce gli esempi della documentazione ufficiale,
   i vettori di osv-scalibr, **tutti** i confini `introduced`/`fixed`/`last_affected` e le liste `versions`
   dell'archivio OSV dell'ecosistema, più i casi avversi (prerelease, epoche, `~`, `^`, zeri, maiuscole,
   qualificatori). L'oracolo gira nell'immagine fissata su Modal, preso da release a hash fissato: niente
   compilazione su questa macchina. Il test resta nel repository e non entra in Verify (test minimi su `develop`).
2. **Matcher contro osv-scanner (B2, D10).** Eseguibile in fase 2 senza dipendere da fasi successive: esporta i
   componenti di `security.json` v1 di oggi in `osv-scanner.json`, lancia `osv-scanner --offline` sugli stessi
   `all.zip` della stessa edizione, **senza** risoluzione transitiva via deps.dev (che osv-scanner interroga per
   default), e confronta i finding per componente. Il log resta nel benchmark.
3. **Manutenzione.** Ogni port ha una riga in `docs/upstream-gaps.md` con la versione dell'oracolo e la data
   dell'ultimo controllo. Il differenziale si rilancia quando cambia la libreria o l'oracolo, e una volta al mese
   secondo il protocollo del registro.

### A.4 Le nove nozioni di versione

| Nozione | Definizione | Passo proprietario | Campo oggi | Campo proposto | Uso nel passo 9 |
|---|---|---|---|---|---|
| Dichiarata | il testo scritto nel manifesto (`^1.2`, `>=2`, `1.0` Maven) | passi 3-4 (lettori, Renovate `currentValue`) | `facts.packages[].version`, `modules[].libraries[].version`; prova `declared` (`inventory.py:199`) | `versions.declared = {text, dialect}` | solo `possible` tramite `admits()`; mai confronto |
| Richiesta | il vincolo che il risolutore riceve davvero dopo override, risoluzioni, file di vincoli, pin della toolchain e minimi (npm `overrides`, Gradle `strictly`, Go `require`, vcpkg `overrides`, `.nvmrc`) | passi 3-4, Kiri | solo per le toolchain: `facts.toolchains[].version`; per i pacchetti nessun campo distinto | `versions.requested = {text, role, dialect}` con `role` ∈ `minimum`, `pinned`, `override`, `toolchain`. Sostituisce `toolchain_requested` di d1 §9.3 e riconcilia i ruoli di c2 §7.4 | cicli EOL per le toolchain; per i pacchetti solo `possible`; un `minimum` dà `unresolved_version` con `minimum_only` |
| Risolta | la release scelta da un risolutore **senza** lock, al momento dell'analisi | passo 4, Kiri | `package_graphs[].nodes[].version` → prova `resolved` (`uv pip compile`, Conan, vcpkg) | `versions.resolved = {version, observed_at}`, qualità `medium` | confronto, marcato «alla data della risoluzione» |
| Bloccata | la release scritta in un lockfile ufficiale, o prodotta da uno strumento vincolato al lock (`cargo metadata --locked`, `poetry show`) | passi 3-4 | `node_declarations[].locked[]` solo npm; Cargo e Poetry arrivano come `resolved` | `versions.locked = {version, lock_file}` | confronto |
| Installata | la release presente su disco in un ambiente osservato | Kiri (Arborist, in futuro `dpkg-query`, `rpm -qa`, `apk info`), passo 6 (`installed_packages` di scip-python) | `node_installations[].installed[]` (`version`, `location`, `direct`, `alias`, `tag`, `observed_at`); `indexer.installed_packages` | `versions.installed = {version, location, environment, observed_at}` | confronto, con precedenza |
| Effettivamente usata | la prova che il codice la usa: riferimento SCIP (passo 6) o osservazione a runtime (passo 7) | passi 6 e 7 | righe esterne SCIP → prova `referenced`; osservatori con `version: None` | `usage = {static, runtime, evidence[], reported_version}`; `reported_version` è solo testo dell'evidenza | **mai** confronto (D6): priorità e presentazione; conflitto `used_differs` se una versione affidabile diverge |
| Disponibile nel registro | la release che un tag o il registro indicava al momento T | Kiri (registro osservato); il passo 9 non interroga registri | `installed[].available` (solo bersaglio di un dist-tag npm diretto), `cycles[].latest` | `versions.registry_available = [{tag, version, observed_at}]` | informazione; conferma che `fixed` esiste |
| Colpita da avviso | l'insieme di release che il record dichiara colpite | catalogo (dati dell'edizione) | `findings[]` con `version`; intervalli nel payload del record | `findings[].affected = {events, versions, range_type}`, più `vers` solo per l'export | verdetto |
| Correzione disponibile | il confine `fixed` dell'intervallo che contiene la release | catalogo | `sources[id].fixed` (`matching.py:55-58`) | `findings[].fix = {boundary, nearest, all, confirmed_available}` | consiglio «corretto da (dal record)»; «disponibile» solo con un fatto `registry_available` |

Le prime sette appartengono all'inventario, le ultime due al rapporto. Il campo `version` unico di oggi, che porta
più ruoli (c2 §5 caso 1), sparisce.

Regole di precedenza per la versione da confrontare (`compare`):

1. `installed` > `locked` > `resolved`. Mai `declared`, `requested` o un minimo; mai `used` (D6); mai
   `registry_available`.
2. Due installazioni diverse (posizione, ambiente, origine) sono due componenti, non una scelta (D5).
3. `resolved` senza lock produce un verdetto marcato con `observed_at`.
4. Senza una versione confrontabile il componente è `unresolved_version` con il motivo. `possible` resta solo per
   l'incertezza dal lato del record (`uncomparable_record`), così i due stati non si sovrappongono (critic §4.3).

Conflitti, ambiguità e informazioni mancanti:

| Caso | Esempio | `reason_code` | Come lo mostra il rapporto |
|---|---|---|---|
| Lock non aggiornato | `declared ^2` ma `locked 1.9.0` | `lock_stale` | versione confrontata `1.9.0 (bloccata)`, avviso sulla dichiarazione non soddisfatta |
| Installato diverso dal lock | `locked 4.17.20`, `installed 4.17.21` nello stesso ambiente e posizione | `installed_differs` | confronta l'installata, elenca la bloccata in «altre versioni viste» |
| Solo risoluzione fresca | `uv pip compile` senza lock | `fresh_resolution` | verdetto con la data della risoluzione e qualità `medium` |
| Solo minimo | Go `require` senza build list | `minimum_only` | `unresolved_version`, candidati `possible` dagli intervalli |
| Tag mobile | `latest`, `image:3.12-slim`, `actions/checkout@v4` senza SHA osservato | `floating_tag` | `unresolved_version` |
| Più voci per piattaforma | `pylock.toml` con lo stesso nome e `marker` diversi, senza un fatto sull'ambiente | `multiple_candidates` | tutte le voci, ciascuna con la sua condizione |
| Versione d'uso diversa | SCIP riporta una versione affidabile diversa da quella installata | `used_differs` | segnalazione accanto al componente; nessun cambio del verdetto |
| Versione assente per costruzione | `pylock.toml` per vcs o directory («MUST NOT»), dipendenza git | `git_source`, `path_source` | `unsupported_source` |
| Origine ignota | prefisso di `source` Cargo non nell'elenco consentito | `unknown_origin` | `unsupported_source` |
| Schemi incompatibili | vcpkg `version-date` contro un confine `version` | `incomparable_schemes` | `possible` per quell'avviso (§9.6) |

### A.5 Struttura proposta del motore unico

```text
daodan/core/versions.py           # façade invariata: parse_version, release_key, compare, equal,
                                  # in_interval, in_cycle, requirement, admits, supports
daodan/core/version_schemes/      # un modulo per schema, solo funzioni pure
    pep440.py  semver.py  npm.py  cargo.py  poetry.py      # spostamento dell'esistente
    maven.py   nuget.py   golang.py  golang_toolchain.py   # nuovi, uno per volta
    gem.py     composer.py  deb.py  rpm.py  apk.py  vcpkg.py  oci_digest.py  oci_tag.py
```

- **Interfaccia di un adattatore**: `parse(text) -> Release`, `key(release)` (identità dell'artefatto),
  `compare(a, b)` o un ordinamento totale, `equal(a, b)` (uguaglianza di precedenza), e facoltativamente
  `requirement(text, dialect) -> Requirement`. Un `Release` porta il suo schema: confrontare release di schemi diversi
  è un errore, non un `False`.
- **Registro**: `daodan/core/ecosystems.py` aggiunge a `Ecosystem` i campi `scheme` (nome vers dove esiste: `pypi`,
  `npm`, `semver`, `maven`, `nuget`, `golang`, `gem`, `composer`, `deb`, `rpm`, `alpine`, …), `dialects` (i dialetti
  che i produttori registrano), `semver_ranges` (come leggere un range OSV `SEMVER`) e `list_equality`
  (`text` o `precedence`). `daodan/security/sources.py:11` diventa
  `ECOSYSTEMS = {n: s.osv for n, s in REGISTRY.items() if s.osv and versions.supports(s.scheme)}`. Lo schema dipende
  dal pacchetto solo dove l'ecosistema lo dice (vcpkg): allora lo scrive il produttore.
- **Errori espliciti**, ciascuno legato a un `reason_code`:

| Errore | Quando | `reason_code` |
|---|---|---|
| `UnsupportedScheme` | schema senza adattatore | `no_version_scheme` |
| `UnsupportedDialect` | richiesta in un dialetto non implementato (`~>` di Hex, `^>=` di Cabal) | `unsupported_dialect` |
| `InvalidVersion` | testo non valido per lo schema | `version_unresolved` |
| `IncomparableSchemes` | release di schemi diversi (vcpkg) | `incomparable_schemes` |
| `RoleRequired` | prova senza ruolo | errore di contratto del produttore, mai deduzione |
| `UnsupportedRangeForm` | `GIT`, `custom_ranges` non implementati | `uncomparable_record`, contato |

- **Matcher OSV**: scritto alla lettera dallo pseudocodice dello schema OSV 1.9.3 (`limit` globale, `"*"` infinito,
  `last_affected` inclusivo, eventi ordinati con lo schema dell'adattatore); resta in `daodan/security/matching.py` e
  usa solo la façade.
- **Regola d'oro**: un modulo nuovo in `version_schemes/` nasce solo se nessuna libreria mantenuta e con licenza adatta
  copre lo schema, con scritto accanto quale è stata valutata. Schemi con regole brevi e documentate (vcpkg, CRAN, PVP,
  Julia, Pub, digest OCI) si scrivono in poche righe; schemi complessi (Maven, dpkg, RPM, apk, NuGet) partono da univers
  o da un port, sempre sotto parità.
- **Test differenziali** (A.3): adattatore contro oracolo su Modal; matcher contro osv-scanner (B2); vettori reali dagli
  archivi OSV.
- **Ordine di lavoro per un ecosistema nuovo**, coerente con la scheda di copertura in otto punti della regola del
  proprietario:
  1. il produttore registra `role`, origine e schema, con le sue righe `VERSION_RULES` (le quattro condizioni) e
     `docs/upstream-gaps.md`, la voce su memoria e `container.shape`, e il test con il segno per ogni comando che può
     eseguire codice del progetto, che gira solo in Kiri (D11);
  2. `version_schemes/<schema>.py` più il test di parità e la riga in `docs/upstream-gaps.md`;
  3. `scheme`, `osv` e fonti accettate nel registro: `catalog.ECOSYSTEMS` si estende da solo;
  4. il passo 9 non cambia.
- **Eccezioni dichiarate** (A.1): `container.py:1564-1568` e `indexers/go.py:322`, con un commento accanto e una riga
  nell'elenco delle eccezioni; `indexers/java.py:106-107` da dichiarare o sostituire. Ogni altro confronto passa dalla
  façade.

Esempio Maven: il produttore Gradle/Maven registra le versioni risolte per configurazione (`locked` se c'è
`gradle.lockfile`, altrimenti `resolved` con `observed_at`); `maven.py` implementa l'ordinamento di `pom.html` con
parità contro `ComparableVersion`; `REGISTRY["maven"]` riceve `osv="Maven"`, `scheme="maven"` e le fonti accettate.
Un nuovo framework npm non tocca nulla.
