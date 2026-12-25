# Relay TLS tunnels without interception

- **Status:** Accepted
- **Date:** 2026-12-09

## Context

The egress proxy ([Make the run's proxy the transparent gateway of its network](2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md)) decides on the
host a client names, the server name of its TLS greeting, and then relays the TLS connection. Canonical
registries such as `registry.npmjs.org` and `pypi.org` also accept uploads, so in principle a malicious dependency
could `PUT` or `POST` data to an allowed registry inside that connection. Seeing that traffic would need TLS interception, a
CA inside the container, or a read-only mirror run by Daodan. TLS interception had already been set aside when the
proxy tool was chosen (27 November 2026), and the owner had accepted on 28 November 2026 that runs reach canonical
registries that also take publishes.

## Decision

The proxy does not intercept TLS: a TLS connection to an allowed host is relayed blind, greeting included
(`egress_proxy.relay`), whether it arrives at port 443 or through a `CONNECT :443` tunnel, and the risk of uploads to
allowed registries is accepted. Daodan limits what could leave
instead: no host file enters the container, tracked `.env` values become placeholders before project code starts
([Leave no project file out for its name; mask secrets with Daodan's engine, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)), and hosts that take uploads beyond a package publish stay out of the canonical list ([Open only package registries and toolchain hosts without asking](2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)).

## Alternatives considered

- TLS interception with an internal CA in the container: breaks certificate pinning and adds disproportionate
  complexity.
- A read-only registry mirror or proxy managed by Daodan: disproportionate for a code-analysis tool that is not a
  high-security environment.

## Consequences

- An allowed host can receive data inside a relayed connection; this is a listed accepted limit.
- The limit is reopened only on a concrete case ([Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)).

## Evidence

- [Isolation gaps and limits](../architecture/services/container-and-egress.md#isolation-gaps-and-limits)

## Related

- [Make the run's proxy the transparent gateway of its network](2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md)
- [Open only package registries and toolchain hosts without asking](2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)
- [Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)
- [Leave no project file out for its name; mask secrets with Daodan's engine, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
