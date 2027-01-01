# Project file: the SQLite format of `.daodan`

[← Visual envelope](visual-envelope.md) · [L4 · Contracts 4 of 4](../README.md#l4--reference) · [Decisions and research →](../README.md#decisions-research-measures)

> **Level:** L4 reference, normative.
> **Owns:** the on-disk format of a project file: its tables, columns, allowed values, identity rules and integrity
> rules.
> **Code:** the schema [`daodan/core/project_schema.sql`](../../daodan/core/project_schema.sql) (the only place it
> lives), the reader and writer [`daodan/core/project_file.py`](../../daodan/core/project_file.py), the rows of a
> revision [`daodan/core/project_rows.py`](../../daodan/core/project_rows.py).
> **Related:** what the map means is in [map model](../concepts/map-model.md); where the file sits among the other
> artifacts is in [data model](../concepts/data-model.md); the envelope it stores is in
> [visual envelope](visual-envelope.md).

## Project file

A `.daodan` file is one SQLite database. It holds:

- what was analysed (repository, commit, digest of the files) and by which Daodan;
- the map: nodes, edges, flows with variants and steps, each with its evidence, and the declared gaps;
- the history: every analysis and every manual edit is a revision, and the state at any past revision can be read;
- the person's choices that are not map: network answers and commands.

It does not hold the project's sources, the raw results of the single tools (they stay in the run's snapshot, which
`analyses.config_json` names), or the geometry of the map on screen. A symbol is stored only where a flow step ends on
it. See [Version in the `.daodan` the envelope the App shows, without
symbols](../adr/2026-11-28-version-the-envelope-the-app-shows-without-symbols.md).

The App keeps one file per repository, `project.daodan`, beside the folders of that repository's commits and never
inside a checkout (`repository.project_path`). See [Keep each repository's map and its history in one SQLite `.daodan`
file, outside the checkout](../adr/2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md).

## Recording a published run

The App records a revision after its analysis pass. A local run reaches the same writer when
[`daodan snapshot publish RUN_DIR`](../reference/cli.md) or
[`codebase_map_publish`](../reference/mcp-tools.md) replaces the phase files in the analysis store.
Each successful publication attempts one revision. Preparing, resuming, refreshing, writing a card and a refused
publication leave the file alone. The result distinguishes the two writes.

| Result | What to do |
|---|---|
| `published: false` on the CLI or a refusal from MCP | Read the delivery check and finish the run. |
| `published: true`, `project.state: "done"` | Open `project.path` in the App. The new revision is `project.rev` and `project.cause` is null. |
| `published: true`, `project.state: "failed"` | The run is complete. Read `project.cause` and correct the problem before the next run. The path and revision are null. Publishing the same run again is refused. |

For a local target the file is `~/.daodan/app/local/<key>/project.daodan`. The key hashes the resolved target
path after platform case normalization (SHA-256). Publishing a subfolder therefore cannot remove the rest of a
project from its history. Moving the target starts a separate history. A complete App checkout under the default
`~/.daodan/app/repositories` uses that repository's file when the store is beside the checkout. For a custom
`--work` directory, a CLI or MCP publication uses the local target rule. The writer refuses links and a local
destination inside the analysed project. A run cannot supply an output file name.

## Recognising and opening the file

| Pragma | Value | Meaning |
|---|---|---|
| `application_id` | `0x44414F44` (the bytes `DAOD`, decimal `1145130820`) | a Daodan project file |
| `user_version` | `4` | the version of the on-disk format |

```bash
sqlite3 -readonly examples/linkding/linkding.daodan "PRAGMA application_id; PRAGMA user_version;"
```

Requirements and rules of the reader (`project_file.open_project`):

- SQLite 3.38 or later with the JSON functions: every table is `STRICT` and the constraints use `json_type` and
  `json_valid`.
- The path must be a regular file, not a link.
- The reader checks, in order, `application_id`, `user_version`, and that the schema (`sqlite_schema`: every table and
  index with its SQL text) equals the one the DDL creates in an empty database. A file that fails is refused with a
  `ProjectError` that says which of the three differs.
- The reader accepts only the `user_version` in the table above. The schema changes in place, with no migration, and each change
  raises the version: a file of another version, or whose schema is not the current DDL's, is refused. See [Change the `.daodan` format in place, without migrations, and raise its version at each
  change](../adr/2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md).
- Every connection is read-only unless write is asked, has `foreign_keys` on, and has `trusted_schema` off where the
  SQLite build still runs the JSON constraints without trust.
- A new file is created in rollback-journal mode (`journal_mode=DELETE`): one file, with no `-wal` beside it.

```python
from contextlib import closing
from daodan.core import project_file, project_rows

with closing(project_file.open_project("examples/linkding/linkding.daodan")) as db:
    rev = project_file.head(db)               # the current revision
    project_file.check(db, rev)               # ProjectError with every cause, if the state is incoherent
    rows = project_file.state(db)             # the objects active at the head, by object_id
    envelope = project_rows.to_envelope(db)   # the `daodan/visual@1` map the App shows
    history = project_file.history(db)        # the revisions, with versions opened and closed and the edits
```

### A copy protected with a password

A person can [protect the copy they save](../adr/2026-12-24-protect-a-saved-copy-of-the-project-file-with-a-password.md). The
decision has an example, the reasons and the limits. The file is then JSON, on one line, with the whole SQLite file sealed
inside (`daodan/core/sealing.py`):

| Field | Value |
|---|---|
| `schema` | `daodan.protected-project/1`. It comes first: `project_file.protected` recognises the file by its first bytes |
| `scrypt` | `n`, `r`, `p` and `salt` (16 bytes in base64), which make the key from the password. More than 2^20, 16 and 4 is refused |
| `content` | the bytes of the SQLite file, in a Fernet token |

`project_file.unlock` makes the key from the password. With it `open_project` opens the file in memory, after the same
checks as above. Without it the answer is `project_file.Protected`. What is committed is sealed again as the connection
closes: the sealed bytes are flushed to the disk before they take the old file's place, and the replacement is tried
again while another program holds the file open. Only the App opens a protected file.

The App keeps the protected file sealed in its work folder, edits included. A new start of the App asks for the password
again. Its state then has `locked_file_edited: true` beside `locked_file`: the copy that waits may hold changes made since
the file was opened, which the server cannot tell without the password. The window says so, Escape and a click outside
do nothing, and only «Abbandona le modifiche» forgets the copy.

**Example.** Bob opens the shop's protected file, renames a group and closes the App. The next day the App says that
Daodan started again and that the file holds the changes made since he opened it. He types the password and finds the
group with its new name. Had he pressed «Abbandona le modifiche», the App would have forgotten that copy, and the file
Ada sent him would be as she sent it.

Of a protected file the page writes in the browser's storage nothing that names things of the project: the module
selected or searched, the groups opened, the deployment profile, the file and line read, the requests closed. They stay
in the page's memory and are lost at a reload.

```python
key = project_file.unlock(path, password)     # sealing.WrongPassword where the password is another
with closing(project_file.open_project(path, key=key)) as db:
    rev = project_file.head(db)
```

## The tables in one page

The schema has 26 tables.

```text
source_snapshots ──< analyses ──< revisions >── project (one row: the head)
                                      │
objects ──< versions [from_rev, until_rev)        ← stable identity and history
               │
               ├── nodes                          ← the map
               ├── edges
               ├── flows ──< variants ──< steps
               │               │            ├──< step_edges        (edges walked)
               │               │            └──< step_transitions  (following steps)
               │               └──< variant_endpoints (entries and outcomes)
               ├── gaps
               ├── technical_records              ← `identity_match` proposals, cards, system map, entry reviews, saved ZAP evidence, corpus registers
               ├──< version_evidence >── evidence
               └──< version_fields >── producers  ← who produced a field's value

manual_edits ──< conflicts ──< conflict_evidence  ← manual edits
network_answers, commands, command_choice         ← outside the revisions
```

| Group | Tables |
|---|---|
| [Metadata](#metadata-tables) | `project`, `source_snapshots`, `analyses`, `revisions` |
| [Identity and versions](#identity-and-versions) | `objects`, `versions`, `producers`, `version_fields` |
| [Content](#content-tables) | `nodes`, `edges`, `flows`, `variants`, `variant_endpoints`, `steps`, `step_edges`, `step_transitions`, `evidence`, `version_evidence`, `gaps`, `technical_records` |
| [Manual edits](#manual-edits-and-conflicts) | `manual_edits`, `conflicts`, `conflict_evidence` |
| [Outside the revisions](#outside-the-revisions) | `network_answers`, `commands`, `command_choice` |

Conventions: every table is `STRICT`; every date is a UTC instant in RFC 3339 text (`2026-12-08T17:22:53+00:00`); a
column ending in `_json` holds JSON text; a column that references `objects` holds an `object_id`, never a row id.

The schema has 11 named indexes. They are part of the schema the reader compares.

| Index | On | Note |
|---|---|---|
| `one_open_version` | `versions(object_id)` where `until_rev IS NULL` | unique |
| `versions_ending` | `versions(until_rev)` where `until_rev IS NOT NULL` | |
| `versions_starting` | `versions(from_rev)` | |
| `node_children` | `nodes(parent_id)` | |
| `edge_out`, `edge_in` | `edges(source_id, kind)`, `edges(target_id, kind)` | |
| `variants_by_flow` | `variants(flow_id, profile)` | |
| `steps_by_variant` | `steps(variant_id, display_order)` | |
| `steps_using_edge` | `step_edges(edge_id)` | |
| `versions_by_evidence` | `version_evidence(evidence_id)` | |
| `edits_by_field` | `manual_edits(object_id, field_path, rev)` | |
| `network_answers_by_host` | `network_answers(host, entry_id)` | the last answer of a host |
| `commands_by_slot` | `commands(kind, root, runner, entry_id)` | the last row of a command's slot |

## Metadata tables

### `project`

One row.

| Column | Type | Meaning |
|---|---|---|
| `singleton` | INTEGER, always `1` | forces the single row |
| `project_uuid` | TEXT, unique | the project's identity, the same in every copy |
| `name` | TEXT | the displayed name; the App writes `<owner>/<repo>` or the folder's name |
| `head_rev` | INTEGER → `revisions` | the current revision |

### `source_snapshots`

What was analysed.

| Column | Type | Meaning |
|---|---|---|
| `source_id` | INTEGER, key | |
| `repository_uri` | TEXT, optional | where the sources come from |
| `git_commit` | TEXT, optional | the full commit |
| `git_committed_at` | TEXT, optional | its date; allowed only with `git_commit` |
| `tree_sha256` | TEXT, optional | digest of the files analysed: 64 lowercase hexadecimal digits |
| `inventory_policy` | TEXT, optional | how the perimeter was chosen; required with `tree_sha256` |

At least one of `git_commit` and `tree_sha256` is present. An analysis whose snapshot equals a stored one reuses its
row.

`tree_sha256` (`project_rows.tree_sha256`): take the relative paths as UTF-8 with `/` as separator, in binary order;
for each file concatenate the path's length in bytes (unsigned 64-bit, big endian), the path, and the binary SHA-256
of the bytes read; the value is the lowercase hexadecimal SHA-256 of the whole.

The writer always supplies `tree_sha256`, with `inventory_policy` set to the JSON object
`{"policy": "daodan/inventory@1", "scope": …}`, and adds the commit and its date when available. Local runs can
supply a short commit id (`project_rows.source`).

### `analyses`

Which Daodan, with which configuration.

| Column | Type | Meaning |
|---|---|---|
| `analysis_id` | INTEGER, key | |
| `source_id` | INTEGER → `source_snapshots` | the snapshot analysed; several analyses may share one |
| `daodan_version` | TEXT | the analyser's version |
| `config_json` | TEXT, a JSON object | how the analysis was made |
| `started_at` | TEXT | UTC instant |

The writer records `run_id`, `snapshot_digest`, `modules_digest`, `cards_digest` and `pipeline` in `config_json`.
The analysis revision in `/api/app/project/history` also reports `via` (`app`, `mcp` or `cli`) and, when available,
`initiated_by`. The latter is the local account label at the start of the App pass or the initial preparation of
the delivery. A resume or a different publisher leaves that label alone. These labels travel with the file and
cannot authenticate a sender. Earlier revisions can lack both fields.
Each analysis freezes the nine steps and their actions from the [pipeline](pipeline-contract.md#freshness-and-skipping).
The history returns this record on the analysis revision. Manual edits refer to that analysis. The head's
envelope exposes `meta.pipeline` when recorded. A revision without a record supplies no inferred results.

### `revisions`

The history, one row per change.

Each distinct analysis has its own revision. [Retrying the same publication](../adr/2026-12-22-record-an-identical-publication-only-once.md)
can return the current analysis revision. The writer checks the head, source
inventory, author, configuration, run identifier, version and any supplied
start time under the write lock. Any changed object, manual edit or change
of conflict state prevents reuse.

Before persisting a manual choice, the writer checks its value and reason
against the local secret catalogue. A detected secret or failed check
rejects the edit without storing the input. Run records such as symbol
and flow cards are masked before reconciliation. An unreadable batch or a
masked identity produces a gap with no raw diagnostic text.

| Column | Type | Meaning |
|---|---|---|
| `rev` | INTEGER, key | progressive number, valid inside this copy only |
| `revision_uuid` | TEXT, unique | the revision's identity, comparable across copies |
| `parent_rev` | INTEGER → `revisions` | empty for revision 1, otherwise always `rev - 1`: the history is linear |
| `analysis_id` | INTEGER → `analyses` | the analysis the revision stands on; a revision that brings no analysis takes its parent's |
| `kind` | TEXT | `analysis`, `manual`, `resolution` or `import` |
| `author` | TEXT | `daodan` for an analysis. Manual revisions use the same local account label as commands and network answers (`egress.person`). |
| `created_at` | TEXT | UTC instant |
| `summary` | TEXT | the reason, in one line |

A `resolution` revision settles a conflict or an identity proposal. The schema admits `import`; no function of
`project_file.py` writes it.

The file carries account labels without proof of identity. On opening a copy, the server records the
head in `state.project.rev`. While `context.opened_file` is set, the App uses this number to mark where
the received history ends. The copy's current head comes from `/api/app/project/history`. A local edit
advances that head. Neither a matching name nor the revision number counts as approval.

Four version numbers are distinct: `user_version` is the on-disk format, `analyses.daodan_version` the analyser,
`source_snapshots` the version of the sources, `revision_uuid` the revision of the map. To compare two copies use
`project_uuid` and `revision_uuid`: numeric ids are valid inside one copy.

## Identity and versions

Every thing of the map is an **object** with an identity that never changes, and has one or more **versions** over
time.

| Table | Column | Meaning |
|---|---|---|
| `objects` | `object_id` | TEXT key. Every writer in the repository gives a UUID. Never reused |
| | `kind` | `node`, `edge`, `flow`, `variant`, `step`, `gap` or `record`. An object never changes kind |
| `versions` | `version_id` | INTEGER key |
| | `object_id` | → `objects` |
| | `from_rev`, `until_rev` | → `revisions`. The version holds in `[from_rev, until_rev)`; an empty `until_rev` means still valid. `from_rev < until_rev` |
| | `producer_id` | → `producers`: where the version comes from; its `origin` is the version's `provenance` (below) |

An object has at most one open version (`one_open_version`) and at most one version starting at a given revision. The
content of a version is the row with the same `version_id` in the table of its kind: `nodes`, `edges`, `flows`,
`variants`, `steps`, `gaps`, `technical_records` (for `record`).

- **Create** opens an interval.
- **Change** closes the active version and opens a new one. Only changed objects are written.
- **Delete** closes the active version and opens none.

The state at revision `R` is the set of versions with `from_rev <= R AND (until_rev IS NULL OR R < until_rev)`.
Evidence, endpoints, the edges of a step and its transitions belong to the version of their owner (they are keyed by
`version_id`): changing them opens a new version. `project_file.changes` gives the difference between two revisions
by object id: added, removed, changed.

`project_file.state` gives the origin as the row's `provenance`. It is free text. The values Daodan writes:

| Value | When |
|---|---|
| `analysis` | the analysis supplies no more specific origin |
| `build`, `virtual` | a build unit or source tree outside build units |
| `declared` | a value the project declares (`codebase-modules.json`), arrived with the analysis |
| `proposed` | a module proposed by the model |
| `registry` | a service or technology from the registry |
| `ui` | an application, device or screen. Its `generators` identify the analysis, model or execution |
| `resolution` | the version comes from the confirmation that two observations are the same object |
| `identity` | an `identity_match` proposal and its gap |
| `reference` | only in the files of the reference corpus |

No version says `manual`: a manual edit keeps the origin its object had, and who chose a value is read from the
edit ([Manual edits and conflicts](#manual-edits-and-conflicts)).

### `producers`, `version_fields`

A version names its producer (`versions.producer_id`): the object's origin. A field whose value has another
producer names it in `version_fields`. Both point at `producers`, so no fact has two places.

| Table | Column | Meaning |
|---|---|---|
| `producers` | `producer_id` | INTEGER key |
| | `origin` | TEXT, not empty: `model`, `rule`, `registry`, `declared`… |
| | `producer` | TEXT: the tool or the task (`runnable`, `entries`); empty when not recorded |
| | `version` | TEXT: the version of the tool or of the task; empty when not recorded |
| | `model` | TEXT: the model that answered; empty when not recorded |
| `version_fields` | `version_id` | → `versions` |
| | `field` | TEXT, not empty: the field's name as the envelope gives it (`runnable`, `entry_kind`) |
| | `producer_id` | → `producers` |

- A producer is one row however many versions and fields name it (`UNIQUE (origin, producer, version, model)`): a thousand
  modules classified by one model share it.
- The key of `version_fields` is (`version_id`, `field`). The rows belong to their version: a producer that changes
  under an equal value opens a new version, so the change is in the history.
- A row names the producer of the value the analysis gave. A choice made by hand that holds on the field is read
  over it and never rewrites it; an edit of one field leaves the rows of the others.
- A field with no row has the producer of its version. Nothing is deduced for it.

The visual envelope and `project_file.state` carry the version's optional `version_producer` beside its
`provenance`. It holds the recorded `producer`, `version` and `model`. Field overrides are in
`field_provenance` in the envelope and `sources` in the state. They include their own `origin`.

| Node | Source of the version |
| --- | --- |
| Declared or proposed module | `codebase-modules.json` or `proposals.json`. The proposals ledger has no model id. |
| Build unit | `module_derive`, which assembles units from declarations and build models |
| Registry service or technology | `technologies` and its matcher version |
| UI target, device and fallback screen | `daodan.ui` with the model id if recorded, or `observed_entries` for a target from execution |
| Other screen | `observed_entries` if seen only at runtime, otherwise `visual` with the contributing generators in the node's attributes |

The UI cache records the explicit model id on a successful detection. Reuse reads that record as it stands.
A later configuration change cannot supply a missing name. The model that classifies a module still applies
only to its classification fields.

Format 4 already has these columns. The first analysis that supplies the additional details opens a version
for each affected object. Older revisions retain the attribution they had. Under a confirmed value, a new
producer is visible when it supplies the same value. When a different value conflicts, the held field
retains its previous producer and the proposal names its own.

## Content tables

### `nodes`

| Column | Type and values | Meaning |
|---|---|---|
| `parent_id` | → `objects`, optional | the **physical** membership: the folder that holds the node, or the technologies group |
| `name` | TEXT | the displayed name |
| `species` | one of 24 values (below) | what the node is |
| `position` | `interno` (internal), `esterno` (external), `non visto` (not seen) | inside or outside the project; the App writes only the first two |
| `status` | `confermato` (confirmed), `dedotto` (inferred), `incompleto` (incomplete) | how certain it is |
| `abstraction` | `concreto` (concrete), `astratto` (abstract) | a thing that exists in the code, or a concept |
| `catalog_id` | TEXT, optional | the registry entry of a technology or an external (`python`, `postgresql`) |
| `attributes_json` | a JSON object, default `{}` | everything else, starting with `identity` |

The 24 species, as stored: `attore` (actor), `applicazione` (application), `schermata` (screen), `funzionalità`
(feature), `servizio o API` (service or API), `gateway`, `autenticazione` (authentication), `lavoro a orario`
(scheduled job), `altro` (other), `entità` (entity), `store`, `modulo` (module), `cartella` (folder), `file`,
`simbolo` (symbol), `database`, `coda` (queue), `filesystem`, `dispositivo` (device), `container`,
`servizio in esecuzione` (running service), `rete` (network), `tecnologia` (technology), `gruppo` (group). The list is
`node_model.SPECIES`; their meaning is in the [map model](../concepts/map-model.md).

Logical memberships are not the parent: the module that holds a file is an edge of kind `member` from the file to the
module.

`attributes_json.identity` is what recognises the node at the next analysis:

| Key | Meaning |
|---|---|
| `producer` | who gave the key: `daodan/visual@1` in the App's files |
| `key` | the identity key: the node's `ref` in the envelope. Examples: `file:<path>`, `directory:<path>`, `symbol:<path>::<name>`, `technology:<id>`, `external:<id>`, `group:technologies` |
| `path` | for a file, its relative path |
| `sha256` | for a file, the SHA-256 of the bytes the inventory read |

Beside `identity` the App stores, where the envelope has them, `description`, `languages`, `technologies`,
`libraries` and the module classification `module_category`, `module_kind`, `surfaces`, `runnable` (see
[modules](../concepts/modules.md)).

The node's origin and the producer of a field can differ: `version_fields` names the producer by field. Each value
actually supplied by `runnable` has the producer `{"origin":"model","producer":"runnable"}`, including `false` and
empty lists, with the `version` of the task and the `model` its record names (the model of the engine's setting;
none where an endpoint profile chooses it). The node's status describes the node alone.

Each field a choice holds on takes who wrote its value from the revision of its `set`, and who confirmed it from
the revision of its `confirm` (`confirmed_by`); a confirmed value of the analysis has the producer its version names,
the one that brings it now. A version names, for each field, the producer of the value it holds: a field that keeps a
choice over another incoming value keeps the producer it had (`project_file._merge`), and a value taken from a conflict
takes the producer that brought it (`resolve`).

```json
{"name": "forms.py", "species": "file", "position": "interno", "status": "dedotto",
 "abstraction": "concreto", "catalog_id": null,
 "parent_id": "6a6dcd14-1461-55b1-8b04-52bdba7e0233",
 "attributes_json": {"identity": {"key": "file:bookmarks/forms.py", "path": "bookmarks/forms.py", "producer": "reference"}}}
```

### `edges`

| Column | Type | Meaning |
|---|---|---|
| `source_id`, `target_id` | → `objects` | the two ends; the direction counts |
| `kind` | TEXT, free | the kind of relation |
| `grade` | TEXT, not empty | how well it is proven |
| `profile` | TEXT, optional | the profile it holds for; empty means for all |
| `attributes_json` | a JSON object, default `{}` | `identity` and the details |

Every edge has its own object id even between the same ends: two calls between the same nodes are two edges. The
grade is no part of what identifies an edge: an edge whose grade changes is the same edge with a new version. The
edge a flow step walks names the grade in its key, which only tells apart two steps of one analysis that walk the same
call with different confidence; it is matched by its signature like every edge.

The App writes three sorts of edges (`project_rows.from_envelope`):

| Sort | `kind` | `identity.key` | `grade` |
|---|---|---|---|
| a relation of the envelope | the relation's kind | the relation's `ref` | the relation's status, `confirmed` when it has none |
| a logical membership | `member` | `member:<member>-><group>` | `confirmed` |
| the edge a flow step walks | the step's `type` in the envelope: `chiama`, `attiva`, `scrive`, `legge` or `usa` | `step:<verb>:<grade>:<source>-><target>@<site>`, plus `#<profile>` when the step has a profile | the step's confidence; else `declared` for a declared step, else `confirmed` |

Beside `identity`, the edge of a relation keeps in `attributes_json` the relation's `counts`, `link_type`, `key`,
`origin`, `generators`, `conflict`, `profile_site`, `condition`, `control_name`, `control_role`, `event` and
`opened_by`, where it has them; the edge of a step keeps the step's `site`, `route`, `origin`, `generators`,
`resolver`, `conflict`, `profile_site` and `condition`. A relation and a step read back from the file
(`project_rows.to_envelope`) have their `origin` and `generators` again. The fields are those of the [visual envelope](visual-envelope.md#relations).

A relation of kind `contains` that only repeats the parent is not stored. The verbs are defined in the
[map model](../concepts/map-model.md); `stessa informazione` (same information) is an arrow of the map and never the
verb of a step.

### Flows: `flows`, `variants`, `variant_endpoints`, `steps`, `step_edges`, `step_transitions`

A flow is a path across the map, in three levels.

| Table | Column | Meaning |
|---|---|---|
| `flows` | `name` | the flow's name; the App writes the envelope flow's `label`, else the name of its entry |
| | `feature_id` | → `objects`, optional: the feature node it belongs to |
| | `attributes_json` | `identity` and, when available, `entry_kind`, `site`, `column`, `event`, `shape`, `complete` and `generators`; `succession` in a reference whose flow declares it. The producer of `entry_kind` is a row of `version_fields` |
| `variants` | `flow_id` | → `objects`: its flow |
| | `name`, `profile`, `condition` | one way of walking the flow; `profile` and `condition` optional |
| `variant_endpoints` | `variant_version` | → `variants(version_id)` |
| | `role` | `entry` or `outcome` |
| | `ordinal` | position within the role, from 0 |
| | `node_id` | → `objects`: a node |
| | `description` | TEXT, optional |
| `steps` | `variant_id` | → `objects`: its variant |
| | `display_order` | the order of presentation, from 0 |
| | `label` | TEXT |
| `step_edges` | `step_version`, `ordinal`, `edge_id` | the edges the step walks, in order |
| `step_transitions` | `from_step_version`, `ordinal`, `to_step_id`, `condition` | the steps that may follow, with an optional condition |

`display_order` is presentation, `step_transitions` is causality: they are distinct, so branches, joins and cycles can
be read. Two steps may cite the same edge.

Only a flow with the attribute `succession` has transitions read in the source
([ADR](../adr/2026-12-23-show-a-flows-branches-only-where-their-succession-was-read.md)): one item per step, `{step, next}`,
with `step` and `to` as `display_order` and each follower's `when`, `else`, `gap`, `cite` and `has`
([what they mean](../reference/reference-corpus.md#what-follows-a-step)). Its `step_transitions` say the same: `condition`
is the `when`, `else`, or `unknown: <gap>`. In any other flow they were not read in the source, and
the App does not show them: an analysis writes the order of the steps, the corpus generator joins the ends of the arrows.

In the App's files a flow without profile variants has one variant named `predefinita` (default), with no profile;
a flow whose envelope carries variants has one per entry, keyed `<flow>#variant:<profile>`. Each variant has one
`entry` endpoint, each step walks one edge, its `label` is the step's verb, and each step has one transition to the
next. Each gap points to the flow or variant that encountered it. Flow attributes keep each
profile's `complete` flag in `profile_coverage`. A variant with gaps stays incomplete. Older files without
per-profile coverage fall back to the flow's result. A missing flow result cannot establish completeness.
Edge attributes retain `grades`, `observed` and `handler_confidence` where recorded.

### `evidence`, `version_evidence`

| Column | Type | Meaning |
|---|---|---|
| `evidence_id` | INTEGER, key | |
| `analysis_id` | → `analyses` | the analysis that produced it: historical evidence keeps pointing at its source |
| `kind` | `source` or `artifact` | a place of the project, or a place inside a technical record |
| `locator` | TEXT | the relative path in the project |
| `start_line`, `end_line` | INTEGER, optional | lines from 1; `end_line` only with `start_line` and not before it |
| `symbol` | TEXT, optional | the symbol cited |
| `blob_ref` | TEXT, optional | the Git object |
| `record_version` | → `technical_records(version_id)` | required for `artifact`: the record version cited |

`version_evidence` (`version_id`, `evidence_id`) links evidence to versions, many to many.

### `gaps`

A gap is something Daodan states it does not know or did not look at. Its meaning and classes are in
[gaps](../concepts/gaps.md).

| Column | Type | Meaning |
|---|---|---|
| `subject_id` | → `objects`, optional | the object it is about (a node, a flow, a variant or a record); empty for the whole project |
| `description` | TEXT | what is missing |
| `cause` | TEXT | why: required |
| `remedy` | TEXT, optional | how it can be filled |

### `technical_records`

| Column | Type | Meaning |
|---|---|---|
| `kind` | TEXT | the record's kind |
| `payload_json` | TEXT, valid JSON | its content |

The `gap_context` record carries structured diagnostic fields under `gap`. Its identity uses the digest
of those fields. Each gap cites `/gap` by a versioned artifact reference and keeps its source site as
source evidence. The editable gap columns remain authoritative. `description` holds the reason and
`cause` defaults to it. On read, rows of one multi-subject diagnostic with matching text and site
are combined using their live subjects. A plain gap needs no extra record.

`identity_match` is the proposal described in [the next section](#recognising-the-same-node-at-re-analysis). Its
payload: `{"new": <object_id>, "candidates": [<object_id>…], "keys": {"new": <key>, "candidates": [<key>…]}, "sha256": <digest>}`.

The others are what a run keeps beside the map (`daodan/core/project_records.py`). See [Keep cards, the system map and the decisions on entries as versioned records of the `.daodan`](../adr/2026-12-12-keep-cards-the-system-map-and-entry-decisions-as-versioned-records-of-the-daodan.md).

| `kind` | One record for | Key | Read from the run's store |
|---|---|---|---|
| `card` | the card of a symbol (Meta-Code): purpose, contracts, side effects, with the digests it was written against | `card:<symbol id>` | the card store (`card_store`) |
| `flow_card` | the card of a flow from a start | `flow_card:<direction>:<start>` | `flow-cards.json` |
| `map_node`, `map_flow`, `map_area` | a node, a flow, an area of the system map | `map_node:<id>`, `map_flow:<id>`, `map_area:<name as compared>` | `system-map.json` |
| `entry_review` | the decision on an entry: disposition and reason | `entry_review:<id>` | `entry-reviews.sqlite` |
| `zap` | the reduced passive report of an application | `zap:<root>` | the visual envelope's optional `passive` list |

`zap` is read-only. Its payload producer is the tool ZAP, with its version.
The payload has `root`, `version`, `coverage`, `alerts`, `counts`,
`alert_without_entry` and the record identity. Each alert retains `rule`, `name`,
`risk`, `confidence`, `cwe`, `method`, `url` and `exact`. Evidence of kind
`artifact` cites the record version and an `/alerts/<index>` JSON pointer.
Both the technical list and the offline envelope reapply the same field
selection on read, check the identity against the root and recompute risk counts.
Invalid reports are omitted. The envelope omits their citations and records
`passive_scan_not_finished`. Both inspectors resolve a citation only through
`/alerts/<index>` with no leading zero (`passive.alert`): the whole record, its
counts or a malformed pointer shows no alert. Writing applies the same check.
Reading leaves the stored revisions untouched.

The payload is the item as its store keeps it, plus `identity` (`{"producer": "daodan/records@1", "key": <key>}`).
The writer adds these rows to the graph at each recording. A record is an object like any other, with
versions, revisions, a producer (for model records `version_fields` names it for the field `payload`: origin `model` and the MCP tool
that keeps the store, with no model, which Daodan is not told), evidence, edits and confirmations by hand on a
pointer such as `/payload/purpose`, conflicts, and the history of each field. `project_records.kept` reads them back.

For symbol cards, `analyses.config_json.card_updated_at` maps each `card:<symbol id>` to the store's UTC timestamp
at that analysis. `project_records.kept` and `/api/app/project/records` return it as `updated_at` beside `payload`
when present. A later write of the same text can change this date without opening a new card version.

An absent store gives no record. An unreadable one also gives a gap with the cause. Items written after a
recording enter the file at the next recording.

## Recognising the same node at re-analysis

The persistent identity is `objects.object_id`. Each analysis reconciles its rows with the state at the head
**before** computing the difference or re-applying the edits (`project_rows.reconcile`). The comparison uses
`attributes_json.identity`, not the name or the parent chosen by hand.

| Case | Rule |
|---|---|
| Same key and kind (node, flow, or record with a key) | Keeps the id, also when the content changed |
| A node, flow or record an earlier analysis took away, come again with the same key | Takes the id it had (`project_rows._returned`; of several, the one that ended last; an object that had two of the keys takes the last): its versions, edits and conflicts are one history, with a span in which it was not there. See [Give a node or a flow that comes again the id it had](../adr/2026-12-12-give-a-node-or-flow-that-comes-again-the-id-it-had.md) |
| File renamed or moved, same content | One old path gone and one new path come, with a digest equal and unique in both inventories: keeps the id. Git is not consulted. The symbols of the file (`symbol:<path>::…`) follow it |
| Copy | The original keeps its id; the copy gets a new one |
| One or more vanished paths with the new file's digest, but the digest is not unique in both inventories | No automatic match. The new file gets a new id, and an `identity_match` record plus a gap with `subject_id` on that record, cause `identity_match` and remedy `confermare la corrispondenza` (confirm the match), ask for a confirmation |
| File renamed and changed | No automatic match: the new file gets a new id. A person can pair the two (`project_file.pair`) |
| File a partial analysis did not read | Its node stays as it is, with what it needs, and a gap with cause `analisi parziale` (partial analysis) |
| A flow whose binding moved, or a function called after its place (`function@<line>:<column>`), in the same file | Keeps the id when [one correspondence is possible](#a-line-that-moved) |
| Anything with no candidate | A new UUID |

Edges, variants, steps and gaps are reconciled after the nodes and flows, by signature read through the reconciled
ids:

| Kind | Signature |
|---|---|
| edge | ends, `kind`, `profile`, and the attributes `link_type`, `key`, `conflict`, `site`; for an `attiva` edge also `control_name` and `event`. The `grade` is no part of it: an edge that goes from deduced to confirmed is the same edge with a new version. Of several edges that differ by grade alone, each is matched with the one of its own grade first |
| variant | flow and profile |
| step | variant, first edge, and its occurrence among the steps of that variant on that edge |
| gap | subject, description and cause |

### A line that moved

Exact identities match first. What they leave unmatched is compared once more by everything but its line, in the
same file ([ADR](../adr/2026-12-21-follow-a-line-shift-only-when-one-correspondence-is-possible.md)):

| Object | Compared by |
|---|---|
| function called after its place | the rest of its name, its column included |
| flow | the function it enters, and the `column`, `event` and `shape` of its binding |
| edge with a `path:line` site | its signature with the path alone, and equal route and condition |

Only one old and one new candidate may share it, and no exact match of the same group may stand between their two lines.
An object kept only for a person's choices, which no analysis finds any more, is no candidate. A match keeps the id, and lets the steps of a flow or of an edge keep
theirs. The new version records the new line, and the previous version keeps the old one. A name a person gave to the
flow and a confirmation on the grade still hold. Confirming the location itself can produce a conflict when the line
moves. Several unmatched candidates that nothing else distinguishes, such as two calls between the same endpoints, get
separate new ids: the revision removes the old ones and adds the new ones. The calls and flows of a renamed file get new
ids too, because a site holds its path, and so does a flow or a function whose column changed.

Open identity proposals are carried to the next revision until a person settles them:

- `project_file.confirm(match, same)` writes a `resolution` revision. With `same` (one of the candidates) the new node
  takes the original id back, the provisional identity ends, and every active row that pointed at it points at the
  original; the choices kept on the original apply to it, and a value they disagree with is a conflict. With no
  `same` the two are distinct and the new id stays. The proposal and its gap end either way.
- `project_file.pair(new, same)` does the same for two nodes no proposal names.

Earlier revisions keep the ids they contained.

## Integrity at save

One revision is written in one `BEGIN IMMEDIATE` transaction (`project_file.commit`): the writer compares the head it
expects with `project.head_rev`, inserts the revision and the changes, checks the resulting state, and moves the head.
Any error rolls everything back. When the head has changed the writer is refused and must read the project again.
Creating a project writes snapshot, analysis, revision 1 and the row of `project` together.

In the stored history a revision changes only three things: the `until_rev` of an open version, the `resolved_rev` of
an open conflict, and `project.head_rev`. Everything else is added.

Beyond the SQL constraints, `project_file.check` refuses a revision that leaves any of these true:

1. A foreign key points at nothing.
2. The head is not the last revision.
3. Two validity intervals of one object overlap.
4. A version has no row in the table of its object's kind, or a row sits in the table of another kind.
5. A node's parent is not an active node, or the parents form a cycle.
6. An end of an edge is not an active node.
7. An entry or an outcome of a variant is not an active node; a flow's `feature_id` is not an active node.
8. A variant does not belong to an active flow; a step does not belong to an active variant.
9. An edge of a step is not active for the profile of the step's variant (an edge with no profile holds for all).
10. A transition goes to a step that is not active in the same variant.

The species of a node is checked by the schema itself, in every revision.

## Manual edits and conflicts

The `.daodan` is the only place the App writes a manual edit; an edit never touches the analysed project. See
[Write manual edits only to the `.daodan`, never to the analysed
project](../adr/2026-11-28-write-manual-edits-only-to-the-daodan-file.md).

### `manual_edits`

| Column | Type | Meaning |
|---|---|---|
| `edit_id` | INTEGER, key | |
| `rev` | → `revisions` | the revision that records the edit |
| `base_rev` | → `revisions` | the revision it started from; `base_rev < rev` |
| `object_id` | → `objects` | the object edited |
| `field_path` | TEXT | a JSON Pointer relative to the object |
| `action` | `set`, `confirm` or `release` | fix a value, confirm the value the field has, or follow the analysis again |
| `base_json` | JSON | the value the analysis gave the field |
| `value_json` | JSON | the value chosen or confirmed |
| `value_of` | → `manual_edits`, optional | of a `confirm` only: the `set` whose value it confirms; empty when the value is the analysis's |

One edit per revision, object and field. Rules of the writer (`project_file.edit`, `confirm_field`, `release`):

- The pointer reads the columns of the object's table, with `attributes` for `attributes_json`: `/name`,
  `/attributes/description`. These two are the fields the App lets a person change (`project_file.FIELDS`).
- The empty pointer (the whole object) is refused. A table column can be set but not removed. A field is a whole
  object or list: a pointer into a list is refused, because an index names no element after a reorder.
- Values are envelopes that tell an absent field from JSON `null`: `{"present": true, "value": …}` or
  `{"present": false}`.
- `base_rev` must be the head. A `set` closes the object's version and opens one with the new value and the
  previous origin and producers. A `release` that leaves the value and producer unchanged keeps the active version.
- For each field the last edit holds, when it is a `set` or a `confirm`. `release` gives the field back the base of
  the choice.
- A `confirm` is a choice that holds as a `set` does: the next analysis keeps the value, and another value is a
  conflict. It changes neither the value nor who wrote it, and it opens no version. Who wrote the value is the author
  of the `set` it names (`value_of`), or, with none, the producer `version_fields` gives the field at the revision
  read: a newer producer of the same value shows under the confirmation; who confirmed is the author of the `confirm`'s revision. Its base is the base of the choice it follows,
  else the value itself. The writer checks that `value_of` names an earlier `set` of the same field with the same
  value.
- A field whose choice has an open conflict is settled with `resolve`, not confirmed, and a person does not confirm
  the same field twice in a row.
- A value of the analysis is confirmed only by a `confirm`: nothing promotes a proposal by itself.

Who wrote and who confirmed, by example (`module_kind` of one module):

| Revision | Edit | Value | Written by | Confirmed by |
|---|---|---|---|---|
| 1, analysis | | `library` | the model `m1` | |
| 2, by alfio | `confirm` | `library` | the model `m1` | alfio |
| 3, by mario | `set` | `service` | mario | |
| 4, by alfio | `confirm`, `value_of` the edit of 3 | `service` | mario | alfio |

`project_file.field_history(db, object_id, field_path)` tells this for one field, oldest first: an entry for each
revision in which the value, who produced it or the presence of the object changed, and for each edit and conflict on
the field. The App serves it at `/api/app/project/field` (`ref`, `field`).

A field followed and confirmed is any field `project_file.fact` admits: a column of the object's table that points at
no other object (`/name`, `/status`, `/grade`), or one field of its `attributes` or `payload`, whole
(`/attributes/module_kind`, `/payload/purpose`), never its `identity`. `project_file.find` reaches a node, a flow, an
edge or a record active at the head by its identity key. A person writes by hand only the name, the description and
the fields of a record (`project_file.FIELDS`, `project_records.EDITABLE`).

`project_file.object_history(db, object_id)` tells the history of one object, oldest first, an analysis's changes as
well as a person's: an entry for each revision in which a version of it began or ended, or an edit was recorded on it,
with `change` (`added`, `changed`, `removed`, `returned`, or none for an edit that opens no version), the fields whose
value changed (`fields`), those whose producer alone changed (`producers`), whether its origin or its evidence changed,
and the edits. The App serves it at `/api/app/project/object` (`ref`). Nothing is stored for it.

In a node's details the App lists its history newest first. “Chi ha scritto e confermato un campo” shows one
field at a time, including fields that disappeared. A grouped arrow lists individual relations. A flow offers
its own fields and “Cronologia dei passi”. A step has a stable ref (`step-id:<object_id>`) independent of order.
The response to `/api/app/project/object` includes the field pointers and the steps of the current flow.
A confirmation sends the value's `ref`, `field` and `base_rev` to `/api/app/project/confirm`. “Torna all’analisi”
releases the choice. Open conflicts show the incoming proposal separately from the value the person kept.

A request to `/api/app/project/edit` may include `summary`, the reason for the change as a single line of
text. The server trims the ends and rejects a non-string or multiple lines of content before writing.
Omitting the reason or sending a blank string keeps the default summary. The project, object and field
histories show the same revision summary. Copies of the file include it.

The graph's «Schede» lists the records of the head of one kind at a time (`/api/app/project/records`, `kind`: one of
`project_records.KINDS`, `card` if left out), with a search over their key and texts. Each record says who wrote it
and, by pointer, who wrote and confirmed the fields a choice holds on; the answer names the fields of the kind a
person writes by hand (`editable`). A record is named by its key (`card:<symbol id>`…) and a field of it by its
pointer (`/payload/purpose`, one level under `payload`): `/api/app/project/field` gives its history,
`/api/app/project/confirm` confirms its value, `/api/app/project/edit` writes it and `/api/app/project/release`
lets it follow the store again, as for a node's name. A field inside the payload has the payload's producer (the MCP
tool that keeps the store).

What a person writes by hand (`project_records.EDITABLE`, checked by `project_records.checked` with the rule of the
module that writes the store; the closed lists come from `project_records.choices`, in the answer as `choices`):

| Kind | Fields | Checked by |
|---|---|---|
| `card` | the texts and lists of a card | `card_store.validate_card`, on the card with the value in place |
| `flow_card` | `name`, `type`, `text` | a short name; a type of `flows.CARD_TYPES`; the text by `flows.check_card` on the flow's steps, traced on the active run (`MapService.check_flow_card`): the project file keeps no flow's steps, so a file opened without its analysis refuses the text with the cause |
| `map_node` | `name`, `type` | `system_map._node` on the node with the value in place, `registry_name_problem`, and no other node with the same name (`system_map.key`) |
| `map_flow` | `name`, `types`, `intent`, `outcome` | short texts, `flow_name_problem` and no other flow with the same name; types one or more of `system_map.FLOW_TYPES` |
| `entry_review` | `disposition`, `reason` | `flow_paths.DISPOSITIONS` and `flow_paths.review_reason` |

A key, files, digests, evidence and a node's position (which its members and evidence follow) are not changed by
hand. An edit stays in the project file: the store the assistant writes is not changed, and a different value it
writes later is a conflict.

### `conflicts`, `conflict_evidence`

At each analysis every choice that holds is merged on the incoming row (three-way): an incoming value equal to the
edit's base or to the choice keeps the choice silently; any other value keeps the choice too and records a conflict,
unless an open conflict of that edit already holds the same value. An edited object the incoming analysis lacks stays
active, with the rows it needs, and each of its choices is a conflict with an absent incoming value. A declared
value (provenance `declared`) is treated as every other value of the analysis.

| Column | Type | Meaning |
|---|---|---|
| `conflict_id` | INTEGER, key | |
| `detected_rev` | → `revisions` | the analysis that brought the other value |
| `edit_id` | → `manual_edits` | the choice it disagrees with |
| `incoming_json` | JSON | the incoming value, as an envelope |
| `incoming_provenance` | TEXT | a JSON object: `analysis` (the analysis id), `origin` (the incoming version's provenance), `producer`, and `"object": "removed"` when the analysis took the object away |
| `resolved_rev` | → `revisions`, optional | the revision that settled it; later than `detected_rev` |

One conflict per `detected_rev` and `edit_id`. `conflict_evidence` (`conflict_id`, `evidence_id`) holds the evidence
of the incoming value.

`project_file.resolve(conflict_id, keep)` writes a `resolution` revision with a new edit and sets `resolved_rev`.
`keep` is `manual` (keep the choice that holds), `incoming` (take the incoming value) or `analysis` (follow the
analysis again). Keeping a value records a `confirm` by the person resolving the conflict. The original writer
keeps credit for a manual value. An accepted proposal keeps the producer that supplied it.

The resolution always appears in the field and object histories. If the stored value and producer stay the same,
the current version remains open. The object history reports `change: null` and lists the edit. A different
producer for the same value still opens a version. When the person accepts the removal of an object, the object
and its active dependants close together and the choice ends with a `release`. An earlier revision still shows
the conflict as open.

For example, Ada renames a flow at revision 2. At revision 3 an analysis proposes a third name. At revision 4
Bob keeps Ada's name. The history shows Ada as the writer and Bob as the person who confirmed it. The flow
keeps its version from revision 2 if nothing else changed. Accepting the different name would open a new version.

## Outside the revisions

Three tables hold choices that are not map. They have no versions and may have rows before the first analysis
(`project_file.ensure` creates the file with the schema alone).

Each is a log in addition only: a row is never changed or deleted, so who gave an answer, stated a command or chose
what runs, and when, stays as it was. What holds is the last row of its key. The writer has no `UPDATE` and no
`DELETE` on these tables.

Opening the logs in the App calls `GET /api/app/project/logs`. Its `commands` and `answers` arrays are
the complete `command_log` and `answer_log` in insertion order, including `remove` and `forget`.
The App displays each in reverse order and reads them again on opening, since a new row can leave the
revision number unchanged. This read is independent of the pending approvals at `/api/app/project/network`.

The file tells who did what. It never says whether a row applies on a computer: the person's approvals are kept on
their computer, outside the file, by the place of the file and the fingerprint of the row
(`project_file.fingerprint`: the SHA-256 of the row's content, author and instant). See [Keep a person's approvals on
their computer, and never rewrite an author in the `.daodan`](../adr/2026-12-12-keep-a-persons-approvals-on-their-computer-and-never-rewrite-an-author-in-the-daodan.md).

### `network_answers`

The lasting answers about network hosts. See [Keep network answers as a log in the project's `.daodan`, applied only
where the person approved them](../adr/2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md).

| Column | Type | Meaning |
|---|---|---|
| `entry_id` | INTEGER, key | the order of the log |
| `host` | TEXT, lowercase, not empty | the host |
| `answer` | `always`, `block` or `forget` | the answer; `forget` ends the host's answer, and the host asks again |
| `author` | TEXT, not empty | who gave it |
| `answered_at` | TEXT | UTC instant |

The answer that holds for a host is its last row, unless it is `forget` (`project_file.answers`; the whole log is
`answer_log`). An answer applies only where the person approved it; the others wait for the person's confirmation,
which gives each confirmed answer again as a row of the person and forgets the others (`egress.answers_of`,
`egress.adopt`).

Example. Bob answers `always` for `a.example.com` and passes the file on. Ada opens it: the answer waits. She
confirms it: a second row, `always` by Ada, is added and approved on her computer. Bob's row is still the first.

### `commands`

The commands a person or the assistant stated. See [Keep each stated command as a log, with its source and author,
and trust only what the person approved](../adr/2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md).

| Column | Type | Meaning |
|---|---|---|
| `entry_id` | INTEGER, key | the order of the log |
| `action` | `set`, `confirm` or `remove` | the command is stated, confirmed by a person, or no longer kept |
| `kind` | `tests`, `starts` or `builds` | what the command does |
| `root` | TEXT, not empty | the folder it runs in |
| `runner` | TEXT | not empty for `tests`, empty for the other kinds |
| `argv_json` | a JSON array, not empty | the command |
| `port` | INTEGER 1–65535, optional | the port it listens on |
| `surface` | TEXT, optional, not empty | the surface a start opens; the writer (`commands`) admits the values of `registry_build.SURFACES` |
| `stated_by` | `user` or `assistant` | who stated it |
| `proposed_by` | `assistant`, optional | set when the assistant proposed it |
| `author` | TEXT, not empty | who added the row |
| `stated_at` | TEXT | UTC instant |

The slot of a command is (`kind`, `root`, `runner`). The command that holds for a slot is its last row, unless it is
a `remove` (`project_file.commands_kept`; the whole log is `command_log`). A `remove` row repeats the command it ends,
with who removed it and when. A confirmation leaves a command where it was in the order.

### `command_choice`

| Column | Type | Meaning |
|---|---|---|
| `entry_id` | INTEGER, key | the order of the log |
| `choices_json` | a JSON array, optional | what runs, chosen among the commands; empty when the choice is forgotten |
| `author` | TEXT, not empty | who chose |
| `chosen_at` | TEXT | UTC instant |

The last row holds the current choice. For a command, `file_env` records project-relative file paths and
key names. `env` records process variable names and their source IDs. Neither field stores resolved values.
Values entered by the person and the files they supply for a start are in [the vault](../reference/configuration.md#the-vault),
never in this file. Local approval covers the whole selection. See [Project settings in Kiri](../reference/configuration.md#project-settings-in-kiri).

### Copies

`project_file.copy` makes a consistent, whole copy with SQLite's backup API and recognises it before it takes the
target's place. With `sealed_with` the copy is [protected with a password](#a-copy-protected-with-a-password), and no copy in
the clear reaches the disk. It changes nothing in the copy. A copy is at another place, so none of its network answers, commands
and choice is approved there: they are proposals to confirm, also where a row names the receiver as its author.

## The App's file and a corpus case's file

The files `examples/<case>/<case>.daodan` of the reference corpus have the same format but are written from the
reference JSON files by [`tests/references/project_files.py`](../../tests/references/project_files.py), not by an
analysis.

| | App's file | Corpus file |
|---|---|---|
| `analyses.daodan_version` | the package version | `reference` |
| `analyses.config_json` | `run_id` and the run's digests | `reference: true`, `case`, `from`, `state`, `written`, `made` |
| `revisions.author` of revision 1 | `daodan` | `reference` |
| The origin of a version (`producers.origin`) | `analysis`, `declared`, `proposed`, … | `reference` |
| `identity.producer` | `daodan/visual@1` | `reference` |
| `object_id` | a random UUID, kept at re-analysis | a UUID derived from the case and the key: writing again gives the same ids |
| `nodes.status`, `edges.grade` | the analysis's | `dedotto` and `dichiarato` (declared): drafts |
| `source_snapshots` | `tree_sha256` always | the commit and its date, no `tree_sha256` |
| Module attributes | `module_category`, `module_kind` | The same classification, plus the reference manifest, tool and declared scripts |
| Flows | one `entry` per variant; a step's `label` is its verb | entries and outcomes with descriptions; a step's `label` describes the data |
| Revisions | one per analysis and per edit | one |

Each [reference register](../adr/2026-12-22-keep-reference-registers-separate-from-execution.md) is a read-only
`technical_records` object of kind `reference` with key `reference:<section>`. Its payload holds
`section`, `items` and the object identity. Use `project_records.kept(db, kind="reference")` or
`/api/app/project/records?kind=reference`. In the App, open **Schede del file di progetto → Registri degli esempi**
to search the entries by command, path or service. The ten sections are `technologies` by unit, `externals`,
`entry_points` by kind, `config`, `areas`, `packages`, `commands`, `environment`, `logins` and command `gaps`.
The flow attributes preserve the declared entries and effects with their types. When the source gives no causal
link for an independent step, its variant has an extra starting point and the flow carries a gap for the unknown
trigger. In a flow with a `succession`, a start that ends on a declared entry is how that entry is reached and has no gap.
Display order alone creates no transition.
The stated-command and execution-choice logs stay empty.

How the corpus files are generated and verified is in [08 ·
`assemble_graph`](../architecture/steps/08-assemble-graph.md#reference-corpus-daodan-generation-and-l1l5-verification).

## Reading recipes

All read-only; `:rev` is the revision to read. A reference is an `object_id`: to reach its row, go through `versions`
and choose the valid version. `until_rev IS NULL` is the short form of "valid at the head".

Project, head and sources:

```sql
SELECT p.name, p.head_rev, r.kind, r.author, r.created_at, s.repository_uri, s.git_commit, a.daodan_version
FROM project AS p
JOIN revisions AS r ON r.rev = p.head_rev
JOIN analyses AS a USING (analysis_id)
JOIN source_snapshots AS s USING (source_id);
```

The children of a group at a past revision:

```sql
SELECT v.object_id, n.name
FROM nodes AS n
JOIN versions AS v ON v.version_id = n.version_id
WHERE n.parent_id = :group_id
  AND v.from_rev <= :rev AND (v.until_rev IS NULL OR :rev < v.until_rev)
ORDER BY n.name, v.object_id;
```

The files of a module (the `member` edges), at the head:

```sql
SELECT json_extract(f.attributes_json, '$.identity.path') AS path
FROM edges AS e
JOIN versions AS ve ON ve.version_id = e.version_id AND ve.until_rev IS NULL
JOIN versions AS vm ON vm.object_id = e.target_id AND vm.until_rev IS NULL
JOIN nodes    AS m  ON m.version_id = vm.version_id
JOIN versions AS vf ON vf.object_id = e.source_id AND vf.until_rev IS NULL
JOIN nodes    AS f  ON f.version_id = vf.version_id
WHERE e.kind = 'member' AND m.species = 'modulo' AND m.name = :module
ORDER BY path;
```

The steps of a flow, with the edge each walks:

```sql
SELECT s.display_order, s.label, e.kind, a.name AS source, b.name AS target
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
WHERE f.name = :flow
ORDER BY s.display_order, se.ordinal;
```

The evidence of an object:

```sql
SELECT e.kind, e.locator, e.start_line, e.symbol
FROM versions AS v
JOIN version_evidence AS ve USING (version_id)
JOIN evidence AS e USING (evidence_id)
WHERE v.object_id = :object_id AND v.until_rev IS NULL
ORDER BY e.evidence_id;
```

The history, with the versions each revision opens and closes:

```sql
SELECT r.rev, r.kind, r.author, r.summary,
       (SELECT count(*) FROM versions WHERE from_rev  = r.rev) AS opened,
       (SELECT count(*) FROM versions WHERE until_rev = r.rev) AS closed
FROM revisions AS r ORDER BY r.rev;
```

Do not write with hand-made SQL: `project_file.create`, `analyse`, `edit`, `release`, `resolve`, `confirm` and `pair`
write revision, versions and head in one transaction and check the state before the commit.

## Acceptance tests of the format

| Test file | What it proves |
|---|---|
| [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py) | A new file has the identity, the version and the 26 tables. Another identity, version or schema, a file that is no database and a link are refused with the cause. Every species of `node_model.SPECIES` enters and an invented one is refused by the schema. Foreign keys hold on every connection. A minimal project is created and read back; a revision that breaks the integrity is refused and the file stays as it was; of two writers from the same head the second is refused. Rename, re-analysis, conflict and resolution; absent versus `null`; an edit on a list; an edited object the analysis removes; a declared value under an edit. A producer is written once, a change of producer under an equal value is a new version, and a producer that does not read writes nothing. Network answers, commands and the choice |
| [`tests/test_codebase_map_project_rows.py`](../../tests/test_codebase_map_project_rows.py) | The rows of a revision from the envelope: every entity a node of an admitted species, one parent and `member` edges, a flow's edges, steps and transitions, the digest rule of `tree_sha256`. Re-analysis: a rename with the same content keeps the id and its symbols follow, a copy gets a new id, two equal candidates ask for a confirmation, distinct candidates keep the new id, an unread file stays with a gap. Reading the file back into the envelope |
| [`tests/test_codebase_map_project_acceptance.py`](../../tests/test_codebase_map_project_acceptance.py) | On a file on disk, through the App's routes: a rename after a manual edit keeps the id and the edit, also after reopening, with and without Git; a copy beside its original gets a new id and the edit stays on the original; two equal candidates, and a rename with changes, ask for a confirmation and keep author, decision and history; a file received from someone brings its changes into the history. The 24 species are accepted, an invented one is refused by the schema, and a file with another schema (`tests/fixtures/project-file/earlier-build.sql`) is refused at opening. A cycle between parents is refused by the writer and the file stays as it was |

| [`tests/test_protected_copy.py`](../../tests/test_protected_copy.py) | On the App's routes, a copy protected with a password: it waits for the password and leaves on the screen what was there, an edit and a copy of it leave nothing in the clear on the disk, a new server asks the password again, a damaged file is refused |

`python -B -m pytest <files> -q` runs them. The acceptance suite also needs the Stack Analyzer release: without
`DAODAN_STACK_ANALYSER` ([configuration](../reference/configuration.md)) six of its eight tests are skipped.

---

[Reading guide](../README.md#l4--reference) · [What evidence shaped these decisions? →](../README.md#decisions-research-measures)
