# Step 4 without a model: the zero line

## Question

What do the tools of steps 1 to 4 find by themselves on every case of [`examples/`](../../examples/), with no model
set, and how much is left for each of the four AI tasks of step 4 (`daodan.ui`, `runnable`, `stack_review`, `hosts`)?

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
  `blocked`, the command ends with 2 and nothing is written. If Kiri runs some tools and not others, for lack of memory
  say, the case fails with the cause: half a container record would leave more to a task than an analysis does.
- **No model.** The process loses every setting of an engine, a profile or a task and every variable that ends like a
  key. Its work folder is a new empty one, so no `settings.sqlite` turns a profile on. After step 4, `ui.json`,
  `runnable-box.json`, `stack-review-box.json` and `hosts-box.json` must be absent or `stub`, else the case fails.
- **Resuming.** A case with a record of the same `commit`, `daodan_commit` and `scan_mode` is skipped, unless
  `--force`. A fast capture never replaces a container record. `--cases a,b` and `--shard k/N` choose the cases;
  `--work DIR`, outside the repository, keeps each checkout and snapshot.

**Example.** A computer has a profile saved in Daodan and `DAODAN_ENGINE` set. The capture of a shop starts with
neither, and its four AI records are stubs. If one said `ran`, the shop would get no record and the line would say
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
with a case that passes its own limit: the later cases of the shard then have no record and no red line. They are in
`not_captured` of `summary.json`.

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
the whole, because any later word can be a password. Each file also passes Daodan's secret rules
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
  or start is `without_interface`, and each surface given to it is false. `applications_*` and `devices_*` are totals of
  the nodes, not matches: `system.json` gives those nodes no folder.
- **Starts.** An expected command is covered by a start in the same folder with the same words, or declared at the same
  line. `start_units_*` are the units with at least one expected start; `starts_given_unmatched` cover no expected one;
  `image_plans` are starts from an image, which have no words to compare.
- **Technologies.** Names become registry ids as in the corpus's own project files (`*_unresolved_name`: no id, or more
  than one). `module_*` compares the technologies of each found unit; a language the reference gives the unit is neither
  expected nor extra. `project_*` compares those of all units, and `externals_*`, `frameworks_*` and `services_*` those
  of the project. `declared_extra` are the project's technologies the reference names nowhere. An omission is a
  technology of a found unit that its module does not have; `omissions_in_libraries` are those its libraries already
  name, with no registry id. `questions_*` are what `stack_review.build` would open.
- **Hosts.** `externals_literal` are the expected services with a literal site, `externals_with_catalogue_host` those
  the catalogue has a host for: the others can never have a site. `technologies_not_external` have a site and are no
  external of the reference.

**Example.** A shop's reference has a web page in `web` and an Android app in `phone`. The tools show `web` a web
surface and give `tools` a desktop one. One interface of two is covered, one is missing and one is extra.

## Decision rule

Written on 2026-12-27, before any count.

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

The fast line is complete. The container line has no record yet: it waits for the owner's request to run
[the shards](#in-kiri-on-github-actions), and until then no task can be promoted or switched off (rule 1).

**Fast, 2026-12-27**: all 254 cases, Daodan `b0728881`, Stack Analyzer `1.27.6-daodan.32`, in a cloud session. No case
failed and every AI record was a stub. A case took 8 seconds at the median and 238 at most. The figures are sums over
the corpus, from [`summary.json`](summary.json).

| Task | What the tools find | What they leave | Not in the reference |
| --- | --- | --- | --- |
| `runnable` | 413 of 2,103 units (20%); a start for 62 of 518 programs (12%) | 55 found programs without a start, 401 in units not found; 497 modules without a start | 85 starts on units that are no program: 56 `support`, 29 `module` |
| `daodan.ui` | 46 of 349 interfaces (13%); 320 of 2,949 start commands (11%), in 214 of 817 units | 303 interfaces, 2,629 commands; no `applicazione` or `dispositivo` node, against 634 and 428 | 66 interfaces the reference does not have; on the 36 projects without one, a single false `desktop` (tqdm) |
| `stack_review` | 3,695 of 4,425 technologies in the project (84%), 1,879 of 9,521 in their module (20%), 81% in the found units | 902 of 2,111 omissions already named by a library of the module; 7,328 open questions: 4,840 `scope`, 2,313 `omission`, 175 `conflict` | 1,706 technologies of a found unit (precision 52%), 1,236 of the project (79%) |
| `hosts` | A literal site for 153 of 2,384 external services (6%), and of the 339 whose host the catalogue has (45%) | 651 sites in 84 projects, no hint in any | 5 technologies with a site that are no external service |

What it says today:

1. **Units come first.** 156 projects have no unit found and 153 have only virtual modules, because Cargo, .NET, Gradle,
   Go and Maven answer in the container. 88% of the programs with no start and 94% of the technologies missing from a
   module are in units nobody found. No answer of a model can be judged there before the container line.
2. **Inside the found units the tools already hold most technologies** (81%) and add many the reference does not name
   there (precision 52%). Some are right ([limits](#limits)), so `stack_review` is also judged on what it removes.
3. **`hosts` has a site to be asked about in 84 projects of 254.** In the other 170 its call has nothing to read
   (rule 5).

## Limits

- **Three definitions were corrected after partial counts**, on the findings of an independent review: a language of the
  reference is no longer extra, a start covers only its own line, and names with no id are called unresolved. The
  decision rule did not change.
- **The fast line is lower than an analysis.** Most build tools answer only in the container. Without them many
  projects have only the virtual module `project`, so their units count as missing. Rule 1 follows from this.
- **The reference was written by reading the source.** It names what matters, not everything: a technology or a surface
  the tools add can be right and still count as extra. Precision is a floor.
- **The digests identify a snapshot, not a result.** The four records hold times and folders of the run, so two captures
  of one case differ in `digests` and `seconds` and in nothing else.
- **`daodan_commit` is the last commit that changed `daodan/`.** In the shallow clone of GitHub Actions it is the commit
  checked out, so a container record made there names a later commit than a fast one of the same code.
- **A name is not always resolved.** Where the corpus's resolver does not know a name, or finds it twice, the name is
  left out of the recall, even when the registry has the technology under another one (Tailwind CSS, Amazon S3).
- **A project can keep a tool from running in Kiri.** Where Compose refuses a tracked `.env`, that tool stays `not_run`
  in a container record too, because that is what an analysis of the project gives.
- **The hints have no grammar.** `technologies.json` says on which basis a hint rests and in which file, not in which
  language it was read.
- **`compare --cases` writes nothing.** It prints those cases, so that `summary.json` always covers the corpus.
