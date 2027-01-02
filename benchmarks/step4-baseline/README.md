# Step 4 without a model: the zero line

## Question

What did steps 1 to 4 find on [`examples/`](../../examples/) before asking a model?
The [comparison](../step4-value/README.md) uses this baseline for the four questions
studied on 27 December 2026 (`daodan.ui`, `runnable`, `stack_review`, `hosts`).

## Component

`daodan/core/pipeline/__init__.py` (`FindModules`), the function that prepares the input of each task in
`daodan/core/delegated_tasks/` (`runnable.given`, `stack_review.build`, `hosts.given`) and
`daodan/core/visual.py` (`build_envelope`). [`baseline.py`](baseline.py) calls them as they are and changes nothing in
`daodan/` or `examples/`.

## Method

[`baseline.py`](baseline.py) has four commands. [`test_baseline.py`](test_baseline.py) checks its rules offline.

```bash
python benchmarks/step4-baseline/baseline.py capture --mode fast --shard 1/4        # one record per case
python benchmarks/step4-baseline/baseline.py compare                                # writes summary.json, offline
python benchmarks/step4-baseline/baseline.py verify                                 # schema, stubs, secrets, examples/
python benchmarks/step4-baseline/baseline.py export-daodan linkding /elsewhere/linkding-no-ai.daodan
python -B -m pytest benchmarks/step4-baseline/test_baseline.py tests/references/test_real_references.py -q
```

It needs `daodan/core/requirements.txt`, `keyring`, `tree-sitter-python`, Git and the network: the checkout of each
case and, the first time, the pinned Stack Analyzer and the Node.js that runs it.

### Capture

- **`fast`** (`fast_scan=True`, no runner) runs the static readers and the Stack Analyzer. Nothing of a project runs.
- **`container`** (`fast_scan=False`) also runs the project's build tools, in Kiri and nowhere else. A host they ask for
  is answered «consenti una volta», for that analysis only, and the answer is in the record. Without Kiri the case is
  `blocked`, the command ends with 2 and nothing is written. A tool that gave nothing in the container is printed with
  its cause, and `summary.json` lists its case in `incomplete`.
- **No model.** The process loses every setting of an engine, a profile or a task and every variable that ends like a
  key. Its work folder is a new empty one, so no `settings.sqlite` turns a profile on. After step 4, `ui.json`,
  `runnable-box.json`, `compose-services-box.json`, `stack-review-box.json` and `hosts-box.json` must be absent or `stub`,
  else the case fails.
- **Resuming.** A case with a record of the same `commit`, `daodan_commit` and `scan_mode` is skipped, unless
  `--force`. A fast capture never replaces a container record. `--cases a,b` and `--shard k/N` choose the cases;
  `--work DIR`, outside the repository, keeps each checkout and snapshot.

**Example.** A computer has a profile saved in Daodan and `DAODAN_ENGINE` set. The capture of a shop starts with
neither, and its AI records are stubs. If one said `ran`, the shop would get no record and the line would say
`ModelAnswered`.

### In Kiri, on GitHub Actions

Only when the owner asks for it ([rule](../../docs/development.md#real-proofs)). Kiri needs cgroup v2, which a cloud
session does not have. The test `test_container_capture` has one item per case, with its shard in the name (`s01` to
`s32`, 7 or 8 cases each). Each case leaves its record as `<case>.log`, which the workflow keeps for 14 days.

```bash
# One case first, then the 32 shards. The runs queue by themselves.
gh workflow run windows-containers.yml --ref develop \
  -f 'tests=benchmarks/step4-baseline/test_baseline.py -k "container and s07-linkding"'
for k in $(seq -w 1 32); do gh workflow run windows-containers.yml --ref develop \
  -f "tests=benchmarks/step4-baseline/test_baseline.py -k \"container and s$k\""; done

# For each finished run: its records, checked again, then the comparison.
gh run download <run-id> -n logs -D /elsewhere/step4/<run-id>
python benchmarks/step4-baseline/baseline.py capture --from /elsewhere/step4
python benchmarks/step4-baseline/baseline.py compare
python benchmarks/step4-baseline/baseline.py verify
```

A case that failed is red in its run, with the cause, and is started again alone, by the name the run prints
(`s03-fd`: a name without its shard can be part of another). A job ends after 150 minutes, and pytest on Windows ends
with a case that passes its own limit or breaks the interpreter: the later cases of the shard then have no record and
no red line. The container line is complete when `fast.by_case` in `summary.json` lists only `netnewswire` and
`wikipedia-ios`, which [Windows cannot check out](#limits).

Before a decision, read the cause of each case in `incomplete`. One of the project, such as an install that fails, is
what an analysis finds too, and the record stays. One of the computer, such as a lack of memory or a registry that
refuses, means that the case is started again and imported with `--force`.

**Example.** On one shard Maven Central refuses a request, and the shop's Maven modules are missing from its record. The
run prints the refusal and the shop is in `incomplete` with `maven: failed`. Counted as it is, a model that names those
modules would get credit for a gap of the network.

### What a record holds

`cases/<case>.json`, schema `daodan/step4-baseline/v1` (`schema()` in `baseline.py`, which allows no other field):

| Block | Zero line of | Content |
| --- | --- | --- |
| `meta` | | Commits, mode, times, SHA-256 of the four records, state of each pre-map source, network answers, gaps by kind |
| `runnable_baseline` | `runnable` | One row for each module `runnable.given` would show, with counts in place of the commands. `has_tool_start`: a start or an image is declared for it |
| `ui_baseline` | `daodan.ui` | The surfaces the technologies show in each folder, the starts of the pre-map, the `applicazione` and `dispositivo` nodes of the map |
| `stack_baseline` | `stack_review` | Technologies and libraries of each module, and how many questions `stack_review.build` would open with no budget |
| `hosts_baseline` | `hosts` | The literal sites of the catalogue's hosts, and the hints by basis (`domain`, `variable`) |

A record never holds a line of a project, a value or an address. Of a command it keeps the program and the SHA-256 of
the whole, because any later word can be a password. A library whose name is a command line is left out for the same
reason: at the Daodan of these records the tasks of a `deno.json` were packages (corrected 28 December 2026). Each file also passes Daodan's secret rules
(`secret_mask`) before it is written, when it is imported and in `verify`.

**Example.** A shop declares `node server.js --token abc`. The record says `node` and a digest. If the
reference has the same command, `compare` finds the same digest without knowing the token.

### What `compare` counts

The reference is `graph.json`, `commands.json`, `system.json` and `expected.json` of the case. `container` and `fast`
stay apart in [`summary.json`](summary.json), with the sums, the ratios of the sums and every case's own counts.

- **Modules and starts.** A unit is found by the rule of [`module-discovery`](../module-discovery/README.md).
  `programs_*` are the units with `runnable: true`; `false_start_support` and `false_start_module` are found units with a
  tool's start that are not programs, by `category`. `ambiguous` are the modules with no start, which only `runnable`
  tells apart; `ambiguous_with_names` have a name to propose one from.
- **Interfaces.** An interface is a pair of folder and surface. The expected ones are the `surfaces` of the units; the
  given ones come from the technologies and from the starts. `interfaces_missing` is the most `daodan.ui` can recover.
  `apps_covered` are the units of kind `app` with at least one of their interfaces. A project with no surface in any unit
  or start is in `projects_without_interface`, and each surface given to it is false. `applications_*` and `devices_*`
  are totals of the nodes, not matches: `system.json` gives those nodes no folder.
- **Starts.** An expected command is covered by a start in the same folder with the same words, or declared at the same
  line. `starts_with_surface_*` are those with a surface. `start_units_*` are the units with at least one expected start;
  `starts_given_unmatched` cover no expected one; `image_plans` are starts from an image, which have no words to compare.
- **Technologies.** Names become registry ids as in the corpus's own project files (`*_unresolved_name`: no id, or more
  than one). `module_*` compares the `technologies` of each found unit with those of its module, `project_*` those of all
  units with the project's, and `externals_*`, `frameworks_*` and `services_*` the project's own lists.
  `externals_mentioned_only` have only a mention. `*_extra` are the ids the tools add. A language, build tool or
  toolchain the reference gives the unit is never extra, and is expected only when its `technologies` name it too.
- **Omissions.** An omission is a name of the reference, with an id or without one, that a found unit's module does not
  have; `omissions_in_libraries` are those its libraries already name, with no id. `questions_*` are what
  `stack_review.build` would open.
- **Hosts.** `externals_literal` are the expected services with a literal site, `externals_with_catalogue_host` those
  the catalogue has a host for: the others can never have a site. `externals_hinted_only` have only a hint and
  `externals_outside_registry` have no registry id. `technologies_not_external` have a site and are no
  external of the reference.

**Example.** A shop's reference has a web page in `web` and an Android app in `phone`. The tools show `web` a web
surface and give `tools` a desktop one. One interface of two is covered, one is missing and one is extra.

## Decision rule

The original rules below were fixed on 27 December 2026 before counting.
The [28 December decision](../../docs/adr/2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)
keeps all four integrations. The thresholds now guide the choice of evidence and wording.

1. **What is compared.** A task's answer is compared with the zero line of the same case, `commit`, `daodan_commit` and
   `scan_mode`. A `fast` record never stands in for a `container` one: it runs no build tool, so it says what the map
   holds before the container and leaves more to find than an analysis does. Only `container` records promote or switch
   off a task.
2. **Gain.** For a task on a case, net gain is the items it corrects minus the items it breaks, median of three runs.
   An item is a unit's start (`runnable`), a pair of folder and surface (`daodan.ui`) or a technology of a module
   (`stack_review`), as `compare` counts it.
3. **On.** A task stays on, or is promoted, when its net gain is above zero in at least two projects, the sum over all
   projects is above zero, and pooled precision falls by no more than two points below the zero line.
4. **Off.** A task is proposed to the owner for switching off when its net gain is zero or less over all projects, or
   when the room the zero line leaves it is under 5% of the expected items: there is nothing worth a call.
5. **`hosts`** adds no item: it says in which context a site stands. The zero line gives the sites it is asked about,
   and with no site on a case its call is not worth making there.

**Example.** The zero line of a shop finds a start for 6 of its 8 programs and gives one to its test project. A
`runnable` answer gives the two missing programs their start and takes away the wrong one, but calls a library a
program. Its net gain there is 3 − 1 = 2.

## Result

**Container, 2026-12-27**: 252 of 254 cases, Daodan `57c49bbc`, Kiri `0.3.2`, on `windows-2025` runners of GitHub
Actions. Every AI record was absent or a stub. A case took 4.4 minutes at the median and 32 at most. The figures are
sums over the 252 cases, from `container` in [`summary.json`](summary.json).

| Task | What the tools find | What they leave | Not in the reference |
| --- | --- | --- | --- |
| `runnable` | 1,788 of 2,063 units (87%); a start for 357 of 515 programs (69%) | 93 found programs without a start, 65 in units not found; 1,367 modules without a start | 462 starts on units that are no program: 367 `support`, 95 `module` |
| `daodan.ui` | 109 of 346 interfaces (32%); 371 of 2,941 start commands (13%), in 225 of 809 units | 237 interfaces, 2,570 commands; no `applicazione` or `dispositivo` node, against 624 and 425 | 238 interfaces the reference does not have; on the 36 projects without one, a single false `desktop` (tqdm) |
| `stack_review` | 3,681 of 4,409 technologies in the project (83%), 6,629 of 9,418 in their module (70%), 76% in the found units | 3,229 of 8,841 omissions already named by a library of the module; 9,076 open questions: 5,759 `scope`, 1,807 `omission`, 1,510 `conflict` | 4,479 technologies of a found unit (precision 60%), 1,145 of the project (81%) |
| `hosts` | A literal site for 153 of 2,369 external services (6%), and of the 337 whose host the catalogue has (45%) | 651 sites in 84 projects, no hint in any | 5 technologies with a site that are no external service |

**What the container adds**, on the same 252 cases. The fast records are of the same day, Daodan `b0728881`, and are in
Git at `13dd86cd`.

| | Fast | Container |
| --- | --- | --- |
| Units found | 408 (20%) | 1,788 (87%) |
| Projects with no unit found | 155 | 8 |
| Programs with a start | 62 (12%) | 357 (69%) |
| Interfaces found | 46 (13%) | 109 (32%) |
| Start commands covered | 320 (11%) | 371 (13%) |
| Technologies in their module | 1,866 (20%) | 6,629 (70%) |
| Technologies in the project, sites of hosts | 3,681 and 651 | the same |

What it says for each task, before any answer of a model:

1. **`runnable` has more starts to take away than to add.** 462 found units have a start and are no program for the
   reference; 93 found programs have none. Of the 367 `support` units, 226 are examples (`axum`, `iced-lib` and
   `ratatui-lib` hold 145 of the 367). The 95 `module` units are libraries and plugins.
2. **`daodan.ui` has the most room.** Two interfaces of three are missing. The tools also give 238 the reference does
   not have, so more than two of the three given are extra.
3. **`stack_review` has more room in the modules than in the project.** The container adds no technology to the project,
   which still misses 728 of 4,409 (17%). It puts those found in their modules. The found units still miss 2,039 with a
   registry id: 1,080 are in the project but not in that module, 959 are nowhere.
4. **`hosts` can be asked in 84 projects.** In the other 168 its call has nothing to read (rule 5).

The tools leave room to `runnable` (31% of the expected items), `daodan.ui` (68%) and `stack_review` (30%): each has
something to gain on these records.

**Eleven cases are in `incomplete`**: a tool gave nothing in the container, and the case counts with what the others
gave. Ten were run twice with the same outcome. `bruno` gave its record once, and two later runs gave none.

| Cases | What failed |
| --- | --- |
| `bootzooka`, `navidrome`, `nx-examples`, `plausible` | `npm-installed` and `tsc` (and `nx`): the copy of the project was not given to the user of the container |
| `litestar-fullstack`, `microbin`, `plausible`, `wallabag` | `buildkit`: its setup ended with no message |
| `nowinandroid` | `gradle`: the preparation reached its time limit |
| `eshop` | `npm`: no Node.js release the tool lists satisfies `20.x` |
| `gin-vue-admin` | Seven tools: Docker Compose could not resolve the `.env` files |
| `bruno` | `lerna`: the network proxy of the run did not start. Two later runs filled the disk of the runner |

## Limits

- **Some definitions were corrected after the counts were seen**, on the findings of an independent review: a language,
  build tool or toolchain of the reference is no longer extra (module precision of the fast records from 46% on the first 56 cases to
  53% on all), a library held under its registry id is no longer an omission, and a start covers only its own line. The
  decision rule did not change.
- **The fast line is lower than an analysis.** Most build tools answer only in the container. Without them many
  projects have only the virtual module `project`, so their units count as missing. Rule 1 follows from this.
- **Two cases have only a fast record.** The projects of `netnewswire` and `wikipedia-ios` have files with a `"`, `<` or
  `?` in the name, which Windows does not allow, so Git cannot check them out on its runners.
- **One run of each case.** `primer-react` broke the Python interpreter of the runner twice (access violation while
  reading JSON) and gave its record the third time. On 2 January 2027 it broke 10 of 11 runs of
  the [Node comparison](../mercury-kiri/README.md#node-overrides-in-kiri), with two revisions of Daodan on Python 3.13.17. The
  trace ends in Python's JSON decoder, called by `iter_inventory` in `snapshot_store.py`. The likely cause is
  [a fault of tree-sitter 0.26.0](../../docs/upstream-gaps.md#register-of-forks-and-gaps): it frees memory still in use on a
  workflow of this project, and the process ends later, somewhere else. Daodan avoids it since `d248b6f3`.
- **The reference was written by reading the source.** It names what matters, not everything: a technology or a surface
  the tools add can be right and still count as extra. Precision is a floor.
- **The digests identify a snapshot, not a result.** The four records hold times and folders of the run, so two captures
  of one case differ in `digests` and `seconds` and in nothing else.
- **`daodan_commit` is the last commit that changed `daodan/`.** In the shallow clone of GitHub Actions it is the commit
  checked out, which `capture --from` replaces when the clone it runs in has that commit.
- **A name is not always resolved.** Where the corpus's resolver does not know a name, or finds it twice, the name is
  left out of the recall, even when the registry has the technology under another one (Tailwind CSS, Amazon S3).
- **The hints have no grammar.** `technologies.json` says on which basis a hint rests and in which file, not in which
  language it was read.
- **`compare --cases` writes nothing.** It prints those cases, so that `summary.json` always covers the corpus.
