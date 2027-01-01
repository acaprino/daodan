# Where step 5 spends its time, and what it keeps when a part of it fails

## Question

[Evidence30](../service-hosts/evidence30.md) ended four of its 30 projects at its own 2400 seconds and got no
TypeScript index from a fifth. Which phase held the time or lost the index? What does step 5 keep of a project when one
part of an analyzer fails or runs out of time?

## Component

| Part | Code |
| --- | --- |
| The pass and one process for each analyzer | [`daodan/core/engine_pass.py`](../../daodan/core/engine_pass.py) |
| One container run: its phases, limits and outputs | [`daodan/core/container.py`](../../daodan/core/container.py) |
| The indexers | [`daodan/core/indexers/`](../../daodan/core/indexers/) |
| The replay of a real project | [`replay.py`](replay.py), started by [`windows-containers.yml`](../../.github/workflows/windows-containers.yml) |
| What scip-python ends, by package version | [`packages.py`](packages.py), started by the same workflow |
| The graph of a program on one long line | `test_a_program_on_one_line_gives_the_same_graph_in_the_same_time` in [`test_codebase_map_code_graph.py`](../../tests/test_codebase_map_code_graph.py) |

## Method

The replay takes a case of the frozen cohort by its number, checks the same commit out and runs steps 2 to 5 in Daodan's
own Kiri on a hosted `windows-2025`. No model answers, no command of the project starts and no label is read. Each public
host the analysis asks for gets «allow once» for that analysis and is printed.

While step 5 runs, a thread reads the engine from outside every 30 seconds and prints each line at once. A run that its
time limit ends has then already said what it was doing.

| Line | What it says |
| --- | --- |
| `EVENT` | An analyzer started, opened a phase or ended, from the analysis's own journal |
| `PHASE` | A phase ended: its outcome, exit code and seconds, from the run's own record |
| `BOX`, `WORK`, `OUT` | The container's figures, the processes that worked since the last look, what the indexer has written |
| `PROXY` | The run's way out to the network: whether it is up, its memory and what it carried |
| `ENGINE`, `GAP`, `INDEX` | What the step reports at the end. `phases` of `ENGINE` is the field of `engine-report.json`: each phase with its seconds and outcome, then `graph` and `store`, Daodan's own work |
| `STACK` | In `test_where`: where the analyzer's own Python process is, every 30 seconds |
| `DENSE` | In `test_where`: the files with the most references on one line |

```sh
gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/scip-indexing/replay.py::test_replay[3]'
```

`test_corpus[bank-of-anthos]` replays a project of `examples/` in the same way, by its folder's name: the cohort has no
project for the indexers of Java, Kotlin, Go, C#, Rust, C and C++.

`test_where` does the same and looks inside an indexer that does not end. After 150 seconds it opens Node's own
inspector in the container ([`where.mjs`](where.mjs)), prints the functions under way as `WHERE` lines and, after the
second look, ends that process so that the other analyzers go on. It changes the result of the case, so it
is for finding a cause and never for a score.

**Example.** The shop's API restores 200 packages in 4 minutes, and its indexer writes the index in 1. A third program
then asks the type checker about every member of every file. If the container ends during that last part, the lines show a
finished `index.scip` beside a process that is still working: the index was there, and the time went elsewhere.

`packages.py` gives Daodan's own Python indexer small programs on exact versions of numpy and scipy, and whole published
packages. It says which versions end, what the index names of them, and how long scip-python stays silent while it goes
on. A version whose behaviour changes fails its case.

```sh
gh workflow run windows-containers.yml --ref develop -f tests=benchmarks/scip-indexing/packages.py
```

## Decision rule

Written on 1 January 2027, before the first run.

- **One case, one run.** A case that fails is repeated alone.
- **A cause is named** only when a run shows the phase and the process that held the time, or the tool's own error.
  What the code makes possible is a hypothesis until then.
- **A repair stands** when the frozen `evidence30` case, whose expectations and 2400 seconds do not change, ends by itself
  with the index of every language whose indexer completed, and with the reason for what is missing.
- **No state is promoted.** A language goes from `partial` to `fresh` only when what made it partial no longer happens.

## Result

### The five cases

The frozen `evidence30` ended at 2400 seconds for the whole analysis, steps 2 to 8. The replay measures step 5 alone, on
the repaired code. Cases 3, 21 and 24 have scip-python from
[the owner's fork](../../docs/adr/2027-01-01-install-scip-python-from-the-owners-fork.md).

| Case | Before, in `evidence30` | What held it | Step 5 now |
| --- | --- | --- | --- |
| 3 | No end in 2400 s ([run](https://github.com/acaprino/daodan/actions/runs/53132026606)), nor in 8000 s ([run](https://github.com/acaprino/daodan/actions/runs/53149726382)) | Indexing: [the types of numpy 2.6.0](#python-the-types-that-never-end), in three Python projects | 141 s ([run](https://github.com/acaprino/daodan/actions/runs/53191099553)) |
| 21 | No end in 2400 s ([run](https://github.com/acaprino/daodan/actions/runs/53132064889)) | The same, in one Python project | 512 s ([run](https://github.com/acaprino/daodan/actions/runs/53191101738)) |
| 22 | No end in 2400 s ([run](https://github.com/acaprino/daodan/actions/runs/53132038257)), nor in 8000 s ([run](https://github.com/acaprino/daodan/actions/runs/53149760056)) | The graph: [programs written on one line](#a-program-on-one-line) | 942 s ([run](https://github.com/acaprino/daodan/actions/runs/53169814475)) |
| 24 | No end in 2400 s ([run](https://github.com/acaprino/daodan/actions/runs/53132075633)) | Indexing: the types of numpy 2.6.0 | 376 s ([run](https://github.com/acaprino/daodan/actions/runs/53191103841)) |
| 13 | 266 s, and no TypeScript index ([run](https://github.com/acaprino/daodan/actions/runs/53129465337)) | Preparation: a configuration [Nuxt generates](../../docs/reference/build-tools/tsc.md) was missing | 143 s, every index fresh ([run](https://github.com/acaprino/daodan/actions/runs/53158999939)) |

With the published scip-python and its second run without type stubs, the same three took 669 s
([run](https://github.com/acaprino/daodan/actions/runs/53163530435)), 656 s
([run](https://github.com/acaprino/daodan/actions/runs/53163532503)) and 635 s
([run](https://github.com/acaprino/daodan/actions/runs/53163534850)). With the fork no second run started.

What each language has now, and why some stay partial:

| Case | Fresh | Partial |
| --- | --- | --- |
| 3 | | Python: two packages have no wheel for its Python |
| 21 | | Stylesheets, TypeScript, JavaScript and Python: the secret check withheld the values of `.env.example`. Python also lacks three packages |
| 22 | Stylesheets | TypeScript and JavaScript: one folder asks for another Node. Python: five packages have no wheel |
| 24 | Stylesheets, TypeScript, JavaScript, Svelte | Python: the pinned packages have no wheel for its Python |
| 13 | Stylesheets, TypeScript, JavaScript, Vue | |

Cases 3, 22 and 24 name no Python version, so Daodan takes the latest stable one, 3.15, for which their old pinned
packages publish no wheel. Each missing package is a `restore_failed` gap.

An earlier replay of case 22 ([run](https://github.com/acaprino/daodan/actions/runs/53166016413)) lost the network during
one Yarn restore, after 136 MB (`connect EHOSTUNREACH`). Its stylesheets were `partial` with that cause, and the rest of
the step went on. Neither later run of the case lost it.

The frozen cases, each alone, with their own expectations and 2400 seconds for steps 2 to 8. Each meets every
expectation of its label.

| Case | Whole analysis | Index | Answer | Run |
| --- | ---: | --- | --- | --- |
| 3 | 373 s | partial | complete | [53193724117](https://github.com/acaprino/daodan/actions/runs/53193724117) |
| 21 | 728 s | partial | complete | [53193730181](https://github.com/acaprino/daodan/actions/runs/53193730181) |
| 22 | 1,475 s | partial | complete | [53169643812](https://github.com/acaprino/daodan/actions/runs/53169643812) |
| 24 | 592 s | partial | complete | [53193736184](https://github.com/acaprino/daodan/actions/runs/53193736184) |
| 13 | 377 s | fresh | complete | [53169628466](https://github.com/acaprino/daodan/actions/runs/53169628466) |

Before the fork, cases 3, 21 and 24 took 895 s ([run](https://github.com/acaprino/daodan/actions/runs/53169620730)), 1,082 s
([run](https://github.com/acaprino/daodan/actions/runs/53169636019)) and 905 s
([run](https://github.com/acaprino/daodan/actions/runs/53169651221)), with the same answers.

### The other indexers

Projects of `examples/` in containers, on the repaired code. They have no «before»: they show that each indexer ends and
that what is missing has its cause.

| Project | Step 5 | Fresh | Not fresh |
| --- | ---: | --- | --- |
| klaxon ([run](https://github.com/acaprino/daodan/actions/runs/53177401445)) | 385 s | Kotlin, Java, JavaScript | |
| tinyxml2 ([run](https://github.com/acaprino/daodan/actions/runs/53177403732)) | 195 s | C++, Python, JavaScript, stylesheets | |
| fd ([run](https://github.com/acaprino/daodan/actions/runs/53178929966)) | 116 s | Rust | |
| cjson ([run](https://github.com/acaprino/daodan/actions/runs/53178932313)) | 92 s | Python | C, `partial`: two makefiles of the tests Unity carries compile nothing |
| bank-of-anthos ([run](https://github.com/acaprino/daodan/actions/runs/53174867831)) | 262 s | Java, JavaScript, stylesheets | Python, `partial`: a pinned package has no wheel |
| microservices-demo ([run](https://github.com/acaprino/daodan/actions/runs/53174872373)) | 551 s | Go, JavaScript, stylesheets | C#, `partial`: MSBuild's messages on a test project. Python, `partial`: two services pin different versions of protobuf. Java, `unavailable`: its build asks for JDK 21, and only a Dockerfile names a version, which Daodan does not resolve |
| kuvasz ([run](https://github.com/acaprino/daodan/actions/runs/53174870134)) | 365 s | Python, JavaScript, stylesheets | Java and Kotlin, `failed`: a plugin of its Gradle build asks for the `.git` folder, which the copy in the container leaves out |

### A program on one line

Case 22 holds its built frontend: files of 158 KB with one line of 16,900 references. Its indexers had ended after
9 to 11 minutes with 73 MB of index, and Daodan was still building the graph an hour and 48 minutes later. It read the
whole line again to convert each column and to find each call's name, so the time grew with the square of the line.

One program of 2,000 functions, with 22 references each and letters outside ASCII, gives the same graph in three forms
([run](https://github.com/acaprino/daodan/actions/runs/53170582862), the last column with the code of `develop` at
`6092a0af2`):

| Form | Now | Before |
| --- | ---: | ---: |
| On many lines | 2.4 s | 2.6 s |
| On one line | 2.5 s | 250.9 s |
| On one line, saved with the mark of its encoding | 2.5 s | 255.2 s |

On the real project the graph and its store now take 296 of the 942 seconds.

### Python: the types that never end

Cases 3, 21 and 24 have one cause. `test_where` found each scip-python in the same line for as long as it looked, with
180 to 360 calls open. They alternate between `numpy.ndarray.__getitem__` and `numpy._typing._nested_sequence` in the
function that compares a class with a protocol (`assignClassToProtocol`). All three got numpy 2.6.0, which had been out
for four days: 3 and 21 leave its version open, and the 1.26.4 that 24 asks for has no wheel for Python 3.15. The memory
stayed near 1 GB and the downloads had ended.

The published scip-python 0.6.8 never ends there. Daodan first answered with a second run, which starts after 180 silent
seconds or an error and reads the packages without their type stubs. It now also installs
[a fork with Pyright's repair](../../docs/adr/2027-01-01-install-scip-python-from-the-owners-fork.md), and keeps the
second run for what still does not end.

`packages.py` gives Daodan's own indexer small programs on exact versions, on Python 3.13 where no other is named
([the fork](https://github.com/acaprino/daodan/actions/runs/53191097417), on `b840eb15`,
[the published release](https://github.com/acaprino/daodan/actions/runs/53174865662), on `26aed367`):

| Installed | The program | Names of the package, published | Names, fork | How it ends with the fork |
| --- | --- | ---: | ---: | --- |
| numpy 1.26.4 and 2.0.2 on Python 3.12, 2.1.3, 2.2.6, 2.3.5, 2.4.6 | `np.mean`, `np.max` and a pandas filter on a page | 13 | 13 | The first run ends |
| numpy 2.5.5 | The same | 15 | 15 | The first run ends |
| numpy 2.6.0 | The same | 6, second run | 13 | The first run ends |
| numpy 2.6.0 on Python 3.15 | `np.mean`, `np.max` | 3, second run | 5 | The first run ends |
| numpy 2.6.0 | `np.sqrt`, `np.dot`, `np.argsort`, slices | 4 | 4 | The first run ends |
| scipy 1.18.1 with numpy 2.5.5 | `scipy.signal.get_window` | 3, second run | 3 | The first run ends |
| scipy 1.18.1 with numpy 2.5.5 | `scipy.cluster.hierarchy.linkage` | 10, second run | 10 | The first run ends |
| scipy 1.18.1 with numpy 2.6.0 | The same two | 3 and 10, second run | 3 and 10 | The first run overflows the stack, then the second |

With the fork each container run took 49 to 66 s, its restore included. The two programs the published release never
ended took 211 and 203 s.

The fork's own workflow compares the two packages on one `np.mean(x)` with numpy 2.6.0
([run](https://github.com/acaprino/scip-python/actions/runs/53190380339)): its package ends in 2 s, and the published one
is still working after 120 s.

**Example.** The shop's `stats.py` calls `np.mean(prices)` on numpy 2.6.0. Before the fork its Python waited three
minutes and was `partial`. Now the first run ends it in seconds. The shop's `filters.py` calls scipy with the same
numpy: it still needs the second run, and Python is `partial`.

The choice of the second run came from trials of scip-python alone, on `ubuntu-latest`
([first](https://github.com/acaprino/daodan/actions/runs/53160357994),
[second](https://github.com/acaprino/daodan/actions/runs/53161344126),
[third](https://github.com/acaprino/daodan/actions/runs/53164132071),
[fourth](https://github.com/acaprino/daodan/actions/runs/53164387922)).
Their script is not kept, and their counts include every name. They compared, on the page of all three cases with numpy
2.6.0, what each way keeps of the 74 names that numpy 2.5.5 gives:

| Way | Names | numpy's |
| --- | ---: | ---: |
| The packages without their `.pyi` files (Daodan's second run) | 70 | 6 |
| No installed packages | 58 | 0 |
| The published file with the repair of Pyright 1.1.317 | 72 | 13 |

On the two scipy pages the second run keeps every name: 18 on `linkage` and 5 on `get_window`, as many as the repaired
file gives where it ends. The repair leaves the index of sqlalchemy (286,266 occurrences) and pandas (1,128,573)
identical.

The longest silence on whole packages, each with its requirements installed
([run](https://github.com/acaprino/daodan/actions/runs/53191097417)). All three give the whole index at the first run:

| Package | Files | Seconds | Longest silence | Memory |
| --- | ---: | ---: | ---: | ---: |
| pandas | 1,440 | 569 | 35 s | 7.2 GB |
| sympy | 1,532 | 448 | 17 s | 7.0 GB |
| sqlalchemy | 258 | 119 | 11 s | 2.0 GB |

Daodan waits 180 seconds, five times the longest. With the published release sympy needed the second run, because some of
its files use scipy, and took 456 and 930 s ([first](https://github.com/acaprino/daodan/actions/runs/53174865662),
[again](https://github.com/acaprino/daodan/actions/runs/53177756556)). In a third run the container found 5 GB free,
Node's heap ended at 399 of its files, and sympy had no index, with that cause
([run](https://github.com/acaprino/daodan/actions/runs/53169180210)). The fork does not change what a large project needs.
