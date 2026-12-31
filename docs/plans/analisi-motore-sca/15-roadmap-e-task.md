## 15. Roadmap di implementazione

### 15.1 Criteri d'ordine

- **Nessun P0 nel codice di oggi.** Le verifiche avversarie non hanno confermato alcun P0 (§6.1). Tre difetti sono
  **P0 latenti**: PRB-03 (prefissi fissi), PRB-04 (ecosistema per stringa esatta) e PRB-10 (feed abilitabile senza
  schema di versione). Diventano P0 nella modifica che abilita un feed senza correggerli, perché il risultato sarebbe un
  «controllato, nessun avviso» falso. Per questo la roadmap li mette in testa come **cancelli**. L'origine Cargo
  (PRB-13) resta P1 (D3): i falsi positivi e negativi d'identità riguardano solo le crate da git, da un percorso o da un
  registro alternativo.
- **Poi dipendenze, poi priorità.** Una fase parte quando i suoi prerequisiti sono chiusi. Dentro una fase vanno prima
  i P1 e poi i P2. Le fasi 4, 5 e 6 possono procedere in parallelo dopo la fase 3.
- **Regola del proprietario.** Ogni fase lascia il passo 9 consumatore: nessuna task aggiunge a `daodan/security/`
  letture di manifesti, lockfile o file del progetto (guardia T-REG-6, §12.2). Le versioni passano solo da
  `daodan/core/versions.py` (guardia T-REG-7). Ogni produttore nuovo supera la scheda del §16.1 e i test del §12.10
  (D11).
- **Ogni prova resta nel repository.** L'uscita di una fase è un test in Verify, un test `security_integration` o
  un `results.csv` in `benchmarks/dependency-check/`, con la regola di decisione committata prima della misura.
  Niente si compila o si prova su questa macchina (`AGENTS.md`, «Nothing is compiled on this machine»). Dove una task
  dice «su Modal», che non si usa più, valgono i livelli L1 e L3 del §12.1.
- **Riconciliazione con il piano esistente (LAC-94).** `docs/plans/copertura-dipendenze.md:104-108` mette i lock di
  RubyGems e Composer in parallelo a Maven, NuGet e Go. La roadmap si allinea: RubyGems e Composer stanno nella fase 4
  insieme al trio, come nel §11.15 (ordine 1b). Partono dalla misura di `lockedVersion` di Renovate (T-22). Le altre
  differenze dal piano sono quelle motivate nel §11.15: prerequisiti trasversali aggiunti in testa, Ubuntu inteso come
  distribuzione dell'immagine del progetto e non di Kiri, Conan e vcpkg limitati all'identità.

### 15.2 Fasi

Le dimensioni sono **stime**, non misure: S = 4–8 h, M = 16–32 h, L = 40–80 h.

| Fase | Obiettivo | Prerequisiti | Task | Criteri d'uscita (verificabili) | ADR |
|---|---|---|---|---|---|
| **0 · Base di misura, guardie e documenti** | fissare lo stato di oggi e impedire regressioni della regola prima di toccare il codice | nessuno | T-01…T-07 | `docs/plans/analisi-motore-sca.md` presente (chiude il rimando dell'ADR «evolve»); `tests/test_security_contract.py` nella riga pytest di Verify; T-REG-6 e T-REG-7 verdi con le eccezioni elencate una per una; `benchmarks/dependency-check/real-projects/results.csv` di base committato; righe nuove in `copertura-dipendenze.md` e `upstream-gaps.md`, riviste leggendo | nessuno |
| **1 · Cancelli d'identità e d'abilitazione** | rendere impossibile un «pulito» falso a ogni abilitazione futura e correggere le identità sbagliate di oggi | fase 0 | T-08…T-11 | T-REG-1, T-REG-2 e T-REG-4 verdi; T-PIPE-8 verde (crate git omonima → `unsupported_source`, nessun finding); i test d'identità del §12.7 verdi; un import `jsr:` non produce più candidati npm. **Cancello G1**: nessun `osv` si aggiunge al registro prima di T-08 | A3 registrato `Proposed` |
| **2 · P1 su ciò che esiste** | correttezza e resilienza di npm, PyPI e crates.io; controllo preventivo conforme a D1 | fase 1 (T-12 dipende solo da T-02 e T-05) | T-12…T-25 | B2 eseguito **in questa fase** sull'export dei `components` di `security.json` v1, prima e dopo T-14, con 0 differenze di classe (a) su npm, PyPI e crates.io (D10); fixture del §12.4 verdi; T-REF-1…9 (L0) e T-KIRI-1/2/3/7/8 (L1) verdi; T-PIPE-7, T-PIPE-10 e T-PIPE-12 verdi; T-REG-6 senza eccezioni per `preflight.py`; B3 ripetuto: i quattro falsi negativi silenziosi del §7.13 (prefissi, origine Cargo, risoluzione fresca uv, manager Renovate non mappati e transitivi di `uv.lock`) non compaiono più | A5, A7, A9, A11 `Accepted` |
| **3 · Fondamenta** | estendere senza toccare il passo 9: registro completo, catalogo v2, adattatori di versione, proiezione nel nucleo, ricontrollo, banco D11 | fase 2 (T-29 dopo la prima misura di T-26) | T-26…T-45 | T-CAT-1…12 verdi; T-PIPE-1…6, 9 e 11 verdi; T-KIRI-4/5/6 verdi oppure lacune dichiarate con la causa; differenziali PEP 440, node-semver e Cargo al 100% (B1); `daodan security scan --recheck` senza la cartella del progetto (T-PIPE-5); T-REG-7 con le sole eccezioni permanenti PRB-11.6–11.8 (PRB-11.12 resta fino a T-53). **Cancelli G2–G5** chiusi (§15.3) | A2, A3, A8, A10 `Accepted`; A4 `Proposed` |
| **4 · Ecosistemi P1** | Go, Maven, Gradle, NuGet, RubyGems, Composer e Drupal, Debian e Ubuntu dall'immagine del progetto; Alpine (P2) sullo stesso produttore di sistema | fase 3 | T-46…T-56 | per ciascun ecosistema: scheda del §16.1 completa con le prove; B1 al 100% sullo schema; B3 sulla regola di decisione (falsi negativi silenziosi = 0, precisione proposta ≥ 0,95); riga aggiornata in `copertura-dipendenze.md`; righe `VERSION_RULES` e `upstream-gaps.md`; test del segno e della memoria verdi su Modal. Caso openssh Debian 12 (`1:9.2p1-2+deb12u3` non colpito, `…u2` colpito) verde | A4 (con T-47), A15, A16, A17 `Accepted` |
| **5 · Contratto v2 e superfici** | `daodan/security/v2`, GUI, CLI, MCP, HTTP ed esportazioni | T-39 e T-44 della fase 3 | T-57…T-63 | JSON Schema v2 validato su ogni stato (§12.7); `component_id` stabile fra due analisi; `browser.mjs` verde nella release, anche a 390 px; `sigrid-check src`, `sigrid-check app` e `imago-check` puliti; CycloneDX 1.7 e SARIF 2.1.0 validati con gli schemi ufficiali copiati; `analysis.state = "in_triage"` su ogni finding esportato (D2) | A6 `Accepted` (con l'ultima di T-57…T-62) |
| **6 · Servizio autonomo e distribuzione** | servizio che distribuisce l'edizione firmata e non riceve inventari dei clienti (D8) | T-29, T-30, T-32 | T-64…T-69 | T-CAT-8 e T-CAT-13 verdi; memoria di `publish` entro la regola di B4; rotazione della chiave provata end-to-end in L0; decisione sull'API di scansione SBOM presa **con la persona** e scritta (A13), in un senso o nell'altro | A12, A14 `Accepted`; A13 deciso con la persona |
| **7 · Ecosistemi e produttori P2** | feed piccoli legati ai produttori (D4), famiglia RPM, immagini rese, GitHub Actions, toolchain, osservatori, nativi, programmi esterni, SBOM in ingresso | fase 3; T-79, T-80 e T-86 dopo T-53; T-81 dopo T-46 | T-70…T-87 | come la fase 4, per ciascuna tecnologia. Un feed si accende solo quando il produttore registra release con ruolo confrontabile; fino ad allora il componente resta `no_feed` con `source_available` | nessuno nuovo |
| **8 · P3 e rifiniture** | righe del registro senza feed, famiglie restanti, rifiniture | nessuno di bloccante | T-88…T-93 | ogni gestore visto ha un `reason_code` e una riga nel piano di copertura; documenti rivisti leggendoli | nessuno |

### 15.3 Cancelli

| # | Cancello | Chiuso da | Perché |
|---|---|---|---|
| G1 | Nessun ecosistema nuovo in `ECOSYSTEMS` senza prefissi dichiarati e senza `versions.supports(scheme)` | T-08 | PRB-03 e PRB-10 diventerebbero P0 |
| G2 | Nessuna fonte nuova nel manifesto pubblicato prima di una release di Daodan che contenga il client compatibile in avanti | T-30 | oggi una fonte sconosciuta fa fallire tutta l'edizione nei client vecchi (`daodan/security/distribution.py:107`, PRB-07). Durante la transizione il publisher serve anche il formato vecchio (§8.10) |
| G3 | Nessuna fonte con classe diversa da `redistribute` nell'edizione pubblicata prima del filtro per classe | T-33 | Ubuntu e Alpine sono CC-BY-SA 4.0; DEBIAN-CVE, DLA ed EPSS sono `local_only` (PRB-06) |
| G4 | Nessun ecosistema con release o sotto-namespace (`Debian:12`, `Packagist:https://packages.drupal.org/8`) prima dell'instradamento per release | T-28 | PRB-04, P0 latente |
| G5 | Nessuna abilitazione di Go, Maven o NuGet prima dell'adattatore SCIP → coordinata e delle selezioni risolte del passo 6 | T-40, T-41 | PRB-16, PRB-20: versioni d'assembly e riferimenti senza release confrontati come release |
| G6 | Nessun produttore nuovo registra fatti senza i test del §12.10 (segno, memoria, `VERSION_RULES`) | T-37, poi ogni task di produttore | regola invalicabile e «Regole per versione degli esperti» (D11) |
| G7 | Nessun ecosistema abilitato per default senza B1 al 100% e senza falsi negativi silenziosi in B3 | T-35, T-05 ripetuto | §12.13 |

### 15.4 Grafo delle fasi

```mermaid
flowchart TD
  F0["Fase 0<br/>base di misura, guardie, documenti"] --> F1["Fase 1<br/>cancelli d'identità e d'abilitazione"]
  F1 --> F2["Fase 2<br/>P1 su npm, PyPI, crates.io<br/>B2 sui components v1"]
  F2 --> F3["Fase 3<br/>fondamenta"]
  F3 --> F4["Fase 4<br/>ecosistemi P1"]
  F3 --> F5["Fase 5<br/>contratto v2 e superfici"]
  F3 --> F6["Fase 6<br/>servizio autonomo"]
  F3 --> F7["Fase 7<br/>ecosistemi e produttori P2"]
  F4 --> F7
  F4 --> F8["Fase 8<br/>P3 e rifiniture"]
  F5 --> F8
  F6 --> F8
  F7 --> F8
```

### 15.5 Cammino critico fino al primo ecosistema nuovo

```mermaid
flowchart LR
  T02["T-02 fixture"] --> T08["T-08 prefissi e osv∧supports"]
  T03["T-03 guardie ast"] --> T08
  T08 --> T09["T-09 origine Cargo"]
  T09 --> T10["T-10 identità D5"]
  T10 --> T23["T-23 ambiente vs Kiri"]
  T23 --> T38["T-38 proiezione nel nucleo"]
  T38 --> T40["T-40 selezioni passo 6"]
  T38 --> T41["T-41 adattatore SCIP"]
  T24["T-24 comparatori"] --> T34["T-34 version_schemes"]
  T34 --> T35["T-35 B1"]
  T26["T-26 B4"] --> T29["T-29 catalogo v2"]
  T29 --> T30["T-30 manifesto in avanti"]
  T30 --> T33["T-33 classi di licenza"]
  T19["T-19 refuse e lock npm"] --> T37["T-37 banco D11"]
  T40 --> T47["T-47 Go"]
  T41 --> T47
  T35 --> T47
  T33 --> T47
  T37 --> T47
```

### 15.6 ADR per fase

I nomi seguono il §14.3. «Registrato» vuol dire file creato con stato `Proposed`; «accettato» vuol dire che la stessa
modifica porta il codice e, se tocca un ADR in vigore, lo cancella e ne riscrive le parti valide (§14.1).

| ADR | File | Registrato | Accettato | ADR in vigore che riscrive |
|---|---|---|---|---|
| A3 | `<data>-identify-components-by-purl-origin-environment-and-location-and-separate-coverage.md` | T-08 | T-44 (ultima delle task T-08…T-11, T-27, T-44) | `separate-component-identity…` |
| A5 | `<data>-match-osv-records-by-the-schemas-own-algorithm.md` | T-14 | T-14 | nessuno |
| A7 | `<data>-refuse-known-malicious-releases-through-the-producer-before-dependency-code-runs.md` | T-19 | T-19 | `run-the-analysis-as-nine-steps…` (righe 72-75) e la frase sulle conseguenze dell'ADR «evolve», senza cambiare la regola (D12) |
| A9 | `<data>-turn-off-package-manager-audits-inside-kiri.md` | T-25 | T-25 | nessuno |
| A11 | `<data>-report-informational-advisories-as-notices-not-vulnerabilities.md` | T-15 | T-15 | nessuno |
| A2 | `<data>-keep-the-advisory-catalog-in-a-versioned-schema-and-let-clients-skip-unknown-sources.md` | T-29 | T-30 | `check-dependencies…` (catalogo e distribuzione) |
| A8 | `<data>-classify-advisory-sources-by-licence-before-redistribution.md` | T-33 | T-33 | nessuno |
| A10 | `<data>-project-the-dependency-inventory-from-the-owners-records-and-recheck-it-without-the-project.md` | T-38 | T-39 | `check-dependencies…` (inventario), se A2 non l'ha già riscritto |
| A4 | `<data>-compare-versions-through-one-adapter-per-scheme-and-keep-tool-version-behaviour-in-the-experts-rules.md` | T-34 | T-47 (primo adattatore nuovo con differenziale) | nessuno |
| A15 | `<data>-model-external-programs-as-evidence-with-six-distinctions-and-let-distribution-identity-win.md` | T-53 | T-53 | nessuno |
| A16, A17 | `<data>-leave-the-linux-kernel-and-aosp-out-of-the-dependency-check.md`, `<data>-decide-affected-only-from-ecosystem-records-never-from-nvd-cpe-matches.md` | T-56 | T-56 | nessuno |
| A6 | `<data>-publish-dependency-reports-as-one-versioned-contract-with-stable-identifiers.md` | T-57 | ultima di T-57…T-62 | nessuno |
| A12, A14 | `<data>-scope-catalog-grants-and-share-quotas-across-replicas-behind-the-tls-proxy.md`, `<data>-rotate-the-catalog-signing-key-through-a-manifest-signed-by-the-previous-key.md` | T-66, T-65 | T-66, T-65 | `check-dependencies…` (grant), se non già riscritto |
| A13 | `<data>-keep-customer-inventories-off-the-catalog-service.md` | T-69 | decisione presa dalla persona il 2026-12-14 (D8): si scrive `Accepted` | nessuno |

Rispetto all'ordine consigliato del §14.3, A3 viene registrato già nella fase 1, perché i cancelli d'identità sono il
suo contenuto. Resta accettato nella fase 3, quando il registro completo e la copertura per ecosistema chiudono la
decisione. L'ADR «evolve» e la sezione di `AGENTS.md` restano come sono (D12). L'ADR
`collect-dependencies-during-module-discovery-and-indexing` resta valido se T-20 rende vera la riga 78 (§14.4).

---

## 16. Task di sviluppo indipendenti

### 16.1 Scheda di copertura di sicurezza

La scheda si compila nel testo di ogni modifica che introduce o estende una tecnologia: linguaggio, framework, gestore
di pacchetti, strumento di build, runtime, indicizzatore SCIP, osservatore dinamico, programma esterno, libreria
nativa, sistema operativo o formato di distribuzione. È un criterio di completamento. Le voci C1–C8 sono gli otto punti
della regola del proprietario (`AGENTS.md`, «Evoluzione coordinata del controllo delle dipendenze»), riportati senza
cambiarli (D12). C9–C12 vengono da altre regole vincolanti dello stesso file. C13–C15 rendono verificabili le decisioni
D1, D6 e il riuso. Ogni voce ha una risposta e una prova.

| # | Voce | Fonte della regola | Prova attesa |
|---|---|---|---|
| C1 | Quali dipendenze diventano identificabili (pacchetti, sistema, immagini, native, toolchain) | regola del proprietario, punto 1 | un caso reale del corpus o una fixture registrata con lo strumento ufficiale nel container |
| C2 | Quali campi entrano nell'inventario e con quale prova: `ecosystem`, PURL, origine (registro, URL del repository o `vcs_url`), versione con `role`, `scope`, `environment`, `location` per le copie installate, `basis`, `producer` (`tool@version`), `observed_at` | punto 2; D5 | test del produttore sulla fixture; invarianti del §12.7 |
| C3 | Se l'identità (ecosistema, nome, PURL, origini consentite) è già nel registro `daodan/core/ecosystems.py` | punto 3 | T-REG-3, T-REG-4, T-REG-5 verdi |
| C4 | Se `daodan/core/versions.py` conosce lo schema | punto 4 | adattatore con test L0 e differenziale L1 al 100% (B1) contro il comparatore ufficiale nel container |
| C5 | Quale fonte di avvisi la copre, con licenza verificata (URL e data) e classe di ridistribuzione | punto 5 | riga del registro con `license_class`; riga in `NOTICE.txt` se la fonte entra nell'edizione |
| C6 | Se il registro va esteso: `osv`, release o sotto-namespace, prefissi con licenza, limiti di trasferimento, `primary_rank` | punto 6 | T-REG-1 e T-REG-2 verdi |
| C7 | Se serve un adattatore del catalogo (formato non OSV, release, sotto-namespace, campi come `custom_ranges`) | punto 7 | fixture del §12.4 dedicate |
| C8 | Test, App e documentazione da aggiornare: enum e `labels`, `docs/architecture/services/security.md`, scheda in `docs/reference/build-tools/` | punto 8 | test GUI dell'enum verde; documenti rivisti leggendoli, senza controlli automatici sul Markdown (`CLAUDE.md`) |
| C9 | Righe `VERSION_RULES` per ogni intervallo di versione dello strumento che cambia comportamento, con le quattro condizioni: versione letta dallo strumento ufficiale; parametro documentato o letto nel sorgente pubblicato, con il file accanto; comportamento misurato su un progetto reale con il log nel benchmark; un test. Una riga in `docs/upstream-gaps.md` per ciascuna | `AGENTS.md`, «Regole per versione degli esperti» | test della riga; riga del registro con la data dell'ultimo controllo |
| C10 | Dimensionamento e visibilità della memoria: con che cosa lo strumento conta CPU e memoria nel container, quale parametro riceve `container.shape` (o perché non serve), come una chiusura per memoria arriva alla persona come causa | stessa sezione | testo nel file del produttore; test che chiude il processo per memoria e trova `producers[].state = failed` con la causa leggibile (§12.10) |
| C11 | Ogni comando nuovo che può eseguire codice del progetto gira solo in Kiri | `AGENTS.md`, «Regola invalicabile» | test con un file del progetto che lascia un segno se eseguito: il segno compare nel container e mai sull'host (§12.10) |
| C12 | Lacune dichiarate: ciò che resta `unsupported_*` o `no_feed` con il `reason_code` del §5.0, e la riga in `docs/plans/copertura-dipendenze.md` con il lavoro da fare | regola del proprietario, ultimo punto | riga presente e rivista leggendo |
| C13 | Controllo preventivo (D1): la preparazione chiama `security.refuse()` con coordinate esatte e origine pubblica verificata prima del primo comando che esegue codice delle dipendenze? Se no, perché | D1, ADR A7 | test T-KIRI dedicato con i segni, oppure il motivo scritto |
| C14 | Le prove `referenced` (SCIP) e `observed` (passo 7) non diventano mai la versione confrontata | D6 | proprietà 6 del §12.5 verde per il produttore |
| C15 | Se la tecnologia usa un ecosistema già coperto, la modifica non tocca `daodan/security/` | regola del proprietario, riuso | diff della modifica |

**Esempio 1, un nuovo framework JavaScript su npm.** C1–C2 dal produttore npm esistente; C3–C7 già coperti; C9–C11
solo se il framework porta un comando nuovo; C13 già coperto da T-19; C15 «sì, invariato». Basta la riga del piano se il
framework introduce file nuovi da leggere.

**Esempio 2, Ruby.** C1–C2: analizzatore Ruby, integrazione Bundler (passi 3-4), preparazione in Kiri, SCIP Ruby,
osservatore dinamico Ruby. C3: riga `rubygems` con `pkg:gem` e l'origine `https://rubygems.org`. C4: adattatore `gem`
sopra `Gem::Version` con differenziale. C5: OSV `RubyGems` (GHSA CC-BY 4.0, MAL). C9: righe `VERSION_RULES` di Bundler
se il formato o il comando cambiano tra versioni. C10: memoria di Bundler. C11: test del segno con un `Gemfile` che
esegue codice. C13: `refuse()` prima di `bundle install` (`extconf.rb`). Il passo 9 confronta solo le gem identificate
con gli avvisi di RubyGems; cambia solo la riga del registro.

### 16.2 Convenzioni dell'elenco

- **Id.** `T-01`…`T-93`. I test citati hanno nomi propri (`T-REG-n`, `T-OSV`, `T-REF-n`, `T-KIRI-n`, `T-CAT-n`,
  `T-PIPE-n`, §12) e non sono task.
- **Dimensione.** S = 4–8 h, M = 16–32 h, L = 40–80 h: **stime** di lavoro di sviluppo, senza revisione né corse su
  Modal. Una task che supera la sua stima si divide, non si allarga.
- **Priorità.** Quella del registro dei problemi (§6) per i PRB che la task chiude. Se una task ne chiude più di uno,
  vale la più alta.
- **«Scheda».** La task introduce o estende una tecnologia: va compilata la scheda del §16.1 nel testo della modifica.
- **File.** Percorsi probabili, verificati sull'albero del 2026-12-13 quando esistono. «Nuovo» indica un file da creare.
- **Accettazione.** Ogni criterio si verifica con un test, un benchmark o una lettura documentata. Il Markdown si
  rivede leggendo.

### 16.3 Fase 0 · Base di misura, guardie e documenti

**T-01 · Salvare questa analisi nel percorso che l'ADR «evolve» cita** · Area: documentazione · Chiude: PRB-102
(LAC-90) · P3 · S (4–8 h, stima) · Dipende da: nessuna
- File: `docs/plans/analisi-motore-sca.md` (nuovo). Fatto in questa modifica, con le parti in `docs/plans/analisi-motore-sca/`.
- Accettazione: i rimandi di `docs/adr/2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md:47,51`
  puntano a un file esistente senza toccare l'ADR; la sezione di `AGENTS.md` resta invariata (D12); documento rivisto
  leggendolo.

**T-02 · Fixture OSV, copie datate dei dati pubblici e file di test del contratto** · Area: test · Chiude: nessun PRB
(base di T-08, T-10, T-27) · P1 · M (16–32 h, stima) · Dipende da: nessuna
- File: `tests/fixtures/osv/` (nuovo: record sintetici, copia datata di `ecosystems.txt` con 45 ecosistemi,
  indice dei 43 tipi PURL, pattern `$defs/prefix` dello schema OSV 1.9.3, ciascuno con URL e data),
  `tests/test_security_contract.py` (nuovo), `.github/verify.json` (file aggiunto alla riga pytest di sicurezza;
  `jsonschema` nella riga `prepare`, già dipendenza del prodotto, `pyproject.toml:12`).
- Accettazione: Verify verde; un test `security_integration` riscarica le tre copie su Modal e fallisce se sono
  cambiate; fixture sotto 200 kB in tutto (proposta); il tempo del comando pytest di sicurezza letto nella prima corsa
  di CI diventa la base della regola di bilancio (§12.1; oggi non accertato).

**T-03 · Guardie `ast` del consumatore e dei comparatori** · Area: test · Chiude: la parte di guardia di PRB-23 e
PRB-11 · P1 · S (4–8 h, stima) · Dipende da: T-02
- File: `tests/test_security_contract.py`.
- Accettazione: T-REG-6 e T-REG-7 (§12.2) usano `ast`, il parser ufficiale di Python. T-REG-6 fallisce su una copia
  di `daodan/security/preflight.py` di oggi (dimostrato una volta nel testo della modifica) ed è verde con l'eccezione
  temporanea `preflight.py → T-19`. T-REG-7 è verde con le eccezioni permanenti PRB-11.6–11.8, ciascuna con il motivo,
  e con le eccezioni temporanee di PRB-11, ciascuna con la task che la toglie. Togliere un'eccezione senza la
  correzione fa fallire il test.

**T-04 · Test dei comportamenti del nucleo oggi scoperti** · Area: test · Chiude: PRB-77 (LAC-80) · P2 · M (16–32 h,
stima) · Dipende da: T-02
- File: `tests/test_security.py`, `tests/test_security_transport.py`.
- Accettazione: ogni caso di LAC-80 il cui comportamento attuale è corretto ha un test L0 (per esempio `Retry-After`
  in formato data, quote orarie, 200 con ETag identico, `groups` con più CVE). I casi il cui comportamento va corretto
  (eventi non ordinati, `informational`, record senza `affected`) entrano con la task che li corregge (T-13, T-14,
  T-15), elencati nel testo della modifica. Il comando pytest di Verify non cresce di oltre 10 s (proposta).

**T-05 · B3: base su progetti reali** · Area: benchmark · Chiude: parte di LAC-82 · P1 · L (40–80 h, stima) ·
Dipende da: nessuna
- File: `benchmarks/dependency-check/real-projects/{README.md,run.py,results.csv}` (nuovi).
- Accettazione: README con Question, Component, Method, Decision rule, Result, Limits; regola di scelta del corpus e
  regola di decisione del §12.13 committate **prima** della corsa; da 10 a 20 progetti per npm, PyPI e crates.io a
  commit fissati; oracoli da release con versione e hash fissati, sulla stessa edizione (osv-scanner v2.7.1
  `--offline`, `npm audit --package-lock-only`, `pip-audit -s osv --locked`, `cargo audit`); `results.csv` con
  TP/FP/FN giudicati, falsi negativi silenziosi a parte e copertura per `reason_code`. Le opzioni di `cargo audit`
  si confermano sull'`--help` della versione fissata (oggi non accertate).

**T-06 · Righe del piano di copertura, ordine riconciliato e righe di `upstream-gaps.md`** · Area: documentazione ·
Chiude: PRB-104, LAC-92, LAC-93, LAC-94 · P2 · M (16–32 h, stima) · Dipende da: nessuna
- File: `docs/plans/copertura-dipendenze.md`, `docs/upstream-gaps.md`.
- Accettazione: righe nuove per Rebar3/OTP, Arch, distribuzioni OSV minori, pre-commit, GitLab CI, CPAN (fonte
  CPANSA-DB, Artistic-2.0), LuaRocks e «Fuori ambito» (kernel, AOSP); Hatch, Pipenv, PDM e conda con una riga propria;
  l'ordine di lavoro del piano coincide con il §15 (RubyGems e Composer nella fase 4, in parallelo a Go, Maven e NuGet);
  righe in `upstream-gaps.md` per le discrepanze di purl-spec (`golang`, `nuget`, `distro` di `deb` e `rpm`), per
  `packageurl-python` e per l'enum OSV di 55 ecosistemi contro i 45 archivi del bucket, ciascuna con la issue a monte e
  la data del controllo; il port node-semver resta indicato come proposta finché A4 non è accettato. Rivisto leggendo.

**T-07 · Sezione «Copertura di sicurezza» nelle schede degli strumenti** · Area: documentazione · Chiude: PRB-78
(LAC-91) · P2 · M (16–32 h, stima) · Dipende da: T-06
- File: `docs/reference/build-tools/*.md` (a partire da `conan.md`, `vcpkg.md`, `bazel.md`, `meson.md`, `zig.md`).
- Accettazione: ogni scheda ha la sezione con le voci C1–C15 del §16.1, compilate con lo stato di oggi e i rimandi ai
  PRB e LAC aperti; nessuna scheda dichiara una copertura che il registro non ha. Rivisto leggendo.

### 16.4 Fase 1 · Cancelli d'identità e d'abilitazione

**T-08 · Prefissi e schema di versione nel registro; vincolo `osv ∧ versions.supports(scheme)`** · Area: registro e
catalogo · Chiude: PRB-03, PRB-10 (LAC-41, LAC-50) · P1, P0 latente · M (16–32 h, stima) · Dipende da: T-02, T-03 ·
Scheda
- File: `daodan/core/ecosystems.py:3-5,12-49`, `daodan/security/sources.py:11,27,38,107`,
  `daodan/core/versions.py:28-37,218-230`, `daodan/security/NOTICE.txt`.
- Accettazione: `ADVISORIES` sparisce da `sources.py`; prefissi accettati per ecosistema con licenza in `SOURCES`
  (LAC-50); T-REG-1 e T-REG-2 verdi; un prefisso presente nell'archivio e assente dal registro compare come conteggio
  `source_prefix_ignored` per feed, mai scartato in silenzio; un `osv` senza adattatore non entra in `ECOSYSTEMS`
  (test); `daodan security ecosystems` mostra i prefissi; ADR A3 registrato `Proposed`.

**T-09 · Origine Cargo conservata e origini consentite** · Area: passo 4 (`premap/cargo.py`) e registro · Chiude:
PRB-13 (parte Cargo), LAC-22 (Cargo) · P1 (D3) · M (16–32 h, stima) · Dipende da: T-08 · Scheda
- File: `daodan/core/premap/cargo.py:42-65`, `daodan/core/ecosystems.py` (`allowed_origins` di `crates`:
  `registry+https://github.com/rust-lang/crates.io-index`, `sparse+https://index.crates.io/`),
  `daodan/security/inventory.py`, `daodan/security/scan.py`, `daodan/security/coverage.py`,
  `daodan/core/dynamic/callgrind.py:70`, `viewer/app/security.ts` (`labels`).
- Accettazione: una fixture di `cargo metadata --format-version 1` registrata nel container con crates.io, sparse,
  git, percorso e registro alternativo dà `checked` solo per i primi due; gli altri danno `unsupported_source` con
  `git_source`, `path_source` o `private_registry`; T-REG-4 e T-PIPE-8 verdi; un prefisso d'origine sconosciuto dà
  `unsupported_source`; l'osservatore Callgrind non produce identità `crates` senza origine; motivo nel testo: falsi
  positivi e negativi d'identità limitati alle crate non di registro (D3).

**T-10 · Identità del componente con origine, ambiente e posizione** · Area: proiezione dell'inventario · Chiude:
PRB-14 (parte identità) · P1 · M (16–32 h, stima) · Dipende da: T-09
- File: `daodan/security/inventory.py:193-217` (chiave a `:210`; il codice si sposta poi con T-38),
  `tests/test_security_contract.py`.
- Accettazione: `component_id` = hash del PURL con i qualificatori d'origine (`repository_url` o `vcs_url`), più
  l'ambiente e, per le copie installate, la posizione (D5); i test d'identità del §12.7 verdi: cambia con l'origine
  (crate git contro crates.io), con l'ambiente e con la posizione (due `node_modules`), resta uguale fra due analisi
  dello stesso inventario e fra due edizioni del catalogo.

**T-11 · Import JSR e deno.land fuori dallo spazio npm** · Area: passo 3 (Renovate) e registro · Chiude: PRB-15
(LAC-06, parte identità) · P1 · S (4–8 h, stima) · Dipende da: T-08 · Scheda
- File: `daodan/core/premap/renovate.py:1109` (`"deno": "npm"`), `daodan/core/ecosystems.py` (voce `jsr` senza `osv`),
  `daodan/security/scan.py:62-84`.
- Accettazione: un import `jsr:@std/path` dà un componente `jsr` con `no_feed` e `no_purl_type`, mai un candidato npm;
  un import `npm:` resta npm; una fixture registrata da Renovate 44.239.1 nel container mostra che cosa emette il
  manager `deno` per `jsr:` (oggi non accertato); se non lo emette, la lacuna resta dichiarata nel piano.

### 16.5 Fase 2 · P1 su ciò che esiste (npm, PyPI, crates.io)

**T-12 · B2: parità del matcher con osv-scanner sui `components` v1** · Area: benchmark · Chiude: parte di LAC-82 ·
P1 · M (16–32 h, stima) · Dipende da: T-02, T-05 (corpus)
- File: `benchmarks/dependency-check/matcher-parity/{README.md,run.py,results.csv}` (nuovi). L'esportazione dei
  `components` di `security.json` v1 (`daodan/security/scan.py:165-166`) in `osv-scanner.json` sta nello script del
  benchmark finché l'adattatore di lettura v1 → v2 (T-57) non la sostituisce.
- Accettazione (D10): nessuna dipendenza dal contratto v2, dalla proiezione o da fasi successive; osv-scanner v2.7.1
  da release con hash fissato, `--offline`, quindi senza la risoluzione transitiva di deps.dev;
  `OSV_SCANNER_LOCAL_DB_CACHE_DIRECTORY` sugli stessi `all.zip` del catalogo; sintassi `--lockfile osv-scanner:<file>`
  confermata sull'`--help` della versione fissata (oggi non accertata); classi (a), (b), (c) scritte nel README prima
  della misura; prima corsa **prima** di T-14 come base, seconda dopo; uscita della fase: 0 differenze di classe (a) su
  npm, PyPI e crates.io.

**T-13 · Ingestione tollerante per record, con `rejected` e soglia** · Area: catalogo · Chiude: PRB-02 · P1 · M
(16–32 h, stima) · Dipende da: T-02
- File: `daodan/security/sources.py:42-56,128-133`, `daodan/security/catalog.py:159,179-186`.
- Accettazione: le fixture del §12.4 dei record malformati danno `rejected` con il motivo; sotto la soglia il feed resta
  `ready`, sopra diventa `failed` e l'edizione precedente resta; `rejected` per feed compare in `status` e nella tabella
  `feeds`, e nel manifesto firmato solo dopo T-30 (G2); la soglia proposta (1%, c1) si fissa e si committa prima della
  misura di B4.

**T-14 · Matcher alla lettera dello schema OSV 1.9.3** · Area: `daodan/security/matching.py` · Chiude: PRB-05,
PRB-39, PRB-88, PRB-89, PRB-92 · P1 (PRB-05, condizionata) · M (16–32 h, stima) · Dipende da: T-02, T-12 (prima corsa)
- File: `daodan/security/matching.py:10-62,87-108`, `daodan/security/scan.py:38-41`.
- Accettazione: le proprietà 1–5 e 7 del §12.5 verdi; fixture di `limit` come tetto globale, `"*"` come infinito,
  eventi in ordine sparso, `fixed` senza `introduced` (qualità `malformed_range`); `upstream` resta arricchimento e non
  entra nei gruppi; il primario del gruppo d'alias segue il registro (`primary_rank`), non l'ordine lessicografico;
  la scelta su `1.2.3+meta` scritta e provata; B2 con 0 differenze di classe (a); ADR A5 `Accepted`.

**T-15 · Avvisi informativi come `notices`** · Area: catalogo, passo 9, CLI, GUI · Chiude: PRB-01 (LAC-76) · P1 · M
(16–32 h, stima) · Dipende da: T-13
- File: `daodan/security/sources.py:47-56`, `daodan/security/matching.py:99-101`, `daodan/security/scan.py:24-42`,
  `daodan/security/cli.py:72`, `viewer/app/security.ts`.
- Accettazione: un record con `affected[].database_specific.informational` (`unmaintained`, `unsound`, `notice`) va in
  `notices`; non cambia `coverage.affected`, lo stato del componente né il codice d'uscita; la GUI lo mostra a parte;
  il conteggio sull'edizione del 2026-12-13 (272 `unmaintained`, 244 `unsound`, 7 `notice`, ritirati esclusi) si
  ripete nel testo della modifica come prova; ADR A11 `Accepted`.

**T-16 · Possibile malware come segnale di prima classe** · Area: passo 9, CLI, GUI · Chiude: PRB-09 · P1 · S (4–8 h,
stima) · Dipende da: nessuna
- File: `daodan/security/scan.py:82-83,214`, `daodan/security/cli.py:72`, `viewer/app/plan.ts:59-64`,
  `viewer/app/dependency-security.tsx`.
- Accettazione: il riepilogo ha `possible_malware`; la GUI lo distingue da «Verifica parziale»; la CLI esce con 1
  (poi con l'insieme predefinito di `--fail-on`, T-59); test L0 e caso in `viewer/test/browser.mjs`.

**T-17 · Gate `needs_refresh` con busta completa e pagina resiliente** · Area: snapshot, MCP, GUI · Chiude: PRB-25
(LAC-83) · P1 · S (4–8 h, stima) · Dipende da: nessuna
- File: `daodan/core/snapshot.py:1390-1408`, `daodan/core/mcp_service.py:786-792`,
  `viewer/app/dependency-security.tsx:83-85,94,97`, `viewer/app/security.ts:183`.
- Accettazione: `node:test` di `receipt` con il gate verde in Verify; T-PIPE-10 verde su Modal; caso `needs_refresh` in
  `browser.mjs` (release); `sigrid-check app` e `imago-check` puliti; nessuna classe né stile propri.

**T-18 · Lettore del verdetto salvato (`origin = saved`)** · Area: MCP, HTTP dell'App, CLI, GUI · Chiude: PRB-26
(LAC-70) · P1 · M (16–32 h, stima) · Dipende da: T-17
- File: `daodan/core/mcp_service.py:330,786-792`, `daodan/core/app.py:512-514`, `daodan/security/cli.py`
  (`--saved`), `daodan/security/scan.py:202,208-214`, `viewer/app/dependency-security.tsx:98-113`.
- Accettazione: GUI, MCP e CLI mostrano per default il verdetto del passo con `origin`; il ricontrollo resta
  un'azione esplicita; lo stato `blocked` non toglie più l'inventario salvato; test in `tests/test_codebase_map_mcp.py`
  e `tests/test_codebase_map_app.py` su Modal.

**T-19 · `security.refuse()` puro e lettura del lock npm nella preparazione Node (D1)** · Area: Kiri
(`preparation/node.py`) e passo 9 · Chiude: PRB-23, PRB-63, parte npm di PRB-24 · P1 · M (16–32 h, stima) ·
Dipende da: T-03, T-14
- File: `daodan/security/preflight.py:9-41`, `daodan/core/preparation/node.py:765-776`,
  `daodan/core/premap/npm_lock.py` (riuso di `locked(..., public_only=True)`), `tests/test_security.py`.
- Accettazione: `refuse(ecosystem, coordinates, *, edition)` è pura sul catalogo locale e usa il matcher centrale; la
  preparazione Node estrae le coordinate (release esatta bloccata o selezionata, origine pubblica verificata) e le
  passa; `preflight.py` non importa `npm_lock` e non legge file (eccezione di T-REG-6 tolta); T-REF-1…9 verdi in L0
  per ogni forma d'intervallo OSV; T-KIRI-1/2/3/7/8 verdi su Modal con i segni (la radice di controllo lascia il segno,
  quella colpita no, nessun segno sull'host); un record MAL con feed `stale` blocca e lascia `feed_stale`; nessuna
  corrispondenza con feed `stale` o mancante procede con `dependency_check_unavailable` e la causa, mai «verificato»;
  una vulnerabilità ordinaria non blocca mai; le lacune arrivano al rapporto finale; ADR A7 `Accepted` con la
  riscrittura dell'ADR nine-steps e della frase sulle conseguenze dell'ADR «evolve».

**T-20 · PyPI: release di `uv.lock` e `pylock.toml`, origine dell'indice, `resolved_fresh`** · Area: passo 4
(`premap/uv.py`, `uv_pip.py`, `poetry.py`) · Chiude: PRB-19, PRB-13 (parte PyPI, compresa la sorgente di Poetry) ·
P1 · M (16–32 h, stima) · Dipende da: T-09 · Scheda
- File: `daodan/core/premap/uv.py:25,72-112`, `daodan/core/premap/uv_pip.py:1-10,59-62,94`,
  `daodan/core/premap/poetry.py`, `daodan/core/ecosystems.py` (`allowed_origins` di `pypi`: `https://pypi.org/simple`).
- Accettazione: le release di pylock entrano come `locked` con indice e marker; `package_graphs` da `uv.lock` (rende
  vera la riga 78 dell'ADR `collect-dependencies…`, §14.4); una voce vcs o directory dà `unsupported_source`;
  `uv pip compile` dà `kind=resolved` (ruolo `resolved_fresh`, §9.2) con `observed_at` e verdetto marcato «alla data della risoluzione»; un indice
  privato o una sorgente Poetry non pubblica dà `private_registry`; se `pylock.toml` cambia con la versione di uv,
  riga `VERSION_RULES` con le quattro condizioni (C9); una fixture registrata nel container dice se uv 0.11.28 compila
  `[[packages.dependencies]]` (oggi non accertato).
- Stato al 31 dicembre 2026: le release di `uv.lock`, `poetry.lock` e `pylock.toml` entrano come `locked` dal passo 3
  ([ADR](../../adr/2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md)), con l'indice da cui vengono. Restano i marker di ogni release, `package_graphs` e `resolved_fresh`.

**T-21 · Manager Renovate senza mappatura resi visibili** · Area: passo 3 (`premap/renovate.py`) · Chiude: PRB-17 ·
P1 · S (4–8 h, stima) · Dipende da: nessuna
- File: `daodan/core/premap/renovate.py:276-277,1104-1124`.
- Accettazione: T-PIPE-7 verde; ogni manager senza mappatura (26 mappati oggi) compare in `unowned` con
  `manager_not_mapped` e il sito; `partial` resta `partial`; l'elenco dei manager presenti nella versione 44.239.1
  si legge dal binario nel container e si committa come fixture (oggi non accertato).

**T-22 · Misura di `lockedVersion` di Renovate come prova `locked`** · Area: passo 3 e benchmark · Chiude: PRB-18
(LAC-30) · P1 condizionata · M (16–32 h, stima) · Dipende da: T-21
- File: `benchmarks/dependency-check/renovate-locked/{README.md,run.py,results.csv}` (nuovi),
  `daodan/core/premap/renovate.py:1120`.
- Accettazione: regola di decisione committata prima (proposta: per ogni manager, `lockedVersion` coincide con la
  release del lock letto dallo strumento ufficiale nel 100% delle voci campionate); misura per i manager `bundler`,
  `composer`, `pub`, `swift`, `mix`, `gleam` e per `currentDigest` di `github-actions`; esito per manager: adottato
  come prova `locked` con `producer = renovate@44.239.1` (il codice entra con T-51, T-52, T-70…T-72, T-82) oppure
  scartato con il motivo nel piano di copertura.

**T-23 · Ambiente del progetto separato da quello di Kiri** · Area: Kiri e produttori · Chiude: PRB-14 (parte
ambiente), LAC-23; prepara PRB-21 · P1 · M (16–32 h, stima) · Dipende da: T-10 · Scheda
- File: `daodan/core/preparation/__init__.py:146`, `daodan/core/preparation/libraries.py`,
  `daodan/core/preparation/system_packages.py:173-177`.
- Accettazione: ogni prova installata, distribuita od osservata porta `environment` (`project`,
  `project-image:<digest>`, `kiri:<digest>`); ciò che appartiene all'immagine di Kiri ha `scope =
  daodan-infrastructure`, resta visibile a parte ed è escluso dai conteggi del progetto; T-PIPE-12 verde.

**T-24 · Comparatori indipendenti portati sul motore attuale** · Area: nucleo e produttori · Chiude: PRB-11.1–11.3,
PRB-11.9–11.11, PRB-95, PRB-96 · P1 per la regola · M (16–32 h, stima) · Dipende da: T-03
- File: `daodan/core/premap/tox.py:99-115`, `daodan/core/dynamic/python.py:120-125,463`,
  `daodan/core/preparation/node.py:419-468`, `daodan/core/stack_recognition.py:170-173`,
  `daodan/core/premap/uv_pip.py:61`, `daodan/core/versions.py:67-77,86-92`,
  `daodan/core/preparation/python.py:122-131`.
- Accettazione: ogni sotto-voce usa l'API di `versions.py` (`python_at_least`, `in_cycle`, `normalize`,
  `pinned_release`, che accetta solo `==` e `===`); `_locked_lerna_version` legge il fatto `node_declarations[].locked`
  invece di rileggere i lock; `1.21rc1` non diventa `(1, 21)`; `3.13.0rc1` si classifica con PEP 440; le eccezioni
  temporanee corrispondenti di T-REG-7 spariscono; PRB-11.6–11.8 restano eccezioni permanenti con un commento accanto
  e nell'elenco del test.

**T-25 · Audit nativi spenti in Kiri** · Area: Kiri (`preparation/dotnet.py`) · Chiude: PRB-98 · P3 · S (4–8 h,
stima) · Dipende da: nessuna
- File: `daodan/core/preparation/dotnet.py:26-28`.
- Accettazione: `-p:NuGetAudit=false` nel ripristino; test del comando; ADR A9 `Accepted`. Sta in questa fase perché
  corregge il codice di oggi, come vuole l'ordine d'accettazione del §14.3; il verdetto resta uno solo, quello del
  passo 9.

### 16.6 Fase 3 · Fondamenta

**T-26 · B4: prestazioni del catalogo e del confronto** · Area: benchmark · Chiude: LAC-65 (parte misura) · P2 · M
(16–32 h, stima) · Dipende da: T-02
- File: `benchmarks/dependency-check/performance/{README.md,run.py,results.csv}` (nuovi).
- Accettazione: regole del §12.13 committate prima; misure su Modal di `update` per ecosistema (tempo, RSS, dimensione
  SQLite), incrementale su 7 giorni, `publish`, `sync` selettivo, confronto su 100, 1.000, 10.000 e 50.000 componenti;
  decompressione di `Ubuntu/all.zip` misurata a flusso (i 9,35 GiB di c1 sono non accertati); la soglia di scarto dei
  record di T-13 fissata con questa misura.

**T-27 · Registro completo ed `ecosystems.purl()`** · Area: nucleo (`ecosystems.py`) · Chiude: PRB-34, PRB-57 · P2
(fondamenta delle fasi 4 e 7) · M (16–32 h, stima) · Dipende da: T-08, T-10
- File: `daodan/core/ecosystems.py`, `daodan/security/sources.py:72-79`, `daodan/security/scan.py:117`,
  `daodan/security/cli.py:61-65`, `pyproject.toml` e `daodan/core/requirements.txt` se si adotta
  `packageurl-python` 0.17.6 (MIT, solo codifica, senza la sua normalizzazione dei nomi).
- Accettazione: campi `scheme`, `osv`, `osv_release`, prefissi con licenza, `purl_type`, `name_key`,
  `allowed_origins`, limiti di trasferimento, `license_class`, `primary_rank`; T-REG-3 e T-REG-5 verdi (tipi `opam`,
  `luarocks`, `vcpkg`, `bazel`, `otp` presenti; `helm`, `bioconductor`, `githubactions` assenti); nessuna lista scritta
  a mano in `sources.py` o `scan.py`; codifica secondo ECMA-427 2ª edizione.

**T-28 · Ecosistema per release e sotto-namespace** · Area: registro, catalogo, matcher · Chiude: PRB-04 (LAC-10,
prerequisito) · P1, P0 latente · M (16–32 h, stima) · Dipende da: T-27
- File: `daodan/security/sources.py:11,49`, `daodan/core/ecosystems.py:17`, `daodan/security/matching.py`.
- Accettazione: fixture `Debian:12`, `Alpine:v3.22`, `Ubuntu:22.04:LTS` e `Packagist:https://packages.drupal.org/8`
  instradate al feed della release o del sotto-namespace; un componente senza release dà `release_unknown`; G4 chiuso.

**T-29 · Catalogo v2: `user_version`, deduplicazione, validazione per fonte, ETag rifiutato** · Area: catalogo ·
Chiude: PRB-36, PRB-37, PRB-83 · P2 · L (40–80 h, stima) · Dipende da: T-26 (prima misura), T-13
- File: `daodan/security/catalog.py:20-35,69-74,95-124,134-186`.
- Accettazione: T-CAT-1, 2, 3, 4 e 11 verdi; un catalogo v1 diventa v2 vuoto con `update` completo e la tabella
  `replica` conservata per l'anti-rollback; uno stesso GHSA in npm e Maven è una riga in `advisories` e due in
  `affected`; un conteggio incoerente rende `unavailable` solo il suo ecosistema; ADR A2 registrato `Proposed`.

**T-30 · Manifesto compatibile in avanti** · Area: distribuzione · Chiude: PRB-07 · P1 · M (16–32 h, stima) ·
Dipende da: T-29
- File: `daodan/security/distribution.py:21,101-116,141`, `tests/test_security.py:345-370`.
- Accettazione: `catalog_format` con maggiore e minore; un client accetta la stessa maggiore con campi facoltativi in
  più; una fonte sconosciuta si ignora con `unknown_source_skipped`, mentre firma e digest delle fonti note si
  verificano comunque (T-CAT-7 nella forma nuova); il test esistente cambia nella stessa modifica che accetta A2;
  `NOTICE` come file indirizzato per digest; G2 dichiarato nel testo della modifica.

**T-31 · Limiti di trasferimento per feed e lettura a flusso** · Area: `transport.py`, `sources.py`, registro ·
Chiude: PRB-08 (LAC-61) · P1 all'abilitazione di Ubuntu · M (16–32 h, stima) · Dipende da: T-26, T-27
- File: `daodan/security/transport.py:24,131,152`, `daodan/security/sources.py:33`, `daodan/core/ecosystems.py`.
- Accettazione: T-CAT-10 verde (`Ubuntu/all.zip`, 954.527.818 B compressi, non bloccato dal limite globale di 768 MiB);
  scadenza e limite di decompressione per feed; RSS di `update` con Ubuntu entro la regola proposta di B4 (≤ 1 GiB).

**T-32 · Aggiornamento incrementale da `modified_id.csv` con riconciliazione** · Area: catalogo · Chiude: PRB-35
(LAC-60) · P2, prerequisito pratico di Ubuntu · M (16–32 h, stima) · Dipende da: T-29
- File: `daodan/security/catalog.py:134-160`, `daodan/security/sources.py`, `daodan/security/distribution.py:76-80`.
- Accettazione: T-CAT-5 e T-CAT-6 verdi; cursore per ecosistema; riconciliazione periodica con `all.zip` (se OSV
  segnali le cancellazioni fisiche in `modified_id.csv` è non accertato, quindi la riconciliazione resta); frequenza e
  traffico entro la regola di B4.

**T-33 · Classi di licenza per fonte e per record; `NOTICE`** · Area: registro, distribuzione · Chiude: PRB-06,
PRB-81 (parte) · P1 latente · M (16–32 h, stima) · Dipende da: T-27, T-30
- File: `daodan/core/ecosystems.py`, `daodan/security/distribution.py:85-86`, `daodan/security/catalog.py`
  (`SOURCES`), `daodan/security/NOTICE.txt`.
- Accettazione: classi `redistribute`, `redistribute_share_alike`, `redistribute_with_notice`, `local_only`,
  `excluded`; T-CAT-9 verde; nessuna fonte `local_only` o `excluded` nell'edizione pubblicata; Ubuntu e Alpine in file
  separati con licenza nel manifesto; `NOTICE` dice che i record arrivano adattati da OSV.dev; G3 chiuso; ADR A8
  `Accepted`.

**T-34 · `version_schemes/` e API per schema e ruolo; differenziali PEP 440, Cargo e node-semver** · Area: nucleo
(`versions.py`) · Chiude: PRB-44 (parte ruolo), PRB-45, PRB-46 · P2 · L (40–80 h, stima) · Dipende da: T-24
- File: `daodan/core/versions.py:28-43,130-176,218-230`, `daodan/core/version_schemes/` (nuovo),
  `tests/test_versions.py`.
- Accettazione: `parse(scheme, role, text)`, `compare`, `equal`, `in_interval`, `admits`, `supports(scheme)`; PEP 440,
  node-semver e Cargo passano negli adattatori senza cambiare comportamento (i 22 casi di
  `test_native_version_semantics` e il differenziale npm restano verdi); un ruolo mancante si rifiuta; `declared` e
  `minimum` non sono mai confrontabili come release; differenziali `security_integration` PEP 440 (`packaging`, anche
  26.3 contro 26.4 sulle prerelease, oggi non accertato) e Cargo (crate `semver` della versione fissata) verdi su
  Modal; il differenziale npm si esegue a ogni aggiornamento di `node-semver`; riga in `upstream-gaps.md` per il port;
  ADR A4 registrato `Proposed`.

**T-35 · B1: parità degli adattatori** · Area: benchmark · Chiude: parte di LAC-82 · P2 · M (16–32 h, stima) ·
Dipende da: T-34
- File: `benchmarks/dependency-check/version-schemes/{README.md,run.py,results.csv}` (nuovi).
- Accettazione: per PEP 440, node-semver e Cargo, coppie dai confini dell'`all.zip` dell'edizione e dalla griglia del
  §12.3, confrontate con l'oracolo nel container; 0 disaccordi; versioni illeggibili sotto lo 0,5% dei confini
  (proposta); i vettori `semantic/testdata` di OSV-SCALIBR usati come casi, non come oracolo; struttura pronta per gli
  schemi delle fasi 4 e 7.

**T-36 · Adattatore `docker-tag` e fine dei parser di tag duplicati** · Area: nucleo, passo 3 · Chiude: PRB-11.4,
PRB-11.5 · P2 · M (16–32 h, stima) · Dipende da: T-34
- File: `daodan/core/premap/renovate.py:195-216`, `daodan/core/versions.py:103-127`, `daodan/core/version_schemes/`.
- Accettazione: un solo adattatore (tag → versione e variante; digest → sola uguaglianza); se il modulo di versioning
  `docker` di Renovate è nel container (oggi non accertato) si usa come oracolo del differenziale, altrimenti vettori
  scritti con la soluzione valutata accanto; eccezioni temporanee di T-REG-7 tolte.

**T-37 · Banco comune per i produttori nuovi: segno, memoria, `VERSION_RULES`** · Area: test e Kiri · Chiude: PRB-27
(LAC-29, LAC-85) · P1 · M (16–32 h, stima) · Dipende da: T-19
- File: helper in `tests/` (nome da fissare) riusato da `tests/test_security.py` e dai test dei produttori,
  `tests/modal_pytest.py`.
- Accettazione: un helper crea un progetto di prova con un file che lascia un segno se eseguito e verifica che il
  segno compaia solo nel container e mai sull'host; un helper chiude un processo per memoria e verifica
  `producers[].state = failed` con la causa leggibile; un modello di test per una riga `VERSION_RULES`; T-KIRI-1 lo
  usa già; ogni task di produttore successiva lo usa (G6).

**T-38 · Proiezione dell'inventario fuori da `daodan/security/` (opzione B del §8.5)** · Area: nucleo, passi 4, 6 e 7 ·
Chiude: PRB-41, PRB-42 (parte stdlib), PRB-48, PRB-49, PRB-62 (LAC-24) · P2 · L (40–80 h, stima) · Dipende da: T-27,
T-23
- File: `daodan/core/dependency_inventory.py` (nuovo), `daodan/core/technologies.py` (`unowned_dependencies` da
  `derive`), `daodan/security/inventory.py:10,29-155,193-217` (svuotato), `daodan/security/coverage.py:5-11`,
  indicizzatori Python e Go (`scope = stdlib`), schema della sezione d'inventario (`daodan/dependencies/v1`).
- Accettazione: nessun file nuovo accanto a `premap.json` e `technologies.json`; i proprietari scrivono `basis`,
  `producer`, origine, ruolo e ambiente nei record che già scrivono; `_remaining` sparisce e `daodan/security/` non
  importa più funzioni private di `technologies`; `PACKAGE_READERS` diventa una dichiarazione del lettore;
  `compare.kind` solo `installed`, `locked` o `resolved`; `producers[]` (riepilogo dei livelli di prova) e `unowned[]`
  obbligatori; invarianti del §12.7 verdi; T-PIPE-1 e T-PIPE-2 verdi; ADR A10 registrato `Proposed`.

**T-39 · Ricontrollo dell'inventario salvato senza progetto** · Area: passo 9, CLI · Chiude: PRB-38, PRB-74 (LAC-27,
LAC-63) · P2 · M (16–32 h, stima) · Dipende da: T-38, T-18
- File: `daodan/security/scan.py:165-176,199-234`, `daodan/security/cli.py`, `daodan/core/snapshot.py`.
- Accettazione: `daodan security scan --recheck` legge solo la sezione d'inventario salvata e il catalogo; T-PIPE-5
  verde con la cartella del progetto rinominata e non leggibile; T-PIPE-6 e T-PIPE-9 verdi; un esito `unavailable` o
  un ricontrollo non sovrascrive la sezione salvata; il gate dipende dai digest, non da `technologies.state`;
  `origin: "recheck"` in un file nominato dall'ADR; ADR A10 `Accepted`.

**T-40 · Selezioni risolte del passo 6 come prova generica** · Area: passo 6 (`engine_pass.py`) · Chiude: PRB-20
(parte generica e Rust; LAC-20) · P1 · M (16–32 h, stima) · Dipende da: T-38, T-37 · Scheda
- File: `daodan/core/engine_pass.py:300-303`, `daodan/core/indexers/python.py:601`, `daodan/core/indexers/rust.py`.
- Accettazione: campo generico `resolved_packages` per ogni indicizzatore che ripristina; Python invariato; Rust
  registra le selezioni con origine; Go, JVM e .NET lo riempiono nelle task T-47…T-50; G5 (parte selezioni) chiuso.

**T-41 · Adattatore SCIP → coordinata nel passo 6 (D6)** · Area: passo 6 · Chiude: PRB-16 (LAC-21) · P1, bloccante
per NuGet, Go e Maven · M (16–32 h, stima) · Dipende da: T-38
- File: `daodan/core/engine_pass.py:259-265`, la logica oggi in `daodan/security/inventory.py:10,74-82,199-207`.
- Accettazione: un riferimento la cui versione non è una release del registro dà `reference_version_unreliable` e non
  entra mai nel confronto; proprietà 6 del §12.5 verde; i campioni (assembly NuGet `2.0.0.0`, stdlib Go, `maven/g/a`,
  `@HEAD`, `@None`, `std@https…`) si ricatturano da scip-dotnet, scip-go e scip-java nel container (oggi non
  accertati); `used` resta solo prova di presentazione e priorità; G5 chiuso.

**T-42 · Lock di pnpm, Yarn e Bun come prova `locked`** · Area: passo 4 · Chiude: PRB-50 (LAC-07) · P2 · M (16–32 h,
stima) · Dipende da: T-38, T-37 · Scheda
- File: `daodan/core/premap/npm_lock.py:90-121`, lettori nuovi che chiamano lo strumento ufficiale nel container
  (`pnpm list --lockfile-only --json`, comando di elenco di Yarn Berry, `bun.lock`).
- Accettazione: le selezioni esatte entrano come `locked` con origine; righe `VERSION_RULES` per `bun.lock` testuale da
  Bun 1.2 e per le forme di Yarn (stabilità del JSON di Yarn e formato «JSONC» di Bun: non accertati, da leggere nelle
  fonti ufficiali quando la riga entra); test del segno e della memoria; Yarn Plug'n'Play dichiarato come lacuna
  dell'installato.
- Stato al 31 dicembre 2026: le selezioni esatte entrano come `locked` dal passo 3 con i lettori di Mercury e, per
  pnpm prima del formato 9, di OSV-SCALIBR, senza container ([ADR](../../adr/2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md)),
  con l'origine di ogni pacchetto. Restano il gruppo delle transitive di Yarn e Bun e la lacuna di Plug'n'Play.

**T-43 · Controllo preventivo per pnpm, Yarn, Bun, PyPI e crates.io** · Area: Kiri · Chiude: PRB-24 (LAC-28) · P1 ·
L (40–80 h, stima) · Dipende da: T-19, T-20, T-09, T-42, T-37 · Scheda per gestore
- File: `daodan/core/preparation/node.py`, `daodan/core/preparation/python.py`, `daodan/core/preparation/rust.py`,
  `daodan/core/preparation/__init__.py:292-299`.
- Accettazione: T-KIRI-4, 5 e 6 verdi su Modal; ogni preparazione passa coordinate esatte con origine pubblica; per
  crates.io una crate di prova con un `build.rs` che scrive un segno decide se `cargo metadata --locked` lo esegue
  (oggi non accertato): se il segno compare, le coordinate si prendono in un altro modo e il preventivo crates resta
  una lacuna dichiarata.

**T-44 · Copertura per ecosistema e per ambiente; `partial` circoscritto; `feed_degraded`** · Area: `coverage.py`,
`scan.py` · Chiude: PRB-40, PRB-65, PRB-90 (LAC-71) · P2 · M (16–32 h, stima) · Dipende da: T-27, T-38
- File: `daodan/security/coverage.py:28-36`, `daodan/security/scan.py:100-109,127,161-169`.
- Accettazione: `coverage.by_ecosystem` e `coverage.by_environment`; un feed di un ecosistema assente dal progetto non
  rende `partial` il verdetto; KEV, EPSS e cicli hanno uno stato proprio; T-PIPE-4 e T-CAT-12 verdi; ADR A3 `Accepted`
  con la riscrittura di `separate-component-identity…`.

**T-45 · Passo 9 anche dopo un guasto dei passi 4, 6 o 7** · Area: pipeline · Chiude: PRB-64 (LAC-84) · P2 · S
(4–8 h, stima) · Dipende da: nessuna
- File: `daodan/core/pipeline/__init__.py:609-624`.
- Accettazione: T-PIPE-3 verde per ogni ramo; con il passo 4 fallito il passo 9 risponde `unavailable` con la causa.

### 16.7 Fase 4 · Ecosistemi P1

Ogni task di questa fase compila la scheda del §16.1 con le prove, usa il banco di T-37 e abilita `osv` nel registro
solo dopo B1 al 100% e B3 sulla regola di decisione (G7).

**T-46 · Fatto d'immagine OCI per digest e ambiente** · Area: Kiri, `docker_build` · Chiude: PRB-59 · P2,
prerequisito di T-53 · M (16–32 h, stima) · Dipende da: T-38, T-23 · Scheda
- File: `daodan/core/docker_build.py:114,479,525`, la proiezione di T-38.
- Accettazione: l'immagine del progetto è un componente `pkg:oci` senza namespace, con digest (anche diverso da
  `sha256`, r3 P3-1) e ambiente `project-image:<digest>`; un riferimento solo per tag dà `floating_tag`.

**T-47 · Go: build list, schema `golang`, feed `Go`** · Area: passi 4 e 6, Kiri, registro, `version_schemes/golang.py`
· Chiude: PRB-12 (Go), PRB-20 (Go), PRB-29, PRB-44 (minimi Go) (LAC-02) · P1 · L (40–80 h, stima) · Dipende da: T-34,
T-35, T-40, T-41, T-30, T-33, T-37 · Scheda
- File: `daodan/core/premap/go.py:132-166`, `daodan/core/preparation/go.py`, `daodan/core/preparation/go_modules.py`,
  `daodan/core/indexers/go.py`, `daodan/core/dynamic/go.py:56`, `daodan/core/ecosystems.py`,
  `daodan/core/version_schemes/golang.py` (nuovo).
- Accettazione: `go list -m -json all` solo nel container, con `Replace` e `Indirect`; un `replace` locale dà
  `path_source`; `require` resta `minimum`, mai confrontato; prefissi `GO`, `GHSA`, `MAL`, `OSV`; `review_status`
  conservato e mostrato; `custom_ranges` conservati, contati (662 record) e valutati con lo schema `golang`, altrimenti
  `possible` con `range_type_ignored`; `stdlib` e toolchain come componenti distinti dal modulo; parità con
  `golang.org/x/mod/semver.Compare` (il comportamento di `semver` 3.0.4 sulle pseudo-versioni si prova con un test L0
  in Verify, dove la libreria è installata); feed Go con classe `redistribute` e attribuzione CC-BY 4.0 nel `NOTICE` (§4.1, §4.2.1); ADR A4
  `Accepted`.

**T-48 · Maven: versioni selezionate per scope, schema `maven`, feed `Maven`** · Area: passi 4 e 6, Kiri,
`version_schemes/maven.py` · Chiude: PRB-12 (Maven), PRB-20 (Maven), PRB-47 (nome Maven da `jvm.py`) (LAC-01) · P1 ·
L (40–80 h, stima) · Dipende da: come T-47 · Scheda
- File: `daodan/core/premap/maven.py:13,155`, `daodan/core/preparation/jvm.py`, `daodan/core/indexers/java.py`,
  `daodan/core/dynamic/jvm.py:143-144`, `daodan/core/version_schemes/maven.py` (nuovo).
- Accettazione: `mvn dependency:list` (o `dependency:tree` in JSON, riga `VERSION_RULES` dalla 3.7.0) solo nel
  container, su file; parità con `ComparableVersion` di `maven-artifact`; `SNAPSHOT` come `floating_tag` salvo release
  con timestamp registrata; jar shaded come lacuna dichiarata; `jvm.py` non usa più il package Java come nome Maven;
  test del segno (plugin Maven) e della memoria (JVM); copertura di Clojars e Google Maven nell'OSV `Maven` dichiarata
  non accertata nel piano.

**T-49 · Gradle (compreso Android)** · Area: passo 4 e Kiri (`premap/gradle.py`, `gradle_model.gradle`) · Chiude:
PRB-12 e PRB-20 (Gradle) · P1 · L (40–80 h, stima) · Dipende da: T-48 · Scheda
- File: `daodan/core/premap/gradle.py`, `daodan/core/premap/gradle_model.gradle`, `daodan/core/preparation/jvm.py`.
- Accettazione: script init con `ResolutionResult` per configurazione, solo in Kiri; righe `VERSION_RULES` per
  `getAllDependencies` (dalla 1.3) e `getAllComponents` (dalla 1.10); confronto con l'ordinamento Maven; test del segno
  (lo script init esegue la logica di build del progetto) e della memoria; SDK e NDK Android restano toolchain (A16).

**T-50 · NuGet: grafo dopo il ripristino, schema a quattro segmenti, feed `NuGet`** · Area: Kiri e passo 6
(`preparation/dotnet.py`, `premap/dotnet.py`), `version_schemes/nuget.py` · Chiude: PRB-12 (NuGet), PRB-20 (NuGet),
PRB-34 (nome casefold) (LAC-03) · P1 · L (40–80 h, stima) · Dipende da: come T-47, T-25 · Scheda
- File: `daodan/core/premap/dotnet.py:138-149`, `daodan/core/preparation/dotnet.py`, `daodan/core/indexers/csharp.py`,
  `daodan/core/dynamic/dotnet.py:97-100`, `daodan/core/version_schemes/nuget.py` (nuovo).
- Accettazione: `dotnet package list --include-transitive --format json --no-restore` con riga `VERSION_RULES` (da .NET
  10; prima `dotnet list package`), oppure `packages.lock.json`; `name_key` casefold; parità con `NuGet.Versioning` in
  uno script `dotnet` nel container; `refuse()` prima del ripristino; la presenza di `project.assets.json` nel
  container dell'indicizzatore si verifica (oggi non accertata).

**T-51 · RubyGems: Bundler, schema `gem`, feed `RubyGems`** · Area: passi 3-4, Kiri, `version_schemes/gem.py` ·
Chiude: PRB-12 (gem) (LAC-04) · P1 · L (40–80 h, stima) · Dipende da: T-22, T-34, T-35, T-30, T-33, T-37, T-19 · Scheda
- File: `daodan/core/premap/` (lettore nuovo), `daodan/core/preparation/` (ripristino Bundler),
  `daodan/core/ecosystems.py`, `daodan/core/version_schemes/gem.py` (nuovo).
- Accettazione: release da `lockedVersion` se T-22 l'ha adottato, altrimenti `Gemfile.lock` letto da Bundler nel
  container con `platform` (la stabilità di `Bundler::LockfileParser` non è dichiarata: soluzione valutata scritta
  accanto); parità con `Gem::Version`; `refuse()` prima di `bundle install`; caso `nokogiri` sulla stessa edizione
  fissata; test del segno e della memoria.
- Stato al 31 dicembre 2026: le release di `Gemfile.lock` arrivano dal passo 3 ([ADR](../../adr/2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md)). Restano la piattaforma,
  lo schema, il feed e il ripristino.

**T-52 · Packagist (Composer) e Drupal** · Area: passi 3-4, Kiri, `version_schemes/composer.py` · Chiude: PRB-12
(Composer) (LAC-04) · P1 (allineata al piano, LAC-94) · L (40–80 h, stima) · Dipende da: T-22, T-28, T-34, T-35,
T-30, T-33, T-37 · Scheda
- File: `daodan/core/premap/` (lettore nuovo), `daodan/core/ecosystems.py`, `daodan/core/version_schemes/composer.py`
  (nuovo).
- Accettazione: release da `lockedVersion` o da `composer show --locked --format=json` nel container; test del segno
  (script Composer); parità con `composer/semver`; i 925 record `DRUPAL` instradati solo ai componenti del repository
  `https://packages.drupal.org/8`; `dev-*` come `floating_tag`; caso `guzzle` sulla stessa edizione; il possibile FN
  degli avvisi presenti solo nell'API di Packagist resta dichiarato (non accertato).
- Stato al 31 dicembre 2026: le release di `composer.lock`, divise tra produzione e sviluppo, arrivano dal passo 3
  ([ADR](../../adr/2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md)). Restano il repository di ogni pacchetto, lo schema e il feed.

**T-53 · Debian e Ubuntu dall'immagine del progetto** · Area: Kiri e `docker_build`, registro, catalogo,
`version_schemes/deb.py` · Chiude: PRB-21, PRB-22, PRB-60, PRB-11.12, PRB-12 (deb) (LAC-10, LAC-51) · P1 · L (40–80 h,
stima) · Dipende da: T-46, T-28, T-31, T-32, T-33, T-34, T-23 · Scheda
- File: `daodan/core/preparation/system_packages.py:173-177`, `daodan/core/docker_build.py`,
  `daodan/core/indexers/clang.py:669-671,1083-1128`, `daodan/core/indexers/clang_run.py:198-224`,
  `daodan/core/version_schemes/deb.py` (nuovo), `daodan/core/ecosystems.py`.
- Accettazione: `dpkg-query` con i campi `source:Package` e `source:Version` per digest dell'immagine (da quale
  versione di dpkg esistano: riga `VERSION_RULES` dopo la lettura del changelog ufficiale); chiave `(feed, release,
  pacchetto sorgente)`; l'indice clang tiene la tripla originale (gestore, nome, versione) invece di `clean()`; parità
  con `dpkg --compare-versions`; il caso openssh Debian 12 verde; l'Ubuntu di Kiri resta `daodan-infrastructure`;
  Ubuntu Pro solo con la prova delle sorgenti ESM; DLA e DEBIAN-CVE in `local_only`; ADR A15 `Accepted`.

**T-54 · Alpine** · Area: Kiri, registro, `version_schemes/apk.py` · Chiude: PRB-12 (apk) (LAC-10) · P2 (§11.11:
parità dell'adattatore incerta, dati CC-BY-SA; resta nella fase 4 dopo T-53 perché riusa lo stesso produttore) · M (16–32 h, stima) · Dipende da: T-53 ·
Scheda
- File: `daodan/core/preparation/system_packages.py`, `daodan/core/version_schemes/apk.py` (nuovo),
  `daodan/core/ecosystems.py`.
- Accettazione: `/lib/apk/db/installed` letto con `apk` nel container (origine `o:`); suffisso `:v<release>`
  obbligatorio; parità con `apk version -t`; la chiave `"0"` della secdb non vale come «corretto nella 0» (significato
  ufficiale non accertato, aports #14479); classe `redistribute_share_alike`.

**T-55 · CMake `configureLog` e proprietà delle librerie native** · Area: passo 4 (`premap/cmake.py`) · Chiude:
PRB-55 (parte CMake) · P2 (PRB-55); in questa fase perché lega le librerie native ai pacchetti di sistema di T-53 ·
M (16–32 h, stima) · Dipende da: T-53 · Scheda
- File: `daodan/core/premap/cmake.py:437,525-548`.
- Accettazione: `find_package-v1` dal configure log, con riga `VERSION_RULES` da CMake 4.1; i riferimenti con gestore
  `.` esclusi (arrivo end-to-end oggi non accertato, da tracciare in L1); versione completa legata al pacchetto
  sorgente.

**T-56 · ADR di perimetro: kernel e AOSP fuori ambito, nessun verdetto da NVD o CPE** · Area: governance · Chiude:
PRB-31, LAC-16, LAC-58 · P2 · S (4–8 h, stima) · Dipende da: nessuna
- File: `docs/adr/` (A16, A17), `daodan/security/scan.py` (`reason_code` `out_of_scope`), `viewer/app/security.ts`
  (`labels`), `docs/plans/copertura-dipendenze.md` (riga «Fuori ambito»).
- Accettazione: un componente kernel o AOSP dà `out_of_scope`; test dell'enum GUI verde; A16 e A17 `Accepted`; il
  codice non usa NVD per decidere «affected» (A17 lo scrive, il codice è già conforme).

### 16.8 Fase 5 · Contratto v2 e superfici

**T-57 · Contratto `daodan/security/v2`, adattatore v1, `component_id` e `finding_id`, `scan.diff`** · Area: passo 9 ·
Chiude: PRB-66, PRB-67 (LAC-72) · P2 · L (40–80 h, stima) · Dipende da: T-39, T-44
- File: `daodan/security/scan.py:124,165-176,206-214`, `daodan/security/contract.py` (nuovo), schema JSON del rapporto
  v2 (nuovo), `daodan/core/snapshot.py:1406-1408`, `daodan/core/pipeline/__init__.py:472-474`.
- Accettazione: §12.7 verde su ogni stato; busta completa con `run_id`, `origin`, `generated_at`, `engine`,
  `catalog.issued`; ogni fixture v1 passa per l'adattatore e dà un v2 valido marcato `legacy`; `scan.diff` classifica
  `new`, `resolved`, `changed`, `unchanged`; lo script di B2 usa l'adattatore invece del proprio export; ADR A6
  registrato `Proposed`.

**T-58 · Pagina «Sicurezza dipendenze» riprogettata (Sigrid nella shell di Imago)** · Area: GUI · Chiude: PRB-71,
PRB-75, PRB-76, PRB-100, PRB-101 (LAC-75) · P2 · L (40–80 h, stima) · Dipende da: T-57, T-18, T-44
- File: `viewer/app/dependency-security.tsx`, `viewer/app/security.ts`, `viewer/app/plan.ts`, `viewer/test/`.
- Accettazione: solo componenti Sigrid, nessuna classe o stile propri; le parti mancanti chieste a Sigrid o a Imago,
  mai create nell'app; `sigrid-check app` e `imago-check` puliti; `browser.mjs` copre salvato, ricontrollo, Cambiamenti,
  `needs_refresh` ed esportazione, anche a 390 px (comportamento di `PageHead` a 390 px non accertato); ogni
  `reason_code` tradotto; tono neutro per «più recente»; sezione «Fonti e licenze».

**T-59 · CLI: `--fail-on`, codici 0/1/2/3, `--format`, `diff`, watch con delta** · Area: CLI · Chiude: PRB-68, PRB-69
(LAC-74) · P2 · M (16–32 h, stima) · Dipende da: T-57
- File: `daodan/security/cli.py:12-25,72,115-125`, `daodan/core/runtime.py:18-28`, `CHANGELOG.md`.
- Accettazione: test dei codici d'uscita chiamando `main()` nel processo; `--watch` con `--interval`, delta ed
  `--exit-on-change`; `CHANGELOG.md` dichiara i cambi di codice d'uscita e di `possible-malware`.

**T-60 · MCP: `origin`, `section`, paginazione, diff** · Area: MCP · Chiude: PRB-70 · P2 · M (16–32 h, stima) ·
Dipende da: T-57
- File: `daodan/core/mcp_server.py:311-315`, `daodan/core/mcp_service.py`.
- Accettazione: test in `tests/test_codebase_map_mcp.py` su Modal per `origin`, `section`, `limit`, `offset`, `total`,
  `next_offset`, gate con lo stesso schema e passaggio per `secret_mask.tool_result`; descrizione dello strumento
  aggiornata.

**T-61 · Un solo gate di freschezza per CLI, App e MCP** · Area: passo 9, App · Chiude: PRB-72 · P2 · S (4–8 h,
stima) · Dipende da: T-57
- File: `daodan/security/scan.py:229-231`, `daodan/core/mcp_service.py:790-791`, `daodan/core/app.py`.
- Accettazione: stesso criterio e stesso schema nelle tre superfici; test in `tests/test_codebase_map_app.py` su Modal.

**T-62 · Esportazioni CycloneDX 1.7 con VEX, SARIF 2.1.0 e CSV** · Area: passo 9, CLI, App · Chiude: PRB-73 (LAC-73) ·
P2 · M (16–32 h, stima) · Dipende da: T-57
- File: `daodan/security/export.py` (nuovo), `pyproject.toml` (`cyclonedx-python-lib` 11.14.0, dichiarato con la
  riga di Verify), `tests/fixtures/` (schemi ufficiali con data e URL).
- Accettazione: documenti validati con gli schemi copiati; `analysis.state = "in_triage"` per default su ogni finding;
  `not_affected` compare solo da una decisione esplicita registrata dalla persona (funzione futura), mai dedotta (D2);
  attribuzione e licenze presenti; ADR A6 `Accepted` se T-57…T-61 sono già entrate.

**T-63 · Severità normalizzata e `fix.nearest` dal motore** · Area: passo 9 · Chiude: PRB-28, PRB-93 · P2 · S (4–8 h,
stima) · Dipende da: T-34, T-57
- File: `daodan/security/sources.py:51`, `daodan/security/scan.py:24-42`, `daodan/security/matching.py:55-58`.
- Accettazione: severità con la fonte (CVSS di primo livello o `database_specific`); `fix.nearest` calcolato con
  l'adattatore e marcato «dal record»; nessun consiglio di aggiornamento presentato come verificato.

### 16.9 Fase 6 · Servizio autonomo e distribuzione

**T-64 · Bundle su disco, sync selettivo e `sync --from` offline** · Area: distribuzione, servizio · Chiude: PRB-84 ·
P3 (P2 per l'host centrale) · M (16–32 h, stima) · Dipende da: T-29, T-30
- File: `daodan/security/distribution.py:53-64,85-107,141`, `daodan/security/service.py:65`,
  `daodan/security/cli.py`.
- Accettazione: T-CAT-8 e T-CAT-13 verdi; memoria di `publish` entro la regola di B4; il sync selettivo è facoltativo e
  dichiara che rivela al server gli ecosistemi usati; se il publisher risponde 304 a un manifesto condizionale si prova
  con un test (oggi non accertato).

**T-65 · Rotazione della chiave nel canale** · Area: distribuzione · Chiude: decisione D-rot (§8.15) · P2 · M
(16–32 h, stima) · Dipende da: T-30
- File: `daodan/security/distribution.py:26-27,135-136`, `docs/architecture/services/security.md:69-71`.
- Accettazione: `key_id` nel manifesto; chiave nuova annunciata in un manifesto firmato dalla precedente, con finestra
  in cui valgono entrambe; il client la adotta solo dopo la verifica con la chiave fissata; test L0 end-to-end; ADR
  A14 `Accepted`.

**T-66 · Scope dei grant e validazione all'ingresso** · Area: servizio (`access.py`) · Chiude: PRB-86 · P2 · M
(16–32 h, stima) · Dipende da: nessuna
- File: `daodan/security/access.py:36-71`, `docs/architecture/services/security.md:96-97`.
- Accettazione: scope `read:edition` e `admin:grants`; un grant con tipi errati si rifiuta con la causa; quote condivise
  fra repliche demandate al gateway esterno, come la documentazione indica; ADR A12 `Accepted`.

**T-67 · Monitoraggio per feed** · Area: catalogo, servizio · Chiude: LAC-62 · P2 · S (4–8 h, stima) · Dipende da:
T-13, T-32
- File: `daodan/security/service.py:23-25,85-93`, `daodan/security/catalog.py`.
- Accettazione: `/metrics` espone per feed età, `rejected`, `modified` massimo, durata dell'ultimo aggiornamento, byte
  scaricati; un feed fermo senza errore a monte diventa `feed_stale`; test L0.

**T-68 · Integrità a monte** · Area: `sources.py`, `transport.py` · Chiude: PRB-30 (LAC-55) · P2 · M (16–32 h, stima)
· Dipende da: T-29
- File: `daodan/security/catalog.py:150-160`, `daodan/security/transport.py`.
- Accettazione: per il bucket OSV si controllano TLS, CRC dello zip e `x-goog-hash`; quando entra una fonte CSAF, la
  firma OpenPGP (Red Hat, SUSE, Siemens) si verifica e un fallimento porta solo quella fonte a `failed`; la firma per
  documento di MSRC resta dichiarata non accertata.

**T-69 · Decisioni da prendere con la persona: inventari dei clienti, EPSS, revisione legale** · Area: governance ·
Chiude: LAC-64, LAC-57, PRB-32 · P2 · S (4–8 h, stima) · Dipende da: nessuna
- File: `docs/adr/` (A13 `Accepted`), `daodan/core/ecosystems.py` (EPSS `local_only`).
- Accettazione: A13 registrato `Accepted` con la decisione della persona del 2026-12-14 (il servizio distribuisce solo
  il catalogo firmato e non riceve inventari, SBOM, manifesti, lockfile o nomi di progetto; nessuna API di scansione,
  D8); l'uso fuori da un'analisi Daodan passa per un lettore di SBOM come produttore (T-87); EPSS resta `local_only` fino a un permesso scritto di FIRST; la
  revisione legale prima dell'offerta commerciale è scritta come prerequisito.

### 16.10 Fase 7 · Ecosistemi e produttori P2

Ogni task lega l'abilitazione del feed al produttore che registra release (D4) e compila la scheda del §16.1. Un feed
OSV senza release registrate resterebbe solo `uncertain` o `unresolved_version`: in quel caso la task si ferma al
produttore e il componente resta `no_feed` con `source_available`.

| Id | Titolo | Area / passo | File probabili | Dipende da | Chiude | P | Dim. (stima) | Accettazione verificabile |
|---|---|---|---|---|---|---|---|---|
| T-70 | Hex: Mix, Rebar3, Gleam, feed `Hex` (prefissi EEF) | passi 3-4, Kiri, `version_schemes/hex.py` | `daodan/core/premap/`, `daodan/core/preparation/`, `daodan/core/ecosystems.py` | T-22, T-34, T-37, T-30, T-33 | PRB-51 (Hex), PRB-82 | P2 | L (40–80 h) | `mix.lock` e `rebar.lock` letti da Mix e Rebar3 nel container (comando Rebar3 e struttura di `manifest.toml` di Gleam: non accertati, da fissare); test del segno (`mix`); intervalli `GIT` contati per feed (425 in Hex); schema OTP e posizione dei record OTP verificati prima di includere il runtime |
| T-71 | Pub (Dart e Flutter), feed `Pub` | passi 3-4, Kiri, `version_schemes/pub.py` | come sopra | T-22, T-34, T-37 | PRB-51 (Pub) | P2 | M (16–32 h) | `dart pub deps` nel container con test del segno; parità con `pub_semver`, build ordinato; SDK Flutter e Dart come toolchain |
| T-72 | SwiftPM, feed `SwiftURL` | passi 3-4, Kiri | `daodan/core/premap/renovate.py:1120`, lettore nuovo | T-22, T-34, T-37 | PRB-56, PRB-51 (Swift) | P2 | M (16–32 h) | identità per URL del repository, non per nome; `swift package show-dependencies --format json` solo in Kiri (esegue `Package.swift`) con test del segno; formato di `Package.resolved` v2/v3 verificato sulla fonte ufficiale; pacchetti solo Apple come lacuna |
| T-73 | Julia, feed `Julia` | passi 3-4, Kiri, `version_schemes/julia.py` | `daodan/core/build_units.py:836-840`, `daodan/security/sources.py:52` | T-34, T-37 | PRB-52, PRB-51 (Julia) | P2 | M (16–32 h) | `name_key` = nome + UUID; `Manifest.toml` con righe `VERSION_RULES` per `manifest_format` 2.0 (da 1.7) e 2.1 (da 1.13); parità con `Base.VersionNumber`; `upstream` come arricchimento |
| T-74 | Hackage, Stack, GHC, feed `Hackage` (HSEC) | passi 3-4, Kiri, `version_schemes/pvp.py` | lettore nuovo | T-34, T-37 | PRB-51 (Haskell) | P2 | M (16–32 h) | `plan.json` di cabal o `stack.yaml.lock` letti dagli strumenti nel container; `1.0 < 1.0.0`; semantica di `^>=` e revisioni dei metadati verificate sulla fonte ufficiale prima dell'adattatore |
| T-75 | CRAN (`renv.lock`), feed `CRAN` (RSEC) | passi 3-4, Kiri, `version_schemes/cran.py` | lettore nuovo | T-34, T-37 | PRB-51 (R) | P2 | M (16–32 h) | `renv.lock` letto da renv nel container; `1.0 < 1.0.0`; Bioconductor resta «fonte senza dati» (nessun tipo PURL `bioconductor`) |
| T-76 | opam, feed `opam` (OSEC, CC0) | passi 3-4, Kiri, `version_schemes/opam.py` | lettore nuovo | T-34, T-37 | PRB-51 (OCaml), PRB-82 | P2 | M (16–32 h) | `opam` nel container; `~` prima della fine; tipo PURL `opam` presente; intervalli `GIT` contati (55) |
| T-77 | JSR: copertura degli avvisi | registro, fonti | `daodan/core/ecosystems.py` | T-11 | LAC-06 (copertura) | P2 | S (4–8 h) | nessun ecosistema OSV per JSR: si valuta se GHSA copre JSR (oggi non accertato); senza fonte, `no_feed` resta con la causa e la riga nel piano |
| T-78 | Pipenv, PDM e, nella stessa task, Hatch (P3) | passo 4, Kiri | `daodan/core/premap/` | T-20, T-37 | LAC-08 | P2 | M (16–32 h) | `Pipfile.lock` e `pdm.lock` letti dagli strumenti nel container (comando di Pipenv e forma JSON di PDM: non accertati, da fissare); Hatch senza lock proprio (non accertato): prova dall'ambiente installato dall'indicizzatore Python. Al 31 dicembre 2026 le release e i gruppi di `Pipfile.lock` e `pdm.lock` arrivano dal passo 3 ([ADR](../../adr/2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md)): resta il ripristino in Kiri |
| T-79 | Famiglia RPM: AlmaLinux e Rocky, SUSE e openSUSE, poi Red Hat (RHSA, RHBA, RHEA; la parte Red Hat resta P3 finché la mappatura degli stream non è dimostrata) | Kiri, registro, `version_schemes/rpm.py` | `daodan/core/preparation/system_packages.py`, `daodan/core/service_registry.py:199-203`, `daodan/core/ecosystems.py:47` | T-53 | PRB-12 (rpm), PRB-97 | P2 | L (40–80 h) | `rpm -qa` nel container (percorso del rpmdb sqlite e stream Red Hat ricavato offline: non accertati, da verificare prima di Red Hat); parità con `rpm.vercmp`; nomi sensibili alle maiuscole; Rocky `local_only`; RHBA e RHEA inclusi e contati (che portino correzioni di sicurezza è non accertato) |
| T-80 | Fine supporto delle distribuzioni | registro, catalogo | `daodan/security/sources.py:72-79` | T-53 | PRB-33 (LAC-53) | P2 | S (4–8 h) | cicli indicizzati per PURL o per CPE; la fine supporto di Debian (solo CPE in endoflife.date) arriva come `notice` |
| T-81 | Immagini rese da Helm, Kustomize, Skaffold e manifesti Kubernetes | passo 4 (profili), Kiri | `daodan/core/premap/profiles.py:119-121,169,566,597` | T-46 | PRB-58 | P2 | M (16–32 h) | immagini dei manifesti resi nell'inventario con `floating_tag` o digest; nessun tipo PURL `helm` inventato |
| T-82 | GitHub Actions dal lock ufficiale | passo 3-4 | `daodan/core/premap/renovate.py:1110`, `daodan/core/premap/__init__.py:247`, `daodan/core/ecosystems.py:40` | T-22, T-27 | PRB-61 (LAC-12) | P2 | M (16–32 h) | `.github/workflows/actions.lock` (`gh actions-lock`) letto come lock; chiave dal nome OSV `owner/repo` (le 74 voci senza PURL); esportazione con `pkg:github` o `pkg:generic`; SHA senza tag → `floating_tag`; forma degli intervalli OSV per questo ecosistema verificata sull'archivio |
| T-83 | Toolchain da mise e cicli per PURL del registro | Kiri, registro | `daodan/core/preparation/mise.py`, `daodan/security/scan.py:133-160` | T-27, T-38 | PRB-43, PRB-42 (rami toolchain) (LAC-13) | P2 | M (16–32 h) | la versione installata da Kiri entra nei fatti come `installed`; i rami per tecnologia di `scan.py:133-160` spariscono; Go stdlib e toolchain distinti; l'assenza di feed OSV per le CVE dei runtime verificata sull'elenco degli ecosistemi |
| T-84 | Versioni e provenienza dagli osservatori del passo 7 | passo 7 | `daodan/core/engine_pass.py:259-265,299`, `daodan/core/dynamic/go.py`, `jvm.py`, `dotnet.py`, `callgrind.py` | T-41 | PRB-47 (LAC-26) | P2 | M (16–32 h) | `observed` distinto da `referenced`, seconda provenienza conservata; versione dove lo strumento la dà; senza versione l'evidenza vale solo come `used` (D6) |
| T-85 | Identità di Conan e vcpkg, wrap di Meson (senza avvisi) | passo 4 | `daodan/core/premap/cmake.py:60,521-573`, `daodan/core/premap/vcpkg.py:18-33`, `daodan/core/premap/meson.py:39-40` | T-27, T-37 | PRB-53, PRB-54, PRB-55 (Meson) (LAC-09) | P2 | L (40–80 h) | `pkg:vcpkg` con `port_version` e `triplet` (triplet non più fisso); Conan con `user`, `channel`, `rrev` e remote; `version>=` come `minimum`; `meson introspect --dependencies` nel container con test del segno; avvisi `no_feed` (archivi OSV a 404) |
| T-86 | Programmi esterni: sei distinzioni e menzione nei fatti | Kiri, passi 6 e 7 | proiezione di T-38, `daodan/core/preparation/libraries.py` | T-53 | LAC-25 | P2 | M (16–32 h) | `required`, `installed`, `used`, `distributed`, `daodan-infrastructure`, `external-service` e menzione secondo l'Appendice B; una menzione non dà mai una versione; vince l'identità di distribuzione (A15) |
| T-87 | Importazione di SBOM come produttore | passi 3-4 | lettore nuovo (`spdx-tools` 0.8.5, `cyclonedx-python-lib`) | T-38 | LAC-14 | P3 | M (16–32 h) | mai `checked` senza versione; qualità `low` se l'SBOM non è legato alla revisione; il passo 9 non legge mai il file (D8-bis, opzione a); stato di SPDX 3.0 e 3.1-RC1 verificato sulla fonte ufficiale |

### 16.11 Fase 8 · P3 e rifiniture

| Id | Titolo | Area | Dipende da | Chiude | P | Dim. (stima) | Accettazione verificabile |
|---|---|---|---|---|---|---|---|
| T-88 | Righe del registro per gli ecosistemi senza feed: conda, CocoaPods (assente da OSV e GHSA), Carthage, LuaRocks, CPAN (CPANSA-DB da valutare, Artistic-2.0, non OSV), Conan, vcpkg, BCR, Terraform, Nix, Homebrew, WinGet, Chocolatey, Scoop | registro | T-27, T-21 | LAC-15, parte P3 di LAC-10 | P3 | M (16–32 h) | ogni componente visto ha `no_feed`, `no_version_scheme` o `no_purl_type` con la causa e una riga nel piano |
| T-89 | Famiglie restanti valutate su progetti rappresentativi: sbt, Clojure, Ant/Ivy (coordinate Maven), Paket, BCR di Bazel, moduli Terraform, Buf, pre-commit, GitLab CI, Arch, distribuzioni OSV minori, Fedora | produttori, benchmark | T-48, T-37 | LAC-11 (parte), LAC-10 (parte) | P3 | L (40–80 h) | per ogni famiglia casi misurati, costo e passi scoperti in `benchmarks/tool-coverage/`; forme JSON di sbt 1.x, `paket.lock` e `lein deps :tree` verificate prima di un produttore; altrimenti solo la riga del registro |
| T-90 | KEV con `knownRansomwareCampaignUse` e `dueDate`; EPSS con `model_version` | `sources.py` | T-29 | PRB-79, PRB-80 (LAC-56) | P3 | S (4–8 h) | campi conservati e mostrati nel dettaglio; test L0 |
| T-91 | Rifiniture del catalogo e del rapporto | catalogo, passo 9 | T-29 | PRB-85, PRB-87, PRB-91, PRB-94 | P3 | S (4–8 h) | file temporanei chiusi dopo ogni fonte; lock con attesa breve e messaggio; una lacuna per pacchetto con l'elenco dei siti; import dal modulo proprietario; test mirati |
| T-92 | Documenti allineati al codice; finestra npm di 900 s documentata dal lato del produttore (D9) | documentazione | ogni fase | PRB-103, PRB-99, PRB-81 (testi delle fonti nuove) | P3 | S (4–8 h) | `docs/security.md`, docstring di `ecosystems.py`, `docs/cli.md` e scheda `docs/reference/build-tools/npm.md` rivisti leggendo; la finestra resta del passo 4 e fuori dalla sicurezza |
| T-93 | Raggiungibilità dei simboli Go come priorità di presentazione | passo 6, GUI | T-47, T-41 | LAC-31 | P3 | M (16–32 h) | valutazione scritta su più progetti con la regola di decisione prima della misura; `ecosystem_specific.imports` contro i riferimenti SCIP già raccolti cambia solo l'ordine di presentazione, mai il verdetto (D6) |

### 16.12 Copertura del registro dei problemi

Ogni PRB del §6 è chiuso da almeno una task.

| PRB | Task | PRB | Task | PRB | Task | PRB | Task |
|---|---|---|---|---|---|---|---|
| 01 | T-15 | 27 | T-37 | 53 | T-85 | 79 | T-90 |
| 02 | T-13 | 28 | T-63 | 54 | T-85 | 80 | T-90 |
| 03 | T-08 | 29 | T-47 | 55 | T-55, T-85 | 81 | T-33, T-92 |
| 04 | T-28 | 30 | T-68 | 56 | T-72 | 82 | T-70, T-76 |
| 05 | T-14 | 31 | T-56 | 57 | T-27 | 83 | T-29 |
| 06 | T-33 | 32 | T-69 | 58 | T-81 | 84 | T-64 |
| 07 | T-30 | 33 | T-80 | 59 | T-46 | 85 | T-91 |
| 08 | T-31 | 34 | T-27, T-50 | 60 | T-53 | 86 | T-66 |
| 09 | T-16 | 35 | T-32 | 61 | T-82 | 87 | T-91 |
| 10 | T-08 | 36 | T-29 | 62 | T-38 | 88 | T-14 |
| 11 | T-03, T-24, T-36, T-53 | 37 | T-29 | 63 | T-19 | 89 | T-14 |
| 12 | T-47…T-54, T-70…T-76, T-79 | 38 | T-39 | 64 | T-45 | 90 | T-44 |
| 13 | T-09, T-20 | 39 | T-14 | 65 | T-44 | 91 | T-91 |
| 14 | T-10, T-23 | 40 | T-44 | 66 | T-57 | 92 | T-14 |
| 15 | T-11 | 41 | T-38 | 67 | T-57 | 93 | T-63 |
| 16 | T-41 | 42 | T-38, T-83 | 68 | T-59 | 94 | T-91 |
| 17 | T-21 | 43 | T-83 | 69 | T-59 | 95 | T-24 |
| 18 | T-22 | 44 | T-34, T-47 | 70 | T-60 | 96 | T-24 |
| 19 | T-20 | 45 | T-34 | 71 | T-58 | 97 | T-79 |
| 20 | T-40, T-47…T-50 | 46 | T-34 | 72 | T-61 | 98 | T-25 |
| 21 | T-53 | 47 | T-48, T-84 | 73 | T-62 | 99 | T-92 |
| 22 | T-53 | 48 | T-38 | 74 | T-39 | 100 | T-58 |
| 23 | T-03, T-19 | 49 | T-38 | 75 | T-58, T-63 | 101 | T-58 |
| 24 | T-19, T-43 | 50 | T-42 | 76 | T-58 | 102 | T-01 |
| 25 | T-17 | 51 | T-70…T-76 | 77 | T-04 | 103 | T-92 |
| 26 | T-18 | 52 | T-73 | 78 | T-07 | 104 | T-06 |

---

## Appendice E. Elementi non accertati

Elenco consolidato delle condizioni che nessun rapporto, verifica o sezione di questo documento ha potuto accertare il
2026-12-13. Comprende la critica §8, le condizioni del §4.6, dell'Appendice B.10 e D.6 e quelle sparse nei §1–§13.
Ogni voce dice dove pesa, come si verifica e quale task la chiude. Una verifica che chiede strumenti veri gira al
livello L1 (§12.1), mai su questa macchina. Una verifica che legge una pagina pubblica riporta URL e data
nel testo della modifica.

**Già chiuse, da non riaprire.** Le verifiche hanno accertato: licenza CC0 di opam; feed EEF
`https://cna.erlef.org/osv/all.json` raggiungibile; CocoaPods assente dallo schema OSV e da GHSA; tipi PURL `opam`,
`luarocks`, `vcpkg`, `bazel` e `otp` presenti, `helm`, `bioconductor` e `githubactions` assenti; firme `.asc` di Red
Hat raggiungibili; dimensioni degli `all.zip` di Go, Maven e NuGet. I file `daodan/core/preparation/python.py` e
`daodan/core/preparation/rust.py`, citati da T-43, esistono (albero del 2026-12-13).

### E.1 Codice e pipeline di Daodan

| # | Elemento non accertato | Dove pesa | Come verificarlo | Task |
|---|---|---|---|---|
| E-01 | Dimensione decompressa di `Ubuntu/all.zip` (9,35 GiB, misura di c1 non riverificata) | PRB-08, §8.13 | lettura a flusso dell'archivio su Modal con somma delle dimensioni dei membri | T-26 |
| E-02 | Campioni SCIP del fixture (assembly NuGet `2.0.0.0`, stdlib Go, `maven/g/a`, `@HEAD`, `@None`, `std@https…`) non riaperti dal verificatore | PRB-16 | ricattura da scip-dotnet, scip-go e scip-java nel container su progetti di prova | T-41 |
| E-03 | Causa «formato SCIP» della sanificazione delle versioni di clang | PRB-11.12, PRB-21 | lettura della grammatica dei simboli SCIP e del sorgente di scip-clang | T-53 |
| E-04 | Arrivo end-to-end dei riferimenti scip-clang con gestore `.` | §B.10, PRB-55 | traccia L1 di un progetto CMake fino all'inventario | T-55 |
| E-05 | Che Arborist legga il layout di pnpm | §1.6, LAC-07 | test L1 con un progetto pnpm installato in Kiri | T-42 |
| E-06 | Che ogni `restore_failed` dell'indicizzatore Python renda il linguaggio `partial` | §D.6 | test L1 con un ripristino fallito | T-38 |
| E-07 | Che la versione della toolchain installata da Kiri (`DAODAN-VERSION`) arrivi nei fatti | LAC-13, V-17 | lettura del percorso nel codice più un test L1 | T-83 |
| E-08 | Presenza di `project.assets.json` nel container dell'indicizzatore .NET | §D.6 | test L1 dopo `dotnet restore` | T-50 |
| E-09 | Esistenza di un osservatore del passo 7 per le librerie native | §B.10 | lettura di `daodan/core/dynamic/` e prova su un progetto C | T-84 |
| E-10 | Contenuto del digest fissato di `buildpack-deps:noble` (`daodan/core/preparation/__init__.py:146`) | T-PIPE-12, §B.1 | `dpkg-query` nell'immagine fissata su Modal | T-23 |
| E-11 | Se la pagina del passo nella GUI stia sotto un `ScreenBoundary` di `AppWindow` | PRB-25 | lettura di `viewer/app/main.tsx` e caso `needs_refresh` in `browser.mjs` | T-17 |
| E-12 | API di `AppWindow` di Imago oltre all'uso attuale; comportamento di `PageHead` a 390 px | §13.2 | lettura di `docs/design-file.md` di Imago dopo `npm ci` in CI; `browser.mjs` a 390 px | T-58 |
| E-13 | Tempo attuale del comando pytest di sicurezza in Verify | §12.1, regola di bilancio | lettura della prima corsa di CI dopo T-02 | T-02 |
| E-14 | Se il publisher risponda 304 a un manifesto condizionale | §8.9 punto 8 | test L0 su `serve` | T-64 |

### E.2 Strumenti dei produttori e loro versioni

| # | Elemento non accertato | Dove pesa | Come verificarlo | Task |
|---|---|---|---|---|
| E-15 | Comportamento di `semver` 3.0.4 sulle pseudo-versioni Go e sui build metadata nella precedenza | PRB-12, PRB-89, LAC-40 | test L0 in Verify, dove `semver==3.0.4` è installata (`.github/verify.json:7`), più differenziale contro `x/mod/semver` | T-47, T-14 |
| E-16 | `packaging` 26.4 contro 26.3 sulle prerelease | §A.3 | differenziale PEP 440 su Modal con le due versioni | T-34 |
| E-17 | Quali manager esistano in Renovate 44.239.1 | PRB-17 | elenco letto dal binario nel container, committato come fixture | T-21 |
| E-18 | Quali manager valorizzino `lockedVersion` e `currentDigest` nell'estrazione locale | PRB-18, LAC-12 | benchmark con regola di decisione scritta prima | T-22 |
| E-19 | Se Renovate emetta `jsr:` con il manager `deno` | PRB-15 | fixture registrata nel container | T-11 |
| E-20 | Formato «JSONC» di `bun.lock`; stabilità del JSON di elenco di Yarn Berry | PRB-50 | documentazione e sorgente ufficiali di Bun e Yarn, poi riga `VERSION_RULES` | T-42 |
| E-21 | Stabilità di `Bundler::LockfileParser` come API | T-51 | documentazione di Bundler sulle API pubbliche; soluzione valutata scritta accanto | T-51 |
| E-22 | Che `cargo metadata --locked` non esegua `build.rs` | T-KIRI-6, LAC-85 | crate di prova con `build.rs` che scrive un segno, in Kiri | T-43 |
| E-23 | Che uv 0.11.28 compili `[[packages.dependencies]]` in `pylock.toml` | PRB-19 | fixture prodotta da `uv export` nel container | T-20 |
| E-24 | Opzioni `--json`, `--db`, `--no-fetch` di `cargo audit`; modalità a livello di modulo di `govulncheck` | B3 | `--help` delle versioni fissate, nel README del benchmark | T-05, T-47 |
| E-25 | Sintassi `--lockfile osv-scanner:<file>` di osv-scanner v2.7.1 | B2 | `--help` della versione fissata | T-12 |
| E-26 | Forme JSON di sbt 1.x (`addDependencyTreePlugin`), `paket.lock`, `lein deps :tree`, `deps.edn`, Ivy | §11.5 | documentazione ufficiale e prova nel container prima di un produttore | T-89 |
| E-27 | Da quale versione di dpkg esistano i campi `source:Package` e `source:Version` | T-53 | changelog ufficiale di dpkg; riga `VERSION_RULES` | T-53 |
| E-28 | Percorso del rpmdb sqlite; derivazione offline dello stream Red Hat (`Red Hat:enterprise_linux:9::appstream`) dal rpmdb | T-79, §B.10 | prova in un'immagine RHEL UBI su Modal; documentazione Red Hat | T-79 |
| E-29 | Comando di elenco di Rebar3; struttura di `manifest.toml` di Gleam; schema di versione OTP e ecosistema dei record OTP | T-70 | documentazione ufficiale e prova nel container | T-70 |
| E-30 | Stabilità di `swift package show-dependencies --format json`; formato di `Package.resolved` v2/v3; uso di `SwiftURL` con l'URL del repository | T-72 | documentazione SwiftPM e schema OSV | T-72 |
| E-31 | Semantica di `^>=` in PVP; revisioni dei metadati Hackage | T-74 | documentazione Cabal e Hackage | T-74 |
| E-32 | Caret implicito in `[compat]` di Pkg; ordine fra due build diversi in Julia | T-73 | documentazione Pkg e `Base.VersionNumber`, poi differenziale | T-73 |
| E-33 | Forma del timestamp delle release `SNAPSHOT` di Maven | T-48 | `maven-metadata.xml` di un repository reale e documentazione Maven | T-48 |
| E-34 | Differenze di formato del lock fra Composer 1 e 2 | T-52 | documentazione Composer e fixture dei due formati | T-52 |
| E-35 | Che `actions.lock` porti anche il tag; forma degli intervalli OSV di GitHub Actions | T-82 | documentazione GitHub e lettura dell'archivio OSV | T-82 |
| E-36 | Presenza del modulo di versioning `docker` di Renovate nel container | PRB-11.4 | ispezione dell'immagine di Renovate fissata | T-36 |
| E-37 | Mappa fra provider Terraform e moduli Go negli avvisi GHSA | §11.12 | lettura di record GHSA di provider noti | T-89 |
| E-38 | Assenza di feed OSV per le CVE di Node, Python, OpenJDK e runtime .NET | LAC-13 | elenco degli ecosistemi dello schema OSV | T-83 |
| E-39 | Lock proprio di Hatch; comando di esportazione di Pipenv; forma JSON di elenco di PDM | LAC-08 | documentazione ufficiale e prova nel container | T-78 |
| E-40 | Stato di SPDX 3.0 in ISO (DIS 5962) e di SPDX 3.1-RC1 | LAC-14 | pagine ISO e spdx.dev (iso.org rispondeva 403) | T-87 |
| E-41 | Presenza identica delle classi di univers nel tag 32.0.1; conformità ai comparatori ufficiali | §8.6 | lettura del sorgente al tag; differenziale B1 prima di adottare uno schema | T-35 |
| E-42 | Come sono generati i vettori `semantic/testdata` di OSV-SCALIBR | B1 | storia del repository; restano casi, non oracolo | T-35 |
| E-43 | Lettore ufficiale RustSec per `cargo auditable` | §B.10 | documentazione RustSec | nessuna (fuori dal piano attuale) |
| E-44 | Licenza dell'insieme dei dati di Grype; fallimento della scansione con DB vecchio; versione di Dependency-Track | §8.6 | solo se queste opzioni scartate tornano in discussione | nessuna |

### E.3 Fonti, licenze e termini

| # | Elemento non accertato | Dove pesa | Come verificarlo | Task |
|---|---|---|---|---|
| E-45 | Termini di servizio di OSV.dev; limiti di frequenza di `api.osv.dev`, del bucket e di `vuln.go.dev` | §4.6, §8.8 | pagine ufficiali o richiesta ai gestori. Il progetto non fa query per pacchetto, quindi il rischio riguarda solo `update` | T-69 |
| E-46 | Termini di Sonatype Guide e OSS Index (noti solo quelli del sito, 2017) | LAC-52 | pagina dei termini di Guide; la fonte resta esclusa | nessuna |
| E-47 | Limiti della Security Data API di Red Hat; termini e limiti di `conan audit`; termini di nuget.org per la risorsa VulnerabilityInfo | §4.6 | pagine ufficiali o richiesta scritta | T-79, T-85, T-50 |
| E-48 | Stato di pubblico dominio dei dati NVD fuori dagli USA; causa del `.meta` del feed `modified` fermo al 2026-12-10 | PRB-31 | pagine NIST; NVD resta solo arricchimento (A17) | T-56 |
| E-49 | Licenze del tracker Debian, di DEBIAN-CVE, DLA e DTSA nella conversione OSV | LAC-51 | dichiarazione del Debian Security Team; finché manca, `local_only` | T-53 |
| E-50 | Licenze dei dati di Arch, MSRC, Cisco, OVAL Ubuntu, Mageia, TuxCare, Root; copertura di «BellSoft: MIT» per Alpaquita; fonti primarie di CleanStart, Echo, MinimOS, openEuler e DHI; licenza dei dati di Rocky Apollo | LAC-10, LAC-51 | pagine delle fonti primarie; nel frattempo classe prudente | T-79, T-89 |
| E-51 | Licenza dell'API di Packagist; licenza del contenuto `ghsa-malware` nei record MAL | §4.6 | termini di Packagist; repository `ossf/malicious-packages` | T-52, T-33 |
| E-52 | Applicazione dell'Artistic-2.0 §4 alle righe normalizzate di CPANSA-DB | LAC-15 | revisione legale prima di un adattatore CPANSA | T-88 |
| E-53 | Licenza dello storico EPSS su `empiricalsec/epss_scores`; ridistribuzione di EPSS in un'offerta a pagamento | PRB-32 | permesso scritto di FIRST | T-69 |
| E-54 | Quale testo prevalga tra la pagina dati e i documenti CSAF di Red Hat e SUSE; presenza di testo OSVDB nei GHSA derivati da RubySec | §4.6 | revisione legale | T-69 |
| E-55 | Se un token d'accesso conti come «Effective Technological Measure» (CC BY §2(a)(5)(B)); se il catalogo fuso sia «Adapted Material» BY-SA; se il `NOTICE` basti per ciò che l'App mostra | §8.12 | revisione legale prima dell'offerta commerciale | T-69 |
| E-56 | Assenza formale di firme sui dati OSV, GHSA, Go, RustSec e PyPA; firme dei commit dei repository; firma per documento dei CSAF MSRC; directory annuali e firme dei CSAF Cisco | PRB-30 | documentazione delle fonti; prova di download di `.asc` | T-68 |
| E-57 | Significato ufficiale della chiave `"0"` nella secdb di Alpine (aports #14479) | T-54 | issue a monte e documentazione di Alpine; fino ad allora non letta come «corretto nella 0» | T-54 |
| E-58 | Presenza dei soli GHSA *reviewed* negli archivi non misurati; ecosistema degli avvisi PSF; copertura di JSR in GHSA; copertura di Clojars e Google Maven nell'OSV `Maven` | §4.6 | lettura degli archivi del bucket e dei campi `database_specific` | T-48, T-77, T-79 |
| E-59 | Che RHBA e RHEA portino correzioni di sicurezza | §7.8 | lettura di un campione di record Red Hat | T-79 |
| E-60 | Possibili FN di Packagist per avvisi presenti solo nell'API di Packagist o importati da FriendsOfPHP | §7.8 | confronto di `composer audit` con OSV in B3 | T-52 |
| E-61 | Cadenza di Vulnrichment; cadenza notturna e fine di CVRF per SUSE; quanti CNA compilano il PURL in CVE 5.2 | §4.6 | pagine ufficiali; misura su una settimana | T-89 |
| E-62 | Termini di Conan audit (servizio gratuito con limite non pubblicato) | §4.6 | richiesta ai gestori | T-85 |
| E-63 | ENISA EUVD e Amazon Linux ALAS (licenza, feed, API): non valutati | §4.6 | valutazione dedicata se un progetto li richiede | nessuna |

### E.4 Standard

| # | Elemento non accertato | Dove pesa | Come verificarlo | Task |
|---|---|---|---|---|
| E-64 | Stato normativo di VERS; se la 1ª edizione pubblicata di ECMA-428 contenga l'allegato VERS che compare nel testo di lavoro CLE di TC54; elenco ufficiale degli schemi VERS (pagina a 404) | §C.3 | pagine pubblicate di Ecma (ecma-international.org) e repository TC54. VERS resta solo forma di stampa e d'esportazione | T-62 |
| E-65 | Esistenza di feed CLE pubblici (ECMA-428 è pubblicato come CLE, 1ª edizione dicembre 2025, verificato il 2026-12-13) | LAC-54 | pagine Ecma; valutazione di CLE come complemento di endoflife.date | T-80 |
| E-66 | Titoli dei singoli PDF della pila CPE (NISTIR 7695–7698) | §C.4 | pagine NIST; CPE resta un'identità dichiarata dalle fonti, mai derivata | nessuna |

### E.5 Misure, soglie e decisioni operative

| # | Elemento non accertato | Dove pesa | Come verificarlo o deciderlo | Task |
|---|---|---|---|---|
| E-67 | Dimensione del catalogo SQLite v2 e traffico incrementale giornaliero | §8.13, §9.9 | B4 su Modal | T-26 |
| E-68 | Soglia di scarto dei record | PRB-02 | fissata e committata prima della misura di B4 | T-13, T-26 |
| E-69 | Soglie proposte per le regole di decisione di B1, B3 e B4 | §12.13 | fissate e committate nei README prima della prima misura | T-05, T-26, T-35 |
| E-70 | Se OSV segnali le cancellazioni fisiche dal bucket in `modified_id.csv` | §8.9 | confronto di una settimana di `modified_id.csv` con `all.zip` | T-32 |
| E-71 | Protocollo di rotazione della chiave | §8.10 | ADR A14 | T-65 |
| E-72 | Contenuto di `/metrics` per feed | §8.10 | progetto in T-67 | T-67 |
| E-73 | Riduzione effettiva dell'edizione pubblicata dovuta al filtro per classe di licenza | §8.13 | B4 dopo T-33 | T-26, T-33 |
