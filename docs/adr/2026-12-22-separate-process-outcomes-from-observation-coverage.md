# Separate process outcomes from observation coverage

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

A server can answer with a failing page while another page is usable.
A desktop application can open a dialog without exposing any controls.
An untargeted command can finish or keep working without a listener.
Treating these as the same outcome loses evidence for the next analysis.

## Decision

Keep the ownership checks and two HTTP probes in `dynamic/app.cjs`.
For a plain TCP check, use the same session and socket ownership checks.
One unambiguous listener can supply a missing port. A connection alone
does not supply an HTTP response code. Record the default web surface
as a fallback. Keep a driver timeout distinct from an application exit.
Record the final probe path and response status, excluding query data.
If output masking covers part of the probe, discard the probe and report
`output_withheld`. Preserve independent evidence of the start and mark the
observation partial. A masked listener warning still prevents a positive inference.
A response on the verified listener proves service under the existing
gateway exceptions. Preserve the exploration of other paths. In
`dynamic._app`, issue a partial observation receipt when the probe
reports an error or exploration failed, including an unread window. Treat an initial X11 dialog or transient window
as partial even when the reader can dismiss it.

When Chromium reports a main-document response, preserve its status.
A failed page or an HTTP error makes that launch's exploration partial.
Retain the error on the observed screen. An interval marker can signal
only a recorder that announced readiness after installing its handler.
Without one, report missing call evidence and leave the server running.

For process launches with no declared surface, port, pod or observed
listener, `dynamic.runner.outcome` records `completed` after exit zero
or `running` when the driver had to stop a live process at the deadline.
The default web probe alone does not establish a web requirement.
Failed required checks still leave a start `not_verified`.

Keep process launches sequential. When several process servers answer
during exploration, report that they ran separately. This leaves Kiri's
managed service lifecycle intact.

**Example.** Cedar starts a script that loads settings before running tests.
The settings are missing and the script exits with code 1. The person sees
where setup stopped and that there is no evidence of a test running.

A failed Python wrapper retains its observed calls when a recorded process
and a pytest or unittest summary show that tests ran. The wrapper owns
its exit code. Keep the error and the diagnostic when that evidence is absent.

## Alternatives considered

- Requiring a successful home page would discard working routes behind
  the same listener.
- Launching arbitrary process commands concurrently could mix test state
  and introduce port collisions without proving which services depend on
  each other.
- Classifying processes by script names would misclassify wrappers.

## Consequences

A process alive at the end of observation may still be stalled. No worker
health or successful communication between separate starts is inferred.
The existing observation receipt distinguishes partial evidence from a
fully observed start. A failed wrapper still carries its original exit code.

## Evidence

[W3 startup controls](../../benchmarks/minimum-product/w3.md#startup-outcomes)

[Wrappers stopping in setup](../../benchmarks/module-runtime/README.md#distinguishing-setup-errors-from-tests-that-ran)

## Related

[Try a module's start whatever its tests say](2026-12-18-try-a-modules-start-whatever-its-tests-say.md)
