# Make the run's proxy the transparent gateway of its network

- **Status:** Accepted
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
not work by exceptions. The port rule of the explicit proxy is a separate matter: an allowed host was open at port
443 only, and every plain HTTP request was refused except a file of an apt archive.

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
- **HTTP, TCP 80** (`_serve_http`, `http_host`, `fetch`). In the clear the gateway passes one thing: a file of an
  apt archive. The host is the request's one `Host` header, read by `http.client.parse_headers`. Where that host is
  allowed as an apt archive (an `http://<host>` entry) and the request is a `GET` or `HEAD` of a path under `dists/`
  or `pool/` (`is_apt_archive_path`), the gateway makes the request itself: it sends the request line and the
  headers that are not hop-by-hop, with `Connection: close`, and copies the answer back. One request per connection:
  nothing that follows the first request on it is sent on. Every other request gets `403 Forbidden` at once: any
  other host, allowed or not, any other method or path, and a `Host` that names another port. It is never held and
  nobody is asked during the run.
- **A tunnel, TCP 3128** (`_serve_tunnel`, `TUNNEL_PORT`, `container.PROXY_PORT`). `CONNECT <host>:443` only, to the
  same hosts with the same answers. Nothing of a project is told about it. Its one user is Daodan's own passive-scan
  route (`daodan/core/dynamic/zap.py`): the browser behind ZAP has no network, and Daodan's HAProxy edge speaks to
  `proxy:3128` for it
  ([Run passive ZAP in Kiri inside the analysis VM](2026-12-13-run-passive-zap-in-kiri.md)).

**The port rule.** A host that is allowed (canonical, or approved for the project or for the analysis) is open at
port 443. A host allowed as an apt archive is open at port 80 for its archive files only. Nothing else leaves the
network. This is the rule the explicit proxy had: what changes is that a client needs no proxy variable to reach the
archive. A refusal at port 80 is in the gateway's log with the host and the port, and is read as before: a host
nobody decided becomes a request the person can answer after the run, and an allowed or refused host a `host_denied`
gap (`egress.requests`). A yes opens the host at port 443, not at 80.

**The hosts.** An allowed name is resolved by the gateway only when a connection to it is opened, and connected by a
public address only (`connect_public`, `is_public_ip`). A refused name is never resolved outside. Concurrent
connections are bounded (`MAX_CONNECTIONS`).

**Asking the person.** Where a person answers (`ASK_ENV`, `ANSWER_DIR`), a connection to a host nobody decided is held
before the gateway passes anything on (`hold`, `admit`), and only where the protocol lets a client wait in silence:
after the TLS greeting at port 443, where the client waits for the server's part of the handshake, and after the
`CONNECT` request at the tunnel port, where it waits for the answer. The gateway sends nothing while it holds. A
plain HTTP request is never held. Where nobody answers, the connection is refused at once and stays a request
(`approval_required`). The asking container's own name (`is_loopback`) is never held, since no answer could open it.
A client that closes or resets its connection while it is held is recorded as gone, and the gateway drops it. At
most half the gateway's connections wait at once: past that, a host nobody decided is asked, answered with the
refusal and recorded as gone (`@@daodan-asked`, `@@daodan-gone`, without `@@daodan-refused`, so approving the host in
the same turn leaves no false `host_denied`), keeping room for the hosts that are open. Events go to the gateway's
standard output (`@@daodan-refused`, `@@daodan-unreached`, `@@daodan-asked`, `@@daodan-gone`, `@@daodan-full`), each
event once and no more than `EVENTS` of them, since the host reads the whole log again and again. A refusal names a
host and a port number or nothing, since what a client wrote in their place can be a credential, and a name with a
sign no host name has is neither asked about nor logged.

**A client is always told.** A request head or a TLS greeting has 30 seconds in all (`HEAD_SECONDS`). An open host
the gateway cannot reach is said to the client (a TLS `internal_error` alert, `502` over apt HTTP or in a tunnel) and
recorded as `@@daodan-unreached` rather than `@@daodan-refused`, so a transient upstream error never turns an allowed
host into `host_denied`. A gateway with no room answers `503` at ports 80 and 3128; at port 443 it can only close the
connection.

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
program that was told nothing, a host that is asked, a host that is refused and a plain HTTP request.

## Alternatives considered

- An explicit proxy given through variables, with an adaptation for each program that reads none: the state this
  decision replaces, for the reasons of the context.
- Smokescreen v1.0.1 and Squid: explicit proxies, so a program must be told, one by one. Neither holds a connection
  for an interactive answer. Measured against Daodan's explicit proxy on the same probe rows, Smokescreen left more
  red rows (40 of 44 against 41 of 44): it opened ports 80, 8443 and 22 of an allowed host and forwarded plain HTTP
  on any path.
- Relay plain HTTP to an allowed host by its `Host` header. A plain connection names a host in each request: the
  next request on a connection that is kept open, a request sent before the first answer, or an `Upgrade` can name
  any other site of a server that many sites share. To keep a connection to the host that was allowed, the gateway
  would have to read every request on it. Checking only the first `Host` header leaves the rest of the connection
  open to another site of the same server. What the connection carried would also cross the network unencrypted.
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
  `wget` and `dirmngr` get no treatment of their own: over TLS (`https`, `hkps`) the gateway serves them like any
  client that names its host in its greeting, and over plain HTTP it refuses them. The Evidence says what has run.
- A TLS connection to a host nobody decided reaches the person whatever program made it.
- Plain HTTP stays permanently closed (owner's decision, 25 December 2026), apart from the files of an apt archive
  (`dists/` and `pool/`). Certificate revocation lists and OCSP answers served over plain HTTP, `gpg --recv-keys` over
  `hkp` at port 80 and any `http://` download that is not an apt archive's file are refused. Nobody is asked during the
  run: the refusal is read afterwards, and allowing the host does not open its port 80. In a recorded corpus, measured
  with the explicit proxy, 31 of 234 projects had hosts refused at port 80. Those 31 cases remain an accepted security
  limit rather than an open exception.
- Only TCP 443 leaves the network, and an apt archive's files at port 80. Another port, UDP (QUIC among it) and a
  literal IP address have no way out: the connection fails and nothing is asked, so no request and no gap names it.
  The explicit proxy could at least be asked for such a tunnel, and recorded the refusal.
- TLS without a server name is refused, and its refusal names no host, so no request lists it.
- DNS over TCP is not served. The answers fit a datagram.
- A greeting of TLS 1.0 or 1.1 is refused before its name is read, and names no host in the log.
- A relayed connection on which nothing passes for 300 seconds is closed, as before this decision: a long poll or an
  idle HTTP/2 connection ends there, with no line in the log.
- `/etc/resolv.conf` is read-only in the run's containers: a step that rewrites it fails at that line.
- A held TLS connection meets its client's own handshake timeout. A client that gives up is recorded as gone
  (`@@daodan-gone`), and the person's answer opens the next attempt.
- Every outside name resolves to one address. A program that compares the addresses of two hosts finds them equal,
  and a log that prints the address of a host prints the gateway's.
- **Known limit: a connection reused for another host.** A client that speaks HTTP/2 may reuse a TLS connection it
  opened for one host for a second host, when the certificate covers both names and both resolve to the same
  address (connection coalescing). Here every name resolves to the same address. The gateway decides once per
  connection, by the server name of the greeting, and cannot see inside TLS. So requests for a second host can
  travel on the connection opened for an allowed one, when the allowed host's certificate also names the second and
  its server answers for it. The reach ends at the names the allowed host's own certificate and server cover. No
  code addresses it, and it is not measured.

  **Example.** You allowed `cdn.example.org` for the shop, and its certificate also names `stats.example.org`, which
  the same server answers and nobody decided. A browser test of the shop's `web` loads a page that calls both over
  HTTP/2. The browser may send the call for `stats.example.org` on the connection it already has. The gateway saw
  one greeting, for `cdn.example.org`: the App asks nothing about `stats.example.org`, and no request lists it.
- **Known limit: a program that refuses private addresses.** A program that checks where a name resolves before it
  connects, as a guard against server-side request forgery does, finds a private address for every public name and
  may refuse it. No remedy exists without privileges: the gateway cannot give each name its real address without
  routing. Not measured on a project.

  **Example.** The shop's `api` posts each order to the webhook URL a merchant saved, and first checks that the
  URL's host is not inside its own network. In the run `hooks.example.org` resolves to the gateway's private
  address, so `api` rejects the URL before it connects. The test of the webhook fails with the app's own error, and
  the gateway's log shows nothing for that host.
- The gateway listens at ports 53, 80 and 443 as uid `65532` with no capability, and Daodan passes no `--sysctl`
  for it. It can because Kiri, like Docker, sets `net.ipv4.ip_unprivileged_port_start=0` in each container's own
  network namespace (Kiri 0.3.2, `crates/kiri-init/src/linux/hostopts.rs`, `NET_DEFAULTS`). A proxy that cannot take its ports never says `ready`, and the run
  fails before any project code.
- Daodan maintains the gateway. Its isolation (no imports, no regex, empty default allowlist), its guards on addresses
  and archive paths, the hold and the DNS answers are tested.

## Evidence

Measured:

- [`tests/test_egress_proxy.py`](../../tests/test_egress_proxy.py): the gateway's rules, in process.
- [`benchmarks/transparent-gateway`](../../benchmarks/transparent-gateway/README.md): real clients that were told
  nothing, in an isolated network namespace whose only resolver was the gateway, against stand-in sites on the same
  machine. Its README holds the cases and the results. The plain HTTP cases are recorded there as refusals, except
  the file of an apt archive.
- A run on a real Kiri 0.3.2, in a Modal VM, on 24 December 2026:
  `RealEngineSmokeTest` of [`tests/test_codebase_map_container.py`](../../tests/test_codebase_map_container.py),
  9 passed and 2 skipped. In
  `test_a_program_told_of_no_proxy_reaches_an_allowed_host_by_its_name_and_no_other` a container of a run had no
  proxy variable and one resolver, the proxy's address, in a `resolv.conf` it could not write. Python reached
  `https://pypi.org` and checked its certificate, plain HTTP to the same host got `403`, a host nobody allowed got
  the `access_denied` alert and was listed, and an address and another port had no route. BusyBox's `wget` read the
  `403`. The proxy took ports 53, 80 and 443 as uid `65532`.
- A second run there on the same day, of three real projects with no proxy setting, 3 passed
  ([`tests/test_real_jvm_build_tools.py`](../../tests/test_real_jvm_build_tools.py),
  [`tests/test_real_native_task_tools.py`](../../tests/test_real_native_task_tools.py)). Maven ran the 923 tests of
  `apache/commons-csv` and Gradle the `test` task of `gradle/gradle-build-scan-quickstart`; each asked for a host
  nobody had decided while it ran (`archive.apache.org`, `api.foojay.io`), which the gateway held until the test
  answered once. BuildKit built the `Containerfile` of `jelmer/xandikos` (the base image's pull, and a `RUN` that
  installs from Debian's archive and from PyPI), and the image started and answered at its port.
- The comparison with Smokescreen: `benchmarks/egress/` README, «Proxy: criteri», and `results/proxy-script.json`,
  `results/proxy-smokescreen.json` (removed from the tree on 30 November 2026; in git history,
  `git log -- benchmarks/egress`). It measured the explicit proxy, which then passed every probe row at the isolation
  gate (44 of 44). The probes were not repeated with the gateway.
- Hosts refused at port 80 by the explicit proxy, 31 of 234 projects:
  [`priorities.md`](../../benchmarks/module-runtime/priorities.md). The gateway keeps that rule, so the figure is an
  open limit, not a result of this decision.
- The failures of the explicit proxy with `wget` and `gpg --recv-keys`:
  [`pilot.md`](../../benchmarks/minimum-product/pilot.md#pilot-on-24-december-2026).

- A run on a real Kiri `0.3.2` in a Modal VM on 25 December 2026
  ([`ap-Fnq0oTpjY0xPWVSOgB4VLV`](https://modal.com/apps/alfio-caprino/main/ap-Fnq0oTpjY0xPWVSOgB4VLV), `1 passed in 11.55 s`):
  `test_a_pod_joiner_resolves_its_service_and_reaches_an_allowed_host_through_the_gateway` confirmed that a container
  joining `--network container:<pod>` mounts the read-only `resolv.conf` (`volume-subpath`, `writes refused`) pointing
  at the gateway, resolves its pod service (`127.0.0.1`) via `/etc/hosts`, reaches `https://pypi.org/simple/` (`200`)
  with zero proxy variables, while the project service in the same pod resolves no outside name (`service_outside unresolved`).

Not measured on a real Kiri:

- Yarn without the proxy settings it had, and `apt-get` from an archive in a phase of a run.

Not measured anywhere: a connection reused for a second host over HTTP/2, and a program that refuses private
addresses.

## Related

- [Relay TLS tunnels without interception](2026-12-09-relay-tls-tunnels-without-interception.md)
- [Scope host decisions and waiting to one analysis](2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)
- [Open only package registries and toolchain hosts without asking](2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)
- [Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)
- [Run passive ZAP in Kiri inside the analysis VM](2026-12-13-run-passive-zap-in-kiri.md)
- [Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)
