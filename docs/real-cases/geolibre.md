# GeoLibre (`geolibre`)

Written by `python tests/references/case_pages.py` from the references in `examples/geolibre/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/opengeos/GeoLibre |
| commit | 70348afb6b27bf8a1fb7f5d634d7ff1d6d389b7b |
| licence | MIT |
| why | Monorepo with a Tauri 2 desktop, Android and iOS app under apps/geolibre-desktop (tauri.android.conf.json, tauri.ios.conf.json) |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 96 |
| flows | 29 |
| flow steps | 171 |
| modules | 34 |
| entry points | 489 |
| routes joined to callers | 89 |
| external calls | 31 |
| stores | 40 |
| declared commands | 118 |
| proposed commands | 7 |
| environment variables | 149 |
| of which secret | 36 |
| logins | 9 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode | where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GeoLibre | altro |  |  |  | The whole cloud-native GIS platform: browser/desktop/mobile app, Tauri native shell, MCP preview, browser extension, Python processing sidecar, projects/identity API, collaboration and tile/AI relays, Jupyter/MCP Python package, and container deployment stack. | . | `[{"at": "package.json:2", "has": "\"name\": \"geolibre\""}, {"at": "package.json:7", "has": "\"apps/*\""}]` |  |  |  |  |  |  |  |
| Web app | applicazione |  | GeoLibre | Browser, Windows PC, Mac, Linux PC, Android device, iOS device | The React and Vite GIS frontend rendered in browsers, embedded in Jupyter notebooks, and hosted inside the Tauri desktop/mobile WebView. | apps/geolibre-desktop/src, apps/geolibre-desktop/index.html, apps/geolibre-desktop/oauth-callback.html, apps/geolibre-desktop/vite.config.ts, apps/geolibre-desktop/public, apps/geolibre-desktop/package.json | `[{"at": "apps/geolibre-desktop/src/main.tsx:381", "has": "ReactDOM.createRoot(document.getElementById(\"root\")!)"}, {"at": "apps/geolibre-desktop/index.html:25", "has": "<title>GeoLibre</title>"}]` |  |  |  |  |  |  |  |
| Desktop and mobile shell | applicazione |  | GeoLibre | Windows PC, Mac, Linux PC, Android device, iOS device | The Tauri v2 native Rust shell with Android Kotlin and iOS Swift plugins that hosts the Web app, provides guarded HTTP, local media protocols, OS keychain storage, process management, and mobile GNSS/location bridges. | apps/geolibre-desktop/src-tauri | `[{"at": "apps/geolibre-desktop/src-tauri/tauri.conf.json:5", "has": "\"identifier\": \"org.geolibre.desktop\""}, {"at": "apps/geolibre-desktop/src-tauri/tauri.android.conf.json:4", "has": "\"identifier\": \"org.geolibre.app\""}, {"at": "apps/geolibre-desktop/src-tauri/tauri.ios.conf.json:9", "has": "\"minimumSystemVersion\": \"15.0\""}]` |  |  |  |  |  |  |  |
| MCP map preview | applicazione |  | GeoLibre | Browser, Windows PC, Mac, Linux PC | The single-file interactive MapLibre preview view loaded inside MCP App hosts when the GeoLibre MCP server returns show_map. | apps/geolibre-mcp-app | `[{"at": "apps/geolibre-mcp-app/src/main.ts:11", "has": "new App({ name: \"GeoLibre map preview\""}, {"at": "apps/geolibre-mcp-app/vite.config.ts:12", "has": "rollupOptions: { input: \"show-map.html\" }"}]` |  |  |  |  |  |  |  |
| Browser extension | applicazione |  | GeoLibre | Browser | The Manifest V3 Chrome and Firefox extension that scans the active webpage for geospatial datasets and services and opens them in GeoLibre. | extensions/geolibre-chrome | `[{"at": "extensions/geolibre-chrome/manifest.json:3", "has": "\"name\": \"Open data in GeoLibre\""}, {"at": "extensions/geolibre-chrome/popup.mjs:2", "has": "scanDocumentForDatasets"}]` |  |  |  |  |  |  |  |
| Processing sidecar | servizio o API |  | GeoLibre | Windows PC, Mac, Linux PC, Nginx proxy | The optional FastAPI Python server launched by the desktop shell or bundled in the container for Whitebox, format conversion, raster/vector/Sedona/OBIA/pointcloud jobs, PostGIS/MSSQL bridges, and SamGeo ML proxying. | backend/geolibre_server | `[{"at": "backend/geolibre_server/pyproject.toml:2", "has": "name = \"geolibre-server\""}, {"at": "backend/geolibre_server/geolibre_server/app/main.py:154", "has": "app.include_router(whitebox_router)"}]` | GET /health, GET /token-check, POST /shutdown |  |  |  |  |  |  |
| Projects and identity API | servizio o API |  | GeoLibre | Linux PC | The self-hosted FastAPI reference server for shared projects, gallery listings, user accounts, OAuth2/PKCE, enterprise OIDC SSO, TOTP MFA, organizations, groups, and SCIM 2.0 provisioning. | backend/geolibre_server_api/geolibre_server_api, backend/geolibre_server_api/pyproject.toml, backend/geolibre_server_api/Dockerfile, backend/geolibre_server_api/tests | `[{"at": "backend/geolibre_server_api/pyproject.toml:2", "has": "name = \"geolibre-server-api\""}, {"at": "backend/geolibre_server_api/geolibre_server_api/main.py:1149", "has": "@app.get(\"/health\")"}]` | GET /health |  |  |  |  |  |  |
| Server database | database |  | GeoLibre | Postgres, SQLite | The SQLAlchemy and Alembic relational database backing Projects and identity API on PostgreSQL (Compose) or SQLite (standalone). | backend/geolibre_server_api/alembic, backend/geolibre_server_api/alembic.ini, backend/geolibre_server_api/geolibre_server_api/auth_models.py, backend/geolibre_server_api/geolibre_server_api/org_models.py, backend/geolibre_server_api/geolibre_server_api/project_models.py, backend/geolibre_server_api/geolibre_server_api/enterprise_models.py, backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py | `[{"at": "backend/geolibre_server_api/geolibre_server_api/main.py:925", "has": "\"GEOLIBRE_DATABASE_URL\""}, {"at": "backend/geolibre_server_api/alembic/versions/0001_initial_schema.py:50", "has": "def upgrade()"}]` |  |  |  |  |  |  |  |
| Collaboration relay | servizio o API |  | GeoLibre | Cloudflare Workers, Linux PC | Real-time Yjs CRDT WebSocket collaboration relay deployed either as a Cloudflare Worker with Durable Objects or as a self-hosted Node.js server. | workers/collab, workers/collab-node | `[{"at": "workers/collab/wrangler.toml:9", "has": "pattern = \"collab.geolibre.app\""}, {"at": "workers/collab-node/src/server.ts:219", "has": "new WebSocketServer"}]` |  |  |  |  |  |  |  |
| Tiles relay | servizio o API |  | GeoLibre | Cloudflare Workers | The Cloudflare Worker at tiles.geolibre.app proxying allowlisted planetary tiles, Overpass queries, PMTiles, NASA Earthdata, Ocean Data Platform, catalogs, GitHub raw files, and live transit/aviation/fire/CCTV feeds. | workers/tiles | `[{"at": "workers/tiles/wrangler.toml:14", "has": "pattern = \"tiles.geolibre.app\""}, {"at": "workers/tiles/src/index.ts:19", "has": "OVERPASS_PATH"}]` | GET /, POST /overpass, GET /earthdata/download, GET /pmtiles/*, GET /opm/*, GET /oam/meta, GET /ckan/search, GET /source-coop/*, GET /odp/*, GET /github-raw, GET /celestrak/*, GET /launch-library/recent, GET /opensky/states, GET /adsb-lol/military, GET /adsbdb/aircraft/*, GET /transit/vehicles/*, GET /firms/viirs/*, GET /cctv/* |  |  |  |  |  |  |
| AI proxy | servizio o API |  | GeoLibre | Cloudflare Workers | The Cloudflare Worker at ai.geolibre.app forwarding AI Assistant chat completions to Cloudflare AI Gateway, web search to Tavily or an Anthropic-compatible endpoint, and fast-path routing to Typesafe System One. | workers/ai-proxy | `[{"at": "workers/ai-proxy/wrangler.jsonc:9", "has": "\"pattern\": \"ai.geolibre.app\""}, {"at": "workers/ai-proxy/src/index.ts:836", "has": "url.pathname !== \"/v1/chat/completions\""}]` | GET /health, POST /v1/chat/completions, POST /search, POST /tavily, POST /parallel, POST /systemone |  |  |  |  |  |  |
| Legacy viewer proxy | gateway |  | GeoLibre | Cloudflare Workers | The Cloudflare Worker serving the legacy viewer.geolibre.app hostname by proxying sanitized paths to geolibre.app/demo. | workers/viewer | `[{"at": "workers/viewer/wrangler.toml:9", "has": "pattern = \"viewer.geolibre.app\""}, {"at": "workers/viewer/src/proxy.ts:6", "has": "VIEWER_ORIGIN = \"https://geolibre.app/demo\""}]` | GET /* |  |  |  |  |  |  |
| Python package | applicazione |  | GeoLibre | Windows PC, Mac, Linux PC, Browser | The geolibre Python package offering the Jupyter anywidget Map, Jupyter Server static extension, Plotly Dash component, standalone HTML exporter, and geolibre-mcp MCP server. | python | `[{"at": "python/pyproject.toml:57", "has": "geolibre-mcp = \"geolibre.mcp:main\""}, {"at": "python/src/geolibre/geolibre.py:127", "has": "class Map("}]` |  |  |  |  |  |  |  |
| Nginx proxy | gateway |  | GeoLibre | Linux PC | The self-hosted container runtime and Compose stack: validates deployment policy, generates /deployment.json and /geolibre-runtime-config.js, enforces optional Basic Auth, serves the Web app, and reverse-proxies /sidecar and /ai. | docker, Dockerfile, docker-compose.yml, schema/deployment.schema.json | `[{"at": "docker/nginx.conf:83", "has": "proxy_pass http://127.0.0.1:8765/"}, {"at": "Dockerfile:210", "has": "CMD [\"/usr/local/bin/entrypoint.sh\"]"}]` | GET /healthz, GET /deployment.json, GET /geolibre-runtime-config.js, ALL /sidecar/*, ALL /ai/* |  |  |  |  |  |  |
| Shared libraries | altro |  | GeoLibre |  | Workspace libraries shared across the Web app, MCP preview, and workers: Zustand store and project schema, four rendering engines, built-in geospatial plugins, client/sidecar processing, UI primitives, iframe embed SDK, and CRDT relay protocol. | packages/core, packages/map, packages/plugins, packages/processing, packages/ui, packages/embed, packages/collab-core, packages/geolibre-layer-limiter | `[{"at": "packages/core/package.json:2", "has": "\"name\": \"@geolibre/core\""}, {"at": "packages/map/package.json:2", "has": "\"name\": \"@geolibre/map\""}]` |  |  |  |  |  |  |  |
| CI and release pipelines | funzionalità |  | GeoLibre | GitHub Actions | GitHub Actions workflows, unit/E2E/Rust/Android/iOS test suites, packaging scripts (MSIX, MAS, AUR, COPR, Winget, portable), documentation builder, and multi-target release pipelines. | .github/workflows, scripts, packaging, tests, e2e, eslint-rules, playwright.config.ts, mkdocs.yml, requirements-docs.txt | `[{"at": ".github/workflows/ci.yml:81", "has": "npm run ci:frontend"}, {"at": ".github/workflows/release.yml:1", "has": "Release Desktop App"}]` |  |  |  |  |  |  |  |
| Map workspace | schermata |  | Web app | Browser | The main GIS canvas (MapLibre, Mapbox, Cesium, ArcGIS, split panes) with the Layers panel, Style panel, Attribute table, toolbar, context menu, and responsive mobile sheets. | apps/geolibre-desktop/src/App.tsx, apps/geolibre-desktop/src/components/layout/DesktopShell.tsx, apps/geolibre-desktop/src/components/layout/PrimaryMapboxCanvas.tsx, apps/geolibre-desktop/src/components/layout/PrimaryCesiumCanvas.tsx, apps/geolibre-desktop/src/components/layout/PrimaryArcgisCanvas.tsx, apps/geolibre-desktop/src/components/layout/mobile, apps/geolibre-desktop/src/components/panels/LayerPanel.tsx, apps/geolibre-desktop/src/components/panels/StylePanel.tsx, apps/geolibre-desktop/src/components/panels/AttributeTable.tsx | `[{"at": "apps/geolibre-desktop/src/components/layout/DesktopShell.tsx:177", "has": "export function DesktopShell({"}, {"at": "apps/geolibre-desktop/src/components/panels/LayerPanel.tsx:135", "has": "export function LayerPanel("}]` |  |  |  |  |  |  |  |
| Add data dialogs | schermata |  | Web app | Browser | Dialogs and menus for adding local files, cloud-native URLs (COG, PMTiles, GeoParquet, Zarr, Iceberg, STAC), OGC/ArcGIS/S3 services, and extracting offline basemaps. | apps/geolibre-desktop/src/components/layout/AddDataDialog.tsx, apps/geolibre-desktop/src/components/layout/add-data, apps/geolibre-desktop/src/components/layout/toolbar/AddDataMenu.tsx, apps/geolibre-desktop/src/components/layout/BasemapExtractPanel.tsx | `[{"at": "apps/geolibre-desktop/src/components/layout/AddDataDialog.tsx:181", "has": "export function AddDataDialog({"}, {"at": "apps/geolibre-desktop/src/lib/basemap-extract.ts:13", "has": "PLANET_PROXY_PREFIX"}]` |  |  |  |  |  |  |  |
| Processing and Model Builder | schermata |  | Web app | Browser | Geoprocessing dialogs for the 1,000+ Whitebox WASM tools, Turf/Pyodide/sidecar vector and raster tools, Model Builder visual workflows, OBIA, AI segmentation, and point cloud annotation. | apps/geolibre-desktop/src/components/processing, apps/geolibre-desktop/src/components/layout/DesktopShellProcessingDialogs.tsx, apps/geolibre-desktop/src/hooks/useWhiteboxToolboxController.ts | `[{"at": "apps/geolibre-desktop/src/components/processing/ProcessingDialog.tsx:67", "has": "export function ProcessingDialog({"}, {"at": "apps/geolibre-desktop/src/components/processing/SegmentationDialog.tsx:245", "has": "t(\"segmentation.title\")"}]` |  |  |  |  |  |  |  |
| SQL workspace | schermata |  | Web app | Browser | Spatial SQL editor executing queries across DuckDB-WASM Spatial, PGlite/PostGIS, Apache Sedona (sidecar or CereusDB WASM), and Apache Iceberg tables. | apps/geolibre-desktop/src/components/panels/SqlWorkspacePanel.tsx, apps/geolibre-desktop/src/lib/pglite-sql.ts, apps/geolibre-desktop/src/lib/duckdb-processing.ts, apps/geolibre-desktop/src/lib/iceberg-loader.ts | `[{"at": "apps/geolibre-desktop/src/components/panels/SqlWorkspacePanel.tsx:287", "has": "export function SqlWorkspacePanel({"}]` |  |  |  |  |  |  |  |
| Notebook panel | schermata |  | Web app | Browser | Docked Jupyter notebook panel hosting self-hosted JupyterLite in web builds or a locally spawned JupyterLab server on desktop. | apps/geolibre-desktop/src/components/panels/NotebookPanel.tsx, apps/geolibre-desktop/src/lib/jupyter.ts, apps/geolibre-desktop/jupyterlite | `[{"at": "apps/geolibre-desktop/src/components/panels/NotebookPanel.tsx:84", "has": "export function NotebookPanel({"}, {"at": "apps/geolibre-desktop/src/lib/jupyter.ts:58", "has": "invoke<JupyterServerInfo>(\"start_jupyter_server\")"}]` |  |  |  |  |  |  |  |
| AI assistant panel | schermata |  | Web app | Browser | AI Assistant panel running Strands Agents tool calls against user-configured LLM providers, ChatGPT sign-in, or the managed AI proxy. | apps/geolibre-desktop/src/components/panels/AssistantPanel.tsx, apps/geolibre-desktop/src/lib/assistant, apps/geolibre-desktop/src/components/ChatGptAccount.tsx, apps/geolibre-desktop/src/components/ProviderModelPicker.tsx | `[{"at": "apps/geolibre-desktop/src/components/panels/AssistantPanel.tsx:180", "has": "export function AssistantPanel("}, {"at": "apps/geolibre-desktop/src/lib/assistant/provider.ts:709", "has": "export async function createModel("}]` |  |  |  |  |  |  |  |
| Project gallery and sharing | schermata |  | Web app | Browser | Project Gallery browser, Share/Publish flows, account and OAuth2/PKCE sign-in, organization/group management, and the standalone OAuth callback page. | apps/geolibre-desktop/src/components/layout/ProjectGalleryDialog.tsx, apps/geolibre-desktop/src/lib/share-geolibre.ts, apps/geolibre-desktop/src/lib/share-gallery.ts, apps/geolibre-desktop/src/lib/share-oauth.ts, apps/geolibre-desktop/src/oauth-callback.ts, apps/geolibre-desktop/oauth-callback.html | `[{"at": "apps/geolibre-desktop/src/components/layout/ProjectGalleryDialog.tsx:133", "has": "export function ProjectGalleryDialog({"}, {"at": "apps/geolibre-desktop/src/lib/share-geolibre.ts:333", "has": "export async function uploadProjectToShare("}]` |  |  |  |  |  |  |  |
| Live collaboration | schermata |  | Web app | Browser | Live collaborative editing UI: starts or joins shared sessions over WebSockets using Yjs CRDT state sync, remote cursors, and map comments. | apps/geolibre-desktop/src/components/layout/CollaborateDialog.tsx, apps/geolibre-desktop/src/components/layout/RemoteCursorsOverlay.tsx, apps/geolibre-desktop/src/components/comments, apps/geolibre-desktop/src/hooks/useCollaboration.ts, apps/geolibre-desktop/src/lib/collab-client.ts, apps/geolibre-desktop/src/lib/collab-identity.ts | `[{"at": "apps/geolibre-desktop/src/components/layout/CollaborateDialog.tsx:46", "has": "export function CollaborateDialog("}, {"at": "apps/geolibre-desktop/src/lib/collab-client.ts:79", "has": "encodeURIComponent(sessionId)}/ws"}]` |  |  |  |  |  |  |  |
| Field collection and GPS tracking | schermata |  | Web app | Browser, Android device, iOS device | GPS track recording, external NMEA/Bluetooth GNSS receiver streaming with NTRIP corrections, photo-backed field data capture, and offline edit outbox sync. | apps/geolibre-desktop/src/components/layout/FieldCollectionDialog.tsx, apps/geolibre-desktop/src/components/layout/GpsTrackingDialog.tsx, apps/geolibre-desktop/src/hooks/useGpsPositionSource.ts, apps/geolibre-desktop/src/hooks/useEditOutboxRunner.ts, apps/geolibre-desktop/src/lib/nmea-source.ts, apps/geolibre-desktop/src/lib/edit-sync | `[{"at": "apps/geolibre-desktop/src/components/layout/FieldCollectionDialog.tsx:63", "has": "export function FieldCollectionDialog("}, {"at": "apps/geolibre-desktop/src/components/layout/GpsTrackingDialog.tsx:234", "has": "export function GpsTrackingDialog({"}]` |  |  |  |  |  |  |  |
| Print layout and Story map | schermata |  | Web app | Browser | Cartographic Print Layout composer (PDF/SVG/PNG atlas export) and scroll-driven Story Map authoring and presentation view. | apps/geolibre-desktop/src/components/layout/PrintLayoutDialog.tsx, apps/geolibre-desktop/src/components/layout/print-layout, apps/geolibre-desktop/src/components/storymap | `[{"at": "apps/geolibre-desktop/src/components/layout/PrintLayoutDialog.tsx:75", "has": "export function PrintLayoutDialog({"}, {"at": "apps/geolibre-desktop/src/components/storymap/StoryMapPanel.tsx:86", "has": "export function StoryMapPanel("}]` |  |  |  |  |  |  |  |
| Settings and plugins | schermata |  | Web app | Browser | Settings, UI profile onboarding, runtime API keys/env vars, external Plugin Manager (registry, blocklist, zip/URL install), deployment policy loader, and update checker. | apps/geolibre-desktop/src/components/layout/SettingsDialog.tsx, apps/geolibre-desktop/src/components/layout/ManagePluginsDialog.tsx, apps/geolibre-desktop/src/lib/plugin-registry.ts, apps/geolibre-desktop/src/lib/deployment-policy.ts, apps/geolibre-desktop/src/lib/updates.ts | `[{"at": "apps/geolibre-desktop/src/components/layout/SettingsDialog.tsx:219", "has": "export function SettingsDialog({"}, {"at": "apps/geolibre-desktop/src/lib/plugin-registry.ts:47", "has": "plugin-registry.json"}]` |  |  |  |  |  |  |  |
| Sign-in gate | schermata |  | Web app | Browser | Optional whole-app Clerk or Auth0 authentication gate loaded dynamically in hosted web builds when configured. | apps/geolibre-desktop/src/components/auth, apps/geolibre-desktop/src/lib/auth-gate.ts | `[{"at": "apps/geolibre-desktop/src/components/auth/ClerkGate.tsx:69", "has": "export function ClerkGate("}, {"at": "apps/geolibre-desktop/src/components/auth/Auth0Gate.tsx:203", "has": "export function Auth0Gate("}]` |  |  |  |  |  |  |  |
| Browser local storage | database |  | Web app | Browser | Client-side localStorage settings and preferences, IndexedDB libraries/history/edit outbox/plugin archives/ML models, and Workbox PWA/offline basemap CacheStorage. | apps/geolibre-desktop/src/lib/storage-keys.ts, apps/geolibre-desktop/src/lib/edit-sync/edit-outbox-store.ts, apps/geolibre-desktop/src/lib/offline-regions.ts, apps/geolibre-desktop/src/lib/layer-library-store.ts, apps/geolibre-desktop/src/lib/style-library-store.ts, apps/geolibre-desktop/src/lib/template-library-store.ts, apps/geolibre-desktop/src/lib/project-history-store.ts, apps/geolibre-desktop/src/lib/plugin-archive-store.ts, apps/geolibre-desktop/src/lib/language-pack-store.ts, store:browser_local_storage | `[{"at": "apps/geolibre-desktop/src/lib/storage-keys.ts:9", "has": "DESKTOP_SETTINGS_STORAGE_KEY = \"geolibre.desktopSettings\""}, {"at": "apps/geolibre-desktop/src/lib/edit-sync/edit-outbox-store.ts:31", "has": "factory.open(DB_NAME, DB_VERSION)"}]` |  |  |  |  |  |  |  |
| In-browser compute engines | funzionalità |  | Web app |  | Client-side WebAssembly engines and Web Workers: DuckDB-WASM Spatial, PGlite/PostGIS, CereusDB, Pyodide Python vector/console worker, sql.js MBTiles, and ONNX Runtime. | apps/geolibre-desktop/src/lib/pglite-loader.cdn.ts, apps/geolibre-desktop/src/lib/pyodide, apps/geolibre-desktop/public/pyodide/pyodide-worker.js, apps/geolibre-desktop/src/lib/mbtiles-sqljs.ts, apps/geolibre-desktop/src/workers | `[{"at": "apps/geolibre-desktop/src/lib/pglite-loader.cdn.ts:37", "has": "const [{ PGlite }, { postgis }]"}, {"at": "apps/geolibre-desktop/src/lib/pyodide/pyodide-config.ts:15", "has": "cdn.jsdelivr.net/pyodide/v"}]` |  |  |  |  |  |  |  |
| Native file and media bridge | funzionalità |  | Desktop and mobile shell |  | Tauri commands and custom URI protocols (mbtiles://, local-pmtiles://, local-cog://) for scoped local files, native DuckDB, offline tile package extraction, plugin archives, and Android/iOS durable document copies. | apps/geolibre-desktop/src-tauri/src/local_files.rs, apps/geolibre-desktop/src-tauri/src/local_media_protocol.rs, apps/geolibre-desktop/src-tauri/src/mbtiles.rs, apps/geolibre-desktop/src-tauri/src/native_duckdb.rs, apps/geolibre-desktop/src-tauri/src/offline_packages.rs, apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs, apps/geolibre-desktop/src-tauri/src/offline_mbtiles.rs, apps/geolibre-desktop/src-tauri/src/offline_extraction_jobs.rs, apps/geolibre-desktop/src-tauri/src/native_document_copies.rs, apps/geolibre-desktop/src-tauri/src/project_launch.rs, apps/geolibre-desktop/src-tauri/src/image_scope.rs, apps/geolibre-desktop/src-tauri/src/plugins_io.rs, apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog | `[{"at": "apps/geolibre-desktop/src-tauri/src/lib.rs:257", "has": "register_asynchronous_uri_scheme_protocol(\"mbtiles\""}, {"at": "apps/geolibre-desktop/src-tauri/src/local_files.rs:107", "has": "fn read_local_file("}]` |  |  |  |  |  |  |  |
| Native HTTP and auth bridge | funzionalità |  | Desktop and mobile shell |  | Guarded native Rust HTTP client (OS trust store, enterprise CA/mTLS, SSRF checks), ArcGIS/OGC/plugin fetches, AWS STS/SSO, Earth Engine and ChatGPT OAuth flows, deep-link registration, and signed desktop auto-updater. | apps/geolibre-desktop/src-tauri/src/guarded_http.rs, apps/geolibre-desktop/src-tauri/src/http_client.rs, apps/geolibre-desktop/src-tauri/src/arcgis_http.rs, apps/geolibre-desktop/src-tauri/src/ogc_process_http.rs, apps/geolibre-desktop/src-tauri/src/plugin_http.rs, apps/geolibre-desktop/src-tauri/src/remote_download.rs, apps/geolibre-desktop/src-tauri/src/aws_credentials.rs, apps/geolibre-desktop/src-tauri/src/aws_sts.rs, apps/geolibre-desktop/src-tauri/src/earth_engine_oauth.rs, apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs, apps/geolibre-desktop/src-tauri/src/deep_links.rs, apps/geolibre-desktop/src-tauri/src/desktop_updater.rs, apps/geolibre-desktop/src-tauri/src/deployment.rs | `[{"at": "apps/geolibre-desktop/src-tauri/src/guarded_http.rs:447", "has": "fn fetch_url_bytes("}, {"at": "apps/geolibre-desktop/src-tauri/src/desktop_updater.rs:223", "has": "fn check_desktop_update("}]` |  |  |  |  |  |  |  |
| Native process manager | funzionalità |  | Desktop and mobile shell |  | Spawns and supervises local helper processes on desktop: the Python Processing sidecar (port 8765), JupyterLab server (port 8766), Martin tile server, uv bootstrapper, and Live MCP relay listener. | apps/geolibre-desktop/src-tauri/src/sidecar.rs, apps/geolibre-desktop/src-tauri/src/jupyter.rs, apps/geolibre-desktop/src-tauri/src/martin.rs, apps/geolibre-desktop/src-tauri/src/uv_bootstrap.rs, apps/geolibre-desktop/src-tauri/src/live_relay.rs, apps/geolibre-desktop/src-tauri/src/child_process.rs, apps/geolibre-desktop/src-tauri/src/port_reclaim.rs, apps/geolibre-desktop/src-tauri/src/process_lifetime.rs | `[{"at": "apps/geolibre-desktop/src-tauri/src/sidecar.rs:113", "has": "fn start_geolibre_sidecar("}, {"at": "apps/geolibre-desktop/src-tauri/src/live_relay.rs:1260", "has": "fn live_relay_subscribe"}]` |  |  |  |  |  |  |  |
| Mobile location and GNSS bridge | funzionalità |  | Desktop and mobile shell | Android device, iOS device | Mobile native plugins for Android/iOS GPS geolocation with satellite counts, Android Bluetooth SPP external GNSS receivers with NTRIP corrections, and in-process Rust PostGIS MVT tile serving. | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth, apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation, apps/geolibre-desktop/src-tauri/src/postgis_tiles.rs, apps/geolibre-desktop/src-tauri/android | `[{"at": "apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth/android/src/main/java/GnssBluetoothPlugin.kt:141", "has": "class GnssBluetoothPlugin"}, {"at": "apps/geolibre-desktop/src-tauri/src/postgis_tiles.rs:302", "has": "fn postgis_tiles_tile("}]` |  |  |  |  |  |  |  |
| OS credential store | filesystem |  | Desktop and mobile shell | Windows PC, Mac, Linux PC, Android device, iOS device | Platform secret store (macOS/iOS Keychain, Windows Credential Manager, Linux Secret Service, Android encrypted AES-256-GCM vault) holding API tokens, OAuth refresh tokens, and database connection strings. | apps/geolibre-desktop/src-tauri/src/secure_store.rs, store:os_credential_store | `[{"at": "apps/geolibre-desktop/src-tauri/src/secure_store.rs:420", "has": "fn secure_store_get_many("}]` |  |  |  |  |  |  |  |
| App local data folder | filesystem |  | Desktop and mobile shell | Windows PC, Mac, Linux PC, Android device, iOS device | App-private storage on desktop and mobile holding startup project snapshots, picked document copies, extracted offline tile packages, external plugin archives, persisted fs scopes, and uv runtimes. | apps/geolibre-desktop/src-tauri/capabilities/default.json, apps/geolibre-desktop/src-tauri/src/offline_packages.rs, store:app_local_data_folder | `[{"at": "apps/geolibre-desktop/src-tauri/capabilities/default.json:47", "has": "$APPLOCALDATA/startup-projects"}, {"at": "apps/geolibre-desktop/src-tauri/src/offline_packages.rs:72", "has": "manifest: Manifest,"}]` |  |  |  |  |  |  |  |
| Geoprocessing API | servizio o API |  | Processing sidecar |  | FastAPI routers running background worker subprocesses for Whitebox tools, GeoParquet/COG/PMTiles conversions, raster/vector/Sedona SQL/OBIA analysis, and LAS/LAZ/COPC point cloud labeling. | backend/geolibre_server/geolibre_server/app/whitebox.py, backend/geolibre_server/geolibre_server/app/conversion.py, backend/geolibre_server/geolibre_server/app/raster.py, backend/geolibre_server/geolibre_server/app/vector.py, backend/geolibre_server/geolibre_server/app/obia.py, backend/geolibre_server/geolibre_server/app/pointcloud.py, backend/geolibre_server/geolibre_server/app/sql.py, backend/geolibre_server/geolibre_server/app/job_manager.py, backend/geolibre_server/geolibre_server/workers, backend/geolibre_server/geolibre_server/vector_ops.py, backend/geolibre_server/geolibre_server/sedona_ops.py | `[{"at": "backend/geolibre_server/geolibre_server/app/whitebox.py:46", "has": "router = APIRouter(prefix=\"/whitebox\""}, {"at": "backend/geolibre_server/geolibre_server/app/conversion.py:40", "has": "router = APIRouter(prefix=\"/conversion\""}]` | GET /whitebox/status, GET /whitebox/tools, POST /whitebox/run, GET /whitebox/jobs/{job_id}, GET /whitebox/output, GET /conversion/status, POST /conversion/vector-to-geoparquet, POST /conversion/vector-to-pmtiles, POST /conversion/raster-to-cog, POST /raster/run, POST /vector/run, POST /vector/write, POST /sql/run, POST /obia/segment, POST /obia/measure, POST /pointcloud/apply-labels |  |  |  |  |  |  |
| Database bridge API | servizio o API |  | Processing sidecar |  | FastAPI routers connecting to allowlisted PostgreSQL/PostGIS and SQL Server/Azure SQL databases to browse, read, and write back editable spatial tables. | backend/geolibre_server/geolibre_server/app/postgis.py, backend/geolibre_server/geolibre_server/app/mssql.py, backend/geolibre_server/geolibre_server/app/db_common.py | `[{"at": "backend/geolibre_server/geolibre_server/app/postgis.py:48", "has": "router = APIRouter(prefix=\"/postgis\""}, {"at": "backend/geolibre_server/geolibre_server/app/mssql.py:43", "has": "router = APIRouter(prefix=\"/mssql\""}]` | GET /postgis/status, POST /postgis/tables, POST /postgis/read, POST /postgis/write, GET /mssql/status, POST /mssql/connect, POST /mssql/disconnect, POST /mssql/tables, POST /mssql/read, POST /mssql/write |  |  |  |  |  |  |
| ML segmentation proxy | servizio o API |  | Processing sidecar |  | FastAPI router reverse-proxying automatic, point/box, and text-prompted AI image segmentation requests to an out-of-process samgeo-api server. | backend/geolibre_server/geolibre_server/app/ml.py | `[{"at": "backend/geolibre_server/geolibre_server/app/ml.py:54", "has": "router = APIRouter(prefix=\"/ml\""}, {"at": "backend/geolibre_server/geolibre_server/app/ml.py:18", "has": "GEOLIBRE_ML_SAMGEO_URL"}]` | GET /ml/status, GET /ml/models, POST /ml/segment/automatic, POST /ml/segment/predict, POST /ml/segment/text |  |  |  |  |  |  |
| Sidecar temp and runtime storage | filesystem |  | Processing sidecar |  | Managed uv Python environments, tenant-isolated scratch directories, and conversion input/output files under GEOLIBRE_CONVERSION_ROOTS (/data in Docker). | backend/geolibre_server/geolibre_server/app/runtime.py, backend/geolibre_server/geolibre_server/app/tenant.py, store:sidecar_temp_and_runtime_storage | `[{"at": "backend/geolibre_server/geolibre_server/app/runtime.py:145", "has": "\"GEOLIBRE_RUNTIME_DIR\""}, {"at": "backend/geolibre_server/geolibre_server/app/conversion.py:139", "has": "\"GEOLIBRE_CONVERSION_ROOTS\""}]` |  |  |  |  |  |  |  |
| Identity and OAuth API | autenticazione |  | Projects and identity API |  | Handles accounts, personal tokens, OAuth2/PKCE consent and token issuance, enterprise OIDC SSO callbacks, TOTP MFA, session management, and short-lived HMAC collaboration identity tokens. | backend/geolibre_server_api/geolibre_server_api/auth.py, backend/geolibre_server_api/geolibre_server_api/oidc.py, backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py, backend/geolibre_server_api/geolibre_server_api/collab_identity.py, backend/geolibre_server_api/geolibre_server_api/proxy_identity.py, backend/geolibre_server_api/geolibre_server_api/secret_crypto.py | `[{"at": "backend/geolibre_server_api/geolibre_server_api/auth.py:1306", "has": "@router.post(\"/api/accounts\""}, {"at": "backend/geolibre_server_api/geolibre_server_api/auth.py:2364", "has": "@router.get(\"/oauth/sso/callback\")"}]` | POST /api/accounts, POST /api/auth/token, DELETE /api/auth/token, GET /api/users/me, GET /api/auth/sessions, DELETE /api/auth/sessions/{session_id}, POST /api/collab/identity-token, GET /oauth/authorize, POST /oauth/authorize, GET /oauth/sso/callback, POST /oauth/token, POST /oauth/revoke, GET /.well-known/oauth-authorization-server, POST /api/account/mfa/totp/enroll, POST /api/account/mfa/totp/confirm |  |  |  |  |  |  |
| Projects and gallery API | servizio o API |  | Projects and identity API |  | REST API for publishing, listing, versioning, forking, transferring, and serving .geolibre.json projects and thumbnails across personal, group, and organization scopes. | backend/geolibre_server_api/geolibre_server_api/main.py, backend/geolibre_server_api/geolibre_server_api/projects.py | `[{"at": "backend/geolibre_server_api/geolibre_server_api/main.py:3057", "has": "@app.post(\"/api/projects\""}, {"at": "backend/geolibre_server_api/geolibre_server_api/main.py:4115", "has": "@app.get(\"/{username}/{slug}.geolibre.json\""}]` | POST /api/projects, GET /api/projects, GET /api/projects/{project_id}, PATCH /api/projects/{project_id}, PUT /api/projects/{project_id}/content, DELETE /api/projects/{project_id}, GET /api/projects/{project_id}/versions, POST /api/projects/{project_id}/forks, GET /{username}/{slug}, GET /{username}/{slug}.geolibre.json, GET /org/{organization_slug}/{slug}, GET /org/{organization_slug}/{slug}.geolibre.json |  |  |  |  |  |  |
| Organizations and groups API | servizio o API |  | Projects and identity API |  | Organization and group membership/invitation routes plus enterprise admin endpoints for security policies, OIDC identity providers, SCIM tokens, and audit logs. | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py, backend/geolibre_server_api/geolibre_server_api/policy.py, backend/geolibre_server_api/geolibre_server_api/main.py | `[{"at": "backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:334", "has": "@router.put(\"/api/organizations/{organization_id}/identity-provider\")"}, {"at": "backend/geolibre_server_api/geolibre_server_api/main.py:2064", "has": "@app.post(\"/api/organizations\""}]` | POST /api/organizations, GET /api/organizations/{organization_id}/security-policy, PUT /api/organizations/{organization_id}/identity-provider, POST /api/organizations/{organization_id}/scim-tokens, GET /api/organizations/{organization_id}/audit-log, POST /api/groups, PUT /api/groups/{group_id}/members |  |  |  |  |  |  |
| SCIM provisioning API | servizio o API |  | Projects and identity API |  | SCIM 2.0 endpoints allowing enterprise identity providers to provision and deprovision organization users and groups. | backend/geolibre_server_api/geolibre_server_api/scim.py | `[{"at": "backend/geolibre_server_api/geolibre_server_api/scim.py:783", "has": "prefix=\"/scim/v2/{organization_id}\""}]` | GET /scim/v2/{organization_id}/Users, POST /scim/v2/{organization_id}/Users, PATCH /scim/v2/{organization_id}/Users/{user_id}, DELETE /scim/v2/{organization_id}/Users/{user_id}, GET /scim/v2/{organization_id}/Groups, POST /scim/v2/{organization_id}/Groups |  |  |  |  |  |  |
| Project object storage | filesystem |  | Projects and identity API | AWS S3 | Versioned project document (.geolibre.json) and thumbnail blob storage on local disk (/data/objects) or an S3-compatible bucket. | backend/geolibre_server_api/geolibre_server_api/main.py::FileStorage, backend/geolibre_server_api/geolibre_server_api/main.py::S3Storage, store:project_object_storage | `[{"at": "backend/geolibre_server_api/geolibre_server_api/main.py:406", "has": "GEOLIBRE_STORAGE_PATH"}, {"at": "backend/geolibre_server_api/geolibre_server_api/main.py:402", "has": "GEOLIBRE_S3_BUCKET"}]` |  |  |  |  |  |  |  |
| Account | entità |  | Server database | Server database | User account, hashed personal tokens, OAuth sessions, MFA TOTP secrets, and federated OIDC links. | backend/geolibre_server_api/geolibre_server_api/auth_models.py::Account, store:server_db/accounts, store:server_db/tokens, store:server_db/oauth_sessions, store:server_db/federated_identities | `[{"at": "backend/geolibre_server_api/geolibre_server_api/auth_models.py:23", "has": "class Account(Base):"}]` |  |  |  |  |  |  |  |
| Organization | entità |  | Server database | Server database | Organization record, members, invitations, security policy, encrypted OIDC IdP configuration, SCIM tokens, and audit log entries. | backend/geolibre_server_api/geolibre_server_api/org_models.py::Organization, store:server_db/organizations, store:server_db/organization_identity_providers, store:server_db/audit_log_entries | `[{"at": "backend/geolibre_server_api/geolibre_server_api/org_models.py:15", "has": "class Organization(Base):"}]` |  |  |  |  |  |  |  |
| Group | entità |  | Server database | Server database | Project-sharing group, memberships, invitations, and SCIM group mappings. | backend/geolibre_server_api/geolibre_server_api/org_models.py::Group, store:server_db/groups, store:server_db/group_members | `[{"at": "backend/geolibre_server_api/geolibre_server_api/org_models.py:61", "has": "class Group(Base):"}]` |  |  |  |  |  |  |  |
| Shared project | entità |  | Server database | Server database | Published project metadata, visibility, version history pointers, group shares, activity log, and ownership transfers. | backend/geolibre_server_api/geolibre_server_api/project_models.py::Project, store:server_db/projects, store:server_db/versions, store:server_db/project_transfers | `[{"at": "backend/geolibre_server_api/geolibre_server_api/project_models.py:12", "has": "class Project(Base):"}]` |  |  |  |  |  |  |  |
| Cloudflare collab worker | servizio o API |  | Collaboration relay | Cloudflare Workers | Cloudflare Worker with SQLite-backed Durable Object (CollabSession) using WebSocket hibernation for collab.geolibre.app. | workers/collab | `[{"at": "workers/collab/src/index.ts:63", "has": "url.pathname === \"/sessions\""}, {"at": "workers/collab/src/session.ts:139", "has": "export class CollabSession extends DurableObject"}]` | GET /health, POST /sessions, GET /sessions/{code}/ws, GET /sessions/{code}/log, DELETE /sessions/{code}/log |  |  |  |  |  |  |
| Node collab server | servizio o API |  | Collaboration relay | Linux PC | Self-hosted Node.js HTTP and ws WebSocket collaboration server listening on port 8787. | workers/collab-node | `[{"at": "workers/collab-node/src/server.ts:967", "has": "url.pathname === \"/sessions\""}, {"at": "workers/collab-node/Dockerfile:57", "has": "EXPOSE 8787"}]` | GET /health, POST /sessions, GET /sessions/{code}/ws, GET /sessions/{code}/log, DELETE /sessions/{code}/log |  |  |  |  |  |  |
| Collab session store | database |  | Collaboration relay | Cloudflare Workers, SQLite | Durable Object SQLite state (Cloudflare) or local SQLite file (/data/collab.sqlite in Node) storing Yjs snapshots and session logs. | workers/collab/src/session.ts, workers/collab-node/src/store.ts, store:collab_do_sqlite, store:collab_node_sqlite | `[{"at": "workers/collab/wrangler.toml:24", "has": "new_sqlite_classes = [\"CollabSession\"]"}, {"at": "workers/collab-node/src/store.ts:3", "has": "import { DatabaseSync } from \"node:sqlite\""}]` |  |  |  |  |  |  |  |
| Jupyter widget and extension | funzionalità |  | Python package | Browser | Embeds the GeoLibre web bundle inside Jupyter notebooks via anywidget and a Tornado static extension, Plotly Dash apps, or standalone HTML exports. | python/src/geolibre/geolibre.py, python/src/geolibre/_extension.py, python/src/geolibre/_frontend.js, python/src/geolibre/dash_component.py, python/src/geolibre/_html_export.py, python/src/geolibre/static/dash/geolibre.js, python/jupyter-config | `[{"at": "python/src/geolibre/_extension.py:36", "has": "APP_ROUTE = \"geolibre/app\""}, {"at": "python/src/geolibre/_frontend.js:301", "has": "win.postMessage(message, iframeOrigin)"}]` | GET /{base_url}geolibre/app/(.*) |  |  |  |  |  |  |
| GeoLibre MCP server | servizio o API |  | Python package |  | MCP server (geolibre-mcp) authoring .geolibre.json projects on disk, serving show_map previews to MCP map preview, and driving live GeoLibre Desktop sessions over the local loopback/Unix relay. | python/src/geolibre/mcp, python/src/geolibre/authoring.py, python/src/geolibre/project | `[{"at": "python/src/geolibre/mcp/server.py:2631", "has": "def show_map(path: str)"}, {"at": "python/src/geolibre/mcp/live.py:21", "has": "GEOLIBRE_RELAY_URL"}]` |  |  |  |  |  |  |  |
| Core store and schema | altro |  | Shared libraries |  | Renderer-neutral Zustand application store, undo history, project JSON serialization/parsing, basemap catalogs, and deployment capability model. | packages/core | `[{"at": "packages/core/src/store.ts:71", "has": "export const useAppStore = create<AppState>()("}, {"at": "packages/core/src/project.ts:2199", "has": "export function projectFromStore("}]` |  |  |  |  |  |  |  |
| Rendering engines | funzionalità |  | Shared libraries |  | MapEngine adapters and layer synchronization for MapLibre GL JS, Mapbox GL JS, CesiumJS 3D globe, and ArcGIS Maps SDK plus viewport feature limiting. | packages/map, packages/geolibre-layer-limiter | `[{"at": "packages/map/src/cesium-engine.ts:295", "has": "export class CesiumEngine implements MapEngine"}, {"at": "packages/map/src/mapbox-engine.ts:200", "has": "export class MapboxEngine implements MapEngine"}, {"at": "packages/map/src/arcgis-engine.ts:241", "has": "export class ArcgisEngine extends ArcgisEngineBasemap"}]` |  |  |  |  |  |  |  |
| Built-in plugins | funzionalità |  | Shared libraries |  | Plugin runtime contracts and 50+ built-in geospatial plugins (STAC, Earth Engine, Planetary Computer, Overture, OSM Downloader, Earthdata, God's Eye View, Time Slider, LiDAR, GeoLens, LAZ encoder WASM). | packages/plugins | `[{"at": "packages/plugins/src/builtin-plugins.ts:84", "has": "export const loadBuiltInPluginModule"}, {"at": "packages/plugins/src/plugins/point-cloud-annotation/laz-encoder/crate/Cargo.toml:2", "has": "name = \"laz-encoder\""}]` |  |  |  |  |  |  |  |
| Client processing | funzionalità |  | Shared libraries |  | Client-side Turf.js and geolibre-wasm/Whitebox WebAssembly processing engines plus the HTTP client calling Processing sidecar endpoints. | packages/processing | `[{"at": "packages/processing/src/sidecar-client.ts:396", "has": "sidecarFetch(`${baseUrl}/whitebox/run`"}, {"at": "packages/processing/src/cog-convert-engine.ts:12", "has": "from \"geolibre-wasm\""}]` |  |  |  |  |  |  |  |
| UI primitives and embed SDK | altro |  | Shared libraries |  | Shared Radix/Tailwind UI primitives, typed iframe postMessage embed SDK (@geolibre/embed), and transport-neutral Yjs CRDT collaboration protocol (@geolibre/collab-core). | packages/ui, packages/embed, packages/collab-core | `[{"at": "packages/embed/package.json:2", "has": "\"name\": \"@geolibre/embed\""}, {"at": "packages/collab-core/package.json:2", "has": "\"name\": \"@geolibre/collab-core\""}]` |  |  |  |  |  |  |  |
| GIS user | attore | external |  |  | Analyst, researcher, or map author visualizing, querying, processing, collaborating on, and sharing geospatial data. |  | `[{"at": "apps/geolibre-desktop/src/components/layout/DesktopShell.tsx:177", "has": "export function DesktopShell({"}]` |  | apps/geolibre-desktop/src/components/layout/DesktopShell.tsx |  |  |  |  |  |
| Field collector | attore | external |  |  | User recording GPS tracks, pairing external Bluetooth GNSS receivers, and capturing offline field observations. |  | `[{"at": "apps/geolibre-desktop/src/components/layout/FieldCollectionDialog.tsx:63", "has": "export function FieldCollectionDialog("}]` |  | apps/geolibre-desktop/src/components/layout/FieldCollectionDialog.tsx, apps/geolibre-desktop/src/components/layout/GpsTrackingDialog.tsx |  |  |  |  |  |
| Organization administrator | attore | external |  |  | Operator configuring self-hosted deployment policies, authentication gates, enterprise OIDC SSO providers, security policies, and SCIM provisioning. |  | `[{"at": "backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:334", "has": "@router.put(\"/api/organizations/{organization_id}/identity-provider\")"}]` |  | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py, docker/deployment_policy.py |  |  |  |  |  |
| AI client | attore | external |  |  | External MCP host application (such as Claude Desktop) invoking geolibre-mcp tools and displaying interactive MCP map previews. |  | `[{"at": "python/src/geolibre/mcp/server.py:2631", "has": "def show_map(path: str)"}]` |  | python/src/geolibre/mcp/server.py, apps/geolibre-mcp-app/src/main.ts |  |  |  |  |  |
| Maintainer | attore | external |  |  | GeoLibre developer pushing code, reviewing PRs, and publishing desktop, mobile, container, web, npm, and PyPI releases. |  | `[{"at": ".github/workflows/release.yml:10", "has": "workflow_dispatch:"}]` |  | .github/workflows/release.yml, .github/workflows/ci.yml |  |  |  |  |  |
| Browser | dispositivo | external |  |  | Modern web browser hosting GeoLibre Web, Jupyter notebooks, MCP previews, and the GeoLibre browser extension. |  | `[{"at": "apps/geolibre-desktop/index.html:85", "has": "src=\"/src/main.tsx\""}]` |  | apps/geolibre-desktop/index.html, extensions/geolibre-chrome/manifest.json |  |  |  |  |  |
| Windows PC | dispositivo | external |  |  | Windows computer running the Tauri desktop app (NSIS, MSI, MSIX Store, portable), sidecar, and Python tools. |  | `[{"at": ".github/workflows/msix-store.yml:17", "has": "runs-on: windows-2025"}]` |  | .github/workflows/release.yml, .github/workflows/msix-store.yml |  |  |  |  |  |
| Mac | dispositivo | external |  |  | macOS computer running the Tauri desktop app (direct DMG or sandboxed Mac App Store build). |  | `[{"at": "apps/geolibre-desktop/src-tauri/tauri.mas.conf.json:10", "has": "\"minimumSystemVersion\": \"10.15\""}]` |  | .github/workflows/release.yml, .github/workflows/mas-store.yml |  |  |  |  |  |
| Linux PC | dispositivo | external |  |  | Linux computer or server running the Tauri desktop app (deb, rpm, AppImage, AUR, COPR) or self-hosted Docker containers. |  | `[{"at": "apps/geolibre-desktop/src-tauri/tauri.conf.json:53", "has": "\"desktopTemplate\": \"main.desktop\""}]` |  | .github/workflows/release.yml, docker-compose.yml |  |  |  |  |  |
| Android device | dispositivo | external |  |  | Android phone or tablet running the native Tauri Android app (org.geolibre.app) with native location and Bluetooth GNSS. |  | `[{"at": "apps/geolibre-desktop/src-tauri/tauri.android.conf.json:4", "has": "\"identifier\": \"org.geolibre.app\""}]` |  | apps/geolibre-desktop/src-tauri/tauri.android.conf.json, .github/workflows/android.yml |  |  |  |  |  |
| iOS device | dispositivo | external |  |  | iPhone or iPad running the native Tauri iOS app (org.geolibre.app) with iOS Keychain, Files picker, and native geolocation. |  | `[{"at": "apps/geolibre-desktop/src-tauri/tauri.ios.conf.json:9", "has": "\"minimumSystemVersion\": \"15.0\""}]` |  | apps/geolibre-desktop/src-tauri/tauri.ios.conf.json, .github/workflows/ios.yml |  |  |  |  |  |
| Postgres | database | external |  |  | PostgreSQL server storing Projects and identity API tables in Compose, plus user PostGIS spatial databases connected for editing or MVT tiles. |  | `[{"at": "docker-compose.yml:119", "has": "image: postgres:17-alpine"}]` |  | docker-compose.yml, backend/geolibre_server/geolibre_server/app/postgis.py, apps/geolibre-desktop/src-tauri/src/postgis_tiles.rs | postgresql | provider | relational database and optional PostGIS spatial data store | SQLAlchemy/psycopg connections from Projects and identity API, Processing sidecar, and Rust PostGIS tile renderer |  |
| SQLite | database | external |  |  | Embedded SQLite database engine backing standalone server-api instances, self-hosted collab-node, and MBTiles archives. |  | `[{"at": "backend/geolibre_server_api/Dockerfile:22", "has": "sqlite:////data/geolibre-server-api.db"}]` |  | backend/geolibre_server_api/Dockerfile, workers/collab-node/src/store.ts, apps/geolibre-desktop/src-tauri/src/mbtiles.rs | sqlite | provider | embedded relational storage for standalone API, Node collab relay, and local MBTiles | local file SQLite engine via SQLAlchemy, node:sqlite, rusqlite, and sql.js |  |
| Microsoft SQL Server | database | external |  |  | User-configured SQL Server or Azure SQL spatial database accessed through the Processing sidecar /mssql endpoints. |  | `[{"at": "backend/geolibre_server/geolibre_server/app/mssql.py:383", "has": "conn = pyodbc.connect("}]` |  | backend/geolibre_server/geolibre_server/app/mssql.py | microsoft-sql-server | piattaforma di integrazione | external enterprise spatial database for editable layers | ODBC connection via pyodbc from Processing sidecar |  |
| AWS S3 | database | external |  |  | Amazon S3 or S3-compatible object storage for server-api project objects and the user's S3 cloud browser. |  | `[{"at": "backend/geolibre_server_api/geolibre_server_api/main.py:402", "has": "GEOLIBRE_S3_BUCKET"}]` |  | backend/geolibre_server_api/geolibre_server_api/main.py, apps/geolibre-desktop/src-tauri/src/aws_credentials.rs | aws.s3 | provider | object storage for shared project blobs and user cloud geospatial datasets | S3 API calls via boto3 in Projects and identity API and signed HTTP/STS in the desktop app |  |
| Cloudflare Workers | servizio o API | external |  |  | Cloudflare Workers and Durable Objects platform hosting the GeoLibre collaboration, tiles, AI proxy, and legacy viewer workers. |  | `[{"at": "workers/collab/wrangler.toml:1", "has": "name = \"geolibre-collab\""}]` |  | workers/collab/wrangler.toml, workers/tiles/wrangler.toml, workers/ai-proxy/wrangler.jsonc | cloudflare.workers | provider | edge hosting and Durable Objects runtime for GeoLibre relay workers | deployed via Wrangler workflows for collab, tiles, ai-proxy, and viewer |  |
| Cloudflare AI Gateway | gateway | external |  |  | Cloudflare AI Gateway forwarding chat requests from ai.geolibre.app to OpenAI, Anthropic, and Google Gemini models. |  | `[{"at": "workers/ai-proxy/wrangler.jsonc:15", "has": "\"CF_AI_GATEWAY_TOKEN\""}]` |  | workers/ai-proxy/wrangler.jsonc, workers/ai-proxy/src/index.ts | cloudflare | provider | managed LLM gateway for the AI proxy worker | authenticated HTTPS chat completion forwarding from workers/ai-proxy |  |
| Clerk | autenticazione | external |  |  | Clerk authentication service used when an operator enables the Clerk sign-in gate on a hosted web deployment. |  | `[{"at": "apps/geolibre-desktop/src/components/auth/ClerkGate.tsx:84", "has": "<ClerkProvider publishableKey={publishableKey}>"}]` |  | apps/geolibre-desktop/src/components/auth/ClerkGate.tsx | clerk | provider | optional whole-app user sign-in and waitlist gate on hosted web deployments | browser React SDK loaded dynamically when VITE_GEOLIBRE_CLERK_PUBLISHABLE_KEY is set |  |
| Auth0 | autenticazione | external |  |  | Auth0 Universal Login authentication service used as an optional sign-in gate on hosted web deployments. |  | `[{"at": "apps/geolibre-desktop/src/components/auth/Auth0Gate.tsx:211", "has": "<Auth0Provider"}]` |  | apps/geolibre-desktop/src/components/auth/Auth0Gate.tsx | auth0 | provider | optional whole-app Universal Login gate on hosted web deployments | OAuth2/OIDC browser redirect via @auth0/auth0-react when configured |  |
| External OIDC provider | autenticazione | external |  |  | Organization-configured OpenID Connect identity provider (tested with Keycloak in E2E) federating enterprise sign-in into Projects and identity API. |  | `[{"at": "backend/geolibre_server_api/geolibre_server_api/oidc.py:182", "has": "provider.token_endpoint"}]` |  | backend/geolibre_server_api/geolibre_server_api/oidc.py, e2e/enterprise-sso/playwright.config.ts |  | provider | enterprise single sign-on identity provider (Keycloak, Okta, Entra ID) | OIDC discovery, authorization redirect, token exchange, and JWKS verification |  |
| OpenFreeMap | servizio o API | external |  |  | OpenFreeMap tile host serving the default Liberty basemap style and vector tiles on launch. |  | `[{"at": "packages/core/src/types.ts:12", "has": "tiles.openfreemap.org"}]` |  | packages/core/src/types.ts |  | provider | default vector basemap tiles, styles, sprites, and glyphs | direct HTTPS requests from the map renderer at startup |  |
| Mapbox | servizio o API | external |  |  | Mapbox styles, vector tiles, and geocoding APIs used when the user selects the Mapbox engine or Mapbox basemaps. |  | `[{"at": "apps/geolibre-desktop/src-tauri/capabilities/default.json:63", "has": "https://api.mapbox.com/*"}]` |  | packages/map/src/mapbox-engine.ts, apps/geolibre-desktop/src-tauri/capabilities/default.json | mapbox | piattaforma di integrazione | optional Mapbox GL JS rendering engine styles, tiles, and geocoding | HTTPS API calls with user-configured Mapbox access token |  |
| Cesium ion | servizio o API | external |  |  | Cesium ion platform supplying World Terrain, fallback World Imagery, and user-selected 3D Tiles assets in the 3D globe. |  | `[{"at": "packages/map/src/cesium-engine.ts:1399", "has": "IonResource.fromAssetId"}]` |  | packages/map/src/cesium-engine.ts, apps/geolibre-desktop/vite.config.ts |  | piattaforma di integrazione | optional 3D terrain, World Imagery, and 3D Tiles asset streaming for the Cesium globe | HTTPS asset and terrain API calls with optional Cesium ion token |  |
| ArcGIS | servizio o API | external |  |  | Esri ArcGIS Online and Enterprise services providing the ArcGIS Maps SDK, basemaps, editable feature services, and portal catalogs. |  | `[{"at": "packages/map/src/arcgis-sdk.ts:22", "has": "https://js.arcgis.com/"}]` |  | packages/map/src/arcgis-sdk.ts, apps/geolibre-desktop/src/lib/arcgis-fetch.ts | arcgis | piattaforma di integrazione | optional ArcGIS Maps SDK renderer, FeatureServer/VectorTileServer layers, portals, and geocoding | CDN SDK loading, REST API queries/edits, and OAuth/API key authentication |  |
| Google Earth Engine | servizio o API | external |  |  | Google Earth Engine platform authenticated via Google OAuth (loopback on desktop) to browse and display satellite datasets. |  | `[{"at": "packages/plugins/src/plugins/earth-engine-auth.ts:336", "has": "\"start_earth_engine_oauth\""}]` |  | packages/plugins/src/plugins/earth-engine-auth.ts, apps/geolibre-desktop/src-tauri/src/earth_engine_oauth.rs | google-earth-engine | piattaforma di integrazione | cloud geospatial dataset catalog and imagery processing plugin | OAuth2 sign-in and Earth Engine REST API calls |  |
| Google Maps | servizio o API | external |  |  | Google Maps APIs for optional geocoding, Street View embeds, and 3D Tiles. |  | `[{"at": "apps/geolibre-desktop/src-tauri/capabilities/default.json:64", "has": "https://maps.googleapis.com/*"}]` |  | apps/geolibre-desktop/src-tauri/capabilities/default.json, apps/geolibre-desktop/vite.config.ts | gcp.maps | piattaforma di integrazione | optional Street View, geocoding, basemaps, and Photorealistic 3D Tiles | HTTPS API and embed calls with optional Google Maps API key |  |
| Google Analytics | servizio o API | external |  |  | Google Analytics 4 measurement endpoint active only on hosted web deployments configured with a measurement ID. |  | `[{"at": "apps/geolibre-desktop/src/lib/analytics.ts:146", "has": "https://www.googletagmanager.com/gtag/js"}]` |  | apps/geolibre-desktop/src/lib/analytics.ts, mkdocs.yml | google.analytics | provider | opt-in page-view analytics on hosted web and documentation builds | gtag.js script loaded only when VITE_GEOLIBRE_GA_MEASUREMENT_ID is set |  |
| Geospatial data catalogs | servizio o API | external |  |  | External geospatial upstreams including Overpass, Nominatim, Protomaps, NASA Earthdata/GIBS, Microsoft Planetary Computer, Overture Maps, Source Cooperative, USGS, OGC WMS/WFS/STAC, Mapillary, and live aviation/fire/transit feeds. |  | `[{"at": "workers/tiles/src/routes/pmtiles.ts:5", "has": "https://build.protomaps.com"}, {"at": "workers/tiles/src/routes/overpass.ts:4", "has": "OVERPASS_API_UPSTREAM"}]` |  | workers/tiles/src/routes/overpass.ts, workers/tiles/src/routes/pmtiles.ts, packages/plugins/src/plugins/earthdata-relay.ts |  | piattaforma di integrazione | external open and user-configured geospatial data, tile, geocoding, routing, and live-feed hosts | direct HTTPS/WSS requests or allowlisted proxying through Tiles relay |  |
| AI model providers | servizio o API | external |  |  | User-selected or proxy-backed AI services: OpenAI, Anthropic, Google Gemini, AWS Bedrock, OpenRouter, Ollama, Tavily web search, and Typesafe System One. |  | `[{"at": "apps/geolibre-desktop/src/lib/assistant/provider.ts:720", "has": "new AnthropicModel("}, {"at": "workers/ai-proxy/src/index.ts:37", "has": "https://api.tavily.com/search"}]` |  | apps/geolibre-desktop/src/lib/assistant/provider.ts, workers/ai-proxy/src/index.ts |  | provider | LLM inference, web search, and fast-path routing for the AI Assistant | direct SDK/HTTPS calls from Web app, native ChatGPT OAuth proxy, or AI proxy worker |  |
| CDN runtime engines | servizio o API | external |  |  | Public CDNs serving Pyodide, PGlite/PostGIS, CereusDB, gdal3.js, DuckDB Spatial extensions, and ONNX segmentation/detection weights on first use. |  | `[{"at": "apps/geolibre-desktop/src/lib/pyodide/pyodide-config.ts:15", "has": "cdn.jsdelivr.net/pyodide/v"}, {"at": "apps/geolibre-desktop/src/lib/pglite-loader.cdn.ts:44", "has": "cdn.jsdelivr.net"}]` |  | apps/geolibre-desktop/src/lib/pglite-loader.cdn.ts, apps/geolibre-desktop/src/lib/pyodide/pyodide-config.ts |  | provider | lazy on-demand delivery of heavy WebAssembly runtimes, DuckDB extensions, and ML weights | version-pinned HTTPS fetches from jsDelivr, unpkg, extensions.duckdb.org, and Hugging Face |  |
| Plugin registry | servizio o API | unseen |  |  | Curated GeoLibre external plugin registry (plugin-registry.json) and safety blocklist (blocklist.json) fetched by Settings and plugins. |  | `[{"at": "apps/geolibre-desktop/src/lib/plugin-registry.ts:47", "has": "https://plugins.geolibre.app/plugin-registry.json"}]` |  | apps/geolibre-desktop/src/lib/plugin-registry.ts |  |  |  |  | separate repository (opengeos/geolibre-plugins) published at https://plugins.geolibre.app |
| SamGeo API | servizio o API | external |  |  | Separate external or local samgeo-api server (default http://127.0.0.1:8000) executing heavy PyTorch/SAM 3 segmentation models. |  | `[{"at": "backend/geolibre_server/geolibre_server/app/ml.py:18", "has": "GEOLIBRE_ML_SAMGEO_URL"}]` |  | backend/geolibre_server/geolibre_server/app/ml.py |  | provider | GPU-backed SAM/SamGeo AI segmentation server | HTTP JSON proxy from Processing sidecar /ml/segment/* |  |
| GitHub | servizio o API | external |  |  | GitHub Releases API (desktop startup update check and uv bootstrap archive), GitHub Container Registry (ghcr.io/opengeos/geolibre), and raw repository files. |  | `[{"at": "apps/geolibre-desktop/src/lib/updates.ts:12", "has": "https://api.github.com/repos/opengeos/GeoLibre/releases/latest"}, {"at": "apps/geolibre-desktop/src-tauri/src/uv_bootstrap.rs:50", "has": "https://github.com/astral-sh/uv/releases/download"}]` |  | apps/geolibre-desktop/src/lib/updates.ts, apps/geolibre-desktop/src-tauri/src/uv_bootstrap.rs, .github/workflows/publish-container.yml | github | provider | release update metadata, uv binary downloads, container registry (GHCR), and raw dataset hosting | HTTPS REST API, release downloads, and Docker image pushes |  |
| GitHub Actions | servizio o API | external |  |  | GitHub Actions runners executing lint, unit/E2E/Rust/Python tests, nightly schedules, and builds across Linux, macOS, and Windows. |  | `[{"at": ".github/workflows/ci.yml:28", "has": "runs-on: ubuntu-22.04"}]` |  | .github/workflows/ci.yml, .github/workflows/e2e-full.yml | github.actions | provider | CI test execution, scheduled jobs, and multi-platform release automation | GitHub-hosted workflow runners triggered by pushes, PRs, releases, and cron schedules |  |
| GitHub Pages | servizio o API | external |  |  | GitHub Pages hosting the Zensical docs site and hosted GeoLibre web builds. |  | `[{"at": ".github/workflows/pages.yml:180", "has": "actions/deploy-pages@v5"}]` |  | .github/workflows/pages.yml, .github/workflows/web-deploy.yml, .github/workflows/studio-deploy.yml | github.pages | provider | static hosting for documentation site (geolibre.app), web.geolibre.app, and studio.geolibre.app | artifact deployments from GitHub Actions workflows |  |
| Cloudflare Pages | servizio o API | external |  |  | Cloudflare Pages hosting per-PR preview builds of the docs and web app. |  | `[{"at": ".github/workflows/pr-preview-deploy.yml:160", "has": "cloudflare/wrangler-action@v4"}]` |  | .github/workflows/pr-preview-deploy.yml | cloudflare.pages | provider | ephemeral pull-request preview hosting | Wrangler deployment in pr-preview-deploy.yml |  |
| External registries | servizio o API | external |  |  | Public distribution endpoints: npm (@geolibre/core, @geolibre/map, @geolibre/embed), PyPI (geolibre), App Store/MAS, Google Play, Microsoft Store, and Chrome Web Store. |  | `[{"at": ".github/workflows/publish-packages.yml:73", "has": "npm publish -w @geolibre/core"}, {"at": ".github/workflows/publish-python.yml:103", "has": "python -m build"}]` |  | .github/workflows/publish-packages.yml, .github/workflows/publish-python.yml, .github/workflows/android.yml, .github/workflows/ios.yml |  | provider | distribution registries for npm packages, PyPI wheels, and desktop/mobile app stores | CI publish workflows and store uploads |  |

## 4. Flows

### Whole-app web sign-in gate

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | GIS user, Sign-in gate, Clerk, Auth0, Map workspace |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Sign-in gate | a visitor opens a hosted web deployment with Clerk or Auth0 configured |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Map workspace | the signed-in user enters the GIS workspace |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Sign-in gate | sign-in request | attiva | apps/geolibre-desktop/src/main.tsx:455 | loadAuthGate(authGate) |
| 2 | Sign-in gate | Clerk | publishable key and session check | chiama | apps/geolibre-desktop/src/components/auth/ClerkGate.tsx:84 | <ClerkProvider publishableKey={publishableKey}> |
| 3 | Clerk | Sign-in gate | authenticated session state | trasferisce | apps/geolibre-desktop/src/components/auth/ClerkGate.tsx:127 | <Show when="signed-in"> |
| 4 | Sign-in gate | Auth0 | Universal Login redirect | chiama | apps/geolibre-desktop/src/components/auth/Auth0Gate.tsx:133 | loginWithRedirect( |
| 5 | Auth0 | Sign-in gate | authorization callback and user profile | trasferisce | apps/geolibre-desktop/src/components/auth/Auth0Gate.tsx:47 | onRedirectCallback |
| 6 | Sign-in gate | Map workspace | authenticated render of App | attiva | apps/geolibre-desktop/src/main.tsx:477 | withAuthGate(app) |

### Share account and enterprise OIDC sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | GIS user, Project gallery and sharing, Identity and OAuth API, External OIDC provider, Account, OS credential store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project gallery and sharing | user starts Share/Gallery OAuth2 PKCE sign-in |
| rotta | Identity and OAuth API | GET /oauth/sso/callback receives the OIDC provider redirect |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Account | OAuth session and tokens are persisted |
| state change | OS credential store | rotating refresh token is stored securely on desktop |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Project gallery and sharing | sign-in click | attiva | apps/geolibre-desktop/src/lib/share-oauth.ts:614 | authorizeShareGrant(baseUrl, "project") |
| 2 | Project gallery and sharing | Identity and OAuth API | OAuth2 PKCE authorize request | chiama | apps/geolibre-desktop/src/lib/share-oauth.ts:556 | oauthEndpointUrl(issuer, "authorize") |
| 3 | Identity and OAuth API | External OIDC provider | enterprise SSO authorization redirect and token exchange | chiama | backend/geolibre_server_api/geolibre_server_api/oidc.py:182 | provider.token_endpoint |
| 4 | External OIDC provider | Identity and OAuth API | OIDC callback code and JWKS keys | trasferisce | backend/geolibre_server_api/geolibre_server_api/auth.py:2364 | @router.get("/oauth/sso/callback") |
| 5 | Identity and OAuth API | Account | OAuth session and federated identity record | scrive | backend/geolibre_server_api/geolibre_server_api/auth.py:2468 | session.add(oauth_session) |
| 6 | Project gallery and sharing | Identity and OAuth API | authorization code and PKCE verifier | chiama | apps/geolibre-desktop/src/lib/share-oauth.ts:762 | oauthEndpointUrl(issuer, "token") |
| 7 | Identity and OAuth API | Project gallery and sharing | access and rotating refresh tokens | trasferisce | backend/geolibre_server_api/geolibre_server_api/auth.py:2652 | @router.post("/oauth/token") |
| 8 | Project gallery and sharing | OS credential store | refresh token saved under issuer key | scrive | apps/geolibre-desktop/src/lib/share-oauth.ts:268 | share.oauth.refreshToken. |

### Desktop credential hydration at startup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Web app, OS credential store, Browser local storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web app | desktop WebView boots and runs hydrateDesktopCredentials |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web app | saved tokens and connection strings are hydrated into memory before first render and read gate is sealed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | OS credential store | Web app | saved API keys, OAuth refresh tokens, and DB connection strings | legge | apps/geolibre-desktop/src/lib/credential-store.ts:41 | invoke<Record<string, string>>("secure_store_get_many" |
| 2 | Browser local storage | Web app | non-secret credential index keys | legge | apps/geolibre-desktop/src/lib/credential-hydration.ts:28 | POSTGRES_CONNECTIONS_STORAGE_KEY |
| 3 | Web app | OS credential store | one-time migration of legacy plaintext tokens and read-gate seal | scrive | apps/geolibre-desktop/src-tauri/src/secure_store.rs:446 | fn secure_store_seal( |

### Map rendering and engine switching

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GIS user, Map workspace, Core store and schema, Rendering engines, OpenFreeMap, Mapbox, Cesium ion, ArcGIS |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Map workspace | app opens or user switches rendering engine or basemap |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Map workspace | layers and basemaps render in the active 2D or 3D engine |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Map workspace | engine selection, camera move, and style edits | attiva | apps/geolibre-desktop/src/components/layout/DesktopShell.tsx:177 | export function DesktopShell({ |
| 2 | Map workspace | Core store and schema | layer, camera, and primaryRenderer state updates | scrive | packages/core/src/store.ts:71 | export const useAppStore = create<AppState>()( |
| 3 | Core store and schema | Rendering engines | renderer-neutral GeoLibreLayer and camera state | legge | packages/map/src/arcgis-engine-layers.ts:267 | syncLayers(layers: GeoLibreLayer[]) |
| 4 | Rendering engines | OpenFreeMap | default Liberty style and vector tile requests | chiama | packages/core/src/types.ts:12 | tiles.openfreemap.org |
| 5 | Rendering engines | Mapbox | Mapbox styles and tiles when Mapbox engine is chosen | chiama | packages/map/src/mapbox-engine.ts:200 | export class MapboxEngine implements MapEngine |
| 6 | Rendering engines | Cesium ion | World Terrain, World Imagery, and 3D Tiles asset requests | chiama | packages/map/src/cesium-engine.ts:1399 | IonResource.fromAssetId |
| 7 | Rendering engines | ArcGIS | ArcGIS Maps SDK and basemap/layer requests | chiama | packages/map/src/arcgis-sdk.ts:22 | https://js.arcgis.com/ |
| 8 | Rendering engines | Map workspace | rendered map frames and pick/hover readouts | trasferisce | packages/map/src/cesium-engine.ts:295 | export class CesiumEngine implements MapEngine |

### Local geospatial file import

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GIS user, Add data dialogs, Native file and media bridge, In-browser compute engines, Core store and schema, App local data folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Add data dialogs | user picks or drops a local vector, raster, or MBTiles file |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Core store and schema | parsed GeoJSON, COG, or MBTiles layer is added to the map |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Add data dialogs | selected local geospatial file | attiva | apps/geolibre-desktop/src/components/layout/AddDataDialog.tsx:181 | export function AddDataDialog({ |
| 2 | Add data dialogs | Native file and media bridge | scoped local file read or MBTiles tile request on desktop/mobile | chiama | apps/geolibre-desktop/src/lib/mbtiles.ts:171 | invoke<ArrayBuffer \| number[] \| Uint8Array>("read_mbtiles_tile" |
| 3 | App local data folder | Native file and media bridge | copied mobile documents and local file bytes | legge | apps/geolibre-desktop/src-tauri/src/local_files.rs:107 | fn read_local_file( |
| 4 | Native file and media bridge | In-browser compute engines | raw local dataset bytes | trasferisce | apps/geolibre-desktop/src/lib/file-io/local-fs.ts:3 | read_local_file |
| 5 | Add data dialogs | In-browser compute engines | browser file bytes for DuckDB-WASM or sql.js conversion | chiama | apps/geolibre-desktop/src/lib/duckdb-processing.ts:60 | ST_Read( |
| 6 | In-browser compute engines | Core store and schema | converted GeoJSON features and layer metadata | scrive | apps/geolibre-desktop/src/lib/duckdb-processing.ts:14 | loadDuckDbLoader |

### In-browser geoprocessing and WASM toolbox

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GIS user, Processing and Model Builder, Client processing, In-browser compute engines, CDN runtime engines, Core store and schema |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Processing and Model Builder | user runs a Whitebox WASM, Turf.js, or Pyodide geoprocessing tool |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Core store and schema | output raster or vector layer enters the project |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Processing and Model Builder | tool parameters and input layers | attiva | apps/geolibre-desktop/src/components/processing/ProcessingDialog.tsx:67 | export function ProcessingDialog({ |
| 2 | Processing and Model Builder | Client processing | WASM or Turf tool invocation | chiama | packages/processing/src/cog-convert-engine.ts:12 | from "geolibre-wasm" |
| 3 | Processing and Model Builder | In-browser compute engines | Pyodide GeoPandas vector tool run | chiama | apps/geolibre-desktop/src/lib/pyodide/pyodide-config.ts:15 | cdn.jsdelivr.net/pyodide/v |
| 4 | CDN runtime engines | In-browser compute engines | Pyodide runtime and Python wheels on first use | legge | apps/geolibre-desktop/src/lib/pyodide/pyodide-config.ts:21 | VITE_PYODIDE_INDEX_URL |
| 5 | Client processing | Core store and schema | computed output vector or COG raster layer | scrive | apps/geolibre-desktop/src/hooks/useWhiteboxToolboxController.ts:107 | WHITEBOX_TOOLBOX_SERVICES |
| 6 | In-browser compute engines | Core store and schema | Pyodide GeoJSON result | scrive | apps/geolibre-desktop/public/pyodide/pyodide-worker.js:42 | run_vector_tool |

### Sidecar geoprocessing and AI segmentation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GIS user, Processing and Model Builder, Native process manager, Client processing, Geoprocessing API, ML segmentation proxy, SamGeo API, Sidecar temp and runtime storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Processing and Model Builder | user runs a sidecar conversion, Whitebox/raster/OBIA/pointcloud job, or AI segmentation |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Sidecar temp and runtime storage | converted COG, GeoParquet, PMTiles, or labelled point cloud is written |
| returned value | Processing and Model Builder | segmented polygons or processed outputs return to the workspace |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Processing and Model Builder | sidecar job or segmentation prompt | attiva | apps/geolibre-desktop/src/components/processing/SegmentationDialog.tsx:405 | t("segmentation.segment") |
| 2 | Processing and Model Builder | Native process manager | start_geolibre_sidecar on desktop | chiama | apps/geolibre-desktop/src/lib/sidecar.ts:32 | invoke<SidecarServerInfo>("start_geolibre_sidecar") |
| 3 | Native process manager | Geoprocessing API | spawned uvicorn sidecar process on 127.0.0.1:8765 | attiva | apps/geolibre-desktop/src-tauri/src/sidecar.rs:113 | fn start_geolibre_sidecar( |
| 4 | Processing and Model Builder | Client processing | sidecar HTTP request dispatch | chiama | packages/processing/src/sidecar-client.ts:396 | sidecarFetch(`${baseUrl}/whitebox/run` |
| 5 | Client processing | Geoprocessing API | POST /whitebox/run, /conversion/*, /raster/run, /vector/run, /obia/*, /pointcloud/* | chiama | packages/processing/src/sidecar-client.ts:649 | startConversion(`${baseUrl}/conversion/raster-to-cog` |
| 6 | Geoprocessing API | Sidecar temp and runtime storage | managed uv env and converted geospatial files | scrive | backend/geolibre_server/geolibre_server/app/whitebox.py:297 | def run_tool_json_stream( |
| 7 | Client processing | ML segmentation proxy | POST /ml/segment/{mode} with image and prompt | chiama | packages/processing/src/sidecar-client.ts:1424 | sidecarFetch(`${baseUrl}/ml/segment/${mode}` |
| 8 | ML segmentation proxy | SamGeo API | forwarded segmentation request | chiama | backend/geolibre_server/geolibre_server/app/ml.py:18 | GEOLIBRE_ML_SAMGEO_URL |
| 9 | SamGeo API | ML segmentation proxy | predicted GeoJSON masks | trasferisce | backend/geolibre_server/geolibre_server/app/ml.py:473 | @router.post("/segment/text") |
| 10 | ML segmentation proxy | Processing and Model Builder | segmentation feature collection | trasferisce | apps/geolibre-desktop/src/components/processing/SegmentationDialog.tsx:124 | setResultMessage( |

### Spatial SQL query execution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GIS user, SQL workspace, In-browser compute engines, CDN runtime engines, Client processing, Geoprocessing API, Core store and schema |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | SQL workspace | user executes a DuckDB, PGlite/PostGIS, or Apache Sedona SQL query |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Core store and schema | query result rows and geometries render as a map layer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | SQL workspace | SQL query text and engine choice | attiva | apps/geolibre-desktop/src/components/panels/SqlWorkspacePanel.tsx:287 | export function SqlWorkspacePanel({ |
| 2 | SQL workspace | In-browser compute engines | DuckDB-WASM, PGlite/PostGIS, or CereusDB query | chiama | apps/geolibre-desktop/src/lib/pglite-loader.cdn.ts:37 | const [{ PGlite }, { postgis }] |
| 3 | CDN runtime engines | In-browser compute engines | PGlite/PostGIS and CereusDB WASM bundles on first use | legge | apps/geolibre-desktop/src/lib/pglite-loader.cdn.ts:44 | cdn.jsdelivr.net |
| 4 | SQL workspace | Client processing | Sedona SQL query when sidecar is reachable | chiama | packages/processing/src/sidecar-client.ts:1488 | sidecarFetch(`${baseUrl}/sql/run` |
| 5 | Client processing | Geoprocessing API | POST /sql/run for SedonaDB | chiama | backend/geolibre_server/geolibre_server/app/sql.py:55 | @router.post("/run") |
| 6 | Geoprocessing API | SQL workspace | GeoJSON query result | trasferisce | backend/geolibre_server/geolibre_server/app/sql.py:25 | router = APIRouter(prefix="/sql" |
| 7 | In-browser compute engines | Core store and schema | spatial query result layer | scrive | apps/geolibre-desktop/src/lib/duckdb-processing.ts:60 | ST_Read( |

### AI assistant map automation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GIS user, AI assistant panel, AI proxy, Cloudflare AI Gateway, AI model providers, Native HTTP and auth bridge, Core store and schema |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | AI assistant panel | user sends a natural-language GIS prompt |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | AI assistant panel | assistant reply streams to the user |
| state change | Core store and schema | agent tool calls add/style layers or change map view |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | AI assistant panel | chat prompt | attiva | apps/geolibre-desktop/src/components/panels/AssistantPanel.tsx:180 | export function AssistantPanel( |
| 2 | AI assistant panel | AI model providers | direct Strands Agents SDK call (Gemini, Anthropic, OpenAI, Bedrock, Ollama) | chiama | apps/geolibre-desktop/src/lib/assistant/provider.ts:709 | export async function createModel( |
| 3 | AI assistant panel | Native HTTP and auth bridge | ChatGPT OAuth sign-in and request forwarding on desktop | chiama | apps/geolibre-desktop/src/lib/assistant/chatgpt.ts:159 | "chatgpt_sign_in_start" |
| 4 | Native HTTP and auth bridge | AI model providers | authenticated ChatGPT completion request | chiama | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs:1509 | fn chatgpt_request( |
| 5 | AI assistant panel | AI proxy | managed /v1/chat/completions or /systemone request | chiama | apps/geolibre-desktop/src/lib/assistant/system-one.ts:270 | fetchImpl(endpoint.url |
| 6 | AI proxy | Cloudflare AI Gateway | forwarded chat completion | chiama | workers/ai-proxy/src/index.ts:447 | CF_AI_GATEWAY_TOKEN |
| 7 | AI proxy | AI model providers | Tavily search or Typesafe System One request | chiama | workers/ai-proxy/src/index.ts:518 | fetch(TAVILY_ENDPOINT |
| 8 | Cloudflare AI Gateway | AI model providers | routed LLM inference | chiama | workers/ai-proxy/src/index.ts:444 | fetch(endpoint, { |
| 9 | AI model providers | AI assistant panel | assistant text and tool invocations | trasferisce | apps/geolibre-desktop/src/lib/assistant/provider.ts:728 | new OpenAIModel( |
| 10 | AI assistant panel | Core store and schema | map layer, view, and analysis mutations | scrive | apps/geolibre-desktop/src/components/panels/AssistantPanel.tsx:138 | mapControllerRef |

### Embedded Jupyter notebook execution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GIS user, Notebook panel, Native process manager, Jupyter widget and extension, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Notebook panel | user opens the Notebook panel in desktop or web |
| comando | Jupyter widget and extension | user instantiates geolibre.Map() in a Jupyter notebook |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web app | notebook cells and embedded map exchange commands over postMessage or local relay |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Notebook panel | open notebook panel | attiva | apps/geolibre-desktop/src/components/panels/NotebookPanel.tsx:84 | export function NotebookPanel({ |
| 2 | Notebook panel | Native process manager | start_jupyter_server on desktop | chiama | apps/geolibre-desktop/src/lib/jupyter.ts:58 | invoke<JupyterServerInfo>("start_jupyter_server") |
| 3 | Native process manager | Notebook panel | local JupyterLab iframe URL and token | trasferisce | apps/geolibre-desktop/src-tauri/src/jupyter.rs:88 | fn start_jupyter_server( |
| 4 | GIS user | Jupyter widget and extension | Map() display in Jupyter cell | attiva | python/src/geolibre/geolibre.py:127 | class Map( |
| 5 | Jupyter widget and extension | Web app | bundled app iframe and postMessage project commands | chiama | python/src/geolibre/_frontend.js:301 | win.postMessage(message, iframeOrigin) |

### MCP map authoring and live desktop control

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | AI client, GeoLibre MCP server, MCP map preview, Native process manager, Map workspace |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | GeoLibre MCP server | AI client invokes create_project, show_map, or live_* MCP tools |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | MCP map preview | interactive read-only map preview renders in the MCP client |
| state change | Map workspace | live desktop map updates in real time |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AI client | GeoLibre MCP server | MCP tool calls (create_project, show_map, live_*) | chiama | python/src/geolibre/mcp/server.py:330 | def create_project( |
| 2 | GeoLibre MCP server | MCP map preview | ui://geolibre/show-map.html view and get_map_preview project JSON | trasferisce | python/src/geolibre/mcp/server.py:2654 | def get_map_preview(path: str) |
| 3 | MCP map preview | GeoLibre MCP server | callServerTool(get_map_preview) and network consent fetches | chiama | apps/geolibre-mcp-app/src/main.ts:109 | app.callServerTool({ name: "get_map_preview" |
| 4 | GeoLibre MCP server | Native process manager | loopback HTTP or Unix socket live relay commands | chiama | python/src/geolibre/mcp/live.py:268 | opener.open(request, timeout=timeout) |
| 5 | Native process manager | Map workspace | Tauri live_relay event dispatch to open workspace | trasferisce | apps/geolibre-desktop/src-tauri/src/live_relay.rs:1260 | fn live_relay_subscribe |

### Browser extension dataset launch

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GIS user, Browser extension, Map workspace |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Browser extension | user clicks the extension popup to scan the active tab |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Map workspace | selected dataset URLs open in a new GeoLibre tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Browser extension | click extension icon and select detected datasets | attiva | extensions/geolibre-chrome/popup.mjs:2 | scanDocumentForDatasets |
| 2 | Browser extension | Map workspace | new tab URL to web.geolibre.app with ?data= parameters | chiama | extensions/geolibre-chrome/popup.mjs:215 | openGeoLibreTabs(urls, chrome.tabs) |

### Field data collection and Bluetooth GNSS tracking

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, hardware |
| nodes | Field collector, Android device, iOS device, Mobile location and GNSS bridge, Field collection and GPS tracking, Core store and schema, Browser local storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Field collection and GPS tracking | collector starts GPS tracking, connects a Bluetooth GNSS receiver, or saves a field observation |
| evento hardware | Mobile location and GNSS bridge | OS location provider or paired Bluetooth SPP GNSS receiver emits NMEA fixes |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Core store and schema | recorded tracks and observations become project layers |
| state change | Browser local storage | offline feature edits queue in the IndexedDB edit outbox |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Field collector | Field collection and GPS tracking | start GPS watch, pair receiver, or capture observation | attiva | apps/geolibre-desktop/src/components/layout/GpsTrackingDialog.tsx:234 | export function GpsTrackingDialog({ |
| 2 | Field collection and GPS tracking | Mobile location and GNSS bridge | geolocation watch or plugin:gnss-bluetooth\|connect | chiama | apps/geolibre-desktop/src/lib/nmea-source.ts:593 | "plugin:gnss-bluetooth\|connect" |
| 3 | Android device | Mobile location and GNSS bridge | Bluetooth SPP NMEA stream and GnssStatus satellite count | trasferisce | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth/android/src/main/java/GnssBluetoothPlugin.kt:141 | class GnssBluetoothPlugin |
| 4 | iOS device | Mobile location and GNSS bridge | CoreLocation GPS position updates | trasferisce | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/ios/Sources/GeolocationPlugin.swift:24 | GeolocationPlugin |
| 5 | Mobile location and GNSS bridge | Field collection and GPS tracking | position fixes and NTRIP correction status | trasferisce | apps/geolibre-desktop/src/hooks/useGpsPositionSource.ts:4 | watchPosition |
| 6 | Field collection and GPS tracking | Core store and schema | saved GPS track and field observation features | scrive | apps/geolibre-desktop/src/components/layout/FieldCollectionDialog.tsx:63 | export function FieldCollectionDialog( |
| 7 | Field collection and GPS tracking | Browser local storage | queued offline feature edits | scrive | apps/geolibre-desktop/src/lib/edit-sync/edit-outbox-store.ts:31 | factory.open(DB_NAME, DB_VERSION) |

### Print layout export and Story map presentation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | GIS user, Print layout and Story map, Core store and schema, OpenFreeMap |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Print layout and Story map | user exports a print layout PDF/SVG or presents a Story Map |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Print layout and Story map | PDF/SVG/PNG map export or interactive chapter presentation is produced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Print layout and Story map | layout export or story chapter navigation | attiva | apps/geolibre-desktop/src/components/layout/PrintLayoutDialog.tsx:75 | export function PrintLayoutDialog({ |
| 2 | Core store and schema | Print layout and Story map | layers, legend, and story map chapters | legge | apps/geolibre-desktop/src/components/storymap/StoryMapPanel.tsx:86 | export function StoryMapPanel( |
| 3 | Print layout and Story map | OpenFreeMap | overview map tiles for print layout | chiama | apps/geolibre-desktop/src/lib/print-inset-map.ts:46 | OPENFREEMAP_BASEMAPS.find |

### Project publication and Gallery browsing

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | GIS user, Project gallery and sharing, Core store and schema, Projects and gallery API, Shared project, Project object storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project gallery and sharing | user publishes a project or browses the Project Gallery |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Shared project | project metadata and version record are saved |
| state change | Project object storage | .geolibre.json document and thumbnail are stored |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Project gallery and sharing | publish project or open gallery | attiva | apps/geolibre-desktop/src/components/layout/ProjectGalleryDialog.tsx:133 | export function ProjectGalleryDialog({ |
| 2 | Core store and schema | Project gallery and sharing | serialized .geolibre.json project document | legge | packages/core/src/project.ts:2199 | export function projectFromStore( |
| 3 | Project gallery and sharing | Projects and gallery API | POST /api/projects or GET /api/projects | chiama | apps/geolibre-desktop/src/lib/share-geolibre.ts:389 | fetchImpl(`${base}/api/projects` |
| 4 | Projects and gallery API | Shared project | project metadata and version row | scrive | backend/geolibre_server_api/geolibre_server_api/main.py:2036 | session.add(project) |
| 5 | Projects and gallery API | Project object storage | versioned JSON document and thumbnail bytes | scrive | backend/geolibre_server_api/geolibre_server_api/main.py:406 | GEOLIBRE_STORAGE_PATH |
| 6 | Shared project | Projects and gallery API | public, unlisted, or authorized project listings | legge | backend/geolibre_server_api/geolibre_server_api/main.py:3191 | @app.get("/api/projects" |
| 7 | Projects and gallery API | Project gallery and sharing | gallery list and project payload | trasferisce | apps/geolibre-desktop/src/lib/share-gallery.ts:303 | publicJsonGet(`${base}/api/projects |

### Real-time CRDT map collaboration

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | GIS user, Live collaboration, Identity and OAuth API, Cloudflare collab worker, Node collab server, Collab session store, Core store and schema |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Live collaboration | user starts or joins a live collaboration session |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Collab session store | Yjs document state and session logs are persisted |
| state change | Core store and schema | remote layer edits, cursors, and comments synchronize live |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Live collaboration | create or join session | attiva | apps/geolibre-desktop/src/components/layout/CollaborateDialog.tsx:46 | export function CollaborateDialog( |
| 2 | Live collaboration | Identity and OAuth API | POST /api/collab/identity-token for signed-in identity | chiama | apps/geolibre-desktop/src/lib/collab-identity.ts:47 | export async function fetchCollabIdentityToken( |
| 3 | Identity and OAuth API | Live collaboration | short-lived HMAC identity token | trasferisce | backend/geolibre_server_api/geolibre_server_api/collab_identity.py:107 | @router.post("/api/collab/identity-token") |
| 4 | Live collaboration | Cloudflare collab worker | POST /sessions and WebSocket /sessions/{code}/ws | chiama | apps/geolibre-desktop/src/lib/collab-client.ts:79 | encodeURIComponent(sessionId)}/ws |
| 5 | Live collaboration | Node collab server | self-hosted POST /sessions and WebSocket /sessions/{code}/ws | chiama | workers/collab-node/src/server.ts:967 | url.pathname === "/sessions" |
| 6 | Cloudflare collab worker | Collab session store | Yjs CRDT updates and session snapshots | scrive | workers/collab/src/session.ts:139 | export class CollabSession extends DurableObject |
| 7 | Node collab server | Collab session store | SQLite session snapshots and logs | scrive | workers/collab-node/src/store.ts:3 | import { DatabaseSync } from "node:sqlite" |
| 8 | Cloudflare collab worker | Live collaboration | fanned-out peer Yjs updates and cursor presence | trasferisce | workers/collab/src/index.ts:124 | https://collab/ws |
| 9 | Live collaboration | Core store and schema | merged collaborative layer and comment changes | scrive | apps/geolibre-desktop/src/hooks/useCollaboration.ts:30 | createSession |

### Offline basemap extraction and native offline packages

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | GIS user, Add data dialogs, Tiles relay, Geospatial data catalogs, Native file and media bridge, App local data folder, Browser local storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Add data dialogs | user extracts a regional PMTiles or MBTiles basemap for offline use |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App local data folder | native offline tile package and manifest are saved on disk |
| state change | Browser local storage | cached web basemap tiles are stored in CacheStorage |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Add data dialogs | drawn bounding box and zoom range | attiva | apps/geolibre-desktop/src/lib/basemap-extract.ts:21 | DEFAULT_ARCHIVE_URL |
| 2 | Add data dialogs | Tiles relay | HTTP range requests to /pmtiles/* | chiama | apps/geolibre-desktop/src/lib/basemap-extract.ts:13 | PLANET_PROXY_PREFIX |
| 3 | Tiles relay | Geospatial data catalogs | forwarded PMTiles range fetch to build.protomaps.com | chiama | workers/tiles/src/routes/pmtiles.ts:5 | https://build.protomaps.com |
| 4 | Add data dialogs | Native file and media bridge | save_native_offline_package / extract_native_mbtiles_package | chiama | apps/geolibre-desktop/src/lib/native-offline-packages.ts:106 | "save_native_offline_package" |
| 5 | Native file and media bridge | App local data folder | extracted PMTiles/MBTiles archive and manifest | scrive | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs:242 | fn extract_native_mbtiles_package( |
| 6 | Add data dialogs | Browser local storage | cached basemap tiles in browser CacheStorage | scrive | apps/geolibre-desktop/src/lib/offline-regions.ts:221 | caches.open(BASEMAP_CACHE_NAME) |

### Offline edit outbox synchronization

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | operativo, dati |
| nodes | Browser local storage, Field collection and GPS tracking, Client processing, Database bridge API, Postgres, ArcGIS |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Field collection and GPS tracking | queued offline edits replay when connectivity returns |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Postgres | replayed PostGIS feature edits commit |
| state change | ArcGIS | replayed ArcGIS FeatureServer edits apply |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser local storage | Field collection and GPS tracking | pending outbox edit batches | legge | apps/geolibre-desktop/src/hooks/useEditOutboxRunner.ts:7 | export function useEditOutboxRunner(): void |
| 2 | Field collection and GPS tracking | Client processing | PostGIS write-back request | chiama | apps/geolibre-desktop/src/lib/edit-sync/postgis-edit-sync.ts:375 | async fetchRemote( |
| 3 | Client processing | Database bridge API | POST /postgis/write | chiama | packages/processing/src/sidecar-client.ts:1113 | sidecarFetch(`${baseUrl}/postgis/write` |
| 4 | Database bridge API | Postgres | SQL INSERT/UPDATE/DELETE transaction | scrive | backend/geolibre_server/geolibre_server/app/postgis.py:263 | psycopg.connect( |
| 5 | Field collection and GPS tracking | ArcGIS | applyEdits sync request | chiama | apps/geolibre-desktop/src/lib/arcgis-fetch.ts:132 | "fetch_arcgis_response" |

### Allowlisted geospatial catalog and live-feed relay

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | GIS user, Built-in plugins, Tiles relay, Geospatial data catalogs, Google Earth Engine, Google Maps |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Built-in plugins | user queries Overpass, NASA Earthdata, Planetary Computer, Earth Engine, Street View, or God's Eye View live feeds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Built-in plugins | external geospatial features, tiles, and imagery render on the map |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Built-in plugins | catalog search or plugin activation | attiva | packages/plugins/src/builtin-plugins.ts:84 | export const loadBuiltInPluginModule |
| 2 | Built-in plugins | Tiles relay | POST /overpass, /earthdata/download, /odp/*, /source-coop/*, live feed requests | chiama | packages/plugins/src/plugins/osm-downloader-api.ts:18 | https://tiles.geolibre.app/overpass |
| 3 | Tiles relay | Geospatial data catalogs | allowlisted upstream requests | chiama | workers/tiles/src/routes/overpass.ts:4 | OVERPASS_API_UPSTREAM |
| 4 | Built-in plugins | Google Earth Engine | OAuth sign-in and satellite imagery requests | chiama | packages/plugins/src/plugins/earth-engine-auth.ts:336 | "start_earth_engine_oauth" |
| 5 | Built-in plugins | Google Maps | Street View and geocoding requests | chiama | apps/geolibre-desktop/src-tauri/capabilities/default.json:64 | https://maps.googleapis.com/* |

### Editable PostGIS and SQL Server table access

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | GIS user, Add data dialogs, Client processing, Database bridge API, Mobile location and GNSS bridge, Postgres, Microsoft SQL Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Add data dialogs | user connects a PostGIS or SQL Server database table |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Postgres | spatial rows are read or written back |
| state change | Microsoft SQL Server | spatial rows are read or written back |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Add data dialogs | database connection and table selection | attiva | apps/geolibre-desktop/src/components/layout/AddDataDialog.tsx:181 | export function AddDataDialog({ |
| 2 | Add data dialogs | Client processing | list/read/write spatial database requests | chiama | packages/processing/src/sidecar-client.ts:1039 | sidecarFetch(`${baseUrl}/postgis/tables` |
| 3 | Client processing | Database bridge API | POST /postgis/* and POST /mssql/* | chiama | packages/processing/src/sidecar-client.ts:1248 | sidecarFetch(`${baseUrl}/mssql/${path}` |
| 4 | Database bridge API | Postgres | psycopg spatial SQL read/write | chiama | backend/geolibre_server/geolibre_server/app/postgis.py:263 | psycopg.connect( |
| 5 | Database bridge API | Microsoft SQL Server | pyodbc spatial SQL read/write | chiama | backend/geolibre_server/geolibre_server/app/mssql.py:383 | pyodbc.connect( |
| 6 | Add data dialogs | Mobile location and GNSS bridge | in-process mobile PostGIS MVT tile requests | chiama | apps/geolibre-desktop/src/lib/postgis-tiles.ts:166 | "postgis_tiles_tile" |
| 7 | Mobile location and GNSS bridge | Postgres | tokio-postgres ST_AsMVT tile queries | chiama | apps/geolibre-desktop/src-tauri/src/postgis_tiles.rs:302 | fn postgis_tiles_tile( |

### External plugin registry and blocklist loading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, funzionale |
| nodes | GIS user, Settings and plugins, Plugin registry, Native file and media bridge, App local data folder, Browser local storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Settings and plugins | session fetches blocklist.json and plugin-registry.json |
| controllo dell'interfaccia | Settings and plugins | user installs an external plugin from the registry |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | App local data folder | installed plugin archive is stored on desktop |
| state change | Browser local storage | installed plugin archive is stored in IndexedDB on web |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GIS user | Settings and plugins | open Manage Plugins and install plugin | attiva | apps/geolibre-desktop/src/components/layout/ManagePluginsDialog.tsx:570 | https://plugins.geolibre.app |
| 2 | Settings and plugins | Plugin registry | GET plugin-registry.json and blocklist.json | chiama | apps/geolibre-desktop/src/lib/plugin-registry.ts:112 | fetch(registryUrl |
| 3 | Plugin registry | Settings and plugins | plugin catalog, blocklist, and bundle archive | legge | apps/geolibre-desktop/src/lib/plugin-registry.ts:83 | fetchPluginRegistry( |
| 4 | Settings and plugins | Native file and media bridge | install_external_plugin_archive on desktop | chiama | apps/geolibre-desktop/src-tauri/src/plugins_io.rs:123 | fn install_external_plugin_archive( |
| 5 | Native file and media bridge | App local data folder | extracted plugin archive files | scrive | apps/geolibre-desktop/src-tauri/src/plugins_io.rs:182 | fs::copy(&canonical_source, &destination) |
| 6 | Settings and plugins | Browser local storage | plugin archive persisted in IndexedDB on web | scrive | apps/geolibre-desktop/src/lib/plugin-archive-store.ts:27 | indexedDB |

### Enterprise SCIM directory provisioning

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | External OIDC provider, SCIM provisioning API, Account, Group |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | SCIM provisioning API | enterprise IdP calls /scim/v2/{organization_id}/Users or /Groups |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Account | provisioned user account is created, updated, or deactivated |
| state change | Group | SCIM group membership is synchronized |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | External OIDC provider | SCIM provisioning API | SCIM 2.0 user and group sync requests with Bearer SCIM token | chiama | backend/geolibre_server_api/geolibre_server_api/scim.py:783 | prefix="/scim/v2/{organization_id}" |
| 2 | SCIM provisioning API | Account | provisioned user and SCIM mapping | scrive | backend/geolibre_server_api/geolibre_server_api/scim.py:870 | @router.post("/Users") |
| 3 | SCIM provisioning API | Group | provisioned group and membership updates | scrive | backend/geolibre_server_api/geolibre_server_api/scim.py:1064 | @router.post("/Groups") |

### Self-hosted deployment policy startup

| field | value |
| --- | --- |
| area | amministrazione |
| types | operativo, tecnico |
| nodes | Organization administrator, Nginx proxy, Processing sidecar, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Nginx proxy | container entrypoint validates deployment policy and renders Nginx guards |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web app | browser loads /deployment.json before first render and enforces capability gates |
| state change | Processing sidecar | sidecar starts only if deployment policy permits processing:run or data:add |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization administrator | Nginx proxy | deployment policy file and container environment variables | attiva | docker/entrypoint.sh:31 | deployment_policy.py /usr/share/nginx/html/deployment.json |
| 2 | Nginx proxy | Processing sidecar | conditional uvicorn startup with per-boot X-GeoLibre-Token | attiva | docker/entrypoint.sh:664 | python -m uvicorn geolibre_server.app.main:app |
| 3 | Web app | Nginx proxy | GET /deployment.json before first render | chiama | apps/geolibre-desktop/src/main.tsx:113 | loadDeploymentPolicy() |
| 4 | Nginx proxy | Web app | public deployment policy capabilities and endpoints | trasferisce | docker/nginx.conf:243 | location = /deployment.json |

### Organization SSO and security policy configuration

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Organization administrator, Organizations and groups API, External OIDC provider, Organization |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Organizations and groups API | administrator calls PUT /api/organizations/{id}/identity-provider or /security-policy |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Organization | encrypted OIDC provider config, password/lockout policy, or SCIM token is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Organization administrator | Organizations and groups API | OIDC issuer/client config, security policy, or SCIM token request | chiama | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:334 | @router.put("/api/organizations/{organization_id}/identity-provider") |
| 2 | Organizations and groups API | External OIDC provider | GET /.well-known/openid-configuration validation | chiama | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:156 | /.well-known/openid-configuration |
| 3 | Organizations and groups API | Organization | encrypted IdP record, security policy, and audit log entry | scrive | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:426 | OrganizationIdentityProvider( |

### Desktop update check and installation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Settings and plugins, Native HTTP and auth bridge, GitHub, Browser local storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Settings and plugins | desktop startup update check runs at most every 6 hours |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Native HTTP and auth bridge | user is notified or signed desktop update is downloaded and installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser local storage | Settings and plugins | last check timestamp and dismissed version | legge | apps/geolibre-desktop/src/lib/storage-keys.ts:30 | UPDATE_DISMISSED_VERSION_STORAGE_KEY |
| 2 | Settings and plugins | GitHub | GET /repos/opengeos/GeoLibre/releases/latest | chiama | apps/geolibre-desktop/src/lib/updates.ts:217 | fetch(LATEST_RELEASE_URL |
| 3 | Settings and plugins | Native HTTP and auth bridge | check_desktop_update and install_desktop_update | chiama | apps/geolibre-desktop/src/lib/updates.ts:172 | invoke<DesktopSignedUpdateInfo>("check_desktop_update") |
| 4 | GitHub | Native HTTP and auth bridge | signed updater manifest and binary download | legge | apps/geolibre-desktop/src-tauri/src/desktop_updater.rs:215 | .download_and_install( |

### Hosted web analytics reporting

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Web app, Google Analytics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web app | hosted web build configured with VITE_GEOLIBRE_GA_MEASUREMENT_ID loads |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | Google Analytics | page_view hit is reported |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web app | Google Analytics | gtag.js load and page_view event | trasferisce | apps/geolibre-desktop/src/lib/analytics.ts:146 | https://www.googletagmanager.com/gtag/js |

### Continuous integration and nightly E2E verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, GitHub Actions, CI and release pipelines, Web app, Desktop and mobile shell, Processing sidecar, Projects and identity API, Collaboration relay, Python package |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release pipelines | push or pull request triggers ci.yml |
| orario | CI and release pipelines | nightly cron triggers e2e-full.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI and release pipelines | lint, unit, Rust, Python, container, and Playwright E2E checks pass or fail |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | GitHub Actions | push or pull request | attiva | .github/workflows/ci.yml:4 | pull_request: |
| 2 | GitHub Actions | CI and release pipelines | CI and nightly E2E workflow jobs | attiva | .github/workflows/e2e-full.yml:21 | cron: "0 7 * * *" |
| 3 | CI and release pipelines | Web app | npm run ci:frontend and Playwright E2E suites | usa | .github/workflows/ci.yml:227 | npm run test:e2e:core |
| 4 | CI and release pipelines | Desktop and mobile shell | cargo check, cargo test, iOS picker policy, and desktop launch smoke | usa | .github/workflows/ci.yml:459 | run: npm run check:rust |
| 5 | CI and release pipelines | Processing sidecar | pytest suite and MSSQL integration job | usa | .github/workflows/ci.yml:412 | run: npm run ci:backend |
| 6 | CI and release pipelines | Projects and identity API | pytest with Postgres and mock OIDC interop | usa | .github/workflows/ci.yml:589 | pytest backend/geolibre_server_api/tests -m postgres |
| 7 | CI and release pipelines | Collaboration relay | collab-node Docker build and smoke test | usa | .github/workflows/ci.yml:272 | workers/collab-node/scripts/smoke.mjs |
| 8 | CI and release pipelines | Python package | pytest across Python 3.11–3.14 | usa | .github/workflows/publish-python.yml:63 | pytest python/tests |

### Multi-platform build and release distribution

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, GitHub Actions, CI and release pipelines, Web app, Desktop and mobile shell, Nginx proxy, Collaboration relay, Tiles relay, Legacy viewer proxy, Python package, GitHub, GitHub Pages, Cloudflare Workers, Cloudflare Pages, External registries |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI and release pipelines | release publication, push to main, or manual dispatch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | desktop/Android/iOS/extension release assets and GHCR container image are published |
| state change | GitHub Pages | docs site, web.geolibre.app, and studio.geolibre.app update |
| state change | Cloudflare Workers | collab, tiles, and viewer workers deploy |
| state change | Cloudflare Pages | PR preview deploys |
| state change | External registries | npm packages, PyPI wheel, and store packages publish |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | GitHub Actions | GitHub release or main push | attiva | .github/workflows/release.yml:4 | release: |
| 2 | GitHub Actions | CI and release pipelines | release and deploy workflows | attiva | .github/workflows/pages.yml:1 | Deploy Website |
| 3 | CI and release pipelines | Desktop and mobile shell | Tauri desktop, MAS, MSIX, Android APK/AAB, and iOS builds | usa | .github/workflows/android.yml:254 | npx tauri android build --aab |
| 4 | CI and release pipelines | Web app | production web, studio, and docs demo builds | usa | .github/workflows/web-deploy.yml:102 | npm run build -w geolibre-desktop |
| 5 | CI and release pipelines | Nginx proxy | multi-arch container build | usa | .github/workflows/publish-container.yml:30 | ghcr.io/${GITHUB_REPOSITORY,,} |
| 6 | CI and release pipelines | Collaboration relay | wrangler deploy of collab worker | usa | .github/workflows/deploy-collab.yml:28 | cloudflare/wrangler-action@v4 |
| 7 | CI and release pipelines | Tiles relay | wrangler deploy of tiles worker | usa | .github/workflows/deploy-tiles.yml:44 | cloudflare/wrangler-action@v4 |
| 8 | CI and release pipelines | Legacy viewer proxy | wrangler deploy of viewer worker | usa | .github/workflows/deploy-viewer.yml:28 | cloudflare/wrangler-action@v4 |
| 9 | CI and release pipelines | Python package | wheel and sdist build bundling web and MCP apps | usa | .github/workflows/publish-python.yml:103 | python -m build |
| 10 | CI and release pipelines | GitHub | release artifact uploads and GHCR image push | trasferisce | .github/workflows/release.yml:54 | gh release upload |
| 11 | CI and release pipelines | GitHub Pages | geolibre.app, web.geolibre.app, and studio.geolibre.app deploy | trasferisce | .github/workflows/pages.yml:180 | actions/deploy-pages@v5 |
| 12 | CI and release pipelines | Cloudflare Workers | deployed edge workers | trasferisce | .github/workflows/deploy-tiles.yml:44 | cloudflare/wrangler-action@v4 |
| 13 | CI and release pipelines | Cloudflare Pages | PR preview site deployment | trasferisce | .github/workflows/pr-preview-deploy.yml:160 | cloudflare/wrangler-action@v4 |
| 14 | CI and release pipelines | External registries | npm publish (@geolibre/core, @geolibre/map, @geolibre/embed) and PyPI upload | trasferisce | .github/workflows/publish-packages.yml:73 | npm publish -w @geolibre/core |

### Scheduled Planetary Computer catalog refresh

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, devops |
| nodes | GitHub Actions, CI and release pipelines, Geospatial data catalogs, Built-in plugins |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | CI and release pipelines | scheduled workflow refreshes Planetary Computer collection metadata |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Built-in plugins | updated planetary-computer-collections.json fallback snapshot is proposed via PR |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | CI and release pipelines | cron schedule trigger | attiva | .github/workflows/refresh-planetary-computer-collections.yml:10 | schedule: |
| 2 | CI and release pipelines | Geospatial data catalogs | GET /collections from planetarycomputer.microsoft.com | chiama | scripts/gen-planetary-computer-collections.mjs:26 | planetarycomputer.microsoft.com |
| 3 | CI and release pipelines | Built-in plugins | regenerated planetary-computer-collections.json | scrive | scripts/gen-planetary-computer-collections.mjs:2 | planetary-computer-collections.json |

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
| npm-package | . | package.json |
| npm-package | apps/geolibre-desktop | apps/geolibre-desktop/package.json |
| npm-package | apps/geolibre-mcp-app | apps/geolibre-mcp-app/package.json |
| npm-package | packages/collab-core | packages/collab-core/package.json |
| npm-package | packages/core | packages/core/package.json |
| npm-package | packages/embed | packages/embed/package.json |
| npm-package | packages/geolibre-layer-limiter | packages/geolibre-layer-limiter/package.json |
| npm-package | packages/map | packages/map/package.json |
| npm-package | packages/plugins | packages/plugins/package.json |
| npm-package | packages/processing | packages/processing/package.json |
| npm-package | packages/ui | packages/ui/package.json |
| npm-package | workers/ai-proxy | workers/ai-proxy/package.json |
| npm-package | workers/collab | workers/collab/package.json |
| npm-package | workers/collab-node | workers/collab-node/package.json |
| npm-package | workers/tiles | workers/tiles/package.json |
| npm-package | workers/viewer | workers/viewer/package.json |
| cargo-crate | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/Cargo.toml |
| cargo-crate | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth/Cargo.toml |
| gradle-project | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth/android | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth/android/build.gradle.kts |
| cargo-crate | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/Cargo.toml |
| gradle-project | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/android | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/android/build.gradle.kts |
| swift-package | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/ios | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/ios/Package.swift |
| cargo-crate | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/Cargo.toml |
| npm-package | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/package.json |
| gradle-project | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/android | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/android/build.gradle.kts |
| swift-package | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/ios | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/ios/Package.swift |
| cargo-crate | packages/plugins/src/plugins/point-cloud-annotation/laz-encoder/crate | packages/plugins/src/plugins/point-cloud-annotation/laz-encoder/crate/Cargo.toml |
| cargo-crate | tests/native-document-copy | tests/native-document-copy/Cargo.toml |
| python-project | backend/geolibre_server | backend/geolibre_server/pyproject.toml |
| python-project | backend/geolibre_server_api | backend/geolibre_server_api/pyproject.toml |
| python-project | python | python/pyproject.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | note | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| geolibre | support | workspace |  | no | . | npm | package.json | package-lock.json | typescript, javascript, shell, powershell, dockerfile, yaml, markdown | `[{"tool": "node", "version": "22", "declared_in": "Dockerfile:5"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/publish-packages.yml:27"}, {"tool": "npm", "version": "11.5.1", "declared_in": ".github/workflows/publish-packages.yml:35"}, {"tool": "python", "version": "3.12", "declared_in": ".github/workflows/pages.yml:31"}]` | npm workspaces, typescript, node:test, tsx, playwright, eslint, typescript-eslint, docker, docker-compose, zensical, mkdocstrings | Virtual root of the npm workspace (apps/*, packages/*, workers/*); also holds shared unit/E2E test suites, packaging scripts, root Dockerfile, docker-compose.yml, and Zensical docs config (requirements-docs.txt, zensical.toml). The Python package under python/ shares the manifest name geolibre. | npm workspace root of GeoLibre: scripts, Playwright and Node test suites, Docker and CI configuration for the apps, packages and workers. |
| geolibre-desktop | module | app | web | yes | apps/geolibre-desktop | npm | apps/geolibre-desktop/package.json | package-lock.json | typescript, tsx, javascript, css, markup | `[{"tool": "node", "version": "22", "declared_in": "Dockerfile:5"}]` | react, vite, tailwind, maplibre-gl, mapbox-gl, cesium, @arcgis/core, deck.gl, @duckdb/duckdb-wasm, @electric-sql/pglite, @cereusdb/standard, pyodide, whitebox-wasm, sql.js, pmtiles, geotiff, zarr, yjs, zustand, i18next, vite-plugin-pwa, @tauri-apps/api, @clerk/react, @auth0/auth0-react, @strands-agents/sdk, @anthropic-ai/sdk, @aws-sdk/client-bedrock, openai, @google/genai, jspdf, gdal3.js, three, zod, @modelcontextprotocol/sdk | Primary React + Vite GIS web application, also loaded inside the Tauri WebView and static Docker/GitHub Pages/Cloudflare Pages builds. The Rust Tauri shell under apps/geolibre-desktop/src-tauri shares the manifest name geolibre-desktop. | The GeoLibre GIS application in React and Vite, served in the browser and loaded by the Tauri desktop and mobile shell. |
| geolibre-mcp-app | module | plugin |  | no | apps/geolibre-mcp-app | npm | apps/geolibre-mcp-app/package.json | package-lock.json | typescript, javascript, css, markup |  | vite, vite-plugin-singlefile, @modelcontextprotocol/ext-apps, maplibre-gl, pmtiles, geotiff | Single-file HTML MCP App map preview UI (show-map.html) embedded into python/src/geolibre/static/ by scripts/build-mcp-app.mjs. | Single-file map preview page built with Vite and staged into the Python package as the UI resource of the GeoLibre MCP server. |
| @geolibre/collab-core | module | library |  | no | packages/collab-core | npm | packages/collab-core/package.json | package-lock.json | typescript |  | yjs, lib0, typescript |  | Shared collaboration protocol, Yjs CRDT documents and relay logic used by the app and the collaboration servers. |
| @geolibre/core | module | library |  | no | packages/core | npm | packages/core/package.json | package-lock.json | typescript |  | zustand, zundo, tsdown, typescript, @maplibre/maplibre-gl-style-spec, geographiclib-geodesic, uuid |  | GeoLibre domain types, project schema and Zustand store. |
| @geolibre/embed | module | library |  | no | packages/embed | npm | packages/embed/package.json | package-lock.json | typescript |  | typescript, postMessage |  | Typed client for GeoLibre's iframe embed API. |
| @geolibre/layer-limiter | module | library |  | no | packages/geolibre-layer-limiter | npm | packages/geolibre-layer-limiter/package.json | package-lock.json | typescript |  | maplibre-gl, typescript |  | Area-priority viewport feature limiter for GeoLibre and MapLibre GL JS. |
| @geolibre/map | module | library |  | no | packages/map | npm | packages/map/package.json | package-lock.json | typescript, tsx, css |  | react, maplibre-gl, mapbox-gl, cesium, @arcgis/core, pmtiles, proj4, tsdown, typescript, zarrita, zarr-cesium, icechunk-js, copc, geotiff, cog-tiler-wasm, @protomaps/basemaps, @turf/turf |  | Headless MapLibre layer synchronization and style engine of GeoLibre. |
| @geolibre/plugins | module | library |  | no | packages/plugins | npm | packages/plugins/package.json | package-lock.json | typescript, javascript, css |  | maplibre-gl, geotiff, pmtiles, wasm, typescript, @deck.gl/core, @loaders.gl/i3s, @loaders.gl/tiles, three, whitebox-wasm, h5wasm, zarrita, hyparquet, shpjs, mapillary-js |  | The built-in GeoLibre plugins (data formats, analysis and map tools) imported by the app. |
| @geolibre/processing | module | library |  | no | packages/processing | npm | packages/processing/package.json | package-lock.json | typescript |  | @turf/turf, wasm, typescript |  | Geoprocessing tools and the HTTP client of the Python processing sidecar. |
| @geolibre/ui | module | library |  | no | packages/ui | npm | packages/ui/package.json | package-lock.json | typescript, tsx, css |  | react, radix-ui, tailwind, lucide-react, class-variance-authority |  | React UI components of GeoLibre built on Radix UI and Tailwind CSS. |
| geolibre-ai-proxy-worker | module | service |  | yes | workers/ai-proxy | npm | workers/ai-proxy/package.json | package-lock.json | typescript |  | cloudflare-workers, wrangler, typescript |  | Cloudflare Worker that proxies AI model and web search requests for GeoLibre. |
| geolibre-collab-worker | module | service |  | yes | workers/collab | npm | workers/collab/package.json | package-lock.json | typescript |  | cloudflare-workers, cloudflare-durable-objects, sqlite, yjs, wrangler, typescript |  | Cloudflare Worker with Durable Objects that relays real-time collaboration sessions. |
| geolibre-collab-node | module | service |  | yes | workers/collab-node | npm | workers/collab-node/package.json | package-lock.json | typescript, javascript, dockerfile | `[{"tool": "node", "version": "22", "declared_in": "workers/collab-node/Dockerfile:1"}]` | nodejs, ws, node:sqlite, yjs, esbuild, node:test, tsx, docker, typescript |  | Self-hosted Node.js WebSocket relay for GeoLibre collaboration sessions, stored in SQLite. |
| geolibre-tiles-worker | module | service |  | yes | workers/tiles | npm | workers/tiles/package.json | package-lock.json | typescript |  | cloudflare-workers, wrangler, typescript |  | Cloudflare Worker that serves and proxies map tiles for GeoLibre. |
| geolibre-viewer-worker | module | service |  | yes | workers/viewer | npm | workers/viewer/package.json | package-lock.json | typescript |  | cloudflare-workers, wrangler, typescript |  | Cloudflare Worker that proxies the legacy viewer.geolibre.app domain to the web app. |
| geolibre-desktop | module | app | webview | yes | apps/geolibre-desktop/src-tauri | cargo | apps/geolibre-desktop/src-tauri/Cargo.toml | apps/geolibre-desktop/src-tauri/Cargo.lock | rust | `[{"tool": "rust", "version": "stable", "declared_in": ".github/workflows/ci.yml:428"}]` | tauri, tokio, reqwest, rusqlite, duckdb, keyring, tauri-plugin-updater, tauri-plugin-deep-link, tauri-plugin-fs, tauri-plugin-dialog, tauri-plugin-geolocation, tauri-plugin-gnss-bluetooth, tokio-postgres, deadpool-postgres, rustls, ring, zip, serde | Tauri v2 native desktop (Windows/macOS/MAS/Linux), Android, and iOS shell. Shares the manifest name geolibre-desktop with the npm frontend under apps/geolibre-desktop. | Tauri 2 shell of GeoLibre Desktop for desktop, Android and iOS, with native file, database and geolocation commands. |
| tauri-plugin-gnss-bluetooth | module | plugin |  | no | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth | cargo | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth/Cargo.toml |  | rust |  | tauri-plugin, rust | Path dependency of apps/geolibre-desktop/src-tauri; Rust bridge to the Android Kotlin Bluetooth SPP GNSS & NTRIP plugin. | Tauri plugin that streams NMEA from a paired Bluetooth GNSS receiver on Android. |
| tauri-plugin-dialog | module | plugin |  | no | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog | cargo | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/Cargo.toml | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/Cargo.lock | rust |  | tauri-plugin, rust | Patched vendored Tauri dialog plugin compiled via Cargo path dependency; shares the name tauri-plugin-dialog with its iOS SwiftPM package. | Vendored and patched Tauri plugin for native open, save and message dialogs. |
| tauri-plugin-geolocation | module | plugin |  | no | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation | cargo | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/Cargo.toml | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/Cargo.lock | rust |  | tauri-plugin, rust | Patched vendored Tauri geolocation plugin compiled via Cargo path dependency; shares root with @tauri-apps/plugin-geolocation package.json and shares name with its iOS SwiftPM package. | Vendored and patched Tauri plugin that gets and tracks the device's position. |
| @tauri-apps/plugin-geolocation | module | plugin |  | no | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation | npm | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/package.json |  | javascript, typescript |  | tauri-plugin, rollup | Vendored JS bindings manifest sharing root with the Cargo crate tauri-plugin-geolocation; excluded from root npm workspaces. | JavaScript bindings of the vendored Tauri geolocation plugin. |
| laz-encoder | module | library |  | no | packages/plugins/src/plugins/point-cloud-annotation/laz-encoder/crate | cargo | packages/plugins/src/plugins/point-cloud-annotation/laz-encoder/crate/Cargo.toml | packages/plugins/src/plugins/point-cloud-annotation/laz-encoder/crate/Cargo.lock | rust |  | wasm-bindgen, laz, rust | Standalone Rust/WASM crate compiled to laz_encoder_bg.wasm consumed by the point-cloud-annotation plugin. | Minimal WebAssembly LAZ encoder built on laz-rs for the point cloud annotator. |
| geolibre-native-document-copy-tests | support | test |  | no | tests/native-document-copy | cargo | tests/native-document-copy/Cargo.toml | tests/native-document-copy/Cargo.lock | rust |  | cargo-test, rust | Standalone Linux Rust test crate exercising apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/src/ios_data_copy.rs without UIKit. | Cargo test crate that runs the iOS document copy code of the dialog plugin on Linux. |
|  | module | plugin |  | no | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth/android | gradle | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth/android/build.gradle.kts |  | kotlin | `[{"tool": "java", "version": "21", "declared_in": ".github/workflows/android.yml:84"}, {"tool": "android-sdk", "version": "36", "declared_in": "apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth/android/build.gradle.kts:8"}]` | android, kotlin, gradle, bluetooth-spp, ntrip, junit |  | Android Kotlin side of the GNSS Bluetooth Tauri plugin (Bluetooth SPP and NTRIP). |
|  | module | plugin |  | no | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/android | gradle | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/android/build.gradle.kts |  | kotlin | `[{"tool": "java", "version": "21", "declared_in": ".github/workflows/android.yml:84"}, {"tool": "android-sdk", "version": "36", "declared_in": "apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/android/build.gradle.kts:10"}]` | android, kotlin, gradle, junit |  | Android Kotlin side of the vendored Tauri dialog plugin. |
|  | module | plugin |  | no | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/android | gradle | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/android/build.gradle.kts |  | kotlin | `[{"tool": "java", "version": "21", "declared_in": ".github/workflows/android.yml:84"}, {"tool": "android-sdk", "version": "36", "declared_in": "apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/android/build.gradle.kts:8"}]` | android, kotlin, gradle, google-play-services-location |  | Android Kotlin side of the vendored Tauri geolocation plugin. |
| tauri-plugin-dialog | module | plugin |  | no | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/ios | swift | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/ios/Package.swift |  | swift | `[{"tool": "swift", "version": "5.3", "declared_in": "apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/ios/Package.swift:1"}]` | swift, swiftpm, uikit, ios | iOS SwiftPM package for patched tauri-plugin-dialog; shares the name tauri-plugin-dialog with its parent Cargo crate. | iOS Swift side of the vendored Tauri dialog plugin. |
| tauri-plugin-geolocation | module | plugin |  | no | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/ios | swift | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/ios/Package.swift |  | swift | `[{"tool": "swift", "version": "5.3", "declared_in": "apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/ios/Package.swift:1"}]` | swift, swiftpm, corelocation, ios | iOS SwiftPM package for patched tauri-plugin-geolocation; shares the name tauri-plugin-geolocation with its parent Cargo crate. | iOS Swift side of the vendored Tauri geolocation plugin. |
| geolibre-server | module | service |  | yes | backend/geolibre_server | uv | backend/geolibre_server/pyproject.toml | backend/geolibre_server/uv.lock | python | `[{"tool": "python", "version": ">=3.10", "declared_in": "backend/geolibre_server/pyproject.toml:6"}, {"tool": "python", "version": "3.12", "declared_in": "Dockerfile:127"}]` | fastapi, uvicorn, hatchling, whitebox-workflows, duckdb, rio-cogeo, freestiler, geopandas, shapely, pyarrow, rasterio, numpy, contourpy, scikit-image, scipy, psycopg, pyodbc, azure-identity, apache-sedona, laspy, httpx, jupyterlab, pytest |  | Optional FastAPI processing sidecar of GeoLibre Desktop for raster, vector and database operations. |
| geolibre-server-api | module | service |  | yes | backend/geolibre_server_api | pip | backend/geolibre_server_api/pyproject.toml |  | python | `[{"tool": "python", "version": ">=3.11", "declared_in": "backend/geolibre_server_api/pyproject.toml:6"}, {"tool": "python", "version": "3.13", "declared_in": "backend/geolibre_server_api/Dockerfile:1"}]` | fastapi, uvicorn, sqlalchemy, alembic, psycopg, sqlite, boto3, joserfc, cryptography, httpx, hatchling, pytest, docker |  | Reference FastAPI API for GeoLibre projects, sharing and identity. |
| geolibre | module | service |  | yes | python | pip | python/pyproject.toml |  | python, javascript | `[{"tool": "python", "version": ">=3.11", "declared_in": "python/pyproject.toml:10"}]` | hatchling, anywidget, traitlets, jupyter-server, tornado, dash, mcp, httpcore, geopandas, shapely, xarray, rasterio, rio-tiler, laspy, h5py, pytest | Python Jupyter widget, Dash component, Tornado static server extension, and geolibre-mcp MCP server. Shares the manifest name geolibre with the root npm workspace package.json. | GeoLibre in Jupyter as an anywidget with a Python map API, and the geolibre-mcp MCP server. |
|  | support | config |  | no | apps/geolibre-desktop/jupyterlite | pip | apps/geolibre-desktop/jupyterlite/requirements.txt |  | python | `[{"tool": "python", "version": "3.12", "declared_in": "Dockerfile:127"}]` | jupyterlite-core, jupyterlite-pyodide-kernel, jupyterlab, notebook | Build-time Python environment for scripts/build-jupyterlite.mjs generating the static JupyterLite WASM notebook bundle. | Build-time requirements and configuration of the JupyterLite bundle served by the app. |
|  | module | plugin |  | no | extensions/geolibre-chrome | chrome-extension | extensions/geolibre-chrome/manifest.json |  | javascript, css, markup |  | chrome-extension-mv3, webextensions |  | Browser extension that finds geospatial datasets on the current page and opens them in GeoLibre. |
|  | module | service |  | yes | docker | docker | Dockerfile |  | python, shell, nginx, dockerfile | `[{"tool": "python", "version": "3.12", "declared_in": "Dockerfile:127"}]` | nginx, docker, docker-compose, python, pytest, bash | Self-hosted container runtime configuration: Nginx template, entrypoint.sh policy/auth generator, Python policy validators (deployment_policy.py, sidecar_policy.py) and their pytest suite. | Runtime of the GeoLibre Docker image: the entrypoint that writes the runtime configuration and starts the Python sidecar and Nginx serving the web app. |

## 7. Edges between modules

| kind | from | to | declared_in | from_root | via | to_root |
| --- | --- | --- | --- | --- | --- | --- |
| dependency | geolibre-desktop@apps/geolibre-desktop | @geolibre/collab-core | apps/geolibre-desktop/package.json:43 | apps/geolibre-desktop | workspace dependency |  |
| dependency | geolibre-desktop@apps/geolibre-desktop | @geolibre/core | apps/geolibre-desktop/package.json:44 | apps/geolibre-desktop | workspace dependency |  |
| dependency | geolibre-desktop@apps/geolibre-desktop | @geolibre/embed | apps/geolibre-desktop/package.json:45 | apps/geolibre-desktop | workspace dependency |  |
| dependency | geolibre-desktop@apps/geolibre-desktop | @geolibre/map | apps/geolibre-desktop/package.json:46 | apps/geolibre-desktop | workspace dependency |  |
| dependency | geolibre-desktop@apps/geolibre-desktop | @geolibre/plugins | apps/geolibre-desktop/package.json:47 | apps/geolibre-desktop | workspace dependency |  |
| dependency | geolibre-desktop@apps/geolibre-desktop | @geolibre/processing | apps/geolibre-desktop/package.json:48 | apps/geolibre-desktop | workspace dependency |  |
| dependency | geolibre-desktop@apps/geolibre-desktop | @geolibre/ui | apps/geolibre-desktop/package.json:49 | apps/geolibre-desktop | workspace dependency |  |
| dependency | geolibre-mcp-app | @geolibre/core | apps/geolibre-mcp-app/package.json:10 |  | workspace dependency |  |
| dependency | geolibre-mcp-app | @geolibre/map | apps/geolibre-mcp-app/package.json:11 |  | workspace dependency |  |
| dependency | geolibre-mcp-app | @geolibre/ui | apps/geolibre-mcp-app/package.json:12 |  | workspace dependency |  |
| dependency | @geolibre/map | @geolibre/core | packages/map/package.json:130 |  | workspace dependency |  |
| dependency | @geolibre/plugins | @geolibre/core | packages/plugins/package.json:120 |  | workspace dependency |  |
| dependency | @geolibre/plugins | @geolibre/map | packages/plugins/package.json:121 |  | workspace dependency |  |
| dependency | @geolibre/processing | @geolibre/core | packages/processing/package.json:15 |  | workspace dependency |  |
| dependency | geolibre-collab-worker | @geolibre/collab-core | workers/collab/package.json:12 |  | workspace dependency |  |
| dependency | geolibre-collab-node | @geolibre/collab-core | workers/collab-node/package.json:13 |  | workspace dependency |  |
| dependency | geolibre-desktop@apps/geolibre-desktop/src-tauri | tauri-plugin-dialog@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog | apps/geolibre-desktop/src-tauri/Cargo.toml:44 | apps/geolibre-desktop/src-tauri | cargo path dependency | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog |
| dependency | geolibre-desktop@apps/geolibre-desktop/src-tauri | tauri-plugin-geolocation@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation | apps/geolibre-desktop/src-tauri/Cargo.toml:51 | apps/geolibre-desktop/src-tauri | cargo path dependency | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation |
| dependency | geolibre-desktop@apps/geolibre-desktop/src-tauri | tauri-plugin-gnss-bluetooth | apps/geolibre-desktop/src-tauri/Cargo.toml:55 | apps/geolibre-desktop/src-tauri | cargo path dependency |  |
| ipc | geolibre-desktop@apps/geolibre-desktop/src-tauri | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri/tauri.conf.json:10 | apps/geolibre-desktop/src-tauri | hosts webview frontend | apps/geolibre-desktop |
| launches | geolibre-desktop@apps/geolibre-desktop/src-tauri | geolibre-server | apps/geolibre-desktop/src-tauri/tauri.conf.json:36, apps/geolibre-desktop/src-tauri/src/sidecar.rs:51 | apps/geolibre-desktop/src-tauri | bundles and spawns sidecar |  |
| embeds | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/jupyterlite | apps/geolibre-desktop/package.json:9 | apps/geolibre-desktop | embeds built notebook bundle |  |
| build-dependency | geolibre@python | geolibre-desktop@apps/geolibre-desktop | python/hatch_build.py:4 | python | build hook bundles embed viewer | apps/geolibre-desktop |
| build-dependency | geolibre@python | geolibre-mcp-app | python/hatch_build.py:4 | python | build hook bundles MCP preview HTML |  |
| http | geolibre@python | geolibre-desktop@apps/geolibre-desktop/src-tauri | python/src/geolibre/mcp/live.py:21, apps/geolibre-desktop/src-tauri/src/live_relay.rs:36 | python | MCP live relay over loopback HTTP | apps/geolibre-desktop/src-tauri |
| tests | geolibre-native-document-copy-tests | tauri-plugin-dialog@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog | tests/native-document-copy/lib.rs:3 |  | compiles source file for Linux unit test | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog |
| ipc | tauri-plugin-gnss-bluetooth | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth/android | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth/build.rs:15 |  | native Android binding |  |
| ipc | tauri-plugin-dialog@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/android | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/build.rs:10 | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog | native Android binding |  |
| ipc | tauri-plugin-dialog@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog | tauri-plugin-dialog@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/ios | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/build.rs:11 | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog | native iOS binding | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/ios |
| ipc | tauri-plugin-geolocation@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/android | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/build.rs:16 | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation | native Android binding |  |
| ipc | tauri-plugin-geolocation@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation | tauri-plugin-geolocation@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/ios | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/build.rs:17 | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation | native iOS binding | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/ios |
| build-dependency | @geolibre/plugins | laz-encoder | packages/plugins/src/plugins/point-cloud-annotation/laz-encoder/laz_encoder.js:1 |  | loads compiled WASM artifact |  |
| embeds | docker | geolibre-desktop@apps/geolibre-desktop | Dockerfile:10 |  | multi-stage container serves static build | apps/geolibre-desktop |
| launches | docker | geolibre-server | Dockerfile:144, docker/nginx.conf:83 |  | container embeds and proxies processing sidecar |  |
| docs | docker | geolibre-server-api | docker-compose.yml:31 |  | docker-compose dependency |  |
| docs | docker | geolibre-collab-node | docker-compose.yml:91 |  | docker-compose dependency |  |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | docker-compose.yml:119, backend/geolibre_server_api/pyproject.toml:17, backend/geolibre_server/pyproject.toml:24 | postgresql | backend/geolibre_server_api/geolibre_server_api/main.py::create_engine, backend/geolibre_server/geolibre_server/app/postgis.py::postgis_tables, apps/geolibre-desktop/src-tauri/src/postgis_tiles.rs::postgis_tiles_list_sources |  |
|  | database | backend/geolibre_server_api/Dockerfile:22, workers/collab/wrangler.toml:24, workers/collab-node/Dockerfile:47, apps/geolibre-desktop/src-tauri/Cargo.toml:81 | sqlite | backend/geolibre_server_api/geolibre_server_api/main.py::create_engine, workers/collab/src/session.ts::CollabSession, workers/collab-node/src/store.ts::SessionStore, apps/geolibre-desktop/src-tauri/src/mbtiles.rs::mbtiles |  |
|  | database | backend/geolibre_server/pyproject.toml:30, .github/workflows/ci.yml:504 | microsoft-sql-server | backend/geolibre_server/geolibre_server/app/mssql.py::mssql_connect, backend/geolibre_server/geolibre_server/app/mssql.py::mssql_read |  |
|  | database | backend/geolibre_server_api/pyproject.toml:18, apps/geolibre-desktop/src-tauri/src/aws_credentials.rs:20 | aws.s3 | backend/geolibre_server_api/geolibre_server_api/main.py::S3Storage, apps/geolibre-desktop/src-tauri/src/aws_credentials.rs::aws_list_profiles |  |
|  | database | apps/geolibre-desktop/package.json:35, apps/geolibre-desktop/src-tauri/Cargo.toml:15, backend/geolibre_server/pyproject.toml:19 | duckdb | apps/geolibre-desktop/src/lib/duckdb-processing.ts::duckdb, apps/geolibre-desktop/src-tauri/src/native_duckdb.rs::load_native_vector_file, backend/geolibre_server/geolibre_server/app/sql.py::sql_run |  |
|  | gateway | Dockerfile:110, docker/nginx.conf:30 | nginx | docker/nginx.conf, docker/entrypoint.sh |  |
|  | servizio o API | workers/ai-proxy/wrangler.jsonc:3, workers/collab/wrangler.toml:1, workers/tiles/wrangler.toml:1, workers/viewer/wrangler.toml:1 | cloudflare.workers | workers/ai-proxy/src/index.ts, workers/collab/src/index.ts, workers/tiles/src/index.ts, workers/viewer/src/index.ts |  |
| Cloudflare AI Gateway | gateway | workers/ai-proxy/wrangler.jsonc:24 | cloudflare | workers/ai-proxy/src/index.ts:448 | https://gateway.ai.cloudflare.com |
|  | servizio o API | .github/workflows/pr-preview-deploy.yml:160 | cloudflare.pages | .github/workflows/pr-preview-deploy.yml |  |
|  | autenticazione | apps/geolibre-desktop/package.json:26, apps/geolibre-desktop/vite.config.ts:272 | clerk | apps/geolibre-desktop/src/components/auth/ClerkGate.tsx::ClerkGate |  |
|  | autenticazione | apps/geolibre-desktop/package.json:20, apps/geolibre-desktop/vite.config.ts:270 | auth0 | apps/geolibre-desktop/src/components/auth/Auth0Gate.tsx::Auth0Gate |  |
|  | autenticazione | e2e/enterprise-sso/geolibre-realm.json:2, .github/workflows/e2e-full.yml:182 | keycloak | e2e/enterprise-sso/sso-sign-in.spec.ts |  |
| External OIDC provider | autenticazione | backend/geolibre_server_api/geolibre_server_api/oidc.py:1, backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:319 |  | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_sso_callback, backend/geolibre_server_api/geolibre_server_api/oidc.py::OidcError |  |
| OpenFreeMap | servizio o API | packages/core/src/types.ts:12 |  | packages/core/src/types.ts:12 | https://tiles.openfreemap.org |
|  | servizio o API | packages/map/package.json:150, apps/geolibre-desktop/vite.config.ts:289 | mapbox | packages/map/src/mapbox-engine.ts:2 |  |
| Cesium ion | servizio o API | apps/geolibre-desktop/package.json:24, apps/geolibre-desktop/vite.config.ts:257 |  | packages/map/src/cesium-engine.ts:214 | https://api.cesium.com |
|  | servizio o API | packages/map/src/arcgis-sdk.ts:22, apps/geolibre-desktop/vite.config.ts:274 | arcgis | packages/map/src/arcgis-engine.ts:1, apps/geolibre-desktop/src-tauri/src/arcgis_http.rs:129 |  |
|  | servizio o API | apps/geolibre-desktop/vite.config.ts:259, apps/geolibre-desktop/src-tauri/src/earth_engine_oauth.rs:48 | google-earth-engine | apps/geolibre-desktop/src-tauri/src/earth_engine_oauth.rs:48 |  |
|  | servizio o API | apps/geolibre-desktop/vite.config.ts:286 | gcp.maps | apps/geolibre-desktop/vite.config.ts:286 |  |
|  | servizio o API | apps/geolibre-desktop/vite.config.ts:287 | heremaps | apps/geolibre-desktop/vite.config.ts:287 |  |
|  | servizio o API | apps/geolibre-desktop/vite.config.ts:280, apps/geolibre-desktop/src/lib/analytics.ts:18 | google.analytics | apps/geolibre-desktop/src/lib/analytics.ts:36 |  |
|  | servizio o API | apps/geolibre-desktop/package.json:19, apps/geolibre-desktop/src-tauri/src/lib.rs:589 | anthropic | apps/geolibre-desktop/src/lib/assistant/provider.ts:132 |  |
|  | servizio o API | apps/geolibre-desktop/package.json:106, apps/geolibre-desktop/src-tauri/src/lib.rs:590 | openai | apps/geolibre-desktop/src/lib/assistant/provider.ts:10, apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs:4 |  |
|  | servizio o API | apps/geolibre-desktop/package.json:51, apps/geolibre-desktop/src-tauri/src/lib.rs:586 | geminiai | apps/geolibre-desktop/src/lib/assistant/provider.ts:128 |  |
|  | servizio o API | apps/geolibre-desktop/package.json:21 | aws.bedrock | apps/geolibre-desktop/src/lib/assistant/provider.ts:44 |  |
|  | servizio o API | apps/geolibre-desktop/src-tauri/src/lib.rs:591 | openrouter | apps/geolibre-desktop/src/lib/assistant/provider.ts:553 | https://openrouter.ai/api/v1 |
|  | servizio o API | apps/geolibre-desktop/src-tauri/src/lib.rs:597 | ollama | apps/geolibre-desktop/src/lib/assistant/provider.ts:61 |  |
|  | servizio o API | apps/geolibre-desktop/src-tauri/src/lib.rs:593 | vercel.ai | apps/geolibre-desktop/src/lib/assistant/vercel-gateway.ts:8 |  |
| Tavily | servizio o API | workers/ai-proxy/src/index.ts:37, apps/geolibre-desktop/src/lib/assistant/web-search.ts:41 |  | workers/ai-proxy/src/index.ts:37, apps/geolibre-desktop/src/lib/assistant/web-search.ts:41 | https://api.tavily.com/search |
| Typesafe System One | servizio o API | workers/ai-proxy/src/index.ts:39, apps/geolibre-desktop/src/lib/assistant/system-one.ts:18 |  | workers/ai-proxy/src/index.ts:39, apps/geolibre-desktop/src/lib/assistant/system-one.ts:18 | https://api.typesafe.ai/v1/systemone |
| NASA Earthdata | servizio o API | workers/tiles/src/earthdata.ts:12 |  | workers/tiles/src/earthdata.ts:12, packages/plugins/src/plugins/earthdata-relay.ts:11 | https://urs.earthdata.nasa.gov |
| OpenStreetMap Overpass | servizio o API | workers/tiles/src/routes/overpass.ts:6 |  | workers/tiles/src/routes/overpass.ts:6, packages/plugins/src/plugins/osm-downloader-api.ts:18 |  |
| Geospatial data catalogs and live feeds | servizio o API | workers/tiles/src/routes/catalogs.ts:23, workers/tiles/src/odp.ts:1, workers/tiles/src/routes/live-feeds.ts:11, workers/tiles/src/routes/cctv.ts:36 |  | workers/tiles/src/routes/catalogs.ts, workers/tiles/src/odp.ts, workers/tiles/src/routes/live-feeds.ts, workers/tiles/src/routes/cctv.ts |  |
| CDN runtime engines | servizio o API | apps/geolibre-desktop/src/lib/duckdb-wasm-bundles.cdn.ts:20, apps/geolibre-desktop/src/lib/pglite-loader.cdn.ts:44, apps/geolibre-desktop/src/lib/pyodide/pyodide-config.ts:15 |  | apps/geolibre-desktop/src/lib/duckdb-wasm-bundles.cdn.ts, apps/geolibre-desktop/src/lib/pglite-loader.cdn.ts, apps/geolibre-desktop/src/lib/pyodide/pyodide-config.ts | https://cdn.jsdelivr.net |
| SamGeo API | servizio o API | backend/geolibre_server/geolibre_server/app/ml.py:18 |  | backend/geolibre_server/geolibre_server/app/ml.py::segment_automatic, backend/geolibre_server/geolibre_server/app/ml.py::segment_predict, backend/geolibre_server/geolibre_server/app/ml.py::segment_text |  |
| Plugin registry | servizio o API | apps/geolibre-desktop/src/lib/plugin-registry.ts:142, apps/geolibre-desktop/vite.config.ts:282 |  | apps/geolibre-desktop/src/lib/plugin-registry.ts:1 |  |
|  | servizio o API | apps/geolibre-desktop/src-tauri/src/desktop_updater.rs:1, workers/tiles/src/routes/catalogs.ts:29 | github | apps/geolibre-desktop/src-tauri/src/desktop_updater.rs:1, workers/tiles/src/routes/catalogs.ts:176 |  |
|  | servizio o API | .github/workflows/ci.yml | github.actions | .github/workflows/ci.yml, .github/workflows/release.yml, .github/workflows/android.yml, .github/workflows/ios.yml |  |
|  | servizio o API | .github/workflows/pages.yml:180, .github/workflows/web-deploy.yml:177, .github/workflows/studio-deploy.yml:9, workers/viewer/src/proxy.ts:6 | github.pages | .github/workflows/pages.yml, .github/workflows/web-deploy.yml, .github/workflows/studio-deploy.yml, workers/viewer/src/proxy.ts |  |
|  | servizio o API | Dockerfile:5, backend/geolibre_server_api/Dockerfile:1, docker-compose.yml:119 | docker-hub | Dockerfile, backend/geolibre_server_api/Dockerfile, workers/collab-node/Dockerfile, docker-compose.yml |  |
|  | servizio o API | .github/workflows/publish-packages.yml:33, .github/workflows/publish-embed.yml:33 | npm | .github/workflows/publish-packages.yml, .github/workflows/publish-embed.yml |  |
| PyPI | servizio o API | .github/workflows/publish-python.yml:112 |  | .github/workflows/publish-python.yml |  |
|  | servizio o API | apps/geolibre-desktop/src-tauri/Cargo.toml, apps/geolibre-desktop/src-tauri/Cargo.lock | crates-io | apps/geolibre-desktop/src-tauri/Cargo.toml |  |

## 9. Entry points

### route

| module | method | path | handler | at | literal | prefix_at | note | module_root |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| geolibre-server | GET | /conversion/status | backend/geolibre_server/geolibre_server/app/conversion.py::conversion_status | backend/geolibre_server/geolibre_server/app/conversion.py:678 | /status | backend/geolibre_server/geolibre_server/app/conversion.py:40 |  |  |
| geolibre-server | POST | /conversion/vector-layers | backend/geolibre_server/geolibre_server/app/conversion.py::vector_layers | backend/geolibre_server/geolibre_server/app/conversion.py:706 | /vector-layers | backend/geolibre_server/geolibre_server/app/conversion.py:40 |  |  |
| geolibre-server | POST | /conversion/vector-to-vector | backend/geolibre_server/geolibre_server/app/conversion.py::vector_to_vector | backend/geolibre_server/geolibre_server/app/conversion.py:724 | /vector-to-vector | backend/geolibre_server/geolibre_server/app/conversion.py:40 |  |  |
| geolibre-server | POST | /conversion/vector-to-geoparquet | backend/geolibre_server/geolibre_server/app/conversion.py::vector_to_geoparquet | backend/geolibre_server/geolibre_server/app/conversion.py:782 | /vector-to-geoparquet | backend/geolibre_server/geolibre_server/app/conversion.py:40 |  |  |
| geolibre-server | POST | /conversion/vector-to-flatgeobuf | backend/geolibre_server/geolibre_server/app/conversion.py::vector_to_flatgeobuf | backend/geolibre_server/geolibre_server/app/conversion.py:809 | /vector-to-flatgeobuf | backend/geolibre_server/geolibre_server/app/conversion.py:40 |  |  |
| geolibre-server | POST | /conversion/vector-to-shapefile | backend/geolibre_server/geolibre_server/app/conversion.py::vector_to_shapefile | backend/geolibre_server/geolibre_server/app/conversion.py:826 | /vector-to-shapefile | backend/geolibre_server/geolibre_server/app/conversion.py:40 |  |  |
| geolibre-server | POST | /conversion/vector-to-geopackage | backend/geolibre_server/geolibre_server/app/conversion.py::vector_to_geopackage | backend/geolibre_server/geolibre_server/app/conversion.py:843 | /vector-to-geopackage | backend/geolibre_server/geolibre_server/app/conversion.py:40 |  |  |
| geolibre-server | POST | /conversion/csv-to-geoparquet | backend/geolibre_server/geolibre_server/app/conversion.py::csv_to_geoparquet | backend/geolibre_server/geolibre_server/app/conversion.py:860 | /csv-to-geoparquet | backend/geolibre_server/geolibre_server/app/conversion.py:40 |  |  |
| geolibre-server | POST | /conversion/vector-to-pmtiles | backend/geolibre_server/geolibre_server/app/conversion.py::vector_to_pmtiles | backend/geolibre_server/geolibre_server/app/conversion.py:891 | /vector-to-pmtiles | backend/geolibre_server/geolibre_server/app/conversion.py:40 |  |  |
| geolibre-server | POST | /conversion/raster-to-cog | backend/geolibre_server/geolibre_server/app/conversion.py::raster_to_cog | backend/geolibre_server/geolibre_server/app/conversion.py:914 | /raster-to-cog | backend/geolibre_server/geolibre_server/app/conversion.py:40 |  |  |
| geolibre-server | GET | /conversion/jobs/{job_id} | backend/geolibre_server/geolibre_server/app/conversion.py::conversion_job | backend/geolibre_server/geolibre_server/app/conversion.py:936 | /jobs/{job_id} | backend/geolibre_server/geolibre_server/app/conversion.py:40 |  |  |
| geolibre-server | POST | /conversion/jobs/{job_id}/cancel | backend/geolibre_server/geolibre_server/app/conversion.py::conversion_cancel | backend/geolibre_server/geolibre_server/app/conversion.py:945 | /jobs/{job_id}/cancel | backend/geolibre_server/geolibre_server/app/conversion.py:40 |  |  |
| geolibre-server | GET | /health | backend/geolibre_server/geolibre_server/app/main.py::health | backend/geolibre_server/geolibre_server/app/main.py:166 |  |  |  |  |
| geolibre-server | POST | /shutdown | backend/geolibre_server/geolibre_server/app/main.py::shutdown | backend/geolibre_server/geolibre_server/app/main.py:171 |  |  |  |  |
| geolibre-server | GET | /token-check | backend/geolibre_server/geolibre_server/app/main.py::token_check | backend/geolibre_server/geolibre_server/app/main.py:194 |  |  |  |  |
| geolibre-server | GET | /ml/status | backend/geolibre_server/geolibre_server/app/ml.py::ml_status | backend/geolibre_server/geolibre_server/app/ml.py:293 | /status | backend/geolibre_server/geolibre_server/app/ml.py:54 |  |  |
| geolibre-server | GET | /ml/models | backend/geolibre_server/geolibre_server/app/ml.py::ml_models | backend/geolibre_server/geolibre_server/app/ml.py:360 | /models | backend/geolibre_server/geolibre_server/app/ml.py:54 |  |  |
| geolibre-server | POST | /ml/segment/automatic | backend/geolibre_server/geolibre_server/app/ml.py::segment_automatic | backend/geolibre_server/geolibre_server/app/ml.py:461 | /segment/automatic | backend/geolibre_server/geolibre_server/app/ml.py:54 |  |  |
| geolibre-server | POST | /ml/segment/predict | backend/geolibre_server/geolibre_server/app/ml.py::segment_predict | backend/geolibre_server/geolibre_server/app/ml.py:467 | /segment/predict | backend/geolibre_server/geolibre_server/app/ml.py:54 |  |  |
| geolibre-server | POST | /ml/segment/text | backend/geolibre_server/geolibre_server/app/ml.py::segment_text | backend/geolibre_server/geolibre_server/app/ml.py:473 | /segment/text | backend/geolibre_server/geolibre_server/app/ml.py:54 |  |  |
| geolibre-server | GET | /mssql/status | backend/geolibre_server/geolibre_server/app/mssql.py::mssql_status | backend/geolibre_server/geolibre_server/app/mssql.py:126 | /status | backend/geolibre_server/geolibre_server/app/mssql.py:43 |  |  |
| geolibre-server | POST | /mssql/connect | backend/geolibre_server/geolibre_server/app/mssql.py::mssql_connect | backend/geolibre_server/geolibre_server/app/mssql.py:513 | /connect | backend/geolibre_server/geolibre_server/app/mssql.py:43 |  |  |
| geolibre-server | POST | /mssql/disconnect | backend/geolibre_server/geolibre_server/app/mssql.py::mssql_disconnect | backend/geolibre_server/geolibre_server/app/mssql.py:590 | /disconnect | backend/geolibre_server/geolibre_server/app/mssql.py:43 |  |  |
| geolibre-server | POST | /mssql/tables | backend/geolibre_server/geolibre_server/app/mssql.py::mssql_tables | backend/geolibre_server/geolibre_server/app/mssql.py:764 | /tables | backend/geolibre_server/geolibre_server/app/mssql.py:43 |  |  |
| geolibre-server | POST | /mssql/read | backend/geolibre_server/geolibre_server/app/mssql.py::mssql_read | backend/geolibre_server/geolibre_server/app/mssql.py:929 | /read | backend/geolibre_server/geolibre_server/app/mssql.py:43 |  |  |
| geolibre-server | POST | /mssql/write | backend/geolibre_server/geolibre_server/app/mssql.py::mssql_write | backend/geolibre_server/geolibre_server/app/mssql.py:1005 | /write | backend/geolibre_server/geolibre_server/app/mssql.py:43 |  |  |
| geolibre-server | GET | /obia/status | backend/geolibre_server/geolibre_server/app/obia.py::obia_status | backend/geolibre_server/geolibre_server/app/obia.py:386 | /status | backend/geolibre_server/geolibre_server/app/obia.py:55 |  |  |
| geolibre-server | POST | /obia/segment | backend/geolibre_server/geolibre_server/app/obia.py::obia_segment | backend/geolibre_server/geolibre_server/app/obia.py:425 | /segment | backend/geolibre_server/geolibre_server/app/obia.py:55 |  |  |
| geolibre-server | POST | /obia/measure | backend/geolibre_server/geolibre_server/app/obia.py::obia_measure | backend/geolibre_server/geolibre_server/app/obia.py:436 | /measure | backend/geolibre_server/geolibre_server/app/obia.py:55 |  |  |
| geolibre-server | GET | /obia/jobs/{job_id}/files/{name} | backend/geolibre_server/geolibre_server/app/obia.py::obia_job_file | backend/geolibre_server/geolibre_server/app/obia.py:459 | /jobs/{job_id}/files/{name} | backend/geolibre_server/geolibre_server/app/obia.py:55 |  |  |
| geolibre-server | POST | /obia/jobs/{job_id}/cancel | backend/geolibre_server/geolibre_server/app/obia.py::obia_cancel | backend/geolibre_server/geolibre_server/app/obia.py:477 | /jobs/{job_id}/cancel | backend/geolibre_server/geolibre_server/app/obia.py:55 |  |  |
| geolibre-server | GET | /pointcloud/status | backend/geolibre_server/geolibre_server/app/pointcloud.py::pointcloud_status | backend/geolibre_server/geolibre_server/app/pointcloud.py:161 | /status | backend/geolibre_server/geolibre_server/app/pointcloud.py:44 |  |  |
| geolibre-server | POST | /pointcloud/apply-labels | backend/geolibre_server/geolibre_server/app/pointcloud.py::pointcloud_apply_labels | backend/geolibre_server/geolibre_server/app/pointcloud.py:178 | /apply-labels | backend/geolibre_server/geolibre_server/app/pointcloud.py:44 |  |  |
| geolibre-server | GET | /postgis/status | backend/geolibre_server/geolibre_server/app/postgis.py::postgis_status | backend/geolibre_server/geolibre_server/app/postgis.py:383 | /status | backend/geolibre_server/geolibre_server/app/postgis.py:48 |  |  |
| geolibre-server | POST | /postgis/tables | backend/geolibre_server/geolibre_server/app/postgis.py::postgis_tables | backend/geolibre_server/geolibre_server/app/postgis.py:409 | /tables | backend/geolibre_server/geolibre_server/app/postgis.py:48 |  |  |
| geolibre-server | POST | /postgis/read | backend/geolibre_server/geolibre_server/app/postgis.py::postgis_read | backend/geolibre_server/geolibre_server/app/postgis.py:468 | /read | backend/geolibre_server/geolibre_server/app/postgis.py:48 |  |  |
| geolibre-server | POST | /postgis/write | backend/geolibre_server/geolibre_server/app/postgis.py::postgis_write | backend/geolibre_server/geolibre_server/app/postgis.py:595 | /write | backend/geolibre_server/geolibre_server/app/postgis.py:48 |  |  |
| geolibre-server | GET | /raster/status | backend/geolibre_server/geolibre_server/app/raster.py::raster_status | backend/geolibre_server/geolibre_server/app/raster.py:179 | /status | backend/geolibre_server/geolibre_server/app/raster.py:43 |  |  |
| geolibre-server | POST | /raster/run | backend/geolibre_server/geolibre_server/app/raster.py::raster_run | backend/geolibre_server/geolibre_server/app/raster.py:203 | /run | backend/geolibre_server/geolibre_server/app/raster.py:43 |  |  |
| geolibre-server | GET | /sql/status | backend/geolibre_server/geolibre_server/app/sql.py::sql_status | backend/geolibre_server/geolibre_server/app/sql.py:39 | /status | backend/geolibre_server/geolibre_server/app/sql.py:25 |  |  |
| geolibre-server | POST | /sql/run | backend/geolibre_server/geolibre_server/app/sql.py::sql_run | backend/geolibre_server/geolibre_server/app/sql.py:55 | /run | backend/geolibre_server/geolibre_server/app/sql.py:25 |  |  |
| geolibre-server | GET | /vector/status | backend/geolibre_server/geolibre_server/app/vector.py::vector_status | backend/geolibre_server/geolibre_server/app/vector.py:78 | /status | backend/geolibre_server/geolibre_server/app/vector.py:41 |  |  |
| geolibre-server | POST | /vector/run | backend/geolibre_server/geolibre_server/app/vector.py::vector_run | backend/geolibre_server/geolibre_server/app/vector.py:94 | /run | backend/geolibre_server/geolibre_server/app/vector.py:41 |  |  |
| geolibre-server | POST | /vector/write | backend/geolibre_server/geolibre_server/app/vector.py::vector_write | backend/geolibre_server/geolibre_server/app/vector.py:533 | /write | backend/geolibre_server/geolibre_server/app/vector.py:41 |  |  |
| geolibre-server | GET | /whitebox/status | backend/geolibre_server/geolibre_server/app/whitebox.py::whitebox_status | backend/geolibre_server/geolibre_server/app/whitebox.py:1126 | /status | backend/geolibre_server/geolibre_server/app/whitebox.py:46 |  |  |
| geolibre-server | GET | /whitebox/tools | backend/geolibre_server/geolibre_server/app/whitebox.py::whitebox_tools | backend/geolibre_server/geolibre_server/app/whitebox.py:1147 | /tools | backend/geolibre_server/geolibre_server/app/whitebox.py:46 |  |  |
| geolibre-server | GET | /whitebox/tools/{tool_id} | backend/geolibre_server/geolibre_server/app/whitebox.py::whitebox_tool | backend/geolibre_server/geolibre_server/app/whitebox.py:1158 | /tools/{tool_id} | backend/geolibre_server/geolibre_server/app/whitebox.py:46 |  |  |
| geolibre-server | POST | /whitebox/run | backend/geolibre_server/geolibre_server/app/whitebox.py::whitebox_run | backend/geolibre_server/geolibre_server/app/whitebox.py:1182 | /run | backend/geolibre_server/geolibre_server/app/whitebox.py:46 |  |  |
| geolibre-server | GET | /whitebox/jobs/{job_id} | backend/geolibre_server/geolibre_server/app/whitebox.py::whitebox_job | backend/geolibre_server/geolibre_server/app/whitebox.py:1208 | /jobs/{job_id} | backend/geolibre_server/geolibre_server/app/whitebox.py:46 |  |  |
| geolibre-server | POST | /whitebox/jobs/{job_id}/cancel | backend/geolibre_server/geolibre_server/app/whitebox.py::whitebox_cancel | backend/geolibre_server/geolibre_server/app/whitebox.py:1217 | /jobs/{job_id}/cancel | backend/geolibre_server/geolibre_server/app/whitebox.py:46 |  |  |
| geolibre-server | GET | /whitebox/output | backend/geolibre_server/geolibre_server/app/whitebox.py::whitebox_output | backend/geolibre_server/geolibre_server/app/whitebox.py:1284 | /output | backend/geolibre_server/geolibre_server/app/whitebox.py:46 |  |  |
| geolibre-server-api | POST | /api/auth/verify-email/request | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::request_email_verification | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py:517 |  |  |  |  |
| geolibre-server-api | POST | /api/auth/verify-email/confirm | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::confirm_email_verification | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py:559 |  |  |  |  |
| geolibre-server-api | POST | /api/auth/password-reset/request | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::request_password_reset | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py:607 |  |  |  |  |
| geolibre-server-api | POST | /api/auth/password-reset/confirm | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::confirm_password_reset | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py:656 |  |  |  |  |
| geolibre-server-api | GET | /api/account/mfa/totp | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::get_mfa_totp_status | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py:706 |  |  |  |  |
| geolibre-server-api | POST | /api/account/mfa/totp/enroll | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::enroll_mfa_totp | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py:721 |  |  |  |  |
| geolibre-server-api | POST | /api/account/mfa/totp/confirm | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::confirm_mfa_totp | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py:777 |  |  |  |  |
| geolibre-server-api | DELETE | /api/account/mfa/totp | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::disable_mfa_totp | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py:832 |  |  |  |  |
| geolibre-server-api | GET | /api/organizations/{organization_id}/audit-log | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::list_organization_audit_log | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py:865 |  |  |  |  |
| geolibre-server-api | POST | /api/accounts | backend/geolibre_server_api/geolibre_server_api/auth.py::create_account | backend/geolibre_server_api/geolibre_server_api/auth.py:1306 |  |  |  |  |
| geolibre-server-api | POST | /api/auth/token | backend/geolibre_server_api/geolibre_server_api/auth.py::login | backend/geolibre_server_api/geolibre_server_api/auth.py:1361 |  |  |  |  |
| geolibre-server-api | POST | /api/account/password | backend/geolibre_server_api/geolibre_server_api/auth.py::change_password | backend/geolibre_server_api/geolibre_server_api/auth.py:1408 |  |  |  |  |
| geolibre-server-api | DELETE | /api/auth/token | backend/geolibre_server_api/geolibre_server_api/auth.py::revoke | backend/geolibre_server_api/geolibre_server_api/auth.py:1449 |  |  |  |  |
| geolibre-server-api | GET | /api/account | backend/geolibre_server_api/geolibre_server_api/auth.py::get_account | backend/geolibre_server_api/geolibre_server_api/auth.py:1473 |  |  |  |  |
| geolibre-server-api | PATCH | /api/account | backend/geolibre_server_api/geolibre_server_api/auth.py::patch_account | backend/geolibre_server_api/geolibre_server_api/auth.py:1479 |  |  |  |  |
| geolibre-server-api | GET | /api/users/me | backend/geolibre_server_api/geolibre_server_api/auth.py::get_current_user | backend/geolibre_server_api/geolibre_server_api/auth.py:1508 |  |  |  |  |
| geolibre-server-api | GET | /api/auth/sessions | backend/geolibre_server_api/geolibre_server_api/auth.py::list_auth_sessions | backend/geolibre_server_api/geolibre_server_api/auth.py:1520 |  |  |  |  |
| geolibre-server-api | DELETE | /api/auth/sessions/{session_id} | backend/geolibre_server_api/geolibre_server_api/auth.py::revoke_auth_session | backend/geolibre_server_api/geolibre_server_api/auth.py:1616 |  |  |  |  |
| geolibre-server-api | POST | /api/auth/sessions/revoke-others | backend/geolibre_server_api/geolibre_server_api/auth.py::revoke_other_auth_sessions | backend/geolibre_server_api/geolibre_server_api/auth.py:1654 |  |  |  |  |
| geolibre-server-api | GET | /oauth/authorize | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_authorize | backend/geolibre_server_api/geolibre_server_api/auth.py:1883 |  |  |  |  |
| geolibre-server-api | POST | /oauth/authorize | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_authorize_post | backend/geolibre_server_api/geolibre_server_api/auth.py:2232 |  |  |  |  |
| geolibre-server-api | GET | /oauth/sso/callback | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_sso_callback | backend/geolibre_server_api/geolibre_server_api/auth.py:2364 |  |  |  |  |
| geolibre-server-api | POST | /oauth/token | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_token | backend/geolibre_server_api/geolibre_server_api/auth.py:2652 |  |  |  |  |
| geolibre-server-api | POST | /oauth/revoke | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_revoke | backend/geolibre_server_api/geolibre_server_api/auth.py:2685 |  |  |  |  |
| geolibre-server-api | POST | /api/collab/identity-token | backend/geolibre_server_api/geolibre_server_api/collab_identity.py::mint_collab_identity_token | backend/geolibre_server_api/geolibre_server_api/collab_identity.py:107 |  |  |  |  |
| geolibre-server-api | GET | /api/organizations/{organization_id}/security-policy | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::get_security_policy | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:251 |  |  |  |  |
| geolibre-server-api | PUT | /api/organizations/{organization_id}/security-policy | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::put_security_policy | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:264 |  |  |  |  |
| geolibre-server-api | GET | /api/organizations/{organization_id}/identity-provider | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::get_identity_provider | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:319 |  |  |  |  |
| geolibre-server-api | PUT | /api/organizations/{organization_id}/identity-provider | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::put_identity_provider | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:334 |  |  |  |  |
| geolibre-server-api | DELETE | /api/organizations/{organization_id}/identity-provider | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::delete_identity_provider | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:484 |  |  |  |  |
| geolibre-server-api | POST | /api/organizations/{organization_id}/scim-tokens | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::create_scim_token | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:518 |  |  |  |  |
| geolibre-server-api | GET | /api/organizations/{organization_id}/scim-tokens | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::list_scim_tokens | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:557 |  |  |  |  |
| geolibre-server-api | DELETE | /api/organizations/{organization_id}/scim-tokens/{token_id} | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::revoke_scim_token | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:574 |  |  |  |  |
| geolibre-server-api | GET | /health | backend/geolibre_server_api/geolibre_server_api/main.py::health | backend/geolibre_server_api/geolibre_server_api/main.py:1149 |  |  |  |  |
| geolibre-server-api | POST | /api/organizations | backend/geolibre_server_api/geolibre_server_api/main.py::create_organization | backend/geolibre_server_api/geolibre_server_api/main.py:2064 |  |  |  |  |
| geolibre-server-api | GET | /api/organizations/mine | backend/geolibre_server_api/geolibre_server_api/main.py::list_my_organizations | backend/geolibre_server_api/geolibre_server_api/main.py:2105 |  |  |  |  |
| geolibre-server-api | GET | /api/organizations/{organization_id} | backend/geolibre_server_api/geolibre_server_api/main.py::get_organization | backend/geolibre_server_api/geolibre_server_api/main.py:2121 |  |  |  |  |
| geolibre-server-api | PATCH | /api/organizations/{organization_id} | backend/geolibre_server_api/geolibre_server_api/main.py::patch_organization | backend/geolibre_server_api/geolibre_server_api/main.py:2138 |  |  |  |  |
| geolibre-server-api | DELETE | /api/organizations/{organization_id} | backend/geolibre_server_api/geolibre_server_api/main.py::delete_organization | backend/geolibre_server_api/geolibre_server_api/main.py:2168 |  |  |  |  |
| geolibre-server-api | GET | /api/organizations/{organization_id}/members | backend/geolibre_server_api/geolibre_server_api/main.py::list_organization_members | backend/geolibre_server_api/geolibre_server_api/main.py:2208 |  |  |  |  |
| geolibre-server-api | PUT | /api/organizations/{organization_id}/members | backend/geolibre_server_api/geolibre_server_api/main.py::put_organization_member | backend/geolibre_server_api/geolibre_server_api/main.py:2229 |  |  |  |  |
| geolibre-server-api | DELETE | /api/organizations/{organization_id}/members/{username} | backend/geolibre_server_api/geolibre_server_api/main.py::delete_organization_member | backend/geolibre_server_api/geolibre_server_api/main.py:2280 |  |  |  |  |
| geolibre-server-api | POST | /api/organizations/{organization_id}/invitations | backend/geolibre_server_api/geolibre_server_api/main.py::create_organization_invitation | backend/geolibre_server_api/geolibre_server_api/main.py:2312 |  |  |  |  |
| geolibre-server-api | GET | /api/organizations/{organization_id}/invitations | backend/geolibre_server_api/geolibre_server_api/main.py::list_organization_invitations | backend/geolibre_server_api/geolibre_server_api/main.py:2357 |  |  |  |  |
| geolibre-server-api | POST | /api/organizations/invitations/{token}/accept | backend/geolibre_server_api/geolibre_server_api/main.py::accept_organization_invitation | backend/geolibre_server_api/geolibre_server_api/main.py:2397 |  |  |  |  |
| geolibre-server-api | GET | /api/organizations/{organization_id}/projects | backend/geolibre_server_api/geolibre_server_api/main.py::list_organization_projects | backend/geolibre_server_api/geolibre_server_api/main.py:2432 |  |  |  |  |
| geolibre-server-api | POST | /api/groups | backend/geolibre_server_api/geolibre_server_api/main.py::create_group | backend/geolibre_server_api/geolibre_server_api/main.py:2482 |  |  |  |  |
| geolibre-server-api | GET | /api/groups/mine | backend/geolibre_server_api/geolibre_server_api/main.py::list_my_groups | backend/geolibre_server_api/geolibre_server_api/main.py:2517 |  |  |  |  |
| geolibre-server-api | GET | /api/groups/{group_id} | backend/geolibre_server_api/geolibre_server_api/main.py::get_group | backend/geolibre_server_api/geolibre_server_api/main.py:2533 |  |  |  |  |
| geolibre-server-api | PATCH | /api/groups/{group_id} | backend/geolibre_server_api/geolibre_server_api/main.py::patch_group | backend/geolibre_server_api/geolibre_server_api/main.py:2558 |  |  |  |  |
| geolibre-server-api | DELETE | /api/groups/{group_id} | backend/geolibre_server_api/geolibre_server_api/main.py::delete_group | backend/geolibre_server_api/geolibre_server_api/main.py:2577 |  |  |  |  |
| geolibre-server-api | GET | /api/groups/{group_id}/members | backend/geolibre_server_api/geolibre_server_api/main.py::list_group_members | backend/geolibre_server_api/geolibre_server_api/main.py:2590 |  |  |  |  |
| geolibre-server-api | PUT | /api/groups/{group_id}/members | backend/geolibre_server_api/geolibre_server_api/main.py::put_group_member | backend/geolibre_server_api/geolibre_server_api/main.py:2611 |  |  |  |  |
| geolibre-server-api | DELETE | /api/groups/{group_id}/members/{username} | backend/geolibre_server_api/geolibre_server_api/main.py::delete_group_member | backend/geolibre_server_api/geolibre_server_api/main.py:2682 |  |  |  |  |
| geolibre-server-api | POST | /api/groups/{group_id}/invitations | backend/geolibre_server_api/geolibre_server_api/main.py::create_group_invitation | backend/geolibre_server_api/geolibre_server_api/main.py:2709 |  |  |  |  |
| geolibre-server-api | GET | /api/groups/{group_id}/invitations | backend/geolibre_server_api/geolibre_server_api/main.py::list_group_invitations | backend/geolibre_server_api/geolibre_server_api/main.py:2759 |  |  |  |  |
| geolibre-server-api | DELETE | /api/groups/{group_id}/invitations/{invitation_id} | backend/geolibre_server_api/geolibre_server_api/main.py::revoke_group_invitation | backend/geolibre_server_api/geolibre_server_api/main.py:2776 |  |  |  |  |
| geolibre-server-api | POST | /api/groups/invitations/{token}/accept | backend/geolibre_server_api/geolibre_server_api/main.py::accept_group_invitation | backend/geolibre_server_api/geolibre_server_api/main.py:2792 |  |  |  |  |
| geolibre-server-api | POST | /api/groups/{group_id}/join | backend/geolibre_server_api/geolibre_server_api/main.py::join_group | backend/geolibre_server_api/geolibre_server_api/main.py:2836 |  |  |  |  |
| geolibre-server-api | POST | /api/groups/{group_id}/members/{username}/decide | backend/geolibre_server_api/geolibre_server_api/main.py::decide_group_join_request | backend/geolibre_server_api/geolibre_server_api/main.py:2872 |  |  |  |  |
| geolibre-server-api | GET | /api/groups/{group_id}/projects | backend/geolibre_server_api/geolibre_server_api/main.py::list_group_projects | backend/geolibre_server_api/geolibre_server_api/main.py:2893 |  |  |  |  |
| geolibre-server-api | DELETE | /api/groups/{group_id}/projects/{project_id} | backend/geolibre_server_api/geolibre_server_api/main.py::moderate_group_project | backend/geolibre_server_api/geolibre_server_api/main.py:2924 |  |  |  |  |
| geolibre-server-api | PUT | /api/groups/{group_id}/thumbnail | backend/geolibre_server_api/geolibre_server_api/main.py::put_group_thumbnail | backend/geolibre_server_api/geolibre_server_api/main.py:2939 |  |  |  |  |
| geolibre-server-api | GET | /api/groups/{group_id}/thumbnail | backend/geolibre_server_api/geolibre_server_api/main.py::get_group_thumbnail | backend/geolibre_server_api/geolibre_server_api/main.py:2973 |  |  |  |  |
| geolibre-server-api | DELETE | /api/groups/{group_id}/thumbnail | backend/geolibre_server_api/geolibre_server_api/main.py::delete_group_thumbnail | backend/geolibre_server_api/geolibre_server_api/main.py:3004 |  |  |  |  |
| geolibre-server-api | GET | /api/users/{username}/projects | backend/geolibre_server_api/geolibre_server_api/main.py::get_user_projects | backend/geolibre_server_api/geolibre_server_api/main.py:3016 |  |  |  |  |
| geolibre-server-api | POST | /api/projects | backend/geolibre_server_api/geolibre_server_api/main.py::post_project | backend/geolibre_server_api/geolibre_server_api/main.py:3057 |  |  |  |  |
| geolibre-server-api | GET | /api/shares | backend/geolibre_server_api/geolibre_server_api/main.py::list_shares | backend/geolibre_server_api/geolibre_server_api/main.py:3108 |  |  |  |  |
| geolibre-server-api | DELETE | /api/shares/{share_id} | backend/geolibre_server_api/geolibre_server_api/main.py::revoke_share | backend/geolibre_server_api/geolibre_server_api/main.py:3160 |  |  |  |  |
| geolibre-server-api | GET | /api/projects | backend/geolibre_server_api/geolibre_server_api/main.py::list_projects | backend/geolibre_server_api/geolibre_server_api/main.py:3191 |  |  |  |  |
| geolibre-server-api | GET | /api/projects/{project_id} | backend/geolibre_server_api/geolibre_server_api/main.py::get_project | backend/geolibre_server_api/geolibre_server_api/main.py:3324 |  |  |  |  |
| geolibre-server-api | GET | /api/projects/{project_id}/activity | backend/geolibre_server_api/geolibre_server_api/main.py::get_project_activity | backend/geolibre_server_api/geolibre_server_api/main.py:3338 |  |  |  |  |
| geolibre-server-api | DELETE | /api/projects/{project_id}/activity | backend/geolibre_server_api/geolibre_server_api/main.py::delete_project_activity | backend/geolibre_server_api/geolibre_server_api/main.py:3354 |  |  |  |  |
| geolibre-server-api | PATCH | /api/projects/{project_id} | backend/geolibre_server_api/geolibre_server_api/main.py::patch_project | backend/geolibre_server_api/geolibre_server_api/main.py:3366 |  |  |  |  |
| geolibre-server-api | PUT | /api/projects/{project_id}/content | backend/geolibre_server_api/geolibre_server_api/main.py::update_content | backend/geolibre_server_api/geolibre_server_api/main.py:3470 |  |  |  |  |
| geolibre-server-api | DELETE | /api/projects/{project_id} | backend/geolibre_server_api/geolibre_server_api/main.py::delete_project_route | backend/geolibre_server_api/geolibre_server_api/main.py:3545 |  |  |  |  |
| geolibre-server-api | POST | /api/projects/{project_id}/forks | backend/geolibre_server_api/geolibre_server_api/main.py::fork_project | backend/geolibre_server_api/geolibre_server_api/main.py:3559 |  |  |  |  |
| geolibre-server-api | POST | /api/projects/{project_id}/transfers | backend/geolibre_server_api/geolibre_server_api/main.py::create_project_transfer | backend/geolibre_server_api/geolibre_server_api/main.py:3606 |  |  |  |  |
| geolibre-server-api | GET | /api/transfers/incoming | backend/geolibre_server_api/geolibre_server_api/main.py::list_incoming_transfers | backend/geolibre_server_api/geolibre_server_api/main.py:3717 |  |  |  |  |
| geolibre-server-api | GET | /api/transfers/outgoing | backend/geolibre_server_api/geolibre_server_api/main.py::list_outgoing_transfers | backend/geolibre_server_api/geolibre_server_api/main.py:3750 |  |  |  |  |
| geolibre-server-api | POST | /api/transfers/{transfer_id}/accept | backend/geolibre_server_api/geolibre_server_api/main.py::accept_project_transfer | backend/geolibre_server_api/geolibre_server_api/main.py:3783 |  |  |  |  |
| geolibre-server-api | POST | /api/transfers/{transfer_id}/decline | backend/geolibre_server_api/geolibre_server_api/main.py::decline_project_transfer | backend/geolibre_server_api/geolibre_server_api/main.py:3845 |  |  |  |  |
| geolibre-server-api | DELETE | /api/transfers/{transfer_id} | backend/geolibre_server_api/geolibre_server_api/main.py::cancel_project_transfer | backend/geolibre_server_api/geolibre_server_api/main.py:3866 |  |  |  |  |
| geolibre-server-api | GET | /api/projects/{project_id}/versions | backend/geolibre_server_api/geolibre_server_api/main.py::list_versions | backend/geolibre_server_api/geolibre_server_api/main.py:3924 |  |  |  |  |
| geolibre-server-api | GET | /api/projects/{project_id}/versions/{number} | backend/geolibre_server_api/geolibre_server_api/main.py::get_version | backend/geolibre_server_api/geolibre_server_api/main.py:3948 |  |  |  |  |
| geolibre-server-api | PUT | /api/projects/{project_id}/thumbnail | backend/geolibre_server_api/geolibre_server_api/main.py::put_thumbnail | backend/geolibre_server_api/geolibre_server_api/main.py:3971 |  |  |  |  |
| geolibre-server-api | GET | /api/projects/{project_id}/thumbnail | backend/geolibre_server_api/geolibre_server_api/main.py::get_thumbnail | backend/geolibre_server_api/geolibre_server_api/main.py:4013 |  |  |  |  |
| geolibre-server-api | DELETE | /api/projects/{project_id}/thumbnail | backend/geolibre_server_api/geolibre_server_api/main.py::delete_thumbnail | backend/geolibre_server_api/geolibre_server_api/main.py:4034 |  |  |  |  |
| geolibre-server-api | GET | /org/{organization_slug}/{slug}.geolibre.json | backend/geolibre_server_api/geolibre_server_api/main.py::latest_organization_raw | backend/geolibre_server_api/geolibre_server_api/main.py:4047 |  |  |  |  |
| geolibre-server-api | GET | /org/{organization_slug}/{slug} | backend/geolibre_server_api/geolibre_server_api/main.py::organization_project_page | backend/geolibre_server_api/geolibre_server_api/main.py:4085 |  |  |  |  |
| geolibre-server-api | GET | /{username}/{slug}.geolibre.json | backend/geolibre_server_api/geolibre_server_api/main.py::latest_raw | backend/geolibre_server_api/geolibre_server_api/main.py:4115 |  |  |  |  |
| geolibre-server-api | POST | /org/{organization_slug}/{slug}/access | backend/geolibre_server_api/geolibre_server_api/main.py::organization_share_access | backend/geolibre_server_api/geolibre_server_api/main.py:4226 |  |  |  |  |
| geolibre-server-api | POST | /{username}/{slug}/access | backend/geolibre_server_api/geolibre_server_api/main.py::share_access | backend/geolibre_server_api/geolibre_server_api/main.py:4243 |  |  |  |  |
| geolibre-server-api | GET | /{username}/{slug} | backend/geolibre_server_api/geolibre_server_api/main.py::project_page | backend/geolibre_server_api/geolibre_server_api/main.py:4264 |  |  |  |  |
| geolibre-server-api | GET | /scim/v2/{organization_id}/ServiceProviderConfig | backend/geolibre_server_api/geolibre_server_api/scim.py::service_provider_config | backend/geolibre_server_api/geolibre_server_api/scim.py:788 | /ServiceProviderConfig |  |  |  |
| geolibre-server-api | GET | /scim/v2/{organization_id}/ResourceTypes | backend/geolibre_server_api/geolibre_server_api/scim.py::resource_types | backend/geolibre_server_api/geolibre_server_api/scim.py:813 | /ResourceTypes |  |  |  |
| geolibre-server-api | GET | /scim/v2/{organization_id}/Schemas | backend/geolibre_server_api/geolibre_server_api/scim.py::schemas | backend/geolibre_server_api/geolibre_server_api/scim.py:831 | /Schemas |  |  |  |
| geolibre-server-api | GET | /scim/v2/{organization_id}/Users | backend/geolibre_server_api/geolibre_server_api/scim.py::list_users | backend/geolibre_server_api/geolibre_server_api/scim.py:848 | /Users |  |  |  |
| geolibre-server-api | POST | /scim/v2/{organization_id}/Users | backend/geolibre_server_api/geolibre_server_api/scim.py::create_user | backend/geolibre_server_api/geolibre_server_api/scim.py:870 | /Users |  |  |  |
| geolibre-server-api | GET | /scim/v2/{organization_id}/Users/{user_id} | backend/geolibre_server_api/geolibre_server_api/scim.py::get_user | backend/geolibre_server_api/geolibre_server_api/scim.py:944 | /Users/{user_id} |  |  |  |
| geolibre-server-api | PUT | /scim/v2/{organization_id}/Users/{user_id} | backend/geolibre_server_api/geolibre_server_api/scim.py::replace_user | backend/geolibre_server_api/geolibre_server_api/scim.py:953 | /Users/{user_id} |  |  |  |
| geolibre-server-api | PATCH | /scim/v2/{organization_id}/Users/{user_id} | backend/geolibre_server_api/geolibre_server_api/scim.py::patch_user | backend/geolibre_server_api/geolibre_server_api/scim.py:969 | /Users/{user_id} |  |  |  |
| geolibre-server-api | DELETE | /scim/v2/{organization_id}/Users/{user_id} | backend/geolibre_server_api/geolibre_server_api/scim.py::delete_user | backend/geolibre_server_api/geolibre_server_api/scim.py:1005 | /Users/{user_id} |  |  |  |
| geolibre-server-api | GET | /scim/v2/{organization_id}/Groups | backend/geolibre_server_api/geolibre_server_api/scim.py::list_groups | backend/geolibre_server_api/geolibre_server_api/scim.py:1024 | /Groups |  |  |  |
| geolibre-server-api | POST | /scim/v2/{organization_id}/Groups | backend/geolibre_server_api/geolibre_server_api/scim.py::create_group | backend/geolibre_server_api/geolibre_server_api/scim.py:1064 | /Groups |  |  |  |
| geolibre-server-api | GET | /scim/v2/{organization_id}/Groups/{group_id} | backend/geolibre_server_api/geolibre_server_api/scim.py::get_group | backend/geolibre_server_api/geolibre_server_api/scim.py:1112 | /Groups/{group_id} |  |  |  |
| geolibre-server-api | PUT | /scim/v2/{organization_id}/Groups/{group_id} | backend/geolibre_server_api/geolibre_server_api/scim.py::replace_group | backend/geolibre_server_api/geolibre_server_api/scim.py:1122 | /Groups/{group_id} |  |  |  |
| geolibre-server-api | PATCH | /scim/v2/{organization_id}/Groups/{group_id} | backend/geolibre_server_api/geolibre_server_api/scim.py::patch_group | backend/geolibre_server_api/geolibre_server_api/scim.py:1142 | /Groups/{group_id} |  |  |  |
| geolibre-server-api | DELETE | /scim/v2/{organization_id}/Groups/{group_id} | backend/geolibre_server_api/geolibre_server_api/scim.py::delete_group | backend/geolibre_server_api/geolibre_server_api/scim.py:1196 | /Groups/{group_id} |  |  |  |
| geolibre-server-api | GET | /.well-known/oauth-authorization-server | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_metadata | backend/geolibre_server_api/geolibre_server_api/auth.py:2746 | /.well-known/oauth-authorization-server |  |  |  |
| geolibre-ai-proxy-worker | GET | /health | workers/ai-proxy/src/index.ts::handler | workers/ai-proxy/src/index.ts:821 | /health |  |  |  |
| geolibre-ai-proxy-worker | POST | /v1/chat/completions | workers/ai-proxy/src/index.ts::handler | workers/ai-proxy/src/index.ts:836 | /v1/chat/completions |  |  |  |
| geolibre-ai-proxy-worker | POST | /search | workers/ai-proxy/src/index.ts::handler | workers/ai-proxy/src/index.ts:837 | /search |  |  |  |
| geolibre-ai-proxy-worker | POST | /tavily | workers/ai-proxy/src/index.ts::handler | workers/ai-proxy/src/index.ts:838 | /tavily |  |  |  |
| geolibre-ai-proxy-worker | POST | /parallel | workers/ai-proxy/src/index.ts::handler | workers/ai-proxy/src/index.ts:839 | /parallel |  |  |  |
| geolibre-ai-proxy-worker | POST | /systemone | workers/ai-proxy/src/index.ts::handler | workers/ai-proxy/src/index.ts:840 | /systemone |  |  |  |
| geolibre-collab-worker | GET | / | workers/collab/src/index.ts | workers/collab/src/index.ts:138 | "/" |  |  |  |
| geolibre-collab-worker | GET | /health | workers/collab/src/index.ts | workers/collab/src/index.ts:138 | /health |  |  |  |
| geolibre-collab-worker | POST | /sessions | workers/collab/src/index.ts | workers/collab/src/index.ts:63 | /sessions |  |  |  |
| geolibre-collab-worker | WS | /sessions/{sessionId}/ws | workers/collab/src/session.ts::CollabSession | workers/collab/src/index.ts:118 | \/sessions\/([^/]+)\/ws |  |  |  |
| geolibre-collab-worker | GET | /sessions/{sessionId}/log | workers/collab/src/session.ts::CollabSession | workers/collab/src/index.ts:129 | \/sessions\/([^/]+)\/log |  |  |  |
| geolibre-collab-worker | DELETE | /sessions/{sessionId}/log | workers/collab/src/session.ts::CollabSession | workers/collab/src/index.ts:129 | \/sessions\/([^/]+)\/log |  |  |  |
| geolibre-collab-worker | POST | /init | workers/collab/src/session.ts::CollabSession | workers/collab/src/session.ts:467 | /init |  | Durable Object internal route |  |
| geolibre-collab-node | GET | / | workers/collab-node/src/server.ts::createRelay | workers/collab-node/src/server.ts:963 | "/" |  |  |  |
| geolibre-collab-node | GET | /health | workers/collab-node/src/server.ts::createRelay | workers/collab-node/src/server.ts:963 | /health |  |  |  |
| geolibre-collab-node | POST | /sessions | workers/collab-node/src/server.ts::createRelay | workers/collab-node/src/server.ts:967 | /sessions |  |  |  |
| geolibre-collab-node | GET | /sessions/{sessionId}/log | workers/collab-node/src/server.ts::createRelay | workers/collab-node/src/server.ts:1069 | \/sessions\/([^/]+)\/log |  |  |  |
| geolibre-collab-node | DELETE | /sessions/{sessionId}/log | workers/collab-node/src/server.ts::createRelay | workers/collab-node/src/server.ts:1069 | \/sessions\/([^/]+)\/log |  |  |  |
| geolibre-collab-node | WS | /sessions/{sessionId}/ws | workers/collab-node/src/server.ts::createRelay | workers/collab-node/src/server.ts:1095 | \/sessions\/([^/]+)\/ws |  |  |  |
| geolibre-tiles-worker | GET | / | workers/tiles/src/index.ts::tilesWorker | workers/tiles/src/index.ts:158 | url.pathname === "/" |  |  |  |
| geolibre-tiles-worker | POST | /overpass | workers/tiles/src/routes/overpass.ts::OVERPASS_PATH | workers/tiles/src/routes/overpass.ts:6 | /overpass |  |  |  |
| geolibre-tiles-worker | GET | /earthdata/download | workers/tiles/src/earthdata.ts::EARTHDATA_DOWNLOAD_PATH | workers/tiles/src/earthdata.ts:2 | /earthdata/download |  |  |  |
| geolibre-tiles-worker | GET | /pmtiles/{name}.pmtiles | workers/tiles/src/routes/pmtiles.ts::PMTILES_PATH | workers/tiles/src/routes/pmtiles.ts:4 | \/pmtiles\/ |  |  |  |
| geolibre-tiles-worker | GET | /opm/{body}/{z}/{x}/{y}.png | workers/tiles/src/index.ts::TILE_PATH | workers/tiles/src/index.ts:36 | \/opm\/ |  |  |  |
| geolibre-tiles-worker | GET | /odp/tiles/{uuid}/{z}/{x}/{y}.pbf | workers/tiles/src/odp.ts::odpUpstream | workers/tiles/src/odp.ts:14 | \/odp\/tiles\/ |  |  |  |
| geolibre-tiles-worker | GET | /odp/features/{collection}/items | workers/tiles/src/odp.ts::odpUpstream | workers/tiles/src/odp.ts:16 | \/odp\/features\/ |  |  |  |
| geolibre-tiles-worker | GET | /oam/meta | workers/tiles/src/routes/catalogs.ts::handleOamMeta | workers/tiles/src/routes/catalogs.ts:5 | /oam/meta |  |  |  |
| geolibre-tiles-worker | GET | /ckan/search | workers/tiles/src/routes/catalogs.ts::handleCkanSearch | workers/tiles/src/routes/catalogs.ts:19 | /ckan/search |  |  |  |
| geolibre-tiles-worker | GET | /source-coop/* | workers/tiles/src/routes/catalogs.ts::handleSourceCoop | workers/tiles/src/routes/catalogs.ts:22 | /source-coop/ |  |  |  |
| geolibre-tiles-worker | GET | /github-raw | workers/tiles/src/routes/catalogs.ts::handleGithubRaw | workers/tiles/src/routes/catalogs.ts:29 | /github-raw |  |  |  |
| geolibre-tiles-worker | GET | /cctv/catalog/{provider}.json | workers/tiles/src/routes/cctv.ts::CCTV_CATALOG_PATH | workers/tiles/src/routes/cctv.ts:37 | /cctv/catalog/ |  |  |  |
| geolibre-tiles-worker | GET | /cctv/calgary/{id}.jpg | workers/tiles/src/routes/cctv.ts::CALGARY_CCTV_PATH | workers/tiles/src/routes/cctv.ts:19 | \/cctv\/calgary\/ |  |  |  |
| geolibre-tiles-worker | GET | /cctv/austin/{id}.jpg | workers/tiles/src/routes/cctv.ts::AUSTIN_CCTV_PATH | workers/tiles/src/routes/cctv.ts:20 | \/cctv\/austin\/ |  |  |  |
| geolibre-tiles-worker | GET | /cctv/ontario/{id} | workers/tiles/src/routes/cctv.ts::ONTARIO_CCTV_PATH | workers/tiles/src/routes/cctv.ts:21 | \/cctv\/ontario\/ |  |  |  |
| geolibre-tiles-worker | GET | /cctv/nsw/{id} | workers/tiles/src/routes/cctv.ts::NSW_CCTV_PATH | workers/tiles/src/routes/cctv.ts:22 | \/cctv\/nsw\/ |  |  |  |
| geolibre-tiles-worker | GET | /cctv/caltrans/{district}/{id}.jpg | workers/tiles/src/routes/cctv.ts::CALTRANS_CCTV_PATH | workers/tiles/src/routes/cctv.ts:23 | \/cctv\/caltrans\/ |  |  |  |
| geolibre-tiles-worker | GET | /celestrak/{group} | workers/tiles/src/routes/live-feeds.ts::CELESTRAK_PATH | workers/tiles/src/routes/live-feeds.ts:11 | \/celestrak\/ |  |  |  |
| geolibre-tiles-worker | GET | /launch-library/recent | workers/tiles/src/routes/live-feeds.ts::handleLaunchLibrary | workers/tiles/src/routes/live-feeds.ts:16 | /launch-library/recent |  |  |  |
| geolibre-tiles-worker | GET | /opensky/states | workers/tiles/src/routes/live-feeds.ts::OPEN_SKY_PATH | workers/tiles/src/routes/live-feeds.ts:20 | /opensky/states |  |  |  |
| geolibre-tiles-worker | GET | /adsb-lol/military | workers/tiles/src/routes/live-feeds.ts::ADSB_LOL_MILITARY_PATH | workers/tiles/src/routes/live-feeds.ts:21 | /adsb-lol/military |  |  |  |
| geolibre-tiles-worker | GET | /adsbdb/aircraft/{hex} | workers/tiles/src/routes/live-feeds.ts::ADSBDB_AIRCRAFT_PATH | workers/tiles/src/routes/live-feeds.ts:22 | \/adsbdb\/aircraft\/ |  |  |  |
| geolibre-tiles-worker | GET | /transit/vehicles/{agency} | workers/tiles/src/routes/live-feeds.ts::TRANSIT_PATH | workers/tiles/src/routes/live-feeds.ts:27 | \/transit\/vehicles\/ |  |  |  |
| geolibre-tiles-worker | GET | /firms/viirs/{region} | workers/tiles/src/routes/live-feeds.ts::FIRMS_PATH | workers/tiles/src/routes/live-feeds.ts:32 | \/firms\/viirs\/ |  |  |  |
| geolibre-viewer-worker | GET | /* | workers/viewer/src/proxy.ts::proxyViewerRequest | workers/viewer/src/proxy.ts:96 | sanitizeViewerPath |  |  |  |
| geolibre@. | GET | /geolibre/app/* | python/src/geolibre/_extension.py::load_jupyter_server_extension | python/src/geolibre/_extension.py:82 | APP_ROUTE |  |  | python |
| docker | GET | /healthz | docker/nginx.conf | docker/nginx.conf:52 | location = /healthz |  |  |  |
| docker | ANY | /sidecar/* | docker/nginx.conf | docker/nginx.conf:80 | location ^~ /sidecar/ { |  |  |  |
| docker | ANY | /ai/* | docker/entrypoint.sh | docker/entrypoint.sh:117 | location ^~ /ai/ |  |  |  |
| docker | GET | /deployment.json | docker/nginx.conf | docker/nginx.conf:243 | location = /deployment.json |  |  |  |
| docker | GET | /geolibre-runtime-config.js | docker/nginx.conf | docker/nginx.conf:235 | location = /geolibre-runtime-config.js |  |  |  |
| docker | GET | /jupyterlite/* | docker/nginx.conf | docker/nginx.conf:123 | location ^~ /jupyterlite/ |  |  |  |
| docker | GET | / | docker/nginx.conf | docker/nginx.conf:154 | location / { |  |  |  |

### ipc

| name | kind | module | module_root | handler | at |
| --- | --- | --- | --- | --- | --- |
| cancel_arcgis_request | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/arcgis_http.rs::cancel_arcgis_request | apps/geolibre-desktop/src-tauri/src/arcgis_http.rs:128 |
| fetch_arcgis_response | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/arcgis_http.rs::fetch_arcgis_response | apps/geolibre-desktop/src-tauri/src/arcgis_http.rs:318 |
| aws_list_profiles | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/aws_credentials.rs::aws_list_profiles | apps/geolibre-desktop/src-tauri/src/aws_credentials.rs:866 |
| aws_resolve_credentials | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/aws_credentials.rs::aws_resolve_credentials | apps/geolibre-desktop/src-tauri/src/aws_credentials.rs:932 |
| aws_sso_login_start | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/aws_credentials.rs::aws_sso_login_start | apps/geolibre-desktop/src-tauri/src/aws_credentials.rs:1090 |
| aws_sso_login_poll | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/aws_credentials.rs::aws_sso_login_poll | apps/geolibre-desktop/src-tauri/src/aws_credentials.rs:1110 |
| chatgpt_status | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs::chatgpt_status | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs:1315 |
| chatgpt_sign_in_start | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs::chatgpt_sign_in_start | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs:1328 |
| chatgpt_sign_in_poll | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs::chatgpt_sign_in_poll | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs:1421 |
| chatgpt_sign_in_cancel | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs::chatgpt_sign_in_cancel | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs:1448 |
| chatgpt_sign_out | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs::chatgpt_sign_out | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs:1456 |
| chatgpt_request | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs::chatgpt_request | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs:1508 |
| chatgpt_request_cancel | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs::chatgpt_request_cancel | apps/geolibre-desktop/src-tauri/src/chatgpt_auth.rs:1613 |
| read_admin_profile | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/deployment.rs::read_admin_profile | apps/geolibre-desktop/src-tauri/src/deployment.rs:35 |
| is_machine_deployment_policy | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/deployment.rs::is_machine_deployment_policy | apps/geolibre-desktop/src-tauri/src/deployment.rs:80 |
| read_deployment_policy | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/deployment.rs::read_deployment_policy | apps/geolibre-desktop/src-tauri/src/deployment.rs:90 |
| read_allowed_file | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/deployment.rs::read_allowed_file | apps/geolibre-desktop/src-tauri/src/deployment.rs:115 |
| check_desktop_update | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/desktop_updater.rs::check_desktop_update | apps/geolibre-desktop/src-tauri/src/desktop_updater.rs:222 |
| install_desktop_update | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/desktop_updater.rs::install_desktop_update | apps/geolibre-desktop/src-tauri/src/desktop_updater.rs:251 |
| start_earth_engine_oauth | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/earth_engine_oauth.rs::start_earth_engine_oauth | apps/geolibre-desktop/src-tauri/src/earth_engine_oauth.rs:94 |
| poll_earth_engine_oauth | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/earth_engine_oauth.rs::poll_earth_engine_oauth | apps/geolibre-desktop/src-tauri/src/earth_engine_oauth.rs:133 |
| fetch_url_bytes | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/guarded_http.rs::fetch_url_bytes | apps/geolibre-desktop/src-tauri/src/guarded_http.rs:446 |
| fetch_url_response | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/guarded_http.rs::fetch_url_response | apps/geolibre-desktop/src-tauri/src/guarded_http.rs:473 |
| resolve_url_redirect | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/guarded_http.rs::resolve_url_redirect | apps/geolibre-desktop/src-tauri/src/guarded_http.rs:583 |
| pick_image_paths | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/image_scope.rs::pick_image_paths | apps/geolibre-desktop/src-tauri/src/image_scope.rs:75 |
| read_selected_image | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/image_scope.rs::read_selected_image | apps/geolibre-desktop/src-tauri/src/image_scope.rs:112 |
| start_jupyter_server | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/jupyter.rs::start_jupyter_server | apps/geolibre-desktop/src-tauri/src/jupyter.rs:87 |
| stop_jupyter_server | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/jupyter.rs::stop_jupyter_server | apps/geolibre-desktop/src-tauri/src/jupyter.rs:95 |
| start_jupyter_server | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/jupyter.rs::start_jupyter_server | apps/geolibre-desktop/src-tauri/src/jupyter.rs:101 |
| stop_jupyter_server | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/jupyter.rs::stop_jupyter_server | apps/geolibre-desktop/src-tauri/src/jupyter.rs:311 |
| live_relay_set_access | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::live_relay_set_access | apps/geolibre-desktop/src-tauri/src/lib.rs:27 |
| live_relay_subscribe | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::live_relay_subscribe | apps/geolibre-desktop/src-tauri/src/lib.rs:38 |
| live_relay_unsubscribe | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::live_relay_unsubscribe | apps/geolibre-desktop/src-tauri/src/lib.rs:43 |
| live_relay_result | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::live_relay_result | apps/geolibre-desktop/src-tauri/src/lib.rs:46 |
| start_earth_engine_oauth | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::start_earth_engine_oauth | apps/geolibre-desktop/src-tauri/src/lib.rs:93 |
| poll_earth_engine_oauth | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::poll_earth_engine_oauth | apps/geolibre-desktop/src-tauri/src/lib.rs:98 |
| chatgpt_status | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::chatgpt_status | apps/geolibre-desktop/src-tauri/src/lib.rs:121 |
| chatgpt_sign_in_start | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::chatgpt_sign_in_start | apps/geolibre-desktop/src-tauri/src/lib.rs:126 |
| chatgpt_sign_in_poll | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::chatgpt_sign_in_poll | apps/geolibre-desktop/src-tauri/src/lib.rs:131 |
| chatgpt_sign_in_cancel | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::chatgpt_sign_in_cancel | apps/geolibre-desktop/src-tauri/src/lib.rs:136 |
| chatgpt_sign_out | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::chatgpt_sign_out | apps/geolibre-desktop/src-tauri/src/lib.rs:139 |
| chatgpt_request | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::chatgpt_request | apps/geolibre-desktop/src-tauri/src/lib.rs:144 |
| chatgpt_request_cancel | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::chatgpt_request_cancel | apps/geolibre-desktop/src-tauri/src/lib.rs:149 |
| count_native_vector_file_features | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::count_native_vector_file_features | apps/geolibre-desktop/src-tauri/src/lib.rs:156 |
| load_native_vector_file | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::load_native_vector_file | apps/geolibre-desktop/src-tauri/src/lib.rs:166 |
| load_native_vector_file_binary | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::load_native_vector_file_binary | apps/geolibre-desktop/src-tauri/src/lib.rs:176 |
| read_env_vars | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::read_env_vars | apps/geolibre-desktop/src-tauri/src/lib.rs:614 |
| close_oauth_popups | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::close_oauth_popups | apps/geolibre-desktop/src-tauri/src/lib.rs:631 |
| live_relay_set_access | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/live_relay.rs::live_relay_set_access | apps/geolibre-desktop/src-tauri/src/live_relay.rs:1250 |
| live_relay_subscribe | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/live_relay.rs::live_relay_subscribe | apps/geolibre-desktop/src-tauri/src/live_relay.rs:1259 |
| live_relay_unsubscribe | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/live_relay.rs::live_relay_unsubscribe | apps/geolibre-desktop/src-tauri/src/live_relay.rs:1268 |
| live_relay_result | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/live_relay.rs::live_relay_result | apps/geolibre-desktop/src-tauri/src/live_relay.rs:1277 |
| read_local_file | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/local_files.rs::read_local_file | apps/geolibre-desktop/src-tauri/src/local_files.rs:106 |
| write_local_geojson_file | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/local_files.rs::write_local_geojson_file | apps/geolibre-desktop/src-tauri/src/local_files.rs:197 |
| allow_raster_asset | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/local_files.rs::allow_raster_asset | apps/geolibre-desktop/src-tauri/src/local_files.rs:261 |
| sandbox_hidden_drop_paths | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/local_files.rs::sandbox_hidden_drop_paths | apps/geolibre-desktop/src-tauri/src/local_files.rs:350 |
| read_shapefile_siblings | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/local_files.rs::read_shapefile_siblings | apps/geolibre-desktop/src-tauri/src/local_files.rs:381 |
| ensure_martin_binary | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/martin.rs::ensure_martin_binary | apps/geolibre-desktop/src-tauri/src/martin.rs:106 |
| start_martin_server | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/martin.rs::start_martin_server | apps/geolibre-desktop/src-tauri/src/martin.rs:114 |
| stop_martin_server | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/martin.rs::stop_martin_server | apps/geolibre-desktop/src-tauri/src/martin.rs:127 |
| ensure_martin_binary | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/martin.rs::ensure_martin_binary | apps/geolibre-desktop/src-tauri/src/martin.rs:133 |
| start_martin_server | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/martin.rs::start_martin_server | apps/geolibre-desktop/src-tauri/src/martin.rs:143 |
| stop_martin_server | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/martin.rs::stop_martin_server | apps/geolibre-desktop/src-tauri/src/martin.rs:241 |
| read_mbtiles_metadata | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/mbtiles.rs::read_mbtiles_metadata | apps/geolibre-desktop/src-tauri/src/mbtiles.rs:35 |
| read_mbtiles_tile | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/mbtiles.rs::read_mbtiles_tile | apps/geolibre-desktop/src-tauri/src/mbtiles.rs:138 |
| initialize_native_document_copies | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/native_document_copies.rs::initialize_native_document_copies | apps/geolibre-desktop/src-tauri/src/native_document_copies.rs:9 |
| count_native_vector_file_features | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/native_duckdb.rs::count_native_vector_file_features | apps/geolibre-desktop/src-tauri/src/native_duckdb.rs:109 |
| load_native_vector_file | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/native_duckdb.rs::load_native_vector_file | apps/geolibre-desktop/src-tauri/src/native_duckdb.rs:124 |
| load_native_vector_file_binary | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/native_duckdb.rs::load_native_vector_file_binary | apps/geolibre-desktop/src-tauri/src/native_duckdb.rs:139 |
| list_native_offline_packages | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs::list_native_offline_packages | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs:54 |
| save_native_offline_package | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs::save_native_offline_package | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs:82 |
| verify_native_offline_package | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs::verify_native_offline_package | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs:119 |
| update_native_offline_package | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs::update_native_offline_package | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs:138 |
| delete_native_offline_package | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs::delete_native_offline_package | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs:157 |
| prepare_native_offline_extraction | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs::prepare_native_offline_extraction | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs:179 |
| cancel_native_offline_extraction | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs::cancel_native_offline_extraction | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs:186 |
| inspect_native_mbtiles_source | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs::inspect_native_mbtiles_source | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs:194 |
| extract_native_mbtiles_package | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs::extract_native_mbtiles_package | apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs:241 |
| ogc_process_http_request | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/ogc_process_http.rs::ogc_process_http_request | apps/geolibre-desktop/src-tauri/src/ogc_process_http.rs:56 |
| cancel_plugin_http_request | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/plugin_http.rs::cancel_plugin_http_request | apps/geolibre-desktop/src-tauri/src/plugin_http.rs:219 |
| plugin_http_request | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/plugin_http.rs::plugin_http_request | apps/geolibre-desktop/src-tauri/src/plugin_http.rs:229 |
| install_external_plugin_archive | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/plugins_io.rs::install_external_plugin_archive | apps/geolibre-desktop/src-tauri/src/plugins_io.rs:122 |
| list_installed_plugin_archives | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/plugins_io.rs::list_installed_plugin_archives | apps/geolibre-desktop/src-tauri/src/plugins_io.rs:190 |
| uninstall_external_plugin_archive | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/plugins_io.rs::uninstall_external_plugin_archive | apps/geolibre-desktop/src-tauri/src/plugins_io.rs:264 |
| load_external_plugin_bundles | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/plugins_io.rs::load_external_plugin_bundles | apps/geolibre-desktop/src-tauri/src/plugins_io.rs:414 |
| read_external_plugin_asset | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/plugins_io.rs::read_external_plugin_asset | apps/geolibre-desktop/src-tauri/src/plugins_io.rs:490 |
| install_external_plugin_archive | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/plugins_io.rs::install_external_plugin_archive | apps/geolibre-desktop/src-tauri/src/plugins_io.rs:951 |
| list_installed_plugin_archives | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/plugins_io.rs::list_installed_plugin_archives | apps/geolibre-desktop/src-tauri/src/plugins_io.rs:960 |
| uninstall_external_plugin_archive | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/plugins_io.rs::uninstall_external_plugin_archive | apps/geolibre-desktop/src-tauri/src/plugins_io.rs:968 |
| load_external_plugin_bundles | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/plugins_io.rs::load_external_plugin_bundles | apps/geolibre-desktop/src-tauri/src/plugins_io.rs:979 |
| read_external_plugin_asset | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/plugins_io.rs::read_external_plugin_asset | apps/geolibre-desktop/src-tauri/src/plugins_io.rs:994 |
| postgis_tiles_list_sources | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/postgis_tiles.rs::postgis_tiles_list_sources | apps/geolibre-desktop/src-tauri/src/postgis_tiles.rs:233 |
| postgis_tiles_source_info | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/postgis_tiles.rs::postgis_tiles_source_info | apps/geolibre-desktop/src-tauri/src/postgis_tiles.rs:271 |
| postgis_tiles_tile | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/postgis_tiles.rs::postgis_tiles_tile | apps/geolibre-desktop/src-tauri/src/postgis_tiles.rs:301 |
| postgis_tiles_disconnect | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/postgis_tiles.rs::postgis_tiles_disconnect | apps/geolibre-desktop/src-tauri/src/postgis_tiles.rs:326 |
| take_pending_project_paths | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/project_launch.rs::take_pending_project_paths | apps/geolibre-desktop/src-tauri/src/project_launch.rs:122 |
| read_project_file | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/project_launch.rs::read_project_file | apps/geolibre-desktop/src-tauri/src/project_launch.rs:174 |
| download_remote_file | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/remote_download.rs::download_remote_file | apps/geolibre-desktop/src-tauri/src/remote_download.rs:512 |
| pick_download_folder | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/remote_download.rs::pick_download_folder | apps/geolibre-desktop/src-tauri/src/remote_download.rs:611 |
| pick_download_folder | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/remote_download.rs::pick_download_folder | apps/geolibre-desktop/src-tauri/src/remote_download.rs:644 |
| write_file_to_folder | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/remote_download.rs::write_file_to_folder | apps/geolibre-desktop/src-tauri/src/remote_download.rs:856 |
| write_file_to_folder | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/remote_download.rs::write_file_to_folder | apps/geolibre-desktop/src-tauri/src/remote_download.rs:890 |
| cancel_remote_download | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/remote_download.rs::cancel_remote_download | apps/geolibre-desktop/src-tauri/src/remote_download.rs:896 |
| take_cached_download | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/remote_download.rs::take_cached_download | apps/geolibre-desktop/src-tauri/src/remote_download.rs:916 |
| secure_store_get_many | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/secure_store.rs::secure_store_get_many | apps/geolibre-desktop/src-tauri/src/secure_store.rs:419 |
| secure_store_seal | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/secure_store.rs::secure_store_seal | apps/geolibre-desktop/src-tauri/src/secure_store.rs:445 |
| secure_store_set | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/secure_store.rs::secure_store_set | apps/geolibre-desktop/src-tauri/src/secure_store.rs:450 |
| secure_store_delete | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/secure_store.rs::secure_store_delete | apps/geolibre-desktop/src-tauri/src/secure_store.rs:474 |
| start_geolibre_sidecar | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/sidecar.rs::start_geolibre_sidecar | apps/geolibre-desktop/src-tauri/src/sidecar.rs:112 |
| stop_geolibre_sidecar | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/sidecar.rs::stop_geolibre_sidecar | apps/geolibre-desktop/src-tauri/src/sidecar.rs:120 |
| start_geolibre_sidecar | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/sidecar.rs::start_geolibre_sidecar | apps/geolibre-desktop/src-tauri/src/sidecar.rs:126 |
| stop_geolibre_sidecar | ipc_command | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/sidecar.rs::stop_geolibre_sidecar | apps/geolibre-desktop/src-tauri/src/sidecar.rs:312 |
| mbtiles:// | uri_scheme | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::run | apps/geolibre-desktop/src-tauri/src/lib.rs:257 |
| local-pmtiles:// | uri_scheme | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::run | apps/geolibre-desktop/src-tauri/src/lib.rs:264 |
| local-cog:// | uri_scheme | geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::run | apps/geolibre-desktop/src-tauri/src/lib.rs:273 |

### mcp_tool

| name | kind | module | module_root | handler | at |
| --- | --- | --- | --- | --- | --- |
| create_project |  | geolibre@. | python | python/src/geolibre/mcp/server.py::create_project | python/src/geolibre/mcp/server.py:329 |
| describe_project |  | geolibre@. | python | python/src/geolibre/mcp/server.py::describe_project | python/src/geolibre/mcp/server.py:388 |
| list_catalog |  | geolibre@. | python | python/src/geolibre/mcp/server.py::list_catalog | python/src/geolibre/mcp/server.py:405 |
| add_geojson_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_geojson_layer | python/src/geolibre/mcp/server.py:427 |
| add_sql_query_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_sql_query_layer | python/src/geolibre/mcp/server.py:471 |
| add_vector_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_vector_layer | python/src/geolibre/mcp/server.py:507 |
| add_raster_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_raster_layer | python/src/geolibre/mcp/server.py:549 |
| add_tile_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_tile_layer | python/src/geolibre/mcp/server.py:590 |
| add_planetary_computer_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_planetary_computer_layer | python/src/geolibre/mcp/server.py:619 |
| add_ogc_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_ogc_layer | python/src/geolibre/mcp/server.py:686 |
| add_wfs_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_wfs_layer | python/src/geolibre/mcp/server.py:766 |
| add_arcgis_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_arcgis_layer | python/src/geolibre/mcp/server.py:808 |
| add_arcgis_vector_tile_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_arcgis_vector_tile_layer | python/src/geolibre/mcp/server.py:868 |
| add_zarr_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_zarr_layer | python/src/geolibre/mcp/server.py:901 |
| add_video_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_video_layer | python/src/geolibre/mcp/server.py:951 |
| add_tiles_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_tiles_layer | python/src/geolibre/mcp/server.py:975 |
| add_lidar_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_lidar_layer | python/src/geolibre/mcp/server.py:1024 |
| add_spaceborne_lidar_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_spaceborne_lidar_layer | python/src/geolibre/mcp/server.py:1049 |
| get_point_cloud_annotations |  | geolibre@. | python | python/src/geolibre/mcp/server.py::get_point_cloud_annotations | python/src/geolibre/mcp/server.py:1116 |
| set_point_cloud_classes |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_point_cloud_classes | python/src/geolibre/mcp/server.py:1164 |
| prelabel_point_cloud |  | geolibre@. | python | python/src/geolibre/mcp/server.py::prelabel_point_cloud | python/src/geolibre/mcp/server.py:1202 |
| write_labeled_point_cloud |  | geolibre@. | python | python/src/geolibre/mcp/server.py::write_labeled_point_cloud | python/src/geolibre/mcp/server.py:1252 |
| add_3d_tiles_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_3d_tiles_layer | python/src/geolibre/mcp/server.py:1292 |
| add_cesium_ion_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_cesium_ion_layer | python/src/geolibre/mcp/server.py:1325 |
| add_czml_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_czml_layer | python/src/geolibre/mcp/server.py:1356 |
| add_cesium_kml_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_cesium_kml_layer | python/src/geolibre/mcp/server.py:1385 |
| update_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::update_layer | python/src/geolibre/mcp/server.py:1402 |
| remove_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::remove_layer | python/src/geolibre/mcp/server.py:1432 |
| duplicate_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::duplicate_layer | python/src/geolibre/mcp/server.py:1447 |
| style_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::style_layer | python/src/geolibre/mcp/server.py:1469 |
| set_layer_popup |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_layer_popup | python/src/geolibre/mcp/server.py:1492 |
| clear_popup |  | geolibre@. | python | python/src/geolibre/mcp/server.py::clear_popup | python/src/geolibre/mcp/server.py:1561 |
| set_layer_metadata |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_layer_metadata | python/src/geolibre/mcp/server.py:1576 |
| classify_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::classify_layer | python/src/geolibre/mcp/server.py:1648 |
| list_layer_properties |  | geolibre@. | python | python/src/geolibre/mcp/server.py::list_layer_properties | python/src/geolibre/mcp/server.py:1691 |
| set_renderer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_renderer | python/src/geolibre/mcp/server.py:1717 |
| set_projection |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_projection | python/src/geolibre/mcp/server.py:1724 |
| set_map_layout |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_map_layout | python/src/geolibre/mcp/server.py:1739 |
| set_view |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_view | python/src/geolibre/mcp/server.py:1750 |
| set_basemap |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_basemap | python/src/geolibre/mcp/server.py:1787 |
| add_legend |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_legend | python/src/geolibre/mcp/server.py:1803 |
| set_map_legend |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_map_legend | python/src/geolibre/mcp/server.py:1849 |
| add_colorbar |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_colorbar | python/src/geolibre/mcp/server.py:1892 |
| add_swipe |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_swipe | python/src/geolibre/mcp/server.py:1936 |
| set_layer_filter |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_layer_filter | python/src/geolibre/mcp/server.py:1972 |
| set_floor_picker |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_floor_picker | python/src/geolibre/mcp/server.py:1996 |
| set_labels |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_labels | python/src/geolibre/mcp/server.py:2028 |
| set_plugin_state |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_plugin_state | python/src/geolibre/mcp/server.py:2111 |
| set_story_map |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_story_map | python/src/geolibre/mcp/server.py:2161 |
| add_story_chapter |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_story_chapter | python/src/geolibre/mcp/server.py:2220 |
| remove_story_chapter |  | geolibre@. | python | python/src/geolibre/mcp/server.py::remove_story_chapter | python/src/geolibre/mcp/server.py:2284 |
| move_story_chapter |  | geolibre@. | python | python/src/geolibre/mcp/server.py::move_story_chapter | python/src/geolibre/mcp/server.py:2299 |
| add_bookmark |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_bookmark | python/src/geolibre/mcp/server.py:2315 |
| remove_bookmark |  | geolibre@. | python | python/src/geolibre/mcp/server.py::remove_bookmark | python/src/geolibre/mcp/server.py:2358 |
| add_layer_group |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_layer_group | python/src/geolibre/mcp/server.py:2375 |
| set_layer_group |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_layer_group | python/src/geolibre/mcp/server.py:2413 |
| remove_layer_group |  | geolibre@. | python | python/src/geolibre/mcp/server.py::remove_layer_group | python/src/geolibre/mcp/server.py:2429 |
| add_dashboard_widget |  | geolibre@. | python | python/src/geolibre/mcp/server.py::add_dashboard_widget | python/src/geolibre/mcp/server.py:2444 |
| remove_dashboard_widget |  | geolibre@. | python | python/src/geolibre/mcp/server.py::remove_dashboard_widget | python/src/geolibre/mcp/server.py:2484 |
| set_dashboard_columns |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_dashboard_columns | python/src/geolibre/mcp/server.py:2499 |
| set_print_layout |  | geolibre@. | python | python/src/geolibre/mcp/server.py::set_print_layout | python/src/geolibre/mcp/server.py:2514 |
| export_html |  | geolibre@. | python | python/src/geolibre/mcp/server.py::export_html | python/src/geolibre/mcp/server.py:2547 |
| show_map_view | mcp_resource | geolibre@. | python | python/src/geolibre/mcp/server.py | python/src/geolibre/mcp/server.py:2609 |
| show_map |  | geolibre@. | python | python/src/geolibre/mcp/server.py::show_map | python/src/geolibre/mcp/server.py:2630 |
| get_map_preview |  | geolibre@. | python | python/src/geolibre/mcp/server.py::get_map_preview | python/src/geolibre/mcp/server.py:2653 |
| approve_map_origin |  | geolibre@. | python | python/src/geolibre/mcp/server.py::approve_map_origin | python/src/geolibre/mcp/server.py:2675 |
| fetch_map_resource |  | geolibre@. | python | python/src/geolibre/mcp/server.py::fetch_map_resource | python/src/geolibre/mcp/server.py:2680 |
| close_map_preview |  | geolibre@. | python | python/src/geolibre/mcp/server.py::close_map_preview | python/src/geolibre/mcp/server.py:2697 |
| live_status |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_status | python/src/geolibre/mcp/server.py:2707 |
| live_list_layers |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_list_layers | python/src/geolibre/mcp/server.py:2740 |
| live_get_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_get_layer | python/src/geolibre/mcp/server.py:2753 |
| live_get_view |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_get_view | python/src/geolibre/mcp/server.py:2772 |
| live_set_view |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_set_view | python/src/geolibre/mcp/server.py:2785 |
| live_fly_to |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_fly_to | python/src/geolibre/mcp/server.py:2815 |
| live_fit_bounds |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_fit_bounds | python/src/geolibre/mcp/server.py:2862 |
| live_zoom_to_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_zoom_to_layer | python/src/geolibre/mcp/server.py:2878 |
| live_set_basemap |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_set_basemap | python/src/geolibre/mcp/server.py:2891 |
| live_add_geojson |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_add_geojson | python/src/geolibre/mcp/server.py:2931 |
| live_add_tile_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_add_tile_layer | python/src/geolibre/mcp/server.py:2956 |
| live_add_cog |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_add_cog | python/src/geolibre/mcp/server.py:2984 |
| live_add_raster |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_add_raster | python/src/geolibre/mcp/server.py:3013 |
| live_add_marker |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_add_marker | python/src/geolibre/mcp/server.py:3061 |
| live_add_markers |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_add_markers | python/src/geolibre/mcp/server.py:3094 |
| live_get_layer_features |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_get_layer_features | python/src/geolibre/mcp/server.py:3150 |
| live_get_selected_features |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_get_selected_features | python/src/geolibre/mcp/server.py:3169 |
| live_get_drawn_features |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_get_drawn_features | python/src/geolibre/mcp/server.py:3181 |
| live_identify |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_identify | python/src/geolibre/mcp/server.py:3196 |
| live_set_identify |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_set_identify | python/src/geolibre/mcp/server.py:3217 |
| live_get_identify |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_get_identify | python/src/geolibre/mcp/server.py:3232 |
| live_set_control_visible |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_set_control_visible | python/src/geolibre/mcp/server.py:3243 |
| live_set_visibility |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_set_visibility | python/src/geolibre/mcp/server.py:3271 |
| live_set_opacity |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_set_opacity | python/src/geolibre/mcp/server.py:3285 |
| live_set_style |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_set_style | python/src/geolibre/mcp/server.py:3302 |
| live_set_labels |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_set_labels | python/src/geolibre/mcp/server.py:3316 |
| live_set_filter |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_set_filter | python/src/geolibre/mcp/server.py:3432 |
| live_set_renderer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_set_renderer | python/src/geolibre/mcp/server.py:3454 |
| live_remove_layer |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_remove_layer | python/src/geolibre/mcp/server.py:3472 |
| live_list_algorithms |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_list_algorithms | python/src/geolibre/mcp/server.py:3485 |
| live_run_algorithm |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_run_algorithm | python/src/geolibre/mcp/server.py:3517 |
| live_list_whitebox_tools |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_list_whitebox_tools | python/src/geolibre/mcp/server.py:3550 |
| live_run_whitebox_tool |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_run_whitebox_tool | python/src/geolibre/mcp/server.py:3578 |
| live_run_model_builder |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_run_model_builder | python/src/geolibre/mcp/server.py:3609 |
| live_to_image |  | geolibre@. | python | python/src/geolibre/mcp/server.py::live_to_image | python/src/geolibre/mcp/server.py:3636 |

### page

| module | module_root | template | at | title | rendered_by | component | route |
| --- | --- | --- | --- | --- | --- | --- | --- |
| geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop | apps/geolibre-desktop/index.html | apps/geolibre-desktop/index.html:1 | GeoLibre | apps/geolibre-desktop/src/main.tsx::createRoot |  |  |
| geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop | apps/geolibre-desktop/oauth-callback.html | apps/geolibre-desktop/oauth-callback.html:1 | GeoLibre OAuth Callback | apps/geolibre-desktop/src/oauth-callback.ts |  |  |
| geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop |  | apps/geolibre-desktop/src/components/auth/ClerkGate.tsx:69 | Clerk sign-in gate (optional hosted web gate) |  | apps/geolibre-desktop/src/components/auth/ClerkGate.tsx::ClerkGate |  |
| geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop |  | apps/geolibre-desktop/src/components/auth/Auth0Gate.tsx:203 | Auth0 sign-in gate (optional hosted web gate) |  | apps/geolibre-desktop/src/components/auth/Auth0Gate.tsx::Auth0Gate |  |
| geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop |  | apps/geolibre-desktop/src/components/layout/ProjectGalleryDialog.tsx:133 | Project Gallery and Sharing |  | apps/geolibre-desktop/src/components/layout/ProjectGalleryDialog.tsx::ProjectGalleryDialog |  |
| geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop |  | apps/geolibre-desktop/src/components/layout/CollaborateDialog.tsx:46 | Live Collaboration |  | apps/geolibre-desktop/src/components/layout/CollaborateDialog.tsx::CollaborateDialog |  |
| geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop |  | apps/geolibre-desktop/src/components/panels/AssistantPanel.tsx:180 | AI Assistant Panel |  | apps/geolibre-desktop/src/components/panels/AssistantPanel.tsx::AssistantPanel |  |
| geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop |  | apps/geolibre-desktop/src/components/layout/FieldCollectionDialog.tsx:63 | Field Collection |  | apps/geolibre-desktop/src/components/layout/FieldCollectionDialog.tsx::FieldCollectionDialog |  |
| geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop |  | apps/geolibre-desktop/src/components/layout/GpsTrackingDialog.tsx:234 | GPS and GNSS Tracking |  | apps/geolibre-desktop/src/components/layout/GpsTrackingDialog.tsx::GpsTrackingDialog |  |
| geolibre-mcp-app |  | apps/geolibre-mcp-app/show-map.html | apps/geolibre-mcp-app/show-map.html:1 | GeoLibre MCP Map Preview | apps/geolibre-mcp-app/src/main.ts |  |  |
| extensions/geolibre-chrome |  | extensions/geolibre-chrome/popup.html | extensions/geolibre-chrome/popup.html:1 | Open data in GeoLibre (popup) | extensions/geolibre-chrome/popup.mjs |  |  |
| extensions/geolibre-chrome |  | extensions/geolibre-chrome/options.html | extensions/geolibre-chrome/options.html:1 | Open data in GeoLibre (options) | extensions/geolibre-chrome/options.mjs |  |  |
| geolibre-server-api |  |  | backend/geolibre_server_api/geolibre_server_api/auth.py:1884 | OAuth2 / PKCE sign-in and consent HTML page | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_authorize |  | /oauth/authorize |
| geolibre-server-api |  |  | backend/geolibre_server_api/geolibre_server_api/main.py:4265 | Shared project viewer landing page | backend/geolibre_server_api/geolibre_server_api/main.py::project_page |  | /{username}/{slug} |
| geolibre-server-api |  |  | backend/geolibre_server_api/geolibre_server_api/main.py:4086 | Organization shared project landing page | backend/geolibre_server_api/geolibre_server_api/main.py::organization_project_page |  | /org/{organization_slug}/{slug} |

### main

| module | module_root | symbol | at | how |
| --- | --- | --- | --- | --- |
| geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop | apps/geolibre-desktop/src/main.tsx::createRoot | apps/geolibre-desktop/src/main.tsx:381 | Vite SPA entry mounted into index.html |
| geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/main.rs::main | apps/geolibre-desktop/src-tauri/src/main.rs:4 | Desktop binary entry calling geolibre_desktop_lib::run() |
| geolibre-desktop@apps/geolibre-desktop | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs::run | apps/geolibre-desktop/src-tauri/src/lib.rs:225 | Tauri desktop and mobile (#[tauri::mobile_entry_point]) runtime entry |
| geolibre-mcp-app |  | apps/geolibre-mcp-app/src/main.ts | apps/geolibre-mcp-app/src/main.ts:1 | MCP App iframe preview entry bundled into show-map.html |
| geolibre-server |  | backend/geolibre_server/geolibre_server/app/main.py::run | backend/geolibre_server/geolibre_server/app/main.py:205 | geolibre-server CLI starting Uvicorn on 127.0.0.1:8765 |
| geolibre-server-api |  | backend/geolibre_server_api/geolibre_server_api/main.py::run | backend/geolibre_server_api/geolibre_server_api/main.py:4301 | geolibre-server-api CLI starting Uvicorn on 0.0.0.0:8000 |
| geolibre@. | python | python/src/geolibre/mcp/server.py::main | python/src/geolibre/mcp/server.py:3668 | geolibre-mcp CLI stdio/HTTP MCP server entry |
| geolibre@. | python | python/src/geolibre/__init__.py::_load_jupyter_server_extension | python/src/geolibre/__init__.py:79 | Jupyter Server extension hook mounting /geolibre/app/ |
| geolibre@. | python | python/src/geolibre/geolibre.py::Map | python/src/geolibre/geolibre.py:127 | Jupyter anywidget Map class |
| geolibre@. | python | python/src/geolibre/dash_component.py::DashMap | python/src/geolibre/dash_component.py:41 | Plotly Dash map component |
| geolibre-ai-proxy-worker |  | workers/ai-proxy/src/index.ts::handler | workers/ai-proxy/src/index.ts:875 | Cloudflare Worker fetch handler on ai.geolibre.app |
| geolibre-collab-worker |  | workers/collab/src/session.ts::CollabSession | workers/collab/src/index.ts:54 | Cloudflare Worker + CollabSession Durable Object on collab.geolibre.app |
| geolibre-collab-node |  | workers/collab-node/src/server.ts::createRelay | workers/collab-node/src/server.ts:170 | Node.js HTTP + WebSocket server on port 8787 |
| geolibre-tiles-worker |  | workers/tiles/src/index.ts::tilesWorker | workers/tiles/src/index.ts:214 | Cloudflare Worker fetch handler on tiles.geolibre.app |
| geolibre-viewer-worker |  | workers/viewer/src/index.ts | workers/viewer/src/index.ts:22 | Cloudflare Worker proxy handler on viewer.geolibre.app |
| extensions/geolibre-chrome |  | extensions/geolibre-chrome/popup.mjs | extensions/geolibre-chrome/popup.mjs:1 | MV3 extension popup scanning active tab datasets |
| docker |  | docker/entrypoint.sh | docker/entrypoint.sh:1 | Container CMD rendering runtime policy, auth, Nginx config, and launching sidecar + Nginx |
| laz-encoder |  | packages/plugins/src/plugins/point-cloud-annotation/laz-encoder/crate/src/lib.rs | packages/plugins/src/plugins/point-cloud-annotation/laz-encoder/crate/src/lib.rs:1 | wasm-bindgen Rust library exporting LAZ encoder functions |

### scheduled

| module | what | module_root | at | symbol |
| --- | --- | --- | --- | --- |
| geolibre@. | Nightly full Playwright feature & enterprise SSO E2E suite (07:00 UTC daily) | . | .github/workflows/e2e-full.yml:21 |  |
| geolibre@. | Monthly Microsoft Planetary Computer catalog refresh (1st of month 06:23 UTC) | . | .github/workflows/refresh-planetary-computer-collections.yml:12 |  |
| geolibre@. | Daily download mirror sync (07:17 UTC daily) | . | .github/workflows/sync-download-mirror.yml:19 |  |
| geolibre-collab-worker | Durable Object alarm purging idle collaboration sessions |  | workers/collab/src/session.ts:661 | workers/collab/src/session.ts::alarm |
| geolibre-collab-node | Periodic idle collaboration session eviction timer |  | workers/collab-node/src/server.ts:223 |  |

### event

| module | what | module_root | at | symbol |
| --- | --- | --- | --- | --- |
| geolibre-desktop@apps/geolibre-desktop | Service Worker controllerchange reload | apps/geolibre-desktop | apps/geolibre-desktop/src/main.tsx:304 |  |
| geolibre-desktop@apps/geolibre-desktop | OAuth callback window.opener.postMessage handoff | apps/geolibre-desktop | apps/geolibre-desktop/src/oauth-callback.ts:25 |  |
| geolibre-desktop@apps/geolibre-desktop | Clerk gate URL hashchange routing (#/ vs #/waitlist) | apps/geolibre-desktop | apps/geolibre-desktop/src/components/auth/ClerkGate.tsx:36 |  |
| geolibre-desktop@apps/geolibre-desktop | Tauri window lifecycle events (close/shutdown cleanup of child processes) | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/lib.rs:475 |  |
| geolibre-desktop@apps/geolibre-desktop | OS deep-link registration (org.geolibre.desktop:// on desktop; geo: on Android) | apps/geolibre-desktop/src-tauri | apps/geolibre-desktop/src-tauri/src/deep_links.rs:10 | apps/geolibre-desktop/src-tauri/src/deep_links.rs::spawn_deep_link_registration |
| geolibre-collab-node | HTTP upgrade to WebSocket on /sessions/{id}/ws |  | workers/collab-node/src/server.ts:1088 |  |
| geolibre-collab-worker | Durable Object Hibernation WebSocket message/close handlers |  | workers/collab/src/session.ts:541 | workers/collab/src/session.ts::webSocketMessage |

### test

| module | what | module_root | runner | at |
| --- | --- | --- | --- | --- |
| geolibre@. | 1,170 frontend, package, plugin, extension, and worker unit tests under tests/*.test.ts | . | node:test | package.json:25 |
| geolibre@. | 64 browser E2E specs across core, core-engines, and features projects under e2e/ | . | playwright | playwright.config.ts:77 |
| geolibre@. | Enterprise OIDC SSO browser E2E spec against geolibre-server-api + Keycloak | . | playwright | e2e/enterprise-sso/playwright.config.ts:31 |
| geolibre@. | Deployed preview smoke spec against PREVIEW_URL | . | playwright | e2e/preview/playwright.config.ts:27 |
| geolibre-collab-node | 2 Node collab server & SQLite store test suites under workers/collab-node/test/ |  | node:test | workers/collab-node/package.json:9 |
| geolibre-server | 29 pytest test modules under backend/geolibre_server/tests/ (including SQL Server integration test_mssql.py) |  | pytest | package.json:27 |
| geolibre-server-api | 27 pytest test modules under backend/geolibre_server_api/tests/ (plus postgres and oidc_interop markers) |  | pytest | package.json:29 |
| geolibre@. | 34 pytest test modules under python/tests/ | python | pytest | package.json:31 |
| docker | 2 pytest test modules under docker/tests/ plus bash scripts/test-entrypoint.sh |  | pytest | package.json:33 |
| geolibre-desktop@apps/geolibre-desktop | Rust unit tests in src-tauri/src/*.rs | apps/geolibre-desktop/src-tauri | cargo test | .github/workflows/ci.yml:462 |
| geolibre-native-document-copy-tests | Rust unit tests for iOS dialog copy store on Linux |  | cargo test | package.json:41 |
| apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/android | Android JUnit test DocumentCopyBatchTest |  | gradle | .github/workflows/android.yml:185 |
| tauri-plugin-dialog@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog | Swift picker policy verification script scripts/test-ios-picker-policy.sh | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/ios | bash | package.json:42 |

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | from_root |
| --- | --- | --- | --- | --- | --- | --- | --- |
| geolibre-server | GET | /health | @geolibre/processing | packages/processing/src/sidecar-client.ts:286 | backend/geolibre_server/geolibre_server/app/main.py::health | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /whitebox/status | @geolibre/processing | packages/processing/src/sidecar-client.ts:297 | backend/geolibre_server/geolibre_server/app/whitebox.py::whitebox_status | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /whitebox/tools | @geolibre/processing | packages/processing/src/sidecar-client.ts:310 | backend/geolibre_server/geolibre_server/app/whitebox.py::whitebox_tools | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /whitebox/tools/{tool_id} | @geolibre/processing | packages/processing/src/sidecar-client.ts:385 | backend/geolibre_server/geolibre_server/app/whitebox.py::whitebox_tool | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /whitebox/run | @geolibre/processing | packages/processing/src/sidecar-client.ts:396 | backend/geolibre_server/geolibre_server/app/whitebox.py::whitebox_run | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /whitebox/jobs/{job_id} | @geolibre/processing | packages/processing/src/sidecar-client.ts:411 | backend/geolibre_server/geolibre_server/app/whitebox.py::whitebox_job | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /whitebox/jobs/{job_id}/cancel | @geolibre/processing | packages/processing/src/sidecar-client.ts:433 | backend/geolibre_server/geolibre_server/app/whitebox.py::whitebox_cancel | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /whitebox/output | @geolibre/processing | packages/processing/src/sidecar-client.ts:446 | backend/geolibre_server/geolibre_server/app/whitebox.py::whitebox_output | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /conversion/status | @geolibre/processing | packages/processing/src/sidecar-client.ts:573 | backend/geolibre_server/geolibre_server/app/conversion.py::conversion_status | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /conversion/vector-to-vector | @geolibre/processing | packages/processing/src/sidecar-client.ts:587 | backend/geolibre_server/geolibre_server/app/conversion.py::vector_to_vector | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /conversion/vector-layers | @geolibre/processing | packages/processing/src/sidecar-client.ts:600 | backend/geolibre_server/geolibre_server/app/conversion.py::vector_layers | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /conversion/vector-to-geoparquet | @geolibre/processing | packages/processing/src/sidecar-client.ts:607 | backend/geolibre_server/geolibre_server/app/conversion.py::vector_to_geoparquet | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /conversion/vector-to-flatgeobuf | @geolibre/processing | packages/processing/src/sidecar-client.ts:614 | backend/geolibre_server/geolibre_server/app/conversion.py::vector_to_flatgeobuf | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /conversion/vector-to-shapefile | @geolibre/processing | packages/processing/src/sidecar-client.ts:621 | backend/geolibre_server/geolibre_server/app/conversion.py::vector_to_shapefile | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /conversion/vector-to-geopackage | @geolibre/processing | packages/processing/src/sidecar-client.ts:628 | backend/geolibre_server/geolibre_server/app/conversion.py::vector_to_geopackage | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /conversion/csv-to-geoparquet | @geolibre/processing | packages/processing/src/sidecar-client.ts:635 | backend/geolibre_server/geolibre_server/app/conversion.py::csv_to_geoparquet | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /conversion/vector-to-pmtiles | @geolibre/processing | packages/processing/src/sidecar-client.ts:642 | backend/geolibre_server/geolibre_server/app/conversion.py::vector_to_pmtiles | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /conversion/raster-to-cog | @geolibre/processing | packages/processing/src/sidecar-client.ts:649 | backend/geolibre_server/geolibre_server/app/conversion.py::raster_to_cog | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /conversion/jobs/{job_id} | @geolibre/processing | packages/processing/src/sidecar-client.ts:776 | backend/geolibre_server/geolibre_server/app/conversion.py::conversion_job | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /conversion/jobs/{job_id}/cancel | @geolibre/processing | packages/processing/src/sidecar-client.ts:803 | backend/geolibre_server/geolibre_server/app/conversion.py::conversion_cancel | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /raster/status | @geolibre/processing | packages/processing/src/sidecar-client.ts:669 | backend/geolibre_server/geolibre_server/app/raster.py::raster_status | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /raster/run | @geolibre/processing | packages/processing/src/sidecar-client.ts:687 | backend/geolibre_server/geolibre_server/app/raster.py::raster_run | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /pointcloud/status | @geolibre/processing | packages/processing/src/sidecar-client.ts:714 | backend/geolibre_server/geolibre_server/app/pointcloud.py::pointcloud_status | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /pointcloud/apply-labels | @geolibre/processing | packages/processing/src/sidecar-client.ts:733 | backend/geolibre_server/geolibre_server/app/pointcloud.py::pointcloud_apply_labels | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /vector/status | @geolibre/processing | packages/processing/src/sidecar-client.ts:840 | backend/geolibre_server/geolibre_server/app/vector.py::vector_status | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /vector/run | @geolibre/processing | packages/processing/src/sidecar-client.ts:856 | backend/geolibre_server/geolibre_server/app/vector.py::vector_run | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /vector/write | @geolibre/processing | packages/processing/src/sidecar-client.ts:921 | backend/geolibre_server/geolibre_server/app/vector.py::vector_write | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /postgis/status | @geolibre/processing | packages/processing/src/sidecar-client.ts:1022 | backend/geolibre_server/geolibre_server/app/postgis.py::postgis_status | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /postgis/tables | @geolibre/processing | packages/processing/src/sidecar-client.ts:1039 | backend/geolibre_server/geolibre_server/app/postgis.py::postgis_tables | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /postgis/read | @geolibre/processing | packages/processing/src/sidecar-client.ts:1061 | backend/geolibre_server/geolibre_server/app/postgis.py::postgis_read | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /postgis/write | @geolibre/processing | packages/processing/src/sidecar-client.ts:1113 | backend/geolibre_server/geolibre_server/app/postgis.py::postgis_write | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /mssql/status | @geolibre/processing | packages/processing/src/sidecar-client.ts:1230 | backend/geolibre_server/geolibre_server/app/mssql.py::mssql_status | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /mssql/{action} | @geolibre/processing | packages/processing/src/sidecar-client.ts:1248 | backend/geolibre_server/geolibre_server/app/mssql.py::mssql_connect | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /ml/status | @geolibre/processing | packages/processing/src/sidecar-client.ts:1373 | backend/geolibre_server/geolibre_server/app/ml.py::ml_status | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /ml/segment/{mode} | @geolibre/processing | packages/processing/src/sidecar-client.ts:1424 | backend/geolibre_server/geolibre_server/app/ml.py::segment_automatic | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /sql/status | @geolibre/processing | packages/processing/src/sidecar-client.ts:1471 | backend/geolibre_server/geolibre_server/app/sql.py::sql_status | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /sql/run | @geolibre/processing | packages/processing/src/sidecar-client.ts:1488 | backend/geolibre_server/geolibre_server/app/sql.py::sql_run | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /obia/status | @geolibre/processing | packages/processing/src/sidecar-client.ts:1565 | backend/geolibre_server/geolibre_server/app/obia.py::obia_status | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /obia/segment | @geolibre/processing | packages/processing/src/sidecar-client.ts:1593 | backend/geolibre_server/geolibre_server/app/obia.py::obia_segment | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /obia/measure | @geolibre/processing | packages/processing/src/sidecar-client.ts:1607 | backend/geolibre_server/geolibre_server/app/obia.py::obia_measure | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | POST | /obia/jobs/{job_id}/cancel | @geolibre/processing | packages/processing/src/sidecar-client.ts:1619 | backend/geolibre_server/geolibre_server/app/obia.py::obia_cancel | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server | GET | /obia/jobs/{job_id}/files/{name} | @geolibre/processing | packages/processing/src/sidecar-client.ts:1636 | backend/geolibre_server/geolibre_server/app/obia.py::obia_job_file | http://127.0.0.1:8765 or /sidecar |  |
| geolibre-server-api | POST | /api/projects | geolibre-desktop | apps/geolibre-desktop/src/lib/share-geolibre.ts:389 | backend/geolibre_server_api/geolibre_server_api/main.py::post_project | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | GET | /api/shares | geolibre-desktop | apps/geolibre-desktop/src/lib/share-geolibre.ts:503 | backend/geolibre_server_api/geolibre_server_api/main.py::list_shares | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | DELETE | /api/shares/{share_id} | geolibre-desktop | apps/geolibre-desktop/src/lib/share-geolibre.ts:618 | backend/geolibre_server_api/geolibre_server_api/main.py::revoke_share | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | PUT | /api/projects/{project_id}/content | geolibre-desktop | apps/geolibre-desktop/src/lib/share-geolibre.ts:714 | backend/geolibre_server_api/geolibre_server_api/main.py::update_content | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | GET | /api/projects/{project_id}/versions | geolibre-desktop | apps/geolibre-desktop/src/lib/share-geolibre.ts:767 | backend/geolibre_server_api/geolibre_server_api/main.py::list_versions | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | GET | /api/projects | geolibre-desktop | apps/geolibre-desktop/src/lib/share-gallery.ts:303 | backend/geolibre_server_api/geolibre_server_api/main.py::list_projects | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | GET | /api/users/{username}/projects | geolibre-desktop | apps/geolibre-desktop/src/lib/share-gallery.ts:721 | backend/geolibre_server_api/geolibre_server_api/main.py::get_user_projects | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | GET | /api/users/me | geolibre-desktop | apps/geolibre-desktop/src/lib/share-gallery.ts:839 | backend/geolibre_server_api/geolibre_server_api/auth.py::get_current_user | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | GET | /api/organizations/mine | geolibre-desktop | apps/geolibre-desktop/src/lib/share-gallery.ts:861 | backend/geolibre_server_api/geolibre_server_api/main.py::list_my_organizations | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | GET | /api/groups/mine | geolibre-desktop | apps/geolibre-desktop/src/lib/share-gallery.ts:914 | backend/geolibre_server_api/geolibre_server_api/main.py::list_my_groups | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | PATCH | /api/projects/{project_id} | geolibre-desktop | apps/geolibre-desktop/src/lib/share-gallery.ts:1026 | backend/geolibre_server_api/geolibre_server_api/main.py::patch_project | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | POST | /api/projects/{project_id}/transfers | geolibre-desktop | apps/geolibre-desktop/src/lib/share-gallery.ts:1070 | backend/geolibre_server_api/geolibre_server_api/main.py::create_project_transfer | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | GET | /api/transfers/incoming | geolibre-desktop | apps/geolibre-desktop/src/lib/share-gallery.ts:1141 | backend/geolibre_server_api/geolibre_server_api/main.py::list_incoming_transfers | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | GET | /api/transfers/outgoing | geolibre-desktop | apps/geolibre-desktop/src/lib/share-gallery.ts:1148 | backend/geolibre_server_api/geolibre_server_api/main.py::list_outgoing_transfers | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | POST | /api/transfers/{transfer_id}/accept | geolibre-desktop | apps/geolibre-desktop/src/lib/share-gallery.ts:1167 | backend/geolibre_server_api/geolibre_server_api/main.py::accept_project_transfer | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | POST | /api/transfers/{transfer_id}/decline | geolibre-desktop | apps/geolibre-desktop/src/lib/share-gallery.ts:1197 | backend/geolibre_server_api/geolibre_server_api/main.py::decline_project_transfer | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | DELETE | /api/transfers/{transfer_id} | geolibre-desktop | apps/geolibre-desktop/src/lib/share-gallery.ts:1212 | backend/geolibre_server_api/geolibre_server_api/main.py::cancel_project_transfer | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | POST | /oauth/token | geolibre-desktop | apps/geolibre-desktop/src/lib/share-oauth.ts:165 | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_token | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-server-api | POST | /api/collab/identity-token | geolibre-desktop | apps/geolibre-desktop/src/lib/collab-identity.ts:5 | backend/geolibre_server_api/geolibre_server_api/collab_identity.py::mint_collab_identity_token | VITE_GEOLIBRE_SHARE_URL / share.geolibre.app | apps/geolibre-desktop |
| geolibre-collab-worker | GET | /health | geolibre-desktop | apps/geolibre-desktop/src/lib/collab-client.ts:109 | workers/collab/src/index.ts |  | apps/geolibre-desktop |
| geolibre-collab-worker | POST | /sessions | geolibre-desktop | apps/geolibre-desktop/src/lib/collab-client.ts:140 | workers/collab/src/index.ts |  | apps/geolibre-desktop |
| geolibre-collab-worker | WS | /sessions/{sessionId}/ws | geolibre-desktop | apps/geolibre-desktop/src/lib/collab-client.ts:79 | workers/collab/src/index.ts |  | apps/geolibre-desktop |
| geolibre-collab-node | GET | /health | geolibre-desktop | apps/geolibre-desktop/src/lib/collab-client.ts:109 | workers/collab-node/src/server.ts::createRelay |  | apps/geolibre-desktop |
| geolibre-collab-node | POST | /sessions | geolibre-desktop | apps/geolibre-desktop/src/lib/collab-client.ts:140 | workers/collab-node/src/server.ts::createRelay |  | apps/geolibre-desktop |
| geolibre-collab-node | WS | /sessions/{sessionId}/ws | geolibre-desktop | apps/geolibre-desktop/src/lib/collab-client.ts:79 | workers/collab-node/src/server.ts::createRelay |  | apps/geolibre-desktop |
| geolibre-ai-proxy-worker | POST | /parallel | geolibre-desktop | apps/geolibre-desktop/src/lib/assistant/web-search.ts:131 | workers/ai-proxy/src/index.ts::handler |  | apps/geolibre-desktop |
| geolibre-ai-proxy-worker | POST | /systemone | geolibre-desktop | apps/geolibre-desktop/src/lib/assistant/system-one.ts:18 | workers/ai-proxy/src/index.ts::handler |  | apps/geolibre-desktop |
| geolibre-ai-proxy-worker | POST | /v1/chat/completions | geolibre-desktop | apps/geolibre-desktop/src/lib/assistant/provider.ts:395 | workers/ai-proxy/src/index.ts::handler |  | apps/geolibre-desktop |
| geolibre-tiles-worker | GET | /github-raw | geolibre-desktop | apps/geolibre-desktop/src/lib/app-api.ts:1228 | workers/tiles/src/routes/catalogs.ts::handleGithubRaw |  | apps/geolibre-desktop |
| geolibre-tiles-worker | GET | /pmtiles/{name}.pmtiles | geolibre-desktop | apps/geolibre-desktop/src/lib/basemap-extract.ts:13 | workers/tiles/src/routes/pmtiles.ts::PMTILES_PATH |  | apps/geolibre-desktop |
| geolibre-tiles-worker | GET | /opm/{body}/{z}/{x}/{y}.png | @geolibre/core | packages/core/src/ellipsoids.ts:292 | workers/tiles/src/index.ts::TILE_PATH |  |  |
| geolibre-tiles-worker | GET | /earthdata/download | @geolibre/plugins | packages/plugins/src/plugins/earthdata-relay.ts:11 | workers/tiles/src/earthdata.ts::EARTHDATA_DOWNLOAD_PATH |  |  |
| geolibre-tiles-worker | POST | /overpass | @geolibre/plugins | packages/plugins/src/plugins/osm-downloader-api.ts:18 | workers/tiles/src/routes/overpass.ts::OVERPASS_PATH |  |  |
| geolibre-tiles-worker | GET | /odp/tiles/{uuid}/{z}/{x}/{y}.pbf | @geolibre/plugins | packages/plugins/src/plugins/ocean-data-platform-api.ts:42 | workers/tiles/src/odp.ts::odpUpstream |  |  |
| geolibre-tiles-worker | GET | /oam/meta | @geolibre/plugins | packages/plugins/src/plugins/maplibre-openaerialmap.ts:37 | workers/tiles/src/routes/catalogs.ts::handleOamMeta |  |  |
| geolibre-tiles-worker | GET | /ckan/search | @geolibre/plugins | packages/plugins/src/plugins/maplibre-open-data-catalogs.ts:20 | workers/tiles/src/routes/catalogs.ts::handleCkanSearch |  |  |
| geolibre-tiles-worker | GET | /source-coop/* | @geolibre/plugins | packages/plugins/src/plugins/source-coop-api.ts:100 | workers/tiles/src/routes/catalogs.ts::handleSourceCoop |  |  |
| geolibre-tiles-worker | GET | /celestrak/{group} | @geolibre/plugins | packages/plugins/src/plugins/gods-eye-view-feeds.ts:10 | workers/tiles/src/routes/live-feeds.ts::CELESTRAK_PATH |  |  |
| geolibre-tiles-worker | GET | /launch-library/recent | @geolibre/plugins | packages/plugins/src/plugins/gods-eye-view-global-feeds.ts:6 | workers/tiles/src/routes/live-feeds.ts::handleLaunchLibrary |  |  |
| geolibre-tiles-worker | GET | /opensky/states | @geolibre/plugins | packages/plugins/src/plugins/gods-eye-view-aircraft-feeds.ts:6 | workers/tiles/src/routes/live-feeds.ts::OPEN_SKY_PATH |  |  |
| geolibre-tiles-worker | GET | /adsb-lol/military | @geolibre/plugins | packages/plugins/src/plugins/gods-eye-view-aircraft-feeds.ts:7 | workers/tiles/src/routes/live-feeds.ts::ADSB_LOL_MILITARY_PATH |  |  |
| geolibre-tiles-worker | GET | /adsbdb/aircraft/{hex} | @geolibre/plugins | packages/plugins/src/plugins/gods-eye-view-aircraft-feeds.ts:10 | workers/tiles/src/routes/live-feeds.ts::ADSBDB_AIRCRAFT_PATH |  |  |
| geolibre-tiles-worker | GET | /transit/vehicles/{agency} | @geolibre/plugins | packages/plugins/src/plugins/gods-eye-view-transit-feeds.ts:16 | workers/tiles/src/routes/live-feeds.ts::TRANSIT_PATH |  |  |
| geolibre-tiles-worker | GET | /firms/viirs/{region} | @geolibre/plugins | packages/plugins/src/plugins/gods-eye-view-fire-feeds.ts:14 | workers/tiles/src/routes/live-feeds.ts::FIRMS_PATH |  |  |
| geolibre-tiles-worker | GET | /cctv/catalog/{provider}.json | @geolibre/plugins | packages/plugins/src/plugins/gods-eye-view-cctv-feeds.ts:40 | workers/tiles/src/routes/cctv.ts::CCTV_CATALOG_PATH |  |  |
| geolibre-server | ANY | /* | docker | docker/nginx.conf:83 | backend/geolibre_server/geolibre_server/app/main.py::app |  |  |
| geolibre-server | GET | /health | geolibre-desktop | apps/geolibre-desktop/src-tauri/src/sidecar.rs:217 | backend/geolibre_server/geolibre_server/app/main.py::health |  | apps/geolibre-desktop/src-tauri |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| postgresql | SQLAlchemy engine connects to GEOLIBRE_DATABASE_URL (PostgreSQL in Compose/production or SQLite locally) | backend/geolibre_server_api/geolibre_server_api/main.py:931 |
| aws.s3 | S3Storage reads and writes project snapshots and thumbnails in GEOLIBRE_S3_BUCKET | backend/geolibre_server_api/geolibre_server_api/main.py:377 |
| External OIDC provider | Fetches OIDC discovery metadata, JWKS, and exchanges authorization codes over SSRF-guarded httpx | backend/geolibre_server_api/geolibre_server_api/oidc.py:36 |
| postgresql | Lists, reads, and writes user-configured PostGIS spatial tables | backend/geolibre_server/geolibre_server/app/postgis.py:263 |
| microsoft-sql-server | Lists, reads, and writes user-configured SQL Server spatial tables (with optional Entra ID auth) | backend/geolibre_server/geolibre_server/app/mssql.py:383 |
| SamGeo API | Proxies automatic, prompt, and text segmentation requests to the external samgeo-api server | backend/geolibre_server/geolibre_server/app/ml.py:94 |
| clerk | Optional hosted web whole-app authentication via Clerk | apps/geolibre-desktop/src/components/auth/ClerkGate.tsx:5 |
| auth0 | Optional hosted web whole-app authentication via Auth0 | apps/geolibre-desktop/src/components/auth/Auth0Gate.tsx:1 |
| OpenFreeMap | Loads default vector basemap styles and tiles | packages/core/src/types.ts:12 |
| mapbox | Renders Mapbox GL styles and vector tiles when a Mapbox token is configured | packages/map/src/mapbox-engine.ts:2 |
| Cesium ion | Streams 3D terrain and 3D Tiles assets when Cesium engine is active | packages/map/src/cesium-engine.ts:214 |
| arcgis | Loads ArcGIS Maps SDK basemaps, feature services, and vector tiles | packages/map/src/arcgis-engine.ts:1 |
| google-earth-engine | Performs native OAuth PKCE sign-in and tile access for Google Earth Engine | apps/geolibre-desktop/src-tauri/src/earth_engine_oauth.rs:48 |
| google.analytics | Loads Google Analytics gtag.js on hosted web builds when VITE_GEOLIBRE_GA_MEASUREMENT_ID is set | apps/geolibre-desktop/src/lib/analytics.ts:18 |
| anthropic | Sends AI Assistant agent prompts to Anthropic Claude when configured | apps/geolibre-desktop/src/lib/assistant/provider.ts:709 |
| openai | Sends AI Assistant agent prompts to OpenAI / ChatGPT when configured | apps/geolibre-desktop/src/lib/assistant/provider.ts:709 |
| geminiai | Sends AI Assistant agent prompts to Google Gemini when configured | apps/geolibre-desktop/src/lib/assistant/provider.ts:709 |
| aws.bedrock | Sends AI Assistant agent prompts to AWS Bedrock when configured | apps/geolibre-desktop/src/lib/assistant/provider.ts:709 |
| openrouter | Sends AI Assistant agent prompts to OpenRouter when configured | apps/geolibre-desktop/src/lib/assistant/provider.ts:553 |
| ollama | Sends AI Assistant agent prompts to a local Ollama endpoint when configured | apps/geolibre-desktop/src/lib/assistant/provider.ts:61 |
| Tavily | Runs web search queries directly against Tavily API or via the managed AI proxy | apps/geolibre-desktop/src/lib/assistant/web-search.ts:41 |
| cloudflare | Forwards /v1/chat/completions to Cloudflare AI Gateway | workers/ai-proxy/src/index.ts:448 |
| Tavily | Forwards /tavily search requests to Tavily API | workers/ai-proxy/src/index.ts:37 |
| Typesafe System One | Forwards /systemone geospatial queries to Typesafe System One API | workers/ai-proxy/src/index.ts:39 |
| OpenStreetMap Overpass | Forwards validated Overpass QL queries for OSM vector download | workers/tiles/src/routes/overpass.ts:6 |
| NASA Earthdata | Follows NASA Earthdata URS redirects with forwarded Bearer token for GeoTIFF/COG downloads | workers/tiles/src/earthdata.ts:12 |
| Geospatial data catalogs and live feeds | Relays Source Cooperative, OAM, CKAN, ODP, Celestrak, OpenSky, ADS-B, FIRMS, transit, and CCTV feeds with CORS headers | workers/tiles/src/routes/catalogs.ts:23 |
| github.pages | Proxies legacy viewer.geolibre.app requests to https://geolibre.app/demo | workers/viewer/src/proxy.ts:6 |
| CDN runtime engines | Loads DuckDB-WASM, PGlite/PostGIS, and Pyodide bundles from jsDelivr CDN on web builds | apps/geolibre-desktop/src/lib/duckdb-wasm-bundles.cdn.ts:20 |
| Plugin registry | Fetches external plugin catalog manifest and security blocklist | apps/geolibre-desktop/src/lib/plugin-registry.ts:142 |
| github | Checks GitHub Releases update manifests and downloads signed desktop installers | apps/geolibre-desktop/src-tauri/src/desktop_updater.rs:1 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| server_db/account_email_verifications | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py:75 | entità | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::request_email_verification | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::confirm_email_verification |
| server_db/account_lifecycle_tokens | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py:87 | entità | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::request_password_reset | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::confirm_password_reset |
| server_db/account_mfa_totp | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py:104 | entità | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::enroll_mfa_totp, backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::confirm_mfa_totp, backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::disable_mfa_totp | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::get_mfa_totp_status |
| server_db/audit_log_entries | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py:120 | entità | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::put_security_policy | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::list_organization_audit_log |
| server_db/project_version_usage | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py:135 | entità | backend/geolibre_server_api/geolibre_server_api/main.py::post_project, backend/geolibre_server_api/geolibre_server_api/main.py::update_content | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py::personal_storage_bytes |
| server_db/accounts | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/auth_models.py:24 | entità | backend/geolibre_server_api/geolibre_server_api/auth.py::create_account, backend/geolibre_server_api/geolibre_server_api/auth.py::patch_account, backend/geolibre_server_api/geolibre_server_api/scim.py::create_user | backend/geolibre_server_api/geolibre_server_api/auth.py::get_account, backend/geolibre_server_api/geolibre_server_api/auth.py::login |
| server_db/tokens | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/auth_models.py:47 | entità | backend/geolibre_server_api/geolibre_server_api/auth.py::login, backend/geolibre_server_api/geolibre_server_api/auth.py::revoke | backend/geolibre_server_api/geolibre_server_api/auth.py::list_auth_sessions |
| server_db/oauth_authorization_codes | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/auth_models.py:58 | entità | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_authorize_post | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_token |
| server_db/oauth_sessions | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/auth_models.py:86 | entità | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_authorize_post, backend/geolibre_server_api/geolibre_server_api/auth.py::revoke_auth_session | backend/geolibre_server_api/geolibre_server_api/auth.py::list_auth_sessions |
| server_db/oauth_access_tokens | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/auth_models.py:107 | entità | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_token, backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_revoke | backend/geolibre_server_api/geolibre_server_api/auth.py::get_current_user |
| server_db/oauth_refresh_tokens | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/auth_models.py:120 | entità | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_token, backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_revoke | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_token |
| server_db/personal_token_policies | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/auth_models.py:159 | entità | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::put_security_policy | backend/geolibre_server_api/geolibre_server_api/auth.py::login |
| server_db/account_security | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/enterprise_models.py:18 | entità | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_sso_callback | backend/geolibre_server_api/geolibre_server_api/auth.py::login |
| server_db/organization_security_policies | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/enterprise_models.py:36 | entità | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::put_security_policy | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::get_security_policy |
| server_db/organization_identity_providers | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/enterprise_models.py:56 | entità | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::put_identity_provider, backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::delete_identity_provider | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::get_identity_provider, backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_sso_callback |
| server_db/federated_identities | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/enterprise_models.py:94 | entità | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_sso_callback | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_sso_callback |
| server_db/oidc_login_states | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/enterprise_models.py:144 | entità | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_authorize | backend/geolibre_server_api/geolibre_server_api/auth.py::oauth_sso_callback |
| server_db/scim_tokens | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/enterprise_models.py:165 | entità | backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::create_scim_token, backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py::revoke_scim_token | backend/geolibre_server_api/geolibre_server_api/scim.py::scim_organization |
| server_db/scim_users | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/enterprise_models.py:184 | entità | backend/geolibre_server_api/geolibre_server_api/scim.py::create_user, backend/geolibre_server_api/geolibre_server_api/scim.py::patch_user | backend/geolibre_server_api/geolibre_server_api/scim.py::list_users, backend/geolibre_server_api/geolibre_server_api/scim.py::get_user |
| server_db/scim_groups | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/enterprise_models.py:206 | entità | backend/geolibre_server_api/geolibre_server_api/scim.py::create_group, backend/geolibre_server_api/geolibre_server_api/scim.py::patch_group | backend/geolibre_server_api/geolibre_server_api/scim.py::list_groups, backend/geolibre_server_api/geolibre_server_api/scim.py::get_group |
| server_db/organizations | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/org_models.py:16 | entità | backend/geolibre_server_api/geolibre_server_api/main.py::create_organization, backend/geolibre_server_api/geolibre_server_api/main.py::patch_organization | backend/geolibre_server_api/geolibre_server_api/main.py::list_my_organizations, backend/geolibre_server_api/geolibre_server_api/main.py::get_organization |
| server_db/organization_members | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/org_models.py:30 | entità | backend/geolibre_server_api/geolibre_server_api/main.py::put_organization_member, backend/geolibre_server_api/geolibre_server_api/main.py::delete_organization_member | backend/geolibre_server_api/geolibre_server_api/main.py::list_organization_members |
| server_db/organization_invitations | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/org_models.py:44 | entità | backend/geolibre_server_api/geolibre_server_api/main.py::create_organization_invitation, backend/geolibre_server_api/geolibre_server_api/main.py::accept_organization_invitation | backend/geolibre_server_api/geolibre_server_api/main.py::list_organization_invitations |
| server_db/groups | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/org_models.py:62 | entità | backend/geolibre_server_api/geolibre_server_api/main.py::create_group, backend/geolibre_server_api/geolibre_server_api/main.py::patch_group | backend/geolibre_server_api/geolibre_server_api/main.py::list_my_groups, backend/geolibre_server_api/geolibre_server_api/main.py::get_group |
| server_db/group_members | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/org_models.py:80 | entità | backend/geolibre_server_api/geolibre_server_api/main.py::put_group_member, backend/geolibre_server_api/geolibre_server_api/main.py::join_group | backend/geolibre_server_api/geolibre_server_api/main.py::list_group_members |
| server_db/group_invitations | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/org_models.py:104 | entità | backend/geolibre_server_api/geolibre_server_api/main.py::create_group_invitation, backend/geolibre_server_api/geolibre_server_api/main.py::accept_group_invitation | backend/geolibre_server_api/geolibre_server_api/main.py::list_group_invitations |
| server_db/projects | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/project_models.py:13 | entità | backend/geolibre_server_api/geolibre_server_api/main.py::post_project, backend/geolibre_server_api/geolibre_server_api/main.py::patch_project, backend/geolibre_server_api/geolibre_server_api/main.py::delete_project_route | backend/geolibre_server_api/geolibre_server_api/main.py::list_projects, backend/geolibre_server_api/geolibre_server_api/main.py::get_project |
| server_db/project_groups | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/project_models.py:68 | entità | backend/geolibre_server_api/geolibre_server_api/main.py::patch_project, backend/geolibre_server_api/geolibre_server_api/main.py::moderate_group_project | backend/geolibre_server_api/geolibre_server_api/main.py::list_group_projects |
| server_db/versions | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/project_models.py:80 | entità | backend/geolibre_server_api/geolibre_server_api/main.py::post_project, backend/geolibre_server_api/geolibre_server_api/main.py::update_content | backend/geolibre_server_api/geolibre_server_api/main.py::list_versions, backend/geolibre_server_api/geolibre_server_api/main.py::get_version |
| server_db/project_activities | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/project_models.py:91 | entità | backend/geolibre_server_api/geolibre_server_api/main.py::post_project, backend/geolibre_server_api/geolibre_server_api/main.py::delete_project_activity | backend/geolibre_server_api/geolibre_server_api/main.py::get_project_activity |
| server_db/project_transfers | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/project_models.py:118 | entità | backend/geolibre_server_api/geolibre_server_api/main.py::create_project_transfer, backend/geolibre_server_api/geolibre_server_api/main.py::accept_project_transfer | backend/geolibre_server_api/geolibre_server_api/main.py::list_incoming_transfers, backend/geolibre_server_api/geolibre_server_api/main.py::list_outgoing_transfers |
| server_db/project_redirects | SQLAlchemy table (PostgreSQL or SQLite) | backend/geolibre_server_api/geolibre_server_api/project_models.py:157 | entità | backend/geolibre_server_api/geolibre_server_api/main.py::accept_project_transfer | backend/geolibre_server_api/geolibre_server_api/main.py::project_page |
| project_object_storage | local disk (FileStorage) or S3 bucket (S3Storage) for project JSON snapshots and thumbnails | backend/geolibre_server_api/geolibre_server_api/main.py:330, backend/geolibre_server_api/geolibre_server_api/main.py:370 | filesystem | backend/geolibre_server_api/geolibre_server_api/main.py::post_project, backend/geolibre_server_api/geolibre_server_api/main.py::update_content, backend/geolibre_server_api/geolibre_server_api/main.py::put_thumbnail | backend/geolibre_server_api/geolibre_server_api/main.py::latest_raw, backend/geolibre_server_api/geolibre_server_api/main.py::get_version, backend/geolibre_server_api/geolibre_server_api/main.py::get_thumbnail |
| collab_do_sqlite | Cloudflare Durable Object SQLite storage for Yjs CRDT snapshots and session logs | workers/collab/wrangler.toml:24, workers/collab/src/session.ts:315 | database | workers/collab/src/session.ts::CollabSession | workers/collab/src/session.ts::CollabSession |
| collab_node_sqlite | Node.js node:sqlite file (COLLAB_DB_PATH) for self-hosted Yjs CRDT snapshots and session logs | workers/collab-node/src/store.ts:76, workers/collab-node/Dockerfile:47 | database | workers/collab-node/src/store.ts::SessionStore | workers/collab-node/src/store.ts::SessionStore |
| browser_local_storage | Browser localStorage, IndexedDB, and CacheStorage (saved projects, offline tiles, edit outbox, UI settings) | apps/geolibre-desktop/src/lib/project-storage.ts, apps/geolibre-desktop/src/lib/offline-tiles.ts, apps/geolibre-desktop/src/lib/edit-sync/edit-outbox-store.ts, apps/geolibre-desktop/src/lib/storage-keys.ts | database | apps/geolibre-desktop/src/lib/project-storage.ts, apps/geolibre-desktop/src/lib/offline-tiles.ts, apps/geolibre-desktop/src/lib/edit-sync/edit-outbox-store.ts | apps/geolibre-desktop/src/lib/project-storage.ts, apps/geolibre-desktop/src/lib/offline-tiles.ts, apps/geolibre-desktop/src/lib/edit-sync/edit-outbox-store.ts |
| os_credential_store | OS native keyring (macOS Keychain / Windows Credential Manager / Linux Secret Service) via keyring crate | apps/geolibre-desktop/src-tauri/src/secure_store.rs:102 | filesystem | apps/geolibre-desktop/src-tauri/src/secure_store.rs::secure_store_set | apps/geolibre-desktop/src-tauri/src/secure_store.rs::secure_store_get_many |
| app_local_data_folder | Tauri app_local_data directory storing installed plugins, offline MBTiles/PMTiles packages, and native caches | apps/geolibre-desktop/src-tauri/src/plugins_io.rs, apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs | filesystem | apps/geolibre-desktop/src-tauri/src/plugins_io.rs, apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs | apps/geolibre-desktop/src-tauri/src/plugins_io.rs, apps/geolibre-desktop/src-tauri/src/offline_package_commands.rs, apps/geolibre-desktop/src-tauri/src/mbtiles.rs |
| sidecar_temp_and_runtime_storage | Processing sidecar local runtime directories (uv tool envs, DuckDB extensions, Whitebox & conversion temp/output files) | backend/geolibre_server/geolibre_server/app/runtime.py:145, backend/geolibre_server/geolibre_server/app/conversion.py:132 | filesystem | backend/geolibre_server/geolibre_server/app/conversion.py, backend/geolibre_server/geolibre_server/app/whitebox.py, backend/geolibre_server/geolibre_server/app/obia.py | backend/geolibre_server/geolibre_server/app/conversion.py, backend/geolibre_server/geolibre_server/app/whitebox.py, backend/geolibre_server/geolibre_server/app/obia.py |
| chrome_extension_storage | Browser WebExtension chrome.storage.sync/local for target GeoLibre base URL | extensions/geolibre-chrome/manifest.json:8 | database | extensions/geolibre-chrome/options.mjs | extensions/geolibre-chrome/base-url-settings.mjs, extensions/geolibre-chrome/popup.mjs |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| Dockerfile:47 | GEOLIBRE_APP_BASE | apps/geolibre-desktop/vite.config.ts:22 |
| Dockerfile:84 | GEOLIBRE_NO_EXTERNAL_CDN | apps/geolibre-desktop/vite.config.ts:140 |
| Dockerfile:114 | GEOLIBRE_JUPYTERLITE_REQUIRED | scripts/build-jupyterlite.mjs:53 |
| Dockerfile:64, apps/geolibre-desktop/vite.config.ts:284 | VITE_GEOLIBRE_SHARE_URL | apps/geolibre-desktop/vite.config.ts:284 |
| Dockerfile:67, apps/geolibre-desktop/vite.config.ts:277 | VITE_GEOLIBRE_COLLAB_URL | apps/geolibre-desktop/vite.config.ts:277 |
| apps/geolibre-desktop/vite.config.ts:272 | VITE_GEOLIBRE_CLERK_PUBLISHABLE_KEY | apps/geolibre-desktop/src/lib/auth-gate.ts:4 |
| apps/geolibre-desktop/vite.config.ts:270 | VITE_GEOLIBRE_AUTH0_DOMAIN | apps/geolibre-desktop/src/lib/auth-gate.ts:2 |
| apps/geolibre-desktop/vite.config.ts:269 | VITE_GEOLIBRE_AUTH0_CLIENT_ID | apps/geolibre-desktop/src/lib/auth-gate.ts:2 |
| apps/geolibre-desktop/vite.config.ts:294 | VITE_SIDECAR_URL | apps/geolibre-desktop/vite.config.ts:294 |
| apps/geolibre-desktop/vite.config.ts:268 | VITE_GEOLIBRE_AI_URL | apps/geolibre-desktop/vite.config.ts:268 |
| apps/geolibre-desktop/vite.config.ts:280 | VITE_GEOLIBRE_GA_MEASUREMENT_ID | apps/geolibre-desktop/src/lib/analytics.ts:25 |
| docker-compose.yml:44, backend/geolibre_server_api/Dockerfile:22 | GEOLIBRE_DATABASE_URL | backend/geolibre_server_api/geolibre_server_api/main.py:925 |
| backend/geolibre_server_api/geolibre_server_api/main.py:401 | GEOLIBRE_STORAGE | backend/geolibre_server_api/geolibre_server_api/main.py:401 |
| docker-compose.yml:45, backend/geolibre_server_api/Dockerfile:23 | GEOLIBRE_STORAGE_PATH | backend/geolibre_server_api/geolibre_server_api/main.py:406 |
| backend/geolibre_server_api/geolibre_server_api/main.py:402 | GEOLIBRE_S3_BUCKET | backend/geolibre_server_api/geolibre_server_api/main.py:402 |
| docker-compose.yml:61 | GEOLIBRE_SECRET_KEYS | backend/geolibre_server_api/geolibre_server_api/secret_crypto.py:5 |
| docker-compose.yml:63 | GEOLIBRE_COLLAB_IDENTITY_SECRET | backend/geolibre_server_api/geolibre_server_api/collab_identity.py:16 |
| docker/entrypoint.sh:13 | GEOLIBRE_SIDECAR_TOKEN | backend/geolibre_server/geolibre_server/app/main.py:56 |
| backend/geolibre_server/geolibre_server/app/ml.py:18 | GEOLIBRE_ML_SAMGEO_URL | backend/geolibre_server/geolibre_server/app/ml.py:18 |
| Dockerfile:168 | GEOLIBRE_CONVERSION_ROOTS | backend/geolibre_server/geolibre_server/app/conversion.py:139 |
| docker/entrypoint.sh:608 | GEOLIBRE_AUTH_USER | docker/entrypoint.sh:608 |
| docker/entrypoint.sh:609 | GEOLIBRE_AUTH_PASSWORD | docker/entrypoint.sh:609 |
| docker/entrypoint.sh:26 | GEOLIBRE_DEPLOYMENT_FILE | docker/deployment_policy.py:4 |
| docker-compose.yml:101 | COLLAB_IDENTITY_SECRET | workers/collab/src/index.ts:92, workers/collab-node/src/server.ts:108 |
| workers/collab-node/Dockerfile:47, docker-compose.yml:97 | COLLAB_DB_PATH | workers/collab-node/src/server.ts:175 |
| workers/collab-node/Dockerfile:47, docker-compose.yml:96 | PORT | workers/collab-node/src/server.ts:1186 |
| workers/ai-proxy/wrangler.jsonc:15 | CF_AI_GATEWAY_TOKEN | workers/ai-proxy/src/index.ts:447 |
| workers/ai-proxy/wrangler.jsonc:17 | GEOLIBRE_AI_PROXY_TOKEN | workers/ai-proxy/src/index.ts:104 |
| python/src/geolibre/mcp/live.py:21 | GEOLIBRE_RELAY_URL | python/src/geolibre/mcp/live.py:21 |
| python/src/geolibre/mcp/live.py:320 | GEOLIBRE_RELAY_TOKEN | python/src/geolibre/mcp/live.py:320 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | ports | surface | needs | note | in_daodan | runner | scope | before | targets | also_in | port | port_in | configured_in | shell | from_docs | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Web app |  | . | docker, compose, up, --build | convention | dichiarato | docker-compose.yml:1 | name: geolibre | Starts the full self-hosted GeoLibre stack (web/sidecar Nginx container, Projects and identity API, Node collab relay, and PostgreSQL 17). | yes | `[{"service": "geolibre-web", "port": 8080, "port_in": "docker-compose.yml:10"}, {"service": "geolibre-server", "port": 8000, "port_in": "docker-compose.yml:35"}, {"service": "geolibre-collab", "port": 8787, "port_in": "docker-compose.yml:94"}]` | web | `{"tools": [{"name": "docker", "at": "docker-compose.yml:1"}], "env": [{"name": "POSTGRES_PASSWORD", "at": "docker-compose.yml:44"}, {"name": "GEOLIBRE_DATABASE_URL", "at": "docker-compose.yml:44"}]}` | docker-compose.yml requires POSTGRES_PASSWORD (no default) and builds geolibre-web, geolibre-server, and geolibre-collab locally alongside postgres:17-alpine. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | npm, run, ci | project | dichiarato | package.json:57 | "ci": "npm run lint | Runs the full local CI suite (lint, shared deps, frontend build + coverage + workers, backend + server-api + docker pytest, Rust checks). | yes |  |  |  | Composite root script invoking eslint, frontend/worker tests, Python backend/docker pytest suites, and Rust checks. | not measured | composite | integration |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | npm, run, ci:web | project | dichiarato | package.json:56 | "ci:web": | Runs the fast web-only verification gate (lint, shared deps, generated-file checks, fast typecheck, and frontend unit tests). | yes |  |  |  |  | not measured | composite | unit |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | npm, run, ci:frontend | ci | dichiarato | .github/workflows/ci.yml:318 | run: npm run ci:frontend | Runs the CI frontend gate (generated catalogs, production build, frontend coverage, untested-modules check, and worker tests/typechecks). | yes |  |  |  |  | not measured | composite | unit | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:315"}]` |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | npm, run, ci:frontend | project | dichiarato | package.json:58 | "ci:frontend": | Runs the frontend CI gate locally (generated checks, build, frontend coverage, untested modules, worker tests). | yes |  |  |  |  | not measured | composite | unit |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | npm, run, ci:backend | ci | dichiarato | .github/workflows/ci.yml:412 | run: npm run ci:backend | Runs the CI backend gate (processing sidecar pytest + coverage, projects-and-identity API pytest + coverage, and docker policy pytest). | yes |  |  |  |  | not measured | pytest | unit | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "-e", "backend/geolibre_server[test]"], "declared_in": ".github/workflows/ci.yml:373"}, {"root": ".", "argv": ["python", "-m", "pip", "install", "-e", "backend/geolibre_server_api[test]"], "declared_in": ".github/workflows/ci.yml:374"}]` |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | npm, run, ci:backend | project | dichiarato | package.json:59 | "ci:backend": | Runs the backend CI gate locally (sidecar coverage, server-api coverage, docker pytest). | yes |  |  |  |  | not measured | pytest | unit |  |  |  |  |  |  |  |  |  |
| prepares | geolibre@. |  |  | . | npm, ci | ci | dichiarato | .github/workflows/ci.yml:140 | run: npm ci | Installs all npm workspace dependencies and executes postinstall dependency patches. |  |  |  | `{"files": [{"name": "package-lock.json", "at": "Dockerfile:27"}]}` |  | not measured |  |  |  | geolibre@., geolibre-desktop@apps/geolibre-desktop, geolibre-mcp-app, @geolibre/collab-core, @geolibre/core, @geolibre/embed, @geolibre/layer-limiter, @geolibre/map, @geolibre/plugins, @geolibre/processing, @geolibre/ui, geolibre-ai-proxy-worker, geolibre-collab-worker, geolibre-collab-node, geolibre-tiles-worker, geolibre-viewer-worker | Dockerfile:38, .github/workflows/pages.yml:54, .github/workflows/release.yml:37 |  |  |  |  |  |  |
| prepares | geolibre@. |  |  | . | node, scripts/apply-dependency-patches.mjs | project | dichiarato | package.json:12 | "postinstall": | Applies tracked patches from patches/ to installed node_modules during npm postinstall. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | geolibre@. |  |  | . | npx, playwright, install, --with-deps, chromium | ci | dichiarato | .github/workflows/ci.yml:220 | npx playwright install --with-deps chromium | Installs Playwright's Chromium browser and OS dependencies for E2E tests. |  |  |  |  |  | not measured |  |  |  |  | .github/workflows/e2e-full.yml:84, .github/workflows/pr-preview-deploy.yml:244 |  |  |  |  |  |  |
| prepares | geolibre@. |  |  | . | python, -m, pip, install, -r, requirements-docs.txt | ci | dichiarato | .github/workflows/pages.yml:38 | run: python -m pip install -r requirements-docs.txt | Installs Zensical and mkdocstrings-python for building the documentation site. |  |  |  |  |  | not measured |  |  |  |  | .github/workflows/pr-preview.yml:105 |  |  |  |  |  |  |
| prepares | geolibre@. |  |  | . | node, --import, tsx, scripts/gen-processing-i18n-catalog.mjs | project | dichiarato | package.json:48 | "i18n:tools": | Regenerates the processing algorithm i18n translation catalog. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | geolibre@. |  |  | . | node, scripts/gen-demo-gallery.mjs | project | dichiarato | package.json:50 | "gallery": | Regenerates the built-in demo gallery catalog. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | geolibre@. |  |  | . | node, scripts/gen-plugin-reference.mjs | project | dichiarato | package.json:52 | "plugins:docs": | Regenerates the built-in plugin reference catalog. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | geolibre@. |  |  | . | node, scripts/gen-planetary-computer-collections.mjs | project | dichiarato | package.json:47 | "gen:planetary-computer-collections": | Refreshes the Microsoft Planetary Computer STAC collection metadata file. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts |  | Web app |  | . | npm, run, dev, -w, geolibre-desktop | project | dichiarato | package.json:13 | "dev": "npm run dev -w geolibre-desktop" | Starts the GeoLibre web application Vite dev server from the workspace root. | yes |  | web |  |  | not measured |  |  |  | geolibre-desktop@apps/geolibre-desktop |  | 5173 | apps/geolibre-desktop/vite.config.ts:1154 |  |  |  |  |
| starts |  | Desktop and mobile shell |  | . | npm, run, tauri, dev, -w, geolibre-desktop | project | dichiarato | package.json:61 | "tauri:dev": | Starts the Tauri desktop shell and its Vite frontend dev server from the workspace root. | yes |  | webview |  |  | not measured |  |  |  | geolibre-desktop@apps/geolibre-desktop |  | 5173 | apps/geolibre-desktop/src-tauri/tauri.conf.json:8 |  |  |  |  |
| builds | geolibre@. |  |  | . | npm, run, build, -w, geolibre-desktop | project | dichiarato | package.json:14 | "build": "npm run build -w geolibre-desktop" | Builds the GeoLibre web app bundle (TypeScript + Vite + embed + JupyterLite). |  |  |  |  |  | not measured |  |  |  | geolibre-desktop@apps/geolibre-desktop | Dockerfile:116 |  |  |  |  |  |  |
| builds | geolibre@. |  |  | . | node, scripts/lite-build.mjs | project | dichiarato | package.json:15 | "lite:build": | Builds the lean web bundle without heavy optional engines. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | geolibre@. |  |  | . | node, scripts/build-jupyterlite.mjs | project | dichiarato | package.json:16 | "build:jupyterlite": | Builds the self-hosted JupyterLite WASM notebook static site into apps/geolibre-desktop/public/jupyterlite. |  |  |  | `{"commands": [{"name": "pip install -r apps/geolibre-desktop/jupyterlite/requirements.txt", "at": "Dockerfile:42"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | geolibre@. |  |  | . | node, scripts/build-embed.mjs | project | dichiarato | package.json:17 | "build:embed": | Builds the compact GeoLibre embed viewer into python/src/geolibre/static/. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | geolibre@. |  |  | . | node, scripts/build-mcp-app.mjs | project | dichiarato | package.json:18 | "build:mcp-app": | Builds the single-file MCP map preview HTML into python/src/geolibre/static/. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | geolibre@. |  |  | . | node, scripts/tauri-build.mjs | project | dichiarato | package.json:62 | "tauri:build": | Builds the native Tauri desktop installer. |  |  |  |  |  | not measured |  |  |  |  | .github/workflows/msix-store.yml:44 |  |  |  |  |  |  |
| builds | geolibre@. |  |  | . | node, scripts/tauri-build.mjs, --native-duckdb | project | dichiarato | package.json:63 | "tauri:build:native-duckdb": | Builds the native Tauri desktop app with the native-duckdb Rust feature enabled. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | geolibre@. |  |  | . | node, scripts/tauri-build.mjs, --mas | project | dichiarato | package.json:64 | "tauri:build:mas": | Builds the Mac App Store Tauri bundle using tauri.mas.conf.json. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | geolibre@. |  |  | . | npm, run, tauri:build:mas, --, --target, universal-apple-darwin | ci | dichiarato | .github/workflows/mas-store.yml:231 | npm run tauri:build:mas -- --target universal-apple-darwin | Builds the universal macOS Mac App Store bundle in CI. |  |  |  |  |  | not measured |  |  | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "-r", "apps/geolibre-desktop/jupyterlite/requirements.txt"], "declared_in": ".github/workflows/mas-store.yml:168"}, {"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/mas-store.yml:195"}]` |  |  |  |  |  |  |  |  |
| builds | geolibre@. |  |  | . | pwsh, -NoProfile, -ExecutionPolicy, Bypass, -File, packaging/msix/build-msix.ps1 | project | dichiarato | package.json:65 | "msix:build": | Packages the built Windows Tauri binary as a Microsoft Store MSIX package. |  |  |  |  |  | not measured |  |  |  |  | .github/workflows/release.yml:187, .github/workflows/msix-store.yml:49 |  |  |  |  |  |  |
| builds | geolibre@. |  |  | . | pwsh, -NoProfile, -ExecutionPolicy, Bypass, -File, packaging/portable/build-portable.ps1 | project | dichiarato | package.json:66 | "portable:build": | Packages the built Windows Tauri binary as a portable archive. |  |  |  |  |  | not measured |  |  |  |  | .github/workflows/release.yml:205 |  |  |  |  |  |  |
| builds | geolibre@. |  |  | . | zensical, build, --strict | ci | dichiarato | .github/workflows/pages.yml:146 | zensical build --strict | Builds the GeoLibre documentation static site with strict link/config validation. |  |  |  |  |  | not measured |  |  | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "-r", "requirements-docs.txt"], "declared_in": ".github/workflows/pages.yml:38"}]` |  | .github/workflows/pr-preview.yml:150 |  |  |  |  |  |  |
| tests | geolibre@. |  |  | . | node, --import, tsx, --test, tests/*.test.ts | project | dichiarato | package.json:25 | "test:frontend": | Runs the 1,170 Node built-in unit tests covering the desktop app, workspace packages, plugins, workers, and Chrome extension. |  |  |  |  |  | not measured | node:test | unit |  | geolibre-desktop@apps/geolibre-desktop, geolibre-mcp-app, @geolibre/collab-core, @geolibre/core, @geolibre/embed, @geolibre/layer-limiter, @geolibre/map, @geolibre/plugins, @geolibre/processing, @geolibre/ui, geolibre-ai-proxy-worker, geolibre-collab-worker, geolibre-collab-node, geolibre-tiles-worker, geolibre-viewer-worker, extensions/geolibre-chrome |  |  |  |  |  |  |  |
| tests | geolibre@. |  |  | . | node, scripts/coverage-check.mjs | project | dichiarato | package.json:26 | "test:frontend:coverage": | Runs the frontend unit test suite with V8 coverage enforcement. |  |  |  |  |  | not measured | node:test | unit |  |  |  |  |  |  |  |  |  |
| tests | geolibre@. | Web app |  | . | playwright, test | project | dichiarato | package.json:35 | "test:e2e": | Runs the default Playwright browser E2E test projects (core, core-engines, features) against Vite preview on port 4173. |  |  | web |  |  | not measured | playwright | ui |  | geolibre-desktop@apps/geolibre-desktop |  | 4173 | playwright.config.ts:6 | playwright.config.ts:77 |  |  |  |
| tests | geolibre@. | Web app |  | . | playwright, test, --project=core, --project=core-engines | project | dichiarato | package.json:36 | "test:e2e:core": | Runs the per-commit Playwright core and multi-engine smoke specs. |  |  | web |  |  | not measured | playwright | ui |  | geolibre-desktop@apps/geolibre-desktop |  | 4173 | playwright.config.ts:6 | playwright.config.ts:122 |  |  |  |
| tests | geolibre@. | Web app |  | . | npm, run, test:e2e:core | ci | dichiarato | .github/workflows/ci.yml:227 | npm run test:e2e:core | Runs the Playwright core and core-engines E2E gate in GitHub Actions. |  |  | web |  |  | not measured | playwright | ui | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/ci.yml:205"}, {"root": ".", "argv": ["npx", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/ci.yml:220"}]` | geolibre-desktop@apps/geolibre-desktop |  | 4173 | playwright.config.ts:6 |  |  |  |  |
| tests | geolibre@. | Web app |  | . | playwright, test, --project=features | project | dichiarato | package.json:37 | "test:e2e:features": | Runs the extended Playwright feature regression E2E specs. |  |  | web |  |  | not measured | playwright | ui |  | geolibre-desktop@apps/geolibre-desktop |  | 4173 | playwright.config.ts:6 | playwright.config.ts:135 |  |  |  |
| tests | geolibre@. | Web app |  | . | npm, run, test:e2e, --, --project=features, --shard=${{ matrix.shard }}/4, --workers=1 | ci | dichiarato | .github/workflows/e2e-full.yml:101 | npm run test:e2e -- --project=features | Runs sharded nightly Playwright feature E2E specs in GitHub Actions. |  |  | web |  |  | not measured | playwright | ui | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/e2e-full.yml:69"}, {"root": ".", "argv": ["npx", "playwright", "install", "--with-deps", "chromium"], "declared_in": ".github/workflows/e2e-full.yml:84"}]` | geolibre-desktop@apps/geolibre-desktop |  | 4173 | playwright.config.ts:6 |  | yes |  |  |
| tests | geolibre@. | Web app |  | . | playwright, test, -c, e2e/enterprise-sso/playwright.config.ts | project | dichiarato | package.json:38 | "test:e2e:sso": | Runs the enterprise OIDC SSO browser E2E spec against local geolibre-server-api (port 8000) and Keycloak (port 8443). |  |  | web | `{"services": [{"name": "geolibre-server-api", "at": "e2e/enterprise-sso/playwright.config.ts:78"}, {"name": "keycloak", "at": "e2e/enterprise-sso/playwright.config.ts:19"}]}` |  | not measured | playwright | ui |  | geolibre-desktop@apps/geolibre-desktop |  | 4173 | e2e/enterprise-sso/playwright.config.ts:11 | e2e/enterprise-sso/playwright.config.ts:31 |  |  |  |
| tests | geolibre@. | Web app |  | . | npm, run, test:e2e:sso | ci | dichiarato | .github/workflows/e2e-full.yml:200 | npm run test:e2e:sso | Runs the nightly enterprise OIDC SSO Playwright test after starting Keycloak and geolibre-server-api. |  |  | web |  |  | not measured | playwright | ui | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/e2e-full.yml:143"}, {"root": ".", "argv": ["python", "-m", "pip", "install", "-e", "backend/geolibre_server_api[test]"], "declared_in": ".github/workflows/e2e-full.yml:170"}]` | geolibre-desktop@apps/geolibre-desktop |  | 4173 | e2e/enterprise-sso/playwright.config.ts:11 |  |  |  |  |
| tests | geolibre@. | Web app |  | . | playwright, test, -c, e2e/preview/playwright.config.ts | project | dichiarato | package.json:39 | "test:e2e:preview": | Runs the Playwright smoke test against an already-deployed web app URL in PREVIEW_URL. |  |  | web | `{"env": [{"name": "PREVIEW_URL", "at": "e2e/preview/playwright.config.ts:19"}]}` |  | not measured | playwright | ui |  | geolibre-desktop@apps/geolibre-desktop |  |  |  | e2e/preview/playwright.config.ts:27 |  |  |  |
| tests | geolibre@. | Web app |  | . | npm, run, test:e2e:preview | ci | dichiarato | .github/workflows/pr-preview-deploy.yml:251 | npm run test:e2e:preview | Runs the deployed PR preview Playwright smoke test in Cloudflare preview workflow. |  |  | web | `{"env": [{"name": "PREVIEW_URL", "at": "e2e/preview/playwright.config.ts:19"}]}` |  | not measured | playwright | ui |  | geolibre-desktop@apps/geolibre-desktop |  |  |  |  |  |  |  |
| tests | geolibre@. |  |  | . | npm, run, typecheck, -w, geolibre-viewer-worker, &&, npm, run, typecheck, -w, geolibre-collab-worker, &&, npm, run, typecheck, -w, geolibre-collab-node, &&, npm, test, -w, geolibre-collab-node, &&, npm, run, typecheck, -w, geolibre-tiles-worker, &&, npm, run, typecheck, -w, geolibre-ai-proxy-worker | project | dichiarato | package.json:34 | "test:worker": | Type-checks all five workers and runs geolibre-collab-node unit tests. |  |  |  |  |  | not measured | node:test | unit |  | geolibre-collab-node |  |  |  |  | yes |  |  |
| prepares | geolibre-desktop@apps/geolibre-desktop |  |  | apps/geolibre-desktop | npm, run, build, -w, @geolibre/embed, &&, node, ../../scripts/build-jupyterlite.mjs, --if-missing | project | dichiarato | apps/geolibre-desktop/package.json:8 | "predev": | Builds @geolibre/embed and ensures JupyterLite assets exist before starting Vite dev. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | yes |  |  |
| prepares | geolibre-desktop@apps/geolibre-desktop |  |  | apps/geolibre-desktop | npm, run, build, -w, @geolibre/embed, &&, node, ../../scripts/build-jupyterlite.mjs | project | dichiarato | apps/geolibre-desktop/package.json:9 | "prebuild": | Builds @geolibre/embed and regenerates JupyterLite assets before building the web app. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | yes |  |  |
| starts | geolibre-desktop@apps/geolibre-desktop | Web app |  | apps/geolibre-desktop | vite | project | dichiarato | apps/geolibre-desktop/package.json:7 | "dev": "vite" | Starts the Vite development server for the GeoLibre web app on 127.0.0.1:5173. |  |  | web |  |  | not measured |  |  |  |  |  | 5173 | apps/geolibre-desktop/vite.config.ts:1154 |  |  |  |  |
| starts | geolibre-desktop@apps/geolibre-desktop | Web app |  | apps/geolibre-desktop | vite, preview | project | dichiarato | apps/geolibre-desktop/package.json:11 | "preview": "vite preview" | Serves the built production web bundle locally via Vite preview (default port 4173). |  |  | web |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | geolibre-desktop@apps/geolibre-desktop | Desktop and mobile shell |  | apps/geolibre-desktop | tauri, dev | project | dichiarato | apps/geolibre-desktop/package.json:13 | "tauri:dev": "tauri dev" | Starts the Tauri desktop window loading the local Vite dev server at http://localhost:5173. |  |  | webview |  |  | not measured |  |  |  |  |  | 5173 | apps/geolibre-desktop/src-tauri/tauri.conf.json:8 |  |  |  |  |
| builds | geolibre-desktop@apps/geolibre-desktop |  |  | apps/geolibre-desktop | tsc, -b, &&, vite, build | project | dichiarato | apps/geolibre-desktop/package.json:10 | "build": "tsc -b && vite build" | Type-checks TypeScript project references and builds the production Vite bundle for geolibre-desktop. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | yes |  |  |
| builds | geolibre-desktop@apps/geolibre-desktop |  |  | . | npm, run, build, -w, geolibre-desktop | ci | dichiarato | .github/workflows/pages.yml:106 | npm run build -w geolibre-desktop | Builds the production geolibre-desktop web app for GitHub Pages and hosted deployments. |  |  |  |  |  | not measured |  |  |  |  | .github/workflows/web-deploy.yml:102, .github/workflows/studio-deploy.yml:83, .github/workflows/pr-preview.yml:125 |  |  |  |  |  |  |
| prepares | geolibre-desktop@apps/geolibre-desktop |  |  | apps/geolibre-desktop | npx, tauri, android, init | ci | dichiarato | .github/workflows/android.yml:123 | npx tauri android init | Generates the Android Gradle scaffold under src-tauri/gen/android. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | geolibre-desktop@apps/geolibre-desktop |  |  | apps/geolibre-desktop | node, ../../scripts/pin-android-sdk.mjs | ci | dichiarato | .github/workflows/android.yml:127 | node ../../scripts/pin-android-sdk.mjs | Pins compileSdk/targetSdk/minSdk versions in the generated Android project. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | geolibre-desktop@apps/geolibre-desktop |  |  | apps/geolibre-desktop | npx, tauri, android, build, --apk, --split-per-abi | ci | dichiarato | .github/workflows/android.yml:179 | npx tauri android build --apk --split-per-abi | Builds per-ABI Android APKs for GeoLibre mobile. |  |  |  |  |  | not measured |  |  | `[{"root": "apps/geolibre-desktop", "argv": ["npx", "tauri", "android", "init"], "declared_in": ".github/workflows/android.yml:123"}, {"root": "apps/geolibre-desktop", "argv": ["node", "../../scripts/pin-android-sdk.mjs"], "declared_in": ".github/workflows/android.yml:127"}]` |  |  |  |  |  |  |  |  |
| builds | geolibre-desktop@apps/geolibre-desktop |  |  | apps/geolibre-desktop | npx, tauri, android, build, --aab | ci | dichiarato | .github/workflows/android.yml:254 | npx tauri android build --aab | Builds the Android App Bundle (.aab) for Play Store distribution. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | geolibre-desktop@apps/geolibre-desktop |  |  | apps/geolibre-desktop | npx, tauri, ios, init | ci | dichiarato | .github/workflows/ios.yml:177 | npx tauri ios init | Generates the iOS XcodeGen/Xcode scaffold under src-tauri/gen/apple. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | geolibre-desktop@apps/geolibre-desktop |  |  | apps/geolibre-desktop | npx, tauri, ios, build, --no-sign | ci | dichiarato | .github/workflows/ios.yml:392 | npx tauri ios build --no-sign | Builds the unsigned iOS application archive for GeoLibre mobile. |  |  |  |  |  | not measured |  |  | `[{"root": "apps/geolibre-desktop", "argv": ["npx", "tauri", "ios", "init"], "declared_in": ".github/workflows/ios.yml:177"}]` |  |  |  |  |  |  |  |  |
| builds | geolibre-desktop@apps/geolibre-desktop |  |  | . | cargo, check, --manifest-path, apps/geolibre-desktop/src-tauri/Cargo.toml | project | dichiarato | package.json:40 | cargo check --manifest-path apps/geolibre-desktop/src-tauri/Cargo.toml | Type-checks the Rust Tauri desktop crate without producing a full binary. |  |  |  |  | Runs against apps/geolibre-desktop/src-tauri/Cargo.toml (Rust crate sharing the name geolibre-desktop). | not measured |  |  |  |  | .github/workflows/ci.yml:415 |  |  |  |  |  |  |
| builds | geolibre-desktop@apps/geolibre-desktop |  |  | . | cargo, build, --manifest-path, apps/geolibre-desktop/src-tauri/Cargo.toml, --features, tauri/custom-protocol | ci | dichiarato | .github/workflows/ci.yml:476 | cargo build --manifest-path apps/geolibre-desktop/src-tauri/Cargo.toml --features tauri/custom-protocol | Builds the native Tauri desktop binary with custom-protocol assets embedded for startup smoke verification. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | geolibre-desktop@apps/geolibre-desktop/src-tauri |  |  | apps/geolibre-desktop/src-tauri | cargo, build, --lib, --release, --target, aarch64-apple-ios | ci | dichiarato | .github/workflows/ios.yml:308 | cargo build --lib --release --target aarch64-apple-ios | Compiles the Rust Tauri static library for iOS arm64. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | geolibre-desktop@apps/geolibre-desktop |  |  | . | cargo, test, --manifest-path, apps/geolibre-desktop/src-tauri/Cargo.toml, --lib | ci | dichiarato | .github/workflows/ci.yml:462 | cargo test --manifest-path apps/geolibre-desktop/src-tauri/Cargo.toml --lib | Runs the Rust library unit tests inside apps/geolibre-desktop/src-tauri/src/. |  |  |  |  | Targets the Rust crate at apps/geolibre-desktop/src-tauri. | not measured | cargo test | unit |  |  |  |  |  |  |  |  |  |
| tests | geolibre-desktop@apps/geolibre-desktop | Desktop and mobile shell |  | . | xvfb-run, -a, scripts/desktop-launch-smoke.sh, apps/geolibre-desktop/src-tauri/target/debug/geolibre-desktop, 20 | ci | dichiarato | .github/workflows/ci.yml:479 | xvfb-run -a scripts/desktop-launch-smoke.sh | Launches the built Tauri desktop binary under Xvfb and verifies it stays alive without startup crashes for 20 seconds. |  |  | webview |  |  | not measured | bash | ui | `[{"root": ".", "argv": ["cargo", "build", "--manifest-path", "apps/geolibre-desktop/src-tauri/Cargo.toml", "--features", "tauri/custom-protocol"], "declared_in": ".github/workflows/ci.yml:476"}]` |  |  |  |  |  |  |  |  |
| prepares | geolibre-mcp-app |  |  | apps/geolibre-mcp-app | node, scripts/bundle-maplibre-worker.mjs | project | dichiarato | apps/geolibre-mcp-app/package.json:6 | "prebuild": | Pre-bundles the MapLibre Web Worker inline for the single-file MCP preview HTML. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | geolibre-mcp-app |  |  | apps/geolibre-mcp-app | tsc, --noEmit, -p, ., &&, vite, build | project | dichiarato | apps/geolibre-mcp-app/package.json:7 | "build": "tsc --noEmit -p . && vite build" | Type-checks and builds the single-file MCP map preview HTML (show-map.html). |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | yes |  |  |
| builds | @geolibre/core |  |  | packages/core | tsdown, src/index.ts, src/worker-safe.ts, src/geodesic.ts, --format, esm, --dts | project | dichiarato | packages/core/package.json:53 | "build": "tsdown | Builds ESM and TypeScript declaration bundles for @geolibre/core. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @geolibre/embed |  |  | packages/embed | tsc, -p, tsconfig.build.json | project | dichiarato | packages/embed/package.json:41 | "build": "tsc -p tsconfig.build.json" | Compiles the @geolibre/embed SDK TypeScript package. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @geolibre/map |  |  | packages/map | tsdown, src/headless.ts, src/globe-fit-bounds.ts, src/derived-geometry.ts, src/pmtiles-layer.ts, src/style-import.ts, src/mapbox-style-export.ts, src/style-layer-ids.ts, src/tile-request-headers.ts, src/layer-labels.ts, src/map-capture.ts, src/arcgis-sdk.ts, src/arcgis-control-adapters.ts, src/zarr-source.ts, src/kerchunk-reference-store.ts, src/epsg-proj4.ts, src/geojson-source-data.ts, --format, esm, --dts | project | dichiarato | packages/map/package.json:124 | "build": "tsdown | Builds headless ESM and declaration outputs for @geolibre/map. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @geolibre/core |  |  | . | npm, run, build, -w, @geolibre/core, -w, @geolibre/map | ci | dichiarato | .github/workflows/publish-packages.yml:40 | npm run build -w @geolibre/core -w @geolibre/map | Builds @geolibre/core and @geolibre/map before npm publishing. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | geolibre-ai-proxy-worker |  |  | workers/ai-proxy | wrangler, types | project | dichiarato | workers/ai-proxy/package.json:7 | "types": "wrangler types" | Generates Cloudflare Worker Env TypeScript definitions from wrangler.jsonc. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | geolibre-ai-proxy-worker |  |  | workers/ai-proxy | wrangler, deploy, --dry-run | project | dichiarato | workers/ai-proxy/package.json:8 | "deploy:dry-run": | Bundles and validates the AI proxy Cloudflare Worker without deploying. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | geolibre-collab-worker |  |  | workers/collab | wrangler, dev | project | dichiarato | workers/collab/package.json:8 | "dev": "wrangler dev" | Runs the Cloudflare Durable Objects collaboration worker locally via Wrangler. |  |  |  |  |  | not measured |  |  |  |  |  | 8787 | docs/collaboration.md:462 |  |  |  |  |
| builds | geolibre-collab-node |  |  | workers/collab-node | esbuild, src/server.ts, --bundle, --platform=node, --format=esm, --target=node22, --external:ws, --outfile=dist/server.js | project | dichiarato | workers/collab-node/package.json:7 | "build": "esbuild | Bundles the self-hosted Node.js collaboration relay into dist/server.js. |  |  |  |  |  | not measured |  |  |  |  | workers/collab-node/Dockerfile:11 |  |  |  |  |  |  |
| builds | geolibre-collab-node |  |  | . | docker, build, -f, workers/collab-node/Dockerfile, -t, geolibre-collab:ci, . | ci | dichiarato | .github/workflows/ci.yml:266 | docker build -f workers/collab-node/Dockerfile -t geolibre-collab:ci . | Builds the self-hosted Node.js collaboration relay Docker image in CI. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | geolibre-collab-node |  |  | workers/collab-node | node, --import, tsx, --test, test/*.test.ts | project | dichiarato | workers/collab-node/package.json:9 | "test": "node --import tsx --test test/*.test.ts" | Runs the Node collaboration server and SQLite session store unit tests. |  |  |  |  |  | not measured | node:test | unit |  |  |  |  |  |  |  |  |  |
| tests | geolibre-collab-node |  |  | . | node, workers/collab-node/scripts/smoke.mjs, http://127.0.0.1:8787 | ci | dichiarato | .github/workflows/ci.yml:272 | node workers/collab-node/scripts/smoke.mjs http://127.0.0.1:8787 | Runs the container smoke test against a live geolibre-collab-node container on port 8787. |  |  |  |  |  | not measured | node | integration | `[{"root": ".", "argv": ["docker", "build", "-f", "workers/collab-node/Dockerfile", "-t", "geolibre-collab:ci", "."], "declared_in": ".github/workflows/ci.yml:266"}, {"root": ".", "argv": ["docker", "run", "-d", "--name", "collab", "-p", "8787:8787", "geolibre-collab:ci"], "declared_in": ".github/workflows/ci.yml:269"}]` |  |  |  |  |  |  |  |  |
| starts | geolibre-collab-node |  |  | workers/collab-node | node, dist/server.js | project | dichiarato | workers/collab-node/package.json:10 | "start": "node dist/server.js" | Starts the self-hosted Node.js collaboration WebSocket relay on port 8787. |  |  |  |  |  | not measured |  |  | `[{"root": "workers/collab-node", "argv": ["npm", "run", "build"], "declared_in": "workers/collab-node/package.json:7"}]` |  | workers/collab-node/Dockerfile:61 | 8787 | workers/collab-node/src/server.ts:1186 |  |  |  |  |
| starts | geolibre-collab-node |  |  | . | docker, run, -d, --name, collab, -p, 8787:8787, geolibre-collab:ci | ci | dichiarato | .github/workflows/ci.yml:269 | docker run -d --name collab -p 8787:8787 geolibre-collab:ci | Starts the built geolibre-collab-node container on port 8787 for smoke verification. |  |  |  |  |  | not measured |  |  |  |  |  | 8787 | .github/workflows/ci.yml:269 |  |  |  |  |
| starts | geolibre-tiles-worker |  |  | workers/tiles | wrangler, dev | project | dichiarato | workers/tiles/package.json:7 | "dev": "wrangler dev" | Runs the geospatial tile, Overpass, Earthdata, catalog, and live-feed relay Cloudflare Worker locally. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | @tauri-apps/plugin-geolocation |  |  | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation | rollup, -c | project | dichiarato | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/package.json:21 | "build": "rollup -c" | Builds the vendored JS bindings of tauri-plugin-geolocation (unused by root workspace). |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | laz-encoder |  |  | packages/plugins/src/plugins/point-cloud-annotation/laz-encoder/crate | wasm-pack, build, --target, web, --release, --out-dir, ../pkg-build | project | dichiarato | packages/plugins/src/plugins/point-cloud-annotation/laz-encoder/README.md:19 | wasm-pack build --target web --release --out-dir ../pkg-build | Compiles the Rust laz-encoder crate into WebAssembly for the point-cloud-annotation plugin. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  | yes |  |
| tests | geolibre-native-document-copy-tests |  |  | . | cargo, test, --locked, --manifest-path, tests/native-document-copy/Cargo.toml | project | dichiarato | package.json:41 | "test:native-document-copy": | Runs the Linux Cargo unit tests exercising vendor/tauri-plugin-dialog/src/ios_data_copy.rs. |  |  |  |  |  | not measured | cargo test | unit |  | tauri-plugin-dialog@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog | .github/workflows/ci.yml:415 |  |  |  |  |  |  |
| tests | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth/android |  |  | apps/geolibre-desktop/src-tauri/gen/android | ./gradlew, :tauri-plugin-gnss-bluetooth:testDebugUnitTest | convention | dichiarato | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth/android/build.gradle.kts:26 | testImplementation("junit:junit:4.13.2") | Runs the Android JUnit tests for tauri-plugin-gnss-bluetooth (NtripClientTest). |  |  |  |  |  | not measured | gradle | unit | `[{"root": "apps/geolibre-desktop", "argv": ["npx", "tauri", "android", "init"], "declared_in": ".github/workflows/android.yml:123"}]` |  |  |  |  |  |  |  | apps/geolibre-desktop/src-tauri/plugins/tauri-plugin-gnss-bluetooth/android/src/test/java/NtripClientTest.kt |
| tests | apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/android |  |  | apps/geolibre-desktop/src-tauri/gen/android | ./gradlew, :tauri-plugin-dialog:testDebugUnitTest, --tests, app.tauri.dialog.DocumentCopyBatchTest | ci | dichiarato | .github/workflows/android.yml:185 | ./gradlew :tauri-plugin-dialog:testDebugUnitTest --tests app.tauri.dialog.DocumentCopyBatchTest | Runs the Android JUnit test for patched tauri-plugin-dialog document copy batching. |  |  |  |  |  | not measured | gradle | unit | `[{"root": "apps/geolibre-desktop", "argv": ["npx", "tauri", "android", "init"], "declared_in": ".github/workflows/android.yml:123"}]` |  |  |  |  |  |  |  |  |
| tests | tauri-plugin-dialog@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/ios |  |  | . | bash, scripts/test-ios-picker-policy.sh | ci | dichiarato | .github/workflows/ci.yml:494 | bash scripts/test-ios-picker-policy.sh | Compiles and executes Swift unit tests for FilePickerPolicy.swift in patched tauri-plugin-dialog/ios. |  |  |  |  | Targets the SwiftPM package at apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/ios. | not measured | swiftc | unit |  |  | .github/workflows/ios.yml:124 |  |  |  |  |  |  |
| tests | tauri-plugin-dialog@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/ios |  |  | . | bash, scripts/test-ios-picker-policy.sh | project | dichiarato | package.json:42 | "test:ios-picker-policy": | Compiles and runs the iOS dialog file-picker policy Swift tests locally. |  |  |  |  | Targets the SwiftPM package at apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-dialog/ios. | not measured | swiftc | unit |  |  |  |  |  |  |  |  |  |
| builds | extensions/geolibre-chrome |  |  | . | node, scripts/package-chrome-extension.mjs | project | dichiarato | package.json:19 | "build:chrome-extension": | Packages the MV3 Chrome browser extension archive into dist/. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | extensions/geolibre-chrome |  |  | . | npm, run, build:chrome-extension | ci | dichiarato | .github/workflows/release.yml:40 | npm run build:chrome-extension | Packages the Chrome browser extension zip during release workflows. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | extensions/geolibre-chrome |  |  | . | node, scripts/package-chrome-extension.mjs, --target=firefox | project | dichiarato | package.json:20 | "build:firefox-extension": | Packages the Firefox-compatible WebExtension archive into dist/. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | geolibre-server |  |  | . | python, -m, pip, install, -e, backend/geolibre_server[test] | ci | dichiarato | .github/workflows/ci.yml:373 | python -m pip install -e "backend/geolibre_server[test]" | Installs the processing sidecar in editable mode with all optional geospatial/ML test extras. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | geolibre-server |  |  | . | python, -m, pip, install, -e, backend/geolibre_server[dev,mssql] | ci | dichiarato | .github/workflows/ci.yml:536 | python -m pip install -e "backend/geolibre_server[dev,mssql]" | Installs the processing sidecar with SQL Server pyodbc/azure-identity extras for MSSQL integration tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | geolibre-server |  |  | . | uv, lock, --check, --project, backend/geolibre_server | ci | dichiarato | .github/workflows/ci.yml:386 | uv lock --check --project backend/geolibre_server | Verifies backend/geolibre_server/uv.lock matches pyproject.toml for bundled desktop installs. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | geolibre-server |  |  | . | pip, install, --no-cache-dir, /opt/geolibre_server | project | dichiarato | Dockerfile:146 | pip install --no-cache-dir /opt/geolibre_server | Installs geolibre-server inside the self-hosted runtime Docker image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | geolibre-server |  |  | . | python, -m, pytest, backend/geolibre_server/tests | project | dichiarato | package.json:27 | "test:backend": | Runs the 29 processing sidecar pytest modules. |  |  |  |  |  | not measured | pytest | unit |  |  |  |  |  |  |  |  |  |
| tests | geolibre-server |  |  | . | python, -m, pytest, backend/geolibre_server/tests, --cov=geolibre_server, --cov-report=term-missing, --cov-fail-under=76 | project | dichiarato | package.json:28 | "test:backend:coverage": | Runs the processing sidecar pytest suite with a 76% coverage floor. |  |  |  |  |  | not measured | pytest | unit |  |  |  |  |  |  |  |  |  |
| tests | geolibre-server |  |  | . | python, -m, pytest, backend/geolibre_server/tests/test_mssql.py, -rs | ci | dichiarato | .github/workflows/ci.yml:545 | python -m pytest backend/geolibre_server/tests/test_mssql.py -rs | Runs the live Microsoft SQL Server 2022 spatial bridge integration tests. |  |  |  | `{"services": [{"name": "mssql", "at": ".github/workflows/ci.yml:504"}], "env": [{"name": "GEOLIBRE_TEST_MSSQL_SERVER", "at": ".github/workflows/ci.yml:539"}, {"name": "GEOLIBRE_TEST_MSSQL_DATABASE", "at": ".github/workflows/ci.yml:540"}, {"name": "GEOLIBRE_TEST_MSSQL_USER", "at": ".github/workflows/ci.yml:541"}, {"name": "GEOLIBRE_TEST_MSSQL_PASSWORD", "at": ".github/workflows/ci.yml:542"}, {"name": "GEOLIBRE_TEST_MSSQL_REQUIRED", "at": ".github/workflows/ci.yml:543"}, {"name": "GEOLIBRE_MSSQL_HOSTS", "at": ".github/workflows/ci.yml:544"}]}` |  | not measured | pytest | integration | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "-e", "backend/geolibre_server[dev,mssql]"], "declared_in": ".github/workflows/ci.yml:536"}]` |  |  |  |  |  |  |  |  |
| starts | geolibre-server |  |  | backend/geolibre_server | geolibre-server | project | dichiarato | backend/geolibre_server/pyproject.toml:77 | geolibre-server = "geolibre_server.app.main:run" | Starts the FastAPI processing sidecar on 127.0.0.1:8765 with reload enabled. |  |  |  |  |  | not measured |  |  |  |  |  | 8765 | backend/geolibre_server/geolibre_server/app/main.py:208 |  |  |  |  |
| starts | geolibre-server |  | docker/entrypoint.sh | backend/geolibre_server | python, -m, uvicorn, geolibre_server.app.main:app, --host, 127.0.0.1, --port, 8765 | project | dichiarato | docker/entrypoint.sh:664 | python -m uvicorn geolibre_server.app.main:app | Starts the processing sidecar behind Nginx inside the Docker runtime container. |  |  |  |  |  | not measured |  |  |  |  |  | 8765 | docker/entrypoint.sh:665 |  |  |  |  |
| prepares | geolibre-server-api |  |  | backend/geolibre_server_api | pip, install, --no-cache-dir, .[postgres,s3,migrations] | project | dichiarato | backend/geolibre_server_api/Dockerfile:7 | pip install --no-cache-dir ".[postgres,s3,migrations]" | Installs geolibre-server-api with PostgreSQL, S3, and Alembic migration extras. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | geolibre-server-api |  |  | . | python, -m, pip, install, -e, backend/geolibre_server_api[test] | ci | dichiarato | .github/workflows/ci.yml:374 | python -m pip install -e "backend/geolibre_server_api[test]" | Installs geolibre-server-api in editable mode with test extras. |  |  |  |  |  | not measured |  |  |  |  | .github/workflows/e2e-full.yml:170 |  |  |  |  |  |  |
| prepares | geolibre-server-api |  |  | . | python, -m, pip, install, -e, backend/geolibre_server_api[test,postgres] | ci | dichiarato | .github/workflows/ci.yml:581 | python -m pip install -e "backend/geolibre_server_api[test,postgres]" | Installs geolibre-server-api with PostgreSQL psycopg extras for concurrency integration tests. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | geolibre-server-api |  |  | backend/geolibre_server_api | alembic, upgrade, head | convention | dichiarato | backend/geolibre_server_api/alembic.ini:2 | script_location = %(here)s/alembic | Applies Alembic schema migrations to the database configured in GEOLIBRE_DATABASE_URL or alembic.ini. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | geolibre-server-api |  |  | backend/geolibre_server_api | docker, build, . | convention | dichiarato | backend/geolibre_server_api/Dockerfile:1 | FROM python:3.13-slim | Builds the geolibre-server-api Docker container image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | geolibre-server-api |  |  | . | python, -m, pytest, backend/geolibre_server_api/tests | project | dichiarato | package.json:29 | "test:server-api": | Runs the 27 projects-and-identity API pytest modules (excluding postgres and oidc_interop markers). |  |  |  |  |  | not measured | pytest | unit |  |  |  |  |  | backend/geolibre_server_api/pyproject.toml:32 |  |  |  |
| tests | geolibre-server-api |  |  | . | python, -m, pytest, backend/geolibre_server_api/tests, --cov=geolibre_server_api, --cov-report=term-missing, --cov-fail-under=87 | project | dichiarato | package.json:30 | "test:server-api:coverage": | Runs the projects-and-identity API pytest suite with an 87% coverage floor. |  |  |  |  |  | not measured | pytest | unit |  |  |  |  |  |  |  |  |  |
| tests | geolibre-server-api |  |  | . | python, -m, pytest, backend/geolibre_server_api/tests, -m, postgres | ci | dichiarato | .github/workflows/ci.yml:589 | python -m pytest backend/geolibre_server_api/tests -m postgres | Runs the PostgreSQL row-locking and identity concurrency integration tests. |  |  |  | `{"services": [{"name": "postgres", "at": ".github/workflows/ci.yml:557"}], "env": [{"name": "GEOLIBRE_TEST_POSTGRES_URL", "at": ".github/workflows/ci.yml:588"}]}` |  | not measured | pytest | integration | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "-e", "backend/geolibre_server_api[test,postgres]"], "declared_in": ".github/workflows/ci.yml:581"}]` |  |  |  |  |  |  |  |  |
| tests | geolibre-server-api |  |  | . | python, -m, pytest, backend/geolibre_server_api/tests, -m, oidc_interop | ci | dichiarato | .github/workflows/ci.yml:618 | python -m pytest backend/geolibre_server_api/tests -m oidc_interop | Runs OIDC discovery, JWKS, and token exchange interoperability tests against a local TLS mock OIDC IdP. |  |  |  | `{"services": [{"name": "mock-idp", "at": ".github/workflows/ci.yml:608"}], "env": [{"name": "GEOLIBRE_TEST_OIDC_ISSUER", "at": ".github/workflows/ci.yml:614"}, {"name": "GEOLIBRE_OIDC_CA_BUNDLE", "at": ".github/workflows/ci.yml:615"}, {"name": "GEOLIBRE_OIDC_ALLOWED_NETWORKS", "at": ".github/workflows/ci.yml:617"}]}` |  | not measured | pytest | integration |  |  |  |  |  |  |  |  |  |
| starts | geolibre-server-api |  |  | backend/geolibre_server_api | geolibre-server-api | project | dichiarato | backend/geolibre_server_api/Dockerfile:25 | CMD ["geolibre-server-api"] | Starts the FastAPI projects, gallery, OAuth2/PKCE, OIDC SSO, and SCIM 2.0 API on port 8000. |  |  |  |  |  | not measured |  |  |  |  | backend/geolibre_server_api/pyproject.toml:23, .github/workflows/e2e-full.yml:196 | 8000 | backend/geolibre_server_api/geolibre_server_api/main.py:4313 |  |  |  |  |
| prepares | geolibre@. |  |  | . | python, -m, pip, install, anywidget, traitlets, pytest, pytest-cov, mcp>=2.0, httpcore[asyncio]>=1.0.9,<2, dash>=2.16, laspy[lazrs]>=2.5, numpy>=1.24, h5py>=3.8, jupyter-server | ci | dichiarato | .github/workflows/publish-python.yml:57 | python -m pip install anywidget traitlets pytest pytest-cov | Installs runtime and optional test dependencies for the geolibre Python package in CI. |  |  |  |  | Targets the Python package under python/ (sharing manifest name geolibre). | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | geolibre@. |  |  | . | python, -m, pip, install, build | ci | dichiarato | .github/workflows/publish-python.yml:99 | python -m pip install build | Installs PyPA build before building the Python wheel and sdist. |  |  |  |  | Targets the Python package under python/. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | geolibre@python |  |  | python | python, -m, build | ci | dichiarato | .github/workflows/publish-python.yml:103 | run: python -m build | Builds the geolibre Python sdist and wheel, triggering hatch_build.py to embed web and MCP preview assets. |  |  |  |  | Targets the Python package under python/. | not measured |  |  | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/publish-python.yml:96"}, {"root": ".", "argv": ["python", "-m", "pip", "install", "build"], "declared_in": ".github/workflows/publish-python.yml:99"}]` |  |  |  |  |  |  |  |  |
| tests | geolibre@. |  |  | . | python, -m, pytest, python/tests | project | dichiarato | package.json:31 | "test:python": | Runs the 34 pytest modules of the geolibre Python package (Jupyter widget, Dash, HTML export, MCP tools). |  |  |  |  | Targets the Python package under python/. | not measured | pytest | unit |  |  |  |  |  | python/pyproject.toml:98 |  |  |  |
| tests | geolibre@. |  |  | . | python, -m, pytest, python/tests, --cov=geolibre, --cov-config=python/pyproject.toml, --cov-report=term-missing | ci | dichiarato | .github/workflows/publish-python.yml:63 | python -m pytest python/tests --cov=geolibre | Runs the geolibre Python package tests with an 88% coverage floor in CI. |  |  |  |  | Targets the Python package under python/. | not measured | pytest | unit |  |  | package.json:32 |  |  |  |  |  |  |
| starts | geolibre@python | Python package |  | python | geolibre-mcp | project | dichiarato | python/pyproject.toml:57 | geolibre-mcp = "geolibre.mcp:main" | Starts the GeoLibre MCP server over stdio (or HTTP when configured) exposing 104 map authoring and live desktop control tools. |  |  |  |  | Targets the Python package under python/. Runs as an MCP stdio server without a fixed listening port. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | apps/geolibre-desktop/jupyterlite |  |  | . | pip, install, --no-cache-dir, -r, apps/geolibre-desktop/jupyterlite/requirements.txt | project | dichiarato | Dockerfile:43 | pip install --no-cache-dir -r apps/geolibre-desktop/jupyterlite/requirements.txt | Installs jupyterlite-core and jupyterlite-pyodide-kernel required to build the embedded JupyterLite site. |  |  |  |  |  | not measured |  |  |  |  | .github/workflows/pages.yml:35, .github/workflows/web-deploy.yml:53, .github/workflows/studio-deploy.yml:77 |  |  |  |  |  |  |
| builds | docker |  |  | . | docker, build, . | convention | dichiarato | Dockerfile:5 | FROM --platform=$BUILDPLATFORM node:22-bookworm-slim AS build | Builds the multi-stage self-hosted GeoLibre web + Nginx + processing sidecar container image. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | docker | Web app |  | . | /usr/local/bin/entrypoint.sh | project | dichiarato | Dockerfile:210 | CMD ["/usr/local/bin/entrypoint.sh"] | Container entrypoint generating deployment.json, runtime config, optional Basic Auth, and starting the sidecar and Nginx on port 80. |  |  | web |  |  | not measured |  |  |  |  |  | 80 | Dockerfile:203 |  |  |  |  |
| starts | docker | Web app | docker/entrypoint.sh | . | nginx, -g, daemon off; | project | dichiarato | docker/entrypoint.sh:670 | exec nginx -g 'daemon off;' | Starts Nginx in the foreground inside the self-hosted container serving the SPA and proxying /sidecar/ and /ai/. |  |  | web |  |  | not measured |  |  |  |  |  | 80 | docker/nginx.conf:30 |  |  |  |  |
| tests | docker |  |  | . | python, -m, pytest, docker/tests | project | dichiarato | package.json:33 | "test:docker": | Runs the Python unit tests for Docker deployment and sidecar policy validators. |  |  |  |  |  | not measured | pytest | unit |  |  |  |  |  |  |  |  |  |
| tests | docker |  |  | . | bash, scripts/test-entrypoint.sh | ci | dichiarato | .github/workflows/ci.yml:286 | bash scripts/test-entrypoint.sh | Runs end-to-end Docker container tests verifying entrypoint.sh, Nginx config, deployment.json, and Basic Auth guards. |  |  |  | `{"tools": [{"name": "docker", "at": "scripts/test-entrypoint.sh:11"}]}` |  | not measured | bash | integration |  |  |  |  |  |  |  |  |  |
| starts | geolibre-desktop@apps/geolibre-desktop | Desktop and mobile shell |  | apps/geolibre-desktop | npm, run, tauri, android, dev | project | dichiarato | docs/android.md:244 | npm run tauri android dev | Starts the GeoLibre Android app in Tauri dev mode with hot reload on a connected device or emulator. |  |  | android |  |  | not measured |  |  | `[{"root": "apps/geolibre-desktop", "argv": ["npx", "tauri", "android", "init"], "declared_in": "docs/android.md:134"}]` |  |  | 5173 | apps/geolibre-desktop/src-tauri/tauri.conf.json:8 |  |  | yes |  |
| starts | geolibre-desktop@apps/geolibre-desktop | Desktop and mobile shell |  | apps/geolibre-desktop | npx, tauri, ios, dev | project | dichiarato | docs/ios.md:189 | npx tauri ios dev | Starts the GeoLibre iOS app in Tauri dev mode in the simulator or on a tethered device. |  |  | ios |  |  | not measured |  |  | `[{"root": "apps/geolibre-desktop", "argv": ["npx", "tauri", "ios", "init"], "declared_in": "docs/ios.md:188"}]` |  |  | 5173 | apps/geolibre-desktop/src-tauri/tauri.conf.json:8 |  |  | yes |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | rests_on | in_daodan | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | geolibre-desktop@apps/geolibre-desktop | Web app | apps/geolibre-desktop | node, --inspect, ../../node_modules/vite/bin/vite.js | proposal | proposto | Starts the Vite dev server under the Node.js inspector for debugging Vite plugins and SSR/config hooks. | No debug configuration exists; node --inspect is Node.js's standard convention for attaching a debugger to Vite. | web | apps/geolibre-desktop/package.json:7, apps/geolibre-desktop/vite.config.ts:1154 | not measured |  |
| starts | geolibre-ai-proxy-worker |  | workers/ai-proxy | npx, wrangler, dev | proposal | proposto | Runs the AI proxy Cloudflare Worker locally via Wrangler. | workers/ai-proxy is a Wrangler Cloudflare Worker with no dev script; npx wrangler dev is Wrangler's local start command. |  | workers/ai-proxy/wrangler.jsonc:1, workers/ai-proxy/package.json:8 | not measured |  |
| debug | geolibre-collab-node |  | workers/collab-node | node, --inspect, dist/server.js | proposal | proposto | Starts the self-hosted Node.js collaboration relay with the Node.js inspector enabled. | node --inspect is Node.js's standard convention for attaching a debugger to node dist/server.js. |  | workers/collab-node/package.json:10 | not measured |  |
| starts | geolibre-viewer-worker |  | workers/viewer | npx, wrangler, dev | proposal | proposto | Runs the legacy viewer.geolibre.app proxy Cloudflare Worker locally via Wrangler. | workers/viewer is a Wrangler Cloudflare Worker without a dev script; npx wrangler dev is Wrangler's local start command. |  | workers/viewer/wrangler.toml:1, workers/viewer/package.json:1 | not measured |  |
| debug | geolibre-server |  | backend/geolibre_server | python, -m, debugpy, --listen, 5678, -m, uvicorn, geolibre_server.app.main:app, --host, 127.0.0.1, --port, 8765 | proposal | proposto | Starts the processing sidecar under debugpy without reload so a debugger can attach. | debugpy is the documented Python convention for attaching a debugger to a Uvicorn FastAPI app. |  | backend/geolibre_server/geolibre_server/app/main.py:208, backend/geolibre_server/pyproject.toml:7 | not measured |  |
| debug | geolibre-server-api |  | backend/geolibre_server_api | python, -m, debugpy, --listen, 5679, -m, uvicorn, geolibre_server_api.main:create_app, --factory, --host, 127.0.0.1, --port, 8000 | proposal | proposto | Starts geolibre-server-api under debugpy for interactive debugging. | debugpy is the documented Python convention for attaching a debugger to a Uvicorn factory app. |  | backend/geolibre_server_api/geolibre_server_api/main.py:4311, backend/geolibre_server_api/pyproject.toml:13 | not measured |  |
| debug | geolibre@python |  | python | python, -m, debugpy, --listen, 5680, -m, geolibre.mcp | proposal | proposto | Starts the GeoLibre MCP server under debugpy for interactive debugging. | debugpy is the documented Python convention for attaching a debugger to a Python module entrypoint. |  | python/pyproject.toml:57, python/src/geolibre/mcp/__main__.py:1 | not measured | Targets the Python package under python/. |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VITE_AMAZON_LOCATION_API_KEY | Build-time Vite variable configuring Amazon Location Service basemaps and geocoding. | yes | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:255 | no | Amazon Location Service basemaps and geocoding |  |  |
| VITE_AMAZON_LOCATION_AWS_REGION | Build-time Vite variable configuring Amazon Location Service AWS region. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:256 | no | Amazon Location Service AWS region |  |  |
| VITE_CESIUM_TOKEN | Build-time Vite variable configuring Cesium ion 3D terrain and assets. | yes | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:257 | no | Cesium ion 3D terrain and assets |  |  |
| VITE_DUCKDB_SPATIAL_EXTENSION_PATH | Build-time Vite variable configuring local DuckDB spatial extension path. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:258 | no | local DuckDB spatial extension path |  |  |
| VITE_GEE_OAUTH_CLIENT_ID | Build-time Vite variable configuring Google Earth Engine OAuth sign-in. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:259 | no | Google Earth Engine OAuth sign-in |  | `[{"where": "dockerfile", "at": "Dockerfile:48", "how": "empty"}]` |
| VITE_GEE_PROJECT_ID | Build-time Vite variable configuring default Google Earth Engine cloud project. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:260 | no | default Google Earth Engine cloud project |  |  |
| VITE_GEOCODER_API_KEY | Build-time Vite variable configuring configured geocoder API authentication. | yes | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:261 | no | configured geocoder API authentication |  |  |
| VITE_GEOCODER_EMAIL | Build-time Vite variable configuring Nominatim/geocoder contact email header. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:262 | no | Nominatim/geocoder contact email header |  |  |
| VITE_GEOCODER_ENDPOINT | Build-time Vite variable configuring custom forward geocoder endpoint. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:263 | no | custom forward geocoder endpoint |  |  |
| VITE_GEOCODER_PROVIDER | Build-time Vite variable configuring custom geocoder provider selection. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:264 | no | custom geocoder provider selection |  |  |
| VITE_GEOCODER_REVERSE_ENDPOINT | Build-time Vite variable configuring custom reverse geocoder endpoint. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:265 | no | custom reverse geocoder endpoint |  |  |
| VITE_GEOLENS_DEFAULT_URL | Build-time Vite variable configuring default GeoLens service endpoint. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:266 | no | default GeoLens service endpoint | Dockerfile:78 | `[{"where": "dockerfile", "at": "Dockerfile:78", "how": "literal"}]` |
| VITE_GEOLIBRE_AI_MODEL | Build-time Vite variable configuring default managed AI proxy model. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:267 | no | default managed AI proxy model |  |  |
| VITE_GEOLIBRE_AI_URL | Build-time Vite variable configuring managed AI assistant proxy URL. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:268 | no | managed AI assistant proxy URL |  |  |
| VITE_GEOLIBRE_AUTH0_CLIENT_ID | Build-time Vite variable configuring Auth0 whole-app web sign-in gate. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:269 | no | Auth0 whole-app web sign-in gate |  |  |
| VITE_GEOLIBRE_AUTH0_DOMAIN | Build-time Vite variable configuring Auth0 whole-app web sign-in gate. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:270 | no | Auth0 whole-app web sign-in gate |  |  |
| VITE_GEOLIBRE_CAPABILITIES | Build-time Vite variable configuring feature capability flags override. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:271 | no | feature capability flags override |  | `[{"where": "dockerfile", "at": "Dockerfile:92", "how": "empty"}]` |
| VITE_GEOLIBRE_CLERK_PUBLISHABLE_KEY | Build-time Vite variable configuring Clerk whole-app web sign-in gate. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:272 | no | Clerk whole-app web sign-in gate |  |  |
| VITE_GEOLIBRE_CLERK_WAITLIST | Build-time Vite variable configuring Clerk waitlist sign-up mode. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:273 | no | Clerk waitlist sign-up mode |  |  |
| VITE_ARCGIS_API_KEY | Build-time Vite variable configuring ArcGIS basemaps, geocoding, and feature services. | yes | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:274 | no | ArcGIS basemaps, geocoding, and feature services |  |  |
| VITE_ARCGIS_OAUTH_CLIENT_ID | Build-time Vite variable configuring ArcGIS OAuth sign-in. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:275 | no | ArcGIS OAuth sign-in |  |  |
| VITE_GEOLIBRE_APP_NAME | Build-time Vite variable configuring custom application branding name. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:276 | no | custom application branding name |  | `[{"where": "dockerfile", "at": "Dockerfile:70", "how": "empty"}]` |
| VITE_GEOLIBRE_COLLAB_URL | Build-time Vite variable configuring real-time collaboration WebSocket relay URL. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:277 | no | real-time collaboration WebSocket relay URL |  | `[{"where": "dockerfile", "at": "Dockerfile:67", "how": "empty"}]` |
| VITE_GEOLIBRE_DISABLE_REGIONAL_BASEMAPS | Build-time Vite variable configuring disabling regional basemap providers. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:278 | no | disabling regional basemap providers |  | `[{"where": "dockerfile", "at": "Dockerfile:75", "how": "empty"}]` |
| VITE_GEOLIBRE_EMBED_ORIGINS | Build-time Vite variable configuring allowed parent origins for iframe embedding. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:279 | no | allowed parent origins for iframe embedding |  | `[{"where": "dockerfile", "at": "Dockerfile:56", "how": "empty"}]` |
| VITE_GEOLIBRE_GA_MEASUREMENT_ID | Build-time Vite variable configuring Google Analytics reporting on hosted web builds. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:280 | no | Google Analytics reporting on hosted web builds |  |  |
| VITE_GEOLIBRE_OVERPASS_URL | Build-time Vite variable configuring custom Overpass API endpoint for OSM downloads. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:281 | no | custom Overpass API endpoint for OSM downloads |  |  |
| VITE_GEOLIBRE_PLUGIN_REGISTRY_URL | Build-time Vite variable configuring custom external plugin registry manifest URL. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:282 | no | custom external plugin registry manifest URL |  |  |
| VITE_GEOLIBRE_PROJECT_STORAGE | Build-time Vite variable configuring default project storage backend selection. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:283 | no | default project storage backend selection |  | `[{"where": "dockerfile", "at": "Dockerfile:59", "how": "empty"}]` |
| VITE_GEOLIBRE_SHARE_URL | Build-time Vite variable configuring Projects and identity API origin for sharing and Gallery. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:284 | no | Projects and identity API origin for sharing and Gallery |  | `[{"where": "dockerfile", "at": "Dockerfile:64", "how": "empty"}, {"where": "script", "at": "e2e/enterprise-sso/playwright.config.ts:78", "how": "literal"}]` |
| VITE_GEOLIBRE_VIEWER_URL | Build-time Vite variable configuring viewer origin used in shared project links. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:285 | no | viewer origin used in shared project links |  |  |
| VITE_GOOGLE_MAPS_API_KEY | Build-time Vite variable configuring Google Maps tile/basemap layers. | yes | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:286 | no | Google Maps tile/basemap layers |  |  |
| VITE_HERE_API_KEY | Build-time Vite variable configuring HERE Maps basemaps and routing. | yes | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:287 | no | HERE Maps basemaps and routing |  |  |
| VITE_LANGUAGE_PACK_BASE_URL | Build-time Vite variable configuring external URL for lazy-loaded translation packs. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:288 | no | external URL for lazy-loaded translation packs |  |  |
| VITE_MAPBOX_ACCESS_TOKEN | Build-time Vite variable configuring Mapbox GL JS engine and basemaps. | yes | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:289 | no | Mapbox GL JS engine and basemaps |  |  |
| VITE_MAPILLARY_ACCESS_TOKEN | Build-time Vite variable configuring Mapillary street-level imagery plugin. | yes | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:290 | no | Mapillary street-level imagery plugin |  | `[{"where": "dockerfile", "at": "Dockerfile:49", "how": "empty"}]` |
| VITE_PROTOMAPS_API_KEY | Build-time Vite variable configuring Protomaps hosted vector basemaps. | yes | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:291 | no | Protomaps hosted vector basemaps |  |  |
| VITE_PYODIDE_INDEX_URL | Build-time Vite variable configuring custom Pyodide WASM CDN index URL. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:292 | no | custom Pyodide WASM CDN index URL |  |  |
| VITE_ROUTING_ENDPOINT | Build-time Vite variable configuring custom routing engine endpoint. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:293 | no | custom routing engine endpoint |  |  |
| VITE_SIDECAR_URL | Build-time Vite variable configuring custom Python processing sidecar URL. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:294 | no | custom Python processing sidecar URL |  |  |
| VITE_STADIA_API_KEY | Build-time Vite variable configuring Stadia Maps vector and raster basemaps. | yes | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:295 | no | Stadia Maps vector and raster basemaps |  |  |
| VITE_TIANDITU_API_KEY | Build-time Vite variable configuring Tianditu regional basemaps. | yes | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:296 | no | Tianditu regional basemaps |  |  |
| VITE_TOMTOM_API_KEY | Build-time Vite variable configuring TomTom basemaps and traffic layers. | yes | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:297 | no | TomTom basemaps and traffic layers |  |  |
| VITE_WELCOME_DISABLED | Build-time Vite variable configuring suppressing the first-run welcome modal. | no | geolibre-desktop@apps/geolibre-desktop | builds, starts | apps/geolibre-desktop/vite.config.ts:298 | no | suppressing the first-run welcome modal |  | `[{"where": "dockerfile", "at": "Dockerfile:52", "how": "empty"}]` |
| GEOLIBRE_APP_BASE | Base URL path prefix for the built web application. | no | geolibre-desktop@apps/geolibre-desktop | builds | apps/geolibre-desktop/vite.config.ts:22 | no | subpath web deployment | Dockerfile:47 | `[{"where": "dockerfile", "at": "Dockerfile:47", "how": "literal"}]` |
| GEOLIBRE_NO_EXTERNAL_CDN | Disables external jsDelivr CDN loading for offline/air-gapped web builds. | no | geolibre-desktop@apps/geolibre-desktop | builds | apps/geolibre-desktop/vite.config.ts:140 | no | self-contained offline bundle |  | `[{"where": "dockerfile", "at": "Dockerfile:84", "how": "empty"}]` |
| GEOLIBRE_JUPYTERLITE_REQUIRED | Fails the build if JupyterLite cannot be generated instead of silently skipping it. | no | geolibre@., geolibre-desktop@apps/geolibre-desktop | builds | scripts/build-jupyterlite.mjs:53 | no | strict JupyterLite build check |  | `[{"where": "dockerfile", "at": "Dockerfile:114", "how": "literal"}]` |
| E2E_PORT | Overrides the local Vite preview port (default 4173) used by Playwright E2E suites. | no | geolibre@. | tests | playwright.config.ts:6 | no | custom Playwright preview port | playwright.config.ts:6 |  |
| PREVIEW_URL | Target deployed web app URL required by npm run test:e2e:preview. | no | geolibre@. | tests | e2e/preview/playwright.config.ts:19 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/pr-preview-deploy.yml:255", "how": "variable"}]` |
| GEOLIBRE_ASSISTANT_PROVIDER | Allowlisted OS environment variable exposed to the desktop AI assistant for default AI assistant provider. | no | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:584 | no | default AI assistant provider |  |  |
| GEOLIBRE_ASSISTANT_MODEL | Allowlisted OS environment variable exposed to the desktop AI assistant for default AI assistant model. | no | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:585 | no | default AI assistant model |  |  |
| GEMINI_API_KEY | Allowlisted OS environment variable exposed to the desktop AI assistant for Google Gemini AI assistant provider. | yes | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:586 | no | Google Gemini AI assistant provider |  |  |
| GOOGLE_API_KEY | Allowlisted OS environment variable exposed to the desktop AI assistant for Google Gemini AI assistant provider (alias). | yes | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:587 | no | Google Gemini AI assistant provider (alias) |  |  |
| GOOGLE_GENAI_API_KEY | Allowlisted OS environment variable exposed to the desktop AI assistant for Google Gemini AI assistant provider (alias). | yes | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:588 | no | Google Gemini AI assistant provider (alias) |  |  |
| ANTHROPIC_API_KEY | Allowlisted OS environment variable exposed to the desktop AI assistant for Anthropic Claude AI assistant provider. | yes | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:589 | no | Anthropic Claude AI assistant provider |  |  |
| OPENAI_API_KEY | Allowlisted OS environment variable exposed to the desktop AI assistant for OpenAI AI assistant provider. | yes | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:590 | no | OpenAI AI assistant provider |  |  |
| OPENROUTER_API_KEY | Allowlisted OS environment variable exposed to the desktop AI assistant for OpenRouter AI assistant provider. | yes | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:591 | no | OpenRouter AI assistant provider |  |  |
| OPENROUTER_MODEL | Allowlisted OS environment variable exposed to the desktop AI assistant for OpenRouter default model. | no | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:592 | no | OpenRouter default model |  |  |
| AI_GATEWAY_API_KEY | Allowlisted OS environment variable exposed to the desktop AI assistant for Vercel AI Gateway provider. | yes | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:593 | no | Vercel AI Gateway provider |  |  |
| AI_GATEWAY_MODEL | Allowlisted OS environment variable exposed to the desktop AI assistant for Vercel AI Gateway default model. | no | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:594 | no | Vercel AI Gateway default model |  |  |
| TRUSTEDROUTER_API_KEY | Allowlisted OS environment variable exposed to the desktop AI assistant for TrustedRouter AI provider. | yes | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:595 | no | TrustedRouter AI provider |  |  |
| TRUSTEDROUTER_MODEL | Allowlisted OS environment variable exposed to the desktop AI assistant for TrustedRouter default model. | no | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:596 | no | TrustedRouter default model |  |  |
| OLLAMA_BASE_URL | Allowlisted OS environment variable exposed to the desktop AI assistant for local Ollama AI provider endpoint. | no | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:597 | no | local Ollama AI provider endpoint |  |  |
| OLLAMA_MODEL | Allowlisted OS environment variable exposed to the desktop AI assistant for local Ollama default model. | no | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:598 | no | local Ollama default model |  |  |
| OPENAI_COMPATIBLE_BASE_URL | Allowlisted OS environment variable exposed to the desktop AI assistant for custom OpenAI-compatible AI endpoint. | no | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:599 | no | custom OpenAI-compatible AI endpoint |  |  |
| OPENAI_COMPATIBLE_API_KEY | Allowlisted OS environment variable exposed to the desktop AI assistant for custom OpenAI-compatible AI API key. | yes | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:600 | no | custom OpenAI-compatible AI API key |  |  |
| OPENAI_COMPATIBLE_MODEL | Allowlisted OS environment variable exposed to the desktop AI assistant for custom OpenAI-compatible default model. | no | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:601 | no | custom OpenAI-compatible default model |  |  |
| TAVILY_API_KEY | Allowlisted OS environment variable exposed to the desktop AI assistant for Tavily web search for AI assistant and AI proxy. | yes | geolibre-desktop@apps/geolibre-desktop, geolibre-ai-proxy-worker | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:602, workers/ai-proxy/src/index.ts:29 | no | Tavily web search for AI assistant and AI proxy |  |  |
| JEV_API_KEY | Allowlisted OS environment variable exposed to the desktop AI assistant for Typesafe System One geospatial AI search. | yes | geolibre-desktop@apps/geolibre-desktop, geolibre-ai-proxy-worker | starts | apps/geolibre-desktop/src-tauri/src/lib.rs:603, workers/ai-proxy/src/index.ts:31 | no | Typesafe System One geospatial AI search |  |  |
| GEOLIBRE_SIDECAR_PROJECT_DIR | Overrides the local path to backend/geolibre_server when launching the desktop sidecar. | no | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/sidecar.rs:557 | no | custom sidecar path |  |  |
| GEOLIBRE_UV | Explicit path to the uv executable used to bootstrap sidecar Python environments. | no | geolibre-desktop@apps/geolibre-desktop, geolibre-server | starts | apps/geolibre-desktop/src-tauri/src/sidecar.rs:259, backend/geolibre_server/geolibre_server/app/runtime.py:374 | no | custom uv binary path |  |  |
| GEOLIBRE_DUCKDB_SPATIAL_EXTENSION_PATH | Path to a pre-installed native DuckDB spatial extension file. | no | geolibre-desktop@apps/geolibre-desktop | starts | apps/geolibre-desktop/src-tauri/src/native_duckdb.rs:559 | no | offline native DuckDB spatial extension |  |  |
| GEOLIBRE_SIDECAR_TOKEN | Shared bearer/header token (X-GeoLibre-Token) protecting processing sidecar endpoints. | yes | geolibre-server, docker | starts | backend/geolibre_server/geolibre_server/app/main.py:56, docker/entrypoint.sh:13 | no | sidecar token authentication |  | `[{"where": "script", "at": "docker/entrypoint.sh:13", "how": "reference"}]` |
| GEOLIBRE_DISABLE_SHUTDOWN | Disables POST /shutdown in shared/containerized deployments. | no | geolibre-server | starts | backend/geolibre_server/geolibre_server/app/main.py:174 | no | disabling remote sidecar shutdown |  | `[{"where": "dockerfile", "at": "Dockerfile:169", "how": "literal"}]` |
| GEOLIBRE_CONVERSION_ROOTS | Allowlisted filesystem root directories for sidecar conversion inputs/outputs. | no | geolibre-server | starts | backend/geolibre_server/geolibre_server/app/conversion.py:139 | no | sidecar filesystem confinement |  | `[{"where": "dockerfile", "at": "Dockerfile:168", "how": "literal"}]` |
| GEOLIBRE_CONVERSION_PYTHON | Python interpreter used by sidecar format conversion workers. | no | geolibre-server | starts | backend/geolibre_server/geolibre_server/app/conversion.py:378 | no | custom conversion interpreter |  | `[{"where": "dockerfile", "at": "Dockerfile:166", "how": "literal"}]` |
| WBW_EXTERNAL_PYTHON | Python interpreter hosting whitebox-workflows for Whitebox tools. | no | geolibre-server | starts | backend/geolibre_server/geolibre_server/app/whitebox.py:149 | no | custom Whitebox interpreter |  | `[{"where": "dockerfile", "at": "Dockerfile:167", "how": "literal"}]` |
| DUCKDB_EXTENSION_DIRECTORY | Pre-baked DuckDB extension cache directory inside the container. | no | geolibre-server | starts, prepares | backend/geolibre_server/geolibre_server/workers/conversion_vector.py:32 | no | pre-installed DuckDB extensions |  | `[{"where": "dockerfile", "at": "Dockerfile:145", "how": "literal"}]` |
| GEOLIBRE_ML_SAMGEO_URL | Base URL of the external SamGeo API server for /ml/segment/* requests. | no | geolibre-server | starts | backend/geolibre_server/geolibre_server/app/ml.py:18 | no | SamGeo ML segmentation |  |  |
| GEOLIBRE_ML_SAMGEO_CMD | Command used by the sidecar to spawn a local SamGeo API server on demand. | no | geolibre-server | starts | backend/geolibre_server/geolibre_server/app/ml.py:21 | no | on-demand local SamGeo launch |  |  |
| GEOLIBRE_ML_DEFAULT_MODEL | Default SAM segmentation model identifier. | no | geolibre-server | starts | backend/geolibre_server/geolibre_server/app/ml.py:23 | no | default SamGeo model |  |  |
| GEOLIBRE_POSTGIS_HOSTS | Comma-separated allowlist of PostGIS hosts the sidecar /postgis endpoints may connect to (or * for any host). | no | geolibre-server | starts | backend/geolibre_server/geolibre_server/app/postgis.py:54 | no | PostGIS spatial bridge |  |  |
| GEOLIBRE_MSSQL_HOSTS | Allowlisted SQL Server host:port targets for /mssql/* routes. | no | geolibre-server | starts, tests | backend/geolibre_server/geolibre_server/app/mssql.py:45 | no | SQL Server spatial bridge |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:544", "how": "literal"}]` |
| GEOLIBRE_TEST_MSSQL_SERVER | SQL Server host used by test_mssql.py live integration tests. | no | geolibre-server | tests | backend/geolibre_server/tests/test_mssql.py:30 | no | live MSSQL integration tests |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:539", "how": "literal"}]` |
| GEOLIBRE_TEST_MSSQL_DATABASE | SQL Server database name used by test_mssql.py. | no | geolibre-server | tests | backend/geolibre_server/tests/test_mssql.py:1061 | no | live MSSQL integration tests | backend/geolibre_server/tests/test_mssql.py:1061 | `[{"where": "ci", "at": ".github/workflows/ci.yml:540", "how": "literal"}]` |
| GEOLIBRE_TEST_MSSQL_USER | SQL Server login username used by test_mssql.py. | no | geolibre-server | tests | backend/geolibre_server/tests/test_mssql.py:1062 | no | live MSSQL integration tests |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:541", "how": "literal"}]` |
| GEOLIBRE_TEST_MSSQL_PASSWORD | SQL Server login password used by test_mssql.py. | yes | geolibre-server | tests | backend/geolibre_server/tests/test_mssql.py:1063 | no | live MSSQL integration tests |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:542", "how": "literal"}]` |
| GEOLIBRE_TEST_MSSQL_REQUIRED | Fails test_mssql.py instead of skipping if SQL Server is unreachable. | no | geolibre-server | tests | backend/geolibre_server/tests/test_mssql.py:34 | no | strict MSSQL test gating |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:543", "how": "literal"}]` |
| GEOLIBRE_MULTI_TENANT | Enables per-tenant workspace isolation inside the processing sidecar. | no | geolibre-server | starts | backend/geolibre_server/geolibre_server/app/tenant.py:4 | no | multi-tenant sidecar isolation |  |  |
| GEOLIBRE_TENANT_WORKSPACES_ROOT | Root directory holding isolated per-tenant sidecar workspaces. | no | geolibre-server | starts | backend/geolibre_server/geolibre_server/app/tenant.py:5 | no | multi-tenant sidecar isolation |  |  |
| GEOLIBRE_RUNTIME_DIR | Overrides the cache directory for uv-managed sidecar helper virtualenvs. | no | geolibre-server | starts | backend/geolibre_server/geolibre_server/app/runtime.py:145 | no | custom sidecar runtime directory |  |  |
| GEOLIBRE_DATABASE_URL | SQLAlchemy database URL (PostgreSQL in Compose/production, SQLite locally). | yes | geolibre-server-api | starts, prepares | backend/geolibre_server_api/geolibre_server_api/main.py:925 | no | PostgreSQL persistence | backend/geolibre_server_api/Dockerfile:22 | `[{"where": "compose", "at": "docker-compose.yml:44", "how": "reference"}, {"where": "dockerfile", "at": "backend/geolibre_server_api/Dockerfile:22", "how": "literal"}]` |
| GEOLIBRE_STORAGE | Selects object storage backend (file or s3) for project snapshots and thumbnails. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/main.py:401 | no | S3 object storage | backend/geolibre_server_api/geolibre_server_api/main.py:401 |  |
| GEOLIBRE_STORAGE_PATH | Local filesystem root directory for FileStorage project snapshots. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/main.py:406 | no | custom local object storage path | backend/geolibre_server_api/geolibre_server_api/main.py:406 | `[{"where": "compose", "at": "docker-compose.yml:45", "how": "literal"}, {"where": "dockerfile", "at": "backend/geolibre_server_api/Dockerfile:23", "how": "literal"}]` |
| GEOLIBRE_S3_BUCKET | S3 bucket name when GEOLIBRE_STORAGE=s3. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/main.py:402 | no | S3 project storage |  |  |
| GEOLIBRE_S3_ENDPOINT | Custom S3-compatible endpoint URL. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/main.py:405 | no | S3-compatible endpoint |  |  |
| GEOLIBRE_S3_REGION | AWS/S3 region name for S3Storage. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/main.py:405 | no | S3 region |  |  |
| GEOLIBRE_PUBLIC_URL | Public issuer and base URL of geolibre-server-api. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/main.py:1025 | no | public share and OAuth issuer URL | backend/geolibre_server_api/geolibre_server_api/main.py:1025 | `[{"where": "compose", "at": "docker-compose.yml:46", "how": "reference"}]` |
| GEOLIBRE_VIEWER_URL | GeoLibre web app URL linked from shared project landing pages. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/main.py:1028 | no | custom viewer link target | backend/geolibre_server_api/geolibre_server_api/main.py:1028 | `[{"where": "compose", "at": "docker-compose.yml:47", "how": "reference"}]` |
| GEOLIBRE_CORS_ORIGINS | Comma-separated browser origins allowed by PathCORSMiddleware. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/main.py:774 | no | browser CORS access |  | `[{"where": "compose", "at": "docker-compose.yml:48", "how": "reference"}]` |
| GEOLIBRE_HOST | Bind host address for geolibre-server-api Uvicorn server. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/main.py:4312 | no | custom bind host | backend/geolibre_server_api/geolibre_server_api/main.py:4312 |  |
| GEOLIBRE_PORT | Listening port for geolibre-server-api (default 8000). | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/main.py:4313 | no | custom bind port | backend/geolibre_server_api/geolibre_server_api/main.py:4313 |  |
| GEOLIBRE_OAUTH_CLIENTS | JSON list of registered OAuth2/PKCE client IDs and redirect URIs. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/auth.py:295 | no | OAuth2 PKCE clients |  | `[{"where": "compose", "at": "docker-compose.yml:49", "how": "reference"}]` |
| GEOLIBRE_SECRET_KEYS | Fernet keyset encrypting stored OIDC client secrets and MFA TOTP seeds at rest. | yes | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/secret_crypto.py:5 | no | at-rest secret encryption |  | `[{"where": "compose", "at": "docker-compose.yml:61", "how": "reference"}]` |
| GEOLIBRE_ALLOW_PLAINTEXT_SECRETS | Permits unencrypted secret columns in local development when GEOLIBRE_SECRET_KEYS is unset. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/secret_crypto.py:32 | no | dev plaintext secret fallback |  | `[{"where": "compose", "at": "docker-compose.yml:65", "how": "reference"}]` |
| GEOLIBRE_COLLAB_IDENTITY_SECRET | HMAC signing secret for minting short-lived collaboration identity tokens. | yes | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/collab_identity.py:16 | no | authenticated collaboration sessions |  | `[{"where": "compose", "at": "docker-compose.yml:63", "how": "reference"}]` |
| GEOLIBRE_OIDC_CA_BUNDLE | Custom PEM CA bundle trusted when calling enterprise OIDC identity providers. | no | geolibre-server-api | starts, tests | backend/geolibre_server_api/geolibre_server_api/oidc.py:75 | no | private CA OIDC IdPs |  | `[{"where": "compose", "at": "docker-compose.yml:57", "how": "reference"}, {"where": "ci", "at": ".github/workflows/ci.yml:615", "how": "literal"}]` |
| GEOLIBRE_OIDC_ALLOWED_NETWORKS | CIDR allowlist exempting private/loopback OIDC IdPs from the SSRF egress guard. | no | geolibre-server-api | starts, tests | backend/geolibre_server_api/geolibre_server_api/oidc.py:77 | no | private network OIDC IdPs |  | `[{"where": "compose", "at": "docker-compose.yml:58", "how": "reference"}, {"where": "ci", "at": ".github/workflows/ci.yml:617", "how": "literal"}]` |
| GEOLIBRE_TRUSTED_PROXIES | Trusted reverse-proxy CIDRs for forwarded identity and client IP headers. | no | geolibre-server-api, docker | starts | backend/geolibre_server_api/geolibre_server_api/proxy_identity.py:49, docker/entrypoint.sh:101 | no | reverse-proxy identity trust |  | `[{"where": "compose", "at": "docker-compose.yml:53", "how": "reference"}]` |
| GEOLIBRE_PROXY_AUTH | Enables trusted reverse-proxy header authentication (e.g. Authelia/Authentik). | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/proxy_identity.py:49 | no | reverse-proxy header SSO |  | `[{"where": "compose", "at": "docker-compose.yml:54", "how": "reference"}]` |
| GEOLIBRE_PROXY_USER_HEADER | HTTP header carrying the authenticated username from a trusted proxy. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/proxy_identity.py:54 | no | reverse-proxy header SSO | docker-compose.yml:55 | `[{"where": "compose", "at": "docker-compose.yml:55", "how": "reference"}]` |
| GEOLIBRE_PROXY_EMAIL_HEADER | HTTP header carrying the authenticated email from a trusted proxy. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/proxy_identity.py:55 | no | reverse-proxy header SSO | docker-compose.yml:56 | `[{"where": "compose", "at": "docker-compose.yml:56", "how": "reference"}]` |
| GEOLIBRE_SSO_ONLY | Disables password login and self-registration in favor of enterprise SSO. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/main.py:1031 | no | SSO-only login enforcement | backend/geolibre_server_api/geolibre_server_api/main.py:1031 |  |
| GEOLIBRE_ALLOW_SELF_REGISTRATION | Controls whether public POST /api/accounts registration is open. | no | geolibre-server-api | starts | backend/geolibre_server_api/geolibre_server_api/main.py:1035 | no | public account registration toggle |  |  |
| GEOLIBRE_TEST_POSTGRES_URL | PostgreSQL connection URL required by pytest -m postgres concurrency tests. | yes | geolibre-server-api | tests | backend/geolibre_server_api/tests/conftest.py:128 | no | PostgreSQL concurrency tests |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:588", "how": "literal"}]` |
| GEOLIBRE_TEST_OIDC_ISSUER | Mock OIDC issuer URL required by pytest -m oidc_interop tests. | no | geolibre-server-api | tests | backend/geolibre_server_api/tests/test_oidc_interop.py:4 | no | OIDC interop tests |  | `[{"where": "ci", "at": ".github/workflows/ci.yml:614", "how": "literal"}]` |
| POSTGRES_USER | PostgreSQL superuser name for the Compose database container. | no |  | starts | docker-compose.yml:44 | no | custom Postgres username | docker-compose.yml:44 | `[{"where": "compose", "at": "docker-compose.yml:44", "how": "reference"}, {"where": "ci", "at": ".github/workflows/ci.yml:560", "how": "literal"}]` |
| POSTGRES_PASSWORD | Required PostgreSQL password for docker-compose.yml (no default value). | yes |  | starts | docker-compose.yml:44 | yes |  |  | `[{"where": "compose", "at": "docker-compose.yml:44", "how": "reference"}, {"where": "ci", "at": ".github/workflows/ci.yml:561", "how": "literal"}]` |
| POSTGRES_DB | PostgreSQL database name for the Compose database container. | no |  | starts | docker-compose.yml:44 | no | custom Postgres database name | docker-compose.yml:44 | `[{"where": "compose", "at": "docker-compose.yml:44", "how": "reference"}, {"where": "ci", "at": ".github/workflows/ci.yml:559", "how": "literal"}]` |
| GEOLIBRE_WEB_PORT | Host port mapped to the geolibre-web Nginx container (default 8080). | no | docker | starts | docker-compose.yml:10 | no | custom Compose web port | docker-compose.yml:10 | `[{"where": "compose", "at": "docker-compose.yml:10", "how": "reference"}]` |
| GEOLIBRE_SERVER_PORT | Host loopback port mapped to geolibre-server-api in Compose (default 8000). | no | docker | starts | docker-compose.yml:35 | no | custom Compose API port | docker-compose.yml:35 | `[{"where": "compose", "at": "docker-compose.yml:35", "how": "reference"}]` |
| GEOLIBRE_COLLAB_PORT | Host port mapped to geolibre-collab in Compose (default 8787). | no | docker | starts | docker-compose.yml:94 | no | custom Compose collab port | docker-compose.yml:94 | `[{"where": "compose", "at": "docker-compose.yml:94", "how": "reference"}]` |
| GEOLIBRE_AUTH_USER | Username enabling optional HTTP Basic Auth in the Nginx container. | no | docker | starts | docker/entrypoint.sh:608 | no | Nginx HTTP Basic Auth |  |  |
| GEOLIBRE_AUTH_PASSWORD | Password enabling optional HTTP Basic Auth in the Nginx container (must be set with GEOLIBRE_AUTH_USER). | yes | docker | starts | docker/entrypoint.sh:609 | no | Nginx HTTP Basic Auth |  |  |
| GEOLIBRE_DEPLOYMENT_FILE | Path to an operator deployment policy YAML/JSON file rendered to /deployment.json at boot. | no | docker | starts | docker/deployment_policy.py:4 | no | operator deployment policy file |  |  |
| GEOLIBRE_DISABLE_SIDECAR | Disables launching the bundled Python processing sidecar inside the web container. | no | docker | starts | docker/sidecar_policy.py:70 | no | disabling containerized sidecar |  |  |
| GEOLIBRE_SHARE_URL | Runtime Share/Gallery server URL injected into /geolibre-runtime-config.js and /deployment.json. | no | docker | starts | docker/deployment_policy.py:326 | no | runtime share server URL | docker-compose.yml:14 | `[{"where": "compose", "at": "docker-compose.yml:14", "how": "reference"}]` |
| GEOLIBRE_COLLAB_URL | Runtime collaboration WebSocket URL injected into /geolibre-runtime-config.js. | no | docker | starts | docker/deployment_policy.py:341 | no | runtime collaboration relay URL | docker-compose.yml:16 | `[{"where": "compose", "at": "docker-compose.yml:16", "how": "reference"}]` |
| GEOLIBRE_CLERK_PUBLISHABLE_KEY | Runtime Clerk publishable key enabling the Clerk sign-in gate in Docker deployments. | no | docker | starts | docker/entrypoint.sh:222 | no | Docker Clerk sign-in gate |  | `[{"where": "compose", "at": "docker-compose.yml:18", "how": "reference"}]` |
| GEOLIBRE_AUTH0_DOMAIN | Runtime Auth0 domain enabling the Auth0 sign-in gate in Docker deployments. | no | docker | starts | docker/entrypoint.sh:265 | no | Docker Auth0 sign-in gate |  | `[{"where": "compose", "at": "docker-compose.yml:20", "how": "reference"}]` |
| GEOLIBRE_AUTH0_CLIENT_ID | Runtime Auth0 client ID enabling the Auth0 sign-in gate in Docker deployments. | no | docker | starts | docker/entrypoint.sh:266 | no | Docker Auth0 sign-in gate |  | `[{"where": "compose", "at": "docker-compose.yml:21", "how": "reference"}]` |
| GEOLIBRE_AI_URL | Upstream AI proxy URL configured behind Nginx /ai/ in self-hosted Docker deployments. | no | docker | starts | docker/entrypoint.sh:48 | no | Nginx /ai/ reverse proxy |  |  |
| GEOLIBRE_AI_PROXY_URL | Alias/upstream URL for the Docker Nginx /ai/ reverse proxy. | no | docker | starts | docker/entrypoint.sh:48 | no | Nginx /ai/ reverse proxy |  |  |
| GEOLIBRE_AI_PROXY_TOKEN | Shared secret token required in X-GeoLibre-Instance-Token header by workers/ai-proxy. | yes | geolibre-ai-proxy-worker, docker | starts | workers/ai-proxy/src/index.ts:104, docker/entrypoint.sh:48 | yes |  |  | `[{"where": "deployment", "at": "workers/ai-proxy/wrangler.jsonc:17", "how": "secret"}]` |
| CLOUDFLARE_ACCOUNT_ID | Cloudflare account ID used to address Cloudflare AI Gateway from workers/ai-proxy. | no | geolibre-ai-proxy-worker | starts, release | workers/ai-proxy/src/index.ts:435 | yes |  |  | `[{"where": "deployment", "at": "workers/ai-proxy/wrangler.jsonc:16", "how": "secret"}]` |
| CF_AI_GATEWAY_TOKEN | Cloudflare AI Gateway bearer token authenticating upstream LLM calls in workers/ai-proxy. | yes | geolibre-ai-proxy-worker | starts | workers/ai-proxy/src/index.ts:447 | yes |  |  | `[{"where": "deployment", "at": "workers/ai-proxy/wrangler.jsonc:15", "how": "secret"}]` |
| SEARCH_MESSAGES_URL | Base URL of an Anthropic-messages-compatible upstream used by workers/ai-proxy /search and /parallel routes. | no | geolibre-ai-proxy-worker | starts | workers/ai-proxy/src/index.ts:670 | no | AI proxy /search and /parallel routes |  |  |
| SEARCH_MESSAGES_API_KEY | API key authenticating workers/ai-proxy /search and /parallel requests to SEARCH_MESSAGES_URL. | yes | geolibre-ai-proxy-worker | starts | workers/ai-proxy/src/index.ts:671 | no | AI proxy /search and /parallel routes |  |  |
| SEARCH_MESSAGES_MODEL | Optional model override for workers/ai-proxy /search and /parallel routes. | no | geolibre-ai-proxy-worker | starts | workers/ai-proxy/src/index.ts:701 | no | AI proxy /search model override | workers/ai-proxy/src/index.ts:26 |  |
| JEV_MODEL | Optional model override for the workers/ai-proxy /systemone route (defaults to jev-latest). | no | geolibre-ai-proxy-worker | starts | workers/ai-proxy/src/index.ts:621 | no | AI proxy /systemone model override | workers/ai-proxy/src/index.ts:42 |  |
| AI_GATEWAY_ID | Cloudflare AI Gateway identifier (default 'default'). | no | geolibre-ai-proxy-worker | starts | workers/ai-proxy/src/index.ts:448 | no | custom AI Gateway name | workers/ai-proxy/wrangler.jsonc:24 | `[{"where": "deployment", "at": "workers/ai-proxy/wrangler.jsonc:24", "how": "literal"}]` |
| ALLOWED_ORIGINS | Comma-separated browser origins allowed by AI proxy and collaboration relays. | no | geolibre-ai-proxy-worker, geolibre-collab-worker, geolibre-collab-node | starts | workers/ai-proxy/src/index.ts:94, workers/collab/src/index.ts:65, workers/collab-node/src/server.ts:969 | no | origin allowlist | workers/ai-proxy/wrangler.jsonc:21 | `[{"where": "deployment", "at": "workers/ai-proxy/wrangler.jsonc:21", "how": "literal"}]` |
| COLLAB_IDENTITY_SECRET | Shared HMAC secret verifying collaboration identity tokens issued by geolibre-server-api. | yes | geolibre-collab-worker, geolibre-collab-node | starts | workers/collab/src/index.ts:92, workers/collab-node/src/server.ts:108 | no | signed-in collaboration identity enforcement |  | `[{"where": "compose", "at": "docker-compose.yml:101", "how": "reference"}]` |
| COLLAB_DB_PATH | SQLite file path for persisting self-hosted collaboration snapshots. | no | geolibre-collab-node | starts | workers/collab-node/src/server.ts:175 | no | persistent collab snapshots | workers/collab-node/Dockerfile:47 | `[{"where": "dockerfile", "at": "workers/collab-node/Dockerfile:47", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:97", "how": "literal"}]` |
| PORT | Listening port of geolibre-collab-node (default 8787). | no | geolibre-collab-node | starts | workers/collab-node/src/server.ts:1186 | no | custom collab server port | workers/collab-node/Dockerfile:47 | `[{"where": "dockerfile", "at": "workers/collab-node/Dockerfile:47", "how": "literal"}, {"where": "compose", "at": "docker-compose.yml:96", "how": "literal"}]` |
| HOST | Listening host interface of geolibre-collab-node. | no | geolibre-collab-node | starts | workers/collab-node/src/server.ts:1187 | no | custom collab bind host | workers/collab-node/src/server.ts:1187 |  |
| GEOLIBRE_RELAY_URL | Loopback URL of the Tauri desktop live-control relay used by geolibre-mcp live_* tools. | no | geolibre@. | starts | python/src/geolibre/mcp/live.py:21 | no | MCP live desktop control |  |  |
| GEOLIBRE_RELAY_TOKEN | Shared token authenticating geolibre-mcp live_* commands against the desktop relay. | yes | geolibre@. | starts | python/src/geolibre/mcp/live.py:320 | no | MCP live desktop control |  |  |
| GEOLIBRE_FORCE_JS_BUILD | Forces hatch_build.py to rebuild JS embed and MCP preview bundles even when static assets exist. | no | geolibre@. | builds | python/hatch_build.py:8 | no | forced JS rebuild during Python wheel build |  |  |

## 17. Logins

| unit | interface | method | has | what | external | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | Web app | external provider | <SignIn | Optional hosted-web whole-app sign-in gate enforced by Clerk when VITE_GEOLIBRE_CLERK_PUBLISHABLE_KEY or GEOLIBRE_CLERK_PUBLISHABLE_KEY is configured; off by default. | Clerk | apps/geolibre-desktop/src/components/auth/ClerkGate.tsx:123 | apps/geolibre-desktop/src/components/auth/ClerkGate.tsx:84 | `{"from": "external", "env": ["VITE_GEOLIBRE_CLERK_PUBLISHABLE_KEY"]}` | Whole-app web sign-in gate |
|  | Web app | external provider | loginWithRedirect( | Optional hosted-web whole-app sign-in gate enforced by Auth0 when Auth0 domain and client ID are configured; off by default. | Auth0 | apps/geolibre-desktop/src/components/auth/Auth0Gate.tsx:133 | apps/geolibre-desktop/src/components/auth/Auth0Gate.tsx:211 | `{"from": "external", "env": ["VITE_GEOLIBRE_AUTH0_DOMAIN", "VITE_GEOLIBRE_AUTH0_CLIENT_ID"]}` | Whole-app web sign-in gate |
| docker | Web app | basic | auth_basic "GeoLibre"; | Optional Nginx HTTP Basic Auth protecting the self-hosted Docker container when GEOLIBRE_AUTH_USER and GEOLIBRE_AUTH_PASSWORD are set together. |  | docker/entrypoint.sh:651 | docker/entrypoint.sh:652 | `{"from": "seed", "env": ["GEOLIBRE_AUTH_USER", "GEOLIBRE_AUTH_PASSWORD"], "at": "docker/entrypoint.sh:608"}` | Self-hosted deployment policy startup |
| geolibre-server-api | Project gallery and sharing | form | "/api/auth/token" | Username and password sign-in (with optional TOTP MFA) to geolibre-server-api via POST /api/auth/token or GET/POST /oauth/authorize; anyone can register via POST /api/accounts unless disabled. |  | backend/geolibre_server_api/geolibre_server_api/auth.py:1361 | backend/geolibre_server_api/geolibre_server_api/auth.py:535 | `{"from": "registration", "env": [], "at": "backend/geolibre_server_api/geolibre_server_api/auth.py:1306"}` | Share account and enterprise OIDC sign-in, Project publication and Gallery browsing |
| geolibre-server-api |  | token | def required_principal( | Bearer Personal Access Token (PAT) or OAuth2/PKCE access token authenticating API calls to geolibre-server-api. |  | backend/geolibre_server_api/geolibre_server_api/auth.py:789 | backend/geolibre_server_api/geolibre_server_api/auth.py:596 | `{"from": "registration", "env": [], "at": "backend/geolibre_server_api/geolibre_server_api/auth.py:1361"}` | Project publication and Gallery browsing, Organization SSO and security policy configuration |
| geolibre-server-api | Project gallery and sharing | external provider | "/oauth/sso/callback" | Organization enterprise OIDC SSO federation; the E2E suite seeds a local Keycloak realm with test user 'grace' (e2e/enterprise-sso/geolibre-realm.json). | External OIDC provider | backend/geolibre_server_api/geolibre_server_api/auth.py:2364 | backend/geolibre_server_api/geolibre_server_api/auth.py:2365 | `{"from": "fixture", "user": "grace", "env": [], "at": "e2e/enterprise-sso/geolibre-realm.json:7"}` | tests of geolibre (test:e2e:sso), Share account and enterprise OIDC sign-in |
| geolibre-server-api |  | token | def scim_organization( | Organization-scoped Bearer SCIM token authenticating SCIM 2.0 directory sync calls under /scim/v2/{organization_id}/*. |  | backend/geolibre_server_api/geolibre_server_api/scim.py:107 | backend/geolibre_server_api/geolibre_server_api/scim.py:114 | `{"from": "registration", "env": [], "at": "backend/geolibre_server_api/geolibre_server_api/enterprise_admin.py:518"}` | Enterprise SCIM directory provisioning |
| geolibre-server |  | token | GEOLIBRE_SIDECAR_TOKEN | Optional shared token sent in X-GeoLibre-Token (or Authorization: Bearer) when GEOLIBRE_SIDECAR_TOKEN is set. |  | backend/geolibre_server/geolibre_server/app/main.py:56 | backend/geolibre_server/geolibre_server/app/main.py:93 | `{"from": "seed", "env": ["GEOLIBRE_SIDECAR_TOKEN"], "at": "docker/entrypoint.sh:13"}` | Sidecar geoprocessing and AI segmentation |
| geolibre-ai-proxy-worker |  | token | env.GEOLIBRE_AI_PROXY_TOKEN | Shared secret header X-GeoLibre-Instance-Token required by workers/ai-proxy to forward chat and search requests. |  | workers/ai-proxy/src/index.ts:104 | workers/ai-proxy/src/index.ts:114 | `{"from": "external", "env": ["GEOLIBRE_AI_PROXY_TOKEN"]}` | AI assistant map automation |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| docs/, paper/, and skills/ belong to no runtime node | documentation: Zensical documentation site source, JOSS paper manuscript, and agent skill instructions |
| patches/@cogeotiff+core+9.5.0.patch, .oxfmtrc.json, .oxlintrc.json, .pre-commit-config.yaml, ruff.toml, eslint.config.mjs, .github/dependabot.yml, and .github templates belong to no runtime node | tooling: dependency patching, linting, formatting, and repository housekeeping |
| apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/package.json is not owned by the Web app | vendored upstream JS wrapper file; apps/geolibre-desktop consumes @tauri-apps/plugin-geolocation from npm while Cargo compiles the patched Rust/Android/iOS crate |
| Over 100 individual public geospatial data portals, basemap providers, and built-in plugins are grouped under 'Geospatial data catalogs' and 'Built-in plugins' rather than drawn as separate nodes | scale: docs/network-endpoints.md and packages/plugins/src/plugins/ list dozens of optional opt-in portals and 50+ plugins that share the same fetch and relay patterns |
| Individual LLM provider endpoints (OpenAI, Anthropic, Google Gemini, AWS Bedrock, OpenRouter, Ollama, Tavily, Typesafe System One) are grouped under 'AI model providers' | scale: user-selectable provider adapters behind a single Strands Agents / AI proxy abstraction |
| External R package (r.geolibre.app), opengeos/geolibre-plugins registry source, and conda-forge recipe live outside this checkout | separate repositories referenced only by URL or documentation |
| Local Martin tile server binary (src-tauri/src/martin.rs) is downloaded on demand and spawned by Native process manager, not built in this repository | external binary managed at runtime by the desktop shell |
| Email verification and password reset routes in Projects and identity API do not send outgoing mail through an SMTP server | backend/geolibre_server_api/geolibre_server_api/account_lifecycle.py manages lifecycle tokens via API/admin flows without an SMTP integration, so comunicazioni is declared absent |
| workers/ai-proxy has no automated GitHub Actions deploy workflow in .github/workflows/ | unlike collab, tiles, and viewer, ai-proxy only declares a local wrangler deploy:dry-run script in workers/ai-proxy/package.json |

### Of the graph

| what | class |
| --- | --- |
| Four pairs of modules share a manifest name: geolibre (root npm workspace vs python/ package), geolibre-desktop (apps/geolibre-desktop npm vs src-tauri Cargo), tauri-plugin-dialog (Cargo vs ios/ SwiftPM), and tauri-plugin-geolocation (Cargo vs ios/ SwiftPM). Entries referencing them include module_root / from_root / to_root to disambiguate. | shared_name |
| apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation holds both a Cargo.toml crate (tauri-plugin-geolocation) and an unused vendored package.json (@tauri-apps/plugin-geolocation) at the same directory. | shared_root |
| Individual test files are not enumerated one by one in entry_points.test: the repository contains 1,170 node:test files under tests/, 66 Playwright specs under e2e/, 29 pytest files under backend/geolibre_server/tests/, 27 under backend/geolibre_server_api/tests/, 34 under python/tests/, 2 under workers/collab-node/test/, and 2 under docker/tests/. | summarized_tests |
| Individual React toolbar buttons, dialogs, and ~50 built-in GIS plugins in apps/geolibre-desktop/src/ and packages/plugins/src/plugins/ are not enumerated as separate entry_points.action entries; top-level HTML pages and major screens/panels are listed in entry_points.page. | summarized_ui_actions |
| All 112 Tauri #[tauri::command] handlers are enumerated in entry_points.ipc, but the hundreds of invoke() call sites across apps/geolibre-desktop/src/ are not individually joined in routes. | summarized_ipc_callers |
| config highlights 30 core cross-service/deployment keys; the full 44-key VITE_* build allowlist in apps/geolibre-desktop/vite.config.ts:254-299, 20-key AI OS env allowlist in apps/geolibre-desktop/src-tauri/src/lib.rs:583-604, and all backend/docker/worker variables are catalogued in commands.json. | summarized_config_keys |
| Enterprise admin, SCIM 2.0 (/scim/v2/{organization_id}/*), account lifecycle (MFA/password reset/email verification), and organization/group management routes on geolibre-server-api are called by external identity providers, organization admins, or test suites rather than direct fetch() helpers in apps/geolibre-desktop/src/. | uncalled_server_api_routes |
| backend/geolibre_server/geolibre_server/app/ml.py proxies /ml/segment/* to an external SamGeo API process (GEOLIBRE_ML_SAMGEO_URL / GEOLIBRE_ML_SAMGEO_CMD) whose source code is outside this repository. | external_unseen_service |
| Android and iOS app projects under apps/geolibre-desktop/src-tauri/gen/android and gen/apple are generated at build time by tauri android init / tauri ios init and are not committed. | generated_mobile_scaffolds |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| tauri-plugin-gnss-bluetooth | no Cargo unit tests in tauri-plugin-gnss-bluetooth | plugin delegates to Android Bluetooth SPP APIs; JS-side NMEA parsing is tested under root tests/ | no_tests |
| tauri-plugin-geolocation@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation | no Cargo or Swift unit tests in vendored tauri-plugin-geolocation | vendored upstream plugin carries no test suite | no_tests |
| @tauri-apps/plugin-geolocation | no test script in vendored @tauri-apps/plugin-geolocation package.json | only build (rollup -c) is declared | no_tests |
| apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/android | no Android JUnit tests in vendored tauri-plugin-geolocation/android | vendored upstream plugin carries no Android unit test directory | no_tests |
| laz-encoder | no Rust cargo test suite inside laz-encoder/crate | round-trip LAZ compression is tested from Node in root tests/point-cloud-annotation.test.ts | no_tests |
| geolibre-mcp-app | no browser UI E2E suite driving show-map.html directly | tested via Node unit tests under root tests/ and Python MCP tests | no_ui_tests |
| extensions/geolibre-chrome | no browser extension UI E2E tests | extension URL/scanner helpers are covered only by Node unit tests under root tests/ | no_ui_tests |
| geolibre-ai-proxy-worker | local port of npx wrangler dev | workers/ai-proxy/wrangler.jsonc declares no dev.port; Wrangler defaults decide | port_not_declared |
| geolibre-tiles-worker | local port of wrangler dev | workers/tiles/wrangler.toml declares no dev.port; Wrangler defaults decide | port_not_declared |
| geolibre-viewer-worker | local port of npx wrangler dev | workers/viewer/wrangler.toml declares no dev.port; Wrangler defaults decide | port_not_declared |
| geolibre-desktop@apps/geolibre-desktop | no debug configuration for the Tauri Rust desktop or Android/iOS shells | no .vscode/launch.json or native debugger command is declared for src-tauri | no_debug |
| geolibre-ai-proxy-worker | no debug command declared for workers/ai-proxy | runs inside Wrangler/workerd runtime with no inspector script declared | no_debug |
| geolibre-collab-worker | no debug command declared for workers/collab | runs inside Wrangler/workerd Durable Object runtime with no inspector script declared | no_debug |
| geolibre-tiles-worker | no debug command declared for workers/tiles | runs inside Wrangler/workerd runtime with no inspector script declared | no_debug |
| geolibre-viewer-worker | no debug command declared for workers/viewer | runs inside Wrangler/workerd runtime with no inspector script declared | no_debug |
| docker | no debug command for the Nginx container | container runs Nginx and Python sidecar via entrypoint.sh without a debug entrypoint | no_debug |
| geolibre-server | hardcoded test SQL Server SA password in .github/workflows/ci.yml:507, :511, and :542 | CI service container and test_mssql.py job set a literal test password in the workflow file; value not copied | secret_in_source |
| geolibre-server-api | hardcoded test PostgreSQL password and DSN in .github/workflows/ci.yml:561 and :588, plus PKCS12 keystore password at :605 | CI identity-integration job writes literal test credentials in the workflow file; values not copied | secret_in_source |
| geolibre@. | hardcoded Keycloak test user password, client secret, and test account password in e2e/enterprise-sso/geolibre-realm.json:13, :24 and e2e/enterprise-sso/sso-sign-in.spec.ts:16, :42, :86 | Enterprise SSO E2E fixtures embed disposable test credentials in source; values not copied | secret_in_source |
| geolibre-desktop@apps/geolibre-desktop | optional whole-app Clerk/Auth0 gates and third-party tile/AI providers (Mapbox, Cesium ion, ArcGIS, Google Earth Engine, OpenAI, Anthropic, Gemini, Bedrock, Tavily) | core map workspace runs without accounts, but gated web deployments and proprietary provider features require operator/user third-party credentials | external_account_required |
| geolibre-ai-proxy-worker | Cloudflare AI Gateway, Tavily, and Typesafe System One API keys | workers/ai-proxy requires CF_AI_GATEWAY_TOKEN, CLOUDFLARE_ACCOUNT_ID, and GEOLIBRE_AI_PROXY_TOKEN secrets to forward requests | external_account_required |
| geolibre@. | lint, lint:syntax, lint:typed, typecheck, typecheck:fast, typecheck:tests, check:shared-deps, check:untested-modules, check:gis-portals, audit:ci, bundle:report, i18n:tools:check, gallery:check, plugins:docs:check (package.json:21-68) and release/publish workflows | linting, type-checking, auditing, and release publishing are outside the five command kinds | other_kind |
| @geolibre/collab-core | typecheck (packages/collab-core/package.json:14) | type-checking only; outside the five command kinds | other_kind |
| @geolibre/layer-limiter | typecheck (packages/geolibre-layer-limiter/package.json:24) | type-checking only; outside the five command kinds | other_kind |
| geolibre-ai-proxy-worker | typecheck (workers/ai-proxy/package.json:6) | type-checking only; outside the five command kinds | other_kind |
| geolibre-collab-worker | typecheck and deploy (workers/collab/package.json:7, :9) | type-checking and Cloudflare deployment are outside the five command kinds | other_kind |
| geolibre-collab-node | typecheck (workers/collab-node/package.json:8) | type-checking only; outside the five command kinds | other_kind |
| geolibre-tiles-worker | typecheck and deploy (workers/tiles/package.json:6, :8) | type-checking and Cloudflare deployment are outside the five command kinds | other_kind |
| geolibre-viewer-worker | typecheck (workers/viewer/package.json:6) | type-checking only; outside the five command kinds | other_kind |
| geolibre-server | SamGeo API segmentation server (GEOLIBRE_ML_SAMGEO_URL / GEOLIBRE_ML_SAMGEO_CMD) | the external samgeo-api server proxied by /ml/segment/* lives outside this repository | outside_repository |
| geolibre@. | GitHub Pages hosting repositories for web.geolibre.app (opengeos/geolibre-web) and studio.geolibre.app | web-deploy.yml and studio-deploy.yml force-push built bundles to external GitHub repositories | outside_repository |
| geolibre-desktop@apps/geolibre-desktop | automated UI test coverage for Android and iOS builds | android.yml and ios.yml run unit/policy tests and build artifacts, but no mobile UI emulator test harness is declared | not_established |
| geolibre-desktop@apps/geolibre-desktop/src-tauri | No dedicated starts command declared for geolibre-desktop@apps/geolibre-desktop/src-tauri. | Root orchestration or workspace commands run at whole_system level; no module-scoped command is declared. | not_started |
| geolibre-desktop@apps/geolibre-desktop/src-tauri | No dedicated tests command declared for geolibre-desktop@apps/geolibre-desktop/src-tauri. | Root orchestration or workspace commands run at whole_system level; no module-scoped command is declared. | no_tests |
| tauri-plugin-geolocation@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/ios | No dedicated build or test command declared for passive module tauri-plugin-geolocation@apps/geolibre-desktop/src-tauri/vendor/tauri-plugin-geolocation/ios. | Built or checked transitively by parent workspace/consumers. | not_established |
| geolibre@python | No dedicated tests command declared for geolibre@python. | Root orchestration or workspace commands run at whole_system level; no module-scoped command is declared. | no_tests |
