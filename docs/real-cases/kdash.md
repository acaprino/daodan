# KDash (`kdash`)

Written by `python tests/references/case_pages.py` from the references in `examples/kdash/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/kdash-rs/kdash |
| commit | 975b0f4221e2488638ae614a2ab9b383f33474fc |
| licence | MIT |
| why | Single-crate Rust ratatui terminal dashboard for Kubernetes that talks to the cluster API through kube-rs and shells out to kubectl (describe, exec, edit, port-forward), reads and watches the kubeconfig file, has no HTTP routes, and ships through a release pipeline to crates.io, Docker Hub, Homebrew, Scoop, Chocolatey and the AUR. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 44 |
| flows | 27 |
| flow steps | 175 |
| modules | 3 |
| entry points | 38 |
| routes joined to callers | 0 |
| external calls | 20 |
| stores | 4 |
| declared commands | 33 |
| proposed commands | 0 |
| environment variables | 39 |
| of which secret | 7 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| KDash | altro |  |  |  | Terminal dashboard for Kubernetes written in Rust on ratatui and Tokio: it lists and watches cluster resources through kube-rs, streams logs, runs kubectl for describe, exec, edit and port-forward, and is released as binaries, a Docker image and distribution packages. | . | `[{"at": "Cargo.toml:2", "has": "name = \"kdash\""}, {"at": "Cargo.toml:6", "has": "A fast and simple dashboard for Kubernetes"}]` |  |  |  |  |  |
| Terminal dashboard | applicazione |  | KDash | Terminal | The kdash binary: a raw-mode, alternate-screen ratatui application with a UI loop and three Tokio worker threads (API client, stream worker, kubectl runner) sharing one application state. | src, assets | `[{"at": "src/main.rs:89", "has": "async fn main() -> Result<()> {"}, {"at": "src/main.rs:309", "has": "execute!(stdout, EnterAlternateScreen)?;"}]` |  |  |  |  |  |
| Release packaging | altro |  | KDash |  | Distribution files: the Docker image build that bundles kubectl, the install scripts that download release archives from GitHub, and the Python packagers that render Homebrew, Chocolatey, Scoop and AUR manifests. | deployment, scripts/install.sh, scripts/install.ps1, scripts/install.test.bats, Dockerfile, .dockerignore | `[{"at": "scripts/install.sh:3", "has": "install kdash from GitHub Releases"}, {"at": "Dockerfile:46", "has": "ENTRYPOINT [ \"/usr/local/bin/kdash\" ]"}]` |  |  |  |  |  |
| Repository automation | altro |  | KDash |  | Developer and CI automation: GitHub Actions workflows for checks, tests, coverage and releases, cargo-husky git hooks, Makefile targets and VS Code lldb launchers. | .github, .cargo-husky, Makefile, .vscode, rustfmt.toml | `[{"at": ".github/workflows/ci.yml:6", "has": "name: Continuous Integration"}, {"at": ".github/workflows/cd.yml:1", "has": "name: Continuous Deployment"}]` |  |  |  |  |  |
| UAT harness | altro |  | KDash |  | Python acceptance harness that spawns the kdash binary in a pseudo-terminal with pexpect, renders it with pyte and checks expect/refute assertions from .prog scripts. | scripts/uat | `[{"at": "scripts/uat/harness.py:246", "has": "binary = argv[2] if len(argv) > 2 else \"target/debug/kdash\""}, {"at": "scripts/uat/harness.py:127", "has": "self.child = pexpect.spawn("}]` |  |  |  |  |  |
| Event loop and key handlers | funzionalità |  | Terminal dashboard |  | Parses the command line, starts the worker threads, runs the draw loop on ticks and maps key and mouse events to navigation, actions and dispatched IO events; also runs queued kubectl exec and edit commands in the foreground. | src/main.rs, src/handlers, src/event/events.rs::Events, src/event/key.rs, src/event/mod.rs, src/app/key_binding.rs, src/app/actions.rs | `[{"at": "src/main.rs:316", "has": "event::Events::new(cli.tick_rate)"}, {"at": "src/main.rs:280", "has": "handlers::handle_key_events(key, key_event, app)"}]` |  |  |  |  |  |
| Application state | funzionalità |  | Terminal dashboard |  | Shared App struct behind a mutex: routes and tabs, cached resource tables, selections, logs, pending terminal actions and port-forwards, plus the dispatch helpers and the tick-driven polling schedule. | src/app/mod.rs, src/app/models.rs, src/app/utils.rs, src/app/tree.rs, src/app/port_forward.rs | `[{"at": "src/app/mod.rs:934", "has": "pub async fn dispatch(&mut self, action: IoEvent)"}, {"at": "src/app/mod.rs:1587", "has": "pub async fn on_tick(&mut self, first_render: bool)"}]` |  |  |  |  |  |
| Kubernetes API client | funzionalità |  | Terminal dashboard |  | Network worker that builds a kube-rs client from the kubeconfig and serves IoEvent requests: lists resources, discovers API groups, deletes, patches and creates objects, and reloads the kubeconfig. | src/network/mod.rs | `[{"at": "src/network/mod.rs:403", "has": "kube::Client::try_from(client_config)"}, {"at": "src/network/mod.rs:452", "has": "pub async fn handle_network_event(&mut self, io_event: IoEvent)"}]` |  |  |  |  |  |
| Log and port-forward stream worker | funzionalità |  | Terminal dashboard |  | Second network worker for long-lived work: follows container, previous and aggregate pod logs and starts or stops background kubectl port-forward processes. | src/network/stream.rs | `[{"at": "src/network/stream.rs:176", "has": "api.log_stream(&pod_name, &lp)"}, {"at": "src/network/stream.rs:690", "has": "Command::new(&command.program)"}]` |  |  |  |  |  |
| kubectl command runner | funzionalità |  | Terminal dashboard |  | Worker that runs kubectl and other CLIs as child processes for version probes and describe output, and builds the validated kubectl exec, edit and port-forward command lines. | src/cmd | `[{"at": "src/cmd/mod.rs:101", "has": "pub async fn handle_cmd_event(&mut self, io_event: IoCmdEvent)"}, {"at": "src/cmd/mod.rs:415", "has": "tokio::process::Command::new(cmd)"}]` |  |  |  |  |  |
| Configuration loader | funzionalità |  | Terminal dashboard |  | Finds and parses the optional KDash YAML configuration (keybindings, themes, log tail lines, display flags) and applies keybinding and theme overrides. | src/config.rs, src/ui/theme.rs::initialize_theme, src/app/key_binding.rs::initialize_keybindings | `[{"at": "src/config.rs:136", "has": "pub fn load_config() -> LoadedConfig"}, {"at": "src/main.rs:120", "has": "let loaded_config = load_config();"}]` |  |  |  |  |  |
| Kubeconfig watcher | funzionalità |  | Terminal dashboard |  | notify-based watcher on the kubeconfig directories that sends a KubeConfigChange event to the UI loop when the file changes. | src/event/events.rs::start_kubeconfig_watcher, src/event/events.rs::kubeconfig_watch_paths | `[{"at": "src/event/events.rs:146", "has": "notify::recommended_watcher"}, {"at": "src/event/events.rs:201", "has": "tx.send(Event::KubeConfigChange)"}]` |  |  |  |  |  |
| Dashboard frame | schermata |  | Terminal dashboard | Terminal | Every frame: title line, header with the main tabs (Active Context, All Contexts, Utilization, Troubleshoot) and the main area chosen by the current route. | src/ui/mod.rs::draw, src/ui/mod.rs::draw_app_title, src/ui/mod.rs::draw_app_header, src/ui/utils.rs, src/ui/theme.rs | `[{"at": "src/ui/mod.rs:50", "has": "draw_app_title(f, app, chunks[0]);"}, {"at": "src/app/mod.rs:430", "has": "\"Active Context {}\""}]` |  |  |  |  |  |
| Overview screen | schermata |  | Terminal dashboard | Terminal | Home route: cluster and CLI information, namespace list and the resource tab bar (Pods, Services, Nodes, ConfigMaps, StatefulSets, ReplicaSets, Deployments, Jobs, DaemonSets, More, Dynamic). | src/ui/overview.rs, src/ui/resource_tabs.rs, src/app/ns.rs | `[{"at": "src/ui/mod.rs:79", "has": "draw_overview(f, app, last_chunk);"}, {"at": "src/app/mod.rs:468", "has": "\"Pods {}\""}]` |  |  |  |  |  |
| Resource list views | schermata |  | Terminal dashboard | Terminal | Filterable tables of each Kubernetes resource kind, from the tab bar, the More menu and the Dynamic (CRD) menu, with drill-down from workloads and nodes to their pods. | src/app/pods.rs, src/app/svcs.rs, src/app/nodes.rs, src/app/configmaps.rs, src/app/statefulsets.rs, src/app/replicasets.rs, src/app/deployments.rs, src/app/jobs.rs, src/app/daemonsets.rs, src/app/cronjobs.rs, src/app/secrets.rs, src/app/replication_controllers.rs, src/app/storageclass.rs, src/app/roles.rs, src/app/pvcs.rs, src/app/pvs.rs, src/app/serviceaccounts.rs, src/app/ingress.rs, src/app/network_policies.rs, src/app/events.rs, src/app/dynamic.rs | `[{"at": "src/app/mod.rs:551", "has": "more_resources_menu: StatefulList::with_items(vec!["}, {"at": "src/app/pods.rs:214", "has": "fn render(block: ActiveBlock, f: &mut Frame<'_>, app: &mut App, area: Rect)"}]` |  |  |  |  |  |
| Describe and YAML view | schermata |  | Terminal dashboard | Terminal | Scrollable, syntax-highlighted text view showing kubectl describe output, the YAML of a cached object or decoded secret data. | src/ui/utils.rs::draw_describe_block, src/ui/utils.rs::draw_yaml_block | `[{"at": "src/ui/utils.rs:821", "has": "pub fn draw_yaml_block"}, {"at": "src/handlers/mod.rs:854", "has": "app.push_navigation_stack(RouteId::Home, ActiveBlock::Yaml);"}]` |  |  |  |  |  |
| Container logs view | schermata |  | Terminal dashboard | Terminal | Containers table of a pod and the log pane that follows live, previous or aggregated container logs. | src/app/pods.rs::draw_containers_block, src/app/pods.rs::draw_logs_block | `[{"at": "src/app/pods.rs:462", "has": "pub(crate) fn draw_logs_block(f: &mut Frame<'_>, app: &mut App, area: Rect)"}, {"at": "src/handlers/mod.rs:1110", "has": "app.push_navigation_stack(RouteId::Home, ActiveBlock::Containers);"}]` |  |  |  |  |  |
| Contexts screen | schermata |  | Terminal dashboard | Terminal | All Contexts tab listing kubeconfig contexts with cluster, user and namespace, where the operator selects the active context. | src/app/contexts.rs | `[{"at": "src/ui/mod.rs:60", "has": "ContextResource::render(ActiveBlock::Contexts, f, app, last_chunk);"}, {"at": "src/app/contexts.rs:80", "has": "\" Contexts [{}] \""}]` |  |  |  |  |  |
| Utilization screen | schermata |  | Terminal dashboard | Terminal | Utilization tab with requested, limit and used CPU and memory grouped by resource, node, namespace and pod, built with kubectl-view-allocations. | src/app/metrics.rs | `[{"at": "src/ui/mod.rs:63", "has": "UtilizationResource::render(ActiveBlock::Utilization, f, app, last_chunk);"}, {"at": "src/app/metrics.rs:251", "has": "collect_from_nodes(nw.client.clone(), &mut resources, &None, &None)"}]` |  |  |  |  |  |
| Troubleshoot screen | schermata |  | Terminal dashboard | Terminal | Troubleshoot tab listing findings evaluated from pods, persistent volume claims and replica sets. | src/app/troubleshoot | `[{"at": "src/ui/mod.rs:68", "has": "TroubleshootResource::render(active_block, f, app, last_chunk);"}, {"at": "src/app/troubleshoot/mod.rs:140", "has": "let findings = evaluate_findings(&app.data);"}]` |  |  |  |  |  |
| Help screen | schermata |  | Terminal dashboard | Terminal | Help route listing the active keybindings grouped by context. | src/ui/help.rs | `[{"at": "src/ui/mod.rs:57", "has": "draw_help(f, app, last_chunk);"}, {"at": "src/handlers/mod.rs:230", "has": "app.push_navigation_stack(RouteId::HelpMenu, ActiveBlock::Help);"}]` |  |  |  |  |  |
| Dialogs and overlays | schermata |  | Terminal dashboard | Terminal | Floating layers drawn above the screens: confirmation modal, input modal (scale, port-forward), action menu, active port-forwards list and status/error toasts. | src/ui/mod.rs::draw_modal, src/ui/mod.rs::draw_input_modal, src/ui/mod.rs::draw_action_menu, src/ui/mod.rs::draw_port_forwards, src/ui/mod.rs::draw_toasts | `[{"at": "src/ui/mod.rs:202", "has": "fn draw_action_menu(f: &mut Frame<'_>, app: &mut App)"}, {"at": "src/ui/mod.rs:244", "has": "fn draw_port_forwards(f: &mut Frame<'_>, app: &mut App)"}]` |  |  |  |  |  |
| Kubeconfig file | filesystem |  | Terminal dashboard |  | Kubernetes client configuration from the $KUBECONFIG path list or the default ~/.kube/config: clusters, contexts and the credentials kube-rs uses; read, never written, by kdash. | src/network/mod.rs::load_local_kubeconfig, src/network/mod.rs::load_kubeconfig_path | `[{"at": "src/network/mod.rs:302", "has": "match env::var_os(\"KUBECONFIG\") {"}, {"at": "src/network/mod.rs:314", "has": "None => match Kubeconfig::read() {"}]` |  |  |  |  |  |
| KDash config file | filesystem |  | Terminal dashboard |  | Optional YAML configuration at $KDASH_CONFIG or <config dir>/kdash/config.yaml, with samples under assets/. | src/config.rs::config_path_from, assets/kdash.sample-config.yaml, assets/kdash.sample-config-alt-keybindings.yaml | `[{"at": "src/config.rs:95", "has": "config_path_from(env::var_os(\"KDASH_CONFIG\"), dirs::config_dir())"}, {"at": "src/config.rs:91", "has": "dir.join(\"kdash\").join(\"config.yaml\")"}]` |  |  |  |  |  |
| Working-directory log files | filesystem |  | Terminal dashboard |  | Files written in the current directory: kdash-debug-<timestamp>.log when --debug is given, and kdash-errors-<timestamp>.log when the operator dumps the error history. | src/main.rs::setup_logging, src/handlers/mod.rs::dump_error_history | `[{"at": "src/main.rs:592", "has": "\"./kdash-debug-{}.log\","}, {"at": "src/handlers/mod.rs:1715", "has": "\"kdash-errors-{}.log\","}]` |  |  |  |  |  |
| Cluster operator | attore | external |  |  | Person running kdash in a terminal to inspect and operate a Kubernetes cluster. |  | `[{"at": "src/main.rs:280", "has": "handlers::handle_key_events(key, key_event, app)"}]` | src/main.rs:280 |  |  |  |  |
| Developer | attore | external |  |  | Contributor or maintainer who builds, tests, lints and tags releases of kdash. |  | `[{"at": "Makefile:9", "has": "@make lint && cargo test"}]` | Makefile:9, .github/workflows/cd.yml:6 |  |  |  |  |
| Terminal | dispositivo | external |  |  | Terminal emulator delivering key, mouse and resize events and displaying the ratatui frames; also hosts the foreground kubectl exec and edit sessions. |  | `[{"at": "src/main.rs:305", "has": "enable_raw_mode()?;"}, {"at": "src/main.rs:325", "has": "terminal.draw(\|f\| ui::draw(f, &mut app))?;"}]` | src/main.rs:305, src/main.rs:325 |  |  |  |  |
| System clipboard | dispositivo | external |  |  | Operating system clipboard receiving copied log and describe text through copypasta. |  | `[{"at": "src/handlers/mod.rs:1686", "has": "match ClipboardContext::new() {"}]` | src/handlers/mod.rs:1686 |  |  |  |  |
| Kubernetes | servizio o API | external |  |  | The Kubernetes cluster selected by the active kubeconfig context. |  | `[{"at": "src/network/mod.rs:403", "has": "kube::Client::try_from(client_config)"}, {"at": "src/app/metrics.rs:282", "has": "Make sure you have a metrics-server deployed on your cluster."}]` | src/network/mod.rs:403, src/app/metrics.rs:50 | kubernetes | provider | cluster API server whose resources kdash lists, streams logs from, patches, deletes and creates, including metrics.k8s.io from metrics-server | kube-rs HTTPS client built from the kubeconfig (rustls, proxy, OIDC and OAuth features), and kubectl child processes |
| kubectl | servizio o API | external |  |  | The kubectl executable on PATH, which talks to the same cluster with the same kubeconfig. |  | `[{"at": "src/cmd/mod.rs:136", "has": "run_cmd(\"kubectl\", &[\"version\", \"-o\", \"json\"])"}, {"at": "src/network/mod.rs:208", "has": "let mut command = Command::new(\"kubectl\");"}]` | src/cmd/mod.rs:136, src/cmd/shell.rs:157, src/cmd/edit.rs:118, src/cmd/port_forward.rs:69, src/network/mod.rs:208 |  | provider | Kubernetes command-line client that must be installed on the host | child processes spawned with tokio and std Command for version, describe, cluster-info, exec, edit and port-forward |
| Local container and cluster CLIs | servizio o API | external |  |  | docker, docker-compose, podman, containerd, helm and kind executables, probed if present. |  | `[{"at": "src/cmd/mod.rs:74", "has": "\"docker\","}, {"at": "src/cmd/mod.rs:92", "has": "(\"helm\", &[&[\"helm\", \"version\", \"--short\"]], VERSION_REGEX)"}]` | src/cmd/mod.rs:72 |  | provider | optional host tools whose versions appear in the overview header | version probe child processes matched by regular expressions |
| GitHub | servizio o API | external |  |  | github.com hosting kdash-rs/kdash and its release assets. |  | `[{"at": "scripts/install.sh:54", "has": "https://github.com/${REPO_DEFAULT}/releases/download"}, {"at": ".github/workflows/cd.yml:155", "has": "softprops/action-gh-release@v1"}]` | scripts/install.sh:54, .github/workflows/cd.yml:155 | github | piattaforma di integrazione | source host and GitHub Releases for the binary archives and install scripts | release uploads by softprops/action-gh-release and HTTPS downloads by the install scripts |
| Github Actions | servizio o API | external |  |  | GitHub-hosted runners executing the ci, cd, cicd-test and manual publish workflows. |  | `[{"at": ".github/workflows/ci.yml:6", "has": "name: Continuous Integration"}, {"at": ".github/workflows/cd.yml:6", "has": "\"v*.*.*\""}]` | .github/workflows/ci.yml:1, .github/workflows/cd.yml:3 | github.actions | provider | CI and release runner | workflow files triggered on pull requests, pushes to main, version tags and manual dispatch |
| Coveralls | servizio o API | external |  |  | Coveralls receiving the grcov report; failures do not fail CI. |  | `[{"at": ".github/workflows/ci.yml:88", "has": "coverallsapp/github-action@v2"}]` | .github/workflows/ci.yml:88 | coveralls | provider | coverage report host | coverallsapp/github-action upload from the nightly Ubuntu test job |
| Dependabot | servizio o API | external |  |  | GitHub Dependabot proposing daily Cargo dependency updates for the root manifest. |  | `[{"at": ".github/dependabot.yml:8", "has": "package-ecosystem: \"cargo\""}, {"at": ".github/dependabot.yml:11", "has": "interval: \"daily\""}]` | .github/dependabot.yml:8 | dependabot | provider | automated Cargo dependency updates | daily schedule declared in .github/dependabot.yml |
| crates.io | servizio o API | external |  |  | The crates.io registry. |  | `[{"at": ".github/workflows/cd.yml:339", "has": "name: Publishing to Cargo"}]` | .github/workflows/cd.yml:339 | crates-io | provider | Rust crate registry where kdash is published and its dependencies come from | cargo publish in the release workflow |
| Docker Hub | servizio o API | external |  |  | Docker Hub repository receiving the latest and versioned kdash images. |  | `[{"at": ".github/workflows/cd.yml:335", "has": "tags: deepu105/kdash:latest"}]` | .github/workflows/cd.yml:333, Makefile:2 | docker-hub | provider | container image registry for deepu105/kdash | docker/build-push-action in the release workflow; docker build and run in the Makefile |
| Homebrew tap repository | servizio o API | external |  |  | Separate Git repository holding the kdash Homebrew formula. |  | `[{"at": ".github/workflows/cd.yml:224", "has": "python \"./deployment/homebrew/packager.py\""}]` | .github/workflows/cd.yml:224 |  | provider | Homebrew formula repository | git push of a formula rendered by deployment/homebrew/packager.py in the release workflow |
| Chocolatey package repository | servizio o API | external |  |  | Separate Git repository holding the Chocolatey package files. |  | `[{"at": ".github/workflows/cd.yml:275", "has": "python \"./deployment/chocolatey/packager.py\""}]` | .github/workflows/cd.yml:275 |  | provider | Windows Chocolatey package sources | git push of the nuspec and install script rendered by deployment/chocolatey/packager.py |
| Scoop bucket repository | servizio o API | external |  |  | Separate Git repository holding the Scoop manifest kdash.json. |  | `[{"at": ".github/workflows/cd.yml:294", "has": "python \"./deployment/scoop/packager.py\""}]` | .github/workflows/cd.yml:294 |  | provider | Windows Scoop bucket | git push of the manifest rendered by deployment/scoop/packager.py |
| Arch User Repository | servizio o API | external |  |  | The AUR packages updated on each non-pre-release tag. |  | `[{"at": ".github/workflows/cd.yml:407", "has": "name: Publish AUR (source)"}, {"at": ".github/workflows/cd.yml:579", "has": "name: Publish AUR (git)"}]` | .github/workflows/cd.yml:407, .github/workflows/cd.yml:579 |  | provider | Arch Linux package repository for kdash, kdash-bin and kdash-git | SSH git push of PKGBUILD files from archlinux containers in the release workflow |
| Project website repository | servizio o API | external |  |  | Separate site repository outside this checkout receiving install scripts and the release tag. |  | `[{"at": ".github/workflows/cd.yml:641", "has": "name: Mirror install scripts to the website"}]` | .github/workflows/cd.yml:641 |  | provider | website that mirrors the install scripts and the latest version | git push from the publish-site job |
| Kubernetes release downloads | servizio o API | external |  |  | storage.googleapis.com path serving kubectl release binaries. |  | `[{"at": "Dockerfile:40", "has": "https://storage.googleapis.com/kubernetes-release/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl"}]` | Dockerfile:40 |  | provider | download host of the kubectl binary bundled in the Docker image | curl during the Docker image build |

## 4. Flows

### Dashboard startup and configuration loading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Cluster operator, Event loop and key handlers, Configuration loader, KDash config file, Kubernetes API client, Log and port-forward stream worker, kubectl command runner, Terminal, Dashboard frame |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Event loop and key handlers | kdash binary started from a terminal |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Terminal | terminal switched to raw mode and the alternate screen |
| shown value | Dashboard frame | first frame with the header tabs and the Pods view |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Event loop and key handlers | command line with tick rate, poll rate, namespace, context and debug flags | attiva | src/main.rs:97 | let cli = Cli::parse(); |
| 2 | Event loop and key handlers | Configuration loader | request to load the KDash configuration | chiama | src/main.rs:120 | load_config() |
| 3 | KDash config file | Configuration loader | YAML keybindings, themes and display settings | legge | src/config.rs:122 | fs::read_to_string(path) |
| 4 | Event loop and key handlers | Configuration loader | parsed configuration to apply as keybinding and theme overrides | chiama | src/main.rs:126 | initialize_keybindings(&loaded_config.config) |
| 5 | Event loop and key handlers | Kubernetes API client | IoEvent receiver on a dedicated Tokio runtime thread | attiva | src/main.rs:174 | start_network(sync_io_rx, &app_nw, network_context) |
| 6 | Event loop and key handlers | Log and port-forward stream worker | IoStreamEvent receiver | attiva | src/main.rs:179 | start_stream_network(sync_io_stream_rx, &app_stream, stream_context) |
| 7 | Event loop and key handlers | kubectl command runner | IoCmdEvent receiver | attiva | src/main.rs:184 | start_cmd_runner(sync_io_cmd_rx, &app_cli) |
| 8 | Event loop and key handlers | Terminal | raw mode and alternate screen | usa | src/main.rs:309 | EnterAlternateScreen |
| 9 | Event loop and key handlers | Dashboard frame | application state drawn on each tick | chiama | src/main.rs:325 | ui::draw(f, &mut app) |

### Cluster connection from the kubeconfig

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico, dati |
| nodes | Event loop and key handlers, Kubernetes API client, Kubeconfig file, Kubernetes, Application state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Kubernetes API client | network worker thread starts and builds its client |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application state | contexts list and active context stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event loop and key handlers | Kubernetes API client | context chosen with --context, or none | chiama | src/main.rs:207 | match get_client(context).await { |
| 2 | Kubeconfig file | Kubernetes API client | clusters, contexts and user credentials of each kubeconfig path | legge | src/network/mod.rs:259 | Kubeconfig::read_from(path) |
| 3 | Kubernetes API client | Kubernetes | kube-rs client configured for the context's API server | chiama | src/network/mod.rs:403 | kube::Client::try_from(client_config) |
| 4 | Kubeconfig file | Kubernetes API client | contexts list and current context | legge | src/network/mod.rs:588 | match load_local_kubeconfig() { |
| 5 | Kubernetes API client | Application state | kubeconfig contexts and the active context | scrive | src/network/mod.rs:612 | app.set_contexts(contexts::get_contexts(&config, selected_ctx)); |

### Kubeconfig change reload

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Kubeconfig file, Kubeconfig watcher, Event loop and key handlers, Application state, Kubernetes API client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del sistema operativo | Kubeconfig watcher | the kubeconfig file is created, modified or replaced |
| orario | Application state | safety-net reload every twelve poll intervals |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application state | contexts replaced, and the client refreshed when the current context changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Kubeconfig file | Kubeconfig watcher | change events of the kubeconfig directories | legge | src/event/events.rs:176 | watcher.watch(&dir, RecursiveMode::NonRecursive) |
| 2 | Kubeconfig watcher | Event loop and key handlers | KubeConfigChange event | attiva | src/event/events.rs:201 | tx.send(Event::KubeConfigChange) |
| 3 | Event loop and key handlers | Application state | GetKubeConfig request | chiama | src/main.rs:296 | app.dispatch(IoEvent::GetKubeConfig).await; |
| 4 | Application state | Kubernetes API client | queued IoEvent | chiama | src/app/mod.rs:938 | io_tx.send(action).await |
| 5 | Kubeconfig file | Kubernetes API client | reloaded contexts and current context | legge | src/network/mod.rs:588 | match load_local_kubeconfig() { |
| 6 | Kubernetes API client | Application state | new contexts and a refresh flag after an external context change | scrive | src/network/mod.rs:607 | app.refresh(); |

### Resource list polling and browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Cluster operator, Event loop and key handlers, Overview screen, Application state, Kubernetes API client, Kubernetes, Resource list views |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Overview screen | resource tab shortcuts and the More and Dynamic menus |
| orario | Application state | poll on every poll-rate interval of the tick loop |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Resource list views | table of the selected resource kind |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Event loop and key handlers | resource tab shortcut such as Pods | attiva | src/handlers/mod.rs:957 | DEFAULT_KEYBINDING.jump_to_pods.key |
| 2 | Event loop and key handlers | Application state | tick | chiama | src/main.rs:289 | app.on_tick(*is_first_render).await; |
| 3 | Application state | Kubernetes API client | list request for the active block | chiama | src/app/mod.rs:1633 | self.dispatch_by_active_block(active_block).await; |
| 4 | Kubernetes API client | Resource list views | GetPods and the other per-kind fetches | chiama | src/network/mod.rs:467 | PodResource::get_resource(self).await; |
| 5 | Kubernetes | Kubernetes API client | resource lists of the selected namespace | legge | src/network/mod.rs:638 | match api.list(&lp).await { |
| 6 | Resource list views | Application state | converted resource rows | scrive | src/app/pods.rs:269 | app.data.pods.set_items(items); |
| 7 | Application state | Resource list views | cached table of the selected kind | legge | src/app/pods.rs:311 | resource: &mut app.data.pods, |
| 8 | Application state | Overview screen | pod counts for the overview | legge | src/ui/overview.rs:208 | let pods = &app.data.pods.items; |

### Namespace selection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cluster operator, Event loop and key handlers, Overview screen, Application state, Kubernetes API client, Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Overview screen | namespace list: one namespace or all |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Overview screen | resources of the selected namespace |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Event loop and key handlers | namespace shortcut and Enter on a namespace | attiva | src/handlers/mod.rs:951 | DEFAULT_KEYBINDING.jump_to_namespace.key |
| 2 | Event loop and key handlers | Application state | selected namespace | scrive | src/handlers/mod.rs:1081 | app.data.selected.ns = Some(ns.name); |
| 3 | Application state | Kubernetes API client | GetNamespaces, GetNodes and the active list | chiama | src/app/mod.rs:1456 | self.dispatch(IoEvent::GetNamespaces).await; |
| 4 | Kubernetes API client | Overview screen | namespace fetch | chiama | src/network/mod.rs:464 | NamespaceResource::get_resource(self).await; |
| 5 | Kubernetes | Kubernetes API client | objects of the selected namespace | legge | src/network/mod.rs:636 | self.get_namespaced_api().await |
| 6 | Overview screen | Application state | namespace list | scrive | src/app/ns.rs:230 | app.data.namespaces.set_items(items); |
| 7 | Application state | Overview screen | namespaces and the selection | legge | src/app/ns.rs:133 | fn render(_block: ActiveBlock, f: &mut Frame<'_>, app: &mut App, area: Rect) |

### Context switching

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Cluster operator, Contexts screen, Application state, Kubernetes API client, Log and port-forward stream worker, Kubeconfig file, kubectl, Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Contexts screen | Enter on a row of the All Contexts tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application state | API and stream clients switched to the chosen context |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Contexts screen | Enter on a context row | attiva | src/handlers/mod.rs:1212 | handle_block_action(key, &app.data.contexts) |
| 2 | Contexts screen | Application state | selected context and its default namespace | scrive | src/handlers/mod.rs:1213 | app.data.selected.context = Some(ctx.name); |
| 3 | Application state | Kubernetes API client | RefreshClient | chiama | src/app/mod.rs:1594 | self.dispatch(IoEvent::RefreshClient).await; |
| 4 | Application state | Log and port-forward stream worker | RefreshClient for the stream client | chiama | src/app/mod.rs:1595 | self.dispatch_stream(IoStreamEvent::RefreshClient).await; |
| 5 | Kubeconfig file | Kubernetes API client | cluster and user of the chosen context | legge | src/network/mod.rs:359 | kube::Config::from_custom_kubeconfig(kubeconfig, &options) |
| 6 | Kubernetes API client | Kubernetes | client rebuilt for the new context | chiama | src/network/mod.rs:430 | match refresh_kube_config(&context).await { |
| 7 | Kubernetes API client | kubectl | kubectl cluster-info retry after an auth, exec-plugin or OIDC error of the rebuilt client | chiama | src/network/mod.rs:179 | run_kubectl_cluster_info(context, Duration::from_secs(3)).await?; |
| 8 | kubectl | Kubernetes | cluster-info request that refreshes exec or OIDC credentials | chiama | src/network/mod.rs:210 | .arg("cluster-info") |
| 9 | Kubernetes API client | Application state | reset state with the selected context and restored route | scrive | src/network/mod.rs:435 | app.data.selected.context = context; |
| 10 | Application state | Contexts screen | contexts list and filter | legge | src/app/contexts.rs:83 | &app.data.contexts.filter, |

### Container log streaming

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Cluster operator, Resource list views, Container logs view, Application state, Log and port-forward stream worker, Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Container logs view | Enter on a container, or the previous-logs key |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Container logs view | live or previous log lines of the container |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Resource list views | Enter on a pod | attiva | src/handlers/mod.rs:1097 | handle_block_action(key, &app.data.pods) |
| 2 | Resource list views | Container logs view | containers of the pod | attiva | src/handlers/mod.rs:1110 | ActiveBlock::Containers |
| 3 | Container logs view | Application state | selected container | chiama | src/handlers/mod.rs:1123 | app.dispatch_container_logs(c.name, RouteId::Home).await; |
| 4 | Container logs view | Application state | request for the previous instance's logs | chiama | src/handlers/mod.rs:1120 | handle_previous_logs_for_container(app, RouteId::Home).await; |
| 5 | Application state | Log and port-forward stream worker | GetPodLogs stream event | chiama | src/app/mod.rs:1310 | self.dispatch_stream(IoStreamEvent::GetPodLogs(true)).await; |
| 6 | Kubernetes | Log and port-forward stream worker | followed container log lines | legge | src/network/stream.rs:176 | api.log_stream(&pod_name, &lp) |
| 7 | Kubernetes | Log and port-forward stream worker | logs of the previous container instance | legge | src/network/stream.rs:347 | api.logs(&pod_name, &lp) |
| 8 | Log and port-forward stream worker | Application state | batched log records | scrive | src/network/stream.rs:209 | app.data.logs.add_records(batch); |
| 9 | Application state | Container logs view | log buffer | legge | src/app/pods.rs:462 | draw_logs_block |

### Aggregate workload log streaming

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Cluster operator, Resource list views, Application state, Log and port-forward stream worker, Kubernetes, Container logs view |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Resource list views | aggregate-logs key on a deployment, statefulset, daemonset, replicaset, job or pod |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Container logs view | interleaved logs of all pods of the workload |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Resource list views | aggregate-logs key on a workload | attiva | src/handlers/mod.rs:29 | DEFAULT_KEYBINDING.aggregate_logs.key |
| 2 | Resource list views | Application state | workload name, namespace and pod label selector | chiama | src/handlers/mod.rs:34 | .dispatch_aggregate_logs( |
| 3 | Application state | Log and port-forward stream worker | GetAggregateLogs with namespace and selector | chiama | src/app/mod.rs:1347 | self.dispatch_stream(event).await; |
| 4 | Kubernetes | Log and port-forward stream worker | pods matching the selector | legge | src/network/stream.rs:515 | let pods = match api.list(&lp).await { |
| 5 | Kubernetes | Log and port-forward stream worker | followed logs of every container of those pods | legge | src/network/stream.rs:877 | api.log_stream(&pod_name, &lp) |
| 6 | Log and port-forward stream worker | Application state | prefixed log records | scrive | src/network/stream.rs:609 | app.data.logs.add_records(batch); |
| 7 | Application state | Container logs view | aggregated log buffer | legge | src/app/pods.rs:462 | draw_logs_block |

### Resource describe through kubectl

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cluster operator, Resource list views, Application state, kubectl command runner, kubectl, Kubernetes, Describe and YAML view |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Resource list views | describe key or Enter on a leaf resource |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Describe and YAML view | kubectl describe output |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Resource list views | describe key on a row | attiva | src/handlers/mod.rs:846 | DEFAULT_KEYBINDING.describe_resource.key |
| 2 | Resource list views | Application state | GetDescribe with kind, name and namespace | chiama | src/handlers/mod.rs:849 | app.dispatch_cmd(action).await; |
| 3 | Application state | kubectl command runner | queued IoCmdEvent | chiama | src/app/mod.rs:962 | io_cmd_tx.send(action).await |
| 4 | kubectl command runner | kubectl | describe arguments with namespace and context | chiama | src/cmd/mod.rs:272 | run_cmd("kubectl", &arg_refs) |
| 5 | kubectl | Kubernetes | describe request for the object | chiama | src/cmd/mod.rs:262 | vec!["describe".to_string(), kind, value] |
| 6 | kubectl command runner | Application state | describe output | scrive | src/cmd/mod.rs:276 | app.data.describe_out = ScrollableTxt::with_string(out); |
| 7 | Application state | Describe and YAML view | describe text | legge | src/ui/utils.rs:767 | pub fn draw_describe_block |

### Resource YAML and secret decoding

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Cluster operator, Resource list views, Application state, Describe and YAML view |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Resource list views | YAML key on any row, decode key on a secret |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Describe and YAML view | object YAML or decoded secret data |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Resource list views | YAML key or decode-secret key | attiva | src/handlers/mod.rs:851 | DEFAULT_KEYBINDING.resource_yaml.key |
| 2 | Resource list views | Application state | YAML serialization of the cached object | scrive | src/handlers/mod.rs:853 | app.data.describe_out = ScrollableTxt::with_string(yaml); |
| 3 | Resource list views | Application state | base64-decoded secret key/value pairs | scrive | src/handlers/mod.rs:861 | ScrollableTxt::with_string(display_output) |
| 4 | Application state | Describe and YAML view | YAML or decoded text | legge | src/ui/utils.rs:821 | pub fn draw_yaml_block |

### Resource deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cluster operator, Resource list views, Dialogs and overlays, Application state, Kubernetes API client, Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Resource list views | delete key, then the confirmation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Kubernetes | object deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Resource list views | delete key on a row | attiva | src/handlers/mod.rs:939 | DEFAULT_KEYBINDING.delete_resource.key |
| 2 | Resource list views | Dialogs and overlays | confirmation carrying the DeleteResource event | attiva | src/handlers/mod.rs:434 | app.open_modal(Modal::confirm( |
| 3 | Cluster operator | Dialogs and overlays | y or Enter | attiva | src/handlers/mod.rs:268 | key == Key::Char('y') |
| 4 | Dialogs and overlays | Application state | confirmed IoEvent | chiama | src/handlers/mod.rs:270 | app.dispatch(modal.on_confirm).await; |
| 5 | Application state | Kubernetes API client | DeleteResource | chiama | src/app/mod.rs:938 | io_tx.send(action).await |
| 6 | Kubernetes API client | Kubernetes | delete request through the dynamic API | scrive | src/network/mod.rs:781 | api.delete(name, &DeleteParams::default()) |

### Workload restart, scale, cordon and suspend

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cluster operator, Resource list views, Dialogs and overlays, Application state, Kubernetes API client, Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Resource list views | restart, scale, cordon or suspend action on the selected row, then the confirmation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Kubernetes | workload restarted, scaled, node cordoned or cronjob suspended |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Resource list views | restart key on a deployment, statefulset or daemonset | attiva | src/handlers/mod.rs:942 | DEFAULT_KEYBINDING.restart_resource.key |
| 2 | Resource list views | Dialogs and overlays | replica count input | attiva | src/handlers/mod.rs:528 | app.open_input_modal(InputModal { |
| 3 | Resource list views | Dialogs and overlays | suspend or cordon confirmation carrying a PatchResource event | attiva | src/handlers/mod.rs:653 | IoEvent::PatchResource { |
| 4 | Dialogs and overlays | Application state | confirmed IoEvent | chiama | src/handlers/mod.rs:270 | app.dispatch(modal.on_confirm).await; |
| 5 | Application state | Kubernetes API client | PatchResource | chiama | src/app/mod.rs:938 | io_tx.send(action).await |
| 6 | Kubernetes API client | Kubernetes | merge patch: restartedAt annotation, replicas, unschedulable or suspend | scrive | src/network/mod.rs:826 | Patch::Merge(body) |

### CronJob manual trigger

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cluster operator, Resource list views, Dialogs and overlays, Application state, Kubernetes API client, Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Resource list views | trigger action on a cronjob, then the confirmation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Kubernetes | Job created from the cronjob template |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Resource list views | trigger action on the selected cronjob | attiva | src/handlers/mod.rs:620 | app.data.cronjobs.get_selected_item_copy() |
| 2 | Resource list views | Dialogs and overlays | confirmation carrying TriggerCronJob | attiva | src/handlers/mod.rs:629 | IoEvent::TriggerCronJob { |
| 3 | Dialogs and overlays | Application state | confirmed IoEvent | chiama | src/handlers/mod.rs:270 | app.dispatch(modal.on_confirm).await; |
| 4 | Application state | Kubernetes API client | TriggerCronJob | chiama | src/app/mod.rs:938 | io_tx.send(action).await |
| 5 | Kubernetes | Kubernetes API client | cronjob and its jobTemplate | legge | src/network/mod.rs:849 | match cj_api.get(name).await { |
| 6 | Kubernetes API client | Kubernetes | one-off Job owned by the cronjob | scrive | src/network/mod.rs:893 | job_api.create(&PostParams::default(), &job) |

### Container shell session

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cluster operator, Container logs view, Application state, Event loop and key handlers, kubectl command runner, kubectl, Kubernetes, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Container logs view | shell key on a container row |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Terminal | interactive shell inside the container until it exits |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Container logs view | shell key on a container | attiva | src/handlers/mod.rs:1117 | DEFAULT_KEYBINDING.shell_exec.key |
| 2 | Container logs view | Application state | pending shell exec target | scrive | src/handlers/mod.rs:1520 | app.queue_shell_exec(PendingShellExec { |
| 3 | Application state | Event loop and key handlers | pending terminal action | legge | src/main.rs:387 | execute_pending_terminal_action(app, &mut terminal, action) |
| 4 | Event loop and key handlers | kubectl command runner | namespace, pod, container and context to validate | chiama | src/main.rs:474 | prepare_shell_exec(&target) |
| 5 | kubectl command runner | kubectl | shell probe, then kubectl exec -it | chiama | src/cmd/shell.rs:99 | Command::new(&command.program) |
| 6 | kubectl | Kubernetes | exec session into the container with /bin/bash or /bin/sh | chiama | src/cmd/shell.rs:144 | vec!["exec".into()] |
| 7 | kubectl | Terminal | inherited stdin, stdout and stderr | usa | src/cmd/shell.rs:102 | Stdio::inherit() |

### Resource editing with kubectl edit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cluster operator, Resource list views, Application state, Event loop and key handlers, kubectl command runner, kubectl, Kubernetes, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Resource list views | edit key on any resource row |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Kubernetes | object updated with the saved edits |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Resource list views | edit key on a row | attiva | src/handlers/mod.rs:945 | DEFAULT_KEYBINDING.edit_resource.key |
| 2 | Resource list views | Application state | pending edit of kind, name, namespace and context | scrive | src/handlers/mod.rs:1419 | app.queue_edit(PendingEdit { |
| 3 | Application state | Event loop and key handlers | pending terminal action | legge | src/main.rs:387 | execute_pending_terminal_action(app, &mut terminal, action) |
| 4 | Event loop and key handlers | kubectl command runner | edit target to validate | chiama | src/main.rs:495 | prepare_edit(&target) |
| 5 | kubectl command runner | kubectl | kubectl edit command line | chiama | src/cmd/edit.rs:67 | Command::new(&command.program) |
| 6 | kubectl | Kubernetes | object read for editing and saved changes applied | scrive | src/cmd/edit.rs:111 | vec!["edit".into(), target.kind.clone(), target.name.clone()] |
| 7 | kubectl | Terminal | the operator's editor on inherited stdio | usa | src/cmd/edit.rs:70 | Stdio::inherit() |

### Port forwarding start and stop

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Cluster operator, Resource list views, Dialogs and overlays, Application state, Log and port-forward stream worker, kubectl command runner, kubectl, Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Resource list views | port-forward key and ports input |
| controllo dell'interfaccia | Dialogs and overlays | stop key in the active port-forwards list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application state | local port forwarded to the target until stopped or kdash exits |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Resource list views | port-forward key on a pod, service or workload | attiva | src/handlers/mod.rs:948 | DEFAULT_KEYBINDING.port_forward.key |
| 2 | Resource list views | Dialogs and overlays | ports input for the selected target | attiva | src/handlers/mod.rs:1449 | app.open_input_modal(InputModal { |
| 3 | Dialogs and overlays | Application state | validated local and remote ports | chiama | src/handlers/mod.rs:299 | .start_port_forward(kind, namespace, name, local_port, remote_port) |
| 4 | Application state | Log and port-forward stream worker | StartPortForward event | chiama | src/app/mod.rs:1062 | IoStreamEvent::StartPortForward { |
| 5 | Log and port-forward stream worker | kubectl command runner | port-forward target to validate and build | chiama | src/network/stream.rs:682 | prepare_port_forward(&target) |
| 6 | Log and port-forward stream worker | kubectl | background kubectl port-forward process | chiama | src/network/stream.rs:690 | Command::new(&command.program) |
| 7 | kubectl | Kubernetes | port-forward stream to the pod or service | chiama | src/cmd/port_forward.rs:60 | "port-forward".into() |
| 8 | Log and port-forward stream worker | Application state | tracked forward with its child process | scrive | src/network/stream.rs:715 | app.add_port_forward( |
| 9 | Dialogs and overlays | Log and port-forward stream worker | StopPortForward with the forward id | chiama | src/handlers/mod.rs:1487 | IoStreamEvent::StopPortForward { id } |

### Cluster utilization metrics

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Cluster operator, Event loop and key handlers, Application state, Kubernetes API client, Utilization screen, Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Utilization screen | utilization shortcut and the group-by key |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Utilization screen | CPU and memory requested, limit and usage grouped by resource, node, namespace and pod |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Event loop and key handlers | utilization shortcut | attiva | src/handlers/mod.rs:239 | DEFAULT_KEYBINDING.jump_to_utilization.key |
| 2 | Event loop and key handlers | Application state | Utilization route | chiama | src/handlers/mod.rs:240 | app.route_utilization(); |
| 3 | Application state | Kubernetes API client | GetMetrics on each poll | chiama | src/app/mod.rs:1637 | self.dispatch(IoEvent::GetMetrics).await; |
| 4 | Kubernetes API client | Utilization screen | metrics fetch | chiama | src/network/mod.rs:500 | UtilizationResource::get_resource(self).await; |
| 5 | Kubernetes | Utilization screen | node allocatable, pod requests and limits | legge | src/app/metrics.rs:272 | collect_from_pods(nw.client.clone(), &mut resources, &namespaces, &node_names) |
| 6 | Kubernetes | Utilization screen | metrics.k8s.io usage from metrics-server | legge | src/app/metrics.rs:278 | collect_from_metrics(nw.client.clone(), &mut resources) |
| 7 | Utilization screen | Application state | grouped utilization rows | scrive | src/app/metrics.rs:295 | app.data.metrics.set_items(data); |
| 8 | Application state | Utilization screen | utilization rows | legge | src/app/metrics.rs:102 | fn render(_block: ActiveBlock, f: &mut Frame<'_>, app: &mut App, area: Rect) |

### Troubleshoot findings

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Cluster operator, Event loop and key handlers, Application state, Kubernetes API client, Troubleshoot screen, Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Troubleshoot screen | troubleshoot shortcut |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Troubleshoot screen | findings about failing pods, pending claims and unready replica sets |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Event loop and key handlers | troubleshoot shortcut | attiva | src/handlers/mod.rs:242 | DEFAULT_KEYBINDING.jump_to_troubleshoot.key |
| 2 | Event loop and key handlers | Application state | Troubleshoot route | chiama | src/handlers/mod.rs:243 | app.route_troubleshoot(); |
| 3 | Application state | Kubernetes API client | GetTroubleshootFindings on each poll | chiama | src/app/mod.rs:1642 | self.dispatch(IoEvent::GetTroubleshootFindings).await; |
| 4 | Kubernetes API client | Troubleshoot screen | findings fetch | chiama | src/network/mod.rs:503 | TroubleshootResource::get_resource(self).await; |
| 5 | Kubernetes | Troubleshoot screen | pods, persistent volume claims and replica sets | legge | src/app/troubleshoot/mod.rs:131 | network.get_namespaced_resources::<Pod, KubePod, _>(KubePod::from) |
| 6 | Troubleshoot screen | Application state | evaluated findings | scrive | src/app/troubleshoot/mod.rs:141 | app.data.troubleshoot_findings.set_items(findings); |
| 7 | Application state | Troubleshoot screen | findings table | legge | src/app/troubleshoot/render.rs:28 | render_troubleshoot |

### Custom resource discovery and listing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Cluster operator, Application state, Kubernetes API client, Kubernetes, Resource list views |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Application state | background resource cache after the first refresh |
| controllo dell'interfaccia | Resource list views | Dynamic tab menu |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Resource list views | instances of a custom resource kind |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application state | Kubernetes API client | DiscoverDynamicRes in the background cache | chiama | src/app/mod.rs:1479 | self.dispatch(IoEvent::DiscoverDynamicRes).await; |
| 2 | Kubernetes | Kubernetes API client | API groups | legge | src/network/mod.rs:913 | self.client.list_api_groups().await |
| 3 | Kubernetes | Kubernetes API client | listable resources of each preferred group version | legge | src/network/mod.rs:963 | pinned_group(&self.client, &group_version) |
| 4 | Kubernetes API client | Application state | Dynamic menu entries and dynamic kinds | scrive | src/network/mod.rs:987 | app.dynamic_resources_menu = StatefulList::with_items(dynamic_menu); |
| 5 | Cluster operator | Resource list views | Dynamic tab and a kind from its menu | attiva | src/handlers/mod.rs:1011 | DEFAULT_KEYBINDING.jump_to_dynamic_resources.key |
| 6 | Application state | Kubernetes API client | GetDynamicRes for the selected kind | chiama | src/app/mod.rs:1578 | self.dispatch(IoEvent::GetDynamicRes).await; |
| 7 | Kubernetes API client | Resource list views | dynamic resource fetch | chiama | src/network/mod.rs:541 | IoEvent::GetDynamicRes => { |
| 8 | Kubernetes | Kubernetes API client | instances of the custom resource | legge | src/network/mod.rs:747 | api.list(&Default::default()) |
| 9 | Resource list views | Application state | dynamic resource rows | scrive | src/app/dynamic.rs:280 | app.data.dynamic_resources.set_items(items); |

### CLI tool version probe

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Application state, kubectl command runner, kubectl, Local container and cluster CLIs, Overview screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Application state | poll on the Home route while no CLI information is cached |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Overview screen | versions of kubectl, kdash and the detected CLIs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application state | kubectl command runner | GetCliInfo while the CLI list is empty | chiama | src/app/mod.rs:1622 | self.dispatch_cmd(IoCmdEvent::GetCliInfo).await; |
| 2 | kubectl command runner | kubectl | kubectl version -o json | chiama | src/cmd/mod.rs:136 | run_cmd("kubectl", &["version", "-o", "json"]) |
| 3 | kubectl command runner | Local container and cluster CLIs | version commands of docker, docker-compose, podman, containerd, helm and kind | chiama | src/cmd/mod.rs:186 | for (label, commands, regex) in REGEX_PROBES |
| 4 | kubectl command runner | Application state | CLI names and versions | scrive | src/cmd/mod.rs:227 | app.data.clis = clis; |
| 5 | Application state | Overview screen | CLI versions | legge | src/ui/overview.rs:77 | if !app.data.clis.is_empty() { |

### Clipboard copy of logs and describe output

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Cluster operator, Container logs view, Describe and YAML view, System clipboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Container logs view | copy key |
| controllo dell'interfaccia | Describe and YAML view | copy key |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | System clipboard | text placed on the clipboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Container logs view | copy key in the log pane | attiva | src/handlers/mod.rs:1132 | DEFAULT_KEYBINDING.copy_to_clipboard.key |
| 2 | Container logs view | System clipboard | plain text of the log buffer | scrive | src/handlers/mod.rs:1133 | copy_to_clipboard(app.data.logs.get_plain_text(), app); |
| 3 | Cluster operator | Describe and YAML view | copy key in the describe or YAML view | attiva | src/handlers/mod.rs:1137 | DEFAULT_KEYBINDING.copy_to_clipboard.key |
| 4 | Describe and YAML view | System clipboard | describe or YAML text | scrive | src/handlers/mod.rs:1687 | ctx.set_contents(content) |

### Error history dump and debug logging

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Cluster operator, Event loop and key handlers, Working-directory log files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Event loop and key handlers | dump-error-log key |
| avvio di un processo | Event loop and key handlers | kdash started with --debug |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Working-directory log files | kdash-errors or kdash-debug log file written in the current directory |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Event loop and key handlers | dump-error-log key | attiva | src/handlers/mod.rs:224 | DEFAULT_KEYBINDING.dump_error_log.key |
| 2 | Event loop and key handlers | Working-directory log files | timestamped error history | scrive | src/handlers/mod.rs:1719 | fs::write(&path, format_error_history(history))?; |
| 3 | Cluster operator | Event loop and key handlers | --debug log level | attiva | src/main.rs:101 | setup_logging(cli.debug.clone())?; |
| 4 | Event loop and key handlers | Working-directory log files | simplelog debug log | scrive | src/main.rs:608 | File::create(log_file).unwrap(), |

### Continuous integration checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Terminal dashboard, Release packaging, Coveralls |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | pull request or push to main |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Coveralls | coverage report uploaded from the nightly Ubuntu job |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | pull request or push to main | attiva | .github/workflows/ci.yml:2 | pull_request: |
| 2 | Github Actions | Terminal dashboard | cargo check, test, fmt and clippy on the crate | chiama | .github/workflows/ci.yml:80 | cargo test --all --all-features --all-targets --workspace |
| 3 | Github Actions | Release packaging | shellcheck, bats and AUR packager tests | chiama | .github/workflows/ci.yml:142 | bats scripts/install.test.bats |
| 4 | Github Actions | Coveralls | grcov coverage report | trasferisce | .github/workflows/ci.yml:88 | coverallsapp/github-action@v2 |

### Tagged release publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Terminal dashboard, GitHub, Release packaging, Homebrew tap repository, Chocolatey package repository, Scoop bucket repository, Docker Hub, crates.io, Arch User Repository, Project website repository |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push of a version tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | GitHub release with binaries and install scripts |
| state change | Docker Hub | new kdash image |
| state change | crates.io | new crate version |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push of a v*.*.* tag | attiva | .github/workflows/cd.yml:6 | "v*.*.*" |
| 2 | Github Actions | Terminal dashboard | locked release build per target | chiama | .github/workflows/cd.yml:109 | cargo build --release --verbose |
| 3 | Github Actions | GitHub | archives and sha256 files | trasferisce | .github/workflows/cd.yml:155 | softprops/action-gh-release@v1 |
| 4 | Github Actions | Release packaging | release version and archive checksums | chiama | .github/workflows/cd.yml:224 | python "./deployment/homebrew/packager.py" |
| 5 | Release packaging | Homebrew tap repository | rendered Homebrew formula | trasferisce | .github/workflows/cd.yml:235 | git push origin main |
| 6 | Release packaging | Chocolatey package repository | rendered nuspec and install script | trasferisce | .github/workflows/cd.yml:289 | git push origin main |
| 7 | Release packaging | Scoop bucket repository | rendered kdash.json manifest | trasferisce | .github/workflows/cd.yml:305 | git push origin main |
| 8 | Github Actions | Docker Hub | kdash image tagged latest and with the version | trasferisce | .github/workflows/cd.yml:333 | docker/build-push-action@v5 |
| 9 | Github Actions | crates.io | crate package | trasferisce | .github/workflows/cd.yml:339 | name: Publishing to Cargo |
| 10 | Github Actions | Arch User Repository | PKGBUILD and .SRCINFO for kdash, kdash-bin and kdash-git | trasferisce | .github/workflows/cd.yml:407 | name: Publish AUR (source) |
| 11 | Github Actions | Project website repository | install scripts and the release tag | trasferisce | .github/workflows/cd.yml:641 | name: Mirror install scripts to the website |

### Script installation from GitHub Releases

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Cluster operator, Release packaging, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Release packaging | curl -fsSL .../install.sh \| sh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Release packaging | checksum-verified kdash binary installed into $HOME/.local/bin or the given prefix |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cluster operator | Release packaging | install.sh piped to sh, with optional version and prefix | attiva | scripts/install.sh:6 | curl -fsSL https://raw.githubusercontent.com/kdash-rs/kdash/main/scripts/install.sh \| sh |
| 2 | GitHub | Release packaging | latest release metadata | legge | scripts/install.sh:55 | https://api.github.com/repos/${REPO_DEFAULT}/releases/latest |
| 3 | GitHub | Release packaging | release archive and its checksum | legge | scripts/install.sh:54 | https://github.com/${REPO_DEFAULT}/releases/download |

### Docker image build with bundled kubectl

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Release packaging, Terminal dashboard, Kubernetes release downloads |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Release packaging | make docker or the release workflow's build-push step |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Release packaging | Debian image with kdash and kubectl |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Release packaging | make docker | attiva | Makefile:42 | docker build --progress=plain |
| 2 | Release packaging | Terminal dashboard | musl release build of the kdash binary | chiama | Dockerfile:24 | cargo build --release --target x86_64-unknown-linux-musl --bin kdash |
| 3 | Kubernetes release downloads | Release packaging | kubectl binary of KUBECTL_VERSION | legge | Dockerfile:40 | curl -L https://storage.googleapis.com |
| 4 | Release packaging | Terminal dashboard | smoke run of kdash -h in the final image | chiama | Dockerfile:44 | RUN /usr/local/bin/kdash -h |

### Terminal UI acceptance run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, UAT harness, Terminal dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | UAT harness | python scripts/uat/harness.py <program> <outdir> [binary] [args...] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | UAT harness | pass and fail counts, snapshots and a non-zero exit on failure |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | UAT harness | program file, output folder, binary and arguments | attiva | scripts/uat/harness.py:240 | argv = sys.argv[1:] |
| 2 | UAT harness | Terminal dashboard | kdash in a pseudo-terminal driven by scripted keystrokes | attiva | scripts/uat/harness.py:127 | self.child = pexpect.spawn( |
| 3 | Terminal dashboard | UAT harness | terminal output parsed into a virtual screen | legge | scripts/uat/harness.py:132 | self.stream = pyte.Stream(self.screen) |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| cargo-crate | . | Cargo.toml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| kdash | . | cargo | Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:47"}, {"tool": "rust", "version": "nightly", "declared_in": ".github/workflows/ci.yml:47"}, {"tool": "rust", "version": "clux/muslrust:stable", "declared_in": "Dockerfile:5"}]` | cargo, clap, crossterm, k8s-openapi, kube, kubectl-view-allocations, notify, ratatui, rust, serde, syntect, tokio | `{"command": "cargo run", "declared_in": "Makefile:26", "source": "project"}` | `{"command": "cargo test", "declared_in": "Makefile:9", "runner": "cargo test", "source": "project"}` |
|  | deployment |  |  |  | python, shell |  | python, unittest |  | `{"command": "python3 deployment/aur/packager_test.py", "declared_in": ".github/workflows/ci.yml:144", "runner": "unittest", "source": "ci"}` |
|  | scripts |  |  |  | shell, powershell, python |  | bats, pexpect, powershell, pyte, python, shellcheck |  | `{"command": "bats scripts/install.test.bats", "declared_in": ".github/workflows/ci.yml:142", "runner": "bats", "source": "ci"}` |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | servizio o API | src/network/mod.rs:403, src/app/metrics.rs:50 | kubernetes | src/network/mod.rs::get_client, src/network/mod.rs::handle_network_event, src/network/stream.rs::stream_container_logs, src/app/metrics.rs::get_resource |
| kubectl | servizio o API | src/cmd/mod.rs:136, src/cmd/shell.rs:157, src/cmd/edit.rs:118, src/cmd/port_forward.rs:69, src/network/mod.rs:208, Dockerfile:40 |  | src/cmd/mod.rs::get_cli_info, src/cmd/mod.rs::get_describe, src/cmd/shell.rs::run_shell_exec, src/cmd/edit.rs::run_edit, src/network/stream.rs::start_port_forward, src/network/mod.rs::run_kubectl_cluster_info |
| docker, docker-compose, podman, containerd, helm, kind | servizio o API | src/cmd/mod.rs:72 |  | src/cmd/mod.rs::get_cli_info |
|  | servizio o API | scripts/install.sh:54, scripts/install.sh:55, scripts/install.ps1:39, .github/workflows/cd.yml:155 | github | scripts/install.sh::resolve_version, scripts/install.sh::download |
|  | servizio o API | .github/workflows/ci.yml:6, .github/workflows/cd.yml:1 | github.actions | .github/workflows/ci.yml, .github/workflows/cd.yml, .github/workflows/cicd-test.yml |
|  | servizio o API | .github/workflows/ci.yml:88 | coveralls | .github/workflows/ci.yml:88 |
|  | servizio o API | .github/dependabot.yml:8 | dependabot | .github/dependabot.yml |
|  | servizio o API | .github/workflows/cd.yml:339 | crates-io | .github/workflows/cd.yml:339 |
|  | servizio o API | .github/workflows/cd.yml:335, Makefile:2 | docker-hub | .github/workflows/cd.yml:333, Makefile:42 |
| Homebrew tap repository | servizio o API | .github/workflows/cd.yml:175 |  | .github/workflows/cd.yml:224 |
| Chocolatey package repository | servizio o API | .github/workflows/cd.yml:239 |  | .github/workflows/cd.yml:275 |
| Scoop bucket repository | servizio o API | .github/workflows/cd.yml:239 |  | .github/workflows/cd.yml:294 |
| Arch User Repository | servizio o API | .github/workflows/cd.yml:407, .github/workflows/cd.yml:579 |  | .github/workflows/cd.yml:407, .github/workflows/publish-aur-manual.yml:174 |
| Project website repository | servizio o API | .github/workflows/cd.yml:641 |  | .github/workflows/cd.yml:641 |
| Kubernetes release downloads | servizio o API | Dockerfile:40 |  | Dockerfile:40 |

## 9. Entry points

### main

| kind | module | binary | symbol | at |
| --- | --- | --- | --- | --- |
| tui | kdash | kdash | src/main.rs::main | src/main.rs:89 |
| cli | scripts | install.sh | scripts/install.sh | scripts/install.sh:1 |
| cli | scripts | install.ps1 | scripts/install.ps1 | scripts/install.ps1:29 |
| cli | scripts | harness.py | scripts/uat/harness.py::main | scripts/uat/harness.py:263 |
| cli | deployment | packager.py | deployment/aur/packager.py::main | deployment/aur/packager.py:156 |
| cli | deployment | packager.py | deployment/homebrew/packager.py | deployment/homebrew/packager.py:5 |
| cli | deployment | packager.py | deployment/chocolatey/packager.py | deployment/chocolatey/packager.py:5 |
| cli | deployment | packager.py | deployment/scoop/packager.py | deployment/scoop/packager.py:5 |

### tui_screen

| name | module | at | rendered_by |
| --- | --- | --- | --- |
| Dashboard frame | kdash | src/ui/mod.rs:35 | src/main.rs:325 |
| Overview screen | kdash | src/ui/overview.rs:32 | src/ui/mod.rs:79 |
| Resource list views | kdash | src/ui/resource_tabs.rs:50 | src/ui/overview.rs:36 |
| Describe and YAML view | kdash | src/ui/utils.rs:767 | src/app/pods.rs:217 |
| Container logs view | kdash | src/app/pods.rs:462 | src/ui/resource_tabs.rs:483 |
| Contexts screen | kdash | src/app/contexts.rs:79 | src/ui/mod.rs:60 |
| Utilization screen | kdash | src/app/metrics.rs:102 | src/ui/mod.rs:63 |
| Troubleshoot screen | kdash | src/app/troubleshoot/render.rs:28 | src/ui/mod.rs:68 |
| Help screen | kdash | src/ui/help.rs:21 | src/ui/mod.rs:57 |
| Dialogs and overlays | kdash | src/ui/mod.rs:102 | src/ui/mod.rs:94 |

### event

| name | module | at |
| --- | --- | --- |
| Key event dispatcher | kdash | src/main.rs:280 |
| Mouse event dispatcher | kdash | src/main.rs:285 |
| Tick and poll schedule | kdash | src/main.rs:289 |
| Kubeconfig change | kdash | src/main.rs:294 |
| Kubeconfig file watcher | kdash | src/event/events.rs:137 |
| Network IoEvent handler | kdash | src/network/mod.rs:452 |
| Stream IoStreamEvent handler | kdash | src/network/stream.rs:80 |
| kubectl IoCmdEvent handler | kdash | src/cmd/mod.rs:101 |

### test

| kind | module | at | runner |
| --- | --- | --- | --- |
| unit | kdash | src/app/mod.rs:1720 | cargo test |
| unit | kdash | src/network/mod.rs:1128 | cargo test |
| unit | kdash | src/network/stream.rs:935 | cargo test |
| unit | kdash | src/cmd/mod.rs:432 | cargo test |
| unit | kdash | src/config.rs:171 | cargo test |
| unit | kdash | src/handlers/mod.rs:1769 | cargo test |
| ui | kdash | src/ui/mod.rs:496 | cargo test |
| unit | kdash | src/event/events.rs:235 | cargo test |
| unit | kdash | src/main.rs:702 | cargo test |
| unit | scripts | scripts/install.test.bats:147 | bats |
| unit | deployment | deployment/aur/packager_test.py:55 | unittest |
| ui | scripts | scripts/uat/harness.py:120 | harness.py (pexpect, pyte) |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller | used_by |
| --- | --- | --- | --- |
| kubernetes | builds the kube-rs client for the selected kubeconfig context | src/network/mod.rs:403 | src/main.rs:207, src/main.rs:242 |
| kubernetes | lists namespaced resources of each kind for the tables | src/network/mod.rs:638 | src/app/pods.rs:254 |
| kubernetes | deletes the selected object | src/network/mod.rs:781 | src/network/mod.rs:553 |
| kubernetes | merge-patches restart annotation, replicas, unschedulable or suspend | src/network/mod.rs:826 | src/network/mod.rs:562 |
| kubernetes | creates a one-off Job from a cronjob | src/network/mod.rs:893 | src/network/mod.rs:572 |
| kubernetes | discovers API groups and resources for the Dynamic menu | src/network/mod.rs:913 | src/network/mod.rs:538 |
| kubernetes | follows container logs | src/network/stream.rs:176 | src/app/mod.rs:1310 |
| kubernetes | reads metrics.k8s.io usage from metrics-server | src/app/metrics.rs:278 | src/network/mod.rs:500 |
| kubectl | kubectl version -o json for the overview | src/cmd/mod.rs:136 | src/app/mod.rs:1622 |
| kubectl | kubectl describe of the selected object | src/cmd/mod.rs:272 | src/handlers/mod.rs:849 |
| kubectl | interactive kubectl exec into a container | src/cmd/shell.rs:99 | src/main.rs:476 |
| kubectl | interactive kubectl edit of an object | src/cmd/edit.rs:67 | src/main.rs:496 |
| kubectl | background kubectl port-forward | src/network/stream.rs:690 | src/app/mod.rs:1062 |
| kubectl | kubectl cluster-info to refresh exec or OIDC credentials before retrying | src/network/mod.rs:208 | src/network/mod.rs:179 |
| github | reads the latest release metadata | scripts/install.sh:55 | scripts/install.sh:221 |
| github | downloads the release archive and its checksum | scripts/install.sh:54 | scripts/install.sh:206 |
| coveralls | uploads the grcov lcov report | .github/workflows/ci.yml:88 |  |
| docker-hub | pushes deepu105/kdash latest and versioned images | .github/workflows/cd.yml:333 |  |
| github | creates the GitHub release with archives and checksums | .github/workflows/cd.yml:155 |  |
| Kubernetes release downloads | downloads kubectl into the image | Dockerfile:40 |  |

## 12. Stores

| store | kind | declared_in | node_type | reads | writes |
| --- | --- | --- | --- | --- | --- |
| ~/.kube/config | kubeconfig file from $KUBECONFIG (a path list) or the default ~/.kube/config | src/network/mod.rs:302, src/event/events.rs:129 | filesystem | src/network/mod.rs::load_local_kubeconfig, src/network/mod.rs::load_kubeconfig_path, src/network/mod.rs::get_client, src/event/events.rs::kubeconfig_watch_paths |  |
| kdash/config.yaml | optional KDash YAML configuration at $KDASH_CONFIG or <config dir>/kdash/config.yaml | src/config.rs:91, src/config.rs:95, assets/kdash.sample-config.yaml | filesystem | src/config.rs::load_config |  |
| kdash-debug-<timestamp>.log | debug log in the current directory, only with --debug | src/main.rs:592 | filesystem |  | src/main.rs::setup_logging |
| kdash-errors-<timestamp>.log | error history dump in the current directory | src/handlers/mod.rs:1715 | filesystem |  | src/handlers/mod.rs::dump_error_history |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| src/network/mod.rs:302 | KUBECONFIG | src/network/mod.rs:302, src/network/mod.rs:390, src/event/events.rs:119 |
| src/config.rs:95 | KDASH_CONFIG | src/config.rs:95 |
| src/network/mod.rs:381 | HTTPS_PROXY | src/network/mod.rs:381 |
| src/network/stream.rs:134 | NAMESPACE | src/network/stream.rs:134, src/network/stream.rs:321, src/network/stream.rs:382 |
| src/event/events.rs:128 | HOME | src/event/events.rs:128 |
| src/event/events.rs:128 | USERPROFILE | src/event/events.rs:128 |
| src/ui/mod.rs:514 | KDASH_GOLDEN | src/ui/mod.rs:514 |
| scripts/install.sh:59 | KDASH_VERSION | scripts/install.sh:59 |
| scripts/install.sh:60 | KDASH_INSTALL_DIR | scripts/install.sh:60, scripts/install.ps1:31 |
| scripts/install.sh:60 | BIN_DIR | scripts/install.sh:60 |
| scripts/install.sh:61 | KDASH_QUIET | scripts/install.sh:61, scripts/install.ps1:50 |
| scripts/install.sh:54 | KDASH_BASE_URL | scripts/install.sh:54 |
| scripts/install.sh:55 | KDASH_LATEST_URL | scripts/install.sh:55 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | interactive | port | surface | needs | note | in_daodan | from_docs | also_in | before | whole_system | runner | scope | env | launcher |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | kdash | Terminal dashboard | . | make, run | project | dichiarato | Makefile:26 | cargo run -- $(filter-out $@, $(MAKECMDGOALS)) | Formats, lints with clippy and runs the kdash TUI with CARGO_INCREMENTAL=1, passing extra make goals as arguments. | yes |  | tui | `{"tools": [{"name": "make", "at": "Makefile:25"}, {"name": "cargo", "at": "Makefile:26"}, {"name": "kubectl", "at": "CONTRIBUTING.md:9"}], "services": [{"name": "Kubernetes", "at": "src/network/mod.rs:403"}]}` | Needs an interactive terminal and a reachable cluster from the kubeconfig; listens on no port. | not measured |  |  |  |  |  |  |  |  |
| starts | kdash | Terminal dashboard | . | cargo, run | project | dichiarato | CLAUDE.md:19 | cargo run | Builds and runs the kdash TUI without the format and lint steps. | yes |  | tui | `{"tools": [{"name": "cargo", "at": "CLAUDE.md:19"}], "services": [{"name": "Kubernetes", "at": "src/network/mod.rs:403"}]}` |  | not measured | yes | CONTRIBUTING.md:16 |  |  |  |  |  |  |
| starts | kdash | Terminal dashboard | . | /usr/local/bin/kdash | project | dichiarato | Dockerfile:46 | ENTRYPOINT [ "/usr/local/bin/kdash" ] | Entry point of the Debian image that bundles kdash with kubectl. | yes |  | tui | `{"tools": [{"name": "docker", "at": "Makefile:46"}], "services": [{"name": "Kubernetes", "at": "src/network/mod.rs:403"}]}` | Declared in the final stage of the Dockerfile (no WORKDIR in that stage); the kubeconfig must be mounted at /root/.kube/config, as Makefile:46 does. | not measured |  |  |  |  |  |  |  |  |
| starts | kdash | Terminal dashboard | . | make, docker-run | project | dichiarato | Makefile:46 | docker run --network host --rm -it -v ~/.kube/config:/root/.kube/config ${IMAGE} | Runs the local deepu105/kdash:latest image on the host network with the user's kubeconfig mounted. | yes |  | tui | `{"tools": [{"name": "docker", "at": "Makefile:46"}], "services": [{"name": "Kubernetes", "at": "src/network/mod.rs:403"}]}` |  | not measured |  |  | `[{"root": ".", "argv": ["make", "docker"], "declared_in": "Makefile:42"}]` |  |  |  |  |  |
| starts |  | Terminal dashboard | . | make, run | project | dichiarato | Makefile:26 | cargo run -- $(filter-out $@, $(MAKECMDGOALS)) | The whole system is the one kdash process (UI loop plus API, stream and kubectl workers) against the cluster of the current kubeconfig context. | yes |  | tui | `{"tools": [{"name": "cargo", "at": "Makefile:26"}, {"name": "kubectl", "at": "CONTRIBUTING.md:9"}], "services": [{"name": "Kubernetes", "at": "src/network/mod.rs:403"}]}` | No local services to start: the cluster and kubectl are external. | not measured |  |  |  | yes |  |  |  |  |
| tests | kdash |  | . | cargo, test, --all, --all-features, --all-targets, --workspace | ci | dichiarato | .github/workflows/ci.yml:80 | cargo test --all --all-features --all-targets --workspace | Runs the unit tests (about 446 #[test] and #[tokio::test]) on stable Rust on Ubuntu, Windows and macOS. |  |  |  | `{"tools": [{"name": "cargo", "at": ".github/workflows/ci.yml:80"}]}` |  | not measured |  |  |  |  | cargo test | unit |  |  |
| tests | kdash |  | . | cargo, test, --all-features | ci | dichiarato | .github/workflows/ci.yml:69 | cargo test --all-features | Nightly coverage run with LLVM instrumentation whose report grcov turns into lcov for Coveralls. |  |  |  | `{"tools": [{"name": "cargo", "at": ".github/workflows/ci.yml:69"}, {"name": "grcov", "at": ".github/workflows/ci.yml:66"}], "env": [{"name": "CARGO_INCREMENTAL", "at": ".github/workflows/ci.yml:72"}, {"name": "LLVM_PROFILE_FILE", "at": ".github/workflows/ci.yml:73"}, {"name": "RUSTFLAGS", "at": ".github/workflows/ci.yml:74"}, {"name": "RUSTDOCFLAGS", "at": ".github/workflows/ci.yml:75"}]}` | The cargo clean, mkdir and grcov steps and the Coveralls upload run only on the ubuntu-latest nightly job (.github/workflows/ci.yml:63); the nightly test itself runs on all three operating systems. | not measured |  |  | `[{"root": ".", "argv": ["cargo", "clean"], "declared_in": ".github/workflows/ci.yml:62"}, {"root": ".", "argv": ["mkdir", "-p", "./target/debug/coverage"], "declared_in": ".github/workflows/ci.yml:64"}, {"root": ".", "argv": ["cargo", "install", "grcov"], "declared_in": ".github/workflows/ci.yml:66"}]` |  | cargo test | unit |  |  |
| tests | kdash |  | . | make, test | project | dichiarato | Makefile:9 | @make lint && cargo test | Runs clippy with -D warnings, then the unit tests. |  |  |  | `{"tools": [{"name": "make", "at": "Makefile:8"}, {"name": "cargo", "at": "Makefile:9"}]}` |  | not measured |  |  |  |  | cargo test | unit |  |  |
| tests | kdash |  | . | make, test-cov | project | dichiarato | Makefile:13 | @cargo tarpaulin | Runs the unit tests with tarpaulin coverage; cargo-tarpaulin must be installed first. |  |  |  | `{"tools": [{"name": "cargo-tarpaulin", "at": "Makefile:11"}]}` |  | not measured |  |  |  |  | cargo tarpaulin | unit |  |  |
| tests | kdash | Overview screen | . | make, test-golden | project | dichiarato | Makefile:17 | KDASH_GOLDEN=1 cargo test test_draw_overview_full_screen_fixture | Regenerates test_data/ui-overview-test.txt from a full-screen render of the overview on a test backend, then checks it. |  |  | tui | `{"tools": [{"name": "cargo", "at": "Makefile:17"}], "env": [{"name": "KDASH_GOLDEN", "at": "src/ui/mod.rs:514"}]}` |  | not measured |  |  |  |  | cargo test | ui |  |  |
| tests | kdash |  | . | cargo, test | project | dichiarato | .cargo-husky/hooks/pre-push:11 | cargo test | Git pre-push hook installed by cargo-husky: clippy, then the unit tests. |  |  |  | `{"tools": [{"name": "cargo", "at": ".cargo-husky/hooks/pre-push:11"}]}` |  | not measured |  |  |  |  | cargo test | unit |  |  |
| tests | kdash |  | . | cargo, test, --release, --verbose, --target=${{ matrix.job.target }}, ${{ matrix.job.test-bin }} | ci | dichiarato | .github/workflows/cicd-test.yml:78 | cargo test --release --verbose --target=${{ matrix.job.target }} ${{ matrix.job.test-bin }} | Release-profile tests per target triple of the release matrix. |  |  |  | `{"tools": [{"name": "cargo", "at": ".github/workflows/cicd-test.yml:78"}], "env": [{"name": "RUST_BACKTRACE", "at": ".github/workflows/cicd-test.yml:13"}]}` |  | not measured |  | .github/workflows/cd.yml:116 |  |  | cargo test | unit |  |  |
| tests | kdash | Terminal dashboard | . | /tmp/kdash-uat-venv/bin/python, scripts/uat/harness.py, <program>, <outdir> | project | dichiarato | CLAUDE.md:57 | scripts/uat/harness.py <program> <outdir> [binary] [args...] | Drives target/debug/kdash in a pseudo-terminal from a .prog script and checks expect and refute assertions on the rendered screen. |  |  | tui | `{"tools": [{"name": "python3", "at": "CLAUDE.md:54"}, {"name": "cargo", "at": "CLAUDE.md:56"}], "services": [{"name": "Kubernetes", "at": "scripts/uat/README.md:89"}], "env": [{"name": "TERM", "at": "scripts/uat/harness.py:126"}]}` | The harness default binary is target/debug/kdash with -t 200 (scripts/uat/harness.py:246). | not measured | yes | scripts/uat/README.md:33 | `[{"root": ".", "argv": ["python3", "-m", "venv", "/tmp/kdash-uat-venv"], "declared_in": "CLAUDE.md:54"}, {"root": ".", "argv": ["/tmp/kdash-uat-venv/bin/pip", "install", "pyte", "pexpect"], "declared_in": "CLAUDE.md:54"}, {"root": ".", "argv": ["cargo", "build"], "declared_in": "CLAUDE.md:56"}]` |  | scripts/uat/harness.py (pexpect, pyte) | ui |  |  |
| tests | scripts |  | . | bats, scripts/install.test.bats | ci | dichiarato | .github/workflows/ci.yml:142 | bats scripts/install.test.bats | Bats tests of install.sh against stubbed release URLs. |  |  |  | `{"tools": [{"name": "bats", "at": ".github/workflows/ci.yml:138"}], "env": [{"name": "KDASH_BASE_URL", "at": "scripts/install.test.bats:106"}, {"name": "KDASH_LATEST_URL", "at": "scripts/install.test.bats:107"}]}` |  | not measured |  |  | `[{"root": ".", "argv": ["sudo", "apt-get", "install", "-y", "shellcheck", "bats"], "declared_in": ".github/workflows/ci.yml:138"}]` |  | bats | unit |  |  |
| tests | deployment |  | . | python3, deployment/aur/packager_test.py | ci | dichiarato | .github/workflows/ci.yml:144 | python3 deployment/aur/packager_test.py | unittest suite of the AUR PKGBUILD renderer. |  |  |  | `{"tools": [{"name": "python3", "at": ".github/workflows/ci.yml:144"}]}` |  | not measured |  | .github/workflows/publish-aur-manual.yml:165 |  |  | unittest | unit |  |  |
| builds | kdash |  | . | cargo, check, --all, --all-targets, --workspace | ci | dichiarato | .github/workflows/ci.yml:35 | cargo check --all --all-targets --workspace | Type-checks the crate and its test targets without producing binaries. |  |  |  | `{"tools": [{"name": "cargo", "at": ".github/workflows/ci.yml:35"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| builds | kdash |  | . | cargo, build, --release, --verbose, --target=${{ matrix.job.target }}, --locked | ci | dichiarato | .github/workflows/cd.yml:109 | cargo build --release --verbose --target=${{ matrix.job.target }} --locked | Locked release build per target triple; the archives go to the GitHub release. |  |  |  | `{"tools": [{"name": "cargo", "at": ".github/workflows/cd.yml:109"}]}` |  | not measured |  | .github/workflows/cicd-test.yml:71 |  |  |  |  |  |  |
| builds | kdash |  | . | make, build | project | dichiarato | Makefile:22 | @make test && cargo build --release | Lints and tests, then builds the release binary for the current platform. |  |  |  | `{"tools": [{"name": "cargo", "at": "Makefile:22"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| builds | kdash |  | . | cargo, build, --release, --target, x86_64-unknown-linux-musl, --bin, kdash | project | dichiarato | Dockerfile:24 | cargo build --release --target x86_64-unknown-linux-musl --bin kdash | Static musl build of kdash in the builder stage of the image. |  |  |  | `{"tools": [{"name": "cargo", "at": "Dockerfile:24"}]}` | Image WORKDIR /usr/src/kdash-temp (Dockerfile:11), builder image clux/muslrust:stable. | not measured |  |  |  |  |  |  |  |  |
| builds | kdash |  | . | make, docker | project | dichiarato | Makefile:42 | docker build --progress=plain | Builds the deepu105/kdash:latest image with BuildKit from the Dockerfile. |  |  |  | `{"tools": [{"name": "docker", "at": "Makefile:42"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | kdash |  | . | cargo, new, --bin, kdash-temp | project | dichiarato | Dockerfile:9 | RUN USER=root cargo new --bin kdash-temp | Creates an empty project so dependencies compile in a cached layer. |  |  |  | `{"tools": [{"name": "cargo", "at": "Dockerfile:9"}]}` | Image WORKDIR /usr/src (Dockerfile:6). | not measured |  |  |  |  |  |  | `{"USER": "root"}` |  |
| prepares | kdash |  | . | cargo, build, --release, --target, x86_64-unknown-linux-musl | project | dichiarato | Dockerfile:13 | RUN cargo build --release --target x86_64-unknown-linux-musl | Compiles only the dependencies of Cargo.toml and Cargo.lock into a cached image layer. |  |  |  | `{"tools": [{"name": "cargo", "at": "Dockerfile:13"}]}` | Image WORKDIR /usr/src/kdash-temp (Dockerfile:11). | not measured |  |  |  |  |  |  |  |  |
| prepares | kdash |  | . | curl, -L, https://storage.googleapis.com/kubernetes-release/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl, -o, /usr/local/bin/kubectl | project | dichiarato | Dockerfile:40 | curl -L https://storage.googleapis.com/kubernetes-release/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl | Installs kubectl of KUBECTL_VERSION into the final image, where kdash shells out to it. |  |  |  | `{"tools": [{"name": "curl", "at": "Dockerfile:39"}], "env": [{"name": "KUBECTL_VERSION", "at": "Dockerfile:32"}]}` |  | not measured |  |  | `[{"root": ".", "argv": ["apt-get", "install", "-y", "-qq", "libxcb1", "curl", "vim"], "declared_in": "Dockerfile:39"}]` |  |  |  |  |  |
| prepares | kdash |  | . | cargo, install, grcov | ci | dichiarato | .github/workflows/ci.yml:66 | cargo install grcov | Installs grcov for the nightly coverage report. |  |  |  | `{"tools": [{"name": "cargo", "at": ".github/workflows/ci.yml:66"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | kdash |  | . | cargo, test | project | dichiarato | CONTRIBUTING.md:14 | Run `cargo test` to setup hooks | The first cargo test lets cargo-husky (dev-dependency, user-hooks) install the pre-commit and pre-push hooks of .cargo-husky/hooks. |  |  |  | `{"tools": [{"name": "cargo", "at": "CONTRIBUTING.md:14"}]}` |  | not measured | yes |  |  |  |  |  |  |  |
| prepares | kdash |  | . | kubectl, apply, -f, test_data/gauge-demo.yaml | project | dichiarato | scripts/uat/README.md:89 | kubectl apply -f test_data/gauge-demo.yaml | Deploys demo workloads so the Utilization and context gauges show green, amber and red for the UAT recordings. |  |  |  | `{"tools": [{"name": "kubectl", "at": "scripts/uat/README.md:89"}], "services": [{"name": "Kubernetes", "at": "scripts/uat/README.md:89"}]}` | scripts/uat/README.md:104 removes them with kubectl delete. | not measured | yes |  |  |  |  |  |  |  |
| prepares | scripts |  | . | python3, -m, venv, /tmp/kdash-uat-venv | project | dichiarato | CLAUDE.md:54 | python3 -m venv /tmp/kdash-uat-venv && /tmp/kdash-uat-venv/bin/pip install pyte pexpect | One-time virtual environment for the UAT harness. |  |  |  | `{"tools": [{"name": "python3", "at": "CLAUDE.md:54"}]}` |  | not measured | yes | scripts/uat/README.md:22 |  |  |  |  |  |  |
| prepares | scripts |  | . | /tmp/kdash-uat-venv/bin/pip, install, pyte, pexpect | project | dichiarato | CLAUDE.md:54 | /tmp/kdash-uat-venv/bin/pip install pyte pexpect | Installs pyte and pexpect, the two imports of scripts/uat/harness.py that no manifest declares, into the UAT virtual environment. |  |  |  | `{"tools": [{"name": "python3", "at": "CLAUDE.md:54"}]}` |  | not measured | yes | scripts/uat/README.md:23 | `[{"root": ".", "argv": ["python3", "-m", "venv", "/tmp/kdash-uat-venv"], "declared_in": "CLAUDE.md:54"}]` |  |  |  |  |  |
| prepares | scripts |  | . | sudo, apt-get, install, -y, shellcheck, bats | ci | dichiarato | .github/workflows/ci.yml:138 | sudo apt-get update && sudo apt-get install -y shellcheck bats | Installs shellcheck and bats for the install-script checks. |  |  |  | `{"tools": [{"name": "apt-get", "at": ".github/workflows/ci.yml:138"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| debug | kdash | Terminal dashboard | . |  | project | dichiarato | .vscode/launch.json:8 | Windows - Debug executable 'kdash' | Launches the already built target\debug\kdash.exe under lldb on Windows. | yes |  | tui | `{"tools": [{"name": "lldb", "at": ".vscode/launch.json:9"}]}` |  | not measured |  |  |  |  |  |  |  | `{"tool": "vscode", "name": "Windows - Debug executable 'kdash'", "type": "lldb", "request": "launch", "program": "${workspaceFolder}\\target\\debug\\kdash.exe", "args": [], "cwd": "${workspaceFolder}"}` |
| debug | kdash | Terminal dashboard | . |  | project | dichiarato | .vscode/launch.json:19 | "name": "Debug executable 'kdash'" | Builds the kdash binary with cargo build --bin=kdash and launches it under lldb. | yes |  | tui | `{"tools": [{"name": "lldb", "at": ".vscode/launch.json:17"}, {"name": "cargo", "at": ".vscode/launch.json:22"}]}` |  | not measured |  |  |  |  |  |  |  | `{"tool": "vscode", "name": "Debug executable 'kdash'", "type": "lldb", "request": "launch", "cargo": {"args": ["build", "--bin=kdash", "--package=kdash"], "filter": {"name": "kdash", "kind": "bin"}}, "args": [], "cwd": "${workspaceFolder}"}` |
| debug | kdash |  | . |  | project | dichiarato | .vscode/launch.json:37 | "name": "Debug unit tests in executable 'kdash'" | Builds the unit tests with cargo test --no-run --bin=kdash and runs them under lldb. |  |  |  | `{"tools": [{"name": "lldb", "at": ".vscode/launch.json:35"}, {"name": "cargo", "at": ".vscode/launch.json:40"}]}` |  | not measured |  |  |  |  |  |  |  | `{"tool": "vscode", "name": "Debug unit tests in executable 'kdash'", "type": "lldb", "request": "launch", "cargo": {"args": ["test", "--no-run", "--bin=kdash", "--package=kdash"], "filter": {"name": "kdash", "kind": "bin"}}, "args": [], "cwd": "${workspaceFolder}"}` |
| debug | kdash | Terminal dashboard | . | cargo, run, --, -t, 100, -d=debug | project | dichiarato | CLAUDE.md:22 | cargo run -- -t 100 -d=debug | Runs kdash with a 100 ms tick and debug logging to ./kdash-debug-<timestamp>.log (src/main.rs:592). | yes |  | tui | `{"tools": [{"name": "cargo", "at": "CLAUDE.md:22"}]}` |  | not measured | yes |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | required | units | used_for | read_in | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| KUBECONFIG | Path list of kubeconfig files; when unset kube-rs reads the default ~/.kube/config. kdash only reads it. | no | no | kdash | starts, debug | src/network/mod.rs:302, src/network/mod.rs:390, src/event/events.rs:119 | src/network/mod.rs:314 |  |
| KDASH_CONFIG | Path of the KDash YAML configuration; default <config dir>/kdash/config.yaml. | no | no | kdash | starts, debug | src/config.rs:95 | src/config.rs:91 |  |
| HTTPS_PROXY | Proxy URL applied to the kube-rs client, matched case-insensitively. | no | no | kdash | starts, debug | src/network/mod.rs:381 |  |  |
| NAMESPACE | Fallback namespace for log streaming when the selected pod has none; default "default". | no | no | kdash | starts, debug | src/network/stream.rs:134, src/network/stream.rs:321, src/network/stream.rs:382 | src/network/stream.rs:134 |  |
| HOME | Home directory used to watch ~/.kube/config when KUBECONFIG is unset. | no | no | kdash | starts, debug | src/event/events.rs:128 |  |  |
| USERPROFILE | Windows home directory, the fallback of HOME for the kubeconfig watch path. | no | no | kdash | starts, debug | src/event/events.rs:128 |  |  |
| KDASH_GOLDEN | When set, the overview golden test rewrites test_data/ui-overview-test.txt instead of comparing. | no | no | kdash | tests | src/ui/mod.rs:514 |  | `[{"where": "script", "at": "Makefile:17", "how": "literal"}]` |
| TERM | Terminal type the UAT harness gives the spawned kdash, xterm-256color. | no | no | kdash | tests | scripts/uat/harness.py:126 |  | `[{"where": "script", "at": "scripts/uat/harness.py:126", "how": "literal"}]` |
| KDASH_VERSION | Release tag to install; empty means the latest release. | no | no | scripts | tests | scripts/install.sh:59, scripts/install.ps1:30 |  | `[{"where": "script", "at": "scripts/install.test.bats:163", "how": "literal"}]` |
| KDASH_INSTALL_DIR | Install directory of the binary; falls back to BIN_DIR, then $HOME/.local/bin. | no | no | scripts | tests | scripts/install.sh:60, scripts/install.ps1:31 | scripts/install.sh:60 | `[{"where": "script", "at": "scripts/install.test.bats:121", "how": "reference"}]` |
| BIN_DIR | Alternative name of the install directory, read when KDASH_INSTALL_DIR is unset. | no | no | scripts |  | scripts/install.sh:60 | scripts/install.sh:60 |  |
| KDASH_QUIET | Non-empty silences the installer's progress messages. | no | no | scripts | tests | scripts/install.sh:61, scripts/install.ps1:50 |  | `[{"where": "script", "at": "scripts/install.test.bats:122", "how": "literal"}]` |
| KDASH_BASE_URL | Base URL of release downloads, overridden by the tests; default GitHub Releases of kdash-rs/kdash. | no | no | scripts | tests | scripts/install.sh:54, scripts/install.ps1:43 | scripts/install.sh:54 | `[{"where": "script", "at": "scripts/install.test.bats:106", "how": "reference"}]` |
| KDASH_LATEST_URL | URL of the latest-release API, overridden by the tests; default the GitHub API. | no | no | scripts | tests | scripts/install.sh:55, scripts/install.ps1:44 | scripts/install.sh:55 | `[{"where": "script", "at": "scripts/install.test.bats:107", "how": "reference"}]` |
| CARGO_INCREMENTAL | Cargo incremental compilation switch: 0 for coverage and clippy, 1 for make run. | no | no | kdash | tests, starts | .github/workflows/ci.yml:72, .github/workflows/ci.yml:129, Makefile:26, Makefile:30 |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:72", "how": "literal"}, {"where": "ci", "at": ".github/workflows/ci.yml:129", "how": "literal"}, {"where": "script", "at": "Makefile:26", "how": "literal"}, {"where": "script", "at": "Makefile:30", "how": "literal"}]` |
| LLVM_PROFILE_FILE | Path pattern of the raw coverage profiles of the nightly run. | no | no | kdash | tests | .github/workflows/ci.yml:73 |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:73", "how": "literal"}]` |
| RUSTFLAGS | Compiler flags enabling coverage instrumentation and panic=abort for the nightly run. | no | no | kdash | tests | .github/workflows/ci.yml:74 |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:74", "how": "literal"}]` |
| RUSTDOCFLAGS | Rustdoc flags of the nightly coverage run. | no | no | kdash | tests | .github/workflows/ci.yml:75 |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:75", "how": "literal"}]` |
| RUST_BACKTRACE | Backtraces on panic in the release-matrix build and test jobs. | no | no | kdash | builds, tests | .github/workflows/cicd-test.yml:13, .github/workflows/cd.yml:39 |  | `[{"where": "ci", "at": ".github/workflows/cicd-test.yml:13", "how": "literal"}, {"where": "ci", "at": ".github/workflows/cd.yml:39", "how": "literal"}]` |
| DOCKER_BUILDKIT | Turns on BuildKit for make docker, needed by the cache mounts of Dockerfile:22. | no | no | kdash | builds | Makefile:42 |  | `[{"where": "script", "at": "Makefile:42", "how": "literal"}]` |
| VERSION | Tag given to a manual run of the release workflow. | no | no | kdash | release | .github/workflows/cd.yml:25 |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:20", "how": "reference"}]` |
| RELEASE_VERSION | Release tag used to name archives, render the package manifests and tag the Docker image. | no | no | kdash, deployment | release | .github/workflows/cd.yml:86, .github/workflows/cd.yml:224, .github/workflows/cd.yml:335, .github/workflows/publish-homebrew-manual.yml:63 |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:83", "how": "variable"}, {"where": "ci", "at": ".github/workflows/cd.yml:411", "how": "reference"}, {"where": "ci", "at": ".github/workflows/publish-aur-manual.yml:52", "how": "reference"}]` |
| RELEASE_NAME | Archive base name per target in the release build. | no | no | kdash | release | .github/workflows/cd.yml:158 |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:132", "how": "variable"}, {"where": "ci", "at": ".github/workflows/cicd-test.yml:94", "how": "variable"}]` |
| MACOS_SHA | SHA-256 of the macOS x86_64 archive for the Homebrew formula. | no | no | deployment | release | .github/workflows/cd.yml:216, .github/workflows/cd.yml:224 |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:206", "how": "variable"}, {"where": "ci", "at": ".github/workflows/publish-homebrew-manual.yml:57", "how": "variable"}]` |
| MACOS_SHA_ARM | SHA-256 of the macOS arm64 archive for the Homebrew formula. | no | no | deployment | release | .github/workflows/cd.yml:217, .github/workflows/cd.yml:224 |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:208", "how": "variable"}, {"where": "ci", "at": ".github/workflows/publish-homebrew-manual.yml:58", "how": "variable"}]` |
| LINUX_SHA | SHA-256 of the Linux archive for the Homebrew formula. | no | no | deployment | release | .github/workflows/cd.yml:218, .github/workflows/cd.yml:224 |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:210", "how": "variable"}, {"where": "ci", "at": ".github/workflows/publish-homebrew-manual.yml:59", "how": "variable"}]` |
| WINDOWS_SHA | SHA-256 of the Windows archive for the Chocolatey and Scoop manifests. | no | no | deployment | release | .github/workflows/cd.yml:269, .github/workflows/cd.yml:275, .github/workflows/cd.yml:294 |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:263", "how": "variable"}, {"where": "ci", "at": ".github/workflows/publish-windows-packages-manual.yml:54", "how": "variable"}]` |
| SHA_X86 | SHA-256 of the x86_64 archive for the kdash-bin PKGBUILD in the manual AUR workflow. | no | no | deployment | release | .github/workflows/publish-aur-manual.yml:178 |  | `[{"where": "ci", "at": ".github/workflows/publish-aur-manual.yml:168", "how": "reference"}]` |
| SHA_ARM | SHA-256 of the aarch64 archive for the kdash-bin PKGBUILD in the manual AUR workflow. | no | no | deployment | release | .github/workflows/publish-aur-manual.yml:179 |  | `[{"where": "ci", "at": ".github/workflows/publish-aur-manual.yml:169", "how": "reference"}]` |
| RELEASE_TAG | Tag stamped into the install scripts mirrored to the website. | no | no | scripts | release | .github/workflows/cd.yml:669 |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:645", "how": "reference"}, {"where": "ci", "at": ".github/workflows/publish-site-manual.yml:33", "how": "reference"}]` |
| SCRIPT_REF | Git ref of the install scripts copied by the manual website workflow. | no | no | scripts | release | .github/workflows/publish-site-manual.yml:58 |  | `[{"where": "ci", "at": ".github/workflows/publish-site-manual.yml:34", "how": "reference"}]` |
| GH_TOKEN | Workflow token given to the gh CLI by the manual publish workflows. | yes | yes | scripts, deployment | release | .github/workflows/publish-install-scripts-manual.yml:40, .github/workflows/publish-install-scripts-manual.yml:50, .github/workflows/publish-aur-manual.yml:150, .github/workflows/publish-homebrew-manual.yml:44, .github/workflows/publish-windows-packages-manual.yml:44 |  | `[{"where": "ci", "at": ".github/workflows/publish-install-scripts-manual.yml:40", "how": "secret"}, {"where": "ci", "at": ".github/workflows/publish-aur-manual.yml:150", "how": "secret"}]` |
| KUBECTL_VERSION | Build argument choosing the kubectl release bundled in the image. | no | no | kdash | builds | Dockerfile:40 | Dockerfile:32 | `[{"where": "dockerfile", "at": "Dockerfile:32", "how": "literal"}]` |
| GITHUB_TOKEN | Token of the workflow run, for the Coveralls upload and the GitHub release. | yes | yes | kdash | tests, release | .github/workflows/ci.yml:92, .github/workflows/cd.yml:161, .github/workflows/cd.yml:380, .github/workflows/publish-aur-manual.yml:150, .github/workflows/publish-homebrew-manual.yml:44, .github/workflows/publish-install-scripts-manual.yml:40, .github/workflows/publish-install-scripts-manual.yml:50, .github/workflows/publish-windows-packages-manual.yml:44 |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:92", "how": "secret"}, {"where": "ci", "at": ".github/workflows/cd.yml:161", "how": "secret"}]` |
| KDASH_RS_GITHUB_TOKEN | Token that pushes the rendered Homebrew, Chocolatey and Scoop manifests and the website mirror. | yes | yes | deployment | release | .github/workflows/cd.yml:229, .github/workflows/cd.yml:281, .github/workflows/cd.yml:299, .github/workflows/cd.yml:661, .github/workflows/publish-homebrew-manual.yml:67, .github/workflows/publish-site-manual.yml:50, .github/workflows/publish-windows-packages-manual.yml:63, .github/workflows/publish-windows-packages-manual.yml:79 |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:229", "how": "secret"}]` |
| DOCKER_USERNAME | Docker Hub user for the image push. | yes | yes | kdash | release | .github/workflows/cd.yml:330 |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:330", "how": "secret"}]` |
| DOCKER_PASSWORD | Docker Hub credential for the image push. | yes | yes | kdash | release | .github/workflows/cd.yml:331 |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:331", "how": "secret"}]` |
| CARGO_API_KEY | crates.io token of the cargo publish step. | yes | yes | kdash | release | .github/workflows/cd.yml:354, .github/workflows/cicd-test.yml:131 |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:354", "how": "secret"}]` |
| AUR_SSH_KEY | SSH key that pushes the PKGBUILD files to the AUR. | yes | yes | deployment | release | .github/workflows/cd.yml:443, .github/workflows/cd.yml:602, .github/workflows/publish-aur-manual.yml:92, .github/workflows/publish-aur-manual.yml:193, .github/workflows/publish-aur-manual.yml:255 |  | `[{"where": "ci", "at": ".github/workflows/cd.yml:443", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Root documentation and legal files (README.md, CHANGELOG.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md, SECURITY.md, CLAUDE.md, AGENTS.md, LICENSE, .gitignore), artwork/ and screenshots/ | Documentation, notices and images, covered by the root node only. |
| test_data/ Kubernetes manifests and the golden UI fixture | Test fixtures read by unit tests (src/app/mod.rs:1684, src/ui/mod.rs:494) and manual UAT setups, not a runtime part. |
| metrics-server is not a separate node | kdash reaches metrics.k8s.io through the same kube-rs client (src/app/metrics.rs:50); it is folded into the Kubernetes node. |
| In-cluster service-account configuration | When no kubeconfig is found and no context is given, kube::Config::incluster() is used (src/network/mod.rs:351); no file of the checkout is read for it, so it has no node. |

### Of the graph

| what | class |
| --- | --- |
| routes is empty: kdash is a ratatui terminal dashboard that is an HTTP client of the Kubernetes API, with no server | no_http_routes |
| About sixty keybinding handlers in src/handlers/mod.rs (per active block and route) and the action menu of src/app/actions.rs are not enumerated one by one as entry points | large_action_catalog |
| Custom resource kinds of the Dynamic menu are discovered at runtime from the cluster's API groups (src/network/mod.rs:912) and listed through the dynamic API | dynamic_dispatch |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| kdash | kdash has no sign-in of its own | It uses the cluster credentials of the kubeconfig context (src/network/mod.rs:359); there is no account, form or token of the application. | no_login |
| kdash | Running kdash needs a reachable Kubernetes cluster and a kubeconfig with credentials for it | Every view lists resources through kube-rs from the kubeconfig (src/network/mod.rs:389); describe, exec, edit and port-forward also need kubectl on PATH (CONTRIBUTING.md:9). The repository ships no cluster setup besides demo manifests under test_data/. | external_account_required |
| kdash | test_data/secrets.yaml:7 and test_data/secrets.yaml:24 hold literal service-account token values | Test fixtures of Kubernetes Secret objects with committed token data; neither line is a reference nor empty. Values not copied. | secret_in_source |
| kdash | Lint, format, unsafe audit and release commands: cargo clippy (Makefile:30, .github/workflows/ci.yml:127), cargo fmt (Makefile:38, .github/workflows/ci.yml:110, .cargo-husky/hooks/pre-commit:8), cargo fix (Makefile:34), cargo geiger (Makefile:50), release and delete-tag (Makefile:54, Makefile:58), cargo publish, the Docker Hub push and the GitHub release (.github/workflows/cd.yml), the cargo clean -p kdash layer step (Dockerfile:20) and the kdash -h smoke check of the image (Dockerfile:44) | Not tests, starts, builds, prepares or debug. | other_kind |
| scripts | shellcheck scripts/install.sh (.github/workflows/ci.yml:140), the upload of install scripts to the release (.github/workflows/cd.yml:356) and the end-user installer itself, documented as curl -fsSL .../scripts/install.sh \| sh (scripts/install.sh:6); the documented recording helpers python3 scripts/uat/speed_cast.py (scripts/uat/README.md:98), python3 scripts/uat/cast_frame.py (scripts/uat/README.md:127), agg (scripts/uat/README.md:102) and the demo clean-up kubectl delete -f test_data/gauge-demo.yaml (scripts/uat/README.md:104) | Lint, release, installation of a released binary and rendering of screenshots and casts, not a start, test, build, prepare or debug of the module. | other_kind |
| scripts | scripts/ has nothing to start | Install scripts that download a released binary, their bats tests and the UAT harness, which is a test of the kdash binary. | not_started |
| deployment | The Homebrew, Chocolatey, Scoop and AUR packagers run only in release jobs (.github/workflows/cd.yml:224, .github/workflows/cd.yml:275, .github/workflows/cd.yml:294, .github/workflows/publish-aur-manual.yml:174) | Release packaging, not a build or start of the project. | other_kind |
| deployment | deployment/ has nothing to start | Python packagers that render package manifests from templates, run by release workflows. | not_started |
| deployment | No debug configuration for the packagers | .vscode/launch.json only targets the kdash binary. | no_debug |
| scripts | No debug configuration for the install scripts or the UAT harness | .vscode/launch.json only targets the kdash binary. | no_debug |
| deployment | The Homebrew tap, Chocolatey, Scoop bucket, AUR and website repositories that receive the rendered manifests | Cloned and pushed by .github/workflows/cd.yml with KDASH_RS_GITHUB_TOKEN and AUR_SSH_KEY; their contents are not in this checkout. | outside_repository |
