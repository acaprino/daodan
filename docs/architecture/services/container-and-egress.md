# Cross-cutting · Container isolation and egress firewall

> **Role:** Enforces Daodan's inviolable safety rule on the container path (`container.run_in_container`): analyzed project code runs only inside an isolated Kiri container behind a default-deny egress proxy and never falls back to the host.  
> **Contract:** [Pipeline contract](../../specs/pipeline-contract.md#common-services) · **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#the-container-and-the-network) · **Index:** [`docs/architecture/README.md`](../README.md) · **Related:** [Secrets & Masking](secrets-and-masking.md)

## Responsibility

Provide one shared, auditable execution boundary (`container.run_in_container`) for every pipeline step that runs project code (Steps 4, 5, 6, and 7): a disposable copy without host mounts, pinned toolchain and dependency preparation, a default-deny outbound proxy with GUI-only user approval, and shared CI pod services. Environment-file rewriting, output masking, and Secretlint boundaries live in [Secrets & Masking](secrets-and-masking.md).

## Source modules and catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/egress_proxy.py`](../../../daodan/core/egress_proxy.py) | Zero-dependency, zero-regex HTTP/HTTPS outbound firewall proxy (`EgressPolicy`, `EgressProxy`, `is_public_ip`, `is_apt_archive_path`, `DAODAN_ASK` hold protocol; [details below](#standalone-egress-proxy-egress_proxypy)) | Standalone (zero imports from `daodan.core`, zero default whitelist) |
| [`daodan/core/container.py`](../../../daodan/core/container.py) | Container lifecycle (`run_in_container`, `copy_perimeter`, `start_proxy`, `start_pod`, `start_services`, `dotenv_values`, `masker`), Daodan's Kiri (`KIRI_VERSION = "0.3.2"`) in its own WSL 2 distro on Windows, and dispatch to `kiri_linux` | In `daodan/core/` |
| [`daodan/core/kiri_linux.py`](../../../daodan/core/kiri_linux.py) | Kiri lifecycle on Linux as root (`start`, `ensure_root`, `check_lsm`, `check_tools`, `check_kernel`, `check_ownership`, `verify_daemon`, `handoff_engine`): Alpine + Kiri + `pasta` rootfs, `pivot_root`, `daemon` cgroup leaf, `/etc/resolv.conf` sync, pre-entry PID checks | In `daodan/core/` |
| [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py) | Shared command launcher for Step 4 (`find_modules`) and Step 5 (`find_entry_points`) model sources | In `daodan/core/` |
| [`daodan/core/preparation/`](../../../daodan/core/preparation/) (one file per technology where it has one: `TECHNOLOGIES`, `base.py`), `node_preparation.py`, `docker_build.py` | Toolchain setup (`mise`, `preparation.toolchains`), package restores (Node with `--ignore-scripts`, then `preparation.rebuild` behind the proxy), analysis-scoped Node restore volumes (`node_preparation`), and Dockerfile build stages reproduced via BuildKit (`docker_build.run`, `keep_root`) | In `daodan/core/` |
| [`daodan/core/egress.py`](../../../daodan/core/egress.py), `network_guard.py` | Loads canonical registries (`package-managers.json`) into `egress_proxy.EgressPolicy`, persists per-project `network_answers` in `.daodan`, manages session answers (`egress-session.json`), preflight checks (`egress.preflight`), GUI-only approval flow, and local-network checks (`is_non_public_ip`) | In `daodan/core/` |
| [`daodan/data/package-managers.json`](../../../daodan/data/package-managers.json) | Canonical package-registry allowlist and language toolchain download hosts | Data catalog |

## Core guarantees

1. **Kiri-only, never a host fallback (`container.run_in_container`):**
   - Project containers are built with `create`, filled with `cp`, and run with `start` — never host bind mounts (`-v` names only run volumes) and never `exec` on project code. Other engine verbs (`version`, `info`, `pull`, `load`, `inspect`, `image inspect`/`rm`, `logs`, `kill`, `commit`, `rm`, `network`, `volume`, and `run` only for Daodan's port probe `reached`) manage Daodan's own resources.
   - The engine is always and only Daodan's pinned Kiri (`0.3.2`), never the user's Docker, Podman, or Kiri ([Use only Daodan's own pinned Kiri as the container engine](../../adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)):
     - **Windows:** isolated WSL 2 distribution (automount and interop off), daemon in a dedicated network namespace via `pasta`.
     - **Linux as root (`kiri_linux`):** private mount/PID/cgroup/UTS/IPC/network namespaces with `pivot_root`, minimal tmpfs `/dev`, `daemon` cgroup leaf, root-only ownership checks (`uid 0`, `0o022` clear), and pre-entry PID verification before every `nsenter` ([Start Kiri on Linux as root with `pivot_root` and a `daemon` cgroup leaf](../../adr/2026-12-08-start-kiri-on-linux-as-root-with-pivot-root-and-a-cgroup-leaf.md)). A host with AppArmor enabled or SELinux enforcing returns a gap: Kiri is not measured there.
     - **Linux without root (`NO_KIRI_LINUX_USER`) and macOS (`NO_KIRI_HERE`):** no engine is looked for or started; every step executing project code ends in `container.Gap` (`unavailable`). Every host where no project code runs is listed in [Platforms without a container](#platforms-without-a-container).
   - Internal networks require Kiri ≥ 0.3.0 (`KIRI_ISOLATED`); any other engine yields `gateway_open` before project code starts. `DAODAN_CONTAINER=off` returns `container.Gap` immediately.
2. **Disposable perimeter copy, zero host mounts (`copy_perimeter`):**
   - Copies only perimeter files plus Git-tracked working-tree files (`tar` over `cp -`, Git hooks/fsmonitor disabled). Out-of-tree symlinks are dropped (`link_outside`); forbidden files and `.env` placeholder rewriting follow [Secrets & Masking](secrets-and-masking.md#container-environment-protection-and-output-masking).
   - Output folders inside the project are rejected unless inside the untracked store (`.daodan/map`). Preparation shares `/work` and `/daodan/state` volumes with execution; `keep_root` runs (Dockerfile stages, live apps, browser JS tests) commit `daodan-prepared-<12 hex>` and track it in the run registry for cleanup.
   - Each phase sets an explicit capability profile, memory/swap (`swap = memory`), PID, and time limits, `no-new-privileges` (BuildKit worker excepted), and passes no host environment variables itself.
3. **Default-deny egress firewall (`egress.py` + [`egress_proxy.py`](#standalone-egress-proxy-egress_proxypy)):**
   - Every phase that runs project code (prepare, lifecycle scripts, execution, and CI service pod) sits on an `--internal` network whose sole exit is `egress_proxy`. Image pulls are not such phases: the engine pulls service images, base images and the BuildKit image with its own network, outside the proxy (an accepted gap, [below](#isolation-gaps-and-limits)).
   - **Allowed without asking:** the canonical hosts (`egress.REGISTRIES`), `always` rows in `.daodan` (`network_answers`) whose author matches `egress.person()`, and hosts answered `once` for the current analysis.
     - The canonical hosts are every host of [`package-managers.json`](../../../daodan/data/package-managers.json), the only fixed allowlist: `managers` holds the registry hosts of the package managers named by a pinned revision of Wikipedia's «List of software package management systems» (`source`) that a Linux container restores dependencies with, plus Go modules, and `toolchains` the download hosts of the language toolchains Daodan's tools fetch. An `http://<host>` entry is an `apt` archive, open only on port 80 for its archive paths.
     - Hosts that take uploads beyond a package publish (GitHub, container registries) are not canonical: they ask like any other host ([Open only package registries and toolchain hosts without asking](../../adr/2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)).
   - **Blacklisted (`block`):** refused with `403 Forbidden` and no DNS resolution (`host_denied` gap).
   - **Any other host:** in the App (`DAODAN_ANSWERS=app`), the proxy holds `CONNECT :443` before TLS (`DAODAN_ASK`) while the Requests drawer asks (`always`, `once`, `no`, `block`) without counting wait time against the command timeout; under MCP/CLI, the proxy refuses immediately (`approval_required`). Full wire and `apt` rules are in [Standalone egress proxy (`egress_proxy.py`)](#standalone-egress-proxy-egress_proxypy).
4. **Shared CI service pod (`start_pod`, `start_services`):** CI service containers (e.g. Postgres, Redis) and the test/app container join `--network container:<pod>` on the internal network, so tests reach services on `localhost` or service name while outbound traffic stays behind the proxy.
5. **Audit trail and network gaps:** `container.phase` appends one row per phase (`prepare`, `execute`, `service`, `ci_step`, `image_build`) to `container-runs.jsonl` (including `copy` metadata and SHA-256). Network gaps emitted: `approval_required`, `host_denied`, `proxy_connections_full` (`MAX_CONNECTIONS = 256`).

## Network egress with approval

The rules of who may open a host, beyond the proxy mechanics above
([Approve other hosts only in the App, holding the connection](../../adr/2026-11-28-approve-other-hosts-only-in-the-app-holding-the-connection.md),
[Keep network answers in the project file, trusted only from their author](../../adr/2026-11-28-keep-network-answers-in-the-project-file-trusted-only-from-their-author.md)):

- **Four answers (`egress.REPLIES`):** `always` and `block` hold for the project and are kept in its `.daodan` file
  (table `network_answers`: host, answer, author, instant), never in the analysed project. `once` and `no` hold for
  the analysis (`egress-session.json` in Daodan's per-user shared folder) and end with it.
- **Only the App answers (`egress.reply`).** MCP and the command line list the pending requests and take no answer:
  an MCP client can be an agent that reads the analysed project. Where nobody answers (`egress.answerable` is false)
  the proxy refuses at once and the request stays pending.
- **Answers of another author.** Only the rows written by the person running Daodan (`egress.person`) apply. The App
  shows the rows of a received `.daodan` and asks to confirm them (`/api/app/project/network`); MCP and the command
  line apply none of them.
- **No project file.** A folder that is not a checkout of the App has no lists: `always` and `block` are refused for
  it (`egress.keep`), and a run asks again.
- **Asked before the step starts (`egress.preflight`).** The hosts a tool declares are decided before an engine is
  acquired, by the launcher of Steps 4 and 5 (`container_runner`), by each analyzer stage of Step 6
  (`engine_pass`) and by Step 7 (`dynamic`).
- **Local dependencies.** A dependency at an absolute path, or at a path that leads outside the project copy, is not restored: the gap is
  `local_dependency_refused` (`preparation.base`). A dependency at a Git or URL address is not refused; its host asks
  like any other.

## Isolated lifecycle (steps 1–15)

Every symbol below is in `daodan/core/container.py` unless another module is named.

1. **Preflight** (`egress.preflight`, called by `container_runner` and `dynamic`): checks declared hosts before acquiring an engine. Undecided hosts return `approval_required` (`Gap`) under MCP/CLI, or wait without time limit in the App.
2. **Engine** (`run_once`, `unavailable`, `find_engine`, `own_engine`, `kiri_linux.start`): validates output folder location (`ValueError` if inside project outside `.daodan/map`), checks free memory, and starts Daodan's Kiri; otherwise `declared` writes a gap row with cause and remedy.
3. **Registry and sweep** (`hold`, `sweep`): registers the run and every container, network, volume, and kept image by Daodan-shaped name (`RUN_NAME`, `IMAGE_NAME`) before creation; sweeps leftovers of killed prior runs on the same engine (failed removals remain on record for retry).
4. **Copy** (`copy_perimeter`, `carried`): packs perimeter + Git-tracked working-tree files into host temp (`daodan-copy-*`) with `tree_scope.GIT_OPTIONS`. Unanswering Git in a `.git` repo gives `Gap`; no file is omitted for its name or content ([Leave no project file out for its name; mask secrets with Secretlint where a text leaves](../../adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-with-secretlint.md)); a tracked link that leads outside the project gives `link_outside`.
5. **Environment reader and placeholder rewrite** (`dotenv_values`, `_named_copy`): parses tracked `.env` files in a `--network none` reader container (`PROXY_IMAGE`, uid `65532`, 64 MiB, 16 PIDs) and rewrites tracked non-example files to placeholders in `copy-named.tar` (details in [Secrets & Masking](secrets-and-masking.md#container-environment-protection-and-output-masking)). Non-zero exit or malformed JSON raises `RuntimeError` fail-closed before any project phase starts.
6. **Service images** (`filled`, `pin`): expands tracked `.env` references in CI/Compose service images, pulls via the engine outside the proxy, and pins by digest. A failed pull records that service as failed and the run continues without it.
7. **Volumes and ownership** (`run_once`, `own`, `node_preparation.clone`): creates `/work` and `/daodan/state` volumes, clones Node seed volumes with `--network none`, and runs `own` (root, `CAP_CHOWN` only, `--network none`) on split preparations to hand `/work` to uid `65532`. Failure stops the run before any network exists.
8. **Firewall** (`firewall`, `internal_network`, `start_proxy`): enforces Kiri ≥ 0.3.0 (`gateway_open` otherwise), creates `daodan-net-<token>` (`--internal --ipv6=false`, `gateway_mode_ipv4=isolated`), and attaches `proxy` (`PROXY_IMAGE` by digest, uid `65532`, no caps, `no-new-privileges`, 128 MiB). Proxy not ready within 10 s raises `RuntimeError`.
9. **Proxy rules** (`egress_proxy.EgressProxy`): allows only `CONNECT :443` to allowed hosts resolving to public IPs (`is_public_ip`) and plain port 80 `GET`/`HEAD` to approved `http://` apt `/dists/` or `/pool/` paths; everything else gets `403` without DNS resolution.
10. **Tools and services** (`tool_phase`, `start_pod`, `start_services`): installs Daodan tools (`tool_script`) as root with recipe-minimal capabilities into `/daodan/state` only (never seeing `/work`), behind the proxy; starts pod (`65532`) and service containers (`--cap-drop ALL` + 5 caps, `no-new-privileges`) when CI steps need them. Tool failure stops the run; service failure is recorded and the run continues.
11. **Preparation, generate, and CI steps** (`run_once`, `preparation.RESTORES`): each phase runs in its own container on the internal network (`RESTORE` runs as `65532` with no caps only on split preparations with no steps and no `keep_root`; otherwise `ROOT_PREPARE` runs as root with 7 caps). Only Node restores pass `--ignore-scripts` (lifecycle scripts run later in `generate`); Gradle, Maven, uv, Poetry, pip, and dotnet restores run build logic. Non-zero exit or timeout stops before execution while still reading proxy refusals.
12. **Execution** (`phase`, `fetch`): ensures `firewall` is active, runs with `--cap-drop ALL` (+ `DAC_OVERRIDE` where the copy is 65532's: after `own` or the Node clone), default image user (root on Daodan images), memory = swap, PID limit, `no-new-privileges`, and only explicit env + `dotenv_env`/`secret_env` + 10 proxy vars. `fetch` copies only regular files/folders with safe names within `OUTPUT_CAP` (1 GiB) and 300 s without overwriting.
13. **Time limit** (`attached`): counts elapsed phase seconds excluding unbounded App approval pauses; on expiry kills and `rm -f`s the container in `finally` (Dockerfile builds stop CLI processes and rely on cleanup). Logs cap at `LOG_CAP` (64 MiB/phase).
14. **Recording** (`scrubbed`, `mask_row`, `append_record`): applies known secret masks and appends the phase row (without environment) to `container-runs.jsonl`. Runs failing with `OSError`/`RuntimeError` write no row.
15. **Cleanup** (`run_once` `finally`, `clean_run`, `Asked.settle`, `egress.collect`): reads final proxy refusals, removes containers/networks/volumes/kept images by name, stops the engine, settles late App answers (re-running once on approval), and turns refusals into `egress-pending.json` requests and gaps.

## Standalone egress proxy (`egress_proxy.py`)

[`daodan/core/egress_proxy.py`](../../../daodan/core/egress_proxy.py) is a self-contained outbound firewall proxy decoupled from Daodan's persistence and project policy (`egress.py`).

### Module constraints and evaluated tools

- **Zero external dependencies and zero Daodan imports:** Python ≥ 3.12 standard library only, usable standalone outside the repository.
- **Zero regex and self-contained source:** no `re.*` calls and no `from __future__`, so the full file compresses with `zlib` for `python -c` inside minimal containers (`script_source()`, `container_exec_command()`), well under Windows' 32,767-character `CreateProcessW` limit.
- **Empty default allowlist:** `EgressPolicy`, `decide_host`, `select_allowed_hosts`, `EgressProxy`, and CLI `main()` default to `allowed=()` and `canonical=()`. Callers supply their own allowlist explicitly.
- **Concurrency without `FD_SETSIZE` limits:** `EgressProxy` serializes log output (`_emit_lock`), bounds concurrent connections with `BoundedSemaphore(max_connections)` even in standalone/in-process mode, and uses `selectors.DefaultSelector` in `relay()` and `hold()` (avoiding the 1,024-descriptor POSIX limit).
- **Ready-made tools evaluated** ([Use Daodan's own zero-dependency egress proxy](../../adr/2026-11-27-use-daodans-own-zero-dependency-egress-proxy.md)): Smokescreen v1.0.1 (opens non-443 ports on allowed hosts, forwards plain HTTP on arbitrary paths, and cannot hold connections awaiting interactive approval), Squid (no path-based `apt` exception without external helpers), mitmproxy (unnecessary TLS interception), OpenSnitch (requires `CAP_NET_ADMIN`, NFQUEUE, and eBPF in the kernel and filters IP packets after DNS).

### Forwarding rules

1. **TLS tunnel (`CONNECT <host>:443`):** permitted only to hosts in `allowed` (or approved via `DAODAN_ASK`) on port `443`. Resolves `host`, discards any non-public IP (`is_public_ip` blocks loopback, RFC 1918, link-local, CGNAT, multicast, reserved, IPv4-mapped IPv6, and NAT64 `64:ff9b::/96`), and tries public IPs sequentially (`connect_public`, IPv6 → IPv4 fallback) to prevent DNS rebinding to local networks.
2. **Plain `apt` archives (`GET`/`HEAD http://<host>/<path>`):** permitted on port `80` only for hosts prefixed `http://<host>` (always rejecting private, link-local, or CGNAT literal IPs; literal loopback `127.0.0.1`/`::1` is allowed by default, `allow_loopback_archives=True`, which CLI `main()` and so the container proxy keep) and safe `/.../dists/...` or `/.../pool/...` paths (`is_apt_archive_path` rejects control/NUL chars, whitespace, query, fragment, `;`, `\`, `.`/`..` segments, and `%2e`, `%2f`, `%5c`, `%00`, `%3b`). Validates header names as RFC 9110 tokens (blocking `obs-fold` and control chars) and forwards one request per connection (`Connection: close`, hop-by-hop headers stripped).
3. **Refusals without DNS resolution:** any other method, port, path, or host returns `HTTP/1.1 403 Forbidden` without resolving the refused hostname, preventing DNS exfiltration from the container.

### Caller–container wire protocol

| Channel | Format | Helper in `egress_proxy.py` |
|---|---|---|
| Startup (`stdout`) | `ready <port>` | Emitted when the listening socket opens |
| Refusal (`stdout`) | `@@daodan-refused {"host": "...", "port": "..."}` | `parse_events(log, MARK_REFUSED)` |
| Awaiting approval (`stdout`) | `@@daodan-asked {"host": "...", "port": "443"}` | `parse_events(log, MARK_ASKED)` |
| Client disconnected while waiting (`stdout`) | `@@daodan-gone {"host": "...", "port": "443"}` | `parse_events(log, MARK_GONE)` |
| Thread limit reached (`stdout`) | `@@daodan-full` | `count_full(log)` (`MAX_CONNECTIONS = 256`) |
| Interactive answer (`DAODAN_ASK`) | File `<DAODAN_ASK>/<sha256(host)>` containing `allow` or `deny` | `answer_filename(host)`, `write_answer_tar(...)` |

When `DAODAN_ASK` points to a directory inside the proxy container, a `CONNECT :443` to a host not in `allowed` stays open until the corresponding answer file appears (delivered via `docker cp - <container>:/` from `write_answer_tar`) or the client closes the socket (`@@daodan-gone`).

### Standalone usage and verification

```python
from daodan.core import egress_proxy
from daodan.core.egress_proxy import EgressPolicy, EgressProxy

# Container command & env with explicit allowlist:
cmd = egress_proxy.container_exec_command(
    port=egress_proxy.DEFAULT_PORT,
    allowed=("registry.npmjs.org", "pypi.org", "http://deb.debian.org"),
)
env = egress_proxy.proxy_environment(f"http://proxy:{egress_proxy.DEFAULT_PORT}", local=("localhost",))

# In-process Python server (empty allowlist by default):
policy = EgressPolicy(canonical=("pypi.org",))
allowed = policy.select_allowed(("pypi.org", "example.com"), always=("git.example.com",))
with EgressProxy(allowed=allowed, bind="127.0.0.1") as proxy:
    print(proxy.port)
```

Direct CLI invocation (empty allowlist when only the port is given): `python daodan/core/egress_proxy.py 3128 registry.npmjs.org http://deb.debian.org`.

Verification suites: [`tests/test_egress_proxy.py`](../../../tests/test_egress_proxy.py) (module isolation, zero imports/regex, empty default allowlist, `DAODAN_ASK` tar round-trip, IP and `apt` guards), [`tests/test_codebase_map_egress.py`](../../../tests/test_codebase_map_egress.py), and [`tests/test_codebase_map_container.py`](../../../tests/test_codebase_map_container.py).

## Isolation gaps and limits

The host boundary is never an accepted gap: nothing of the analysed project runs on the host, and the container gets no host mount ([Run the analysed project's code only in Daodan's container](../../adr/2026-12-11-run-project-code-only-in-daodans-container.md)). A case that reaches the host is fixed, not listed. Host programs, for example, resolve only from an absolute path or absolute `PATH` entries (`tree_scope.program`, `engines.tool_executable`), never from the working directory, and the model engines' CLIs start by default in an empty temporary folder ([Keep Git and host programs from running code the checkout names](../../adr/2026-12-11-keep-git-and-host-programs-from-running-code-the-checkout-names.md)).

A hardening that is missing inside or around the perimeter (the dedicated Kiri container, the disposable copy without host mounts, `.env` values replaced with the network off, the default-deny proxy) is a gap, listed below with its smallest fix. A gap marked accepted stays open by decision and is reopened only on a concrete case met on a real project ([Accept hardening gaps inside the container perimeter, never at the host boundary][perimeter]). Secret-specific holes (`dotenv_env`/`secret_env` `-e`, uncatalogued configs, service-image `.env` pulls, output masks, `daodan-dockerfile` `/daodan/state/dotenv-values.json`, host argv exposure) are in [Secrets & Masking](secrets-and-masking.md#known-secret-holes).

### Platforms without a container

Where Daodan's Kiri cannot start, no project code runs: each container run ends in `container.Gap` with its cause and remedy, never on another engine.

- macOS, and any system other than Windows and Linux (`NO_KIRI_HERE`).
- Linux without root (`NO_KIRI_LINUX_USER`): rootless Kiri is not measured.
- Linux as root with AppArmor enabled or SELinux enforcing (`kiri_linux.check_lsm`): Kiri is not measured there.
- Linux as root without cgroup v2 with the `cpu`, `memory` and `pids` controllers, overlayfs, `/dev/net/tun` or `/etc/resolv.conf` (`kiri_linux.check_kernel`), or without a util-linux `unshare` and `nsenter` on an absolute `PATH` entry that accept `--root` (and `--kill-child` for `unshare`) (`kiri_linux.check_tools`).
- Linux as root where the engine's folder, or a folder above it, is not owned by root or is writable by group or others (`kiri_linux.check_ownership`; for example a user's `XDG_CACHE_HOME` kept by `sudo -E`).
- Windows without WSL, where `wsl.exe` is not found (`container.wsl_program`; remedy: `wsl --install --no-distribution` as administrator, then restart Windows).
- Less than 1 GiB free on the drive of the engine's folder (`container.ENGINE_DISK_MIN`).

### Gaps

| Gap | Severity | Where in code | Smallest fix | Accepted |
|---|---|---|---|---|
| TLS tunnels to allowed hosts are relayed blind, and canonical hosts such as `registry.npmjs.org` also accept uploads | high | `egress_proxy.py` `relay`; `package-managers.json` | TLS interception with a CA in the container, or a read-only registry mirror run by Daodan | Yes: interception breaks certificate pinning ([ADR][tls]) |
| The `apt` path forwards in clear the client headers that are not hop-by-hop (`User-Agent`, `X-*`) | low | `egress_proxy.py` `fetch_archive`, `HOP_BY_HOP_HEADERS` | Forward only an allowlist of `apt` headers (`If-Modified-Since`, `Range`, `If-Range`, `Cache-Control`, `Accept`) | Yes ([ADR][perimeter]) |
| Image pulls leave outside the proxy with no approval: service images, base image at `create`, BuildKit image, and host `HEAD` in `docker_build.pinned` (refuses only local names and literal non-public IPs) | medium | `container.py` `pin`, `phase`; `docker_build.py` `pinned`; `network_guard.py` | Check each pulled image's registry host with `egress.decide` | Yes ([ADR][perimeter]) |
| DNS, UDP, ICMP, and gateway isolation from inside a run are not measured; no `--dns` is set | medium | `container.py` `INTERNAL_NETWORK`, `NO_HOST_ON_BRIDGE`, `internal_network` | Add a Modal probe test for DNS and gateway reachability from a prepare phase on Kiri | Yes ([ADR][perimeter]) |
| Execution, unsplit preparations, `generate`, `steps`, `own`, tools, `clone-node`, and services run as default image user (root on Daodan images) | medium | `container.py` `ROOT_PREPARE`, `OWN`, `SERVICE`, `run_once` | Pass `--user NOBODY` on execute where the image allows | Yes ([ADR][perimeter]) |
| Approvals are plain files writable by any process of the same user; `once`/`no` answers outlive a killed run | medium | `egress.py` `begin`, `end` | Clear the analysis's session rows in `begin()` | Yes ([ADR][perimeter]) |
| `project_file_of` accepts any `.../repositories/<a>/<b>/<c>/source` layout, not only the App's checkouts, and an exported `.daodan` carries its author labels (`egress.person()`: user name and a machine-local token) in clear, so a folder laid out that way, with a project file that reuses a leaked label, can pre-approve a host from the CLI or MCP | medium | `egress.py` `person`, `project_file_of`; `project_file.py` | Accept project files only under the App's work folder; strip author labels on export | No |
| Model engine endpoints are outside the egress policy: any `http`/`https` host (private IPs included) is accepted, and plain `http` sends prompts in clear | medium | `engines.py` `setting`, `MukadeRemote`, `list_models`; `network_guard.validate_url(allow_http=True, allow_local=True)` | Refuse or warn on plain `http` off loopback in `MukadeRemote` before Mukade is asked | Yes ([ADR][perimeter]) |
| The BuildKit daemon runs with seccomp and AppArmor unconfined, `SETUID`/`SETGID`, no `no-new-privileges`, `--oci-worker-no-process-sandbox` | low | `container.py` `BUILDKIT_FLAGS`, `BUILDKIT_ARGS` | — | Yes: rootless BuildKit builds its own user namespace ([ADR][buildkit]) |
| The engine CLI's `proxies` setting or `WSLENV` may inject host proxy variables into containers where Daodan sets none (unverified) | low | `container.py` `cli`, `start_services`, `start_pod` | Pass `proxy_environment(...)` with empty values to every `create` | No |
| Gradle, Maven, uv, Poetry, pip, and dotnet restores execute build logic; only Node restores disable lifecycle scripts | low | `preparation/` `RESTORES` | State "lifecycle scripts off" only for Node managers | Yes ([ADR][perimeter]) |
| MCP tools (`codebase_map_create_run`, `codebase_map_index`) and the plugin's async PostToolUse hook start container runs without asking; `--project ""` binds the start folder | low | `mcp_service.py`, `snapshot.py`, `mcp_server.py` | Reject empty `--project` | No |
| Approval pauses have no upper bound; proxy and engine logs are uncapped | low | `container.py` `attached`, `start_proxy`; `egress_proxy.py` | Cap paused time; set `--log-opt max-size` | Yes ([ADR][perimeter]) |
| A killed Daodan process leaves its containers and proxy running until the next `sweep`; services have no time limit | low | `container.py` `sweep`, `start_services` | Run `sweep` at App start | No |
| An allowed host refused on 443 (private IP) emits no gap; an unresolved host gives `502` with no log; approving host X also opens `http://X` `apt` paths; literal loopback archives are allowed by default (`allow_loopback_archives=True`, kept by the container proxy) | low | `egress.py` `collect`, `requests`; `egress_proxy.py` `allow_loopback_archives` | Emit `host_denied` for allowed-but-refused 443 rows | No |
| Runs failing with `OSError`/`RuntimeError` write no `container-runs.jsonl` row; `declared` writes `cause` unmasked | low | `container.py` `declared`, `run_once` | Append a row and mask `cause` in that branch | No |
| Not every installed tool is SHA-256-pinned: `scip-typescript`, `conan`, `poetry`, `tox`, `vcpkg`, `passt` | low | `indexers/typescript.py`, `indexers/runtime.py`, `preparation/`, `container.py` `INSTALL_PASTA` | Pin `vcpkg` to a commit; pass `--require-hashes` | Yes ([ADR][perimeter]) |
| Anonymous volumes from an image's `VOLUME` survive removal | low | `container.py` `_removed` | Pass `rm -f -v` | Yes ([ADR][perimeter]) |

[perimeter]: ../../adr/2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md
[tls]: ../../adr/2026-12-09-relay-tls-tunnels-without-interception.md
[buildkit]: ../../adr/2026-11-30-run-the-rootless-buildkit-daemon-unconfined-as-a-documented-exception.md
