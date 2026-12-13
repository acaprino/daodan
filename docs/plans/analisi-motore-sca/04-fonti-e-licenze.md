## 4. Matrice delle fonti e delle licenze

Questa sezione si basa su r1, r2 e r3 con le loro verifiche, su d1 §8b.4 e sul §3 della critica. Dove una verifica
corregge un rapporto, vale la verifica. Ho ricontrollato quattro punti il 2026-12-13: il codice
(`daodan/security/sources.py`, `daodan/security/NOTICE.txt`, `daodan/security/distribution.py:66-86`), la pagina «Data»
di OSV, il file `vulnfeeds/DATA_LICENSE.md` di OSV e la pagina Ecma di ECMA-428. Non è consulenza legale. Il testo
riporta ciò che licenze e termini dicono. Dove il testo non decide, la condizione è **non accertata** ed è elencata in §4.6.

Le fonti entrano solo nel **catalogo locale**, con un download completo per ecosistema e un aggiornamento incrementale.
Il passo 9 non le interroga mai per singolo pacchetto (§4.3). Questa matrice dice quindi che cosa può stare nel catalogo
e nell'edizione firmata. Non dice che cosa il passo 9 debba leggere del progetto.

### 4.1 Classi proposte per Daodan

Le classi sono quelle di d1 §8b.4. Si salvano nel registro per fonte e, in `advisories.license`, per record.
`distribution.publish` le applica come filtro. Oggi quel filtro non esiste: si veda §4.4.

| Classe (d1) | Corrisponde a | Effetto su `publish` | Obblighi |
|---|---|---|---|
| `redistribute` | redistributable / redistributable-with-attribution | inclusa nell'edizione | voce nel `NOTICE`: link, licenza, avviso di modifica. Per CC BY anche l'attribuzione nella forma chiesta dalla fonte. Per Apache-2.0 e MIT anche il testo della licenza |
| `redistribute_share_alike` | redistributable con share-alike | inclusa, in un file di feed separato | il materiale adattato resta sotto CC BY-SA 4.0, con attribuzione e licenza nel manifesto del feed |
| `redistribute_with_notice` | redistributable con nota obbligatoria | inclusa | testo prescritto (NVD, CVE ToU) riportato alla lettera |
| `local_only` | solo uso locale | **esclusa**: ogni client la scarica da sé | nessuna replica finché la licenza non è chiarita o non c'è un permesso scritto |
| `excluded` | esclusa | mai importata | nessuno. La copertura mancante è una lacuna con causa `licence` |

«Fuori ambito» non è una classe. Indica una fonte di cui nessun passo produce oggi le identità da confrontare (kernel,
prodotti OT, prodotti Microsoft). Per la regola del proprietario la fonte entra solo quando un passo proprietario
registra quelle identità.

### 4.2 Matrice unificata

Le colonne sono le stesse in tutti e quattro i blocchi. Abbreviazioni: «Ridistr.» = ridistribuzione nel catalogo
firmato; «Comm./€» = uso commerciale e servizio a pagamento costruito sopra. I conteggi sono fotografie del 2026-12-13
(r1 §4, r2 §3.4) e cambiano ogni ora. Nessun benchmark del repository li riproduce, quindi non bastano da soli a
sostenere una decisione. Tutti gli URL sono stati verificati il 2026-12-13.

#### 4.2.1 Canale OSV e fonti degli ecosistemi di linguaggio

| Fonte | Provenienza e affidabilità | Copertura | Formato | Accesso (bulk · incrementale · API e limiti) | Storico | Integrità | Licenza dati | Attribuzione | Ridistr. | Comm./€ | Classe Daodan e motivo | URL ufficiale |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **OSV.dev** (dati e API) | Aggregatore OpenSSF/Google. Importa i record e li **arricchisce** (versioni, commit, purl, alias, `database_specific.source`) prima di ridistribuirli. Affidabile come canale; il contenuto vale quanto la fonte | Schema 1.9.3 (2026-11-30). `ecosystems.txt` ha 49 righe: 45 sono ecosistemi dello schema con archivio, più `GIT`, `GSD`, `UVI` e `[EMPTY]`. Dieci ecosistemi dello schema non hanno archivio: Bioconductor, ConanCenter, FreeBSD, Homebrew, Kubernetes, Liberica JDK, Liberica NIK, Photon OS, Raspberry Pi OS, vcpkg | OSV JSON | bucket `gs://osv-vulnerabilities` via HTTPS: `<ECO>/all.zip` e `<ECO>/<ID>.json` · `<ECO>/modified_id.csv`, ordinato dal più recente · `POST /v1/query`, `/v1/querybatch`, `GET /v1/vulns/{id}`: «Currently there are no limits on the API», risposta massima di 32 MiB su HTTP/1.1, nessun limite su HTTP/2. Esportazione «continuously», `max-age=3600` | per record (`modified`, `withdrawn`). I record ritirati sono esclusi dalle query POST e presenti negli export. La documentazione lo dice solo per l'`all.zip` globale; per gli archivi dei singoli ecosistemi risulta dalla misura | solo HTTPS, più `x-goog-hash` (crc32c e md5) ed `etag`. Nessuna firma trovata. Lo zip verifica il CRC-32 di ogni membro | nessuna licenza né termini propri trovati. Vale la licenza della fonte, record per record (pagina Data). OSV chiede alle fonti licenze che permettano «ingest, index, modify (enrich), and publicly redistribute» | quella della fonte, più l'indicazione che i record sono **adattati da OSV.dev** | secondo la fonte | secondo la fonte. OSV cita tra i consumatori «commercial software composition analysis (SCA) tools» | **canale**, non classe. Bulk e incrementale sì. L'API per pacchetto mai: invierebbe l'inventario a terzi (D8, consumatore locale) | https://google.github.io/osv.dev/data/ · https://google.github.io/osv.dev/api/ · https://ossf.github.io/osv-schema/ |
| **GHSA** | GitHub Security Curation. Tre tipi di record. *reviewed*: intervalli curati. *unreviewed*: pubblicati in automatico da NVD, «isn't checked for validity or completion». *malware*: da npm e OpenSSF MAL. Affidabilità alta per *reviewed* | 12 ecosistemi (Composer, Erlang/Hex, GitHub Actions, Go, Maven, npm, NuGet, pip, Pub, RubyGems, Rust, Swift). Importa da FriendsOfPHP, RubySec, Go, PyPA, RustSec, NVD e npm. Negli archivi OSV di 8 ecosistemi misurati compaiono solo record *reviewed* | OSV. `database_specific` è «intended for internal use only … subject to change without notice» | repository git `github/advisory-database` o archivio OSV · git, parametro `modified` · REST `/advisories`: predefinito `reviewed`, malware esclusi. Limiti: 60/h senza autenticazione, 5 000/h con token, 1 000/h con `GITHUB_TOKEN` per repository, GraphQL 5 000 punti/h, 100 richieste concorrenti, 900 punti/min. ToS §H: «GitHub may offer subscription-based access … high-throughput access or access that would result in resale» | git, completo | git (firme dei commit non accertate) | CC BY 4.0 (GitHub Terms for Additional Products, Advisory Database) | link a https://github.com/advisories o al record | sì, senza restrizioni a valle | sì. Il bulk va preso da git o da OSV, non dall'API | `redistribute` | https://github.com/github/advisory-database · https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features |
| **OpenSSF Malicious Packages (MAL)** | Import automatici (reversing-labs, kam193, checkmarx, amazon-inspector, ossf-package-analysis…). Falsi positivi possibili. I report non si rimuovono: quelli errati passano in `osv/withdrawn/`. La gestione dei falsi positivi è «TBC». Affidabilità media | per perimetro, ogni ecosistema dello schema. Misurati: npm 226 013, PyPI 12 180, RubyGems 4 378, NuGet 786 | OSV `MAL-`. `database_specific.malicious-packages-origins` con sha256, più `iocs` | git e archivio OSV · git · — | git | git | Apache-2.0, nessun file NOTICE a monte. La licenza del contenuto importato da `ghsa-malware` non è dichiarata (**non accertato**) | copia della licenza più avviso di modifica | sì | sì (Apache-2.0 §9) | `redistribute`. È l'unica evidenza che blocca un ripristino in Kiri (D1): un record MAL presente blocca anche con feed `stale` | https://github.com/ossf/malicious-packages |
| **RustSec** | Rust Secure Code WG, curata. Affidabilità alta | crates.io e toolchain Rust. 1 622 RUSTSEC, di cui 26 ritirati. Informativi attivi: **272 `unmaintained`, 244 `unsound`, 7 `notice`**. Oggi diventano vulnerabilità (`sources.py:52-56`, `scan.py:34-36`) | TOML/Markdown, export OSV nel ramo `osv` | git e OSV · git · — | git | git | CC0 1.0. Fanno eccezione 33 record con contenuto GHSA, che restano CC BY 4.0 (`database_specific.license`) | solo per i 33 record CC BY | sì | sì | `redistribute` | https://github.com/RustSec/advisory-db |
| **PyPA Advisory Database** (PYSEC) | Comunitaria: «Much of the existing set … collected from the NVD CVE feed», con euristiche e «a small amount of human triage». Affidabilità media | PyPI, 8 029 PYSEC. 1 534 range `GIT` (scartati: resta `versions`). 20 record senza range né versioni, contati come `uncomparable` | YAML in forma OSV | git e OSV · git · — | git | git | CC BY 4.0 | sì | sì | sì | `redistribute` | https://github.com/pypa/advisory-database |
| **Go vulndb** (GO) | Go Security Team. REVIEWED 1 355, **UNREVIEWED 3 605** (generati in automatico), 19 senza stato (da leggere come REVIEWED). Affidabilità alta per REVIEWED, media per UNREVIEWED | Go, `stdlib`, `toolchain`. GO 4 979 nell'archivio Go: oggi scartati dal filtro `sources.py:27`, e Go non è abilitato. `imports` con simboli in 1 468 record; `custom_ranges` in 662 | OSV con `ecosystem_specific.imports` (simboli, goos, goarch) e `database_specific.review_status` | `https://vuln.go.dev/vulndb.zip` (3,7 MB) · `index/db.json` (`modified`) · `ID/<id>.json`. Limiti non dichiarati | API e repository | HTTPS più md5 GCS | CC-BY-4.0 (README di `golang/vulndb`; la pagina go.dev non lo ripete) | sì | sì | sì | `redistribute` | https://go.dev/security/vuln/database · https://github.com/golang/vulndb |
| **RubySec** (ruby-advisory-db) | Comunitaria. È la base di `bundler-audit`. Affidabilità alta; licenza incerta | RubyGems. **Non è in OSV**: arriva tramite GHSA (1 241 GHSA nell'archivio RubyGems) | YAML proprio (`gem`, `cve`, `ghsa`, `osvdb`, `patched_versions`) | git · git · — | git | git | contributi nel pubblico dominio, ma il file avverte: «may contain some information copyrighted by the Open Source Vulnerability Database». OSVDB (ScanCode: «Non-Commercial») chiede un accordo per l'uso commerciale e consente la ridistribuzione solo con licenza commerciale | per la parte OSVDB | **non accertato** | **no senza revisione legale** | `excluded` in diretta: le gemme si prendono via GHSA/OSV. Se nei GHSA derivati resti testo OSVDB è **non accertato**. Il rischio è basso perché il catalogo non conserva testi (`sources.py:52-56`) | https://github.com/rubysec/ruby-advisory-db |
| **FriendsOfPHP / API Packagist** | FriendsOfPHP: comunitaria. API Packagist: aggrega GitHub, GitHubRepository e FriendsOfPHP | Composer. 6 711 GHSA nell'archivio Packagist. DRUPAL 925 (MIT) appartiene al registro `Packagist:https://packages.drupal.org/8`, diverso da packagist.org | FriendsOfPHP: YAML. Packagist: JSON | FriendsOfPHP: git · API `GET /api/security-advisories/` con `packages[]` oppure `updatedSince`. Massimo 10 richieste concorrenti, User-Agent con `mailto=` | git / non accertato | git / HTTPS | FriendsOfPHP: **Unlicense**. Packagist: **non dichiarata** | FriendsOfPHP no; Packagist non accertato | FriendsOfPHP sì; Packagist non accertato | FriendsOfPHP sì; Packagist non accertato | FriendsOfPHP `redistribute`, ma non serve importarlo: arriva via GHSA. API Packagist `local_only`, solo con `updatedSince`; mai `packages[]`, che invierebbe l'inventario | https://github.com/FriendsOfPHP/security-advisories · https://packagist.org/apidoc |
| **EEF CNA** | CNA per i pacchetti Hex.pm e le organizzazioni GitHub nel suo ambito, OTP compreso. Pubblica su CVE.org, OSV e Hex.pm. Affidabilità alta | Hex: EEF 387 (oggi scartati dal filtro). 419 voci `affected` senza `package` (OTP o GitHub), scartate da `sources.py:48-50`. Hex non è abilitato: feed P2, compito legato al produttore (D4) | OSV | `https://cna.erlef.org/osv/all.json` (raggiungibile, 35 kB) e archivio OSV · non accertato · — | non accertato | HTTPS | CC-BY 4.0 | «as long as they credit the source» | sì | sì | `redistribute` | https://cna.erlef.org/terms-and-conditions |
| **HSEC** (Haskell) | Haskell Security Response Team. Affidabilità alta, poche voci | Hackage 42, GHC 3. Abilitazione P2, legata al produttore (D4) | OSV | git e OSV · git · — | git | git | CC0 (il codice è BSD-3) | no | sì | sì | `redistribute` | https://github.com/haskell/security-advisories |
| **Julia** (JLSEC) | JuliaLang; affidabilità non accertata | Julia, 2 810 record. Abilitazione P2 (D4) | OSV (ramo `generated/osv`) | git e OSV · git · — | git | git | CC-BY 4.0 per gli advisory (il codice è MIT) | sì | sì | sì | `redistribute` | https://github.com/JuliaLang/SecurityAdvisories.jl |
| **Altre fonti OSV di linguaggio**: RSEC, OSEC, Drupal, GSD, PSF | RConsortium, OCaml, Drupal, GSD, PSF | CRAN 14 RSEC; opam 36 OSEC; PSF in un ecosistema non accertato. Abilitazione di CRAN e opam: P2 (D4) | OSV | git e OSV | git | git | RSEC Apache-2.0; OSEC CC0 (`LICENSE.txt` accertato alla fonte primaria); Drupal MIT; GSD CC0; PSF CC-BY 4.0 | secondo la licenza | sì | sì | `redistribute` | https://github.com/RConsortium/r-advisory-database · https://github.com/ocaml/security-advisories |
| **CPANSA-DB** | Comunitaria (CPAN::Audit) | CPAN. Nessun ecosistema OSV. 134 record Homebrew usano la strategia `cpansa` | JSON proprio, non OSV | distribuzione CPAN (CPANSA-DB 20261201.001) · non accertato · — | non accertato | non accertato | **Artistic-2.0** secondo l'API metacpan (`artistic_2`). Il README del repository non indica una licenza | secondo l'Artistic-2.0 | non accertato su righe normalizzate (Artistic-2.0 §4, «Modified Version») | non accertato | `local_only`, e non importata. Serve un adattatore non OSV e manca un produttore CPAN. Lacuna P3 finché la persona non chiede CPAN | https://github.com/briandfoy/cpan-security-advisory |
| **GitLab Advisory Database** (gemnasium-db) e advisories-community | GitLab | molti ecosistemi | YAML proprio (`affected_range`, `fixed_versions`) | gemnasium-db: termini §4(f) «expressly agree not to download, copy, or otherwise store», §5(b) niente mirror, §5(f) niente strumenti automatici; il README vieta l'uso «by 3rd party tools». advisories-community: git | git | git | gemnasium-db proprietaria. advisories-community MIT, «time-delayed»: solo avvisi più vecchi di 30 giorni o marcati `community-sync` | advisories-community: nota MIT | gemnasium no; community sì | gemnasium no; community sì | `excluded`. Gemnasium per divieto; advisories-community perché con 30 giorni di ritardo non serve come fonte primaria. Al più è un confronto in un benchmark, mai nel catalogo | https://gitlab.com/gitlab-org/security-products/gemnasium-db · https://gitlab.com/gitlab-org/advisories-community |
| **Sonatype OSS Index** | Sonatype, commerciale. `ossindex.sonatype.org` reindirizza (301) a Sonatype Guide | molti | JSON | token obbligatorio, piani a pagamento | — | — | proprietaria. I «Sonatype Website Terms of Service» (2017-07-28) limitano a «information and personal use only» e vietano «copy, frameset … distribute». Che valgano per l'API di Guide è **non accertato** | — | no | no | `excluded` | https://guide.sonatype.com/ · https://www.sonatype.com/terms-of-service |
| **Snyk** (nota) | commerciale | molti | — | servizio con account | — | — | proprietaria. Il ToS vieta di «commercially exploit», di «copy … mirror, republish, download» e di sviluppare un prodotto concorrente | — | no | no | `excluded` | https://snyk.io/policies/terms-of-service/ |

Fonti assenti, da dichiarare come lacune:
- **JSR**: non esiste un ecosistema OSV né una voce di schema. Il difetto d'identità è P1 (r4 E2): Renovate mappa
  `deno` su `npm`, in `daodan/core/premap/renovate.py:1109`. La copertura degli avvisi è P2 (D4). Che GHSA copra JSR è
  **non accertato**.
- **CocoaPods**: non è né nello schema OSV né in GHSA.
- **ConanCenter, vcpkg, Bioconductor e Homebrew**: compaiono solo nello schema OSV, senza archivio. Per Homebrew c'è
  un repository proprio, nel §4.2.4.
- **`conan audit`**: è un servizio remoto, con registrazione e token, e i termini non sono verificati. Invierebbe
  l'inventario a terzi, quindi è incompatibile con il passo 9.

#### 4.2.2 CVE, arricchimento e ciclo di vita

| Fonte | Provenienza e affidabilità | Copertura | Formato | Accesso (bulk · incrementale · API e limiti) | Storico | Integrità | Licenza dati | Attribuzione | Ridistr. | Comm./€ | Classe Daodan e motivo | URL ufficiale |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **NVD** (API 2.0) | NIST. Provenienza alta, completezza bassa. Dal 2026-04-15 l'arricchimento copre solo KEV, software federale e software critico secondo l'EO 14028. `Deferred` significa «Not Scheduled». Prima pagina di 2 000 CVE pubblicati dal 2026-11-01: 825 `Deferred` e 1 404 senza `configurations` (campione, non statistica) | tutti i CVE; arricchimento parziale | JSON NVD 2.0, CPE 2.3 | feed JSON 2.0 annuali · feed `modified`/`recent` «approximately every two hours». Il `.meta` di `modified` era fermo al 2026-12-10; causa non accertata · API: 5 richieste ogni 30 s senza chiave, 50 con chiave gratuita, «"sleep" their scripts for six seconds between requests», 2 000 risultati per pagina, finestra di 120 giorni; Match Criteria 500 | dal 1999 | `.meta` con sha256; nessuna firma | pubblico dominio negli USA (Title 17). Fuori dagli USA **non accertato**. OSV ripubblica le sue conversioni sotto CC-BY 4.0 | «are asked to display»: «This product uses data from the NVD API but is not endorsed or certified by the NVD.». Il nome NVD non può suggerire un avallo | sì | sì, gratis | `redistribute_with_notice`. Serve solo da **arricchimento** facoltativo (CVSS, CWE), mai per la corrispondenza: le CPE mancano per la maggior parte dei CVE recenti. Verifica indiretta: `nvd.nist.gov` risponde 403 ai client automatici, quindi i testi sono stati letti dal bundle del sito | https://nvd.nist.gov/developers/terms-of-use · https://nvd.nist.gov/developers/start-here · https://nvd.nist.gov/vuln/data-feeds |
| **CVE List V5 / CVE Program** | CNA e CVE Program. Fonte primaria degli identificatori; la qualità varia da CNA a CNA | tutti i CVE | CVE JSON 5.x. Dalla 5.2.0 (2025-10-29) c'è il PURL in `affected`; quanti CNA lo compilino è non accertato. `versionType` è spesso `custom` o `git` | zip di base giornaliero · delta orari, `deltaLog.json` di 30 giorni, git, aggiornato «about every 7 minutes» · CVE Services API | completo (git). I formati legacy CSV, XML e CVRF sono cessati il 2024-06-30 | git; nessuna firma per record | CVE Terms of Use: licenza «perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable» (SPDX `cve-tou`) | riprodurre la designazione di copyright di MITRE e la licenza | sì | sì | `redistribute_with_notice`. Serve per alias e arricchimento | https://github.com/CVEProject/cvelistV5 · https://www.cve.org/Legal/TermsOfUse |
| **CISA KEV** | CISA. Affidabilità alta (sfruttamento noto) | 1 826 CVE (`catalogVersion` 2026.12.11) | JSON e CSV con schema draft-07: `knownRansomwareCampaignUse`, `dueDate`, `forensicTriage` (BOD 26-04), `cwes` | file intero (piccolo) · a ogni aggiornamento, di solito nei giorni feriali · — | completo | solo TLS | CC0 1.0. L'uso «does not authorize you to use the CISA Logo or DHS Seal» | no; niente logo | sì | sì | `redistribute`. Oggi Daodan conserva solo `dateAdded` (`sources.py:67`, P3) | https://github.com/cisagov/kev-data |
| **CISA Vulnrichment** | CISA come ADP. SSVC su ogni CVE analizzato. CVSS e CWE solo su alcuni CVE ad alto rischio, «where possible», e tolti se poi li fornisce il CNA. CPE non più aggiunte dal 2024-12-10. «CNA data takes precedence» | CVE analizzati da CISA | contenitore ADP in CVE 5; nell'API NVD come `ssvcV203` | dentro cvelistV5 e nella CVE Services API · cadenza non accertata | git | git | CC0 1.0 | no | sì | sì | `redistribute`. SSVC dà la priorità con costo minimo | https://github.com/cisagov/vulnrichment |
| **FIRST EPSS** | Empirical Security, pubblicato da FIRST. È una stima probabilistica, non un'evidenza di sfruttamento | tutti i CVE pubblicati. Modello v5 dal 2026-06-15 (`model_version` nell'intestazione CSV, oggi scartata: `sources.py:83`) | CSV.gz | `epss_scores-current.csv.gz`, giornaliero · il file del giorno · API `api.first.org/data/v1/epss`: 1 000 richieste/min, «designed for lookup, not bulk access». Non va usata per tenere una copia locale | dal 2021-04-14 in `empiricalsec/epss_scores` (licenza non indicata) | solo TLS | FIRST Services ToU v1.0.0: licenza «nonexclusive, nontransferable, revocable, limited», solo per «vulnerability disclosure, cybersecurity incident response, or preventative cybersecurity». Altri usi chiedono un permesso scritto | «requested» (FAQ) | sì, per scopi di sicurezza | **non accertato** | `local_only` nell'edizione pubblicata, finché FIRST non dà un permesso scritto. La licenza è revocabile e l'uso a pagamento non è accertato. Oggi l'edizione la ridistribuisce (§4.4) | https://www.first.org/epss/data · https://www.first.org/about/policies/terms |
| **endoflife.date** | Comunitaria, dati curati (non avvisi). Affidabilità media | 490 prodotti, 211 con PURL. I prodotti OS (debian, ubuntu, rhel, almalinux, rocky-linux, sles, amazon-linux) hanno solo CPE e quindi sono esclusi dal filtro `sources.py:74-75` (P2) | JSON API v1, schema 1.2.1 | `products/full` · 304 con ETag · `identifiers` per purl, cpe e repology; 429 con `Retry-After`. L'OpenAPI promette compatibilità dentro `/api/v1`, ma il README dice «Beta, and breaking changes can happen» | — | solo TLS | MIT («endoflife.date contributors»). Le descrizioni prese da Wikipedia (CC BY-SA 3.0) non vengono importate (`sources.py:76-79`) | nota MIT | sì | sì | `redistribute` | https://endoflife.date/docs/api/v1/ · https://github.com/endoflife-date/endoflife.date |
| **CLE** (ECMA-428) | Ecma TC54. È uno **standard di formato**, non una fonte di dati | eventi di ciclo di vita: `endOfSupport` (§7.3) ed `endOfLife` (§7.4) | JSON, definito da un JSON Schema Draft 2020-12; paginazione oltre 100 000 eventi | nessun feed pubblico accertato | — | — | testo © Ecma International. L'allegato VERS dichiara «licensed under the MIT license» | — | — | — | nessuna classe: è un formato. Si può valutare come formato di import/export del ciclo di vita accanto a endoflife.date (P3). La pagina Ecma lo dà come «1st edition, December 2025». Questo **corregge** la dicitura «bozza» (D7, critica §3). Lo stato normativo di VERS fuori da ECMA-428 resta **non accertato** | https://ecma-international.org/publications-and-standards/standards/ecma-428/ · https://ecma-tc54.github.io/ECMA-428/ |

#### 4.2.3 Distribuzioni

| Fonte | Provenienza e affidabilità | Copertura | Formato | Accesso (bulk · incrementale · API e limiti) | Storico | Integrità | Licenza dati | Attribuzione | Ridistr. | Comm./€ | Classe Daodan e motivo | URL ufficiale |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Debian Security Tracker** | Debian Security Team: «comes solely from the bug database maintained by Debian's security team», con DSA, CVE, NVD e BTS. Affidabilità alta | pacchetti sorgente delle release supportate | JSON per sorgente, CVE e release (`status`, `fixed_version`, `urgency`) | `tracker/data/json` (circa 99,7 MB) · `Last-Modified` · — | — | solo TLS | **non dichiarata**. Il sito Debian è MIT o GPL-2+ dal 2012-01-25 e Open Publication License prima; che copra il tracker è non accertato | — | non accertato | non accertato | `local_only` | https://security-tracker.debian.org/tracker/ |
| **Debian OSV** (DSA, DLA, DEBIAN-CVE) | Conversione di OSV.dev dal tracker e dal sito Debian | 80 675 record: DEBIAN-CVE 68 223, DSA 6 778, DLA 5 177, DTSA 207, CVE 290. Ecosistema `Debian:13`, purl `pkg:deb/debian/<sorgente>?arch=source&distro=trixie` | OSV, range `ECOSYSTEM` (dpkg) | `Debian/all.zip` (88 MiB) · `modified_id.csv` | per record | HTTPS (GCS), nessuna firma | CC-BY 4.0: «converted from the Debian Security Tracker and Debian website; upstream Debian material is subject to the Debian website license» | sì, più la licenza del sito Debian | DSA sì; DEBIAN-CVE e DLA non accertato | come sopra | DSA `redistribute_with_notice`. DEBIAN-CVE, DLA e DTSA `local_only` finché non si chiarisce se il materiale del tracker, che ha licenza propria non dichiarata, è coperto (d1 §8b.4) | https://github.com/google/osv.dev/blob/master/vulnfeeds/DATA_LICENSE.md |
| **Ubuntu** (USN, OSV, OpenVEX, OVAL) | Canonical. Affidabilità alta | OSV: UBUNTU 71 121, USN 9 165, LSN 57. Ecosistemi `Ubuntu:22.04:LTS` e `Ubuntu:Pro:<release>` (con `ecosystem_specific.availability`). Versioni del pacchetto sorgente; i binari stanno in `ecosystem_specific.binaries`; `introduced` è sempre "0" | OSV e OpenVEX. Il JSON USN «can be changed at any time»: non va usato. OVAL | git `canonical/ubuntu-security-notices`, `Ubuntu/all.zip` di 954 527 818 B (oltre `DOWNLOAD_LIMIT` di 768 MiB, `daodan/security/transport.py:24`) · `modified_id.csv` · — | git | git; GCS senza firma | OSV, USN e VEX: CC BY-SA 4.0. OVAL: **non dichiarata** | sì | sì, con il materiale adattato sotto BY-SA | sì. Le correzioni Pro chiedono un abbonamento | `redistribute_share_alike`; OVAL `local_only` (non usato) | https://github.com/canonical/ubuntu-security-notices · https://documentation.ubuntu.com/security/docs/security-updates/osv/ |
| **Red Hat** (CSAF/VEX, Security Data API, OSV; RHSA/RHBA/RHEA) | Red Hat Product Security, `csaf_trusted_provider`. Affidabilità alta | OSV: 26 672 record (RHSA 26 198, **RHBA 374, RHEA 100**). Ecosistema per stream, per esempio `Red Hat:hummingbird:1`; purl `pkg:rpm/redhat/<nome>`; `fixed` con epoch `0:`. Il filtro attuale scarterebbe ogni prefisso: va dichiarato per ecosistema, con RHBA e RHEA | CSAF 2.0 advisory e VEX, OSV (da consumare «from OSV.dev»), OVAL v2 in «maintenance mode» e destinato alla deprecazione, `repository-to-cpe.json` | `archive_latest.txt` (`.tar.zst`) · `changes.csv`, `deletions.csv` · Security Data API `hydra/rest/securitydata` (limiti non documentati) | sì | `.sha256`, più firme `.asc` OpenPGP (200 su due campioni; chiave `77E79ABE93673533ED09EBE2DCE3823597F5EAC4`) | CC BY 4.0 secondo la pagina dati. Il documento CSAF dice «Copyright © Red Hat, Inc. All rights reserved.»: la discordanza va registrata | sì, con link all'originale | sì | sì | `redistribute`, registrando la discordanza | https://access.redhat.com/security/data · https://security.access.redhat.com/data/csaf/v2/provider-metadata.json |
| **Alpine SecDB** | Alpine. Affidabilità media: contiene **solo correzioni**, quindi l'assenza di un record non dimostra che il pacchetto sia sano | release dalla v3.2 alla v3.25 più edge, `main` e `community`. OSV: 12 039 `ALPINE-CVE`, `Alpine:v3.25`, purl `pkg:apk/alpine/<origine>?arch=source`. In `v3.25/main` 32 pacchetti hanno la chiave `"0"`, il cui significato non è accertato (aports #14479): non va letta come «corretto nella 0» | JSON `secfixes`; OSV | JSON per release · `last-update` · — | sì | solo TLS | CC BY-SA 4.0 (`license.txt`); OSV la mantiene | sì | sì, sotto BY-SA | sì | `redistribute_share_alike` | https://secdb.alpinelinux.org/ |
| **SUSE / openSUSE** | SUSE Product Security. Affidabilità alta | OSV: SUSE 25 283 e openSUSE 16 039 record; ecosistemi come `SUSE:Linux Enterprise Server 12 SP5-LTSS` | CSAF, CSAF VEX, OSV, OVAL. CVRF in uscita dopo il 2026 (non accertato) | `csaf.tar.bz2` (238M) e `csaf-vex.tar.bz2` (558M) · `changes.csv` per directory · — | sì | `.asc`, `.sha256` e `.sha512` sui tarball | CC-BY-4.0 dal 2021-05-12 (prima CC-BY-NC-4.0). Il documento CSAF dice «All rights reserved»: discordanza | sì | sì | sì | `redistribute`, registrando la discordanza | https://ftp.suse.com/pub/projects/security/ · https://www.suse.com/support/security/csaf/ |
| **AlmaLinux** | AlmaLinux OS Foundation | 7 031 record (ALSA 5 829, ALBA 980, ALEA 222). `AlmaLinux:10`, `fixed` senza epoch | OSV | git · git · — | git | git | MIT | nota MIT | sì | sì | `redistribute` | https://github.com/AlmaLinux/osv-database |
| **Rocky Linux** | RESF (Apollo) | 5 341 record (RLSA 5 313, RXSA 28). `Rocky Linux:9`, purl con `epoch=0` | OSV | endpoint OSV di Apollo e archivio OSV · `modified_id.csv` | sì | HTTPS | «BSD» secondo OSV. `rockylinux.org/licensing` dice BSD 3-Clause per gli elementi sviluppati dai contributori. Il LICENSE di `resf/distro-tools` comincia invece con «All rights reserved» | sì | probabile | probabile | `local_only`, per prudenza, finché RESF non conferma che i dati di Apollo sono BSD-3 | https://distro-tools.rocky.page/apollo/openapi/#osv · https://rockylinux.org/licensing |
| **Wolfi / Chainguard** | Chainguard. Affidabilità alta | Wolfi 386 954 record (315 MiB), Chainguard 1 590 986 (1,24 GiB) | OSV | archivio OSV, aggiornato «refreshed hourly» | sì | HTTPS | CC BY-NC-ND 4.0 più la «Chainguard License for Commercial Scanners». La seconda definisce gli scanner commerciali come fornitori di SCA e vieta che i dati siano «Modified, adapted, or used to create derivative works; or Distributed standalone or as part of any other offering» | — | **no** | **no** | `excluded`. La copertura Wolfi è una lacuna con causa `licence` | https://github.com/wolfi-dev/advisories |
| **Arch Linux** | Arch Security Team. Affidabilità media | pacchetti Arch (AVG e ASA). Non è in OSV | JSON proprio | `issues/all.json`, `advisory/json` | — | solo TLS | **non dichiarata** (il codice del tracker è MIT) | — | non accertato | non accertato | `local_only`, P3 | https://security.archlinux.org/ |
| **Azure Linux** | Microsoft | AZL 23 062 record, `Azure Linux:3`, anche con `last_affected` | OSV | git e OSV | git | git | MIT | nota MIT | sì | sì | `redistribute` | https://github.com/microsoft/AzureLinuxVulnerabilityData |
| **Mageia** | Mageia | MGASA 6 476 record, `Mageia:10` | OSV | archivio OSV | sì | HTTPS | **non elencata** nella pagina Data di OSV (non accertata) | — | non accertato | non accertato | `local_only`. Corregge d1 §8b.5, che la include nelle dimensioni senza una classe | https://google.github.io/osv.dev/data/ |
| **Distribuzioni minori in OSV con licenza dichiarata da OSV**: CleanStart, Echo, MinimOS, openEuler, Docker Hardened Images | i rispettivi vendor. Affidabilità non accertata | Echo 14 652, DHI 5 667; le altre non misurate. MinimOS e openEuler non sono aggiornati da più di 72 ore | OSV | archivio OSV | sì | HTTPS | secondo la pagina Data di OSV: CleanStart Apache 2.0, Echo CC-BY 4.0, MinimOS CC-BY 4.0, openEuler CC-BY 4.0, DHI Apache 2.0. Fonte primaria **non verificata** | secondo la licenza | sì, se la licenza è confermata | sì, se la licenza è confermata | `redistribute`, condizionata alla verifica della fonte primaria prima di abilitare la fonte. Nessun produttore registra oggi pacchetti di queste distribuzioni: P3 | https://google.github.io/osv.dev/data/ |
| **Alpaquita, BellSoft Hardened Containers** | BellSoft | non misurata | OSV | archivio OSV | sì | HTTPS | OSV elenca «BellSoft: MIT» senza dire quali ecosistemi copra (non accertato) | — | non accertato | non accertato | `local_only` finché non si conferma la copertura, P3 | https://google.github.io/osv.dev/data/ |
| **TuxCare, Root** | TuxCare, Root | Root: ROOT 21 754; TuxCare non misurata | OSV | archivio OSV | sì | HTTPS | **non elencate** nella pagina Data di OSV | — | non accertato | non accertato | `local_only`, P3 | https://osv-vulnerabilities.storage.googleapis.com/ecosystems.txt |

#### 4.2.4 Vendor e altre fonti

| Fonte | Provenienza e affidabilità | Copertura | Formato | Accesso (bulk · incrementale · API e limiti) | Storico | Integrità | Licenza dati | Attribuzione | Ridistr. | Comm./€ | Classe Daodan e motivo | URL ufficiale |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Microsoft MSRC CSAF** | Microsoft, `csaf_provider`. Affidabilità alta per i prodotti Microsoft | prodotti Microsoft. Azure Linux sta in OSV, riga sopra | CSAF 2.0 advisory e VEX | `/csaf/advisories`, `/csaf/vex` · `changes.csv` · — | sì | `.sha512` per documento (200). Sul campione `.asc` reindirizza (301) a `/csaf`: firma per documento non accertata. Chiave OpenPGP `7BF8E0B9…13EF9` nel provider-metadata | **non dichiarata**: TLP WHITE, «Public», disclaimer «as is» | — | non accertato | non accertato | `local_only`, fuori ambito | https://msrc.microsoft.com/csaf/provider-metadata.json |
| **Cisco CSAF** | Cisco | prodotti Cisco | CSAF 2.0 | il provider-metadata risponde 403 ai client automatici. Le directory annuali con `.sha512` e `.asc` risultano solo da ricerca (non accertato) | non accertato | non accertato | **non accertata** | — | non accertato | non accertato | `local_only`, fuori ambito | https://www.cisco.com/.well-known/csaf/ |
| **Siemens CSAF** | Siemens ProductCERT, `csaf_trusted_provider`. Affidabilità alta per i prodotti OT | 893 voci nel feed ROLIE TLP WHITE | CSAF 2.0 | feed ROLIE `ssa-feed-tlp-white.json` | sì | `.sha512` e `.asc` per documento (200) | condizioni Siemens: uso, ridistribuzione e modifica «including permission for commercial use», purché le modifiche siano tecnicamente corrette, lo scopo sia informare la propria organizzazione, le affiliate o i clienti, ci sia il link all'originale. Permesso revocabile | link obbligatorio | sì, con scopo limitato | sì, con scopo limitato | `local_only`: scopo limitato e revocabilità non si conciliano con un'edizione per chiunque. Fuori ambito | https://cert-portal.siemens.com/productcert/csaf/provider-metadata.json · https://productcert.siemens.com/terms-of-use/ |
| **Linux kernel CNA** | kernel.org: CVE per «any bugfix that they identify»; «the applicability … is up to the user» | kernel. OSV `Linux`: 36 266 record (CVE 20 355, GSD 13 575, UVI 2 336), range `GIT` senza `package`, 61 MiB | CVE 5 in `vulns.git`; OSV GIT | git `vulns.git`; archivio OSV | git | git | CVE-ToU (README di `vulns.git`) | come il CVE Program | sì | sì | fuori ambito: il kernel è dell'host (d1 §11.4). Se entrasse sarebbe `redistribute_with_notice` | https://docs.kernel.org/process/cve.html · https://git.kernel.org/pub/scm/linux/security/vulns.git |
| **OSS-Fuzz** | Google. Affidabilità alta, ma legata a un commit | 4 317 `OSV-`, di solito con range `GIT`. Negli archivi di linguaggio: PyPI 12, Go 1, oggi scartati (P3) | OSV | git e archivio OSV | git | git | CC BY 4.0 | sì | sì | sì | `redistribute`. Per le librerie native serve solo se un produttore registra repository e commit | https://github.com/google/oss-fuzz-vulns |
| **Bitnami vulndb** | Broadcom/Bitnami. Affidabilità media | BIT 10 837 record, `pkg:bitnami/<nome>`, `SEMVER`. «only for Bitnami packages installed on top of the operating system», con corrispondenza per CPE. Molte dismissioni nel 2025 | OSV | git e archivio OSV | git | git | Apache-2.0 (`LICENSE.md`) | NOTICE | sì | sì | `redistribute`. Serve un produttore che riconosca le immagini Bitnami: P3 | https://github.com/bitnami/vulndb |
| **Homebrew advisory-database** (non richiesta, ma presente in d1) | Homebrew. Affidabilità media: 17 918 record su 18 023 hanno `source = "matched"` | formule Homebrew. OSV `Homebrew` è nello schema ma non ha archivio | OSV | git (l'API JSON è privata) | git | git | CC0 1.0 | no | sì | sì | `redistribute`, P3 | https://github.com/Homebrew/advisory-database |

### 4.3 Condizioni di accesso alle API e diritti di riuso dei dati

Le condizioni d'accesso e i diritti di riuso sono due regimi distinti, e Daodan deve soddisfarli entrambi.
- L'**accesso** riguarda come si scarica: limiti di frequenza, chiavi, termini del sito.
- Il **riuso** riguarda che cosa si può fare con il dato una volta ottenuto: copiarlo, modificarlo, ridistribuirlo, venderlo.
- Un limite d'accesso non toglie i diritti di riuso, e una licenza permissiva non autorizza a ignorare i limiti d'accesso.

| Fonte | Accesso | Riuso | Conseguenza per Daodan |
|---|---|---|---|
| GHSA | ToS GitHub §H: limiti REST e GraphQL. Vietato condividere token per superarli. Per alto volume o rivendita GitHub «may offer subscription-based access» | CC BY 4.0 | catalogo da git o dall'archivio OSV, mai dall'API ad alto volume |
| OSV.dev | nessun limite dichiarato e nessun termine pubblicato. Che non esistano termini Google applicabili è non accertato | licenza della fonte, record per record | solo bulk e `modified_id.csv` |
| NVD | 5 o 50 richieste ogni 30 s, chiave legata a un indirizzo email | pubblico dominio negli USA, con notice richiesta | se mai, i feed JSON 2.0, non l'API |
| EPSS | API «for lookup, not bulk access», da non usare per tenere una copia locale | ToU FIRST: licenza revocabile, limitata allo scopo | solo il CSV giornaliero, che è già il canale usato (`sources.py:16`) |
| endoflife.date | 429 con `Retry-After`, ETag | MIT | richieste condizionali, già usate per ETag (`catalog.py:150-160`) |
| Packagist | 10 richieste concorrenti, `mailto=` | non dichiarato | `local_only`, e mai `packages[]` |
| Red Hat Security Data API | limiti non documentati | CC BY 4.0 | si usano i file CSAF o OSV, non l'API |
| GitLab gemnasium-db | download, mirror e strumenti automatici vietati | proprietaria | `excluded` |
| Sonatype Guide / OSS Index | token, piani a pagamento. Termini del sito 2017, applicabilità all'API non accertata | proprietaria | `excluded` |

Vale una regola trasversale, che discende dalla regola del proprietario e da D8: ogni API che si interroga per
pacchetto (`/v1/query` di OSV, `packages[]` di Packagist, l'endpoint `advisories` di pub.dev, `affects` di GitHub,
`conan audit`, deps.dev) invierebbe l'inventario del progetto a un terzo. Il passo 9 non le usa. Lo stesso vale per
gli oracoli dei benchmark. osv-scanner interroga deps.dev per default quando risolve le dipendenze transitive, quindi
B2 lo lancia **senza** quella risoluzione e sullo stesso export v1 dei componenti di `security.json` (D10).

Anche i controlli d'accesso del servizio di Daodan (grant, token, quote: `access.py:42-62`) regolano solo l'accesso. Non
concedono e non tolgono diritti sui dati (`docs/architecture/services/security.md:293`).

### 4.4 Verifica di `SOURCES` e di `NOTICE.txt`

Il file è `daodan/security/NOTICE.txt`; nella radice del repository non c'è un NOTICE.txt. Viaggia nel manifesto
firmato (`daodan/security/distribution.py:85-86`). `SOURCES` (`daodan/security/sources.py:17-25`) finisce nel manifesto
e nel rapporto (`daodan/security/scan.py:170`, `"attribution"`).

| Chiave | Valore attuale | Verifica del 2026-12-13 | Esito |
|---|---|---|---|
| `GHSA` | GitHub Advisory Database, `CC-BY-4.0`, https://github.com/advisories | CC BY 4.0; l'attribuzione si soddisfa con il link a github.com/advisories | corretto |
| `MAL` | OpenSSF Malicious Packages, `Apache-2.0` | `LICENSE` Apache 2.0, nessun NOTICE a monte. `NOTICE.txt:28` e seguenti riportano il testo completo | corretto. La licenza del contenuto `ghsa-malware` è non accertata |
| `PYSEC` | «PyPI Advisory Database», `CC-BY-4.0` | licenza corretta. Il nome coincide con quello di OSV; il README GitHub dice «Python Packaging Advisory Database» | corretto (nome: P3) |
| `RUSTSEC` | `CC0-1.0 / CC-BY-4.0 for GHSA content` | `LICENSE.txt` CC0 con l'eccezione GHSA; 33 record CC BY | corretto. La licenza per record non viene conservata (P3) |
| `cycles` | endoflife.date contributors, `MIT` | MIT; il testo è in `NOTICE.txt:19-26` | corretto |
| `kev` | CISA KEV, `CC0-1.0` | CC0, senza logo o sigillo | corretto |
| `epss` | FIRST EPSS / Empirical Security, «FIRST terms» | la licenza esiste (FIRST Services ToU v1.0.0) ma non è un identificatore SPDX. `NOTICE.txt:15-17` riporta lo scopo d'uso, non la revocabilità né la richiesta di attribuzione | vago (P3 il testo, P2 il problema di classe, sotto) |

L'avviso di modifica di `NOTICE.txt:1` («selected, normalized records») soddisfa CC BY 4.0 §3(a)(1)(B) e Apache-2.0
§4(b) per le modifiche di Daodan. Per le quattro fonti attive, licenze e note sono corrette (r1 §2.2, confermato
dalla verifica).

Correzioni e mancanze:

1. **P1 (latente) — nessuna classe di ridistribuzione.** `distribution.publish` (`distribution.py:66-86`) pubblica ogni
   feed con `checked`. `SOURCES` è solo informativo: non ha una classe e non blocca nulla. Basterebbe aggiungere una
   fonte BY-SA, `local_only` o vietata per ridistribuirla per errore. La correzione: classe per fonte (§4.1) e filtro in
   `publish`, prima di abilitare qualsiasi fonte fuori dalle quattro attuali (r2 P1-4).
2. **P2 — EPSS è oggi nell'edizione pubblicata.** La ridistribuzione rientra nello scopo «preventative cybersecurity»
   della licenza FIRST, ma quella licenza è revocabile e tace sull'offerta a pagamento. Con la classe `local_only` il
   feed `epss` esce dall'edizione del servizio centrale, e ogni client lo scarica da sé. Per un mirror a pagamento la
   questione è **bloccante** finché FIRST non dà un permesso scritto. La documentazione lo segnala già
   (`docs/architecture/services/security.md:291-293`).
3. **P2 — manca l'adattamento di OSV.** CC BY 4.0 §3(a)(1)(B) chiede anche di conservare l'indicazione delle modifiche
   precedenti. `NOTICE.txt:1` deve dire che i record arrivano già **adattati da OSV.dev** (versioni, purl, alias), e poi
   selezionati e normalizzati da Daodan (correzione 7 di r1-verify).
4. **P2 — l'App non mostra l'attribuzione.** `"attribution"` del rapporto (`scan.py:170`) non ha riferimenti in
   `viewer/`. Il link del finding punta a `https://osv.dev/vulnerability/<id>` (`daodan/security/matching.py:100`), non
   al record GHSA che GitHub indica per l'attribuzione. Che il solo NOTICE nel pacchetto basti per ciò che l'App mostra è
   non accertato (r1 P2-2).
5. **P1 all'estensione — prefissi accettati per ecosistema.** `ADVISORIES` (`sources.py:27`) è globale. Ogni prefisso
   che si accetta (GO, EEF, HSEC, JLSEC, RSEC, OSEC, DRUPAL, OSV-, DSA, USN, UBUNTU, ALPINE, RHSA, RHBA, RHEA, ALSA, SUSE,
   AZL…) chiede una riga in `SOURCES` con licenza verificata e una voce in `NOTICE.txt` **nello stesso cambio** (r1 P1-2,
   r2 P1-2).
6. **P2 — `SOURCES` mescola due spazi di nomi**: i prefissi degli avvisi (`GHSA`) e le chiavi dei feed (`kev`). Non ha
   campi per la classe, l'identificatore SPDX della licenza e il testo di notice obbligatorio. Va riportato nel registro
   per fonte proposto da d1 §8b.4 (`advisories.license` per record).
7. **P3 — testi da aggiungere quando le fonti entrano**:
   - la notice NVD, alla lettera;
   - la designazione di copyright MITRE e la CVE ToU;
   - il riferimento CC BY-SA 4.0 per i feed di Ubuntu e Alpine;
   - la licenza del sito Debian per le DSA;
   - la nota MIT di AlmaLinux e Azure Linux;
   - il riferimento Apache-2.0 per Bitnami e DHI;
   - per KEV la frase sul logo CISA e sul sigillo DHS (consigliata, non obbligatoria).
8. **P2 — la gravità non dipende dalla licenza, ma la scelta della fonte conta.** `sources.py:51` legge
   `database_specific.severity`, un campo che GitHub dichiara «internal use only». Va preso il vettore `severity` dello
   schema OSV (r1 P2-1).

### 4.5 Obblighi per un mirror a pagamento

Valgono per la modalità centrale, cioè `daodan security serve` offerto a terzi dietro compenso. Si aggiungono alle
condizioni della modalità autonoma e offline.

1. **Si fa pagare il servizio, non i diritti.** Il prezzo copre aggiornamento, firma, disponibilità e supporto. CC BY
   4.0 §2(a)(5)(B) vieta di imporre a chi riceve il materiale «additional or different terms or conditions» o
   «Effective Technological Measures». Il contratto non può vietare al cliente di ridistribuire i record CC BY o CC
   BY-SA. L'edizione consegnata non va cifrata né legata a un DRM. La firma Ed25519 garantisce l'integrità e non limita
   alcun diritto. Che un token d'accesso al server valga come «Effective Technological Measure» è **non accertato**.
   Si tratta prudentemente come misura d'accesso al servizio, non come restrizione sui dati già consegnati.
2. **Attribuzione completa in ogni edizione.** Il `NOTICE` deve coprire ogni fonte presente, con link, licenza,
   avviso di modifica proprio e di OSV, e testo integrale di Apache-2.0 e MIT. Il manifesto porta la licenza per feed.
3. **Share-alike isolato.** Ubuntu e Alpine stanno in file di feed separati, e il materiale adattato è dichiarato CC
   BY-SA 4.0. Se il catalogo SQLite del client, che fonde i feed, sia nel suo insieme «Adapted Material» è **non
   accertato**. Per questo la licenza viaggia per record (`advisories.license`).
4. **Le classi `local_only` ed `excluded` non entrano mai nell'edizione.** Le classi `local_only` sono EPSS, Rocky,
   Siemens, DEBIAN-CVE e DLA, il tracker Debian, Arch, MSRC, Cisco, OVAL Ubuntu, Mageia, BellSoft, TuxCare, Root,
   l'API Packagist e CPANSA-DB. Le `excluded` sono Wolfi/Chainguard, GitLab gemnasium-db, Sonatype, Snyk e RubySec in
   diretta. Ogni client scarica da sé le `local_only`. Un'edizione per tenant non basta: quei dati non si ridistribuiscono
   affatto (d1 §8b.3).
5. **Notice prescritte.** Per NVD, se usato, la frase «This product uses data from the NVD API but is not endorsed or
   certified by the NVD.», mostrata in modo evidente. Il nome NVD non deve suggerire un avallo. Per la CVE ToU, il
   copyright MITRE e la licenza in ogni copia. Per KEV, niente logo CISA e niente sigillo DHS. Per Siemens, se mai
   cambiasse classe, il link all'originale.
6. **Discordanze registrate.** Per Red Hat e SUSE la pagina dati dice CC BY 4.0, ma i documenti dicono «All rights
   reserved». Per il mirror vale la dichiarazione della pagina dati, con la discordanza scritta nel registro delle fonti
   e il link all'originale.
7. **Bulk dai canali giusti.** Si scarica dal bucket GCS di OSV e dai repository git, mai dall'API GitHub ad alto volume
   (ToS §H) né dall'API EPSS.
8. **Riservatezza (D8).** Il servizio distribuisce soltanto il catalogo firmato e per default non riceve mai inventari,
   manifesti o nomi di progetto. Un'eventuale API di scansione SBOM, che accetti un inventario e restituisca i finding,
   è una **decisione aperta**. Chiede un ADR proprio e l'approvazione della persona, e cambierebbe sia la riservatezza
   sia il profilo di licenza: il servizio consegnerebbe risultati invece di dati.
9. **Revisione legale prima del lancio.** Questa analisi non la sostituisce. Deve coprire almeno i punti 1, 3 e 4 e le
   condizioni del §4.6 che riguardano fonti presenti nell'edizione.

### 4.6 Condizioni non accertate

Accesso e termini:
- Termini di servizio e licenza propri di OSV.dev. Limiti di frequenza di `api.osv.dev`, del bucket e di `vuln.go.dev`.
- Termini specifici di Sonatype Guide / OSS Index (oggi si conoscono solo i termini del sito, del 2017).
- Limiti della Security Data API di Red Hat.
- Termini e limiti di `conan audit`.
- Termini di nuget.org per il riuso massivo della risorsa VulnerabilityInfo.
- Stato di pubblico dominio dei dati NVD fuori dagli USA. Causa del `.meta` del feed NVD `modified` fermo al 2026-12-10.

Licenze dei dati:
- Tracker Debian; DEBIAN-CVE, DLA e DTSA dentro la conversione OSV.
- Arch, MSRC, Cisco, OVAL Ubuntu.
- Mageia, TuxCare, Root.
- Copertura di «BellSoft: MIT» per Alpaquita e BellSoft Hardened Containers.
- Fonti primarie di CleanStart, Echo, MinimOS, openEuler e DHI (oggi si conosce solo la pagina Data di OSV).
- Licenza dei dati di Rocky Apollo (OSV dice BSD; il LICENSE del codice dice «All rights reserved»).
- Licenza dell'API Packagist; licenza del contenuto `ghsa-malware` importato nei record MAL.
- Applicazione dell'Artistic-2.0 §4 alle righe normalizzate di CPANSA-DB.
- Licenza dello storico EPSS su `empiricalsec/epss_scores`.

Uso commerciale:
- Ridistribuzione di EPSS in un'offerta a pagamento (serve un permesso scritto di FIRST).
- Quale testo prevalga tra la pagina dati e i documenti CSAF di Red Hat e SUSE.
- Presenza di testo OSVDB nei GHSA derivati da RubySec.

Obblighi del mirror:
- Se un token d'accesso conti come «Effective Technological Measure» (CC BY §2(a)(5)(B)).
- Se il catalogo che fonde i feed sia «Adapted Material» BY-SA nel suo insieme.
- Se il NOTICE nel pacchetto basti per ciò che l'App mostra.

Integrità:
- Assenza formale di firme sui dati OSV, GHSA, Go, RustSec e PyPA. Firme dei commit nei repository git.
- Firma per documento dei CSAF MSRC.
- Directory annuali e firme dei CSAF Cisco.

Contenuto e cadenza:
- Cadenza di Vulnrichment; cadenza notturna e fine di CVRF per SUSE.
- Quanti CNA compilano il PURL in CVE 5.2.
- Significato ufficiale della chiave `"0"` nell'Alpine SecDB (aports #14479).
- Presenza dei soli GHSA *reviewed* negli archivi degli ecosistemi non misurati.
- Ecosistema in cui OSV pubblica gli avvisi PSF.
- Copertura di JSR in GHSA. Copertura di Clojars e Google Maven nell'ecosistema OSV `Maven`.

Standard:
- Stato normativo di VERS fuori da ECMA-428.
- Se la 1ª edizione pubblicata di ECMA-428 contenga l'allegato VERS che si legge sul sito di TC54.
- Esistenza di feed CLE pubblici.

Fuori dalla matrice e non valutate: ENISA EUVD (licenza e API), Amazon Linux ALAS (feed e licenza).
