# Real clients behind the transparent gateway

The measure behind
[Make the run's proxy the transparent gateway of its network](../../docs/adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md).

## Question

Does a real program that is told of no proxy reach an allowed host through Daodan's gateway, and get a refusal it can
read for any other?

## Component

| Part | Code |
| --- | --- |
| The gateway | `daodan/core/egress_proxy.py` (`EgressProxy`, `dns_answer`, `server_name`, `http_host`, `hold`) |
| The trial | [`trial.py`](trial.py) |

## Method

- **Network.** A Linux network namespace with one link and no default route. The gateway listens at the other end of
  the link, at ports 53, 80, 443 and 3128, and is the namespace's only resolver, as in a run.
- **Gateway.** The product's module, unchanged but for one function: `connect_public` leads every host it opens to a
  stand-in site on the same machine, so nothing leaves it. The allow-list, the hold, the DNS answers and the relay are
  the product's.
- **Clients.** Each runs with `PATH`, `HOME` and, where it reads a certificate over TLS, the trial's own authority.
  No proxy variable is set.
- **Cases.** 27, in `cases()`: what the client must print and the exact request the stand-in must log, or must
  never log where the gateway refuses.
- **Rerun.** `sudo python benchmarks/transparent-gateway/trial.py --out results.json`, on Linux as root, with
  `cryptography` installed. A client that is not on the machine is listed as not tried.

**Example.** `curl -d 1234567 http://ok.example.org/ocsp` reaches the gateway at port 80. The host is allowed, but
only at port 443: `curl` reads `403` at once, and the stand-in logs no `POST`. The case passes on both.

**Example.** `curl https://ok.example.org/curl` asks the namespace's resolver for the name and gets the gateway's
address. It opens a TLS connection there. The gateway reads the server name, finds the host allowed and relays the
bytes to the stand-in, whose certificate `curl` checks itself. The case passes when `curl` prints the page and the
stand-in logged `tls GET ok.example.org/curl`.

## Decision rule

The gateway replaces the proxy given by variables only if every case passes: one client that needs to be told about
the proxy is one adaptation, which is what the change removes. A refusal counts only if the request also never
reached the stand-in.

## Result

24 December 2026, in a cloud session: [`results/2026-12-24.json`](results/2026-12-24.json). 27 of 27 cases pass.

| Group | Cases | What they show |
| --- | --- | --- |
| Names | 3 | A name of two labels resolves to the gateway. A name of one label is no name. A name under `localhost` stays the client's own. |
| Allowed host, TLS | 8 | curl (`GET`, `POST`), wget, Python `urllib`, Node `fetch`, Ruby `net/http`, PHP and git reach it and check the site's own certificate. |
| Allowed host, plain HTTP | 5 | curl (`GET`, `POST`), wget, Node `fetch` and `gpg --recv-keys` over `hkp` get `403` at once, and nothing of theirs reaches the site. |
| apt archive | 3 | `apt-get update` gets `InRelease`. Another path of the same host gets `403`. A second request sent on the archive's connection, for another host, reaches nothing. |
| The person's answer | 3 | A host nobody decided waits and opens two seconds later, at the answer. A denied host gets a TLS `access_denied` alert or `403`. |
| No way out | 5 | An allowed name with no public address, TLS by address, another port and an address outside the link all fail. The client's own loopback is untouched. |

Clients: curl 8.5.0, GNU Wget 1.21.4, Python 3.13.18, Node 22.24.0, Ruby 3.3.6, PHP 8.3.6, git 2.43.0, GnuPG 2.4.4,
apt 2.8.4.

## Limits

- The stand-in is not the internet: the trial does not measure the gateway's own lookup and connection to a public
  address. `tests/test_codebase_map_container.py` keeps that proof for Modal
  (`test_on_modal_the_proxy_opens_an_allowed_host_at_the_global_address_it_resolves_to`).
- A namespace is not Kiri. The mounted `resolv.conf` and the ports bound by uid 65532 are measured on a real engine
  (`RealEngineSmokeTest.test_a_program_told_of_no_proxy_reaches_an_allowed_host_by_its_name_and_no_other`, on Modal:
  the ADR's Evidence has the run). BuildKit, Maven and Gradle were measured there too, on 24 December 2026.
- Java, Go, BusyBox `wget` and .NET were not tried in this trial.
- Plain HTTP stays closed but for an apt archive's files, as before the gateway. A program that needs it (a
  certificate revocation list, `gpg` over `hkp`) fails at once with `403`; the trial records that, it does not solve it.
