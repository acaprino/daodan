# Use Daodan's own egress proxy, and fetch for clients that open no tunnel

- **Status:** Accepted
- **Date:** 2026-12-24

## Context

Every phase that runs project code sits on an internal network whose only exit is a proxy
([Scope host decisions and waiting to one analysis](2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)).
The proxy must open only port 443 of a host somebody allowed, and plain HTTP only to apt archives under `/dists/` and
`/pool/`. It takes its allowlist from the caller, never resolves a refused name (DNS from an untrusted container is an
exfiltration channel), never opens an allowed host towards a private, loopback or link-local address, and reports each
refusal as `{host, port}`.

Two candidates were measured on a real container with the same probe rows: an in-house script and Stripe's Smokescreen
v1.0.1 (MIT, release and image attested), pinned by digest with an `enforce` ACL. The rule, written before the
measurement: Smokescreen wins only if, alone, it leaves no red row; otherwise the in-house script is extended to
resolve the allowed host, refuse a non-global address and connect to that IP. The in-house script scored 41 of 44,
Smokescreen 40 of 44: it let `CONNECT` through on ports 80, 8443 and 22 and forwarded plain HTTP on any path.

A client reaches an `https` address through a proxy in one of two ways. Most open a tunnel with `CONNECT`. BusyBox's
`wget`, the one of a plain Alpine image, opens none: it asks the proxy for the address itself (`GET https://…`). A
proxy that knows only tunnels refuses it even where the host is allowed. In the recorded runs two unrelated projects
stop there, each inside a `RUN` of its Dockerfile.

## Decision

Daodan's egress proxy is its own module, `daodan/core/egress_proxy.py`: Python standard library only, no import from
`daodan`, no regular expression, no default allowlist (`EgressPolicy`, `EgressProxy` and the CLI `main` default to
`()`), and a self-contained source that runs through `python -c` in minimal containers (`script_source`,
`container_exec_command`). Policy and persistence stay in `daodan/core/egress.py`, which passes the canonical hosts at
initialization (`egress.POLICY`).

- **A tunnel.** `CONNECT` only to port 443 of an allowed or approved host, resolved by the proxy and connected by a
  public IP only (`is_public_ip`, `connect_public`).
- **A fetch.** For a `GET` or `HEAD` of an `https://` address the proxy makes the request itself (`EgressProxy.fetch`).
  The hosts, the port, the person's answers and the public addresses are those of a tunnel. It sends the request only
  once the server's certificate is verified for that host, with the authorities of its own image.
- **An apt archive.** Plain `GET` or `HEAD` only to an allowed `http://` archive under a safe `dists/` or `pool/` path
  (`is_apt_archive_path`), one request per connection.
- Anything else gets `403 Forbidden` without resolving the name; concurrent connections are bounded
  (`MAX_CONNECTIONS`).

**Example.** The shop's `Dockerfile` starts from Alpine and runs `wget https://downloads.example.org/tool.tar.gz`. The
App asks about `downloads.example.org`, as for any other host. With `once` the proxy downloads the file, hands it to
`wget`, and the build goes on. With `no`, `wget` gets 403 and the build stops at that line.

While a person decides, the proxy sends such a client interim answers (`100 Continue`). BusyBox's `wget` closes its
side of the connection as soon as it has asked, which from a tunnel's client means that it left. A client that is
really gone resets the connection at the next interim answer.

## Alternatives considered

- Smokescreen v1.0.1: opens non-443 ports of an allowed host, forwards plain HTTP on any path, cannot express the apt
  path exception and cannot hold a connection awaiting interactive approval.
- Squid: no path-scoped apt exception without external helpers.
- mitmproxy: intercepts TLS, which is not needed
  ([Relay TLS tunnels without interception](2026-12-09-relay-tls-tunnels-without-interception.md)).
- OpenSnitch: needs `CAP_NET_ADMIN`, NFQUEUE and eBPF in the kernel, and filters IP packets after DNS.
- Two proxies in a row: excluded by the rule.
- Another `wget` in the image: it would change the project's Dockerfile.
- A fetch that does not verify the certificate: the client sees none, so nobody would have checked it.
- DNS that answers every name with the proxy's address, and a relay by the name in the TLS greeting. It would also
  serve programs that ignore the proxy variables. It changes the network of every run, and the recorded runs show one
  project that needs it.

## Consequences

- Downloads with BusyBox's `wget` work in a build, a preparation, a start or a test, on the same approvals.
- A tunnel stays blind. Of a fetch the proxy sees the address, the headers and the file, and keeps none of them: its
  log has the host and the port. A fetch allows less than the tunnel its host already has: it only reads (`GET`,
  `HEAD`), and it cannot name another `Host`.
- A server whose certificate the image's authorities do not verify gets `502`, and the client cannot ask to go on
  without the check. No event reports it: the reason stays in the client's own output.
- `POST` and the other methods outside a tunnel stay refused.
- A program that ignores the proxy variables still has no network, and the proxy receives nothing to report. `dirmngr`,
  which fetches keys for `gpg --recv-keys`, is one ([register](../upstream-gaps.md#register-of-forks-and-gaps)).
- Daodan maintains the proxy. Its isolation (no imports, no regex, empty default allowlist), its guards on addresses
  and archives and the hold protocol are tested.
- The proxy passed every probe row at the isolation gate (44 of 44) before it had the fetch. The probes were not
  repeated with it.
- Literal loopback apt archives stay allowed by default (`allow_loopback_archives=True`), a listed low-severity gap.

## Evidence

- `benchmarks/egress/` README, «Proxy: criteri», and `results/proxy-script.json`, `results/proxy-smokescreen.json`
  (removed from the tree on 30 November 2026; in git history, `git log -- benchmarks/egress`)
- The two projects: [`pilot.md`](../../benchmarks/minimum-product/pilot.md#repetition-on-wsl-2-at-d65cf24f-on-22-december-2026),
  with the check of the real `wget` against the proxy, and
  [a build of the blind discovery](../../benchmarks/blind-discovery/results/linkding-mistral-5-nano.json)
- [BusyBox 1.37.0](https://busybox.net/downloads/busybox-1.37.0.tar.bz2), `networking/wget.c`: the request to a proxy,
  the closed side, the interim answers it skips
- [Standalone egress proxy](../architecture/services/container-and-egress.md#standalone-egress-proxy-egress_proxypy)
- [`tests/test_egress_proxy.py`](../../tests/test_egress_proxy.py)

## Related

- [Relay TLS tunnels without interception](2026-12-09-relay-tls-tunnels-without-interception.md)
- [Scope host decisions and waiting to one analysis](2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)
- [Open only package registries and toolchain hosts without asking](2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)
- [Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)
