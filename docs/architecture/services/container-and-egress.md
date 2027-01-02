# Cross-cutting · Container isolation and egress firewall

[← Orchestration](pipeline-orchestration.md) · [L3 · Run an analysis](../../README.md#shared-services) · [Secrets and masking →](secrets-and-masking.md)

> **Contract:** [Pipeline contract](../../specs/pipeline-contract.md#common-services) · **Summary:**
> [Safety model](../../overview/safety-model.md) · **Index:** [Architecture](../README.md) · **Related:**
> [Secrets and masking](secrets-and-masking.md) · **Problems met:**
> [Tool playbook](../../reference/tool-playbook.md#network)

## Responsibility

Give every step that runs project code one execution boundary: a container of Daodan's own engine over a disposable
copy of the project, with no host mount, whose only way to the network is a default-deny proxy. This page is the
detail behind the [safety model](../../overview/safety-model.md); environment-file rewriting and output masking are in
[Secrets and masking](secrets-and-masking.md).

| Module | Role |
|---|---|
| [`daodan/core/container.py`](../../../daodan/core/container.py) | The run (`run_in_container`, `run_once`, `run_commands`, `build_image`), the copy (`copy_perimeter`), phases, the proxy and pod containers, the run registry, and Kiri in WSL 2 on Windows |
| [`daodan/core/machine.py`](../../../daodan/core/machine.py) | The Linux machine as the App shows it on Windows: state, consumption, lines, on and off [by hand](#the-machine-by-hand) |
| [`daodan/core/kiri_linux.py`](../../../daodan/core/kiri_linux.py) | Kiri on Linux as root: host checks, engine root, namespaces, entry checks |
| [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py) | The launcher of the commands of steps 4 and 6 (`runner`, `TOOLS`, `IMAGE`) |
| [`daodan/core/preparation/`](../../../daodan/core/preparation/), `node_preparation.py`, `docker_build.py` | Toolchains and dependency restores, the Node restore shared by one analysis, a Dockerfile's build stage replayed as a preparation |
| [`daodan/core/egress.py`](../../../daodan/core/egress.py) | The host policy: canonical list, kept and session answers, pending requests, `preflight` |
| [`daodan/core/egress_proxy.py`](../../../daodan/core/egress_proxy.py) | The proxy itself, the gateway of a run's network, [standalone](#standalone-egress-proxy-egress_proxypy) |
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
4. Every phase that runs project code is on an internal network whose only exit is the proxy. No program is told
   about it: every outside name resolves to the proxy, which relays by the name the program itself states
   ([ADR][gateway]). The proxy opens the canonical hosts and the hosts the person allowed, at port 443; any other
   host waits there for an answer in the App and is refused elsewhere. At port 80 it passes only the files of an apt
   archive.
5. Each phase has limits on memory (swap equal to memory), processes and time, `no-new-privileges`, and only the
   environment the caller gives: no proxy variable and no proxy setting.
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
  distributions share. `engine.lock` allows one operation at a time, whichever installed version of Daodan asks
  (`engine_locks`, with [one exception](../../reference/tool-playbook.md#kiri-040)); stopping the engine terminates the
  distribution.
  A person can also keep it on [by hand](#the-machine-by-hand).
- **Linux as root** (`kiri_linux.start`). The daemon runs in private mount, PID, cgroup, UTS, IPC and network
  namespaces, after `pivot_root` into an engine root made of the Alpine base, Kiri's binaries and `pasta`, with a
  `daemon` cgroup leaf and a copy of `/etc/resolv.conf`. Each entry through `nsenter` first verifies the launcher's PID
  start time, command line and child (`verify_daemon`)
  ([ADR](../../adr/2026-12-08-start-kiri-on-linux-as-root-with-pivot-root-and-a-cgroup-leaf.md)).
- **Elsewhere** there is no engine: see [Platforms without a container](#platforms-without-a-container).

`lease` stops an engine it acquired when it exits. `node_preparation.analysis` keeps one engine
and the two Node seed volumes for a whole analysis.

### The machine by hand

On Windows the App's place «Macchine» shows the distribution and turns it on and off
([`daodan/core/machine.py`](../../../daodan/core/machine.py),
[ADR](../../adr/2026-12-25-let-a-person-turn-the-linux-machine-on-and-off-by-hand.md)).

- **On** (`Machine.start`, `own_engine(kept=True)`). The daemon runs and `engine.lock` is free. The next operation
  takes the lock, terminates the distribution and starts it for itself.
- **Off** (`App.machine_stop`, `Machine.stop`). The selected analysis is stopped, then the distribution is terminated,
  whoever holds the lock. Closing the App turns off only a machine turned on by hand that no operation holds.
- **Read** (`Machine.read`). `wsl --list --running` first, which starts nothing; then one command for the memory, the
  containers and what each uses. The callers share a reading for 3 seconds. A machine that does not answer within 20
  seconds is the state `no_answer`, and «Spegni» does not wait for it.
- **A container's lines** (`Machine.log`). `hold_phase` writes in the run's registry entry each phase and whether its
  output is private. Lines are read only for a phase that is not, of a run still alive, and shown after
  `_checked_output`.

**Example.** The person presses «Avvia» and the page says «Accesa», with no container. They analyse the shop: the page
now lists «Preparazione di strumenti e dipendenze» with its CPU and memory, and its last lines. They press «Spegni»:
the window says «Analisi fermata», the step under way that they turned the machine off, and «Rianalizza» starts the
analysis again.

Limits:

- An analysis that is not the selected one, or one started outside the App, loses its containers while its process
  goes on. It can turn the machine on again.
- A bare `password=…` in the lines is not masked: the common detector has no rule for it.
- Outside Windows the page says that the machine is not available.

### How a long step goes

A step that downloads or compiles for minutes must not look stuck, whatever tool works in it
([ADR](../../adr/2026-12-25-say-how-a-long-step-goes-with-the-figures-of-its-container.md)).

- **The phase.** Each phase that the container of an analyzer (step 5) or of an observer (step 7) opens is a `progress`
  event of the step with `within` (`Bus.within`): its name and when it began. Where the tool of that phase says
  [how far it is](../analysis-playbook.md#report-the-progress-of-a-tool), the same event has it, in numbers alone. No
  line the container prints reaches the page.
- **The figures.** While the step runs on the screen the App reads the machine (`Machine.read`) and shows, for each
  container that runs, its CPU, its memory, the bytes it received and the bytes it wrote, as `docker stats` gives them.
  They are on the step's page and in its «Attività». The proxy and the services' network are left out: they only pass
  on what the others do. Nothing is shown while no operation holds the machine, or when a reading fails.
- **It works or it stands still** (`Machine._quiet`). `quiet` is the seconds in which no running container used at least
  1% of a core nor wrote to its disk nor moved 300 kB a minute on the network, counted from the first reading that found
  them so. The page says «Sta lavorando», and from 60 seconds on «Fermo da 1 min», with what is still (`machineWork` in
  `viewer/app/machine.ts`). A tool's count that has just moved is a movement too: tests that wait for a clock use nothing
  and go on. `quiet` is null while neither is known, and the page says neither: no reading has seen a movement and a
  minute has not passed. Two readings more than 60 seconds apart say nothing of the time between them.
  A network is never silent, so the 300 kB leave out what keeps connections alive: a hung `npm install` sends a probe
  a second on each of its connections.

**Example.** The shop's `api` needs a library of 800 MB. Step 5 says «Preparazione degli strumenti e delle
dipendenze», «Fase iniziata alle 16:20», and under it «Sta lavorando», with «CPU 12%», «Memoria 504MiB di 8GiB», «Scaricati
412MB» and «Scritti su disco 398MB», which change at each reading. If the download hangs, after a minute the page says
«Fermo da 1 min» and «CPU, rete e disco sono fermi.»

Limits:

- These figures give no percentage: the container does not know how much is left. Only its tool can
  [say it](../analysis-playbook.md#report-the-progress-of-a-tool).
- A download under 300 kB a minute counts as still if the CPU is idle too. `docker stats` gives three digits, so past
  100 MB the same holds under 1 MB a minute, and past 1 GB under 10 MB.
- A process that spins without doing anything useful uses the CPU, and is not said to be still.
- The figures come from the machine's page, so they exist on Windows only.
- They are of every container that runs in the machine: those of an analysis started outside the App appear too.

### One run (`run_once`)

Symbols are in `container.py` unless another module is named.

1. **Preflight** (`egress.preflight`, before any engine is acquired). Called by `container_runner` for steps 4 and 6,
   by each analyzer stage (`engine_pass`) and by `dynamic` for step 7. A declared host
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
   `link_outside` gap. Git runs with `tree_scope.GIT_OPTIONS`; inside a work tree, a Git that is missing, does not
   answer or cannot say what it ignores is a `Gap`.

   **Example.** The shop is cloned with `git clone --filter=blob:none --sparse`, so the `.gitignore` of `web/` was never
   downloaded. A tool then writes `web/.env.local`. Git cannot say that this file is ignored, and Daodan makes no copy.
   The person reads why, runs `git status` in the folder once and starts the analysis again.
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
   128 MiB, under the alias `proxy`; if it is not ready within 10 s the run fails. It listens at ports 53, 80 and
   443 with no `--sysctl`: Kiri, like Docker, sets `net.ipv4.ip_unprivileged_port_start=0` in each container's own
   network namespace (Kiri 0.4.0, `crates/kiri-init/src/linux/hostopts.rs`, `NET_DEFAULTS`), and a run on a real
   Kiri 0.3.2 showed it ([ADR][gateway], Evidence). Once it is ready, `name_resolver`
   reads the address the engine gave it on that network and writes `nameserver <address>` as the one file
   `resolv.conf` of a volume `daodan-dns-<12 hex>`, with `cp` into a container that never starts. Each later
   container that may ask the outside mounts that file read-only over `/etc/resolv.conf` (`resolver`, `RESOLVERS`).
   Kiri 0.4.0 offers no other way: its resolver answers no outside name on an internal network, with `--dns` too, and
   it refuses `--dns` to a container that joins another's network. Without an address, or with a failed write, the
   run fails before any project code.
9. **Tools** (`tool_phase`). The recipes of `preparation.NEEDS` install into the state volume only, without `/work`,
   with `CHOWN` and the capabilities their recipes name, behind the proxy. A failure ends the run.
10. **Pod and services** (`start_pod`, `start_services`). A pod container holds one network namespace on the internal
    network; each service and the execution join it with `--network container:<pod>`, so tests reach a service at
    `localhost` or at its name. The names are in the pod's hosts file (`--add-host`), which a joiner reads before it
    asks the resolver. A container that joins the pod mounts the run's resolver itself; a project's own service does
    not, so no outside name is answered to it, and the app Daodan starts as a service does (`proxied`). Services run
    with `SERVICE` (five capabilities) and are awaited up to `SERVICE_WAIT`
    (600 s) ([ADR](../../adr/2026-12-22-run-ci-and-compose-services-with-their-consuming-modules.md)).
11. **Preparation** (`phase` `prepare`, then `generate` and `steps`). It runs as `65532` with no capability (`RESTORE`)
    when `tools` is given and there are no CI steps and no `keep_root`; otherwise as the image's default user with
    `ROOT_PREPARE` (seven capabilities). Node restores pass `--ignore-scripts` and their lifecycle scripts run in
    `generate` ([ADR](../../adr/2026-11-28-install-node-packages-without-lifecycle-scripts-then-rebuild.md)); toolchains
    come from `mise` ([ADR](../../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)). A CI job's steps
    run at the end, beside the services. With `keep_root` (`docker_build.run`, and the [system packages a configure lacks](../../reference/build-tools/cmake.md#system-packages-the-configure-lacks)) the preparation's container is committed
    as `daodan-prepared-<token>` and execution starts from it. A failed preparation ends the run before execution
    ([ADR](../../adr/2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md)). One cut at its
    time limit does too, except for an indexer that reads the sources whatever was installed (`despite_cut`).
    A Dockerfile build can receive its own declared arguments. It cannot inherit private start inputs.
12. **Execution** (`phase` `execute`). `--cap-drop ALL`, plus `DAC_OVERRIDE` where the copy belongs to `65532`; the
    image's default user. `attached` counts the phase's seconds without the time a held connection waits for the
    person, and kills the container at the limit. A phase log is cut at `LOG_CAP` (64 MiB). When the code that
    `docker start -a` ends with is the engine's and not the command's, the phase is `failed` with the engine's own
    message and no exit code (`_engine_end`, [example](../../reference/tool-playbook.md#kiri-040)). Within an analyzer of
    step 5 a phase gets the smaller of its own limit and
    [what the analyzer has left](../steps/05-link-calls.md#time-and-phases) (`StageTime`).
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
    output and reports `execution_not_repeated`. It does the same where the PC no longer has the memory
    for a second run, or an analyzer has less time left than the first one took (`goes_again`).

**Example.** A late approval without memory. The till showed its window while a request for the shop's prices still
waited, and you allowed the host. By then another program has the PC's memory. Daodan keeps the window it saw and says
that it did not repeat the run.

**Example.** The time limit of step 12. A run may last ten minutes. After two it asks for a host that nobody has
decided about, and you answer in the App five minutes later. The five minutes of waiting do not count, so the run
still has eight.

In every run a script of the preparation, of the checks before the start or of the execution longer than
`SCRIPT_ARG_CAP` is staged as a file and verified by SHA-256 before it runs (`staged`,
[ADR](../../adr/2026-12-11-stage-long-command-scripts-as-sha-256-verified-files.md)). Windows takes no command line
longer than 32,767 characters, and the script of a shared Node restore, which is not staged,
[can still pass them](../../../benchmarks/module-runtime/priorities.md#open-after-later-runs).

**Example.** The shop adds three services built with Maven beside `billing`. The script that prepares the four is 42,000
characters long. It travels as a file of the copy, and the command line has its path and its hash.

`run_commands` runs several commands as data in one run. `build_image` builds a project image with a rootless BuildKit
daemon and `buildctl`, both on the internal network with the run's resolver, so the daemon's base-image pulls and each
`RUN` ask the proxy ([BuildKit](../../reference/build-tools/buildkit.md),
[ADR](../../adr/2026-12-06-build-the-dockerfile-stage-a-ci-names-as-a-test-read-with-buildx.md)).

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
- **Held connections** (`Asked`). Where a person answers, the proxy holds a connection to an undecided host before it
  passes anything on: a TLS client waits in its handshake, an HTTP client for its response. A thread reads the
  proxy's log every `egress.POLL` seconds, makes the request pending, and copies the answer into the proxy's container
  with `cp`. Elsewhere the proxy refuses at once and the request stays pending.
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

`egress_proxy.py` is a transparent proxy: the gateway of a network that has no other way out, where no program is told
about it. It never decrypts and never answers as the server. It holds no policy of Daodan's and no default allowlist:
`EgressPolicy`, `decide_host`, `select_allowed_hosts`, `EgressProxy` and `main()` default to empty lists. It uses the
standard library only, imports nothing from `daodan`, and uses no regular expression, so its source can be compressed
into a `python -c` argument for a bare container (`script_source`, `container_exec_command`). Connections are bounded
by a semaphore (`MAX_CONNECTIONS = 256`) and relayed with `selectors`. The reasons, and the ready-made tools
evaluated, are in [Make the run's proxy the transparent gateway of its network][gateway].

#### Forwarding rules

A host is open when it is allowed, or answered `allow`: with `DAODAN_ASK` set to a folder, a connection to any other
host is held until its answer file appears or the client leaves (`hold`); without it the proxy refuses at once. So it
does for the container's own name (`is_loopback`: `localhost`, a name under it, a loopback address), which no answer
could open. A connection is held only where its protocol lets the client wait in silence: after the TLS greeting
(rule 2) and after a `CONNECT` request (rule 5). The proxy sends nothing while it holds, and a plain HTTP request is
never held (rule 3). An open host is resolved only then, and connected only at a public address (`connect_public`):
`is_public_ip` rejects private, loopback, link-local, multicast, reserved and unspecified addresses, after unwrapping
IPv4-mapped IPv6 and NAT64 `64:ff9b::/96`. A name that leads to no public address is refused like a closed host.

1. **A name, UDP 53** (`dns_answer`). An `A` question for a name of two labels or more gets the proxy's own address,
   with a time to live of 60 seconds. `localhost` and a name under it get `127.0.0.1`. A name of one label gets «no
   such name»: in a run a service's name comes from the pod's hosts file. Any other record type gets an empty answer.
   No question goes to an outside resolver.
2. **TLS, TCP 443** (`_serve_tls`). The host is the server name of the client's greeting, which OpenSSL reads through
   `ssl`, stopped at the name (`server_name`). An open host is relayed byte for byte, greeting included, without
   interception ([ADR][tls]). A closed host gets the TLS alert `access_denied`, and so does a greeting that names no
   host.
3. **HTTP, TCP 80** (`_serve_http`). The host is the request's one `Host` header, read by `http.client.parse_headers`
   (`http_host`); a request without exactly one gets `400`. In the clear only rule 4 passes. Every other request
   gets `403 Forbidden` at once: any other host, open or not, any other method or path, and a `Host` that names
   another port. It is never held, also where a person could answer, and the refusal is in the log with the host and
   the port. The reason: to hold a plain connection to its host the proxy would have to read every request on it,
   since the next request on a connection kept open, a request sent before the first answer, or an `Upgrade` can
   name any other site of a server many sites share. What it carried would also cross the network unencrypted
   ([ADR][gateway]).
4. **An apt archive, TCP 80** (`fetch`). A host allowed as an `http://<host>` entry gets `GET` or `HEAD` of a path
   with a `dists` or `pool` folder in it (`is_apt_archive_path` rejects non-ASCII and control characters, spaces, `?`,
   `#`, `;`, `\`, dot segments and the encodings `%2e`, `%2f`, `%5c`, `%00`, `%3b`). The proxy makes the request
   itself. Header names must be tokens; hop-by-hop headers are dropped; one request per connection
   (`Connection: close`), and nothing that follows the first request on it is sent on. Any other request to that
   host follows rule 3.
5. **A tunnel, TCP 3128** (`_serve_tunnel`). `CONNECT <host>:443` only, for a client that has no network of its own
   and is given the proxy's address: the same hosts and answers as rule 2, with `200 Connection established` before
   the relay. Nothing of a project is told about it. In a run its one user is Daodan's passive-scan route
   ([ADR][zap]). A `CONNECT` to another port, and any other request there, gets `403`.
6. **Failures.** A request head over 64 KiB (`HEAD_CAP`) gets `431`, and a head or a TLS greeting has 30 seconds
   in all (`HEAD_SECONDS`). An open host that cannot be reached gets `502` over HTTP or a tunnel and the TLS alert
   `internal_error` over TLS, logged as `@@daodan-unreached` rather than `@@daodan-refused` so an upstream socket
   error never produces a false `host_denied`. A proxy with no room answers `503` at ports 80 and 3128 and closes the
   connection at port 443.
7. **Waiting and the log.** At most half the proxy's connections wait for a person at once (`hold`): past that, a
   host nobody decided is asked, answered with the refusal and recorded as `@@daodan-gone` without `@@daodan-refused`,
   so the open hosts keep their room and approving the host in the same turn leaves no false `host_denied`. Each event
   is one line of the log, written once, and no more than `EVENTS` of them. A name with a sign no host name has is
   neither asked about nor logged.

**Example.** Many waits at once. A test suite of the shop opens 300 connections to `https://hooks.example.org`,
which nobody decided, while its restore still downloads from `registry.npmjs.org`. The App shows one request for
the host. The proxy keeps the first connections waiting and refuses the others with the TLS alert, so the restore
goes on at the same speed.

**Example.** A program that was told nothing. A lifecycle script of the shop's `web` downloads a binary from
`registry.npmjs.org` with Node's own `fetch`, which reads no proxy setting. The name resolves to the proxy, which
reads `registry.npmjs.org` in the TLS greeting and relays the connection, because that registry is open without
asking. You see nothing: the script ends as it would on your computer.

**Example.** A host nobody decided. A test of the shop's `api` calls `https://hooks.example.org`. In the App the
proxy holds the connection before the handshake is answered, and the request appears with the host and port 443;
with `once` the handshake goes on and the test notices only the wait. From the command line nobody can answer: the
test gets the TLS alert at once, and `daodan egress` lists the request.

**Example.** A host you refused. You answered `no` for `tracker.example.org`, and an install script of the shop asks
for it again. Over TLS it gets the alert `access_denied`, over plain HTTP `403 Forbidden`, and the name is never
looked up outside. The run's gap is `host_denied`, with the host and the port.

**Example.** Plain HTTP. To check a package signature, a tool of the shop's restore sends a `POST` to
`http://ocsp.example.org`. The proxy answers `403 Forbidden` at once, in the App too, and the tool goes on or fails
as it does without an answer. After the run the host is a request with port 80. A yes opens it at port 443 only, so
the same `POST` is then a `host_denied` gap. `http://deb.debian.org` is different: it is open without asking as an
apt archive, so `apt-get` reads its `dists` and `pool` files, and any other request to it is refused the same way.

**Example.** An allowed host that does not answer. During the shop's restore, a mirror of `registry.npmjs.org` drops
one connection, and `npm` retries and finishes. The proxy sends the failed attempt the TLS `internal_error` alert and
logs `@@daodan-unreached`, not a refusal. You see no `host_denied` gap, and the restore cache is kept.

#### What does not pass

**Example.** A step of the shop clones `git@git.example.org:shop/theme.git`, over SSH at port 22. Only port 443 and
an apt archive's files at port 80 leave the run's network, so the connection fails inside the container and the step
stops at that line. Nothing reached the proxy: the App asks nothing, and no gap names the host.

- **Plain HTTP.** Apart from an apt archive's files, nothing passes at port 80: certificate revocation lists and
  OCSP answers served over plain HTTP, `gpg --recv-keys` over `hkp` at port 80, any other `http://` download. The
  refusal is recorded, as in the example above. In a recorded corpus, measured with the proxy that was given
  through variables and had the same rule, 31 of 234 projects had hosts refused at port 80
  ([`priorities.md`](../../../benchmarks/module-runtime/priorities.md)).
- **Another port, UDP and a literal IP address.** Only TCP 443 leaves the network, and an apt archive's files at 80.
  Nothing is asked and nothing is recorded for the rest, QUIC among it.
- **TLS without a server name.** It is refused, and the refusal names no host, so no request lists it.
- **DNS over TCP.** Not served. The answers fit a datagram.
- **`/etc/resolv.conf`.** It is read-only in a run's containers: a step that rewrites it fails at that line.
- **A long wait.** A held TLS connection meets its client's own handshake timeout. A client that gives up is recorded
  (`@@daodan-gone`), and the answer opens the next attempt.
- **Addresses.** Every outside name resolves to the proxy's one address: a program that compares the addresses of two
  hosts finds them equal.
- **A program that refuses private addresses.** One that checks where a name resolves before it connects finds the
  proxy's private address for every public name and may refuse it. Not measured on a project
  ([ADR, with an example][gateway]).

#### Wire protocol

**Example.** Checkout contacts a registry during build and opens another connection
when the app starts. The module run reports two contacts, one at `build` and one at
`start`. Approving another host leaves no contact until the proxy opens an upstream socket.

**Example.** A request arrives in the millisecond when the app becomes ready. Either
startup or the first visit could have caused it. The contact keeps a null phase and
`contact_phase_unknown`. A transport can also serve several requests.

The gateway timestamps the opening on Kiri's Linux clock. A separate image build is
always `build`. The module runner marks installation, each build and each test with
GNU date. Its Node driver marks startup until readiness and exploration during the
visit on the same clock. A tag selects this run's markers. Only a timestamp strictly
inside one finished interval counts. Ties, overlaps, missing markers, an overflow of
the interval budget and uninstrumented commands leave the phase unknown. A background
service can connect during any interval. The phase describes time alone.

The container discards the contact timestamp and filters private destinations with
the same active mask as network requests. Only host, numeric port and phase reach
`contacts`. The outer dynamic run includes fresh attempts, including failed attempts,
once, and keeps `contact_gaps` separately. The proxy emits up to 4,096 established
contacts, then signals `contact_limit`. The [runtime benchmark](../../../benchmarks/connection-sites/README.md)
left both observers disabled. `contact_origin_unknown` records the lack of a verified
caller even when every phase is known.

| Channel | Format | Helper |
|---|---|---|
| Startup, on stdout | `ready <dns> <http> <tls> <tunnel>`, the four ports it took | |
| Refusal | `@@daodan-refused {"host": "...", "port": "..."}`, both empty where the client named no host and port number: what it wrote in their place can be a credential | `parse_events(log, MARK_REFUSED)`, which drops a row without a host |
| Unreachable open host | `@@daodan-unreached {"host": "...", "port": "..."}` | `parse_events(log, MARK_UNREACHED)` |
| Established transport | `@@daodan-allowed {"host": "...", "port": "...", "ms": 1234}` for each connection | `parse_events(log, MARK_ALLOWED)` preserves repetitions |
| Contact budget exhausted | `@@daodan-contact-limit` once | `egress.contacts` reports a gap independently of decisions |
| Held for an answer | `@@daodan-asked {"host": "...", "port": "443"}` | `parse_events(log, MARK_ASKED)` |
| Client left while held | `@@daodan-gone {"host": "...", "port": "443"}` | `parse_events(log, MARK_GONE)` |
| Connection limit reached | `@@daodan-full` | `count_full(log)` |
| Answer | The file `<DAODAN_ASK>/<sha256(host)>` holding `allow` or `deny` | `answer_filename`, `write_answer_tar` |

#### Standalone usage

In process, `EgressProxy(allowed=..., bind="127.0.0.1")` is a context manager. With port 0, the default, each listener
takes a free port, read from `dns_port`, `http_port`, `tls_port` and `tunnel_port`. From the command line,
`python daodan/core/egress_proxy.py registry.npmjs.org http://deb.debian.org` listens on 53/udp, 80, 443 and 3128;
`--ports DNS,HTTP,TLS,TUNNEL` names four others, and `0` takes a free one.
A client finds it when its resolver is the proxy's address; in a run that is the mounted `resolv.conf` of step 8.
The proxy keeps a resolver of its own for the names it opens.
Tests: `tests/test_egress_proxy.py`, `tests/test_codebase_map_egress.py`, `tests/test_codebase_map_container.py`.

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
| `time_limit_reached` | `phase` | A phase of an analyzer of step 5 was cut off at its time limit, or did not start because the analyzer's time was spent. Its outputs are still copied out through the secret check; the adapter decides which of them are whole. |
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
| TLS is relayed blind, and canonical hosts such as `registry.npmjs.org` also accept uploads | high | `egress_proxy.relay`; `package-managers.json` | TLS interception with a CA in the container, or a read-only registry mirror | Yes ([ADR][tls]) |
| Over HTTP/2 a client may send requests for a second host on the TLS connection the proxy opened for an allowed one, when that host's certificate also names the second and its server answers for it: every name resolves to the proxy's one address, and the proxy decides once per connection, by the server name of the greeting. The reach ends at the names the allowed host's own certificate and server cover. Not measured | medium | `egress_proxy.dns_answer`, `_serve_tls` | None known: the proxy cannot see inside TLS | No: a known limit with no code ([ADR, with an example][gateway]) |
| The engine pulls service images, base images, BuildKit and Dockerfile stage images outside the project proxy without a separate host decision | medium | `container.pin`, `phase`, `docker_build.pinned`, `network_guard` | Check each image's registry host with `egress.decide` | Yes ([ADR][perimeter]) |
| No `--dns` is set, since Kiri's resolver answers no outside name on an internal network with it: the run's resolver is the mounted `resolv.conf`. UDP, ICMP and the isolation of the bridge's own gateway from inside a run have no test | medium | `INTERNAL_NETWORK`, `NO_HOST_ON_BRIDGE` | A probe from a prepare phase on a real Kiri | Yes ([ADR][perimeter]) |
| The proxy's wiring in the engine is measured on Kiri 0.3.2 and has no run on 0.4.0: the mounted `resolv.conf` of a phase and of a joiner of the pod, ports 53, 80 and 443 bound by uid `65532`, and BuildKit's base-image pull and `RUN` through the proxy | medium | `name_resolver`, `resolver` | The same tests on a real Kiri 0.4.0 | No: it waits for that run ([ADR][gateway]) |
| Execution, a preparation that is not a restore as `65532` (with its `generate` and `steps`), `own`, `tools`, `clone-node` and services run as the image's default user | medium | `ROOT_PREPARE`, `OWN`, `SERVICE`, `run_once` | Pass `--user` on execution where the image allows | Yes ([ADR][perimeter]) |
| Tools installed inside the container are pinned by version, not by SHA-256: the npm packages of the indexers and observers (`scip-typescript`, `pyright` and what the hash-checked package of `scip-python` depends on, `@vue/language-core`), and `conan`, `poetry` and `tox` from `uv pip`. The `vcpkg` repository is cloned at its default branch (its tool binary is hash-checked), and `passt` comes from Alpine's `apk` | medium | `indexers/typescript.py`, `python.py`, `components.py`; `preparation/cmake.py`, `python.py`, `tox.py`; `INSTALL_PASTA` | Install from a lockfile with integrity hashes; clone `vcpkg` at a commit | Yes ([ADR][perimeter]) |
| The MCP tools `codebase_map_create_run` and `codebase_map_index` start container runs on request and accept `run_commands="preselected"`; nothing checks that a person was asked | medium | `mcp_server.py`, `mcp_service.py` | Ask for a confirmation in the App before a run an MCP caller starts | No |
| With `--dangerously-allow-all-hosts` the project's code reaches every public host for that analysis: an install script, a build or a test can send out what the container holds | high | `egress.analysis`, `collect` | Run a repository that is not trusted without the flag | Yes ([ADR](../../adr/2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)) |
| Pending requests and session answers are plain files any process of the same user can write; `begin` does not clear session answers, so `once` and `no` outlive a killed analysis | medium | `egress.begin`, `end` | Clear the session rows in `begin` | Yes ([ADR][perimeter]) |
| `project_file_of` accepts any `repositories/<a>/<b>/<c>/source` layout, and the author label is not a signature | medium | `egress.person`, `project_file_of` | Accept project files only under the App's work folder | No |
| Model endpoints are outside the egress policy: `http` and local addresses are accepted | medium | `engines.py` (`validate_url(allow_http=True, allow_local=True)`) | Refuse plain `http` off loopback | Yes ([ADR][perimeter]) |
| The BuildKit daemon runs with seccomp and AppArmor unconfined, `SETUID` and `SETGID`, without `no-new-privileges` | low | `BUILDKIT_FLAGS`, `BUILDKIT_ARGS` | None | Yes ([ADR][buildkit]) |
| No `create` passes a proxy variable, so nothing overrides one that a proxy configuration of the engine's own command line would add | low | `phase`, `start_pod`, `start_services` | Pass empty proxy variables to every `create` | No |
| Gradle, Maven, uv, Poetry, pip and dotnet restores execute build logic, and Cargo runs the build scripts of a program with a window as `65532` in the preparation, which reaches the allowed hosts; only Node restores turn scripts off | low | `preparation.RESTORES`, `preparation/native_libraries.py` | None | Yes ([ADR][perimeter]) |
| The proxy's log is uncapped | low | `attached`, `start_proxy` | Cap the log | Yes ([ADR][perimeter]) |
| A killed Daodan leaves its containers, its proxy and its temporary folder until the next run's `sweep` (a run killed with another temporary folder set leaves the folder); a started service has no time limit | low | `sweep`, `start_services` | Run `sweep` at App start | No |
| Client headers other than hop-by-hop ones and `Host` are forwarded to an `apt` archive | low | `EgressProxy.fetch` | Forward a fixed set of headers | Yes ([ADR][perimeter]) |
| A run that fails with `OSError` or `RuntimeError` appends no row for the failure; `declared` writes its cause unmasked | low | `run_once`, `declared` | Append a row and mask the cause | No |
| Anonymous volumes of an image's `VOLUME` survive removal (`rm -f` without `-v`) | low | `_removed` | Pass `-v` | Yes ([ADR][perimeter]) |

## Handoffs

- **Steps 4 and 6** call `container_runner.runner`: [04](../steps/04-find-modules.md),
  [06](../steps/06-find-entry-points.md).
- **Step 5** analyzers call `run_in_container`: [05](../steps/05-link-calls.md).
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
[gateway]: ../../adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md
[zap]: ../../adr/2026-12-13-run-passive-zap-in-kiri.md
[buildkit]: ../../adr/2026-11-30-run-the-rootless-buildkit-daemon-unconfined-as-a-documented-exception.md
