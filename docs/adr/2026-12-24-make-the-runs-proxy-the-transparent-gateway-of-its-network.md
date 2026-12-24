# Make the run's proxy the transparent gateway of its network

- **Status:** Proposed
- **Date:** 2026-12-24

## Context

Every phase that runs project code sits on an internal network whose only exit is Daodan's proxy
([Scope host decisions and waiting to one analysis](2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)).
The proxy takes its hosts from the caller, opens only a host somebody allowed, never resolves a refused name (DNS from
an untrusted container is an exfiltration channel), never connects an allowed name to a private, loopback or
link-local address, and reports each refusal as `{host, port}`.

The proxy was an explicit one: a program reached it only when it had been told, through `HTTP_PROXY`, `HTTPS_PROXY`
and `NO_PROXY`. That did not work, for three reasons.

- **It forced an exception per program.** The variables serve only the programs that read them, each in its own way.
  Every other program needed an adaptation of its own in Daodan: the JVM's proxy properties and Maven's settings file,
  Yarn's own variables, Node's switch for its built-in proxy support and npm's settings for lifecycle scripts, a
  variable for Electron's downloader, a flag for the browser of the exploration, an option for apt, six build
  arguments for BuildKit, and a download made inside the proxy for BusyBox's `wget`, which asks a proxy for an `https`
  address instead of opening a tunnel. Each one was found on a project that had failed (`EAI_AGAIN`, `ENOTFOUND`,
  `403`), one program at a time, and the next program failed again.
- **A program that ignores the variables had no way out at all.** On an internal network the engine's resolver answers
  no outside name, so such a program failed at the name lookup: nothing was asked of the person and nothing was on
  record. GnuPG's `dirmngr`, which fetches the keys of `gpg --recv-keys`, was one.
- **The variables interfere.** They change what the tools do: Turborepo passes them to a task only in its loose
  mode, a browser takes them only as a flag, and Maven's proxy went into a settings file written in the run's `HOME`.

The owner's decision of 24 December 2026: the proxy must never interfere and never block a process, and Daodan must
not work by exceptions. A second rule was wrong for the same reason: an allowed host was open at port 443 only, and
every plain HTTP request was refused except a file of an apt archive. Certificate revocation lists and OCSP answers
are served over plain HTTP, and in a recorded corpus 31 of 234 projects had hosts refused at port 80.

## Decision

The run's proxy is the gateway of the run's network, and no program is told about it. No container gets a proxy
variable or a proxy setting. The proxy stays Daodan's own module, `daodan/core/egress_proxy.py`: Python standard
library only, no import from `daodan`, no regular expression, no default allowlist (`EgressPolicy`, `EgressProxy` and
the CLI `main` default to `()`), and a self-contained source that runs through `python -c` in a bare container
(`script_source`, `container_exec_command`). Policy and persistence stay in `daodan/core/egress.py`, which passes the
canonical hosts at initialization (`egress.POLICY`).

**The gateway** (`EgressProxy`) listens on four ports and never decrypts or answers as the server.

- **DNS, UDP 53** (`dns_answer`). An `A` question for a name of two labels or more gets the gateway's own address,
  with a time to live of 60 seconds (`DNS_TTL`). `localhost` and a name under it get `127.0.0.1`. A name of one label
  gets «no such name»: a service of the run is in the pod's hosts file, never in DNS. Any other record type gets an
  empty answer, since the network has no IPv6. No question is passed to an outside resolver.
- **TLS, TCP 443** (`_serve_tls`, `server_name`). The host is the server name of the client's TLS greeting, read by
  OpenSSL through `ssl` and stopped at the name, so nothing is negotiated. An allowed host is relayed byte for byte,
  greeting included (`relay`). A refused host, and a greeting that names none, gets the TLS alert `access_denied`.
- **HTTP, TCP 80** (`_serve_http`, `http_host`). The host is the request's one `Host` header, read by
  `http.client.parse_headers`. An allowed host is relayed as it comes, any method, keep-alive included. A host
  allowed as an apt archive (an `http://<host>` entry) gets `GET` and `HEAD` of a path under `dists/` or `pool/`
  (`fetch`, `is_apt_archive_path`), one request per connection; any other request to it passes only if the host
  itself is allowed. A refused host gets `403 Forbidden`, and so does a `Host` that names another port.
- **A tunnel, TCP 3128** (`_serve_tunnel`, `TUNNEL_PORT`, `container.PROXY_PORT`). `CONNECT <host>:443` only, to the
  same hosts with the same answers. Nothing of a project is told about it. Its one user is Daodan's own passive-scan
  route (`daodan/core/dynamic/zap.py`): the browser behind ZAP has no network, and Daodan's HAProxy edge speaks to
  `proxy:3128` for it
  ([Run passive ZAP in Kiri inside the analysis VM](2026-12-13-run-passive-zap-in-kiri.md)).

**The port rule.** A host that is allowed (canonical, or approved for the project or for the analysis) is open at
ports 443 and 80. Nothing else leaves the network.

**The hosts.** An allowed name is resolved by the gateway only when a connection to it is opened, and connected by a
public address only (`connect_public`, `is_public_ip`). A refused name is never resolved outside. Concurrent
connections are bounded (`MAX_CONNECTIONS`).

**Asking the person.** Where a person answers (`ASK_ENV`, `ANSWER_DIR`), a connection to a host nobody decided is held
before the gateway passes anything on (`hold`, `admit`): a TLS client waits in its handshake, an HTTP client for its
response. Elsewhere it is refused at once and stays a request (`approval_required`). The asking container's own name
(`is_loopback`) is never held, since no answer could open it. An HTTP client may end its sending and still wait, as
BusyBox's `wget` does once it has asked: while it is held the gateway sends it interim answers (`100 Continue`), which
it skips. One that is gone resets the connection, and where its container ended nothing acknowledges the answers and
the gateway gives it up after five seconds. Events go to the gateway's standard output (`@@daodan-refused`,
`@@daodan-asked`, `@@daodan-gone`, `@@daodan-full`); a refusal names a host and a port number or nothing, since what
a client wrote in their place can be a credential.

**How a container finds the gateway** (`container.start_proxy`, `name_resolver`, `resolver`, `RESOLVERS`). Kiri
0.3.2's own resolver answers no outside name to a container whose networks are all internal, with `--dns` too, and
refuses `--dns` to a container that joins another's network namespace. So once the proxy says `ready`,
`name_resolver` reads the address the engine gave it on the run's network and creates a volume `daodan-dns-<12 hex>`
whose one file `resolv.conf` is `nameserver <that address>`, written with `cp` into a container that never starts.
Each container of the run that may ask the outside mounts that file read-only over `/etc/resolv.conf`: every `phase`
on the run's network or on its pod, BuildKit's daemon and `buildctl`, and the app Daodan itself starts as a service
(`proxied` in `start_services`). A project's own services do not mount it: the engine's resolver answers them no
outside name, as before. The pod's hosts file (`--add-host`, `start_pod`) still gives the services' names. No address
from the engine, or a failed write, is a `RuntimeError` before any project code runs.

**BuildKit** (`container._build_image_once`). The daemon mounts the same resolver and gets no proxy build argument.
BuildKit gives each `RUN` the nameservers of the daemon's `resolv.conf` that are not loopback addresses, so `RUN`
steps and base-image pulls ask the gateway. `buildctl` reaches the daemon by its address, since the run's resolver
answers no one-label name; a daemon without an address is an error.

The [example](../architecture/services/container-and-egress.md#forwarding-rules) of the forwarding rules shows a
program that was told nothing, a host that is asked and a host that is refused.

## Alternatives considered

- An explicit proxy given through variables, with an adaptation for each program that reads none: the state this
  decision replaces, for the reasons of the context.
- Smokescreen v1.0.1 and Squid: explicit proxies, so a program must be told, one by one. Neither holds a connection
  for an interactive answer. Measured against Daodan's explicit proxy on the same probe rows, Smokescreen left more
  red rows (40 of 44 against 41 of 44): it opened ports 80, 8443 and 22 of an allowed host and forwarded plain HTTP
  on any path.
- mitmproxy: intercepts TLS, which is not needed
  ([Relay TLS tunnels without interception](2026-12-09-relay-tls-tunnels-without-interception.md)).
- OpenSnitch, tun2proxy, sing-box, or a tun device with an nftables redirect: each needs `CAP_NET_ADMIN` in every run,
  and the last three `/dev/net/tun` too.
- CoreDNS (its `template` plugin) or dnsmasq for the DNS part: one more image and container in every run, which must
  be told the gateway's address. CoreDNS's binary carries a file capability that cannot start under `--cap-drop ALL`,
  and dnsmasq has no pinned official image.
- dnspython to read the question: a dependency the gateway's bare image does not carry. The question is read by hand
  over RFC 1035, section 4, because the standard library parses no DNS message.
- `--dns` on each container: Kiri refuses it where a container joins another's network namespace, and its resolver
  answers no outside name on an internal network with it.

## Consequences

- No program needs a setting to reach an allowed host. The adaptations that gave the proxy to the JVM, Yarn,
  lifecycle scripts, apt and BuildKit are removed, and so is the download the proxy made for BusyBox's `wget`. That
  `wget` and `dirmngr` now pass like any client that names its host; the Evidence says which of them has run.
- A request for a host nobody decided reaches the person whatever program made it.
- Plain HTTP to an allowed host leaves the container, any method and any path, and the gateway relays it without
  reading past the request's head. What an allowed host can receive is the limit already accepted for TLS
  ([Relay TLS tunnels without interception](2026-12-09-relay-tls-tunnels-without-interception.md)).
- Only TCP 443 and 80 leave the network. Another port, UDP (QUIC among it) and a literal IP address have no way
  out: the connection fails and nothing is asked, so no request and no gap names it. The explicit proxy could at least
  be asked for such a tunnel, and recorded the refusal.
- TLS without a server name is refused, and its refusal names no host, so no request lists it.
- DNS over TCP is not served. The answers fit a datagram.
- `/etc/resolv.conf` is read-only in the run's containers: a step that rewrites it fails at that line.
- A held TLS connection meets its client's own handshake timeout. A client that gives up is recorded as gone
  (`@@daodan-gone`), and the person's answer opens the next attempt.
- Every outside name resolves to one address. A program that compares the addresses of two hosts finds them equal,
  and a log that prints the address of a host prints the gateway's.
- The gateway binds ports 53, 80 and 443 as uid `65532` with no capability. Where the engine does not allow that, the
  proxy never says `ready` and the run fails before any project code.
- Daodan maintains the gateway. Its isolation (no imports, no regex, empty default allowlist), its guards on addresses
  and archive paths, the hold and the DNS answers are tested.

## Evidence

Measured:

- [`tests/test_egress_proxy.py`](../../tests/test_egress_proxy.py): the gateway's rules, in process.
- [`benchmarks/transparent-gateway`](../../benchmarks/transparent-gateway/README.md), 24 December 2026: in an
  isolated network namespace whose only resolver was the gateway, 28 of 28 cases passed with clients told nothing.
  `getent`, `curl`, `wget`, Python's `urllib`, Node's `fetch`, Ruby, PHP, `git`, `gpg --recv-keys` and `apt-get update`
  reached an allowed host at ports 443 and 80 (a `POST` and two requests on one connection among them), a refused
  host got the alert or `403`, and a connection by address or to another port failed. The sites were stand-ins on
  the same machine.
- The comparison with Smokescreen: `benchmarks/egress/` README, «Proxy: criteri», and `results/proxy-script.json`,
  `results/proxy-smokescreen.json` (removed from the tree on 30 November 2026; in git history,
  `git log -- benchmarks/egress`). It measured the explicit proxy, which then passed every probe row at the isolation
  gate (44 of 44). The probes were not repeated with the gateway.
- Hosts refused at port 80, 31 of 234 projects:
  [`priorities.md`](../../benchmarks/module-runtime/priorities.md).
- The failures of the explicit proxy with `wget` and `gpg --recv-keys`:
  [`pilot.md`](../../benchmarks/minimum-product/pilot.md#pilot-on-24-december-2026).

Not measured: the wiring in the engine. It waits for a run on a real Kiri, and the status stays Proposed until then.

- The mounted `resolv.conf` under Kiri, in a phase, in a container that joins the pod and in BuildKit's daemon.
- Ports 53, 80 and 443 bound by uid `65532` in Kiri.
- A `RUN` step and a base-image pull of BuildKit through the gateway.
- `gpg --recv-keys`, BusyBox's `wget` and `apt-get` in a run.

## Related

- [Relay TLS tunnels without interception](2026-12-09-relay-tls-tunnels-without-interception.md)
- [Scope host decisions and waiting to one analysis](2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)
- [Open only package registries and toolchain hosts without asking](2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)
- [Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)
- [Run passive ZAP in Kiri inside the analysis VM](2026-12-13-run-passive-zap-in-kiri.md)
- [Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)
