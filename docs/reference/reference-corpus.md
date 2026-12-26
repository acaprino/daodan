# Reference corpus

[← Modules](../concepts/modules.md#the-reference-corpus) · [L4 · Tools and catalogs](../README.md#tools-and-catalogs) · [Real cases →](../real-cases/README.md)

The reference corpus is a set of public repositories, each with the answer a correct analysis should give for it,
written by reading the source at one commit. Daodan never writes a reference and no reference runs project code. The
vocabulary of a case (unit, `unit_key`, classification, edge kinds, command kinds) is defined in
[Modules, «The reference corpus»](../concepts/modules.md#the-reference-corpus); this page describes the files, the
tools under `tests/references/` and the rules they enforce.

## Layout of a case

A case is one folder, `examples/<case>/`. A folder counts as a case when it holds `graph.json`
(`real_references.cases`).

| File | Holds | Schema or shape |
| --- | --- | --- |
| `source.json` | Where the project is: `repo`, `commit` (40 characters), `licence`, `why` (what the case proves) | exactly these four fields |
| `system.json` | The system map with its flows: `case`, `root`, `commit`, `scope`, `made`, `nodes`, `flows`, `areas`, `packages`, `gaps` | the fields of `daodan/system-map/v1` plus `inside`, `what`, `proof`, `routes`, `registry`, `family`, `role` and `mode` on a node, `entries` and `effects` on a flow, `has` on a proof and on an arrow, and `id`, `when` and `next` on an arrow ([what follows a step](#what-follows-a-step)) |
| `graph.json` | What the steps should give below the map: `modules`, `module_edges`, `externals`, `entry_points`, `routes`, `external_calls`, `stores`, `config`, `gaps` | `daodan/real-graph-expected/v1`, exactly these fields with `schema` and `case` |
| `commands.json` | What tests, starts, builds, prepares, debugs, deploys, checks or maintains each module: `commands`, `environment`, `logins`, `gaps` | `daodan/real-commands-expected/v1`, exactly these fields with `schema`, `case`, `commit` and `made` |
| `expected.json` | The expectation for the pre-map. Every case has `units`, `frameworks`, `services` and `traps`; a case may also have `languages`, `excluded`, `workspace`, `toolchains`, `dependencies`, `needs`, `cases`, `unknown` and `connections` | no schema field; the checkers require the file and its `units` |
| `secrets.json` | Optional locations of credentials or lookalikes, with `secrets` and `gaps`. See [secret detection benchmarks](../../benchmarks/secret-detection/README.md). | `daodan/real-secrets-expected/v1`, exactly these fields with `schema`, `case`, `commit` and `made` |
| `<case>.daodan` | The project file of the case, generated from `source.json`, `system.json`, `graph.json` and `commands.json` | [Project file](../specs/project-file.md) |

The JSON files are the source. `<case>.daodan` is generated and never edited by hand. It is written from the four
files its row names: `secrets.json` never enters it, since a project file is what a model is given.

The App reads the [reference registers](../specs/project-file.md#the-apps-file-and-a-corpus-cases-file) with
`/api/app/project/records?kind=reference`. The command register retains variants, working directories,
launchers, prerequisites and source sites. Deployment, debug, check and maintenance declarations carry no permission to run.

## Tools

All are under `tests/references/`. None runs code of a project.

| File | Command | What it does |
| --- | --- | --- |
| `reference.py` | `python reference.py check EXPECTED.json PROJECT_ROOT` | Checks a system map against the project's files. With `commit` in the map, the files are read from that commit with `git ls-tree` and `git cat-file`. Exit code 1 when there is a problem |
| `reference.py` | `python reference.py pin EXPECTED.json PROJECT_ROOT [REPOSITORY_FOLDER ...]` | Binds a map to the commit each repository is at, moves a citation whose text moved to the nearest line that holds it, and writes the file back |
| `real_references.py` | `python tests/references/real_references.py` | Checks the shape of every `graph.json`, `commands.json` and `secrets.json`, with no checkout |
| `real_references.py` | `python tests/references/real_references.py CASE CHECKOUT` | Also checks every path, line and symbol the case cites, in a checkout at the commit of `source.json` |
| `real_references.py` | `python tests/references/real_references.py registry [OUT]` | Prints, or writes to `OUT`, the register of the commands of the corpus, from every `commands.json` |
| `project_files.py` | `python tests/references/project_files.py [--strict] [--from-cache DIR \| --from-existing] [CASE ...]` | Writes `<case>.daodan` with Daodan's own writer (`daodan/core/project_file.py`) |
| `verify_corpus.py` | `python tests/references/verify_corpus.py (--all \| --cases C1,C2) [--layers 1,2,3,4,5] [--cache DIR] [--json OUT]` | The read-only verifier in five layers, below |
| `flow_facts.py` | used by layer 5 | Compares what the App answers of a flow with the case's sheet of facts |
| `case_pages.py` | `python tests/references/case_pages.py [--out DIR]` | Writes the index of the corpus, or one page per case |

## Authoring a case

The agent `.claude/agents/reference-intake.md` writes, reviews and maintains a case by these steps and under three
rules: it never reads what Daodan produced, never runs code of the project and never writes the value of a secret.

1. Write `source.json`, `system.json`, `graph.json`, `commands.json`, `expected.json` and `secrets.json` by reading
   the source at the commit. `reference.py pin` binds `system.json` to the commit of a checkout.
2. Check the map with `reference.py check`, and the graph and the commands with
   `real_references.py CASE CHECKOUT`.
3. Generate `<case>.daodan` with `project_files.py`. It reads either a checkout, looked for as
   `<case>-<first 8 characters of the commit>-git` or `<case>-<first 8 characters>` in a folder `daodan-cases` beside
   the repository, or a cached file tree (`--from-cache DIR`, one `<case>.json` whose commit must be that of
   `source.json`). With no case named it writes every case that has `commands.json`. After a change of the format's
   schema, which refuses the files written before it, `--from-existing` writes each file again from the files and
   folders its own nodes name and its commit date, with no checkout and no cache.
4. Verify with `verify_corpus.py`.
5. Update the index with `case_pages.py`.

`project_files.py` records the source (`repository_uri`, `git_commit`, `git_committed_at`), the author `reference` and
the analysis version `reference`, with a configuration that says the file is a draft reference. Nodes are written with
the status `dedotto` (deduced), or `incompleto` (incomplete) for an unseen node, and edges with the grade `dichiarato`
(declared). Object ids are the same at every writing: a UUID from the case and the key.

## Rules a case must satisfy

### The system map (`reference.py`)

- Every node has a unique name, a valid type and position, a `what` and at least one `proof`; only an internal node
  has members, and it has at least one; an unseen node says where its files are.
- An external service, and only one, has `family`, `role` and `mode`. Only an external node has a `registry` id, and
  it is an id of the service registry; an id the registry does not hold is a note, not a problem.
- The map has exactly one internal root node, unless it gives a `title`; `inside` and `on` name nodes of the map, and
  `inside` never goes round in a circle.
- Each area says whether it is present. A flow has a unique name, an area declared present, valid types, arrows and
  at least one entry; every arrow joins two nodes of the flow, has `data`, `kind` and a `cite`; no node of a flow is
  left untouched by its arrows. An entry's kind is one of `ENTRY_KINDS`.
- A citation (a proof's `at`, an arrow's `cite`, an `evidence`) is `path` or `path:line`; `path::Symbol` is accepted
  only as a member of a node, and the file must name the symbol. The file is in the project and the line is in the
  file; a text given as `has` needs a line, is within 3 lines of it (`NEAR`), and the line is not empty. A file of
  secrets is never cited: the code that reads it is. A template such as `.env.example` may be cited.
- A package's `manifest` is a file.

#### What follows a step

The order of the arrows is only the order they are read in. What runs after a step is written in the source, so a flow
can say it: an arrow that others name has an `id`, unique in its flow, and `next` lists the steps that follow it.

| In `next` | It says |
| --- | --- |
| `{"to", "cite", "has"}` | The step `to` always follows. Several of them all follow, in no declared order |
| the same with `"when": "<condition>"` | It follows when the condition holds. Two conditions of one step can hold together |
| the same with `"else": true` | It follows when no `when` of the same step holds. A step has one at most |
| the same with `"when": null` and `"gap": "<what>"` | The destination is read in the source and its condition is not: `gap` is the `what` of a gap of the map |
| an empty list | Read in the source: the flow ends here |
| no `next` | Not verified yet. The App says so on the step |

`cite` and `has` are the line that decides the passage: with `when` or `else` the line of the condition, otherwise the
call or statement that leads on. They are checked and pinned like those of an arrow. A step no `next` names is a start of the flow. `when` on the arrow itself is
the condition the step exists under, such as a build option. An arrow `stessa informazione` is no step: it has no
`next` and none names it. A flow with no `next` at all keeps the list of its steps, and the App says nothing of what
follows what.

**Example.** In the example shop the order handler asks the fraud check, then saves the order as paid when the check
passes and as held otherwise. The step «ask the fraud check» has two `next`: one to «save as paid» with
`"when": "the check passes"`, one to «save as held» with `"else": true`. The App shows both branches under that step.
Without them it would list «save as paid» and «save as held» one after the other, as if both happened.

### The graph (`real_references.strict_shape`)

- The schema, the case name and the exact set of fields.
- Every module has a `description`, a `manifest` that is never null, and a classification that
  `module_taxonomy.validate_module_classification` accepts; no two units share an identity
  (`duplicate_unit_identities`).
- A technology is written by its registry id, not by an alias of `TECH_ALIASES`.
- Every edge has a kind of `MODULE_EDGE_KINDS`, ends that resolve to exactly one module each, and joins two different
  modules.
- An external with a `registry` id names an entry of the service registry that is not a framework or a library.
- An entry point's `module` resolves to exactly one module.
- In a checkout (`cited`): every place exists, a line is a non-empty line of its file, a symbol is written in its
  file, and a route's `at` line holds its path or its `literal`.

### The commands (`real_references.strict_commands_shape`)

- The schema, the case name and the exact set of fields.
- A command has a [kind](#the-kinds-of-a-command) among `tests`, `starts`, `builds`, `prepares`, `debug`, `deploys`, `checks`,
  `maintains` and a `source` among `ci`, `project`,
  `convention` (grade `dichiarato`, declared) and `proposal` (grade `proposto`, proposed); an `argv`, empty only
  beside a `launcher`; a `unit` that is a module of the graph, or null with `whole_system`; a `what`; and `in_daodan`
  equal to `not measured`.
- A declared command has `declared_in` and `has`. A proposal has `rests_on` and `why`, and no `declared_in`.
- `deploys` records only declared deployments and publications, including workflows that use an action instead of an
  executable. `checks` and `maintains` are declared too. None of the three satisfies a missing start, build or test.
  The `used_for` of a variable takes the same words, with `release` in place of `deploys`.
- A test names its `runner`; its `scope`, where given, is `unit`, `integration` or `ui`.
- An `interface` is a node of `system.json`. A `surface` is one of `registry_build.SURFACES`.
- A unit or target written by a name that two modules share is refused: the `unit_key` is required. A workspace unit
  owns no `starts` command.
- A module that runs has a `starts` and a `tests` command, its own or one that names it among its `targets`, or a
  gap of its own whose class says why for that kind (`LABELLED_GAPS`). An active module that does not run has a
  command that builds, tests or starts it, or a gap of its own. A support unit needs no command.
- An environment variable has one entry per name, with `secret`, `required`, `read_in`, `default_in`, `what`, and
  its units among the modules; `used_for` and `set_in` take their values from `USED_FOR`, `SET_IN_WHERE` and
  `SET_IN_HOW`. A variable a command needs is listed. [Who reads it and who sets it](#who-reads-a-variable-and-who-sets-it)
  says what each place means.
- A login has a method of `LOGIN_METHODS`, an account source of `ACCOUNTS` whose variables are listed, `at`, `has`,
  `what`, and a unit and interface that exist.
- A gap has `what`, `why` and a class of `GAP_CLASSES` (`daodan/core/delegated_tasks/commands.py`).
- In a checkout (`commands_cited`): every place exists, and the line a command or a login cites holds its `has`.

#### The kinds of a command

| Kind | What the command does |
| --- | --- |
| `prepares` | What a build, a test, a start or a publication needs first: installs, generates code that is not in the repository, creates, migrates or seeds a database, signs or packs what a publication takes, looks at the tools of the machine |
| `builds`, `tests`, `starts`, `debug` | Builds a product, runs its tests or benchmarks, runs it, or runs it under a debugger, a profiler or a script that drives it |
| `deploys` | Publishes or deploys, with the attestations and debug symbols of what it publishes, or announces a release |
| `checks` | Judges the sources, the dependencies or a finished product without running its tests: lint, format (also when it rewrites the files), type check, licences, spelling, links, size, dependency audits and outdated versions, the rules and reviews of pull requests, also when it closes one that breaks a rule |
| `maintains` | Acts on what already exists, or reads its state. In an installation: stops, updates or removes it, backs up, restores or deletes its data, opens a console, a local port, an administration command, the logs or a health check. In the repository: deletes build output, regenerates kept files, writes a new migration, moves versions, exchanges translations, turns test results into a report, keeps issues, pull requests and caches in order, reads the releases or what a changelog needs, draws what the sources depend on |

A command that drops or resets data is `maintains`, also when it creates the data again. A command that builds and publishes is
`deploys`. A build, a test or a start that also checks keeps its kind. Upkeep that rebuilds at the end, such as an update of the
dependencies, stays `maintains`. A version written only on the CI runner before a publication is `prepares`, one that is committed is
`maintains`. A generator of files kept in the repository is `prepares` when the declared build, test or start runs
it first. The gap `other_kind` holds what is no command of any kind, such as a help text or a bare pass-through to a tool, and a check or
upkeep that the project makes possible but writes no command for.

**Example.** The shop declares `npm run lint`, `npm run db:migrate` and `npm run db:reset`. The first is `checks`. The second is
`prepares`, because the server needs the tables. The third is `maintains`, because it deletes the orders before it creates the
tables again, and nobody should run it to get the shop ready.

#### Who reads a variable, and who sets it

| Field | The place |
| --- | --- |
| `read_in` | A line of the project that takes the value: code, a script, a workflow or a compose file that uses it or hands it on, or the call of a library that reads it inside the program. It is null when no line does |
| `set_in` | A line that gives the value, with `where` and `how`. A file that gives it on several lines may be cited once for each `how` |
| `default_in` | The line of the value in force when nobody gives another: in the program, its configuration file or its image |
| `documented_in` | A page or a comment that only names it |

A line that only sets the variable is never its `read_in`. `A=${A:-1}` does both: it is a `read_in`, and it may stand in
`set_in` and `default_in` too. A compose `env_file` line hands on the variables of its file that the program of that
container reads. With `read_in` null, `set_in` or `documented_in` has a place, and `what` names the outside program that
reads the variable (Git, Node, the JVM, the program of a container image) or says that nothing does. A library that reads
it inside the program, where the source does not tell which call makes it read, also leaves `read_in` null, and `what`
names the library. A line that removes a variable gives no value. A test that replaces the settings object, and not the
environment, sets no variable.

A variable is listed also when no line reads it, if the project sets it for an outside program or asks a person to set it.
Two kinds stay out: a name that only carries a value from one step of a workflow to the next, and a variable that a library
could read and that no file of the project names.

`how` is `literal`, `empty`, `secret` (a store of secrets), `reference` (the value of another variable, input or field) or
`variable` (a value computed there). Entries do not always keep the last two apart.

`where` says what kind of file sets it. Most values name the file (`ci`, `compose`, `dockerfile`, `env file`, `docs`). The others:

| `where` | The file |
| --- | --- |
| `deployment` | A manifest that runs the program somewhere: Kubernetes, Terraform, a platform's file |
| `template` | An example to copy, such as `.env.example` |
| `script` | A script or a task runner: a shell file, a Makefile, a `package.json` script, a build script in any language |
| `config` | The configuration of a tool or of a build: `devcontainer.json`, GoReleaser, `docker-bake.hcl`, a Flatpak manifest |
| `code` | The program's own code, which sets it for itself or for a process it starts |
| `test` | The code or the configuration of a test, such as `phpunit.xml` or `pytest_env`. A shell script or a page in a folder of tests is still `script` or `docs` |

**Example.** The shop runs `git clone` with `GIT_TERMINAL_PROMPT=0`, so that Git never asks for a password. No line of
the shop reads the variable: Git does. Its entry has `read_in` null, a `set_in` with `where: "code"` on the line that sets it,
and a `what` that names Git. A person who looks for where the shop reads it learns that it does not.

### The secrets (`real_references.secrets_shape`)

- The schema, the case name and the exact set of fields.
- A secret has `at` (a `path`, or a `path:line`), the `key` written to the left of the value on that line, a `label`
  of `SECRET_LABELS` (`provider_token`, `chosen_secret`, `placeholder`, `not_secret`: the labels of
  `benchmarks/secret-detection`), a `carrier` of `SECRET_CARRIERS` (the values of `where` above), a `variable` that is null or a variable of `commands.json`, and a `what`. It may say its
  `encoding`. No place and key is written twice.
- The value is never written. A reference to a secret kept elsewhere holds none and has no entry: it is a `set_in`
  of its variable in `commands.json`.
- `in_pact` says whether Daodan is expected to mask the entry: a `provider_token` anywhere, and a `chosen_secret`
  whose carrier is not `code`, `test` or `docs`. It is computed, not written, so the rule is in one place.
- A gap has `what` and `why`.
- In a checkout (`secrets_cited`): the place exists, its line holds the `key`, and no `what` or `why` of the register
  holds what is to the right of the key when that is 12 characters or more. A stand-in that repeats a key, a variable of
  the register or the name of the case is a name, and is accepted.

**Example.** A test of the shop has `api_token: "api_token"`. The entry names the key `api_token`, which is also the text on
the right, and is accepted. If its `what` copied a real token of 12 characters or more, the check would refuse it.

### The layers (`verify_corpus.py`)

| Layer | Checks | Needs |
| --- | --- | --- |
| 1 | `<case>.daodan` opens, passes `project_file.check`, builds an envelope, carries the source metadata, and equals what `project_files.py` generates from the JSON files | the files |
| 2 | Coherence across the files: the shape rules above, no reference dropped silently by the generator, stores and externals that agree, species that agree with the service registry, one root, and a navigable view | the files |
| 3 | Completeness against the repository's tree: every `manifest` is a file, every `root` exists, a workspace manifest at the root is covered by a module or named in a gap, no alias left, the unit roots of `expected.json` equal to those of the graph | the file tree of the commit, from GitHub or from `--cache` |
| 4 | Veracity against the commit: every cited path, line, `has`, symbol and route literal | the files of the commit, from GitHub |
| 5 | What the App answers of a flow: every critical fact of the case's sheet has its step or is the line of a passage, and the steps lead from one to another as the source does, under the same conditions. A case without a sheet has nothing to compare | the files |

The default is layers 1, 2 and 3, so a default run reads the file tree from GitHub or from `--cache`. The exit code
is 1 when any selected layer finds an error; `--json` writes the full report.

#### The sheet of facts of a flow

`tests/references/flow_facts/<case>.json` holds what a person has to learn from one flow of the case: its `flow`, the
`commit` and the `facts`, each with its line (`at`, `has`), the conditions it is `under` and the facts it comes right
`after`. It is written from the source by someone who has not read the case's `system.json`: a sheet copied from the
reference would only confirm its mistakes. The two meet on the lines, never on the words, and the order the steps are
listed in does not count. Where the map cites the other end of the same call, `same` lists that line. `left_out` gives
the reason a fact has no step, and `beyond` the lines of true steps the sheet does not have. These, with `conditions` and
`unsaid`, are added when the sheet is compared with the map, each verified in the source; `flow_facts.py` defines them.

**Example.** In the shop, the sheet says that `pay()` calls the bank only when the order has a total above zero. If the
reference loses that condition, or swaps the two ways out of the check, layer 5 names the fact and the condition. If the
steps are only listed in another order, it says nothing.

## Generated pages

`docs/real-cases/README.md` is written by `python tests/references/case_pages.py` and never edited by hand. It has one
row per case: the case with a link to its folder, `repo`, the first 8 characters of `commit`, whether the case has
`commands.json`, and `why`, all from `source.json`.

With `--out DIR` the same tool writes into `DIR` one `<case>.md` per case and an index that links them. A page is the
whole of `source.json`, `system.json`, `graph.json` and `commands.json` in 18 fixed sections; an empty section says
`None.`. These pages are not tracked in the repository.

## What runs where

| Where | What | When |
| --- | --- | --- |
| Verify, job `linux` (`.github/verify.json`) | `pytest` on `tests/test_module_taxonomy.py` and the five test files of `tests/references/`: `test_reference.py`, `test_real_references.py`, `test_case_pages.py`, `test_project_files.py`, `test_verify_corpus.py` | every push to `develop`, every pull request into `develop`, and by hand (`.github/workflows/verify.yml`) |
| Nowhere for now: its launcher, `benchmarks/module-runtime/corpus.py`, starts Modal, which is no longer used | `benchmarks/module-runtime/modal_corpus.py` on shards of the cases of `examples/`, then `benchmarks/module-runtime/summarize.py`, which alone summarizes an earlier run | after its [conversion](../backlog.md#8-prove-che-aspettano-la-conversione-da-modal) |

In Verify, `test_real_references.py` requires the five cases of its `COMPLETE` tuple to be there and checks every
case of `examples/` on the files alone: `source.json` has its four
fields and a 40-character commit, `system.json` names the same case and commit, `expected.json` is there, and the
graph, the commands and the secrets have no shape problem. The other tests exercise the tools on small projects they write
themselves. `test_verify_corpus.py` also runs layer 5 on the cases that have a sheet of facts. Verify does not run the other layers on the
corpus and reads nothing from GitHub: layers 3 and 4 are run by hand.

See [Development](../development.md) for the checks of the repository as a whole.
