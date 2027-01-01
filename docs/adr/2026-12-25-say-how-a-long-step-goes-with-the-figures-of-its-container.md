# Say how a long step goes with the figures of its container

- **Status:** Accepted
- **Date:** 2026-12-25

## Context

On `minimind` step 5 stayed on one line while `scip-python`'s container downloaded `torch` with its CUDA libraries, and
the person stopped the analysis. The page said which step ran, never whether anything was happening in it. Every
toolchain and build tool has steps like this one: a download, a compilation, an index.

## Decision

The step under way shows what its containers do, read from the engine and not from the tool
([how](../architecture/services/container-and-egress.md#how-a-long-step-goes)).

- **One measure for every tool.** CPU, memory, bytes received and bytes written of each running container, and for how
  long none of them moved (`machine.Machine.read`, `_quiet`). No reader of a tool's output is written for this.
- **It works or it stands still**, in words (`machineWork` in `viewer/app/machine.ts`): the least that is known of any
  long step, and said beside whatever more its tool counts. A tool's count that has just moved is a movement too. Where
  neither is known yet, neither is said.
- **The phase by name.** The phase that the container of an analyzer (step 5) or of an observer (step 7) is in, and the
  time it began, are a `progress` event with `within` (`Bus.within`).
- **No percentage** from these figures: they do not know how much is left.

## Alternatives considered

- Count the libraries `python_prep.py` installs with a line of its own in the log: it moved only when `uv` installed
  them one at a time, and said nothing of a single large download. It served one tool. Rejected by the owner.
- Read on the host the progress lines each tool prints for people: one reader per tool and per version, and private
  values in the lines.

## Consequences

- A long download and a stuck one are told apart on every step that runs in a container.
- The figures have the precision of `docker stats`, and exist where the machine's page does: on Windows.
- A tool's own count is a matter of [its integration](2026-12-25-return-the-finest-progress-each-tool-gives.md), and never
  of these figures.

## Evidence

- [`tests/test_machine.py`](../../tests/test_machine.py): `test_a_reading_says_for_how_long_nothing_moved_in_the_containers_that_run`,
  `test_the_bytes_that_keep_a_connection_alive_do_not_hide_a_container_that_stands_still`, and on a real engine
  `test_the_figures_of_a_real_container_move_while_it_downloads_and_stop_while_it_sleeps`
  (`DAODAN_CONTAINER_SMOKE=1 python -B -m pytest -q -s -p no:cacheprovider tests/test_machine.py -k real_container`),
  green on Windows with WSL 2 on [26 December 2026](https://github.com/acaprino/daodan/actions/runs/51931221576).
- `viewer/test/app-machine.test.ts`, `viewer/test/app-model.test.ts`, `viewer/test/browser.mjs`.

## Related

- [Return the finest progress each tool gives](2026-12-25-return-the-finest-progress-each-tool-gives.md)
- [Let a person turn Daodan's Linux machine on and off by hand](2026-12-25-let-a-person-turn-the-linux-machine-on-and-off-by-hand.md)
