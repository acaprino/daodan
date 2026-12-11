# Accept hardening gaps inside the container perimeter, never at the host boundary

- **Status:** Accepted
- **Date:** 2026-12-09

## Context

Daodan is a code-analysis tool, not a high-security environment. Its isolation already goes beyond what such a tool
needs: a dedicated Kiri container, no host bind mount, `.env` values replaced with the network off, and a default-deny
egress proxy. A review of the container path listed many further hardenings, each possible and each costly against
Daodan's real risk: TLS interception, a strict header list on the `apt` path, a non-root user on every phase, image
pulls through the proxy, capped logs and approval pauses. One listed case did reach the host: the model engines' CLIs
(`claude`, `codex`, `command`, stdio `mcp`) were resolved with `shutil.which` and started in the project folder by
default, where a binary the project planted could run.

## Decision

The owner separates two kinds of case.

1. **The host boundary is never relaxed.** Nothing of the analysed project runs on the host, and the container gets
   no host mount ([Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)). A case that touches the boundary is fixed, never accepted. The engine case was closed: host
   programs resolve only from absolute `PATH` entries (`tree_scope.program`, `engines._program`), engine CLIs start by
   default in an empty temporary folder, and tests plant binaries to prove it
   (`tests/test_codebase_map_host_programs.py`).
2. **Secondary hardening inside or around the perimeter is an accepted limit.** Each one is listed with its severity,
   its place in the code, its smallest fix and why it stays, and is reopened only on a concrete case met on a real
   project, never for completeness.

The lists are [Isolation gaps and limits](../architecture/services/container-and-egress.md#isolation-gaps-and-limits)
and [Known secret holes](../architecture/services/secrets-and-masking.md#known-secret-holes).

## Alternatives considered

- Close every listed hardening gap now: disproportionate to the tool's purpose, and some fixes break what works
  (TLS interception breaks certificate pinning).
- Accept a host-boundary case as a trade-off: excluded by [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md).

## Consequences

- Accepted when decided: the blind TLS relay to canonical registries ([Relay TLS tunnels without interception](2026-12-09-relay-tls-tunnels-without-interception.md)), client headers forwarded on the `apt`
  path, the unconfined BuildKit daemon ([Run the rootless BuildKit daemon unconfined, as a documented exception](2026-11-30-run-the-rootless-buildkit-daemon-unconfined-as-a-documented-exception.md)), the image's default user (root on Daodan's images) on unsplit
  phases, image pulls outside the proxy, restores other than Node's that run build logic, DNS, UDP and gateway
  isolation not measured, uncapped logs and approval pauses, approvals in user-writable files, model endpoints
  outside the egress policy, tools without a SHA-256 pin, and anonymous `VOLUME` volumes surviving removal.
- A new hardening gap found in a review enters the list with its smallest fix; it does not block the work.
- A listed case that turns out to reach the host leaves the list and is fixed.

## Evidence

- [`docs/known-limits.md`](../known-limits.md): «Regola di confine», «Casi conosciuti accettati», «Chiusi perché
  toccavano il confine host»
- [Isolation gaps and limits](../architecture/services/container-and-egress.md#isolation-gaps-and-limits)
- [`tests/test_codebase_map_host_programs.py`](../../tests/test_codebase_map_host_programs.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Use Daodan's own zero-dependency egress proxy](2026-11-27-use-daodans-own-zero-dependency-egress-proxy.md)
- [Relay TLS tunnels without interception](2026-12-09-relay-tls-tunnels-without-interception.md)
- [Run the rootless BuildKit daemon unconfined, as a documented exception](2026-11-30-run-the-rootless-buildkit-daemon-unconfined-as-a-documented-exception.md)
- [Leave no project file out for its name; mask secrets with Secretlint where a text leaves](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-with-secretlint.md)
