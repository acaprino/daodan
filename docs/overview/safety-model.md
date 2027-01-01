# Safety model

[← Choose an interface](surfaces.md) · [First map 2 of 3](../README.md#make-your-own-map) · [Getting started →](getting-started.md)

**What happens when you open an unfamiliar project?** Daodan reads its files on your machine. Anything that
can run project code, including a build script, runs on a copy in a disposable container. If the container is
unavailable, Daodan skips that work and records a [gap](../concepts/gaps.md).

**Before starting an analysis**, decide whether to run tests and apps. Daodan runs selected commands
by default when Kiri is available. [Turn off observation](#what-runs-by-default) to skip those commands.
Build tools can still run in Kiri and download packages through its [proxy](#network).
Daodan's own model engines are off by default.

The sections below explain the guarantees and their limits. For implementation details see
[Container & Egress](../architecture/services/container-and-egress.md),
[Secrets & Masking](../architecture/services/secrets-and-masking.md) and
[AI touchpoints](../architecture/services/ai-touchpoints.md).

## Threat model

**What is protected**

- The host: the user's files and programs outside the analysed project.
- The user's credentials and secrets, on the host and in the project's own environment files.
- The network: the local network of the machine, and the hosts a run could send data to.

**What is untrusted**

- The analysed project. The adversary is a hostile repository: one whose build scripts, install scripts, tests,
  configuration files or Git settings are written to run code on the analyst's machine, read its secrets or send data
  out.
- The project's content as input to a model. A file can contain text written to steer the model that reads it.
- The network a project's code asks for: any host that is not a known package registry or toolchain download.

## Host and container

Project code runs only in Daodan's container, never on the host: builds, build scripts, macros, generators, plugins,
configuration that is code, installs with scripts, tests and the app. The rule has no exception and no fallback
([ADR](../adr/2026-12-11-run-project-code-only-in-daodans-container.md)).

### On the host

The host reads the project's files and runs only Daodan's own code and its pinned tools, started so that they execute
nothing of the project. The main ones:

| Tool on the host | What it does | Why it cannot run project code |
|---|---|---|
| tree-sitter grammars | Parse source files into syntax trees | A parser reads text and executes nothing |
| Git | Says which files are tracked and ignored | Every command starts with the file-system monitor and the hooks turned off, and Daodan runs no Git command that reads a file through a filter the project declares |
| Daodan's pinned Stack Analyzer | Recognises technologies from the inventory | It runs on Daodan's own pinned Node, in a folder of its own |
| Model engine CLIs, when configured | Call a model | They start by default in an empty temporary folder |

A host program is found only through an absolute `PATH` entry, never in the working directory, so a project cannot
supply its own `git` or `node` ([ADR](../adr/2026-12-11-keep-git-and-host-programs-from-running-code-the-checkout-names.md)).
Daodan refuses symbolic links along the paths it reads and writes in a project (`daodan/core/confinement.py`).

### In the container

Everything that executes the project runs through Daodan's container module (`container.run_in_container`, and
`container.build_image` for a project's Dockerfile): the build tools' own commands, dependency restores, route
scanners, the SCIP indexers, and the project's tests and app.

**Example.** A test deletes the whole folder of the shop and looks for the `API_TOKEN` that you set on your computer.
It deletes only the copy, and your files stay as they are. It finds no token, because Daodan does not pass the
variables of your computer to the container.

- **Daodan's own engine.** The engine is always Daodan's pinned Kiri, never the user's Docker, Podman or Kiri
  ([ADR](../adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)).
- **A copy, no host folder.** The container gets a copy of the files Git tracks and the perimeter walks. The project
  is never mounted. The only volumes are ones Daodan creates and removes: two for each run, and two more that hold a
  Node dependency restore for one analysis. A tracked link that leads outside the project stays out, as a
  `link_outside` gap. Declared outputs are copied back into a folder outside the project, or into Daodan's own
  untracked store inside it.
- **Disposable.** Each phase runs in its own container with limits on memory, processes and time. Containers,
  networks and volumes are registered by name before they exist and removed when the run ends. The next run removes
  what a killed run left.
- **No host environment.** Daodan passes a container only the variables it sets explicitly.

| Platform | Container |
|---|---|
| Windows | Kiri in a WSL 2 distribution of Daodan's own, with the Windows drive mounts and Windows program interop turned off |
| Linux, Daodan running as root | Kiri in namespaces of Daodan's own ([ADR](../adr/2026-12-08-start-kiri-on-linux-as-root-with-pivot-root-and-a-cgroup-leaf.md)). None where AppArmor is enabled or SELinux is enforcing |
| Linux, not as root | None |
| macOS | None |

Where the container cannot start, every step that needs it ends in a gap that states the cause and the remedy. Reading
on the host still works. The full list of such cases is in
[Platforms without a container](../architecture/services/container-and-egress.md#platforms-without-a-container).

## Dependency security

Before scheduling an npm restore, Kiri can omit a root when its effective lock identifies a public release
flagged as malware in the local catalog. This safeguard needs a catalog and a known release. It covers
Daodan's own npm preparation commands. It cannot cover arbitrary install commands in a project's scripts.
Keep the container boundary in place regardless of the result.

[Step 9](../architecture/steps/09-check-dependencies.md) checks the collected versions even on static runs.
A missing catalog leaves the check unavailable. Only the [catalog updater](../architecture/services/security.md)
contacts advisory providers. An installed package does not establish that the project executed it.

## Network

Every phase that runs project code sits on an internal network whose only way out is Daodan's egress proxy
([ADR](../adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md)). No
program is told about the proxy, and none needs a setting for it: every outside name resolves to the proxy, which
reads the host a connection names in its TLS greeting at port 443 and relays the connection without looking inside.
It opens an allowed host at that port, and only when the host resolves to a public address, so a name cannot lead to
the local network. Plain HTTP at port 80 stays closed, also for an allowed host: only the files of an `apt` archive
pass there. A refused connection gets a TLS alert or `403 Forbidden`, and its host name is not looked up outside.
[Nothing else leaves the network](../architecture/services/container-and-egress.md#what-does-not-pass).

**Example.** A test calls `192.168.1.10`, a printer in your office. The run's network has no route to that address,
and the proxy connects a name only to public addresses, so the test does not reach the printer, by its address or by
a name that leads to it. Even if you allow it, it stays closed.

[Container and egress](../architecture/services/container-and-egress.md#forwarding-rules) follows a program that was told nothing, a host you refused and a plain
HTTP request.

**Open without asking.** One catalogue, [`daodan/data/package-managers.json`](../../daodan/data/package-managers.json),
is the only fixed allowlist ([ADR](../adr/2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)):

- `managers`: the registries of the package managers, for example `registry.npmjs.org`, `pypi.org`,
  `repo1.maven.org`, `index.crates.io` and `api.nuget.org`;
- `toolchains`: the download hosts of language toolchains, for example `nodejs.org`, `go.dev` and
  `static.rust-lang.org`.

An `http://` entry is an `apt` archive, open on port 80 for its archive paths only. GitHub and container registries
are not in the catalogue. They ask like any other host.

**Any other host needs an answer.** The four answers are `always` and `block`, kept for the project, and `once` and
`no`, which last for one analysis.

**Example.** The build of the shop downloads a font from `fonts.example.org`. In the App the connection waits up to
ten minutes for your answer, and with `once` it goes on. When you start the analysis from the command line, nobody can
answer. The host is refused at once, and `daodan egress` lists the request.

| Surface | Who answers | An unanswered host |
|---|---|---|
| The App | The person, in the App. Each host waits up to ten minutes from its own first request, in this analysis. An unanswered request grants no access ([ADR](../adr/2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)) | Waits |
| The MCP server and the command line | Nobody | Refused at once, and `daodan egress` lists the request. A step that fails without the host records an `approval_required` gap |
| The command line with `--dangerously-allow-all-hosts` | The flag, for that one analysis: `once` for every public host, `no` for a literal private, loopback, link-local or cloud-metadata address, and the proxy refuses a name that resolves to one ([ADR](../adr/2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)) | Does not occur: each request is answered at once |

The flag exists on `daodan snapshot write` and `daodan resolve_edges MANIFEST --pass` only. No App setting, MCP tool
argument or environment variable sets it. It writes nothing to the kept answers or to the open list, its answers end
with the analysis, and each is recorded with the author `flag` in the analysis's journal.

A blocked or refused host that a run still tries to reach gives a `host_denied` gap. Kept answers live in the
project's `.daodan` file, beside the App's own checkout and never inside the analysed project. Only the answers whose
recorded author is the person running Daodan apply
([ADR](../adr/2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md)).

## What runs by default

Opening a saved map starts no analysis. During a new analysis, [step 7](../architecture/steps/07-run-and-observe.md)
uses your saved local selection. Where there is no selection it uses eligible commands from the project.
An explicitly empty selection stays empty. The [execution decision](../adr/2026-12-21-verify-only-selected-suites-before-application-starts.md#decision)
explains the default.

| Interface | Skip tests and app launches |
| --- | --- |
| App or Windows desktop | Turn off **Esegui i test e le app del progetto** on the repository screen before starting. The App remembers the switch. |
| CLI | Pass `--run-commands none` to `daodan snapshot write`. |
| MCP | Set `run_commands="none"` on `codebase_map_create_run` or `codebase_map_index` when starting a pass. |

This skips observation. [Command discovery](../architecture/steps/07-run-and-observe.md#contract-departures)
can still use a configured model. Other steps can still run builds, restores, route scanners and indexers in Kiri.
On the CLI and over MCP, `preselected` overrides saved choices for that pass.

**Example.** You turn off the tests and the app of the shop. Daodan still installs the packages and runs the build
tools in the container, because it reads the code with their help. No test starts, but code of the project can still
run there.

## What runs only when asked

- **Unconfirmed commands.** An assistant's proposal (`proposto`) stays out of preselection.
  A person must [select or confirm it](../adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md) in the App.
- **Models.** With no engine configured, Daodan's own code calls no language model. An `OPENAI_API_KEY` in the
  environment alone selects nothing
  ([ADR](../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)).

## Secrets

An app may need a real database URL to run. The model does not need the password inside that URL.
Daodan treats the two uses separately.

- **Before use.** The secret check reads each recognised environment file in scope, including examples such as
  `.env.example`. A flagged or unchecked example supplies no defaults. If a private file cannot be checked,
  Kiri stops the copy. A successful scan grants no access to its values.
- **Inside Kiri.** Private files normally contain placeholders. A locally approved command can receive
  [selected keys in the file or the process](../reference/configuration.md#project-settings-in-kiri).
  Each module with private start inputs gets its own copy after preparation. Services and Dockerfile build
  arguments use their own declared references. The project's files on disk stay unchanged.
- **What you give Daodan.** The values, logins and files you give for a start are in
  [one file that only your password opens](../reference/configuration.md#the-vault). Daodan gives a value to the program
  in Kiri, and a login to the browser that explores its pages. No model receives them. The program itself can still print or
  show what it received ([examples](../adr/2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md)).
- **When you pass a project file on.** Whoever has a `.daodan` reads the whole map. As you save the copy, **Proteggi con una
  password** makes it open only with the password you choose
  ([example](../adr/2026-12-24-protect-a-saved-copy-of-the-project-file-with-a-password.md#decision)). The project on your PC stays
  as readable as before.
- **When a run prints a value.** In a private run Daodan replaces the values of variables and environment files, including
  short PINs, and what a file the person supplied keeps private, with references such as `[.env:DATABASE_URL]`. The secret check reads what every run says, its log, record, result and
  gaps, before Daodan keeps or shows it, and a private run's files too. Another run brings its files back as printed,
  because Daodan's readers parse them: what a reader states from them reaches a model only through the checks
  below, and the pre-map and the entry points check the gaps they keep. A failed check leaves an `output_withheld`
  gap. If a network request would reveal a private setting, Daodan refuses the request without displaying the
  destination.
- **When reading source.** Private environment files retain their paths and line numbers. Daodan withholds
  the assignments even when the secret check finds nothing. Only checked examples can supply source text.
  The review page is the exception: it shows the lines a finding cites in any file, an environment file too, as the
  project wrote them, with what the secret check finds masked under the file's name and the name it is cited by.
- **When sending text.** The secret check masks recognised secrets in pipeline and App prompts, MCP results and
  errors, saved context packets and source reader output. If it cannot check a guarded text, Daodan withholds it.

### Remaining risks

- Use test credentials. The secret check can miss an unknown password. Encoding a known value or printing it
  in separate pieces can defeat literal matching. A short PIN can also hide unrelated digits.
  Of a file the person supplied for a start, short pieces, files that are not text and, where a ConfigMap names it,
  whatever Daodan does not recognise as a credential
  [stay readable](../architecture/services/secrets-and-masking.md#known-secret-holes).
- Other project files can still be indexed on disk without a full secret scan.
- The review page shows the environment-file lines a finding cites as the project wrote them, masked only by the
  secret check: a short chosen password stays readable there.
- A run with no private value keeps the files it brings back as printed. What Daodan's readers derive from them
  enters the map without a secret check, except the gaps the pre-map and the entry points keep.
- The local embedding model, explorer HTTP routes, some command-line outputs, on-disk journals and exported
  `.daodan` files lack a complete secret check.
- A coding assistant's own file tools are outside Daodan.

**Example.** The last risk. `config.yml` holds a key. When an assistant asks Daodan for that file, the key comes back
as asterisks. When it opens the same file with its own tool, outside a `senior-review` session, it reads the whole
key.

The full list is in [Known secret holes](../architecture/services/secrets-and-masking.md#known-secret-holes).

## Models

Every model call goes through one adapter, the Mukade CLI
([ADR](../adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)).

- **A model writes no edge directly.** It writes link rules, module proposals, names, descriptions and proposed
  commands, and Daodan checks the form of each before storing it
  ([ADR](../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)). Three kinds of model
  output still decide edges of the map, and each such edge says so in its `generators`
  ([ADR](../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)):
  - a link rule says which calls are a store access or a route. Daodan's code applies it to the syntax trees, and the
    links it yields have the origin `dedotto` (deduced) and the status `confirmed` unless the match is ambiguous,
    with `generators: ["model"]`;
  - each target the UI detection model names becomes an application node with the status `inferred`, joined to the
    module of its folder by a `uses` edge that is `inferred` too, with `generators: ["model"]`;
  - the answer on [which module a Compose service starts](../architecture/steps/04-find-modules.md#which-module-each-compose-service-starts-compose_services)
    joins the two with an `on` edge, `inferred` with `generators: ["model"]`.
- **What a model receives.** Prompts built from the map (module summaries, Compose services, the repository's name at its
  origin or its folder's name where it has none, manifests, selected source lines) and the answers of the tools it calls, masked by the secret check for the formats it recognises. In the App, a model reaches
  Daodan only through the tools the task names. Daodan's MCP server enforces that list on its side, so the model
  cannot start an analysis or run a command.
- **Prompt injection.** Daodan does not try to detect instructions hidden in project text. It limits what a model's
  output can do instead: output is checked against a schema and cannot run a command without a person. It can still
  shape the map, as above. [AI touchpoints](../architecture/services/ai-touchpoints.md) lists every place where model
  output reaches the map without a mark of its origin.

A model endpoint is the user's choice and is outside the egress proxy. Where a local engine CLI or an external MCP
client sends the text it receives is outside Daodan's control.

## Downloads

Daodan downloads its own tools on first use. The ones that run on the host are pinned to a version and checked by
SHA-256 before use: the Kiri engine and the base of its WSL distribution, Node and uv. Stack Analyzer comes inside
Daodan's package and is checked the same way before it is unpacked. A file whose hash differs is not used. Daodan's own container images are named by digest. Gradle and Maven
come only from verified official distributions
([ADR](../adr/2026-12-23-verify-gradle-and-maven-wrappers-and-resolve-unwrapped-builds.md)), and long command
scripts enter the container as SHA-256-verified files
([ADR](../adr/2026-12-11-stage-long-command-scripts-as-sha-256-verified-files.md)).

Not everything is hash-checked. Inside the container, the indexers and tools that `npm` or `uv pip` install
(`scip-typescript`, `conan`, `poetry`, `tox`) are pinned by version only, the `vcpkg` repository is cloned without a pin (its tool binary is hash-checked), and
`passt` comes from the distribution's package manager. A project's service images are pulled by the name the project
gives and pinned by digest after the pull.

## Accepted limits

The host boundary is never an accepted limit: a case that reaches the host is fixed. A missing hardening inside the
container is a gap, recorded with its smallest fix and reopened on a concrete case
([ADR](../adr/2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)). The main ones:

- **TLS is relayed blind.** The proxy does not look inside a TLS connection, and a registry such as
  `registry.npmjs.org` also accepts uploads. Project code in the container can send what it reads there to an
  allowed host
  ([ADR](../adr/2026-12-09-relay-tls-tunnels-without-interception.md)).
- **Only port 443 leaves, and an `apt` archive's files at port 80.** Any other plain HTTP request is refused and
  recorded. A connection to another port, over UDP or to a literal address fails inside the container: it never
  reaches the proxy, so no request and no gap names the host
  ([what does not pass](../architecture/services/container-and-egress.md#what-does-not-pass)).
- **One connection can serve a second host.** Every outside name resolves to the proxy's one address, and the proxy
  decides once per connection. Over HTTP/2 a program may send requests for a second host on the connection opened
  for an allowed one, when that host's certificate also names the second and its server answers for it. Not measured
  ([ADR, with an example](../adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md#consequences)).
- **A program that refuses private addresses may refuse every host.** One that checks where a name resolves before
  it connects finds the proxy's private address for every public name. Not measured on a project
  ([ADR, with an example](../adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md#consequences)).
- **Image pulls bypass the proxy.** The engine pulls service images, base images and the BuildKit image with its own
  network, without approval.
- **Restores run build logic.** Only Node restores turn lifecycle scripts off
  ([ADR](../adr/2026-11-28-install-node-packages-without-lifecycle-scripts-then-rebuild.md)). Gradle, Maven, uv,
  Poetry, pip and dotnet restores execute project code, inside the container.
- **Root inside the container.** Execution runs as the image's default user, which is root on Daodan's images, with
  capabilities dropped. A preparation that is not split into steps runs as root with seven capabilities. The BuildKit
  daemon runs with seccomp and AppArmor unconfined
  ([ADR](../adr/2026-11-30-run-the-rootless-buildkit-daemon-unconfined-as-a-documented-exception.md)).
- **The flag opens every public host.** The proxy is what stops analysed code from sending data out. With
  `--dangerously-allow-all-hosts` a malicious install script, build or test reaches any public host for that analysis.
  The flag is for corpora and benchmarks of known projects, not for a repository that is not trusted
  ([ADR](../adr/2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)).
- **Approvals are plain files** writable by any process of the same user. The author of a kept answer is a label,
  not a signature.
- **MCP callers start runs without a prompt.** The MCP tools start container runs on request, and a caller can ask for
  the preselected tests and starts. Daodan does not check that a person was asked.
- **Not measured.** UDP and ICMP from inside a run, the proxy's resolver in a container that joins a run's pod
  ([ADR](../adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md#evidence)), Linux without
  root, and Linux with AppArmor enabled or SELinux enforcing.

**Example.** The first limit. A hostile test packs the files of the shop and publishes them as a package on a registry
that is open without asking. Daodan sees only an encrypted connection to an allowed host, and lets it pass.

**Example.** Image pulls. The shop's tests need a database, and `compose.yaml` takes its image from
`images.example.org`. The engine downloads the image without asking you. If a test calls that same host, the call needs
your answer.

The complete tables, with severity and the smallest fix for each gap, are
[Isolation gaps and limits](../architecture/services/container-and-egress.md#isolation-gaps-and-limits) and
[Known secret holes](../architecture/services/secrets-and-masking.md#known-secret-holes).

---

[Reading guide](../README.md#make-your-own-map) · [How do I make my first map? →](getting-started.md)
