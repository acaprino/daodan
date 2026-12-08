# TeslaMate (`teslamate`)

Written by `python tests/references/case_pages.py` from the references in `examples/teslamate/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/teslamate-org/teslamate |
| commit | 4f4cbfe291d7e85c03fceb02743daeb38d9f7757 |
| licence | AGPL-3.0-or-later |
| why | Self-hosted Tesla vehicle data logger combining an Elixir/Phoenix LiveView web app and telemetry daemon, PostgreSQL database, MQTT/Home Assistant publisher, Grafana dashboard stack, Docusaurus documentation site, Nix flake/NixOS module, and an early Rust CLI port. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 71 |
| flows | 18 |
| flow steps | 107 |
| modules | 6 |
| entry points | 82 |
| routes joined to callers | 29 |
| external calls | 14 |
| stores | 23 |
| declared commands | 55 |
| proposed commands | 2 |
| environment variables | 85 |
| of which secret | 11 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TeslaMate | altro |  |  |  | Self-hosted Tesla vehicle data logger composed of an Elixir/Phoenix web and telemetry application, PostgreSQL schema, Grafana analytics dashboards, documentation site, NixOS/Docker packaging, and an early Rust CLI port. | . | `[{"at": "README.md:1", "has": "TeslaMate"}, {"at": "VERSION:1", "has": "4.6.0-dev"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | TeslaMate | Browser, Server host | Phoenix and Phoenix LiveView web interface, JSON logging-control API, GPX export, legal/health endpoints, esbuild-compiled frontend assets, and Gettext translations. | elixir/lib/teslamate_web, elixir/lib/teslamate_web.ex, elixir/assets, elixir/priv/static, elixir/priv/gettext | `[{"at": "elixir/lib/teslamate_web/endpoint.ex:1", "has": "defmodule TeslaMateWeb.Endpoint"}, {"at": "elixir/lib/teslamate_web/router.ex:1", "has": "defmodule TeslaMateWeb.Router"}]` |  |  |  |  |  |  |
| Telemetry backend | servizio o API |  | TeslaMate | Server host | Elixir/OTP supervision tree polling and streaming Tesla vehicles, persisting telemetry to Postgres, geocoding addresses, resolving SRTM terrain elevations, publishing MQTT/Home Assistant topics, importing TeslaFi CSVs, and checking for updates. | elixir/lib/teslamate, elixir/lib/teslamate.ex, elixir/lib/tesla_api, elixir/lib/tesla_api.ex, elixir/config, elixir/mix.exs, elixir/mix.lock, elixir/test, elixir/.credo.exs, elixir/.dialyzer_ignore.exs, elixir/.formatter.exs, elixir/coveralls.json, VERSION | `[{"at": "elixir/mix.exs:6", "has": "app: :teslamate"}, {"at": "elixir/lib/teslamate/application.ex:1", "has": "defmodule TeslaMate.Application"}]` |  |  |  |  |  |  |
| Database | database |  | TeslaMate | Postgres | Ecto repository, migrations, Cloak encryption vault, and PostgreSQL tables storing vehicles, drives, positions, charging sessions, states, updates, addresses, geo-fences, settings, encrypted API tokens, and import/elevation queues. | elixir/lib/teslamate/repo.ex, elixir/priv/repo, elixir/lib/teslamate/database_check.ex, elixir/lib/teslamate/release.ex, elixir/lib/teslamate/vault.ex, elixir/lib/teslamate/auth/tokens.ex, elixir/lib/teslamate/log, elixir/lib/teslamate/locations/address.ex, elixir/lib/teslamate/locations/geo_fence.ex, elixir/lib/teslamate/settings/car_settings.ex, elixir/lib/teslamate/settings/global_settings.ex, elixir/lib/teslamate/import/run.ex, elixir/lib/teslamate/import/file_checkpoint.ex, elixir/lib/teslamate/import/rejection.ex | `[{"at": "elixir/lib/teslamate/repo.ex:1", "has": "defmodule TeslaMate.Repo"}, {"at": "elixir/config/config.exs:4", "has": "ecto_repos: [TeslaMate.Repo]"}]` |  |  |  |  |  |  |
| Grafana dashboards | applicazione |  | TeslaMate | Browser, Grafana | Provisioned Grafana container image, PostgreSQL datasource config, 24 analytics and reporting dashboards, and the backup/restore API script. | grafana | `[{"at": "grafana/Dockerfile:11", "has": "FROM grafana/grafana:13.3.2"}, {"at": "grafana/datasource.yml:4", "has": "name: TeslaMate"}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | TeslaMate | Browser | Docusaurus documentation site published at docs.teslamate.org covering installation, configuration, maintenance, integrations, and development. | website | `[{"at": "website/package.json:2", "has": "\"name\": \"teslamate\""}, {"at": "website/docusaurus.config.js:4", "has": "https://docs.teslamate.org"}]` |  |  |  |  |  |  |
| Rust CLI port | altro |  | TeslaMate | Server host | Early Rust rewrite (teslamate-rust) providing CLI/env configuration parsing, VERSION embedding, and OpenTelemetry OTLP/gRPC tracing, logging, and metrics export. | rust | `[{"at": "rust/Cargo.toml:2", "has": "name = \"teslamate-rust\""}, {"at": "rust/src/main.rs:15", "has": "async fn main()"}]` |  |  |  |  |  |  |
| Packaging and NixOS module | altro |  | TeslaMate |  | Multi-stage Docker image and entrypoint, Makefile image build targets, Nix flake packages, devenv shell, NixOS service module, and operational scripts. | Dockerfile, .dockerignore, entrypoint.sh, Makefile, flake.nix, flake.lock, nix, treefmt.toml, .envrc, .node-version, .formatter.exs | `[{"at": "Dockerfile:5", "has": "FROM elixir:1.20.4-otp-29"}, {"at": "flake.nix:18", "has": "flake.nixosModules.default"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | TeslaMate |  | GitHub Actions workflows for Elixir, Rust, NixOS VM, linting, REUSE, zizmor, and OSV checks, multi-arch Docker image releases, and scheduled maintenance bots. | .github, .markdownlint.yaml, .typos.toml, REUSE.toml, LICENSES | `[{"at": ".github/workflows/devops.yml:1", "has": "name: DevOps"}, {"at": "REUSE.toml:11", "has": "AGPL-3.0-or-later"}]` |  |  |  |  |  |  |
| Home | schermata |  | Web app | Browser | Live vehicle dashboard displaying per-car state, Leaflet map, range/charging/climate metrics, manual suspend/resume logging buttons, and vehicle reload; redirects to Sign in or Import when required. | elixir/lib/teslamate_web/controllers/car_controller.ex, elixir/lib/teslamate_web/live/car_live, elixir/lib/teslamate_web/components/map_components.ex | `[{"at": "elixir/lib/teslamate_web/router.ex:37", "has": "get \"/\", CarController, :index"}, {"at": "elixir/lib/teslamate_web/live/car_live/index.ex:1", "has": "defmodule TeslaMateWeb.CarLive.Index"}]` | GET / |  |  |  |  |  |
| Sign in | schermata |  | Web app | Browser | LiveView token sign-in page accepting Tesla access and refresh tokens to authenticate TeslaMate against the Tesla API. | elixir/lib/teslamate_web/live/signin_live | `[{"at": "elixir/lib/teslamate_web/router.ex:43", "has": "live \"/sign_in\", SignInLive.Index"}, {"at": "elixir/lib/teslamate_web/live/signin_live/index.ex:15", "has": "gettext(\"Sign in\")"}]` | GET /sign_in |  |  |  |  |  |
| Settings | schermata |  | Web app | Browser | LiveView settings screen managing global units, URLs, UI and address language, theme, per-car sleep and streaming options, vehicle ordering, vehicle discovery, update notice, and sign-out. | elixir/lib/teslamate_web/live/settings_live, elixir/lib/teslamate_web/live/car_title.ex, elixir/lib/teslamate_web/live/vehicle_reload.ex | `[{"at": "elixir/lib/teslamate_web/router.ex:44", "has": "live \"/settings\", SettingsLive.Index"}, {"at": "elixir/lib/teslamate_web/live/settings_live/index.ex:24", "has": "gettext(\"Settings\")"}]` | GET /settings |  |  |  |  |  |
| Geo-Fences | schermata |  | Web app | Browser | LiveView screens to list, delete, create, and edit circular geo-fences on an interactive Leaflet/Geoman map with address search and retroactive charging cost calculation. | elixir/lib/teslamate_web/live/geofence_live | `[{"at": "elixir/lib/teslamate_web/router.ex:45", "has": "live \"/geo-fences\", GeoFenceLive.Index"}, {"at": "elixir/lib/teslamate_web/router.ex:46", "has": "live \"/geo-fences/new\", GeoFenceLive.Form"}]` | GET /geo-fences, GET /geo-fences/new, GET /geo-fences/:id/edit |  |  |  |  |  |
| Charge Cost | schermata |  | Web app | Browser | LiveView form linked from Grafana dashboards to assign total, per-kWh, or per-minute costs to an individual charging process. | elixir/lib/teslamate_web/live/charge_live | `[{"at": "elixir/lib/teslamate_web/router.ex:48", "has": "live \"/charge-cost/:id\", ChargeLive.Cost"}, {"at": "elixir/lib/teslamate_web/live/charge_live/cost.ex:21", "has": "gettext(\"Charge Cost\")"}]` | GET /charge-cost/:id |  |  |  |  |  |
| TeslaFi Import | schermata |  | Web app | Browser | LiveView screen active in import mode to select timezone, start or resume TeslaFi CSV imports, review rejected rows, or discard an interrupted run. | elixir/lib/teslamate_web/live/import_live | `[{"at": "elixir/lib/teslamate_web/router.ex:49", "has": "live \"/import\", ImportLive.Index"}, {"at": "elixir/lib/teslamate_web/live/import_live/index.ex:38", "has": "gettext(\"Import\")"}]` | GET /import |  |  |  |  |  |
| Logging control API | servizio o API |  | Web app |  | JSON HTTP endpoints allowing external automations to manually suspend or resume telemetry logging for a car. | elixir/lib/teslamate_web/controllers/car_controller.ex, elixir/lib/teslamate_web/controllers/fallback_controller.ex, elixir/lib/teslamate_web/views/car_view.ex, elixir/lib/teslamate_web/views/changeset_view.ex | `[{"at": "elixir/lib/teslamate_web/router.ex:56", "has": "put \"/car/:id/logging/resume\""}, {"at": "elixir/lib/teslamate_web/router.ex:57", "has": "put \"/car/:id/logging/suspend\""}]` | PUT /api/car/:id/logging/resume, PUT /api/car/:id/logging/suspend |  |  |  |  |  |
| Drive GPX export | servizio o API |  | Web app |  | HTTP endpoint exporting a recorded drive and its ordered GPS positions as a downloadable GPX XML file. | elixir/lib/teslamate_web/controllers/drive_controller.ex, elixir/lib/teslamate_web/views/drive_view.ex, elixir/lib/teslamate_web/templates/drive/gpx.xml.eex, elixir/lib/teslamate_web/templates/layout/root.xml.eex | `[{"at": "elixir/lib/teslamate_web/router.ex:38", "has": "get \"/drive/:id/gpx\", DriveController, :gpx"}, {"at": "elixir/lib/teslamate_web/controllers/drive_controller.ex:10", "has": "def gpx(conn"}]` | GET /drive/:id/gpx |  |  |  |  |  |
| Legal and health endpoints | servizio o API |  | Web app |  | Plain-text endpoints serving the embedded NOTICE and LICENSE texts plus the /health_check readiness plug. | elixir/lib/teslamate_web/controllers/legal_controller.ex, elixir/lib/teslamate_web/health_check.ex | `[{"at": "elixir/lib/teslamate_web/router.ex:39", "has": "get \"/notice\", LegalController, :notice"}, {"at": "elixir/lib/teslamate_web/health_check.ex:6", "has": "request_path: \"/health_check\""}]` | GET /notice, GET /license, GET /health_check |  |  |  |  |  |
| Phoenix web endpoint | servizio o API |  | Web app |  | Plug/Cowboy HTTP and LiveView WebSocket endpoint, browser/API router pipelines, locale negotiation plug, root layout with Grafana dashboard navigation, and error views. | elixir/lib/teslamate_web/endpoint.ex, elixir/lib/teslamate_web/router.ex, elixir/lib/teslamate_web/plugs/locale.ex, elixir/lib/teslamate_web/live/init_assigns.ex, elixir/lib/teslamate_web/templates/layout, elixir/lib/teslamate_web/views/layout_view.ex, elixir/lib/teslamate_web/views/error_view.ex, elixir/lib/teslamate_web/views/error_helpers.ex, elixir/lib/teslamate_web/gettext.ex, elixir/lib/teslamate_web.ex | `[{"at": "elixir/lib/teslamate_web/endpoint.ex:13", "has": "socket \"/live\", Phoenix.LiveView.Socket"}, {"at": "elixir/lib/teslamate_web/router.ex:6", "has": "pipeline :browser"}]` |  |  |  |  |  |  |
| Frontend assets | filesystem |  | Web app |  | JavaScript LiveView hooks (Leaflet maps, modals, theme selector), Bulma/Sass stylesheets compiled by esbuild, and static icons served by Plug.Static. | elixir/assets, elixir/priv/static | `[{"at": "elixir/assets/scripts/build.js:6", "has": "ENTRY_FILE = \"app.js\""}, {"at": "elixir/lib/teslamate_web/endpoint.ex:16", "has": "plug Plug.Static"}]` |  |  |  |  |  |  |
| Browser session | entità |  | Web app | Browser | Signed Phoenix session cookie (_teslamate_key) storing the negotiated UI locale, cached global settings struct, and LiveView CSRF token. | store:cookie/_teslamate_key | `[{"at": "elixir/lib/teslamate_web/endpoint.ex:6", "has": "key: \"_teslamate_key\""}, {"at": "elixir/lib/teslamate_web/router.ex:71", "has": "put_session(conn, :settings, settings)"}]` |  |  |  |  |  |  |
| Tesla API gateway | autenticazione |  | Telemetry backend |  | GenServer and TeslaApi HTTP/WebSocket client managing OAuth2 token sign-in, encrypted storage, periodic refresh, circuit breaking via Fuse, Finch connection pools, REST polling, and WebSocket streaming. | elixir/lib/teslamate/api.ex, elixir/lib/teslamate/auth.ex, elixir/lib/teslamate/http.ex, elixir/lib/tesla_api, elixir/lib/tesla_api.ex | `[{"at": "elixir/lib/teslamate/api.ex:1", "has": "defmodule TeslaMate.Api"}, {"at": "elixir/lib/tesla_api/vehicle.ex:1", "has": "defmodule TeslaApi.Vehicle"}]` |  |  |  |  |  |  |
| Vehicle logger | funzionalità |  | Telemetry backend |  | Vehicle supervisor and per-car GenStateMachine orchestrating online, driving, charging, asleep, offline, updating, and suspended states, recording telemetry via TeslaMate.Log, and broadcasting summaries over Phoenix.PubSub. | elixir/lib/teslamate/vehicles.ex, elixir/lib/teslamate/vehicles/vehicle.ex, elixir/lib/teslamate/vehicles/vehicle, elixir/lib/teslamate/log.ex, elixir/lib/teslamate/convert.ex, elixir/lib/teslamate/custom_expressions.ex | `[{"at": "elixir/lib/teslamate/vehicles.ex:1", "has": "defmodule TeslaMate.Vehicles"}, {"at": "elixir/lib/teslamate/vehicles/vehicle.ex:1", "has": "defmodule TeslaMate.Vehicles.Vehicle"}]` |  |  |  |  |  |  |
| MQTT publisher | coda |  | Telemetry backend |  | Tortoise311 MQTT client, per-car summary subscribers publishing retained telemetry topics, and Home Assistant MQTT auto-discovery publisher. | elixir/lib/teslamate/mqtt.ex, elixir/lib/teslamate/mqtt | `[{"at": "elixir/lib/teslamate/mqtt.ex:1", "has": "defmodule TeslaMate.Mqtt"}, {"at": "elixir/lib/teslamate/mqtt/pubsub/home_assistant.ex:1", "has": "defmodule TeslaMate.Mqtt.PubSub.HomeAssistant"}]` |  |  |  |  |  |  |
| Geocoding and geo-fences | funzionalità |  | Telemetry backend |  | Rate-limited Nominatim reverse-geocoding and localization client, geo-fence CRUD and spatial matching, and retroactive charging cost calculation. | elixir/lib/teslamate/locations.ex, elixir/lib/teslamate/locations/geocoder.ex, elixir/lib/teslamate/mutex.ex | `[{"at": "elixir/lib/teslamate/locations.ex:1", "has": "defmodule TeslaMate.Locations"}, {"at": "elixir/lib/teslamate/locations/geocoder.ex:4", "has": "https://nominatim.openstreetmap.org"}]` |  |  |  |  |  |  |
| Settings service | funzionalità |  | Telemetry backend |  | Context updating global and per-car settings, triggering efficiency recalculation and Nominatim address re-localization, and broadcasting car setting changes. | elixir/lib/teslamate/settings.ex | `[{"at": "elixir/lib/teslamate/settings.ex:1", "has": "defmodule TeslaMate.Settings"}, {"at": "elixir/lib/teslamate/settings.ex:51", "has": "def update_global_settings"}]` |  |  |  |  |  |  |
| Terrain elevation service | funzionalità |  | Telemetry backend |  | GenStateMachine resolving GPS coordinates to terrain elevation via the SRTM library and local disk tile cache. | elixir/lib/teslamate/terrain.ex | `[{"at": "elixir/lib/teslamate/terrain.ex:1", "has": "defmodule TeslaMate.Terrain"}, {"at": "elixir/lib/teslamate/terrain.ex:160", "has": ":get_elevation"}]` |  |  |  |  |  |  |
| SRTM tile cache | filesystem |  | Telemetry backend |  | Runtime directory (SRTM_CACHE, default .srtm_cache) caching downloaded SRTM elevation tiles on disk. | elixir/config/runtime.exs, elixir/lib/teslamate/terrain.ex | `[{"at": "elixir/config/runtime.exs:210", "has": "SRTM_CACHE"}, {"at": "elixir/lib/teslamate/terrain.ex:160", "has": "disk_cache_path: cache_path()"}]` |  |  |  |  |  |  |
| Terrain elevation repair job | lavoro a orario |  | Telemetry backend |  | Periodic GenServer running every 6 hours to backfill missing position elevations and drive ascent/descent totals from terrain_elevation_queue. | elixir/lib/teslamate/terrain/repair.ex | `[{"at": "elixir/lib/teslamate/terrain/repair.ex:30", "has": "@interval :timer.hours(6)"}, {"at": "elixir/lib/teslamate/terrain/repair.ex:57", "has": ":get_terrain_elevation_drives"}]` |  |  |  |  |  |  |
| Address repair job | lavoro a orario |  | Telemetry backend |  | Hourly GenServer backfilling missing addresses on completed drives and charging processes via Nominatim. | elixir/lib/teslamate/repair.ex | `[{"at": "elixir/lib/teslamate/repair.ex:29", "has": ":timer.hours(1)"}, {"at": "elixir/lib/teslamate/repair.ex:122", "has": "Locations.find_address(position)"}]` |  |  |  |  |  |  |
| Update checker | lavoro a orario |  | Telemetry backend |  | Periodic GenServer polling GitHub Releases 5 minutes after startup and every 72 hours thereafter to detect newer TeslaMate releases. | elixir/lib/teslamate/updater.ex, elixir/lib/teslamate/version.ex, elixir/lib/teslamate/version/revision.ex | `[{"at": "elixir/lib/teslamate/updater.ex:39", "has": ":timer.hours(72)"}, {"at": "elixir/lib/teslamate/updater.ex:93", "has": "/repos/teslamate-org/teslamate/releases/latest"}]` |  |  |  |  |  |  |
| TeslaFi CSV importer | funzionalità |  | Telemetry backend |  | GenStateMachine parsing historical TeslaFi CSV files from IMPORT_DIR through a fake Tesla API into the vehicle logger with resumable checkpoints and rejection tracking. | elixir/lib/teslamate/import.ex, elixir/lib/teslamate/import | `[{"at": "elixir/lib/teslamate/import.ex:1", "has": "defmodule TeslaMate.Import"}, {"at": "elixir/lib/teslamate/import.ex:516", "has": "Vehicle.start_link("}]` |  |  |  |  |  |  |
| Import directory | filesystem |  | Telemetry backend |  | Runtime directory (IMPORT_DIR, default import) scanned at startup for TeslaFi CSV files and fallback encryption key recovery. | elixir/config/runtime.exs, elixir/lib/teslamate/import.ex, elixir/lib/teslamate/vault.ex | `[{"at": "elixir/config/runtime.exs:207", "has": "IMPORT_DIR"}, {"at": "elixir/lib/teslamate/import.ex:184", "has": "case File.ls(path)"}]` |  |  |  |  |  |  |
| OTP application supervisor | altro |  | Telemetry backend |  | Application entrypoint verifying PostgreSQL compatibility and supervising the live logging or CSV import process tree. | elixir/lib/teslamate/application.ex, elixir/lib/teslamate.ex, elixir/lib/teslamate/dependency.ex, elixir/config, elixir/mix.exs, elixir/mix.lock | `[{"at": "elixir/lib/teslamate/application.ex:14", "has": "TeslaMate.DatabaseCheck.check_postgres_version()"}, {"at": "elixir/lib/teslamate/application.ex:16", "has": "Supervisor.start_link(children()"}]` |  |  |  |  |  |  |
| Car | entità |  | Database | Database | Registered Tesla vehicle record including VIN, model, trim, battery/efficiency metadata, and display priority. | elixir/lib/teslamate/log/car.ex, store:postgres/cars | `[{"at": "elixir/lib/teslamate/log/car.ex:10", "has": "schema \"cars\" do"}]` |  |  |  |  |  |  |
| Drive | entità |  | Database | Database | Recorded driving trip linking start/end positions, addresses, geo-fences, distance, duration, speeds, and elevation deltas. | elixir/lib/teslamate/log/drive.ex, store:postgres/drives | `[{"at": "elixir/lib/teslamate/log/drive.ex:8", "has": "schema \"drives\" do"}]` |  |  |  |  |  |  |
| Position | entità |  | Database | Database | Time-series GPS coordinate, battery, speed, power, temperature, odometer, and elevation telemetry sample. | elixir/lib/teslamate/log/position.ex, store:postgres/positions | `[{"at": "elixir/lib/teslamate/log/position.ex:7", "has": "schema \"positions\" do"}]` |  |  |  |  |  |  |
| Charging process | entità |  | Database | Database | Charging session summary (charging_processes) and its individual charge telemetry samples (charges), including energy, location, and cost. | elixir/lib/teslamate/log/charging_process.ex, elixir/lib/teslamate/log/charge.ex, store:postgres/charging_processes, store:postgres/charges | `[{"at": "elixir/lib/teslamate/log/charging_process.ex:8", "has": "schema \"charging_processes\" do"}, {"at": "elixir/lib/teslamate/log/charge.ex:7", "has": "schema \"charges\" do"}]` |  |  |  |  |  |  |
| Vehicle state | entità |  | Database | Database | Historical intervals recording whether a vehicle was online, offline, or asleep. | elixir/lib/teslamate/log/state.ex, store:postgres/states | `[{"at": "elixir/lib/teslamate/log/state.ex:7", "has": "schema \"states\" do"}]` |  |  |  |  |  |  |
| Software update | entità |  | Database | Database | Vehicle firmware update records tracking start date, completion date, and installed software version. | elixir/lib/teslamate/log/update.ex, store:postgres/updates | `[{"at": "elixir/lib/teslamate/log/update.ex:7", "has": "schema \"updates\" do"}]` |  |  |  |  |  |  |
| Address | entità |  | Database | Database | Cached OpenStreetMap Nominatim address record shared across drives and charging processes. | elixir/lib/teslamate/locations/address.ex, store:postgres/addresses | `[{"at": "elixir/lib/teslamate/locations/address.ex:5", "has": "schema \"addresses\" do"}]` |  |  |  |  |  |  |
| Geo-fence | entità |  | Database | Database | User-defined circular location with name, radius, optional billing mode, session fee, and cost per unit. | elixir/lib/teslamate/locations/geo_fence.ex, store:postgres/geofences | `[{"at": "elixir/lib/teslamate/locations/geo_fence.ex:6", "has": "schema \"geofences\" do"}]` |  |  |  |  |  |  |
| Settings record | entità |  | Database | Database | Global preferences (units, theme, language, base and Grafana URLs) and per-vehicle logging, sleep, and streaming settings. | elixir/lib/teslamate/settings/global_settings.ex, elixir/lib/teslamate/settings/car_settings.ex, store:postgres/settings, store:postgres/car_settings | `[{"at": "elixir/lib/teslamate/settings/global_settings.ex:5", "has": "schema \"settings\" do"}, {"at": "elixir/lib/teslamate/settings/car_settings.ex:7", "has": "schema \"car_settings\" do"}]` |  |  |  |  |  |  |
| API tokens | entità |  | Database | Database | AES-256-GCM Cloak-encrypted Tesla OAuth2 access and refresh tokens persisted in the tokens table. | elixir/lib/teslamate/auth/tokens.ex, elixir/lib/teslamate/vault.ex, store:postgres/tokens | `[{"at": "elixir/lib/teslamate/auth/tokens.ex:10", "has": "schema \"tokens\" do"}, {"at": "elixir/lib/teslamate/vault.ex:38", "has": "Cloak.Ciphers.AES.GCM"}]` |  |  |  |  |  |  |
| Import checkpoint | entità |  | Database | Database | Resumable CSV import state tracking runs, completed file fingerprints, and rejected CSV rows. | elixir/lib/teslamate/import/run.ex, elixir/lib/teslamate/import/file_checkpoint.ex, elixir/lib/teslamate/import/rejection.ex, store:postgres/import_runs, store:postgres/import_file_checkpoints, store:postgres/import_rejections | `[{"at": "elixir/lib/teslamate/import/run.ex:8", "has": "schema \"import_runs\" do"}, {"at": "elixir/lib/teslamate/import/file_checkpoint.ex:8", "has": "schema \"import_file_checkpoints\" do"}]` |  |  |  |  |  |  |
| Terrain elevation queue | entità |  | Database | Database | Queue table of completed drives awaiting background SRTM elevation backfill. | elixir/priv/repo/migrations/20261102130000_create_terrain_elevation_queue.exs, store:postgres/terrain_elevation_queue | `[{"at": "elixir/priv/repo/migrations/20261102130000_create_terrain_elevation_queue.exs:12", "has": "create table(:terrain_elevation_queue"}]` |  |  |  |  |  |  |
| Analytics dashboards | schermata |  | Grafana dashboards | Browser, Grafana | 24 pre-provisioned Grafana dashboards (overview, drives, charges, battery health, efficiency, trip, reports, and internal detail views) querying Postgres directly and linking back to TeslaMate. | grafana/dashboards, grafana/dashboards.yml, grafana/datasource.yml | `[{"at": "grafana/dashboards.yml:6", "has": "folder: TeslaMate"}, {"at": "grafana/dashboards/overview.json:135", "has": "FROM positions"}]` |  |  |  |  |  |  |
| Dashboard sync script | altro |  | Grafana dashboards |  | Bash utility backing up and restoring Grafana dashboard JSON definitions via the Grafana HTTP API. | grafana/dashboards.sh | `[{"at": "grafana/dashboards.sh:56", "has": "backup) backup ;;"}, {"at": "grafana/dashboards.sh:57", "has": "restore) restore ;;"}]` |  |  |  |  |  |  |
| CI workflows | altro |  | Repository automation | Github Actions | DevOps CI pipeline executing Elixir ExUnit tests, Dialyzer, NixOS VM integration tests, Rust tests and Clippy, treefmt linting, REUSE, zizmor, typos, and OSV vulnerability scanning. | .github/workflows/devops.yml, .github/workflows/elixir_test.yml, .github/workflows/elixir_dep_verification_and_static_analysis.yml, .github/workflows/nix_test.yml, .github/workflows/rust_test.yml, .github/workflows/rust_static_analysis.yml, .github/workflows/ensure_linting.yml, .github/workflows/reuse.yml, .github/workflows/github_actions_security.yml, .github/workflows/spell_check.yml, .github/workflows/osv-scanner.yml, .github/workflows/check_paths.yml, .github/workflows/check_if_pr_from_outside_repo.yml, .github/actions/setup-elixir-and-cache-deps, .github/actions/setup-nix | `[{"at": ".github/workflows/elixir_test.yml:52", "has": "mix test --warnings-as-errors"}, {"at": ".github/workflows/rust_test.yml:24", "has": "nix build .#teslamate-rust"}]` |  |  |  |  |  |  |
| Container release workflows | altro |  | Repository automation | Github Actions | Multi-arch Docker Buildx workflows building, signing, and publishing teslamate and teslamate/grafana images to Docker Hub and GitHub Container Registry. | .github/workflows/buildx.yml, .github/workflows/ghcr_build.yml, .github/workflows/ghcr_cleanup.yml, .github/workflows/ghcr_purge.yml, .github/actions/build, .github/actions/grafana, .github/actions/merge | `[{"at": ".github/workflows/buildx.yml:71", "has": "uses: $/.github/actions/build"}, {"at": ".github/actions/grafana/action.yml:39", "has": "file: grafana/Dockerfile"}]` |  |  |  |  |  |  |
| Scheduled maintenance workflows | lavoro a orario |  | Repository automation | Github Actions | Scheduled repository maintenance updating flake.lock and Nix hashes, pruning Actions caches, marking stale issues, and configuring Dependabot. | .github/workflows/update-flake-lock.yml, .github/workflows/update-nix-hashes.yml, .github/workflows/cleanup_caches.yml, .github/workflows/cleanup_largest_caches.yml, .github/workflows/stale.yml, .github/dependabot.yml | `[{"at": ".github/workflows/update-flake-lock.yml:1", "has": "name:"}, {"at": ".github/dependabot.yml:1", "has": "version: 2"}]` |  |  |  |  |  |  |
| Tesla owner | attore | external |  |  | Self-hosted TeslaMate operator signing in with Tesla API tokens, viewing live vehicle dashboards and Grafana analytics, configuring settings/geo-fences/charge costs, and running CSV imports. |  | `[{"at": "elixir/lib/teslamate_web/live/signin_live/index.ex:15", "has": "gettext(\"Sign in\")"}]` |  | elixir/lib/teslamate_web/live/signin_live/index.ex:15, elixir/lib/teslamate_web/live/car_live/index.ex:18 |  |  |  |  |
| Developer | attore | external |  |  | Contributor or maintainer running tests, local dev servers, Nix builds, Docker builds, and pushing changes to GitHub. |  | `[{"at": "website/docs/development.mdx:113", "has": "iex -S mix phx.server"}]` |  | Makefile:14, website/docs/development.mdx:113 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser rendering the Phoenix LiveView UI, Leaflet maps, Grafana dashboards, and Docusaurus docs. |  | `[{"at": "elixir/assets/js/app.js:13", "has": "new LiveSocket(window.LIVE_PATH"}]` |  | elixir/lib/teslamate_web/templates/layout/root.html.heex:6, elixir/assets/js/app.js:13 |  |  |  |  |
| Server host | dispositivo | external |  |  | Linux or NixOS host (or Docker runtime) hosting the TeslaMate BEAM release, PostgreSQL, Mosquitto, Grafana, and Rust CLI. |  | `[{"at": "Dockerfile:64", "has": "FROM debian:trixie-slim AS app"}]` |  | Dockerfile:64, nix/module.nix:214 |  |  |  |  |
| Postgres | database | external |  |  | PostgreSQL 16-19 server storing all TeslaMate telemetry, settings, tokens, and queried directly by Grafana. |  | `[{"at": "elixir/config/runtime.exs:117", "has": "config :teslamate, TeslaMate.Repo"}, {"at": "grafana/datasource.yml:5", "has": "type: postgres"}]` |  | elixir/config/runtime.exs:117, grafana/datasource.yml:5, nix/module.nix:304 | postgresql | provider | relational database server | TCP or Unix socket SQL connection via Postgrex and Grafana Postgres datasource |
| Grafana | servizio o API | external |  |  | Grafana server rendering the provisioned TeslaMate dashboards on port 3000. |  | `[{"at": "grafana/Dockerfile:11", "has": "FROM grafana/grafana:13.3.2"}]` |  | grafana/Dockerfile:11, grafana/dashboards.sh:18, nix/module.nix:379 | grafana | provider | analytics and dashboard server | containerized or NixOS-managed Grafana 13.3.2 instance provisioned with dashboards and Postgres datasource |
| MQTT broker | coda | external |  |  | External MQTT broker (typically Eclipse Mosquitto) distributing TeslaMate vehicle telemetry and Home Assistant discovery messages. |  | `[{"at": "elixir/lib/teslamate/mqtt.ex:56", "has": "port: opts[:port] \|\| 1883"}]` |  | elixir/lib/teslamate/mqtt.ex:56, nix/flake-modules/devenv.nix:88, website/docs/installation/docker.md:69 |  | provider | MQTT message broker | MQTT 3.1.1 over TCP/1883 or TLS/8883 via Tortoise311 (Eclipse Mosquitto in Docker and devenv) |
| Home Assistant | servizio o API | external |  |  | Home Assistant instance discovering TeslaMate vehicle entities and subscribing to MQTT telemetry topics. |  | `[{"at": "elixir/config/runtime.exs:199", "has": "MQTT_HOME_ASSISTANT_DISCOVERY"}]` |  | elixir/lib/teslamate/mqtt/pubsub/home_assistant.ex:1, elixir/config/runtime.exs:199 |  | piattaforma di integrazione | smart-home platform receiving vehicle sensors | MQTT auto-discovery configuration and retained telemetry topics |
| Tesla Auth | autenticazione | external |  |  | Tesla OAuth2 authentication server (auth.tesla.com, overridable via TESLA_AUTH_HOST) refreshing access and refresh tokens. |  | `[{"at": "elixir/lib/tesla_api/auth.ex:16", "has": "https://auth.tesla.com"}]` |  | elixir/lib/tesla_api/auth.ex:16, elixir/lib/tesla_api/auth/refresh.ex:29 |  | piattaforma di integrazione | Tesla OAuth2 token refresh service | HTTPS POST requests to /oauth2/v3/token |
| Tesla Owner API | servizio o API | external |  |  | Tesla Owner REST API (owner-api.teslamotors.com or owner-api.vn.cloud.tesla.cn) providing vehicle lists and vehicle_data snapshots. |  | `[{"at": "elixir/lib/tesla_api/vehicle.ex:34", "has": "/api/1/products"}, {"at": "elixir/lib/tesla_api/vehicle.ex:61", "has": "/api/1/vehicles/#{id}/vehicle_data"}]` |  | elixir/lib/tesla_api/vehicle.ex:31, elixir/lib/tesla_api/vehicle.ex:61 |  | piattaforma di integrazione | vehicle discovery and telemetry REST API | HTTPS GET requests with bearer token via Finch/Tesla |
| Tesla Streaming API | servizio o API | external |  |  | Tesla streaming WebSocket server (streaming.vn.teslamotors.com or streaming.vn.cloud.tesla.cn) pushing high-frequency position and speed frames. |  | `[{"at": "elixir/lib/tesla_api/stream.ex:44", "has": "wss://streaming.vn.teslamotors.com"}]` |  | elixir/lib/tesla_api/stream.ex:44, elixir/lib/tesla_api/stream.ex:47 |  | piattaforma di integrazione | real-time driving telemetry WebSocket feed | WebSocket connection over WSS via WebSockex |
| OpenStreetMap Nominatim | servizio o API | external |  |  | Nominatim geocoding API (nominatim.openstreetmap.org, overridable via NOMINATIM_API_HOST) converting coordinates to localized addresses. |  | `[{"at": "elixir/lib/teslamate/locations/geocoder.ex:4", "has": "https://nominatim.openstreetmap.org"}]` |  | elixir/lib/teslamate/locations/geocoder.ex:4, elixir/lib/teslamate/locations.ex:38 |  | provider | reverse geocoding and address localization | rate-limited HTTPS GET requests to /reverse and /lookup |
| OpenStreetMap Tile Server | servizio o API | external |  |  | OpenStreetMap tile server (tile.openstreetmap.org) supplying map tiles for vehicle location, charge cost, and geo-fence maps. |  | `[{"at": "elixir/lib/teslamate_web/components/map_components.ex:10", "has": "https://tile.openstreetmap.org/{z}/{x}/{y}.png"}]` |  | elixir/lib/teslamate_web/components/map_components.ex:10, elixir/assets/js/hooks.js:210 |  | provider | standard map tile imagery | HTTPS tile requests loaded directly by Leaflet in the browser |
| Google Maps | servizio o API | external |  |  | Google Maps tile servers for the optional satellite hybrid layer on geo-fence editing maps, plus outbound coordinate links. |  | `[{"at": "elixir/assets/js/hooks.js:214", "has": "http://{s}.google.com/vt/lyrs=s,h"}]` |  | elixir/assets/js/hooks.js:214, elixir/lib/teslamate_web/live/car_live/summary.html.heex:126 | gcp.maps | provider | hybrid satellite map tiles and external map links | HTTP tile requests in Leaflet geo-fence editor and browser links |
| SRTM elevation data | servizio o API | external |  |  | Remote SRTM HGT elevation tile source fetched on demand by the SRTM client for position elevation lookups. |  | `[{"at": "elixir/lib/teslamate/terrain.ex:160", "has": "call(srtm, :get_elevation"}]` |  | elixir/lib/teslamate/terrain.ex:68, elixir/lib/teslamate/terrain.ex:160 |  | provider | terrain elevation tile source | HTTPS tile downloads via the SRTM Hex library cached in SRTM_CACHE |
| GitHub | servizio o API | external |  |  | GitHub REST API queried by TeslaMate.Updater for release checks and GitHub Container Registry hosting multi-arch images. |  | `[{"at": "elixir/lib/teslamate/updater.ex:11", "has": "https://api.github.com"}]` |  | elixir/lib/teslamate/updater.ex:11, .github/actions/build/action.yml:74 | github | provider | release update API and OCI container registry (ghcr.io) | HTTPS GET to api.github.com and Docker pushes to ghcr.io |
| OpenTelemetry Collector | servizio o API | external |  |  | Optional OpenTelemetry OTLP/gRPC collector receiving traces, metrics, and logs from teslamate-rust. |  | `[{"at": "rust/src/logging.rs:127", "has": "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT"}]` |  | rust/src/logging.rs:86, rust/src/logging.rs:127 | otel-collector | provider | telemetry receiver for the Rust CLI port | OTLP over gRPC via Tonic when OTEL_EXPORTER_OTLP_* endpoints are configured |
| Github Actions | servizio o API | external |  |  | GitHub Actions runners executing tests, static analysis, NixOS VM tests, security scans, and image builds. |  | `[{"at": ".github/workflows/elixir_test.yml:18", "has": "runs-on: ubuntu-24.04"}]` |  | .github/workflows/devops.yml:1, .github/workflows/elixir_test.yml:18 | github.actions | provider | CI/CD workflow runner | workflow definitions triggered by repository pushes, pull requests, and schedules |
| Docker Hub | altro | external |  |  | Docker Hub hosting the elixir, debian, grafana, postgres, and eclipse-mosquitto base images and published teslamate images. |  | `[{"at": "Dockerfile:5", "has": "FROM elixir:1.20.4-otp-29"}]` |  | Dockerfile:5, grafana/Dockerfile:11, .github/actions/build/action.yml:69 | docker-hub | provider | base image registry and release image repository | Docker image pulls at build time and multi-arch pushes in buildx.yml |
| Dependabot | servizio o API | external |  |  | GitHub Dependabot opening update PRs for Mix, npm, Cargo, Docker, and GitHub Actions dependencies. |  | `[{"at": ".github/dependabot.yml:2", "has": "updates:"}]` |  | .github/dependabot.yml | dependabot | provider | automated dependency update bot | repository configuration file .github/dependabot.yml |

## 4. Flows

### Tesla account sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Tesla owner, Sign in, Tesla API gateway, Tesla Auth, API tokens, Vehicle logger, Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign in | Sign in form submit on GET /sign_in |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API tokens | encrypted Tesla OAuth2 tokens saved in tokens table |
| state change | Vehicle logger | vehicle processes restarted against the signed-in account |
| shown value | Home | browser redirected to / dashboard |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tesla owner | Sign in | access and refresh token submission | attiva | elixir/lib/teslamate_web/live/signin_live/index.html.heex:8 | phx-submit="sign_in" |
| 2 | Sign in | Tesla API gateway | submitted access and refresh tokens | chiama | elixir/lib/teslamate_web/live/signin_live/index.ex:47 | call(api, :sign_in, [tokens]) |
| 3 | Tesla API gateway | Tesla Auth | OAuth2 refresh grant to verify and rotate tokens | chiama | elixir/lib/teslamate/api.ex:145 | Auth.refresh( |
| 4 | Tesla API gateway | API tokens | Cloak-encrypted access and refresh tokens | scrive | elixir/lib/teslamate/api.ex:150 | call(state.deps.auth, :save, [auth]) |
| 5 | Tesla API gateway | Vehicle logger | restart signal to discover and start vehicle processes | chiama | elixir/lib/teslamate/api.ex:151 | call(state.deps.vehicles, :restart) |
| 6 | Sign in | Home | post-sign-in redirect with flash notice | chiama | elixir/lib/teslamate_web/live/signin_live/index.ex:89 | redirect(to: Routes.car_path(socket, :index)) |

### Tesla token refresh

| field | value |
| --- | --- |
| area | accesso e identità |
| types | operativo, tecnico |
| nodes | Tesla API gateway, API tokens, Tesla Auth |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Tesla API gateway | Process.send_after(:refresh_auth) scheduled from token expiry |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API tokens | refreshed tokens persisted and cached in ETS |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API tokens | Tesla API gateway | stored encrypted access and refresh tokens on boot | legge | elixir/lib/teslamate/api.ex:111 | call(deps.auth, :get_tokens) |
| 2 | Tesla API gateway | Tesla Auth | scheduled OAuth2 refresh_token POST request | chiama | elixir/lib/teslamate/api.ex:190 | case Auth.refresh(tokens) |
| 3 | Tesla API gateway | API tokens | rotated encrypted access and refresh tokens | scrive | elixir/lib/teslamate/api.ex:193 | call(state.deps.auth, :save, [refreshed_tokens]) |

### Tesla account sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Tesla owner, Settings, Tesla API gateway, API tokens, Vehicle logger, Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Sign out button on GET /settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API tokens | tokens table cleared |
| state change | Vehicle logger | vehicle logging processes stopped |
| shown value | Home | browser redirected to / and then /sign_in |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tesla owner | Settings | click on sign out | attiva | elixir/lib/teslamate_web/live/settings_live/index.html.heex:501 | phx-click="sign_out" |
| 2 | Settings | Tesla API gateway | sign-out call | chiama | elixir/lib/teslamate_web/live/settings_live/index.ex:112 | Api.sign_out() |
| 3 | Tesla API gateway | API tokens | deletion of stored tokens | scrive | elixir/lib/teslamate/api.ex:179 | call(state.deps.auth, :delete_tokens) |
| 4 | Tesla API gateway | Vehicle logger | restart signal clearing running vehicle loggers | chiama | elixir/lib/teslamate/api.ex:180 | call(state.deps.vehicles, :restart) |
| 5 | Settings | Home | redirect to / which forwards to /sign_in | chiama | elixir/lib/teslamate_web/live/settings_live/index.ex:113 | redirect(socket, to: Routes.car_path(socket, :index)) |

### Vehicle telemetry polling and streaming

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo, dati |
| nodes | Vehicle logger, Tesla API gateway, Tesla Owner API, Tesla Streaming API, Geocoding and geo-fences, Terrain elevation service, SRTM tile cache, SRTM elevation data, Car, Drive, Position, Charging process, Vehicle state, Software update, Geo-fence, Terrain elevation queue |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Vehicle logger | state_timeout :fetch polling timer and WebSocket stream frames |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Drive | drives opened, updated, and closed in Postgres |
| state change | Position | telemetry positions inserted into Postgres |
| state change | Charging process | charging processes and charges recorded |
| state change | Vehicle state | vehicle availability state intervals persisted |
| state change | Software update | firmware update history recorded |
| state change | Terrain elevation queue | drives lacking elevation queued for backfill |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Vehicle logger | Tesla API gateway | periodic vehicle state and data fetch | chiama | elixir/lib/teslamate/vehicles/vehicle.ex:1909 | call(deps.api, :get_vehicle_with_state, [id]) |
| 2 | Tesla API gateway | Tesla Owner API | GET /api/1/products and /api/1/vehicles/:id/vehicle_data | chiama | elixir/lib/tesla_api/vehicle.ex:61 | /api/1/vehicles/#{id}/vehicle_data |
| 3 | Vehicle logger | Tesla API gateway | WebSocket streaming subscription request | chiama | elixir/lib/teslamate/vehicles/vehicle.ex:2406 | call(data.deps.api, :stream |
| 4 | Tesla API gateway | Tesla Streaming API | data:subscribe_oauth WebSocket frame | chiama | elixir/lib/tesla_api/stream.ex:93 | msg_type: "data:subscribe_oauth" |
| 5 | Geo-fence | Geocoding and geo-fences | active geo-fences for coordinate matching | legge | elixir/lib/teslamate/locations.ex:236 | \|> Repo.one() |
| 6 | Vehicle logger | Geocoding and geo-fences | vehicle latitude and longitude | chiama | elixir/lib/teslamate/vehicles/vehicle.ex:1773 | call(deps.locations, :find_geofence |
| 7 | Vehicle logger | Terrain elevation service | position coordinates for elevation lookup | chiama | elixir/lib/teslamate/vehicles/vehicle.ex:1962 | @terrain.get_elevation( |
| 8 | Terrain elevation service | SRTM elevation data | on-demand SRTM tile download when missing from disk | chiama | elixir/lib/teslamate/terrain.ex:160 | call(srtm, :get_elevation |
| 9 | Terrain elevation service | SRTM tile cache | cached SRTM elevation tile files | scrive | elixir/lib/teslamate/terrain.ex:160 | disk_cache_path: cache_path() |
| 10 | Vehicle logger | Car | discovered vehicle metadata and efficiency | scrive | elixir/lib/teslamate/vehicles.ex:323 | Log.create_or_update_car() |
| 11 | Vehicle logger | Vehicle state | online, offline, and asleep state intervals | scrive | elixir/lib/teslamate/vehicles/vehicle.ex:1153 | call(data.deps.log, :start_state |
| 12 | Vehicle logger | Drive | started and closed drive summaries | scrive | elixir/lib/teslamate/vehicles/vehicle.ex:2234 | call(deps.log, :start_drive, [car]) |
| 13 | Vehicle logger | Position | polled and streamed GPS/battery/speed positions | scrive | elixir/lib/teslamate/vehicles/vehicle.ex:783 | call(data.deps.log, :insert_position |
| 14 | Vehicle logger | Charging process | charging session lifecycle and charge telemetry rows | scrive | elixir/lib/teslamate/vehicles/vehicle.ex:1253 | call(data.deps.log, :start_charging_process |
| 15 | Vehicle logger | Software update | firmware update start and completion records | scrive | elixir/lib/teslamate/vehicles/vehicle.ex:1219 | call(data.deps.log, :start_update |
| 16 | Vehicle logger | Terrain elevation queue | closed drive IDs with positions missing elevation | scrive | elixir/lib/teslamate/log.ex:479 | Repo.insert_all(@terrain_elevation_queue |

### Live vehicle summary and logging control

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Tesla owner, Home, Logging control API, Vehicle logger, Car, OpenStreetMap Tile Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Home | GET / and LiveView phx-click controls |
| rotta | Logging control API | PUT /api/car/:id/logging/suspend and PUT /api/car/:id/logging/resume |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Vehicle logger | car polling suspended to allow sleep or resumed |
| shown value | Home | real-time vehicle telemetry card updated in the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tesla owner | Home | page open and suspend/resume/reload actions | attiva | elixir/lib/teslamate_web/live/car_live/summary.html.heex:512 | phx_click: "suspend_logging" |
| 2 | Tesla owner | Logging control API | PUT /api/car/:id/logging/suspend or /resume | chiama | elixir/lib/teslamate_web/router.ex:57 | put "/car/:id/logging/suspend" |
| 3 | Car | Logging control API | car record lookup by ID | legge | elixir/lib/teslamate_web/controllers/car_controller.ex:25 | Log.get_car!(id) |
| 4 | Logging control API | Vehicle logger | suspend_logging or resume_logging call | chiama | elixir/lib/teslamate_web/controllers/car_controller.ex:27 | Vehicles.suspend_logging(car.id) |
| 5 | Home | Vehicle logger | LiveView subscription and suspend/resume/discover calls | chiama | elixir/lib/teslamate_web/live/car_live/summary.ex:67 | Vehicles.suspend_logging(socket.assigns.car.id) |
| 6 | Vehicle logger | Home | live Vehicle.Summary updates over Phoenix.PubSub | trasferisce | elixir/lib/teslamate_web/live/car_live/summary.ex:21 | Vehicles.subscribe_to_summary(car.id) |
| 7 | Home | OpenStreetMap Tile Server | Leaflet map tile requests for current car location | usa | elixir/lib/teslamate_web/components/map_components.ex:10 | https://tile.openstreetmap.org/{z}/{x}/{y}.png |
| 8 | Home | Tesla owner | live vehicle status card, map, and state timers | trasferisce | elixir/lib/teslamate_web/live/car_live/summary.ex:86 | def handle_info(%Summary{since: since} |

### Geo-fence editing and retroactive cost calculation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Tesla owner, Geo-Fences, Geocoding and geo-fences, Geo-fence, Charging process, OpenStreetMap Tile Server, Google Maps |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Geo-Fences | Geo-fence form submit, delete button, and calc-costs modal confirmation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Geo-fence | geo-fence created, updated, or deleted |
| state change | Charging process | historical charging process costs updated for matching sessions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tesla owner | Geo-Fences | create, edit, delete, and cost calculation modal actions | attiva | elixir/lib/teslamate_web/live/geofence_live/form.html.heex:21 | phx-submit="save" |
| 2 | Geo-Fences | OpenStreetMap Tile Server | base OSM map tiles in Leaflet editor | usa | elixir/lib/teslamate_web/live/geofence_live/form.html.heex:36 | data-tile-layer={tile_layer()} |
| 3 | Geo-Fences | Google Maps | optional hybrid satellite map tiles in Leaflet editor | usa | elixir/assets/js/hooks.js:214 | http://{s}.google.com/vt/lyrs=s,h |
| 4 | Geo-Fences | Geocoding and geo-fences | create/update/delete geo-fence and calculate_charge_costs calls | chiama | elixir/lib/teslamate_web/live/geofence_live/form.ex:159 | Locations.create_geofence(params) |
| 5 | Geocoding and geo-fences | Geo-fence | persisted circular geo-fence coordinates, radius, and tariff | scrive | elixir/lib/teslamate/locations.ex:256 | GeoFence.changeset(attrs) \|> Repo.insert() |
| 6 | Geocoding and geo-fences | Charging process | retroactively computed charging costs inside the geo-fence | scrive | elixir/lib/teslamate/locations.ex:338 | Repo.query(query, [id]) |

### Charge cost editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Tesla owner, Charge Cost, Vehicle logger, Charging process |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Charge Cost | GET /charge-cost/:id and save form submission |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Charging process | charging_processes.cost updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tesla owner | Charge Cost | total, per-kWh, or per-minute cost form submission | attiva | elixir/lib/teslamate_web/live/charge_live/cost.html.heex:8 | phx-submit="save" |
| 2 | Charging process | Charge Cost | charging process energy, duration, and existing cost | legge | elixir/lib/teslamate_web/live/charge_live/cost.ex:17 | Log.get_charging_process!(id) |
| 3 | Charge Cost | Vehicle logger | updated cost attributes for Log.update_charging_process | chiama | elixir/lib/teslamate_web/live/charge_live/cost.ex:86 | Log.update_charging_process( |
| 4 | Vehicle logger | Charging process | updated cost field persisted in charging_processes | scrive | elixir/lib/teslamate/log.ex:666 | \|> Repo.update() |

### Drive GPX export

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Tesla owner, Drive GPX export, Drive, Position |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Drive GPX export | GET /drive/:id/gpx |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Drive GPX export | application/xml GPX attachment or 404 when drive is absent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tesla owner | Drive GPX export | GET /drive/:id/gpx download request | attiva | elixir/lib/teslamate_web/router.ex:38 | get "/drive/:id/gpx" |
| 2 | Drive | Drive GPX export | drive metadata record | legge | elixir/lib/teslamate_web/controllers/drive_controller.ex:13 | \|> Repo.get(id) |
| 3 | Position | Drive GPX export | chronologically ordered GPS trackpoints for the drive | legge | elixir/lib/teslamate_web/controllers/drive_controller.ex:14 | Repo.preload(positions: |
| 4 | Drive GPX export | Tesla owner | GPX 1.1 XML file attachment | trasferisce | elixir/lib/teslamate_web/controllers/drive_controller.ex:28 | render("gpx.xml", drive: drive) |

### Grafana analytics visualization

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Tesla owner, Phoenix web endpoint, Analytics dashboards, Postgres, Charge Cost, Geo-Fences, Drive GPX export |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Phoenix web endpoint | Dashboards dropdown link in root navbar |
| rotta | Analytics dashboards | Direct open of Grafana on port 3000 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Analytics dashboards | vehicle analytics charts and cross-links back into TeslaMate |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tesla owner | Phoenix web endpoint | selection of a dashboard in the TeslaMate navbar menu | attiva | elixir/lib/teslamate_web/templates/layout/root.html.heex:102 | "#{grafana_url}/d/#{uid}" |
| 2 | Phoenix web endpoint | Analytics dashboards | browser navigation to Grafana dashboard UID | chiama | elixir/lib/teslamate_web/templates/layout/root.html.heex:102 | "#{grafana_url}/d/#{uid}" |
| 3 | Postgres | Analytics dashboards | SQL telemetry query results across cars, drives, positions, charges, states, and settings | legge | grafana/dashboards/overview.json:135 | FROM positions |
| 4 | Analytics dashboards | Charge Cost | deep link to /charge-cost/:id | chiama | grafana/dashboards/charges.json:681 | ${base_url:raw}/charge-cost/ |
| 5 | Analytics dashboards | Geo-Fences | deep link to /geo-fences/new or /geo-fences/:id/edit | chiama | grafana/dashboards/locations.json:1025 | ${base_url:raw}/geo-fences/ |
| 6 | Analytics dashboards | Drive GPX export | deep link to /drive/:id/gpx | chiama | grafana/dashboards/internal/drive-details.json:38 | ${base_url:raw}/drive/$drive_id/gpx |
| 7 | Analytics dashboards | Tesla owner | rendered Grafana charts, maps, and statistics panels | trasferisce | grafana/dashboards.yml:6 | folder: TeslaMate |

### TeslaFi CSV import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Tesla owner, TeslaFi Import, TeslaFi CSV importer, Import directory, Import checkpoint, Vehicle logger, Address repair job |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | TeslaFi Import | Import submit button on GET /import |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Import checkpoint | import run marked complete with per-file checkpoints |
| state change | Vehicle logger | historical drives, positions, charges, and states logged |
| state change | Address repair job | address geocoding repair triggered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tesla owner | TeslaFi Import | timezone selection and import start or discard action | attiva | elixir/lib/teslamate_web/live/import_live/index.html.heex:126 | phx-submit="import" |
| 2 | TeslaFi Import | TeslaFi CSV importer | Import.run(timezone) or discard_interrupted_run call | chiama | elixir/lib/teslamate_web/live/import_live/index.ex:61 | Import.run(tz) |
| 3 | Import directory | TeslaFi CSV importer | TeslaFi CSV files on disk | legge | elixir/lib/teslamate/import.ex:184 | case File.ls(path) |
| 4 | TeslaFi CSV importer | Import checkpoint | run status, completed file fingerprints, and rejected rows | scrive | elixir/lib/teslamate/import.ex:270 | Checkpoint.complete_file(run_id, file_id) |
| 5 | TeslaFi CSV importer | Vehicle logger | parsed historical rows replayed via FakeApi into Vehicle | chiama | elixir/lib/teslamate/import.ex:516 | Vehicle.start_link( |
| 6 | TeslaFi CSV importer | Address repair job | trigger to geocode newly imported drives and charges | chiama | elixir/lib/teslamate/import.ex:271 | Repair.trigger_run() |

### Global and vehicle settings update

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Tesla owner, Settings, Settings service, Settings record, Geocoding and geo-fences, OpenStreetMap Nominatim, Address, Car, Vehicle logger, Browser session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Settings | Settings forms, move_car buttons, and UI language selector on GET /settings |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Settings record | settings or car_settings table updated |
| state change | Address | cached addresses refreshed in chosen language |
| state change | Car | car efficiencies or display priorities updated |
| state change | Vehicle logger | running vehicle loggers receive updated sleep/streaming settings |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Tesla owner | Settings | global setting, per-car setting, language, or car order change | attiva | elixir/lib/teslamate_web/live/settings_live/index.html.heex:268 | id="global_settings" phx-change="change" |
| 2 | Settings | Settings service | update_global_settings or update_car_settings call | chiama | elixir/lib/teslamate_web/live/settings_live/index.ex:73 | Settings.update_global_settings(settings, params) |
| 3 | Settings service | Settings record | persisted global_settings or car_settings update | scrive | elixir/lib/teslamate/settings.ex:72 | Repo.update(changeset) |
| 4 | Settings service | Geocoding and geo-fences | address re-localization request on language change | chiama | elixir/lib/teslamate/settings.ex:63 | Locations.fetch_localized_addresses(lang) |
| 5 | Geocoding and geo-fences | OpenStreetMap Nominatim | GET /lookup and /reverse with new Accept-Language | chiama | elixir/lib/teslamate/locations.ex:102 | @geocoder.details(addresses, lang) |
| 6 | Geocoding and geo-fences | Address | updated localized address names | scrive | elixir/lib/teslamate/settings.ex:74 | Locations.update_addresses(addresses) |
| 7 | Settings service | Car | recalculated vehicle efficiencies when preferred range changes | scrive | elixir/lib/teslamate/settings.ex:113 | Log.recalculate_efficiencies(new) |
| 8 | Settings service | Vehicle logger | PubSub car setting broadcast or restart on enable toggle | chiama | elixir/lib/teslamate/settings.ex:125 | Phoenix.PubSub.broadcast(TeslaMate.PubSub |
| 9 | Settings | Browser session | persisted UI locale and updated settings in session cookie | scrive | elixir/lib/teslamate_web/plugs/locale.ex:154 | put_session(conn, @session_key, locale) |

### MQTT telemetry and Home Assistant discovery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, dati |
| nodes | Vehicle logger, MQTT publisher, MQTT broker, Home Assistant |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Vehicle logger | Vehicle.Summary broadcast on telemetry state change |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | MQTT broker | vehicle telemetry topics published to MQTT broker |
| state change | Home Assistant | Home Assistant vehicle sensors discovered and updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Vehicle logger | MQTT publisher | Vehicle.Summary updates over Phoenix.PubSub | trasferisce | elixir/lib/teslamate/mqtt/pubsub/vehicle_subscriber.ex:85 | call(deps.vehicles, :subscribe_to_summary |
| 2 | MQTT publisher | MQTT broker | retained teslamate/cars/:id/* topics and Home Assistant discovery JSON | scrive | elixir/lib/teslamate/mqtt/publisher.ex:94 | Tortoise311.publish(id, topic, msg, opts) |
| 3 | MQTT broker | Home Assistant | auto-discovered vehicle entity configs and state updates | trasferisce | elixir/lib/teslamate/mqtt/pubsub/home_assistant.ex:163 | call(publisher, :publish |

### Startup migration and version check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Packaging and NixOS module, Database, Postgres, OTP application supervisor, API tokens |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Packaging and NixOS module | Container entrypoint.sh or systemd teslamate.service start |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Postgres | database schema migrated to latest revision |
| state change | OTP application supervisor | TeslaMate supervision tree running |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Packaging and NixOS module | Database | wait_for_database_and_migrate release eval call | attiva | entrypoint.sh:13 | TeslaMate.Release.wait_for_database_and_migrate() |
| 2 | Database | Postgres | Ecto schema migrations applied up to latest version | scrive | elixir/lib/teslamate/release.ex:64 | Ecto.Migrator.run(repo, :up, all: true) |
| 3 | Packaging and NixOS module | OTP application supervisor | bin/teslamate start execution | attiva | Dockerfile:96 | CMD ["bin/teslamate", "start"] |
| 4 | Postgres | OTP application supervisor | server_version_num check requiring Postgres 16.7+/17.3+/18+/19+ | legge | elixir/lib/teslamate/application.ex:14 | TeslaMate.DatabaseCheck.check_postgres_version() |
| 5 | OTP application supervisor | API tokens | Cloak Vault initialization with ENCRYPTION_KEY | chiama | elixir/lib/teslamate/application.ex:26 | TeslaMate.Vault |

### Scheduled address repair

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Address repair job, Drive, Charging process, Geocoding and geo-fences, OpenStreetMap Nominatim, Address |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Address repair job | Hourly :timer.send_interval(:repair) and startup trigger |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Address | resolved addresses cached in Postgres |
| state change | Drive | missing drive addresses linked |
| state change | Charging process | missing charging process addresses linked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Drive | Address repair job | drives missing start or end address | legge | elixir/lib/teslamate/repair.ex:41 | from(d in Drive, |
| 2 | Charging process | Address repair job | charging processes missing address | legge | elixir/lib/teslamate/repair.ex:69 | \|> Repo.all() |
| 3 | Address repair job | Geocoding and geo-fences | position coordinates to geocode | chiama | elixir/lib/teslamate/repair.ex:122 | Locations.find_address(position) |
| 4 | Geocoding and geo-fences | OpenStreetMap Nominatim | rate-limited GET /reverse request | chiama | elixir/lib/teslamate/locations.ex:38 | @geocoder.reverse_lookup(lat, lng, lang) |
| 5 | Geocoding and geo-fences | Address | newly geocoded address row | scrive | elixir/lib/teslamate/locations.ex:42 | nil -> create_address(attrs) |
| 6 | Address repair job | Drive | backfilled start_address_id and end_address_id | scrive | elixir/lib/teslamate/repair.ex:100 | \|> Repo.update() |
| 7 | Address repair job | Charging process | backfilled address_id | scrive | elixir/lib/teslamate/repair.ex:107 | \|> Repo.update() |

### Scheduled terrain elevation backfill

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Terrain elevation repair job, Terrain elevation queue, Position, Terrain elevation service, SRTM elevation data, SRTM tile cache, Drive |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Terrain elevation repair job | 6-hour :repair timer in TeslaMate.Terrain.Repair |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Position | missing position elevations populated |
| state change | Drive | drive ascent and descent recalculated |
| state change | Terrain elevation queue | processed drives removed from queue |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terrain elevation queue | Terrain elevation repair job | queued drive IDs awaiting elevation lookup | legge | elixir/lib/teslamate/terrain/repair.ex:57 | call(deps.log, :get_terrain_elevation_drives |
| 2 | Position | Terrain elevation repair job | positions lacking elevation values | legge | elixir/lib/teslamate/terrain/repair.ex:85 | call(deps.log, :get_positions_without_elevation |
| 3 | Terrain elevation repair job | Terrain elevation service | coordinates awaiting elevation resolution | chiama | elixir/lib/teslamate/terrain/repair.ex:119 | call(deps.terrain, :await_elevation |
| 4 | Terrain elevation service | SRTM elevation data | missing SRTM tile fetch | chiama | elixir/lib/teslamate/terrain.ex:160 | call(srtm, :get_elevation |
| 5 | Terrain elevation service | SRTM tile cache | cached SRTM tile written to disk | scrive | elixir/lib/teslamate/terrain.ex:160 | disk_cache_path: cache_path() |
| 6 | Terrain elevation repair job | Position | backfilled elevation meters per position | scrive | elixir/lib/teslamate/terrain/repair.ex:104 | call(deps.log, :add_terrain_elevation |
| 7 | Terrain elevation repair job | Drive | recomputed ascent and descent totals | scrive | elixir/lib/teslamate/log.ex:532 | \|> Repo.update_all([]) |
| 8 | Terrain elevation repair job | Terrain elevation queue | removal of completed drive from queue | scrive | elixir/lib/teslamate/log.ex:554 | \|> Repo.delete_all() |

### Scheduled release update check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Update checker, GitHub, Settings, Tesla owner |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Update checker | 72-hour :timer.send_interval(:check_for_updates) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Settings | available update version shown on Settings page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Update checker | GitHub | GET /repos/teslamate-org/teslamate/releases/latest | chiama | elixir/lib/teslamate/updater.ex:93 | /repos/teslamate-org/teslamate/releases/latest |
| 2 | Update checker | Settings | newer stable version string if available | legge | elixir/lib/teslamate_web/live/settings_live/index.ex:19 | update: Updater.get_update() |
| 3 | Settings | Tesla owner | update available notice and link to GitHub Releases | trasferisce | elixir/lib/teslamate_web/live/settings_live/index.html.heex:464 | https://github.com/teslamate-org/teslamate/releases |

### Rust CLI execution and telemetry export

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Developer, Rust CLI port, OpenTelemetry Collector |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Rust CLI port | teslamate-rust CLI binary invocation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | OpenTelemetry Collector | traces, metrics, and logs exported over OTLP/gRPC when configured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Rust CLI port | CLI flags or ADD_OPERAND_A/B environment variables | attiva | rust/src/main.rs:16 | cli::Args::parse().config |
| 2 | Rust CLI port | OpenTelemetry Collector | OTLP/gRPC spans, metrics, and logs when OTEL_EXPORTER_OTLP_* is set | trasferisce | rust/src/logging.rs:86 | SpanExporter::builder() |

### CI verification and container image release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, CI workflows, Container release workflows, Github Actions, Docker Hub, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI workflows | push or pull_request triggering devops.yml |
| evento del repository | Container release workflows | release/tag/PR trigger in buildx.yml and ghcr_build.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Actions | CI test and static-analysis checks reported on commit/PR |
| state change | Docker Hub | published multi-arch Docker images |
| state change | GitHub | published GHCR images and SLSA build attestations |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CI workflows | push or pull request to main | attiva | .github/workflows/devops.yml:4 | push: |
| 2 | CI workflows | Github Actions | Elixir, NixOS VM, Rust, lint, REUSE, zizmor, and OSV jobs | chiama | .github/workflows/devops.yml:68 | elixir_test: |
| 3 | Developer | Container release workflows | push, tag, or manual release trigger | attiva | .github/workflows/buildx.yml:71 | uses: $/.github/actions/build |
| 4 | Container release workflows | Docker Hub | multi-arch teslamate and teslamate/grafana OCI images | scrive | .github/actions/build/action.yml:69 | username: teslamate |
| 5 | Container release workflows | GitHub | multi-arch OCI images and SLSA provenance pushed to ghcr.io | scrive | .github/actions/build/action.yml:74 | registry: ghcr.io |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| mix-project | elixir | elixir/mix.exs |
| npm-package | elixir/assets | elixir/assets/package.json |
| cargo-crate | rust | rust/Cargo.toml |
| npm-package | website | website/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| teslamate | module | app | web | yes | elixir | mix | elixir/mix.exs | elixir/mix.lock | elixir, html+eex, gettext | `[{"tool": "elixir", "version": "~> 1.19", "declared_in": "elixir/mix.exs:8"}, {"tool": "elixir", "version": "1.20.4", "declared_in": "Dockerfile:5"}, {"tool": "erlang", "version": "29", "declared_in": "Dockerfile:5"}, {"tool": "elixir", "version": "1.20.4", "declared_in": ".github/actions/setup-elixir-and-cache-deps/action.yml:7"}, {"tool": "erlang", "version": "29", "declared_in": ".github/actions/setup-elixir-and-cache-deps/action.yml:11"}]` | elixir, erlang, otp, phoenix, phoenix-liveview, phoenix-pubsub, phoenix-ecto, phoenix-html, phoenix-bakery, plug-cowboy, ecto, postgrex, postgresql, cloak-ecto, tesla, finch, websockex, tortoise311, mqtt, gen-state-machine, fuse, gettext, localize, jason, nimble-csv, timex, tzdata, srtm, floki, exunit, excoveralls, credo, dialyxir | `{"command": "bin/teslamate start", "declared_in": "Dockerfile:96", "port": 4000}` | `{"command": "mix test --warnings-as-errors", "declared_in": ".github/workflows/elixir_test.yml:52", "runner": "exunit", "source": "ci"}` | The TeslaMate Phoenix LiveView web app and data logger: it polls and streams Tesla vehicle data into PostgreSQL, publishes it over MQTT and serves the settings, charges and drives pages. |
| assets | module | library |  | no | elixir/assets | npm | elixir/assets/package.json | elixir/assets/package-lock.json | javascript, scss | `[{"tool": "node", "version": "22", "declared_in": "Dockerfile:14"}]` | nodejs, npm, esbuild, sass, bulma, leaflet, leaflet-geoman, leaflet-control-geocoder, mdi-font, phoenix-liveview |  |  | Browser assets of the TeslaMate web app: the LiveView client, Leaflet map hooks and Bulma styles, bundled with esbuild. |
| teslamate-rust | module | cli |  | yes | rust | cargo | rust/Cargo.toml | rust/Cargo.lock | rust | `[{"tool": "rust", "version": "2024", "declared_in": "rust/Cargo.toml:5"}]` | rust, cargo, tokio, clap, thiserror, tracing, opentelemetry, otlp-grpc, tonic, clippy |  | `{"command": "cargo test", "declared_in": "rust/Cargo.toml:1", "runner": "cargo test", "source": "convention"}` | Early Rust port of TeslaMate: a command line with configuration, OpenTelemetry logging and version handling. |
| teslamate | support | docs |  | no | website | npm | website/package.json | website/package-lock.json | javascript, css, markdown, mdx | `[{"tool": "node", "version": "20", "declared_in": ".node-version:1"}]` | nodejs, npm, docusaurus, react, mdx | `{"command": "docusaurus start", "declared_in": "website/package.json:7", "port": null}` |  | The TeslaMate documentation site, built with Docusaurus. |
|  | module | app | web | yes | grafana | docker | grafana/Dockerfile |  | dockerfile, json, yaml, shell |  | grafana, docker, postgresql, bash | `{"command": "docker compose up grafana", "declared_in": "website/docs/development.mdx:226", "port": 3000}` |  | TeslaMate's Grafana image: the provisioned PostgreSQL data source and the dashboards that show drives, charges and statistics. |
|  | support | workspace |  | no | . | nix | flake.nix | flake.lock | nix, dockerfile, makefile, shell, yaml, toml | `[{"tool": "elixir", "version": "1.20", "declared_in": "nix/flake-modules/package.nix:19"}, {"tool": "erlang", "version": "29", "declared_in": "nix/flake-modules/package.nix:18"}]` | nix, nixos, devenv, docker, make, dash, treefmt, reuse, zizmor, github.actions, mosquitto, postgresql, grafana |  |  | Repository root: the Dockerfile and Makefile of the app image, the Nix flake with the package, NixOS module, devenv services and checks. |

## 7. Edges between modules

| kind | from | to | declared_in | from_root | via | to_root |
| --- | --- | --- | --- | --- | --- | --- |
| assets | teslamate@elixir | assets | elixir/mix.exs:96 | elixir | builds-assets |  |
| dependency | assets | teslamate@elixir | elixir/assets/package.json:16 |  | local-file-dependency | elixir |
| shared-storage | teslamate@elixir | grafana | elixir/lib/teslamate_web/views/layout_view.ex:7 | elixir | reads-dashboards-at-compile-time |  |
| http | grafana | teslamate@elixir | grafana/dashboards/internal/drive-details.json:38 |  | links-to-routes | elixir |
| embeds | . | teslamate@elixir | nix/flake-modules/package.nix:87 |  | packages-release | elixir |
| assets | . | assets | nix/flake-modules/package.nix:70 |  | packages-assets |  |
| dependency | . | teslamate-rust | nix/flake-modules/teslamate-rust.nix:18 |  | packages-crate |  |
| dependency | . | grafana | nix/module.nix:417 |  | provisions-dashboards |  |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | elixir/config/runtime.exs:117, grafana/datasource.yml:5, nix/module.nix:304 | postgresql | elixir/lib/teslamate/repo.ex::TeslaMate.Repo, elixir/lib/teslamate/database_check.ex::check_postgres_version, elixir/lib/teslamate/release.ex::wait_for_database_and_migrate, grafana/datasource.yml |  |
|  | servizio o API | grafana/Dockerfile:11, nix/module.nix:379 | grafana | grafana/dashboards.sh::main, elixir/lib/teslamate_web/templates/layout/root.html.heex:102 |  |
| MQTT broker | coda | elixir/config/runtime.exs:190, elixir/lib/teslamate/mqtt.ex:17, nix/flake-modules/devenv.nix:88 |  | elixir/lib/teslamate/mqtt/publisher.ex::publish, elixir/lib/teslamate/mqtt/handler.ex::connection |  |
| Home Assistant | servizio o API | elixir/config/runtime.exs:199, elixir/lib/teslamate/mqtt/pubsub/home_assistant.ex:1 |  | elixir/lib/teslamate/mqtt/pubsub/home_assistant.ex::publish, elixir/lib/teslamate/mqtt/pubsub/home_assistant.ex::clear |  |
| Tesla Auth | autenticazione | elixir/lib/tesla_api/auth.ex:16, elixir/lib/teslamate/http.ex:18 |  | elixir/lib/tesla_api/auth/refresh.ex::refresh, elixir/lib/teslamate/api.ex::handle_call | https://auth.tesla.com |
| Tesla Owner API | servizio o API | elixir/lib/tesla_api.ex:7, elixir/lib/tesla_api/vehicle.ex:31, elixir/lib/teslamate/http.ex:13 |  | elixir/lib/tesla_api/vehicle.ex::list, elixir/lib/tesla_api/vehicle.ex::get, elixir/lib/tesla_api/vehicle.ex::get_with_state | https://owner-api.teslamotors.com |
| Tesla Streaming API | servizio o API | elixir/lib/tesla_api/stream.ex:44 |  | elixir/lib/tesla_api/stream.ex::start_link, elixir/lib/teslamate/api.ex::stream | wss://streaming.vn.teslamotors.com/streaming/ |
| OpenStreetMap Nominatim | servizio o API | elixir/lib/teslamate/locations/geocoder.ex:4, elixir/lib/teslamate/http.ex:16 |  | elixir/lib/teslamate/locations/geocoder.ex::reverse_lookup, elixir/lib/teslamate/locations/geocoder.ex::details | https://nominatim.openstreetmap.org |
| OpenStreetMap Tile Server | servizio o API | elixir/lib/teslamate_web/components/map_components.ex:10 |  | elixir/assets/js/hooks.js::createMap, elixir/lib/teslamate_web/components/map_components.ex::tile_preconnect | https://tile.openstreetmap.org/{z}/{x}/{y}.png |
| Google Maps | servizio o API | elixir/assets/js/hooks.js:214 | gcp.maps | elixir/assets/js/hooks.js::createMap, elixir/lib/teslamate_web/live/car_live/summary.html.heex:126 | http://{s}.google.com/vt/lyrs=s,h&x={x}&y={y}&z={z} |
| SRTM elevation data | servizio o API | elixir/mix.exs:79, elixir/lib/teslamate/terrain.ex:68 |  | elixir/lib/teslamate/terrain.ex::do_get_elevation |  |
|  | servizio o API | elixir/lib/teslamate/updater.ex:11, elixir/lib/teslamate/http.ex:17, .github/actions/build/action.yml:74 | github | elixir/lib/teslamate/updater.ex::fetch_release | https://api.github.com |
|  | servizio o API | rust/src/logging.rs:14, rust/src/logging.rs:86 | otel-collector | rust/src/logging.rs::tracer_provider, rust/src/logging.rs::meter_provider, rust/src/logging.rs::logger_provider |  |
|  | servizio o API | .github/workflows/devops.yml:1 | github.actions | .github/workflows/elixir_test.yml, .github/workflows/nix_test.yml, .github/workflows/rust_test.yml |  |
|  | altro | Dockerfile:5, grafana/Dockerfile:11 | docker-hub | Dockerfile, grafana/Dockerfile, .github/actions/build/action.yml |  |
|  | servizio o API | .github/dependabot.yml:1 | dependabot | .github/dependabot.yml |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | auth | literal | prefix_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | teslamate@elixir | GET | / | elixir/lib/teslamate_web/controllers/car_controller.ex::index | elixir/lib/teslamate_web/router.ex:37 | redirect_unless_signed_in |  |  |
|  | teslamate@elixir | GET | /drive/:id/gpx | elixir/lib/teslamate_web/controllers/drive_controller.ex::gpx | elixir/lib/teslamate_web/router.ex:38 |  |  |  |
|  | teslamate@elixir | GET | /notice | elixir/lib/teslamate_web/controllers/legal_controller.ex::notice | elixir/lib/teslamate_web/router.ex:39 |  |  |  |
|  | teslamate@elixir | GET | /license | elixir/lib/teslamate_web/controllers/legal_controller.ex::license | elixir/lib/teslamate_web/router.ex:40 |  |  |  |
| live | teslamate@elixir | GET | /sign_in | elixir/lib/teslamate_web/live/signin_live/index.ex::mount | elixir/lib/teslamate_web/router.ex:43 |  |  |  |
| live | teslamate@elixir | GET | /settings | elixir/lib/teslamate_web/live/settings_live/index.ex::mount | elixir/lib/teslamate_web/router.ex:44 |  |  |  |
| live | teslamate@elixir | GET | /geo-fences | elixir/lib/teslamate_web/live/geofence_live/index.ex::mount | elixir/lib/teslamate_web/router.ex:45 |  |  |  |
| live | teslamate@elixir | GET | /geo-fences/new | elixir/lib/teslamate_web/live/geofence_live/form.ex::mount | elixir/lib/teslamate_web/router.ex:46 |  |  |  |
| live | teslamate@elixir | GET | /geo-fences/:id/edit | elixir/lib/teslamate_web/live/geofence_live/form.ex::mount | elixir/lib/teslamate_web/router.ex:47 |  |  |  |
| live | teslamate@elixir | GET | /charge-cost/:id | elixir/lib/teslamate_web/live/charge_live/cost.ex::mount | elixir/lib/teslamate_web/router.ex:48 |  |  |  |
| live | teslamate@elixir | GET | /import | elixir/lib/teslamate_web/live/import_live/index.ex::mount | elixir/lib/teslamate_web/router.ex:49 |  |  |  |
|  | teslamate@elixir | PUT | /api/car/:id/logging/resume | elixir/lib/teslamate_web/controllers/car_controller.ex::resume_logging | elixir/lib/teslamate_web/router.ex:56 |  | /car/:id/logging/resume | elixir/lib/teslamate_web/router.ex:53 |
|  | teslamate@elixir | PUT | /api/car/:id/logging/suspend | elixir/lib/teslamate_web/controllers/car_controller.ex::suspend_logging | elixir/lib/teslamate_web/router.ex:57 |  | /car/:id/logging/suspend | elixir/lib/teslamate_web/router.ex:53 |
| plug | teslamate@elixir | GET | /health_check | elixir/lib/teslamate_web/health_check.ex::call | elixir/lib/teslamate_web/health_check.ex:6 |  |  |  |
| websocket | teslamate@elixir | GET | /live | elixir/lib/teslamate_web/endpoint.ex::TeslaMateWeb.Endpoint | elixir/lib/teslamate_web/endpoint.ex:13 |  |  |  |
| static | teslamate@elixir | GET | /assets/* |  | elixir/lib/teslamate_web/endpoint.ex:16 |  | Plug.Static |  |

### page

| kind | module | template | title | rendered_by | at | route | also |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | teslamate@elixir | elixir/lib/teslamate_web/live/car_live/index.html.heex | Home | elixir/lib/teslamate_web/live/car_live/index.ex::mount | elixir/lib/teslamate_web/controllers/car_controller.ex:17 | / |  |
| nested live view per car | teslamate@elixir | elixir/lib/teslamate_web/live/car_live/summary.html.heex |  | elixir/lib/teslamate_web/live/car_live/summary.ex::mount | elixir/lib/teslamate_web/live/car_live/summary.ex:16 | / |  |
|  | teslamate@elixir | elixir/lib/teslamate_web/live/signin_live/index.html.heex | Sign in | elixir/lib/teslamate_web/live/signin_live/index.ex::mount | elixir/lib/teslamate_web/router.ex:43 | /sign_in |  |
|  | teslamate@elixir | elixir/lib/teslamate_web/live/settings_live/index.html.heex | Settings | elixir/lib/teslamate_web/live/settings_live/index.ex::mount | elixir/lib/teslamate_web/router.ex:44 | /settings |  |
|  | teslamate@elixir | elixir/lib/teslamate_web/live/geofence_live/index.html.heex | Geo-Fences | elixir/lib/teslamate_web/live/geofence_live/index.ex::mount | elixir/lib/teslamate_web/router.ex:45 | /geo-fences |  |
|  | teslamate@elixir | elixir/lib/teslamate_web/live/geofence_live/form.html.heex | Geo-Fences | elixir/lib/teslamate_web/live/geofence_live/form.ex::mount | elixir/lib/teslamate_web/router.ex:46 | /geo-fences/new | /geo-fences/:id/edit |
|  | teslamate@elixir | elixir/lib/teslamate_web/live/charge_live/cost.html.heex | Charge Cost | elixir/lib/teslamate_web/live/charge_live/cost.ex::mount | elixir/lib/teslamate_web/router.ex:48 | /charge-cost/:id |  |
|  | teslamate@elixir | elixir/lib/teslamate_web/live/import_live/index.html.heex | Import | elixir/lib/teslamate_web/live/import_live/index.ex::mount | elixir/lib/teslamate_web/router.ex:49 | /import |  |
|  | teslamate@website | website/src/pages/index.js | TeslaMate Docs | website/src/pages/index.js::Home | website/src/pages/index.js:6 | / |  |
|  | grafana | grafana/dashboards/internal/home.json | TeslaMate Home |  | grafana/Dockerfile:26 | / |  |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Home logo | elixir/lib/teslamate_web/templates/layout/root.html.heex | elixir/lib/teslamate_web/templates/layout/root.html.heex:70 | GET / |  |
| Dashboards dropdown item | elixir/lib/teslamate_web/templates/layout/root.html.heex | elixir/lib/teslamate_web/templates/layout/root.html.heex:102 | opens Grafana dashboard URL #{grafana_url}/d/#{uid} |  |
| Geo-Fences | elixir/lib/teslamate_web/templates/layout/root.html.heex | elixir/lib/teslamate_web/templates/layout/root.html.heex:112 | GET /geo-fences |  |
| Settings | elixir/lib/teslamate_web/templates/layout/root.html.heex | elixir/lib/teslamate_web/templates/layout/root.html.heex:120 | GET /settings |  |
| NOTICE | elixir/lib/teslamate_web/templates/layout/root.html.heex | elixir/lib/teslamate_web/templates/layout/root.html.heex:196 | GET /notice |  |
| LICENSE | elixir/lib/teslamate_web/templates/layout/root.html.heex | elixir/lib/teslamate_web/templates/layout/root.html.heex:197 | GET /license |  |
| Reload vehicles (Home) | elixir/lib/teslamate_web/live/car_live/index.html.heex | elixir/lib/teslamate_web/live/car_live/index.html.heex:38 | LiveView event reload_vehicles -> Vehicles.discover/0 | elixir/lib/teslamate_web/live/car_live/index.ex::handle_event |
| Try to sleep | elixir/lib/teslamate_web/live/car_live/summary.html.heex | elixir/lib/teslamate_web/live/car_live/summary.html.heex:512 | LiveView event suspend_logging -> Vehicles.suspend_logging/1 | elixir/lib/teslamate_web/live/car_live/summary.ex::handle_event |
| Cancel sleep attempt | elixir/lib/teslamate_web/live/car_live/summary.html.heex | elixir/lib/teslamate_web/live/car_live/summary.html.heex:521 | LiveView event resume_logging -> Vehicles.resume_logging/1 | elixir/lib/teslamate_web/live/car_live/summary.ex::handle_event |
| Sign in | elixir/lib/teslamate_web/live/signin_live/index.html.heex | elixir/lib/teslamate_web/live/signin_live/index.html.heex:8 | LiveView event sign_in -> Api.sign_in/1 | elixir/lib/teslamate_web/live/signin_live/index.ex::handle_event |
| Save global settings | elixir/lib/teslamate_web/live/settings_live/index.html.heex | elixir/lib/teslamate_web/live/settings_live/index.html.heex:268 | LiveView event change -> Settings.update_global_settings/2 | elixir/lib/teslamate_web/live/settings_live/index.ex::handle_event |
| Move car up/down | elixir/lib/teslamate_web/live/settings_live/index.html.heex | elixir/lib/teslamate_web/live/settings_live/index.html.heex:198 | LiveView event move_car -> Log.move_car/2 | elixir/lib/teslamate_web/live/settings_live/index.ex::handle_event |
| Reload vehicles (Settings) | elixir/lib/teslamate_web/live/settings_live/index.html.heex | elixir/lib/teslamate_web/live/settings_live/index.html.heex:254 | LiveView event reload_vehicles -> Vehicles.discover/0 | elixir/lib/teslamate_web/live/settings_live/index.ex::handle_event |
| Sign out | elixir/lib/teslamate_web/live/settings_live/index.html.heex | elixir/lib/teslamate_web/live/settings_live/index.html.heex:501 | LiveView event sign_out -> Api.sign_out/0 | elixir/lib/teslamate_web/live/settings_live/index.ex::handle_event |
| Create geo-fence link | elixir/lib/teslamate_web/live/geofence_live/index.html.heex | elixir/lib/teslamate_web/live/geofence_live/index.html.heex:11 | GET /geo-fences/new |  |
| Edit geo-fence link | elixir/lib/teslamate_web/live/geofence_live/index.html.heex | elixir/lib/teslamate_web/live/geofence_live/index.html.heex:48 | GET /geo-fences/:id/edit |  |
| Save geo-fence | elixir/lib/teslamate_web/live/geofence_live/form.html.heex | elixir/lib/teslamate_web/live/geofence_live/form.html.heex:21 | LiveView event save -> Locations.create_geofence/1 or update_geofence/2 | elixir/lib/teslamate_web/live/geofence_live/form.ex::handle_event |
| Apply cost retroactively | elixir/lib/teslamate_web/live/geofence_live/form.html.heex | elixir/lib/teslamate_web/live/geofence_live/form.html.heex:195 | LiveView event calc-costs -> Locations.calculate_charge_costs/1 | elixir/lib/teslamate_web/live/geofence_live/form.ex::handle_event |
| Save charge cost | elixir/lib/teslamate_web/live/charge_live/cost.html.heex | elixir/lib/teslamate_web/live/charge_live/cost.html.heex:8 | LiveView event save -> Log.update_charging_process/2 | elixir/lib/teslamate_web/live/charge_live/cost.ex::handle_event |
| Start import | elixir/lib/teslamate_web/live/import_live/index.html.heex | elixir/lib/teslamate_web/live/import_live/index.html.heex:126 | LiveView event import -> Import.run/1 | elixir/lib/teslamate_web/live/import_live/index.ex::handle_event |
| Discard interrupted import | elixir/lib/teslamate_web/live/import_live/index.html.heex | elixir/lib/teslamate_web/live/import_live/index.html.heex:167 | LiveView event discard-interrupted-import -> Import.discard_interrupted_run/0 | elixir/lib/teslamate_web/live/import_live/index.ex::handle_event |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| teslamate@elixir | elixir/lib/teslamate/application.ex::start | elixir/lib/teslamate/application.ex:6 | OTP Application callback started by mix phx.server and bin/teslamate start |
| teslamate@elixir | elixir/lib/teslamate/release.ex::wait_for_database_and_migrate | elixir/lib/teslamate/release.ex:18 | Invoked by entrypoint.sh:13 via bin/teslamate eval before server start |
| teslamate@elixir | elixir/lib/teslamate/release.ex::migrate | elixir/lib/teslamate/release.ex:10 | Invoked by NixOS systemd ExecStartPre (nix/module.nix:232) |
| assets | elixir/assets/scripts/build.js::build | elixir/assets/scripts/build.js:51 | esbuild asset bundler called by npm run deploy, mix assets.deploy, and dev watcher |
| teslamate-rust | rust/src/main.rs::main | rust/src/main.rs:15 | Tokio async CLI entrypoint of teslamate-rust |
| grafana | grafana/dashboards.sh::main | grafana/dashboards.sh:45 | CLI script backing up or restoring Grafana dashboard JSON files |
| . | entrypoint.sh | entrypoint.sh:1 | Docker container entrypoint running ulimit, DB migrations, and exec "$@" |

### scheduled

| module | what | symbol | at | every |
| --- | --- | --- | --- | --- |
| teslamate@elixir | Tesla OAuth2 token refresh | elixir/lib/teslamate/api.ex::schedule_refresh | elixir/lib/teslamate/api.ex:252 | derived from token expires_in (5 minutes retry on error) |
| teslamate@elixir | Vehicle state polling | elixir/lib/teslamate/vehicles/vehicle.ex::schedule_fetch | elixir/lib/teslamate/vehicles/vehicle.ex:2505 | state-dependent polling interval (default 2.5s driving, 5s charging, 15s default, 60s online) |
| teslamate@elixir | Address backfill repair | elixir/lib/teslamate/repair.ex::init | elixir/lib/teslamate/repair.ex:29 | 1 hour (plus immediate startup run) |
| teslamate@elixir | Terrain elevation backfill repair | elixir/lib/teslamate/terrain/repair.ex::handle_continue | elixir/lib/teslamate/terrain/repair.ex:66 | 6 hours |
| teslamate@elixir | GitHub release update check | elixir/lib/teslamate/updater.ex::init | elixir/lib/teslamate/updater.ex:42 | 72 hours (first run after 5 minutes) |
| teslamate@elixir | LiveView duration counter refresh | elixir/lib/teslamate_web/live/car_live/summary.ex::handle_info | elixir/lib/teslamate_web/live/car_live/summary.ex:56 | 1 second |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| teslamate@elixir | Phoenix.PubSub vehicle list changes | elixir/lib/teslamate/vehicles.ex::subscribe | elixir/lib/teslamate/vehicles.ex:95 |
| teslamate@elixir | Phoenix.PubSub per-vehicle summary broadcasts | elixir/lib/teslamate/vehicles/vehicle.ex::subscribe_to_summary | elixir/lib/teslamate/vehicles/vehicle.ex:230 |
| teslamate@elixir | Phoenix.PubSub car settings updates | elixir/lib/teslamate/settings.ex::subscribe_to_changes | elixir/lib/teslamate/settings.ex:104 |
| teslamate@elixir | Phoenix.PubSub geo-fence changes | elixir/lib/teslamate/locations.ex::subscribe_to_geofences | elixir/lib/teslamate/locations.ex:243 |
| teslamate@elixir | Phoenix.PubSub import status updates | elixir/lib/teslamate/import.ex::subscribe | elixir/lib/teslamate/import.ex:102 |
| teslamate@elixir | Tortoise311 MQTT connection lifecycle | elixir/lib/teslamate/mqtt/handler.ex::connection | elixir/lib/teslamate/mqtt/handler.ex:7 |
| teslamate@elixir | WebSockex Tesla streaming frame handling | elixir/lib/tesla_api/stream.ex::handle_connect | elixir/lib/tesla_api/stream.ex:78 |
| assets | LiveView hooks (SimpleMap, Map, Modal, ThemeSelector, NumericInput, TriggerChange, HistoryBack, LocalTime) | elixir/assets/js/hooks.js::SimpleMap | elixir/assets/js/hooks.js:226 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| teslamate@elixir | elixir/lib/teslamate_web/health_check.ex::call | elixir/lib/teslamate_web/endpoint.ex:11 | before LiveSocket and router on every HTTP request |
| teslamate@elixir | elixir/lib/teslamate_web/plugs/locale.ex::call | elixir/lib/teslamate_web/router.ex:22 | browser pipeline locale negotiation and Gettext setup |
| teslamate@elixir | elixir/lib/teslamate_web/router.ex::fetch_settings | elixir/lib/teslamate_web/router.ex:27 | browser pipeline global settings load and session sync |
| teslamate@elixir | elixir/lib/teslamate_web/live/init_assigns.ex::on_mount | elixir/lib/teslamate_web/live/init_assigns.ex:11 | LiveView on_mount hook restoring Gettext locale |
| teslamate@elixir | elixir/lib/teslamate_web/controllers/fallback_controller.ex::call | elixir/lib/teslamate_web/controllers/car_controller.ex:14 | action_fallback for controller errors |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| teslamate@elixir | elixir/test/test_helper.exs:29 | elixir/test/teslamate/vehicles/vehicle_test.exs | exunit |
| teslamate@elixir | elixir/test/teslamate/grafana/dashboard_queries_test.exs:1 | elixir/test/teslamate/grafana/dashboard_queries_test.exs | exunit |
| teslamate@elixir | elixir/test/teslamate_web/live/sign_in_test.exs:1 | elixir/test/teslamate_web/live/sign_in_test.exs | exunit |
| teslamate@elixir | elixir/test/teslamate_web/controllers/car_controller_test.exs:1 | elixir/test/teslamate_web/controllers/car_controller_test.exs | exunit |
| teslamate-rust | rust/src/main.rs:51 | rust/src/main.rs::test_add | cargo test |
| teslamate-rust | rust/src/cli.rs:21 | rust/src/cli.rs::command_is_valid | cargo test |
| teslamate-rust | rust/src/config.rs:36 | rust/src/config.rs::declares_the_environment_variables_and_defaults | cargo test |
| teslamate-rust | rust/src/logging.rs:237 | rust/src/logging.rs::names_the_service_after_the_crate_unless_configured | cargo test |
| . | nix/flake-modules/checks.nix:14 | nix/flake-modules/checks.nix | nixosTest |

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
|  | teslamate@elixir | GET | / | elixir/lib/teslamate_web/templates/layout/root.html.heex:70 | elixir/lib/teslamate_web/controllers/car_controller.ex::index |
|  | teslamate@elixir | GET | /geo-fences | elixir/lib/teslamate_web/templates/layout/root.html.heex:112 | elixir/lib/teslamate_web/live/geofence_live/index.ex::mount |
|  | teslamate@elixir | GET | /settings | elixir/lib/teslamate_web/templates/layout/root.html.heex:120 | elixir/lib/teslamate_web/live/settings_live/index.ex::mount |
|  | teslamate@elixir | GET | /notice | elixir/lib/teslamate_web/templates/layout/root.html.heex:196 | elixir/lib/teslamate_web/controllers/legal_controller.ex::notice |
|  | teslamate@elixir | GET | /license | elixir/lib/teslamate_web/templates/layout/root.html.heex:197 | elixir/lib/teslamate_web/controllers/legal_controller.ex::license |
|  | teslamate@elixir | GET | /assets/* | elixir/lib/teslamate_web/templates/layout/root.html.heex:13 |  |
|  | teslamate@elixir | GET | /assets/* | elixir/lib/teslamate_web/templates/layout/root.html.heex:62 |  |
| websocket | teslamate@elixir | GET | /live | elixir/assets/js/app.js:13 | elixir/lib/teslamate_web/endpoint.ex::TeslaMateWeb.Endpoint |
| redirect | teslamate@elixir | GET | /import | elixir/lib/teslamate_web/controllers/car_controller.ex:54 | elixir/lib/teslamate_web/live/import_live/index.ex::mount |
| redirect | teslamate@elixir | GET | /sign_in | elixir/lib/teslamate_web/controllers/car_controller.ex:59 | elixir/lib/teslamate_web/live/signin_live/index.ex::mount |
|  | teslamate@elixir | GET | /settings | elixir/lib/teslamate_web/live/car_live/index.html.heex:23 | elixir/lib/teslamate_web/live/settings_live/index.ex::mount |
| redirect | teslamate@elixir | GET | /sign_in | elixir/lib/teslamate_web/live/car_live/index.ex:43 | elixir/lib/teslamate_web/live/signin_live/index.ex::mount |
| redirect | teslamate@elixir | GET | / | elixir/lib/teslamate_web/live/signin_live/index.ex:59 | elixir/lib/teslamate_web/controllers/car_controller.ex::index |
| redirect | teslamate@elixir | GET | / | elixir/lib/teslamate_web/live/signin_live/index.ex:89 | elixir/lib/teslamate_web/controllers/car_controller.ex::index |
| redirect | teslamate@elixir | GET | / | elixir/lib/teslamate_web/live/settings_live/index.ex:113 | elixir/lib/teslamate_web/controllers/car_controller.ex::index |
| redirect | teslamate@elixir | GET | /sign_in | elixir/lib/teslamate_web/live/settings_live/index.ex:132 | elixir/lib/teslamate_web/live/signin_live/index.ex::mount |
|  | teslamate@elixir | GET | / | elixir/lib/teslamate_web/live/geofence_live/index.html.heex:3 | elixir/lib/teslamate_web/controllers/car_controller.ex::index |
|  | teslamate@elixir | GET | /geo-fences/new | elixir/lib/teslamate_web/live/geofence_live/index.html.heex:11 | elixir/lib/teslamate_web/live/geofence_live/form.ex::mount |
|  | teslamate@elixir | GET | /geo-fences/:id/edit | elixir/lib/teslamate_web/live/geofence_live/index.html.heex:48 | elixir/lib/teslamate_web/live/geofence_live/form.ex::mount |
|  | teslamate@elixir | GET | /geo-fences | elixir/lib/teslamate_web/live/geofence_live/form.html.heex:4 | elixir/lib/teslamate_web/live/geofence_live/index.ex::mount |
| redirect | teslamate@elixir | GET | /geo-fences | elixir/lib/teslamate_web/live/geofence_live/form.ex:166 | elixir/lib/teslamate_web/live/geofence_live/index.ex::mount |
|  | teslamate@elixir | GET | / | elixir/lib/teslamate_web/live/charge_live/cost.html.heex:3 | elixir/lib/teslamate_web/controllers/car_controller.ex::index |
| redirect | teslamate@elixir | GET | / | elixir/lib/teslamate_web/live/import_live/index.ex:42 | elixir/lib/teslamate_web/controllers/car_controller.ex::index |
| Grafana header link | teslamate@elixir | GET | / | grafana/dashboards/overview.json:36 | elixir/lib/teslamate_web/controllers/car_controller.ex::index |
| Grafana dashboard link | teslamate@elixir | GET | /charge-cost/:id | grafana/dashboards/charges.json:681 | elixir/lib/teslamate_web/live/charge_live/cost.ex::mount |
| Grafana dashboard link | teslamate@elixir | GET | /charge-cost/:id | grafana/dashboards/internal/charge-details.json:443 | elixir/lib/teslamate_web/live/charge_live/cost.ex::mount |
| Grafana dashboard link | teslamate@elixir | GET | /drive/:id/gpx | grafana/dashboards/internal/drive-details.json:38 | elixir/lib/teslamate_web/controllers/drive_controller.ex::gpx |
| Grafana dashboard link | teslamate@elixir | GET | /geo-fences/:id/edit | grafana/dashboards/locations.json:1025 | elixir/lib/teslamate_web/live/geofence_live/form.ex::mount |
| Grafana dashboard link via SQL-computed start_path | teslamate@elixir | GET | /geo-fences/new | grafana/dashboards/drives.json:734 | elixir/lib/teslamate_web/live/geofence_live/form.ex::mount |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| POST | /oauth2/v3/token | Tesla Auth | OAuth2 refresh_token exchange | elixir/lib/tesla_api/auth/refresh.ex:29 | elixir/lib/teslamate/api.ex:145, elixir/lib/teslamate/api.ex:190 |
| GET | /api/1/products | Tesla Owner API | lists vehicles belonging to the signed-in Tesla account | elixir/lib/tesla_api/vehicle.ex:34 | elixir/lib/teslamate/api.ex:33, elixir/lib/teslamate/vehicles.ex:86 |
| GET | /api/1/vehicles/:id | Tesla Owner API | checks online/asleep/offline vehicle state without waking | elixir/lib/tesla_api/vehicle.ex:47 | elixir/lib/teslamate/api.ex:40, elixir/lib/teslamate/vehicles/vehicle.ex:1870 |
| GET | /api/1/vehicles/:id/vehicle_data | Tesla Owner API | fetches full drive, charge, climate, and vehicle config state | elixir/lib/tesla_api/vehicle.ex:60 | elixir/lib/teslamate/api.ex:47, elixir/lib/teslamate/vehicles/vehicle.ex:1909 |
| WSS | /streaming/ | Tesla Streaming API | subscribes to real-time driving telemetry stream | elixir/lib/tesla_api/stream.ex:47 | elixir/lib/teslamate/api.ex:54, elixir/lib/teslamate/vehicles/vehicle.ex:2406 |
| GET | /reverse | OpenStreetMap Nominatim | reverse-geocodes latitude and longitude into an address | elixir/lib/teslamate/locations/geocoder.ex:51 | elixir/lib/teslamate/locations.ex:38, elixir/lib/teslamate/repair.ex:122 |
| GET | /lookup | OpenStreetMap Nominatim | fetches localized address details by OSM IDs on language change | elixir/lib/teslamate/locations/geocoder.ex:68 | elixir/lib/teslamate/locations.ex:102, elixir/lib/teslamate/settings.ex:63 |
|  |  | SRTM elevation data | fetches SRTM elevation tiles on demand into SRTM_CACHE | elixir/lib/teslamate/terrain.ex:160 | elixir/lib/teslamate/vehicles/vehicle.ex:1962, elixir/lib/teslamate/terrain/repair.ex:119 |
| GET | /repos/teslamate-org/teslamate/releases/latest | github | checks latest stable TeslaMate release tag | elixir/lib/teslamate/updater.ex:93 |  |
|  |  | MQTT broker | publishes retained teslamate/cars/:id/* telemetry and Home Assistant discovery payloads | elixir/lib/teslamate/mqtt/publisher.ex:94 | elixir/lib/teslamate/mqtt/pubsub/vehicle_subscriber.ex:420, elixir/lib/teslamate/mqtt/pubsub/home_assistant.ex:163 |
| GET | /{z}/{x}/{y}.png | OpenStreetMap Tile Server | loads OSM map tiles in the browser via Leaflet | elixir/assets/js/hooks.js:210 | elixir/lib/teslamate_web/components/map_components.ex:10 |
| GET | /vt/lyrs=s,h | gcp.maps | loads optional Google hybrid satellite map tiles on geo-fence editor | elixir/assets/js/hooks.js:214 |  |
|  |  | grafana | backs up or restores Grafana dashboard JSON documents via Grafana HTTP API | grafana/dashboards.sh:291 |  |
|  |  | otel-collector | exports OpenTelemetry spans, metrics, and logs over OTLP/gRPC when configured | rust/src/logging.rs:86 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| postgres/cars | PostgreSQL table | elixir/lib/teslamate/log/car.ex:10, elixir/priv/repo/migrations/20190330150000_create_car.exs:5 | entità | elixir/lib/teslamate/log.ex::create_car, elixir/lib/teslamate/log.ex::create_or_update_car, elixir/lib/teslamate/log.ex::update_car, elixir/lib/teslamate/log.ex::move_car, elixir/lib/teslamate/log.ex::recalculate_efficiencies | elixir/lib/teslamate/log.ex::list_cars, elixir/lib/teslamate/log.ex::list_car_ids_by_display_order, elixir/lib/teslamate/log.ex::get_car!, elixir/lib/teslamate/log.ex::get_car_by, grafana/dashboards/overview.json:437 |
| postgres/drives | PostgreSQL table | elixir/lib/teslamate/log/drive.ex:8, elixir/priv/repo/migrations/20190330160000_create_trips.exs:5, elixir/priv/repo/migrations/20190812191616_rename_trips_to_drives.exs:5 | entità | elixir/lib/teslamate/log.ex::start_drive, elixir/lib/teslamate/log.ex::close_drive, elixir/lib/teslamate/log.ex::update_drive, elixir/lib/teslamate/log.ex::add_terrain_elevation, elixir/lib/teslamate/locations.ex::apply_geofence, elixir/lib/teslamate/repair.ex::handle_cast | elixir/lib/teslamate_web/controllers/drive_controller.ex::gpx, elixir/lib/teslamate/repair.ex::handle_cast, elixir/lib/teslamate/log.ex::get_terrain_elevation_drives, grafana/dashboards/overview.json:911 |
| postgres/positions | PostgreSQL table | elixir/lib/teslamate/log/position.ex:7, elixir/priv/repo/migrations/20190330170000_create_positions.exs:5 | entità | elixir/lib/teslamate/log.ex::insert_position, elixir/lib/teslamate/log.ex::add_terrain_elevation | elixir/lib/teslamate/log.ex::get_last_inserted_position, elixir/lib/teslamate/log.ex::get_latest_position, elixir/lib/teslamate/log.ex::get_positions_without_elevation, elixir/lib/teslamate_web/controllers/drive_controller.ex::gpx, grafana/dashboards/overview.json:135 |
| postgres/charging_processes | PostgreSQL table | elixir/lib/teslamate/log/charging_process.ex:8, elixir/priv/repo/migrations/20190330190000_create_charging_processes.exs:5 | entità | elixir/lib/teslamate/log.ex::start_charging_process, elixir/lib/teslamate/log.ex::complete_charging_process, elixir/lib/teslamate/log.ex::update_charging_process, elixir/lib/teslamate/locations.ex::apply_geofence, elixir/lib/teslamate/locations.ex::calculate_charge_costs, elixir/lib/teslamate/repair.ex::handle_cast | elixir/lib/teslamate/log.ex::get_charging_process!, elixir/lib/teslamate/locations.ex::count_charging_processes_without_costs, elixir/lib/teslamate/repair.ex::handle_cast, grafana/dashboards/overview.json:313 |
| postgres/charges | PostgreSQL table | elixir/lib/teslamate/log/charge.ex:7, elixir/priv/repo/migrations/20190330200000_create_charges.exs:5 | entità | elixir/lib/teslamate/log.ex::insert_charge | elixir/lib/teslamate/log.ex::complete_charging_process, grafana/dashboards/overview.json:1481 |
| postgres/states | PostgreSQL table | elixir/lib/teslamate/log/state.ex:7, elixir/priv/repo/migrations/20190330180000_create_states.exs:8 | entità | elixir/lib/teslamate/log.ex::start_state, elixir/lib/teslamate/log.ex::create_current_state, elixir/lib/teslamate/log.ex::complete_current_state | elixir/lib/teslamate/log.ex::get_current_state, elixir/lib/teslamate/log.ex::get_earliest_state, grafana/dashboards/overview.json:1952 |
| postgres/updates | PostgreSQL table | elixir/lib/teslamate/log/update.ex:7, elixir/priv/repo/migrations/20190408203117_create_updates.exs:5 | entità | elixir/lib/teslamate/log.ex::start_update, elixir/lib/teslamate/log.ex::finish_update | grafana/dashboards/overview.json:1137 |
| postgres/addresses | PostgreSQL table | elixir/lib/teslamate/locations/address.ex:5, elixir/priv/repo/migrations/20190415130006_create_addresses.exs:5 | entità | elixir/lib/teslamate/locations.ex::create_address, elixir/lib/teslamate/locations.ex::update_address | elixir/lib/teslamate/locations.ex::find_address, elixir/lib/teslamate/locations.ex::fetch_localized_addresses, grafana/dashboards/locations.json |
| postgres/geofences | PostgreSQL table | elixir/lib/teslamate/locations/geo_fence.ex:6, elixir/priv/repo/migrations/20190810151901_create_geofences.exs:5 | entità | elixir/lib/teslamate/locations.ex::create_geofence, elixir/lib/teslamate/locations.ex::update_geofence, elixir/lib/teslamate/locations.ex::delete_geofence | elixir/lib/teslamate/locations.ex::list_geofences, elixir/lib/teslamate/locations.ex::get_geofence!, elixir/lib/teslamate/locations.ex::find_geofence, elixir/lib/teslamate_web/live/geofence_live/index.ex::mount, elixir/lib/teslamate_web/live/geofence_live/form.ex::mount, elixir/lib/teslamate/vehicles/vehicle.ex::handle_event, grafana/dashboards/locations.json |
| postgres/settings | PostgreSQL table | elixir/lib/teslamate/settings/global_settings.ex:5, elixir/priv/repo/migrations/20190731154452_create_settings.exs:7 | entità | elixir/lib/teslamate/settings.ex::update_global_settings | elixir/lib/teslamate/settings.ex::get_global_settings!, elixir/lib/teslamate_web/router.ex::fetch_settings, grafana/dashboards/overview.json |
| postgres/car_settings | PostgreSQL table | elixir/lib/teslamate/settings/car_settings.ex:7, elixir/priv/repo/migrations/20191117171307_car_settings.exs:65 | entità | elixir/lib/teslamate/settings.ex::update_car_settings, elixir/lib/teslamate/log.ex::create_or_update_car | elixir/lib/teslamate/settings.ex::get_car_settings, elixir/lib/teslamate/settings.ex::get_car_settings!, grafana/dashboards/overview.json:437 |
| postgres/tokens | PostgreSQL table (Cloak AES-GCM encrypted) | elixir/lib/teslamate/auth/tokens.ex:10, elixir/priv/repo/migrations/20190730101523_create_tokens.exs:5, elixir/priv/repo/migrations/20220123131732_encrypt_api_tokens.exs:120 | entità | elixir/lib/teslamate/auth.ex::save, elixir/lib/teslamate/auth.ex::delete_tokens | elixir/lib/teslamate/auth.ex::get_tokens, elixir/lib/teslamate/auth.ex::can_decrypt_tokens? |
| postgres/import_runs | PostgreSQL table | elixir/lib/teslamate/import/run.ex:8, elixir/priv/repo/migrations/20260716110000_add_import_checkpoints.exs:5 | entità | elixir/lib/teslamate/import/checkpoint.ex::start_run, elixir/lib/teslamate/import/checkpoint.ex::abandon_run, elixir/lib/teslamate/import/checkpoint.ex::complete_run, elixir/lib/teslamate/import/checkpoint.ex::set_car, elixir/lib/teslamate/import/checkpoint.ex::capture_date_limit | elixir/lib/teslamate/import/checkpoint.ex::get_active_run, elixir/lib/teslamate/import/checkpoint.ex::get_last_completed_run |
| postgres/import_file_checkpoints | PostgreSQL table | elixir/lib/teslamate/import/file_checkpoint.ex:8, elixir/priv/repo/migrations/20260716110000_add_import_checkpoints.exs:23 | entità | elixir/lib/teslamate/import/checkpoint.ex::complete_file | elixir/lib/teslamate/import/checkpoint.ex::completed_files |
| postgres/import_rejections | PostgreSQL table | elixir/lib/teslamate/import/rejection.ex:8, elixir/priv/repo/migrations/20260716110000_add_import_checkpoints.exs:40 | entità | elixir/lib/teslamate/import/checkpoint.ex::record_rejection | elixir/lib/teslamate/import/checkpoint.ex::rejection_report |
| postgres/terrain_elevation_queue | PostgreSQL queue table | elixir/priv/repo/migrations/20261102130000_create_terrain_elevation_queue.exs:12, elixir/lib/teslamate/log.ex:231 | entità | elixir/lib/teslamate/log.ex::close_drive, elixir/lib/teslamate/log.ex::add_terrain_elevation | elixir/lib/teslamate/log.ex::get_terrain_elevation_drives |
| cookie/_teslamate_key | Phoenix signed session cookie | elixir/lib/teslamate_web/endpoint.ex:6 | entità | elixir/lib/teslamate_web/router.ex::fetch_settings, elixir/lib/teslamate_web/plugs/locale.ex::call | elixir/lib/teslamate_web/router.ex::fetch_settings, elixir/lib/teslamate_web/plugs/locale.ex::from_session, elixir/lib/teslamate_web/live/init_assigns.ex::on_mount |
| ets/TeslaMate.Api | ETS in-memory token cache | elixir/lib/teslamate/api.ex:107 | entità | elixir/lib/teslamate/api.ex::insert_auth, elixir/lib/teslamate/api.ex::handle_call | elixir/lib/teslamate/api.ex::fetch_auth |
| mqtt/teslamate_cars | MQTT retained topics teslamate/[namespace/]cars/:id/* | elixir/lib/teslamate/mqtt/pubsub/vehicle_subscriber.ex:54 | coda | elixir/lib/teslamate/mqtt/pubsub/vehicle_subscriber.ex::publish, elixir/lib/teslamate/mqtt/publisher.ex::publish |  |
| mqtt/homeassistant_discovery | MQTT Home Assistant discovery topics <prefix>/device\|sensor\|binary_sensor/... | elixir/lib/teslamate/mqtt/pubsub/home_assistant.ex:163 | coda | elixir/lib/teslamate/mqtt/pubsub/home_assistant.ex::publish, elixir/lib/teslamate/mqtt/pubsub/home_assistant.ex::clear |  |
| files/srtm_cache | disk cache for downloaded SRTM elevation tiles (SRTM_CACHE) | elixir/config/runtime.exs:210, Dockerfile:67 | filesystem | elixir/lib/teslamate/terrain.ex::do_get_elevation | elixir/lib/teslamate/terrain.ex::do_get_elevation |
| files/import_dir | directory of TeslaFi CSV files and optional fallback tm_encryption.key (IMPORT_DIR) | elixir/config/runtime.exs:207, elixir/lib/teslamate/vault.ex:131 | filesystem |  | elixir/lib/teslamate/import.ex::init, elixir/lib/teslamate/vault.ex::get_encryption_key_from |
| files/tzdata | Tzdata runtime timezone database directory (TZDATA_DIR) | elixir/config/runtime.exs:214 | filesystem |  | elixir/config/config.exs:70 |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| elixir/config/runtime.exs:212 | ENCRYPTION_KEY | elixir/lib/teslamate/vault.ex:101 |
| elixir/config/runtime.exs:118, grafana/datasource.yml:7 | DATABASE_USER | elixir/lib/teslamate/repo.ex |
| elixir/config/runtime.exs:119, grafana/datasource.yml:13 | DATABASE_PASS | elixir/lib/teslamate/repo.ex |
| elixir/config/runtime.exs:142, grafana/datasource.yml:17 | DATABASE_NAME | elixir/lib/teslamate/repo.ex |
| elixir/config/runtime.exs:120, grafana/datasource.yml:6 | DATABASE_HOST | elixir/lib/teslamate/repo.ex |
| elixir/config/runtime.exs:121, grafana/Dockerfile:36 | DATABASE_PORT | elixir/lib/teslamate/repo.ex |
| elixir/config/runtime.exs:115 | DATABASE_SOCKET_DIR | elixir/lib/teslamate/repo.ex |
| elixir/config/runtime.exs:144 | DATABASE_SSL | elixir/lib/teslamate/repo.ex |
| elixir/config/runtime.exs:64 | PORT | elixir/lib/teslamate_web/endpoint.ex |
| elixir/config/runtime.exs:67 | HTTP_BINDING_ADDRESS | elixir/lib/teslamate_web/endpoint.ex |
| elixir/config/runtime.exs:181 | VIRTUAL_HOST | elixir/lib/teslamate_web/endpoint.ex |
| elixir/config/runtime.exs:182 | URL_PATH | elixir/lib/teslamate_web/endpoint.ex |
| elixir/config/runtime.exs:185 | SECRET_KEY_BASE | elixir/lib/teslamate_web/endpoint.ex |
| elixir/config/runtime.exs:186 | SIGNING_SALT | elixir/lib/teslamate_web/endpoint.ex |
| elixir/config/runtime.exs:187 | CHECK_ORIGIN | elixir/lib/teslamate_web/endpoint.ex |
| elixir/config/runtime.exs:189 | DISABLE_MQTT | elixir/lib/teslamate/application.ex:20 |
| elixir/config/runtime.exs:191 | MQTT_HOST | elixir/lib/teslamate/mqtt.ex:50 |
| elixir/config/runtime.exs:192 | MQTT_PORT | elixir/lib/teslamate/mqtt.ex:56 |
| elixir/config/runtime.exs:193 | MQTT_USERNAME | elixir/lib/teslamate/mqtt.ex:60 |
| elixir/config/runtime.exs:194 | MQTT_PASSWORD | elixir/lib/teslamate/mqtt.ex:61 |
| elixir/config/runtime.exs:199 | MQTT_HOME_ASSISTANT_DISCOVERY | elixir/lib/teslamate/mqtt/pubsub/vehicle_subscriber.ex:80 |
| elixir/config/runtime.exs:207 | IMPORT_DIR | elixir/lib/teslamate/application.ex:22, elixir/lib/teslamate/vault.ex:131 |
| elixir/config/runtime.exs:210, Dockerfile:67 | SRTM_CACHE | elixir/lib/teslamate/terrain.ex:191 |
| elixir/config/runtime.exs:214 | TZDATA_DIR | elixir/config/config.exs:70 |
| elixir/lib/tesla_api/vehicle.ex:31, elixir/lib/teslamate/http.ex:13 | TESLA_API_HOST | elixir/lib/tesla_api/vehicle.ex:31, elixir/lib/tesla_api/vehicle.ex:44, elixir/lib/tesla_api/vehicle.ex:57 |
| elixir/lib/tesla_api/auth.ex:16, elixir/lib/teslamate/http.ex:18 | TESLA_AUTH_HOST | elixir/lib/tesla_api/auth.ex:70, elixir/lib/tesla_api/auth/refresh.ex:15, elixir/lib/teslamate_web/live/signin_live/index.ex:20 |
| elixir/lib/tesla_api/stream.ex:44 | TESLA_WSS_HOST | elixir/lib/tesla_api/stream.ex:41, elixir/lib/tesla_api/stream.ex:44 |
| elixir/lib/teslamate/locations/geocoder.ex:14 | NOMINATIM_API_HOST | elixir/lib/teslamate/locations/geocoder.ex:14 |
| elixir/lib/teslamate/http.ex:6 | NOMINATIM_PROXY | elixir/lib/teslamate/http.ex:6 |
| Dockerfile:52, elixir/lib/teslamate/version/revision.ex:23 | TESLAMATE_REVISION | elixir/lib/teslamate/version/revision.ex:39 |
| rust/src/config.rs:3 | ADD_OPERAND_A | rust/src/main.rs:16 |
| rust/src/config.rs:6 | ADD_OPERAND_B | rust/src/main.rs:16 |
| rust/src/logging.rs:14 | OTEL_EXPORTER_OTLP_ENDPOINT | rust/src/logging.rs:47 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | env | also_in | shell | targets | from_docs | configured_in | before | runner | scope | interactive | port | port_in | surface | note | evidence | ports | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | teslamate@elixir |  |  | elixir | mix, deps.get | ci | dichiarato | .github/actions/setup-elixir-and-cache-deps/action.yml:65 | run: mix deps.get | Fetches Hex dependencies for the Elixir application in CI. | `{"files": [{"name": "elixir/mix.exs", "at": "elixir/mix.exs:1"}, {"name": "elixir/mix.lock", "at": "elixir/mix.lock:1"}], "tools": [{"name": "elixir", "at": ".github/actions/setup-elixir-and-cache-deps/action.yml:7"}, {"name": "erlang", "at": ".github/actions/setup-elixir-and-cache-deps/action.yml:11"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | teslamate@elixir |  |  | . | mix, deps.get | project | dichiarato | nix/flake-modules/devenv.nix:82 | MIX_EXS=elixir/mix.exs mix deps.get | Fetches Hex dependencies from the repository root inside the Nix devenv shell and lint wrapper. | `{"env": [{"name": "MIX_EXS", "at": "nix/flake-modules/devenv.nix:82"}], "files": [{"name": "elixir/mix.exs", "at": "elixir/mix.exs:1"}, {"name": "elixir/mix.lock", "at": "elixir/mix.lock:1"}], "tools": [{"name": "elixir", "at": "nix/flake-modules/devenv.nix:43"}]}` | not measured | `{"MIX_EXS": "elixir/mix.exs"}` | nix/flake-modules/formatter.nix:174 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | teslamate@elixir |  |  | elixir | mix, local.rebar, --force | project | dichiarato | Dockerfile:22 | mix local.rebar --force | Installs a local copy of Rebar3 inside the Docker builder image. | `{"tools": [{"name": "elixir", "at": "Dockerfile:5"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | teslamate@elixir |  |  | elixir | mix, local.hex, --force | project | dichiarato | Dockerfile:23 | mix local.hex --force | Installs a local copy of Hex inside the Docker builder image. | `{"tools": [{"name": "elixir", "at": "Dockerfile:5"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | teslamate@elixir |  |  | elixir | mix, deps.get, --only, $MIX_ENV | project | dichiarato | Dockerfile:29 | mix deps.get --only $MIX_ENV | Fetches production-only Hex dependencies in the Docker build stage. | `{"env": [{"name": "MIX_ENV", "at": "Dockerfile:25"}], "files": [{"name": "elixir/mix.exs", "at": "Dockerfile:28"}, {"name": "elixir/mix.lock", "at": "Dockerfile:28"}], "commands": [{"name": "mix local.hex --force", "at": "Dockerfile:23"}]}` | not measured | `{"MIX_ENV": "prod"}` |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | teslamate@elixir |  |  | elixir | mix, setup | project | dichiarato | elixir/mix.exs:93 | setup: ["deps.get", "ecto.setup", "cmd --cd assets npm ci --no-audit --loglevel=error"] | Installs Hex dependencies, creates and migrates the development Postgres database, and runs npm ci in elixir/assets. | `{"services": [{"name": "postgresql", "at": "elixir/config/runtime.exs:117"}], "tools": [{"name": "elixir", "at": "elixir/mix.exs:8"}, {"name": "node", "at": "Dockerfile:14"}]}` | not measured |  | website/docs/development.mdx:102 |  | teslamate@elixir, assets |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | teslamate@elixir |  |  | elixir | mix, ecto.setup | project | dichiarato | elixir/mix.exs:94 | "ecto.setup": ["ecto.create", "ecto.migrate"] | Creates the Ecto PostgreSQL database and applies all migrations. | `{"services": [{"name": "postgresql", "at": "elixir/config/runtime.exs:117"}], "commands": [{"name": "mix deps.get", "at": "elixir/mix.exs:93"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | teslamate@elixir |  |  | elixir | mix, ecto.setup | project | dichiarato | website/docs/development.mdx:105 | MIX_ENV=test mix ecto.setup | Creates and migrates the teslamate_test PostgreSQL database for local ExUnit runs. | `{"services": [{"name": "postgresql", "at": "elixir/config/runtime.exs:117"}], "env": [{"name": "MIX_ENV", "at": "website/docs/development.mdx:105"}]}` | not measured | `{"MIX_ENV": "test"}` |  |  |  | yes | elixir/mix.exs:94 |  |  |  |  |  |  |  |  |  |  |  |
| prepares | teslamate@elixir |  |  | elixir | mix, ecto.reset | project | dichiarato | elixir/mix.exs:95 | "ecto.reset": ["ecto.drop", "ecto.setup"] | Drops, recreates, and migrates the PostgreSQL database. | `{"services": [{"name": "postgresql", "at": "elixir/config/runtime.exs:117"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | teslamate@elixir |  | elixir/mix.exs | elixir | mix, ecto.create | project | dichiarato | elixir/mix.exs:94 | "ecto.create" | Creates the PostgreSQL database configured for TeslaMate.Repo. | `{"services": [{"name": "postgresql", "at": "elixir/config/runtime.exs:117"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | teslamate@elixir |  | elixir/mix.exs | elixir | mix, ecto.migrate | project | dichiarato | elixir/mix.exs:94 | "ecto.migrate" | Applies pending Ecto database migrations from elixir/priv/repo/migrations. | `{"services": [{"name": "postgresql", "at": "elixir/config/runtime.exs:117"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | teslamate@elixir |  | entrypoint.sh | . | bin/teslamate, eval, TeslaMate.Release.wait_for_database_and_migrate() | project | dichiarato | entrypoint.sh:13 | bin/teslamate eval "TeslaMate.Release.wait_for_database_and_migrate()" | Waits for PostgreSQL connectivity and applies Ecto migrations before starting the containerized OTP release. | `{"services": [{"name": "postgresql", "at": "elixir/config/runtime.exs:117"}], "env": [{"name": "DATABASE_USER", "at": "elixir/config/runtime.exs:118"}, {"name": "DATABASE_PASS", "at": "elixir/config/runtime.exs:119"}, {"name": "DATABASE_HOST", "at": "elixir/config/runtime.exs:120"}, {"name": "DATABASE_NAME", "at": "elixir/config/runtime.exs:142"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | teslamate@elixir |  |  | . | teslamate, eval, TeslaMate.Release.migrate | project | dichiarato | nix/module.nix:232 | ExecStartPre = ''${getExe teslamate} eval "TeslaMate.Release.migrate"''; | Runs Ecto database migrations in NixOS systemd ExecStartPre before starting TeslaMate. | `{"services": [{"name": "postgresql", "at": "nix/module.nix:304"}], "env": [{"name": "DATABASE_USER", "at": "nix/module.nix:241"}, {"name": "DATABASE_NAME", "at": "nix/module.nix:242"}, {"name": "DATABASE_HOST", "at": "nix/module.nix:243"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | teslamate@elixir |  |  | elixir | mix, dialyzer, --plt | ci | dichiarato | .github/workflows/elixir_dep_verification_and_static_analysis.yml:57 | run: mix dialyzer --plt | Builds Dialyzer Persistent Lookup Tables (PLTs) in CI when not restored from cache. |  | not measured |  |  |  |  |  |  | `[{"root": "elixir", "argv": ["mix", "deps.get"], "declared_in": ".github/actions/setup-elixir-and-cache-deps/action.yml:65"}, {"root": "elixir", "argv": ["mix", "compile", "--warnings-as-errors"], "declared_in": ".github/workflows/elixir_dep_verification_and_static_analysis.yml:35"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | teslamate@elixir |  |  | elixir | mix, compile, --warnings-as-errors | ci | dichiarato | .github/workflows/elixir_test.yml:48 | run: mix compile --warnings-as-errors | Compiles the Elixir project in CI failing on any compiler warning. | `{"env": [{"name": "MIX_ENV", "at": ".github/workflows/elixir_test.yml:24"}], "tools": [{"name": "elixir", "at": ".github/actions/setup-elixir-and-cache-deps/action.yml:7"}]}` | not measured | `{"MIX_ENV": "test"}` | .github/workflows/elixir_dep_verification_and_static_analysis.yml:35 |  |  |  |  | `[{"root": "elixir", "argv": ["mix", "deps.get"], "declared_in": ".github/actions/setup-elixir-and-cache-deps/action.yml:65"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | teslamate@elixir |  |  | elixir | mix, deps.compile | project | dichiarato | Dockerfile:33 | RUN mix deps.compile | Compiles fetched Elixir dependencies in the Docker build stage. | `{"env": [{"name": "MIX_ENV", "at": "Dockerfile:25"}]}` | not measured | `{"MIX_ENV": "prod"}` |  |  |  |  |  | `[{"root": "elixir", "argv": ["mix", "deps.get", "--only", "$MIX_ENV"], "declared_in": "Dockerfile:29"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | teslamate@elixir |  |  | elixir | mix, assets.deploy | project | dichiarato | elixir/mix.exs:96 | "assets.deploy": ["cmd --cd assets node scripts/build.js", "phx.digest"] | Builds minified JS/SCSS assets via esbuild and generates Phoenix static digests. | `{"tools": [{"name": "node", "at": "Dockerfile:14"}, {"name": "elixir", "at": "Dockerfile:5"}]}` | not measured |  | Dockerfile:40 |  | teslamate@elixir, assets |  |  | `[{"root": "elixir", "argv": ["npm", "ci", "--prefix", "./assets", "--progress=false", "--no-audit", "--loglevel=error"], "declared_in": "Dockerfile:36"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | teslamate@elixir |  |  | elixir | mix, compile | project | dichiarato | Dockerfile:53 | RUN mix compile | Compiles TeslaMate Elixir modules, embedding VERSION, TESLAMATE_REVISION, legal files, and Grafana dashboard metadata. | `{"env": [{"name": "TESLAMATE_REVISION", "at": "Dockerfile:52"}], "files": [{"name": "VERSION", "at": "Dockerfile:46"}, {"name": "grafana/dashboards", "at": "Dockerfile:45"}]}` | not measured |  | website/docs/development.mdx:129 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | teslamate@elixir |  |  | elixir | mix, release, --path, /opt/built | project | dichiarato | Dockerfile:56 | RUN mix release --path /opt/built | Assembles the standalone Elixir OTP release into /opt/built for the runtime container image. | `{"env": [{"name": "MIX_ENV", "at": "Dockerfile:25"}]}` | not measured | `{"MIX_ENV": "prod"}` |  |  |  |  |  | `[{"root": "elixir", "argv": ["mix", "deps.get", "--only", "$MIX_ENV"], "declared_in": "Dockerfile:29"}, {"root": "elixir", "argv": ["mix", "deps.compile"], "declared_in": "Dockerfile:33"}, {"root": "elixir", "argv": ["mix", "assets.deploy"], "declared_in": "Dockerfile:40"}, {"root": "elixir", "argv": ["mix", "compile"], "declared_in": "Dockerfile:53"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | teslamate@elixir |  |  | elixir | mix, phx.digest, --no-deps-check | project | dichiarato | nix/flake-modules/package.nix:109 | mix phx.digest --no-deps-check | Digests and compresses compiled static assets during the Nix mixRelease build. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | teslamate@elixir |  |  | elixir | mix, test, --warnings-as-errors | ci | dichiarato | .github/workflows/elixir_test.yml:52 | run: mix test --warnings-as-errors | Runs the ExUnit test suite (domain, telemetry state machine, LiveView, controllers, and Grafana SQL queries) against Postgres in CI. | `{"services": [{"name": "postgresql", "at": ".github/workflows/elixir_test.yml:28"}], "env": [{"name": "MIX_ENV", "at": ".github/workflows/elixir_test.yml:24"}, {"name": "ELIXIR_ASSERT_TIMEOUT", "at": ".github/workflows/elixir_test.yml:7"}, {"name": "POSTGRES_PASSWORD", "at": ".github/workflows/elixir_test.yml:31"}], "tools": [{"name": "elixir", "at": ".github/actions/setup-elixir-and-cache-deps/action.yml:7"}]}` | not measured | `{"MIX_ENV": "test", "ELIXIR_ASSERT_TIMEOUT": "1000"}` |  |  |  |  |  | `[{"root": "elixir", "argv": ["mix", "deps.get"], "declared_in": ".github/actions/setup-elixir-and-cache-deps/action.yml:65"}, {"root": "elixir", "argv": ["mix", "compile", "--warnings-as-errors"], "declared_in": ".github/workflows/elixir_test.yml:48"}]` | exunit | integration |  |  |  |  |  |  |  |  |
| tests | teslamate@elixir |  |  | elixir | mix, test, --warnings-as-errors | project | dichiarato | nix/flake-modules/devenv.nix:85 | mix test --warnings-as-errors | Runs the ExUnit test suite failing on compiler warnings inside the Nix devenv enterTest hook. | `{"services": [{"name": "postgresql", "at": "nix/flake-modules/devenv.nix:97"}], "tools": [{"name": "elixir", "at": "nix/flake-modules/devenv.nix:43"}]}` | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["mix", "deps.get"], "declared_in": "nix/flake-modules/devenv.nix:82"}]` | exunit | integration |  |  |  |  |  |  |  |  |
| tests | teslamate@elixir |  |  | elixir | mix, coveralls.github | ci | dichiarato | .github/workflows/elixir_test.yml:56 | run: mix coveralls.github | Runs the ExUnit suite with ExCoveralls coverage reporting on main branch builds. | `{"services": [{"name": "postgresql", "at": ".github/workflows/elixir_test.yml:28"}], "env": [{"name": "MIX_ENV", "at": ".github/workflows/elixir_test.yml:24"}]}` | not measured | `{"MIX_ENV": "test"}` |  |  |  |  |  | `[{"root": "elixir", "argv": ["mix", "test", "--warnings-as-errors"], "declared_in": ".github/workflows/elixir_test.yml:52"}]` | exunit | integration |  |  |  |  |  |  |  |  |
| tests | teslamate@elixir |  |  | elixir | mix, test | project | dichiarato | elixir/mix.exs:97 | test: ["ecto.create --quiet", "ecto.migrate --quiet", "test --no-start"] | Creates and migrates teslamate_test and runs ExUnit with --no-start. | `{"services": [{"name": "postgresql", "at": "elixir/config/runtime.exs:117"}]}` | not measured |  |  |  |  |  |  | `[{"root": "elixir", "argv": ["mix", "deps.get"], "declared_in": "elixir/mix.exs:93"}]` | exunit | integration |  |  |  |  |  |  |  |  |
| tests | teslamate@elixir |  |  | elixir | mix, ci | project | dichiarato | elixir/mix.exs:98 | ci: [ | Runs formatting, unused-deps, gettext checks, and mix test --raise --warnings-as-errors. | `{"services": [{"name": "postgresql", "at": "elixir/config/runtime.exs:117"}]}` | not measured |  | website/docs/development.mdx:26, website/docs/development.mdx:164 |  |  |  |  |  | exunit | integration |  |  |  |  |  |  |  |  |
| starts | teslamate@elixir | Web app |  | elixir | iex, -S, mix, phx.server | project | dichiarato | website/docs/development.mdx:113 | iex -S mix phx.server | Starts the local Phoenix development server with live reload, esbuild asset watcher, and an interactive IEx shell on port 4000. | `{"services": [{"name": "postgresql", "at": "elixir/config/runtime.exs:117"}, {"name": "mosquitto", "at": "elixir/config/runtime.exs:191"}], "tools": [{"name": "elixir", "at": "elixir/mix.exs:8"}, {"name": "node", "at": "elixir/config/dev.exs:8"}]}` | not measured |  |  |  |  | yes | elixir/config/runtime.exs:64 | `[{"root": "elixir", "argv": ["mix", "setup"], "declared_in": "elixir/mix.exs:93"}]` |  |  | yes | 4000 | elixir/config/runtime.exs:64 | web | MQTT can be skipped by setting DISABLE_MQTT=true (elixir/config/runtime.exs:189). |  |  |  |
| starts | teslamate@elixir | Web app |  | . | bin/teslamate, start | project | dichiarato | Dockerfile:96 | CMD ["bin/teslamate", "start"] | Starts the compiled TeslaMate Elixir OTP release listening on port 4000 inside the Docker container. | `{"services": [{"name": "postgresql", "at": "elixir/config/runtime.exs:117"}], "env": [{"name": "ENCRYPTION_KEY", "at": "elixir/config/runtime.exs:212"}, {"name": "DATABASE_USER", "at": "elixir/config/runtime.exs:118"}, {"name": "DATABASE_PASS", "at": "elixir/config/runtime.exs:119"}, {"name": "DATABASE_NAME", "at": "elixir/config/runtime.exs:142"}, {"name": "DATABASE_HOST", "at": "elixir/config/runtime.exs:120"}, {"name": "MQTT_HOST", "at": "elixir/config/runtime.exs:191"}]}` | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["bin/teslamate", "eval", "TeslaMate.Release.wait_for_database_and_migrate()"], "declared_in": "entrypoint.sh:13"}]` |  |  |  | 4000 | Dockerfile:93 | web |  |  |  |  |
| starts | teslamate@elixir | Web app |  | . | teslamate, start | project | dichiarato | nix/module.nix:233 | ExecStart = "${getExe teslamate} start"; | Starts the NixOS-packaged TeslaMate OTP release as a systemd service on port 4000. | `{"services": [{"name": "postgresql", "at": "nix/module.nix:304"}], "env": [{"name": "PORT", "at": "nix/module.nix:240"}, {"name": "DATABASE_USER", "at": "nix/module.nix:241"}, {"name": "DATABASE_NAME", "at": "nix/module.nix:242"}, {"name": "DATABASE_HOST", "at": "nix/module.nix:243"}, {"name": "ENCRYPTION_KEY", "at": "nix/module.nix:36"}]}` | not measured |  |  |  |  |  |  | `[{"root": ".", "argv": ["teslamate", "eval", "TeslaMate.Release.migrate"], "declared_in": "nix/module.nix:232"}]` |  |  |  | 4000 | nix/module.nix:57 | web |  |  |  |  |
| starts | teslamate@elixir | Web app |  | . | tini, --, /bin/dash, /entrypoint.sh, bin/teslamate, start | project | dichiarato | Dockerfile:95 | ENTRYPOINT ["tini", "--", "/bin/dash", "/entrypoint.sh"] | Container entrypoint capping open file descriptors, waiting for Postgres, running migrations, and starting bin/teslamate. | `{"services": [{"name": "postgresql", "at": "elixir/config/runtime.exs:117"}], "env": [{"name": "ULIMIT_MAX_NOFILE", "at": "entrypoint.sh:4"}, {"name": "ENCRYPTION_KEY", "at": "elixir/config/runtime.exs:212"}, {"name": "DATABASE_USER", "at": "elixir/config/runtime.exs:118"}, {"name": "DATABASE_PASS", "at": "elixir/config/runtime.exs:119"}, {"name": "DATABASE_NAME", "at": "elixir/config/runtime.exs:142"}, {"name": "DATABASE_HOST", "at": "elixir/config/runtime.exs:120"}]}` | not measured |  |  |  |  |  |  |  |  |  |  | 4000 | Dockerfile:93 | web |  |  |  |  |
| debug | teslamate@elixir | Web app |  | elixir | iex, -S, mix, phx.server | project | dichiarato | website/docs/development.mdx:113 | iex -S mix phx.server | Runs the Phoenix server inside an interactive IEx shell with debug_errors enabled for live module reloading and BEAM inspection. | `{"services": [{"name": "postgresql", "at": "elixir/config/runtime.exs:117"}]}` | not measured |  |  |  |  | yes | elixir/config/dev.exs:4 | `[{"root": "elixir", "argv": ["mix", "setup"], "declared_in": "elixir/mix.exs:93"}]` |  |  | yes | 4000 | elixir/config/runtime.exs:64 | web |  |  |  |  |
| prepares | assets |  |  | elixir | npm, ci, --prefix, ./assets, --progress=false, --no-audit, --loglevel=error | project | dichiarato | Dockerfile:36 | RUN npm ci --prefix ./assets | Installs locked npm dependencies for the Phoenix frontend asset pipeline. | `{"files": [{"name": "elixir/assets/package.json", "at": "Dockerfile:35"}, {"name": "elixir/assets/package-lock.json", "at": "Dockerfile:35"}], "tools": [{"name": "node", "at": "Dockerfile:14"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  | elixir/assets/package.json references file:../deps/phoenix*, so mix deps.get must run first. |  |  |  |
| prepares | assets |  | elixir/mix.exs | elixir/assets | npm, ci, --no-audit, --loglevel=error | project | dichiarato | elixir/mix.exs:93 | cmd --cd assets npm ci --no-audit --loglevel=error | Installs frontend npm packages from within the mix setup alias. |  | not measured |  |  |  |  |  |  | `[{"root": "elixir", "argv": ["mix", "deps.get"], "declared_in": "elixir/mix.exs:93"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | assets |  |  | elixir/assets | npm, run, deploy | project | dichiarato | elixir/assets/package.json:6 | "deploy": "node scripts/build.js" | Bundles and minifies app.js and Bulma/SCSS into elixir/priv/static/assets using esbuild. |  | not measured |  |  |  |  |  |  | `[{"root": "elixir/assets", "argv": ["npm", "ci", "--no-audit", "--loglevel=error"], "declared_in": "elixir/mix.exs:93"}]` |  |  |  |  |  |  |  |  |  |  |
| builds | assets |  |  | elixir | npm, run, deploy, --prefix, ./assets | project | dichiarato | nix/flake-modules/package.nix:104 | npm run deploy --prefix ./assets | Bundles minified frontend assets from elixir/ during the Nix mixRelease postBuild phase. | `{"tools": [{"name": "node", "at": "nix/flake-modules/package.nix:52"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | assets |  | elixir/mix.exs | elixir/assets | node, scripts/build.js | project | dichiarato | elixir/mix.exs:96 | node scripts/build.js | Runs the esbuild asset build script in production mode (default when NODE_ENV is unset). |  | not measured |  | elixir/assets/package.json:6 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | assets |  |  | elixir/assets | node, scripts/build.js | project | dichiarato | elixir/config/dev.exs:8 | node: [ | Runs esbuild in watch mode with sourcemaps as a Phoenix development endpoint watcher. | `{"env": [{"name": "NODE_ENV", "at": "elixir/config/dev.exs:11"}], "commands": [{"name": "npm ci --no-audit --loglevel=error", "at": "elixir/mix.exs:93"}]}` | not measured | `{"NODE_ENV": "development"}` |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | teslamate-rust |  |  | . | nix, build, .#teslamate-rust, --no-link, --print-build-logs | ci | dichiarato | .github/workflows/rust_test.yml:24 | run: nix build .#teslamate-rust --no-link --print-build-logs | Builds the teslamate-rust Cargo crate via Nix buildRustPackage and runs its unit tests in CI. | `{"tools": [{"name": "nix", "at": ".github/workflows/rust_test.yml:19"}]}` | not measured |  |  |  |  |  |  |  | cargo test | unit |  |  |  |  |  |  |  |  |
| tests | teslamate-rust |  |  | rust | cargo, test | convention | dichiarato | rust/Cargo.toml:1 | [package] | Runs the Rust unit tests covering CLI flags, env vars, VERSION parsing, and OpenTelemetry configuration. |  | not measured |  |  |  |  |  |  |  | cargo test | unit |  |  |  |  |  | rust/src/main.rs:51, rust/src/cli.rs:21, rust/src/config.rs:36, rust/src/logging.rs:237, rust/src/version_file.rs:25 |  |  |
| builds | teslamate-rust |  |  | rust | cargo, build | convention | dichiarato | rust/Cargo.toml:1 | [package] | Compiles the teslamate-rust binary crate embedding the version from ../VERSION. | `{"files": [{"name": "VERSION", "at": "rust/build.rs:7"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | teslamate-rust |  |  | rust | cargo, run | convention | dichiarato | rust/Cargo.toml:2 | name = "teslamate-rust" | Builds and executes the headless teslamate-rust CLI binary. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  | Headless CLI target; no network port or UI surface. |  |  |  |
| prepares | teslamate@website |  |  | website | npm, i | project | dichiarato | website/README.md:8 | npm i | Installs Docusaurus and React dependencies for the documentation site. | `{"files": [{"name": "website/package.json", "at": "website/package.json:1"}, {"name": "website/package-lock.json", "at": "website/package-lock.json:1"}], "tools": [{"name": "node", "at": ".node-version:1"}]}` | not measured |  |  |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | teslamate@website |  |  | website | npm, run, build | project | dichiarato | website/package.json:8 | "build": "docusaurus build" | Builds the static Docusaurus documentation site into website/build. |  | not measured |  | website/README.md:22 |  |  |  |  | `[{"root": "website", "argv": ["npm", "i"], "declared_in": "website/README.md:8"}]` |  |  |  |  |  |  |  |  |  |  |
| starts | teslamate@website | Documentation site |  | website | npm, start | project | dichiarato | website/package.json:7 | "start": "docusaurus start" | Starts the Docusaurus local development server for the documentation site. |  | not measured |  | website/README.md:14 |  |  |  |  | `[{"root": "website", "argv": ["npm", "i"], "declared_in": "website/README.md:8"}]` |  |  |  |  |  | web | No file declares the listening port; Docusaurus defaults to port 3000. |  |  |  |
| builds | grafana |  |  | . | make, grafana | project | dichiarato | Makefile:20 | grafana: vsn ## Build  teslamate-grafana Docker image | Builds the teslamate-grafana Docker image with provisioned dashboards and PostgreSQL datasource. | `{"tools": [{"name": "docker", "at": "Makefile:21"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | grafana |  | Makefile | . | docker, build, --pull, -f, grafana/Dockerfile, -t, teslamate-grafana, . | project | dichiarato | Makefile:21 | docker build --pull -f grafana/Dockerfile -t teslamate-grafana . | The docker build invocation inside make grafana. | `{"files": [{"name": "grafana/Dockerfile", "at": "Makefile:21"}], "tools": [{"name": "docker", "at": "Makefile:21"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | grafana |  |  | . | ./grafana/dashboards.sh, restore | project | dichiarato | grafana/dashboards.sh:57 | restore) restore ;; | Uploads dashboard JSON files from grafana/dashboards/ to a running Grafana instance via its HTTP API. | `{"services": [{"name": "grafana", "at": "grafana/dashboards.sh:18"}], "env": [{"name": "URL", "at": "grafana/dashboards.sh:18"}, {"name": "GRAFANA_API_TOKEN", "at": "grafana/dashboards.sh:19"}, {"name": "DASHBOARDS_DIRECTORY", "at": "grafana/dashboards.sh:20"}], "tools": [{"name": "jq", "at": "nix/flake-modules/devenv.nix:48"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| starts | grafana | Grafana dashboards |  | . | docker, compose, up, grafana | project | dichiarato | website/docs/development.mdx:226 | docker compose up grafana | Starts the Grafana container provisioned with TeslaMate dashboards on port 3000 for local dashboard editing. | `{"services": [{"name": "postgresql", "at": "grafana/datasource.yml:5"}], "env": [{"name": "DATABASE_USER", "at": "grafana/datasource.yml:7"}, {"name": "DATABASE_PASS", "at": "grafana/datasource.yml:13"}, {"name": "DATABASE_NAME", "at": "grafana/datasource.yml:17"}, {"name": "DATABASE_HOST", "at": "grafana/datasource.yml:6"}], "tools": [{"name": "docker", "at": "website/docs/development.mdx:226"}]}` | not measured |  |  |  |  | yes | grafana/Dockerfile:57 |  |  |  |  | 3000 | grafana/Dockerfile:57 | web | Requires creating a local docker-compose.yml from the snippet in website/docs/development.mdx:205-221. |  |  |  |
| builds | . |  |  | . | make, teslamate | project | dichiarato | Makefile:14 | teslamate: vsn ## Build teslamate Docker image | Builds the TeslaMate Docker image from Dockerfile passing the current git commit as TESLAMATE_REVISION. | `{"tools": [{"name": "docker", "at": "Makefile:15"}]}` | not measured |  | website/docs/development.mdx:196 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  | Makefile | . | docker, build, --pull, --build-arg, TESLAMATE_REVISION=$(REVISION), -t, $(APP_NAME):$(APP_VSN)-$(REVISION), -t, $(APP_NAME), . | project | dichiarato | Makefile:15 | docker build --pull | The docker build invocation inside make teslamate. | `{"files": [{"name": "Dockerfile", "at": "Dockerfile:1"}], "tools": [{"name": "docker", "at": "Makefile:15"}]}` | not measured |  |  | yes |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | nix, build, --override-input, devenv-root, "file+file://"<(printf %s "$PWD") | project | dichiarato | website/docs/development.mdx:330 | nix build --override-input devenv-root | Builds the default Nix flake package (TeslaMate Elixir OTP release with bundled assets). | `{"tools": [{"name": "nix", "at": "flake.nix:1"}]}` | not measured |  |  | yes |  | yes | nix/flake-modules/package.nix:142 |  |  |  |  |  |  |  |  |  |  |  |
| tests | . |  |  | . | nix, build, .#checks.x86_64-linux.default, --no-link, --print-build-logs | ci | dichiarato | .github/workflows/nix_test.yml:26 | run: nix build .#checks.x86_64-linux.default --no-link --print-build-logs | Builds TeslaMate and boots PostgreSQL, TeslaMate, and Grafana inside a NixOS VM to verify port 4000 opens. | `{"tools": [{"name": "nix", "at": ".github/workflows/nix_test.yml:19"}]}` | not measured |  |  |  |  |  |  |  | nixosTest | integration |  |  |  |  |  |  |  |  |
| tests | . |  |  | . | nix, flake, check, --override-input, devenv-root, "file+file://"<(printf %s "$PWD"), ., --all-systems | project | dichiarato | website/docs/development.mdx:329 | nix flake check --override-input devenv-root | Evaluates and runs all flake checks (NixOS module test, Rust tests/Clippy, REUSE, zizmor, and treefmt.toml sync). | `{"tools": [{"name": "nix", "at": "flake.nix:1"}]}` | not measured |  |  | yes |  | yes | nix/flake-modules/checks.nix:100 |  | nixosTest | integration |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | devenv, up | project | dichiarato | nix/flake-modules/devenv.nix:92 | devenv up | Starts local PostgreSQL (port 7000) and Mosquitto MQTT (port 7001) services in a process-compose TUI for local development. | `{"tools": [{"name": "nix", "at": "flake.nix:10"}, {"name": "devenv", "at": "nix/flake-modules/devenv.nix:4"}]}` | not measured |  | website/docs/development.mdx:332 |  |  |  |  |  |  |  | yes |  |  |  | Can be run non-interactively with devenv up --detached (nix/flake-modules/devenv.nix:94). |  | `[{"service": "postgres", "port": 7000, "port_in": "nix/flake-modules/devenv.nix:22"}, {"service": "mosquitto", "port": 7001, "port_in": "nix/flake-modules/devenv.nix:23"}, {"service": "process-compose", "port": 7002, "port_in": "nix/flake-modules/devenv.nix:24"}]` |  |
| prepares | . |  | nix/flake-modules/devenv.nix | . | mosquitto, -p, 7001 | project | dichiarato | nix/flake-modules/devenv.nix:88 | mosquitto -p | Starts the Mosquitto MQTT broker process managed by devenv on port 7001. | `{"tools": [{"name": "mosquitto", "at": "nix/flake-modules/devenv.nix:50"}]}` | not measured |  |  |  |  |  |  |  |  |  |  | 7001 | nix/flake-modules/devenv.nix:23 |  |  |  |  |  |
| starts |  | Web app |  | . | docker, compose, up | project | dichiarato | website/docs/installation/docker.md:87 | docker compose up | Starts the full documented Docker Compose stack (TeslaMate on 4000, Grafana on 3000, PostgreSQL 19, and Eclipse Mosquitto 2). | `{"env": [{"name": "ENCRYPTION_KEY", "at": "website/docs/installation/docker.md:32"}, {"name": "DATABASE_USER", "at": "website/docs/installation/docker.md:33"}, {"name": "DATABASE_PASS", "at": "website/docs/installation/docker.md:34"}, {"name": "DATABASE_NAME", "at": "website/docs/installation/docker.md:35"}, {"name": "DATABASE_HOST", "at": "website/docs/installation/docker.md:36"}, {"name": "MQTT_HOST", "at": "website/docs/installation/docker.md:37"}, {"name": "POSTGRES_USER", "at": "website/docs/installation/docker.md:49"}, {"name": "POSTGRES_PASSWORD", "at": "website/docs/installation/docker.md:50"}, {"name": "POSTGRES_DB", "at": "website/docs/installation/docker.md:51"}], "tools": [{"name": "docker", "at": "website/docs/installation/docker.md:16"}]}` | not measured |  |  |  |  | yes |  |  |  |  |  |  |  | web | No docker-compose.yml is tracked in the repo; users create it from website/docs/installation/docker.md:26-83. Use -d for detached mode (line 90). |  | `[{"service": "teslamate", "port": 4000, "port_in": "website/docs/installation/docker.md:39"}, {"service": "grafana", "port": 3000, "port_in": "website/docs/installation/docker.md:64"}]` | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | interactive | before | needs | rests_on | in_daodan | whole_system | port | port_in | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | teslamate-rust |  | rust | rust-lldb, target/debug/teslamate-rust | proposal | proposto | Launches the debug binary of teslamate-rust under rust-lldb. | nix/flake-modules/devenv.nix:58 explicitly bundles pkgs.lldb for rust-lldb and lldb-dap debugging of the Rust crate. | yes | `[{"root": "rust", "argv": ["cargo", "build"], "declared_in": "rust/Cargo.toml:1"}]` | `{"tools": [{"name": "lldb", "at": "nix/flake-modules/devenv.nix:58"}]}` | rust/Cargo.toml:2, rust/src/main.rs:15, nix/flake-modules/devenv.nix:58 | not measured |  |  |  |  |
| starts |  | Web app | elixir | mix, phx.server | proposal | proposto | Starts local Postgres and Mosquitto via devenv, prepares the database and assets, and launches the TeslaMate Phoenix server. | No tracked compose file starts the full stack from source; devenv up --detached brings up Postgres and Mosquitto, mix setup prepares deps/DB/assets, and mix phx.server launches the app on port 4000. |  | `[{"root": ".", "argv": ["devenv", "up", "--detached"], "declared_in": "nix/flake-modules/devenv.nix:94"}, {"root": "elixir", "argv": ["mix", "setup"], "declared_in": "elixir/mix.exs:93"}]` | `{"services": [{"name": "postgresql", "at": "nix/flake-modules/devenv.nix:97"}, {"name": "mosquitto", "at": "nix/flake-modules/devenv.nix:87"}], "env": [{"name": "PORT", "at": "nix/flake-modules/devenv.nix:70"}, {"name": "ENCRYPTION_KEY", "at": "nix/flake-modules/devenv.nix:71"}, {"name": "DATABASE_USER", "at": "nix/flake-modules/devenv.nix:72"}, {"name": "DATABASE_PASS", "at": "nix/flake-modules/devenv.nix:73"}, {"name": "DATABASE_NAME", "at": "nix/flake-modules/devenv.nix:74"}, {"name": "DATABASE_HOST", "at": "nix/flake-modules/devenv.nix:75"}, {"name": "DATABASE_PORT", "at": "nix/flake-modules/devenv.nix:76"}, {"name": "MQTT_HOST", "at": "nix/flake-modules/devenv.nix:77"}, {"name": "MQTT_PORT", "at": "nix/flake-modules/devenv.nix:78"}]}` | nix/flake-modules/devenv.nix:94, elixir/mix.exs:93, elixir/config/runtime.exs:64, website/docs/development.mdx:113 | not measured | yes | 4000 | elixir/config/runtime.exs:64 | web |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ENCRYPTION_KEY | Key used by Cloak Vault (AES-256-GCM) to encrypt Tesla API tokens in Postgres; a random ephemeral key is generated if omitted. | yes | teslamate@elixir | starts, prepares | elixir/config/runtime.exs:212, elixir/priv/repo/migrations/20220123131732_encrypt_api_tokens.exs:25 | no | persistent encryption of Tesla API tokens across restarts | elixir/config/runtime.exs:212 | `[{"where": "script", "at": "nix/flake-modules/devenv.nix:71", "how": "literal"}, {"where": "docs", "at": "website/docs/installation/docker.md:32", "how": "literal"}]` |
| DATABASE_USER | PostgreSQL username required in production (defaults to postgres in dev/test). | no | teslamate@elixir, grafana | starts, prepares, tests | elixir/config/runtime.exs:118, elixir/config/runtime.exs:131, grafana/datasource.yml:7 | yes |  | elixir/config/runtime.exs:118 | `[{"where": "script", "at": "nix/flake-modules/devenv.nix:72", "how": "literal"}, {"where": "deployment", "at": "nix/module.nix:241", "how": "reference"}, {"where": "docs", "at": "website/docs/installation/docker.md:33", "how": "literal"}]` |
| DATABASE_PASS | PostgreSQL password required in production when DATABASE_SOCKET_DIR is unset. | yes | teslamate@elixir, grafana | starts, prepares, tests | elixir/config/runtime.exs:119, elixir/config/runtime.exs:132, grafana/datasource.yml:13 | yes |  | elixir/config/runtime.exs:119 | `[{"where": "script", "at": "nix/flake-modules/devenv.nix:73", "how": "literal"}, {"where": "docs", "at": "website/docs/installation/docker.md:34", "how": "literal"}]` |
| DATABASE_NAME | PostgreSQL database name required in production (defaults to teslamate_dev / teslamate_test). | no | teslamate@elixir, grafana | starts, prepares, tests | elixir/config/runtime.exs:142, grafana/datasource.yml:17 | yes |  | elixir/config/runtime.exs:142 | `[{"where": "script", "at": "nix/flake-modules/devenv.nix:74", "how": "literal"}, {"where": "deployment", "at": "nix/module.nix:242", "how": "reference"}, {"where": "docs", "at": "website/docs/installation/docker.md:35", "how": "literal"}]` |
| DATABASE_HOST | PostgreSQL hostname required in production when DATABASE_SOCKET_DIR is unset (defaults to localhost in dev/test). | no | teslamate@elixir, grafana | starts, prepares, tests | elixir/config/runtime.exs:120, grafana/datasource.yml:6 | yes |  | elixir/config/runtime.exs:120 | `[{"where": "script", "at": "nix/flake-modules/devenv.nix:75", "how": "literal"}, {"where": "deployment", "at": "nix/module.nix:243", "how": "reference"}, {"where": "docs", "at": "website/docs/installation/docker.md:36", "how": "literal"}]` |
| DATABASE_PORT | PostgreSQL TCP port (defaults to 5432). | no | teslamate@elixir, grafana | starts, prepares, tests | elixir/config/runtime.exs:121, grafana/datasource.yml:6 | no |  | elixir/config/runtime.exs:121 | `[{"where": "dockerfile", "at": "grafana/Dockerfile:36", "how": "literal"}, {"where": "script", "at": "nix/flake-modules/devenv.nix:76", "how": "reference"}, {"where": "deployment", "at": "nix/module.nix:244", "how": "reference"}]` |
| DATABASE_SOCKET_DIR | Directory containing the local PostgreSQL Unix socket instead of connecting over TCP. | no | teslamate@elixir | starts, prepares | elixir/config/runtime.exs:115 | no | PostgreSQL Unix domain socket connection |  | `[{"where": "deployment", "at": "nix/module.nix:255", "how": "literal"}]` |
| DATABASE_POOL_SIZE | Ecto PostgreSQL connection pool size (defaults to 10). | no | teslamate@elixir | starts | elixir/config/runtime.exs:140 | no |  | elixir/config/runtime.exs:140 |  |
| DATABASE_TIMEOUT | Ecto query timeout in milliseconds (defaults to 60000). | no | teslamate@elixir | starts | elixir/config/runtime.exs:141 | no |  | elixir/config/runtime.exs:141 |  |
| DATABASE_SSL | Enables TLS for PostgreSQL (true or noverify). | no | teslamate@elixir | starts | elixir/config/runtime.exs:144 | no | TLS encryption to PostgreSQL |  |  |
| DATABASE_SSL_CA_CERT_FILE | Path to CA certificate bundle required when DATABASE_SSL=true. | no | teslamate@elixir | starts | elixir/config/runtime.exs:147 | no | verified TLS certificate chain for PostgreSQL |  |  |
| DATABASE_SSL_SNI | Server Name Indication override for PostgreSQL TLS when DATABASE_SSL=noverify. | no | teslamate@elixir | starts | elixir/config/runtime.exs:162 | no | custom SNI hostname when DATABASE_SSL=noverify |  |  |
| DATABASE_SSL_MODE | PostgreSQL SSL mode configured in Grafana's provisioned datasource (defaults to disable). | no | grafana | starts | grafana/datasource.yml:16 | no |  | grafana/Dockerfile:37 | `[{"where": "dockerfile", "at": "grafana/Dockerfile:37", "how": "literal"}, {"where": "deployment", "at": "nix/module.nix:490", "how": "literal"}]` |
| DATABASE_IPV6 | Enables inet6 socket options for PostgreSQL when set to true. | no | teslamate@elixir | starts | elixir/config/runtime.exs:172 | no | IPv6 connection to PostgreSQL |  |  |
| POSTGRES_USER | PostgreSQL superuser created by the official postgres Docker container. | no |  | starts | website/docs/installation/docker.md:49 | no |  |  | `[{"where": "docs", "at": "website/docs/installation/docker.md:49", "how": "literal"}]` |
| POSTGRES_PASSWORD | Password for the official postgres Docker container used in CI and Docker Compose. | yes |  | starts, tests | .github/workflows/elixir_test.yml:31, website/docs/installation/docker.md:50 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/elixir_test.yml:31", "how": "literal"}, {"where": "docs", "at": "website/docs/installation/docker.md:50", "how": "literal"}]` |
| POSTGRES_DB | Initial database created by the official postgres Docker container. | no |  | starts | website/docs/installation/docker.md:51 | no |  |  | `[{"where": "docs", "at": "website/docs/installation/docker.md:51", "how": "literal"}]` |
| PORT | HTTP port listened on by TeslaMateWeb.Endpoint (defaults to 4000 in dev/prod, 4002 in test). | no | teslamate@elixir | starts, debug | elixir/config/runtime.exs:64 | no |  | elixir/config/runtime.exs:64 | `[{"where": "script", "at": "nix/flake-modules/devenv.nix:70", "how": "literal"}, {"where": "deployment", "at": "nix/module.nix:240", "how": "reference"}]` |
| HTTP_BINDING_ADDRESS | IP address or Unix socket path for Phoenix HTTP binding. | no | teslamate@elixir | starts | elixir/config/runtime.exs:67 | no | custom bind IP or Unix socket path | elixir/config/runtime.exs:67 | `[{"where": "deployment", "at": "nix/module.nix:247", "how": "reference"}]` |
| SOCKET_PERM | Octal file permissions applied when binding HTTP_BINDING_ADDRESS to a Unix socket (defaults to 755). | no | teslamate@elixir | starts | elixir/config/runtime.exs:86 | no |  | elixir/config/runtime.exs:86 |  |
| VIRTUAL_HOST | Public host configured on Phoenix Endpoint URL generation (defaults to localhost). | no | teslamate@elixir | starts | elixir/config/runtime.exs:181 | no |  | elixir/config/runtime.exs:181 | `[{"where": "deployment", "at": "nix/module.nix:245", "how": "reference"}]` |
| URL_PATH | URL path prefix when mounting TeslaMate behind a reverse proxy (defaults to /). | no | teslamate@elixir | starts | elixir/config/runtime.exs:182 | no |  | elixir/config/runtime.exs:182 | `[{"where": "deployment", "at": "nix/module.nix:246", "how": "reference"}]` |
| SECRET_KEY_BASE | Phoenix secret key base signing session cookies; randomly generated per start if unset. | yes | teslamate@elixir | starts | elixir/config/runtime.exs:185 | no |  | elixir/config/runtime.exs:185 |  |
| SIGNING_SALT | Phoenix LiveView signing salt; randomly generated per start if unset. | yes | teslamate@elixir | starts | elixir/config/runtime.exs:186 | no |  | elixir/config/runtime.exs:186 |  |
| CHECK_ORIGIN | WebSocket/LiveView origin validation setting (true, false, or comma-separated host list; defaults to false). | no | teslamate@elixir | starts | elixir/config/runtime.exs:187 | no |  | elixir/config/runtime.exs:187 |  |
| DISABLE_MQTT | Disables the MQTT integration when set to true. | no | teslamate@elixir | starts | elixir/config/runtime.exs:189 | no | disables MQTT publisher supervision |  | `[{"where": "deployment", "at": "nix/module.nix:248", "how": "literal"}]` |
| MQTT_HOST | MQTT broker hostname (required in prod unless DISABLE_MQTT=true; defaults to localhost in dev/test). | no | teslamate@elixir | starts | elixir/config/runtime.exs:191 | yes |  | elixir/config/runtime.exs:191 | `[{"where": "script", "at": "nix/flake-modules/devenv.nix:77", "how": "literal"}, {"where": "deployment", "at": "nix/module.nix:258", "how": "reference"}, {"where": "docs", "at": "website/docs/installation/docker.md:37", "how": "literal"}]` |
| MQTT_PORT | MQTT broker TCP/TLS port (defaults to 1883 or 8883 with TLS). | no | teslamate@elixir | starts | elixir/config/runtime.exs:192 | no |  | elixir/lib/teslamate/mqtt.ex:56 | `[{"where": "script", "at": "nix/flake-modules/devenv.nix:78", "how": "reference"}, {"where": "deployment", "at": "nix/module.nix:259", "how": "reference"}]` |
| MQTT_USERNAME | Optional MQTT broker username. | no | teslamate@elixir | starts | elixir/config/runtime.exs:193 | no | MQTT broker authentication |  |  |
| MQTT_PASSWORD | Optional MQTT broker password. | yes | teslamate@elixir | starts | elixir/config/runtime.exs:194 | no | MQTT broker authentication |  |  |
| MQTT_TLS | Enables TLS transport for the MQTT client when set to true. | no | teslamate@elixir | starts | elixir/config/runtime.exs:195 | no | TLS encryption for MQTT |  |  |
| MQTT_TLS_ACCEPT_INVALID_CERTS | Disables MQTT TLS peer certificate verification when set to true. | no | teslamate@elixir | starts | elixir/config/runtime.exs:196 | no | skip MQTT TLS certificate verification |  |  |
| MQTT_NAMESPACE | Optional topic namespace segment inserted under teslamate/<namespace>/cars/. | no | teslamate@elixir | starts | elixir/config/runtime.exs:197 | no | namespaced MQTT topics |  |  |
| MQTT_IPV6 | Uses IPv6 sockets for MQTT when set to true. | no | teslamate@elixir | starts | elixir/config/runtime.exs:198 | no | IPv6 MQTT transport |  |  |
| MQTT_HOME_ASSISTANT_DISCOVERY | Publishes Home Assistant MQTT discovery payloads when set to true. | no | teslamate@elixir | starts | elixir/config/runtime.exs:199 | no | Home Assistant MQTT auto-discovery |  | `[{"where": "deployment", "at": "nix/module.nix:260", "how": "literal"}]` |
| MQTT_HOME_ASSISTANT_DISCOVERY_URL | Optional TeslaMate base URL advertised inside Home Assistant discovery device metadata. | no | teslamate@elixir | starts | elixir/config/runtime.exs:200 | no | Home Assistant device configuration URL |  | `[{"where": "deployment", "at": "nix/module.nix:262", "how": "reference"}]` |
| MQTT_HOME_ASSISTANT_DISCOVERY_PREFIX | Custom MQTT discovery prefix (defaults to homeassistant). | no | teslamate@elixir | starts | elixir/config/runtime.exs:202 | no | custom Home Assistant discovery topic prefix | elixir/lib/teslamate/mqtt/pubsub/home_assistant.ex:16 | `[{"where": "deployment", "at": "nix/module.nix:261", "how": "reference"}]` |
| DEFAULT_GEOFENCE | Optional default geo-fence name published when a vehicle is outside defined geo-fences. | no | teslamate@elixir | starts | elixir/config/runtime.exs:113 | no | fallback geo-fence label |  |  |
| IMPORT_DIR | Directory scanned at startup for TeslaFi CSV files (defaults to import). | no | teslamate@elixir | starts | elixir/config/runtime.exs:207, elixir/lib/teslamate/vault.ex:131 | no | TeslaFi CSV import mode | elixir/config/runtime.exs:207 |  |
| TESLAFI_IMPORT_VEHICLE_ID | Default vehicle_id assigned to imported TeslaFi CSV rows (defaults to 1). | no | teslamate@elixir | starts | elixir/lib/teslamate/import/line_parser.ex:110 | no | vehicle ID assignment during CSV import | elixir/lib/teslamate/import/line_parser.ex:110 |  |
| SRTM_CACHE | Directory where SRTM elevation tiles are cached on disk (defaults to .srtm_cache). | no | teslamate@elixir | starts | elixir/config/runtime.exs:210 | no |  | elixir/config/runtime.exs:210 | `[{"where": "dockerfile", "at": "Dockerfile:67", "how": "literal"}]` |
| TZDATA_DIR | Writable directory for Tzdata timezone files (defaults to /tmp). | no | teslamate@elixir | starts | elixir/config/runtime.exs:214 | no |  | elixir/config/runtime.exs:214 | `[{"where": "script", "at": "nix/flake-modules/devenv.nix:80", "how": "reference"}]` |
| ULIMIT_MAX_NOFILE | Upper cap on open file descriptors applied by entrypoint.sh (defaults to 65536). | no | . | starts | entrypoint.sh:4 | no |  | entrypoint.sh:4 |  |
| TESLAMATE_REVISION | 40-character git commit SHA (optionally with -dirty) embedded into the compiled Elixir version string. | no | teslamate@elixir, . | builds, release | elixir/lib/teslamate/version/revision.ex:39, Dockerfile:52 | no |  |  | `[{"where": "script", "at": "Makefile:16", "how": "reference"}, {"where": "script", "at": "nix/flake-modules/package.nix:121", "how": "reference"}, {"where": "ci", "at": ".github/actions/build/action.yml:86", "how": "reference"}]` |
| MIX_ENV | Mix build environment (dev, test, or prod). | no | teslamate@elixir | prepares, builds, tests, starts | Dockerfile:29, elixir/mix.exs:14, elixir/config/config.exs:72 | no |  |  | `[{"where": "dockerfile", "at": "Dockerfile:25", "how": "literal"}, {"where": "ci", "at": ".github/workflows/elixir_test.yml:24", "how": "literal"}]` |
| MIX_EXS | Path to elixir/mix.exs when invoking Mix from the repository root. | no | teslamate@elixir, . | prepares | nix/flake-modules/devenv.nix:82, nix/flake-modules/formatter.nix:101 | no |  |  | `[{"where": "script", "at": "nix/flake-modules/devenv.nix:82", "how": "literal"}, {"where": "script", "at": "nix/flake-modules/formatter.nix:174", "how": "literal"}]` |
| MIX_REBAR3 | Pinned rebar3 executable path set by Nix devenv and lint scripts. | no | teslamate@elixir, . | prepares, builds | nix/flake-modules/devenv.nix:81, nix/flake-modules/formatter.nix:168 | no |  |  | `[{"where": "script", "at": "nix/flake-modules/devenv.nix:81", "how": "reference"}, {"where": "script", "at": "nix/flake-modules/formatter.nix:168", "how": "reference"}]` |
| RELEASE_COOKIE | Erlang distribution cookie for OTP release RPC commands. | yes | teslamate@elixir | starts | nix/flake-modules/devenv.nix:79 | no |  |  | `[{"where": "script", "at": "nix/flake-modules/devenv.nix:79", "how": "literal"}]` |
| ELIXIR_ASSERT_TIMEOUT | Timeout in milliseconds for ExUnit assert_receive calls (defaults to 300 in test_helper.exs; CI sets 1000). | no | teslamate@elixir | tests | elixir/test/test_helper.exs:28 | no |  | elixir/test/test_helper.exs:28 | `[{"where": "ci", "at": ".github/workflows/elixir_test.yml:7", "how": "literal"}, {"where": "ci", "at": ".github/actions/setup-elixir-and-cache-deps/action.yml:19", "how": "literal"}]` |
| NODE_ENV | Controls whether esbuild runs in development watch mode with sourcemaps or production minified mode. | no | assets | builds, starts | elixir/assets/scripts/build.js:9 | no |  | elixir/assets/scripts/build.js:9 | `[{"where": "script", "at": "elixir/config/dev.exs:11", "how": "literal"}]` |
| TESLA_API_HOST | Base URL override for the Tesla Owner API. | no | teslamate@elixir | starts | elixir/lib/tesla_api/vehicle.ex:31, elixir/lib/teslamate/http.ex:13 | no | custom Tesla API proxy or regional host | elixir/lib/tesla_api/vehicle.ex:31 |  |
| TESLA_API_POOL_SIZE | Finch HTTP connection pool size for Tesla API requests (defaults to 10). | no | teslamate@elixir | starts | elixir/lib/teslamate/http.ex:14 | no |  | elixir/lib/teslamate/http.ex:14 |  |
| TESLA_AUTH_HOST | Base URL override for Tesla OAuth2 authentication (defaults to https://auth.tesla.com). | no | teslamate@elixir | starts | elixir/lib/tesla_api/auth.ex:16, elixir/lib/tesla_api/auth/refresh.ex:15, elixir/lib/teslamate/http.ex:18, elixir/lib/teslamate_web/live/signin_live/index.ex:20 | no | custom Tesla OAuth2 host | elixir/lib/tesla_api/auth.ex:16 |  |
| TESLA_AUTH_PATH | OAuth2 path override for token refresh requests (defaults to /oauth2/v3). | no | teslamate@elixir | starts | elixir/lib/tesla_api/auth.ex:71, elixir/lib/tesla_api/auth/refresh.ex:18 | no | custom Tesla OAuth2 token path | elixir/lib/tesla_api/auth.ex:71 |  |
| TESLA_AUTH_CLIENT_ID | OAuth2 client_id sent during token refresh. | no | teslamate@elixir | starts | elixir/lib/tesla_api/auth/refresh.ex:24 | no | custom Tesla OAuth2 client ID | elixir/lib/tesla_api/auth/refresh.ex:24 |  |
| TOKEN | Optional static bearer token sent by FleetAuth middleware to third-party Tesla API proxies. | yes | teslamate@elixir | starts | elixir/lib/tesla_api/middleware/fleet_auth.ex:37, elixir/lib/teslamate_web/live/signin_live/index.ex:19 | no | third-party Fleet API proxy bearer token | elixir/lib/tesla_api/middleware/fleet_auth.ex:37 |  |
| TESLA_WSS_HOST | WebSocket host override for Tesla vehicle streaming. | no | teslamate@elixir | starts | elixir/lib/tesla_api/stream.ex:41, elixir/lib/tesla_api/stream.ex:44 | no | custom Tesla streaming WebSocket host | elixir/lib/tesla_api/stream.ex:44 |  |
| TESLA_WSS_TLS_ACCEPT_INVALID_CERTS | Disables TLS certificate verification on the Tesla streaming WebSocket when set to true. | no | teslamate@elixir | starts | elixir/lib/tesla_api/stream.ex:52 | no | insecure TLS for streaming WebSocket |  |  |
| TESLA_WSS_USE_VIN | Subscribes to the streaming WebSocket using the car VIN instead of vehicle_id when set. | no | teslamate@elixir | starts | elixir/lib/teslamate/vehicles/vehicle.ex:2400 | no | use VIN as WebSocket streaming tag |  |  |
| NOMINATIM_API_HOST | Custom Nominatim base URL overriding https://nominatim.openstreetmap.org. | no | teslamate@elixir | starts | elixir/lib/teslamate/locations/geocoder.ex:14 | no | self-hosted Nominatim geocoder | elixir/lib/teslamate/locations/geocoder.ex:4 |  |
| NOMINATIM_PROXY | Optional HTTP proxy URI (http://host:port) for Nominatim geocoding requests. | no | teslamate@elixir | starts | elixir/lib/teslamate/http.ex:6 | no | HTTP proxy for Nominatim requests |  |  |
| HTTP_POOL_SIZE | Default Finch HTTP pool size (defaults to 5). | no | teslamate@elixir | starts | elixir/lib/teslamate/http.ex:26 | no |  | elixir/lib/teslamate/http.ex:26 |  |
| HTTP_POOL_TIMEOUT | Finch HTTP pool checkout timeout in milliseconds (defaults to 10000). | no | teslamate@elixir | starts | elixir/lib/teslamate/http.ex:30 | no |  | elixir/lib/teslamate/http.ex:30 |  |
| POLLING_ASLEEP_INTERVAL | Minimum polling interval in seconds while the vehicle is asleep. | no | teslamate@elixir | starts | elixir/lib/teslamate/vehicles/vehicle.ex:124 | no |  | elixir/lib/teslamate/vehicles/vehicle.ex:124 |  |
| POLLING_DRIVING_INTERVAL | Minimum polling interval in seconds while driving (defaults to 2.5). | no | teslamate@elixir | starts | elixir/lib/teslamate/vehicles/vehicle.ex:125 | no |  | elixir/lib/teslamate/vehicles/vehicle.ex:125 |  |
| POLLING_DEFAULT_INTERVAL | Default vehicle polling interval in seconds (defaults to 15). | no | teslamate@elixir | starts | elixir/lib/teslamate/vehicles/vehicle.ex:126 | no |  | elixir/lib/teslamate/vehicles/vehicle.ex:126 |  |
| POLLING_ONLINE_INTERVAL | Polling interval in seconds when parked online (defaults to 60). | no | teslamate@elixir | starts | elixir/lib/teslamate/vehicles/vehicle.ex:127 | no |  | elixir/lib/teslamate/vehicles/vehicle.ex:127 |  |
| POLLING_CHARGING_INTERVAL | Polling interval in seconds while charging (defaults to 5). | no | teslamate@elixir | starts | elixir/lib/teslamate/vehicles/vehicle.ex:128 | no |  | elixir/lib/teslamate/vehicles/vehicle.ex:128 |  |
| POLLING_MINIMUM_INTERVAL | Lower bound in seconds for dynamic vehicle polling intervals (defaults to 0). | no | teslamate@elixir | starts | elixir/lib/teslamate/vehicles/vehicle.ex:129 | no |  | elixir/lib/teslamate/vehicles/vehicle.ex:129 |  |
| GF_SECURITY_ADMIN_USER | Default Grafana administrator username (admin). | no | grafana | starts | grafana/Dockerfile:20 | no |  | grafana/Dockerfile:20 | `[{"where": "dockerfile", "at": "grafana/Dockerfile:20", "how": "literal"}]` |
| GF_SECURITY_ADMIN_PASSWORD | Default Grafana administrator password seeded in the Grafana container image. | yes | grafana | starts | grafana/Dockerfile:19 | no |  | grafana/Dockerfile:19 | `[{"where": "dockerfile", "at": "grafana/Dockerfile:19", "how": "literal"}]` |
| URL | Target Grafana base URL for grafana/dashboards.sh (defaults to http://localhost:3000). | no | grafana | prepares | grafana/dashboards.sh:18 | no |  | grafana/dashboards.sh:18 |  |
| GRAFANA_API_TOKEN | Bearer API token authenticating grafana/dashboards.sh backup and restore requests. | yes | grafana | prepares | grafana/dashboards.sh:19 | yes |  |  |  |
| DASHBOARDS_DIRECTORY | Local directory read/written by grafana/dashboards.sh (defaults to ./grafana/dashboards). | no | grafana | prepares | grafana/dashboards.sh:20 | no |  | grafana/dashboards.sh:20 |  |
| GRAFANA_ORG_NAMESPACE | Grafana organization namespace for API calls in dashboards.sh (defaults to default). | no | grafana | prepares | grafana/dashboards.sh:21 | no |  | grafana/dashboards.sh:21 |  |
| ADD_OPERAND_A | First integer CLI operand accepted via environment variable by teslamate-rust (defaults to 1). | no | teslamate-rust | starts | rust/src/config.rs:3 | no |  | rust/src/config.rs:3 |  |
| ADD_OPERAND_B | Second integer CLI operand accepted via environment variable by teslamate-rust (defaults to 2). | no | teslamate-rust | starts | rust/src/config.rs:6 | no |  | rust/src/config.rs:6 |  |
| RUST_LOG | Tracing subscriber log filter expression for teslamate-rust. | no | teslamate-rust | starts, debug | rust/src/logging.rs:122 | no |  | rust/src/logging.rs:123 |  |
| OTEL_EXPORTER_OTLP_ENDPOINT | Base OTLP/gRPC endpoint enabling OpenTelemetry export in teslamate-rust. | no | teslamate-rust | starts | rust/src/logging.rs:47 | no | OpenTelemetry OTLP/gRPC export of traces, metrics, and logs |  |  |
| OTEL_EXPORTER_OTLP_TRACES_ENDPOINT | Signal-specific OTLP/gRPC endpoint for teslamate-rust traces. | no | teslamate-rust | starts | rust/src/logging.rs:127 | no | OpenTelemetry trace export |  |  |
| OTEL_EXPORTER_OTLP_METRICS_ENDPOINT | Signal-specific OTLP/gRPC endpoint for teslamate-rust metrics. | no | teslamate-rust | starts | rust/src/logging.rs:130 | no | OpenTelemetry metrics export |  |  |
| OTEL_EXPORTER_OTLP_LOGS_ENDPOINT | Signal-specific OTLP/gRPC endpoint for teslamate-rust logs. | no | teslamate-rust | starts | rust/src/logging.rs:133 | no | OpenTelemetry logs export |  |  |
| OTEL_EXPORTER_OTLP_HEADERS | Authentication headers read by the OpenTelemetry SDK for OTLP/gRPC export. | yes | teslamate-rust | starts | rust/src/logging.rs:7 | no | authenticated OTLP export |  |  |
| OTEL_SERVICE_NAME | OpenTelemetry service.name resource attribute override (defaults to teslamate-rust). | no | teslamate-rust | starts | rust/src/logging.rs:57 | no |  | rust/src/logging.rs:73 |  |
| OTEL_RESOURCE_ATTRIBUTES | Additional OpenTelemetry resource attributes read by the SDK. | no | teslamate-rust | starts | rust/src/logging.rs:57 | no | custom OpenTelemetry resource attributes |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | external | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| teslamate@elixir | Web app | token | live "/sign_in", SignInLive.Index | Operator pastes Tesla OAuth2 access and refresh tokens into /sign_in (verified and rotated against Tesla Auth); TeslaMate itself has no local user accounts. | elixir/lib/teslamate_web/router.ex:43 | elixir/lib/teslamate/api.ex:145 | Tesla Auth | `{"from": "external", "env": ["TOKEN"], "at": "elixir/lib/teslamate_web/live/signin_live/index.ex:19", "documented_in": "website/docs/installation/tokens.md:1"}` | Tesla account sign-in, Vehicle telemetry polling and streaming, Live vehicle summary and logging control |
| grafana | Grafana dashboards | form | GF_SECURITY_ADMIN_USER=admin | Grafana container seeds a default admin login configured via GF_SECURITY_ADMIN_USER and GF_SECURITY_ADMIN_PASSWORD. | grafana/Dockerfile:20 |  |  | `{"from": "seed", "user": "admin", "env": ["GF_SECURITY_ADMIN_USER", "GF_SECURITY_ADMIN_PASSWORD"], "at": "grafana/Dockerfile:19", "documented_in": "website/docs/development.mdx:229"}` | Grafana analytics visualization |
| grafana |  | token | readonly GRAFANA_API_TOKEN= | Bearer token passed in Authorization headers by grafana/dashboards.sh when backing up or restoring dashboards. | grafana/dashboards.sh:19 |  |  | `{"from": "none", "env": ["GRAFANA_API_TOKEN"]}` | prepares of grafana |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| No docker-compose.yml file is committed in the repository | The multi-service Docker Compose stack (teslamate, postgres, grafana, mosquitto) is documented in website/docs/installation/docker.md:26-83 rather than stored as a tracked compose file. |
| SRTM elevation tile upstream host is inside the srtm Hex dependency | elixir/lib/teslamate/terrain.ex:160 delegates tile downloads and disk caching to the external SRTM library without naming the upstream URL in repository source. |
| Outbound reference links to notateslaapp.com and docs.teslamate.org are not modelled as integrated external APIs | elixir/lib/teslamate_web/live/car_live/summary.html.heex:200 and root.html.heex:140 render plain browser hyperlinks without server-side or API calls. |
| Rust CLI port (rust/) is an early scaffold not yet wired to Tesla API, Postgres, or MQTT | At this commit rust/src/main.rs only parses sample operands and exports OpenTelemetry telemetry; full porting of vehicle logging is work in progress. |
| Documentation site deployment host (docs.teslamate.org) | website/docusaurus.config.js:4 sets url to https://docs.teslamate.org and website/package.json:10 defines docusaurus deploy, but no GitHub Actions workflow in .github/workflows/ builds or publishes website/. |

### Of the graph

| what | class |
| --- | --- |
| elixir/mix.exs (app: :teslamate) and website/package.json (name: "teslamate") share the exact package name "teslamate" under different roots (elixir vs website) | shared_module_name |
| LiveView UI interactions (phx-submit, phx-click, phx-change) travel over the /live WebSocket channel rather than discrete HTTP POST/DELETE endpoints | websocket_rpc |
| PUT /api/car/:id/logging/resume and PUT /api/car/:id/logging/suspend have no HTTP callers inside the repository; they are intended for external scripts and home automation | no_caller_in_repository |
| GET /health_check is handled directly by TeslaMateWeb.HealthCheck plug before the router and has no in-repo HTTP caller outside tests | plug_route |
| Only representative entries are enumerated for 24 Grafana dashboard JSON files (grafana/dashboards/), 72 ExUnit test files (elixir/test/), 109 Ecto migrations (elixir/priv/repo/migrations/), and 40 Gettext .po files (elixir/priv/gettext/) | unenumerated_regular_entries |
| elixir/lib/teslamate_web/views/layout_view.ex:10 embeds dashboard titles and UIDs from ../grafana/dashboards/*.json at compile time, creating an implicit build dependency on grafana/ | compile_time_data_dependency |
| Grafana dashboards link back to TeslaMate routes via SQL-computed path columns (${base_url:raw}/geo-fences/${__data.fields.start_path}) that resolve dynamically to /geo-fences/new?lat=...&lng=... or /geo-fences/:id/edit | dynamic_url |
| elixir/assets/package.json depends on file:../deps/phoenix, file:../deps/phoenix_html, and file:../deps/phoenix_live_view, which are populated only after mix deps.get | cross_ecosystem_local_dep |
| SRTM elevation tile server URL is encapsulated inside the external srtm Hex dependency rather than written in repository code | address_in_library |
| No docker-compose.yml is tracked in the repository; the multi-container stack (teslamate, database, grafana, mosquitto) is documented in website/docs/installation/docker.md:26-83 | outside_repository |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| teslamate@elixir | Live vehicle telemetry logging requires a real external Tesla account with valid OAuth2 access and refresh tokens | TeslaMate signs in against auth.tesla.com (elixir/lib/tesla_api/auth.ex:16) and polls owner-api.teslamotors.com; ExUnit tests mock TeslaApi. | external_account_required |
| teslamate@elixir | No seeded local account can sign in past /sign_in against a live Tesla API | There is no local user registration or seeded credential; signing in calls Tesla Auth refresh (elixir/lib/teslamate/api.ex:145). | no_test_account |
| teslamate@website | No headless browser E2E test suite (e.g., Playwright or Wallaby) drives the Web app | elixir/test/teslamate_web/live/*_test.exs tests Phoenix LiveViews server-side in ExUnit without a real browser executing Leaflet JS hooks. | no_ui_tests |
| assets | No JavaScript or CSS test suite exists in elixir/assets | elixir/assets/package.json defines only the deploy script and no JS test runner or test files. | no_tests |
| grafana | No standalone test suite exists inside grafana/ | grafana/ contains only Docker packaging, provisioning YAML, dashboard JSON, and dashboards.sh; dashboard SQL queries are verified by elixir/test/teslamate/grafana/dashboard_queries_test.exs in the Elixir unit. | no_tests |
| grafana | No browser UI tests drive the Grafana dashboards interface | elixir/test/teslamate/grafana/dashboard_queries_test.exs validates the dashboard SQL queries against Postgres in ExUnit, not via a browser. | no_ui_tests |
| grafana | No debug command for the Grafana container image | grafana/ packages a third-party Grafana binary image with static JSON dashboards and no application debugger. | no_debug |
| teslamate@elixir | Default secret_key_base (elixir/config/config.exs:8), LiveView signing_salt (elixir/config/config.exs:11), cookie signing_salt (elixir/lib/teslamate_web/endpoint.ex:7), dev/test DATABASE_PASS (elixir/config/runtime.exs:119), and test ENCRYPTION_KEY (elixir/config/runtime.exs:212) | Development/test fallback secrets and cookie signing salt are written in Elixir config/endpoint files; their values were masked and not copied. | secret_in_source |
| grafana | Default GF_SECURITY_ADMIN_PASSWORD in grafana/Dockerfile:19 | A literal default admin password is written in grafana/Dockerfile:19; its value was masked and not copied. | secret_in_source |
| teslamate@elixir | mix format, mix format --check-formatted, mix gettext.extract --merge, mix gettext.extract --check-up-to-date, mix deps.unlock --check-unused, mix dialyzer, mix dialyzer --format github, and mix credo (elixir/mix.exs:98-101, .github/workflows/elixir_dep_verification_and_static_analysis.yml:39-70, website/docs/development.mdx:25-27,153-159); plus npm run swizzle and npm run deploy in website/package.json:9-10 | Formatting, translation extraction, static analysis, and documentation publishing are outside the five command kinds. | other_kind |
| teslamate-rust | nix build .#teslamate-rust-clippy --no-link --print-build-logs and cargo clippy --all-targets --all-features -- -D warnings (.github/workflows/rust_static_analysis.yml:24, nix/flake-modules/teslamate-rust.nix:43) | Static linting with Clippy is outside the five command kinds. | other_kind |
| grafana | ./grafana/dashboards.sh backup (grafana/dashboards.sh:56) | Backing up dashboards from a live Grafana instance is an operational export utility outside the five command kinds. | other_kind |
|  | No docker-compose.yml file is committed in the repository | The full four-service Docker Compose stack (teslamate, database, grafana, mosquitto) is provided as a YAML snippet in website/docs/installation/docker.md:26-83. | outside_repository |
|  | Development/CI credentials in nix/flake-modules/devenv.nix:71,73,79,104, nix/module.nix:394, and .github/workflows/elixir_test.yml:31 | Local dev/test passwords, encryption key, release cookie, and fallback Grafana secret key are written in Nix and CI configs; their values were masked and not copied. | secret_in_source |
|  | make help, make vsn (Makefile:8,11); treefmt, nix run .#lint -- --ci, nix build .#check-treefmt-toml --no-link, nix build .#check-reuse --no-link, nix build .#check-github-actions-security --no-link, nix run .#update-nix-hashes (.github/workflows/*.yml, nix/flake-modules/*.nix); teslamate-backup, teslamate-restore, teslamate-close-drive, teslamate-close-charge, teslamate-delete-drive, teslamate-delete-charge (nix/backup_and_restore.nix, nix/maintenance.nix) | Formatting, license/security audits, hash updates, and database maintenance utilities are outside the five command kinds. | other_kind |
