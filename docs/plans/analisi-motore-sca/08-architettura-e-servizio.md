## 8. Proposta architetturale

Questa sezione parte da d1 §8 e §8b. Applica le correzioni della critica (§4 e §6) e le decisioni editoriali D1, D2,
D6, D8, D9, D10 e D11. Prima di scrivere ho riletto direttamente `daodan/security/preflight.py`, `service.py`,
`access.py`, `distribution.py:26-150`, `catalog.py:130-190`, `cli.py:40-56`, `scan.py:87-234`,
`daodan/core/preparation/node.py:755-776`, `docs/architecture/services/security.md:40-110` e l'ADR
`docs/adr/2026-12-13-check-dependencies-against-one-verified-local-edition.md:25-35`. Lo stato era quello del
2026-12-13. Il modello dati è al §9, i diagrammi al §10, le task al §16. Qui li cito solo come rimandi.

### 8.1 Principio guida: la regola del proprietario

La regola è già scritta in `AGENTS.md:27-49` («Evoluzione coordinata del controllo delle dipendenze») e nell'ADR
accettato `docs/adr/2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md`. Questa
proposta la applica e non ne riscrive il testo (D12). Ogni confine dell'architettura discende da una sola formula:

```text
verdetto = match(inventario registrato, edizione del catalogo, registro degli ecosistemi, motore delle versioni)
```

Il passo 9 è una funzione dei fatti già registrati e del catalogo locale. Ecco i suoi ingressi, tutti scritti da
altri passi:

| Ingresso | Proprietario | Record di oggi |
|---|---|---|
| dichiarazioni, lock, grafi risolti | lettori e modelli dei passi 3–4 (integrazioni con gli strumenti di build, Renovate) | `premap.json`, `technologies.json` |
| release ripristinate e installate | preparazione e installazione in Kiri | facet dell'installato in `premap.json` (npm), `installed_packages` dell'indicizzatore Python |
| coordinate riferite | indicizzatori SCIP del passo 6 | `engine_pass.indexed_dependencies` |
| uso osservato | osservatori dinamici del passo 7 | archi `observed` nello store degli archi |
| avvisi, KEV, EPSS, cicli | aggiornatore del catalogo, o `sync` da un'edizione firmata | catalogo SQLite locale |

Ne seguono sei conseguenze vincolanti:

1. Il passo 9 non scansiona il repository e non legge manifesti o lockfile. Non installa, non risolve di nuovo, non
   compila, non avvia il progetto. Un fatto che manca diventa una task per il passo che ne è proprietario. Nel
   frattempo resta una lacuna visibile con il suo `reason_code` (§5.0).
2. Le versioni si confrontano solo con `daodan/core/versions.py`. Oggi ci sono tre famiglie: PEP 440, SemVer/node-semver
   e il dialetto di richiesta Cargo tradotto in node-semver. Il ripiego Poetry è un dialetto di richiesta e non uno
   schema di ordinamento (c2-verify punto 5). Fuori dal motore esistono 12 comparatori indipendenti (c2 §3.2,
   PRB-11). Ognuno è un difetto per la regola e va portato nel motore.
3. La nozione di «usato» (riferimenti SCIP e osservazioni dinamiche) non diventa mai la versione da confrontare. È
   una prova di presentazione e di priorità (D6, PRB-16).
4. Un ecosistema già coperto si riusa senza toccare il passo 9: un framework JS nuovo su npm non cambia nulla. Un
   gestore nuovo su un ecosistema coperto aggiunge solo il suo produttore e il suo alias nel registro. Un ecosistema
   nuovo aggiunge una riga del registro, un adattatore di versione se lo schema manca e, se c'è, un feed. Dove manca
   il supporto, la lacuna è esplicita e ha la sua riga in `docs/plans/copertura-dipendenze.md`.
5. Chi introduce una tecnologia scrive nella stessa modifica la scheda di copertura a otto punti di `AGENTS.md:39-45`.
   È un criterio di completamento. Esempio Ruby: analizzatore Ruby, integrazione con Bundler, preparazione Kiri,
   SCIP Ruby e osservatore dinamico Ruby producono i fatti. Il passo 9 confronta soltanto le gem identificate con gli
   avvisi RubyGems.
6. Ogni produttore nuovo obbedisce a tre regole di `AGENTS.md` (D11, PRB-27):
   - «Regole per versione degli esperti»: una riga `VERSION_RULES` con le quattro condizioni per ogni intervallo di
     versione dello strumento che si comporta in modo diverso, e una riga in `docs/upstream-gaps.md`. Esempi:
     `dotnet package list` da .NET 10, `dependency:tree` in JSON da 3.7.0, sbt 1.x e 2.x, `bun.lock` da 1.2.
   - Dimensionamento e visibilità della memoria: CPU e memoria contate, parametro di `container.shape`, chiusura per
     memoria che arriva alla persona come causa.
   - Regola invalicabile: ogni comando che potrebbe eseguire codice del progetto gira solo in Kiri e ha un test che
     lascia un segno. Esempi: script init di Gradle, `mvn`, `composer`, `dart pub`, `swift package`, `mix`.

### 8.2 Componenti target e responsabilità

| Componente | Dove vive | Responsabilità | Non fa | Stato oggi (2026-12-13) |
|---|---|---|---|---|
| **Produttori dei fatti** | passi 3–4 (`daodan/core/premap/*`, `technologies.py`), Kiri (`daodan/core/preparation/*`), passo 6 (`daodan/core/indexers/*`), passo 7 (`daodan/core/dynamic/*`) | Ricavare con lo strumento ufficiale, nel container, l'identità, la versione con il suo ruolo, l'origine (registro, URL del repository o `vcs_url`), l'ambiente e la posizione dell'installato, e la prova (`basis`, `producer`) | confrontare con avvisi | parziale: `source` perso per Cargo e PyPI (PRB-13), versioni perse per uv (PRB-19), selezioni non registrate per Go, JVM e NuGet (PRB-20), SCIP trattato come versione (PRB-16) |
| **Proiezione dell'inventario** | `technologies.derive` (passo 4) per la parte «dipendenza → modulo o nessun modulo»; funzione pura `daodan/core/dependency_inventory.py` per l'unione con le prove dei passi 6 e 7 (§8.5) | Unire le prove in componenti, applicare precedenza e deduplica, escludere la stdlib marcata dal produttore, distinguere gli ambienti | leggere file del progetto | in `daodan/security/inventory.py:29-155`, con funzioni private di `technologies` importate (`_left_out`, `_is_excluded`, `_resolved_libraries`: c3-verify P2-02, PRB-62) |
| **Identità del componente** | registro e proiezione | `component_id` = hash del PURL con i qualificatori d'origine, più l'ambiente, più la posizione quando conta (D5, PRB-14). Due crate omonime da crates.io e da git non collassano | — | `sha256(purl + environment)` in d1 §9.1, senza origine (critica §4.3) |
| **Registro degli ecosistemi** | `daodan/core/ecosystems.py` | Unico punto che dichiara alias, `purl_type`, chiave del nome, schema di versione, feed OSV e suffisso di release, prefissi degli avvisi, origini consentite, limiti di trasferimento per feed, classe di licenza | logica di confronto | `osv` solo per npm, PyPI e crates.io (`ecosystems.py:21-49`). Prefissi in `daodan/security/sources.py:27`, PURL dei cicli a `:72-79`, PURL concatenato a `scan.py:117` |
| **Motore delle versioni** | `daodan/core/versions.py` e un adattatore per schema (Appendice A.5) | `parse`, `compare`, `equal`, `in_interval`, `admits`, per schema e per ruolo. Sopra il comparatore ufficiale o un suo port fedele, provato con un differenziale | conoscere gli avvisi | tre famiglie (`versions.py:28-43,158-230`). Una prova differenziale solo per npm, fuori da Verify (`.github/verify.json:18`) |
| **Aggiornatore del catalogo** | `daodan/security/sources.py`, `catalog.py` | Scaricare i feed che il registro dichiara, validare per record, normalizzare, applicare in modo atomico, aggiornare in incrementale | sapere quali ecosistemi esistono | `all.zip` completo per 3 ecosistemi più KEV, EPSS e cicli. DELETE+INSERT per feed (`catalog.py:134-140`) |
| **Distribuzione** | `daodan/security/distribution.py`, `transport.py` | Edizione firmata Ed25519 (`daodan/security-feed/v1`), anti-rollback, due generazioni indirizzate per digest, manifesto con `SOURCES` e `NOTICE` | — | presente. Bundle in `BytesIO` (`distribution.py:53-54`). Fonte sconosciuta rifiutata (`:107`) |
| **Matcher** | `daodan/security/matching.py` (108 righe) | Applicare un record OSV a `(ecosistema, release della distribuzione, nome, versione, origine)` secondo lo pseudocodice dello schema 1.9.3. Raggruppare gli alias. Lo usano sia il passo 9 sia il controllo preventivo | leggere fatti o file | presente. `limit` trattato come `fixed`, `"*"` illeggibile (V-11, P3) |
| **Modello di copertura** | `daodan/security/coverage.py` | Stato di copertura per componente, riepilogo per ecosistema e per ambiente | conoscere i lettori | `PACKAGE_READERS` scritto a mano (`coverage.py:5-7`, PRB-41) |
| **Contratto del rapporto** `daodan/security/v2` | `daodan/security/scan.py` | Busta completa, `component_id` e `finding_id` stabili, run ed edizione, sezione d'inventario salvata (§8.5). Export CycloneDX 1.7 (ECMA-424 2ª edizione) con VEX, SARIF 2.1.0 e CSV. Nel VEX esportato `analysis.state` vale `in_triage` per default. `not_affected` compare solo da una decisione esplicita registrata dalla persona (funzione futura), mai dedotta (D2) | calcolare identità | v1 (`scan.py:165`). Busta ridotta in `_unavailable` (`scan.py:172-174`) |
| **Controllo preventivo** `security.refuse(...)` | funzione in `daodan/security/`, chiamata dalle preparazioni in Kiri | Dire se una release già estratta dalla preparazione è un malware noto (§8.4) | leggere il lock | solo npm (`preflight.py:9-41`). Legge da sé il lock (`:16-19`, PRB-23) |
| **Servizio autonomo** | `daodan/security/service.py`, `access.py`, `cli.py` | Distribuire l'edizione firmata. Modalità autonoma, offline e centrale (§8.8) | ricevere inventari (D8) | loopback, 16 slot, grant con quote (`service.py:64-67`, `access.py:36-62`) |
| **Superfici** | `viewer/app/dependency-security.tsx`, `daodan/core/mcp_service.py`, `daodan/security/cli.py` | Mostrare il rapporto v2, filtri per ambiente, ecosistema e ambito, diff fra edizioni | calcolare verdetti | presenti. Il gate `needs_refresh` fa cadere il render (PRB-25) |

### 8.3 Che cosa esce da `daodan/security/` e verso quale passo

| Oggi | File:riga | Va a | Motivo |
|---|---|---|---|
| Lettura del lockfile npm prima del ripristino (`json.loads(read(path))`, `npm_lock.locked`) | `daodan/security/preflight.py:16-19` | `daodan/core/preparation/node.py`, che chiama già il controllo a `:766-776` e calcola le radici. Passa le coordinate a `security.refuse` | il passo 9 non legge lockfile. Il modello si generalizza ad altri gestori senza un parser per formato in `security/` (PRB-23) |
| Proiezione delle dipendenze senza modulo (`_remaining` e funzioni private importate) | `daodan/security/inventory.py:29-70` | `technologies.derive` emette `unowned_dependencies` con le stesse forme di `libraries` e `resolved_libraries` | una sola proiezione dello stesso fatto (c3 P2-02, confermato P2) |
| Unione con le prove dei passi 6 e 7, precedenza, compatibilità dichiarata e bloccata, radice Python, immagini | `daodan/security/inventory.py:71-155,193-217` | `daodan/core/dependency_inventory.py`, funzione pura sui record esistenti | serve anche ad App e MCP senza sicurezza. Debito di progetto, non violazione di lettura (c1-verify C1-05) |
| `STDLIB = {"pypi": {"python-stdlib"}, "go": {"std"}}` | `daodan/security/inventory.py:10` | indicizzatori Python e Go, che marcano il riferimento con `scope=stdlib` | il passo 9 non deve sapere quali nomi appartengono alla stdlib di un linguaggio |
| `PACKAGE_READERS` scritto a mano | `daodan/security/coverage.py:5-7` | dichiarazione del lettore (`inventory=True` o `hides_dependencies=True`) nel suo registro | un lettore nuovo non deve toccare `security/` (PRB-41) |
| Rami per i dist-tag npm e per i cicli di `node` e `python` | `daodan/security/scan.py:133-160` | il produttore npm emette un'evidenza `tag` generica. Il produttore della toolchain (mise in Kiri) emette `pkg:generic/<tool>@<versione>` con ruolo `installed` | niente casi per tecnologia nel passo 9 (PRB-42) |
| Prefissi PURL dei cicli, `ADVISORIES`, `ECOSYSTEMS` | `daodan/security/sources.py:11,27,72-79` | registro (`purl_type`, `sources`, `osv`) | un solo punto di dichiarazione (PRB-03, PRB-34) |
| PURL costruito per concatenazione | `daodan/security/scan.py:117` | `ecosystems.purl(...)`, con codifica `packageurl-python` 0.17.6 (MIT) e senza la sua normalizzazione dei nomi (r3 §4.5) | codifica corretta secondo ECMA-427 2ª edizione |
| Gate di freschezza sul riconoscimento delle tecnologie | `daodan/security/scan.py:230` | il ricontrollo si lega ai digest dei record (§8.5) | una nuova edizione del catalogo non deve richiedere fatti freschi (c3-verify P1-02, P2; PRB-38) |

Due spostamenti non partono da `daodan/security/`, ma la stessa regola li chiede:

- **I 12 comparatori indipendenti** (c2 §3.2) vanno nel motore: `daodan/core/premap/tox.py:99-115`,
  `daodan/core/dynamic/python.py:120-125` e `:463`, `daodan/core/premap/renovate.py:195-216`,
  `daodan/core/versions.py:103-127` (`python_series`, che interpreta i tag in un secondo modo),
  `daodan/core/preparation/node.py:419-468`, `daodan/core/stack_recognition.py:170-173`,
  `daodan/core/premap/uv_pip.py:61` e `daodan/core/indexers/clang_run.py:198-199`. Le eccezioni da dichiarare con il
  motivo sono `container.py:1564-1568` (solo stdlib), `daodan/core/indexers/go.py:322` e
  `daodan/core/indexers/java.py:106-107`. Priorità P1 per la regola, P2 per l'impatto (PRB-11).
- **L'adattatore SCIP → coordinata** va nel passo 6 (`daodan/core/engine_pass.py`). Un riferimento SCIP la cui
  versione non è una release del registro (assembly NuGet `2.0.0.0`, `@HEAD`, `@None`, `std@https…`) diventa
  `reference_version_unreliable` e non entra mai nel confronto (D6). È un prerequisito bloccante per abilitare NuGet,
  Go e Maven (PRB-16, P1).

Resta fuori dalla sicurezza la finestra di freschezza npm di 900 s (`REFRESH_SECONDS`,
`daodan/core/premap/npm_installed.py:14`). Appartiene al produttore del passo 4 ed è una rifinitura P3 dal suo lato
(D9).

In `daodan/security/` restano: `sources.py` (formati dei feed), `catalog.py`, `distribution.py`, `transport.py`,
`matching.py`, `scan.py` (orchestrazione del verdetto), `coverage.py` senza elenchi di lettori, `refuse()`,
servizio e CLI. Una guardia statica lo fa rispettare. Un test legge con `ast` ogni modulo di `daodan/security/` e
fallisce se importa `daodan.core.premap.*`, `daodan.core.preparation.*` o `subprocess`, o se apre file fuori da
catalogo, distribuzione e servizio. Le eccezioni sono elencate con il motivo (§12).

### 8.4 Controllo preventivo di Kiri, generalizzato

**Scopo.** Impedire che un malware noto esegua codice nel container prima che il passo 9 lo veda: script
`preinstall` e `postinstall` di npm, build di sdist Python (`setup.py`, backend PEP 517), `build.rs` e proc-macro di
Cargo, plugin Gradle e Maven, `extconf.rb` delle gem, script di Composer. Il [controllo preventivo](../../adr/2026-12-19-refuse-known-malicious-releases-through-the-producer-before-dependency-code-runs.md)
spetta al produttore prima dell'installazione. Il [passo 9](../../adr/2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md) esamina i dati già registrati.
Una possibile corrispondenza, un tag mobile o una vulnerabilità ordinaria non giustificano da soli un blocco.

**Contratto (D1).**

```text
security.refuse(ecosystem, coordinates, *, edition) -> Gap | None
coordinate = (nome, release esatta, origine)
  # release esatta: bloccata o selezionata, già estratta dalla preparazione
  # origine: pubblica e verificata dal produttore contro le origini consentite dal registro
Gap = {kind: "malicious_dependency_refused" | "dependency_check_unavailable", reason_code, detail, remedy, advisory?}
```

- È una funzione pura sul catalogo locale. Non usa la rete, non scrive rapporti, non legge file del progetto. Il
  confronto passa dal matcher centrale, quindi da `versions.py`, ed è lo stesso del passo 9.
- La preparazione decide quando chiamarla: dopo aver estratto le coordinate e prima del primo comando che esegue
  codice delle dipendenze.

**Tabella di decisione.**

| Catalogo e feed dell'ecosistema | Esiste un record MAL che combacia | Esito | Lacuna |
|---|---|---|---|
| `ready` | sì | **blocco della radice** | `malicious_dependency_refused` con il link al record |
| `stale` (oltre 86.400 s, `catalog.py:19`) | sì | **blocco della radice**: un record MAL è prova positiva qualunque sia l'età del feed | `malicious_dependency_refused` più `feed_stale` |
| `ready` | no | si procede | nessuna |
| `stale` | no | si procede (fail-open) | `dependency_check_unavailable` / `feed_stale`. Mai presentato come «verificato» |
| feed `missing` o catalogo assente | — | si procede (fail-open) | `dependency_check_unavailable` / `feed_missing` o `catalog_missing` |
| record MAL non confrontabile | — | si procede | `dependency_check_unavailable` / `uncomparable_record` |
| solo vulnerabilità ordinarie | — | si procede, sempre | nessuna. Le vulnerabilità vanno nel rapporto finale |

Una corrispondenza vale per qualunque forma di intervallo OSV del record: versioni esplicite, `introduced`/`fixed`,
`last_affected`, `limit`. Così si risolve il disaccordo fra d1 §8.4 e d2 A7 (critica §4.2.1–2). Il perimetro resta
stretto perché la coordinata deve essere una release esatta con origine pubblica verificata. Un nome soltanto
simile, un tag mobile o una richiesta a intervallo non bloccano mai.

Oggi il comportamento differisce in tre punti (PRB-23, PRB-24, PRB-63):

- il catalogo assente restituisce `None` senza lacuna (`preflight.py:13-15`);
- con un feed `stale` si procede senza segnalarlo, perché solleva solo lo stato `missing` (`:21-22`). Se il record
  c'è, il blocco avviene comunque ma non lascia `feed_stale`;
- è coperto solo il gestore npm (`daodan/core/preparation/node.py:770`).

**Chiamanti e condizione d'abilitazione.**

| Preparazione | Coordinate già estratte prima dell'esecuzione | Comando protetto | Abilitabile quando |
|---|---|---|---|
| npm (`daodan/core/preparation/node.py`) | `npm_lock.locked(..., public_only=True)`, oggi chiamato da `preflight.py:19` | `npm ci` e rebuild con script | subito, spostando il parsing (PRB-23) |
| pnpm, Yarn, Bun | selezioni esatte dal lock, lette con lo strumento ufficiale dal produttore del passo 4 | install con script | feed npm già presente. Manca il produttore delle coordinate (PRB-50 o PRB-18) |
| PyPI (indicizzatore Python, `uv pip compile` del passo 4) | `pylock.toml` di `uv export` | `uv sync`, build di sdist | feed PyPI presente. Manca il produttore che conserva le versioni (PRB-19) |
| crates.io (indicizzatore Rust) | `cargo metadata --locked --format-version 1`, con `source` | compilazione di `build.rs` e proc-macro | feed presente. Serve l'origine nel fatto (PRB-13). Che `cargo metadata` non esegua `build.rs` è **non accertato**: va provato con un test che lascia un segno (D11) |
| Maven/Gradle, NuGet, RubyGems, Composer, Hex, Pub, Go | coordinate dai rispettivi strumenti, nel container | build e restore | quando il registro abilita feed e schema e il produttore registra le release |
| pacchetti di sistema | — | `apt-get install` | non applicabile: i feed delle distribuzioni non contengono record MAL |

**Perché non nel passo 9.** Il passo 9 arriva dopo il ripristino. Il controllo preventivo non è un secondo verdetto:
usa lo stesso matcher e lo stesso catalogo, riceve le coordinate dal proprietario e restituisce una lacuna che il
rapporto finale riporta. La sequenza è nel diagramma §10. La decisione va in un ADR proposto (A7, §14). Quell'ADR
riprende la parte ancora valida dell'ADR nine-steps e ne riscrive il paragrafo `:72-75`, secondo la regola di
`docs/adr/README.md` che vieta le sostituzioni parziali.

### 8.5 Contratto d'inventario: l'alternativa minima

`AGENTS.md` chiede di usare «il modello più piccolo che rappresenta il requisito» e di evitare duplicazioni. d1
proponeva un file nuovo, `dependencies.json` (`daodan/dependencies/v1`), senza confrontarlo con un'alternativa
minima (critica §6). I requisiti concreti sono quattro:

- R1: ricontrollare un inventario salvato con un'edizione nuova senza riaprire il progetto (PRB-38, test T-PIPE-5
  con la cartella del progetto rinominata);
- R2: passare a `refuse()` le coordinate già estratte (§8.4);
- R3: esportare l'inventario per il benchmark B2 e per CycloneDX;
- R4: dare ad App e MCP l'inventario senza la sicurezza.

| Opzione | Che cosa aggiunge | R1 | R2 | R3 | R4 | Contro |
|---|---|---|---|---|---|---|
| **A. File nuovo `dependencies.json`** (d1 §8.2) | un file, uno schema, un writer alla fine del passo 4 riscritto dopo i passi 6 e 7, regole di freschezza proprie | sì | no: il preventivo usa comunque le coordinate in memoria | sì | sì | un contratto in più accanto a `premap.json` e `technologies.json`. Tre passi scrivono lo stesso file, contro «un proprietario per fatto» |
| **B. Proiezione dentro `technologies.json` più la sezione d'inventario del rapporto** (c3 §8.1 e §8.4) | `unowned_dependencies` e i campi `basis`, `producer`, origine e ambiente nei record che i proprietari già scrivono. Una funzione pura in `daodan/core/` unisce i tre record. Il rapporto salva i componenti proiettati con i digest dei record | sì, dalla sezione salvata | sì | sì: `components` esiste già in v1 (`scan.py:165-166`), anche senza catalogo (`report(None, …)`, `scan.py:90,94-95,190`) | sì, chiamando la funzione pura | il ricontrollo parte dall'uscita del passo 9: la sezione va protetta (vedi sotto) |
| C. Nessuna persistenza: si ricalcola sempre dai record | niente | no: oggi i record richiedono `technologies.state == "fresh"` e `premap.binding_matches` (`scan.py:229-230`) | sì | solo a progetto fresco | sì | R1 non è soddisfatto |

**Scelta: B.** È l'opzione più piccola che soddisfa tutti i requisiti:

- non nasce nessun file e nessuna famiglia di schema nuova;
- i campi nuovi li scrive il proprietario dove già scrive;
- toglie una duplicazione invece di aggiungere un contratto (`_remaining` sparisce, c3 P2-02);
- la persistenza che R1 richiede esiste già: il rapporto v1 salva `components`, `inputs_digest` e `premap_digest`
  (`scan.py:165-170`). D10 usa proprio quei `components` per B2 già nella fase 2.

Un file separato entra solo quando un consumatore concreto lo chiede. Un SBOM esterno in CI entra invece con un lettore
produttore dei passi 3–4 (D8-bis, §8.15).

Condizioni della scelta B:

1. La sezione d'inventario del rapporto v2 porta il proprio schema (`inventory.schema`), i digest dei tre record
   d'ingresso e la versione della proiezione. Il dettaglio è al §9.
2. Si scrive solo da record freschi. Un ricontrollo e un esito `unavailable` la conservano: oggi `_unavailable`
   produce una busta senza `components` (`scan.py:172-174`) e `run` la scriverebbe sopra (`scan.py:201-205`).
3. Ogni lettore verifica il legame fra la sezione e i digest. Oggi nessuno lo fa (c3-verify P2-07, P3; PRB-74).
4. Il ricontrollo (`scan --recheck`) legge solo quella sezione e il catalogo. Il verdetto della corsa resta distinto
   dal ricontrollo (`origin=recheck`, c3 §8.4).

### 8.6 Motore di confronto: alternative a confronto

Versioni e licenze degli strumenti sono state verificate il 2026-12-13 (r3-verify, riga 32 delle verifiche puntuali).

| Opzione | Che cosa darebbe | Contro, alla luce della regola | Esito |
|---|---|---|---|
| **A. Matcher e motore propri sopra i comparatori ufficiali** | Funzione pura, ricontrollo offline. Stesso motore per preparazione, riconoscimento e sicurezza. Nessuna scansione del repository | un adattatore per schema da mantenere, ognuno con un differenziale | **raccomandata** |
| B. **osv-scanner v2.7.1** (Apache-2.0, Go) come motore | Matcher OSV di riferimento. Modalità offline (`{dir}/osv-scalibr/{ecosystem}/all.zip`). Inventario esterno `osv-scanner.json` passato con `--lockfile osv-scanner:` | è uno scanner di repository, quindi leggerebbe lockfile da sé. Porta un secondo motore di versioni, che `AGENTS.md:37-38` qualifica come difetto. Binario Go da distribuire. Per default la risoluzione transitiva interroga deps.dev (r3-verify riga 25) | **oracolo differenziale** in `benchmarks/` su Modal: binario da release con hash fissato, `--offline`, nessuna risoluzione transitiva (D10) |
| C. **OSV-SCALIBR v0.5.4** (Apache-2.0) come libreria | Circa 100 estrattori (dpkg, rpm, apk, nix, homebrew, SBOM, GitHub Actions). `semantic.Parse` per un elenco fisso di ecosistemi (34 `case` in `parse.go`, r3-verify riga 26) | duplica i produttori di Daodan. Gli estrattori sono lettori scritti per formato (regola d'oro). È Go. I comparatori sono reimplementazioni | come motore di confronto resta fuori. I suoi lettori di lockfile sono nel passo 3 dal 31 dicembre 2026, per decisione del proprietario ([ADR](../../adr/2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md)). I testdata di `semantic` (`<eco>-versions.txt`, Apache-2.0) entrano come casi del differenziale B1. Come siano generati è **non accertato** |
| D. **univers 32.0.1** (Apache-2.0 AND BSD-3-Clause AND MIT) | Molti schemi in Python, conversione in VERS | `ComposerVersion` e `GolangVersion` approssimano SemVer. `NpmVersionRange` usa `semantic_version` e non node-semver. Mancano Pub, Hackage, CRAN, Julia, opam e vcpkg. Dipendenza `semver` non fissata | **solo come port di un singolo schema** (per esempio Debian o RPM) dietro `versions.py`, dopo la parità misurata con `dpkg --compare-versions` o `rpmdev-vercmp` nel container. Una riga in `docs/upstream-gaps.md` |
| E. **Grype v0.122.1** (Apache-2.0) | Scanner completo con DB aggregato (vunnel → grype-db) | licenza dell'insieme dei dati non dichiarata in modo unitario (**non accertata**). `max-allowed-built-age` di 120 h; che un DB vecchio faccia fallire la scansione è **non accertato**. Scansiona da sé tramite Syft | scartato |
| F. **Trivy v0.77.0** (codice Apache-2.0) | DB ricostruito ogni 6 ore, distribuito via `oras` da un registry | include il clone GitLab con 30 giorni di ritardo. Termini di ridistribuzione del DB non dichiarati. Scanner di repository e immagini | scartato. Al più confronto in un benchmark |
| G. **Syft v1.57.2** come produttore | 81 classi di classificatori binari | classificatori scritti a mano per prodotto, vietati come lettori di Daodan dalla regola d'oro | scartato. Al più un'evidenza a bassa confidenza in Kiri, con lacuna esplicita |
| H. **Dependency-Track** (Apache-2.0, server Java; versione **non accertata**), cdxgen, ORT | piattaforme complete | non sono un passo 9. cdxgen e l'analyzer di ORT eseguono i gestori: sono responsabilità dei produttori | Dependency-Track è il **consumatore naturale** dell'export CycloneDX 1.7 con VEX. Interoperabilità, non dipendenza |

**Raccomandazione: A.** Il codice proprio resta piccolo per costruzione:

- il matcher OSV (108 righe oggi) si riscrive alla lettera dello pseudocodice dello schema 1.9.3: `limit` come tetto
  globale, `"*"` come infinito (ADR proposto A5, §14);
- gli adattatori sono sottili sopra il comparatore ufficiale o il suo port fedele: `packaging` per PEP 440, il port
  node-semver per npm, un port di `ComparableVersion` per Maven, univers per un singolo schema dopo la parità;
- ogni adattatore senza strumento ufficiale in Python porta accanto la soluzione valutata e il motivo, più una riga in
  `docs/upstream-gaps.md`;
- osv-scanner misura la parità e non diventa il motore.

### 8.7 Prove dell'architettura e problemi collegati

Ogni prova resta nel repository (`AGENTS.md`, «Principi di lavoro»). Il dettaglio è al §12.

1. **B1: differenziale degli adattatori.** Per ogni schema si prendono coppie di versioni dai testdata ufficiali
   (SCALIBR `semantic`, suite di `node-semver`, `packaging`) e dal feed reale. Si confrontano con lo strumento
   ufficiale nel container, su Modal.
2. **B2: parità del matcher** (D10). Si esportano i `components` del rapporto v1 di oggi (`security.json`) come
   `osv-scanner.json`. Il passo 9 e `osv-scanner --offline`, senza risoluzione transitiva da deps.dev, girano sulla
   stessa edizione degli `all.zip`, e le differenze si classificano. B2 è eseguibile già nella fase 2: non dipende
   dal contratto v2 né da fasi successive. Si risolve così la dipendenza circolare della critica §4.4.
3. **Test veloci in Verify**: solo funzioni pure. Vi entrano il matcher su record di fixture, il registro coerente
   con l'elenco degli ecosistemi OSV con archivio (45 voci di schema) e con l'indice dei 43 tipi PURL, la
   migrazione v1 → v2 del rapporto e la guardia `ast` del §8.3.

I problemi architetturali di d1 §8.7 sono nel registro unico del §6. Le priorità qui sotto sono quelle corrette:

| d1 | Registro | Priorità finale | Nota |
|---|---|---|---|
| A-1 origine Cargo | PRB-13, PRB-14 | **P1** | confermato P1 dal verificatore (D3). Falsi positivi e negativi d'identità limitati alle crate non di registro |
| A-2 prefissi fissi | PRB-03 | P1, P0 latente al primo ecosistema nuovo | |
| A-3 lettura del lock in `preflight` | PRB-23 | P1 | |
| A-4 catalogo assente senza lacuna | PRB-63 | **P2** | c3-verify P1-06 |
| A-5 conoscenza dei lettori nel passo 9 | PRB-41, PRB-42, PRB-62 | P2 | debito di progetto |
| A-6 `osv` senza adattatore | PRB-10 | P1, P0 latente | |
| A-7 un record malformato ferma il feed | PRB-02 | P1 | |
| A-8 schema SQLite senza versione | PRB-37 | P2 | |
| A-9 limiti di trasferimento | PRB-08 | P1 all'abilitazione di Ubuntu | |
| A-10 ricontrollo con fatti freschi | PRB-38 | **P2** | c3-verify P1-02 |
| A-11 `partial` globale | PRB-40 | P2 | |

### 8.8 Servizio autonomo: forma, modalità e confini

Il servizio distribuisce **solo dati pubblici**: un'edizione firmata del catalogo. Il confronto avviene sempre sul
computer di chi analizza. È già una decisione accettata: «Only the independent updater or subscriber performs catalog
HTTP requests. Project evidence stays local» (ADR `check-dependencies…:30`). Un'interrogazione per pacchetto «would
disclose the inventory and prevent offline checks» (`:35`). Per default il servizio non riceve mai inventari,
manifesti, lockfile o nomi di progetto (D8). Un'API di scansione SBOM è esclusa (decisione della persona del 2026-12-14, §8.15).

| Modalità | Chi aggiorna dalle fonti | Chi confronta | Rete richiesta | Comando di oggi | Uso |
|---|---|---|---|---|---|
| **Autonoma** | il computer stesso | il computer stesso | verso le fonti pubbliche | `daodan security update [--watch --interval N]` | utente singolo |
| **Offline** | un computer collegato che esporta l'edizione firmata | il computer isolato | nessuna | da creare: `sync --from <file|dir>` (proposta) | reti chiuse, air gap |
| **Centrale** | l'host dell'organizzazione (`serve`) | ogni client (`sync`) | dai client all'host, attraverso un proxy TLS | `daodan security serve`, `daodan security sync --server … --public-key … [--token-file …] --watch` | team, offerta commerciale |

Lo stato di oggi è verificato sul codice e sulla documentazione:

- il publisher ascolta solo su `127.0.0.1` (`service.py:67`). Espone `/healthz`, `/readyz`, `/metrics` e `/v1/`;
- accetta al massimo 16 trasferimenti concorrenti (`BoundedSemaphore`, `service.py:64`). Oltre il limite chiude la
  connessione senza risposta (c1 §2.7, P3);
- l'accesso remoto passa da un reverse proxy TLS limitato a `/v1/`. L'ADR lo dice: «An external proxy owns remote
  TLS» (`check-dependencies…:31`). La documentazione lo ripete (`docs/architecture/services/security.md:49-51`);
- l'uscita dal loopback dietro un proxy è quindi già decisa. Sono nuove, e chiedono un ADR, solo le proposte del
  §8.10: scope separati e un gateway condiviso fra repliche (correzione alla critica §6).

### 8.9 Servizio autonomo: ciclo di aggiornamento

1. **Pianificazione.** Oggi `update` e `serve` controllano ogni `--interval` secondi: default 300, minimo 60
   (`cli.py:51-54`, `service.py:119`). EPSS e cicli si controllano ogni ora (`sources.py:28`). Proposta: un intervallo
   per feed nel registro e richieste condizionali con l'ETag, che esistono già.
2. **Incrementale.** Per ogni ecosistema OSV si legge `<ECO>/modified_id.csv`, ordinato dal più recente nel formato
   `<iso>,<id>` (r1-verify riga 3). Si scaricano solo gli `<ECO>/<ID>.json` con `modified` più recente del cursore
   salvato e ci si ferma alla prima riga più vecchia. Misure del 2026-12-13: `Go/modified_id.csv` pesa 465.091 B
   contro `Go/all.zip` di 13.356.624 B (r4-verify A5). Il `modified_id.csv` globale pesa circa 180 MB (r1 §3), quindi
   si usano quelli per ecosistema. L'incrementale toglie il difetto di oggi: a ogni cambio di ETag si riscarica e si
   riscrive l'intera fonte. Per npm l'ETag cambia di continuo, e ogni controllo vale 224.276.209 B (C1-07, PRB-35).
3. **Riconciliazione.** Periodicamente si scarica `all.zip` con l'ETag e lo si confronta con il catalogo, per cogliere
   cancellazioni e ritiri. Gli archivi per ecosistema contengono anche i record ritirati: `crates.io/all.zip` ne ha
   103 GHSA e 26 RUSTSEC (r1-verify riga 3). Se OSV segnali le cancellazioni fisiche dal bucket in `modified_id.csv`
   è **non accertato**: per questo serve la riconciliazione. La frequenza, giornaliera o settimanale, si fissa dopo
   la misura del traffico (§8.13).
4. **Validazione per record.** Si controllano: schema OSV, `id` uguale al nome del file, ecosistema atteso (con il
   suffisso di release per le distribuzioni), prefisso ammesso dal registro, dimensione al massimo 16 MiB. Un record
   scartato si conta in `rejected` con il motivo (`advisories_rejected`). Il feed diventa `failed` solo oltre una
   soglia. La soglia è **non accertata** e si fissa con una misura (PRB-02).
5. **Applicazione atomica.** Una transazione SQLite per feed (`BEGIN IMMEDIATE`) fa l'upsert per `id`. I lettori in
   WAL vedono l'edizione precedente fino al commit. Oggi l'applicazione è DELETE+INSERT dell'intera fonte, già
   atomica per feed (`catalog.py:134-140`).
6. **Pubblicazione.** L'host costruisce un'edizione con `issued` monotono e il digest di ogni file. Firma il
   manifesto Ed25519, valido 24 h (`catalog.STALE`, `distribution.py:105`), e scrive i bundle **su disco**,
   indirizzati per digest. Oggi sono in memoria (`distribution.py:53-54`; la documentazione lo dice, `security.md:45`).
   c1-verify ha abbassato il rischio di memoria a P3, perché i bundle sono normalizzati e compressi (C1-15).
7. **Sincronizzazione.** Il client scarica il manifesto (al massimo 64 KiB, `transport.py:23`), verifica la firma prima
   del parsing, poi scadenza e anti-rollback su `issued`, `checked` e `updated` per feed (`distribution.py:119-150`).
   Scarica solo i file con un digest nuovo e li applica in un'unica transazione. Un trasferimento fallito lascia il
   catalogo precedente (`security.md:63-65`).
8. **Notifica.** Il polling resta il meccanismo: il manifesto firmato è piccolo e i bundle sono immutabili. Oggi
   `sync --watch` e `update --watch` girano a ogni intervallo, e `scan --watch` ogni 10 s ristampa il rapporto intero
   (`cli.py:12-25`, PRB-69). Proposta: quando arriva un'edizione nuova, il client ricontrolla le sezioni d'inventario
   salvate (§8.5) e notifica solo i finding **nuovi**, con il diff per `finding_id`. Nell'App la notifica passa dalla
   shell di Imago (`useNotify`). Nella CLI passa da righe JSON e dal codice d'uscita. Un push dal server (SSE,
   webhook) non è proposto: chiederebbe uno stato di connessione sul server e una via per i client in air gap.
   Che il publisher risponda 304 a un manifesto condizionale è **non accertato**.

### 8.10 Servizio autonomo: proprietà operative

| Tema | Progetto | Stato oggi (verificato sul codice) |
|---|---|---|
| **Cache** | ETag per feed verso le fonti. File dell'edizione indirizzati per digest, immutabili, quindi cacheabili da qualunque proxy o CDN. Proposta: un `failed_etag` per non rianalizzare a ogni ciclo un archivio che fallisce, conservando l'ETag dell'ultimo successo per il 304 (C1-17, P3) | ETag sì. In caso di errore resta quello di successo (`catalog.py:183-186`) |
| **Persistenza** | SQLite in WAL. Bundle su disco. Cursori incrementali e `failed_etag` nella tabella `feeds` | SQLite sì. Cursori no |
| **Atomicità** | per feed, con una transazione. Per edizione: il manifesto si scrive per ultimo con un rename atomico. Sul client, un commit unico per sync | per feed sì. Per sync sì (`distribution.py:182-209`) |
| **Deduplicazione** | un record presente in più archivi (lo stesso GHSA in npm e in Maven) si salva una volta e si collega più volte (§9) | no: payload per `(feed, name)` |
| **Versionamento del catalogo** | `PRAGMA user_version` con migrazioni per lo schema SQLite (PRB-37). `catalog_format` con maggiore e minore nel manifesto. `issued` per l'edizione | nessun `user_version`. `schema == "daodan/security-feed/v1"` esatto (`distribution.py:102`) |
| **Compatibilità in avanti** | un client accetta la stessa versione maggiore con campi facoltativi in più. Proposta: ignorare una fonte sconosciuta con la lacuna `unknown_source_skipped`, perché la firma copre comunque il manifesto e i digest delle fonti note. Durante una transizione il publisher può servire due formati: lo fa già con i percorsi legacy `/v1/<feed>.jsonl.gz` (`security.md:61-62`). Il `NOTICE` esce dal manifesto e diventa un file indirizzato per digest. Oggi è incorporato (`distribution.py:85-86`) e pesa 13.401 B su un limite di 65.536 B. Il testo integrale delle licenze delle fonti nuove (§4.5) lo farebbe crescere | una fonte sconosciuta fa fallire tutta l'edizione (`distribution.py:107`). È fail-closed voluto e testato (`tests/test_security.py:345-370`, caso `unknown`). Cambiarlo richiede l'ADR A2 e la modifica di quel test (PRB-07) |
| **Firma e verifica** | Ed25519 sul manifesto e SHA-256 per file, come oggi. A monte, dove esiste, si verificano le firme OpenPGP dei CSAF di Red Hat, SUSE e Siemens (r2-verify A1, #18, #22). La firma per documento di MSRC è **non accertata** (r2-verify #21). Il bucket OSV non pubblica firme: si controllano TLS, CRC dello zip e `x-goog-hash` (r1 P3-4; PRB-30) | firma, digest, conteggio e anti-rollback sì |
| **Rotazione della chiave** | proposta: il manifesto porta `key_id`. Una chiave nuova si annuncia in un manifesto firmato dalla precedente, con una finestra in cui valgono entrambe. Il client la adotta solo dopo la verifica con la chiave fissata. La chiave compromessa si revoca con il canale indipendente di oggi. Il protocollo va scritto in un ADR (P2) | nessuna rotazione nel canale. La chiave di firma non si sostituisce mai (`distribution.py:26-27`). Un client che vede una chiave diversa rifiuta: «mirror key changed: provision a separate trusted cache» (`:135-136`). La procedura documentata è manuale: chiave autenticata a parte, sync in una nuova cartella, `verify`, cambio (`security.md:69-71`) |
| **Ripristino** | un'edizione corrotta sul client si sostituisce con un nuovo `sync`. Il publisher conserva due generazioni. L'host centrale si ricostruisce dalle fonti | due generazioni sì (`distribution.py:87-94`). Un sync fallito lascia la replica precedente |
| **Backup e restore** | si salvano la chiave privata di firma (fuori dall'host, `security.md:48`), i grant e i cursori. Il catalogo **non** serve: si ricostruisce. Un restore che riporta un'edizione vecchia va **ripubblicato con un `issued` nuovo**, altrimenti i client lo rifiutano per anti-rollback (comportamento corretto) | backup della chiave documentato. Il resto no |
| **Fonti non disponibili** | ogni feed ha uno stato fra `ready`, `stale`, `failed` e `missing`. L'edizione si pubblica con l'ultimo dato valido, marcato. Il passo 9 riporta la lacuna per ecosistema. Un feed in errore non tocca gli altri | sì: un errore di una fonte non interrompe le altre (`catalog.py:181-186`). Il publisher continua a servire l'ultima edizione firmata. Dopo 24 h i client la rifiutano (`security.md:104-106`) |
| **Monitoraggio** | `/metrics` per feed: età, `rejected`, `modified` massimo, durata dell'ultimo aggiornamento, byte scaricati, `issued`. Lato client: errori di sync. Endpoint privati dietro il proxy | `/metrics` contiene le risposte per codice, gli account attivi nell'ora, lo stato per feed, `issued` e `refresh_failed` (`service.py:23-25,85-93`, `access.py:68-71`). Mancano età e `rejected` |
| **Scalabilità** | il servizio serve file statici e immutabili, quindi un CDN o un server HTTP qualunque davanti alla cartella dell'edizione scala in orizzontale. Il costo dominante è l'aggiornamento dalle fonti, che resta un singolo processo | 16 slot su loopback. Bundle in memoria |
| **Autenticazione e autorizzazione** | grant per token come oggi. Proposta: scope `read:edition` e `admin:grants`, e quote condivise fra repliche in un gateway esterno. La documentazione già indica il gateway per «shared limits across replicas, accounting, customer management and billing» (`security.md:96-97`). Scope e gateway chiedono un ADR | token casuali hashati SHA-256, scadenza, quota oraria, file riletto a ogni richiesta (`access.py:36-62`). Contatori per processo (C1-23, P3). Una richiesta HEAD conta nella quota |
| **Separazione dei tenant** | il catalogo è pubblico e uguale per tutti. Sul server non c'è alcun dato di un tenant, perché nessun inventario viene caricato. La separazione riguarda solo grant, quote e log d'accesso. I dati `local_only` non entrano in nessuna edizione, nemmeno per tenant (§4.5 punto 4) | — |
| **Riservatezza** | il client non invia nulla del progetto. `sync` scarica l'edizione intera per ecosistema e non interroga per pacchetto. Nessuna query per nome verso OSV.dev, deps.dev o altri. I log dell'host contengono solo token, IP e digest. Il sync selettivo per ecosistema (proposta) rivela al server quali ecosistemi usa un cliente: va dichiarato e resta facoltativo | rispettata (ADR `check-dependencies…:30`) |

### 8.11 Servizio autonomo: firma lato fonte e lacune di integrità

Nella catena firmata si distinguono due livelli:

1. **Integrità della distribuzione** (Daodan → client). Firma Ed25519 di Daodan e digest per file. È completa oggi.
2. **Integrità dell'origine** (fonte → host). Dipende da ciò che la fonte pubblica:

| Fonte | Che cosa si può verificare | Stato |
|---|---|---|
| bucket OSV (`all.zip`, `modified_id.csv`, record) | TLS, CRC dello zip, `x-goog-hash` | nessuna firma pubblicata (assenza non accertata in modo formale, r1 P3-4) |
| Red Hat CSAF | `.asc` OpenPGP e `.sha256` per documento | verificabile (r2-verify A1) |
| SUSE CSAF e VEX | `.asc`, `.sha256`, `.sha512` per tarball | verificabile (r2-verify #18) |
| Siemens CSAF | `.asc` e `.sha512` per avviso | verificabile (r2-verify #22) |
| MSRC CSAF | `.sha512` per documento | firma per documento **non accertata** (r2-verify #21) |

Se le fonti CSAF entrano nel catalogo, la verifica OpenPGP a monte si aggiunge come passo di validazione (PRB-30,
P2). Una firma fallita porta la fonte a `failed` e non incide sulle altre.

### 8.12 Servizio autonomo: offerta commerciale e vincoli di licenza dei dati

Le licenze per fonte, le classi e gli obblighi del mirror a pagamento stanno al §4 (§4.1 classi, §4.5 obblighi,
§4.6 condizioni non accertate). Qui restano i vincoli che decidono la forma del servizio:

- **Si vende il servizio, non i dati.** Il prezzo copre aggiornamento, firma, disponibilità e supporto. CC BY 4.0
  §2(a)(5)(B) vieta di imporre termini aggiuntivi o misure tecnologiche ai materiali consegnati. Il contratto non può
  vietare al cliente di ridistribuire i record CC BY e CC BY-SA. Che un token d'accesso valga come «Effective
  Technological Measure» è **non accertato**: si tratta come misura d'accesso al servizio, non come restrizione sui
  dati consegnati.
- **Filtro per classe in `publish`.** Le classi sono `redistribute`, `redistribute_share_alike`,
  `redistribute_with_notice`, `local_only` ed `excluded`, salvate per fonte nel registro e per record. Le fonti
  `local_only` (fra cui EPSS, Rocky, Siemens, DEBIAN-CVE e DLA, CPANSA-DB) non entrano mai nell'edizione: ogni client
  le scarica da sé. Le fonti `excluded` (Wolfi e Chainguard, GitLab gemnasium-db, Sonatype, Snyk, RubySec in diretta)
  non entrano mai nel catalogo. Il filtro oggi non esiste (PRB-06, ADR proposto A8).
- **Share-alike isolato.** Ubuntu e Alpine stanno in file di feed separati, con licenza CC BY-SA 4.0 nel manifesto e
  per record.
- **Attribuzione completa.** Il `NOTICE` dice che i record sono adattati da OSV.dev e riporta le notice prescritte
  (NVD, CVE ToU, nessun logo CISA). È un altro motivo per farne un file indirizzato per digest (§8.10).
- **EPSS in un'offerta a pagamento**: serve un permesso scritto di FIRST (**non accertato**, PRB-32). Fino ad allora
  EPSS resta `local_only`.
- Prima del lancio commerciale serve una revisione legale (§4.5 punto 9). Questa analisi non la sostituisce.

### 8.13 Servizio autonomo: costi e requisiti d'infrastruttura

**Dimensioni compresse misurate il 2026-12-13** (HEAD su
`https://osv-vulnerabilities.storage.googleapis.com/<ECO>/all.zip`; r1, r2, r4-verify A5, r2-verify A3, c1 §2.5):

| Gruppo | Archivi |
|---|---|
| linguaggi | npm 224.276.209 B; PyPI 38.690.800 B; Go 13.356.624 B; Packagist 11,6 MB; Maven 10.681.900 B; RubyGems 5,5 MB; crates.io 4.117.851 B; Julia 3,7 MB; NuGet 2.930.735 B; Hex 1,4 MB; SwiftURL, GitHub Actions, opam, Hackage, Pub e CRAN sotto 0,13 MB ciascuno |
| distribuzioni | Ubuntu 954.527.818 B; Debian 91.988.678 B; SUSE 49 MiB; Red Hat 30 MiB; openSUSE 23 MiB; Azure Linux 20 MiB; Alpine 10 MiB; AlmaLinux 8 MiB; Rocky 6 MiB; Mageia 6 MiB |
| escluse per licenza | Chainguard 1.327.648.585 B; Wolfi 330.775.475 B |
| incrementale | `Go/modified_id.csv` 465.091 B; `modified_id.csv` globale circa 180 MB |
| decompressi | npm 0,37 GiB; PyPI 0,08 GiB; Debian 0,29 GiB; Ubuntu 9,35 GiB (misura di c1, **non riverificata** dal suo verificatore, C1-06) |

**Stime** (calcoli dichiarati, non misure):

- Ecosistemi di linguaggio: circa 316 MB compressi, di cui npm il 71%. Distribuzioni: circa 1,2 GB compressi, di cui
  Ubuntu il 79%. Un download completo di tutto pesa circa 1,5 GB (somma delle misure, con 1 MiB ≈ 1,05 MB). Il
  filtro per classe toglie dall'edizione pubblicata almeno Rocky e Mageia, e le parti DEBIAN-CVE e DLA di Debian. La
  riduzione effettiva **non è misurata**.
- Primo sync di un client con soli npm e PyPI: circa 263 MB compressi. Poi solo i bundle cambiati (stima dalle due
  misure, con sync selettivo).
- Banda di regime dell'host: proporzionale ai record modificati. Il volume giornaliero per ecosistema **non è
  accertato**: va misurato da `modified_id.csv` su una settimana. Una riconciliazione completa ogni giorno costerebbe
  circa 1,5 GB al giorno. Una ogni 7 giorni, circa 0,2 GB al giorno in media.

**Limiti di oggi che il servizio deve superare** (PRB-08): `DOWNLOAD_LIMIT` di 768 MiB per gli `.zip`
(`transport.py:24,152`), scadenza di 240 s per l'intero trasferimento (`transport.py:131`), 4 GiB decompressi per
archivio (`sources.py:33`). Ubuntu supera il primo limite e, se la misura di c1 regge, anche il terzo. npm richiede
almeno 0,93 MB/s sostenuti per stare nei 240 s, condivisi con altri due download paralleli (C1-06). Servono limiti
per feed nel registro, la lettura in streaming dello zip e l'incrementale. In alternativa, Ubuntu solo in
incrementale dopo un primo import.

**Requisiti dell'host centrale.** È una proposta, non misurata:

- un processo d'aggiornamento e un server di file statici dietro un proxy TLS già esistente;
- uscita HTTPS verso Google Cloud Storage, GitHub, endoflife.date, FIRST e CISA;
- disco per il catalogo SQLite più due generazioni dell'edizione. La dimensione del catalogo **non è accertata**:
  dipende dalla normalizzazione del §9 e va misurata con il benchmark B4 prima di fissare i requisiti;
- memoria limitata dallo streaming, una volta che i bundle passano su disco.

La dimensione del catalogo v2 e il traffico incrementale restano elementi non accertati (critica §8).

### 8.14 Compromessi

| Scelta | Vantaggio | Costo |
|---|---|---|
| Passo 9 solo consumatore (regola del proprietario) | un solo proprietario per fatto. Nessuna seconda interpretazione dei lock. Le versioni coincidono con ciò che Kiri ha installato | la copertura cresce solo con i produttori. Ogni ecosistema nuovo è lavoro in più passi |
| Proiezione in `technologies.json` e sezione d'inventario nel rapporto (§8.5) invece di un file nuovo | nessun contratto in più, una duplicazione in meno | la sezione salvata va protetta da sovrascritture e legata ai digest |
| Matcher proprio con oracolo esterno | ricontrollo offline, motore unico | adattatori e differenziali da mantenere |
| Edizione completa per ecosistema invece di query per pacchetto | nessuna informazione del progetto esce dal computer | più banda e disco sul client |
| Incrementale più riconciliazione | banda bassa, cancellazioni comunque colte | due percorsi di codice e un cursore |
| Client che ignorano le fonti sconosciute (proposta, ADR A2) | un client vecchio continua a funzionare con un'edizione nuova | si perde il fail-closed di oggi. Serve una lacuna visibile |
| Blocco preventivo con feed `stale` se il record MAL c'è (D1) | un malware noto non gira solo perché il feed è vecchio | un record MAL poi ritirato può bloccare finché non arriva l'edizione nuova. Il messaggio porta il link e la via d'uscita |
| Fail-open del preventivo senza corrispondenza (D1) | l'analisi non si ferma per un catalogo mancante | un ripristino non controllato, che resta sempre visibile come lacuna e mai come «verificato» |
| Polling invece di push | nessuno stato di connessione, funziona anche in air gap | latenza pari all'intervallo, minimo 60 s |
| Nessun dato `local_only` nell'edizione | conformità alle licenze | ogni client scarica EPSS e le altre fonti `local_only` da sé |

### 8.15 Decisioni prese e aperte

| # | Decisione | Opzioni | Cosa serve per decidere |
|---|---|---|---|
| **D8** | **API di scansione SBOM nel servizio centrale.** Un endpoint che accetta un inventario (per esempio CycloneDX) e restituisce i finding | (a) nessuna API: resta il default, già coerente con l'ADR `check-dependencies…:30,35`; (b) API facoltativa, separata dalla distribuzione | **Decisa dalla persona il 2026-12-14: (a).** Il servizio distribuisce solo il catalogo. Con (b) il server avrebbe ricevuto inventari dei clienti, con separazione dei tenant per i dati, conservazione e cancellazione, e un profilo di licenza diverso. Riaprirla chiede un ADR nuovo e l'approvazione della persona |
| D8-bis | **Uso fuori da un'analisi Daodan** (SBOM esterno in CI, sul computer del cliente) | (a) un lettore di SBOM come produttore dei passi 3–4, che registra i componenti come ogni altro fatto, lasciando invariato il passo 9; (b) un ingresso diretto `scan --components FILE` (c3 §8.2) | (b) farebbe leggere un file al passo 9, contro la regola. (a) la rispetta. Con D8 deciso in (a), vale (a) |
| D-A2 | Fonti sconosciute ignorate dai client invece del rifiuto | come §8.10 | ADR A2 e modifica di `tests/test_security.py:345-370` |
| D-rot | Rotazione della chiave nel canale | come §8.10 | ADR. Oggi la procedura è manuale e documentata |
| D-scope | Scope dei grant e gateway condiviso fra repliche | come §8.10 | ADR. Il proxy TLS è già deciso |
| D-off | Comando di esportazione e importazione offline (`sync --from`) | file firmato o cartella dell'edizione | piccolo, riusa `distribution.sync`. Va scritto nell'ADR A2 |

Gli ADR che portano queste decisioni sono elencati al §14. Le task sono al §16.
