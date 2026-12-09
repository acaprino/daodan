# Il formato del file `.daodan`: metainformazioni e contenuti

> **A chi serve:** a chi deve aprire, leggere o controllare un file di progetto `.daodan` senza passare dall'app.  
> **Regole normative:** [`docs/specs/architettura.md`, «File di progetto»](specs/architettura.md#file-di-progetto). Questa pagina le spiega con esempi e non le ripete: identità alla rianalisi, integrità al salvataggio e conflitti si leggono lì.  
> **Fonti nel codice:** lo schema [`daodan/core/project_schema.sql`](../daodan/core/project_schema.sql) (il solo posto dove vive), chi lo legge e lo scrive [`daodan/core/project_file.py`](../daodan/core/project_file.py), le righe di una revisione [`daodan/core/project_rows.py`](../daodan/core/project_rows.py).  
> **Esempi:** tutti presi dal file vero [`examples/linkding/linkding.daodan`](../examples/linkding/linkding.daodan), un caso del corpus di riferimento (vedi [§9](#9-file-dellapp-e-file-del-corpus) per ciò che lo distingue da un file scritto dall'app).

## 1. In breve

Un file `.daodan` è **un database SQLite** che contiene la mappa di un progetto e tutta la sua storia:

- **che cosa è stato analizzato** (repository, commit, impronta dei file) e **da quale Daodan**;
- **la mappa**: nodi, archi, flussi con varianti e passi, ciascuno con le prove nel sorgente e le lacune dichiarate;
- **la storia**: ogni analisi e ogni modifica a mano è una revisione, e lo stato a una revisione passata si rilegge sempre;
- **le scelte della persona** che non sono mappa: le risposte di rete e i comandi.

Che cosa **non** contiene: i sorgenti del progetto, i risultati grezzi dei singoli strumenti (restano nello snapshot della corsa, citato da `analyses.config_json`), i simboli (un simbolo è un oggetto solo dove è estremo di un passo di flusso), la geometria della mappa a schermo.

Dove sta: l'app tiene un file per repository, `project.daodan`, accanto alle cartelle dei suoi commit e mai dentro il checkout (`repository.project_path`), così non viene letto come sorgente e un solo file porta la storia di tutti i commit. Nel corpus di riferimento ogni caso ha il suo `examples/<caso>/<caso>.daodan`.

## 2. Riconoscerlo e aprirlo

Il file ha l'intestazione di SQLite e due numeri che lo identificano:

| Pragma | Valore | Significato |
|---|---|---|
| `application_id` | `0x44414F44` (i byte `DAOD`) | è un file di progetto di Daodan |
| `user_version` | `1` | versione del formato su disco |

```bash
sqlite3 -readonly examples/linkding/linkding.daodan "PRAGMA application_id; PRAGMA user_version;"
```

Risponde `1145130820` (cioè `0x44414F44`) e `1`.

Servono SQLite 3.38 o successivo, con le funzioni JSON: le tabelle sono `STRICT` e molti vincoli usano `json_type`. Fino al primo rilascio il formato ha la sola versione 1 e lo schema cambia sul posto, senza migrazioni: un file scritto da una build precedente si rifiuta con la causa.

Da Python si apre con `project_file.open_project`, che controlla SQLite, identità, versione e che lo schema sia esattamente quello del DDL, accende le chiavi esterne e apre in sola lettura se non si chiede altro:

```python
from contextlib import closing
from daodan.core import project_file, project_rows

with closing(project_file.open_project("examples/linkding/linkding.daodan")) as db:
    rev = project_file.head(db)            # la revisione corrente
    project_file.check(db, rev)            # ProjectError con ogni causa, se lo stato è incoerente
    righe = project_file.state(db)         # gli oggetti attivi alla testa, per object_id
    involucro = project_rows.to_envelope(db)  # la mappa `daodan/visual@1` che l'app mostra
    storia = project_file.history(db)      # le revisioni, con versioni aperte e chiuse ed edit
```

Un file che non è di Daodan, di un'altra versione o con uno schema diverso dà un `ProjectError` che dice quale delle tre cose.

## 3. Le tabelle in una pagina

```text
source_snapshots ──< analyses ──< revisions >── project (una riga: testa)
                                      │
objects ──< versions [from_rev, until_rev)        ← identità stabile e storia
               │
               ├── nodes                          ← la mappa
               ├── edges
               ├── flows ──< variants ──< steps
               │               │            ├──< step_edges        (archi attraversati)
               │               │            └──< step_transitions  (passi successivi)
               │               └──< variant_endpoints (ingressi ed esiti)
               ├── gaps                           ← lacune
               ├── technical_records              ← proposte `identity_match`
               └──< version_evidence >── evidence ← prove

manual_edits ──< conflicts ──< conflict_evidence  ← modifiche a mano
network_answers, commands, command_choice         ← fuori dalle revisioni
```

Le tabelle si dividono in tre gruppi: le **metainformazioni** (§4), l'**identità con la storia** (§5) e i **contenuti** (§6). Le ultime tre tabelle non seguono le revisioni (§8).

Numeri di `linkding.daodan` (1,1 MB), per dare la misura: 1 275 oggetti e altrettante versioni (una sola revisione), di cui 284 nodi, 763 archi, 26 flussi, 26 varianti, 153 passi e 23 lacune; 773 prove.

## 4. Metainformazioni

Quattro tabelle rispondono a «di quale progetto, quali sorgenti, quale analisi, quale revisione».

### 4.1 `project`: il progetto e la sua testa

Una sola riga.

| Colonna | Esempio | Significato |
|---|---|---|
| `project_uuid` | `2dc82a1e-03b5-4607-9746-1c7753bdc682` | identità del progetto: resta la stessa in ogni copia |
| `name` | `linkding` | nome mostrato; l'app usa `<owner>/<repo>` o il nome della cartella |
| `head_rev` | `1` | la revisione corrente |

### 4.2 `source_snapshots`: che cosa è stato analizzato

| Colonna | Esempio | Significato |
|---|---|---|
| `repository_uri` | `https://github.com/sissbruecker/linkding` | da dove vengono i sorgenti |
| `git_commit` | `27b7303baf41bb28babc610ac8eaa486e1ddfab5` | il commit completo |
| `git_committed_at` | `2026-09-13T18:10:47Z` | la sua data; c'è solo con il commit |
| `tree_sha256` | (assente nel caso di riferimento) | impronta dei file davvero analizzati, 64 cifre esadecimali minuscole |
| `inventory_policy` | (assente nel caso di riferimento) | come è stato scelto il perimetro; obbligatoria con l'impronta |

Almeno uno fra `git_commit` e `tree_sha256` c'è sempre. L'app scrive entrambi quando il checkout ha un commit, e in `inventory_policy` mette un oggetto JSON `{"policy": "daodan/inventory@1", "scope": …}`. L'algoritmo dell'impronta è in «Identità e storia» della specifica e in `project_rows.tree_sha256`.

### 4.3 `analyses`: quale Daodan, con quale configurazione

| Colonna | Esempio | Significato |
|---|---|---|
| `source_id` | `1` | lo snapshot analizzato; più analisi possono usare lo stesso |
| `daodan_version` | `reference` | la versione dell'analizzatore (nell'app, la versione del pacchetto) |
| `config_json` | vedi sotto | un oggetto JSON: come è nata l'analisi |
| `started_at` | `2026-12-08T17:22:53+00:00` | istante UTC, RFC 3339 |

Nel caso di riferimento `config_json` dice da dove vengono i dati:

```json
{"case": "linkding",
 "from": ["source.json", "system.json", "graph.json", "commands.json"],
 "made": "2026-12-02",
 "reference": true,
 "state": "draft, not confirmed by the owner",
 "written": "by reading the source at this commit, without running it and without an analysis of Daodan"}
```

In un file dell'app porta invece la corsa e le impronte dei suoi risultati: `run_id`, `snapshot_digest`, `modules_digest`, `cards_digest`.

### 4.4 `revisions`: la storia, una riga per cambiamento

| Colonna | Esempio | Significato |
|---|---|---|
| `rev` | `1` | numero progressivo: vale solo dentro questa copia |
| `revision_uuid` | `065b9836-2627-4272-aa38-b88b1e73764b` | identità della revisione: si confronta fra copie |
| `parent_rev` | (vuoto per la 1) | sempre `rev - 1`: la storia è lineare |
| `analysis_id` | `1` | l'analisi di riferimento; una modifica a mano eredita quella della revisione precedente |
| `kind` | `analysis` | `analysis`, `manual`, `resolution` (un conflitto risolto) o `import` |
| `author` | `reference` | chi l'ha fatta (`daodan` per un'analisi dell'app) |
| `created_at` | `2026-12-08T17:22:53+00:00` | istante UTC |
| `summary` | `prima analisi` | il motivo, in una riga |

Quattro numeri di versione diversi, da non confondere: `user_version` è il formato su disco, `analyses.daodan_version` l'analizzatore, `source_snapshots` la versione dei sorgenti, `revision_uuid` la revisione della mappa.

## 5. Identità e versioni

Ogni cosa della mappa (un nodo, un arco, un flusso, una variante, un passo, una lacuna, un record tecnico) è un **oggetto** con un'identità che non cambia mai, e ha una o più **versioni** nel tempo.

| Tabella | Colonne | Significato |
|---|---|---|
| `objects` | `object_id`, `kind` | l'identità (un UUID) e il tipo: `node`, `edge`, `flow`, `variant`, `step`, `gap`, `record`. Un ID non si riusa e non cambia tipo. |
| `versions` | `version_id`, `object_id`, `from_rev`, `until_rev`, `provenance` | una versione vale nell'intervallo `[from_rev, until_rev)`; `until_rev` vuoto vuol dire «ancora valida». |

Il contenuto di una versione sta nella tabella del suo tipo (`nodes`, `edges`, …), che ha `version_id` come chiave. Le regole sono tre:

- **creare** apre un intervallo;
- **modificare** chiude la versione attiva e ne apre una nuova: si scrivono solo gli oggetti cambiati;
- **eliminare** chiude la versione attiva e non ne apre altre.

Lo stato alla revisione `R` è l'insieme delle versioni con `from_rev <= R AND (until_rev IS NULL OR R < until_rev)`. Questa condizione compare in ogni lettura (§10).

`provenance` dice da dove viene quella versione. È testo libero; i valori che Daodan scrive sono:

| Valore | Quando |
|---|---|
| `analysis` | viene dall'analisi |
| `declared` | un valore che il progetto dichiara (`codebase-modules.json`), arrivato con l'analisi |
| `manual` | la versione porta una modifica a mano |
| `resolution` | nasce dalla conferma che due osservazioni sono lo stesso oggetto |
| `identity` | una proposta `identity_match` e la sua lacuna |
| `reference` | solo nei file del corpus di riferimento |

Come un oggetto conserva il suo ID da un'analisi alla successiva (file rinominati, copie, candidati ambigui) è in «Riconoscere lo stesso nodo alla rianalisi» della specifica e in `project_rows.reconcile`.

## 6. Contenuti

### 6.1 `nodes`: i nodi della mappa

| Colonna | Valori | Significato |
|---|---|---|
| `parent_id` | un `object_id` o vuoto | l'appartenenza **fisica**: la cartella che contiene il nodo, o il gruppo «Tecnologie» |
| `name` | testo | il nome mostrato |
| `species` | 24 valori chiusi | che cos'è: `modulo`, `file`, `cartella`, `tecnologia`, `database`, `schermata`, `attore`, `gruppo`, … (l'elenco è nel DDL e in «Proprietà» della specifica) |
| `position` | `interno`, `esterno`, `non visto` | dentro o fuori dal progetto |
| `status` | `confermato`, `dedotto`, `incompleto` | quanto è certo |
| `abstraction` | `concreto`, `astratto` | una cosa che esiste nel codice, o un concetto |
| `catalog_id` | testo o vuoto | la voce dell'anagrafica per tecnologie ed esterni (`python`, `postgresql`) |
| `attributes_json` | un oggetto JSON | tutto il resto, a partire da `identity` |

Le appartenenze **logiche** non sono il padre: il modulo che tiene un file è un arco `member` dal file al modulo (§6.2).

`attributes_json.identity` è ciò che fa riconoscere il nodo alla rianalisi: `producer` (chi ha dato la chiave), `key` (la chiave, che è il `ref` dell'involucro) e, per un file, `path` e `sha256` dei byte letti. Le chiavi hanno un prefisso che dice il tipo: `file:<percorso>`, `directory:<percorso>`, `technology:<id>`, `external:<id>`, `group:technologies`; nei file del corpus anche `module:<unità>`, `store:<nome>` e `node:<nome>`.

Un file, il caso più semplice:

```json
{"name": "forms.py", "species": "file", "position": "interno", "status": "dedotto",
 "abstraction": "concreto", "catalog_id": null,
 "parent_id": "6a6dcd14-1461-55b1-8b04-52bdba7e0233",
 "attributes_json": {"identity": {"key": "file:bookmarks/forms.py", "path": "bookmarks/forms.py", "producer": "reference"}}}
```

Il padre `6a6dcd14-…` è il nodo `bookmarks`, di specie `cartella`.

Un modulo porta negli attributi la sua classificazione (le proprietà sono spiegate in [`concetti-e-definizioni.md`](concetti-e-definizioni.md)). Il modulo `linkding`, abbreviato:

```json
{"name": "linkding", "species": "modulo", "position": "interno", "parent_id": null,
 "attributes_json": {
   "identity": {"key": "module:linkding", "producer": "reference"},
   "category": "module", "kind": "app", "surfaces": ["web"], "runnable": true,
   "root": ".", "tool": "uv", "manifest": "pyproject.toml", "lockfile": "uv.lock",
   "description": "Self-hosted Django bookmark manager with a web interface, REST API and Huey background tasks for archiving, favicons and previews.",
   "languages": ["python", "markup", "css", "javascript", "shell", "xml"],
   "technologies": ["python", "django", "requests", "sqlite", "postgresql", "…"],
   "start": {"command": "uv run manage.py runserver 127.0.0.1:8000", "declared_in": "Makefile:12", "port": 8000},
   "test": {"command": "uv run pytest -n auto", "declared_in": "Makefile:18", "runner": "pytest"}}}
```

Una tecnologia è un nodo esterno sotto il gruppo «Tecnologie», con la voce dell'anagrafica in `catalog_id`:

```json
{"name": "Python", "species": "tecnologia", "position": "esterno", "catalog_id": "python",
 "attributes_json": {"identity": {"key": "technology:python", "producer": "reference"}}}
```

### 6.2 `edges`: gli archi

| Colonna | Significato |
|---|---|
| `source_id`, `target_id` | gli `object_id` dei due estremi: il verso conta |
| `kind` | il tipo di relazione, testo libero |
| `grade` | quanto è provata, testo non vuoto |
| `profile` | il profilo per cui vale; vuoto vuol dire «per tutti» |
| `attributes_json` | `identity` e i dettagli: metodo e rotta, dato trasferito, sito |

Ogni arco ha un ID proprio anche a parità di estremi: due chiamate fra gli stessi nodi restano due archi. Un arco che cambia grado è un arco nuovo.

In `linkding.daodan` i tipi sono: `member` (338, appartenenza logica), `route` (70), `uses` (58), `reads` (57), `writes` (46), `calls` (16), `on` (23), `assets` e `build-dependency` (1 ciascuno), e i tipi dei passi di flusso `attiva`, `chiama`, `legge`, `scrive`, `trasferisce`.

Una rotta, dal file che la chiama al file che la serve:

```json
{"kind": "route", "grade": "dichiarato", "profile": null,
 "attributes_json": {"identity": {"key": "edge:route:file:bookmarks/templates/shared/layout.html->file:bookmarks/views/root.py:GET /:0", "producer": "reference"},
                     "method": "GET", "path": "/", "module": "linkding"}}
```

Un arco di flusso, dall'attore `User` alla schermata `Tags page`:

```json
{"kind": "attiva", "grade": "dichiarato",
 "attributes_json": {"identity": {"key": "edge:attiva:node:User->node:Tags page:bookmarks/templates/tags/index.html:16:create, edit, delete, or merge tag submission", "producer": "reference"},
                     "data": "create, edit, delete, or merge tag submission", "has": "linkding:tags.merge"}}
```

### 6.3 Flussi: `flows`, `variants`, `variant_endpoints`, `steps`, `step_edges`, `step_transitions`

Un flusso è un percorso che attraversa la mappa. La struttura ha tre livelli.

| Tabella | Che cosa tiene |
|---|---|
| `flows` | il flusso: `name`, l'eventuale funzionalità a cui appartiene (`feature_id`), attributi |
| `variants` | un modo di percorrerlo: `flow_id`, `name`, `profile`, `condition`. Un flusso ha una variante sola, `predefinita` e senza profilo, finché non arrivano le varianti per profilo |
| `variant_endpoints` | ingressi (`entry`) ed esiti (`outcome`) della variante: nodi, in ordine, con una descrizione |
| `steps` | i passi della variante: `display_order` (l'ordine in cui si mostrano) e `label` |
| `step_edges` | gli archi di §6.2 che il passo attraversa, in ordine |
| `step_transitions` | i passi che possono seguire, con l'eventuale `condition` |

`display_order` è l'ordine di presentazione, `step_transitions` la causalità: sono distinti, così si leggono diramazioni, ricongiungimenti e cicli. Ingressi, esiti, archi e transizioni appartengono alla **versione** del loro proprietario (sono legati a `version_id`, non a `object_id`): cambiarli apre una nuova versione della variante o del passo.

Il flusso «Tag creation, editing, deletion and merging» di linkding:

```json
{"name": "Tag creation, editing, deletion and merging", "feature_id": null,
 "attributes_json": {"identity": {"key": "flow:Tag creation, editing, deletion and merging", "producer": "reference"},
                     "area": "funzioni principali", "types": ["funzionale"],
                     "nodes": ["User", "Tags page", "Tag", "Bookmark"]}}
```

La sua variante `predefinita` ha un ingresso e due esiti:

| `role` | `ordinal` | Nodo | `description` |
|---|---|---|---|
| `entry` | 0 | `Tags page` (schermata) | `controllo dell'interfaccia \| Tag forms and modals under /tags` |
| `outcome` | 0 | `Tag` (entità) | `state change \| tags created, updated, deleted, or merged` |
| `outcome` | 1 | `Bookmark` (entità) | `state change \| bookmarks re-linked to the target tag on merge` |

e quattro passi, ciascuno con un arco:

| `display_order` | `label` | Arco attraversato | Passi successivi |
|---|---|---|---|
| 0 | create, edit, delete, or merge tag submission | `attiva`: User → Tags page | 2, 3 |
| 1 | user tags annotated with bookmark counts | `legge`: Tag → Tags page | 2, 3 |
| 2 | created, renamed, or deleted Tag rows | `scrive`: Tags page → Tag | nessuno |
| 3 | reassigned bookmark-tag links during merge | `scrive`: Tags page → Bookmark | nessuno |

### 6.4 Prove: `evidence`, `version_evidence`

Una prova è un punto preciso che sostiene un oggetto.

| Colonna | Significato |
|---|---|
| `analysis_id` | l'analisi che l'ha prodotta: una prova storica continua a puntare alla sua fonte |
| `kind` | `source` (un punto del progetto) o `artifact` (un punto dentro un record tecnico) |
| `locator` | il percorso relativo nel progetto |
| `start_line`, `end_line` | le righe, da 1; `end_line` solo con `start_line` |
| `symbol` | il simbolo citato |
| `blob_ref` | l'oggetto Git |
| `record_version` | per `artifact`, la versione del record tecnico citato: obbligatoria |

`version_evidence` lega le prove alle versioni, molti a molti: più oggetti possono citare la stessa prova. L'arco `attiva` di §6.2 cita `bookmarks/templates/tags/index.html` alla riga 16; il modulo `linkding` cita `pyproject.toml`; altre prove citano un simbolo, come `CorsMiddleware` in `bookmarks/middlewares.py`.

### 6.5 Lacune: `gaps`

Una lacuna è una cosa che Daodan dichiara di non sapere o di non avere guardato.

| Colonna | Significato |
|---|---|
| `subject_id` | l'oggetto a cui si riferisce; vuoto se riguarda il progetto intero |
| `description` | che cosa manca |
| `cause` | perché manca: obbligatoria |
| `remedy` | come si può colmare, se si sa |

Una lacuna di linkding, senza oggetto:

```json
{"subject_id": null,
 "description": "system: Deployment of the Documentation site (docs/) to linkding.link",
 "cause": "No CI workflow or hosting manifest in the repository deploys docs/; docs/README.md is the default Starlight starter template.",
 "remedy": null}
```

### 6.6 `technical_records`

Un record con `kind` e un `payload_json`. Oggi porta solo le proposte `identity_match`: quando la rianalisi trova più candidati per lo stesso nodo, registra qui ID precedenti, nuovi e prove, e una lacuna ne cita l'ID in `subject_id`. I risultati dei singoli strumenti non stanno qui.

## 7. Modifiche a mano e conflitti

Il `.daodan` è il solo posto dove l'app scrive una modifica a mano; una modifica non tocca mai il progetto analizzato.

| Tabella | Che cosa tiene |
|---|---|
| `manual_edits` | una scelta della persona su un campo: `rev` (la revisione che la registra), `base_rev` (quella da cui partiva), `object_id`, `field_path`, `action`, `base_json` (il valore di partenza), `value_json` (il valore scelto) |
| `conflicts` | una rianalisi ha portato, per un campo modificato a mano, un valore diverso: `edit_id`, `incoming_json`, `incoming_provenance`, `detected_rev`, e `resolved_rev` quando è risolto |
| `conflict_evidence` | le prove del valore in arrivo |

- `field_path` è un JSON Pointer relativo all'oggetto: `/name`, `/attributes/description` (i due campi che l'app lascia cambiare oggi, `project_file.FIELDS`); la stringa vuota è l'oggetto intero.
- `action` è `set` (fissa un valore) o `release` (torna a seguire l'analisi).
- I valori hanno una busta che distingue «assente» da `null`: `{"present": true, "value": "Segnalibri"}` oppure `{"present": false}`.

Esempio: una persona rinomina il modulo `linkding` in «Segnalibri». Nasce la revisione 2 di tipo `manual` con la stessa analisi della 1; la versione del nodo valida da 1 si chiude (`until_rev = 2`) e se ne apre una con il nuovo nome e provenienza `manual`; `manual_edits` riceve una riga con `field_path = '/name'`, `action = 'set'`, `base_rev = 1`, `base_json = {"present": true, "value": "linkding"}` e `value_json = {"present": true, "value": "Segnalibri"}`. Gli altri 1 274 oggetti conservano le loro righe. Se una rianalisi porta poi un nome diverso sia da quello di partenza sia da quello scelto, la scelta manuale resta visibile e nasce una riga in `conflicts` con il nome in arrivo; risolverla aggiunge una revisione `resolution`.

`linkding.daodan` non ha modifiche a mano: le tre tabelle sono vuote. Il confronto a tre vie e la risoluzione sono in «Integrità al salvataggio», punto 4, della specifica.

## 8. Fuori dalle revisioni

Tre tabelle tengono scelte che non sono mappa. Non hanno versioni e possono avere righe prima della prima analisi.

| Tabella | Chiave | Contenuto |
|---|---|---|
| `network_answers` | `host` (minuscolo) | la risposta di rete che resta per quell'host: `always` o `block`, con `author` e `answered_at` |
| `commands` | `kind`, `root`, `runner` | un comando detto dalla persona o dall'assistente: `kind` è `tests`, `starts` o `builds`; `argv_json` è un elenco non vuoto; `runner` c'è solo per `tests`; `port` e `surface` sono facoltativi; `stated_by` è `user` o `assistant` |
| `command_choice` | una riga | `choices_json`: che cosa gira, scelto fra i comandi |

Un comando di avvio, come starebbe in `commands`:

```json
{"kind": "starts", "root": ".", "runner": "", "argv_json": ["uv", "run", "manage.py", "runserver", "127.0.0.1:8000"],
 "port": 8000, "surface": "web", "stated_by": "user", "author": "ada", "stated_at": "2026-12-09T10:00:00+00:00"}
```

Sono approvazioni locali: una copia ricevuta da un'altra persona (`project_file.copy` con `received_by`) le riporta come proposte da confermare e riparte senza scelta dei comandi. Nel file di linkding le tre tabelle sono vuote: i comandi del caso di riferimento stanno in `commands.json` e negli attributi `start` e `test` del modulo.

## 9. File dell'app e file del corpus

I 238 file `examples/<caso>/<caso>.daodan` hanno lo stesso formato dei file dell'app, ma nascono dai JSON di riferimento (`tests/references/project_files.py`) e non da un'analisi. Si riconoscono così:

| | File dell'app | File del corpus |
|---|---|---|
| `analyses.daodan_version` | la versione del pacchetto | `reference` |
| `analyses.config_json` | `run_id` e impronte della corsa | `reference: true`, `case`, `from`, `state` |
| `revisions.author` della prima | `daodan` | `reference` |
| `versions.provenance` | `analysis`, `declared`, `manual`, … | `reference` |
| `identity.producer` | `daodan/visual@1` | `reference` |
| `object_id` | UUID casuale, conservato alla rianalisi | UUID derivato dal caso e dalla chiave: rigenerare dà lo stesso file |
| `nodes.status`, `edges.grade` | quelli dell'analisi (`confermato`…; `confirmed`, `declared`…) | sempre `dedotto` e `dichiarato`: sono bozze |
| `source_snapshots.tree_sha256` | sempre presente | assente: c'è il commit |
| Revisioni | una per analisi e per modifica | una sola |

Come si rigenerano e si verificano i file del corpus (livelli L1–L4) è in [08 · `assemble_graph`](architecture/steps/08-assemble-graph.md#reference-corpus-daodan-generation-and-l1l4-verification).

## 10. Ricette di lettura

Tutte in sola lettura; `:rev` è la revisione da leggere.

**Progetto, testa e sorgenti.**

```sql
SELECT p.name, p.head_rev, r.kind, r.author, r.created_at, s.repository_uri, s.git_commit, a.daodan_version
FROM project AS p
JOIN revisions AS r ON r.rev = p.head_rev
JOIN analyses AS a USING (analysis_id)
JOIN source_snapshots AS s USING (source_id);
```

```text
linkding | 1 | analysis | reference | 2026-12-08T17:22:53+00:00 | https://github.com/sissbruecker/linkding | 27b7303b… | reference
```

**I moduli a una revisione**, con la classificazione letta dagli attributi.

```sql
SELECT n.name,
       json_extract(n.attributes_json, '$.category')     AS category,
       json_extract(n.attributes_json, '$.kind')         AS kind,
       json_extract(n.attributes_json, '$.surfaces')     AS surfaces,
       json_extract(n.attributes_json, '$.identity.key') AS key
FROM nodes AS n
JOIN versions AS v USING (version_id)
WHERE n.species = 'modulo'
  AND v.from_rev <= :rev AND (v.until_rev IS NULL OR :rev < v.until_rev)
ORDER BY n.name;
```

```text
linkding          | module  | app     | ["web"] | module:linkding
linkding-docs     | support | docs    | []      | module:linkding-docs
linkding-frontend | module  | library | []      | module:linkding-frontend
```

**I file di un modulo** (gli archi `member`), alla testa: `until_rev IS NULL` è la forma breve di «valida adesso».

```sql
SELECT json_extract(f.attributes_json, '$.identity.path') AS path
FROM edges AS e
JOIN versions AS ve ON ve.version_id = e.version_id AND ve.until_rev IS NULL
JOIN versions AS vm ON vm.object_id = e.target_id AND vm.until_rev IS NULL
JOIN nodes    AS m  ON m.version_id = vm.version_id
JOIN versions AS vf ON vf.object_id = e.source_id AND vf.until_rev IS NULL
JOIN nodes    AS f  ON f.version_id = vf.version_id
WHERE e.kind = 'member' AND m.species = 'modulo' AND m.name = 'linkding'
ORDER BY path;
```

Dà 142 righe, da `.coveragerc` in poi. Lo schema ricorre: un riferimento è un `object_id`, e per arrivare alla riga si passa da `versions` scegliendo la versione valida.

**I passi di un flusso**, con l'arco che attraversano.

```sql
SELECT s.display_order, s.label, e.kind, a.name AS da, b.name AS a
FROM flows AS f
JOIN versions AS vf ON vf.version_id = f.version_id AND vf.until_rev IS NULL
JOIN variants AS x  ON x.flow_id = vf.object_id
JOIN versions AS vx ON vx.version_id = x.version_id AND vx.until_rev IS NULL
JOIN steps    AS s  ON s.variant_id = vx.object_id
JOIN versions AS vs ON vs.version_id = s.version_id AND vs.until_rev IS NULL
JOIN step_edges AS se ON se.step_version = s.version_id
JOIN versions AS ve ON ve.object_id = se.edge_id AND ve.until_rev IS NULL
JOIN edges    AS e  ON e.version_id = ve.version_id
JOIN versions AS va ON va.object_id = e.source_id AND va.until_rev IS NULL
JOIN nodes    AS a  ON a.version_id = va.version_id
JOIN versions AS vb ON vb.object_id = e.target_id AND vb.until_rev IS NULL
JOIN nodes    AS b  ON b.version_id = vb.version_id
WHERE f.name = 'Tag creation, editing, deletion and merging'
ORDER BY s.display_order, se.ordinal;
```

Dà le quattro righe della tabella di §6.3.

**Le prove di un oggetto.**

```sql
SELECT e.kind, e.locator, e.start_line, e.symbol
FROM versions AS v
JOIN version_evidence AS ve USING (version_id)
JOIN evidence AS e USING (evidence_id)
WHERE v.object_id = :object_id AND v.until_rev IS NULL
ORDER BY e.evidence_id;
```

Per l'arco `be615fc8-a9c0-5a69-a699-fca6245cfd33` dà `source | bookmarks/templates/tags/index.html | 16`.

**La storia**: per ogni revisione, quante versioni apre e quante ne chiude.

```sql
SELECT r.rev, r.kind, r.author, r.summary,
       (SELECT count(*) FROM versions WHERE from_rev  = r.rev) AS aperte,
       (SELECT count(*) FROM versions WHERE until_rev = r.rev) AS chiuse
FROM revisions AS r ORDER BY r.rev;
```

```text
1 | analysis | reference | prima analisi | 1275 | 0
```

Per scrivere non si usa SQL a mano: `project_file.create`, `analyse`, `edit`, `release` e `resolve` scrivono revisione, versioni e testa in una sola transazione e controllano lo stato prima del commit. Una copia da condividere si fa con `project_file.copy`, che usa l'API di backup di SQLite.
