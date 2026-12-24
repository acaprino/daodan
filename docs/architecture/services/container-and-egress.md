# Cross-cutting · Container isolation and egress firewall

[← Orchestration](pipeline-orchestration.md) · [L3 · Run an analysis](../../README.md#shared-services) · [Secrets and masking →](secrets-and-masking.md)

> **Contract:** [Pipeline contract](../../specs/pipeline-contract.md#common-services) · **Summary:**
> [Safety model](../../overview/safety-model.md) · **Index:** [Architecture](../README.md) · **Related:**
> [Secrets and masking](secrets-and-masking.md)

## Responsibility

Give every step that runs project code one execution boundary: a container of Daodan's own engine over a disposable
copy of the project, with no host mount, whose only way to the network is a default-deny proxy. This page is the
detail behind the [safety model](../../overview/safety-model.md); environment-file rewriting and output masking are in
[Secrets and masking](secrets-and-masking.md).

| Module | Role |
|---|---|
| [`daodan/core/container.py`](../../../daodan/core/container.py) | The run (`run_in_container`, `run_once`, `run_commands`, `build_image`), the copy (`copy_perimeter`), phases, the proxy and pod containers, the run registry, and Kiri in WSL 2 on Windows |
| [`daodan/core/kiri_linux.py`](../../../daodan/core/kiri_linux.py) | Kiri on Linux as root: host checks, engine root, namespaces, entry checks |
| [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py) | The launcher of the commands of steps 4 and 6 (`runner`, `TOOLS`, `IMAGE`) |
| [`daodan/core/sandbox_factory.py`](../../../daodan/core/sandbox_factory.py) | `SandboxSession`: preflight, then one engine lease shared by several runs |
| [`daodan/core/preparation/`](../../../daodan/core/preparation/), `node_preparation.py`, `docker_build.py` | Toolchains and dependency restores, the Node restore shared by one analysis, a Dockerfile's build stage replayed as a preparation |
| [`daodan/core/egress.py`](../../../daodan/core/egress.py) | The host policy: canonical list, kept and session answers, pending requests, `preflight` |
| [`daodan/core/egress_proxy.py`](../../../daodan/core/egress_proxy.py) | The proxy itself, [standalone](#standalone-egress-proxy-egress_proxypy) |
| [`daodan/core/network_guard.py`](../../../daodan/core/network_guard.py) | Public-address and URL checks for requests Daodan makes from the host |
| [`daodan/core/confinement.py`](../../../daodan/core/confinement.py) | Refusal of symbolic links and junctions on the paths the copy and the project file read |
| [`daodan/data/package-managers.json`](../../../daodan/data/package-managers.json) | The canonical hosts |

## Contract

**Reads:** the project folder, the files Git tracks in it, the command and its options, the project's kept network
answers in its `.daodan` file ([project file](../../specs/project-file.md)) and the answers of the current analysis.

**Writes:** in the caller's output folder, `container-runs.jsonl` (one row per phase), the phase logs and the declared
outputs; in Daodan's per-user shared folder, the run registry (`container-volumes/`), `egress-pending.json` and
`egress-session.json`. Nothing is written in the project, except in Daodan's own store `.daodan/map`.

**Guarantees:**

1. Project code runs only in the container. Without an engine the result is a gap with cause and remedy
   (`container.Gap`, `state: "gap"`), never a host run ([Run the analysed project's code only in Daodan's
   container](../../adr/2026-12-11-run-project-code-only-in-daodans-container.md)).
2. The engine is Daodan's pinned Kiri (`KIRI_VERSION`), never the user's Docker, Podman or Kiri
   ([ADR](../../adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)).
3. The project is copied in with `cp -`, never mounted. `-v` names only volumes the run creates. An output folder
   inside the project and outside `.daodan/map` is refused with `ValueError`.
4. Every phase that runs project code is on an internal network whose only exit is the proxy. The proxy opens the
   canonical hosts and the hosts the person allowed; any other host waits for an answer in the App and is refused
   elsewhere.
5. Each phase has limits on memory (swap equal to memory), processes and time, `no-new-privileges`, and only the
   environment the caller gives plus the proxy variables.
6. Every container, network, volume and kept image is on record by name before it exists and is removed by name.

### Contract departures

Project code runs behind the proxy. Image pulls use the engine's own network.
For a Dockerfile stage, `docker_build.pinned` screens the registry address and
delegates tag resolution to `container.pin`. The engine pulls and inspects the
image, including registry authentication. This can transfer layers even when
only the digest is needed. The address check cannot constrain the engine's DNS,
redirects or authentication endpoints. Most phases also run as the image's
default user. See [Hardening gaps](#hardening-gaps).

## Mechanics

### The engine

`find_engine` returns Daodan's Kiri or raises `Gap`; `unavailable` says why none can be asked for before anything is
downloaded. The engine is reached only through its Docker-compatible command line (`cli`).

- **Windows** (`own_engine`). Kiri's release package and an Alpine base, both checked by SHA-256, are imported as the
  WSL 2 distribution `daodan-kiri`, with automount and Windows interop off (`WSL_CONF`). The daemon runs in a network
  namespace of its own that `pasta` joins to the outside (`DAEMON`), so it changes nothing of the namespace all WSL
  distributions share. `engine.lock` allows one operation at a time; stopping the engine terminates the distribution.
- **Linux as root** (`kiri_linux.start`). The daemon runs in private mount, PID, cgroup, UTS, IPC and network
  namespaces, after `pivot_root` into an engine root made of the Alpine base, Kiri's binaries and `pasta`, with a
  `daemon` cgroup leaf and a copy of `/etc/resolv.conf`. Each entry through `nsenter` first verifies the launcher's PID
  start time, command line and child (`verify_daemon`)
  ([ADR](../../adr/2026-12-08-start-kiri-on-linux-as-root-with-pivot-root-and-a-cgroup-leaf.md)).
- **Elsewhere** there is no engine: see [Platforms without a container](#platforms-without-a-container).

`lease` and `SandboxSession` stop an engine they acquired when they exit. `node_preparation.analysis` keeps one engine
and the two Node seed volumes for a whole analysis.

### One run (`run_once`)

Symbols are in `container.py` unless another module is named.

1. **Preflight** (`egress.preflight`, before any engine is acquired). Called by `container_runner` for steps 4 and 6,
   by each analyzer stage (`engine_pass`, `SandboxSession.preflight`) and by `dynamic` for step 7. A declared host
   nobody decided gives `approval_required`. In the App, wait up to ten minutes for an answer first.
2. **Size and engine.** `_sized` preserves an explicit shape and otherwise uses the project's memory setting
   for runs and image builds. Without a setting `allocation` uses the host's free memory (on Windows with what the
   running engine's WSL 2 machine holds and does not use, `engine_tools.free_memory`) and the tool minimum
   (up to four CPUs and 16 GiB by default,
   [ADR](../../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)). Less free memory than
   the limit, or no engine, is a gap row written by `declared`.
3. **Registry and sweep.** `running` and `hold` put every name on the run's registry entry before creation. `sweep`
   removes what the entries of ended processes name on this engine; a removal that fails stays on record. The entry
   also names the run's temporary folder, where the copy and the logs not yet checked are. `sweep` removes it for an
   ended process whatever the engine, and only by a name with Daodan's prefix directly in the temporary folder, never
   a path and never through a link.

   **Example.** The person stops the shop's analysis while its tests print. The process is killed and its folder
   `daodan-copy-…`, with the log not yet checked, stays in the temporary folder. The next analysis finds the entry,
   sees that the process is gone and removes the folder before it starts.
4. **Copy** (`copy_perimeter`, `carried`). A tar of the files the snapshot perimeter walks and the files Git tracks,
   with Git's executable bit. No file is left out for its name or content
   ([ADR](../../adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)). What Git
   ignores stays out; a tracked link is kept as a link when its target is inside the project, else it is a
   `link_outside` gap. Git runs with `tree_scope.GIT_OPTIONS`; inside a work tree, a Git that is missing or does not
   answer is a `Gap`.
5. **Environment files** (`copy_perimeter`, `dotenv_values`, `dotenv_copy`). The secret check reads each environment
   file in the copy, including examples. A flagged or unchecked example becomes an empty file with a gap.
   A failed scan of a private file stops the copy. A reader with no network resolves the values and checks
   selected assignments. Preparation gets placeholders in private files.
6. **Service images** (`filled`, `pin`). Each service image is pulled by the engine and run by the digest its registry
   gave. A failed pull is a failed service row; the run goes on without it.
7. **Volumes.** With a preparation, the run creates `daodan-work-<token>` (`/work`) and `daodan-state-<token>`
   (`/daodan/state`), the only things the preparation hands to execution. `node_preparation.clone` copies the
   analysis's Node restore into them with no network. With `tools`, `own` gives `/work` to uid `65532` with the
   capability `CHOWN` only and no network; its failure ends the run.
8. **Firewall** (`firewall`, `internal_network`, `start_proxy`). `internal_network` requires Kiri 0.3.0 or later
   (`KIRI_ISOLATED`), else the gap `gateway_open`; it creates `daodan-net-<token>` with `--internal`, no IPv6 and no
   host address on the bridge. The proxy container runs `PROXY_IMAGE` by digest as `65532` with no capability and
   128 MiB, under the alias `proxy`; if it is not ready within 10 s the run fails.
9. **Tools** (`tool_phase`). The recipes of `preparation.NEEDS` install into the state volume only, without `/work`,
   with `CHOWN` and the capabilities their recipes name, behind the proxy. A failure ends the run.
10. **Pod and services** (`start_pod`, `start_services`). A pod container holds one network namespace on the internal
    network; each service and the execution join it with `--network container:<pod>`, so tests reach a service at
    `localhost` or at its name. Services run with `SERVICE` (five capabilities) and are awaited up to `SERVICE_WAIT`
    (600 s) ([ADR](../../adr/2026-12-22-run-ci-and-compose-services-with-their-consuming-modules.md)).
11. **Preparation** (`phase` `prepare`, then `generate` and `steps`). It runs as `65532` with no capability (`RESTORE`)
    when `tools` is given and there are no CI steps and no `keep_root`; otherwise as the image's default user with
    `ROOT_PREPARE` (seven capabilities). Node restores pass `--ignore-scripts` and their lifecycle scripts run in
    `generate` ([ADR](../../adr/2026-11-28-install-node-packages-without-lifecycle-scripts-then-rebuild.md)); toolchains
    come from `mise` ([ADR](../../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)). A CI job's steps
    run at the end, beside the services. With `keep_root` (`docker_build.run`) the preparation's container is committed
    as `daodan-prepared-<token>` and execution starts from it. A failed preparation ends the run before execution
    ([ADR](../../adr/2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md)).
    A Dockerfile build can receive its own declared arguments. It cannot inherit private start inputs.
12. **Execution** (`phase` `execute`). `--cap-drop ALL`, plus `DAC_OVERRIDE` where the copy belongs to `65532`; the
    image's default user. `attached` counts the phase's seconds without the time a held connection waits for the
    person, and kills the container at the limit. A phase log is cut at `LOG_CAP` (64 MiB).
    When a process start has private inputs, its build and verification run first in a separate container.
    Only after success does `deliver` place selected assignments in the disposable copy. The `dotenv`
    helper runs offline when it must update a prepared volume. The process receives only its own exports,
    in [an environment file](secrets-and-masking.md#container-environment-protection-and-output-masking) that lasts as long as the creation of
    the container (`environment_args`, `cli`).
    See [file delivery and image starts](secrets-and-masking.md#reading-a-private-file-at-start).
13. **Outputs** (`fetch`, `unpack`). Each declared output comes back with `cp <container>:<path> -`: regular files
    and folders only, names valid on every system, at most `OUTPUT_CAP` (1 GiB) per run and 300 s per output, never
    over an existing file. With a folder mapped to filenames, `output_requests` asks
    for each file separately. Each archive must contain exactly one regular file of
    the requested name. Missing files are skipped. All copies share the same byte
    budget. The browser uses this mode for a group with an explicit passive request.
14. **Record** (`append_record`). One row per phase (`own`, `tools`, `node-restore`, `node-generate`, `clone-node`,
    `prepare`, `generate`, `steps`, `dotenv`, `execute`, `service`, `ci_step`, `image_build`) with command, image, engine,
    limits, duration and outcome, and the copy's SHA-256 on `prepare` and `execute`. The row omits the environment.
    For every run, [output checks](secrets-and-masking.md#how-daodan-checks-a-runs-output) cover the command,
    image, failure messages and the log before publication. A private run replaces its values first and checks its
    staged files too; another run brings them back as printed, for the readers that parse them.
    The phase starts reporting immediately. A private run's log text reaches progress listeners only after the
    check; another run's chunks reach them as they come, and `module_runtime.Progress` keeps only Daodan's marks.
    Before asking about a refused or held connection, Daodan checks the destination. If displaying it
    would expose a private value, the connection stays closed and the run reports `output_withheld`.
    No request for that destination enters the pending list.
15. **Cleanup** (`finally`). Reads the proxy's refusals, removes what the registry names (`clean_run`), stops the
    engine unless the caller keeps it, and turns refusals into pending requests and gaps (`egress.collect`). In the
    App, `Asked.settle` waits what is left of each host’s own ten minutes. A late approval
    normally permits one more run. With `replay_execution=False` only a run that
    ended before entering `execute` can be repeated. Otherwise Daodan keeps the first
    output and reports `execution_not_repeated`.

**Example.** The time limit of step 12. A run may last ten minutes. After two it asks for a host that nobody has
decided about, and you answer in the App five minutes later. The five minutes of waiting do not count, so the run
still has eight.

`run_commands` runs several commands as data in one run; a script longer than `SCRIPT_ARG_CAP` is staged as a file and
verified by SHA-256 before it runs
([ADR](../../adr/2026-12-11-stage-long-command-scripts-as-sha-256-verified-files.md)). `build_image` builds a project
image with a rootless BuildKit daemon and `buildctl`, both on the internal network behind the proxy
([ADR](../../adr/2026-12-06-build-the-dockerfile-stage-a-ci-names-as-a-test-read-with-buildx.md)).

### Network egress with approval

`egress.decide` answers `allow`, `deny` or `ask` for a host; `start_proxy` passes the proxy only hosts it allows.

- **Canonical hosts** (`egress.REGISTRIES`). Every host of `package-managers.json`: `managers`, the registries of the
  package managers of a pinned revision of Wikipedia's list (`source`) plus Go modules, and `toolchains`, the download
  hosts of language toolchains. An `http://<host>` entry is an `apt` archive. Hosts that take uploads beyond a package
  publish are not in it
  ([ADR](../../adr/2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)).
- **Four answers** (`egress.REPLIES`). `always` and `block` hold for the project, in the table `network_answers` of
  its `.daodan` file, never in the analysed project. `once` and `no` hold for the analysis (`egress-session.json`):
  `egress.analysis` scopes requests and answers to a random identifier and the project. Each child stage joins that
  identifier. The App returns it with the answer. Concurrent runs cannot consume each other’s temporary permissions.
  Unanswered hosts stay visible after the analysis. A temporary answer between runs goes to the next run.
- **Only the App takes a person's answer** (`egress.reply`). MCP and the command line list the pending requests
  (`egress.groups`) and take no answer. `egress.answerable` is true in processes the App starts
  (`DAODAN_ANSWERS=app`) and in an analysis started with the flag below
  ([ADR](../../adr/2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)).
- **Every public host for one analysis** (`--dangerously-allow-all-hosts`, on `daodan snapshot write` and
  `daodan resolve_edges MANIFEST --pass`). The flag sets `allow_all_hosts` on `pipeline.run`, which enters
  `egress.analysis(project, allow_all_hosts=True)`; the detached pass and each analyzer stage receive the flag in
  their command line (`engine_pass.engine_command`, `_launch`). Within that analysis `egress.collect` answers each
  request at once through `egress.respond`: `once` for a public host, `no` for a literal private, loopback, link-local
  or cloud-metadata address and for a `localhost` name (`host_denied`). The proxy still connects an allowed name only
  to a publicly routable address (`egress_proxy.connect_public`), and a blocked host stays blocked. Each answer is kept
  beside the session answers with `"by": "flag"` (`egress.answered`) and ends with the analysis; nothing is written
  to the project file or to the canonical hosts. The command prints one warning line on stderr, and the journal
  carries a `warning` event when the analysis starts and one when it ends, with the answers (`pipeline._flagged`). No
  App setting, MCP tool argument or environment variable sets it. `benchmarks/module-runtime/modal_corpus.py`, which
  calls Python and no command, enters the same `egress.analysis`
  ([ADR](../../adr/2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)).
- **Held connections** (`Asked`). Where a person answers, the proxy holds a request to an undecided host, be it a
  tunnel or a fetch. A thread reads the proxy's log every `egress.POLL` seconds, makes the request pending, and copies
  the answer into the proxy's container with `cp`. Elsewhere the proxy refuses at once and the request stays pending.
- **Answers not approved here.** Only the rows the person approved on this computer apply (`egress.approved`, kept
  in the person's own folder by the place of the file; the author named in a row authorizes nothing). The App shows
  the other rows of a `.daodan`, as those of a received one, and asks to confirm them (`/api/app/project/network`)
  ([ADR](../../adr/2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md)).
- **No project file.** A folder that is not a checkout of the App has no lists: `egress.keep` refuses `always` and
  `block` for it.
- **No host lookup by default.** `egress.collect` resolves the name of an undecided host on the host machine only when
  asked (`resolve_dns`), at most `LOOKUPS` (16) names per analysis.
- **Local dependencies** (`preparation.base.refusal`). A dependency at an absolute path, or at a path that leaves the
  copy, is not restored: `local_dependency_refused`. One at a Git or URL address is not refused; its host asks.

### Standalone egress proxy (`egress_proxy.py`)

`egress_proxy.py` holds no policy of Daodan's and no default allowlist: `EgressPolicy`, `decide_host`,
`select_allowed_hosts`, `EgressProxy` and `main()` default to empty lists. It uses the standard library only, imports
nothing from `daodan`, and uses no regular expression, so its source can be compressed into a `python -c` argument for
a bare container (`script_source`, `container_exec_command`). Connections are bounded by a semaphore
(`MAX_CONNECTIONS = 256`) and relayed with `selectors`. The ready-made proxies evaluated are in
[Use Daodan's own egress proxy, and fetch for clients that open no tunnel](../../adr/2026-12-24-use-daodans-own-egress-proxy-and-fetch-for-clients-that-open-no-tunnel.md).

#### Forwarding rules

1. **`CONNECT <host>:443`.** Only to an allowed host, or one answered `allow`: with `DAODAN_ASK` set to a folder, the
   connection to any other host stays open until its answer file appears or the client leaves; without it the proxy
   refuses at once. So it does for the container's own address (`is_loopback`: `localhost`, a name under it, a
   loopback address), which no answer could open. `connect_public` resolves the host and connects only to public
   addresses: `is_public_ip` rejects private, loopback, link-local, multicast, reserved and unspecified addresses,
   after unwrapping IPv4-mapped IPv6 and NAT64 `64:ff9b::/96`. The tunnel is relayed without interception
   ([ADR](../../adr/2026-12-09-relay-tls-tunnels-without-interception.md)).
2. **`GET` or `HEAD https://<host>/<path>`, with no body.** BusyBox's `wget` asks this, since it opens no tunnel. The
   proxy makes the request itself (`EgressProxy.fetch`), to the same hosts, port and addresses as a tunnel and on the
   same answers. First it verifies the server's certificate with the authorities of its own image. Where that fails,
   the server gets no request, and the client a `502` with the reason in its first line. `Host` is always the host that
   was decided. The other headers and the single request follow rule 3. `wget` closes its side after asking: a client
   that did so receives `100 Continue` while it waits, and has left once it resets the connection or acknowledges
   nothing for five seconds. It reads no `NO_PROXY`: `wget https://localhost/health` reaches the proxy too, and is
   refused at once
   ([ADR](../../adr/2026-12-24-use-daodans-own-egress-proxy-and-fetch-for-clients-that-open-no-tunnel.md)).
3. **`GET` or `HEAD http://<host>/<path>`.** Only for an `http://<host>` entry, on port 80, and for a path with a
   `dists` or `pool` folder in it (`is_apt_archive_path` rejects non-ASCII and control characters, spaces, `?`, `#`,
   `;`, `\`, dot segments and the encodings `%2e`, `%2f`, `%5c`, `%00`, `%3b`). Header names must be tokens; hop-by-hop
   headers are dropped; one request per connection (`Connection: close`). A literal non-public address is refused,
   except loopback while `allow_loopback_archives` is true, its default.
4. **Anything else** gets `403 Forbidden`, and the refused name is never resolved. A request head over 8192 bytes
   gets `431`; an upstream that cannot be reached gets `502`.

**Example.** The shop's `Dockerfile` starts from Alpine, and one step runs `wget
https://downloads.example.org/tool.tar.gz`. The App asks you about that host: with a yes the proxy downloads the file
for `wget`, with a no the build stops at that line. A later step runs `gpg --recv-keys`, whose helper `dirmngr` does
not look at the proxy variables. It has no way out, so the build stops there, and no request reaches the App.

#### Wire protocol

| Channel | Format | Helper |
|---|---|---|
| Startup, on stdout | `ready <port>` | |
| Refusal | `@@daodan-refused {"host": "...", "port": "..."}` | `parse_events(log, MARK_REFUSED)` |
| Held for an answer | `@@daodan-asked {"host": "...", "port": "443"}` | `parse_events(log, MARK_ASKED)` |
| Client left while held | `@@daodan-gone {"host": "...", "port": "443"}` | `parse_events(log, MARK_GONE)` |
| Connection limit reached | `@@daodan-full` | `count_full(log)` |
| Answer | The file `<DAODAN_ASK>/<sha256(host)>` holding `allow` or `deny` | `answer_filename`, `write_answer_tar` |

#### Standalone usage

In process, `EgressProxy(allowed=..., bind="127.0.0.1")` is a context manager whose `port` is the listening port;
`proxy_environment(address, local)` gives the proxy variables of a client. From the command line:
`python daodan/core/egress_proxy.py 3128 registry.npmjs.org http://deb.debian.org`. Tests:
`tests/test_egress_proxy.py`, `tests/test_codebase_map_egress.py`, `tests/test_codebase_map_container.py`.

## Gaps

<a id="isolation-gaps-and-limits"></a>

The host boundary is never an accepted gap: a case that reaches the host is fixed, not listed. Host programs resolve
only from absolute paths (`tree_scope.program`, `engines.tool_executable`)
([ADR](../../adr/2026-12-11-keep-git-and-host-programs-from-running-code-the-checkout-names.md)). A hardening missing
inside the perimeter is listed under [Hardening gaps](#hardening-gaps) ([ADR][perimeter]). Secret-specific holes are in
[Secrets and masking](secrets-and-masking.md).

### Gap kinds emitted

| Gap | Emitted by | Cause |
|---|---|---|
| A run with `state: "gap"` | `container.Gap`, `declared` | No engine here, too little free memory or disk, the engine busy or not starting, Git not answering, a preparation the engine did not commit |
| `memory_limit_reached` | `phase`, `_memory_kill`, `module_runtime.memory_kills` | A cgroup kill reported by the engine on a failed phase or a rise in the kernel counter around a module command. Keep the phase and limit. |
| `gateway_open` | `internal_network` | The engine is not Kiri 0.3.0 or later, so the host stays reachable on the bridge |
| `link_outside` | `carried` | A tracked link, or a folder on a file's path, leads outside the project: left out of the copy |
| `approval_required` | `egress.approval_gap` | Hosts nobody decided: before a step starts, after a run that failed, or named by a result that stands |
| `host_denied` | `egress.requests` | A host blocked by policy or a connection the proxy reports as refused. A refusal of an allowed HTTPS host identifies the proxy without attributing it to the user. |
| `proxy_connections_full` | `egress.full` | The proxy closed connections beyond 256 at once |
| `local_dependency_refused` | `preparation.base.refusal` | A dependency at an absolute path or outside the copy |

**Example.** The first two rows. You set 8 GB for a run and 5 GB are free. The run does not start, and its gap says
how much is free. With 8 GB free it starts, but if the build then needs more, the system stops it and the gap is
`memory_limit_reached`.

[Gaps](../../concepts/gaps.md#perimeter-and-safety) has an example of `link_outside`, and
[Gap kinds](../../reference/gap-kinds.md#cross-cutting-services) one of `host_denied` for a host the person allowed.

The gap record is defined in [Gaps](../../concepts/gaps.md).

### Platforms without a container

**Example.** Docker is installed on your Linux computer, and you start Daodan as a normal user. Daodan does not use
your Docker. Each step that needs a container ends in a gap that asks you to run the analysis as root, and the map
holds what can be read from the files.

Each case ends every container run in `container.Gap` with its cause and remedy, never on another engine.

- macOS, and any system other than Windows and Linux (`NO_KIRI_HERE`).
- Linux without root (`NO_KIRI_LINUX_USER`).
- Linux as root with AppArmor enabled or SELinux enforcing (`kiri_linux.check_lsm`).
- Linux as root without cgroup v2 with the `cpu`, `memory` and `pids` controllers, overlayfs, `/dev/net/tun` or
  `/etc/resolv.conf` (`check_kernel`), or without util-linux `unshare` and `nsenter` on an absolute `PATH` entry that
  accept `--root`, and `--kill-child` for `unshare` (`check_tools`).
- Linux as root where the engine's folder, or a folder above it, is not owned by root or is writable by group or
  others (`check_ownership`), for example a user's `XDG_CACHE_HOME` kept by `sudo -E`.
- Windows without WSL (`wsl_program`; remedy: `wsl --install --no-distribution` as administrator, then restart).
- Less than 1 GiB free on the drive of the engine's folder (`ENGINE_DISK_MIN`).
- `DAODAN_CONTAINER=off`, which the test suites set.

### Hardening gaps

| Gap | Severity | Where | Smallest fix | Accepted |
|---|---|---|---|---|
| TLS tunnels are relayed blind, and canonical hosts such as `registry.npmjs.org` also accept uploads | high | `egress_proxy.relay`; `package-managers.json` | TLS interception with a CA in the container, or a read-only registry mirror | Yes ([ADR][tls]) |
| The engine pulls service images, base images, BuildKit and Dockerfile stage images outside the project proxy without a separate host decision | medium | `container.pin`, `phase`, `docker_build.pinned`, `network_guard` | Check each image's registry host with `egress.decide` | Yes ([ADR][perimeter]) |
| No `--dns` is set, and DNS, UDP, ICMP and gateway isolation from inside a run have no test | medium | `INTERNAL_NETWORK`, `NO_HOST_ON_BRIDGE` | A Modal probe from a prepare phase | Yes ([ADR][perimeter]) |
| Execution, a preparation that is not a restore as `65532` (with its `generate` and `steps`), `own`, `tools`, `clone-node` and services run as the image's default user | medium | `ROOT_PREPARE`, `OWN`, `SERVICE`, `run_once` | Pass `--user` on execution where the image allows | Yes ([ADR][perimeter]) |
| Tools installed inside the container are pinned by version, not by SHA-256: the npm packages of the indexers and observers (`scip-typescript`, `scip-python` with `pyright`, `@vue/language-core`), and `conan`, `poetry` and `tox` from `uv pip`. The `vcpkg` repository is cloned at its default branch (its tool binary is hash-checked), and `passt` comes from Alpine's `apk` | medium | `indexers/typescript.py`, `python.py`, `components.py`; `preparation/cmake.py`, `python.py`, `tox.py`; `INSTALL_PASTA` | Install from a lockfile with integrity hashes; clone `vcpkg` at a commit | Yes ([ADR][perimeter]) |
| The MCP tools `codebase_map_create_run` and `codebase_map_index` start container runs on request and accept `run_commands="preselected"`; nothing checks that a person was asked | medium | `mcp_server.py`, `mcp_service.py` | Ask for a confirmation in the App before a run an MCP caller starts | No |
| With `--dangerously-allow-all-hosts` the project's code reaches every public host for that analysis: an install script, a build or a test can send out what the container holds | high | `egress.analysis`, `collect` | Run a repository that is not trusted without the flag | Yes ([ADR](../../adr/2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)) |
| Pending requests and session answers are plain files any process of the same user can write; `begin` does not clear session answers, so `once` and `no` outlive a killed analysis | medium | `egress.begin`, `end` | Clear the session rows in `begin` | Yes ([ADR][perimeter]) |
| `project_file_of` accepts any `repositories/<a>/<b>/<c>/source` layout, and the author label is not a signature | medium | `egress.person`, `project_file_of` | Accept project files only under the App's work folder | No |
| Model endpoints are outside the egress policy: `http` and local addresses are accepted | medium | `engines.py` (`validate_url(allow_http=True, allow_local=True)`) | Refuse plain `http` off loopback | Yes ([ADR][perimeter]) |
| The BuildKit daemon runs with seccomp and AppArmor unconfined, `SETUID` and `SETGID`, without `no-new-privileges` | low | `BUILDKIT_FLAGS`, `BUILDKIT_ARGS` | None | Yes ([ADR][buildkit]) |
| The pod, `own`, `clone-node` and services not marked `proxied` are created without the explicit proxy variables | low | `start_pod`, `start_services`, `own` | Pass empty proxy variables to every `create` | No |
| Gradle, Maven, uv, Poetry, pip and dotnet restores execute build logic; only Node restores turn scripts off | low | `preparation.RESTORES` | None | Yes ([ADR][perimeter]) |
| The proxy's log is uncapped | low | `attached`, `start_proxy` | Cap the log | Yes ([ADR][perimeter]) |
| A killed Daodan leaves its containers, its proxy and its temporary folder until the next run's `sweep` (a run killed with another temporary folder set leaves the folder); a started service has no time limit | low | `sweep`, `start_services` | Run `sweep` at App start | No |
| An unresolved host, or one whose certificate does not verify in a fetch, gives `502` without an event. Literal loopback archives are allowed | low | `egress.requests`; `egress_proxy` | Record these failures separately from denials | No |
| Client headers other than hop-by-hop ones and `Host` are forwarded to an `apt` archive and in a fetch | low | `EgressProxy.fetch` | Forward a fixed set of headers | Yes ([`apt`][perimeter], [fetch][fetch]) |
| An approved host is opened on 443 only: `decide` answers `allow` for `http://<host>`, the proxy serves port 80 only for `http://` entries, and the request ends `host_denied` | low | `egress_proxy._decide_compiled`, `EgressProxy.__init__` | Pass approved port-80 hosts as `http://` entries, or ask for them | No |
| A run that fails with `OSError` or `RuntimeError` appends no row for the failure; `declared` writes its cause unmasked | low | `run_once`, `declared` | Append a row and mask the cause | No |
| Anonymous volumes of an image's `VOLUME` survive removal (`rm -f` without `-v`) | low | `_removed` | Pass `-v` | Yes ([ADR][perimeter]) |

## Handoffs

- **Steps 4 and 6** call `container_runner.runner`: [04](../steps/04-find-modules.md),
  [06](../steps/06-find-entry-points.md).
- **Step 5** analyzers call `run_in_container` or `SandboxSession`: [05](../steps/05-link-calls.md).
- **Step 7** observers, services and the app run through `beside` and `run_in_container`:
  [07](../steps/07-run-and-observe.md).
- **The plan** reads `container.unavailable`, `egress.load` and `egress.pending` for its policy and for
  `awaiting_approval` ([Pipeline orchestration](pipeline-orchestration.md#the-shared-plan-plancurrent)).
- **The App** answers requests (`egress.reply`); MCP lists them in `codebase_map_status`; the command line's
  `--dangerously-allow-all-hosts` answers them by itself for one analysis
  ([Surfaces](../../overview/surfaces.md)).
- **Secrets.** The `.env` reader, placeholders and masks: [Secrets and masking](secrets-and-masking.md).

[perimeter]: ../../adr/2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md
[tls]: ../../adr/2026-12-09-relay-tls-tunnels-without-interception.md
[fetch]: ../../adr/2026-12-24-use-daodans-own-egress-proxy-and-fetch-for-clients-that-open-no-tunnel.md
[buildkit]: ../../adr/2026-11-30-run-the-rootless-buildkit-daemon-unconfined-as-a-documented-exception.md
