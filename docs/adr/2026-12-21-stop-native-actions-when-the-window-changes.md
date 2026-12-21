# Stop native actions when the window changes

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

The ordinary desktop visit queues controls from a single reading. Qt can still
invoke a button on a hidden window. Tk, Qt and GTK can all invoke an old
button when another top-level window opens alongside the first one. In each
case the original path, role and caption can still match.

## Decision

After the first attempt in an ordinary batch, `pressWindow` in
[`app.cjs`](../../daodan/core/dynamic/app.cjs) checks the private display
before each further attempt. The original X11 ID must be the only viewable
top-level input/output window. [The probe](../../daodan/core/dynamic/window_probe.py)
uses python-xlib and stops looking after a second match. On a replacement,
an ambiguous display or a missing answer, skip the rest of the batch and
report one gap. Keep the earlier results. The native reader still checks
the control itself. The guided visit keeps its own checks on fresh references.

## Alternatives considered

- Matching the title fails on legitimate renames and on duplicate titles.
- Asking only for the first visible ID misses a second window above the first.
- Stopping after any press loses valid actions on the same window.

## Consequences

The ordinary visit leaves newly revealed controls for another reading.
A transient window can conservatively end the batch. The check is an
observation before dispatch. The display can change again before delivery.
Control replacement within one window needs separate evidence.

## Evidence

[Five visits per toolkit on three private displays](../../benchmarks/gui-atspi/README.md#remaining-actions-from-a-previous-window)
