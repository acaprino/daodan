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
| The replay | [`replay.py`](replay.py), started by [`windows-containers.yml`](../../.github/workflows/windows-containers.yml) |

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
| `ENGINE`, `GAP`, `INDEX` | What the step reports at the end |

```sh
gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/scip-indexing/replay.py::test_replay[3]'
```

**Example.** The shop's API restores 200 packages in 4 minutes, and its indexer writes the index in 1. A third program
then asks the type checker about every member of every file. If the container ends during that last part, the lines show a
finished `index.scip` beside a process that is still working: the index was there, and the time went elsewhere.

## Decision rule

Written on 1 January 2027, before the first run.

- **One case, one run.** A case that fails is repeated alone.
- **A cause is named** only when a run shows the phase and the process that held the time, or the tool's own error.
  What the code makes possible is a hypothesis until then.
- **A repair stands** when the frozen `evidence30` case, whose expectations and 2400 seconds do not change, ends by itself
  with the index of every language whose indexer completed, and with the reason for what is missing.
- **No state is promoted.** A language goes from `partial` to `fresh` only when what made it partial no longer happens.
