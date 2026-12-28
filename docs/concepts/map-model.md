# The map model

[← How Daodan works](../overview/how-daodan-works.md) · [L2 · Concepts 1 of 5](../README.md#l2--concepts) · [Flows and links →](flows-and-links.md)

Start with the [example shop](../overview/what-is-daodan.md). You see the web app, the orders service and
an arrow between them. Open the service to see the file and function that handle the request.

- A **node** is a thing you can inspect, such as a service, a file or a function.
- An **edge** is a connection between two nodes. One arrow on screen can [represent several edges](#summarised-arrows).
- A **flow** follows connections from a starting point. To check how far the evidence takes you,
  [follow the steps of the flow](flows-and-links.md#how-sure-is-this-path).

**Depth** controls how much detail you see when you open a node. **Nature** controls which kinds of things
the view highlights or hides. If an arrow seems to skip a step, [show the hidden nodes](#nature-filter)
and [open the groups it crosses](#following-a-flow-across-groups).

**[Follow the order through the map →](flows-and-links.md)**

The rest of this page explains how the map represents each item. It gives the stored Italian words
(`modulo`, `persone`, `chiama`) alongside their English meanings.

## What a node is

A node is a thing of the system with a name and a stable identifier. Nodes live in two records that describe one map:

- the **envelope** (`daodan/visual@1`, built from the records of a run by `daodan/core/visual.py`):
  modules, directories, files, symbols, stores, external services, technologies and, where the interface was
  explored, devices, applications and screens. Its fields are in the [envelope spec](../specs/visual-envelope.md).
- the **system map** (`daodan/system-map/v1`): things at the level a person names them («Orders», «Customer»).
  A system-map node with code lists its `members`, which are files, symbols, store keys and modules of the envelope.
  A node without code (an actor, a device, an external service) has no members and cites its evidence.

The project file `.daodan` keeps nodes, edges and flows with their history; its tables are in the
[project file spec](../specs/project-file.md). The artifacts that lead to the map are in
[data-model.md](data-model.md).

## Species

Every node has exactly one **species**: what the thing is. The list is closed and has 24 values
(`node_model.SPECIES`); the project file refuses any other. Why the list is closed:
[ADR](../adr/2026-11-26-give-each-map-node-a-closed-species-and-derive-its-natures.md).

| Stored value | English meaning | Nature |
| --- | --- | --- |
| `attore` | actor: who starts or receives something (a person, a company, an organisation) | `persone` |
| `applicazione` | application a person uses | `persone` |
| `schermata` | screen of an application | `persone` |
| `funzionalità` | feature | `logico` |
| `servizio o API` | service or API | `logico` |
| `gateway` | gateway | `logico` |
| `autenticazione` | authentication | `logico` |
| `lavoro a orario` | scheduled job | `logico` |
| `altro` | other | `logico` |
| `entità` | entity: a datum of the domain («Order») | `dati` |
| `store` | store: what the code writes or reads, named by its key | `dati` |
| `modulo` | module | `codice` |
| `cartella` | folder | `codice` |
| `file` | file | `codice` |
| `simbolo` | symbol (a function, a class, a method) | `codice` |
| `tecnologia` | technology (a framework or a tool) | `codice` |
| `database` | database | `fisico` |
| `coda` | queue | `fisico` |
| `filesystem` | file system | `fisico` |
| `dispositivo` | device | `fisico` |
| `container` | container | `fisico` |
| `servizio in esecuzione` | running service | `fisico` |
| `rete` | network | `fisico` |
| `gruppo` | group: a node that only holds other nodes | those of what it holds |

An envelope node carries a `type`, and its species follows from it (`node_model.species_of`): a `build` module is
a `modulo`, a `directory` a `cartella`. The whole table is in the
[envelope spec](../specs/visual-envelope.md#fields-of-every-entity). The nodes of the system map carry a `type` that
is already a species.

## Natures

A **nature** is the point of view from which a node is seen. There are five (`node_model.NATURES`). A nature is
never stored: it is derived from the node's species and position.

| Stored value | English meaning | What it represents |
| --- | --- | --- |
| `persone` | people | who uses the system and what they see: actors, applications, screens |
| `logico` | logical | what the system does: features, services, gateways, authentication, scheduled jobs |
| `dati` | data | what the system knows: entities and stores |
| `codice` | code | what the project is written in: modules, directories, files, symbols, technologies |
| `fisico` | physical | where things run and every piece of equipment: databases, queues, devices, containers, networks |

Two rules add to the table of species (`node_model.natures`):

- A node of a `logico` species that is external has two natures, `logico` and `fisico`: a service of others is both
  something the system does and somewhere it runs.
- A `gruppo` has the natures of the nodes it holds.

The view (`app_view.view`) gives each node and each open group its `natures`, in this order. The map colours a node,
and the area of an open group, by the first of them (one colour of Sigrid's palette for each nature, in
`viewer/src/kinds.ts`); a group whose things have several natures stays plain. The key names each colour.

## Properties of a node

| Property | Meaning |
| --- | --- |
| Species | One of the 24 above. |
| Nature | One or more of the five, derived. |
| Concrete or abstract | A concrete node has a thing of its own to point at (a file, a line, a declared resource, a service of others). An abstract node is a name that sums up other things: `attore`, `entità`, `funzionalità` and `gruppo` are abstract, and so is a module that only names related responsibilities (`node_model.concrete`). |
| Parent | One, or none. A system-map node names it in `inside`; a chain of parents that returns to the node is refused. In the envelope the parent comes from `memberships`. |
| Position | `internal` (its code is in the project) or `external` (it belongs to others). The system map and the project file also have `unseen` (`non visto`): part of the system, with its files elsewhere; the node says where. |
| Provenance and status | Who states the node and how sure it is: `confirmed` (`confermato`), `inferred` (`dedotto`) or `incomplete` (`incompleto`), with the evidence. See [modules.md](modules.md). |
| Type (`node_type`) | Only a node tied to an entry of the service registry, a store rule or an interface node has one. A node of unknown type has none. |

A `modulo` node also carries its classification (`module_category`, `module_kind`, `surfaces`, `runnable`),
explained in [modules.md](modules.md).

## Edges: families and kinds

An edge has a **kind** (what it says) and a **family** (what sort of statement it is). The family is never stored:
it is derived from the kind (`node_model.EDGE_FAMILY`). There are four families and forty kinds.

| Family | English meaning | Kinds |
| --- | --- | --- |
| `Struttura` | structure: what holds or realizes what | `contains`, `defines`, `member`, `on`, `workspace-member`, `realizzato da` |
| `Dipendenza` | dependency: what needs what to exist | `imports`, `dependency`, `dev-dependency`, `build-dependency`, `project-reference`, `assets`, `codegen`, `embeds`, `config`, `docs`, `tests`, `stessa informazione` |
| `Comunicazione` | communication: a channel between two parts | `http`, `rpc`, `ipc`, `message`, `database`, `shared-storage`, `launches`, `uses`, `route` |
| `Flusso` | flow: an action that happens at run time | `attiva`, `calls`, `reads`, `writes`, `chiama`, `invia`, `riceve`, `ascolta`, `legge`, `scrive`, `trasferisce`, `trasforma`, `usa` |

The English kinds are those of the envelope's relations and of the module graph; the Italian kinds are those of the
flow links and of the system map. `stessa informazione` («same information») says that one datum is kept in two
places: it is a dependency, not an action.

A kind the table does not know has no family (`node_model.edge_family` answers none). The envelope writes one such
kind, `triggers`, from a screen to a handler its page runs. The family table is the definition of the model. The
view gives each edge the `families` of the kinds it counts, in the order above. If any kind is unknown, the list
is empty and the relation stays neutral. A relation line with exactly one family wears its colour
(`viewer/src/kinds.ts`). Uncertain lines and lines seen at run time keep their own appearance. The selected
flow marks its lines with a still dot and, with continuous motion, moving beads (`flow`). The key shows
the same mark, including on an uncertain line.

An edge also carries a **status**, one of `uncertain`, `declared`, `observed`, `inferred`, `confirmed`
(`node_model.STATUSES`, weakest first), and it is never more certain than the weaker of its two nodes: a `confirmed`
edge to or from an `inferred` node is `inferred`. It carries its **generators** too, who produced it: `analysis`,
`model`, `run`. What each status means, and how status, generators and a link's `origin` differ, is in
[Candidate and proven links](flows-and-links.md#candidate-and-proven-links). Every edge is made by
deterministic code, from analysis, from observation, or from a rule or an answer a model wrote and the code checked;
its generators say which ([ADR](../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)).

### The `attiva` edge

`attiva` («triggers») says that a user action starts something. The envelope writes it as a relation in one case:
the interface exploration pressed a control on screen A and the application moved to screen B. The edge goes from
`schermata` A to `schermata` B with status `observed`, and keeps the control's name, its role and the event
(`click`), so two controls between the same two screens stay two edges. In the flow links, `attiva` goes from the
symbol that binds a user action to the handler it binds, and appears as a step of the flows. The decision:
[ADR](../adr/2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md).

## Flows

The map can answer two questions about the same order. **What can this request reach?** Start with the
automatic trace. **Do the parts of “Place an order” connect from start to finish?** Inspect the named
flow in the system map.

**Flows of the envelope** are traced by Daodan, one from each entry point (a route, a command, a control of the
interface); how is in [Tracing a flow](flows-and-links.md#tracing-a-flow). Each has an entry, an ordered list of
**steps**, and says whether it is complete. A step goes from a source to a target and cites its site (`path:line`).
A flow never copies nodes: it refers to the map's entities
([ADR](../adr/2026-12-12-carry-flows-as-references-to-map-entities-one-per-entry-point.md)). Where links belong to deployment
profiles, a flow has one **variant** per profile and a list of **divergences**: the points where steps from the
same site go to different targets in different profiles, each branch with its code site and, where there is one,
its configuration site.

**Flows of the system map** are named processes («Place an order»). Each names its nodes, its **arrows** (from one
node to another, with the data that passes), an area from a closed list (`system_map.AREAS`) and one or more
**flow types** (`system_map.FLOW_TYPES`):

| Stored value | English meaning |
| --- | --- |
| `funzionale` | functional |
| `operativo` | operational |
| `tecnico` | technical |
| `dati` | data |
| `hardware` | hardware |
| `devops` | devops |
| `ui_ux` | user interface and experience |

An arrow between two nodes with code is **proved** by the flow links: a link from a member of the first node to a
member of the second, a write and a read of the same store key, or a synchronous `chiama` link in the opposite
direction when the arrow returns data (`trasferisce`). It then asserts only what those links say
([ADR](../adr/2026-12-23-prove-call-returns-unambiguous-scopes-and-runtime-wrappers.md)). An
arrow with an end without code is **declared**: it names its kind and cites a `path:line`. An arrow that nothing
supports is **refused** with the reason. How links are found is in [flows-and-links.md](flows-and-links.md).

### What verified means

**Example.** A scheduled job reads orders and updates the stock cache. Daodan keeps the read from
orders to the job and the write from the job to the cache. With both links proved, the person sees a
verified flow even though the job cannot reach orders by following the arrows forward.

**Example.** The billing job also reads orders. A flow that combines these two jobs through their
common input alone stays incomplete. A read attributed only to a neighbouring function in the same
file also leaves the flow incomplete.

Without declared entries and effects, `reachability` is `not_declared`. With endpoints declared, it starts
as `unproved`. Once the nodes are accepted and at least one arrow stands, `system_map._flow_verdict`
applies two checks.

1. **Connectivity.** Follow `proved` and `declared` arrows from entries to effects. Every node must lie on
   such a path except for [proved store inputs](../adr/2026-12-23-keep-store-reads-beside-the-directed-flow.md).
   When entries and effects are disjoint, an input may have only precise, proved `legge` arrows into
   these paths. Removing all such inputs must leave the paths connected.
2. **Evidence for the effects.** Each effect must pass `_effect_store_proved`. An unlinked effect fails.
   An effect with store members needs a proved arrow on the paths through at least one of those stores; an internal
   node whose `members` name a non-local value symbol (`path::name`) also owns its deduced
   `store:memory/<path>/<qualified_name>` store, an internal node owning a `.sql` DDL file (or `path::table`
   declaration) owns the `store:sql/<table>` stores declared there by `CREATE TABLE` or `CREATE VIEW`, and an internal
   node owning a file or directory member owns the `store:files/<path>` stores inside it. An internal
   database or entity without a proved store fails this check.

**Example.** The shop map defines an internal `entità` node «Duplicate request cache» with member
`payments/Controller.java::cache`, while «Payments API» owns `payments/Controller.java`. Because the controller checks
and updates that field, Daodan proves both `legge` and `scrive` through
`store:memory/payments/Controller.java/Controller.cache` and marks the flow's reachability `verified`.

**Example.** The shop map defines an internal `database` node «Orders DB» with member `db/schema.sql`, where
`CREATE TABLE orders` is declared, and «Orders API» runs `INSERT INTO orders ...` through a standard database cursor.
Daodan links both through `store:sql/orders`, proves the arrow `Orders API → Orders DB` (`scrive`) and marks the flow's
reachability `verified`.

Passing both checks gives `verified`. The flow's overall `status` is separate. For example, an extra refused
arrow can leave it `incomplete` even when reachability is `verified`. Whether a particular order was saved
still requires evidence from that run.

### The ten step verbs

The verb of a step is the kind of the edge it walks: in the project file a step points at its edge, and reading the
file takes the step's verb from that edge's kind
([ADR](../adr/2026-12-09-take-a-flow-steps-verb-from-the-kind-of-its-edge.md)). The list is closed: the ten kinds of
`system_map.ARROW_KINDS` other than `stessa informazione`. The ADR sorts them by what the step does.

| Verb | English meaning | What the step does |
| --- | --- | --- |
| `attiva` | triggers | passes control |
| `chiama` | calls | passes control |
| `invia` | sends | passes control, without waiting |
| `riceve` | receives | passes control |
| `ascolta` | listens | passes control |
| `legge` | reads | moves data: out of a store |
| `scrive` | writes | moves data: into a store |
| `trasferisce` | transfers | moves data |
| `trasforma` | transforms | changes data in place |
| `usa` | uses | relies on something without moving anything |

The flow links give five of them: `chiama`, `attiva`, `scrive`, `legge` and `usa`. The other five enter only
through the arrows of the system map.

Rules the code enforces:

- `stessa informazione` is an arrow of the map and never the verb of a step: writing a flow whose step walks one is
  refused.
- A `trasforma` arrow starts and ends on the same node.
- `stessa informazione` and `trasforma` arrows are always declared: no link between two nodes proves them.
- A write and a read of the same store key by two nodes, or a synchronous `chiama` link from the second node to the
  first, prove `trasferisce` between them.

**Example.** Checkout calls the payments API and uses its HTTP reply to update the screen. Daodan proves the return
arrow from the payments API back to checkout as `trasferisce` from that synchronous call, while refusing a `chiama`
arrow in the reverse direction.

When a view shows a flow, each step is matched to the drawn edge that carries it: same visible ends, a kind that
corresponds to the verb, same profile and same site. A `chiama` step matches a `calls` relation, `scrive` matches
`writes`, `legge` matches `reads`, `usa` matches `uses`, `attiva` matches `calls`, `attiva` or `triggers`, and
`trasferisce` matches `uses` or `calls` (`app_view.STEP_KINDS`); any verb also matches a relation of its own name.

## Technologies as nodes

The service registry gives every technology a category: `framework`, `library`, `tool` or `service`. An entry
without a category counts as `service` when its kind is, otherwise as `framework`. The category decides how the
technology appears ([ADR](../adr/2026-11-26-show-frameworks-and-tools-as-technology-nodes-and-libraries-as-tiles.md)):

- A **framework** or a **tool** the stack recognises is a node `technology:<id>`: species `tecnologia`, external,
  with the type and the logo of its registry entry, one per technology and per project. Each module that declares it
  has a `uses` edge to it that cites the declaring file.
- All technology nodes sit under one abstract group, «Tecnologie» (`group:technologies`), which opens into them.
  This keeps the first graph small.
- A **service** a file declares is an external node, drawn beside the modules, with a `uses` edge from each file
  that declares it. An endpoint mentioned in another file gives that file no edge.
- A **library** is not a node. A module shows the frameworks and libraries of the registry it declares as tiles
  (logos on the module), and counts its other declared packages.
- A technology that is only mentioned is neither a node nor a tile.
- A store is a node of species `store`, with the type its link rule names.

A node with a registry logo carries the entry's id in `mark`. Without a logo the page draws the icon of the node's
species, where the species has one.

## Depth: opening and closing

- The first graph holds the top groups: the modules when the project has two or more, otherwise its directories;
  beside them the external services and «Tecnologie»; and, when `persone` is among the levels shown, the devices and
  applications of the explored interface.
- Opening a node replaces it, in place, with what it holds; everything else stays as it is. Closing brings the node
  back. A module or a directory opens into its directories and files, a file into its outermost symbols, a symbol
  into the symbols its lines hold, «Tecnologie» into its technologies, an application into its screens.
- Only what is opened is read: the first graph reads no file's symbols, and a symbol appears only inside its open
  file.
- A request to open an id the graph does not show, or that holds nothing to open, is refused.
- In the system map, opening a node shows what realizes it: an entity opens into its store keys with who writes and
  reads each, any other internal node into its files (`system_levels.inside`).

Opening and the nature filter are computed together, in one place, on the service (`app_view.view`), so the same
choices always give the same view:
[ADR](../adr/2026-12-12-build-the-map-on-the-service-draw-it-with-graphcanvas-and-elk-and-serve-it-on-one-transport.md). On the page, a node that stays
keeps its position when a group opens, closes or is filtered:
[ADR](../adr/2026-12-12-build-the-map-on-the-service-draw-it-with-graphcanvas-and-elk-and-serve-it-on-one-transport.md).

## Correspondences

A correspondence ties nodes of different natures that are the same thing seen from two sides:

- **realized by** (`members`): a system-map node and the files, symbols and stores that realize it. The same file
  can realize more than one node.
- **runs on** (`on`): a node and what it runs on, for example an application and its device. A module and the
  [Compose service that starts it](modules.md#the-module-a-compose-service-starts) have the same relation, though both are
  modules (`codice`).

In a system-map flow, a view at `fisico` puts a hidden node on what it runs on, and a view at `codice` replaces a
node with those of its files that the flow's links touch. Each node of such a view lists, under `also`, the same
thing at the other natures: its files, what it runs on, what runs on it.

## Nature filter

The filter shows the same view through one or more natures. It has two modes (`app_view.MODES`) and never opens a
group by itself. An asked nature that no node of the view has or holds is reported as absent (`absent`).

- **`highlight`**: every node stays; those that neither have an asked nature nor hold one are dimmed (`dim`). A
  closed group that holds nodes of an asked nature is lit and says how many (`lit`).
- **`hide`** keeps matching nodes and groups that hold them. It draws arrows through hidden nodes to the next
  visible node. A shared junction can stay dim when hiding it would multiply the number of arrows.

A projected arrow can combine several paths. It lists their intermediate nodes and supporting edges, with
their sites. Each path takes the weakest status among its [grouped edges](#summarised-arrows). The
same grouping applies to the paths. For example, a confirmed path and an inferred path give one
inferred arrow unless they are in conflict. Profiles and conflict flags stay separate. A path can
include common steps and steps of one profile. It combines conditions with `&&`. An arrow shows a
condition only when every path carries the same nonempty combination.

An arrow and a gap can refer to the same pair of nodes. The arrow keeps the evidence Daodan verified.
The gap `cyclic path verification exceeded 512 expansions` means a search through a cycle reached
its limit. Some supporting steps may be missing.
Switch from **Nascondi** (`hide`) to **Evidenzia** (`highlight`) to inspect the intermediate nodes.
See [Arrows through hidden nodes](../architecture/services/hidden-node-projection.md) for a checkout
example and the rules for cycles and shared junctions.

The page keeps the chosen natures and mode between visits. The graph of the App builds the levels `persone`,
`codice` and `fisico` (`app_view.SUPPORTED_LEVELS`), and `fisico` only beside `codice`; a flow of the system map can
be viewed at any of the five natures (`system_levels.view`).

## Compact view

The compact view draws every node as a small box with its logo, or the icon of its species, and its name, without
the detail line. The choice is one switch on the page, kept between visits with the nature filter.

## Summarised arrows

When a group is closed, the edges of what it holds rise to it.

- Between two nodes in view, the `confirmed` and `inferred` relations of one profile share one arrow.
  The weakest status wins. For example, one `inferred` relation and three `confirmed` ones give an
  `inferred` arrow in any order.
- A grouped arrow shows a condition only when every relation carries the same nonempty condition.
  When conditions differ or one is missing, the original conditions remain on the individual relations.
- The arrow counts links by kind, lists every relation reference and shows up to 20 cited sites
  (`app_view.EVIDENCE`). Even a relation beyond those 20 sites contributes to the status and counts.
- Opening the group replaces the arrow with the arrows that make it up.
- `uncertain`, `observed` and `declared` each form a separate group. Relations in conflict group separately
  by status (`app_view._edge_key`). The gaps stay.
- An edge whose two ends are inside the same closed node is not drawn.

## Following a flow across groups

A view of a flow gives its steps in order beside the graph. Each step keeps its endpoints at the
current grouping (a symbol's file, a file's closed group), the step that reached its source and its
proof. With the same `open`, `profile`, `natures` and `mode=hide` as the graph, the service can identify
the projected arrow carrying a hidden step in `edge`. When the step belongs inside a closed group or
no single arrow can be identified, `edge` is null and `edge_reason` explains why.

A closed group that the flow crosses lists where the flow enters it and where it leaves it. Arrows summed up on a
group do not prove a path through it: if a step enters the group at one end and an arrow leaves it from another,
and no edge inside the group joins the two, the path is listed as still to prove (`to_prove`). For example, if the
frontend calls A and B writes to the ledger, closing A and B into «Payments» shows two arrows; the path from the
frontend to the ledger holds only if an edge joins A to B.

With a profile selected, the view takes that profile's variant of the flow; a divergence shows its condition and
both of its sites.

## No limit

The map has no minimum and no maximum number of nodes. Nothing is cut in silence:

- A limit of computation is a [gap](gaps.md) that says what was left out. The envelope reads its inputs in lists of
  1,000 (`visual.LIMIT`): a longer list of paths is split, and a file with more symbols or calls than that records
  a gap. [Projection through hidden nodes](../architecture/services/hidden-node-projection.md#cost-and-limits)
  has no global step limit. A search for a simple path through a cycle that exceeds 512 expansions
  records a gap for that pair of nodes. Other searches continue.
- The service computes each view and sends only the nodes in view and their arrows; the page asks for the view
  again when a group opens.
- A group that holds more than 300 children (`app_view.BLOCK`) opens in blocks: the first 300 by name and a node
  «altri N» («N more») that holds the rest and opens into the next block in its place. No child is lost.
- A view too large for the page to [lay out in time](../../benchmarks/codebase-explorer/README.md#component) can be drawn
  in part, on request: what is nearest to the thing the person looks at, with the number of nodes left out in view.
  Choosing another thing moves the part. Its arrows keep their grade and evidence.

---

[Reading guide](../README.md#l2--concepts) · [How far can I follow a request? →](flows-and-links.md)
