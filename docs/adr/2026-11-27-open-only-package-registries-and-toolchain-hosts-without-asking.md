# Open only package registries and toolchain hosts without asking

- **Status:** Accepted
- **Date:** 2026-11-27

## Context

The egress proxy ([Use Daodan's own egress proxy, and fetch for clients that open no tunnel](2026-12-24-use-daodans-own-egress-proxy-and-fetch-for-clients-that-open-no-tunnel.md)) lets a few hosts through without a question so that dependency restores work; every
other host asks ([Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)). That list must be small, explainable and not chosen case by case. Wikipedia's list
names package managers but gives no hosts. Daodan's tools also fetched toolchains from hosts outside the registries,
and some hosts take arbitrary uploads (GitHub and its download hosts, container registries), which would make an
allowed host an exfiltration channel. The owner decided host by host which of the hosts Daodan's tools used become
canonical and which ask.

## Decision

`daodan/data/package-managers.json` is the only list of hosts the proxy opens without asking (`egress.REGISTRIES`,
passed to `egress_proxy.EgressPolicy`). There is no other fixed whitelist: a host passes without asking in every
project only by entering this file.

- `managers`: the package managers of Wikipedia's «List of software package management systems», revision 1379970373
  of 13 October 2026, read on 24 November 2026 (`source`, `read`). Only the managers a Linux container restores
  dependencies with are kept, plus Go modules.
- `toolchains`: the download hosts of the language toolchains that Daodan's tools fetch (Node.js, Go, Rust, .NET, JDK
  vendors, mise, uv and others).
- Hosts are written by hand: Wikipedia gives none. An `http://<host>` entry is an apt archive, opened only on port 80
  for its archive paths.
- Hosts that take uploads beyond a package publish (GitHub, container registries) and generic hosts
  (`storage.googleapis.com`, `aka.ms`, CDN fronts) stay out: like any other host, they open only once a person approves
  them in the App, for the project or for one analysis.

## Alternatives considered

- A fixed whitelist of Daodan's own beside the registries: rejected; it would contradict the rule that every
  non-canonical host asks.
- Canonical GitHub hosts (used by mise, vcpkg, Bazel, Temurin, npm dependencies): rejected; they take uploads, so they
  always ask.

## Consequences

- Registries still accept a package publish, and their tunnels are not inspected ([Relay TLS tunnels without interception](2026-12-09-relay-tls-tunnels-without-interception.md)).
- Projects whose toolchains or dependencies come from GitHub ask until a person approves those hosts for the project.
- Tests check that `container.REGISTRIES` holds exactly the file's hosts, names only, with no GitHub, `ghcr.io`, Docker
  or listed generic host, and that those hosts ask. Reading a newer Wikipedia revision is a manual update that changes
  the pinned `source`.

## Evidence

- [`daodan/data/package-managers.json`](../../daodan/data/package-managers.json)
- [Container isolation and egress firewall](../architecture/services/container-and-egress.md#network-egress-with-approval),
  «Network egress with approval»
- [`tests/test_codebase_map_container.py`](../../tests/test_codebase_map_container.py)
  (`test_the_registries_are_the_hosts_of_the_package_managers_file`),
  [`tests/test_codebase_map_egress.py`](../../tests/test_codebase_map_egress.py)
  (`test_the_canonical_hosts_pass_and_every_other_host_asks`)
- `benchmarks/registry-hosts/` (removed from the tree on 30 November 2026; in git history,
  `git log -- benchmarks/registry-hosts`)

## Related

- [Use Daodan's own egress proxy, and fetch for clients that open no tunnel](2026-12-24-use-daodans-own-egress-proxy-and-fetch-for-clients-that-open-no-tunnel.md)
- [Relay TLS tunnels without interception](2026-12-09-relay-tls-tunnels-without-interception.md)
- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)
- [Keep network answers as a log in the project's `.daodan`, applied only where the person approved them](2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md)
