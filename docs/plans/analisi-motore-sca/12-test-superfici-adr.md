## 12. Piano dei test e dei benchmark

Il piano segue tre regole di `AGENTS.md`: Verify su `develop` resta minimo («Verify su develop: test minimi»), ogni
prova che sostiene un risultato resta nel repository come test o benchmark che si riesegue («Principi di lavoro»), e
ogni comando che può eseguire codice del progetto gira solo in Kiri, con un test che lascia un segno («Regola
invalicabile»). I test non si eseguono su questa macchina: li esegue la CI, oppure una sessione cloud o una
[prova vera](../../development.md#real-proofs) quando servono strumenti veri (`AGENTS.md`, «Nothing is compiled on this
machine»). Gli identificativi PRB e LAC rimandano ai §5 e §6.

### 12.1 Livelli, dove girano e quanto costano

| Livello | Dove gira | Che cosa prova | Vincoli | Dove si scrive |
|---|---|---|---|---|
| **L0 Verify** | Ubuntu, a ogni push su `develop` (`.github/verify.json:18`) | solo funzioni pure: registro, adattatori su vettori fissi, parsing OSV su fixture sintetiche, matcher, catalogo SQLite in `tmp_path`, `refuse()` sulla sua tabella di decisione, contratti JSON Schema, CLI chiamata nel processo, funzioni pure della GUI | niente rete, sottoprocessi, container o download. Fixture OSV sotto 200 kB in tutto (proposta) | `tests/test_security.py`, `tests/test_security_transport.py`, `tests/test_versions.py`, più un nuovo `tests/test_security_contract.py` aggiunto alla stessa riga di Verify. GUI: `viewer/test/*.test.ts` (`npm test`, `viewer/package.json:7`) |
| **L1 Strumenti veri** | `python -B -m pytest <test> -q` in una sessione cloud; con Kiri, una [prova vera](../../development.md#real-proofs) avviata a mano quando il proprietario la chiede | pipeline completa, differenziali con il comparatore ufficiale nel container, controllo preventivo in Kiri con i segni, produttori nuovi, MCP e HTTP dell'App, dati OSV vivi | si avvia prima del merge di una modifica che tocca matcher, adattatori, produttori o preparazione | marker `security_integration`, già dichiarato in `pyproject.toml:25-26` |
| **L2 Release** | `release.yml` su Ubuntu (`.github/release.json`) | flusso della pagina «Sicurezza dipendenze» nel browser (`npm run test:ui`, `viewer/test/browser.mjs`) | nessun test SCA nuovo, salvo i casi Playwright della pagina | `viewer/test/browser.mjs` |
| **L3 Benchmark** | come L1, script in `benchmarks/dependency-check/<nome>/` | misure su progetti reali, parità con osv-scanner e con gli auditor nativi, prestazioni | README con la regola di decisione scritta e committata **prima** della prima misura, `results.csv` committato. Strumenti esterni da release a versione e hash fissati, mai compilati qui | `benchmarks/dependency-check/` (nuovo; non `benchmarks/package-security/`, che riguarda i file `.daodan` di esempio) |

**Dipendenze di Verify.** La riga `prepare` di oggi installa `pytest jsonpointer==3.0.0 'cryptography>=43'
semver==3.0.4 node-semver==0.9.2 poetry-core==2.5.0 'packaging>=26.4'` (`.github/verify.json:7`). La validazione
dei contratti aggiunge `jsonschema`, che è già una dipendenza del prodotto (`pyproject.toml:12`). Le altre librerie
che il modello richiede (`packageurl-python` 0.17.6 per la codifica PURL, `cyclonedx-python-lib` 11.14.0 per
l'esportazione, Appendice C) entrano nella riga solo nella modifica che le porta nel prodotto, dichiarate. `hypothesis`
non c'è: le proprietà si provano su griglie deterministiche con `itertools`, come il differenziale npm esistente
(`tests/test_versions.py:114-144`).

**Regola di bilancio (proposta).** Un test entra in L0 solo se non esegue processi e non usa la rete. Dopo ogni
modifica si legge nella prima corsa di CI il tempo del comando pytest di sicurezza. Se cresce di oltre 10 s rispetto
alla corsa precedente, i casi più lenti passano a L1. Il tempo di oggi è **non accertato**: la prima lettura fa da base.

**Copie di dati pubblici nei test.** L'elenco `ecosystems.txt` del bucket OSV (45 ecosistemi con archivio), l'indice
dei 43 tipi PURL e il pattern `$defs/prefix` dello schema OSV 1.9.3 si copiano in `tests/fixtures/osv/` con data e URL
accanto. Un test L1 li riscarica e fallisce se sono cambiati, così la copia non invecchia senza che nessuno lo veda.

### 12.2 Registro degli ecosistemi e guardia della regola del consumatore (L0)

| ID | Test | Che cosa fallisce se è rotto | Problema |
|---|---|---|---|
| T-REG-1 | un ecosistema è abilitato solo se ha `osv` **e** `versions.supports(scheme)` | un archivio abilitato senza comparatore | PRB-10 |
| T-REG-2 | ogni prefisso dichiarato rispetta il pattern `$defs/prefix` copiato | un prefisso scritto male che filtra un feed in silenzio | PRB-03 |
| T-REG-3 | ogni `osv` del registro è nell'elenco dei 45 archivi; ogni `purl_type` è nell'indice dei 43 tipi. Casi fissi: `opam`, `luarocks`, `vcpkg`, `bazel`, `otp` presenti; `helm`, `bioconductor`, `githubactions` assenti | un ecosistema senza archivio dichiarato coperto; un tipo PURL inventato | PRB-57, PRB-34 |
| T-REG-4 | per ogni ecosistema con `allowed_origins` solo quelle origini danno `checked`; ogni altra dà `unsupported_source` con `git_source`, `path_source` o `private_registry` | crate git confrontata con crates.io (D3) | PRB-13 |
| T-REG-5 | `ecosystems.purl()` riproduce i casi della suite ufficiale purl-spec per i tipi abilitati (scope npm, PEP 503, namespace Maven, `oci` senza namespace) e l'ordine dei qualificatori di ECMA-427 2ª edizione | concatenazione a mano (`daodan/security/scan.py:117`) | PRB-34 |
| T-REG-6 | **guardia del consumatore**: un test legge con `ast`, il parser ufficiale di Python, ogni modulo di `daodan/security/`. Fallisce se il modulo importa `daodan.core.premap.*`, `daodan.core.preparation.*`, `subprocess` o `glob`, o se chiama `open`/`read_text` fuori da catalogo, distribuzione e servizio. Le eccezioni sono elencate una per una con il motivo | il ritorno di una lettura di lockfile come `daodan/security/preflight.py:16-19` | PRB-23 |
| T-REG-7 | **guardia dei comparatori**: lo stesso lettore `ast` fallisce se un modulo fuori da `daodan/core/versions.py` importa `packaging.version`, `packaging.specifiers`, `semver`, `nodesemver` o `poetry.core.constraints`. Le eccezioni dichiarate (`container.py:1564-1568`, `indexers/go.py:322`, `indexers/java.py:106-107`, c2 §3.2) stanno nell'elenco con il motivo | un tredicesimo comparatore | PRB-11 |

T-REG-7 vede solo gli import. I confronti scritti a mano su tuple di interi (per esempio `numeric_release`, PRB-95)
non si riconoscono con una regola sintattica senza scriverne una a mano sulla forma del caso, che la regola d'oro
vieta. Quei casi si chiudono uno per uno nella modifica di PRB-11 e si controllano in revisione.

### 12.3 Adattatori di versione (L0 e L1)

**L0: vettori fissi e assiomi d'ordine**, per ogni schema abilitato.

1. **Vettori ufficiali.** Gli esempi della documentazione dello schema (PEP 440, `pom.html` per Maven, i documenti di
   Go e NuGet, RubyGems, Debian Policy §5.6.12) e i file `semantic/testdata/<eco>-versions.txt` di OSV-SCALIBR
   (Apache-2.0), copiati con l'attribuzione nel README delle fixture. Come quei file vengano generati è **non
   accertato**: valgono come casi, non come oracolo.
2. **Assiomi su una griglia** di circa 30 versioni per schema: riflessività, antisimmetria e transitività di `compare`
   su tutte le terne (27.000 confronti, stima), più `parse(str(v)) == v`.
3. **Ruolo.** `parse(scheme, role, text)` rifiuta un ruolo mancante. `declared` e `minimum` non sono mai confrontabili
   come release (PRB-44).
4. **Casi noti delle verifiche.** python-semver 3.0.4 ignora i build metadata, mentre Pub e Julia li ordinano; la
   chiave `"0"` di Alpine secdb non vale come «corretto nella 0»; in Hackage e CRAN `1.0 < 1.0.0`; `1.21rc1` non
   diventa `(1, 21)` (PRB-95); `3.13.0rc1` si classifica con PEP 440, non con SemVer (PRB-96).

**L1: differenziale contro il comparatore ufficiale nel container.** Lo schema è quello del test npm esistente
(`tests/test_versions.py:114-144`, 394 richieste × 384 release). Si usano una griglia di versioni (prerelease, epoche,
revisioni, `~`, `^`, zeri, qualificatori, maiuscole) e i confini reali estratti dall'`all.zip` OSV dello stesso
ecosistema. Lo strumento ufficiale gira nell'immagine fissata e l'esito si confronta caso per caso.

| Schema | Oracolo nel container | Stato | Problema |
|---|---|---|---|
| node-semver | `semver` di npm | esiste, ma non gira su `develop` né a ogni aggiornamento di `node-semver` | PRB-46 |
| PEP 440 | `packaging` di PyPA e `uv pip compile` | da scrivere | PRB-45 |
| Cargo | crate `semver` della versione di Cargo fissata | da scrivere | PRB-45 |
| Go | `golang.org/x/mod/semver.Compare` | nella modifica che abilita Go | PRB-12 |
| Maven | `ComparableVersion` di `maven-artifact` | nella modifica che abilita Maven | PRB-12 |
| NuGet | `NuGet.Versioning` in uno script `dotnet` | nella modifica che abilita NuGet | PRB-12 |
| RubyGems | `Gem::Version` | nella modifica che abilita RubyGems | PRB-12 |
| dpkg, RPM, apk | `dpkg --compare-versions`, `rpm.vercmp`, `apk version -t` | nella modifica che abilita il sistema | PRB-12, PRB-22 |
| Composer | `composer/semver` | nella modifica che abilita Packagist | PRB-12 |

**Regola.** Uno schema si abilita solo con il 100% di accordo sulla griglia e sui confini reali (B1, §12.13). Una
differenza è ammessa solo se è un difetto dello strumento, scritto come riga di `docs/upstream-gaps.md` secondo la
regola del 2026-12-10. Ogni port fedele in Python ha la sua riga nello stesso registro; oggi è una proposta (c2-verify
V-10), che l'ADR A4 rende un obbligo (§14).

### 12.4 Parsing dei record OSV (L0, fixture sintetiche)

Le fixture sono record minimi costruiti sullo schema OSV 1.9.3 con gli helper `_record`/`_zip` già usati in
`tests/test_security.py` (intorno alla riga 595). Non sono copie di record reali, quindi non c'è licenza da gestire.

| Fixture | Esito atteso | Problema |
|---|---|---|
| record senza `affected` (lo schema richiede solo `id` e `modified`) | ignorato senza errore, non conta in `rejected` | PRB-02 |
| record con `ranges[].type` o `package.name` mancante | `rejected` con il motivo; il feed resta `ready` sotto la soglia | PRB-02 |
| record rifiutato da `encode` (alias vuoto, versione non stampabile) | `rejected`; gli altri record dell'archivio entrano | PRB-02 |
| archivio con il 2% di record malformati, sopra la soglia | feed `failed`; resta l'edizione precedente. La soglia si fissa prima della misura B4 | PRB-02 |
| RustSec con `affected[].database_specific.informational` = `unmaintained`, `unsound` o `notice` | va in `notices`, non in `findings`; non cambia lo stato del componente né il codice d'uscita | PRB-01 |
| record `withdrawn` | nessun finding; resta nel catalogo per il diff | — |
| prefisso fuori dall'elenco del registro, nello stesso archivio | conteggio `source_prefix_ignored` visibile per feed, mai scartato in silenzio | PRB-03 |
| intervallo solo `GIT` o di tipo ignoto | conteggio `range_type_ignored` per feed | PRB-82 |
| `database_specific.source` o fonte ignota del record | il record entra con la fonte dichiarata `unknown`; nessuna classe di ridistribuzione `redistribute` per default (ADR A8) | PRB-06 |
| evento `limit` dopo `introduced`; `limit: "*"` | `limit` è un tetto globale; `"*"` è infinito (schema 1.9.3) | PRB-88 |
| eventi in ordine sparso | stesso esito dell'ordine canonico | PRB-39 |
| `fixed` senza un `introduced` prima | qualità del record `malformed_range`; il pacchetto non diventa incerto per intero | PRB-39 |
| solo `versions` esplicite | uguaglianza di precedenza dove lo schema la definisce, testuale altrimenti; `1.2.3+meta` secondo la scelta scritta di PRB-89 | PRB-89 |
| ecosistema con release (`Debian:12`, `Alpine:v3.22`, `Ubuntu:22.04:LTS`) | instradato al feed della release; un componente senza release dà `release_unknown` | PRB-04 |
| `aliases` fra GHSA, CVE e PYSEC; `upstream` | un solo gruppo d'alias con il primario secondo il registro; `upstream` resta arricchimento, mai unito al gruppo | PRB-05, PRB-92 |
| Go con `review_status: UNREVIEWED` e `custom_ranges` | `review_status` conservato; `custom_ranges` conservato e contato | PRB-29 |
| `severity` solo in `database_specific`, o solo CVSS di primo livello | `severity` normalizzata con la fonte | PRB-28 |
| record oltre 16 MiB | `rejected` con `too_large` | — |

### 12.5 Matcher: proprietà (L0) e parità (L3)

Proprietà su una griglia di record generati (eventi × versioni × ordine):

1. **Monotonia.** Aggiungere un `fixed` o un `limit` non aggiunge mai versioni colpite. Aggiungere un `introduced`
   non ne toglie mai.
2. **Invarianza all'ordine** degli eventi e dei record dell'archivio.
3. **Chiusura.** `introduced: 0` senza `fixed` colpisce ogni versione analizzabile. Una versione che lo schema non sa
   leggere dà `possible` con `uncomparable_record`, mai `checked`.
4. **Nessun `checked` senza le tre precondizioni** del §7.13: origine consentita, ruolo confrontabile, feed `ready`.
   È la proprietà che protegge dai falsi negativi silenziosi.
5. **`affected` vince su `stale`.** Un record che colpisce resta un finding anche con il feed vecchio, con
   `feed_stale` accanto. Senza record, un feed vecchio dà `stale`, mai `checked` (§9.6).
6. **`used` non è mai la versione confrontata** (D6). Un componente con sole prove `referenced` o `observed` dà
   `unresolved_version` con `reference_version_unreliable` o `observed_identity_unresolved` (PRB-16, PRB-47).
7. **Gruppo d'alias** indipendente dall'ordine di arrivo dei record.

La parità con un riferimento esterno non si fa con una seconda implementazione dentro i test, che violerebbe «una sola
implementazione per algoritmo» (`AGENTS.md`). Si fa nel benchmark B2.

### 12.6 Catalogo: integrità e ripristino (L0)

| ID | Caso | Esito atteso | Problema |
|---|---|---|---|
| T-CAT-1 | catalogo senza `user_version` o con lo schema v1 | schema v2 vuoto, `update` completo richiesto, tabella `replica` conservata per l'anti-rollback | PRB-37 |
| T-CAT-2 | interruzione fra la scrittura delle righe nuove e la cancellazione delle vecchie | nessuna edizione mista; i lettori WAL vedono la precedente | PRB-37 |
| T-CAT-3 | risposta 304 dopo un tentativo fallito | lo stato `failed` resta: l'ETag rifiutato è separato da quello dell'ultimo successo (`daodan/security/catalog.py:183-186`) | PRB-83 |
| T-CAT-4 | stesso GHSA in npm e in Maven | una riga in `advisories`, due in `affected` | PRB-35 |
| T-CAT-5 | `modified_id.csv` sintetico con cursore | si scaricano solo gli ID più recenti; ci si ferma alla prima riga più vecchia | PRB-35 |
| T-CAT-6 | ID sparito dall'archivio alla riconciliazione | rimosso; un ritirato resta con `withdrawn` | PRB-35 |
| T-CAT-7 | manifesto firmato con una fonte sconosciuta | **oggi** rifiuto di tutta l'edizione (`tests/test_security.py:345-370`, caso `unknown`). **Con l'ADR A2 accettato**: la fonte si ignora con la lacuna `unknown_source_skipped`; firma e digest delle fonti note si verificano comunque. Il test esistente cambia solo con l'ADR accettato | PRB-07 |
| T-CAT-8 | `restore` di un'edizione vecchia ripubblicata | accettata solo con un `issued` nuovo | — |
| T-CAT-9 | fonte `local_only` o `excluded` | assente dal bundle pubblicato; `NOTICE` con «adapted from OSV.dev» e i testi di attribuzione | PRB-06, PRB-81 |
| T-CAT-10 | feed con un limite proprio nel registro (Ubuntu, 954.527.818 B compressi) | il limite globale di 768 MiB (`daodan/security/transport.py:24`) non blocca un feed con limite più alto; lo zip si legge a flusso | PRB-08 |
| T-CAT-11 | conteggio incoerente in una sola fonte | solo quell'ecosistema diventa `unavailable`, non tutta l'edizione | PRB-36 |
| T-CAT-12 | feed in errore ma non ancora oltre `STALE` | `feed_degraded`, distinto da `feed_stale` | PRB-90 |
| T-CAT-13 | `sync --from <file>` con un'edizione firmata esportata (proposta, §8.15 D-off) | stessa verifica di chiave, digest, conteggi e anti-rollback del sync di rete | — |

### 12.7 Contratti (L0)

- Gli JSON Schema di `daodan/security/v2` e dell'inventario `daodan/dependencies/v1` (percorsi proposti; collocazione
  dell'inventario secondo §8.5, opzione B) si validano con `jsonschema` su ogni stato: `ready`, `partial`,
  `unavailable`, `needs_refresh`, ricontrollo, riassunto del piano.
- Invarianti del §9.3, un caso ciascuno: `compare.version` uguale alla versione del PURL; `compare.kind` solo
  `installed`, `locked` o `resolved`; `environment` presente su ogni prova `installed`, `distributed` e `observed`;
  `location` su ogni `installed` e `distributed`; nessun percorso assoluto.
- **Identità (D5).** `component_id` cambia se cambia l'origine (crate git contro crates.io), l'ambiente
  (`project-image:<digest>` contro `kiri:<digest>`) o la posizione di una copia installata (due `node_modules`). Resta
  uguale fra due analisi dello stesso inventario e fra due edizioni del catalogo (PRB-14).
- **Migrazione.** Ogni fixture v1 di `tests/test_security.py` passa per l'adattatore in lettura v1 → v2 e dà un
  documento v2 valido, marcato `legacy`, con `origin.canonical = "unknown"` per crates e PyPI (§9.7 punto 7).
- **Diff.** `scan.diff(before, after)` classifica ogni finding come `new`, `resolved`, `changed` o `unchanged` per
  gruppo d'alias e `component_id` (§9.7 punto 6).
- **GUI.** Un `node:test` legge l'enum di `coverage` e `reason_code` dallo schema e fallisce se `labels`
  (`viewer/app/security.ts:34-51`) non ha una traduzione per ogni valore (PRB-100).

### 12.8 Integrazione della pipeline (L1, `security_integration`)

Ogni caso parte da un progetto sintetico in `tmp_path` con un catalogo sintetico, come
`test_declaration_only_scan_reaches_the_user_with_the_specific_release` (`tests/test_security.py:595`).

| ID | Scenario | Esito atteso | Problema |
|---|---|---|---|
| T-PIPE-1 | produttore assente: record del pre-map mancante | `unavailable`, `reason_code` esplicito, busta v2 completa, nessuna eccezione nelle superfici | PRB-67 |
| T-PIPE-2 | analizzatore del passo 6 fallito o chiuso per memoria | `producers[].state = failed` con `evidence_not_collected`; l'ecosistema perde solo quel livello di prova; la causa memoria arriva alla persona come la scrive il launcher | PRB-49, PRB-27 |
| T-PIPE-3 | passo 4 fallito (`StepFailed`) o eccezione inattesa in `link_calls` | il passo 9 gira e risponde `unavailable` con la causa | PRB-64 |
| T-PIPE-4 | feed di un ecosistema più vecchio di 86.400 s | quell'ecosistema `stale`, gli altri `checked`; KEV o EPSS scaduti non rendono `partial` il verdetto sulle vulnerabilità | PRB-40 |
| T-PIPE-5 | ricontrollo dell'inventario salvato **con la cartella del progetto rinominata e non leggibile** | stesso `inventory.digest`, `origin: "recheck"`, finding nuovi se l'edizione cambia; nessuna lettura di file del progetto | PRB-38 |
| T-PIPE-6 | registro che abilita un ecosistema dopo l'analisi | i componenti `unsupported_ecosystem` con release e origine diventano confrontabili al ricontrollo | §9.7 punto 4 |
| T-PIPE-7 | manager Renovate senza mappatura (`nix`) | voce in `unowned` con `no_producer` o `manager_not_mapped`, visibile; `partial` resta `partial` | PRB-17 |
| T-PIPE-8 | crate da git con lo stesso nome di una crate colpita | `unsupported_source` con `git_source`, nessun finding | PRB-13 |
| T-PIPE-9 | scrittura di `security.json` fallita | il file precedente si rimuove o si marca; il riassunto dice `unavailable` | PRB-74 |
| T-PIPE-10 | `needs_refresh` dal ricontrollo HTTP e MCP | busta v2 completa con `state: "needs_refresh"` | PRB-25 |
| T-PIPE-11 | catalogo assente | inventario comunque visibile, stato `unavailable` con `catalog_missing` | — |
| T-PIPE-12 | dipendenze dell'immagine di Kiri | ambiente `kiri:<digest>`, stato `excluded` con `analysis_environment`, fuori dal conteggio del progetto | PRB-21 |

### 12.9 Controllo preventivo di Kiri (L0 la decisione, L1 l'effetto)

La funzione `security.refuse(ecosystem, coordinates, *, edition)` (§8.4) è pura: la sua tabella di decisione si prova
in L0 su un catalogo SQLite sintetico. Che il comando protetto **non parta** si prova in L1, con Kiri vero.
I test non eseguono codice malevolo vero. Il catalogo sintetico contiene un record `MAL-…` che colpisce una release
pubblica reale e piccola.

**L0, tabella di decisione (D1).** Ogni riga vale per ciascuna forma d'intervallo OSV del record: versioni esplicite,
`introduced`/`fixed`, `last_affected`, `limit`.

| ID | Feed | Record MAL che combacia | Esito | Lacuna |
|---|---|---|---|---|
| T-REF-1 | `ready` | sì | blocco della radice | `malicious_dependency_refused` con il link al record |
| T-REF-2 | `stale` | sì | blocco: il record è prova positiva qualunque sia l'età | `malicious_dependency_refused` più `feed_stale` |
| T-REF-3 | `ready` | no | si procede | nessuna |
| T-REF-4 | `stale` | no | si procede (fail-open), mai «verificato» | `dependency_check_unavailable` con `feed_stale` |
| T-REF-5 | `missing` o catalogo assente | — | si procede | `dependency_check_unavailable` con `feed_missing` o `catalog_missing` |
| T-REF-6 | `ready` | record MAL non confrontabile per lo schema | si procede | `dependency_check_unavailable` con `uncomparable_record` |
| T-REF-7 | `ready` | solo un record GHSA ordinario | si procede, sempre; la vulnerabilità va nel rapporto finale | nessuna |
| T-REF-8 | `ready` | MAL, ma coordinata da registro privato, da git o con nome solo simile | nessun confronto | `unsupported_source` |
| T-REF-9 | — | coordinata con intervallo o tag mobile al posto della release | nessun confronto: `refuse()` accetta solo release esatte | — |

Oggi il codice diverge su tre righe: T-REF-5 (catalogo assente senza lacuna, `daodan/security/preflight.py:13-15`;
lo conferma l'ultima asserzione di `test_npm_preflight_uses_the_effective_lock_and_keeps_unverifiable_roots`,
`tests/test_security.py:737`), T-REF-2 e T-REF-4 (il feed `stale` non lascia `feed_stale`, `preflight.py:21-22`).
PRB-23, PRB-24 e PRB-63 li correggono.

**L1, effetto in Kiri con i segni.** Sul modello di
`test_npm_preflight_excludes_only_affected_public_roots_before_install_and_rebuild` (`tests/test_security.py:719`), che
oggi prova il piano (`preparation.node_prepare`), il test L1 esegue il ripristino vero in Kiri. Ogni progetto di prova
ha due radici. Ciascuna dipende da un pacchetto locale con uno script d'installazione che scrive un file segno. La
radice colpita non deve lasciare il segno; la radice di controllo deve lasciarlo, e così prova che il meccanismo del
segno funziona. Un terzo controllo fallisce se un segno compare sul file system dell'host (regola invalicabile).

| ID | Produttore che chiama `refuse()` | Coordinate passate | Esito atteso |
|---|---|---|---|
| T-KIRI-1 | preparazione npm (`daodan/core/preparation/node.py`) | `npm_lock.locked(..., public_only=True)`, spostato da `preflight.py` (PRB-23) | `npm ci` e il rebuild non partono per la radice colpita; segno assente; la radice di controllo si installa |
| T-KIRI-2 | npm, catalogo assente | qualsiasi | installazione eseguita; lacuna `catalog_missing` nel rapporto finale |
| T-KIRI-3 | npm, feed `stale` con il record | release colpita | blocco più `feed_stale` |
| T-KIRI-4 | pnpm, Yarn, Bun | selezioni lette dal lock con lo strumento ufficiale nel container | come T-KIRI-1. Abilitabile solo con il produttore delle coordinate (PRB-50 o PRB-18) |
| T-KIRI-5 | PyPI (`uv sync`, build di sdist) | `pylock.toml` di `uv export` | `uv sync` non parte per la radice colpita (dipende da PRB-19) |
| T-KIRI-6 | crates.io | `cargo metadata --locked --format-version 1`, con `source` | la compilazione di `build.rs` e delle proc-macro non parte. Che `cargo metadata` non esegua `build.rs` è **non accertato**: una crate di prova con un `build.rs` che scrive un segno lo verifica. Se il segno compare, le coordinate vanno prese in un altro modo e la riga resta una lacuna |
| T-KIRI-7 | vulnerabilità ordinaria | lock con un record GHSA | nessun blocco |
| T-KIRI-8 | origine non pubblica | lock da registro privato o da git | nessun confronto; lacuna `unsupported_source` |

Rete: si parte dalla politica normale di Daodan. A ogni richiesta di Kiri verso un host pubblico si risponde
«consenti una volta» e si registra la decisione, senza aggiungere host agli elenchi preapprovati (`AGENTS.md`,
«Approvazioni di rete nei test Kiri»).

### 12.10 Produttori nuovi: `VERSION_RULES`, memoria e regola invalicabile (L1, D11)

Ogni produttore che una task aggiunge (analizzatore, integrazione di build tool, preparazione, indicizzatore,
osservatore) porta tre gruppi di test, oltre alla scheda di copertura di sicurezza in otto punti della regola del
proprietario.

| Gruppo | Che cosa prova | Esempi da coprire |
|---|---|---|
| **Regola invalicabile** | il comando gira solo in Kiri. Un file del progetto di prova lascia un segno se viene eseguito; il test verifica che il segno compaia solo nel container e mai sull'host | script init di Gradle, `mvn dependency:list`, `composer show`, `dart pub deps`, `swift package show-dependencies` (esegue `Package.swift`), `mix deps.tree`, `go list -m -json all`, `dotnet package list`, `cargo metadata`, `dpkg-query`/`rpm -qa` sull'immagine. LAC-85 |
| **`VERSION_RULES`** | una riga per intervallo di versione dello strumento, con le quattro condizioni di `AGENTS.md`: versione letta dallo strumento ufficiale, parametro documentato con il file accanto, comportamento misurato su un progetto reale con il log nel benchmark, test. Ogni riga ha la sua riga in `docs/upstream-gaps.md` | casi segnalati dalla critica, ognuno da riconfermare sulla fonte ufficiale quando la riga entra: `dotnet package list` da .NET 10 (prima `dotnet list package`); JSON di `dependency:tree` da 3.7.0; sbt 1.x contro 2.x; `configureLog` di CMake da 4.1; `pylock.toml` secondo la versione di uv; `bun.lock` da Bun 1.2 |
| **Memoria** | il file del produttore dice con che cosa lo strumento conta CPU e memoria nel container, quale parametro riceve `container.shape` (o perché non serve) e come una chiusura per memoria arriva alla persona. Il test chiude il processo per memoria e verifica `producers[].state = failed` con la causa leggibile | JVM (Maven, Gradle, sbt), `dotnet`, Go, Composer |

Un produttore che non supera questi test non registra fatti: la sua tecnologia resta `unsupported_ecosystem` con una
riga nel piano di copertura, come la regola del proprietario prescrive.

### 12.11 Test delle superfici

| Superficie | L0 (Verify) | L1 o L2 |
|---|---|---|
| GUI | `viewer/test/app-security.test.ts`: `receipt` e le righe con il gate `needs_refresh` (oggi nessun caso, LAC-83), con v1 adattato e con v2; modello del diff; traduzione di ogni `reason_code`; ordinamento e filtri costruiti dai dati | `browser.mjs` (L2): salvato → ricontrollo → scheda Cambiamenti; `needs_refresh` con la `Note`; esportazione; larghezza 390 px. `sigrid-check src`, `sigrid-check app` e `imago-check` restano in Verify (`.github/verify.json:12-16`) |
| CLI | `main()` chiamata nel processo: codici d'uscita per `ready`, finding, malware, possibile malware, `partial`, errore operativo; `--fail-on`; `--saved`, `--recheck`, `--against`; `diff A B`; `--format sarif`, `cyclonedx` e `csv` validati con gli schemi SARIF 2.1.0 e CycloneDX 1.7 copiati in `tests/fixtures/` con data e URL; `analysis.state = "in_triage"` su ogni finding esportato (D2) | `--watch` con `--interval` ed `--exit-on-change` (oggi `tests/test_security.py:277-291` prova solo l'uscita 0) |
| MCP | — (`tests/test_codebase_map_mcp.py` non è in Verify) | in `tests/test_codebase_map_mcp.py` su Modal: `origin`, `section`, `limit`/`offset`/`total`/`next_offset`, gate con lo stesso schema, passaggio per `secret_mask.tool_result` (`daodan/core/mcp_server.py:50`) |
| HTTP dell'App | — | in `tests/test_codebase_map_app.py` su Modal: parametri di `GET /api/app/security`, `export` con `Content-Disposition`, stesso gate della CLI (PRB-72) |

### 12.12 Ordine dei test rispetto alle modifiche

Una modifica che corregge un problema P1 porta nella stessa modifica il suo test L0 o L1 (tabelle sopra). I benchmark
B2 e B3 si misurano sullo stato di oggi prima delle correzioni, per avere una base, e di nuovo dopo ogni modifica che
tocca il matcher o un adattatore.

### 12.13 Benchmark in `benchmarks/dependency-check/`

Ogni benchmark ha un README con le sezioni dei benchmark di Daodan (Question, Component, Method, Decision rule,
Result, Limits; `benchmarks/package-security/README.md`), uno script e `results.csv`. Gira al livello L3 (§12.1). La regola di
decisione si scrive e si committa **prima** della prima misura e non si cambia dopo averla vista. Le soglie qui sotto
sono **proposte**: non sono misure. Nessuna misura esiste oggi.

#### B1 `version-schemes/`: parità degli adattatori

- **Domanda.** Ogni adattatore ordina come lo strumento ufficiale, sulla griglia e su tutti i confini reali del feed?
- **Metodo.** Per ogni schema: i confini (`introduced`, `fixed`, `last_affected`, `limit`, `versions`) dell'`all.zip`
  dell'edizione, più la griglia del §12.3. Ogni coppia passa all'adattatore e all'oracolo nel container. Si contano
  anche le versioni che l'adattatore non sa leggere.
- **Regola di decisione.** Uno schema si abilita solo con 0 disaccordi di ordine e di uguaglianza. Le versioni
  illeggibili diventano `uncomparable_record` e restano sotto lo 0,5% dei confini del feed (soglia proposta). Ogni
  disaccordo dovuto all'oracolo diventa una riga di `docs/upstream-gaps.md`.
- **Parametri.** Versione dell'oracolo, data dell'edizione, numero di coppie.

#### B2 `matcher-parity/`: Daodan contro osv-scanner sulla stessa edizione (D10)

- **Domanda.** A parità di componenti e di archivi, il matcher del passo 9 trova gli stessi avvisi di osv-scanner?
- **Ingresso.** I `components` del rapporto `daodan/security/v1` di oggi (`security.json`, scritto da
  `daodan/security/scan.py:165-166` anche senza catalogo). L'adattatore in lettura del §9.7 punto 7 li esporta nel
  formato d'ingresso di osv-scanner (`osv-scanner.json`, `results[].packages[].package{name, version, ecosystem}`). B2
  **non dipende** dal contratto v2, dalla proiezione dell'inventario né da altre fasi successive: si esegue nella fase 2
  della roadmap (§15). Così si risolve la dipendenza circolare segnalata dalla critica (§4.4).
- **Metodo.** osv-scanner v2.7.1 (Apache-2.0; versione e licenza verificate il 2026-12-13) si lancia con `--offline`.
  La documentazione dice che in questa modalità lo strumento «will not download or update the local database, nor will
  it send any project or dependency information anywhere»
  (https://google.github.io/osv-scanner/usage/offline-mode/, verificato il 2026-12-13). Quindi non c'è risoluzione
  transitiva da deps.dev, che osv-scanner interroga per default (r3-verify). `OSV_SCANNER_LOCAL_DB_CACHE_DIRECTORY`
  punta agli **stessi** `all.zip` del catalogo, nel layout `{dir}/osv-scalibr/{ecosystem}/all.zip`. La sintassi esatta
  dell'opzione che passa l'inventario (`--lockfile osv-scanner:<file>`) va confermata sull'`--help` della versione
  fissata: **non accertato**. Si confrontano le coppie (componente, gruppo d'alias). Inventari: i rapporti v1 dei
  progetti di B3 e un inventario sintetico con tutte le release che compaiono nei confini.
- **Perimetro.** B2 misura il matcher, non la copertura. I componenti che oggi non hanno garanzia d'origine (crates e
  PyPI, `unknown_origin`) si confrontano comunque per nome e versione; l'effetto dell'origine si misura in B3.
- **Classi di differenza.** (a) difetto di Daodan; (b) differenza nota dell'oracolo (per esempio il trattamento di
  `limit` o del raggruppamento degli alias), scritta nel README prima della misura; (c) record malformato.
- **Regola di decisione.** 0 differenze di classe (a) prima di ogni rilascio che tocca `daodan/security/matching.py`
  o un adattatore. Una differenza (a) che nasconde un avviso su un componente `checked` è un P0.
- **Limite.** osv-scanner non sostituisce il passo 9: scansiona il file system da sé e ha comparatori propri in Go. Qui
  è solo un oracolo (§8.6, opzione B).

#### B3 `real-projects/`: precisione e richiamo su progetti reali

- **Domanda.** Su progetti reali, quanti finding di Daodan sono veri (precisione), quanti avvisi veri trova (richiamo)
  e quanti componenti restano lacune oneste?
- **Corpus.** Da 10 a 20 progetti pubblici per ecosistema abilitato, a commit fissato, presi dai corpora esistenti
  (`benchmarks/project-model`, `benchmarks/tool-coverage`, `examples/`). La regola di scelta (progetti con avvisi noti
  nel lock al commit fissato) si scrive prima.
- **Oracoli**, solo nel benchmark e mai nel prodotto (versioni e licenze verificate il 2026-12-13 da d2 e r4-verify):

| Ecosistema | Oracolo | Note |
|---|---|---|
| tutti quelli abilitati | osv-scanner v2.7.1 `--offline` sugli stessi archivi | Apache-2.0 |
| npm | `npm audit --json --package-lock-only` | invia al registro «the name and list of versions of each package in the tree» (https://docs.npmjs.com/cli/v11/commands/npm-audit): ammesso su progetti pubblici, mai nel prodotto |
| PyPI | `pip-audit -s osv --locked -f json` | v2.10.1, Apache-2.0 |
| crates.io | `cargo audit --file Cargo.lock` | v0.23.0. `--json`, `--db` e `--no-fetch` **non accertati** sulla pagina: si verificano sull'`--help` della versione fissata |
| Go | `govulncheck -db file://<vulndb.zip> -json` | v1.11.0, BSD-3-Clause. La modalità a livello di modulo è **non accertata** |
| RubyGems | `bundle-audit check --no-update` | GPL-3.0: solo oracolo, mai distribuito |
| NuGet | `dotnet package list --vulnerable --include-transitive --format json` | dati da GitHub Advisory Database |
| Composer | `composer audit --locked --format=json` | usa l'API di Packagist |

- **Metodo.** L'oracolo gira nella stessa ora dell'edizione. Si registrano l'`issued` dell'edizione e l'età del DB
  dell'oracolo. Le coppie si allineano per gruppo d'alias. Ogni differenza si giudica leggendo l'avviso e il lock:
  vero positivo (TP), falso positivo (FP), falso negativo (FN), differenza di fonte o di momento.
- **Metriche.** Precisione = TP/(TP+FP). Richiamo = TP/(TP+FN). Il **falso negativo silenzioso** (avviso vero su un
  componente dichiarato `checked`) si conta a parte. Copertura = quota di componenti `checked` sul totale identificato
  dall'oracolo, per `reason_code`.
- **Regola di decisione (proposta).** (1) Falsi negativi silenziosi = 0 per abilitare un ecosistema per default; ogni
  caso è un P0. (2) Precisione ≥ 0,95 sul giudicato; ogni FP ha una causa del §7 (identità, versioni, backport,
  piattaforma). (3) Ogni componente non `checked` ha un `reason_code` e una riga del piano di copertura. (4) Le
  differenze di fonte non contano come FN di Daodan; una fonte che ne produce più di 5 per ecosistema diventa un
  compito di valutazione della fonte, licenza compresa.
- **Prima misura.** Sullo stato di oggi (npm, PyPI, crates.io), prima delle correzioni.

#### B4 `performance/`: catalogo e confronto

- **Domanda.** Quanto costano aggiornamento, pubblicazione, sincronizzazione e confronto in tempo, memoria, disco e
  banda?
- **Misure.** `update` completo per ecosistema (tempo, RSS di picco, dimensione SQLite: oggi **non accertata**);
  incrementale da `modified_id.csv` per 7 giorni (byte al giorno: **non accertato**); `publish` (oggi i payload stanno
  in memoria, `daodan/security/distribution.py:53-64`); `sync` selettivo; confronto su inventari sintetici da 100,
  1.000, 10.000 e 50.000 componenti e su un monorepo reale; un ciclo di `--watch`.
- **Regole di decisione (proposte).** Confronto di 10.000 componenti ≤ 2 s su 2 CPU; `update` con Ubuntu ≤ 1 GiB
  di RSS grazie alla lettura a flusso; traffico incrementale medio giornaliero sotto il 10% del download completo
  degli stessi ecosistemi. Se una regola non regge, la modifica corrispondente (PRB-08, PRB-35, PRB-36) non si chiude.
  La soglia di scarto dei record (§12.4) si fissa con questa misura.

---

## 13. Impatto su GUI, CLI e MCP

### 13.1 Prima il contratto

Tutte le superfici leggono lo stesso documento `daodan/security/v2` (§9.8), validato da un JSON Schema nel
repository (§12.7). Valgono cinque regole.

1. **Busta sempre completa.** Anche `unavailable`, `needs_refresh` e il riassunto del piano hanno `schema`, `state`,
   `reason_code`, `detail` e liste vuote. Oggi il gate (`daodan/core/snapshot.py:1406-1408`) non ha né `schema` né
   liste, e fa cadere la pagina (PRB-25). `_unavailable` (`daodan/security/scan.py:174-176`) omette metà dei campi
   (PRB-67).
2. **Versionamento.** Un campo aggiunto resta in v2. Un campo che cambia significato porta a v3. Per una release App,
   MCP e CLI leggono anche v1 con l'adattatore in lettura del §9.8, marcato `legacy`.
3. **Due origini, mai confuse.** `saved` è il verdetto del passo, letto da `security.json`. `recheck` è lo stesso
   inventario contro l'edizione di oggi. Nessuna superficie mostra un ricontrollo come se fosse il verdetto
   dell'analisi (PRB-26).
4. **Un solo criterio di freschezza.** CLI, App e MCP usano la stessa funzione di gate. Oggi MCP e HTTP applicano
   `query_gate` (`daodan/core/mcp_service.py:790-791`), la CLI controlla solo binding e freschezza delle technologies
   (`daodan/security/scan.py:229-231`), e nessun testo dichiara la differenza (PRB-72). Con la sezione d'inventario
   salvata (§8.5) il ricontrollo non ha più bisogno di fatti freschi. Il gate resta solo dove si ricalcola dai record.
5. **Valori enumerati solo nello schema.** `coverage`, `reason_code` e `kind` dell'evidenza si leggono dallo schema.
   Un ecosistema nuovo non tocca le superfici (§13.6).

### 13.2 GUI (solo componenti Sigrid, nella shell di Imago)

Vincoli: la pagina resta quella del passo `check_dependencies` (`viewer/app/plan-step.tsx:25`) dentro la cornice di
Imago. L'app non disegna cornice, barre, notifiche o stili propri. `sigrid-check` con `own-class` resta pulito su `src`
e `app`, e `imago-check` resta pulito. I nomi dei componenti qui sotto sono stati cercati nel catalogo di Sigrid
0.0.39 (`/home/user/sigrid/agents/catalog.json`). Il viewer fissa Sigrid 0.0.37 (`viewer/package.json:23`) e
`viewer/node_modules` non è installato: che ogni nome esista già nella 0.0.37 è **non accertato**. L'aggiornamento
arriva con `.github/workflows/suite.yml`. Di Imago il codice importa `AppWindow`, `ScreenBoundary`, `startApp`,
`useFocusKept`, `useWindow`, `useNotify` e `useNotices` (`viewer/app/main.tsx:7`). Che cos'altro offra `AppWindow`, e
come la shell tratti la pagina a 390 px, è **non accertato**: il pacchetto non è su disco (c4 §0).

**Correzioni subito, prima del contratto v2.**

- `viewer/app/dependency-security.tsx:83-85,94`: ogni stato diverso da `ready`, `partial` e `unavailable` diventa una
  `Note tone="warning"` con causa e azione, senza leggere `findings`. Lato server il gate restituisce la busta
  completa (PRB-25).
- `viewer/app/plan.ts:59-64`: il badge distingue «Possibile pacchetto malevolo» (`warning`) da «Verifica parziale»
  (PRB-09).
- `viewer/app/dependency-security.tsx:48-51`: ogni `reason_code` ha un testo italiano in `labels`; nessuna eccezione
  grezza arriva alla persona (PRB-100).

**Riprogettazione, dopo v2.** Le scelte di layout restano dentro la pagina del passo e nell'`Inspector` che
`viewer/app/main.tsx:182-191` passa già ad `AppWindow`.

| Zona | Componenti Sigrid | Contenuto |
|---|---|---|
| Testa fissa (R14) | `Metric size="lg"`, `Text variant="note"`, una sola `Note`, `Toolbar` con `Button variant="outline"` (`loading`/`morph`) e `ToolbarSplitButton` con `DropdownMenuItem` | verdetto protagonista («3 componenti con avvisi», con la didascalia «1 malevolo · copertura parziale»); freschezza in tempo concreto (analisi, `catalog.issued`, fonti) con `formatDate`; la nota più grave; «Ricontrolla sul catalogo attuale» ed «Esporta» (CSV, CycloneDX VEX, SARIF, JSON). Nessun pulsante solido (R3). Il pulsante si collega con `command` o `onAction`, mai con `onClick` accanto |
| Corpo | `Tabs` con 5 schede al massimo (R13), scheda nell'indirizzo | Da rivedere (`Count`, coda azionabile), Inventario, Copertura, Fonti, Cambiamenti (`Count` dei nuovi e `Attention trigger={nuovi}` una volta sola, con il `Count` fermo accanto) |
| Schede tabellari | `FilterBar` con `FilterBarSearch`, `ToggleGroup` (5 valori al massimo), `FilterPopover` e `FilterField`, `appliedCount`; `DataTable` di `@acaprino/sigrid/table` con `virtual`, `fill`, `pinFirst`, `resizable`, `isGroupRow`/`groupCell` per ecosistema, `DataTableColumnsMenu`, `sortValue`; `Empty` con un'azione | Inventario: Componente (nome e PURL), Ecosistema, Ambiente, Dichiarata, Bloccata, Installata, Diretta o transitiva, Stato (`Badge`), Avvisi (`Count`). Da rivedere: Avviso, Componente@versione, Severità, Correzione più vicina «dal record» (PRB-93), KEV, EPSS, Fonte. Zero avvisi con copertura parziale non dice mai «tutto a posto» |
| Dettaglio | `Inspector`, `DescriptionList`, `CopyButton`, `ItemGroup`/`ItemList`/`ItemRow ledger`, `Disclosure` chiusi | identità (PURL con i qualificatori d'origine, `component_id`), le nozioni di versione del §9.4 ciascuna con la sua prova, avvisi, prove per tipo, ambiente (`project`, `project-image:<digest>`, `kiri:<digest>`); l'uso (SCIP, dinamico) come informazione di priorità, mai come versione confrontata (D6) |
| Copertura | `BarChart` orizzontale impilato di `@acaprino/sigrid/chart`, con `aria-label` e `formatValue`, più la stessa tabella in `DataTable` | `coverage.by_ecosystem` e `by_environment` per stato; `ItemGroup` «Lacune» con il compito del piano di copertura; `Badge` «Nessuna fonte di avvisi» per `no_feed` |
| Fonti | `DataTable`, `Badge`, `Disclosure` per l'errore | stato per feed, `issued`, `rejected`, `source_prefix_ignored`, licenza, link e notice (PRB-76) |
| Cambiamenti | `ToggleGroup` (Analisi ↔ ricontrollo, Corsa precedente ↔ attuale), `DataTable` con `Badge` Nuovo, Risolto, Cambiato | diff strutturato da `scan.diff`, non `TextDiff` |
| Ambiente di analisi | `Disclosure` chiuso | componenti `kiri:<digest>` esclusi dal conteggio del progetto |
| Telefono (390 px) | `PageHead` quando `useAppShell().sidebar === 'drawer'`; `ContentSplit`, oppure `VirtualList` di `ItemRow ledger` per «Da rivedere» | comportamento della shell **non accertato**; si verifica con `browser.mjs` nella release |

**Toni.** `danger` solo per malware e KEV; tono neutro per «versione più recente disponibile» (PRB-101). Il contrasto
con il principio ADHD 5 di Sigrid non è netto (c4-verify P3-4): è una scelta da registrare, non un difetto. Un
ricontrollo senza novità non suona e non lampeggia. Le novità si annunciano con `useNotify` della shell solo dopo il
gesto della persona.

**Parti che a Sigrid potrebbero mancare.** Si aggiungono a Sigrid, generiche, prima di usarle, e mai nell'app:

| Esigenza | Che cosa c'è nel catalogo 0.0.39 | Proposta |
|---|---|---|
| Conteggio per valore di faccetta nei filtri («npm 312») | `SelectOption` ha `value`, `label`, `description` e `tags`, senza un campo di conteggio | prima verificare con i manutentori se `description` basta; altrimenti un campo `count` generico in `SelectOption` e `FilterField`, mostrato con `Count` |
| Tempo relativo («3 ore fa») | `formatDate` sì, nessun helper relativo | facoltativo: `formatRelative` in Sigrid. Nel frattempo `Intl.RelativeTimeFormat` in un modulo senza interfaccia, con i suoi test |
| Download di un file generato | `createNativeDialogs` di `@acaprino/sigrid/tauri` offre `save` | non serve toccare Sigrid: l'esportazione la genera il server con `Content-Disposition`. In una finestra Tauri il comportamento del download è **non accertato** |

### 13.3 CLI (`daodan security`)

| Comando | Oggi (c4 §2.4) | Proposta | Problema |
|---|---|---|---|
| `scan MANIFEST` | ricalcola dai record; codici 0/1/2 | `--saved` legge `security.json`; `--recheck` legge la sezione d'inventario salvata e il catalogo, senza riaprire il progetto; `--against FILE` emette il diff; `--format json\|csv\|sarif\|cyclonedx`; `--out FILE`; `--fail-on {findings,malware,possible-malware,kev,eol,tags,partial}` | PRB-26, PRB-38, PRB-68, PRB-73 |
| `scan --watch` | ogni 10 s, rapporto intero, esce sempre con 0 (`daodan/security/cli.py:12-25,115-122`) | `--interval N` (minimo 10); prima riga `{"type":"snapshot"}`, poi `{"type":"change", added, removed, state}`; `--exit-on-change`; i fatti restano in memoria finché il digest dell'inventario non cambia | PRB-69 |
| `diff A.json B.json` | — | funzione pura, nessun catalogo | PRB-66 |
| `ecosystems` | stampa il registro | colonne in più: schema di versione supportato, feed e stato, prefissi, classe di licenza, origini consentite | PRB-10 |
| `update`, `sync` | tutti i feed | `--ecosystems npm,pypi` per il sync selettivo, dichiarato come facoltativo perché rivela al server quali ecosistemi usa il cliente (§8.10); `sync --from <file\|dir>` per l'offline (proposta, §8.15); stato per feed con `rejected`, `modified_max`, età | PRB-35 |
| `status`, `verify` | 2 senza catalogo | invariati, più i dati per feed | — |
| `publish`, `serve` | loopback, 16 slot | filtro per classe di licenza e `NOTICE` esteso (ADR A8). Nessun endpoint che riceva inventari (D8) | PRB-06 |

**Codici d'uscita di `scan` (proposta, ADR A6).**

| Codice | Significato | Compatibilità |
|---|---|---|
| 0 | `ready` e nessuna voce dell'insieme `--fail-on` | invariato |
| 1 | almeno una voce dell'insieme `--fail-on`. Insieme predefinito: `findings,malware,possible-malware` | `possible-malware` è nuovo: oggi un candidato MAL su un intervallo dichiarato esce con 2 (PRB-09). Va nel `CHANGELOG.md` |
| 2 | copertura incompleta: `partial`, `unavailable`, `needs_refresh` | invariato. Resta la collisione con l'errore di argomenti di argparse, da documentare |
| 3 | errore operativo (eccezione) | **cambio**: oggi è 2 (`daodan/security/cli.py:123-125`). Va nel `CHANGELOG.md` |

Gli avvisi informativi (`notices`) e i KEV fuori da `--fail-on` non cambiano il codice. Il JSON in uscita porta
`exit: {code, reasons[]}`. I codici vanno in `docs/architecture/services/security.md`, a cui rimanda
`docs/reference/cli.md:15`. La pagina si rivede leggendo, senza controlli automatici (`CLAUDE.md`).

### 13.4 MCP

- `codebase_map_security(run_id, origin="saved", section="summary", query=None, ecosystem=None, state=None,
  offset=0, limit=100)`, annotato `read_only` e passato da `secret_mask.tool_result` come oggi
  (`daodan/core/mcp_server.py:50,311-315`). Valori di `section`: `summary` (copertura per ecosistema e per ambiente,
  conteggi, primi finding), `findings`, `components`, `coverage`, `sources`, `gaps`, `notices`. Ogni risposta ha
  `schema`, `origin`, `total` e `next_offset`. Il gate ha lo stesso schema. Il limite predefinito di 100 è quello degli
  altri strumenti del server (`mcp_server.py:120,128`).
- `codebase_map_security_diff(run_id, base_run_id=None)`: senza base confronta il verdetto salvato con il ricontrollo.
- **Cambio di comportamento.** Oggi lo strumento restituisce il ricontrollo intero. Con il predefinito `saved` e
  `summary` l'agente riceve meno dati. Va scritto nella descrizione dello strumento e nel `CHANGELOG.md`;
  `origin="recheck"` resta disponibile. La descrizione dice anche che una corrispondenza di release non prova né
  l'esecuzione né lo sfruttamento (ADR `check-dependencies…`, Consequences).
- Oggi nessuno strumento MCP legge `security.json`: il percorso è solo nella lista dei file controllati
  (`daodan/core/mcp_service.py:330`). Con `origin="saved"` lo strumento lo legge e lo valida con lo schema.

### 13.5 HTTP dell'App, versionamento, paginazione, diff ed esportazioni

**HTTP.** `GET /api/app/security?origin=&section=&offset=&limit=&query=&ecosystem=&state=&against=` (oggi la query è
ignorata, `daodan/core/app.py:512-514`) e `GET /api/app/security/export?format=csv|cyclonedx|sarif|json`, con
`Content-Disposition`.

**Versionamento del contratto.** I parametri nuovi di MCP e HTTP entrano solo con un valore predefinito. Il campo
`schema` dice quale versione legge il chiamante. Un cambio di significato passa per `daodan/security/v3`. L'adattatore
v1 → v2 resta per una release e poi si toglie, con una riga nel `CHANGELOG.md`.

**Paginazione.** Ordine stabile per `component_id` o `finding_id`, così due pagine della stessa analisi non saltano
né ripetono voci. `total` conta dopo i filtri. `next_offset` è `null` sull'ultima pagina. Il riassunto non si pagina.

**Diff con l'analisi precedente.** Il diff legge due rapporti v2 e classifica per gruppo d'alias e `component_id`
(§9.7 punto 6). Si notifica solo `new`; `changed` solo se il finding entra in KEV. Un componente che passa da sola
richiesta a release si legge come «risolto», non come scomparsa (§9.1). Il confronto con un rapporto v1 usa l'id
`legacy` senza origine e posizione, e lo dichiara.

**Esportazioni.**

| Formato | Contenuto | Regole |
|---|---|---|
| CSV | `components.csv` e `findings.csv` con le colonne delle tabelle della GUI | nessun dato in più di quello mostrato; `attribution` in un file accanto |
| CycloneDX 1.7 con VEX (ECMA-424 2ª edizione) | `components[]` con `bom-ref` = `component_id` e `purl` con i qualificatori d'origine; `vulnerabilities[]` con `affects[].ref` | **D2**: `analysis.state = "in_triage"` per ogni finding. `not_affected`, con la sua `justification`, solo da una decisione esplicita registrata dalla persona (`decision`, funzione futura). Mai dedotto dal mancato uso, dalla raggiungibilità o da `possible`. KEV non diventa `exploitable`. I candidati di `unresolved_version` hanno `affects[].versions[].status = "unknown"`. Libreria: `cyclonedx-python-lib` 11.14.0 (Apache-2.0), soluzione pronta secondo `AGENTS.md` |
| SARIF 2.1.0 | un `rule` per avviso, un `result` per finding | `level`: `error` per malware e KEV, `warning` per gli altri avvisi, `note` per fine supporto e possibili corrispondenze; `locations` dalle prove `declared` e `locked`, le altre in `properties`; `partialFingerprints` = `finding_id`; `baselineState` dal diff |
| JSON | il rapporto v2 | uguale a quello che leggono le superfici |

Ogni esportazione porta `attribution` con licenze e notice delle fonti usate (CC-BY-4.0 di GHSA e PYSEC, CC-BY-SA dove
entra).

### 13.6 Effetto della regola del proprietario sulle superfici

Un ecosistema nuovo arriva da `components[].ecosystem`, da `coverage.by_ecosystem` e dai filtri costruiti dai dati:
**nessuna modifica alle superfici**. Un nuovo tipo di prova o un nuovo `reason_code` chiede solo un valore nello JSON
Schema e la sua traduzione in `labels`; il test del §12.7 fallisce se la traduzione manca. Le superfici non leggono
manifesti, non risolvono e non installano: chiamano solo il passo 9 o leggono il suo rapporto. È la stessa
proprietà che c4 ha verificato oggi su `scan.snapshot` (c4-verify, controllo 5).

---

## 14. ADR da creare o aggiornare

### 14.1 Regole applicate

Le regole di `docs/adr/README.md` valgono per ogni voce:

- un ADR per decisione, in inglese, file `YYYY-MM-DD-<english-kebab-slug>.md`. La data è quella della decisione;
  dove le fonti non la dicono, è la data di registrazione seguita da «(recorded; the sources state no decision
  date)». Qui `<data>` è il giorno in cui l'ADR viene registrato;
- un ADR contiene solo ciò che è in vigore. Quando una decisione cambia, gli ADR toccati **si cancellano** e ciò che di
  loro resta valido si riscrive, con il cambio, in un ADR nuovo, coerente e verificato sul codice. Ogni link all'ADR
  cancellato punta poi al nuovo. Nessun ADR si sostituisce in tutto o in parte, e nessuna nota datata registra un
  cambio;
- stati ammessi: `Accepted` e `Proposed`. Un ADR `Proposed` diventa `Accepted` nella modifica che porta il codice.
  L'indice di `docs/adr/README.md` si aggiorna nella stessa modifica.

Quando due ADR proposti toccano lo stesso ADR in vigore, il primo accettato lo cancella e lo riscrive. Il secondo
tocca l'ADR riscritto e ripete la procedura. L'ordine consigliato è quello della tabella del §14.3, che segue la
roadmap (§15).

### 14.2 ADR creato in questa modifica

`docs/adr/2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md` è stato creato in questa
stessa modifica con stato **Accepted**, insieme alla sezione «Evoluzione coordinata del controllo delle dipendenze
(la regola del proprietario, 2026-12-13)» di `AGENTS.md`. I due testi portano la regola del proprietario: il passo 9
consuma l'inventario dei passi precedenti e il catalogo locale; non scansiona, non legge manifesti né lockfile, non
installa, non risolve, non costruisce e non avvia il progetto; confronta le versioni solo con
`daodan/core/versions.py`; ogni tecnologia nuova valuta la sua copertura di sicurezza come criterio di completamento.
I link «Related» verso questo ADR negli ADR `check-dependencies…` e `separate-component-identity…`, e la sua riga
nell'indice, sono nella stessa modifica (`git status`: file modificati, non committati).

- **Non si riscrive** (D12). La sezione di `AGENTS.md` è il testo del proprietario. Ogni proposta di questo documento
  la applica e non la cambia. Una modifica del suo contenuto richiederebbe l'approvazione del proprietario e, per
  l'ADR, la procedura del §14.1.
- **Link al piano.** L'ADR rimanda a `docs/plans/analisi-motore-sca.md` (righe 47 e 51). Questo documento è salvato in quel
  percorso e chiude il rimando senza toccare l'ADR (LAC-90, PRB-102).
- **Conseguenza dichiarata.** L'ADR dice che `npm_preflight` legge ancora il lock npm e che spostare quella lettura
  nella preparazione Node è un compito aperto. L'ADR A7 qui sotto porta quel compito. Quando A7 è accettato, la frase
  smette di essere vera e l'ADR «evolve» si riscrive secondo il §14.1, solo in quella frase e senza cambiare la regola.

### 14.3 ADR da creare (tutti `Proposed`)

La numerazione A2–A9 resta quella già citata nei §8–§9; A1 non si usa, perché l'ADR «evolve» del §14.2 è già `Accepted`. A10–A17 sono nuove e coprono le lacune della critica (§6) e
il problema PRB-31.

| # | File proposto | Contesto | Decisione in sintesi | ADR toccati all'accettazione |
|---|---|---|---|---|
| **A10** | `<data>-project-the-dependency-inventory-from-the-owners-records-and-recheck-it-without-the-project.md` | la proiezione vive nel consumatore (`_remaining`, PRB-62); il ricontrollo richiede fatti freschi (`daodan/security/scan.py:229-230`, PRB-38); i manager Renovate non mappati spariscono (PRB-17); nessun riepilogo dei produttori (PRB-49) | una funzione pura in `daodan/core/` proietta l'inventario `daodan/dependencies/v1` dai record dei proprietari (§9.3). Collocazione: campi nei record che i proprietari già scrivono più la sezione d'inventario del rapporto, senza un file nuovo (§8.5, opzione B). I produttori registrano anche gli ecosistemi non ancora coperti, con versione, ruolo, origine e ambiente. `producers[]` e `unowned[]` obbligatori. `compare.kind` solo `installed`, `locked` o `resolved`; l'uso (SCIP, dinamico) non è mai la versione confrontata (D6). Il ricontrollo legge solo la sezione salvata e il catalogo e scrive `origin: "recheck"` in un file che l'ADR nomina | cancella e riscrive `check-dependencies…` (il punto su `daodan/security/inventory.py`) e `separate-component-identity…` (il link all'inventario), salvo che A3 sia accettato prima |
| **A2** | `<data>-keep-the-advisory-catalog-in-a-versioned-schema-and-let-clients-skip-unknown-sources.md` | catalogo DELETE+INSERT senza versione di schema (PRB-37); un record malformato ferma il feed (PRB-02); Ubuntu oltre i limiti (PRB-08); ogni ETag riscarica tutto (PRB-35); una fonte nuova interrompe i client vecchi (PRB-07) | catalogo v2 con `PRAGMA user_version` e migrazioni; ingestione per record con `rejected` e soglia; incrementale da `modified_id.csv` con riconciliazione; limiti per feed nel registro e lettura a flusso; bundle su disco indirizzati per digest; `catalog_format` maggiore e minore nel manifesto; un client ignora una fonte sconosciuta con la lacuna `unknown_source_skipped`, perché la firma copre comunque il manifesto e i digest delle fonti note (cambia `tests/test_security.py:345-370`); `NOTICE` come file indirizzato per digest; `sync --from` per l'offline | cancella e riscrive `check-dependencies…` (i punti su `catalog.edition` e `distribution`), riportando intatte le parti ancora valide: una transazione di lettura, edizione firmata, anti-rollback, nessuna query per pacchetto |
| **A3** | `<data>-identify-components-by-purl-origin-environment-and-location-and-separate-coverage.md` | identità senza origine né posizione (PRB-13, PRB-14); `osv` abilitato senza schema (PRB-10); prefissi fissi (PRB-03); copertura solo globale (PRB-65) | `component_id` = hash del PURL con i qualificatori d'origine, più ambiente e, per le copie installate, posizione (D5, §9.1). Il registro è l'unico punto che dichiara alias, `purl_type`, `name_key`, schema di versione, `osv` e release, prefissi con licenza e origini consentite. `osv` vale solo con `versions.supports(scheme)`. Nessun `checked` senza le tre precondizioni (§7.13). Stati e `reason_code` del §9.6. Riepilogo per ecosistema e per ambiente; `kiri:<digest>` escluso dal conteggio del progetto | cancella e riscrive `separate-component-identity…`, riportando i namespace indipendenti, l'assenza di ponti per nome e la visibilità dei componenti non confrontabili |
| **A4** | `<data>-compare-versions-through-one-adapter-per-scheme-and-keep-tool-version-behaviour-in-the-experts-rules.md` | tre famiglie in `versions.py`; dodici comparatori fuori (PRB-11); un solo differenziale, che non gira su `develop` (PRB-46); i produttori nuovi dipendono dalla versione del loro strumento (PRB-27) | un adattatore per schema dietro l'API `parse(scheme, role, text)`, `compare`, `equal`, `in_interval`, `admits`, sopra il comparatore ufficiale o un suo port fedele, con la soluzione valutata scritta accanto. Un differenziale `security_integration` per schema (§12.3) e la parità B1 prima dell'abilitazione. Ogni port ha una riga in `docs/upstream-gaps.md` (oggi solo una proposta, c2-verify V-10). I dodici comparatori passano per l'API o restano eccezioni dichiarate con il motivo. **Separazione:** la semantica di uno schema sta nell'adattatore; il comportamento che cambia con la versione dello **strumento** (un'opzione, un formato d'uscita) sta nelle `VERSION_RULES` dell'esperto, con le quattro condizioni di `AGENTS.md`. Un adattatore non ramifica mai sulla versione di uno strumento. univers solo come port di un singolo schema dopo la parità misurata | nessuno da cancellare. `check-dependencies…` dice già «`daodan/core/versions.py` owns comparisons» |
| **A5** | `<data>-match-osv-records-by-the-schemas-own-algorithm.md` | `limit` trattato come `fixed`, `"*"` illeggibile (PRB-88); eventi non ordinati e intervalli senza introduzione (PRB-39); `upstream` non letto (PRB-05) | il matcher segue lo pseudocodice dello schema OSV 1.9.3: `limit` come tetto globale, `"*"` come infinito, eventi ordinati; un intervallo senza introduzione diventa qualità del record; `upstream` non entra nel gruppo degli alias; parità misurata con osv-scanner (B2) | nessuno |
| **A6** | `<data>-publish-dependency-reports-as-one-versioned-contract-with-stable-identifiers.md` | busta v1 diversa per stato e gate senza schema (PRB-25, PRB-67); nessun id stabile né diff (PRB-66); codici d'uscita sovraccarichi (PRB-68); MCP senza paginazione (PRB-70); nessuna esportazione (PRB-73) | `daodan/security/v2` con JSON Schema e busta completa; `run_id`, `origin`, `generated_at`, `engine`, `catalog.issued`; `component_id` e `finding_id`; v1 in lettura per una release; un solo gate per CLI, App e MCP (PRB-72); codici 0/1/2/3 e `--fail-on`; MCP con `origin`, `section` e paginazione; esportazioni CycloneDX 1.7 con `analysis.state = "in_triage"` e `not_affected` solo da una decisione registrata dalla persona (D2), SARIF 2.1.0 e CSV | nessuno: il contratto v1 non ha un ADR proprio. Si collega a `version-the-envelope-the-app-shows-without-symbols` |
| **A7** | `<data>-refuse-known-malicious-releases-through-the-producer-before-dependency-code-runs.md` | controllo preventivo solo npm, dentro `daodan/security/` (PRB-23, PRB-24); silenzioso senza catalogo e con feed `stale` (PRB-63) | **D1**: `security.refuse()` è puro sul catalogo locale e usa il matcher centrale. Lo chiama la preparazione, con coordinate già estratte: release esatta bloccata o selezionata e origine pubblica verificata. Blocca una radice solo se un record MAL combacia, per qualunque forma d'intervallo OSV. Un record MAL è prova positiva qualunque sia l'età del feed: record presente e feed `stale` = blocco più `feed_stale`. Nessuna corrispondenza con feed `stale` o mancante = si procede con la lacuna (fail-open), mai «verificato». Le vulnerabilità ordinarie non bloccano mai. La lettura del lock npm passa da `preflight.py` alla preparazione Node | cancella e riscrive `run-the-analysis-as-nine-steps-with-one-owner-per-fact` (righe 72-75, perimetro solo npm), riportando il resto. Se nella stessa modifica entra PRB-64 (passo 9 dopo un guasto dei passi 4 o 6), la riscrittura lo include. Riscrive anche la frase sulle conseguenze dell'ADR «evolve» (§14.2) |
| **A8** | `<data>-classify-advisory-sources-by-licence-before-redistribution.md` | il servizio può pubblicare dati con licenze diverse (CC-BY, CC-BY-SA, ToU revocabili, non commerciali) senza filtro (PRB-06) | classi `redistribute`, `redistribute_share_alike`, `redistribute_with_notice`, `local_only` ed `excluded` nel registro, per fonte e per record; `publish` filtra; `NOTICE` dice «adapted from OSV.dev» e porta le notice prescritte; si vende il servizio, non i dati (§8.12, §4) | si collega a `check-dependencies…` (distribuzione) |
| **A9** | `<data>-turn-off-package-manager-audits-inside-kiri.md` | `dotnet restore` senza `NuGetAudit=false` (`daodan/core/preparation/dotnet.py:26-28`), mentre npm usa `--no-audit` (PRB-98) | ogni audit nativo dei gestori resta spento nel container; il verdetto è uno solo, quello del passo 9 | si collega a `restore-dependencies-in-the-preparation-and-run-from-what-it-restored` |
| **A11** | `<data>-report-informational-advisories-as-notices-not-vulnerabilities.md` | gli avvisi informativi RustSec (272 `unmaintained`, 244 `unsound`, 7 `notice`, ritirati esclusi) diventano finding (PRB-01) | `affected[].database_specific.informational` e la fine del supporto vanno in `notices`; non rendono `affected` né cambiano il codice d'uscita, salvo `--fail-on eol`; mostrati a parte nella GUI | nessuno |
| **A12** | `<data>-scope-catalog-grants-and-share-quotas-across-replicas-behind-the-tls-proxy.md` | l'uscita dal loopback dietro un proxy TLS è già decisa («An external proxy owns remote TLS», `check-dependencies…`). Mancano scope separati e quote condivise fra repliche (§8.10) | grant con scope `read:edition` e `admin:grants`; quote, conteggio e gestione clienti in un gateway esterno condiviso fra repliche, come già indica `docs/architecture/services/security.md:96-97`; validazione dei grant all'ingresso (PRB-86) | cancella e riscrive `check-dependencies…` (punto sui grant), se A2 non l'ha già riscritto |
| **A13** | `<data>-keep-customer-inventories-off-the-catalog-service.md` | il servizio distribuisce un catalogo pubblico firmato e oggi non riceve inventari («Project evidence stays local», `check-dependencies…:30`). La richiesta parla di un servizio autonomo; un'API di scansione SBOM è stata ipotizzata (D8) | **decisa dalla persona il 2026-12-14.** Il servizio distribuisce solo il catalogo firmato e non riceve inventari, SBOM, manifesti, lockfile o nomi di progetto, per riservatezza. Nessuna API di scansione SBOM: riaprirla chiederebbe un ADR nuovo (§8.15). L'uso fuori da un'analisi Daodan passa per un lettore di SBOM come produttore dei passi 3–4, mai per un ingresso diretto del passo 9 | nessuno |
| **A14** | `<data>-rotate-the-catalog-signing-key-through-a-manifest-signed-by-the-previous-key.md` | la chiave non si sostituisce nel canale (`daodan/security/distribution.py:26-27,135-136`); la procedura è manuale (§8.10) | `key_id` nel manifesto; chiave nuova annunciata in un manifesto firmato dalla precedente, con una finestra in cui valgono entrambe; revoca con il canale indipendente di oggi | da valutare all'accettazione: la procedura manuale di oggi sta nella documentazione, non in un ADR |
| **A15** | `<data>-model-external-programs-as-evidence-with-six-distinctions-and-let-distribution-identity-win.md` | i programmi esterni e le librerie native non hanno un modello: menzioni, servizi esterni e copie distribuite si confondono (Appendice B); i backport delle distribuzioni producono falsi positivi se si confronta la versione a monte (§7.4) | le sei distinzioni (`required`, `installed`, `used`, `distributed`, `daodan-infrastructure`, `external-service`) più la menzione, che non è un componente; le regole di combinazione dell'Appendice B.5; quando un pacchetto viene da una distribuzione, vince l'identità di distribuzione (pacchetto sorgente, release, feed della distribuzione) sulla versione a monte; una menzione o un riferimento non danno mai una versione | nessuno |
| **A16** | `<data>-leave-the-linux-kernel-and-aosp-out-of-the-dependency-check.md` | il kernel e la piattaforma Android hanno fonti e identità proprie (Linux kernel CNA, bollettini AOSP) che non descrivono un componente del progetto analizzato | kernel e AOSP restano fuori ambito con `out_of_scope` e una riga «Fuori ambito» nel piano di copertura; SDK e NDK Android restano toolchain (§11) | nessuno |
| **A17** | `<data>-decide-affected-only-from-ecosystem-records-never-from-nvd-cpe-matches.md` | manca la decisione scritta di non usare NVD per decidere «affected» (PRB-31): le corrispondenze CPE per nome producono falsi positivi (§7.9) | «affected» si decide solo da record con identità d'ecosistema (PURL o pacchetto e release della distribuzione). NVD e CVE sono arricchimento (severità, riferimenti), mai un verdetto | si collega a `check-dependencies…` |

Ordine d'accettazione consigliato, secondo la roadmap: A7, A11 e A9 (correzioni sul codice di oggi); A3, A5, A10 e
A6; A2 e A8 con il catalogo v2; A4 con il primo ecosistema nuovo; A15, A16 e A17 con i pacchetti di sistema; A12, A13
e A14 con il servizio centrale.

### 14.4 ADR da aggiornare

Nessun ADR esistente riceve modifiche parziali. Ogni aggiornamento passa per la procedura del §14.1.

| ADR in vigore | Che cosa cambia | Come |
|---|---|---|
| `2026-12-13-check-dependencies-against-one-verified-local-edition.md` | il punto su `daodan/security/inventory.py` (A10), i punti su catalogo e distribuzione (A2), i grant (A12) | il primo fra A10, A2 e A12 che viene accettato lo cancella e ne riscrive le parti valide nel proprio ADR. Le proprietà che restano (una transazione di lettura, edizione firmata, sync con anti-rollback, nessuna query per pacchetto, «A release match establishes neither execution nor exploitation») si riportano intatte |
| `2026-12-13-separate-component-identity-from-advisory-coverage.md` | identità con origine, ambiente e posizione; registro come unico punto di dichiarazione; stati del §9.6 | A3 lo cancella e lo riscrive. A10 aggiorna il link all'inventario se arriva dopo |
| `2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md` | la riga 78 dice che uv fornisce grafi di pacchetti durante la scoperta dei moduli. Il codice tiene solo i pacchetti locali di `pylock.toml` (`daodan/core/premap/uv.py:25,72-112`; r4 E9; PRB-19) | la via preferita è rendere vera la frase: la modifica di PRB-19 produce `package_graphs` da `uv.lock`, e l'ADR resta com'è. Se PRB-19 non entra nella prossima modifica che tocca la raccolta delle dipendenze, l'ADR si cancella e si riscrive senza uv in quell'elenco, perché un ADR contiene solo ciò che il codice porta. Origine, ruolo, ambiente, `producers[]` e `unowned[]` sono attuazione di A10, non di questo ADR |
| [Produttori e passo 9](../../adr/2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md) | perimetro del controllo preventivo | [decisione A7](../../adr/2026-12-19-refuse-known-malicious-releases-through-the-producer-before-dependency-code-runs.md) |
| `2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md` | solo la frase sulle conseguenze che cita `npm_preflight` | quando A7 è accettato (§14.2). La regola non cambia (D12) |

Finché gli ADR proposti non sono accettati, gli ADR in vigore restano come sono e non ricevono note datate. Restano
ammessi solo i link «Related» già presenti nel working tree.
