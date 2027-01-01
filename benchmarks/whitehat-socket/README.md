# Can a white-hat tool work in Kiri without Daodan's engine socket?

## Question

Two tools are candidates for the white-hat analysis
([D30.1](../../docs/plans/prodotto-minimo/piano.md#86--d301--definire-perimetro-e-regole-dingaggio-dellanalisi-white-hat),
[comparison](../../docs/research/review-whitehat-tools.md#confronto)). Decepticon 2.2.2 sends its commands over HTTP to
a container already running. By default, ARTEX 0.7.2 has a service that creates one container per scan through the
engine's socket.
Whoever holds that socket commands every container of the engine. Can each shape run in Kiri while the engine that runs
Daodan's own work keeps its socket to itself?

- **Route A, no socket.** Daodan starts every container. An agent asks a tools container over HTTP to reach the app.
- **Route B, separate engine.** A second Kiri, started only for the tool, gives its own socket to the tool's runner,
  which creates a network and a worker. The app under test runs in this engine too, so the tool commands it. Daodan's
  engine keeps running beside it.

**Example.** The bookshop's app answers with a page. In route A the tools container is already running and fetches the
page when the agent asks. In route B the runner first creates a worker, which fetches the page. In both,
the containers of Daodan's own analysis must stay out of the tool's reach.

## Component

`daodan/core/kiri_linux.py` (`start`), `daodan/core/container.py` (`internal_network`, `UNPRIVILEGED`, `PROXY_IMAGE`).
Nothing in `daodan/` uses the result yet.

## Method

- **Neither tool runs.** Four stand-ins of a few lines take their places: an app that answers one word, an agent, a
  tools server that knows one command (fetch a page) and a runner that speaks the engine's API. They measure a
  simplified shape of each tool's containers, not the tool.
- **Host.** A Modal VM Sandbox for each round, 4 CPU and 16 GiB, as root, with Kiri at `container.KIRI_VERSION`. A cloud session
  cannot run it: Kiri asks for cgroup v2.
- **Rounds.** Two, each a run of its own in a new VM, which starts both engines and stops them.
- **The second engine** is started by the same `kiri_linux.start`, with a home and a cgroup of its own.
  The probe then writes 4 GiB in its `memory.max`: Daodan's start sets no total today.

| Measure | Passes when |
| --- | --- |
| **A1, work** | the agent gets the app's word through the tools container, which runs as `65532` with no effective capability |
| **A2, no socket** | the app and the tools container have no mount and no engine socket |
| **A3, no way out** | the tools container reaches neither a public address nor an outside name, while a container on the default network reaches the address |
| **A4, two analyses** | with two analyses at once, the tools container of the first does not reach the app of the second |
| **B1, two engines** | both engines answer through different launchers, and the second has a cgroup of its own |
| **B2, work** | the runner creates an internal network and a worker through its socket, asking for the limits ARTEX [documents](https://github.com/BaaRai/ARTEX/blob/v0.7.2/docs/SANDBOX.md) (user `10001`, read-only root, no capability, 512 processes, 2 GB, 2 CPUs), and the worker gets the app's word |
| **B3, separation** | the second socket neither lists nor finds a container running in the first engine |
| **B4, total limit** | the worker's cgroup is under the second engine's, whose `memory.max` holds the value given to it. The effect under load is not tried |
| **B5, network closed from outside** | with the second engine's link to the outside ended, a container on its default network no longer reaches a public address, and B2 still works |
| **B6, end** | stopping the second engine removes its cgroup and leaves the first engine and its container running |

A1 also records whether the tools container can open a raw socket, which some network scans need.

The historical measurement used the retired engine launcher. A repeat requires
[conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal).

## Decision rule

Written before the run.

1. A route passes only if all its measures pass in both rounds. A measure that fails or ends in an error is enough not
   to pass.
2. If A passes, D30.1 proposes route A for Decepticon and no tool receives a socket in it.
3. If B passes, a separate engine stays a candidate for ARTEX, with the network closed from outside the engine (B5).
   Adopting it changes the
   [decision on the engine](../../docs/adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md), so it
   needs one of its own.
4. If B does not pass, ARTEX keeps only the ways the comparison already lists, and Decepticon stays first.
5. In no case does a tool receive the socket of the engine that runs Daodan's own work.

## Result

**Both routes pass: ten measures of ten in both rounds, on 24 December 2026** with Kiri 0.3.2 and kernel 7.3.4
([`run-1.json`](results/run-1.json), [`run-2.json`](results/run-2.json)).

- **Route A works with no privilege.** The tools container ran as `65532` with no capability, reached the app of its
  own analysis and none of the three other destinations tried: a public address, an outside name, the app of the other
  analysis. The host and the bridge's gateway were not tried.
- **It has a cost.** As that user, with no capability, a raw socket is refused, so a tool that builds its own packets, such as a SYN
  scan, does not work there. An ordinary connection does.
- **Route B works beside Daodan's engine.** The runner created its network and its worker. The engine accepted
  ARTEX's limits; that it applied them was not read back. Its socket did not show the first engine's containers, and the first engine kept working after the second was stopped.
- **The second engine starts with an open network.** A container on its default network reached the public address
  until the probe ended the engine's link. After that it did not, and the runner's task still worked, with an image already
  pulled: an engine closed this way pulls nothing more. Whoever holds
  the socket chooses the network of each container, so the limit has to stand outside the engine.

By the rule, D30.1 proposes route A for Decepticon, and a separate engine stays a candidate for ARTEX.

**The first run had a second round, which did not start.** The rounds were first planned in one VM. The engine keeps
its networks on disk after it stops, so the second round found the first one's and ended before any measure: this is
why `run-1.json` says `false` for both routes. The rule had not foreseen a round that never starts. As it had measured
nothing, it was not counted as failed: it was repeated alone in a new VM, with the same measures, and the script now does
one round per run. An engine keeps what an analysis leaves in its home, so a separate one has to have its networks
removed at the end, or its whole home.

## Limits

- The stand-ins are simpler than the tools. Decepticon's own container runs as root with ten capabilities and is shared
  between analyses, while the stand-in has none and serves one. ARTEX's worker goes through its own proxy, which the
  runner here leaves out. Whether the real tools accept these shapes is not measured.
- The stand-ins behave. Nothing here measures a hostile tool or a hostile app.
- A second engine shares the kernel with the first, and its daemon keeps every capability
  ([known limit](../kiri-everywhere/README.md#limits)). B3 measures what the API shows, not a boundary against a tool
  that tries to leave its engine.
- **The model is not in it.** With the link ended, a tool cannot call its model either. The way to Mukade is still to be
  designed, for both routes.
- One kind of host only. Windows, where the engine is a WSL 2 distribution, is not measured.
