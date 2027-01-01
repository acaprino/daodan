# Let a person turn Daodan's Linux machine on and off by hand

- **Status:** Accepted
- **Date:** 2026-12-25

## Context

On Windows Daodan's engine is a WSL 2 distribution, `daodan-kiri`
([Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)).
It was on for one operation at a time: whoever needed it took `engine.lock`, started it and terminated it at the end.
Nothing showed the person whether it was on, what it used or what its containers printed, and a machine that an
interrupted analysis had left on could be turned off only from a terminal. The owner asked for the control Docker
Desktop gives: consumption, logs, start and stop.

## Decision

The App's place «Macchine» shows the machine and turns it on and off (`daodan/core/machine.py`, `Machine`; the routes
under `/api/app/machine` in `daodan/core/app.py`).

- **«Avvia» leaves it on with its lock free** (`container.own_engine(kept=True)`). It stays on until the person turns
  it off, closes Daodan, or starts an analysis. The analysis takes the lock, terminates the distribution and starts it
  again for itself, as it does with what an interrupted run left, and turns it off at its end.
- **«Spegni» turns it off always and at once**, with no confirmation, whatever works in it. The selected analysis is
  stopped first (`engine_pass.stop_pass`), so its run stays selected and can be started again. The machine goes off
  even when that analysis cannot be stopped, and the person reads why. Turning it off never waits for a reading that
  gets no answer.
- **Closing Daodan turns off a machine turned on by hand**, unless an operation holds it (`Machine.close`).
- **Reading starts nothing.** A machine that is off is only listed. The page finds out whether the lock is held
  without taking it (`machine._busy`), so it never turns away an analysis that asks for it.
- **A container's lines are shown only where its run says they hold no private value** (`container.hold_phase`), and
  after the common secret check (`container._checked_output`). In every other case the page says why they are not
  shown.
- Only `daodan-kiri` is ever read, started or stopped, never another distribution of the user's.

## Alternatives considered

- Ask for a confirmation, or refuse «Spegni» while an operation uses the machine: rejected by the owner.
- Keep `engine.lock` while the machine is on by hand: every analysis would be refused until the person turned it off.
- Leave the machine on after Daodan closes: rejected by the owner; it would hold memory with no window that shows it.
- Stop the analysis with `MapService.stop`: it closes the run, and «Rianalizza» could not start it again.

## Consequences

- An operation that is not the selected analysis, such as one started from the command line, loses its containers and
  its process goes on: it reports the failed steps, and a later step can turn the machine on again.
- The analysis that takes the machine over restarts it, so turning it on first does not make an analysis start sooner.
- A bare `password=…` in a container's lines is not masked: the common detector has no rule for it.
- The page works on Windows only. Elsewhere it says that the machine is not available: on Linux the engine lives
  inside the analysis ([ADR](2026-12-08-start-kiri-on-linux-as-root-with-pivot-root-and-a-cgroup-leaf.md)).

## Evidence

- [`tests/test_machine.py`](../../tests/test_machine.py): `wsl.exe` is a function of the test; only the engine's lock is
  the real one, on Windows.
- On the owner's PC, on 25 December 2026: turned on in about 4 s, consumption and lines read, an invented token masked,
  turned off.
- On another Windows with WSL 2, on [26 December 2026](https://github.com/acaprino/daodan/actions/runs/51931221576): on by
  hand and still on after 90 seconds, off by hand, taken over by an operation and off at its end.
- In Daodan's window there, [«Spegni» in step 7 of the analysis of chi](https://github.com/acaprino/daodan/actions/runs/51936559504):
  the machine was off in 0.9 seconds, the page said «Analisi fermata», and «Rianalizza» made the analysis to its end.

## Related

- [Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)
- [Say how a long step goes with the figures of its container](2026-12-25-say-how-a-long-step-goes-with-the-figures-of-its-container.md)
- [Mask with one catalogue of pinned rule sources, run in Daodan's own engine](2026-12-16-mask-with-one-catalogue-of-pinned-rule-sources-run-in-daodans-own-engine.md)
