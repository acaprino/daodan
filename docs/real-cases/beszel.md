# Beszel (`beszel`)

Written by `python tests/references/case_pages.py` from the references in `examples/beszel/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/henrygd/beszel |
| commit | 4c8b62b42ead4f6440a16eaca4c0d97d13ebf0a2 |
| licence | MIT |
| why | Go PocketBase monitoring hub, cross-platform Go monitoring agent daemon (SSH and WebSocket transport, Docker/Podman, SMART, ZFS, Proxmox VE, network monitors, and Windows .NET LibreHardwareMonitor helper), embedded React/Vite/Tailwind/Lingui SPA, and Kubernetes Helm charts. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 91 |
| flows | 31 |
| flow steps | 199 |
| modules | 5 |
| entry points | 61 |
| routes joined to callers | 23 |
| external calls | 11 |
| stores | 22 |
| declared commands | 41 |
| proposed commands | 2 |
| environment variables | 89 |
| of which secret | 10 |
| logins | 7 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Beszel | altro |  |  |  | Lightweight server monitoring platform: a PocketBase hub with an embedded React dashboard collects metrics, container, systemd, SMART, ZFS, Proxmox and network-probe data from agents running on monitored machines and sends alerts. | agent, internal, supplemental, beszel.go, go.mod, Makefile, .github, .goreleaser.yml, i18n.yml | `[{"at": "go.mod:1", "has": "module github.com/henrygd/beszel"}, {"at": "beszel.go:11", "has": "AppName = \"beszel\""}]` |  |  |  |  |  |
| Hub | servizio o API |  | Beszel |  | PocketBase application (beszel binary, default port 8090) that stores systems and metrics in SQLite, serves the dashboard and the /api/beszel routes, polls agents and runs alerts and scheduled jobs. | internal/cmd/hub, internal/hub/hub.go, internal/hub/update.go, internal/hub/utils, internal/hub/expirymap, internal/tests | `[{"at": "internal/cmd/hub/hub.go:43", "has": "hub.NewHub(baseApp)"}, {"at": "internal/hub/hub.go:128", "has": "pb.Start()"}]` |  |  |  |  |  |
| Web dashboard | applicazione |  | Beszel | Browser | React and Vite single-page dashboard built into internal/site/dist and embedded in the hub binary; talks to the hub through the PocketBase JavaScript SDK. | internal/site | `[{"at": "internal/site/package.json:2", "has": "\"name\": \"beszel\""}, {"at": "internal/site/embed.go:9", "has": "//go:embed all:dist"}]` |  |  |  |  |  |
| Agent | servizio o API |  | Beszel | Monitored machine | beszel-agent daemon on each monitored machine: an SSH server the hub dials and a WebSocket client that connects to the hub, answering CBOR requests with host, container, GPU, sensor, disk and service data. | agent, internal/cmd/agent | `[{"at": "internal/cmd/agent/agent.go:241", "has": "agent.NewAgent()"}, {"at": "agent/agent.go:69", "has": "func NewAgent("}]` |  |  |  |  |  |
| Shared protocol and data types | altro |  | Beszel |  | Request actions, CBOR message shapes and entity structs (system, container, systemd, SMART, ZFS, Proxmox, monitor) shared by hub and agent, plus version gates for agent features. | internal/common, internal/entities, beszel.go | `[{"at": "internal/common/common-ws.go:14", "has": "GetData WebSocketAction = iota"}, {"at": "beszel.go:15", "has": "MinVersionCbor"}]` |  |  |  |  |  |
| GitHub self-updater | funzionalità |  | Beszel |  | Shared updater used by `beszel update` and `beszel-agent update`: reads the latest GitHub release (or the gh.beszel.dev mirror), downloads and verifies the archive and replaces the running binary. | internal/ghupdate, agent/update.go | `[{"at": "internal/ghupdate/ghupdate.go:404", "has": "https://api.github.com/repos/%s/%s/releases/latest"}, {"at": "internal/ghupdate/ghupdate.go:167", "has": "downloadFile("}]` |  |  |  |  |  |
| Release and packaging | altro |  | Beszel |  | GoReleaser builds of the hub and agent binaries, Debian package, Scoop, Homebrew and WinGet manifests, the six Dockerfiles, install scripts and example Docker Compose files. | .goreleaser.yml, internal/dockerfile_hub, internal/dockerfile_agent, internal/dockerfile_agent_alpine, internal/dockerfile_agent_intel, internal/dockerfile_agent_nvidia, internal/dockerfile_agent_nvidia_slim, supplemental/debian, supplemental/scripts, supplemental/docker, Makefile | `[{"at": ".goreleaser.yml:13", "has": "main: internal/cmd/hub/hub.go"}, {"at": "internal/dockerfile_hub:23", "has": "./internal/cmd/hub"}]` |  |  |  |  |  |
| Helm charts | altro |  | Beszel |  | Kubernetes Helm charts beszel-hub and beszel-agent, linted, packaged and pushed to an OCI registry by CI. | supplemental/helm/beszel-agent, supplemental/helm/beszel-hub | `[{"at": "supplemental/helm/beszel-hub/Chart.yaml:4", "has": "name: beszel-hub"}, {"at": "supplemental/helm/beszel-agent/Chart.yaml:4", "has": "name: beszel-agent"}]` |  |  |  |  |  |
| Repository automation | altro |  | Beszel |  | GitHub Actions workflows for tagged releases, Docker images, Helm charts, govulncheck, chart version bumps and stale issues, plus Dependabot and issue templates. | .github | `[{"at": ".github/workflows/release.yml:45", "has": "goreleaser/goreleaser-action@v7"}, {"at": ".github/workflows/vulncheck.yml:28", "has": "govulncheck -show verbose ./..."}]` |  |  |  |  |  |
| Collection API | servizio o API |  | Hub |  | PocketBase REST and realtime endpoints over the collections, with list, view, create, update and delete rules set by Beszel so users only see systems they belong to. | internal/hub/collections.go | `[{"at": "internal/hub/collections.go:74", "has": "applyCollectionRules(app, []string{\"systems\"}"}, {"at": "internal/hub/collections.go:136", "has": "applyCollectionRules(app, []string{\"alerts\"}"}]` |  |  |  |  |  |
| Beszel API routes | servizio o API |  | Hub |  | Custom /api/beszel routes: first-user creation, info and update check, notification and heartbeat tests, YAML config, universal token, API keys, user alerts, SMART and ZFS refresh, systemd, package updates, Proxmox guest and container logs and details. | internal/hub/api.go, internal/hub/api_keys.go | `[{"at": "internal/hub/api.go:176", "has": "se.Router.Group(\"/api/beszel\")"}, {"at": "internal/hub/api.go:177", "has": "apis.RequireAuth()"}]` |  |  |  |  |  |
| Authentication and users | autenticazione |  | Hub |  | PocketBase users auth collection with password, OTP/MFA and OAuth2 settings from environment variables, user roles (admin, user, readonly), first-user creation, auto-login and trusted auth header middleware. | internal/users, internal/hub/collections.go::setCollectionAuthSettings, internal/hub/api.go::registerMiddlewares | `[{"at": "internal/users/users.go:90", "has": "func (um *UserManager) CreateFirstUser"}, {"at": "internal/hub/collections.go:28", "has": "DISABLE_PASSWORD_AUTH"}]` |  |  |  |  |  |
| Agent connection gateway | gateway |  | Hub |  | Hub side of the agent link: the /api/beszel/agent-connect WebSocket endpoint with token and fingerprint verification, an optional separate listener, and the SSH and WebSocket transports that send CBOR requests. | internal/hub/agent_connect.go, internal/hub/agent_server.go, internal/hub/ws, internal/hub/transport | `[{"at": "internal/hub/agent_server.go:18", "has": "\"/api/beszel/agent-connect\""}, {"at": "internal/hub/transport/ssh.go:209", "has": "ssh.NewClientConn"}]` |  |  |  |  |  |
| System updater | lavoro a orario |  | Hub |  | System manager that keeps one updater per system: every interval it fetches data from the agent over WebSocket or SSH, writes stats and detail records, sets the system status and triggers alert checks. | internal/hub/systems/system.go, internal/hub/systems/system_manager.go, internal/hub/systems/system_smart.go, internal/hub/systems/system_zfs.go, internal/hub/systems/system_proxmox.go, internal/hub/systems/systems_production.go, internal/hub/systems/network_monitors.go | `[{"at": "internal/hub/systems/system.go:139", "has": "time.NewTicker"}, {"at": "internal/hub/systems/system_manager.go:297", "has": "sm.updaters.Go(sys.StartUpdater)"}]` |  |  |  |  |  |
| Realtime metrics broadcaster | funzionalità |  | Hub |  | Worker that, while a dashboard client subscribes to rt_metrics, fetches fresh data from the agent every second and pushes it to the subscribed realtime clients. | internal/hub/systems/system_realtime.go | `[{"at": "internal/hub/systems/system_realtime.go:167", "has": "fetchDataFromAgent(common.DataRequestOptions{CacheTimeMs: 1000})"}, {"at": "internal/hub/systems/system_realtime.go:268", "has": "client.Send(message)"}]` |  |  |  |  |  |
| Alert engine | funzionalità |  | Hub |  | Alert manager evaluating status, threshold, container, systemd, SMART, ZFS and network monitor alerts, honouring quiet hours, recording alert history and sending email or Shoutrrr notifications. | internal/alerts | `[{"at": "internal/alerts/alerts.go:215", "has": "func (am *AlertManager) SendAlert"}, {"at": "internal/alerts/alerts.go:252", "has": "send = shoutrrr.Send"}]` |  |  |  |  |  |
| Record rollup and cleanup jobs | lavoro a orario |  | Hub |  | PocketBase cron jobs: every 10 minutes averaged longer-period stats records are created, and every hour at minute 8 old stats, containers, systemd services, Proxmox guests, quiet hours and alert history are deleted. | internal/records, internal/hub/hub.go::registerCronJobs | `[{"at": "internal/hub/hub.go:154", "has": "\"delete old records\", \"8 * * * *\""}, {"at": "internal/hub/hub.go:156", "has": "\"create longer records\", \"*/10 * * * *\""}]` |  |  |  |  |  |
| Heartbeat sender | lavoro a orario |  | Hub |  | Optional loop, enabled by HEARTBEAT_URL, that periodically sends a ping with a summary of systems by status to an external monitoring endpoint. | internal/hub/heartbeat | `[{"at": "internal/hub/heartbeat/heartbeat.go:80", "has": "getEnv(\"HEARTBEAT_URL\")"}, {"at": "internal/hub/heartbeat/heartbeat.go:180", "has": "hb.client.Do(req)"}]` |  |  |  |  |  |
| MCP server | servizio o API |  | Hub |  | Model Context Protocol endpoint at /mcp, enabled by the MCP setting and authenticated with an API key, exposing read-only tools over systems, stats, containers, alerts, services, disk health and monitors. | internal/hub/mcp | `[{"at": "internal/hub/mcp/mcp.go:59", "has": "se.Router.Route(method, \"/mcp\", mcpHandler)"}, {"at": "internal/hub/mcp/tools.go:37", "has": "Name: \"list_systems\""}]` |  |  |  |  |  |
| YAML config sync | funzionalità |  | Hub |  | Synchronises systems and their fingerprint tokens with config.yml in the data directory at startup, and generates that YAML for the settings page. | internal/hub/config | `[{"at": "internal/hub/config/config.go:34", "has": "\"config.yml\""}, {"at": "internal/hub/config/config.go:135", "has": "h.Save(newSystem)"}]` |  |  |  |  |  |
| Email templates | funzionalità |  | Hub |  | HTML templates that render alert emails and restyle PocketBase auth emails (verification, password reset, email change, OTP, login alert). | internal/email | `[{"at": "internal/email/email.go:82", "has": "func BindAuthEmails"}, {"at": "internal/alerts/alerts.go:277", "has": "email.RenderAlert"}]` |  |  |  |  |  |
| Web UI server | gateway |  | Hub |  | Serves the embedded dashboard build with injected public settings in production, or proxies to the Vite dev server on localhost:5173 when built with the development tag. | internal/hub/server.go, internal/hub/server_production.go, internal/hub/server_development.go | `[{"at": "internal/hub/server_production.go:28", "has": "se.Router.GET(\"/{path...}\""}, {"at": "internal/hub/server_development.go:51", "has": "\"localhost:5173\""}]` |  |  |  |  |  |
| Network monitor manager | funzionalità |  | Hub |  | Record hooks on network_monitors that validate monitors and push created, changed or deleted monitor configurations to the agent of their system. | internal/hub/network_monitors.go | `[{"at": "internal/hub/network_monitors.go:60", "has": "OnRecordAfterCreateSuccess(\"network_monitors\")"}, {"at": "internal/hub/systems/network_monitors.go:43", "has": "sys.syncNetworkMonitors(monitor.SyncRequest{"}]` |  |  |  |  |  |
| Hub data directory | filesystem |  | Hub |  | beszel_data directory holding the SQLite database files, the hub ed25519 SSH private key and the optional config.yml. | internal/hub/hub.go::GetSSHKey, internal/hub/config/config.go::SyncSystems | `[{"at": "internal/hub/hub.go:174", "has": "\"id_ed25519\""}, {"at": "internal/cmd/hub/hub.go:54", "has": "beszel.AppName + \"_data\""}]` |  |  |  |  |  |
| Hub database | database |  | Hub |  | SQLite database managed by PocketBase in the data directory, with collections created by the migration snapshot and later migrations, and initial settings and optional admin user from USER_EMAIL. | internal/migrations | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:645", "has": "\"name\": \"systems\""}, {"at": "internal/migrations/initial-settings.go:30", "has": "GetEnv(\"USER_EMAIL\")"}]` |  |  |  |  |  |
| System | entità |  | Hub database |  | Monitored system: name, host, port, status (pending, up, down, paused), owning users and latest info summary. | store:sqlite/systems | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:645", "has": "\"name\": \"systems\""}]` |  |  |  |  |  |
| System stats | entità |  | Hub database |  | Time series of per-system CPU, memory, disk, network, GPU and sensor statistics at 1-minute and longer rolled-up periods. | store:sqlite/system_stats | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:482", "has": "\"name\": \"system_stats\""}]` |  |  |  |  |  |
| Container | entità |  | Hub database |  | Latest snapshot of each Docker or Podman container on a system: name, image, ports, status, health, usage and update availability. | store:sqlite/containers | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:915", "has": "\"name\": \"containers\""}]` |  |  |  |  |  |
| Container stats | entità |  | Hub database |  | Time series of container CPU, memory and network usage per system. | store:sqlite/container_stats | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:310", "has": "\"name\": \"container_stats\""}]` |  |  |  |  |  |
| Alert | entità |  | Hub database |  | Per-user alert rule on a system: metric name, threshold value, duration in minutes and triggered flag. | store:sqlite/alerts | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:19", "has": "\"name\": \"alerts\""}]` |  |  |  |  |  |
| Alert history | entità |  | Hub database |  | Record of each triggered alert with its value and resolution time, shown in the alert history settings. | store:sqlite/alerts_history | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:178", "has": "\"name\": \"alerts_history\""}]` |  |  |  |  |  |
| User | entità |  | Hub database |  | PocketBase auth record of a dashboard user with email, password hash, verified flag and role. | store:sqlite/users | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:776", "has": "\"name\": \"users\""}]` |  |  |  |  |  |
| User settings | entità |  | Hub database |  | Per-user settings JSON: chart and layout preferences, notification emails and Shoutrrr webhook URLs. | store:sqlite/user_settings | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:572", "has": "\"name\": \"user_settings\""}]` |  |  |  |  |  |
| Quiet hours window | entità |  | Hub database |  | One-time or daily window, global or per system, during which a user's alert notifications are silenced. | store:sqlite/quiet_hours | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:1306", "has": "\"name\": \"quiet_hours\""}]` |  |  |  |  |  |
| Agent fingerprint | entità |  | Hub database |  | Per-system token and agent fingerprint pair used to authenticate WebSocket agent connections. | store:sqlite/fingerprints | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:400", "has": "\"name\": \"fingerprints\""}]` |  |  |  |  |  |
| Universal token | entità |  | Hub database |  | Permanent per-user universal token that lets new agents register themselves and create a system on first connection. | store:sqlite/universal_tokens | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:1747", "has": "\"name\": \"universal_tokens\""}]` |  |  |  |  |  |
| SMART device | entità |  | Hub database |  | S.M.A.R.T. health record of a disk on a system: model, serial, state, temperature and attributes. | store:sqlite/smart_devices | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:1501", "has": "\"name\": \"smart_devices\""}]` |  |  |  |  |  |
| ZFS pool | entità |  | Hub database |  | Detail and health of a ZFS pool on a system. | store:sqlite/zfs_pools | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:1941", "has": "\"name\": \"zfs_pools\""}]` |  |  |  |  |  |
| systemd service | entità |  | Hub database |  | Latest state, CPU and memory of each systemd service on a system. | store:sqlite/systemd_services | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:1213", "has": "\"name\": \"systemd_services\""}]` |  |  |  |  |  |
| System details | entità |  | Hub database |  | Static details of a system: OS, kernel, CPU model and cores, memory, sockets and similar. | store:sqlite/system_details | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:1678", "has": "\"name\": \"system_details\""}]` |  |  |  |  |  |
| Network monitor | entità |  | Hub database |  | ICMP, TCP, HTTP or DNS probe configured on a system, with its last latency, loss, status and certificate result. | store:sqlite/network_monitors | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:2141", "has": "\"name\": \"network_monitors\""}]` |  |  |  |  |  |
| Network monitor stats | entità |  | Hub database |  | Time series of latency and loss per network monitor. | store:sqlite/network_monitor_stats | `[{"at": "internal/migrations/0_collections_snapshot_0_20_0.go:2298", "has": "\"name\": \"network_monitor_stats\""}]` |  |  |  |  |  |
| Proxmox guest | entità |  | Hub database |  | Latest snapshot of every virtual machine or container guest on a system's Proxmox node. | store:sqlite/pve_guests | `[{"at": "internal/migrations/1795826022_proxmox.go:43", "has": "core.NewBaseCollection(\"pve_guests\")"}]` |  |  |  |  |  |
| Proxmox stats | entità |  | Hub database |  | Time series of running Proxmox guest statistics, rolled up like container stats. | store:sqlite/pve_stats | `[{"at": "internal/migrations/1795826022_proxmox.go:30", "has": "core.NewBaseCollection(\"pve_stats\")"}]` |  |  |  |  |  |
| Dashboard data client | funzionalità |  | Web dashboard |  | PocketBase SDK client and nanostores that load and subscribe to systems and alerts, read and save user settings, and fetch hub info and update notices. | internal/site/src/main.tsx, internal/site/src/lib/api.ts, internal/site/src/lib/systemsManager.ts, internal/site/src/lib/stores.ts, internal/site/src/lib/alerts.ts, internal/site/src/lib/use-network-monitors.ts | `[{"at": "internal/site/src/lib/systemsManager.ts:15", "has": "pb.collection<SystemRecord>(\"systems\")"}, {"at": "internal/site/src/main.tsx:48", "has": "\"/api/beszel/info\""}]` |  |  |  |  |  |
| Login screen | schermata |  | Web dashboard |  | Sign-in and first-run account creation form with password, OAuth2 provider buttons and MFA hand-off. | internal/site/src/components/login/login.tsx, internal/site/src/components/login/auth-form.tsx, internal/site/src/components/login/load-login.ts | `[{"at": "internal/site/src/components/login/auth-form.tsx:108", "has": "\"/api/beszel/create-user\""}, {"at": "internal/site/src/components/login/load-login.ts:34", "has": "listAuthMethods"}]` |  |  |  |  |  |
| Password reset request screen | schermata |  | Web dashboard |  | Form at /forgot-password that asks PocketBase to email a password reset link. | internal/site/src/components/login/forgot-pass-form.tsx | `[{"at": "internal/site/src/components/login/forgot-pass-form.tsx:31", "has": "requestPasswordReset(email)"}]` |  |  |  |  |  |
| One-time password screen | schermata |  | Web dashboard |  | Forms at /request-otp and in the MFA step that request a one-time password and sign in with it. | internal/site/src/components/login/otp-forms.tsx, internal/site/src/components/ui/otp.tsx | `[{"at": "internal/site/src/components/login/otp-forms.tsx:19", "has": "authWithOTP(otpId, value, { mfaId })"}]` |  |  |  |  |  |
| All systems screen | schermata |  | Web dashboard |  | Home page at / with the table or grid of all systems, their status and current usage, and active alerts. | internal/site/src/components/routes/home.tsx, internal/site/src/components/systems-table, internal/site/src/components/active-alerts.tsx | `[{"at": "internal/site/src/components/router.tsx:4", "has": "home: \"/\""}, {"at": "internal/site/src/components/systems-table/systems-table.tsx:65", "has": "useStore($systems)"}]` |  |  |  |  |  |
| System detail screen | schermata |  | Web dashboard |  | Page at /system/:id with charts over a chosen period, realtime metrics, info bar and tables of disks, storage pools, package updates and services. | internal/site/src/components/routes/system.tsx, internal/site/src/components/routes/system, internal/site/src/components/charts | `[{"at": "internal/site/src/components/router.tsx:9", "has": "system: `/system/:id`"}, {"at": "internal/site/src/components/routes/system/use-system-data.ts:270", "has": "\"system_stats\""}]` |  |  |  |  |  |
| systemd services table | schermata |  | System detail screen |  | Table of a system's systemd services with a sheet showing service details and journal logs. | internal/site/src/components/systemd-table | `[{"at": "internal/site/src/components/systemd-table/systemd-table.tsx:77", "has": "\"systemd_services\""}, {"at": "internal/site/src/components/systemd-table/systemd-table.tsx:40", "has": "\"/api/beszel/systemd/logs\""}]` |  |  |  |  |  |
| Containers screen | schermata |  | Web dashboard |  | Page at /containers listing containers of all systems, with a sheet that loads container logs and inspect details. | internal/site/src/components/routes/containers.tsx, internal/site/src/components/containers-table, internal/site/src/components/logs-display.tsx | `[{"at": "internal/site/src/components/router.tsx:5", "has": "containers: \"/containers\""}, {"at": "internal/site/src/components/containers-table/containers-table.tsx:273", "has": "\"/api/beszel/containers/logs\""}]` |  |  |  |  |  |
| Proxmox screen | schermata |  | Web dashboard |  | Page at /proxmox listing Proxmox guests with a sheet that loads guest details. | internal/site/src/components/routes/proxmox.tsx, internal/site/src/components/proxmox-table | `[{"at": "internal/site/src/components/router.tsx:6", "has": "proxmox: \"/proxmox\""}, {"at": "internal/site/src/components/proxmox-table/guest-sheet.tsx:67", "has": "\"/api/beszel/proxmox/guest\""}]` |  |  |  |  |  |
| S.M.A.R.T. screen | schermata |  | Web dashboard |  | Page at /smart showing the disk health table of all systems with refresh and delete actions. | internal/site/src/components/routes/smart.tsx | `[{"at": "internal/site/src/components/router.tsx:7", "has": "smart: \"/smart\""}, {"at": "internal/site/src/components/routes/smart.tsx:12", "has": "<SmartTable />"}]` |  |  |  |  |  |
| Network monitors screen | schermata |  | Web dashboard |  | Page at /monitors listing network monitors with a dialog to create, edit, pause and delete them. | internal/site/src/components/routes/monitors.tsx, internal/site/src/components/network-monitors-table | `[{"at": "internal/site/src/components/router.tsx:8", "has": "monitors: \"/monitors\""}, {"at": "internal/site/src/components/network-monitors-table/monitor-dialog.tsx:845", "has": "pb.collection(\"network_monitors\").create"}]` |  |  |  |  |  |
| Add system dialog | schermata |  | Web dashboard |  | Dialog to add or edit a system (name, host or socket, port, token) with ready install commands for the agent. | internal/site/src/components/add-system.tsx, internal/site/src/components/install-dropdowns.tsx | `[{"at": "internal/site/src/components/add-system.tsx:104", "has": "pb.collection(\"systems\").create"}]` |  |  |  |  |  |
| Alert settings sheet | schermata |  | Web dashboard |  | Sheet opened from a system's bell button to enable alerts and set thresholds and durations for one or all systems. | internal/site/src/components/alerts/alerts-sheet.tsx, internal/site/src/components/alerts/alert-button.tsx | `[{"at": "internal/site/src/components/alerts/alerts-sheet.tsx:25", "has": "\"/api/beszel/user-alerts\""}]` |  |  |  |  |  |
| Settings screen | schermata |  | Web dashboard |  | Page at /settings/:name with a sidebar of General, Notifications, Tokens & Fingerprints, API Keys, Alert History, Heartbeat and YAML Config sections. | internal/site/src/components/routes/settings/layout.tsx, internal/site/src/components/routes/settings/sidebar-nav.tsx, internal/site/src/components/routes/settings/general.tsx | `[{"at": "internal/site/src/components/router.tsx:10", "has": "settings: `/settings/:name?`"}, {"at": "internal/site/src/components/routes/settings/layout.tsx:40", "has": "export async function saveSettings"}]` |  |  |  |  |  |
| Notifications settings | schermata |  | Settings screen |  | Section to set notification emails and Shoutrrr URLs, test a URL and manage quiet hours. | internal/site/src/components/routes/settings/notifications.tsx, internal/site/src/components/routes/settings/quiet-hours.tsx | `[{"at": "internal/site/src/components/routes/settings/notifications.tsx:193", "has": "\"/api/beszel/test-notification\""}, {"at": "internal/site/src/components/routes/settings/quiet-hours.tsx:377", "has": "pb.collection(\"quiet_hours\").create(data)"}]` |  |  |  |  |  |
| Tokens and fingerprints settings | schermata |  | Settings screen |  | Section to enable the universal token and to view, rotate or delete per-system tokens and agent fingerprints. | internal/site/src/components/routes/settings/tokens-fingerprints.tsx, internal/site/src/components/token-value.tsx | `[{"at": "internal/site/src/components/routes/settings/tokens-fingerprints.tsx:147", "has": "/api/beszel/universal-token"}]` |  |  |  |  |  |
| API keys settings | schermata |  | Settings screen |  | Section to create an API key with an expiry and to revoke all API keys. | internal/site/src/components/routes/settings/api-keys.tsx | `[{"at": "internal/site/src/components/routes/settings/api-keys.tsx:75", "has": "\"/api/beszel/api-keys\""}]` |  |  |  |  |  |
| Alert history settings | schermata |  | Settings screen |  | Section listing past alerts with a realtime subscription to alerts_history. | internal/site/src/components/routes/settings/alerts-history-data-table.tsx, internal/site/src/components/alerts-history-columns.tsx | `[{"at": "internal/site/src/components/routes/settings/alerts-history-data-table.tsx:79", "has": "pb.collection(\"alerts_history\").subscribe("}]` |  |  |  |  |  |
| Heartbeat settings | schermata |  | Settings screen |  | Admin section showing the heartbeat configuration and sending a test heartbeat. | internal/site/src/components/routes/settings/heartbeat.tsx | `[{"at": "internal/site/src/components/routes/settings/heartbeat.tsx:38", "has": "\"/api/beszel/heartbeat-status\""}]` |  |  |  |  |  |
| YAML config settings | schermata |  | Settings screen |  | Admin section that displays the generated config.yml content for the current systems. | internal/site/src/components/routes/settings/config-yaml.tsx | `[{"at": "internal/site/src/components/routes/settings/config-yaml.tsx:24", "has": "\"/api/beszel/config-yaml\""}]` |  |  |  |  |  |
| Hub connection | gateway |  | Agent |  | Agent side of the link: SSH server checked against the hub public KEY, WebSocket client to HUB_URL with TOKEN, connection manager switching between them, and the handler registry answering CBOR requests. | agent/server.go, agent/client.go, agent/connection_manager.go, agent/handlers.go, agent/response.go, agent/health | `[{"at": "agent/server.go:74", "has": "server := &ssh.Server{"}, {"at": "agent/client.go:286", "has": "gws.NewClient"}]` |  |  |  |  |  |
| Host metrics collectors | funzionalità |  | Agent |  | Collectors of CPU, memory, swap, load, disks and I/O, network interfaces, temperatures and fans, GPUs (NVML, AMD, Intel, nvtop, macOS), batteries, Wi-Fi and storage pools, cached per request interval. | agent/agent.go, agent/agent_cache.go, agent/system.go, agent/cpu.go, agent/memory.go, agent/disk.go, agent/network.go, agent/sensors.go, agent/fans.go, agent/gpu.go, agent/battery, agent/btrfs, agent/wifi, agent/deltatracker, agent/storage_pool.go, agent/utils | `[{"at": "agent/agent.go:211", "has": "func (a *Agent) gatherStats"}, {"at": "agent/agent.go:223", "has": "a.getSystemStats(cacheTimeMs)"}]` |  |  |  |  |  |
| Container monitoring | funzionalità |  | Agent |  | Reads container stats, logs and inspect data from the Docker or Podman socket and optionally checks registries for newer images. | agent/docker.go, agent/docker_names.go, agent/docker_registry.go, agent/docker_image_updates.go | `[{"at": "agent/docker.go:143", "has": "\"http://localhost/containers/json\""}, {"at": "agent/docker.go:708", "has": "DOCKER_IMAGE_CHECK"}]` |  |  |  |  |  |
| Proxmox monitoring | funzionalità |  | Agent |  | Optional collector that reads guest resources and status from the local Proxmox VE API with an API token. | agent/proxmox.go, agent/pve | `[{"at": "agent/proxmox.go:280", "has": "pm.client.Resources(ctx)"}, {"at": "agent/pve/client.go:64", "has": "\"PVEAPIToken=\" + token"}]` |  |  |  |  |  |
| systemd monitoring | funzionalità |  | Agent |  | Linux collector of systemd service states and usage over D-Bus, with service details and journalctl logs on request. | agent/systemd.go, agent/systemd_nonlinux.go | `[{"at": "agent/systemd.go:413", "has": "\"journalctl\""}]` |  |  |  |  |  |
| Disk health and ZFS collectors | funzionalità |  | Agent |  | Runs smartctl to read S.M.A.R.T. data of disks (also eMMC and md RAID health) and zpool commands for ZFS pool details. | agent/smart.go, agent/smart_parse.go, agent/smart_nonwindows.go, agent/smart_windows.go, agent/emmc_common.go, agent/mdraid_linux.go, agent/zfs, agent/tools/fetchsmartctl | `[{"at": "agent/smart.go:487", "has": "exec.CommandContext(ctx, sm.smartctlPath, args...)"}, {"at": "agent/zfs/zfs.go:22", "has": "exec.CommandContext(ctx, name, args...)"}]` |  |  |  |  |  |
| Network monitor probes | funzionalità |  | Agent |  | Scheduler that runs the monitors synced from the hub as ICMP, TCP, HTTP or DNS probes and keeps latency, loss and certificate results. | agent/network_monitor.go, agent/network_monitor_probe.go, agent/network_monitor_ping.go, agent/network_monitor_cert.go, agent/network_monitor_schedule.go, agent/network_monitor_task.go, agent/network_monitor_history.go, agent/network_monitor_resume.go | `[{"at": "agent/network_monitor_probe.go:72", "has": "case \"icmp\":"}, {"at": "agent/network_monitor_probe.go:77", "has": "monitorHTTP("}]` |  |  |  |  |  |
| Package update checker | funzionalità |  | Agent |  | Periodically runs the host package manager (apt and others) to count pending and security updates. | agent/package_updates.go | `[{"at": "agent/package_updates.go:152", "has": "commandExists(\"apt-get\")"}, {"at": "agent/package_updates.go:181", "has": "exec.CommandContext(ctx, name, args...)"}]` |  |  |  |  |  |
| Windows hardware monitor helper | servizio o API |  | Agent |  | .NET Framework 4.8 helper built on LibreHardwareMonitorLib, embedded in the Windows agent and run as a child process to read temperatures over standard input and output. | agent/lhm, agent/sensors_windows.go | `[{"at": "agent/lhm/beszel_lhm.csproj:11", "has": "LibreHardwareMonitorLib"}, {"at": "agent/sensors_windows.go:161", "has": "exec.Command(lhm.execPath)"}]` |  |  |  |  |  |
| Agent data directory | filesystem |  | Agent |  | Writable agent directory (DATA_DIR, /var/lib/beszel-agent, ~/.config/beszel or %APPDATA%) holding the agent fingerprint and the extracted Windows helper. | agent/data_dir.go, agent/fingerprint.go | `[{"at": "agent/data_dir.go:32", "has": "\"/var/lib/beszel-agent\""}, {"at": "agent/fingerprint.go:79", "has": "os.WriteFile(filepath.Join(dataDir, fingerprintFileName)"}]` |  |  |  |  |  |
| Administrator | attore | external |  |  | User with the admin role who adds systems, manages tokens, views the YAML config and heartbeat settings, and runs hub updates. |  | `[{"at": "internal/hub/api.go:42", "has": "requireAdminRole"}, {"at": "internal/users/users.go:133", "has": "user.Set(\"role\", \"admin\")"}]` | internal/hub/api.go:42, internal/users/users.go:133 |  |  |  |  |
| Signed-in user | attore | external |  |  | Dashboard user (admin, user or readonly role) who views systems shared with them and manages their own alerts and notifications. |  | `[{"at": "internal/hub/api.go:177", "has": "apis.RequireAuth()"}]` | internal/hub/api.go:177, internal/site/src/components/login/auth-form.tsx:114 |  |  |  |  |
| MCP client | attore | external |  |  | AI assistant or other Model Context Protocol client calling the hub's /mcp tools with a Bearer API key. |  | `[{"at": "internal/hub/mcp/mcp.go:6", "has": "in the Authorization header"}]` | internal/hub/mcp/mcp.go:6 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser that loads the dashboard from the hub. |  | `[{"at": "internal/hub/server_production.go:19", "has": "fs.ReadFile(site.DistDirFS, \"index.html\")"}]` | internal/hub/server_production.go:28 |  |  |  |  |
| Monitored machine | dispositivo | external |  |  | Linux, macOS, FreeBSD or Windows host (or container with host access) whose resources, sensors, disks, containers and services the agent reads. |  | `[{"at": "agent/agent.go:223", "has": "a.getSystemStats(cacheTimeMs)"}]` | agent/server.go:69, agent/agent.go:223 |  |  |  |  |
| SMTP mail server | servizio o API | external |  |  | Mail server that delivers alert emails and PocketBase auth emails. |  | `[{"at": "internal/alerts/alerts.go:288", "has": "am.hub.NewMailClient().Send(&message)"}]` | internal/alerts/alerts.go:288 | provider | outgoing mail server configured in the PocketBase mail settings | SMTP through the PocketBase mail client |  |
| Notification services via Shoutrrr | servizio o API | external |  |  | Third-party notification services reached through Shoutrrr service URLs saved in user settings. |  | `[{"at": "internal/alerts/alerts.go:252", "has": "shoutrrr.Send"}, {"at": "go.mod:19", "has": "github.com/nicholas-fedor/shoutrrr"}]` | internal/alerts/alerts.go:252, go.mod:19 | piattaforma di integrazione | chat and push notification targets (Discord, Slack, Telegram, ntfy, generic webhooks and others) named by user URLs | Shoutrrr URLs over HTTPS |  |
| GitHub | servizio o API | external |  |  | GitHub releases of henrygd/beszel, read by the self-updater and the dashboard update check and written by the release workflow. |  | `[{"at": "internal/ghupdate/ghupdate.go:404", "has": "https://api.github.com/repos/"}]` | internal/ghupdate/ghupdate.go:404, internal/hub/api.go:268 | provider | release metadata and binary downloads for updates and the new-version notice; hosts release assets | HTTPS REST API and file downloads | github |
| Github Actions | servizio o API | external |  |  | GitHub Actions runners that execute the repository workflows on tags, pushes and schedules. |  | `[{"at": ".github/workflows/release.yml:45", "has": "goreleaser/goreleaser-action@v7"}]` | .github/workflows/release.yml:45 | piattaforma di integrazione | CI runner for release, image, chart and vulnerability workflows | workflow YAML in .github/workflows | github.actions |
| Docker Engine | servizio o API | external |  |  | Docker daemon on the monitored machine queried by the agent. |  | `[{"at": "agent/docker.go:870", "has": "\"/var/run/docker.sock\""}]` | agent/docker.go:870, agent/docker.go:143 | provider | container runtime whose stats, logs and inspect data are read | Docker Engine API over the unix socket or DOCKER_HOST | docker |
| Podman | servizio o API | external |  |  | Podman service on the monitored machine, found through its user socket. |  | `[{"at": "agent/docker.go:870", "has": "podman/podman.sock"}]` | agent/docker.go:870 | provider | rootless container runtime used instead of Docker | Docker-compatible API over the user Podman socket | podman |
| Proxmox VE API | servizio o API | external |  |  | Proxmox VE node API read by the agent when PROXMOX_TOKEN is set. |  | `[{"at": "agent/pve/client.go:21", "has": "\"https://localhost:8006\""}, {"at": "agent/pve/client.go:27", "has": "\"/api2/json\""}]` | agent/pve/client.go:21, agent/pve/client.go:64 | provider | hypervisor API listing guests and their status on the local node | HTTPS /api2/json with a PVEAPIToken header |  |
| Docker Hub | servizio o API | external |  |  | Docker Hub registry queried for image digests by the agent and logged in to by the image workflow. |  | `[{"at": "agent/docker_registry.go:146", "has": "\"registry-1.docker.io\""}]` | agent/docker_registry.go:146, .github/workflows/docker-images.yml:116 | provider | image registry checked for newer container images and target of published images | Docker Registry HTTP API with bearer tokens | docker-hub |
| GitHub Container Registry | servizio o API | external |  |  | ghcr.io registry receiving the hub and agent images and the Helm charts. |  | `[{"at": ".github/workflows/docker-images.yml:129", "has": "registry: ghcr.io"}, {"at": ".github/workflows/helm-charts.yml:18", "has": "ghcr.io/henrygd/beszel-charts"}]` | .github/workflows/docker-images.yml:129, .github/workflows/helm-charts.yml:18 | provider | registry for published container images and Helm chart packages | OCI registry push from CI |  |
| OAuth2 provider | autenticazione | external |  |  | External OAuth2 identity provider used for dashboard sign-in when configured. |  | `[{"at": "internal/site/src/components/login/auth-form.tsx:184", "has": "redirect_uri"}]` | internal/site/src/components/login/auth-form.tsx:186, internal/hub/hub.go:117 | provider | identity provider configured in the PocketBase users collection | OAuth2 authorization code flow in a popup or redirect |  |
| Heartbeat monitoring endpoint | servizio o API | external |  |  | External monitoring URL set in HEARTBEAT_URL that is pinged by the hub. |  | `[{"at": "internal/hub/heartbeat/heartbeat.go:2", "has": "Uptime Kuma, Healthchecks.io"}]` | internal/hub/heartbeat/heartbeat.go:2, internal/hub/heartbeat/heartbeat.go:180 | piattaforma di integrazione | uptime monitor receiving periodic pings (BetterStack, Uptime Kuma, Healthchecks.io and similar) | HTTP POST with a JSON summary, or GET or HEAD |  |
| Probed network targets | servizio o API | external |  |  | Arbitrary network endpoints chosen by users as network monitor targets. |  | `[{"at": "agent/network_monitor_probe.go:73", "has": "monitorICMP(ctx, config.Target"}]` | agent/network_monitor_probe.go:72 | provider | hosts, ports, URLs and DNS servers checked by network monitors | ICMP, TCP, HTTP(S) or DNS probes from the agent |  |

## 4. Flows

### Password sign-in with optional MFA

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Login screen, Collection API, Authentication and users, One-time password screen, Email templates |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login screen | sign-in form submit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Login screen | auth token kept in the PocketBase SDK auth store and the authenticated flag set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Login screen | email and password | attiva | internal/site/src/components/login/auth-form.tsx:114 | authWithPassword(email, password) |
| 2 | Login screen | Collection API | users auth-with-password request | chiama | internal/site/src/components/login/auth-form.tsx:114 | pb.collection("users").authWithPassword |
| 3 | Collection API | Authentication and users | password auth switch of the users collection | usa | internal/hub/collections.go:28 | DISABLE_PASSWORD_AUTH |
| 4 | Login screen | Collection API | one-time password request when the response carries an mfaId | chiama | internal/site/src/components/login/auth-form.tsx:125 | pb.collection("users").requestOTP(email) |
| 5 | Collection API | Email templates | OTP email to restyle before sending | chiama | internal/email/email.go:86 | OnMailerRecordOTPSend |
| 6 | Signed-in user | One-time password screen | one-time code | attiva | internal/site/src/components/login/otp-forms.tsx:19 | authWithOTP(otpId, value, { mfaId }) |
| 7 | One-time password screen | Collection API | auth-with-OTP request with the MFA id | chiama | internal/site/src/components/login/otp-forms.tsx:19 | authWithOTP |

### First-run administrator creation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Administrator, Login screen, Beszel API routes, Authentication and users, User, Collection API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login screen | create account form shown while no user exists |
| rotta | Beszel API routes | POST /api/beszel/create-user |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | admin user and matching superuser created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Login screen | email, password and password confirmation | attiva | internal/site/src/components/login/auth-form.tsx:103 | password !== passwordConfirm |
| 2 | Login screen | Beszel API routes | POST /api/beszel/create-user with email and password | chiama | internal/site/src/components/login/auth-form.tsx:108 | "/api/beszel/create-user" |
| 3 | Beszel API routes | Authentication and users | create-user request | chiama | internal/hub/api.go:183 | h.um.CreateFirstUser |
| 4 | Authentication and users | User | first user record with the admin role | scrive | internal/users/users.go:135 | txApp.Save(user) |
| 5 | Login screen | Collection API | password sign-in with the new account | chiama | internal/site/src/components/login/auth-form.tsx:112 | authWithPassword(email, password) |

### OAuth2 sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Login screen, Collection API, OAuth2 provider, Authentication and users, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login screen | OAuth2 provider button |
| rotta | Login screen | return to the base path with code and state |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | user created on first sign-in with a non-privileged role |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Login screen | click on an OAuth2 provider button | attiva | internal/site/src/components/login/auth-form.tsx:168 | .authWithOAuth2(oAuthOpts) |
| 2 | Login screen | Collection API | OAuth2 auth request in a popup | chiama | internal/site/src/components/login/auth-form.tsx:167 | pb.collection("users") |
| 3 | Login screen | OAuth2 provider | redirect to the provider auth URL with redirect_uri | chiama | internal/site/src/components/login/auth-form.tsx:186 | window.location.href = url.toString() |
| 4 | Login screen | Collection API | authorization code, verifier and redirect URL | chiama | internal/site/src/components/login/auth-form.tsx:203 | authWithOAuth2Code |
| 5 | Collection API | Authentication and users | OAuth2 request creating a new user | chiama | internal/hub/hub.go:117 | InitializeOAuthUserRole |
| 6 | Authentication and users | User | role from OAUTH_DEFAULT_USER_ROLE | scrive | internal/users/users.go:48 | e.CreateData["role"] = oauthDefaultRole(e.App) |

### Password reset request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Password reset request screen, Collection API, Email templates |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Password reset request screen | /forgot-password form submit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Password reset request screen | toast asking to check the inbox for the reset link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Password reset request screen | email address | attiva | internal/site/src/components/login/forgot-pass-form.tsx:31 | requestPasswordReset(email) |
| 2 | Password reset request screen | Collection API | password reset request for the users collection | chiama | internal/site/src/components/login/forgot-pass-form.tsx:31 | pb.collection("users").requestPasswordReset |
| 3 | Collection API | Email templates | password reset email to restyle | chiama | internal/email/email.go:84 | OnMailerRecordPasswordResetSend |

### Adding a monitored system

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Administrator, Add system dialog, Collection API, System, Agent fingerprint, System updater |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Add system dialog | Add system form submit |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | System | system stored as pending and an updater started for it |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Add system dialog | name, host, port and token | attiva | internal/site/src/components/add-system.tsx:97 | Object.fromEntries(formData) |
| 2 | Add system dialog | Collection API | create systems record owned by the current user | chiama | internal/site/src/components/add-system.tsx:104 | pb.collection("systems").create |
| 3 | Collection API | System | new system record | scrive | internal/site/src/components/add-system.tsx:106 | users: pb.authStore.record!.id |
| 4 | Add system dialog | Collection API | fingerprint record with the system token | chiama | internal/site/src/components/add-system.tsx:108 | pb.collection("fingerprints").create |
| 5 | Collection API | Agent fingerprint | system id and token | scrive | internal/site/src/components/add-system.tsx:110 | token, |
| 6 | Collection API | System updater | system created event | attiva | internal/hub/systems/system_manager.go:138 | OnRecordAfterCreateSuccess("systems") |

### Periodic metric collection over SSH

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico, dati |
| nodes | System updater, Agent connection gateway, Hub data directory, Hub connection, Host metrics collectors, Monitored machine, System stats, Container stats, Container, systemd service, System details, System |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | System updater | update ticker of each system (60 seconds by default) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | System | status up with the latest info |
| state change | System stats | new stats row per interval |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hub data directory | Agent connection gateway | hub ed25519 private key | legge | internal/hub/hub.go:177 | os.ReadFile(privateKeyPath) |
| 2 | System updater | Agent connection gateway | SSH connection to the system host and port | chiama | internal/hub/transport/ssh.go:209 | ssh.NewClientConn(conn, host, t.config) |
| 3 | Agent connection gateway | Hub connection | CBOR GetData request on an SSH session | chiama | internal/hub/systems/system.go:960 | cbor.NewEncoder(stdin).Encode(req) |
| 4 | Hub connection | Host metrics collectors | request to gather stats | chiama | agent/handlers.go:108 | hctx.Agent.gatherStats(options) |
| 5 | Monitored machine | Host metrics collectors | CPU, memory, disk, network and sensor readings | legge | agent/agent.go:223 | a.getSystemStats(cacheTimeMs) |
| 6 | Hub connection | System updater | CBOR combined system data | trasferisce | agent/server.go:191 | cbor.NewEncoder(w).Encode(response) |
| 7 | System updater | System stats | 1-minute system stats record | scrive | internal/hub/systems/system.go:283 | SaveNoValidate(systemStatsRecord) |
| 8 | System updater | Container stats | container stats record | scrive | internal/hub/systems/system.go:302 | SaveNoValidate(containerStatsRecord) |
| 9 | System updater | Container | container rows upserted | scrive | internal/hub/systems/system.go:643 | INSERT INTO containers |
| 10 | System updater | systemd service | systemd service rows upserted | scrive | internal/hub/systems/system.go:458 | INSERT INTO systemd_services |
| 11 | System updater | System details | static system details | scrive | internal/hub/systems/system.go:401 | "system_details" |
| 12 | System updater | System | status up and info summary | scrive | internal/hub/systems/system.go:356 | txApp.SaveNoValidate(systemRecord) |

### Agent registration over WebSocket

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Agent data directory, Hub connection, Agent connection gateway, Agent fingerprint, Universal token, System, System updater |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Agent connection gateway | GET /api/beszel/agent-connect |
| avvio di un processo | Hub connection | agent started with HUB_URL and TOKEN |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | System | system attached to a live WebSocket connection |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Agent data directory | Hub connection | stored agent fingerprint | legge | agent/fingerprint.go:66 | os.ReadFile(filepath.Join(dataDir, fingerprintFileName)) |
| 2 | Hub connection | Agent connection gateway | WebSocket upgrade to /api/beszel/agent-connect with X-Token and X-Beszel headers | chiama | agent/client.go:286 | gws.NewClient(client, client.getOptions()) |
| 3 | Agent fingerprint | Agent connection gateway | fingerprint records matching the token | legge | internal/hub/agent_connect.go:163 | FROM fingerprints WHERE token = {:token} |
| 4 | Universal token | Agent connection gateway | permanent universal token of a user | legge | internal/hub/agent_connect.go:71 | "universal_tokens" |
| 5 | Agent connection gateway | Hub connection | signed challenge asking for the agent fingerprint | chiama | internal/hub/agent_connect.go:125 | wsConn.GetFingerprint( |
| 6 | Agent connection gateway | System | new system created for a universal token | scrive | internal/hub/agent_connect.go:290 | acr.hub.Save(systemRecord) |
| 7 | Agent connection gateway | System updater | verified WebSocket connection for the system | trasferisce | internal/hub/agent_connect.go:136 | AddWebSocketSystem |

### Live systems overview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, All systems screen, Dashboard data client, Collection API, System |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | All systems screen | / |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | All systems screen | systems table updated on every create, update and delete |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | All systems screen | opens the home page | attiva | internal/site/src/components/router.tsx:4 | home: "/" |
| 2 | Dashboard data client | Collection API | full list of systems sorted by name | chiama | internal/site/src/lib/systemsManager.ts:70 | COLLECTION.getFullList |
| 3 | System | Collection API | system records visible to the user | legge | internal/hub/collections.go:74 | []string{"systems"} |
| 4 | Dashboard data client | Collection API | realtime subscription to all systems | chiama | internal/site/src/lib/systemsManager.ts:135 | COLLECTION.subscribe("*" |
| 5 | Dashboard data client | All systems screen | systems store | trasferisce | internal/site/src/components/systems-table/systems-table.tsx:65 | useStore($systems) |

### System charts and realtime metrics

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Signed-in user, System detail screen, Collection API, System stats, Container stats, System details, Realtime metrics broadcaster, Hub connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | System detail screen | /system/:id |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | System detail screen | charts for the period and live 1-minute charts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | System detail screen | opens a system | attiva | internal/site/src/components/router.tsx:9 | system: `/system/:id` |
| 2 | System detail screen | Collection API | stats list for the chosen chart period | chiama | internal/site/src/components/routes/system/chart-data.ts:66 | getFullList |
| 3 | System stats | Collection API | system_stats rows | legge | internal/site/src/components/routes/system/use-system-data.ts:270 | "system_stats" |
| 4 | Container stats | Collection API | container_stats rows | legge | internal/site/src/components/routes/system/use-system-data.ts:271 | "container_stats" |
| 5 | System details | Collection API | system details record | legge | internal/site/src/components/routes/system/use-system-data.ts:147 | "system_details" |
| 6 | System detail screen | Realtime metrics broadcaster | rt_metrics subscription for the 1-minute chart | chiama | internal/site/src/components/routes/system/use-system-data.ts:176 | `rt_metrics` |
| 7 | Realtime metrics broadcaster | Hub connection | data request with a 1-second cache | chiama | internal/hub/systems/system_realtime.go:167 | fetchDataFromAgent |
| 8 | Realtime metrics broadcaster | System detail screen | realtime stats message | trasferisce | internal/hub/systems/system_realtime.go:268 | client.Send(message) |

### Threshold alert notification

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | System updater, Alert engine, Alert, Quiet hours window, User settings, Alert history, Email templates, SMTP mail server, Notification services via Shoutrrr |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | System updater | system record updated with status up after a fetch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Alert history | new history entry |
| message sent | SMTP mail server | alert email |
| message sent | Notification services via Shoutrrr | webhook notification |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System updater | Alert engine | updated system record and combined data | chiama | internal/hub/systems/system_manager.go:254 | sm.hub.HandleSystemAlerts(e.Record, system.data) |
| 2 | Alert | Alert engine | alert rules of the system, cached | legge | internal/alerts/alerts_cache.go:147 | FindAllRecords("alerts" |
| 3 | Alert engine | Alert | triggered flag | scrive | internal/alerts/alerts_system.go:436 | am.setAlertTriggered(alert.alertData, alert.triggered) |
| 4 | Alert engine | Alert history | history entry for the newly triggered alert | scrive | internal/alerts/alerts_history.go:84 | app.Save(alertHistoryRecord) |
| 5 | Quiet hours window | Alert engine | active silence windows of the user | legge | internal/alerts/alerts.go:167 | FindAllRecords("quiet_hours" |
| 6 | User settings | Alert engine | notification emails and webhook URLs | legge | internal/alerts/alerts.go:228 | "user_settings" |
| 7 | Alert engine | Email templates | alert title, message and link | chiama | internal/alerts/alerts.go:277 | email.RenderAlert(email.Alert{ |
| 8 | Alert engine | SMTP mail server | alert email | trasferisce | internal/alerts/alerts.go:288 | NewMailClient().Send(&message) |
| 9 | Alert engine | Notification services via Shoutrrr | alert message to each Shoutrrr URL | trasferisce | internal/alerts/alerts.go:256 | am.sendShoutrrrAlert(webhook |

### System down status alert

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, operativo |
| nodes | System updater, System, Alert engine, Alert, SMTP mail server, Notification services via Shoutrrr |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | System updater | system status changes between up and down |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | System | status down |
| message sent | SMTP mail server | status alert email |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System updater | System | status down after a failed fetch | scrive | internal/hub/systems/system.go:711 | record.Set("status", down) |
| 2 | System updater | Alert engine | new status of the system | chiama | internal/hub/systems/system_manager.go:265 | sm.hub.HandleStatusAlerts(newStatus, e.Record) |
| 3 | Alert | Alert engine | Status alerts of the system | legge | internal/alerts/alerts_status.go:38 | GetAlertsByName(systemRecord.Id, "Status") |
| 4 | Alert engine | SMTP mail server | system down or up email | trasferisce | internal/alerts/alerts.go:288 | NewMailClient().Send(&message) |
| 5 | Alert engine | Notification services via Shoutrrr | system down or up message | trasferisce | internal/alerts/alerts_status.go:162 | am.SendAlert(AlertMessageData{ |

### Alert rule configuration

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Signed-in user, Alert settings sheet, Beszel API routes, Alert engine, Alert |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Alert settings sheet | alert switch and sliders |
| rotta | Beszel API routes | POST /api/beszel/user-alerts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Alert | alert rule stored for the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Alert settings sheet | alert toggle, threshold and duration | attiva | internal/site/src/components/alerts/alerts-sheet.tsx:65 | pb.send<{ success: boolean }>(endpoint |
| 2 | Alert settings sheet | Beszel API routes | POST or DELETE /api/beszel/user-alerts for one or all systems | chiama | internal/site/src/components/alerts/alerts-sheet.tsx:25 | "/api/beszel/user-alerts" |
| 3 | Beszel API routes | Alert engine | alert upsert request | chiama | internal/hub/api.go:214 | alerts.UpsertUserAlerts |
| 4 | Alert engine | Alert | created or overwritten alert records | scrive | internal/alerts/alerts_api.go:74 | txApp.SaveNoValidate(alertRecord) |

### Notification settings and test

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Signed-in user, Notifications settings, Settings screen, Collection API, User settings, Beszel API routes, Alert engine, Notification services via Shoutrrr |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notifications settings | Save settings and Test URL buttons |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User settings | emails and webhooks saved |
| message sent | Notification services via Shoutrrr | test notification |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Notifications settings | notification emails and Shoutrrr URLs | attiva | internal/site/src/components/routes/settings/notifications.tsx:62 | saveSettings(parsedData) |
| 2 | Notifications settings | Settings screen | settings to save | chiama | internal/site/src/components/routes/settings/layout.tsx:42 | saveUserSettings(newSettings) |
| 3 | Settings screen | Collection API | user_settings update | chiama | internal/site/src/lib/api.ts:60 | pb.collection("user_settings").update |
| 4 | Collection API | User settings | settings JSON | scrive | internal/site/src/lib/api.ts:60 | update(req.id |
| 5 | Notifications settings | Beszel API routes | POST /api/beszel/test-notification with a URL | chiama | internal/site/src/components/routes/settings/notifications.tsx:193 | "/api/beszel/test-notification" |
| 6 | Beszel API routes | Alert engine | test notification request | chiama | internal/hub/api.go:199 | h.SendTestNotification |
| 7 | Alert engine | Notification services via Shoutrrr | test alert message | trasferisce | internal/alerts/alerts_api.go:159 | am.sendShoutrrrAlert(data.URL, "Test Alert" |

### Quiet hours scheduling

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Signed-in user, Notifications settings, Collection API, Quiet hours window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notifications settings | quiet hours dialog save |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Quiet hours window | window stored and later honoured by the alert engine |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Notifications settings | quiet hours window, type and systems | attiva | internal/site/src/components/routes/settings/quiet-hours.tsx:377 | pb.collection("quiet_hours").create(data) |
| 2 | Notifications settings | Collection API | quiet_hours create or update | chiama | internal/site/src/components/routes/settings/quiet-hours.tsx:375 | pb.collection("quiet_hours").update |
| 3 | Collection API | Quiet hours window | quiet hours record | scrive | internal/hub/collections.go:163 | []string{"quiet_hours"} |
| 4 | Quiet hours window | Notifications settings | realtime list of the user's windows | legge | internal/site/src/components/routes/settings/quiet-hours.tsx:68 | pb.collection("quiet_hours").subscribe( |

### Container logs and details

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Containers screen, Collection API, Container, Beszel API routes, System updater, Hub connection, Container monitoring, Docker Engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Containers screen | /containers |
| rotta | Beszel API routes | GET /api/beszel/containers/logs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Containers screen | container logs or inspect JSON in a sheet |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Containers screen | Collection API | containers list query | chiama | internal/site/src/components/containers-table/containers-table.tsx:71 | .collection<ContainerRecord>("containers") |
| 2 | Container | Collection API | container rows of visible systems | legge | internal/site/src/components/containers-table/containers-table.tsx:71 | "containers" |
| 3 | Signed-in user | Containers screen | opens the logs or details of a container | attiva | internal/site/src/components/containers-table/containers-table.tsx:273 | pb.send<{ logs: string }> |
| 4 | Containers screen | Beszel API routes | GET /api/beszel/containers/logs or /containers/info with system and container | chiama | internal/site/src/components/containers-table/containers-table.tsx:295 | "/api/beszel/containers/info" |
| 5 | Beszel API routes | System updater | container logs request for one system | chiama | internal/hub/api.go:462 | system.FetchContainerLogsFromAgent(containerID) |
| 6 | System updater | Hub connection | GetContainerLogs request | chiama | internal/hub/systems/system.go:880 | common.GetContainerLogs |
| 7 | Hub connection | Container monitoring | logs handler call | chiama | agent/handlers.go:55 | GetContainerLogsHandler |
| 8 | Container monitoring | Docker Engine | GET /containers/{id}/logs or /json | chiama | agent/docker.go:893 | fmt.Sprintf("/containers/%s/%s" |

### systemd service details and logs

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, systemd services table, Beszel API routes, System updater, Hub connection, systemd monitoring, Monitored machine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | systemd services table | service row click |
| rotta | Beszel API routes | GET /api/beszel/systemd/logs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | systemd services table | service details and recent journal lines |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | systemd services table | opens a service | attiva | internal/site/src/components/systemd-table/systemd-table.tsx:310 | "/api/beszel/systemd/info" |
| 2 | systemd services table | Beszel API routes | GET /api/beszel/systemd/logs with system and service | chiama | internal/site/src/components/systemd-table/systemd-table.tsx:40 | "/api/beszel/systemd/logs" |
| 3 | Beszel API routes | System updater | service logs request | chiama | internal/hub/api.go:568 | system.FetchSystemdLogsFromAgent(serviceName) |
| 4 | System updater | Hub connection | GetSystemdLogs request | chiama | internal/hub/systems/system.go:898 | common.GetSystemdLogs |
| 5 | Hub connection | systemd monitoring | logs handler call | chiama | agent/handlers.go:59 | GetSystemdLogsHandler |
| 6 | systemd monitoring | Monitored machine | journalctl query for the unit | chiama | agent/systemd.go:413 | "journalctl", "--quiet" |

### Disk health refresh

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Signed-in user, System detail screen, Beszel API routes, System updater, Hub connection, Disk health and ZFS collectors, Monitored machine, SMART device |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | System detail screen | refresh button of the disks table |
| rotta | Beszel API routes | POST /api/beszel/smart/refresh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | SMART device | device health updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | System detail screen | refresh of the disks table | attiva | internal/site/src/components/routes/system/smart-table.tsx:384 | "/api/beszel/smart/refresh" |
| 2 | System detail screen | Beszel API routes | POST /api/beszel/smart/refresh | chiama | internal/site/src/components/routes/system/smart-table.tsx:384 | pb.send("/api/beszel/smart/refresh" |
| 3 | Beszel API routes | System updater | fetch and save request | chiama | internal/hub/api.go:605 | system.FetchAndSaveSmartDevices() |
| 4 | System updater | Hub connection | GetSmartData request | chiama | internal/hub/systems/system.go:912 | common.GetSmartData |
| 5 | Hub connection | Disk health and ZFS collectors | SMART refresh | chiama | agent/handlers.go:186 | smartManager.Refresh(false) |
| 6 | Disk health and ZFS collectors | Monitored machine | smartctl run per device | chiama | agent/smart.go:487 | exec.CommandContext(ctx, sm.smartctlPath, args...) |
| 7 | System updater | SMART device | SMART device records | scrive | internal/hub/systems/system_smart.go:153 | app.SaveNoValidate(record) |
| 8 | SMART device | System detail screen | realtime SMART device updates | legge | internal/site/src/components/routes/system/smart-table.tsx:341 | pb.collection("smart_devices").subscribe( |

### ZFS pool refresh

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Signed-in user, System detail screen, Beszel API routes, System updater, Hub connection, Disk health and ZFS collectors, Monitored machine, ZFS pool |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | System detail screen | refresh button of the storage pools table |
| rotta | Beszel API routes | POST /api/beszel/zfs/refresh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | ZFS pool | pool details updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | System detail screen | refresh of the storage pools table | attiva | internal/site/src/components/routes/system/storage-pools-table.tsx:519 | "/api/beszel/zfs/refresh" |
| 2 | System detail screen | Beszel API routes | POST /api/beszel/zfs/refresh | chiama | internal/site/src/components/routes/system/storage-pools-table.tsx:519 | pb.send("/api/beszel/zfs/refresh" |
| 3 | Beszel API routes | System updater | forced ZFS fetch | chiama | internal/hub/api.go:625 | system.FetchAndSaveZfsPools(true) |
| 4 | System updater | Hub connection | GetZfsData request | chiama | internal/hub/systems/system.go:930 | common.GetZfsData |
| 5 | Hub connection | Disk health and ZFS collectors | ZFS data handler call | chiama | agent/handlers.go:61 | GetZfsDataHandler |
| 6 | Disk health and ZFS collectors | Monitored machine | zpool command | chiama | agent/zfs/zfs.go:22 | exec.CommandContext(ctx, name, args...) |
| 7 | System updater | ZFS pool | ZFS pool records | scrive | internal/hub/systems/system_zfs.go:160 | app.SaveNoValidate(record) |
| 8 | ZFS pool | System detail screen | realtime pool updates | legge | internal/site/src/components/routes/system/storage-pools-table.tsx:477 | ("zfs_pools").subscribe( |

### Network monitor setup and probing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Signed-in user, Network monitors screen, Collection API, Network monitor, Network monitor manager, System updater, Hub connection, Network monitor probes, Probed network targets, Network monitor stats, Dashboard data client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Network monitors screen | monitor dialog save |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Network monitor | monitor stored and probed by the agent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Network monitors screen | target, protocol, interval and system | attiva | internal/site/src/components/network-monitors-table/monitor-dialog.tsx:845 | create({ ...payload, system }) |
| 2 | Network monitors screen | Collection API | network_monitors create | chiama | internal/site/src/components/network-monitors-table/monitor-dialog.tsx:845 | pb.collection("network_monitors").create |
| 3 | Collection API | Network monitor | monitor record | scrive | internal/site/src/components/network-monitors-table/monitor-dialog.tsx:842 | pb.collection("network_monitors").update |
| 4 | Collection API | Network monitor manager | monitor created event | attiva | internal/hub/network_monitors.go:60 | OnRecordAfterCreateSuccess("network_monitors") |
| 5 | Network monitor manager | System updater | monitor configuration to run now | chiama | internal/hub/network_monitors.go:219 | system.UpsertNetworkMonitor(*monitorConfigFromRecord(record), runNow) |
| 6 | System updater | Hub connection | SyncNetworkMonitors request | chiama | internal/hub/systems/network_monitors.go:97 | common.SyncNetworkMonitors |
| 7 | Hub connection | Network monitor probes | sync handler call | chiama | agent/handlers.go:60 | SyncNetworkMonitorsHandler |
| 8 | Network monitor probes | Probed network targets | ICMP, TCP, HTTP or DNS probe | chiama | agent/network_monitor_probe.go:77 | monitorHTTP( |
| 9 | Network monitor manager | Network monitor | first probe result | scrive | internal/hub/network_monitors.go:224 | h.App.SaveNoValidate(record) |
| 10 | Network monitor stats | Dashboard data client | latency and loss series | legge | internal/site/src/lib/use-network-monitors.ts:72 | ("network_monitor_stats").getFullList |
| 11 | Dashboard data client | Network monitors screen | monitors with their history | trasferisce | internal/site/src/lib/use-network-monitors.ts:138 | ("network_monitors").subscribe( |

### Proxmox guest monitoring

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | Host metrics collectors, Proxmox monitoring, Proxmox VE API, System updater, Proxmox stats, Proxmox guest, Proxmox screen, Signed-in user, Beszel API routes, Hub connection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Host metrics collectors | each data request from the hub when PROXMOX_TOKEN is set |
| rotta | Proxmox screen | /proxmox |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Proxmox guest | latest guest snapshot |
| shown value | Proxmox screen | guest details sheet |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host metrics collectors | Proxmox monitoring | guest collection during gatherStats | chiama | agent/agent.go:240 | a.proxmoxManager.getGuests(cacheTimeMs) |
| 2 | Proxmox monitoring | Proxmox VE API | cluster resources request with the API token | chiama | agent/proxmox.go:280 | pm.client.Resources(ctx) |
| 3 | System updater | Proxmox stats | guest stats record | scrive | internal/hub/systems/system_proxmox.go:38 | app.SaveNoValidate(record) |
| 4 | System updater | Proxmox guest | replaced guest snapshot rows | scrive | internal/hub/systems/system_proxmox.go:55 | Delete("pve_guests" |
| 5 | Proxmox guest | Proxmox screen | guest list | legge | internal/site/src/components/proxmox-table/proxmox-table.tsx:49 | ("pve_guests") |
| 6 | Signed-in user | Proxmox screen | opens a guest | attiva | internal/site/src/components/proxmox-table/guest-sheet.tsx:67 | "/api/beszel/proxmox/guest" |
| 7 | Proxmox screen | Beszel API routes | GET /api/beszel/proxmox/guest | chiama | internal/site/src/components/proxmox-table/guest-sheet.tsx:67 | pb.send<GuestDetails> |
| 8 | Beszel API routes | System updater | guest details request | chiama | internal/hub/api.go:518 | system.FetchProxmoxGuestDetails(uint32(vmid)) |
| 9 | System updater | Hub connection | GetProxmoxGuestDetails request | chiama | internal/hub/systems/system_proxmox.go:99 | common.GetProxmoxGuestDetails |
| 10 | Hub connection | Proxmox monitoring | guest details handler call | chiama | agent/handlers.go:63 | GetProxmoxGuestDetailsHandler |

### Package updates listing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | System detail screen, Beszel API routes, System updater, Hub connection, Package update checker, Monitored machine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | System detail screen | package updates table opened |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | System detail screen | pending package updates |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | System detail screen | Beszel API routes | GET /api/beszel/package-updates for a system | chiama | internal/site/src/components/routes/system/package-updates-table.tsx:187 | "/api/beszel/package-updates" |
| 2 | Beszel API routes | System updater | package updates request | chiama | internal/hub/api.go:585 | system.FetchPackageUpdatesFromAgent() |
| 3 | System updater | Hub connection | GetPackageUpdates request | chiama | internal/hub/systems/system.go:921 | common.GetPackageUpdates |
| 4 | Hub connection | Package update checker | cached update list | chiama | agent/handlers.go:224 | hctx.Agent.packageUpdates.list() |
| 5 | Package update checker | Monitored machine | package manager query | chiama | agent/package_updates.go:181 | exec.CommandContext(ctx, name, args...) |

### Metric record rollup and retention

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati, operativo |
| nodes | Hub, Record rollup and cleanup jobs, System stats, Container stats, Proxmox stats, Network monitor stats, Container, Alert history |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Record rollup and cleanup jobs | every 10 minutes (rollup) and hourly at minute 8 (cleanup) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | System stats | longer-period records added and expired ones deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hub | Record rollup and cleanup jobs | cron schedules */10 * * * * and 8 * * * * | attiva | internal/hub/hub.go:156 | h.Cron().MustAdd("create longer records" |
| 2 | System stats | Record rollup and cleanup jobs | shorter-period records to average | legge | internal/records/records.go:96 | "system_stats", "container_stats", "pve_stats" |
| 3 | Record rollup and cleanup jobs | System stats | averaged longer-period records | scrive | internal/records/records.go:181 | txApp.SaveNoValidate(longerRecord) |
| 4 | Record rollup and cleanup jobs | Container stats | averaged and expired container stats | scrive | internal/records/records_deletion.go:66 | "container_stats" |
| 5 | Record rollup and cleanup jobs | Proxmox stats | averaged and expired guest stats | scrive | internal/records/records_deletion.go:66 | "pve_stats" |
| 6 | Record rollup and cleanup jobs | Network monitor stats | averaged and expired monitor stats | scrive | internal/records/records.go:242 | txApp.SaveNoValidate(longerRecord) |
| 7 | Record rollup and cleanup jobs | Container | deletion of containers not updated for 10 minutes | scrive | internal/records/records_deletion.go:118 | DELETE FROM containers WHERE updated < {:updated} |
| 8 | Record rollup and cleanup jobs | Alert history | deletion of the oldest history beyond the kept count | scrive | internal/records/records_deletion.go:55 | DELETE FROM alerts_history |

### Heartbeat ping to an external monitor

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Hub, Heartbeat sender, System, Heartbeat monitoring endpoint, Administrator, Heartbeat settings, Beszel API routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Heartbeat sender | HEARTBEAT_INTERVAL ticker when HEARTBEAT_URL is set |
| controllo dell'interfaccia | Heartbeat settings | Test heartbeat button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| message sent | Heartbeat monitoring endpoint | heartbeat received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hub | Heartbeat sender | start of the heartbeat loop | attiva | internal/hub/hub.go:110 | go h.hb.Start(h.hbStop) |
| 2 | System | Heartbeat sender | count of systems by status | legge | internal/hub/heartbeat/heartbeat.go:206 | FROM systems GROUP BY status |
| 3 | Heartbeat sender | Heartbeat monitoring endpoint | POST JSON summary or GET/HEAD ping | chiama | internal/hub/heartbeat/heartbeat.go:180 | hb.client.Do(req) |
| 4 | Administrator | Heartbeat settings | test heartbeat click | attiva | internal/site/src/components/routes/settings/heartbeat.tsx:54 | "/api/beszel/test-heartbeat" |
| 5 | Heartbeat settings | Beszel API routes | POST /api/beszel/test-heartbeat | chiama | internal/site/src/components/routes/settings/heartbeat.tsx:54 | pb.send<{ err: string \| false }> |
| 6 | Beszel API routes | Heartbeat sender | immediate test send | chiama | internal/hub/api.go:202 | h.testHeartbeat |

### Universal token and fingerprint management

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Tokens and fingerprints settings, Beszel API routes, Universal token, Collection API, Agent fingerprint, System updater |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tokens and fingerprints settings | universal token switch and fingerprint row actions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Universal token | token stored or removed |
| state change | Agent fingerprint | token rotated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Tokens and fingerprints settings | enable, make permanent or disable the universal token | attiva | internal/site/src/components/routes/settings/tokens-fingerprints.tsx:147 | pb.send(`/api/beszel/universal-token` |
| 2 | Tokens and fingerprints settings | Beszel API routes | POST /api/beszel/universal-token with token, enable and permanent | chiama | internal/site/src/components/routes/settings/tokens-fingerprints.tsx:147 | /api/beszel/universal-token |
| 3 | Beszel API routes | Universal token | permanent token record | scrive | internal/hub/api.go:347 | h.Save(newRec) |
| 4 | Tokens and fingerprints settings | Collection API | fingerprint update with a new token or cleared fingerprint | chiama | internal/site/src/components/routes/settings/tokens-fingerprints.tsx:386 | pb.collection("fingerprints").update |
| 5 | Collection API | Agent fingerprint | rotated token | scrive | internal/site/src/components/routes/settings/tokens-fingerprints.tsx:386 | update(fingerprint.id |
| 6 | Collection API | System updater | token rotated event closing the old connection | attiva | internal/hub/systems/system_manager.go:142 | sm.onTokenRotated |

### API key creation and MCP access

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Signed-in user, API keys settings, Beszel API routes, Authentication and users, MCP client, MCP server, System |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | API keys settings | Create API key button |
| rotta | MCP server | POST /mcp |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | API keys settings | new API key shown once |
| shown value | MCP client | tool result with system data |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | API keys settings | key duration | attiva | internal/site/src/components/routes/settings/api-keys.tsx:75 | pb.send<{ token: string; expires: string }> |
| 2 | API keys settings | Beszel API routes | POST /api/beszel/api-keys | chiama | internal/site/src/components/routes/settings/api-keys.tsx:75 | "/api/beszel/api-keys" |
| 3 | Beszel API routes | Authentication and users | static auth token for the signed-in user | chiama | internal/hub/api_keys.go:70 | e.Auth.NewStaticAuthToken(duration) |
| 4 | MCP client | MCP server | tool call with Authorization: Bearer API key | chiama | internal/hub/mcp/mcp.go:59 | se.Router.Route(method, "/mcp", mcpHandler).BindFunc(requireAuth) |
| 5 | System | MCP server | systems visible to the key owner | legge | internal/hub/mcp/tools.go:237 | h.findLimited("systems" |

### Binary self-update from GitHub releases

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Administrator, Hub, Agent, GitHub self-updater, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Hub | beszel update |
| comando | Agent | beszel-agent update |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub self-updater | running binary replaced and service restarted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Hub | beszel update command | attiva | internal/cmd/hub/hub.go:61 | updateCmd := &cobra.Command{ |
| 2 | Hub | GitHub self-updater | update configuration for the beszel binary | chiama | internal/hub/update.go:31 | ghupdate.Update(ghupdate.Config{ |
| 3 | Administrator | Agent | beszel-agent update command | attiva | internal/cmd/agent/agent.go:133 | agent.Update(*chinaMirrors) |
| 4 | Agent | GitHub self-updater | update configuration for the agent binary | chiama | agent/update.go:86 | ghupdate.Update(ghupdate.Config{ |
| 5 | GitHub self-updater | GitHub | latest release request | chiama | internal/ghupdate/ghupdate.go:132 | FetchLatestRelease(p.config.Context |
| 6 | GitHub | GitHub self-updater | release archive for the OS and architecture | trasferisce | internal/ghupdate/ghupdate.go:167 | downloadFile(p.config.Context |

### New version notice

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Dashboard data client, Beszel API routes, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Dashboard data client | dashboard start when CHECK_UPDATES is enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Dashboard data client | new version and release link stored for the navbar |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dashboard data client | Beszel API routes | GET /api/beszel/update | chiama | internal/site/src/main.tsx:52 | pb.send<UpdateInfo>("/api/beszel/update" |
| 2 | Beszel API routes | GitHub | latest release lookup at most every 6 hours | chiama | internal/hub/api.go:268 | ghupdate.FetchLatestRelease( |

### Systems synchronised from config.yml

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo, dati |
| nodes | Hub, YAML config sync, Hub data directory, System, Agent fingerprint, Administrator, YAML config settings, Beszel API routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Hub | hub start with a config.yml in the data directory |
| rotta | YAML config settings | /settings/config |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | System | systems match config.yml |
| shown value | YAML config settings | generated YAML |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hub | YAML config sync | serve event at startup | chiama | internal/hub/hub.go:83 | config.SyncSystems(e) |
| 2 | Hub data directory | YAML config sync | config.yml systems list | legge | internal/hub/config/config.go:35 | os.ReadFile(configPath) |
| 3 | YAML config sync | System | created, updated or deleted systems | scrive | internal/hub/config/config.go:135 | h.Save(newSystem) |
| 4 | YAML config sync | Agent fingerprint | fingerprint records with the configured tokens | scrive | internal/hub/config/config.go:277 | app.Save(newFingerprint) |
| 5 | Administrator | YAML config settings | opens the YAML config section | attiva | internal/site/src/components/routes/settings/config-yaml.tsx:24 | pb.send<{ config: string }> |
| 6 | YAML config settings | Beszel API routes | GET /api/beszel/config-yaml | chiama | internal/site/src/components/routes/settings/config-yaml.tsx:24 | "/api/beszel/config-yaml" |
| 7 | Beszel API routes | YAML config sync | YAML generation request | chiama | internal/hub/api.go:204 | config.GetYamlConfig |

### Container image update check

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Host metrics collectors, Container monitoring, Docker Engine, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Host metrics collectors | data request from the hub when DOCKER_IMAGE_CHECK is enabled |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Container monitoring | updatable flag set on containers with a newer image |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host metrics collectors | Container monitoring | container stats request | chiama | agent/agent.go:230 | a.dockerManager.getDockerStats(cacheTimeMs) |
| 2 | Docker Engine | Container monitoring | container list with images | legge | agent/docker.go:143 | dm.client.Get("http://localhost/containers/json") |
| 3 | Container monitoring | Docker Hub | registry token and manifest digest request | chiama | agent/docker_registry.go:158 | client.Do(req) |

### Tagged release build and publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Repository automation, Release and packaging, Web dashboard, Windows hardware monitor helper, Hub, Agent, GitHub, GitHub Container Registry, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push of a v* tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | release with binaries published |
| state change | GitHub Container Registry | hub and agent images pushed |
| state change | Docker Hub | hub and agent images pushed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Repository automation | workflow run on a v* tag | attiva | .github/workflows/release.yml:5 | tags: |
| 2 | Repository automation | Web dashboard | bun install and build of internal/site | chiama | .github/workflows/release.yml:27 | bun run --cwd ./internal/site build |
| 3 | Repository automation | Windows hardware monitor helper | dotnet Release build | chiama | .github/workflows/release.yml:41 | dotnet build -c Release ./agent/lhm/beszel_lhm.csproj |
| 4 | Repository automation | Release and packaging | goreleaser release --clean | chiama | .github/workflows/release.yml:50 | args: release --clean |
| 5 | Release and packaging | Hub | build of internal/cmd/hub | usa | .goreleaser.yml:13 | main: internal/cmd/hub/hub.go |
| 6 | Release and packaging | Agent | build of internal/cmd/agent | usa | .goreleaser.yml:39 | main: internal/cmd/agent/agent.go |
| 7 | Release and packaging | GitHub | release archives, Debian packages and checksums | trasferisce | .goreleaser.yml:143 | nfpms: |
| 8 | Repository automation | GitHub Container Registry | multi-architecture hub and agent images | trasferisce | .github/workflows/docker-images.yml:136 | docker/build-push-action@v7 |
| 9 | Repository automation | Docker Hub | the same images, pushed to both registries | trasferisce | .github/workflows/docker-images.yml:116 | Login to Docker Hub |

### Helm chart publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Repository automation, Helm charts, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | pull request or push to main touching supplemental/helm/** |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub Container Registry | new chart version published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Repository automation | workflow run on a pull request or a push to main that touches supplemental/helm | attiva | .github/workflows/helm-charts.yml:11 | supplemental/helm/** |
| 2 | Repository automation | Helm charts | helm package of each changed chart | chiama | .github/workflows/helm-charts.yml:84 | helm package "$CHART_PATH" |
| 3 | Helm charts | GitHub Container Registry | packaged chart pushed to oci://ghcr.io/henrygd/beszel-charts on push events | trasferisce | .github/workflows/helm-charts.yml:109 | helm push |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | . | go.mod |
| npm-package | internal/site | internal/site/package.json |
| dotnet-project | agent/lhm | agent/lhm/beszel_lhm.csproj |
| helm-chart | supplemental/helm/beszel-agent | supplemental/helm/beszel-agent/Chart.yaml |
| helm-chart | supplemental/helm/beszel-hub | supplemental/helm/beszel-hub/Chart.yaml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/henrygd/beszel | . | go | go.mod | go.sum | go | `[{"tool": "go", "version": "1.27.3", "declared_in": "go.mod:3"}, {"tool": "go", "version": "stable", "declared_in": ".github/workflows/release.yml"}]` | pocketbase, sqlite, cobra, gliderlabs-ssh, cbor, shoutrrr, mcp-go-sdk, goreleaser, docker | `{"command": "go run -tags development . serve --http 0.0.0.0:8090", "declared_in": "Makefile:121", "port": 8090}` | `{"command": "go test -tags='testing no_ui' ./...", "declared_in": "Makefile:55", "runner": "go test", "source": "project"}` |
| beszel | internal/site | bun | internal/site/package.json | internal/site/bun.lock | typescript, css |  | react, vite, tailwindcss, lingui, radix-ui, tanstack-table, recharts, nanostores, pocketbase-js-sdk, biome, bun | `{"command": "bun run dev --host 0.0.0.0", "declared_in": "Makefile:110", "port": 5173}` | `{"command": "bun test", "declared_in": "internal/site/package.json:2", "runner": "bun:test", "source": "convention"}` |
| beszel_lhm | agent/lhm | dotnet | agent/lhm/beszel_lhm.csproj |  | csharp | `[{"tool": "dotnet", "version": "net48", "declared_in": "agent/lhm/beszel_lhm.csproj"}, {"tool": "dotnet", "version": "9.0.x", "declared_in": ".github/workflows/release.yml"}]` | librehardwaremonitor |  |  |
| beszel-agent | supplemental/helm/beszel-agent | helm | supplemental/helm/beszel-agent/Chart.yaml |  | yaml |  | helm, kubernetes |  |  |
| beszel-hub | supplemental/helm/beszel-hub | helm | supplemental/helm/beszel-hub/Chart.yaml |  | yaml |  | helm, kubernetes |  |  |

## 7. Edges between modules

| kind | from | to | declared_in | via |
| --- | --- | --- | --- | --- |
| embedded-assets | beszel | github.com/henrygd/beszel | internal/site/embed.go:9, internal/hub/server_production.go:28 | the built internal/site/dist is embedded into the hub binary and served by the Web UI server |
| embedded-binary | beszel_lhm | github.com/henrygd/beszel | agent/sensors_windows.go:45, agent/sensors_windows.go:161 | the net48 Release output is embedded into the Windows agent and run as a helper process |
| deploys-image | beszel-hub | github.com/henrygd/beszel | supplemental/helm/beszel-hub/values.yaml:9 | the chart runs the henrygd/beszel image built from internal/dockerfile_hub |
| deploys-image | beszel-agent | github.com/henrygd/beszel | supplemental/helm/beszel-agent/values.yaml:11 | the chart runs the henrygd/beszel-agent image built from internal/dockerfile_agent |
| http-api | beszel | github.com/henrygd/beszel | internal/site/src/main.tsx:48, internal/site/src/lib/api.ts:60 | the dashboard calls /api/beszel/* and the PocketBase collection API through the pocketbase JS SDK |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | go.mod:87, internal/migrations/0_collections_snapshot_0_20_0.go:645 | sqlite | internal/hub/systems/system.go:356, internal/records/records.go:181 |
|  | servizio o API | internal/ghupdate/ghupdate.go:404 | github | internal/ghupdate/ghupdate.go::FetchLatestRelease, internal/hub/api.go:268 |
|  | servizio o API | .github/workflows/release.yml:45, .github/workflows/docker-images.yml:135, .github/workflows/helm-charts.yml:109, .github/workflows/vulncheck.yml:28 | github.actions |  |
|  | servizio o API | agent/docker.go:870 | docker | agent/docker.go:143, agent/docker.go:893 |
|  | servizio o API | agent/docker.go:870 | podman | agent/docker.go:143 |
|  | servizio o API | agent/docker_registry.go:146, .github/workflows/docker-images.yml:116 | docker-hub | agent/docker_registry.go:139 |
| GitHub Container Registry | servizio o API | .github/workflows/docker-images.yml:110, agent/docker_registry.go:182, .github/workflows/helm-charts.yml:18 |  | agent/docker_registry.go:182 |
| SMTP mail server | servizio o API | internal/alerts/alerts.go:288 |  | internal/alerts/alerts.go:288 |
| Notification services via Shoutrrr | servizio o API | go.mod:19 |  | internal/alerts/alerts.go:252, internal/alerts/alerts_api.go:159 |
| Proxmox VE API | servizio o API | agent/pve/client.go:21, agent/pve/client.go:64 |  | agent/pve/client.go:141, agent/proxmox.go:280 |
| OAuth2 provider | autenticazione | internal/site/src/components/login/auth-form.tsx:167, internal/hub/hub.go:117 |  | internal/site/src/components/login/auth-form.tsx:186 |
| Heartbeat monitoring endpoint | servizio o API | internal/hub/heartbeat/heartbeat.go:80 |  | internal/hub/heartbeat/heartbeat.go:180 |
| Probed network targets | servizio o API | agent/network_monitor_probe.go:72 |  | agent/network_monitor_probe.go:77 |

## 9. Entry points

### route

| module | method | path | literal | handler | at | auth |
| --- | --- | --- | --- | --- | --- | --- |
| github.com/henrygd/beszel | POST | /api/beszel/create-user | "/create-user" | internal/users/users.go::CreateFirstUser | internal/hub/api.go:183 | none, registered only while the users collection is empty |
| github.com/henrygd/beszel | GET | /api/beszel/first-run | "/first-run" | internal/hub/api.go:186 | internal/hub/api.go:186 | none |
| github.com/henrygd/beszel | GET | /api/beszel/info | "/info" | internal/hub/api.go::getInfo | internal/hub/api.go:191 | RequireAuth |
| github.com/henrygd/beszel | GET | /api/beszel/getkey | "/getkey" | internal/hub/api.go::getInfo | internal/hub/api.go:192 | RequireAuth |
| github.com/henrygd/beszel | GET | /api/beszel/update | "/update" | internal/hub/api.go::getUpdate | internal/hub/api.go:196 | RequireAuth, only with CHECK_UPDATES=true |
| github.com/henrygd/beszel | POST | /api/beszel/test-notification | "/test-notification" | internal/alerts/alerts_api.go::SendTestNotification | internal/hub/api.go:199 | RequireAuth |
| github.com/henrygd/beszel | GET | /api/beszel/heartbeat-status | "/heartbeat-status" | internal/hub/api.go::getHeartbeatStatus | internal/hub/api.go:201 | RequireAuth + requireAdminRole |
| github.com/henrygd/beszel | POST | /api/beszel/test-heartbeat | "/test-heartbeat" | internal/hub/api.go::testHeartbeat | internal/hub/api.go:202 | RequireAuth + requireAdminRole |
| github.com/henrygd/beszel | GET | /api/beszel/config-yaml | "/config-yaml" | internal/hub/config/config.go::GetYamlConfig | internal/hub/api.go:204 | RequireAuth + requireAdminRole |
| github.com/henrygd/beszel | GET | /api/beszel/agent-connect | "/agent-connect" | internal/hub/agent_connect.go::handleAgentConnect | internal/hub/api.go:206 | X-Token header checked against fingerprints or the universal token |
| github.com/henrygd/beszel | GET | /api/beszel/universal-token | "/universal-token" | internal/hub/api.go::handleUniversalToken | internal/hub/api.go:208 | RequireAuth + excludeReadOnlyRole |
| github.com/henrygd/beszel | POST | /api/beszel/universal-token | "/universal-token" | internal/hub/api.go::handleUniversalToken | internal/hub/api.go:209 | RequireAuth + excludeReadOnlyRole |
| github.com/henrygd/beszel | POST | /api/beszel/api-keys | "/api-keys" | internal/hub/api_keys.go::createApiKey | internal/hub/api.go:211 | RequireAuth + requireSessionToken |
| github.com/henrygd/beszel | POST | /api/beszel/api-keys/revoke | "/api-keys/revoke" | internal/hub/api_keys.go::revokeApiKeys | internal/hub/api.go:212 | RequireAuth + requireSessionToken |
| github.com/henrygd/beszel | POST | /api/beszel/user-alerts | "/user-alerts" | internal/alerts/alerts_api.go::UpsertUserAlerts | internal/hub/api.go:214 | RequireAuth |
| github.com/henrygd/beszel | DELETE | /api/beszel/user-alerts | "/user-alerts" | internal/alerts/alerts_api.go::DeleteUserAlerts | internal/hub/api.go:215 | RequireAuth |
| github.com/henrygd/beszel | POST | /api/beszel/smart/refresh | "/smart/refresh" | internal/hub/api.go::refreshSmartData | internal/hub/api.go:217 | RequireAuth + excludeReadOnlyRole |
| github.com/henrygd/beszel | POST | /api/beszel/zfs/refresh | "/zfs/refresh" | internal/hub/api.go::refreshZfsData | internal/hub/api.go:219 | RequireAuth + excludeReadOnlyRole |
| github.com/henrygd/beszel | GET | /api/beszel/systemd/info | "/systemd/info" | internal/hub/api.go::getSystemdInfo | internal/hub/api.go:221 | RequireAuth |
| github.com/henrygd/beszel | GET | /api/beszel/systemd/logs | "/systemd/logs" | internal/hub/api.go::getSystemdLogs | internal/hub/api.go:223 | RequireAuth |
| github.com/henrygd/beszel | GET | /api/beszel/package-updates | "/package-updates" | internal/hub/api.go::getPackageUpdates | internal/hub/api.go:225 | RequireAuth |
| github.com/henrygd/beszel | GET | /api/beszel/proxmox/guest | "/proxmox/guest" | internal/hub/api.go::getProxmoxGuest | internal/hub/api.go:227 | RequireAuth |
| github.com/henrygd/beszel | GET | /api/beszel/containers/logs | "/containers/logs" | internal/hub/api.go::getContainerLogs | internal/hub/api.go:231 | RequireAuth, unless CONTAINER_DETAILS=false |
| github.com/henrygd/beszel | GET | /api/beszel/containers/info | "/containers/info" | internal/hub/api.go::getContainerInfo | internal/hub/api.go:233 | RequireAuth, unless CONTAINER_DETAILS=false |
| github.com/henrygd/beszel | POST | /mcp | "/mcp" | internal/hub/mcp/mcp.go:59 | internal/hub/mcp/mcp.go:59 | requireAuth (API key or session token), registered for POST, GET and DELETE when MCP=true |
| github.com/henrygd/beszel | GET | /mcp | "/mcp" | internal/hub/mcp/mcp.go:59 | internal/hub/mcp/mcp.go:59 | requireAuth (API key or session token), when MCP=true |
| github.com/henrygd/beszel | DELETE | /mcp | "/mcp" | internal/hub/mcp/mcp.go:59 | internal/hub/mcp/mcp.go:59 | requireAuth (API key or session token), when MCP=true |
| github.com/henrygd/beszel | GET | /api/beszel/agent-connect | agentConnectPath | internal/hub/agent_connect.go::handleAgentConnect | internal/hub/agent_server.go:47 | X-Token header; separate listener started only when AGENT_LISTEN is set |
| github.com/henrygd/beszel | GET | /{path...} |  | internal/hub/server_production.go:28 | internal/hub/server_production.go:28 | none; serves the embedded dashboard and index.html for app routes |

### page

| module | template | title | rendered_by | at | route |
| --- | --- | --- | --- | --- | --- |
| beszel | internal/site/src/components/routes/home.tsx | All systems | internal/site/src/main.tsx:78 | internal/site/src/components/router.tsx:4 | / |
| beszel | internal/site/src/components/routes/containers.tsx | Containers | internal/site/src/main.tsx:82 | internal/site/src/components/router.tsx:5 | /containers |
| beszel | internal/site/src/components/routes/proxmox.tsx | Proxmox | internal/site/src/main.tsx:84 | internal/site/src/components/router.tsx:6 | /proxmox |
| beszel | internal/site/src/components/routes/smart.tsx | S.M.A.R.T. | internal/site/src/main.tsx:86 | internal/site/src/components/router.tsx:7 | /smart |
| beszel | internal/site/src/components/routes/monitors.tsx | Network monitors | internal/site/src/main.tsx:88 | internal/site/src/components/router.tsx:8 | /monitors |
| beszel | internal/site/src/components/routes/system.tsx | System detail | internal/site/src/main.tsx:80 | internal/site/src/components/router.tsx:9 | /system/:id |
| beszel | internal/site/src/components/routes/settings/layout.tsx | Settings (general, notifications, config, tokens, alert-history, heartbeat, api-keys) | internal/site/src/main.tsx:90 | internal/site/src/components/router.tsx:10 | /settings/:name? |
| beszel | internal/site/src/components/login/forgot-pass-form.tsx | Forgot password | internal/site/src/components/login/login.tsx:86 | internal/site/src/components/router.tsx:11 | /forgot-password |
| beszel | internal/site/src/components/login/otp-forms.tsx | One-time password request | internal/site/src/components/login/login.tsx:88 | internal/site/src/components/router.tsx:12 | /request-otp |
| beszel | internal/site/src/components/login/login.tsx | Login or first-run account creation | internal/site/src/main.tsx:108 | internal/site/src/main.tsx:108 | any route without a valid session |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| github.com/henrygd/beszel | internal/cmd/hub/hub.go::main | internal/cmd/hub/hub.go:20 | hub binary: PocketBase serve with the Beszel hub, plus update and health subcommands |
| github.com/henrygd/beszel | internal/cmd/agent/agent.go::main | internal/cmd/agent/agent.go:216 | agent binary: SSH server or WebSocket client, plus health, fingerprint and update subcommands |
| github.com/henrygd/beszel | agent/tools/fetchsmartctl/main.go::main | agent/tools/fetchsmartctl/main.go:21 | go:generate helper that downloads smartctl for Windows builds |

### cli

| name | module | symbol | at |
| --- | --- | --- | --- |
| update | github.com/henrygd/beszel | internal/hub/update.go::Update | internal/cmd/hub/hub.go:62 |
| health | github.com/henrygd/beszel | internal/cmd/hub/hub.go | internal/cmd/hub/hub.go:91 |
| health | github.com/henrygd/beszel | internal/cmd/agent/agent.go | internal/cmd/agent/agent.go:65 |
| fingerprint | github.com/henrygd/beszel | internal/cmd/agent/agent.go | internal/cmd/agent/agent.go:72 |
| update | github.com/henrygd/beszel | agent/update.go::Update | internal/cmd/agent/agent.go:132 |

### scheduled

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/henrygd/beszel | delete old records (8 * * * *) | internal/records/records_deletion.go::DeleteOldRecords | internal/hub/hub.go:154 |
| github.com/henrygd/beszel | create longer records (*/10 * * * *) | internal/records/records.go::CreateLongerRecords | internal/hub/hub.go:156 |
| github.com/henrygd/beszel | heartbeat ping every HEARTBEAT_INTERVAL | internal/hub/heartbeat/heartbeat.go::Start | internal/hub/heartbeat/heartbeat.go:114 |
| github.com/henrygd/beszel | per-system data fetch ticker | internal/hub/systems/system.go::StartUpdater | internal/hub/systems/system.go:139 |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/henrygd/beszel | systems record create, update and delete hooks | internal/hub/systems/system_manager.go::bindEventHooks | internal/hub/systems/system_manager.go:137 |
| github.com/henrygd/beszel | fingerprint token rotated | internal/hub/systems/system_manager.go::onTokenRotated | internal/hub/systems/system_manager.go:142 |
| github.com/henrygd/beszel | realtime subscribe request starting live metrics | internal/hub/systems/system_manager.go::bindEventHooks | internal/hub/systems/system_manager.go:143 |
| github.com/henrygd/beszel | alerts record hooks refreshing the alert cache | internal/alerts/alerts.go::bindEvents | internal/alerts/alerts.go:123 |
| github.com/henrygd/beszel | network_monitors record created | internal/hub/network_monitors.go::bindNetworkMonitorsEvents | internal/hub/network_monitors.go:60 |
| github.com/henrygd/beszel | OAuth2 sign-in assigns the default role | internal/users/users.go::InitializeOAuthUserRole | internal/hub/hub.go:117 |
| github.com/henrygd/beszel | users record created assigns the role | internal/users/users.go::InitializeUserRole | internal/hub/hub.go:118 |
| github.com/henrygd/beszel | auth email hooks (verification, reset, email change, OTP, auth alert) | internal/email/email.go::BindAuthEmails | internal/email/email.go:82 |

### test

| module | what | at | runner | scope |
| --- | --- | --- | --- | --- |
| github.com/henrygd/beszel | go test with the testing build tag over every package; *_test.go files across agent and internal | Makefile:55 | go test | unit |
| beszel | 10 bun:test files in internal/site/tests and internal/site/src/lib; package.json declares no test script | internal/site/tests/utils.test.ts:1 | bun:test | unit |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| beszel | POST | /api/beszel/create-user | internal/site/src/components/login/auth-form.tsx:108 | internal/users/users.go::CreateFirstUser |
| beszel | GET | /api/beszel/first-run | internal/site/src/components/login/load-login.ts:64 | internal/hub/api.go:186 |
| beszel | GET | /api/beszel/info | internal/site/src/main.tsx:48 | internal/hub/api.go::getInfo |
| beszel | GET | /api/beszel/update | internal/site/src/main.tsx:52 | internal/hub/api.go::getUpdate |
| beszel | POST | /api/beszel/test-notification | internal/site/src/components/routes/settings/notifications.tsx:193 | internal/alerts/alerts_api.go::SendTestNotification |
| beszel | GET | /api/beszel/heartbeat-status | internal/site/src/components/routes/settings/heartbeat.tsx:38 | internal/hub/api.go::getHeartbeatStatus |
| beszel | POST | /api/beszel/test-heartbeat | internal/site/src/components/routes/settings/heartbeat.tsx:54 | internal/hub/api.go::testHeartbeat |
| beszel | GET | /api/beszel/config-yaml | internal/site/src/components/routes/settings/config-yaml.tsx:24 | internal/hub/config/config.go::GetYamlConfig |
| github.com/henrygd/beszel | GET | /api/beszel/agent-connect | agent/client.go:221 | internal/hub/agent_connect.go::handleAgentConnect |
| beszel | POST | /api/beszel/universal-token | internal/site/src/components/routes/settings/tokens-fingerprints.tsx:147 | internal/hub/api.go::handleUniversalToken |
| beszel | POST | /api/beszel/api-keys | internal/site/src/components/routes/settings/api-keys.tsx:75 | internal/hub/api_keys.go::createApiKey |
| beszel | POST | /api/beszel/api-keys/revoke | internal/site/src/components/routes/settings/api-keys.tsx:159 | internal/hub/api_keys.go::revokeApiKeys |
| beszel | POST | /api/beszel/user-alerts | internal/site/src/components/alerts/alerts-sheet.tsx:65 | internal/alerts/alerts_api.go::UpsertUserAlerts |
| beszel | DELETE | /api/beszel/user-alerts | internal/site/src/components/alerts/alerts-sheet.tsx:82 | internal/alerts/alerts_api.go::DeleteUserAlerts |
| beszel | POST | /api/beszel/smart/refresh | internal/site/src/components/routes/system/smart-table.tsx:384 | internal/hub/api.go::refreshSmartData |
| beszel | POST | /api/beszel/zfs/refresh | internal/site/src/components/routes/system/storage-pools-table.tsx:519 | internal/hub/api.go::refreshZfsData |
| beszel | GET | /api/beszel/systemd/info | internal/site/src/components/systemd-table/systemd-table.tsx:310 | internal/hub/api.go::getSystemdInfo |
| beszel | GET | /api/beszel/systemd/logs | internal/site/src/components/systemd-table/systemd-table.tsx:40 | internal/hub/api.go::getSystemdLogs |
| beszel | GET | /api/beszel/package-updates | internal/site/src/components/routes/system/package-updates-table.tsx:187 | internal/hub/api.go::getPackageUpdates |
| beszel | GET | /api/beszel/proxmox/guest | internal/site/src/components/proxmox-table/guest-sheet.tsx:67 | internal/hub/api.go::getProxmoxGuest |
| beszel | GET | /api/beszel/containers/logs | internal/site/src/components/containers-table/containers-table.tsx:273 | internal/hub/api.go::getContainerLogs |
| beszel | GET | /api/beszel/containers/info | internal/site/src/components/containers-table/containers-table.tsx:295 | internal/hub/api.go::getContainerInfo |
| github.com/henrygd/beszel | GET | /api/health | internal/cmd/hub/hub.go:110 |  |

## 11. Calls to external services

| method | to | what | caller | used_by |
| --- | --- | --- | --- | --- |
|  | SMTP mail server | alert email through the PocketBase mail client | internal/alerts/alerts.go:288 |  |
|  | Notification services via Shoutrrr | alert message to each configured Shoutrrr URL | internal/alerts/alerts.go:256 | internal/alerts/alerts_api.go:159 |
| GET | github | latest release lookup on api.github.com (gh.beszel.dev mirror with --china-mirrors) | internal/ghupdate/ghupdate.go:404 | internal/ghupdate/ghupdate.go:132, internal/hub/api.go:268 |
| GET | github | download of the release archive for the OS and architecture | internal/ghupdate/ghupdate.go:167 |  |
|  | Heartbeat monitoring endpoint | POST JSON summary or GET/HEAD ping to HEARTBEAT_URL | internal/hub/heartbeat/heartbeat.go:180 |  |
| GET | docker | container list over the Docker or Podman socket | agent/docker.go:143 | agent/docker.go:893 |
|  | docker-hub | registry token and manifest digest for the image update check | agent/docker_registry.go:158 |  |
| GET | GitHub Container Registry | registry token for ghcr.io images | agent/docker_registry.go:182 |  |
|  | Proxmox VE API | cluster resources and guest status with the PVE API token | agent/pve/client.go:141 | agent/pve/client.go:187, agent/pve/client.go:209 |
|  | Probed network targets | HTTP probe; ICMP, TCP and DNS probes from the same switch | agent/network_monitor_probe.go:77 |  |
|  | OAuth2 provider | browser redirect to the provider authorize URL | internal/site/src/components/login/auth-form.tsx:186 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| sqlite/systems | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:645, internal/hub/collections.go:74 | entità | internal/hub/systems/system.go:356, internal/hub/systems/system.go:712, internal/hub/agent_connect.go:290, internal/hub/config/config.go:135, internal/site/src/components/add-system.tsx:104, internal/site/src/components/system-actions-button.tsx:56 | internal/site/src/lib/systemsManager.ts:70, internal/hub/heartbeat/heartbeat.go:206, internal/hub/mcp/mcp.go:150 |
| sqlite/system_stats | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:482 | entità | internal/hub/systems/system.go:283, internal/records/records.go:181, internal/records/records_deletion.go:66 | internal/records/records.go:96, internal/site/src/components/routes/system/use-system-data.ts:270 |
| sqlite/container_stats | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:310 | entità | internal/hub/systems/system.go:302, internal/records/records.go:181, internal/records/records_deletion.go:66 | internal/records/records.go:96, internal/site/src/components/routes/system/use-system-data.ts:271 |
| sqlite/containers | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:915 | entità | internal/hub/systems/system.go:643, internal/records/records_deletion.go:118 | internal/site/src/components/containers-table/containers-table.tsx:71 |
| sqlite/alerts | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:19, internal/hub/collections.go:136 | entità | internal/alerts/alerts_api.go:39, internal/alerts/alerts_system.go:436, internal/alerts/alerts_status.go:145 | internal/alerts/alerts_cache.go:147, internal/site/src/lib/alerts.ts:174 |
| sqlite/alerts_history | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:178 | entità | internal/alerts/alerts_history.go:84, internal/records/records_deletion.go:55 | internal/alerts/alerts_history.go:60, internal/site/src/components/routes/settings/alerts-history-data-table.tsx:79 |
| sqlite/user_settings | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:572 | entità | internal/site/src/lib/api.ts:60, internal/site/src/lib/api.ts:101 | internal/alerts/alerts.go:228, internal/site/src/lib/api.ts:59 |
| sqlite/users | PocketBase auth collection | internal/migrations/0_collections_snapshot_0_20_0.go:776, internal/migrations/initial-settings.go:49 | entità | internal/users/users.go:135, internal/migrations/initial-settings.go:53 | internal/hub/api.go:182, internal/site/src/components/login/auth-form.tsx:114 |
| sqlite/fingerprints | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:400 | entità | internal/hub/agent_connect.go:300, internal/hub/config/config.go:277, internal/site/src/components/add-system.tsx:108, internal/site/src/components/routes/settings/tokens-fingerprints.tsx:386 | internal/hub/agent_connect.go:163, internal/site/src/components/routes/settings/tokens-fingerprints.tsx:73 |
| sqlite/systemd_services | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:1213 | entità | internal/hub/systems/system.go:458, internal/records/records_deletion.go:104 | internal/site/src/components/systemd-table/systemd-table.tsx:77 |
| sqlite/quiet_hours | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:1306, internal/hub/collections.go:163 | entità | internal/site/src/components/routes/settings/quiet-hours.tsx:377, internal/site/src/components/routes/settings/quiet-hours.tsx:375, internal/site/src/components/routes/settings/quiet-hours.tsx:90, internal/records/records_deletion.go:140 | internal/alerts/alerts.go:167, internal/site/src/components/routes/settings/quiet-hours.tsx:68 |
| sqlite/smart_devices | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:1501 | entità | internal/hub/systems/system_smart.go:153, internal/site/src/components/routes/system/smart-table.tsx:398 | internal/site/src/components/routes/system/smart-table.tsx:341 |
| sqlite/system_details | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:1678 | entità | internal/hub/systems/system.go:401 | internal/site/src/components/routes/system/use-system-data.ts:147, internal/hub/mcp/tools.go:352 |
| sqlite/universal_tokens | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:1747 | entità | internal/hub/api.go:347 | internal/hub/agent_connect.go:71, internal/hub/api.go:325 |
| sqlite/zfs_pools | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:1941 | entità | internal/hub/systems/system_zfs.go:160 | internal/site/src/components/routes/system/storage-pools-table.tsx:477 |
| sqlite/network_monitors | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:2141 | entità | internal/site/src/components/network-monitors-table/monitor-dialog.tsx:845, internal/site/src/components/network-monitors-table/network-monitors-table.tsx:223, internal/site/src/components/network-monitors-table/network-monitors-table.tsx:195, internal/hub/network_monitors.go:224 | internal/hub/systems/system_manager.go:383, internal/site/src/lib/use-network-monitors.ts:138 |
| sqlite/network_monitor_stats | PocketBase collection | internal/migrations/0_collections_snapshot_0_20_0.go:2298 | entità | internal/hub/systems/system.go:566, internal/records/records.go:242 | internal/records/records.go:102, internal/site/src/lib/use-network-monitors.ts:72 |
| sqlite/pve_stats | PocketBase collection | internal/migrations/1795826022_proxmox.go:30 | entità | internal/hub/systems/system_proxmox.go:38, internal/records/records.go:181, internal/records/records_deletion.go:66 | internal/records/records.go:96, internal/site/src/components/routes/system/use-system-data.ts:274 |
| sqlite/pve_guests | PocketBase collection | internal/migrations/1795826022_proxmox.go:43 | entità | internal/hub/systems/system_proxmox.go:55, internal/records/records_deletion.go:130 | internal/site/src/components/proxmox-table/proxmox-table.tsx:49 |
| file/beszel_data/id_ed25519 | SSH private key file in the hub data directory | internal/hub/hub.go:174 | entità | internal/hub/hub.go:202 | internal/hub/hub.go:177 |
| file/beszel_data/config.yml | YAML file of systems in the hub data directory | internal/hub/config/config.go:34 | entità |  | internal/hub/config/config.go:35 |
| file/agent_data/fingerprint | agent fingerprint file in the agent data directory | agent/data_dir.go:21 | entità | agent/fingerprint.go:79 | agent/fingerprint.go:66 |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| Makefile:115 | ENV | internal/cmd/hub/hub.go:51 |
| internal/hub/agent_server.go:58 | AGENT_LISTEN | internal/hub/agent_server.go:58 |
| supplemental/docker/same-system/docker-compose.yml:10 | APP_URL | internal/hub/hub.go:140 |
| internal/hub/api.go:88 | AUTO_LOGIN | internal/hub/api.go:88, internal/hub/server.go:70 |
| internal/hub/api.go:194 | CHECK_UPDATES | internal/hub/api.go:194, internal/hub/api.go:256 |
| internal/hub/api.go:229 | CONTAINER_DETAILS | internal/hub/api.go:229 |
| internal/hub/server_production.go:26 | CSP | internal/hub/server_production.go:26 |
| internal/hub/collections.go:28 | DISABLE_PASSWORD_AUTH | internal/hub/collections.go:28 |
| internal/hub/systems/system.go:77, agent/server.go:52 | DISABLE_SSH | internal/hub/systems/system.go:77, agent/server.go:52, agent/connection_manager.go:177, agent/connection_manager.go:391 |
| internal/hub/heartbeat/heartbeat.go:80 | HEARTBEAT_URL | internal/hub/heartbeat/heartbeat.go:80 |
| internal/hub/heartbeat/heartbeat.go:87 | HEARTBEAT_INTERVAL | internal/hub/heartbeat/heartbeat.go:87 |
| internal/hub/heartbeat/heartbeat.go:94 | HEARTBEAT_METHOD | internal/hub/heartbeat/heartbeat.go:94 |
| internal/hub/mcp/mcp.go:28 | MCP | internal/hub/mcp/mcp.go:28 |
| internal/hub/collections.go:40 | MFA_OTP | internal/hub/collections.go:40 |
| internal/users/users.go:31 | OAUTH_DEFAULT_USER_ROLE | internal/users/users.go:31 |
| internal/hub/server.go:67 | OAUTH_DISABLE_POPUP | internal/hub/server.go:67 |
| internal/hub/collections.go:56 | SHARE_ALL_SYSTEMS | internal/hub/collections.go:56, internal/alerts/alerts_api.go:142, internal/hub/mcp/mcp.go:140, internal/hub/systems/system.go:675, internal/hub/systems/system_realtime.go:235 |
| internal/hub/systems/system.go:330 | SYNC_SYSTEM_NAMES | internal/hub/systems/system.go:330 |
| internal/hub/api.go:94 | TRUSTED_AUTH_HEADER | internal/hub/api.go:94, internal/hub/server.go:71 |
| internal/hub/api.go:114 | TRUSTED_PROXY_IPS | internal/hub/api.go:114 |
| internal/hub/collections.go:32 | USER_CREATION | internal/hub/collections.go:32 |
| internal/migrations/initial-settings.go:30 | USER_EMAIL | internal/migrations/initial-settings.go:30 |
| internal/migrations/initial-settings.go:31 | USER_PASSWORD | internal/migrations/initial-settings.go:31 |
| supplemental/docker/agent/docker-compose.yml:20, supplemental/docker/same-system/docker-compose.yml:33, supplemental/helm/beszel-agent/values.yaml:160 | HUB_URL | agent/client.go:78 |
| supplemental/docker/agent/docker-compose.yml:21, supplemental/docker/same-system/docker-compose.yml:34, supplemental/helm/beszel-agent/values.yaml:164 | TOKEN | agent/client.go:115 |
| agent/client.go:120 | TOKEN_FILE | agent/client.go:120 |
| supplemental/docker/agent/docker-compose.yml:19, supplemental/docker/same-system/docker-compose.yml:35, supplemental/helm/beszel-agent/values.yaml:162 | KEY | internal/cmd/agent/agent.go:155 |
| internal/cmd/agent/agent.go:160 | KEY_FILE | internal/cmd/agent/agent.go:160 |
| supplemental/docker/agent/docker-compose.yml:18, supplemental/docker/same-system/docker-compose.yml:32 | LISTEN | agent/server.go:263 |
| supplemental/helm/beszel-agent/values.yaml:158 | PORT | agent/server.go:267 |
| agent/server.go:283 | NETWORK | agent/server.go:283 |
| supplemental/helm/beszel-agent/values.yaml:166 | SYSTEM_NAME | agent/client.go:381 |
| agent/client.go:183 | HUB_HEADERS | agent/client.go:183 |
| agent/client.go:155 | CA_CERT_FILE | agent/client.go:155 |
| agent/client.go:224 | BESZEL_AGENT_ALL_PROXY | agent/client.go:224 |
| agent/connection_manager.go:428 | EXIT_ON_DNS_ERROR | agent/connection_manager.go:428 |
| agent/data_dir.go:21 | DATA_DIR | agent/data_dir.go:21 |
| agent/agent.go:107 | LOG_LEVEL | agent/agent.go:107 |
| agent/agent.go:88 | MEM_CALC | agent/agent.go:88 |
| agent/agent.go:90 | USE_CGROUP | agent/agent.go:90 |
| agent/agent.go:97 | DISK_USAGE_CACHE | agent/agent.go:97 |
| agent/agent.go:133 | SMART_INTERVAL | agent/agent.go:133 |
| agent/agent.go:154 | ZFS_INTERVAL | agent/agent.go:154 |
| agent/docker.go:657 | DOCKER_HOST | agent/docker.go:657 |
| agent/docker.go:693 | DOCKER_TIMEOUT | agent/docker.go:693 |
| agent/docker.go:708 | DOCKER_IMAGE_CHECK | agent/docker.go:708 |
| agent/docker.go:712 | EXCLUDE_CONTAINERS | agent/docker.go:712 |
| agent/docker.go:724 | CONTAINER_NAME_LABEL | agent/docker.go:724 |
| agent/disk.go:377 | FILESYSTEM | agent/disk.go:377 |
| agent/disk.go:421 | EXTRA_FILESYSTEMS | agent/disk.go:421 |
| agent/network.go:97 | NICS | agent/network.go:97 |
| agent/sensors.go:49 | PRIMARY_SENSOR | agent/sensors.go:49 |
| agent/sensors.go:50 | SYS_SENSORS | agent/sensors.go:50 |
| agent/sensors.go:51 | SENSORS | agent/sensors.go:51 |
| agent/sensors.go:53 | SENSORS_TIMEOUT | agent/sensors.go:53 |
| agent/sensors.go:59 | FAN_SENSORS | agent/sensors.go:59 |
| agent/sensors.go:334 | HOST_SYS | agent/sensors.go:334 |
| agent/gpu.go:855 | SKIP_GPU | agent/gpu.go:855, agent/sensors.go:54 |
| agent/gpu.go:785 | NVML | agent/gpu.go:785 |
| agent/gpu.go:793 | AMD_SYSFS | agent/gpu.go:793 |
| agent/gpu.go:870 | GPU_COLLECTOR | agent/gpu.go:870 |
| agent/gpu_intel.go:59 | INTEL_GPU_DEVICE | agent/gpu_intel.go:59 |
| agent/sensors_windows.go:51 | LHM | agent/sensors_windows.go:51 |
| agent/smart.go:160 | SMART_DEVICES | agent/smart.go:160 |
| agent/smart.go:324 | SMART_DEVICES_SEPARATOR | agent/smart.go:324 |
| agent/smart.go:497 | EXCLUDE_SMART | agent/smart.go:497 |
| agent/systemd.go:101 | SKIP_SYSTEMD | agent/systemd.go:101 |
| agent/systemd.go:43 | SKIP_SYSTEMD_LOGS | agent/systemd.go:43 |
| agent/systemd.go:452 | SERVICE_PATTERNS | agent/systemd.go:452 |
| agent/wifi/wifi.go:29 | SKIP_WIFI | agent/wifi/wifi.go:29 |
| agent/package_updates.go:79 | PACKAGE_UPDATES_INTERVAL | agent/package_updates.go:79 |
| agent/proxmox.go:97 | PROXMOX_TOKEN | agent/proxmox.go:97 |
| agent/proxmox.go:101 | PROXMOX_URL | agent/proxmox.go:101 |
| agent/proxmox.go:103 | PROXMOX_INSECURE_TLS | agent/proxmox.go:103 |
| agent/proxmox.go:111 | PROXMOX_NODE | agent/proxmox.go:111 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | needs | in_daodan | also_in | before | note | env | configured_in | shell | runner | scope | evidence | port | port_in | surface | whole_system | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | beszel |  | . | bun, install, --cwd, ./internal/site | project | dichiarato | Makefile:62 | bun install --cwd ./internal/site | Installs the dashboard dependencies with bun from the build-web-ui target. | `{"tools": [{"name": "bun", "at": "Makefile:61"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | beszel |  | . | npm, install, --prefix, ./internal/site | project | dichiarato | Makefile:65 | npm install --prefix ./internal/site | npm fallback of the dashboard install when bun is not on the PATH; resolves from package-lock.json, which disagrees with bun.lock on @lingui versions. | `{"tools": [{"name": "npm", "at": "Makefile:65"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | beszel |  | . | bun, install, --no-save, --cwd, ./internal/site | ci | dichiarato | .github/workflows/release.yml:24 | bun install --no-save --cwd ./internal/site | Installs the dashboard dependencies in the release and Docker image workflows without rewriting the lockfile. | `{"tools": [{"name": "bun", "at": ".github/workflows/release.yml:21"}]}` | not measured | .github/workflows/docker-images.yml:91 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | beszel |  | internal/site | bun, run, sync | project | dichiarato | Makefile:104 | bun run sync | Extracts and compiles the Lingui message catalogues when src/locales/en/en.ts is missing (generate-locales target, run before dev-server). |  | not measured | internal/site/package.json:10 | `[{"root": "internal/site", "argv": ["bun", "install"], "declared_in": "Makefile:104"}]` |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/henrygd/beszel |  | . | go, mod, tidy | project | dichiarato | Makefile:58 | go mod tidy | Tidies go.mod and go.sum; the build-hub, build-agent and build-hub-dev targets depend on it. | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured | .goreleaser.yml:7 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/henrygd/beszel |  | internal | go, mod, download | project | dichiarato | internal/dockerfile_hub:7 | RUN go mod download | Downloads the Go modules in the builder stage of the hub and agent images. |  | not measured | internal/dockerfile_agent:6, internal/dockerfile_agent_alpine:6, internal/dockerfile_agent_intel:6, internal/dockerfile_agent_nvidia:6, internal/dockerfile_agent_nvidia_slim:6 |  | Runs in the image's WORKDIR /app; the build context is the repository root (.github/workflows/docker-images.yml:138), so the module files come from the root. |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/henrygd/beszel |  | . | go, generate, -run, fetchsmartctl, ./agent | project | dichiarato | Makefile:85 | go generate -run fetchsmartctl ./agent | Downloads smartctl.exe for Windows agent builds through the go:generate directive of agent/smart.go (only when OS=windows in the Makefile). | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured | .goreleaser.yml:8 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | beszel |  | . | bun, run, --cwd, ./internal/site, build | project | dichiarato | Makefile:63 | bun run --cwd ./internal/site build | Builds the dashboard into internal/site/dist, which the hub embeds. |  | not measured |  | `[{"root": ".", "argv": ["bun", "install", "--cwd", "./internal/site"], "declared_in": "Makefile:62"}]` |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | beszel |  | . | npm, run, --prefix, ./internal/site, build | project | dichiarato | Makefile:66 | npm run --prefix ./internal/site build | npm fallback of the dashboard build when bun is missing. |  | not measured |  | `[{"root": ".", "argv": ["npm", "install", "--prefix", "./internal/site"], "declared_in": "Makefile:65"}]` |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | beszel |  | internal/site | bun, run, build | project | dichiarato | internal/site/package.json:8 | lingui extract --overwrite && lingui compile && tsc -b && vite build | The package build script: extracts and compiles translations, type-checks and runs vite build into dist. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | beszel |  | . | bun, run, --cwd, ./internal/site, build | ci | dichiarato | .github/workflows/release.yml:27 | bun run --cwd ./internal/site build | Builds the dashboard before goreleaser and before the Docker image builds. |  | not measured | .github/workflows/docker-images.yml:94 | `[{"root": ".", "argv": ["bun", "install", "--no-save", "--cwd", "./internal/site"], "declared_in": ".github/workflows/release.yml:24"}]` |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/henrygd/beszel |  | . | go, build, -o, ./build/beszel_$(OS)_$(ARCH)$(EXE_EXT), -ldflags, -w -s, ./internal/cmd/hub | project | dichiarato | Makefile:93 | go build -o ./build/beszel_$(OS)_$(ARCH)$(EXE_EXT) | Builds the hub binary with the embedded dashboard (build-hub; the web build is skipped with SKIP_WEB=true). | `{"tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured |  | `[{"root": ".", "argv": ["go", "mod", "tidy"], "declared_in": "Makefile:58"}, {"root": ".", "argv": ["bun", "run", "--cwd", "./internal/site", "build"], "declared_in": "Makefile:63"}]` |  | `{"GOOS": "$(OS)", "GOARCH": "$(ARCH)"}` |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/henrygd/beszel |  | . | go, build, $(AGENT_GO_TAGS), -o, ./build/beszel-agent_$(OS)_$(ARCH)$(EXE_EXT), -ldflags, -w -s, ./internal/cmd/agent | project | dichiarato | Makefile:90 | go build $(AGENT_GO_TAGS) -o ./build/beszel-agent_$(OS)_$(ARCH)$(EXE_EXT) | Builds the agent binary; adds the glibc tag for NVML on glibc linux/amd64 hosts and, for OS=windows, first builds the LHM helper and fetches smartctl. |  | not measured |  | `[{"root": ".", "argv": ["go", "mod", "tidy"], "declared_in": "Makefile:58"}, {"root": ".", "argv": ["dotnet", "build", "-c", "Release", "./agent/lhm/beszel_lhm.csproj"], "declared_in": "Makefile:75"}, {"root": ".", "argv": ["go", "generate", "-run", "fetchsmartctl", "./agent"], "declared_in": "Makefile:85"}]` |  | `{"GOOS": "$(OS)", "GOARCH": "$(ARCH)"}` |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/henrygd/beszel |  | . | go, build, -tags, development, -o, ./build/beszel-dev_$(OS)_$(ARCH)$(EXE_EXT), -ldflags, -w -s, ./internal/cmd/hub | project | dichiarato | Makefile:97 | go build -tags development -o ./build/beszel-dev_$(OS)_$(ARCH)$(EXE_EXT) | Builds a development hub that proxies the dashboard to the Vite dev server instead of embedding dist. |  | not measured |  | `[{"root": ".", "argv": ["go", "mod", "tidy"], "declared_in": "Makefile:58"}, {"root": ".", "argv": ["mkdir", "-p", "./internal/site/dist"], "declared_in": "Makefile:96"}]` |  | `{"GOOS": "$(OS)", "GOARCH": "$(ARCH)"}` |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/henrygd/beszel |  | . | make, build | project | dichiarato | Makefile:99 | build: build-agent build-hub | Default make goal: builds the agent and the hub into ./build. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | beszel_lhm |  | . | dotnet, build, -c, Release, ./agent/lhm/beszel_lhm.csproj | project | dichiarato | Makefile:134 | dotnet build -c Release ./agent/lhm/beszel_lhm.csproj | Builds the .NET Framework 4.8 LibreHardwareMonitor helper that the Windows agent embeds. | `{"tools": [{"name": "dotnet", "at": "Makefile:132"}]}` | not measured | Makefile:75 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | beszel_lhm |  | agent | dotnet, build, -c, Release, lhm/beszel_lhm.csproj | project | dichiarato | agent/sensors_windows.go:3 | //go:generate dotnet build -c Release lhm/beszel_lhm.csproj | go:generate directive of the Windows sensors file that builds the LHM helper from the agent folder. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | beszel_lhm |  | . | dotnet, build, -c, Release, ./agent/lhm/beszel_lhm.csproj | ci | dichiarato | .github/workflows/release.yml:41 | dotnet build -c Release ./agent/lhm/beszel_lhm.csproj | Builds the LHM helper in the release workflow with the .NET 9 SDK before goreleaser. | `{"tools": [{"name": "dotnet", "at": ".github/workflows/release.yml:37"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/henrygd/beszel |  | . | goreleaser, release, --clean | ci | dichiarato | .github/workflows/release.yml:50 | args: release --clean | On a v* tag, builds and publishes the hub and agent archives, Debian packages and other release artefacts with goreleaser. |  | not measured |  | `[{"root": ".", "argv": ["bun", "install", "--no-save", "--cwd", "./internal/site"], "declared_in": ".github/workflows/release.yml:24"}, {"root": ".", "argv": ["bun", "run", "--cwd", "./internal/site", "build"], "declared_in": ".github/workflows/release.yml:27"}, {"root": ".", "argv": ["dotnet", "build", "-c", "Release", "./agent/lhm/beszel_lhm.csproj"], "declared_in": ".github/workflows/release.yml:41"}]` |  |  | .goreleaser.yml:10 |  |  |  |  |  |  |  |  |  |
| builds | github.com/henrygd/beszel |  | internal | go, build, -ldflags, -w -s, -o, /beszel, ./internal/cmd/hub | project | dichiarato | internal/dockerfile_hub:23 | go build -ldflags "-w -s" -o /beszel ./internal/cmd/hub | Builds the hub inside the image builder stage; internal/site/dist must already exist in the build context because the Dockerfile does not build the dashboard. |  | not measured |  | `[{"root": "internal", "argv": ["go", "mod", "download"], "declared_in": "internal/dockerfile_hub:7"}, {"root": ".", "argv": ["bun", "run", "--cwd", "./internal/site", "build"], "declared_in": ".github/workflows/docker-images.yml:94"}]` | Runs in the image's WORKDIR /app with the repository root as build context (.github/workflows/docker-images.yml:138). | `{"CGO_ENABLED": "0", "GOOS": "$TARGETOS", "GOARCH": "$TARGETARCH"}` |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/henrygd/beszel |  | internal | go, build, -ldflags, -w -s, -o, /agent, ./internal/cmd/agent | project | dichiarato | internal/dockerfile_agent:18 | go build -ldflags "-w -s" -o /agent ./internal/cmd/agent | Builds the agent inside the builder stage of the scratch, Alpine and Intel agent images. |  | not measured | internal/dockerfile_agent_alpine:16, internal/dockerfile_agent_intel:13 | `[{"root": "internal", "argv": ["go", "mod", "download"], "declared_in": "internal/dockerfile_agent:6"}]` | Runs in the image's WORKDIR /app with the repository root as build context (.github/workflows/docker-images.yml:138). | `{"CGO_ENABLED": "0", "GOOS": "$TARGETOS", "GOARCH": "$TARGETARCH"}` |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/henrygd/beszel |  | internal | go, build, -tags, glibc, -ldflags, -w -s, -o, /agent, ./internal/cmd/agent | project | dichiarato | internal/dockerfile_agent_nvidia:13 | go build -tags glibc -ldflags "-w -s" -o /agent ./internal/cmd/agent | Builds the agent with the glibc tag (NVML support) for the NVIDIA agent images. |  | not measured | internal/dockerfile_agent_nvidia_slim:21 | `[{"root": "internal", "argv": ["go", "mod", "download"], "declared_in": "internal/dockerfile_agent_nvidia:6"}]` | Runs in the image's WORKDIR /app with the repository root as build context (.github/workflows/docker-images.yml:138). | `{"CGO_ENABLED": "0", "GOOS": "$TARGETOS", "GOARCH": "$TARGETARCH"}` |  |  |  |  |  |  |  |  |  |  |
| builds | beszel-hub |  | . | helm, package, $CHART_PATH, --destination, .helm-packages | ci | dichiarato | .github/workflows/helm-charts.yml:84 | helm package "$CHART_PATH" --destination .helm-packages | Packages the hub chart when it changed (matrix over changed charts), before helm push to ghcr.io on main. | `{"env": [{"name": "CHART_PATH", "at": ".github/workflows/helm-charts.yml:78"}], "tools": [{"name": "helm", "at": ".github/workflows/helm-charts.yml:66"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | beszel-agent |  | . | helm, package, $CHART_PATH, --destination, .helm-packages | ci | dichiarato | .github/workflows/helm-charts.yml:84 | helm package "$CHART_PATH" --destination .helm-packages | Packages the agent chart when it changed, before helm push to ghcr.io on main. | `{"env": [{"name": "CHART_PATH", "at": ".github/workflows/helm-charts.yml:78"}], "tools": [{"name": "helm", "at": ".github/workflows/helm-charts.yml:66"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/henrygd/beszel |  | . | go, test, -tags='testing no_ui', ./... | project | dichiarato | Makefile:55 | go test -tags='testing no_ui' ./... | Runs the Go tests of the hub and the agent with the testing tag (in-process PocketBase test apps from internal/tests); no file uses the no_ui tag, so internal/site/dist must exist for the embed to compile. | `{"files": [{"name": "internal/site/dist", "at": "internal/site/embed.go:9"}], "tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured |  | `[{"root": ".", "argv": ["bun", "run", "--cwd", "./internal/site", "build"], "declared_in": "Makefile:63"}]` |  |  |  | yes | go test | unit |  |  |  |  |  |  |
| tests | beszel |  | internal/site | bun, test | convention | dichiarato | internal/site/package.json:2 | "name": "beszel" | Runs the dashboard unit tests with Bun's built-in test runner. |  | not measured |  |  | Ten test files under internal/site/tests and src/lib import from bun:test (internal/site/tests/utils.test.ts:1); package.json declares no test script and no workflow runs them; the package is managed with bun (internal/site/bun.lock). |  |  |  | bun:test | unit | internal/site/tests/utils.test.ts |  |  |  |  |  |
| starts | github.com/henrygd/beszel | Web dashboard | internal/cmd/hub | go, run, -tags, development, ., serve, --http, 0.0.0.0:8090 | project | dichiarato | Makefile:121 | go run -tags development . serve --http 0.0.0.0:8090 | Starts the development hub (PocketBase serve on 8090, ENV=dev) that reverse-proxies the dashboard to Vite; reruns on Go changes when entr is installed. | `{"env": [{"name": "ENV", "at": "Makefile:115"}], "tools": [{"name": "go", "at": "go.mod:3"}], "commands": ["the Vite dev server on localhost:5173 (internal/hub/server_development.go:51), started by make dev-server"]}` | not measured | Makefile:119 | `[{"root": ".", "argv": ["mkdir", "-p", "./internal/site/dist"], "declared_in": "Makefile:117"}]` |  | `{"ENV": "dev"}` |  |  |  |  |  | 8090 | Makefile:121 | web |  |  |
| starts | github.com/henrygd/beszel | Web dashboard | . | make, dev-hub | project | dichiarato | Makefile:116 | dev-hub: | Make target wrapping the development hub start. |  | not measured |  |  |  |  |  |  |  |  |  | 8090 | Makefile:121 | web |  |  |
| starts | beszel | Web dashboard | internal/site | bun, run, dev, --host, 0.0.0.0 | project | dichiarato | Makefile:110 | bun run dev --host 0.0.0.0 | Starts the Vite dev server of the dashboard; the development hub proxies to it. |  | not measured |  | `[{"root": "internal/site", "argv": ["bun", "run", "sync"], "declared_in": "Makefile:104"}]` |  |  |  |  |  |  |  | 5173 | internal/hub/server_development.go:51 | web |  |  |
| starts | beszel | Web dashboard | internal/site | npm, run, dev, --host, 0.0.0.0 | project | dichiarato | Makefile:112 | npm run dev --host 0.0.0.0 | npm fallback of the Vite dev server start. |  | not measured |  |  |  |  |  |  |  |  |  | 5173 | internal/hub/server_development.go:51 | web |  |  |
| starts | beszel | Web dashboard | internal/site | bun, run, dev | project | dichiarato | internal/site/package.json:7 | "dev": "vite --host" | The package dev script: Vite with --host. |  | not measured |  |  |  |  |  |  |  |  |  | 5173 | internal/hub/server_development.go:51 | web |  |  |
| starts | beszel | Web dashboard | . | make, dev-server | project | dichiarato | Makefile:107 | dev-server: generate-locales | Make target that generates locales if missing, then starts the Vite dev server. |  | not measured |  |  |  |  |  |  |  |  |  | 5173 | internal/hub/server_development.go:51 | web |  |  |
| starts | beszel | Web dashboard | internal/site | bun, run, preview | project | dichiarato | internal/site/package.json:9 | "preview": "vite preview" | Serves the built dashboard with vite preview; it has no hub behind it, so API calls fail. |  | not measured |  | `[{"root": "internal/site", "argv": ["bun", "run", "build"], "declared_in": "internal/site/package.json:8"}]` |  |  |  |  |  |  |  |  |  | web |  |  |
| starts | github.com/henrygd/beszel |  | . | go, run, $(AGENT_GO_TAGS), github.com/henrygd/beszel/internal/cmd/agent | project | dichiarato | Makefile:128 | go run $(AGENT_GO_TAGS) github.com/henrygd/beszel/internal/cmd/agent | Starts the agent from source; it exits unless KEY or KEY_FILE gives the hub's public key, then listens for SSH on :45876 and connects to HUB_URL when set. | `{"env": [{"name": "KEY", "at": "Makefile:140"}], "tools": [{"name": "go", "at": "go.mod:3"}]}` | not measured | Makefile:126 |  |  |  |  |  |  |  |  | 45876 | agent/server.go:270 |  |  |  |
| starts | github.com/henrygd/beszel |  | . | make, dev-agent | project | dichiarato | Makefile:124 | dev-agent: | Make target wrapping the agent start from source. | `{"env": [{"name": "KEY", "at": "Makefile:140"}]}` | not measured |  |  |  |  |  |  |  |  |  | 45876 | agent/server.go:270 |  |  |  |
| starts | github.com/henrygd/beszel | Web dashboard | internal | /beszel, serve, --http=0.0.0.0:8090 | project | dichiarato | internal/dockerfile_hub:37 | CMD ["serve", "--http=0.0.0.0:8090"] | Starts the hub in its container with data in the /beszel_data volume. |  | not measured |  | `[{"root": "internal", "argv": ["go", "build", "-ldflags", "-w -s", "-o", "/beszel", "./internal/cmd/hub"], "declared_in": "internal/dockerfile_hub:23"}]` | ENTRYPOINT ["/beszel"] (internal/dockerfile_hub:36) plus this CMD; the final image's WORKDIR is /app. |  |  |  |  |  |  | 8090 | internal/dockerfile_hub:34 | web |  |  |
| starts | github.com/henrygd/beszel |  | internal | /agent | project | dichiarato | internal/dockerfile_agent:38 | ENTRYPOINT ["/agent"] | Starts the agent in its container with data in /var/lib/beszel-agent. | `{"env": [{"name": "KEY", "at": "supplemental/docker/agent/docker-compose.yml:19"}]}` | not measured | internal/dockerfile_agent_alpine:34, internal/dockerfile_agent_intel:28, internal/dockerfile_agent_nvidia:54, internal/dockerfile_agent_nvidia_slim:121 | `[{"root": "internal", "argv": ["go", "build", "-ldflags", "-w -s", "-o", "/agent", "./internal/cmd/agent"], "declared_in": "internal/dockerfile_agent:18"}]` | Same ENTRYPOINT in the five agent images; the builder WORKDIR is /app, and the NVIDIA slim image runs from WORKDIR /var/lib/beszel-agent (internal/dockerfile_agent_nvidia_slim:119). |  |  |  |  |  |  | 45876 | agent/server.go:270 |  |  |  |
| starts | github.com/henrygd/beszel | Web dashboard | supplemental/docker/hub | docker, compose, up | convention | dichiarato | supplemental/docker/hub/docker-compose.yml:4 | services: | Runs the published henrygd/beszel hub image with ./beszel_data mounted. |  | not measured |  |  |  |  |  |  |  |  |  | 8090 | supplemental/docker/hub/docker-compose.yml:10 | web |  |  |
| starts | github.com/henrygd/beszel |  | supplemental/docker/agent | docker, compose, up | convention | dichiarato | supplemental/docker/agent/docker-compose.yml:6 | services: | Runs the published agent image on the host network with the Docker socket mounted; KEY, TOKEN and HUB_URL hold placeholders to replace with the hub's values. | `{"env": [{"name": "KEY", "at": "supplemental/docker/agent/docker-compose.yml:19"}, {"name": "HUB_URL", "at": "supplemental/docker/agent/docker-compose.yml:20"}, {"name": "TOKEN", "at": "supplemental/docker/agent/docker-compose.yml:21"}, {"name": "LISTEN", "at": "supplemental/docker/agent/docker-compose.yml:18"}]}` | not measured |  |  |  |  |  |  |  |  |  | 45876 | supplemental/docker/agent/docker-compose.yml:18 |  |  |  |
| starts |  | Web dashboard | supplemental/docker/same-system | docker, compose, up | convention | dichiarato | supplemental/docker/same-system/docker-compose.yml:4 | services: | Runs hub and agent on one machine; the agent listens on a shared unix socket and connects to the hub over WebSocket. | `{"env": [{"name": "APP_URL", "at": "supplemental/docker/same-system/docker-compose.yml:10"}, {"name": "LISTEN", "at": "supplemental/docker/same-system/docker-compose.yml:32"}, {"name": "HUB_URL", "at": "supplemental/docker/same-system/docker-compose.yml:33"}, {"name": "TOKEN", "at": "supplemental/docker/same-system/docker-compose.yml:34"}, {"name": "KEY", "at": "supplemental/docker/same-system/docker-compose.yml:35"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  | web | yes | `[{"service": "beszel", "port": 8090, "port_in": "supplemental/docker/same-system/docker-compose.yml:12"}]` |
| starts |  | Web dashboard | . | make, -j, dev | project | dichiarato | Makefile:140 | make -j dev | Starts the Vite dev server, the development hub and the agent in parallel (dev: dev-server dev-hub dev-agent), with the hub's public key in KEY. | `{"env": [{"name": "KEY", "at": "Makefile:140"}], "tools": [{"name": "go", "at": "go.mod:3"}, {"name": "bun", "at": "Makefile:109"}]}` | not measured | Makefile:141 |  |  |  |  |  |  |  |  |  |  | web | yes | `[{"service": "hub", "port": 8090, "port_in": "Makefile:121"}, {"service": "dashboard", "port": 5173, "port_in": "internal/hub/server_development.go:51"}, {"service": "agent", "port": 45876, "port_in": "agent/server.go:270"}]` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | env | interactive | port | port_in | surface | before | rests_on | in_daodan | needs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | github.com/henrygd/beszel | Web dashboard | internal/cmd/hub | dlv, debug, ., --build-flags=-tags=development, --, serve, --http, 0.0.0.0:8090 | proposal | proposto | Runs the development hub under the Delve debugger. | No debugger configuration is in the repository; Delve runs the same development hub start that make dev-hub uses, with ENV=dev for PocketBase dev mode. | `{"ENV": "dev"}` | yes | 8090 | Makefile:121 | web | `[{"root": ".", "argv": ["mkdir", "-p", "./internal/site/dist"], "declared_in": "Makefile:117"}]` | Makefile:121, Makefile:115, internal/cmd/hub/hub.go:51 | not measured |  |
| debug | github.com/henrygd/beszel |  | . | dlv, debug, github.com/henrygd/beszel/internal/cmd/agent | proposal | proposto | Runs the agent from source under the Delve debugger. | No debugger configuration is in the repository; Delve is the attach convention of Go and runs the same package that make dev-agent starts with go run. |  | yes | 45876 | agent/server.go:270 |  |  | Makefile:128, agent/server.go:270, go.mod:3 | not measured | `{"env": [{"name": "KEY", "at": "Makefile:140"}]}` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ENV | dev turns on PocketBase development mode for the hub. | no | github.com/henrygd/beszel | starts, debug | internal/cmd/hub/hub.go:51 | no |  | `[{"where": "script", "at": "Makefile:115", "how": "literal"}]` |  |
| AGENT_LISTEN | Address of an optional separate hub listener for agent WebSocket connections; none when empty. | no | github.com/henrygd/beszel | starts | internal/hub/agent_server.go:58 | no |  |  |  |
| APP_URL | Public URL of the hub, stored as the PocketBase application URL. | no | github.com/henrygd/beszel | starts | internal/hub/hub.go:140 | no |  | `[{"where": "compose", "at": "supplemental/docker/same-system/docker-compose.yml:10", "how": "literal"}]` |  |
| AUTO_LOGIN | Email of a user every request is authenticated as. | no | github.com/henrygd/beszel | starts | internal/hub/api.go:88, internal/hub/server.go:70 | no |  |  |  |
| CHECK_UPDATES | true registers /api/beszel/update and the new-version notice. | no | github.com/henrygd/beszel | starts | internal/hub/api.go:194, internal/hub/api.go:256 | no |  |  |  |
| CONTAINER_DETAILS | false removes the container logs and info routes; enabled otherwise. | no | github.com/henrygd/beszel | starts | internal/hub/api.go:229 | no | internal/hub/api.go:229 |  |  |
| CSP | Content-Security-Policy applied when serving the embedded dashboard. | no | github.com/henrygd/beszel | starts | internal/hub/server_production.go:26 | no |  |  |  |
| DISABLE_PASSWORD_AUTH | true disables email and password sign-in for users. | no | github.com/henrygd/beszel | starts | internal/hub/collections.go:28 | no |  |  |  |
| DISABLE_SSH | true disables the SSH transport: no SSH fallback in the hub and no SSH server in the agent. | no | github.com/henrygd/beszel | starts | internal/hub/systems/system.go:77, agent/server.go:52, agent/connection_manager.go:177, agent/connection_manager.go:391 | no |  |  |  |
| HEARTBEAT_URL | URL of an external monitor the hub pings; no heartbeat when empty. | no | github.com/henrygd/beszel | starts | internal/hub/heartbeat/heartbeat.go:80 | no |  |  |  |
| HEARTBEAT_INTERVAL | Seconds between heartbeats (60 by default). | no | github.com/henrygd/beszel | starts | internal/hub/heartbeat/heartbeat.go:87 | no | internal/hub/heartbeat/heartbeat.go:22 |  |  |
| HEARTBEAT_METHOD | HTTP method of the heartbeat: POST by default, GET or HEAD. | no | github.com/henrygd/beszel | starts | internal/hub/heartbeat/heartbeat.go:94 | no | internal/hub/heartbeat/heartbeat.go:93 |  |  |
| MCP | true registers the /mcp endpoint for AI agents. | no | github.com/henrygd/beszel | starts | internal/hub/mcp/mcp.go:28 | no |  |  |  |
| MFA_OTP | true enables one-time passwords on the users collection. | no | github.com/henrygd/beszel | starts | internal/hub/collections.go:40 | no |  |  |  |
| OAUTH_DEFAULT_USER_ROLE | Role of users created by OAuth2 sign-in: user (default) or readonly. | no | github.com/henrygd/beszel | starts | internal/users/users.go:31 | no | internal/users/users.go:39 |  |  |
| OAUTH_DISABLE_POPUP | true tells the dashboard to use a redirect instead of a popup for OAuth2. | no | github.com/henrygd/beszel | starts | internal/hub/server.go:67 | no |  |  |  |
| SHARE_ALL_SYSTEMS | true lets every authenticated user read all systems and their data. | no | github.com/henrygd/beszel | starts | internal/hub/collections.go:56, internal/alerts/alerts_api.go:142, internal/hub/mcp/mcp.go:140, internal/hub/systems/system.go:675, internal/hub/systems/system_realtime.go:235 | no |  |  |  |
| SYNC_SYSTEM_NAMES | true renames each system to the hostname the agent reports. | no | github.com/henrygd/beszel | starts | internal/hub/systems/system.go:330 | no |  |  |  |
| TRUSTED_AUTH_HEADER | Name of a request header whose email value authenticates the user (proxy authentication). | no | github.com/henrygd/beszel | starts | internal/hub/api.go:94, internal/hub/server.go:71 | no |  |  |  |
| TRUSTED_PROXY_IPS | Peers allowed to send the trusted auth header; any peer when empty. | no | github.com/henrygd/beszel | starts | internal/hub/api.go:114 | no |  |  |  |
| USER_CREATION | true lets OAuth2 sign-in create new users. | no | github.com/henrygd/beszel | starts | internal/hub/collections.go:32 | no |  |  |  |
| USER_EMAIL | Email of the superuser created at first start and, with USER_PASSWORD, of an admin user. | no | github.com/henrygd/beszel | starts | internal/migrations/initial-settings.go:30 | no | internal/migrations/initial-settings.go:11 |  |  |
| USER_PASSWORD | Password of the accounts created from USER_EMAIL at first start. | yes | github.com/henrygd/beszel | starts | internal/migrations/initial-settings.go:31 | no |  |  |  |
| AMD_SYSFS | true puts the AMD sysfs GPU collector first. | no | github.com/henrygd/beszel | starts | agent/gpu.go:793 | no |  |  |  |
| BESZEL_AGENT_ALL_PROXY | Proxy for the agent WebSocket connection, copied into ALL_PROXY. | no | github.com/henrygd/beszel | starts | agent/client.go:224 | no |  |  |  |
| CA_CERT_FILE | CA certificate file trusted for the TLS connection to the hub. | no | github.com/henrygd/beszel | starts | agent/client.go:155 | no |  |  |  |
| CONTAINER_NAME_LABEL | Template that builds container display names. | no | github.com/henrygd/beszel | starts | agent/docker.go:724 | no |  |  |  |
| DATA_DIR | Agent data directory, tried before /var/lib/beszel-agent and the home directory. | no | github.com/henrygd/beszel | starts | agent/data_dir.go:21 | no | agent/data_dir.go:32 |  |  |
| DISK_USAGE_CACHE | Duration for which disk usage readings are cached. | no | github.com/henrygd/beszel | starts | agent/agent.go:97 | no |  |  |  |
| DOCKER_HOST | Docker or Podman endpoint; set to empty to disable container monitoring. | no | github.com/henrygd/beszel | starts | agent/docker.go:657 | no | agent/docker.go:870 |  |  |
| DOCKER_IMAGE_CHECK | Turns on the check of container images against their registry. | no | github.com/henrygd/beszel | starts | agent/docker.go:708 | no |  |  |  |
| DOCKER_TIMEOUT | Timeout of Docker API calls, as a Go duration. | no | github.com/henrygd/beszel | starts | agent/docker.go:693 | no | agent/docker.go:692 |  |  |
| EXCLUDE_CONTAINERS | Comma-separated container name patterns that are not monitored. | no | github.com/henrygd/beszel | starts | agent/docker.go:712 | no |  |  |  |
| EXCLUDE_SMART | Devices excluded from SMART collection. | no | github.com/henrygd/beszel | starts | agent/smart.go:497 | no |  |  |  |
| EXIT_ON_DNS_ERROR | true makes the agent exit on a DNS lookup error for the hub. | no | github.com/henrygd/beszel | starts | agent/connection_manager.go:428 | no |  |  |  |
| EXTRA_FILESYSTEMS | Additional filesystems to monitor. | no | github.com/henrygd/beszel | starts | agent/disk.go:421 | no |  |  |  |
| FAN_SENSORS | Fan sensor filter; set and empty skips fans. | no | github.com/henrygd/beszel | starts | agent/sensors.go:59 | no |  |  |  |
| FILESYSTEM | Filesystem entry used as the root disk. | no | github.com/henrygd/beszel | starts | agent/disk.go:377 | no |  |  |  |
| GPU_COLLECTOR | Priority list of GPU collectors to start. | no | github.com/henrygd/beszel | starts | agent/gpu.go:870 | no |  |  |  |
| HOST_SYS | Path returned in place of the default sys path for sensor reads. | no | github.com/henrygd/beszel | starts | agent/sensors.go:334 | no | agent/sensors.go:337 |  |  |
| HUB_HEADERS | Extra HTTP headers the agent sends to the hub, often access-proxy credentials (agent/client.go:191). | yes | github.com/henrygd/beszel | starts | agent/client.go:183 | no |  |  |  |
| HUB_URL | Hub URL for the WebSocket connection; without it the agent only serves SSH. | no | github.com/henrygd/beszel | starts | agent/client.go:78 | no |  | `[{"where": "compose", "at": "supplemental/docker/agent/docker-compose.yml:20", "how": "literal"}, {"where": "compose", "at": "supplemental/docker/same-system/docker-compose.yml:33", "how": "literal"}, {"where": "deployment", "at": "supplemental/helm/beszel-agent/values.yaml:160", "how": "empty"}]` |  |
| INTEL_GPU_DEVICE | Device passed with -d to the Intel GPU tool. | no | github.com/henrygd/beszel | starts | agent/gpu_intel.go:59 | no |  |  |  |
| KEY | The hub's SSH public keys; the agent exits on Linux unless KEY or KEY_FILE provides them. | no | github.com/henrygd/beszel | starts, debug | internal/cmd/agent/agent.go:155 | yes |  | `[{"where": "compose", "at": "supplemental/docker/agent/docker-compose.yml:19", "how": "literal"}, {"where": "compose", "at": "supplemental/docker/same-system/docker-compose.yml:35", "how": "literal"}, {"where": "deployment", "at": "supplemental/helm/beszel-agent/values.yaml:162", "how": "empty"}, {"where": "docs", "at": "Makefile:140", "how": "literal"}]` |  |
| KEY_FILE | File holding the hub's public keys, read when KEY is unset. | no | github.com/henrygd/beszel | starts | internal/cmd/agent/agent.go:160 | no |  |  |  |
| LHM | true uses the embedded LibreHardwareMonitor helper for Windows sensors. | no | github.com/henrygd/beszel | starts | agent/sensors_windows.go:51 | no |  |  |  |
| LISTEN | SSH listen address, port or unix socket path; :45876 by default. | no | github.com/henrygd/beszel | starts | agent/server.go:263 | no | agent/server.go:270 | `[{"where": "compose", "at": "supplemental/docker/agent/docker-compose.yml:18", "how": "literal"}, {"where": "compose", "at": "supplemental/docker/same-system/docker-compose.yml:32", "how": "literal"}]` |  |
| LOG_LEVEL | Agent log level, debug among the accepted values. | no | github.com/henrygd/beszel | starts, debug | agent/agent.go:107 | no |  |  |  |
| MEM_CALC | Memory calculation option stored on the agent at start. | no | github.com/henrygd/beszel | starts | agent/agent.go:88 | no |  |  |  |
| NETWORK | Network of the SSH listener; derived from the address when unset. | no | github.com/henrygd/beszel | starts | agent/server.go:283 | no |  |  |  |
| NICS | Network interface filter. | no | github.com/henrygd/beszel | starts | agent/network.go:97 | no |  |  |  |
| NVML | At run time true puts the NVML collector before nvidia-smi; in the Makefile auto, true or false decides the glibc build tag of the agent. | no | github.com/henrygd/beszel | starts, builds | agent/gpu.go:785, Makefile:33, Makefile:35 | no | Makefile:10 |  |  |
| OS | Target operating system of the Makefile builds, go env GOOS by default. | no | github.com/henrygd/beszel | builds | Makefile:90, Makefile:93 | no | Makefile:2 |  |  |
| ARCH | Target architecture of the Makefile builds, go env GOARCH by default. | no | github.com/henrygd/beszel | builds | Makefile:90, Makefile:93 | no | Makefile:3 |  |  |
| SKIP_WEB | true skips the dashboard build in make build-hub. | no | github.com/henrygd/beszel | builds | Makefile:92 | no | Makefile:5 |  |  |
| IS_FORK | true makes goreleaser skip uploads that only the upstream repository may do. | no | github.com/henrygd/beszel | release | .goreleaser.yml:190, .goreleaser.yml:224, .goreleaser.yml:258 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yml:54", "how": "variable"}]` |  |
| WINGET_TOKEN | Token goreleaser uses for the Winget publication step. | yes | github.com/henrygd/beszel | release | .goreleaser.yml:273 | no |  | `[{"where": "ci", "at": ".github/workflows/release.yml:53", "how": "secret"}]` | Winget manifest publication |
| OCI_REGISTRY | OCI registry the charts are pushed to. | no | beszel-hub, beszel-agent | release | .github/workflows/helm-charts.yml:101, .github/workflows/helm-charts.yml:109 | yes |  | `[{"where": "ci", "at": ".github/workflows/helm-charts.yml:18", "how": "literal"}]` |  |
| GITHUB_TOKEN | GitHub token for the goreleaser uploads (taken from the TOKEN secret when set), the GHCR image login and the Helm registry login. | yes |  | release | .github/workflows/release.yml:52, .github/workflows/docker-images.yml:131, .github/workflows/helm-charts.yml:94 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:52", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-images.yml:131", "how": "secret"}, {"where": "ci", "at": ".github/workflows/helm-charts.yml:93", "how": "secret"}]` |  |
| DOCKERHUB_TOKEN | Docker Hub access token; without it the Docker Hub tags and login are skipped (docker-images.yml:119). | yes |  | release | .github/workflows/docker-images.yml:109, .github/workflows/docker-images.yml:118, .github/workflows/docker-images.yml:123 | no |  | `[{"where": "ci", "at": ".github/workflows/docker-images.yml:123", "how": "secret"}]` | Docker Hub login and image push |
| DOCKERHUB_USERNAME | Docker Hub user name for the image push login. | no |  | release | .github/workflows/docker-images.yml:122 | no |  | `[{"where": "ci", "at": ".github/workflows/docker-images.yml:122", "how": "secret"}]` | Docker Hub login and image push |
| CR_TOKEN | Token for the chart-update pull request after a release; the workflow falls back to the job's github.token. | yes |  | release | .github/workflows/update-helm-charts.yml:24 | no | .github/workflows/update-helm-charts.yml:24 | `[{"where": "ci", "at": ".github/workflows/update-helm-charts.yml:24", "how": "secret"}]` |  |
| AUTOMATION_TOKEN | Job token for the checkout and the gh calls of the chart-update workflow. | yes |  | release | .github/workflows/update-helm-charts.yml:31, .github/workflows/update-helm-charts.yml:78 | yes |  | `[{"where": "ci", "at": ".github/workflows/update-helm-charts.yml:24", "how": "reference"}]` |  |
| GH_TOKEN | Token the gh CLI uses to open or update the chart-update pull request. | yes |  | release | .github/workflows/update-helm-charts.yml:96 | yes |  | `[{"where": "ci", "at": ".github/workflows/update-helm-charts.yml:78", "how": "reference"}]` |  |
| CHART_PATH | Folder of the chart the matrix job packages. | no | beszel-hub, beszel-agent | builds | .github/workflows/helm-charts.yml:84 | yes |  | `[{"where": "ci", "at": ".github/workflows/helm-charts.yml:78", "how": "variable"}]` |  |
| CHART_NAME | Name of the chart the matrix job packages and publishes. | no | beszel-hub, beszel-agent | builds, release | .github/workflows/helm-charts.yml:86, .github/workflows/helm-charts.yml:101 | yes |  | `[{"where": "ci", "at": ".github/workflows/helm-charts.yml:77", "how": "variable"}]` |  |
| PACKAGE_UPDATES_INTERVAL | Interval of the package update check (one hour by default). | no | github.com/henrygd/beszel | starts | agent/package_updates.go:79 | no | agent/package_updates.go:23 |  |  |
| PORT | Legacy listen port, read when LISTEN is unset. | no | github.com/henrygd/beszel | starts | agent/server.go:267 | no | agent/server.go:270 | `[{"where": "deployment", "at": "supplemental/helm/beszel-agent/values.yaml:158", "how": "literal"}, {"where": "deployment", "at": "supplemental/debian/beszel-agent.service:7", "how": "literal"}]` |  |
| PRIMARY_SENSOR | Temperature sensor reported as the primary one. | no | github.com/henrygd/beszel | starts | agent/sensors.go:49 | no |  |  |  |
| PROXMOX_INSECURE_TLS | false verifies the Proxmox TLS certificate; skipped by default. | no | github.com/henrygd/beszel | starts | agent/proxmox.go:103 | no | agent/proxmox.go:102 |  |  |
| PROXMOX_NODE | Proxmox node whose guests are monitored. | no | github.com/henrygd/beszel | starts | agent/proxmox.go:111 | no |  |  |  |
| PROXMOX_TOKEN | Proxmox VE API token; Proxmox monitoring is off when empty. | yes | github.com/henrygd/beszel | starts | agent/proxmox.go:97 | no |  |  | Proxmox guest monitoring |
| PROXMOX_URL | Proxmox VE API URL. | no | github.com/henrygd/beszel | starts | agent/proxmox.go:101 | no | agent/pve/client.go:84 |  |  |
| SENSORS | Temperature sensor filter. | no | github.com/henrygd/beszel | starts | agent/sensors.go:51 | no |  |  |  |
| SENSORS_TIMEOUT | Timeout of a sensor read (2 seconds by default). | no | github.com/henrygd/beszel | starts | agent/sensors.go:53 | no | agent/sensors.go:30 |  |  |
| SERVICE_PATTERNS | Comma-separated systemd unit patterns to monitor. | no | github.com/henrygd/beszel | starts | agent/systemd.go:452 | no |  |  |  |
| SKIP_GPU | true skips GPU collectors, temperatures and fans. | no | github.com/henrygd/beszel | starts | agent/gpu.go:855, agent/sensors.go:54 | no |  |  |  |
| SKIP_SYSTEMD | true turns off systemd service monitoring. | no | github.com/henrygd/beszel | starts | agent/systemd.go:101 | no |  |  |  |
| SKIP_SYSTEMD_LOGS | true stops the agent from serving systemd service logs to the hub. | no | github.com/henrygd/beszel | starts | agent/systemd.go:43 | no |  |  |  |
| SKIP_WIFI | true skips Wi-Fi collection. | no | github.com/henrygd/beszel | starts | agent/wifi/wifi.go:29 | no |  |  |  |
| SMART_DEVICES | Devices to query with smartctl; set and empty disables SMART. | no | github.com/henrygd/beszel | starts | agent/smart.go:160 | no |  |  |  |
| SMART_DEVICES_SEPARATOR | Separator of SMART_DEVICES entries (comma by default). | no | github.com/henrygd/beszel | starts | agent/smart.go:324 | no | agent/smart.go:326 |  |  |
| SMART_INTERVAL | Interval of SMART collection, as a Go duration. | no | github.com/henrygd/beszel | starts | agent/agent.go:133 | no |  |  |  |
| SYS_SENSORS | Read into the agent's sensor configuration with SENSORS and PRIMARY_SENSOR. | no | github.com/henrygd/beszel | starts | agent/sensors.go:50 | no |  |  |  |
| SYSTEM_NAME | System name sent to the hub when a WebSocket agent registers. | no | github.com/henrygd/beszel | starts | agent/client.go:381 | no |  | `[{"where": "deployment", "at": "supplemental/helm/beszel-agent/values.yaml:166", "how": "empty"}]` |  |
| TOKEN | Registration token sent as X-Token; TOKEN or TOKEN_FILE is needed with HUB_URL. | yes | github.com/henrygd/beszel | starts | agent/client.go:115 | no |  | `[{"where": "compose", "at": "supplemental/docker/agent/docker-compose.yml:21", "how": "literal"}, {"where": "compose", "at": "supplemental/docker/same-system/docker-compose.yml:34", "how": "literal"}, {"where": "deployment", "at": "supplemental/helm/beszel-agent/values.yaml:164", "how": "empty"}]` | WebSocket connection to the hub |
| TOKEN_FILE | File holding the registration token, read when TOKEN is unset. | no | github.com/henrygd/beszel | starts | agent/client.go:120 | no |  |  |  |
| USE_CGROUP | true forces the cgroup path for memory readings. | no | github.com/henrygd/beszel | starts | agent/agent.go:90 | no |  |  |  |
| ZFS_INTERVAL | Interval of ZFS pool detail refresh, as a Go duration. | no | github.com/henrygd/beszel | starts | agent/agent.go:154 | no | agent/storage_pool.go:81 |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| beszel | Login screen | form | authWithPassword(email, password) | Email and password sign-in on the users collection; on an empty database the same form creates the first admin through POST /api/beszel/create-user. | internal/site/src/components/login/auth-form.tsx:112 | internal/hub/collections.go:28 | `{"from": "registration", "env": [], "at": "internal/users/users.go:90"}` | every dashboard screen, Beszel API routes behind RequireAuth |  |
| beszel | Login screen | form | authWithPassword(email, password) | With USER_EMAIL and USER_PASSWORD set at the first start, the initial migration creates the superuser and an admin user that can sign in directly. | internal/site/src/components/login/auth-form.tsx:112 | internal/hub/collections.go:28 | `{"from": "seed", "env": ["USER_EMAIL", "USER_PASSWORD"], "at": "internal/migrations/initial-settings.go:30"}` | every dashboard screen |  |
| beszel | Login screen | external provider | .authWithOAuth2(oAuthOpts) | OAuth2 sign-in through providers configured in PocketBase; new users are created only with USER_CREATION=true. | internal/site/src/components/login/auth-form.tsx:168 | internal/hub/hub.go:117 | `{"from": "external", "env": ["USER_CREATION", "OAUTH_DEFAULT_USER_ROLE"], "at": "internal/hub/collections.go:32"}` | every dashboard screen | OAuth2 provider |
| beszel | One-time password screen | form | .authWithOTP(otpId, value, { mfaId }) | One-time password sent by email; needs a configured SMTP server. | internal/site/src/components/login/otp-forms.tsx:19 | internal/hub/collections.go:40 | `{"from": "registration", "env": ["MFA_OTP"], "at": "internal/users/users.go:90"}` | sign-in by emailed code or as second factor |  |
| github.com/henrygd/beszel | Hub connection | token | "X-Token":    []string{client.token} | The agent authenticates its WebSocket to the hub with the token created in the Add system dialog or the universal token. | agent/client.go:233 | internal/hub/agent_connect.go:141 | `{"from": "registration", "env": ["TOKEN", "TOKEN_FILE", "HUB_URL"], "at": "internal/site/src/components/add-system.tsx:110"}` | Agent registration over WebSocket |  |
| github.com/henrygd/beszel | Agent | certificate | PublicKeyHandler: func(ctx ssh.Context, key ssh.PublicKey) bool { | The agent's SSH server accepts only the hub's public key; the hub signs with the id_ed25519 key it generates in its data directory. | agent/server.go:78 | agent/server.go:81 | `{"from": "none", "env": ["KEY", "KEY_FILE"], "at": "internal/cmd/agent/agent.go:155"}` | Periodic metric collection over SSH |  |
| github.com/henrygd/beszel | MCP server | api key | BindFunc(requireAuth) | AI agents call /mcp with a static API key created by a signed-in user in Settings, API keys. | internal/hub/mcp/mcp.go:59 | internal/hub/mcp/mcp.go:67 | `{"from": "registration", "env": ["MCP"], "at": "internal/hub/api_keys.go:70"}` | API key creation and MCP access |  |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| PocketBase built-in admin dashboard (/_/), superuser APIs, logs and backups are not modelled as nodes | they come from the PocketBase library dependency, not from code in this repository; only the collection rules and hooks Beszel adds are modelled (Collection API, Authentication and users) |
| PocketBase sending of auth emails (verification, password reset, OTP) to the SMTP server has no arrow | the send happens inside PocketBase; the repository only restyles the messages through OnMailer hooks (internal/email/email.go:83-87) |
| i18n.yml translation sync and the 34 locale catalogues under internal/site/src/locales are not separate nodes | i18n.yml is a Crowdin file mapping with no workflow in .github that runs it; the catalogues are compiled into the dashboard by lingui and belong to Web dashboard |
| supplemental/licenses, supplemental/guides and supplemental/CHANGELOG.md have no node | third-party licence texts and documentation, not executed |
| agent GPU, sensor, battery, Wi-Fi and disk collectors are grouped in one node | they share one gatherStats entry (agent/agent.go:211) and differ only by platform build tags; splitting them would add nodes without new flows |
| the optional separate agent listener started by AGENT_LISTEN is part of Agent connection gateway, not its own flow | it serves the same GET /api/beszel/agent-connect handler (internal/hub/agent_server.go:47) as the main router |

### Of the graph

| what | class |
| --- | --- |
| The PocketBase collection REST and realtime API (/api/collections/{name}/records, /api/realtime, auth endpoints) and the PocketBase admin UI under /_/ are not enumerated as routes; the dashboard reaches them through the pocketbase JS SDK (pb.collection(...)) | large_surface_not_enumerated |
| Hub to agent requests (GetData, CheckFingerprint, container, SMART, systemd, ZFS, network monitor, package update and Proxmox requests) travel as CBOR messages over WebSocket or SSH and are dispatched by agent/handlers.go:53-63, not as HTTP routes | websocket_rpc |
| GET /api/beszel/getkey (kept for integrations), /mcp (external AI agents) and the separate AGENT_LISTEN listener have no caller inside the repository | no_caller_in_repository |
| /api/beszel/create-user, /api/beszel/update, /api/beszel/containers/* and /mcp are registered only under runtime conditions (no users yet, CHECK_UPDATES=true, CONTAINER_DETAILS not false, MCP=true) | conditional_route |
| In development builds (tag development) the hub reverse-proxies the dashboard to localhost:5173 (internal/hub/server_development.go:51) instead of serving the embedded dist | build_tag_variant |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| beszel | No browser test drives the dashboard | The only dashboard tests are bun:test unit files under internal/site/tests and src/lib; no Playwright, Cypress or similar configuration is tracked. | no_ui_tests |
| github.com/henrygd/beszel | Declared commands that are none of the five kinds: golangci-lint run (Makefile:52), go install golang.org/x/vuln/cmd/govulncheck@latest and govulncheck -show verbose ./... (.github/workflows/vulncheck.yml:25 and :28), go clean (Makefile:48) | Lint, vulnerability scan and clean-up; the closed command kinds have no lint or clean kind. | other_kind |
| beszel | Declared scripts that are none of the five kinds: sync_no_compile and sync_and_purge (internal/site/package.json:11 and :12), which only extract or purge translation catalogues; Biome is configured (internal/site/biome.json) with no script | Translation maintenance and formatting are not test, start, build, prepare or debug commands. | other_kind |
| beszel-hub | helm lint and helm template of each changed chart (.github/workflows/helm-charts.yml:69 and :72), and helm push (:109) | Validation and publication of the chart. The argv is helm lint "${{ matrix.chart.path }}" --set env.KEY=... and helm template "${{ matrix.chart.name }}" "${{ matrix.chart.path }}" --set env.KEY=... > /dev/null; the KEY value is a literal SSH public key (not a credential) and is not copied. | other_kind |
| beszel-agent | helm lint and helm template of each changed chart (.github/workflows/helm-charts.yml:69 and :72), and helm push (:109) | The same matrix job validates and publishes the agent chart. | other_kind |
| beszel_lhm | The LibreHardwareMonitor helper has no tests | agent/lhm holds the csproj and its C# source only; no test project is tracked. | no_tests |
| beszel-hub | The hub chart has a helm test hook (supplemental/helm/beszel-hub/templates/tests/test-beszel-hub-endpoint.yaml:6) but no command runs it | helm test needs the name of an installed release, which no file of the project gives; CI only lints, renders and publishes the chart. | not_established |
| beszel-agent | The agent chart has a helm test hook (supplemental/helm/beszel-agent/templates/tests/test-connection.yaml:8) but no command runs it | helm test needs the name of an installed release, which no file of the project gives; CI only lints, renders and publishes the chart. | not_established |
| beszel_lhm | The helper is not started on its own | The Windows agent embeds the built executable and runs it as a child process (agent/sensors_windows.go:45 and :161). | not_started |
| beszel-hub | No helm install command is declared for the hub chart | The chart is packaged and pushed by CI only; installation is left to the operator. | not_started |
| beszel-agent | No helm install command is declared for the agent chart | The chart is packaged and pushed by CI only; installation is left to the operator. | not_started |
| beszel | No debug command for the dashboard | No debug configuration is tracked and the Vite dev server has no attach convention beyond the browser's own tools. | no_debug |
| beszel | The port of bun run preview (vite preview, internal/site/package.json:9) is not named by any file | internal/site/vite.config.ts sets no preview port and nothing proxies to it; it is Vite's own default. The dev server port 5173 is named by the development proxy target (internal/hub/server_development.go:51). | port_not_declared |
| github.com/henrygd/beszel | Proxmox guest monitoring, OAuth2 sign-in, email OTP and alert emails need external services | PROXMOX_TOKEN for a Proxmox VE API (agent/proxmox.go:97), an OAuth2 provider configured in PocketBase, and an SMTP server (internal/alerts/alerts.go:288). | external_account_required |
| github.com/henrygd/beszel | The no_ui build tag of the Makefile test target (Makefile:55) has no effect | No Go file carries a no_ui constraint and internal/site/embed.go:9 embeds all:dist unconditionally, so go test fails without a built or stubbed internal/site/dist. | not_established |
| github.com/henrygd/beszel | Every hub variable can also be given with the BESZEL_HUB_ prefix and every agent variable with BESZEL_AGENT_; the prefixed names are not listed separately | internal/hub/utils/utils.go:12 and agent/utils/utils.go:18 look up the prefixed name first, then the plain one. | not_established |
