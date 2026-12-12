# Use Daodan's own zero-dependency egress proxy

- **Status:** Accepted
- **Date:** 2026-11-27

## Context

The preparation, then the only container phase with a network, sits on an internal network whose only exit is a proxy
(later every phase does, [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)). The proxy must open only `CONNECT` to port 443, allow plain HTTP only to apt archives
under `/dists/` and `/pool/`, take its allowlist from the caller, never resolve a refused name (DNS from an untrusted
container is an exfiltration channel), never open an allowed host towards a private, loopback or link-local address,
and report each refusal as `{host, port}`.

Two candidates were measured on a real container with the same probe rows: the in-house script then in
`container.py`, and Stripe's Smokescreen v1.0.1 (MIT, release and image attested), pinned by digest with an `enforce`
ACL. The rule, written before the measurement: Smokescreen wins only if, alone, it leaves no red row; otherwise the
in-house script is extended to resolve the allowed host, refuse a non-global address and connect to that IP. The
in-house script scored 41 of 44, Smokescreen 40 of 44: it let `CONNECT` through on ports 80, 8443 and 22 and forwarded
plain HTTP on any path.

## Decision

Daodan's egress proxy is its own module, `daodan/core/egress_proxy.py`: Python standard library only, no import from
`daodan`, no regular expression, no default allowlist (`EgressPolicy`, `EgressProxy` and the CLI `main` default to
`()`), and a self-contained source that runs through `python -c` in minimal containers (`script_source`,
`container_exec_command`). Policy and persistence stay in `daodan/core/egress.py`, which passes the canonical hosts at
initialization (`egress.POLICY`).

- `CONNECT` only to port 443 of an allowed or approved host, resolved by the proxy and connected by a public IP only
  (`is_public_ip`, `connect_public`).
- Plain `GET` or `HEAD` only to an allowed `http://` apt archive under a safe `dists/` or `pool/` path
  (`is_apt_archive_path`), one request per connection.
- Anything else gets `403 Forbidden` without resolving the name; concurrent connections are bounded
  (`MAX_CONNECTIONS`).

## Alternatives considered

- Smokescreen v1.0.1: opens non-443 ports of an allowed host, forwards plain HTTP on any path, cannot express the apt
  path exception and cannot hold a connection awaiting interactive approval.
- Squid: no path-scoped apt exception without external helpers.
- mitmproxy: intercepts TLS, which is not needed ([Relay TLS tunnels without interception](2026-12-09-relay-tls-tunnels-without-interception.md)).
- OpenSnitch: needs `CAP_NET_ADMIN`, NFQUEUE and eBPF in the kernel, and filters IP packets after DNS.
- Two proxies in a row: excluded by the rule.

## Consequences

- Daodan maintains the proxy; its isolation (no imports, no regex, empty default allowlist), IP and apt guards and the
  hold protocol are tested.
- The connection hold that interactive approval later needed ([Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)) fit the in-house proxy (`DAODAN_ASK`).
- The extended proxy passed every probe row at the isolation gate (44 of 44).
- Literal loopback apt archives stay allowed by default (`allow_loopback_archives=True`), a listed low-severity gap.

## Evidence

- `benchmarks/egress/` README, «Proxy: criteri», and `results/proxy-script.json`, `results/proxy-smokescreen.json`
  (removed from the tree on 30 November 2026; in git history, `git log -- benchmarks/egress`)
- [Standalone egress proxy](../architecture/services/container-and-egress.md#standalone-egress-proxy-egress_proxypy)
- [`tests/test_egress_proxy.py`](../../tests/test_egress_proxy.py)

## Related

- [Relay TLS tunnels without interception](2026-12-09-relay-tls-tunnels-without-interception.md)
- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)
- [Open only package registries and toolchain hosts without asking](2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)
