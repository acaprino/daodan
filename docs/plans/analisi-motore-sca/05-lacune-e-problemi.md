## 5. Lacune funzionali e architetturali

Una lacuna è una capacità che manca: un ecosistema senza produttore o senza feed, un campo che nessun passo
registra, una prova che non esiste. Un difetto di un comportamento che esiste già sta nel §6. Quando un difetto è
anche la causa di una lacuna, la riga rimanda al suo `PRB`. Ogni lacuna resta visibile nel rapporto con un
`reason_code` e ha un passo proprietario. La regola del proprietario (`AGENTS.md:27-49`) chiede che il supporto
mancante abbia la sua riga in `docs/plans/copertura-dipendenze.md`. L'ultima colonna dice quale riga aggiornare
(i numeri sono le righe del file al 2026-12-13) o se serve una riga nuova. «no» vuol dire che la lacuna è interna
al motore e non riguarda la copertura di una tecnologia.

### 5.0 Vocabolario dei `reason_code`

Oggi il codice usa questi nomi: `unsupported_ecosystem`, `unresolved_version`, `declarations_without_resolution`,
`stale_feed`, `missing_feed`, `uncomparable_advisories`, `unsupported_version`, `installed_evidence_unavailable`,
`no_resolved_packages` (`daodan/security/scan.py:71,112,127,162,193`), `malicious_dependency_refused` e
`dependency_check_unavailable` (`daodan/security/preflight.py:32,38`). Le tabelle seguenti propongono i codici del
modello v2 (stati del §9.6). L'ambito dice dove compare il codice: **C** componente, **F** stato del feed,
**R** rapporto (`coverage_gaps` o riepilogo delle evidenze), **K** lacuna del controllo preventivo in Kiri, **—**
nessun codice a runtime (lacuna di processo, di test o di documentazione).

| `reason_code` | Ambito | Significato | Origine |
|---|---|---|---|
| `no_feed` | C | ecosistema riconosciuto, nessun feed abilitato. Il dettaglio dice se una fonte esiste (`source_available`) | §9.6 (oggi `unsupported_ecosystem`) |
| `no_version_scheme` | C | feed presente, schema assente in `daodan/core/versions.py` | §9.6 (oggi `unsupported_version` con nome fuorviante, V-01) |
| `no_purl_type` | C | identità senza tipo PURL nell'indice dei 43 tipi | §9.6 |
| `declared_only` · `minimum_only` · `floating_tag` | C | solo richiesta, solo minimo (Go `require`, vcpkg `version>=`), tag mobile | §9.6 (oggi `declarations_without_resolution`, `unresolved_version`) |
| `git_source` · `path_source` · `private_registry` | C | origine fuori dall'elenco consentito (stato `unsupported_source`) | §9.6 |
| `unknown_origin` | C | prefisso d'origine sconosciuto (per esempio una `source` Cargo fuori dall'elenco consentito) o inventario v1 senza garanzia d'origine (§9.7) | §9.6, Appendice A.5 |
| `version_unresolved` · `multiple_candidates` · `unsupported_dialect` | C | testo non valido nello schema; più release candidate (per piattaforma o marker) senza un fatto sull'ambiente; richiesta in un dialetto non implementato, quindi senza candidati | §9.6, Appendice A.5 |
| `release_unknown` | C | pacchetto di sistema senza distribuzione e release | nuovo (r3 P1-2, r6 P1-D) |
| `binary_without_source` | C | pacchetto binario Debian o RPM senza pacchetto sorgente | nuovo (r3 P1-4) |
| `environment_unknown` | C | prova installata od osservata senza ambiente (progetto, immagine, Kiri) | nuovo (r6 P1-C, D5) |
| `observed_identity_unresolved` | C | coordinata del passo 7 senza versione e senza componente già identificato | c3 P1-07 |
| `reference_version_unreliable` | C | riferimento SCIP la cui versione non è una release del registro | nuovo (r4 E3, D6) |
| `manager_not_mapped` | R | manager Renovate senza ecosistema nel registro (se non si sceglie di emettere il pacchetto col nome del manager) | c3 P1-03 |
| `evidence_not_collected` | R | un produttore non è stato eseguito o è fallito (per livello: dichiarata, lock, risolta, installata, riferita, osservata) | c3 P2-08 |
| `module_projection_unavailable` | R | proiezione dei moduli non fresca, verdetto sui soli fatti del pre-map | c3 P1-02 |
| `feed_stale` · `feed_degraded` | F, C | feed oltre `STALE` (86.400 s); feed in errore ma non ancora scaduto | §9.6; C1-11 |
| `advisories_rejected` · `source_prefix_ignored` · `range_type_ignored` | F (`range_type_ignored` anche C) | record scartati e contati: non validi, prefisso non accettato, solo intervalli `GIT` | C1-02, r5 P1-1, r5 P3-2 |
| `unknown_source_skipped` | F | fonte del manifesto firmato sconosciuta al client, ignorata e elencata (proposta dell'ADR A2) | PRB-07 |
| `uncomparable_record` · `incomparable_schemes` | C | un record non si può valutare per la release (evento illeggibile, schemi diversi come vcpkg `version-date` contro `version`): stato `possible` | §9.6 |
| `catalog_missing` · `feed_missing` · `feed_stale` · `uncomparable_record` | K | cause di `dependency_check_unavailable` nel controllo preventivo | D1, c3 P1-06 |
| `out_of_scope` | C | componente che l'ambito esclude per scelta (kernel, AOSP) | nuovo |
| `stdlib` · `daodan_infrastructure` · `analysis_environment` · `external_service` | C | componente escluso dal verdetto del progetto: libreria standard, infrastruttura di Daodan, immagine di Kiri (`kiri:*`), servizio esterno (stato `excluded`) | §9.6, Appendice B |
| `no_producer` | R | gestore visto senza produttore, elencato in `unowned[]` (§9.3) | §9.3 |

### 5.1 Copertura degli ecosistemi

Le priorità seguono D4: abilitare un feed OSV costa poco, ma serve solo quando il passo proprietario registra
release risolte. Fino ad allora il feed darebbe soltanto righe `uncertain` o `unresolved_version`.

| ID | Lacuna | Effetto oggi | `reason_code` | Passo proprietario | Riga in `copertura-dipendenze.md` | P | Rif. |
|---|---|---|---|---|---|---|---|
| LAC-01 | **Maven e Gradle** (e sbt, Clojure, Ant/Ivy, che usano coordinate Maven): nessuna versione risolta, nessuno schema Maven, feed `Maven` (10.681.900 B compressi) non abilitato | solo dichiarazioni, `unsupported_ecosystem` | `no_feed`, poi `declared_only` | passo 4 (`premap/maven.py`, script init Gradle con `ResolutionResult`), passo 6 (`dependency:build-classpath` già eseguito) | aggiorna 37 e 38 | P1 | PRB-12, PRB-20, PRB-16 |
| LAC-02 | **Go**: build list assente, `GO-` scartati, `custom_ranges` e `review_status` non letti, toolchain e modulo confusi | solo `require` come richieste | `no_feed`, poi `minimum_only` | passo 4 (`go list -m -json all`), passo 6 (`go mod download`) | aggiorna 40 | P1 | PRB-03, PRB-20, PRB-29, PRB-44 |
| LAC-03 | **NuGet**: nessun grafo risolto dopo il ripristino, nessuno schema NuGet a quattro segmenti, nomi senza casefold | versioni scritte (minimi NuGet) | `no_feed`, poi `minimum_only` | Kiri/passo 6 (`dotnet package list --include-transitive --format json --no-restore`, solo da .NET 10) | aggiorna 41 | P1 | PRB-12, PRB-20, PRB-34 |
| LAC-04 | **RubyGems** (Bundler) e **Packagist** (Composer, sotto-ecosistema Drupal `Packagist:https://packages.drupal.org/8`, 925 record) | solo dichiarazioni da Renovate. `lockedVersion` scartato | `no_feed`, `declared_only` | passo 3 (Renovate) poi passo 4 (`Gemfile.lock`, `composer show --locked --format=json`) | aggiorna 63 e 64 | P1 per il produttore del lock, come l'ordine del piano (`copertura-dipendenze.md:104`); la roadmap li mette nella fase 4 (§15.1, LAC-94) | PRB-18, PRB-12 |
| LAC-05 | **Hex** (`mix.lock`, `rebar.lock`, Gleam), **Pub**, **SwiftURL**, **Julia**, **Hackage/GHC** (`plan.json`, `stack.yaml.lock`), **CRAN** (`renv.lock`), **opam**: feed OSV piccoli e con licenze CC0, CC-BY o Apache-2.0, nessun produttore di release | dichiarazioni parziali o nessuna. `haskell-cabal`, `julia`, `rebar`, `gleam` scartati da Renovate | `no_feed` (fonte disponibile), poi `declared_only` | passi 3-4 o Kiri, con lo strumento ufficiale del gestore. Ogni abilitazione del feed è una task legata a quella del produttore | aggiorna 65, 66, 68, 70, 71, 72, 73. Nuova riga per Rebar3/OTP (oggi solo «valutare», riga 68) | P2 (D4) | PRB-51, PRB-52, PRB-56 |
| LAC-06 | **JSR** (Deno): nessun ecosistema OSV per JSR, nessun tipo PURL `jsr` nell'indice dei 43 tipi, nessuna voce nel registro | gli import JSR diventano npm (difetto PRB-15) | `no_feed` (nessuna fonte OSV), `no_purl_type` | passo 3 (Renovate `deno`, datasource `jsr`) | aggiorna 69 | P2 per la copertura, P1 per l'identità (D4) | PRB-15 |
| LAC-07 | **pnpm, Yarn, Bun**: i lock non diventano evidenza `locked`. Yarn Plug'n'Play senza `node_modules` | solo richieste, salvo l'installato letto da Arborist (layout pnpm: non accertato) | `declared_only` | passo 4 (`pnpm list --lockfile-only --json`, parser Yarn, `bun.lock` da Bun 1.2) | aggiorna 34 | P2 | PRB-50, PRB-18 |
| LAC-08 | **Pipenv** (`Pipfile.lock`), **PDM** (`pdm.lock`), **Hatch**: nessun produttore di release. **conda**: nessun ecosistema OSV | solo dichiarazioni | `declared_only`; conda `no_feed` | passo 4 | aggiorna 51 (oggi solo testo) | P2 Pipenv e PDM; P3 Hatch (nessun lock proprio, non accertato) e conda | c3 §4, critic §2 |
| LAC-09 | **Nativi**: Conan e vcpkg (archivi OSV a 404), Bazel (`MODULE.bazel.lock` non dice la versione scelta), CMake (`find_package-v1` del configure log da CMake 4.1), Meson (`--dependencies`, wrap), Make e Autotools, MSBuild C++, copie da sorgente (sottomoduli, `FetchContent`, `ExternalProject`) | grafi senza identità completa o nessuna prova | `no_feed`, `no_purl_type` per le copie | passo 4 e Kiri | aggiorna 42, 43, 74, 90 | P2 | PRB-53, PRB-54, PRB-55 |
| LAC-10 | **Sistemi operativi**: Debian, Ubuntu, Alpine, famiglia RPM (Red Hat con RHSA, RHBA 374 e RHEA 100; SUSE, openSUSE, AlmaLinux, Rocky; Fedora assente dallo schema e dal bucket OSV, verificato il 2026-12-13), distribuzioni OSV minori (Alpaquita, BellSoft, CleanStart, Echo, MinimOS, openEuler, TuxCare, Root, Docker Hardened Images), Arch (dati senza licenza), Homebrew (18.023 record CC0, in gran parte `matched`), Nix (nessuna fonte, vulnix euristico), WinGet, Chocolatey, Scoop (nessun tipo PURL, nessuna fonte) | `unsupported_ecosystem` per ogni pacchetto di sistema | `no_feed`, `release_unknown`, `binary_without_source`, `environment_unknown` | Kiri e osservatore d'immagine (`dpkg-query`, `rpm -qa`, `apk`), con ambiente dichiarato | aggiorna 82-88. Nuova riga per Arch e per le distribuzioni OSV minori | P1 Debian e Ubuntu; P2 Alpine e RPM (§11.11); P3 il resto | PRB-22, PRB-21, PRB-04, PRB-12 |
| LAC-11 | **Immagini e infrastruttura**: digest OCI non registrato, immagini rese da Helm, Kustomize, Skaffold e manifesti Kubernetes, moduli e plugin Terraform (il lock copre solo i provider), Buf, GitLab CI, pre-commit | tag testuale (`postgres:16`) o nulla | `floating_tag`, `no_feed` | passo 4 (profili), Kiri/`docker_build` (digest) | aggiorna 76, 91, 92 (aggiungere i manifesti Kubernetes). Nuova riga per pre-commit e GitLab CI | P2 | PRB-58, PRB-59, PRB-17 |
| LAC-12 | **GitHub Actions**: OSV ha l'ecosistema, ma 74 voci `affected` di 65 record non hanno PURL e `pkg:githubactions` non esiste. Il lockfile ufficiale `.github/workflows/actions.lock` (`gh actions-lock`) non è letto. SHA senza mappa verso un tag | riferimento `uses` come scritto | `no_feed`, `floating_tag` per gli SHA | passo 3 (Renovate `currentDigest`, presenza nell'estrazione locale: non accertato), lettore del lock ufficiale | aggiorna 75 | P2 | PRB-61 |
| LAC-13 | **Toolchain e runtime**: cicli endoflife solo per `node` e `python` a tre parti; versione installata da Kiri (`DAODAN-VERSION`) non registrata nei fatti (non accertato); SDK Android e NDK, SDK Flutter/Dart, runtime OTP (`pkg:otp`), toolchain Go | una lacuna `unsupported_ecosystem` per ogni toolchain dichiarata | `no_feed`, `declared_only` | Kiri (mise), passo 4 | aggiorna 89 | P2 | PRB-43 |
| LAC-14 | **Importazione di SBOM** (CycloneDX, SPDX) come fatto di un produttore | nessuna | `evidence_not_collected` | passo 3-4 (lettore del file SBOM del progetto), mai il passo 9 | aggiorna 93 | P3 | r6 §4.3 |
| LAC-15 | **Ecosistemi senza fonte OSV**: CocoaPods (assente da OSV e da GHSA), Carthage, LuaRocks (tipo PURL `luarocks` presente), CPAN (fonte CPANSA-DB, Artistic-2.0, non in formato OSV; 134 record Homebrew con strategia `cpansa`), Nim, Crystal, Elm, Zig, Unity | spariscono con Renovate (PRB-17) o non sono letti | `no_feed` (`source_available` vero solo per CPAN) | passo 3 | aggiorna 67. Righe nuove quando PRB-17 li rende visibili | P3; CPAN P3 con fonte da valutare | r5 §3, r5-verify #2, #25, #32 |
| LAC-16 | **Fuori ambito dichiarato**: kernel Linux (CNA che emette un CVE per ogni correzione, dati sotto CVE-ToU), AOSP, rilevamento di typosquatting per somiglianza, estensioni VS Code e Chrome, modelli `huggingface`/`mlflow`, Yocto (tipo PURL `yocto` presente) | nessuna menzione | `out_of_scope` | — (decisione da scrivere in un ADR) | nuova riga «Fuori ambito» | P3 | critic §2, §6 |

### 5.2 Evidenza e produttori

| ID | Lacuna | Effetto oggi | `reason_code` | Passo proprietario | Riga | P | Rif. |
|---|---|---|---|---|---|---|---|
| LAC-20 | Le selezioni dei ripristini del passo 6 non diventano evidenza, tranne Python (`indexers/python.py:601`) | Go, JVM, .NET, Rust ripristinano senza registrare le release | `evidence_not_collected` (installata) | passo 6 (campo generico `resolved_packages`) | aggiorna 37, 40, 41, 36 | P1 | PRB-20 |
| LAC-21 | Nessun adattatore tra simbolo SCIP e coordinata del registro | versione d'assembly NuGet `2.0.0.0`, stdlib Go, `maven/g/a`, rumore `@HEAD`, `@None`, `std@https…` (campioni del fixture non riaperti dal verificatore: non accertato) | `reference_version_unreliable` | passo 6 (proprietario dei simboli) | no | P1 | PRB-16 |
| LAC-22 | L'origine (registro, repository, `vcs_url`) non è un campo dei fatti per Cargo, PyPI (uv, Poetry), Conan (`user`, `channel`, `rrev`, remote), vcpkg (baseline, registro, overlay), SwiftPM (URL), Julia (UUID), Composer (URL del repository) | omonimi confrontati con il registro pubblico | `git_source`, `path_source`, `private_registry` | ogni produttore | aggiorna 36 (Cargo, già citata), 35, 42, 66, 71, 64 | P1 Cargo e PyPI (D3); P2 gli altri | PRB-13, PRB-53, PRB-54, PRB-56, PRB-52 |
| LAC-23 | Ambiente e ambito (`environment`: progetto, `project-image:<digest>`, `kiri:<digest>`, `sbom:<file>`; `scope`: dev, test, stdlib, `daodan-infrastructure`, `external-service`) non esistono nell'evidenza | pacchetti dell'immagine di Kiri attribuibili al progetto appena entrano inventari di sistema | `environment_unknown`; `excluded` con `daodan_infrastructure` | Kiri, passo 6, passo 7 | no | P1 | PRB-14 |
| LAC-24 | Ruolo e base della versione (`minimum`, `pinned`, `resolved_lock`, `resolved_fresh`, `installed`, `available`, riconciliati con `kind` e `role` nel §9.2) e produttore (`tool@version`, `observed_at`) non sono campi | il ruolo è dedotto dal `kind` (`inventory.py:199`) | `minimum_only`, `declared_only` | ogni produttore | no | P2 | PRB-44, PRB-48 |
| LAC-25 | Il modello dei programmi esterni con le sei distinzioni di r6 §5.2 (`required`, `installed`, `used`, `distributed`, `daodan-infrastructure`, `external-service`) e la nozione di «menzione» non esistono nei fatti | FFmpeg, ImageMagick, OpenSSL, PostgreSQL restano richieste o nomi | `declared_only`, `no_purl_type` | Kiri, passo 6, passo 7 | aggiorna 89 e 90 | P2 | r6 §5 |
| LAC-26 | L'osservatore dinamico non porta versioni (Go, JVM, .NET, callgrind per Cargo) | «usato» non si lega a una release | `observed_identity_unresolved` | passo 7 | no | P2 | PRB-47 |
| LAC-27 | Nessun inventario neutro persistito (sezione `inventory` `daodan/dependencies/v1` del rapporto, scelta B del §8.5) per ricontrollare con una nuova edizione senza riaprire il progetto | il ricontrollo dipende da `technologies.json` fresco | `module_projection_unavailable` | passo 4, poi passi 6 e 7 | no | P2 | PRB-38 |
| LAC-28 | Il controllo preventivo esiste solo per il manager npm e solo per MAL. Mancano pnpm, Yarn, Bun (dopo LAC-07), PyPI (dopo PRB-19) e crates (dopo PRB-13) | codice malevolo noto può eseguire nel container prima del verdetto | `malicious_dependency_refused`; `dependency_check_unavailable` con causa (K) | Kiri, ogni preparazione | no | P1 | PRB-24, PRB-63 |
| LAC-29 | I produttori nuovi (Maven, Gradle, `dotnet package list`, `go list`, Bundler, Composer, `dpkg-query`, `rpm -qa`) non hanno righe `VERSION_RULES`, voce sulla memoria (`container.shape`) né test della regola invalicabile | nessuno oggi; rischio a ogni produttore | — | ogni esperto, launcher o analizzatore | no | P1 per la regola | PRB-27 |
| LAC-30 | `lockedVersion` di Renovate non è valutato come prova `locked` | il riuso più economico prima di lettori nuovi resta inutilizzato | `declared_only` | passo 3 | aggiorna 63, 64, 65, 66, 68 | P1 dopo la misura | PRB-18 |
| LAC-31 | Raggiungibilità dei simboli Go (`ecosystem_specific.imports`) contro i riferimenti SCIP del passo 6 | nessuna riduzione dei falsi positivi Go | — (solo priorità di presentazione, D6) | passo 6 (fatti già raccolti) | no | P3 | critic §5.2 |

### 5.3 Versioni

| ID | Lacuna | Effetto oggi | `reason_code` | Proprietario | Riga | P | Rif. |
|---|---|---|---|---|---|---|---|
| LAC-40 | Schemi mancanti in `daodan/core/versions.py` (oggi tre famiglie: PEP 440, SemVer/node-semver, SemVer con il dialetto Cargo). Mancano Maven (`ComparableVersion`), NuGet (quattro segmenti, `NuGet.Versioning`), Go (pseudo-versioni, `+incompatible`; comportamento di `semver` 3.0.4: non accertato), RubyGems, Composer, deb, rpm, apk (chiave Alpine `"0"`: significato ufficiale non accertato), alpm, Homebrew, Pub e Julia (ordinano il build, che `semver` 3.0.4 ignora), Hackage/PVP, CRAN, opam (`~` prima della fine), vcpkg (quattro schemi non confrontabili tra loro), Conan, tag Docker e digest | `unsupported_version` | `no_version_scheme` | `versions.py` con un adattatore per schema sopra il comparatore ufficiale o un suo port, più test differenziale su Modal | ogni riga dell'ecosistema | P1 per Maven, NuGet, Go, deb, rpm, apk; P2 per gli altri | PRB-12 |
| LAC-41 | Il registro non dichiara lo schema di versione (`scheme`) e nulla impedisce di abilitare un feed senza adattatore | lacuna dal nome sbagliato | `no_version_scheme` | `daodan/core/ecosystems.py` | no | P1 | PRB-10 |
| LAC-42 | Tabella dei casi di versione (esatta, intervallo, wildcard, prerelease, build, alias, snapshot, git, path, epoca, backport, piattaforma, più installate) scritta solo per npm, PyPI, crates e toolchain (c2 §4). Manca per Maven `SNAPSHOT`, pseudo-versioni Go, NuGet a quattro segmenti, deb, rpm, apk | — | — | analisi (c2 §4, d1 §9.4) | no | P2 | critic §1 |
| LAC-43 | Uguaglianza di precedenza contro uguaglianza testuale per le liste `versions` di OSV non dichiarata per schema (`1.0` contro `1.0.0` in Maven) | confronto per stringa esatta, corretto oggi | — | `versions.py` | no | P2 | d1 §7.2 V-5 |
| LAC-44 | Nessun fatto `available` (release pubblicata, ritirata o raggiungibile) fuori dai dist-tag npm | `fixed` letto come «aggiornamento disponibile» | — | produttori in Kiri | no | P3 | PRB-93 |

### 5.4 Fonti

| ID | Lacuna | Effetto oggi | `reason_code` | Proprietario | Riga | P | Rif. |
|---|---|---|---|---|---|---|---|
| LAC-50 | Fonti accettate per ecosistema nel registro, ciascuna con licenza in `SOURCES` e voce in `NOTICE.txt`: `GO` (CC-BY-4.0), `EEF` (CC-BY 4.0 per il contenuto scritto da EEF; container CNA di terzi sotto i termini CVE; `https://cna.erlef.org/osv/all.json` raggiungibile), `HSEC` (CC0), `JLSEC` (CC-BY 4.0), `RSEC` (Apache-2.0; dichiara Bioconductor ma non pubblica dati in OSV), `OSEC` (CC0, `LICENSE.txt`), `DRUPAL` (MIT), `OSV-` di OSS-Fuzz (CC-BY 4.0) | 14 record scartati oggi, interi ecosistemi domani | `source_prefix_ignored` (F) | registro, `sources.py` | no | P1 | PRB-03 |
| LAC-51 | Fonti delle distribuzioni con la loro classe di ridistribuzione: Debian (DSA CC-BY 4.0; `DEBIAN-CVE` e `DLA`: licenza non accertata), Ubuntu e Alpine (CC-BY-SA 4.0), Red Hat (CC-BY 4.0, CSAF firmati `.asc`), SUSE (CC-BY 4.0, firmati), AlmaLinux (MIT), Rocky (BSD-3 plausibile: `local_only` prudente), Bitnami (Apache-2.0), MSRC (TLP WHITE «Public», nessuna licenza, firma per documento non accertata), Siemens (uso e ridistribuzione con scopo limitato, link all'originale, revocabile) | nessuna | — | registro, `distribution.py` | aggiorna 82-85 | P1 per Debian e Ubuntu, P2 per Alpine | PRB-06, PRB-22 |
| LAC-52 | Fonti escluse, con il motivo scritto: Wolfi e Chainguard (CC-BY-NC-ND 4.0 più la licenza per scanner commerciali), GitLab gemnasium-db (termini che vietano copia e uso da strumenti di terzi), advisories-community (ritardo di 30 giorni), RubySec diretto (parte OSVDB non commerciale), OSS Index (termini del sito Sonatype; applicabilità a Guide non accertata), Snyk | — | — | ADR delle fonti | no | P2 | r1 §5.16-5.18, r2 §2.12 |
| LAC-53 | Fine supporto delle distribuzioni: endoflife.date dà solo CPE per Debian e i cicli si indicizzano solo per PURL | EOL di Debian, Ubuntu, Alpine, RHEL mai segnalato | — | registro, `sources.py` | aggiorna 82-85 | P2 | PRB-33 |
| LAC-54 | CLE (Common Lifecycle Enumeration, `endOfLife`, `endOfSupport`) non valutato come alternativa o complemento di endoflife.date. La pagina `https://ecma-tc54.github.io/ECMA-428/multipage/vers.html` è il testo di lavoro CLE di TC54, con VERS incorporato come allegato normativo; ECMA-428 è pubblicato come «Common Lifecycle Enumeration (CLE) specification», 1ª edizione dicembre 2025 (verificato il 2026-12-13, §4.2.2). Stato normativo di VERS e presenza dell'allegato nell'edizione pubblicata: non accertati | — | — | analisi delle fonti | no | P3 | critic §3 |
| LAC-55 | Firme OpenPGP a monte non verificate dove esistono (Red Hat, SUSE, Siemens); per OSV restano TLS, ETag e CRC | la firma Ed25519 di Daodan garantisce la replica, non l'origine | — | `sources.py`, `transport.py` | no | P2 | PRB-30 |
| LAC-56 | Arricchimento incompleto: KEV senza `knownRansomwareCampaignUse` e `dueDate`, EPSS senza `model_version` (v5 dal 2026-06-15) | priorità meno informata | — | `sources.py` | no | P3 | PRB-79, PRB-80 |
| LAC-57 | Termini EPSS per un mirror a pagamento non accertati; serve un permesso FIRST prima dell'offerta commerciale | rischio legale del servizio | — | decisione | no | P2 | PRB-32 |
| LAC-58 | NVD come fonte di corrispondenza esclusa per scelta (perimetro ristretto dal 2026-04-15, record `Deferred`): manca la decisione scritta | — | — | ADR delle fonti | no | P2 | PRB-31 |

### 5.5 Catalogo e distribuzione

| ID | Lacuna | Effetto oggi | `reason_code` | Proprietario | Riga | P | Rif. |
|---|---|---|---|---|---|---|---|
| LAC-60 | Aggiornamento incrementale da `<ecosistema>/modified_id.csv` | ogni nuovo ETag riscarica e riscrive tutto (npm 224 MB, 234.366 voci) | — | `catalog.py`, `distribution.py` | no | P2 | PRB-35 |
| LAC-61 | Limiti di trasferimento e di decompressione per feed nel registro, con scadenza sull'inattività | Ubuntu non abilitabile | `feed_missing` | registro, `transport.py` | aggiorna 82 | P1 | PRB-08 |
| LAC-62 | Monitoraggio di un feed fermo senza errore (massimo `modified` per feed, età di `modified_id.csv`) | un feed bloccato a monte resta `ready` | `feed_stale` (F) | `catalog.py`, servizio | no | P2 | d1 §7.6 |
| LAC-63 | Ricontrollo di un inventario salvato con un'edizione nuova (`--recheck`, `origin: recheck`, diff per `finding_id`) | il verdetto invecchia fino alla prossima analisi | — | `scan.py`, CLI | no | P2 | PRB-38, PRB-66 |
| LAC-64 | Decisioni del servizio autonomo senza ADR (D8): distribuisce il catalogo firmato e per default non riceve inventari dei clienti (riservatezza); modalità centrale fuori dal loopback (TLS, scope `read:edition` e `admin:grants`). Un'API facoltativa di scansione di SBOM esterni (per esempio in CI) è una **decisione aperta**: chiede un ADR proprio e l'approvazione della persona | — | — | ADR | no | P2 | critic §6 |
| LAC-65 | Dati operativi non accertati: dimensione del catalogo v2 e traffico incrementale, protocollo di rotazione della chiave, contenuto di `/metrics` per feed, soglia di scarto dei record | — | — | benchmark B4, ADR | no | P2 | critic §8 |

### 5.6 Superfici

| ID | Lacuna | Effetto oggi | `reason_code` | Proprietario | Riga | P | Rif. |
|---|---|---|---|---|---|---|---|
| LAC-70 | Lettura del verdetto salvato (`origin: saved`) accanto al ricontrollo | GUI, HTTP e MCP mostrano solo un ricontrollo | — | `mcp_service.py`, App | no | P1 | PRB-26 |
| LAC-71 | Copertura per ecosistema e per ambiente nel riepilogo | solo conteggi globali | — | `coverage.py` | no | P2 | PRB-65 |
| LAC-72 | Identificatori stabili di componente e di finding, diff tra salvato, ricontrollo e corsa precedente | nessuno | — | `scan.py` | no | P2 | PRB-66 |
| LAC-73 | Esportazioni CycloneDX 1.7 con VEX (`analysis.state = in_triage` per default; `not_affected` solo da una decisione registrata dalla persona, mai dedotta: D2), SARIF 2.1.0, CSV | solo JSON v1 | — | `daodan/security/export.py` (nuovo) | no | P2 | PRB-73 |
| LAC-74 | Filtri, paginazione e sezioni in MCP; `--fail-on`, `--interval`, delta nel watch | rapporto intero in ogni risposta | — | `mcp_server.py`, `cli.py` | no | P2 | PRB-68, PRB-69, PRB-70 |
| LAC-75 | Sezione «Fonti e licenze» nella GUI e nelle esportazioni | attribuzione solo nel JSON | — | App, export | no | P2 | PRB-76 |
| LAC-76 | Avvisi informativi (`notices`) e possibile malware come categorie di prima classe | mescolati con vulnerabilità o appiattiti su «parziale» | — | `scan.py`, App, CLI | no | P1 | PRB-01, PRB-09 |

### 5.7 Test e benchmark

La regola di Verify (`AGENTS.md`, «Verify su develop: test minimi») ammette solo test veloci ed economici su
Linux. I differenziali con gli strumenti veri girano su Modal, avviati a mano.

| ID | Lacuna | Effetto oggi | Proprietario | P | Rif. |
|---|---|---|---|---|---|
| LAC-80 | Comportamenti del nucleo senza test: `_intervals` con eventi non ordinati e `fixed` ridondante, record senza `affected`, archivio oltre 4 GiB, identificativo diverso dal nome del file, `informational`, 200 con ETag identico, `groups` con più CVE, stato con una fonte estranea stale, quote orarie, `Retry-After` in formato data | difetti C1-* senza rete | `tests/test_security*.py` (Verify) | P2 | PRB-77 |
| LAC-81 | Differenziali di versione assenti per Cargo e PEP 440; quello npm (394 richieste × 384 release) è `security_integration`, escluso da Verify (`.github/verify.json:18`), e non si esegue a ogni aggiornamento di `node-semver` | divergenze non osservabili | `tests/test_versions.py`, Modal | P2 | PRB-45, PRB-46 |
| LAC-82 | Benchmark mancanti: B1 parità degli adattatori, B2 parità del matcher, B3 progetti reali, B4 prestazioni del catalogo. B2 deve girare in fase 2 sull'export `components` di `security.json` v1, senza attendere l'export neutro, con osv-scanner lanciato senza la risoluzione transitiva di deps.dev, che interroga per default (D10) | nessuna misura di FP e FN | `benchmarks/dependency-check/`, Modal | P1 per B2 e B3; P2 per B1 e B4 | §12.13 |
| LAC-83 | Test della GUI per lo stato `needs_refresh` (nessun caso in `viewer/test`) e per `receipt` con il gate | il crollo di PRB-25 non è coperto | `viewer/test` | P1 | PRB-25 |
| LAC-84 | Test di pipeline per ogni ramo di guasto (passi 4, 6, 7, 8) con il passo 9 selezionato | il comportamento del runner non è fissato | `tests/` | P2 | PRB-64 |
| LAC-85 | Test della regola invalicabile, con un segno lasciato da un file del progetto, per ogni comando nuovo che può eseguire codice: script init Gradle, `mvn`, `composer show`, `dart pub deps`, `swift package show-dependencies` (esegue `Package.swift`), `mix`, `cargo metadata` (che non esegua `build.rs`: non accertato) | — | Kiri, Modal | P1 per la regola | PRB-27 |

### 5.8 Documentazione

Le modifiche ai Markdown si rivedono leggendo, senza controlli automatici (`CLAUDE.md`).

| ID | Lacuna | Dove | P | Rif. |
|---|---|---|---|---|
| LAC-90 | Il piano citato dall'ADR «evolve» non esiste | `docs/adr/2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md:47,51` → `docs/plans/analisi-motore-sca.md`. Chiusa da questo documento, salvato in quel percorso | P3 | PRB-102 |
| LAC-91 | Le schede degli strumenti non hanno la sezione «Copertura di sicurezza» con gli otto punti | `docs/reference/build-tools/conan.md`, `vcpkg.md`, `bazel.md`, `meson.md`, `zig.md` e le altre schede | P2 | PRB-78 |
| LAC-92 | `docs/upstream-gaps.md` non ha righe per il port `node-semver` (proposta, non obbligo: c2-verify V-10), per le discrepanze di purl-spec (`golang`, `nuget`, `distro` di `deb`/`rpm`), per `packageurl-python` e per l'enum OSV contro il bucket | `docs/upstream-gaps.md` | P3 | PRB-46, PRB-104 |
| LAC-93 | Righe mancanti in `copertura-dipendenze.md`: Rebar3/OTP, Arch, distribuzioni OSV minori, pre-commit, GitLab CI, CPAN e LuaRocks (quando visibili), «Fuori ambito» (kernel, AOSP). Hatch, Pipenv, PDM, conda stanno solo nel testo (riga 51) | `docs/plans/copertura-dipendenze.md` | P2 | §5.1 |
| LAC-94 | L'ordine di lavoro del piano (`copertura-dipendenze.md:104-108`: lock di RubyGems e Composer in parallelo a Maven, NuGet e Go; Bundler e Composer al punto 3) non era riconciliato con la roadmap di d2 (Composer in fase 6). La roadmap del §15 si allinea (RubyGems e Composer nella fase 4, §15.1); restano da scrivere nel piano le differenze motivate nel §11.15 (prerequisiti trasversali, Ubuntu dell'immagine del progetto, Conan e vcpkg limitati all'identità) | `docs/plans/copertura-dipendenze.md`, `docs/roadmap.md` | P2 | critic §4.5 |
| LAC-95 | Gli ADR mancanti: fonti incluse ed escluse con classi di ridistribuzione, servizio autonomo (LAC-64), modello dei programmi esterni e precedenza dell'identità di distribuzione, esclusione di kernel e AOSP. L'ADR «evolve» è già `Accepted`: una modifica segue `docs/adr/README.md`. La sezione «Evoluzione coordinata del controllo delle dipendenze» di `AGENTS.md` è il testo del proprietario e resta com'è (D12) | `docs/adr/` | P2 | critic §4.5, §6 |
| LAC-96 | Testi di attribuzione da aggiungere quando le fonti entrano: NVD (il testo dice «are asked to display»), CC-BY-SA, CVE-ToU; la NOTICE deve dire che i record OSV arrivano già arricchiti e modificati da OSV.dev | `daodan/security/NOTICE.txt` | P3 | PRB-81 |

## 6. Problemi di stabilità, correttezza e manutenibilità

### 6.1 Criteri del registro

- **Fonti.** Il registro unisce i problemi di c1 (C1-*), c2 (V-*), c3 (P*), c4 (P*), r1-r6 (P*, E*), d1 (A-* e le
  righe con priorità di d1 §7), più le voci di critic §5 e §6. Dove una verifica corregge un rapporto vale la
  verifica. Le affermazioni smentite non compaiono come problemi: per esempio «MCP espone `security.json`»
  (c3-verify P2-07), «pylock.toml non elenca gli archi» (c3-verify punto 5), la causa «formato SCIP» di V-08
  (c2-verify), l'OpenSSH di Ubuntu 22.04 come falso negativo (r6-verify 3), il `.asc` di Red Hat a 404 (r2-verify A1).
- **Priorità.** P0 = verdetto sbagliato presentato come verificato, o falla di sicurezza o di integrità. P1 =
  lacuna rilevante di correttezza, copertura o resilienza, violazione di una regola vincolante, prerequisito
  bloccante di un'estensione P1. P2 = manutenibilità, prestazioni, UX, difetto latente di un'estensione P2. P3 =
  rifinitura. Quando due fonti danno priorità diverse vale la verifica. Se la verifica manca vale la più alta, con il
  motivo. Un difetto **latente** (nessun effetto con i tre ecosistemi abilitati oggi) porta la clausola «diventa Px
  nella modifica che abilita Y». Quella modifica deve includere la correzione.
- **Nessun problema è P0 oggi.** Diventano P0 PRB-03, PRB-04 e PRB-10 se qualcuno abilita un feed senza
  correggerli: il risultato sarebbe un «controllato, nessun avviso» falso.
- **Ordine.** Da P1 a P3. A parità di priorità l'ordine è per area: fonti e ingestione; catalogo e distribuzione;
  matcher e verdetto; motore delle versioni; identità ed evidenza dei produttori; confine del passo 9 e controllo
  preventivo; pipeline; superfici e contratto; processo, documentazione e test.
- **Conteggio.** 104 voci: 27 P1, 51 P2, 26 P3. Le voci P3 stanno in una tabella (§6.4).

### 6.2 Corrispondenza tra gli identificativi d'origine e il registro

| Rapporto | Identificativo d'origine → PRB |
|---|---|
| c1 | C1-01→01 · C1-02→02 · C1-03→07 · C1-04→23 · C1-05→62 · C1-06→08 · C1-07→35 · C1-08→28 · C1-09→39 · C1-10→40 · C1-11→90 · C1-12→10 (abilitazione), 03 (prefissi), 34 (prefissi PURL dei cicli) · C1-13→41 · C1-14→36 · C1-15→84 · C1-16→37 · C1-17→83 · C1-18→85 · C1-19→42 · C1-20→62 · C1-21→94 · C1-22→92 · C1-23→86 · C1-24→103 · C1-25→87 · C1-26→77 |
| c2 | V-01→10 · V-02→19 · V-03→13 · V-04→53 · V-05→20 (build list, `replace`), 44 (`require` come minimo) · V-06→11 · V-07→11 · V-08→11 (comparatore n. 12), 21 (identità) · V-09→45 · V-10→46 · V-11→88 · V-12→89 · V-13→95 · V-14→44 · V-15→47 · V-16→96 · V-17→43 · V-18→93 |
| c3 | P1-01→64 · P1-02→38 · P1-03→17 · P1-04→19 · P1-05→24 · P1-06→63 · P1-07→47 · P1-08→20 · P2-01→23 · P2-02→62 · P2-03→48 · P2-04→40 · P2-05→91 · P2-06→99 · P2-07→74 · P2-08→49 · P3-01→62 · P3-02→102 · `lockedVersion` (§4, §5)→18 |
| c4 | P1-1→25 · P1-2→26 · P1-3→65 · P1-4→66 · P1-5→09 · P2-1→67 · P2-2→68 (e 40 per `scan.py:168`) · P2-3→69 · P2-4→70 · P2-5→71 · P2-6→72 · P2-7→73 · P2-8→74 · P2-9→75 · P3-1→100 · P3-2→76 · P3-3→67 · P3-4→101 · P3-5→102, 103 |
| r1 | P1-1→01 · P1-2→03 · P2-1→28 · P2-2→76 · P2-3→29 · P2-4→32 · P3-1→81 · P3-2→81 · P3-3→03 · P3-4→30 |
| r2 | P1-1→22 · P1-2→03 (prefissi), 04 (uguaglianza dell'ecosistema) · P1-3→08 · P1-4→06 · P2-1→33 · P2-2→12 · P2-3→31 · P2-4→30 · P3-1→79 · P3-2→80 · P3-3→81 |
| r3 | P1-1→03 · P1-2→04 · P1-3→05 · P1-4→21 · P2-1→34 · P2-2→28 · P2-3→43 · P3-1→59 · P3-2→102 · tabella delle discrepanze a monte→104 |
| r4 | E1→13 · E2→15 · E3→16 · E4→20 · E5→03 · E6→20 · E7→20 · E8→19 · E9→19 · E10→50 · E11→44 · E12→34 · E13→16 · E14→98 · E15→102 · E16→13 |
| r5 | P1-1→03 · P1-2→12 · P1-3→17 · P1-4→51 · P1-5→05 · P1-6→52 · P2-1→28 · P2-2→54 · P2-3→53 · P2-4→55 · P2-5→55 · P2-6→57 · P2-7→56 · P2-8→78 · P3-1→102 · P3-2→82 |
| r6 | P1-A→17 · P1-B→21 · P1-C→14 · P1-D→03 (prefissi), 04 (release) · P1-E→12 · P2-A→58 · P2-B→59 · P2-C→57 · P2-D→60 · P2-E→61 · P3-A→102 · P3-B→97 |
| d1 | A-1→13 · A-2→03 · A-3→23 · A-4→63 · A-5→62, 41, 42 · A-6→10 · A-7→02 · A-8→37 · A-9→08 · A-10→38 · A-11→40 · I-1, I-2→13 · I-3→20 · I-4→52 · I-5→04 · I-7→21 · I-9→59 · §7.2 V-1→10, V-2→88, V-3→39, V-4→12, V-6→44, V-7→19, V-8→93 |
| critic | §4.3 (identità e ruoli)→14, 16, 44 · §5.1 comparatori→11, adattatore SCIP→16, `lockedVersion`→18 · §5.2 Go `custom_ranges`→29, feed SwiftURL/Hackage/CRAN/opam→51, c4 P2-6→72 · §6 regole di AGENTS→27, modello minimo→38 |

### 6.3 Problemi P1 e P2

#### PRB-01 · Gli avvisi informativi RustSec diventano vulnerabilità — P1 · fonti e ingestione
- **File:** `daodan/security/sources.py:47-56`, `daodan/security/scan.py:24-42`, `daodan/security/matching.py:99-101`, `daodan/security/cli.py:72`.
- **Osservato:** `_advisories` non legge `affected[].database_specific.informational`. Esempio: `RUSTSEC-2020-0016`
  («`net2` crate has been deprecated»), `informational: "unmaintained"`, intervallo `introduced: "0.0.0-0"`.
  Nell'archivio crates.io del 2026-12-13, ritirati esclusi: 272 `unmaintained`, 244 `unsound`, 7 `notice`.
- **Impatto:** un crate non mantenuto produce un finding identico a una vulnerabilità. Conta in `coverage.affected`,
  accende l'allerta nell'App e porta `security scan` a uscire con 1. Il tipo è sbagliato (falso positivo di
  categoria). Il verdetto non nasconde nulla.
- **Causa:** il payload normalizzato non porta la categoria dell'avviso.
- **Soluzione:** campo `kind` (`vulnerability`, `malware`, `unmaintained`, `unsound`, `notice`) letto dal record.
  `match_package` mette gli informativi in `notices`, fuori da `findings`, dal codice d'uscita e da
  `coverage.affected`. Test con un record `informational`.
- **Priorità:** P1. Il verdetto è fuorviante ma conservativo e collegato alla fonte: non è una falla.
- **Fonti:** C1-01 (confermato P1; i 293/245 del rapporto includevano 21 `unmaintained` e 1 `unsound` ritirati),
  r1 P1-1 (confermato, stessi numeri da correggere), d1 §7.7 (P2, superato dalla verifica). Fusi.

#### PRB-02 · Un record malformato ferma l'intero feed — P1 · fonti e ingestione
- **File:** `daodan/security/sources.py:42-56,128-133`, `daodan/security/catalog.py:159,179-186`.
- **Osservato:** `record["affected"]`, `package["name"]`, `r["type"]` e `record["modified"]` sollevano `KeyError`.
  Anche `encode` solleva su un payload non valido (alias vuoto, versione non stampabile). L'eccezione esce da
  `replace` dentro `with db`: rollback, `update` scrive solo `error`, `checked` non avanza. Lo schema OSV rende
  obbligatori solo `id` e `modified`: `affected` è facoltativo. `ranges[].type` e `package.name` invece sono
  obbligatori, quindi quei due sottocasi sono record non validi. Misurati 0 record senza `affected` su PyPI e
  crates.io. npm non è stato misurato per intero.
- **Impatto:** l'ecosistema resta all'edizione precedente. Dopo 24 h tutti i suoi pacchetti diventano `stale_feed`.
  Nel frattempo non entrano avvisi nuovi, MAL compresi.
- **Causa:** validazione «tutto o niente» per archivio. È giusta per la replica firmata, non per una fonte pubblica
  di centinaia di migliaia di record indipendenti.
- **Soluzione:** distinguere gli errori strutturali (zip illeggibile, limiti, identificativo diverso dal nome del
  file), che fermano la fonte, dai record inutilizzabili, che si scartano uno per uno e si contano (`rejected` in
  `feeds`, nello stato, nel manifesto firmato e come `advisories_rejected`). Oltre una soglia la fonte fallisce. Il
  valore della soglia (c1 propone 1 %) va misurato: oggi non accertato. Test con un archivio che contiene un record
  senza `affected`.
- **Priorità:** P1. Difetto latente, ma il raggio è un intero ecosistema, MAL compresi (c1-verify).
- **Fonti:** C1-02 (confermato P1), A-7, d1 §7.7. Fusi.

#### PRB-03 · Prefissi degli avvisi fissi e globali — P1 (P0 latente) · fonti e ingestione
- **File:** `daodan/security/sources.py:27` (`ADVISORIES`), `:38` (filtro), `:107` (validazione); `daodan/core/ecosystems.py:12-18`.
- **Osservato:** valgono solo `GHSA`, `MAL`, `PYSEC` e `RUSTSEC`, per ogni ecosistema. Gli altri record si scartano
  prima della validazione, senza contatore. Oggi sono 14: PyPI `OSV-` 12 (OSS-Fuzz, CC-BY 4.0), npm `EEF` 1 e
  `GSD` 1. Con l'abilitazione si perderebbero: Go 4.979 `GO-` su 10.228 righe, Hex 387 `EEF` su 510, Packagist 925
  `DRUPAL`, il 100 % di Hackage e GHC (`HSEC`), CRAN (`RSEC`, 14), Julia (`JLSEC`, 2.810) e opam (`OSEC`, 36). Un
  archivio di distribuzione senza nessun prefisso accettato fa fallire `replace` con «empty feed» (visibile).
- **Impatto:** falso negativo silenzioso. Il componente risulta `checked` e pulito, mentre l'archivio contiene
  avvisi con un altro prefisso. Una parte dei `GO-` ha un alias GHSA e resterebbe coperta. La quota persa davvero
  non è misurata: la misura B2 (LAC-82).
- **Causa:** elenco nato per tre ecosistemi. Il registro non porta le fonti accettate.
- **Soluzione:** campo `sources` per ecosistema nel registro, validato sul pattern dei prefissi dello schema OSV
  (copia vendorizzata a hash fissato). Ogni prefisso ha licenza e attribuzione in `SOURCES` e `NOTICE.txt`. Un
  prefisso non accettato si conta (`source_prefix_ignored`) nello stato del feed. Test: un archivio sintetico con
  un prefisso non accettato produce una lacuna esplicita. `OSV-` si può accettare subito.
- **Priorità:** P1 oggi, perché 14 record sono già persi. P0 nella modifica che abilita un ecosistema con prefissi
  propri senza questa correzione.
- **Fonti:** C1-12 (parte sui prefissi), r1 P1-2, r1 P3-3, r2 P1-2 (parte sui prefissi), r3 P1-1, r4 E5, r5 P1-1,
  r6 P1-D (punto 2), A-2, d1 §7.7. Fusi. c1 dava P2 a C1-12 nel suo insieme. Le altre fonti danno P1: vale P1.

#### PRB-04 · Ecosistema confrontato per stringa esatta, senza release né sotto-namespace — P1 (P0 latente) · fonti e ingestione
- **File:** `daodan/security/sources.py:11,49`; `daodan/core/ecosystems.py:17`; il componente non ha un campo release (`daodan/security/inventory.py:193-217`).
- **Osservato:** `package.ecosystem` deve coincidere con `ECOSYSTEMS[eco]`, con un solo URL `{label}/all.zip` per
  ecosistema. Nei record delle distribuzioni la release fa parte dell'ecosistema: `Debian:12`, `Ubuntu:22.04:LTS`
  (lo schema dice «has a `:<RELEASE>` suffix» e «mandatory `:LTS` suffix»), `Alpine:v3.22` (lo schema dice «must»),
  `Red Hat:enterprise_linux:9::appstream`, `Ubuntu:Pro:…`. Drupal usa `Packagist:https://packages.drupal.org/8`.
- **Impatto:** abilitare `osv="Debian"` darebbe zero righe e l'errore «empty feed» (visibile, non un falso
  negativo). Un pacchetto Debian 12 non deve essere confrontato con un avviso Debian 11. I record Drupal non
  verrebbero mai confrontati se si confronta solo con `Packagist`.
- **Causa:** modello pensato per registri di linguaggio senza release.
- **Soluzione:** nel registro `osv` diventa prefisso più regola di suffisso (`none`, `optional`, `required`). Release
  e distribuzione arrivano dai fatti del produttore (Kiri o osservatore d'immagine). Il passo 9 non legge mai
  `/etc/os-release`. Chiave di ricerca `(feed, release, nome)`. Un componente senza release è `release_unknown`, mai
  `checked`. Test.
- **Priorità:** P1, prerequisito della copertura dei sistemi (PRB-22). Latente oggi. P0 se si abilita un feed di
  distribuzione con un confronto parziale (prefisso senza release).
- **Fonti:** r3 P1-2 (per Ubuntu la lettera è «has», non «must»: r3-verify 8), r2 P1-2 (parte sull'ecosistema),
  r6 P1-D (punti 1 e 3), d1 I-5 (Drupal, P2). Fusi.

#### PRB-05 · Il campo OSV `upstream` non viene letto — P1 condizionata · fonti e ingestione
- **File:** `daodan/security/sources.py:51-56`, `daodan/security/matching.py:87-108`, `daodan/security/scan.py:38-41`.
- **Osservato:** KEV ed EPSS si cercano solo negli alias che iniziano con `CVE-`. `upstream` non viene conservato.
  JLSEC porta il CVE in `upstream` in 2.779 record su 2.810 (7 lo portano negli alias). DSA, DLA, USN e RHSA fanno
  lo stesso. Lo schema 1.9.3 dice che `upstream` è transitivo ma non simmetrico.
- **Impatto:** oggi nessuno (GHSA, PYSEC e RUSTSEC portano il CVE negli alias). Con distribuzioni o Julia l'avviso
  verrebbe trovato senza KEV, EPSS e collegamenti.
- **Causa:** campo recente dello schema, non usato dalle fonti abilitate.
- **Soluzione:** conservare `upstream` nel payload e usarlo solo per l'arricchimento (KEV, EPSS, link). Non entra
  mai nel gruppo degli alias. `related` resta ignorato.
- **Priorità:** P1 nella modifica che abilita le distribuzioni (estensione P1). Per Julia vale P2 (D4).
- **Fonti:** r3 P1-3, r5 P1-5, d1 §7.7 (P3, che considerava solo l'effetto di oggi). Fusi.

#### PRB-06 · Nessuna classe di ridistribuzione per feed — P1 latente · fonti e ingestione
- **File:** `daodan/security/distribution.py:85-86`, `daodan/security/sources.py:17-25`.
- **Osservato:** la licenza è solo informativa. Ogni feed `checked` viene replicato nell'edizione firmata.
- **Impatto:** aggiungendo fonti CC-BY-SA (Ubuntu, Alpine) il catalogo erediterebbe l'obbligo di condivisione allo
  stesso modo. Aggiungendo fonti vietate (Wolfi e Chainguard: CC-BY-NC-ND 4.0 più una licenza per scanner
  commerciali che vieta opere derivate e distribuzione) il catalogo violerebbe la licenza. CC BY 4.0 §2(a)(5)(B)
  vieta misure tecniche che limitino i diritti di chi riceve (r1-verify 29): un catalogo firmato a pagamento non
  può limitare materiale CC-BY. Oggi è latente: le fonti attive sono permissive o compatibili.
- **Causa:** nessuna classe di ridistribuzione per fonte.
- **Soluzione:** classe per fonte nel registro: `redistribute`, `redistribute_share_alike`,
  `redistribute_with_notice`, `local_only`, `excluded` (§4.1). `publish` filtra, l'aggiornamento locale può usare `local_only`. Le scelte prudenti (Rocky
  `local_only` con BSD-3 plausibile, Siemens con scopo limitato) portano il motivo scritto.
- **Priorità:** P1. Integrità legale del servizio autonomo.
- **Fonti:** r2 P1-4 (non contestato da r2-verify), critic §3.

#### PRB-07 · Un manifesto con una fonte nuova interrompe i client vecchi — P1 · catalogo e distribuzione
- **File:** `daodan/security/distribution.py:101-116` (`:107`; anche `_changes`, `:141`, darebbe `KeyError`), `:21`.
- **Osservato:** `_validate` rifiuta un manifesto con chiavi di `feeds` assenti da `sources.FEEDS` del client. Il
  rifiuto è voluto e testato come fail-closed (`tests/test_security.py:345-370`, caso `"unknown"`).
- **Impatto:** aggiungere un ecosistema al publisher, che è lo scopo dell'estensione, blocca la sync di tutti i
  client non aggiornati, anche per le fonti che conoscono. I loro cataloghi diventano `stale` e `partial`. Nessun
  verdetto sbagliato.
- **Causa:** nessuna politica di compatibilità per `daodan/security-feed/v1`.
- **Soluzione:** il client ignora le fonti sconosciute, le elenca nello stato con la lacuna `unknown_source_skipped` (§5.0), applica
  l'intersezione e valida quelle note. Regola: aggiunte compatibili in v1, rimozioni o cambi di formato in v2. Il
  test esistente cambia, con il motivo: la firma copre l'intero manifesto e una fonte sconosciuta non viene mai
  applicata. Test con un manifesto firmato che ha una fonte in più.
- **Priorità:** P1. Interrompe la distribuzione alla prima estensione prevista.
- **Fonti:** C1-03 (parziale, P1).

#### PRB-08 · Limiti di trasferimento incompatibili con gli archivi OSV — P1 · catalogo e distribuzione
- **File:** `daodan/security/transport.py:24` (`DOWNLOAD_LIMIT = 768 << 20` = 805.306.368 B), `:131` (240 s
  per l'intero trasferimento, tentativi compresi), `:152`; `daodan/security/sources.py:33` (4 GiB decompressi),
  `:40`; `daodan/security/catalog.py:168` (tre thread).
- **Osservato (HEAD del 2026-12-13):** `Ubuntu/all.zip` pesa 954.527.818 B, oltre il limite. npm pesa 224.276.209 B:
  in 240 s, con altri due download in parallelo, servono almeno 0,93 MB/s. I 9,35 GiB decompressi di Ubuntu sono
  non accertati. Chainguard (1.327.648.585 B) supera il limite, ma è escluso per licenza.
- **Impatto:** Ubuntu non è abilitabile. Su una connessione lenta npm scade a ogni ciclo e dopo 24 h diventa
  `stale`. La banda minima reale dei clienti è non accertata.
- **Causa:** limiti globali scritti per tre ecosistemi. Scadenza sul tempo totale invece che sull'inattività.
- **Soluzione:** limiti di trasferimento e di decompressione per feed nel registro. Scadenza d'inattività (nessun
  byte per N secondi) con un tetto alto. Aggiornamento incrementale (PRB-35) per ridurre i trasferimenti dopo il
  primo.
- **Priorità:** P1. Blocca un'estensione richiesta e rende fragile il feed più grande.
- **Fonti:** C1-06 (confermato P1), r2 P1-3 (confermato, misure aggiornate), A-9. Fusi.

#### PRB-09 · Il possibile malware sparisce nel riepilogo e nel codice d'uscita — P1 · matcher e verdetto
- **File:** `daodan/security/scan.py:82-83,214`, `daodan/security/cli.py:72`, `viewer/app/plan.ts:59-64`.
- **Osservato:** una richiesta a intervallo che si sovrappone a un avviso MAL produce `candidates[].malware`.
  `possible` conta però solo `bool(candidates)`. Il riepilogo dice «Richieste con possibili corrispondenze: 1»
  senza la parola malware. Il badge dice «Verifica parziale». La CLI esce con 2, come per una fonte EPSS scaduta. Il
  dettaglio si vede solo dopo un ricontrollo, perché i dettagli si montano solo con `report`.
- **Impatto:** un segnale grave di supply chain diventa «copertura parziale». Una CI non lo distingue.
- **Causa:** il riepilogo conta solo la presenza di candidati. Il codice d'uscita ignora `unresolved`.
- **Soluzione:** `possible_malware` nel riepilogo, una `Note` di avviso dedicata («possibile, da confermare con la
  risoluzione»), `--fail-on possible-malware` (PRB-68).
- **Priorità:** P1, non P0. Il dato è etichettato come parziale ed è visibile aprendo la riga: è una
  sottovalutazione, non un verdetto falso.
- **Fonti:** c4 P1-5 (confermato P1).

#### PRB-10 · L'abilitazione di un feed non è legata a uno schema di versione — P1 (P0 latente) · motore delle versioni
- **File:** `daodan/core/ecosystems.py:3-5` (docstring), `:20-47`; `daodan/core/versions.py:28-37,218-230`;
  `daodan/security/sources.py:11`; `daodan/security/inventory.py:202-207`; `daodan/security/scan.py:110-113`.
- **Osservato:** un `osv=` su un ecosistema senza adattatore fa fallire `release_key` (`inventory.py:202-207`). Il
  componente diventa `unresolved_version` e `_uncertain` restituisce `unsupported_version`. Il docstring promette
  «An OSV archive is enabled only with a matching version adapter», ma niente lo impone.
- **Impatto:** un'estensione sembra riuscita ma non confronta nulla. La lacuna c'è, ma con un nome sbagliato:
  sembra un problema della versione, non dell'ecosistema (c2-verify: non «in silenzio»).
- **Causa:** lo schema è implicito nel nome dell'ecosistema.
- **Soluzione:** campo `scheme` nel registro e `versions.supports(scheme)`. `ECOSYSTEMS = osv ∧ supports(scheme)`. Un
  test di coerenza fallisce se `osv` è impostato senza schema. Lacuna `no_version_scheme`.
- **Priorità:** P1 (c2-verify). Lacuna di copertura significativa a ogni estensione. P0 se qualcuno abilita un feed
  i cui intervalli vengono interpretati da uno schema sbagliato.
- **Fonti:** V-01 (in parte, P1), A-6, C1-12 (parte sull'abilitazione), d1 §7.2 V-1. Fusi.

#### PRB-11 · Dodici comparatori di versione fuori da `daodan/core/versions.py` — P1 per la regola, P2 per l'impatto · motore delle versioni
- **Osservato:** la regola dice «Le versioni si confrontano solo con il motore condiviso `daodan/core/versions.py`
  … Un confronto scritto altrove è un difetto» (`AGENTS.md:37-38`). In `daodan/security/` non ce n'è nessuno
  (c2-verify, controllo 1). Nel resto di Daodan ce ne sono dodici (c2 §3.2).
- **Impatto:** divergenze silenziose con il motore (prerelease, epoche, `===`). Oggi nessun verdetto del passo 9 è
  toccato.
- **Causa:** funzioni nate prima della regola del 2026-12-13.
- **Priorità:** P1 di conformità, perché la regola è vincolante. P2 d'impatto. Le tre eccezioni dichiarabili restano
  con un commento e un elenco, come chiede AGENTS.md per un'implementazione che resta accanto ai suoi dati.
- **Fonti:** c2 §3.2, V-06 (confermato P2), V-07 (confermato P2), V-08 (P2, comparatore n. 12), critic §5.1.

| Sotto-id | File:riga | Che cosa fa | Soluzione | Priorità |
|---|---|---|---|---|
| PRB-11.1 | `daodan/core/premap/tox.py:99-115` | Estrae `(major, minor)` dai fattori `py313` e confronta con `(3, 12)` | `versions.python_series` più `python_at_least`. Il nome del fattore resta di tox | P2 |
| PRB-11.2 | `daodan/core/dynamic/python.py:120-125` | `tuple(int(n) for n in bare.split("."))` contro `MONITORING` | `python_at_least` o `in_interval` | P2 |
| PRB-11.3 | `daodan/core/dynamic/python.py:463` | `numeric_release(version)[:2] not in VERIFIED` | `in_cycle("python", …)` | P2 |
| PRB-11.4 | `daodan/core/premap/renovate.py:195-216` | Regex `TAG_VERSION`, `TAG_HASH`, `NUMBER` e tabella `DEV_CONTAINERS`: ricopia il versioning `docker` di Renovate | Un adattatore `docker-tag` nel motore (tag → versione e variante; digest → sola uguaglianza), oppure il modulo di versioning di Renovate nel container (presenza non accertata), con test di parità. La regex su un identificativo è ammessa: il problema è la regola d'oro | P2 |
| PRB-11.5 | `daodan/core/versions.py:103-127` | `python_series("3.11-slim")`: secondo parser di tag d'immagine, diverso da 11.4 | Lo stesso adattatore di 11.4 | P2 |
| PRB-11.6 | `daodan/core/container.py:1564-1568` | Versione di Kiri con `tuple(map(int, …)) >= KIRI_ISOLATED` | Eccezione dichiarata: il modulo è solo stdlib per scelta scritta (`:1557`) | P3 |
| PRB-11.7 | `daodan/core/indexers/go.py:322` | Tag di build `go1.N` contro il minor di `GO_VERSION` | Eccezione dichiarata: semantica di `go/build/constraint` | P3 |
| PRB-11.8 | `daodan/core/indexers/java.py:106-107` | Regex `1\.[0-7]\|[1-7]` sul `pom.xml` nel container per alzare il livello a 8 | Eccezione dichiarata, oppure il livello letto dal modello effettivo di Maven | P3 |
| PRB-11.9 | `daodan/core/preparation/node.py:419-468` | `_locked_lerna_version` rilegge `package-lock.json`, `pnpm-lock.yaml` e `yarn.lock` (yarn riga per riga) | Leggere il fatto `node_declarations[].locked`. Il confronto passa già da `npm_major` | P2 |
| PRB-11.10 | `daodan/core/stack_recognition.py:170-173` | Normalizza una versione PyPI con `str(SpecifierSet(…))` (libreria ufficiale, fuori dal motore) | `versions.normalize("pypi", …)` | P3 |
| PRB-11.11 | `daodan/core/premap/uv_pip.py:61` | Prende la versione del primo specificatore, qualunque sia l'operatore. Oggi `uv pip compile` scrive sempre `==`: rischio teorico | `versions.pinned_release(eco, specifier)`, che accetta solo `==` e `===` | P2 |
| PRB-11.12 | `daodan/core/indexers/clang_run.py:198-199`, `daodan/core/indexers/clang.py:1116-1126` | `clean()` sostituisce `:`, `+`, `~` con `_` nelle versioni dpkg e apk (`1:2.3+dfsg-1~bpo` → `1_2.3_dfsg-1_bpo`) | Tenere la tripla originale (gestore, nome, versione) accanto alla `package_map` e scrivere nel simbolo solo una chiave (PRB-21) | P2 |

Restano fuori dal motore due euristiche da marcare come tali, non come comparatori: `daodan/core/indexers/css.py:77-81`
(banner, percorso `bootstrap-5.3.0`, URL CDN) e `daodan/core/dynamic/callgrind.py:70` (nome e versione dal
percorso del registro Cargo).

#### PRB-12 · Schemi di versione mancanti per le estensioni — P1 (Maven, NuGet, Go, deb, rpm, apk), P2 (gli altri) · motore delle versioni
- **File:** `daodan/core/versions.py:28-37,161-176,185-196,218-230`; `daodan/security/matching.py:10-62`.
- **Osservato:** ogni ecosistema diverso da `pypi`/`python`, strumenti Node e `crates` solleva `unsupported version
  ecosystem`. Riusare un motore esistente avrebbe delle trappole. `semver` 3.0.4 ignora il build nel confronto
  (`to_tuple()[:3]`, r5-verify 12), mentre Julia e Pub lo ordinano: JLSEC-2025-10 corregge `Bzip2_jll` in
  `1.0.7+0`, e Julia ha 3.689 confini con `+`. PEP 440 normalizza gli zeri finali, Cabal/PVP, R e vcpkg no. opam
  ordina `~` prima della fine. vcpkg vieta di confrontare schemi diversi. Alpine usa la chiave `"0"` (significato
  ufficiale non accertato, aports #14479). Le classi di `univers` sono reimplementazioni: per Alpine usa l'algoritmo
  di Gentoo.
- **Impatto:** nessun feed oltre i tre ecosistemi di oggi è abilitabile. Un motore sbagliato darebbe falsi positivi
  e falsi negativi.
- **Causa:** motore nato per installazione e preparazione degli ecosistemi già supportati.
- **Soluzione:** un adattatore per schema in `versions.py`, sopra il comparatore ufficiale o un suo port fedele:
  `packaging`, `nodesemver`, un port di `ComparableVersion` per Maven, la semantica di `NuGet.Versioning`,
  `Gem::Version`, `composer/semver`, dpkg, rpm e apk. `univers` 32.0.1 si usa solo come port di un singolo schema,
  dopo una parità misurata nel container con `dpkg --compare-versions`, `rpmvercmp` e `apk version -t`.
  `python-debian` è escluso: è GPL-2.0-or-later, la wheel di Daodan è MIT. Ogni adattatore porta vettori dalla
  documentazione ufficiale e un differenziale su Modal (B1). Un port scritto a mano ha la sua riga in
  `docs/upstream-gaps.md`. Le richieste (`~>` di Hex, `^>=` di Cabal, `[compat]` di Julia) restano
  senza candidati (oggi `unsupported_version`, nel modello v2 `unsupported_dialect`) finché un produttore non ne ha bisogno.
- **Priorità:** P1 per Maven, NuGet, Go, deb, rpm e apk, prerequisiti delle estensioni in testa al piano
  (`docs/plans/copertura-dipendenze.md:104-105`). P2 per gli altri (D4).
- **Fonti:** r5 P1-2 (P1), r6 P1-E (P1; correzione 9 di r6-verify su `univers`), r2 P2-2 (P2, «prerequisito di
  P1-1»), d1 §7.2 V-4. Fusi. Vale la più alta, perché è un prerequisito bloccante.

#### PRB-13 · L'origine di crate e pacchetti PyPI non entra nei fatti — P1 · identità ed evidenza
- **File:** `daodan/core/premap/cargo.py:42-65` (il nodo porta solo `name` e `version`; `source` serve solo a
  marcare i locali, `:62`, e alle origini aggregate, `:116-117`; il grafo è sempre `crates`, `:65`);
  `daodan/core/premap/uv_pip.py:59-62` (nessun indice); `daodan/core/premap/poetry.py:72-81` (nessuna sorgente);
  `daodan/core/technologies.py:192-198`.
- **Osservato:** una crate da git o da un registro alternativo arriva come `crates`. Un pacchetto da un indice
  privato arriva come PyPI. npm invece scarta le URL non pubbliche (`daodan/core/premap/npm_lock.py:113-121`).
- **Impatto:** falsi positivi di identità (gli avvisi della crate omonima di crates.io applicati a un fork) e falsi
  negativi (un componente che nessun feed copre risulta `checked`). Il caso è limitato alle crate fuori dal
  registro e ai pacchetti di indici privati. `docs/architecture/services/security.md:202-203` chiede di verificare
  a mano l'origine di mirror, fork e pacchetti privati, ma il dato non lo mostra.
- **Causa:** `source` di Cargo e l'indice di uv e Poetry non vengono conservati per nodo, perché possono contenere
  URL private.
- **Soluzione:** il produttore classifica l'origine senza esporre URL private. Per Cargo vale un elenco consentito:
  solo `registry+https://github.com/rust-lang/crates.io-index` e `sparse+https://index.crates.io/` sono `crates`.
  Tutto il resto, compresi i prefissi sconosciuti, è `unsupported_source` (`git_source`, `path_source`,
  `private_registry`). Cargo dichiara che il valore dopo `+` non è definito e che possono nascere nuovi tipi di
  sorgente (r4-verify C2). Per PyPI l'indice viene da `packages.index` di pylock. Nel registro, `allowed_origins`.
  L'origine entra in `component_id` (PRB-14). Test con una crate git e una di un registro alternativo.
- **Priorità:** P1 (D3, confermata da c2-verify). r4 e d1 proponevano P0. Vale P1: l'errore d'identità riguarda
  solo crate e pacchetti fuori dal registro pubblico, e la documentazione chiede già la verifica manuale.
- **Fonti:** V-03 (confermato P1), r4 E1 (P0, diagnosi confermata da r4-verify), r4 E16 (P2, alzata dalla fusione
  con V-03), A-1 (P0), d1 I-1, I-2. Fusi.

#### PRB-14 · L'identità del componente non contiene origine, ambiente e posizione — P1 · identità ed evidenza
- **File:** `daodan/security/inventory.py:193-217` (chiave a `:210`), `daodan/core/preparation/libraries.py`, `daodan/core/indexers/clang*.py`.
- **Osservato:** la chiave è (ecosistema, nome, versione o richiesta). Non contiene origine, ambiente né posizione.
  Le prove `installed` di Kiri e quelle di un'immagine del progetto non portano l'ambiente. Anche il modello di d1
  (`component_id = sha256(purl + environment)`) non contiene l'origine (critic §4.3).
- **Impatto:** una crate git e una di crates.io con lo stesso nome e versione, nello stesso ambiente, collassano in
  un solo componente. Lo stesso vale per due installazioni npm in posizioni diverse. Quando arriveranno gli
  inventari di sistema, ImageMagick, OpenSSL e libpng dell'immagine di Kiri (`buildpack-deps:noble`) risulteranno
  software del progetto: falsi positivi sistematici.
- **Causa:** modello nato per pacchetti di registro in un solo ambiente.
- **Soluzione (D5):** `component_id = hash(PURL con i qualificatori d'origine `repository_url` o `vcs_url` +
  ambiente + posizione dove serve)`. `environment` è obbligatorio per le prove installate e osservate:
  `project`, `project-image:<digest>`, `kiri:<digest>`, `sbom:<file>`. `host` è vietato per il codice del progetto.
  Campo `scope`. I componenti `kiri:*` vanno in una sezione «ambiente di analisi» e non contano come dipendenze del
  progetto.
- **Priorità:** P1. Prerequisito di ogni estensione di sistema e di PRB-13.
- **Fonti:** r6 P1-C (P1), critic §4.3, d1 §7.5. Fusi.

#### PRB-15 · Gli import JSR e deno.land diventano pacchetti npm — P1 · identità ed evidenza
- **File:** `daodan/core/premap/renovate.py:1109` (`"deno": "npm"`), `daodan/security/scan.py:62-84` (`_uncertain`).
- **Osservato:** il manager `deno` di Renovate usa tre datasource: `deno`, `jsr` e `npm` (r4-verify 19). Daodan
  mappa l'intero manager su npm.
- **Impatto:** un pacchetto JSR o deno.land viene trattato come npm. `_uncertain` propone candidati npm di un
  pacchetto diverso. Oggi resta tra gli incerti, ma l'identità è sbagliata su un ecosistema supportato.
- **Causa:** la mappa usa il nome del manager, non il datasource.
- **Soluzione:** mappare per datasource: `npm` → npm, `jsr` → `jsr` (voce nuova del registro, `no_feed`,
  `no_purl_type`: l'indice dei 43 tipi PURL non ha `jsr`), `deno` → non supportato (identità per URL).
- **Priorità:** P1 per l'identità (D4). La copertura degli avvisi JSR è P2 (LAC-06).
- **Fonti:** r4 E2 (P1), critic §2, §5.2.

#### PRB-16 · I riferimenti SCIP diventano versioni confrontabili — P1, bloccante per NuGet, Go e Maven · identità ed evidenza
- **File:** `daodan/security/inventory.py:10` (`STDLIB`), `:74-82`, `:199-207`; `daodan/core/engine_pass.py:259-265`.
- **Osservato:** `requested` vale solo per `declared` e `toolchain` (`inventory.py:199`), quindi ogni riferimento
  `referenced` è confrontabile come una release scelta. Campioni del fixture (non riaperti dal verificatore: non
  accertato): versione d'assembly NuGet `2.0.0.0`, la stdlib Go come modulo inesistente, pseudo-versioni troncate,
  Maven `maven/g/a`, `npm …@HEAD`, `npm tailwindcss@None`, `cargo std@https://…`, `gomod …@.`.
- **Impatto:** abilitati i feed NuGet, Go e Maven, verrebbero confrontate versioni sbagliate (falsi positivi e
  falsi negativi). Oggi produce righe `uncertain` di rumore e cerca su npm un workspace locale.
- **Causa:** nessun adattatore, per indicizzatore, tra il simbolo SCIP e la coordinata del registro.
- **Soluzione:** adattatore nel passo 6, proprietario dei simboli: nome canonico, versione affidabile sì o no,
  locale, stdlib (`scope=stdlib`, così `STDLIB` esce dal passo 9). Un riferimento senza versione affidabile è solo
  prova d'uso. Per D6 la nozione «usata» non è mai la versione da confrontare: serve a presentare e a dare
  priorità. Il modello d1 metteva `used` tra le versioni di `compare`: il §9.4 lo corregge (`installed > locked > resolved`).
- **Priorità:** P1, bloccante per abilitare NuGet, Go e Maven.
- **Fonti:** r4 E3 (P1), r4 E13 (P2, fuso), critic §4.3, §5.1. Fusi.

#### PRB-17 · I pacchetti dei manager Renovate non mappati spariscono senza lacuna — P1 · identità ed evidenza
- **File:** `daodan/core/premap/renovate.py:1104-1124` (tabella `manager_ecosystems` di 26 voci), `:276-277` (nessun `enabledManagers`).
- **Osservato:** con `eco is None` la condizione `if eco and …` salta il pacchetto: nessun `packages`, nessuna
  lacuna. Il ramo delle toolchain (`_tool`, `TOOL_DEPTYPES`, `required_version`) continua a girare, quindi la
  versione dello strumento può sopravvivere. Manager colpiti, secondo la documentazione di Renovate (presenza in
  44.239.1 non accertata): `haskell-cabal`, `terraform`, `terragrunt`, `helmv3`, `helm-values`, `helmfile`,
  `kustomize`, `kubernetes`, `gitlabci`, `cocoapods`, `pre-commit`, `nix`, `homebrew`, `ansible-galaxy`,
  `bazel-module`, `cpanfile`, `julia`, `rebar`, `gleam`, `elm`, `unity3d`.
- **Impatto:** componenti invisibili, che non diventano neppure `unsupported_ecosystem`. Un progetto npm con moduli
  Terraform o chart Helm può ottenere `ready`. L'ADR «separate component identity» lo rifiuta: «Dropping
  uncheckable packages hides dependencies».
- **Causa:** tabella chiusa nel lettore, senza ramo di riserva.
- **Soluzione (passo 3):** per un manager non mappato, emettere il pacchetto con `ecosystem` uguale al nome del
  manager, canonicalizzato da `ecosystems.canonical` (che tiene distinti i namespace sconosciuti,
  `daodan/core/ecosystems.py:54-57`), e con il `datasource` come campo d'identità. Spostare la tabella in
  `ecosystems.py` come alias: una voce nuova è un dato, non codice. Test con un'estrazione registrata.
- **Priorità:** P1, vicina a P0: può produrre `ready` con componenti nascosti. Non è P0 perché quei componenti non
  avrebbero comunque un catalogo e la documentazione invita a leggere le lacune (c3-verify).
- **Fonti:** c3 P1-03 (confermato P1), r5 P1-3, r6 P1-A (26 gestori, non 28: r6-verify 11). Fusi.

#### PRB-18 · `lockedVersion` di Renovate viene scartato — P1 condizionata a una misura · identità ed evidenza
- **File:** `daodan/core/premap/renovate.py:1120` (si legge solo `currentValue`). In `daodan/` il campo `lockedVersion` non compare mai (c3-verify, punto 3).
- **Osservato:** per i manager che leggono un lock (Bundler, Composer, Pub, SwiftPM, Mix, npm con lock pnpm e Yarn)
  Renovate estrae `lockedVersion`. Daodan tiene solo la richiesta. Che l'estrazione locale della 44.239.1 lo compili
  per ogni manager è non accertato.
- **Impatto:** i diretti di RubyGems, Composer, Pub, SwiftPM e Hex restano `declared_only`. I diretti di pnpm, Yarn
  e Bun hanno già un feed (npm) ma nessuna versione bloccata.
- **Causa:** lettore costruito per le dichiarazioni.
- **Soluzione:** misurare prima su progetti reali (B3) quali manager lo compilano. Poi registrarlo come prova
  `kind=locked` (il ruolo `resolved_lock` di c2, §9.2) e `producer=renovate@44.239.1`, solo per i diretti: i transitivi restano una
  lacuna. Le stesse coordinate servono al controllo preventivo (PRB-24) come copertura parziale, con la lacuna sui
  transitivi. Test.
- **Priorità:** P1 dopo la misura. È il riuso più economico di un fatto già estratto, prima di scrivere lettori nuovi.
- **Fonti:** c3 §4 e §5, critic §5.1.

#### PRB-19 · `uv.lock` scartato e `uv pip compile` presentato come risoluzione — P1 · identità ed evidenza
- **File:** `daodan/core/premap/uv.py:25,72-112`; `daodan/core/premap/uv_pip.py:1-10,94`;
  `daodan/core/indexers/python_prep.py:59-77`;
  `docs/adr/2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md:78`.
- **Osservato:** `uv export --format pylock.toml` viene eseguito e letto, ma si tengono solo i pacchetti locali (i
  fatti sono `units` e `workspace`). `uv pip compile` risolve di nuovo con i registri aperti, senza `observed_at`, e
  la sua prova risulta `resolved`, come il lock di `poetry show`. L'ADR dice che uv fornisce grafi di pacchetti: il
  codice no.
- **Impatto:** in sola scoperta, o con l'indice Python fallito o vecchio, un progetto uv ha solo dichiarazioni
  (`declarations_without_resolution`) e nessun transitivo. Con richieste a intervallo il passo 9 dà «checked» sulla
  release di oggi, che può non essere quella installata: falso negativo raggiungibile (richiesta a intervallo,
  ambiente mancante, versione installata più vecchia).
- **Causa:** la sorgente uv è nata per la struttura, non per la risoluzione.
- **Soluzione:** nella stessa lettura produrre `package_graphs` (`ecosystem: pypi`, `path: uv.lock`,
  evidenza `kind: locked`, §9.2) dai `[[packages]]` di pylock. Gli archi vengono da `[[packages.dependencies]]`, che la
  specifica definisce come facoltativo (c3-verify; che uv 0.11.28 lo compili è non accertato), oppure da
  `uv tree --frozen --universal`. I pacchetti vcs, directory e archivio restano senza versione (la specifica dice
  «MUST NOT»), quindi `unresolved_version`. Si tiene `marker`. Più voci con lo stesso nome restano tutte, salvo un
  fatto che dica quale ambiente si usa (r4-verify C3). `uv_pip` porta `kind: resolved` (risoluzione fresca) e `observed_at`.
  L'ADR si allinea. Riga `VERSION_RULES` per pylock secondo la versione di uv (PRB-27).
- **Priorità:** P1. Copertura e significato del verdetto su un ecosistema supportato, a costo minimo.
- **Fonti:** V-02 (confermato P1), c3 P1-04 (confermato P1, con la correzione sugli archi), r4 E8 (P1, con la
  precisazione C3), r4 E9 (P2, documentazione), d1 §7.2 V-7. Fusi.

#### PRB-20 · Le selezioni risolte non vengono registrate per Go, Maven/Gradle, NuGet e Rust — P1 · identità ed evidenza
- **File:** `daodan/core/engine_pass.py:300-303` (solo `python`); `daodan/core/indexers/python.py:601` (unico
  scrittore di `installed_packages`); `daodan/core/indexers/go.py:7` (`go mod download`);
  `daodan/core/indexers/jvm.py:161-177` (`dependency:build-classpath`); `daodan/core/premap/go.py:132-166`;
  `daodan/core/premap/maven.py:13,155`; `daodan/core/premap/gradle.py:198`; `daodan/core/premap/dotnet.py:138-153`;
  `daodan/core/indexers/csharp.py:499-502`.
- **Osservato:** Go, JVM, .NET e Rust ripristinano o risolvono per indicizzare, ma la selezione non viene
  registrata. Il lettore Go non chiede la build list. Salta i `require` indiretti. Un `replace` modulo →
  modulo@versione lascia il nome e la versione originali (il `replace` va solo in `config`). Maven non ha versioni.
  Gradle ha solo le BOM.
- **Impatto:** Maven, Go e NuGet non avranno versioni confrontabili nemmeno quando il catalogo li abiliterà. Per
  crates manca l'evidenza installata. Con un adattatore Go la versione confrontata sarebbe il minimo MVS, e un
  modulo sostituito riceverebbe gli avvisi dell'originale.
- **Causa:** il contratto `installed_packages` è nato solo per Python. I lettori sono nati per le unità e gli archi.
- **Soluzione:** campo generico `resolved_packages: {root: [{ecosystem, name, version, direct, origin}]}` nell'esito
  dell'indicizzatore, preso dallo strumento ufficiale dove l'indice ha già girato. Go: `go list -m -json all` (build
  list, `Replace` come identità effettiva), anche come `package_graphs` in `premap/go.py` per la sola scoperta.
  Maven: `dependency:tree -DoutputType=json` (dalla 3.7.0) o `dependency:list`. Gradle: `ResolutionResult` nello
  script init (`getAllComponents` dalla 1.10). .NET: `dotnet package list --include-transitive --format json
  --no-restore` (forma di .NET 10; prima `dotnet list package`). Ogni comando ha `VERSION_RULES`, la voce sulla
  memoria e gira solo in Kiri (PRB-27).
- **Priorità:** P1. Prerequisito dell'estensione del catalogo (c3-verify). c2-verify abbassa V-05 a P2 come difetto
  latente del lettore: quella valutazione resta valida per la parte `require` come minimo (PRB-44). La build list
  sta qui perché Go è in testa al piano (`docs/plans/copertura-dipendenze.md:104`).
- **Fonti:** c3 P1-08 (confermato P1), r4 E4, E6, E7 (P1), V-05 (P2, in parte), d1 I-3. Fusi.

#### PRB-21 · Le prove dei pacchetti di sistema dell'indice clang perdono identità e ambiente — P1 · identità ed evidenza
- **File:** `daodan/core/indexers/clang.py:669-671,1083-1128`; `daodan/core/indexers/clang_run.py:198-224`; `daodan/security/inventory.py:75-82`.
- **Osservato:** la mappa dei pacchetti sanifica nome e versione (`1:2.3+dfsg-1~bpo` → `1_2.3_dfsg-1_bpo`). Usa il
  nome binario (dai `*.list` di dpkg) e il formato `nome@versione` dentro simboli SCIP con gestore `.`. Il percorso
  principale legge solo dpkg; lo script dello stadio legge apk e dpkg. Il passo 9 trasforma ogni riferimento in un
  componente `eco="."`, quindi `unsupported_ecosystem`. Il pacchetto descrive l'immagine dove gira l'indice (Kiri
  `buildpack-deps:noble` o lo stadio del Dockerfile). La catena è letta, non eseguita. La causa «il formato SCIP
  limita i caratteri» è non accertata: la grammatica SCIP ammette ogni carattere (c2-verify V-08).
- **Impatto:** un adattatore Debian futuro non potrebbe usare questa prova: epoca e `~` persi, nome binario al posto
  del sorgente. Gli avvisi OSV delle distribuzioni sono per pacchetto sorgente: un inventario per binario
  (`libssl3`) non troverebbe gli avvisi di `openssl`. La prova attribuirebbe al progetto i pacchetti dell'immagine
  di Daodan.
- **Causa:** la mappa serve ai simboli di scip-clang, non all'inventario.
- **Soluzione:** il passo 6 emette, accanto alla mappa SCIP, un fatto `system_packages_observed`: PURL `deb` con
  `arch` e `distro` (il qualificatore `distro` segue OSV e gli esempi, non è normato: r6-verify 4), sorgente da
  `dpkg-query -W -f '${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\t${Architecture}'`,
  ambiente `kiri:<digest>` o `image:<digest>`, prova `headers-included`. Per RPM `sourcerpm`, se un ecosistema RPM
  lo richiede (per Red Hat il nome può essere binario o sorgente). Il passo 9 esclude i riferimenti con gestore `.`
  o vuoto e cerca per sorgente, con il binario come prova (`binary_without_source` se manca).
- **Priorità:** P1. È la prova di sistema più vicina all'uso reale e prerequisito di Debian e Ubuntu (P1). c2-verify
  tiene V-08 a P2 come comparatore latente (PRB-11.12).
- **Fonti:** r6 P1-B (P1), r3 P1-4 (P1), V-08 (P2), d1 I-7. Fusi.

#### PRB-22 · Nessuna copertura dei pacchetti di sistema — P1 · identità ed evidenza
- **File:** `daodan/core/ecosystems.py:42-48`; `daodan/security/scan.py:100-107`.
- **Osservato:** ogni pacchetto di sistema, nativo o d'immagine risulta `unsupported_ecosystem`.
- **Impatto:** nessun verdetto per il sistema operativo dei container, dove si concentrano molti CVE sfruttati. La
  lacuna è visibile.
- **Causa:** nessuna fonte di distribuzione, nessun comparatore dpkg, rpm o apk, nessun produttore di pacchetti
  installati con release, sorgente e ambiente.
- **Soluzione:** ordine (§11.15): Debian, poi Ubuntu (dopo PRB-08), poi Alpine e la famiglia RPM (P2). Prerequisiti: PRB-04,
  PRB-05, PRB-06, PRB-12, PRB-14, PRB-21. Regola dei backport: un file posseduto dal gestore di pacchetti della
  distribuzione ha come identità il pacchetto della distribuzione e si confronta solo con il feed della stessa
  distribuzione e release. Un classificatore binario aggiunge solo un'evidenza `upstream_version`. Il confronto a
  monte darebbe falsi positivi permanenti: `openssh` su Debian 12 corretto in `1:9.2p1-2+deb12u3`; Ubuntu 22.04
  con 8.9p1, colpita anche a monte, corretta in `1:8.9p1-3ubuntu0.10` (r6-verify 3). `Ubuntu:Pro:*` vale solo con
  un'evidenza delle sorgenti ESM dell'immagine.
- **Priorità:** P1. Lacuna di copertura significativa, non un verdetto falso.
- **Fonti:** r2 P1-1 (P1), d1 §7.3.

#### PRB-23 · `preflight` legge il lockfile npm dentro `daodan/security/` — P1 · confine del passo 9
- **File:** `daodan/security/preflight.py:9-41` (`json.loads` a `:16`, `npm_lock.locked` a `:19`); chiamante `daodan/core/preparation/node.py:766-776`.
- **Osservato:** il pacchetto di sicurezza analizza il lock npm. Riusa `premap.npm_lock.locked` con
  `public_only=True`, quindi non è un secondo interprete (c3-verify P2-01). L'ADR «evolve» (righe 44-47) lo
  riconosce come compito aperto.
- **Impatto:** violazione della lettera di una regola vincolante («non legge manifesti o lockfile»). Il modello non
  si generalizza: un preventivo per gestore chiederebbe un parser per formato in `daodan/security/`.
- **Causa:** la preparazione Node passa il file al consumatore invece delle coordinate.
- **Soluzione (D1):** il parsing passa alla preparazione Node, che legge già il lock. La preparazione passa le
  coordinate (ecosistema, nome, versione, origine pubblica verificata) a una funzione pura
  `security.refuse(ecosystem, coordinates, edition)`. La stessa funzione serve agli altri produttori (PRB-24).
- **Priorità:** P1. Regola vincolante violata (c1-verify). Il comportamento è corretto (c3-verify lo mette a P2),
  quindi non è P0. Il disaccordo si scioglie a favore della regola.
- **Fonti:** C1-04 (confermato P1), c3 P2-01 (parziale, P2), A-3 (P1). Fusi.

#### PRB-24 · Il controllo preventivo copre solo il manager npm e solo MAL — P1 · controllo preventivo
- **File:** `daodan/core/preparation/node.py:766-776` (`:770`: `roots.get(root) != "npm"`); `daodan/security/preflight.py`; `daodan/core/preparation/__init__.py:292-299`.
- **Osservato:** le radici pnpm, Yarn e Bun non vengono controllate. Le installazioni Python (indicizzatore del passo
  6; `uv pip compile` al passo 4, che può costruire sdist) e il passo 6 di Rust (script di build delle dipendenze)
  partono senza confronto con MAL, anche se il catalogo ha MAL per PyPI e crates.io. Il perimetro ristretto è una
  scelta dichiarata dall'ADR nine-steps (righe 71-75): è una lacuna di progetto, non una deviazione (c3-verify).
- **Impatto:** un pacchetto malevolo noto esegue codice nel container prima del verdetto finale. Il container lo
  contiene, ma l'ADR fissa che «a preventive decision must precede the install it protects».
- **Causa:** il controllo è nato come caso speciale npm.
- **Soluzione (D1):** Kiri blocca una radice solo quando una release che la preparazione ha già estratto (esatta,
  bloccata o selezionata, con origine pubblica verificata) corrisponde a un record MAL del catalogo locale. Il
  confronto usa il matcher centrale, qualunque forma di intervallo OSV abbia il record. Un record MAL presente è
  una prova positiva anche con un feed vecchio: record presente e feed `stale` → blocco più la lacuna `feed_stale`.
  Nessuna corrispondenza con feed `stale` o assente → si procede con una lacuna esplicita (fail-open, mai
  presentato come «verificato»). Le vulnerabilità ordinarie non bloccano mai e vanno nel rapporto finale.
  Produttori: pnpm, Yarn e Bun dopo PRB-50 o PRB-18; PyPI dopo PRB-19; crates dopo PRB-13, con `cargo metadata
  --locked` prima che l'indicizzatore Rust compili. `uv pip compile --no-build` cambia la copertura delle
  risoluzioni: va misurato su più progetti prima di adottarlo.
- **Priorità:** P1. Buco di copertura preventiva. Non è P0 perché l'esecuzione resta confinata in Kiri.
- **Fonti:** c3 P1-05 (parziale, P1), d1 §8.4, critic §4.2 (contraddizione tra d1 e d2 sciolta da D1).

#### PRB-25 · Il gate `needs_refresh` fa cadere la pagina del ricontrollo — P1 · superfici
- **File:** `viewer/app/dependency-security.tsx:83-85,94,97`; `viewer/app/security.ts:183`;
  `daodan/core/mcp_service.py:786-792`; `daodan/core/snapshot.py:1373-1381,1406-1408`; `daodan/core/app.py:183`.
- **Osservato:** `MapService.security` restituisce il gate `{state: "needs_refresh", run_id, reason, action}`,
  senza `findings`, `unresolved`, `tags`, `releases`. Il client controlla solo `run_id`, che coincide con il run
  attivo, quindi chiama `setReport(current)`. Il render valuta `report?.findings.some(...)` e `receipt(report)`, che
  legge `report.findings.length`: `TypeError` nel render, che il `try/catch` di `check()` non intercetta. Il percorso
  è plausibile: il run dell'App `app-<commit>` può essere il run pubblicato. `ScreenBoundary` esiste solo attorno a
  `RequestsDrawer` e a `detail.content` (`viewer/app/main.tsx:184,189`). Se la pagina del passo sia sotto un
  boundary di `AppWindow` è non accertato. Nessun test copre `needs_refresh`.
- **Impatto:** al posto di una spiegazione e di un rimedio la pagina di sicurezza crolla.
- **Causa:** risposta senza schema discriminato. Il client controlla solo `run_id`.
- **Soluzione:** il server dà al gate lo stesso schema (`state: "needs_refresh"`, liste vuote). Il client tratta ogni
  stato diverso da `ready`, `partial` e `unavailable` come una `Note` di avviso con `reason` e `action` (componente
  Sigrid). Un test `node:test` su `receipt` con il gate e un caso in `viewer/test/browser.mjs`.
- **Priorità:** P1. Buco di resilienza su un percorso plausibile (non eseguito). Non dà un verdetto sbagliato.
- **Fonti:** c4 P1-1 (confermato P1).

#### PRB-26 · Il verdetto salvato non si può ispezionare per intero — P1 · superfici
- **File:** `daodan/security/scan.py:202,208-214`; `viewer/app/dependency-security.tsx:98-105,100,113`;
  `daodan/core/app.py:512-514`; `daodan/core/mcp_service.py:330,786-793`.
- **Osservato:** `security.json` contiene il rapporto completo, ma nessun lettore lo apre. `mcp_service.py:330` è solo
  un elenco di percorsi soggetti a `reject_link_chain`, non una lettura del contenuto. Lo strumento MCP `security`
  ricalcola con `scan.snapshot`: l'affermazione «MCP espone `security.json`» è falsa (c3-verify P2-07). Ogni dettaglio
  arriva da un ricontrollo sul catalogo di oggi. Se il ricontrollo è bloccato
  (`blocked = !run || !!againOff(s)`), la persona vede solo i conteggi e 5 avvisi.
- **Impatto:** non si ricostruisce che cosa diceva l'analisi. Il ricontrollo può aggiungere o togliere avvisi senza
  dirlo. Persona e agente possono vedere verdetti diversi per lo stesso run.
- **Causa:** manca un lettore del rapporto salvato. L'unica vista è il ricalcolo.
- **Soluzione:** `MapService.security(run_id, origin="saved"|"recheck")`. `saved` legge `snapshot/security.json` dallo
  stesso percorso validato. Il campo `origin` entra nel rapporto. La GUI apre sul salvato e propone il ricontrollo
  come confronto, con il diff (PRB-66).
- **Priorità:** P1. Correttezza e trasparenza del verdetto.
- **Fonti:** c4 P1-2 (confermato P1), c3-verify P2-07.

#### PRB-27 · Le schede dei produttori nuovi non applicano `VERSION_RULES`, memoria e regola invalicabile — P1 · processo
- **Dove:** la scheda di copertura (§16.1) e ogni produttore nuovo in `daodan/core/preparation/`,
  `daodan/core/dynamic/`, `daodan/core/indexers/`, `daodan/core/premap/`.
- **Osservato:** la scheda degli otto punti non chiede tre cose che `AGENTS.md` impone. (1) Righe `VERSION_RULES` con
  le quattro condizioni (versione letta dallo strumento ufficiale; parametro documentato o letto nel sorgente, con il
  file; comportamento misurato su un progetto reale, con il log nel benchmark; un test) e la riga in
  `docs/upstream-gaps.md`. (2) Dimensionamento e visibilità della memoria: con che cosa lo strumento conta CPU e
  memoria, quale parametro riceve `container.shape`, come una chiusura per memoria arriva alla persona. (3) Un test
  con un segno per ogni comando nuovo che può eseguire codice del progetto: oggi è previsto solo per `cargo metadata`.
  Comportamenti che dipendono dalla versione dello strumento: `dotnet package list` solo da .NET 10 (prima `dotnet
  list package`); `dependency:tree` in JSON dalla 3.7.0; sbt 1.x con il solo mini plugin (JSON documentato solo per
  2.x; in 1.x serve `addDependencyTreePlugin`, da aggiungere nel container e mai nel progetto); `configureLog` di
  CMake dalla 4.1; Gradle `getAllDependencies` dalla 1.3 e `getAllComponents` dalla 1.10; `bun.lock` testuale di
  default da Bun 1.2; pylock secondo la versione di uv; `manifest_format` 2.0 di Julia da 1.7, 2.1 da 1.13.
- **Impatto:** produttori fuori dalle regole del progetto, rischio di regole scritte su un solo progetto, rischio di
  esecuzione sull'host.
- **Causa:** il piano non cita quelle sezioni di `AGENTS.md`.
- **Soluzione (D11):** estendere la scheda con le tre voci. Ogni comando nuovo gira solo in Kiri, con un test che
  lascia un segno. Ogni intervallo di versione ha la sua riga `VERSION_RULES` e la sua riga nel registro.
- **Priorità:** P1. Le regole sono vincolanti.
- **Fonti:** critic §6, D11.

#### PRB-28 · Severità letta da un solo campo interno di GHSA — P2 · fonti e ingestione
- **File:** `daodan/security/sources.py:51`.
- **Osservato:** si legge solo `database_specific.severity`, che GitHub dichiara «intended for internal use only …
  subject to change without notice». PyPI: 14.900 righe senza severità e 4.930 con il solo `severity` CVSS di primo
  livello, su 31.810. crates.io: 1.015 senza e 607 con il solo CVSS di primo livello. EEF: 506 record con `severity`
  di primo livello, 123 con il campo letto. JLSEC: 2.787 di primo livello, 0 nel campo letto. Il `database_specific`
  dei record Go non ha severità.
- **Impatto:** niente ordinamento né filtro per gravità per PYSEC, RUSTSEC, MAL, GO ed EEF. Lettura fragile.
- **Causa:** si legge la convenzione GHSA invece del campo dello schema.
- **Soluzione:** conservare `severity[]` (tipo e vettore) così com'è. Un punteggio numerico, se serve, con una
  libreria CVSS mantenuta (quale: non accertato). L'etichetta GHSA resta secondaria.
- **Priorità:** P2. UX e triage, nessun verdetto sbagliato.
- **Fonti:** C1-08 (confermato P2; numeri crates corretti da c1-verify), r1 P2-1, r3 P2-2, r5 P2-1, d1 §7.7. Fusi.

#### PRB-29 · Go richiederà `review_status` e `custom_ranges` — P2 (P1 nella modifica che abilita Go) · fonti e ingestione
- **File:** `daodan/core/ecosystems.py:28` (Go senza `osv`); `daodan/security/sources.py:52-56`.
- **Osservato:** 3.605 record GO `UNREVIEWED` e 662 con `ecosystem_specific.custom_ranges` (pseudo-versioni). GHSA
  può usare `last_known_affected_version_range` al posto degli eventi (r1-verify 7). Lo schema SQLite di d1 non aveva un
  campo per nessuno dei due: il §9.9 li aggiunge.
- **Impatto all'abilitazione:** alcune pseudo-versioni non verrebbero confrontate. Un record automatico peserebbe
  come uno revisionato.
- **Causa:** il payload conserva solo i campi delle fonti di oggi.
- **Soluzione:** `review_status` come dato del finding («non revisionato»). Le pseudo-versioni con la semantica
  ufficiale dei moduli Go in `versions.py` (`golang.org/x/mod/semver` o `go list -m` nel container, al passo
  proprietario), mai nel passo 9. Campi per `custom_ranges` e `last_known_affected_version_range` nello schema v2.
- **Priorità:** P2, P1 nella modifica che abilita Go.
- **Fonti:** r1 P2-3, critic §4.3, §5.2.

#### PRB-30 · Integrità a monte non verificata — P2 · fonti e ingestione
- **File:** `daodan/security/catalog.py:150-160`, `daodan/security/transport.py`.
- **Osservato:** gli archivi OSV su GCS non sono firmati (assenza formale non accertata). Le firme OpenPGP esistono
  per i CSAF di Red Hat (`.asc` a 200, chiave `77E79ABE…EAC4`), SUSE (`.asc`, `.sha256`, `.sha512`) e Siemens. Per
  MSRC la firma per documento è non accertata: il `.asc` reindirizza (301), il `.sha512` esiste. GCS espone
  `x-goog-hash: md5`, che Daodan non confronta.
- **Impatto:** la firma Ed25519 di Daodan garantisce la replica, non l'origine.
- **Causa:** le fonti attive non firmano. Le fonti firmate non sono ancora usate.
- **Soluzione:** quando le fonti CSAF entrano, verificare la firma con la chiave del `provider-metadata.json`
  fissata. Per OSV confrontare `x-goog-hash` con i byte scaricati, senza parsing.
- **Priorità:** P2 per le firme CSAF, P3 per il controllo md5.
- **Fonti:** r2 P2-4 (corretto da r2-verify A1 e 21), r1 P3-4 (P3), critic §3. Fusi.

#### PRB-31 · Manca la decisione scritta di non usare NVD per decidere «affected» — P2 · fonti e ingestione
- **Dove:** fonte non in uso; decisione da scrivere nell'ADR delle fonti.
- **Osservato:** dal 2026-04-15 NVD arricchisce in via prioritaria KEV, software federale ed EO 14028. Gli arretrati
  precedenti al 2026-03-01 sono «Not Scheduled» e risultano `Deferred`. Il `.meta` del feed `modified` era fermo al
  2026-12-10 alle 20:13 UTC del 2026-12-13. Il notice è chiesto («are asked to display»), non imposto come licenza.
- **Impatto:** usare NVD o CPE per la corrispondenza darebbe falsi negativi silenziosi.
- **Causa:** politica NIST (Scope of Coverage).
- **Soluzione:** NVD al più come arricchimento CVSS con il notice. La corrispondenza resta su OSV e sui CSAF dei
  manutentori.
- **Priorità:** P2 (decisione di progetto).
- **Fonti:** r2 P2-3, r2-verify 1-4.

#### PRB-32 · Termini EPSS per un mirror a pagamento non accertati — P2 · fonti e ingestione
- **File:** `daodan/security/sources.py:24`, `daodan/security/NOTICE.txt:15-17`.
- **Osservato:** i FIRST Services Terms concedono una licenza non esclusiva, non trasferibile, revocabile e limitata,
  per scopi di sicurezza. Sull'uso commerciale tacciono. La FAQ chiede l'attribuzione. L'API non va usata per tenere
  in sincronia una copia locale: Daodan usa il CSV, il canale giusto. `docs/architecture/services/security.md:291-293`
  segnala già il punto.
- **Impatto:** rischio legale dell'offerta commerciale del servizio.
- **Soluzione:** chiedere un permesso scritto a FIRST prima di un'offerta a pagamento che includa EPSS.
- **Priorità:** P2.
- **Fonti:** r1 P2-4, r2-verify 9-11.

#### PRB-33 · Fine supporto delle distribuzioni mai segnalata — P2 · fonti e ingestione
- **File:** `daodan/security/sources.py:72-79`.
- **Osservato:** i cicli di endoflife.date si filtrano per prefissi PURL scritti a mano. Per Debian endoflife.date
  dà solo identificativi CPE. Su 490 prodotti, 211 hanno almeno un PURL.
- **Impatto:** la fine supporto di Debian, Ubuntu, Alpine e RHEL non viene mai segnalata. I prefissi duplicano il
  registro.
- **Soluzione:** ricavare i prefissi dal registro e aggiungere la selezione per CPE della distribuzione, indicata
  dal produttore.
- **Priorità:** P2.
- **Fonti:** r2 P2-1, r2-verify 24, c1-verify (490/211).

#### PRB-34 · PURL e chiave di confronto costruiti a mano per tre ecosistemi — P2 · fonti e ingestione
- **File:** `daodan/security/scan.py:117` (`f"pkg:{type}/{quote(name)}"`); `daodan/security/sources.py:74-75`
  (filtro `pkg:generic/`, `npm/`, `pypi/`, `cargo/`); `daodan/core/ecosystems.py:63-65` (`key` normalizza solo PyPI).
- **Osservato:** corretto per i tre tipi di oggi (endoflife.date usa `pkg:npm/%40angular/core`, uguale a
  `quote("@angular/core")`). Non si generalizza: Maven richiede `namespace/name` da `groupId:artifactId` (oggi
  uscirebbe `g%3Aa`). golang e swift hanno un namespace, deb, rpm e apk vendor e qualificatori. NuGet è
  «case-preserving, but case-insensitive». Composer va in minuscolo. Per Go l'identità di confronto è il percorso
  del modulo come lo scrive OSV; il PURL serve solo all'esportazione (r4-verify C5).
- **Impatto:** un ecosistema nuovo non riceverebbe i cicli senza toccare due punti del passo 9. Doppioni NuGet e
  Composer per maiuscole.
- **Soluzione:** `ecosystems.purl(eco, name, version, qualifiers)` con la regola di divisione nel registro. La
  codifica usa `packageurl-python` 0.17.6 (MIT), non la sua normalizzazione dei nomi, che abbassa npm, non segue
  PEP 503 e tratta `"cpan"` come sottostringa. `name_key` per ecosistema: casefold per NuGet, minuscolo per Composer,
  `packaging.utils.canonicalize_name` per PyPI. Il filtro dei cicli deriva dai tipi del registro.
- **Priorità:** P2, prerequisito di Maven e NuGet.
- **Fonti:** r3 P2-1, r4 E12, C1-12 (prefissi PURL dei cicli). Fusi.

#### PRB-35 · Ogni nuovo ETag riscarica e riscrive l'intera fonte — P2 · catalogo e distribuzione
- **File:** `daodan/security/catalog.py:134-160`, `daodan/security/distribution.py:76-80`.
- **Osservato:** `DELETE` più `INSERT` di tutte le righe di una fonte per ogni generazione dell'archivio: circa
  234.366 per npm. L'archivio npm cambia di continuo (`last-modified` 18:33 GMT, righe di `npm/modified_id.csv` alle
  18:30 del 2026-12-13), quindi ogni ciclo riscarica 224 MB. Il publisher ricomprime e ogni client riscarica il
  bundle intero.
- **Impatto:** banda, CPU, crescita del WAL, latenza. Il costo cresce con ogni ecosistema.
- **Causa:** nessun aggiornamento incrementale.
- **Soluzione:** dopo il primo `all.zip`, usare `<ecosistema>/modified_id.csv` e scaricare solo i record modificati
  (`<eco>/<id>.json`), con upsert per `(feed, id)` (serve una colonna `id` con indice). Un `all.zip` completo al giorno
  per riconciliare. Bundle delta per generazione verso i client. Limiti di frequenza di `api.osv.dev` e del bucket:
  non accertati.
- **Priorità:** P2. Prestazioni e risorse, non correttezza.
- **Fonti:** C1-07 (confermato P2).

#### PRB-36 · Validazione dell'edizione costosa e serializzata — P2 · catalogo e distribuzione
- **File:** `daodan/security/catalog.py:95-124`.
- **Osservato:** `_validate` esegue `quick_check` e un `GROUP BY` sull'intero database dentro il lock globale
  `_gate`. Un conteggio incoerente solleva per tutta l'edizione. `_analyze` ricade su `report(None)`: ogni
  ecosistema diventa `unavailable`.
- **Impatto:** un solo feed incoerente spegne il controllo di tutti.
- **Soluzione:** registrare al commit conteggio e digest per fonte. `quick_check` solo in `verify` o dopo un errore
  SQLite. Lock per percorso. Un feed incoerente diventa `missing_feed` solo per il suo ecosistema.
- **Priorità:** P2.
- **Fonti:** C1-14 (confermato P2).

#### PRB-37 · Schema SQLite senza versione — P2 · catalogo e distribuzione
- **File:** `daodan/security/catalog.py:20-29,69-74,143-144`.
- **Osservato:** nessun `PRAGMA user_version`. `CREATE TABLE IF NOT EXISTS` non aggiunge colonne a un catalogo
  esistente. L'`INSERT` posizionale (`:144`) si rompe alla prima colonna nuova. Il payload è JSON opaco.
- **Impatto:** migrazioni non governate proprio quando l'estensione aggiunge colonne (`rejected`, `id`, release).
- **Soluzione:** `PRAGMA user_version` con migrazioni esplicite, `INSERT` con colonne nominate, rimozione
  dell'euristica legacy. Lo schema v2 (§9.9) ha una chiave primaria anche su `affected` e i campi di PRB-29.
- **Priorità:** P2.
- **Fonti:** C1-16 (confermato P2), A-8, critic §4.3. Fusi.

#### PRB-38 · Il ricontrollo dipende da `technologies.json` fresco; nessun inventario neutro persistito — P2 · catalogo e distribuzione
- **File:** `daodan/security/scan.py:229-231`; `daodan/core/technologies.py:42,95,428-442`;
  `daodan/core/stack_recognition.py:527`; `daodan/core/pipeline/__init__.py:123-128`.
- **Osservato:** `snapshot()` richiede `technologies.state == "fresh"`, che dipende da `stack_recognition.fresh`
  (digest del registro dei servizi) e da `MATCHER_VERSION`. Un'eccezione di `technologies.ensure` viene solo
  registrata. Il messaggio resta onesto. Un'edizione nuova del catalogo da sola non invalida nulla; un aggiornamento
  di Daodan che tocca il registro sì.
- **Impatto:** un guasto della proiezione delle tecnologie spegne l'intero controllo, compresi `node_*`,
  `package_graphs` e i riferimenti, che sono validi. Dopo un aggiornamento di Daodan non si può ricontrollare uno
  snapshot salvato con un'edizione nuova.
- **Causa:** il legame di freschezza riguarda il riconoscimento dei framework, non i soli fatti sulle dipendenze.
- **Soluzione:** legare il passo 9 ai fatti sulle dipendenze (`premap.binding_matches` più un digest delle facet
  `packages`, `package_graphs`, `node_*`, `toolchains` e della proiezione dei moduli). Se la proiezione non è fresca,
  verdetto sui fatti del pre-map con la lacuna `module_projection_unavailable`. d1 propone un file nuovo
  `dependencies.json`. «Usa il modello più piccolo» chiede di confrontarlo prima con l'alternativa minima: una
  sezione `dependencies` con digest proprio dentro `technologies.json`, o il contratto unico di evidenza di c3 §8.1.
  Il confronto è al §8.5: vince la proiezione nei record esistenti più la sezione d'inventario del rapporto (opzione B).
- **Priorità:** P2. Resilienza, senza un verdetto fuorviante (c3-verify). Il P1 di A-10 è superato dalla verifica.
- **Fonti:** c3 P1-02 (parziale, P2), A-10 (P1), critic §6. Fusi.

#### PRB-39 · Avvisi validi marcati «non confrontabili» — P2 · matcher e verdetto
- **File:** `daodan/security/matching.py:29-30,41-49,60-61`.
- **Osservato (PyPI, replica indipendente del 2026-12-13):** 25 intervalli sollevano «OSV interval without
  introduction» per un `fixed` ridondante. 214 righe hanno una versione esplicita non PEP 440 che rende l'avviso non
  confrontabile per ogni versione. 42 intervalli hanno eventi non analizzabili.
- **Impatto:** `uncomparable_advisories` e `partial` spuri. Nessun falso negativo.
- **Causa:** la macchina a stati solleva dove lo pseudocodice OSV ignora. Una versione esplicita illeggibile vale
  come incertezza anche quando la versione corrente è leggibile.
- **Soluzione:** matcher scritto alla lettera dello pseudocodice dello schema: ignorare `fixed`, `limit` e
  `last_affected` a intervallo chiuso; ignorare le versioni esplicite illeggibili quando la corrente è leggibile,
  contandole come qualità del dato (`record_quality`). Test con questi casi.
- **Priorità:** P2. Precisione dello stato.
- **Fonti:** C1-09 (confermato P2), d1 §7.2 V-3. Fusi.

#### PRB-40 · Lo stato `partial` perde valore di segnale — P2 · matcher e verdetto
- **File:** `daodan/security/scan.py:100-109,161-169`; `daodan/security/inventory.py:143-146`.
- **Osservato:** basta una qualunque delle sei fonti di `FEEDS` non `ready` (crates per un progetto solo npm, EPSS
  orario, cicli) o `no_resolved_packages` per avere `partial` ed exit 2. Ogni toolchain dichiarata e ogni immagine
  diventano `unsupported_ecosystem`, quindi `partial`. La scelta è documentata
  (`docs/architecture/services/security.md:187-200`, «This makes coverage partial»).
- **Impatto:** `partial` diventa la norma. Una CI non distingue una lacuna vera.
- **Causa:** aggregazione su tutte le fonti e su tutte le lacune.
- **Soluzione:** lo stato considera solo i feed degli ecosistemi presenti nell'inventario e le lacune degli
  ecosistemi del catalogo. KEV, EPSS e cicli hanno uno stato `enrichment` separato. `unsupported` si conta a parte
  ed è sempre visibile. Nessuna lacuna per un inventario vuoto se i lettori non riportano errori.
- **Priorità:** P2. UX di un verdetto conservativo, mai rassicurante.
- **Fonti:** C1-10 (confermato P2), A-11, c3 P2-04 (parziale: proposta di UX), c4 P2-2 (`scan.py:168`). Fusi.

#### PRB-41 · I fallimenti dei lettori contano solo se il lettore è elencato a mano — P2 · matcher e verdetto
- **File:** `daodan/security/coverage.py:5-11`.
- **Osservato:** gli insiemi dei lettori e delle cause sono scritti a mano. Il fallimento di un lettore nuovo non
  rende parziale il risultato se nessuno lo aggiunge. Che oggi siano tutti elencati non è stato ricontrollato.
- **Impatto:** a ogni lettore nuovo, rischio di un `ready` con un lettore fallito.
- **Soluzione:** il produttore dichiara `hides_dependencies` o `inventory=True` nella sua classe del pre-map.
  `coverage` non tiene elenchi.
- **Priorità:** P2.
- **Fonti:** C1-13 (confermato P2), A-5. Fusi.

#### PRB-42 · Rami per tecnologia nel rapporto — P2 · matcher e verdetto
- **File:** `daodan/security/scan.py:133-160`, `daodan/security/inventory.py:10`.
- **Osservato:** casi dedicati ai dist-tag npm e ai cicli di `node` e `python`.
- **Impatto:** contro «un ecosistema già coperto si riusa senza toccare il passo 9».
- **Soluzione:** i produttori registrano osservazioni generiche (`requested_tag`, `resolved`, `available`,
  `observed_at`) per ogni gestore con tag. I cicli si cercano per PURL dal registro per ogni componente e toolchain
  con schema noto.
- **Priorità:** P2.
- **Fonti:** C1-19 (confermato P2), A-5. Fusi.

#### PRB-43 · Cicli di supporto delle toolchain limitati e senza canale — P2 · matcher e verdetto
- **File:** `daodan/security/scan.py:146-160`.
- **Osservato:** solo `pkg:generic/node` e `pkg:generic/python`, solo con release a tre parti. `node 20` e
  `python 3.12` (serie) vengono saltati. bun, deno, go, java e dotnet sono ignorati. Il canale non conta:
  endoflife.date offre per Python anche `pkg:deb/ubuntu/python3.12`, `pkg:rpm/fedora/python3.12` e
  `pkg:docker/library/python`, con cicli e correzioni diversi da quelli a monte.
- **Impatto:** fine supporto non segnalata per le toolchain dichiarate come serie. Cicli a monte applicati a un
  interprete di distribuzione.
- **Soluzione:** usare la toolchain installata registrata da Kiri (`DAODAN-VERSION`,
  `daodan/core/preparation/node.py:309-320`; che arrivi nei fatti è non accertato) con il suo canale (mise, APT,
  immagine) e il PURL relativo. `generic` solo per il canale a monte. `in_cycle` per gli schemi supportati.
- **Priorità:** P2.
- **Fonti:** r3 P2-3 (P2), V-17 (confermato P3). Fusi.

#### PRB-44 · Il campo versione non porta il suo ruolo — P2 (P1 con un produttore di minimi) · motore delle versioni
- **File:** `daodan/security/inventory.py:197-217` (`:199`: `requested = site["kind"] in ("declared", "toolchain")`);
  `daodan/core/versions.py:28-37,218-230`; `daodan/core/premap/go.py:143-166`; `daodan/core/premap/vcpkg.py:26-33`.
- **Osservato:** il ruolo si deduce dal tipo di prova. Minimi, richieste, tag e release condividono `version`. Go
  registra i `require` come versioni dichiarate. vcpkg registra `version>=` come versione. `go` è sia toolchain sia
  ecosistema di moduli. I ruoli di c2 §7.4 non erano riconciliati con i `kind` e i campi del modello d1: la tabella di riconciliazione è nel §9.2.
- **Impatto:** un lettore nuovo può introdurre un minimo come release e ottenere un `checked` sbagliato. Rischio di
  confondere `go1.22` con `v1.22.0`.
- **Causa:** nessun campo `role`.
- **Soluzione:** ruolo scritto dal lettore proprietario, secondo la riconciliazione del §9.2: i ruoli di selezione
  diventano `kind` (`locked`, `resolved`, `installed`, `available`), le richieste portano `kind=requested` con
  `role` (`minimum`, `pinned`, `override`, `toolchain`); `advisory_range` e `fixed` appartengono ai record. Il passo
  9 confronta solo `installed`, `locked` e `resolved`. `used` mai (D6). Nomi distinti per toolchain e modulo, o un parametro di ruolo.
- **Priorità:** P2 (c2-verify per V-14). P1 nella modifica che aggiunge un produttore con minimi (Go, vcpkg). Il P1
  di d1 §7.2 V-6 è superato dalla verifica.
- **Fonti:** V-14 (confermato P2), r4 E11 (P2), V-05 (parte sui minimi), d1 §7.2 V-6, critic §4.3. Fusi.

#### PRB-45 · Cargo e PEP 440 senza parità con gli strumenti ufficiali — P2 · motore delle versioni
- **File:** `daodan/core/versions.py:130-173`, `tests/test_versions.py:7-23` (22 casi, non 25).
- **Osservato:** le richieste Cargo sono tradotte in node-semver e provate solo con esempi. Nessun differenziale PEP
  440 o uv. Il ripiego Poetry su un file pip è di fatto irraggiungibile: il lettore dei requirements scrive
  `str(req.specifier)`, sempre PEP 440 (`daodan/core/premap/requirements.py:303`), e Pipfile ha solo `*`, con lo
  stesso significato.
- **Impatto:** divergenze non osservabili, per esempio sulle prerelease del crate `semver` di Cargo.
- **Soluzione:** dialetto esplicito (`pep440` o `poetry`) scritto dal lettore dove serve. Differenziali Cargo e PEP
  440 su Modal.
- **Priorità:** P2.
- **Fonti:** V-09 (in parte, P2).

#### PRB-46 · Port node-semver senza parità eseguita su develop — P2 · motore delle versioni
- **File:** `daodan/core/versions.py:224-229` (il motivo del port sta accanto al codice, `:225`); `pyproject.toml:13`
  (`node-semver==0.9.2`); `tests/test_versions.py:114-144`; `.github/verify.json:18`.
- **Osservato:** il giudice ufficiale (npm `semver`) si usa solo in Kiri. Il differenziale (394 richieste × 384
  release) è `security_integration` e Verify lo esclude.
- **Impatto:** un aggiornamento del port o di npm può cambiare i «possibili» senza che nessuno lo veda.
- **Soluzione:** eseguire il differenziale su Modal a ogni aggiornamento di `node-semver` o del Node fissato. Una
  riga in `docs/upstream-gaps.md` è una proposta, non un obbligo (c2-verify).
- **Priorità:** P2.
- **Fonti:** V-10 (in parte, P2).

#### PRB-47 · L'evidenza osservata perde provenienza, identità e versione — P2 · identità ed evidenza
- **File:** `daodan/core/engine_pass.py:259-265,299`; `daodan/core/dynamic/jvm.py:143-144`;
  `daodan/core/dynamic/dotnet.py:97-100`; `daodan/core/dynamic/javascript.py:132-135`;
  `daodan/core/dynamic/go.py:54-56`; `daodan/core/dynamic/callgrind.py:206-211`; `daodan/core/dynamic/python.py:94-95`.
- **Osservato:** gli archi `observed` entrano nei riferimenti con `source` uguale all'engine dell'indice, e
  `setdefault` tiene il primo sito per identità, nascondendo l'altra provenienza. JVM usa il package Java come nome
  Maven, .NET l'assembly come package id, JavaScript il manager `node` per i builtin. Go, JVM, .NET e callgrind (anche
  per `cargo`, che ha un catalogo) danno `version: None`. Python ricava distribuzione e versione con
  `importlib.metadata` (`PyYAML`, non `yaml`): il modulo di primo livello è solo il ripiego per il codice `other`,
  senza versione (c3-verify).
- **Impatto:** non si distingue l'indice dall'esecuzione. Rumore `unsupported` e `unresolved` fuori dal catalogo.
  Ecosistemi `node`, `jdk`, `rust` e `system` tengono lo stato `partial` per sempre. «Usato» non si lega a una
  release.
- **Soluzione:** portare `resolver` e `confidence` e chiamare `observed` l'evidenza osservata. Dal passo 7 si
  accettano solo coordinate con una versione o uguali a un componente già identificato, altrimenti
  `observed_identity_unresolved`. `node`, `jdk` e `python-stdlib` sono toolchain. Versioni dove il runtime le
  conosce (`debug.ReadBuildInfo`, `Implementation-Version` o percorso del JAR, `AssemblyVersion` e percorso NuGet),
  altrimenti una lacuna dichiarata.
- **Priorità:** P2. Oggi rumore, non verdetti sbagliati (c3-verify).
- **Fonti:** c3 P1-07 (parziale, P2), V-15 (confermato P2, più callgrind). Fusi.

#### PRB-48 · La qualità dell'evidenza non distingue lock, risoluzione e installato — P2 · identità ed evidenza
- **File:** `daodan/core/technologies.py:183-199`; `daodan/core/premap/cmake.py:525-548`; `daodan/core/premap/uv_pip.py`.
- **Osservato:** `poetry show` (lock), `uv pip compile` (risoluzione con i registri aperti), `cargo metadata --locked`
  (lock) e `vcpkg list` (installato) diventano tutti `resolved`. Le prove `locked` e `installed` di npm non portano
  strumento e versione.
- **Impatto:** chi legge non sa se la versione è quella del lock, quella che pip sceglierebbe oggi o quella presente.
- **Soluzione:** `basis: lock | resolution | installed` per grafo, scritto dalla sorgente, e `producer: tool@version`
  per sito (`premap.join` lo conosce già in `sources`).
- **Priorità:** P2.
- **Fonti:** c3 P2-03 (confermato P2).

#### PRB-49 · Nessun riepilogo dei livelli di evidenza raccolti — P2 · identità ed evidenza
- **File:** `daodan/security/scan.py:165-171`; `daodan/core/engine_pass.py:283-284`.
- **Osservato:** senza store `indexed_dependencies` restituisce `(None, [], False)` e non nasce alcuna lacuna.
- **Impatto:** un `ready` su soli lock npm è corretto, ma la persona non sa che mancano installati e riferimenti.
- **Soluzione:** `evidence: {declared, locked, resolved, installed, referenced, observed}` con lo stato di ogni
  produttore (eseguito, non eseguito, fallito) da `premap.sources`, dagli stati per linguaggio dello store e
  dall'esito del passo 7. Lacuna `evidence_not_collected`.
- **Priorità:** P2.
- **Fonti:** c3 P2-08 (confermato P2).

#### PRB-50 · I lock di pnpm, Yarn e Bun non diventano evidenza `locked` — P2 · identità ed evidenza
- **File:** `daodan/core/premap/npm_lock.py:90-121`.
- **Osservato:** solo `package-lock.json` e `npm-shrinkwrap.json` diventano `locked`.
- **Impatto:** pnpm, Yarn e Bun senza ripristino hanno solo richieste. Il controllo preventivo non ha coordinate.
- **Soluzione:** `pnpm list --lockfile-only --json --depth Infinity`; il parser Yarn già eseguito; `bun.lock` (testo
  di default da Bun 1.2; «JSONC»: non accertato). Prova `locked` con il produttore. Riga `VERSION_RULES` per Bun.
- **Priorità:** P2.
- **Fonti:** r4 E10 (P2), critic §5.2.

#### PRB-51 · Nessuna risoluzione per Dart, Swift, Elixir/Erlang, Haskell, Julia, R e OCaml — P2 · identità ed evidenza
- **File:** `daodan/core/build_units.py:701-712,836-840,865-877`; `daodan/core/preparation/__init__.py:292-299` (`RESTORES` solo per JVM, Node, Python, Go, .NET, Cargo).
- **Osservato:** solo dichiarazioni, spesso senza versione. `_julia` tiene i soli nomi. Cabal e dune registrano solo
  una lacuna. SwiftURL, Hackage, CRAN e opam hanno un feed OSV ma nessuna task di abilitazione.
- **Impatto:** anche con il feed abilitato i componenti resterebbero `unresolved_version` o
  `declarations_without_resolution`.
- **Soluzione:** per ogni ecosistema, il lettore del lock o il comando ufficiale nel passo proprietario (`mix.lock`,
  `rebar.lock`, `pubspec.lock`, `Package.resolved`, `Manifest.toml`, `plan.json` o `stack.yaml.lock`, `renv.lock` con
  `renv::lockfile_read`, il lock o l'export dello switch opam). L'abilitazione del feed (prefissi `EEF`, `GHSA`,
  `HSEC`, `JLSEC`, `RSEC`, `OSEC`) è una task legata a quella del produttore. Il passo 9 non cambia, salvo registro e
  schema.
- **Priorità:** P2 (D4). r5 dava P1 a Hex, Pub, Swift e Julia: un feed senza release produce solo righe incerte.
- **Fonti:** r5 P1-4, critic §2, §5.2.

#### PRB-52 · Identità Julia senza UUID — P2 (P1 nella modifica che abilita Julia) · identità ed evidenza
- **File:** `daodan/core/build_units.py:836-840`; `daodan/security/sources.py:52` (`key(eco, package["name"])`).
- **Osservato:** si tengono le chiavi di `[deps]` e si perdono gli UUID. Pkg distingue i pacchetti per UUID («the
  name alone is not enough to identify a package»). Tutti i 3.634 PURL Julia di OSV hanno `?uuid=`.
- **Impatto:** un pacchetto omonimo di un registro privato verrebbe confrontato con un avviso del registro General.
- **Soluzione:** il lettore di `Manifest.toml` registra `uuid` come qualificatore d'identità generico
  (`identity_qualifiers`, nessun `if` per Julia). Il catalogo conserva il PURL dell'avviso e il confronto chiede lo
  stesso UUID.
- **Priorità:** P2, P1 nella modifica che abilita Julia.
- **Fonti:** r5 P1-6, d1 I-4. Fusi.

#### PRB-53 · vcpkg: operatore, `port-version`, schema, triplet e provenienza persi — P2 · identità ed evidenza
- **File:** `daodan/core/premap/vcpkg.py:18-33`; `daodan/core/premap/cmake.py:60` (`--triplet=x64-linux`), `:521-548`.
- **Osservato:** `version>=` e l'override finiscono entrambi in `version`. Il `port-version` dell'override è ignorato.
  Lo schema non viene registrato. La risoluzione codifica `versione#porta` in una stringa e l'albero installato
  risulta `resolved`. Triplet fisso. Nessuna baseline, feature, registro od overlay. `vcpkg.spdx.json` dà una
  sorgente dedotta in modo euristico dal portfile e i checksum dei file del port, non della sorgente (r5-verify 14).
- **Impatto:** oggi nessuno (archivio OSV vcpkg a 404). Domani un minimo letto come pin e confronti tra schemi che
  vcpkg vieta.
- **Soluzione:** `role` (`minimum`, `pinned`), `scheme` e `port_version` separati. PURL `vcpkg` con
  `port_version`, `repository_revision`, `triplet` e `vcs_url`. `basis: installed`, triplet e baseline registrati. La
  sorgente SPDX entra come provenienza dedotta.
- **Priorità:** P2 (c2-verify: latente). P1 quando vcpkg avrà un feed.
- **Fonti:** V-04 (confermato, P2 invece di P1), r5 P2-3 (P2). Fusi.

#### PRB-54 · Identità Conan incompleta — P2 · identità ed evidenza
- **File:** `daodan/core/premap/cmake.py:551-573` (`:565`: `rest.partition("#")[0]`).
- **Osservato:** da `conan graph info` restano `name`, `version` e `context`. Si perdono `user`, `channel`, `rrev`,
  `package_id`, `prev` e il remote.
- **Impatto:** una ricetta privata `openssl/3.0.3@acme/stable` è indistinguibile da quella di ConanCenter. La
  revisione, che porta le patch della ricetta, è persa.
- **Soluzione:** conservare il `ref` completo e il remote. PURL `pkg:conan` con `user`, `channel`, `rrev`, `prev`.
- **Priorità:** P2. P1 se nasce un feed ConanCenter (`conan audit` è sperimentale dalla 2.14 e chiede registrazione e
  token; i termini sono non accertati).
- **Fonti:** r5 P2-2.

#### PRB-55 · Prove native di CMake e Meson non raccolte — P2 · identità ed evidenza
- **File:** `daodan/core/premap/meson.py:39-40` (`--targets`, `--projectinfo`, `--tests`; `--wrap-mode nodownload`); `daodan/core/premap/cmake.py:437`.
- **Osservato:** Meson non usa `--dependencies` e ignora i sottoprogetti. CMake non conserva `link.commandFragments`
  (ruolo `libraries`). Da CMake 4.1 il file API offre `configureLog` v1 e il configure log registra eventi
  `find_package-v1` con nome, richiesta e versione trovata (r5-verify 18).
- **Impatto:** librerie trovate da pkg-config o `find_package`, e la loro versione, non arrivano all'inventario. Non si
  sa quali `.a` e `.so` sono collegati né da dove vengono.
- **Soluzione:** `meson introspect --dependencies`; i wrap come dichiarazioni (nome e `wrapdb_version`). CMake ≥ 4.1:
  `configureLog` con `find_package-v1`, più i frammenti `libraries`. Kiri traduce ogni percorso nel proprietario
  (`dpkg -S`, albero `vcpkg_installed`, cache Conan) e produce un fatto `linked_libraries`. Versione di CMake nel
  container da verificare. Riga `VERSION_RULES` per CMake 4.1.
- **Priorità:** P2.
- **Fonti:** r5 P2-4, r5 P2-5 (corretto da r5-verify 18). Fusi.

#### PRB-56 · Identità SwiftPM per nome invece che per URL — P2 · identità ed evidenza
- **File:** `daodan/core/premap/renovate.py:1120` (`dep.get("depName") or dep.get("packageName")`).
- **Osservato:** per il manager `swift` si usa `depName`. L'identità OSV `SwiftURL` è l'URL senza schema. Che cosa
  contenga `depName` per `swift` nella 44.239.1 è non accertato.
- **Impatto:** nessun confronto possibile, o un confronto sul nome breve.
- **Soluzione:** per gli ecosistemi con identità URL (SwiftURL, Carthage, Zig, GIT) il lettore registra l'URL
  normalizzato da `location` di `Package.resolved`.
- **Priorità:** P2.
- **Fonti:** r5 P2-7.

#### PRB-57 · Registro con namespace mancanti o duplicati — P2 · identità ed evidenza
- **File:** `daodan/core/ecosystems.py:21-49` (in particolare `:46-48`).
- **Osservato:** mancano `cocoapods`, `carthage`, `luarocks`, `cpan`, `nimble`, `shards`, `elm`, `unity`, `zig`,
  `bioconductor` e `otp`. `hex` ha solo l'alias `mix` (non `rebar`, `rebar3`, `gleam`). `purl` è valorizzato solo per
  npm, pypi e crates. I namespace di sistema sono duplicati per gestore (`apt`, `apt-get`, `dpkg`; `dnf`, `yum`,
  `zypper`) e senza PURL. Nell'indice ufficiale i tipi `brew`, `alpm`, `opam`, `luarocks`, `vcpkg`, `bazel` e `otp`
  esistono. `helm`, `bioconductor` e `githubactions` no (D7).
- **Impatto:** categorie e PURL sbagliati o assenti. `bioconductor` rischia di finire su `cran` (stessi nomi R, fonti
  diverse).
- **Soluzione:** righe senza `osv` per ogni gestore (categoria, alias, PURL). Identità per formato con la
  distribuzione come qualificatore: `deb` (alias `apt`, `apt-get`, `dpkg`), `rpm` (alias `dnf`, `yum`, `zypper`,
  `microdnf`), `apk`, `alpm` (alias `pacman`), `homebrew` (PURL `brew`), `oci` (alias `docker`), `github` per le
  azioni. `bioconductor` separato da `cran`. WinGet, Chocolatey e Scoop senza tipo PURL: `no_purl_type`.
- **Priorità:** P2.
- **Fonti:** r5 P2-6, r6 P2-C (corretto da r6-verify 2), critic §2. Fusi.

#### PRB-58 · Le immagini dei manifest resi non entrano nell'inventario — P2 · identità ed evidenza
- **File:** `daodan/core/premap/profiles.py:119-121,169,566,597`; `daodan/security/inventory.py:141`.
- **Osservato:** le immagini stanno in `profiles[].config.images`. Il passo 9 legge `services`,
  `configured_services` e `docker_builds`, non `profiles`. Una proiezione da altri percorsi è non accertata.
- **Impatto:** immagini di Helm, Kustomize e Skaffold invisibili (nessun feed per le immagini: danno di visibilità).
- **Soluzione:** il passo 4 espone le immagini rese come `packages` (`ecosystem: docker`, nome, riferimento,
  `declared_in: <chart>#<profilo>`, `context: rendered`). Il passo 9 non cambia.
- **Priorità:** P2.
- **Fonti:** r6 P2-A.

#### PRB-59 · Il digest delle immagini non diventa identità — P2 · identità ed evidenza
- **File:** `daodan/core/docker_build.py:114,479,525`; `daodan/security/inventory.py:56-60,166-169`.
- **Osservato:** la versione del componente `docker` è il testo (`postgres:16`). Il digest che Kiri risolve per le
  build non arriva in un fatto letto dal passo 9. I digest `sha512` e `blake3` perdono il valore nel rapporto.
- **Impatto:** un tag mobile non identifica il contenuto. Nessun verdetto sbagliato oggi: le immagini non hanno
  avvisi propri.
- **Soluzione:** il passo che risolve registra `pkg:oci/<nome>@sha256:…?repository_url=…&tag=…` (per `oci` il
  namespace è vietato: r6-verify 4). Digest validato con la grammatica OCI. Il confronto avviene sull'inventario
  dell'immagine (pacchetti del sistema), mai sul nome dell'immagine.
- **Priorità:** P2. P3 per la sola visualizzazione dei digest non `sha256`.
- **Fonti:** r6 P2-B, r3 P3-1 (P3), d1 I-9. Fusi.

#### PRB-60 · Le richieste APT non dicono dove sono state soddisfatte — P2 · identità ed evidenza
- **File:** `daodan/core/preparation/system_packages.py:173-177`.
- **Osservato:** la riga ha solo `name`, `root` e `declared_in`. Il pacchetto viene installato in Kiri (Ubuntu
  noble) anche quando la CI del progetto gira su un'altra Ubuntu o su Debian.
- **Soluzione:** dopo l'installazione, la preparazione registra `dpkg-query` del pacchetto con `environment:
  kiri:…` e `requested_on` (per esempio `runs-on: ubuntu-22.04`, quando noto).
- **Priorità:** P2.
- **Fonti:** r6 P2-D.

#### PRB-61 · GitHub Actions: fonte disponibile, fatto e identità mancanti — P2 · identità ed evidenza
- **File:** `daodan/core/ecosystems.py:40`; `daodan/core/premap/renovate.py:1110`; `daodan/core/premap/__init__.py:247`.
- **Osservato:** OSV ha l'ecosistema `GitHub Actions` con record GHSA, ma 74 voci `affected` di 65 record non hanno
  PURL. Il tipo `pkg:githubactions` non esiste. `uses` si registra come scritto. Uno SHA non è confrontabile senza
  la mappa verso un tag; un tag si può spostare. GitHub raccomanda il lockfile `.github/workflows/actions.lock`
  (`gh actions-lock`), che registra il commit di ogni azione, anche transitiva, e «supersedes SHA pinning».
- **Impatto:** azioni con incidenti reali di supply chain fuori dal controllo.
- **Soluzione:** chiave di confronto uguale al nome OSV `owner/repo`; per l'export `pkg:github` (o `pkg:generic`).
  Il passo 3 registra `currentValue` e `currentDigest` di Renovate (presenza nell'estrazione locale: non accertata) e
  legge `actions.lock` (supporto di Renovate: non accertato). Il passo 9 confronta solo i tag SemVer (senza `v`); uno
  SHA senza tag noto è `floating_tag`. Nessuna rete nel passo 9.
- **Priorità:** P2.
- **Fonti:** r6 P2-E (corretto da r6-verify 5), critic §2.

#### PRB-62 · La proiezione dell'inventario vive nel consumatore — P2 · confine del passo 9
- **File:** `daodan/security/inventory.py:10,29-71,84-112,122-124,139-151`; `daodan/security/scan.py:201`;
  `daodan/core/technologies.py:349-374`.
- **Osservato:** l'inventario ricostruisce il legame lock npm → `package.json`, la radice Python `Path(path).parent`,
  `STDLIB` scritto a mano, l'estrazione delle immagini Docker. Ripete le esclusioni di `technologies.derive` con
  funzioni private (`stack_recognition._left_out`, `service_registry._is_excluded`,
  `technologies._resolved_libraries`) e usa `run_store._write_json_atomic`. `technologies` proietta già `pins` e
  `installed_libraries`, mentre `inventory` rilegge `node_declarations` e `node_installations` e toglie i doppioni
  con `locks`. Nessuna lettura di file: sono funzioni pure sui fatti. Due ADR del 2026-12-13 mettono l'inventario in
  `daodan/security/`.
- **Impatto:** un produttore nuovo può chiedere modifiche al passo 9. Due proiezioni dello stesso fatto possono
  divergere. L'inventario non è riusabile da App o SBOM senza passare dalla sicurezza.
- **Causa:** `technologies.derive` non pubblica le dipendenze che non attribuisce a un modulo.
- **Soluzione:** `technologies.derive` emette `unowned_dependencies` (o un modulo virtuale `workspace`) con le stesse
  forme di `libraries`; `inventory` legge solo quella lista e `_remaining` sparisce. In alternativa un modulo di
  proiezione nel nucleo, scelto col criterio del modello più piccolo (PRB-38). API pubbliche al posto delle funzioni
  private. `STDLIB` diventa `scope=stdlib` marcato dai produttori. Migrazione a comportamento invariato con
  `tests/test_security.py` come rete.
- **Priorità:** P2. Debito di progetto, non violazione del divieto di lettura (c1-verify).
- **Fonti:** C1-05 (parziale, P2), C1-20 (P3), c3 P2-02 (P2), c3 P3-01 (P3), A-5. Fusi.

#### PRB-63 · Il controllo preventivo non lascia traccia senza catalogo e ignora un feed `stale` — P2 · controllo preventivo
- **File:** `daodan/security/preflight.py:13-15` (catalogo assente → `None`), `:21-22` (solo `missing` solleva), `:37-40`.
- **Osservato:** senza catalogo nessuna lacuna. Con il feed npm `stale` si procede come se fosse aggiornato. Ogni
  altra eccezione dà `dependency_check_unavailable`.
- **Impatto:** pre-map e rapporto non dicono che il ripristino non era protetto. Il verdetto finale sarà
  `unavailable` o `partial`, quindi nessun esito rassicurante, ma si perde il legame «installazione avvenuta senza
  controllo».
- **Causa:** fail-open silenzioso, scelto per non bloccare l'analisi.
- **Soluzione (D1):** senza corrispondenza MAL, sempre una lacuna `dependency_check_unavailable` con la causa
  (`catalog_missing`, `feed_missing`, `feed_stale`, `uncomparable_record`); mai «verificato». Con una corrispondenza
  MAL su un feed `stale`, blocco più la lacuna `feed_stale`. Si riusano `catalog.status` e `availability`.
- **Priorità:** P2 (c3-verify). Il P1 di A-4 è superato dalla verifica.
- **Fonti:** c3 P1-06 (parziale, P2), A-4 (P1), critic §4.2. Fusi.

#### PRB-64 · Il passo 9 non gira dopo un guasto di `find_modules` o `link_calls` — P2 · pipeline
- **File:** `daodan/core/pipeline/__init__.py:609-624`.
- **Osservato:** un `StepFailed` fa `break`. Il ramo speciale vale solo per `AssembleGraph` (`:613-614`, `:621-623`).
  L'ADR nine-steps documenta questa eccezione (riga 35). `CheckDependencies.INPUTS` comprende `edges` (`:466`). Se
  il passo 4 fallisce, `technologies.ensure` non gira e il passo 9 direbbe solo `unavailable`.
- **Impatto:** dopo un'eccezione inattesa in `link_calls`, un pre-map valido non viene controllato. Il piano mostra il
  passo come non eseguito, e `daodan security scan` resta un rimedio.
- **Soluzione:** con il passo 9 selezionato, dopo un guasto di un passo successivo al 4, eseguire `CheckDependencies`
  prima di uscire o di rilanciare. Un test di pipeline per ramo (LAC-84).
- **Priorità:** P2 (c3-verify). Non contraddice l'ADR; il guadagno è limitato.
- **Fonti:** c3 P1-01 (parziale, P2).

#### PRB-65 · Nessuna copertura per ecosistema nel riepilogo — P2 · superfici
- **File:** `daodan/security/coverage.py:28-36`; `viewer/app/dependency-security.tsx:38-46`.
- **Osservato:** i conteggi sono globali. Il dato per ecosistema c'è: ogni componente ha `ecosystem` e `state`, le
  lacune `unsupported_ecosystem` e `missing_feed` portano l'ecosistema, la GUI raggruppa l'inventario per ecosistema
  dopo un ricontrollo, `daodan security ecosystems` elenca le fonti.
- **Impatto:** «12 non coperti» può essere un ecosistema o dieci.
- **Soluzione:** `coverage.by_ecosystem` (e per ambiente) calcolato dalle stesse righe. Nella GUI un grafico Sigrid
  per ecosistema (c4 §5); in CLI e MCP lo stesso campo.
- **Priorità:** P2. Manca l'aggregato, non la lacuna esplicita (c4-verify).
- **Fonti:** c4 P1-3 (parziale, P2).

#### PRB-66 · Nessun identificatore stabile e nessun diff — P2 · superfici
- **File:** `daodan/security/scan.py:35,165-171`; `viewer/app/security.ts:91,205`; `daodan/security/cli.py:12-25`.
- **Osservato:** la GUI usa l'indice dell'array. Il watch confronta il dizionario intero. Non c'è confronto tra
  salvato, ricontrollo e corsa precedente. Una chiave naturale esiste (`ecosystem`, `name`, `version`, `id`): diff e
  soppressioni non sono implementati, non impossibili.
- **Impatto:** non si può dire «2 avvisi nuovi, 1 risolto». Niente fingerprint SARIF stabile.
- **Soluzione:** `component_id` secondo D5 (PRB-14), `finding_id = component_id#avviso primario`, funzione pura
  `scan.diff(before, after)` per GUI, `scan --against FILE` e `--watch`.
- **Priorità:** P2, prerequisito di diff ed esportazioni.
- **Fonti:** c4 P1-4 (parziale, P2).

#### PRB-67 · Contratto `daodan/security/v1` non uniforme e senza versione reale — P2 · superfici
- **File:** `daodan/security/scan.py:124,165-176,206-207`; `daodan/core/snapshot.py:1406-1408`; `daodan/core/pipeline/__init__.py:472-474`.
- **Osservato:** le chiavi cambiano con lo stato (`_unavailable` ha solo `state`, `reason`, `tags`, `unresolved`,
  `findings`, `releases`). Nessun file di schema. `components` è entrato (commit `4f278c34`) senza cambiare versione.
  Mancano `generated_at`, l'edizione del catalogo e il `run_id` nella CLI. Esistono due `checked`: il riepilogo conta
  anche le ricerche su fonti `stale` (`checked += 1`, `:124`), `coverage.checked` conta solo lo stato `checked`; il
  log del passo usa il primo.
- **Impatto:** ogni consumatore si difende chiave per chiave (`viewer/app/security.ts:6-32`). È una delle cause di
  PRB-25.
- **Soluzione:** `daodan/security/v2` con tutte le chiavi sempre presenti, `generated_at`, `run_id`, `origin`,
  `catalog: {issued, feeds_digest}`. JSON Schema accanto a `scan.py`, provato su tutti gli stati (`ready`,
  `partial`, `unavailable`, `needs_refresh`) e usato per controllare il tipo TS. `checked` diventa `lookups` e
  `coverage.checked`. v1 resta leggibile per una release.
- **Priorità:** P2.
- **Fonti:** c4 P2-1 (confermato P2), c4 P3-3 (P3). Fusi.

#### PRB-68 · Codici d'uscita sovraccarichi — P2 · superfici
- **File:** `daodan/security/cli.py:72,123-125`.
- **Osservato:** `2` vale per copertura parziale, catalogo assente, eccezione ed errore di argomenti. Tag con
  finding, fine supporto e candidati non incidono.
- **Impatto:** una CI non distingue «Daodan rotto» da «fonte EPSS di ieri».
- **Soluzione:** restano `0`, `1`, `2`. Un'eccezione operativa diventa `3` (la collisione con argparse va
  documentata). `--fail-on {findings, malware, possible-malware, kev, eol, tags, partial}`. In uscita `exit: {code,
  reasons[]}`. Gli informativi non portano a 1 (PRB-01).
- **Priorità:** P2.
- **Fonti:** c4 P2-2 (confermato P2).

#### PRB-69 · Il watch è povero — P2 · superfici
- **File:** `daodan/security/cli.py:12-25,115-122`; `daodan/core/runtime.py:18-28`; `daodan/security/scan.py:183`; `daodan/core/engine_pass.py:276-306`.
- **Osservato:** intervallo fisso di 10 s, rapporto intero a ogni cambiamento, uscita sempre 0 (anche con
  `KeyboardInterrupt` e `SIGTERM`), `reason` di un'eccezione nell'identità, edge store riletto a ogni ciclo. Il costo
  su un monorepo è non accertato.
- **Soluzione:** `--interval` con minimo 10. Prima riga `snapshot`, poi righe `change` da `scan.diff`.
  `--exit-on-change`. Fatti in memoria finché `inputs_digest` e `premap_digest` non cambiano.
- **Priorità:** P2.
- **Fonti:** c4 P2-3 (confermato P2).

#### PRB-70 · MCP senza paginazione né filtri — P2 · superfici
- **File:** `daodan/core/mcp_server.py:311-315`.
- **Osservato:** `codebase_map_security(ctx, run_id)` restituisce tutto, `components[]` con tutte le evidenze. Gli
  altri strumenti dello stesso server hanno `limit`. Il superamento dei limiti del client non è misurato.
- **Soluzione:** parametri `origin`, `section` (default `summary`), `query`, `ecosystem`, `state`, `offset`,
  `limit=100`; risposte con `total` e `next_offset`.
- **Priorità:** P2.
- **Fonti:** c4 P2-4 (confermato P2).

#### PRB-71 · La lista dei dettagli non segue il modello di lista di Sigrid — P2 · superfici
- **File:** `viewer/app/dependency-security.tsx:13-34`; `viewer/app/security.ts:74-92`; `viewer/src/listed.tsx:15-18`.
- **Osservato:** sette categorie eterogenee in una lista di `Disclosure` (`Fold`, `PAGE=15`, righe `Text pre`), righe
  di altezze diverse, nessun ordinamento né colonne, componente e avvisi in righe separate.
- **Impatto:** su centinaia di componenti la vista non si scorre né si confronta. Contrasta con le regole di Sigrid
  per una lista letta molte volte al giorno (righe uguali, colonne fisse, `ItemGroup`, intestazione con filtri
  fissa), con R13 e con il principio ADHD 2.
- **Soluzione:** la progettazione di c4 §5 con parti Sigrid esistenti (`DataTable` virtuale, `Inspector`,
  `FilterBar`). Una parte che manca si aggiunge a Sigrid, generica, mai nell'app.
- **Priorità:** P2. Valutazione di UX, non un difetto di comportamento (c4-verify).
- **Fonti:** c4 P2-5 (confermato P2).

#### PRB-72 · CLI e App applicano criteri di freschezza diversi — P2 · superfici
- **File:** `daodan/security/scan.py:229-231` contro `daodan/core/mcp_service.py:790-791`.
- **Osservato:** la CLI `scan` risponde se l'evidenza è legata allo snapshot. HTTP e MCP applicano `query_gate` e
  rifiutano il run di lavoro o pubblicato se il sorgente è cambiato. Può essere una scelta voluta (la CLI controlla
  lo snapshot, non il sorgente), ma nessun testo la dichiara.
- **Impatto:** sullo stesso manifest la CLI dà un verdetto e l'App dice `needs_refresh`.
- **Soluzione:** ogni rapporto porta `freshness: {evidence, source}` (`fresh`, `changed`, `unknown`). La CLI calcola
  `source` quando il manifest sta in uno store. Il gate annota invece di bloccare. La scelta si scrive nella
  documentazione.
- **Priorità:** P2.
- **Fonti:** c4 P2-6 (confermato P2), critic §1.

#### PRB-73 · Nessuna esportazione standard — P2 · superfici
- **File:** `daodan/security/cli.py:38-40`; nessun formato nella GUI.
- **Osservato:** esiste solo il JSON proprietario.
- **Impatto:** il risultato non entra in code scanning, nei gestori di SBOM o VEX, né in un foglio di calcolo.
- **Soluzione:** generatori puri da v2 in `daodan/security/export.py`, senza letture nuove: SARIF 2.1.0; CycloneDX
  1.7 (ECMA-424, 2ª edizione) con VEX, `analysis.state = "in_triage"` per default e `not_affected` solo da una
  decisione esplicita registrata dalla persona (funzione futura), mai dedotta (D2); CSV. Per CISA VEX un
  `not_affected` senza giustificazione richiede `impact_statement` (r3-verify 5). Attribuzione in `tool.driver` e
  `run.properties` (SARIF), `metadata` ed `externalReferences` (CycloneDX).
- **Priorità:** P2.
- **Fonti:** c4 P2-7 (confermato P2), critic §4.2.

#### PRB-74 · `security.json` può restare da una corsa precedente — P2 · superfici
- **File:** `daodan/security/scan.py:165-171,199-214` (scrittura fallita a `:204-207`).
- **Osservato:** se la scrittura fallisce il riepilogo dice `unavailable`, ma sul disco resta il file precedente,
  magari `ready` con 0 finding. Lo stesso accade se il passo 9 non gira (PRB-64). `inputs_digest` e `premap_digest`
  vengono scritti ma nessun lettore li confronta. Il docstring di `run` dice «Replace old findings». Nessun lettore
  interno apre il file: MCP e App ricalcolano (c3-verify).
- **Impatto:** uno strumento esterno o un agente che legge il file riceve un verdetto superato. Raro.
- **Soluzione:** cancellare il vecchio file quando la scrittura fallisce e all'inizio del passo. `generated_at` e
  `run` nel file (PRB-67). Un lettore confronta `premap_digest` e marca `stale`.
- **Priorità:** P2: integrità del verdetto su disco (c4-verify). c3-verify portava P2-07 a P3 perché MCP non espone
  il file.
- **Fonti:** c4 P2-8 (confermato P2), c3 P2-07 (parziale, P3). Fusi.

#### PRB-75 · Correzione e severità non sono dati di prima classe — P2 · superfici
- **File:** `viewer/app/security.ts:61-65,175-179`; `daodan/security/scan.py:24-42`.
- **Osservato:** la GUI mostra `fixed` per fonte e la severità come testo. Nessuna colonna, nessun ordinamento,
  nessuna «prima correzione ≥ versione installata».
- **Soluzione:** il server calcola `fix: {nearest, all}` con `versions.parse_version` e `versions.release_key` (motore
  unico) e un campo `severity` normalizzato (fonte e vettore, PRB-28). `nearest` è marcato «dal record»: il passo 9
  non interroga i registri. La GUI mostra le colonne.
- **Priorità:** P2.
- **Fonti:** c4 P2-9 (confermato P2).

#### PRB-76 · L'attribuzione delle fonti non appare nella GUI — P2 · superfici
- **File:** `daodan/security/scan.py:170` (`attribution: catalog.SOURCES`); `daodan/security/matching.py:100`; `viewer/app/security.ts`.
- **Osservato:** il rapporto porta `attribution`, assente da `_unavailable` e dal tipo TS `SecurityReport`. Nessuna
  superficie umana lo mostra. Il link del finding punta a `https://osv.dev/vulnerability/<id>`, non al record GHSA.
- **Impatto:** CC BY 4.0 §3(a) chiede l'attribuzione «in any reasonable manner». `NOTICE.txt` copre la
  ridistribuzione del catalogo. Che basti per un'App o un servizio che mostra i finding è non accertato.
- **Soluzione:** sezione «Fonti e licenze» con componenti Sigrid (nome, licenza, link). Per GHSA il link
  `https://github.com/advisories/<id>`. Lo stesso blocco nelle esportazioni.
- **Priorità:** P2 (r1). c4 dava P3 per la GUI locale e P2 con le esportazioni.
- **Fonti:** r1 P2-2 (P2), c4 P3-2 (P3). Fusi.

#### PRB-77 · Comportamenti del nucleo non coperti dai test — P2 · processo e test
- **File:** `tests/test_security.py`, `tests/test_security_transport.py` (59 funzioni; i casi non
  `security_integration` girano in Verify, `.github/verify.json:18`).
- **Osservato:** non testati `informational`, record senza `affected`, `fixed` ridondante, `limit` a intervallo
  chiuso, `_intervals` con eventi non ordinati, intervallo senza `type`, archivio oltre 4 GiB, identificativo diverso
  dal nome del file, `_refresh` con 200 ed ETag identico, cicli con dati mancanti, `groups` con più CVE, stato con una
  fonte estranea `stale`, esaurimento dei 16 slot del publisher, grant con tipi errati, `Retry-After` in formato data
  (testato solo il decimale), riuso della cache di `edition`. Il manifesto con una fonte sconosciuta **è** testato
  (come rifiuto); le quote orarie lo sono in parte, senza l'azzeramento (c1-verify).
- **Soluzione:** casi mirati L0, uno per difetto, in Verify solo se veloci.
- **Priorità:** P2.
- **Fonti:** C1-26 (parziale, P2).

#### PRB-78 · Le schede degli strumenti non hanno la copertura di sicurezza — P2 · processo e documentazione
- **File:** `docs/reference/build-tools/conan.md`, `vcpkg.md`, `bazel.md`, `meson.md`, `zig.md` (ricerca testuale) e
  le altre schede, tra cui `ant.md`.
- **Osservato:** nessuna sezione sugli otto punti della regola del proprietario.
- **Impatto:** la regola rende la copertura un criterio di completamento, ma la scheda non dice che cosa manca.
- **Soluzione:** una sezione breve «Copertura di sicurezza» per scheda, rivista leggendo.
- **Priorità:** P2.
- **Fonti:** r5 P2-8.


### 6.4 Problemi P3

| Id | Titolo | File:righe | Osservato | Impatto | Causa | Soluzione | Priorità e motivo | Fonti |
|---|---|---|---|---|---|---|---|---|
| PRB-79 | KEV letto solo per data di inserimento | `daodan/security/sources.py:61-67` | Di ogni voce KEV restano `cveID` e `dateAdded`; `knownRansomwareCampaignUse` e `dueDate` si perdono | Priorità meno informata; nessun effetto su «affected» | Modello minimo nato per un solo segnale | Conservare i due campi nella stessa riga; mostrarli nel dettaglio | P3: arricchimento, non correttezza | r2 P3-1 |
| PRB-80 | EPSS senza `model_version` | `daodan/security/sources.py:80-84` | L'intestazione `#model_version` viene scartata insieme ai commenti | Punteggi di modelli diversi (v5 dal 2026-06-15, verificato il 2026-12-13) non distinguibili nel tempo | Le righe `#` sono saltate in blocco | Leggere la prima riga di commento e salvarla in `feeds` | P3: rifinitura del segnale | r2 P3-2 |
| PRB-81 | Testi di attribuzione incompleti | `daodan/security/NOTICE.txt`; `daodan/security/catalog.py` (`SOURCES`) | La NOTICE non nomina i 33 record RustSec CC-BY e il nome del feed PYSEC; non dice che OSV.dev arricchisce e modifica i record (7 campi, r1-verify); mancano i testi per NVD, CC-BY-SA, CVE-ToU ed EEF quando entreranno | Attribuzione meno precisa di quanto le licenze chiedono | Testo scritto per le fonti di oggi | Aggiornare la NOTICE nella stessa modifica che aggiunge una fonte (LAC-96) | P3: le fonti attuali sono già citate; diventa P2 con la ridistribuzione di una fonte nuova | r1 P3-1, r1 P3-2, r2 P3-3, r1-verify, r5-verify. Fusi |
| PRB-82 | Intervalli scartati senza conteggio | `daodan/security/sources.py:56` | Gli intervalli `GIT` e di tipo ignoto spariscono in ingestione; nessun contatore per feed (Hex ne ha 425 `GIT`, opam 55, misurati da r5) | Un feed futuro che vive di `GIT` sembra completo | Filtro silenzioso | Contatore per tipo nella riga `feeds`, esposto nello stato | P3 con i feed di oggi; P2 nella modifica che abilita Hex o opam | r5 P3-2 |
| PRB-83 | Un archivio rifiutato viene riscaricato a ogni ciclo | `daodan/security/catalog.py:183-186` | Il ramo d'errore scrive solo `error` e conserva l'ETag dell'ultimo successo: l'archivio rifiutato non viene ricordato e il ciclo successivo lo riscarica | Banda sprecata sulle fonti lente (crates, 4 MB); per npm il costo si sovrappone a PRB-35 e non si somma | Nessuna memoria dell'ETag fallito | Salvare l'ETag rifiutato con la causa e saltare il download finché l'upstream non cambia; test | P3 (c1-verify; c1 dava P2) | C1-17 (parziale, P3) |
| PRB-84 | Memoria del publisher | `daodan/security/distribution.py:53-64,87-94`; `daodan/security/service.py:65` | I payload compressi stanno in memoria; non i 9,35 GiB decompressi indicati in origine (c1-verify) | Picco proporzionato agli archivi compressi | Lettura in blocco | Inviare a flusso dal file | P3: il picco misurato è sostenibile | C1-15 (parziale, P3) |
| PRB-85 | File temporanei per ogni fonte aperti insieme | `daodan/security/catalog.py:176-177` | Un `TemporaryFile` per fonte resta aperto fino alla fine del ciclo | Spazio temporaneo pari alla somma delle fonti | `ExitStack` unico per tutto il ciclo | Chiudere ogni file dopo il suo `_refresh` | P3 | C1-18 (P3) |
| PRB-86 | Grant senza validazione dei tipi | `daodan/security/access.py:42-62` | Campi del grant con tipo errato arrivano al confronto | Errore interno invece di un rifiuto chiaro | Lettura senza schema | Validare il grant all'ingresso e rifiutarlo con causa; test (PRB-77) | P3 | C1-23 (P3) |
| PRB-87 | Lock condiviso senza attesa | `daodan/security/distribution.py:29`; `daodan/security/catalog.py:65` | `timeout=0`: la seconda richiesta concorrente fallisce subito | Un aggiornamento parallelo torna errore invece di attendere | Scelta di semplicità | Attesa breve con messaggio, o un'unica coda | P3 | C1-25 (P3) |
| PRB-88 | `limit` e `"*"` trattati in modo prudente | `daodan/security/matching.py:10-32` | `limit` chiude l'intervallo come `fixed` senza correzione; `"*"` non è un evento valido e porta l'avviso tra i non confrontabili | Perdita di copertura dichiarata o falso positivo, mai falso negativo | Lettura letterale dello schema OSV | Test dedicati; `limit` documentato nel registro dei casi | P3 (c2-verify); d1 V-2 lo dava P1, superato | V-11 (P3), d1 V-2. Fusi |
| PRB-89 | Metadati di build nell'elenco esplicito | `daodan/security/matching.py:36-48`; `daodan/core/versions.py:40-43` | Il confronto con `versions` usa `release_key`, che per SemVer distingue `+build` | Un record che elenca `1.2.3` non colpisce `1.2.3+meta` per uguaglianza esatta, ma l'intervallo lo copre | Identità di artefatto contro identità di release | Documentare la scelta o ignorare `+build` nell'uguaglianza, con test | P3 | V-12 (P3) |
| PRB-90 | Un errore del feed diventa `stale_feed` | `daodan/security/scan.py:127` | Lo stato del pacchetto è `stale_feed` per ogni stato del feed diverso da `ready`, anche `error` o `missing` | La causa (feed guasto) si confonde con la vecchiaia | Due stati collassati | `feed_degraded` distinto da `stale_feed` (§5.0) | P3 | C1-11 (P3) |
| PRB-91 | Una lacuna per ogni sito di evidenza | `daodan/security/scan.py:104-108` | `unsupported_ecosystem` aggiunge una voce per ogni sito dello stesso pacchetto | Conteggi gonfiati nel riepilogo | Le lacune seguono i siti | Raggruppare per pacchetto con l'elenco dei siti; l'ADR accetta l'attuale | P3 | c3 P2-05 (P3 dopo verifica) |
| PRB-92 | CVE primario scelto per ordine lessicografico | `daodan/security/matching.py:104-108` | `cves[0]` dipende dall'ordine dei nodi; con più CVE nel gruppo la scelta non ha un criterio | Identificativo mostrato instabile tra corse (vedi PRB-66) | Nessun criterio scritto | Ordinare per anno e numero o tenere tutti come alias | P3 | C1-22 (P3) |
| PRB-93 | `fixed` letto come «aggiornamento disponibile» | `daodan/security/matching.py:55-58`; `daodan/security/scan.py:33-37` | La correzione del record non dice se la release esiste, è ritirata o raggiungibile | Consiglio di aggiornamento non verificato | Nessun fatto `available` (LAC-44) | Etichetta «dal record»; la documentazione lo dice già | P3 | V-18 (P3), d1 V-8. Fusi |
| PRB-94 | Ri-esportazioni tra moduli del pacchetto | `daodan/security/catalog.py:17` e simili | Nomi importati e riesposti da un modulo all'altro | Confini meno leggibili | Comodità | Importare dal modulo proprietario | P3 | C1-21 (P3) |
| PRB-95 | `numeric_release` tronca le pre-release | `daodan/core/versions.py:86-92` | `1.21rc1` diventa `(1, 21)` | Un minimo Go o CMake in pre-release vale come la release | Riuso di `PythonVersion.release` | Restituire anche la pre-release o rifiutarla; test | P3: usato per minimi di toolchain, non per avvisi | V-13 (P3) |
| PRB-96 | `tool_request` classifica le pre-release Python con SemVer | `daodan/core/versions.py:67-77`; `daodan/core/preparation/python.py:122-131` | `3.13.0rc1` non è SemVer e diventa `name` o `range` | Pin di toolchain letto come intervallo | Grammatica SemVer per una versione PEP 440 | Classificare con lo schema dell'ecosistema | P3 | V-16 (P3) |
| PRB-97 | Nomi RPM confrontati in minuscolo | `daodan/core/service_registry.py:199-203`; `daodan/core/ecosystems.py:47` | `package_key` abbassa il nome per ogni ecosistema non PyPI né Docker; i nomi RPM sono sensibili alle maiuscole | Collisione teorica tra pacchetti distinti | Regola generica | Chiave per schema dell'ecosistema | P3: latente finché il sistema non entra (PRB-22) | r6 P3-B |
| PRB-98 | `dotnet restore` senza `NuGetAudit=false` | `daodan/core/preparation/dotnet.py:26-28` | Il ripristino esegue l'audit di NuGet (`NuGetAuditMode` = `all` da `net10.0`, verificato il 2026-12-13); npm usa `--no-audit` | Secondo verdetto nei log e chiamata di rete in più | Incoerenza tra gestori | `-p:NuGetAudit=false` | P3 | r4 E14 (confermato) |
| PRB-99 | Freschezza npm di 900 s decisa dal produttore | `daodan/core/premap/__init__.py:911-913`; `daodan/core/premap/npm_installed.py:14` | La soglia `REFRESH_SECONDS = 900` vive nel produttore | Nessun effetto sul verdetto | Scelta locale | Lasciarla al produttore (D9); documentarla nella scheda | P3 (D9) | c3 P2-06 (P3) |
| PRB-100 | Ragioni grezze mostrate all'utente | `viewer/app/dependency-security.tsx:48-51`; `daodan/security/scan.py:191,234` | Il testo d'errore interno arriva così com'è nella pagina | Messaggio poco chiaro | Nessuna mappa causa → testo | Codice di causa nel rapporto e testo italiano nella GUI | P3 | c4 P3-1 (P3) |
| PRB-101 | Tono `danger` per una versione più recente | `viewer/app/plan.ts:62`; `viewer/app/security.ts:31,84,145,198` | Lo stesso tono segnala avvisi e semplici aggiornamenti | Allarme meno distinguibile; il contrasto ADHD non è netto | Tono unico | Tono neutro per «più recente», `danger` solo per avvisi | P3 | c4 P3-4 (P3) |
| PRB-102 | L'ADR cita un piano che non esiste | `docs/adr/2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md:47,51` | Rimanda a `docs/plans/analisi-motore-sca.md`, assente | Link rotto in una decisione vincolante | Piano non ancora scritto | Chiuso: questo documento è in quel percorso (LAC-90) | P3 | c3 P3-02, c4 P3-5a, r3 P3-2, r4 E15, r5 P3-1, r6 P3-A. Fusi |
| PRB-103 | Documentazione non allineata al codice | `docs/security.md`; `daodan/core/ecosystems.py` (docstring); `docs/cli.md:15` | `security.md` dice sei fonti e sette richieste, descrive la tabella `resolved`, il senso di `ready` e il codice 1 in modo non più esatto; la docstring e `cli.md` sono indietro | Lettori e agenti seguono un modello vecchio | Modifiche al codice senza la pagina | Rivederle leggendo, nella stessa modifica che tocca il comportamento | P3 | C1-24 (P3), c4 P3-5b. Fusi |
| PRB-104 | Discrepanze a monte non registrate | `docs/upstream-gaps.md` | Mancano le righe per purl-spec (`golang`, `nuget`, `distro` di `deb`/`rpm`), `packageurl-python` e l'enum OSV di 55 ecosistemi contro i 45 archivi del bucket | Differenze senza scadenza né controllo mensile | Registro aggiornato solo per i fork | Una riga per discrepanza, con la issue a monte (LAC-92) | P3 | r3 §5 (tabella delle discrepanze) |
