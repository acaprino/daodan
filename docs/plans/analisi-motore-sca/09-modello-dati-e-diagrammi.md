## 9. Modello dati condiviso

Il modello ha tre lettori: il passo 9, le superfici (App, MCP, CLI) e il servizio autonomo. Gli scrittori sono i
proprietari dei fatti: analizzatori, integrazioni dei build tool, preparazione e installazione di Kiri, indicizzatori
SCIP e osservatori dinamici. Il passo 9 legge l'inventario e il catalogo locale e non scrive nessun fatto. Ogni campo
qui sotto risponde a un caso misurato nei rapporti o a una decisione editoriale (D1–D11). Un campo senza caso non
entra. La numerazione 9.1–9.9 riprende quella di d1 §9, così i rimandi delle altre sezioni restano validi. Lo schema
del rapporto è al §9.8, lo schema SQLite del catalogo al §9.9. d1 rimandava allo «schema SQLite (§9.8)» in §8.2,
§8.7 A-8, §8b.2 e §9.5: il numero giusto è §9.9.

Le correzioni rispetto a d1 §9 (critic §4.2–4.3) sono queste:

| Punto di d1 | Correzione | Motivo |
|---|---|---|
| `component_id = sha256(purl + environment)` | si aggiungono l'origine, come qualificatore PURL, e la posizione delle copie installate (§9.1) | una crate git e una di crates.io con lo stesso `nome@versione` collassavano. Lo stesso valeva per due installazioni npm in posizioni diverse (D5, PRB-14) |
| `compare`: `installed > locked > resolved > resolved_fresh > used` | `installed > locked > resolved`. `used` non entra mai (§9.4) | D6, PRB-16: le versioni SCIP non sono release del registro |
| ruoli di c2 §7.4 senza posto nel modello | tabella di riconciliazione ruolo → `kind` → campo (§9.2) | PRB-44 |
| `possible` con `version_unresolved` accanto allo stato `unresolved_version` | `possible` vale solo per l'incertezza dal lato del record. La versione mancante è sempre `unresolved_version`, con i candidati come attributo (§9.6) | sovrapposizione di due stati |
| quarta condizione di `checked` («tutti i record leggibili») | tre precondizioni (§7.13) più l'esito del confronto (§9.6) | contraddizione con d1 §7.9 e T-MATCH |
| `affected` senza chiave primaria. Nessun campo per Go `custom_ranges`, per `last_known_affected_version_range`, per il tipo informativo, per KEV ed EPSS completi | colonne e chiavi esplicite (§9.9) | PRB-29, PRB-01, r2 P3-1 e P3-2 |
| `external-service` e menzione assenti | `scope: external-service` e l'elenco `mentions` (§9.2, Appendice B.3) | critic §1, req. §4 |
| `analysis.state` CycloneDX con `not_affected` | `in_triage` per default. `not_affected` solo da una decisione registrata dalla persona (§9.8) | D2 |

### 9.1 Identità del componente

Un componente è **una release di un pacchetto, con la sua origine, in un ambiente** e, per le copie installate, **in
una posizione**. Due prove dello stesso componente si uniscono. Due prove che differiscono per origine, ambiente o
posizione restano due componenti (Appendice B.5 regola 8, Appendice C.13).

| Campo | Contenuto | Chi lo scrive | Nell'identità? | Esempio |
|---|---|---|---|---|
| `ecosystem` | chiave del registro, da `ecosystems.canonical(manager)` (`daodan/core/ecosystems.py:54`) | registro | sì, tramite il tipo PURL | `crates` |
| `namespace`, `name` | come li definisce il tipo PURL: scope npm, groupId Maven, vendor deb/rpm, path del modulo Go | produttore | sì | `@babel`, `parser` |
| `name_key` | nome per il confronto, calcolato con la funzione del registro (`ecosystems.key`, `daodan/core/ecosystems.py:64`): PEP 503 per PyPI, casefold per NuGet solo nel lookup, path Go mai abbassati, nomi RPM con il loro caso | registro | no (deriva dal nome) | `requests` |
| `version` | la release selezionata, nello schema del registro. È vuota per un componente con solo richieste | produttore | sì | `1.0.210` |
| `origin` | origine canonica: il registro pubblico consentito, oppure `repository_url` o `vcs_url` con commit. Il produttore copia il dato grezzo del gestore (Cargo `source`, indice PyPI, `resolved` npm, remote Conan, URL SwiftPM, UUID Julia). Il registro lo canonicalizza con l'elenco `allowed_origins` | produttore il dato grezzo, registro la forma canonica | sì, come qualificatore `repository_url` o `vcs_url` quando l'origine non è il registro predefinito del tipo | `git+https://github.com/serde-rs/serde?rev=3f…` |
| `qualifiers` d'identità | quelli che il tipo PURL dichiara e che il registro elenca in `identity_qualifiers`: `distro`, `arch`, `epoch` (deb, rpm, apk), `uuid` (Julia), `port_version` e `triplet` (vcpkg), `repository_url` (oci, Maven non Central) | produttore | sì | `{"distro":"debian-12","arch":"amd64"}` |
| `qualifiers` descrittivi | `checksum`, `download_url` | produttore | no: un checksum diverso non fa un'altra release, va letto come prova d'integrità | `{"checksum":"sha256:…"}` |
| `source_package` | PURL del pacchetto sorgente (deb, rpm, apk), chiave di confronto con gli avvisi della distribuzione | produttore di sistema | no (deriva dal pacchetto binario) | `pkg:deb/debian/openssh@1:9.2p1-2+deb12u3?distro=debian-12` |
| `digest` | digest OCI dell'immagine o dell'artefatto (algoritmo dichiarato, non solo sha256: r3 P3-1), checksum del file per i binari | produttore | sì, solo per i tipi `oci` e `generic` senza versione di registro | `sha256:9b…` |
| `environment` | `project` (manifesti e lock), `project-restored:<root>`, `project-image:<digest>`, `kiri:<digest>`, `sbom:<file>`. `host` è vietato per il codice del progetto (regola invalicabile) | produttore | sì | `project-image:sha256:9b…` |
| `location` | posizione della copia installata o distribuita, relativa alla radice dell'ambiente: `node_modules/a/node_modules/lodash`, `/usr/lib/python3/dist-packages`, percorso del file nello strato dell'immagine | produttore | sì, solo per `kind` `installed` e `distributed` | `node_modules/a/node_modules/lodash` |

**Forma canonica.**

```text
purl_identita = ecosystems.purl(ecosystem, namespace, name, version, qualificatori d'identità + origine non predefinita)
                # ECMA-427 2ª edizione: qualificatori con chiavi minuscole e ordinati, percent-encoding del tipo.
                # Codifica con packageurl-python 0.17.6, senza la sua normalizzazione dei nomi (d1 §8.3).
component_id  = "sha256:" + sha256("daodan/component/v1\n" + purl_identita + "\n" + environment + "\n" + (location or ""))
package_key   = purl_identita senza versione   # «stesso pacchetto» fra release diverse. Serve a raggruppare, mai al verdetto
```

- L'origine predefinita del tipo (crates.io, registry.npmjs.org, pypi.org, Maven Central) non compare come
  qualificatore. Così il PURL di un pacchetto pubblico resta quello della suite purl-spec. Le forme equivalenti si
  canonicalizzano nel registro: `registry+https://github.com/rust-lang/crates.io-index` e `sparse+https://index.crates.io/`
  diventano crates.io. Un mirror vale come origine pubblica solo se il registro lo dichiara equivalente (Appendice
  C.14).
- `location` si usa solo per le copie installate o distribuite. Una release bloccata in due radici dello stesso
  progetto è un solo componente con due siti di evidenza. Due copie installate della stessa release in due
  `node_modules` sono due componenti, perché si correggono una per una.
- Un componente con sole richieste (nessuna release) ha `version` vuota e `location` vuota: nel suo id entrano solo il
  pacchetto e l'ambiente. Quando arriva una release diventa un altro componente, con un altro id. Il diff (§9.7) lo
  legge come «risolto», non come una scomparsa.
- L'id è stabile fra analisi e fra edizioni del catalogo, perché non dipende dall'ordine di lettura. Sostituisce gli
  id per indice di oggi (`viewer/app/security.ts:91`, `.map((row, id) => ({ ...row, id }))`).

**Casi che l'identità deve separare.**

| Caso | Identità A | Identità B | Prima (d1) | Ora |
|---|---|---|---|---|
| Crate da git con lo stesso nome di una crate pubblica (D3, P1) | `pkg:cargo/serde@1.0.210` | `pkg:cargo/serde@1.0.210?vcs_url=git%2Bhttps://github.com/serde-rs/serde%403f…` | un id solo: la crate git riceveva gli avvisi di crates.io (FP) e poteva nascondere quella pubblica (FN) | due id. B è `unsupported_source` con `git_source` |
| Due installazioni npm della stessa release | `…lodash@4.17.20`, `location=node_modules/lodash` | stessa release, `location=node_modules/a/node_modules/lodash` | un id solo | due id. Ogni finding indica la copia da correggere |
| La stessa libreria di sistema nell'immagine del progetto e nell'immagine di Kiri | `pkg:deb/ubuntu/libssl3@3.0.13-0ubuntu3.4?arch=amd64&distro=ubuntu-24.04`, `project-image:<digest>` | stesso PURL, `kiri:<digest>` | non distinti | B va nella sezione «ambiente di analisi» e non conta nel progetto |
| Pacchetto PyPI da un indice privato | `pkg:pypi/acme-utils@2.1.0` | `pkg:pypi/acme-utils@2.1.0?repository_url=https://pypi.acme.internal/simple` | un id solo: rischio di dependency confusion non visibile | due id. B è `unsupported_source` con `private_registry` |

```json
{
  "component_id": "sha256:5e1c…",
  "ecosystem": "crates",
  "purl": "pkg:cargo/serde@1.0.210?vcs_url=git%2Bhttps://github.com/serde-rs/serde%403f2a…",
  "package_key": "pkg:cargo/serde?vcs_url=git%2Bhttps://github.com/serde-rs/serde%403f2a…",
  "namespace": null, "name": "serde", "name_key": "serde", "version": "1.0.210",
  "origin": {"raw": "git+https://github.com/serde-rs/serde?rev=3f2a…#3f2a…", "canonical": "vcs", "allowed": false},
  "qualifiers": {"vcs_url": "git+https://github.com/serde-rs/serde@3f2a…"},
  "environment": "project", "location": null, "source_package": null, "digest": null
}
```

**Tipi senza PURL registrato.** WinGet, Chocolatey, Scoop, Terraform, Nix, GitLab, JSR e Carthage non hanno un tipo
nell'indice dei 43 tipi. Usano `pkg:generic/<nome>@<versione>?manager=<manager>` e lo stato `unsupported_ecosystem`
con `no_purl_type`. Esistono invece `opam`, `luarocks`, `vcpkg` (con `port_version`, `repository_revision`,
`triplet` e `vcs_url`), `bazel`, `otp`, `bitnami`, `docker` e `swid`. Non esistono `helm`, `bioconductor` e
`githubactions`. Per GitHub Actions la chiave di confronto è il nome OSV `owner/repo`, perché 74 voci `affected` di 65
record non hanno PURL; l'export usa `pkg:github/<owner>/<repo>@<ref>`. JSR resta un ecosistema distinto da npm
(PRB-15). Per `oci` il namespace è vietato: il registro sposta l'host in `repository_url`.

### 9.2 Record di evidenza

Un'evidenza dice **chi** ha visto **che cosa**, **dove**, **quando** e **con quale strumento**. È l'unica unità che
i produttori scrivono. Il componente è la loro unione (§9.3).

```json
{
  "kind": "locked",
  "role": null,
  "value": "1.0.210",
  "producer": {"step": 4, "analyzer": "premap/cargo",
               "tool": {"name": "cargo", "version": "1.83.0", "sha256": "sha256:…"}},
  "site": {"file": "Cargo.lock", "manifest": "crates/api/Cargo.toml", "root": "crates/api", "line": null, "location": null},
  "environment": "project",
  "scope": "runtime",
  "conditions": {"marker": null, "target": null, "os": null, "arch": null, "libc": null,
                 "optional": false, "group": null, "direct": true},
  "observed_at": "2026-12-13T09:12:44Z",
  "identity_basis": "lockfile",
  "quality": "high",
  "provenance": {"inputs_digest": "sha256:…", "command": "cargo metadata --locked --format-version 1",
                 "file_digest": "sha256:…", "record": null}
}
```

| Campo | Valori | Regola |
|---|---|---|
| `kind` | `declared`, `requested`, `resolved`, `locked`, `installed`, `distributed`, `referenced`, `observed`, `available`, `sbom` | il tipo di osservazione. Decide quale nozione di versione alimenta (tabella seguente) |
| `role` | solo con `kind=requested`: `minimum`, `pinned`, `override`, `toolchain` | lo scrive il produttore. Se manca, la proiezione solleva `RoleRequired` (Appendice A.5) e non lo deduce mai |
| `value` | testo della richiesta (con `dialect`) o release | una sola nozione per evidenza: il campo `version` multiruolo di oggi sparisce (c2 §5 caso 1) |
| `producer` | `step` (3, 4, 6, 7, oppure `kiri`), `analyzer` (nome del lettore nel registro dei lettori), `tool` con nome, versione e sha256 | identifica il passo proprietario. `daodan/security/` non compare mai come produttore |
| `site` | `file`, `manifest`, `root`, `line`, `location` | dove si trova la prova. `location` è obbligatoria per `installed` e `distributed` |
| `environment` | come in §9.1 | obbligatorio per `installed`, `distributed` e `observed`. Senza ambiente: `environment_unknown` |
| `scope` | `runtime`, `dev`, `build`, `test`, `optional`, `stdlib`, `daodan-infrastructure`, `external-service` | le ultime tre escludono il componente dal verdetto del progetto (§9.6) |
| `conditions` | marker PEP 508, target Cargo, `os`, `arch`, `libc`, `optional`, gruppo, `direct` | condizioni, mai parte dell'identità. Più voci per piattaforma senza un fatto sull'ambiente danno `multiple_candidates` |
| `observed_at` | istante UTC | obbligatorio per `resolved`, `installed`, `available` e `observed` |
| `identity_basis` | `package_manager`, `lockfile`, `package_db`, `sbom_bound`, `sbom_unbound`, `build_metadata`, `file_ownership`, `elf_note`, `classifier`, `probe`, `scip_symbol`, `runtime_trace` | da che cosa viene l'identità. La legge la condizione 1 di `checked` (§9.6) |
| `quality` | `high`, `medium`, `low` | affidabilità della **versione**. Si deriva da `kind` e `identity_basis` con la tabella sotto. Il produttore non la sceglie |
| `provenance` | `inputs_digest`, `command`, `file_digest`, `record` (id d'origine in un SBOM) | rende la prova ripetibile e confrontabile fra due analisi |

**Ruoli di c2 §7.4, `kind` e campi.** I ruoli di c2 diventano un `kind` e, dove serve, un `role`. Il ruolo non è più un
terzo vocabolario. `advisory_range` e `fixed` non sono evidenze dell'inventario: sono dati del record, e nel rapporto
stanno sotto `findings[]`.

| Ruolo (c2 §7.4) | `kind` | `role` | Campo di `versions` (§9.4) | Confrontabile |
|---|---|---|---|---|
| `declared` | `declared` | — | `declared[]` | no. Dà i candidati di `unresolved_version` tramite `admits()` |
| `minimum` | `requested` | `minimum` | `requested[]` | no: `unresolved_version` con `minimum_only` (Go `require`, vcpkg `version>=`, NuGet) |
| `pinned` | `requested` | `pinned` | `requested[]` | no: un `==1.2.3` senza lock è una richiesta. Il componente resta `unresolved_version` e i suoi candidati sono esatti |
| `requested` (toolchain) | `requested` | `toolchain` | `requested[]` | mai con gli avvisi. Solo cicli di vita |
| — (override) | `requested` | `override` | `requested[]` | no (npm `overrides`, Gradle `strictly`, vcpkg `overrides`) |
| `resolved_lock` | `locked` | — | `locked` | sì. Lo strumento vincolato al lock (`cargo metadata --locked`, `poetry show`) è un lettore del lock: `identity_basis=lockfile` |
| `locked` | `locked` | — | `locked` | sì |
| `resolved_fresh` | `resolved` | — | `resolved` | sì, marcato con `observed_at` e qualità `medium` (`uv pip compile`) |
| `installed` | `installed` o `distributed` | — | `installed` | sì, con precedenza. `distributed` aggiunge che la copia è dentro l'artefatto consegnato |
| `referenced` | `referenced` | — | `usage.static` | **mai** (D6) |
| `observed` | `observed` | — | `usage.runtime` | **mai** (D6) |
| `available` | `available` | — | `registry_available[]` | no. Conferma solo che un `fixed` esiste nel registro |
| `advisory_range` | — | — | `findings[].affected` nel rapporto | è il dato del record |
| `fixed` | — | — | `findings[].fix` nel rapporto | consiglio «corretto da (dal record)» |

**Qualità derivata.**

| `quality` | Combinazioni di `kind` e `identity_basis` |
|---|---|
| `high` | `locked` o `installed` con `lockfile`, `package_manager` o `package_db`, e origine consentita. `distributed` con `package_db` o `file_ownership`. `sbom` con `sbom_bound`, cioè legato alla revisione analizzata |
| `medium` | `resolved` (risoluzione fresca). `installed` con `file_ownership` senza verifica dell'hash. `build_metadata` (`go version -m`) |
| `low` | `classifier`, `probe` (`--version`), `sbom_unbound`, `scip_symbol` senza adattatore, `runtime_trace` senza versione |

**Programmi esterni e menzioni.** Le sei distinzioni dell'Appendice B.3 non chiedono un campo nuovo. `required` è
`kind` `declared` o `requested`. `installed` è `installed`. `used` è `referenced` o `observed`. `distributed` è
`distributed`. `daodan-infrastructure` ed `external-service` sono valori di `scope`. Una prova che dà solo un nome,
senza identità tipizzata né versione (la stringa `ffmpeg` in un `subprocess.run`), non crea un componente. Diventa
una **menzione**: `{name, site, producer, reason}`, elencata a parte, mai confrontata. Le regole di combinazione
(identità della distribuzione prima del classificatore, nessun ponte per nome, uso senza versione) sono quelle
dell'Appendice B.5 e valgono in `daodan/core/dependency_inventory.py`, non nel passo 9.

### 9.3 Contratto d'inventario `daodan/dependencies/v1`

La proiezione `daodan/core/dependency_inventory.py` è una funzione pura sui fatti già registrati: i proprietari
scrivono i campi nuovi (origine, ruolo, ambiente, `basis`, `producer`) nei record che già scrivono, dopo il passo 4,
dopo Kiri e dopo i passi 6 e 7. Il passo 9 chiama la proiezione e basta. La proiezione non legge manifesti né
lockfile: legge solo i fatti dei produttori. La collocazione segue la scelta B del §8.5: nessun file nuovo accanto a
`premap.json` e `technologies.json`; il contratto qui sotto è la sezione `inventory` del rapporto v2 (§9.8), salvata
con i digest dei record d'ingresso, ed è ciò che il ricontrollo legge (PRB-38). Un file separato entra solo se un
consumatore concreto lo chiede (§8.15).

```json
{
  "schema": "daodan/dependencies/v1",
  "generated_at": "2026-12-13T09:13:02Z",
  "inputs_digest": "sha256:…",
  "registry_digest": "sha256:…",
  "producers": [
    {"analyzer": "premap/cargo", "step": 4, "ecosystems": ["crates"], "levels": ["locked"], "state": "ready"},
    {"analyzer": "kiri/npm-installed", "step": "kiri", "ecosystems": ["npm"], "levels": ["installed"], "state": "ready"},
    {"analyzer": "indexer/scip-java", "step": 6, "ecosystems": ["maven"], "levels": ["referenced"],
     "state": "failed", "reason_code": "evidence_not_collected", "detail": "closed for memory (container.shape 4 GiB)"}
  ],
  "components": [
    {
      "component_id": "sha256:7a0d…",
      "ecosystem": "npm",
      "purl": "pkg:npm/lodash@4.17.20",
      "package_key": "pkg:npm/lodash",
      "name": "lodash", "name_key": "lodash", "version": "4.17.20",
      "origin": {"raw": "https://registry.npmjs.org/lodash/-/lodash-4.17.20.tgz", "canonical": "registry", "allowed": true},
      "environment": "project-restored:web",
      "location": "node_modules/lodash",
      "versions": {
        "declared": [{"text": "^4.17.0", "dialect": "npm", "site": "web/package.json"}],
        "requested": [],
        "resolved": null,
        "locked": {"version": "4.17.20", "lock_file": "web/package-lock.json"},
        "installed": {"version": "4.17.20", "location": "node_modules/lodash", "observed_at": "2026-12-13T09:10:31Z"},
        "registry_available": [{"tag": "latest", "version": "4.17.21", "observed_at": "2026-12-13T09:10:31Z"}]
      },
      "usage": {"static": true, "runtime": null, "reported_version": null},
      "compare": {"version": "4.17.20", "kind": "installed", "quality": "high", "conflicts": []},
      "scope": ["runtime"],
      "direct": true,
      "evidence": [
        {"kind": "declared", "producer": {"step": 3, "analyzer": "premap/renovate"}, "site": {"file": "web/package.json"}, "quality": "low"},
        {"kind": "locked", "producer": {"step": 4, "analyzer": "premap/npm-lock"}, "site": {"file": "web/package-lock.json"}, "quality": "high"},
        {"kind": "installed", "producer": {"step": "kiri", "analyzer": "kiri/npm-installed"}, "site": {"location": "node_modules/lodash"}, "quality": "high"},
        {"kind": "referenced", "producer": {"step": 6, "analyzer": "indexer/scip-typescript"}, "site": {"file": "web/src/util.ts"}, "quality": "low"}
      ],
      "children": []
    }
  ],
  "mentions": [
    {"name": "ffmpeg", "site": {"file": "tools/thumbs.py", "line": 41}, "producer": {"step": 6}, "reason": "process_call"}
  ],
  "unowned": [
    {"manager": "nix", "count": 3, "reason_code": "no_producer", "site": "flake.lock"},
    {"manager": "helmv3", "count": 2, "reason_code": "manager_not_mapped", "site": "deploy/Chart.yaml"}
  ]
}
```

Invarianti, ciascuno con un test nel nucleo:

1. `compare.version` è uguale alla versione del PURL. `compare` è `null` se e solo se il componente non ha una
   release confrontabile; il passo 9 gli dà allora `unresolved_version`.
2. `compare.kind` ∈ `installed`, `locked`, `resolved`. Mai `declared`, `requested`, `referenced`, `observed` o
   `available` (§9.4).
3. Ogni evidenza `installed`, `distributed` e `observed` ha `environment`. Ogni `installed` e `distributed` ha
   `location`.
4. `producers[]` elenca ogni produttore eseguito, non eseguito o fallito, con i livelli di evidenza che avrebbe dato.
   È il riepilogo che manca oggi (PRB-49) e la fonte di `evidence_not_collected`. La causa memoria arriva dal
   launcher con la stessa forma.
5. `unowned[]` elenca i gestori visti senza produttore, per esempio i manager di Renovate non mappati, che oggi
   spariscono senza lacuna (`daodan/core/premap/renovate.py:1104-1124`, PRB-17). Restano visibili come
   `unsupported_ecosystem`.
6. La sezione non contiene percorsi assoluti, chiavi interne del registro o riferimenti a `technologies.json`. Il
   ricontrollo (§9.7) deve funzionare anche se la cartella del progetto non esiste più.

### 9.4 Le nove nozioni di versione, come campi distinti

La tabella completa, con i campi di oggi e i passi proprietari, è nell'Appendice A.4. Qui ci sono il tipo dei campi e
la regola di confronto.

| # | Nozione | Campo | Tipo | Passo proprietario | Nel verdetto |
|---|---|---|---|---|---|
| 1 | Dichiarata | `versions.declared[]` | `{text, dialect, site}` | passi 3-4 | no. Candidati di `unresolved_version` |
| 2 | Richiesta (minimo, pin, override, toolchain) | `versions.requested[]` | `{text, role, dialect, site}` | passi 3-4, Kiri | no. Le toolchain servono solo per i cicli di vita |
| 3 | Risolta senza lock | `versions.resolved` | `{version, observed_at}` | passo 4, Kiri | sì, marcata «alla data della risoluzione» |
| 4 | Bloccata | `versions.locked` | `{version, lock_file}` | passi 3-4 | sì |
| 5 | Installata | `versions.installed` | `{version, location, observed_at}` (l'ambiente è quello del componente) | Kiri, passo 6 (`installed_packages` di scip-python) | sì, con precedenza |
| 6 | Effettivamente usata | `usage` | `{static, runtime, reported_version}`. `reported_version` è solo testo dell'evidenza | passi 6 e 7 | **mai** (D6). Priorità e presentazione |
| 7 | Disponibile nel registro | `versions.registry_available[]` | `{tag, version, observed_at}` | Kiri (il passo 9 non interroga registri) | no |
| 8 | Colpita da avviso | `findings[].affected` (rapporto) | `{range_type, events, versions}`, più `vers` solo per l'export | catalogo | verdetto |
| 9 | Correzione disponibile | `findings[].fix` (rapporto) | `{boundary, nearest, all, confirmed_available}` | catalogo, con conferma dal campo 7 | consiglio |

**Precedenza per `compare`.**

```text
compare = primo presente fra  installed  >  locked  >  resolved
mai: declared, requested (qualunque role), usage, registry_available
nessuno presente  ->  compare = null  ->  stato unresolved_version (§9.6)
```

- Il confronto si fa per componente, e il componente è già una sola release in un solo ambiente e posizione (§9.1).
  La precedenza decide quale evidenza ha portato quella release. Fra due release candidate non sceglie mai.
- Un lock e un'installazione nella stessa radice con release diverse danno un solo componente, quello installato.
  La release bloccata va in `compare.conflicts` con `installed_differs`. Una dichiarazione che la release
  selezionata non soddisfa dà `lock_stale`. Una versione SCIP affidabile e diversa dà `used_differs`, che non cambia
  il verdetto. Gli altri casi (`fresh_resolution`, `multiple_candidates`, `floating_tag`, `incomparable_schemes`) e
  il modo in cui il rapporto li mostra sono nella tabella dei conflitti dell'Appendice A.4.
- Lo schema di ogni release è quello del registro (`Ecosystem.scheme`), salvo dove l'ecosistema lo lega al pacchetto
  (vcpkg): lì lo scrive il produttore. Il confronto passa solo da `daodan/core/versions.py`.

### 9.5 Grafo degli alias degli avvisi

- **Nodi**: identificativi degli avvisi (`GHSA-…`, `PYSEC-…`, `CVE-…`, `MAL-…`, `GO-…`, `RUSTSEC-…`, `DEBIAN-CVE-…`,
  `UBUNTU-CVE-…`, `USN-…`, `RHSA-…`, `RHBA-…`, `RHEA-…`, `JLSEC-…`, `EEF-…`).
- **Archi `alias`**: simmetrici e transitivi (schema OSV 1.9.3). Un gruppo è una componente connessa, calcolata con
  `strongly_connected_components` di `daodan/core/graph_algorithms.py:61` sul grafo reso simmetrico, come già fa
  `daodan/security/matching.py:87-108`.
- **Archi `upstream`**: transitivi ma non simmetrici. Non entrano nel gruppo. Servono all'arricchimento: «a monte:
  CVE-2024-6387» per i record delle distribuzioni e per i 2810 JLSEC sui pacchetti `_jll`. Servono anche a collegare
  KEV ed EPSS, che sono indicizzati per CVE, a un avviso che cita il CVE solo come `upstream` (PRB-05).
- **Archi `related`**: solo informativi. Non fondono e non arricchiscono.
- **Primario del gruppo**: segue `primary_rank`, dichiarato nel registro per ecosistema. Prima l'avviso
  dell'ecosistema del componente (GHSA, PYSEC, RUSTSEC, GO, MAL, avviso della distribuzione), poi CVE, poi il resto.
  A parità vale l'ordine lessicografico. Oggi vince il primo CVE e poi il primo GHSA
  (`daodan/security/matching.py:106-107`): il cambio va scritto nell'ADR del rapporto v2.
- **Ritiri**: un record con `withdrawn` esce dal gruppo ma resta nel catalogo, per il diff (§9.7). Se il ritirato era
  il primario, il gruppo prende il successivo in `primary_rank`.
- **Diff**: il primario può cambiare quando un'edizione aggiunge un alias. Per questo due finding si considerano lo
  stesso se hanno lo stesso `component_id` e almeno un id del gruppo in comune. Il `finding_id`
  (`component_id#primario`) resta la chiave di visualizzazione.
- **Gravità e correzioni**: `severity[]` è l'unione dei vettori dei membri, con la fonte di ciascuno. `fix.all` è
  l'unione dei confini `fixed` degli intervalli che contengono la release.
- **Persistenza**: tabella `aliases` (§9.9). Il gruppo si calcola al momento del confronto e solo sugli avvisi che
  colpiscono il componente, quindi il grafo resta piccolo.

### 9.6 Stati di copertura per componente

Ogni componente ha **un solo** stato, deciso con una procedura in due fasi. Prima si verificano le precondizioni, nel
primo ordine che fallisce. Poi si legge l'esito del confronto. Le tre precondizioni di `checked` sono quelle del
§7.13. Un record illeggibile non è una quarta precondizione: è un esito del confronto e dà `possible`. I `reason_code`
sono quelli del vocabolario del §5.0.

```text
# Fase 1: precondizioni, in quest'ordine
se scope ∈ {stdlib, daodan-infrastructure, external-service} o environment = kiri:* o fuori ambito  -> excluded
se ecosistema senza feed, senza schema di versione o senza tipo PURL                                -> unsupported_ecosystem
se origine non consentita, o ambiente non provato                                                   -> unsupported_source      (precondizione 1)
se compare = null, oppure versione non valida nello schema                                          -> unresolved_version      (precondizione 2)
se catalogo assente o feed (ecosistema, release) missing                                            -> unavailable
# Fase 2: esito, sui record di (feed, release, name_key)
se almeno un record colpisce la release                         -> affected      (anche con feed stale: un record presente è una prova)
altrimenti, se almeno un record non è confrontabile per lei     -> possible
altrimenti, se il feed è stale                                  -> stale         (precondizione 3 non soddisfatta)
altrimenti                                                      -> checked
```

| Stato | Condizione esatta | `reason_code` | Può dire «pulito»? |
|---|---|---|---|
| `checked` | ecosistema abilitato (feed e `versions.supports(scheme)`). Origine canonica nell'elenco consentito e `identity_basis` ∈ `package_manager`, `lockfile`, `package_db`, `sbom_bound`. `compare.kind` ∈ `installed`, `locked`, `resolved`, con versione valida. Feed della release `ready` (età ≤ `STALE` = 86.400 s, `daodan/security/catalog.py:19`) con le sue fonti accettate. Nessun record colpisce la release e nessun record è non confrontabile per lei | — | sì, per quell'edizione |
| `affected` | almeno un finding, di vulnerabilità o di malware. Gli avvisi informativi vanno in `notices` e non rendono `affected` | — (`feed_stale` accanto, se il feed è vecchio) | no |
| `possible` | precondizioni soddisfatte, nessun finding, almeno un record che non si può valutare per questa release | `uncomparable_record`, `incomparable_schemes`, `range_type_ignored` | no |
| `stale` | precondizioni 1 e 2 soddisfatte, feed `stale`, nessun finding | `feed_stale`, `feed_degraded` | no |
| `unresolved_version` | nessuna release confrontabile | `declared_only`, `minimum_only`, `floating_tag`, `version_unresolved` (testo non valido nello schema), `unsupported_dialect`, `multiple_candidates`, `observed_identity_unresolved`, `reference_version_unreliable` | no. Porta `candidates[]`: gli avvisi i cui intervalli intersecano la richiesta, con `malware` in evidenza (PRB-09) |
| `unsupported_source` | origine fuori dall'elenco consentito, o identità o ambiente non provati | `git_source`, `path_source`, `private_registry`, `unknown_origin`, `environment_unknown`, `release_unknown`, `binary_without_source` | no |
| `unsupported_ecosystem` | ecosistema senza feed, senza adattatore di versione o senza tipo PURL | `no_feed` (con `source_available` nel dettaglio), `no_version_scheme`, `no_purl_type` | no |
| `unavailable` | catalogo assente o feed dell'ecosistema mai scaricato | `catalog_missing`, `feed_missing` | no |
| `excluded` | componente che non è del progetto o che l'ambito esclude | `stdlib`, `daodan_infrastructure`, `analysis_environment` (`kiri:*`), `external_service`, `out_of_scope` | non applicabile. Si mostra a parte |

- Lo stato `version_unavailable` dell'Appendice B.3, per un servizio esterno, è qui `excluded` con `external_service`.
  Così non nasce un decimo stato.
- `possible` e `unresolved_version` non si sovrappongono più. Il primo riguarda il record, il secondo il componente.
  I candidati di una richiesta sono un attributo di `unresolved_version`, non uno stato.
- `affected` vince su `stale` per la stessa ragione di D1: un record presente è una prova positiva, qualunque sia
  l'età del feed. Il contrario non vale: un feed vecchio senza record non prova nulla.
- **Riassunto del rapporto.** Si conta per ecosistema presente e per ambiente. Lo stato del rapporto è `ready` solo se
  ogni componente degli ambienti del progetto è `checked`, `affected` o `excluded` e ogni feed degli ecosistemi
  presenti è `ready`. È `unavailable` se il catalogo manca. Altrimenti è `partial`, con il `reason_code` più
  frequente. Gli `unsupported_*` si contano sempre e restano visibili. L'arricchimento (KEV, EPSS, cicli) ha uno
  stato suo e non rende `partial` il verdetto sulle vulnerabilità (PRB-40).

### 9.7 Ricontrollo di un inventario salvato con una nuova edizione

Lo scopo è rispondere a «questo inventario, con i dati di oggi, è ancora pulito?» senza rifare l'analisi, senza aprire
il progetto e senza rete verso le fonti.

1. **Che cosa si salva.** L'inventario (§9.3) con `inputs_digest` e `registry_digest`. Il rapporto v2 con
   `inventory.digest`, `catalog.issued`, `catalog.digest` e `engine`: versione di Daodan, versione del matcher e
   schemi di versione usati. Senza `engine` un cambio di `daodan/core/versions.py` sembrerebbe un cambio dei dati.
2. **Quando parte.** Dopo `sync`, `watch` o `update`, quando arriva un'edizione con `issued` maggiore di quella del
   rapporto, oppure a mano con `daodan security scan --recheck` (proposta, §13.3).
3. **Che cosa legge.** Solo l'inventario salvato e il catalogo locale, in una transazione di lettura (WAL). Non legge
   `technologies.json`, `premap.json` né file del progetto. È la differenza con `snapshot`, che oggi chiede
   `technologies` fresco (`daodan/security/scan.py:229-230`, PRB-38).
4. **Che cosa ricalcola.** Lo stato di ogni componente (§9.6) e i gruppi di alias (§9.5), con il registro della
   versione di Daodan installata. Se il registro ha abilitato un ecosistema dopo l'analisi, i componenti
   `unsupported_ecosystem` che avevano già release e origine diventano confrontabili. Per questo i produttori
   registrano anche gli ecosistemi non ancora coperti.
5. **Che cosa scrive.** Un rapporto v2 con `origin: "recheck"`, lo stesso `inventory.digest` e la nuova edizione.
   Non sostituisce il verdetto salvato del passo (`origin: "saved"`). Il nome del file va fissato nell'ADR del
   ricontrollo (§14).
6. **Diff.** Il confronto con il rapporto precedente classifica ogni finding:

| Esito | Condizione | Notifica |
|---|---|---|
| `new` | gruppo assente prima (nessun id in comune, §9.5) | sì: notifica della shell nell'App, codice d'uscita nella CLI |
| `resolved` | gruppo presente prima e assente ora: avviso ritirato, intervallo corretto o release uscita dal componente | no, visibile nel diff |
| `changed` | stesso gruppo con primario, gravità, KEV o correzione diversi | solo se entra in KEV |
| `unchanged` | stesso gruppo, stessi dati | no |

7. **Inventari vecchi.** Un `security.json` v1 non ha un inventario neutro. I suoi `components` si possono leggere con
   un adattatore che dà `inventory.schema = "daodan/security/v1#components"` e `origin.canonical = "unknown"`
   (`unknown_origin`) per gli ecosistemi senza garanzia d'origine (crates, PyPI). npm conserva l'origine pubblica,
   perché il produttore esclude già i tarball non pubblici (`daodan/core/premap/npm_lock.py:117-120`). Lo stesso
   adattatore produce l'export per il benchmark B2 di parità con osv-scanner (D10). Così B2 gira in Fase 2 senza
   aspettare il contratto `daodan/dependencies/v1`.

### 9.8 Schema del rapporto `daodan/security/v2`

Una sola busta per ogni stato, compreso `unavailable`. Il contratto è validato da un JSON Schema
(`schemas/security-v2.schema.json`, percorso proposto; task T-57). Lo leggono App, MCP e CLI, e lo stesso schema fa da gate di
freschezza dell'App (`daodan/core/snapshot.py:1406-1408` usa oggi un controllo proprio).

```json
{
  "schema": "daodan/security/v2",
  "run_id": "01JF…",
  "origin": "saved",
  "generated_at": "2026-12-13T09:14:10Z",
  "state": "partial",
  "reason_code": "feed_stale",
  "engine": {"daodan": "0.x.y", "matcher": 2, "schemes": {"npm": "node-semver==0.9.2", "pypi": "packaging==26.3"}},
  "inventory": {"schema": "daodan/dependencies/v1", "digest": "sha256:…", "generated_at": "2026-12-13T09:13:02Z",
                "registry_digest": "sha256:…"},
  "catalog": {"issued": "2026-12-13T08:00:00Z", "digest": "sha256:…", "format": 2, "key_id": "ed25519:…",
              "feeds": {"osv:npm": {"state": "ready", "modified_max": "2026-12-13T07:58:11Z", "rejected": 0},
                        "osv:crates.io": {"state": "stale", "age_seconds": 93211, "rejected": 2}},
              "enrichment": {"kev": {"state": "ready", "catalog_version": "2026.12.11"},
                             "epss": {"state": "ready", "model_version": "v2026.06.15", "score_date": "2026-12-13T12:00:20Z"}}},
  "evidence": {"declared": "ready", "locked": "ready", "resolved": "not_run", "installed": "ready",
               "referenced": "failed", "observed": "not_run"},
  "coverage": {
    "by_ecosystem": {"npm": {"checked": 812, "affected": 3, "unresolved_version": 4, "unsupported_source": 2},
                     "crates": {"stale": 60, "affected": 1},
                     "maven": {"unsupported_ecosystem": 140}},
    "by_environment": {"project-restored:web": {"checked": 812, "affected": 3},
                       "kiri:sha256:…": {"excluded": 37}}
  },
  "components": [
    {"component_id": "sha256:7a0d…", "purl": "pkg:npm/lodash@4.17.20", "ecosystem": "npm",
     "environment": "project-restored:web", "location": "node_modules/lodash",
     "compare": {"version": "4.17.20", "kind": "installed", "quality": "high", "conflicts": []},
     "coverage": "affected", "reason_code": null, "scope": ["runtime"], "direct": true,
     "usage": {"static": true, "runtime": null},
     "candidates": [],
     "evidence_summary": [{"kind": "installed", "analyzer": "kiri/npm-installed", "quality": "high"}]}
  ],
  "findings": [
    {"finding_id": "sha256:7a0d…#GHSA-35jh-r3h4-6jhm", "component_id": "sha256:7a0d…",
     "advisory": {"primary": "GHSA-35jh-r3h4-6jhm", "group": ["GHSA-35jh-r3h4-6jhm", "CVE-2021-23337"],
                  "upstream": [], "kind": "vulnerability", "review_status": null, "withdrawn": null,
                  "severity": [{"type": "CVSS_V3", "score": "CVSS:3.1/AV:N/…", "source": "GHSA"}],
                  "url": "https://osv.dev/vulnerability/GHSA-35jh-r3h4-6jhm", "source": "GHSA", "license": "CC-BY-4.0"},
     "version": "4.17.20", "match": "range",
     "affected": {"range_type": "SEMVER", "events": [{"introduced": "0"}, {"fixed": "4.17.21"}], "versions": []},
     "fix": {"boundary": "4.17.21", "nearest": "4.17.21", "all": ["4.17.21"], "confirmed_available": true},
     "kev": null,
     "epss": {"score": 0.0123, "percentile": 0.71, "score_date": "2026-12-13", "model_version": "v2026.06.15"},
     "decision": null}
  ],
  "notices": [
    {"kind": "unmaintained", "advisory": "RUSTSEC-…", "component_id": "sha256:…"},
    {"kind": "end_of_life", "component_id": "sha256:…", "cycle": "18", "eol": "2025-04-30", "source": "endoflife.date"}
  ],
  "registry": [
    {"component_id": "sha256:7a0d…", "tag": "latest", "available": "4.17.21", "observed_at": "2026-12-13T09:10:31Z", "finding_ids": []}
  ],
  "mentions": [{"name": "ffmpeg", "site": {"file": "tools/thumbs.py", "line": 41}, "reason": "process_call"}],
  "gaps": [
    {"reason_code": "dependency_check_unavailable", "detail": "feed_stale", "where": "kiri:crates/api", "step": "kiri"},
    {"reason_code": "evidence_not_collected", "where": "indexer/scip-java", "step": 6}
  ],
  "attribution": [{"source": "GHSA", "license": "CC-BY-4.0", "url": "https://github.com/advisories", "notice": null}]
}
```

- `kev`, quando presente, porta `{date_added, due_date, known_ransomware_campaign_use}`. `epss` porta
  `model_version` e `score_date`: un cambio di modello (v4 → v5 il 2026-06-15) sposta i punteggi, e la persona deve
  vederlo (r2 P3-1, P3-2).
- `advisory.kind` ∈ `vulnerability`, `malware`. Gli avvisi informativi RustSec (272 `unmaintained`, 244 `unsound`,
  7 `notice`, ritirati esclusi) e la fine del supporto vanno in `notices`. Non sono finding e non rendono
  `affected` (PRB-01).
- `review_status` vale `unreviewed` per i record Go `UNREVIEWED` (3.605). L'assenza vale `reviewed`, come dice la
  documentazione Go.
- `gaps` raccoglie anche le lacune del controllo preventivo di Kiri (D1), con `step: "kiri"` e la radice. Una radice
  non ripristinata per un record malevolo compare come `malicious_dependency_refused` con il link al record.
- `decision` è `null` finché la persona non registra una decisione su quel finding. Il registro delle decisioni è un
  lavoro futuro, fuori da questo contratto.

**Export.** CycloneDX 1.7 (ECMA-424 2ª edizione, dicembre 2025): `bom-ref` uguale a `component_id`, `purl` con i
qualificatori d'origine, `vulnerabilities[].analysis.state = "in_triage"` per ogni finding (D2). Si scrive
`not_affected`, con la sua `justification`, solo quando `decision` contiene una decisione esplicita registrata dalla
persona. Non si deduce mai dalla mancanza d'uso, dalla raggiungibilità o da uno stato `possible`. SARIF 2.1.0 per la
CI, e CSV.

**Migrazione da v1.**

| v1 (`daodan/security/scan.py:165-176`) | v2 |
|---|---|
| `checked` (contatore globale) | `coverage.by_ecosystem[*].checked` |
| `components` con id per indice (`viewer/app/security.ts:91`) | `components` con `component_id` stabile (§9.1) |
| `components[].state` (`checked`, `stale_feed`, `missing_feed`, `uncomparable_advisories`, `unsupported_ecosystem`, `unresolved_version`) | `coverage`: `checked`, `stale`, `unavailable` con `feed_missing`, `possible` con `uncomparable_record`, `unsupported_ecosystem`, `unresolved_version` |
| `coverage`, `coverage_gaps`, `gaps` (contatori con nomi liberi) | `coverage` per ecosistema e ambiente; `gaps[]` con `reason_code` del §5.0 |
| `state` più `reason` testuale | `state` più `reason_code` enumerato |
| `inputs_digest`, `premap_digest` | `inventory.digest`, `inventory.registry_digest` |
| `feeds` (tutte le fonti nello stesso stato) | `catalog.feeds` per gli avvisi, `catalog.enrichment` per KEV, EPSS e cicli |
| `attribution` (`catalog.SOURCES` intero) | `attribution` solo per le fonti usate, con la notice |
| `findings[].sources[id].fixed`, `findings[].id` (primario: il primo CVE) | `findings[].fix`, `findings[].advisory.primary` con `primary_rank` (§9.5) |
| `findings[].malware` | `findings[].advisory.kind = "malware"` |
| `tags` | `registry[]` (versione disponibile, informazione) |
| `releases` | `notices[]` con `kind: "end_of_life"` |
| `unresolved[]` con `candidates` | `components[]` con `coverage = unresolved_version` e `candidates[]` |
| — | `run_id`, `origin`, `generated_at`, `engine`, `catalog.issued`/`digest`/`key_id`, `evidence`, `mentions`, `notices` |

Per una release App e MCP leggono v1 e v2, con un adattatore in lettura v1 → v2. L'adattatore ricava `component_id`
da `purl` ed `environment`, senza origine e posizione, e marca il rapporto `legacy`. `_unavailable`
(`daodan/security/scan.py:174-176`) produce una busta v2 completa: `state: "unavailable"`, `reason_code`, array
vuoti.

### 9.9 Schema SQLite del catalogo v2

Il catalogo è una cache ricostruibile: `PRAGMA user_version` dà la versione dello schema, `catalog_format` nel
manifesto dà il formato dell'edizione, `issued` dà l'edizione. Le chiavi primarie sono esplicite ovunque. Un record
OSV si salva una volta in `advisories` e si collega una volta per ogni voce `affected` di ogni feed: lo stesso GHSA in
npm e in Maven è una riga in `advisories` e due righe in `affected`. Oggi lo schema è `feeds`, `records(feed, name,
payload)` senza chiave primaria e `replica`, senza `user_version` (`daodan/security/catalog.py:20-29`, PRB-37).

```sql
PRAGMA user_version = 2;            -- versione dello schema; migrazioni come funzioni numerate in catalog.py
PRAGMA journal_mode = WAL;
PRAGMA trusted_schema = OFF;        -- come oggi (catalog.py:50)

CREATE TABLE feeds (
  feed           TEXT PRIMARY KEY,           -- 'osv:npm', 'osv:Debian:12', 'osv:Ubuntu:24.04:LTS', 'kev', 'epss', 'cycles'
  ecosystem      TEXT,                       -- chiave del registro; NULL per l'arricchimento
  osv_release    TEXT,                       -- '12', '24.04:LTS', 'v3.22'; NULL se l'ecosistema non ha release
  kind           TEXT NOT NULL CHECK (kind IN ('advisories','enrichment','cycles')),
  etag           TEXT,                       -- ultimo ETag applicato con successo
  failed_etag    TEXT,                       -- ETag dell'ultimo tentativo fallito: un 304 non nasconde un feed rotto
  cursor         TEXT,                       -- 'modified' massimo applicato da <ECO>/modified_id.csv
  source_version TEXT,                       -- KEV catalogVersion, EPSS model_version
  source_date    TEXT,                       -- KEV dateReleased, EPSS score_date
  checked        INTEGER, updated INTEGER, reconciled INTEGER,
  count          INTEGER NOT NULL DEFAULT 0,
  rejected       INTEGER NOT NULL DEFAULT 0,
  state          TEXT NOT NULL CHECK (state IN ('ready','stale','failed','missing')),
  error          TEXT,
  license_class  TEXT NOT NULL CHECK (license_class IN
                 ('redistribute','redistribute_share_alike','redistribute_with_notice','local_only','excluded'))
);

CREATE TABLE advisories (
  id            TEXT PRIMARY KEY,            -- 'GHSA-…', 'MAL-…', 'GO-…', 'DEBIAN-CVE-…'
  source        TEXT NOT NULL,               -- prefisso, validato sul pattern dell'id dello schema OSV e sull'elenco del registro
  kind          TEXT NOT NULL CHECK (kind IN ('vulnerability','malware','informational')),
  modified      TEXT NOT NULL,
  published     TEXT,
  withdrawn     TEXT,                        -- i ritirati restano, per il diff e per il ricontrollo
  review_status TEXT CHECK (review_status IN ('reviewed','unreviewed')),  -- Go: assenza = reviewed
  summary       TEXT,
  severity      TEXT,                        -- JSON: severity[] OSV (tipo e vettore); database_specific.severity solo come secondario
  license       TEXT NOT NULL,
  record_digest TEXT NOT NULL                -- sha256 del record originale: deduplicazione e prova d'integrità
);

CREATE TABLE affected (
  advisory_id        TEXT NOT NULL REFERENCES advisories(id) ON DELETE CASCADE,
  feed               TEXT NOT NULL REFERENCES feeds(feed),
  ordinal            INTEGER NOT NULL,       -- indice della voce in affected[] del record
  name_key           TEXT NOT NULL,          -- nome normalizzato dal registro; per le distribuzioni il pacchetto sorgente
  purl               TEXT,                   -- con i qualificatori dell'avviso (uuid Julia, repository Drupal)
  versions           TEXT NOT NULL DEFAULT '[]',   -- JSON: affected[].versions
  ranges             TEXT NOT NULL DEFAULT '[]',   -- JSON: ranges SEMVER/ECOSYSTEM/GIT con tutti gli eventi, compreso limit
  custom_ranges      TEXT,                   -- JSON: Go ecosystem_specific.custom_ranges (662 record), valutati con lo schema golang
  last_known_affected TEXT,                  -- GHSA database_specific.last_known_affected_version_range (0 occorrenze nei dump misurati)
  informational      TEXT CHECK (informational IN ('unmaintained','unsound','notice')),  -- RustSec affected[].database_specific.informational
  range_forms        TEXT NOT NULL,          -- es. 'ECOSYSTEM', 'SEMVER+GIT': conta le forme ignorate senza riaprire il JSON
  ecosystem_specific TEXT,                   -- JSON: Go imports e simboli, RustSec affects, Debian urgency
  PRIMARY KEY (advisory_id, feed, ordinal)
);
CREATE INDEX affected_lookup ON affected(feed, name_key);

CREATE TABLE aliases (
  advisory_id TEXT NOT NULL REFERENCES advisories(id) ON DELETE CASCADE,
  other_id    TEXT NOT NULL,                 -- può non essere nel catalogo (un CVE senza record OSV)
  relation    TEXT NOT NULL CHECK (relation IN ('alias','upstream','related')),
  PRIMARY KEY (advisory_id, other_id, relation)
);
CREATE INDEX aliases_reverse ON aliases(other_id, relation);

CREATE TABLE rejected (
  feed        TEXT NOT NULL REFERENCES feeds(feed),
  record_name TEXT NOT NULL,                 -- nome del file nell'archivio, perché l'id può essere illeggibile
  reason      TEXT NOT NULL,                 -- 'schema', 'id_mismatch', 'ecosystem_mismatch', 'prefix', 'size'
  seen        INTEGER NOT NULL,
  PRIMARY KEY (feed, record_name)
);

CREATE TABLE kev (
  cve                            TEXT PRIMARY KEY,
  date_added                     TEXT NOT NULL,
  due_date                       TEXT,
  known_ransomware_campaign_use  TEXT        -- 'Known' | 'Unknown', come nel catalogo CISA
);

CREATE TABLE epss (
  cve        TEXT PRIMARY KEY,
  score      REAL NOT NULL,
  percentile REAL NOT NULL                   -- model_version e score_date sono in feeds (una sola intestazione per file)
);

CREATE TABLE cycles (
  identifier TEXT NOT NULL,                  -- PURL senza versione ('pkg:generic/node') oppure CPE ('cpe:2.3:o:debian:debian_linux')
  cycle      TEXT NOT NULL,
  payload    TEXT NOT NULL,                  -- JSON: eol, latest, lts, support
  PRIMARY KEY (identifier, cycle)
);

CREATE TABLE replica (
  id         INTEGER PRIMARY KEY CHECK (id = 1),
  public_key TEXT NOT NULL,
  key_id     TEXT NOT NULL,                  -- per la rotazione della chiave (protocollo non accertato oggi)
  issued     INTEGER NOT NULL,               -- anti-rollback
  format     INTEGER NOT NULL
);
```

- **Record per ecosistema.** La chiave di ricerca è `(feed, name_key)`, e il feed contiene già la release
  (`osv:Debian:12`). Il matcher non confronta più l'ecosistema per stringa esatta (PRB-04). Per Debian, Ubuntu e
  Alpine `name_key` è il pacchetto sorgente, e il componente arriva con `source_package` (§9.1).
- **Go `custom_ranges`.** Si conservano a parte e si valutano con lo stesso pseudocodice OSV e con lo schema `golang`
  di `daodan/core/versions.py` (pseudo-versioni). Finché lo schema non esiste, un record che ha solo
  `custom_ranges` per una release dà `possible` con `range_type_ignored`, mai un silenzio. Il formato preciso del
  campo va letto nel sorgente ufficiale di `golang.org/x/vuln` (non accertato).
- **`last_known_affected_version_range`.** GitHub lo dichiara «intended for internal use only» e dice che il campo
  «may appear in addition to or in place of OSV affected range events». Si conserva ma non decide un verdetto
  certo: un record che ha solo questo campo dà `possible` con `uncomparable_record`.
- **Tipo informativo.** `advisories.kind = 'informational'` quando ogni voce di `affected` ha `informational`
  valorizzato. Il matcher li tratta come `notices`. Il controllo preventivo legge solo `kind = 'malware'`.
- **Arricchimento.** KEV ed EPSS hanno tabelle con colonne esplicite, non più un payload generico. I cicli si
  indicizzano per PURL **o** per CPE, così la fine del supporto di Debian, che endoflife.date identifica solo per
  CPE, ha un posto (PRB-33). Il collegamento a un componente di distribuzione resta compito del registro.
- **Interrogazioni.** Il passo 9 esegue `SELECT … FROM affected JOIN advisories … WHERE feed = ? AND name_key = ?`
  per componente, in una sola transazione di lettura. `refuse()` esegue la stessa interrogazione, con il filtro
  `advisories.kind = 'malware'` applicato dopo il matcher centrale (D1). I gruppi di alias si leggono da `aliases` sui
  soli id colpiti.
- **Migrazione v1 → v2.** Con `user_version` assente o uguale a 1 si crea uno schema v2 vuoto e si fa un `update` o
  un `sync` completo. I payload non si convertono. La tabella `replica` si conserva, per mantenere l'anti-rollback.
  Un client che conosce solo `format` 1 rifiuta un'edizione `format` 2 con una lacuna esplicita (oggi rifiuta già le
  fonti sconosciute, `daodan/security/distribution.py:107`). Che l'host debba pubblicare i due formati per una
  release è una scelta dell'ADR del catalogo. La dimensione del catalogo v2 non è misurata (non accertato).

---

## 10. Diagrammi dei componenti e dei flussi

I diagrammi seguono le decisioni D1 (controllo preventivo), D5 (identità), D6 (uso senza versione) e D8 (servizio
senza inventari). Nessun diagramma mostra il passo 9 che legge file del progetto o interroga una fonte.

### 10.1 Componenti

```mermaid
flowchart LR
  subgraph Produttori["Produttori dei fatti (proprietari, strumenti ufficiali nel container)"]
    P34["Passi 3-4: premap, technologies"]
    K["Kiri: preparazione, installazione, docker_build"]
    P6["Passo 6: indicizzatori SCIP con adattatore simbolo-coordinata"]
    P7["Passo 7: osservatori dinamici"]
  end
  subgraph Nucleo["daodan/core"]
    REG["Registro ecosistemi: identità, schema, feed, prefissi, origini consentite"]
    VER["versions.py e version_schemes"]
    INV["dependency_inventory: proiezione pura"]
  end
  subgraph Security["daodan/security (consumatore)"]
    UPD["Aggiornatore: sources, catalog"]
    CAT[("Catalogo SQLite v2")]
    DIST["Distribuzione: edizione firmata Ed25519"]
    MAT["Matcher OSV centrale"]
    COV["Copertura per componente, ecosistema, ambiente"]
    REP["Rapporto v2 ed export"]
    REF["refuse: controllo preventivo"]
    SVC["Servizio: serve, sync, watch"]
  end
  SUP["Superfici: App, MCP, CLI"]
  SRC["Fonti pubbliche: OSV, KEV, EPSS, endoflife.date"]

  P34 -->|"fatti"| INV
  K -->|"fatti installati, digest"| INV
  P6 -->|"riferimenti, mai versioni"| INV
  P7 -->|"uso, mai versioni"| INV
  REG --> INV
  REG --> UPD
  REG --> MAT
  VER --> MAT
  VER --> K
  INV -->|"daodan/dependencies/v1"| MAT
  SRC --> UPD --> CAT
  CAT --> DIST --> SVC
  SVC -->|"edizione firmata"| CAT
  CAT --> MAT --> COV --> REP --> SUP
  K -->|"coordinate esatte: nome, versione, origine"| REF
  REF --> MAT
  REF -->|"lacuna o rifiuto"| K
```

### 10.2 Sequenza di un passaggio completo di analisi

```mermaid
sequenceDiagram
  autonumber
  participant P as Pipeline
  participant PM as Passi 3-4
  participant KI as Kiri
  participant RF as security.refuse
  participant IX as Passo 6 SCIP
  participant DY as Passo 7 dinamico
  participant DI as dependency_inventory
  participant S9 as Passo 9
  participant CA as Catalogo locale
  P->>PM: analizza manifesti e lock con gli strumenti ufficiali nel container
  PM-->>DI: evidenze declared, requested, locked, resolved
  DI-->>P: inventario v1, prima versione
  P->>KI: prepara le radici di ripristino
  KI->>KI: estrae le release esatte dal lock con lo strumento ufficiale
  KI->>RF: coordinate esatte con origine pubblica verificata
  RF->>CA: record per feed e name_key
  CA-->>RF: record
  RF-->>KI: nessun esito, lacuna o rifiuto
  KI->>KI: ripristina le radici non rifiutate
  KI-->>DI: evidenze installed, distributed, digest delle immagini
  P->>IX: indicizza
  IX-->>DI: evidenze referenced, solo uso
  P->>DY: osserva
  DY-->>DI: evidenze observed, solo uso
  DI-->>P: inventario v1 finale con digest
  P->>S9: CheckDependencies
  S9->>CA: apre l'edizione, legge issued, digest, stato dei feed
  loop per componente
    S9->>S9: precondizioni di copertura
    S9->>CA: affected per feed e name_key
    S9->>S9: matcher OSV con versions.py
  end
  S9->>S9: gruppi di alias, notices, riassunto per ecosistema e ambiente
  S9-->>P: security.json v2 con le lacune di Kiri
```

### 10.3 Sequenza del controllo preventivo in Kiri

Coerente con D1: blocca solo una release già estratta dalla preparazione, con origine pubblica verificata, che il
matcher centrale trova in un record MAL, per qualunque forma di intervallo OSV. Un record presente blocca anche con un
feed vecchio. L'assenza di un record su un feed vecchio o mancante lascia procedere con una lacuna. Le vulnerabilità
ordinarie non bloccano mai e arrivano al rapporto finale.

```mermaid
sequenceDiagram
  autonumber
  participant PR as Preparazione Kiri, es. preparation/node.py
  participant TL as Strumento ufficiale nel container
  participant RF as security.refuse
  participant MA as Matcher centrale
  participant CA as Catalogo locale
  participant RS as Ripristino, es. npm ci
  PR->>TL: legge il lock senza eseguire codice delle dipendenze
  TL-->>PR: release esatte con origine
  PR->>PR: separa le origini non pubbliche, lacuna unsupported_source
  PR->>RF: refuse con ecosistema e coordinate pubbliche
  alt catalogo assente o feed missing
    RF-->>PR: dependency_check_unavailable con catalog_missing o feed_missing
    PR->>RS: procede, fail-open visibile e mai verificato
  else catalogo presente
    RF->>CA: record per feed e name_key
    CA-->>RF: record
    RF->>MA: release contro i record, ogni forma di intervallo
    MA-->>RF: corrispondenze con kind
    alt corrispondenza con un record malware
      RF-->>PR: malicious_dependency_refused con link al record, piu feed_stale se il feed e vecchio
      PR-->>PR: salta il ripristino di quella radice e registra la lacuna
    else nessuna corrispondenza malware e feed stale
      RF-->>PR: dependency_check_unavailable con feed_stale
      PR->>RS: procede con la lacuna
    else record non confrontabile
      RF-->>PR: dependency_check_unavailable con uncomparable_record
      PR->>RS: procede con la lacuna
    else nessuna corrispondenza malware e feed ready
      RF-->>PR: nessuna lacuna
      PR->>RS: procede
    end
  end
  Note over PR,RS: le vulnerabilita ordinarie non bloccano, il passo 9 le riporta
```

### 10.4 Aggiornamento, pubblicazione e sincronizzazione del catalogo

```mermaid
flowchart TD
  T["Timer per feed, intervallo dal registro"] --> M{"modified_id.csv dell'ecosistema più recente del cursore?"}
  M -- no --> T
  M -- sì --> D["Scarica solo i record nuovi, per ID"]
  R["Riconciliazione giornaliera: all.zip con ETag"] --> V
  D --> V["Valida per record: schema, id uguale al file, ecosistema e release, prefisso, dimensione"]
  V -->|"scartati"| X["rejected con il motivo"]
  X --> S{"scarti oltre la soglia?"}
  S -- sì --> F["feed failed e failed_etag: dato precedente marcato stale"]
  S -- no --> A
  V -->|"validi"| A["Transazione per feed in WAL: advisories, affected, aliases"]
  A --> E["Edizione: issued monotono, digest per file, filtro per license_class"]
  F --> E
  E --> G["Firma Ed25519 del manifesto con key_id"]
  G --> W["Bundle su disco indirizzato per digest, manifesto scritto per ultimo"]
  W --> C["Client: sync o watch"]
  C --> K{"firma valida, non scaduto, issued maggiore di replica.issued, format noto?"}
  K -- no --> N["rifiuta e tiene l'edizione precedente, lacuna esplicita"]
  K -- sì --> Q["scarica solo i digest nuovi e applica in transazione"]
  Q --> RC["ricontrolla gli inventari salvati, diff per gruppo di alias"]
  RC --> NT["notifica solo i finding new"]
```

### 10.5 Deployment del servizio autonomo

Il servizio distribuisce soltanto il catalogo firmato. Per default non riceve inventari, manifesti, lockfile o nomi di
progetti (D8). Un'API facoltativa che riceva un SBOM da confrontare è una **decisione aperta**: chiede un ADR proprio
e l'approvazione della persona. Nel diagramma il suo collegamento è tratteggiato e il nodo è marcato come tale.

```mermaid
flowchart LR
  subgraph Internet["Fonti pubbliche"]
    OSV["osv-vulnerabilities su GCS"]
    GH["GitHub: KEV, Homebrew advisory-database"]
    EOL["endoflife.date"]
    EP["FIRST EPSS, local_only"]
  end
  subgraph Org["Rete dell'organizzazione"]
    H["Host centrale: daodan security serve"]
    DB[("Catalogo ed edizioni per digest")]
    KEY["Chiave Ed25519 fuori dall'host, con backup"]
    TLS["Proxy TLS dell'organizzazione"]
    API["API di scansione SBOM: decisione aperta, non decisa"]
  end
  subgraph Client["Computer di chi analizza"]
    C1["Daodan e catalogo locale: il confronto avviene qui"]
    PJ["Progetto e inventario: mai inviati"]
  end
  subgraph Air["Rete isolata"]
    C2["Daodan offline: sync da file"]
  end
  OSV --> H
  GH --> H
  EOL --> H
  H --> DB
  KEY -. "firma" .-> H
  H --> TLS -->|"GET manifesto e file per digest, token con scope read:edition"| C1
  EP --> C1
  PJ --> C1
  DB -. "export su supporto" .-> C2
  C1 -. "nessun invio per default, solo se un ADR futuro lo decide" .-> API
```

### 10.6 Modello dati (ER)

```mermaid
erDiagram
  INVENTORY ||--o{ COMPONENT : contiene
  INVENTORY ||--o{ MENTION : elenca
  INVENTORY ||--o{ PRODUCER_STATE : riassume
  COMPONENT ||--o{ EVIDENCE : "provato da"
  COMPONENT ||--o{ COMPONENT : "figlio distribuito"
  COMPONENT }o--|| ECOSYSTEM : "appartiene a"
  COMPONENT ||--o{ FINDING : "colpito da"
  COMPONENT ||--o{ NOTICE : riceve
  ECOSYSTEM ||--o{ FEED : dichiara
  FEED ||--o{ AFFECTED : contiene
  ADVISORY ||--o{ AFFECTED : colpisce
  ADVISORY ||--o{ ALIAS : relazioni
  FINDING }o--|| ADVISORY : primario
  FINDING }o--o| DECISION : "decisione della persona, futuro"
  ADVISORY }o--o| KEV : "via CVE"
  ADVISORY }o--o| EPSS : "via CVE"
  REPORT ||--o{ FINDING : contiene
  REPORT }o--|| EDITION : "calcolato con"
  REPORT }o--|| INVENTORY : "calcolato su"
  EDITION ||--o{ FEED : fotografa

  COMPONENT {
    string component_id PK
    string purl
    string package_key
    string ecosystem
    string origin
    string environment
    string location
    string compare_version
    string compare_kind
    string coverage
    string reason_code
  }
  EVIDENCE {
    string kind
    string role
    string value
    string producer_step
    string analyzer
    string site
    string environment
    string scope
    string observed_at
    string identity_basis
    string quality
  }
  MENTION {
    string name
    string site
    string producer_step
    string reason
  }
  PRODUCER_STATE {
    string analyzer
    string levels
    string state
    string reason_code
  }
  ECOSYSTEM {
    string key PK
    string purl_type
    string scheme
    string osv
    string allowed_origins
    string primary_rank
  }
  FEED {
    string feed PK
    string osv_release
    string state
    string etag
    string failed_etag
    string cursor
    int rejected
    string license_class
  }
  ADVISORY {
    string id PK
    string source
    string kind
    string modified
    string withdrawn
    string review_status
    string license
  }
  AFFECTED {
    string advisory_id PK
    string feed PK
    int ordinal PK
    string name_key
    string ranges
    string custom_ranges
    string last_known_affected
    string informational
  }
  ALIAS {
    string advisory_id PK
    string other_id PK
    string relation PK
  }
  FINDING {
    string finding_id PK
    string version
    string match
    string fix_nearest
    string review_status
  }
  NOTICE {
    string kind
    string advisory_or_cycle
  }
  KEV {
    string cve PK
    string date_added
    string due_date
    string known_ransomware_campaign_use
  }
  EPSS {
    string cve PK
    float score
    float percentile
  }
  DECISION {
    string finding_id
    string state
    string justification
    string decided_by
  }
  REPORT {
    string run_id PK
    string origin
    string state
    string reason_code
  }
  EDITION {
    int issued PK
    string digest
    int format
    string key_id
  }
  INVENTORY {
    string schema
    string digest PK
    string registry_digest
  }
```

### 10.7 Modello delle prove per i programmi esterni

Il diagramma riassume l'Appendice B: da quale prova nasce un componente, quando una prova resta solo evidenza a monte
e quando diventa una menzione. Le prove che eseguono codice (sondaggio `--version`, `ldd`) girano solo in Kiri o nel
passo 7, mai sull'host, e hanno il test della regola invalicabile.

```mermaid
flowchart TD
  subgraph Prove["Prove, ciascuna dal suo passo proprietario"]
    DB["Database pacchetti: dpkg-query, rpmdb, apk installed. Kiri, docker_build"]
    OWN["Proprietà del file: dpkg-query -S, rpm -qf, apk info --who-owns"]
    ELF["Collegamento ELF: DT_NEEDED, soname. Kiri"]
    MAP["Caricamento a runtime: /proc/pid/maps. Passo 7"]
    NOTE["Nota ELF .note.package"]
    BI["Metadati di build: go version -m, cargo auditable"]
    SB["SBOM con PURL"]
    CL["Classificatore binario, es. Syft"]
    PRB["Sondaggio --version, solo in Kiri o passo 7"]
    NM["Solo un nome: stringa in un comando, nome di servizio"]
  end
  DB --> ID1["Identità di distribuzione: pkg:deb, pkg:rpm, pkg:apk con distro e source_package"]
  OWN --> ID1
  NOTE --> ID1
  ELF -->|"soname, file, proprietà"| OWN
  MAP -->|"percorso, proprietà"| OWN
  BI --> ID2["Componente di linguaggio incorporato: pkg:golang, pkg:cargo"]
  SB --> ID3["Identità dichiarata dall'SBOM: high solo se legato alla revisione"]
  CL --> Q1{"file posseduto da un pacchetto?"}
  PRB --> Q1
  Q1 -- sì --> UP["Solo evidenza upstream_version del componente di distribuzione"]
  Q1 -- no --> ID4["pkg:generic o pkg:github con checksum: al più possible"]
  NM --> MEN["Menzione: visibile, mai confrontata"]
  ID1 --> ENV{"ambiente"}
  ID2 --> ENV
  ID3 --> ENV
  ID4 --> ENV
  ENV -->|"project, project-restored, project-image"| C["Componente del progetto: confronto con gli avvisi dello stesso namespace e della stessa release"]
  ENV -->|"kiri:digest"| KX["Ambiente di analisi: excluded"]
  ENV -->|"sconosciuto"| EU["unsupported_source con environment_unknown"]
  MAP -. "uso: priorità, mai versione" .-> C
```
