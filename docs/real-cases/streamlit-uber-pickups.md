# NYC Uber Pickups Demo (`streamlit-uber-pickups`)

Written by `python tests/references/case_pages.py` from the references in `examples/streamlit-uber-pickups/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/streamlit/demo-uber-nyc-pickups |
| commit | 62fa70f59da265450b97429e9bfae99b85bcacdd |
| licence | Apache-2.0 |
| why | a single-file Streamlit geographic data explorer in Python with a local gzipped CSV dataset, a remote GitHub fallback, Mapbox 3D hexagon maps via PyDeck, Altair histograms, and URL query-parameter state synchronization |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 11 |
| flows | 3 |
| flow steps | 15 |
| modules | 1 |
| entry points | 3 |
| routes joined to callers | 0 |
| external calls | 2 |
| stores | 5 |
| declared commands | 3 |
| proposed commands | 3 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NYC Uber Pickups Demo | altro |  |  |  | The whole system: a single-page Streamlit web application for exploring September 2014 New York City Uber pickup locations and per-minute ride volume. | . | `[{"at": "streamlit_app.py:27", "has": "NYC Ridesharing Demo"}]` |  |  |  |  |  |
| Visitor | attore | external |  |  | A person exploring NYC Uber pickup patterns in the browser by moving the hour slider or opening a shared URL. |  | `[{"at": "streamlit_app.py:133", "has": "Select hour of pickup"}]` | streamlit_app.py:133 |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that renders the Streamlit page, holds the URL query string, and displays the PyDeck 3D hexagon maps and Altair chart. |  | `[{"at": "streamlit_app.py:27", "has": "st.set_page_config"}]` | streamlit_app.py:27, streamlit_app.py:117 |  |  |  |  |
| GitHub | servizio o API | external |  |  | Hosts the raw uber-raw-data-sep14.csv.gz dataset file downloaded by pandas.read_csv when the archive is not present on local disk. |  | `[{"at": "streamlit_app.py:35", "has": "https://github.com/streamlit/demo-uber-nyc-pickups/raw/main/"}]` | streamlit_app.py:35 | github | provider | fallback remote source of the Uber pickup dataset | HTTPS file download when the local archive is absent |
| Mapbox | servizio o API | external |  |  | Provides the light-v9 map style referenced by all four PyDeck 3D hexagon maps. |  | `[{"at": "streamlit_app.py:59", "has": "mapbox://styles/mapbox/light-v9"}]` | streamlit_app.py:59 | mapbox | provider | basemap style and map tiles for the 3D hexagon maps | style URI loaded by PyDeck in the browser |
| Web app | applicazione |  | NYC Uber Pickups Demo | Browser | The Streamlit Python application serving the NYC Uber ridesharing dashboard, caching pickup data in memory, syncing the hour query parameter, and rendering maps and histogram. | streamlit_app.py | `[{"at": "streamlit_app.py:131", "has": "NYC Uber Ridesharing Data"}]` |  |  |  |  |  |
| Ridesharing dashboard | schermata |  | Web app | Browser | The single Streamlit page presenting the 0-23 pickup hour slider, four PyDeck 3D hexagon maps (All NYC, La Guardia, JFK, Newark), and the per-minute Altair area chart. | streamlit_app.py::map, streamlit_app.py::update_query_params | `[{"at": "streamlit_app.py:131", "has": "NYC Uber Ridesharing Data"}, {"at": "streamlit_app.py:182", "has": "st.altair_chart"}]` |  |  |  |  |  |
| Dataset loader and analytics | funzionalità |  | Web app |  | Loads and caches the first 100,000 pickup records, calculates the NYC midpoint, filters pickups for the chosen hour, and builds the 60-minute pickup histogram. | streamlit_app.py::load_data, streamlit_app.py::filterdata, streamlit_app.py::mpoint, streamlit_app.py::histdata | `[{"at": "streamlit_app.py:32", "has": "def load_data"}, {"at": "streamlit_app.py:96", "has": "def histdata"}]` |  |  |  |  |  |
| Dataset archive | filesystem |  | Web app |  | The committed 6.8 MB gzipped CSV file uber-raw-data-sep14.csv.gz on local disk holding September 2014 NYC Uber pickup records. | uber-raw-data-sep14.csv.gz, store:files/uber-raw-data-sep14.csv.gz | `[{"at": "streamlit_app.py:33", "has": "uber-raw-data-sep14.csv.gz"}]` |  |  |  |  |  |
| Uber pickups dataset | entità |  | Web app | Dataset archive | The in-memory DataFrame of 100,000 parsed pickup records (date/time, lat, lon) held in Streamlit's @st.cache_resource cache. | streamlit_app.py::load_data, store:cache/load_data | `[{"at": "streamlit_app.py:31", "has": "@st.cache_resource"}, {"at": "streamlit_app.py:40", "has": "names=["}]` |  |  |  |  |  |
| Selected pickup hour | entità |  | Web app | Browser | The active hour of day (0-23) synchronized between Streamlit session_state (pickup_hour, url_synced) and the browser URL query parameter (?pickup_hour=). | streamlit_app.py::update_query_params, store:streamlit/session_state/pickup_hour, store:browser/query_params/pickup_hour | `[{"at": "streamlit_app.py:117", "has": "st.query_params[\"pickup_hour\"]"}, {"at": "streamlit_app.py:118", "has": "st.session_state[\"pickup_hour\"]"}]` |  |  |  |  |  |

## 4. Flows

### Pickup data loading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Dataset archive, GitHub, Dataset loader and analytics, Uber pickups dataset |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Dataset loader and analytics | top-level load_data() call when streamlit_app.py executes |

**Effects**

| node | what |
| --- | --- |
| Uber pickups dataset | 100,000 NYC Uber pickup records (date/time, lat, lon) are cached in memory for subsequent reruns |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dataset archive | Dataset loader and analytics | local gzipped CSV archive | legge | streamlit_app.py:33 | uber-raw-data-sep14.csv.gz |
| 2 | Dataset loader and analytics | GitHub | fallback HTTPS request when local archive is absent | chiama | streamlit_app.py:35 | https://github.com/streamlit/demo-uber-nyc-pickups/raw/main/ |
| 3 | GitHub | Dataset loader and analytics | remote gzipped CSV pickup rows | legge | streamlit_app.py:37 | pd.read_csv( |
| 4 | Dataset loader and analytics | Uber pickups dataset | cached DataFrame of 100,000 parsed pickup records | scrive | streamlit_app.py:31 | @st.cache_resource |

### Pickup exploration by hour

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Ridesharing dashboard, Selected pickup hour, Dataset loader and analytics, Uber pickups dataset, Mapbox |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Ridesharing dashboard | Select hour of pickup slider (0-23) |

**Effects**

| node | what |
| --- | --- |
| Ridesharing dashboard | All NYC, La Guardia, JFK and Newark 3D hexagon maps and the per-minute area chart render for the selected hour |
| Selected pickup hour | URL query parameter pickup_hour is updated to match the slider |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Ridesharing dashboard | selected pickup hour (0 to 23) | attiva | streamlit_app.py:132 | st.slider( |
| 2 | Ridesharing dashboard | Selected pickup hour | updated pickup_hour in session state and query params | scrive | streamlit_app.py:127 | st.query_params["pickup_hour"] = hour_selected |
| 3 | Ridesharing dashboard | Dataset loader and analytics | selected hour for map filtering and minute histogram | chiama | streamlit_app.py:160 | filterdata(data, hour_selected) |
| 4 | Uber pickups dataset | Dataset loader and analytics | cached pickup records for filtering, midpoint and histogram | legge | streamlit_app.py:85 | df[df["date/time"].dt.hour == hour_selected] |
| 5 | Dataset loader and analytics | Ridesharing dashboard | filtered pickup coordinates, NYC midpoint and per-minute counts | trasferisce | streamlit_app.py:175 | chart_data = histdata(data, hour_selected) |
| 6 | Ridesharing dashboard | Mapbox | light-v9 basemap style request for the four PyDeck hexagon maps | chiama | streamlit_app.py:59 | mapbox://styles/mapbox/light-v9 |

### URL hour state sync

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Visitor, Browser, Ridesharing dashboard, Selected pickup hour |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Ridesharing dashboard | opening the Streamlit page with ?pickup_hour=<0-23> |

**Effects**

| node | what |
| --- | --- |
| Selected pickup hour | slider initializes to the URL hour once per session (url_synced=True) and stays mirrored in the browser URL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Browser | shared app URL carrying ?pickup_hour=<0-23> | attiva | streamlit_app.py:114 | ?pickup_hour=2 |
| 2 | Browser | Ridesharing dashboard | initial pickup_hour URL query parameter | trasferisce | streamlit_app.py:117 | st.query_params["pickup_hour"] |
| 3 | Ridesharing dashboard | Selected pickup hour | initial pickup_hour and url_synced flag in session state | scrive | streamlit_app.py:118 | st.session_state["pickup_hour"] = pickup_hour |
| 4 | Selected pickup hour | Ridesharing dashboard | initial slider value bound to pickup_hour session state | legge | streamlit_app.py:133 | key="pickup_hour" |
| 5 | Selected pickup hour | Browser | pickup_hour mirrored between Streamlit session state and browser URL query string | stessa informazione | streamlit_app.py:127 | st.query_params["pickup_hour"] = hour_selected |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | no |

| kind | path | manifest |
| --- | --- | --- |
| python-package | . | requirements.txt |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | module | app | web | yes | . | pip | requirements.txt |  | python |  | python, streamlit, pandas, numpy, pydeck, altair, mapbox, github | `{"command": "streamlit run https://raw.githubusercontent.com/streamlit/demo-uber-nyc-pickups/main/streamlit_app.py", "declared_in": "README.md:11", "port": null, "note": "README runs the remote raw GitHub URL; locally the checked-out script runs via streamlit run streamlit_app.py"}` |  | Streamlit app that explores Uber pickups in New York City with hexagon maps and hourly histograms. |

## 7. Edges between modules

None.

## 8. External services and projects

| type | declared_in | registry | url | used_by |
| --- | --- | --- | --- | --- |
| servizio o API | streamlit_app.py:35 | github | https://github.com/streamlit/demo-uber-nyc-pickups/raw/main/uber-raw-data-sep14.csv.gz | streamlit_app.py::load_data |
| servizio o API | streamlit_app.py:59 | mapbox | mapbox://styles/mapbox/light-v9 | streamlit_app.py::map |

## 9. Entry points

### route

None.

### page

| module | title | heading | at | route | query_params |
| --- | --- | --- | --- | --- | --- |
| . | NYC Ridesharing Demo | NYC Uber Ridesharing Data | streamlit_app.py:27 | / | pickup_hour |

### action

| module | label | widget | in | at | handler | does |
| --- | --- | --- | --- | --- | --- | --- |
| . | Select hour of pickup | slider | streamlit_app.py | streamlit_app.py:132 | streamlit_app.py::update_query_params | updates session_state['pickup_hour'] and st.query_params['pickup_hour'] and triggers a Streamlit rerun to refresh the four PyDeck maps and the Altair per-minute histogram |

### main

| module | what | at |
| --- | --- | --- |
| . | Top-level Streamlit script execution: loads cached dataset, syncs pickup_hour query parameter on initial load, and renders the slider, four PyDeck maps, and Altair area chart. | streamlit_app.py:107 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| method | to | what | caller | url | used_by |
| --- | --- | --- | --- | --- | --- |
| GET | github | fallback HTTPS download of the gzipped CSV pickup dataset via pandas.read_csv when uber-raw-data-sep14.csv.gz is not present locally | streamlit_app.py:37 | https://github.com/streamlit/demo-uber-nyc-pickups/raw/main/uber-raw-data-sep14.csv.gz | streamlit_app.py::load_data |
|  | mapbox | requests mapbox://styles/mapbox/light-v9 basemap style in the browser via PyDeck/deck.gl for each of the four 3D hexagon maps | streamlit_app.py:59 |  | streamlit_app.py::map |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| files/uber-raw-data-sep14.csv.gz | committed gzipped CSV dataset on local disk (6.8 MB), read before falling back to GitHub | streamlit_app.py:33 | filesystem |  | streamlit_app.py::load_data |
| cache/load_data | Streamlit @st.cache_resource in-memory cache holding the 100,000-row pickup DataFrame | streamlit_app.py:31 | entità | streamlit_app.py::load_data | streamlit_app.py:107 |
| cache/derived_views | Streamlit @st.cache_data in-memory caches for hourly filtered DataFrames, citywide midpoint, and per-minute histograms | streamlit_app.py:83, streamlit_app.py:89, streamlit_app.py:95 | entità | streamlit_app.py::filterdata, streamlit_app.py::mpoint, streamlit_app.py::histdata | streamlit_app.py:154, streamlit_app.py:160, streamlit_app.py:164, streamlit_app.py:168, streamlit_app.py:172, streamlit_app.py:175 |
| streamlit/session_state/pickup_hour | Streamlit session_state keys pickup_hour and url_synced | streamlit_app.py:115, streamlit_app.py:118, streamlit_app.py:133 | entità | streamlit_app.py:118, streamlit_app.py:119, streamlit_app.py:132 | streamlit_app.py:115, streamlit_app.py::update_query_params |
| browser/query_params/pickup_hour | Browser URL query parameter ?pickup_hour=<0-23> synchronized through st.query_params | streamlit_app.py:117, streamlit_app.py:127 | entità | streamlit_app.py::update_query_params | streamlit_app.py:117 |

## 13. Configuration

| kind | declared_in | key | value | reads |
| --- | --- | --- | --- | --- |
| literal Streamlit page configuration | streamlit_app.py:27 | page_config | `{"layout": "wide", "page_title": "NYC Ridesharing Demo", "page_icon": ":taxi:"}` |  |
| literal constant limiting CSV rows loaded to 100,000 (~10% of the dataset) | streamlit_app.py:39 | nrows | 100000 | streamlit_app.py::load_data |
| literal constant | streamlit_app.py:59 | map_style | mapbox://styles/mapbox/light-v9 | streamlit_app.py::map |
| literal constants (la_guardia, jfk, newark, zoom_level) | streamlit_app.py:150, streamlit_app.py:151, streamlit_app.py:152, streamlit_app.py:153 | airport_coordinates |  | streamlit_app.py:164, streamlit_app.py:168, streamlit_app.py:172 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | from_docs | note | in_daodan | needs | port | surface | before |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | . |  | . | pip, install, --upgrade, streamlit | project | dichiarato | README.md:10 | pip install --upgrade streamlit | Installs or upgrades Streamlit from PyPI as documented in the README. | yes | Installs the latest Streamlit release rather than the pinned streamlit==1.40.0 in requirements.txt. | not measured |  |  |  |  |
| prepares | . |  | . | pip, install, -r, requirements.txt | convention | dichiarato | requirements.txt:1 | streamlit==1.40.0 | Installs the pinned Streamlit version and its transitive dependencies (altair, numpy, pandas, pydeck) from requirements.txt. |  |  | not measured | `{"files": [{"name": "requirements.txt", "at": "requirements.txt:1"}]}` |  |  |  |
| starts | . | Ridesharing dashboard | . | streamlit, run, https://raw.githubusercontent.com/streamlit/demo-uber-nyc-pickups/main/streamlit_app.py | project | dichiarato | README.md:11 | streamlit run https://raw.githubusercontent.com/streamlit/demo-uber-nyc-pickups/main/streamlit_app.py | Starts the Streamlit ridesharing dashboard directly from the remote GitHub raw script URL as documented in the README. | yes | Runs the upstream main branch file rather than the checked-out streamlit_app.py, and fetches uber-raw-data-sep14.csv.gz from GitHub if not present in the working directory. Streamlit listens on its default port (8501), which no file in the repository declares. | not measured | `{"commands": [{"name": "pip install --upgrade streamlit", "at": "README.md:10"}]}` |  | web | `[{"root": ".", "argv": ["pip", "install", "--upgrade", "streamlit"], "declared_in": "README.md:10"}]` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | surface | before | needs | rests_on | note | in_daodan | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | . | Ridesharing dashboard | . | streamlit, run, streamlit_app.py | proposal | proposto | Starts the checked-out Streamlit ridesharing dashboard locally. | README.md:11 runs streamlit against the remote GitHub raw URL; running streamlit run streamlit_app.py starts the checked-out application locally using the pinned dependency and local archive. |  | web | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "requirements.txt:1"}]` | `{"files": [{"name": "uber-raw-data-sep14.csv.gz", "at": "streamlit_app.py:33"}], "commands": [{"name": "pip install -r requirements.txt", "at": "requirements.txt:1"}]}` | streamlit_app.py:27, requirements.txt:1, README.md:11 | Falls back to downloading uber-raw-data-sep14.csv.gz from GitHub if the local archive is absent (streamlit_app.py:34-35). Streamlit listens on its default port (8501), which no file in the repository declares. | not measured |  |
| starts |  | Ridesharing dashboard | . | streamlit, run, streamlit_app.py | proposal | proposto | Starts the complete single-process NYC Uber Pickups Demo application locally. | The entire system is a single Streamlit process with no separate backend or database; README.md:11 targets the remote GitHub raw URL, so running streamlit run streamlit_app.py starts the complete checked-out application locally. |  | web | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "requirements.txt:1"}]` | `{"files": [{"name": "uber-raw-data-sep14.csv.gz", "at": "streamlit_app.py:33"}], "commands": [{"name": "pip install -r requirements.txt", "at": "requirements.txt:1"}]}` | streamlit_app.py:27, requirements.txt:1, README.md:11 | Falls back to downloading uber-raw-data-sep14.csv.gz from GitHub if the local archive is absent (streamlit_app.py:34-35). Streamlit listens on its default port (8501), which no file in the repository declares. | not measured | yes |
| debug | . | Ridesharing dashboard | . | python, -m, debugpy, --listen, 5678, -m, streamlit, run, streamlit_app.py, --server.fileWatcherType, none | proposal | proposto | Starts the local Streamlit ridesharing dashboard under debugpy listening on port 5678. | debugpy is the documented convention to attach a debugger to a Python process; disabling Streamlit's file watcher keeps debugging attached to a single server process. |  | web | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "requirements.txt:1"}]` | `{"tools": [{"name": "debugpy", "at": "requirements.txt:1"}]}` | streamlit_app.py:27, requirements.txt:1 | debugpy is not listed in requirements.txt and must be installed separately. | not measured |  |

## 16. Environment variables and credentials

None.

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| README.md, LICENSE, uber_demo.png, requirements.txt and .github/CODEOWNERS belong to no child node | documentation, demo image, package manifest and GitHub code-ownership metadata; they are only under the whole-system node |
| Mapbox tile requests and token handling | streamlit_app.py:59 passes mapbox://styles/mapbox/light-v9 to pydeck.Deck, but actual tile HTTP requests and any Mapbox API token lookup happen inside PyDeck/deck.gl and Streamlit |
| Streamlit Community Cloud hosting referenced in README.md:1 and streamlit_app.py:114 | only a README badge and a code comment mention share.streamlit.io; no deployment manifest exists in the repository |
| HTTP routes and WebSocket protocol of the web UI | Streamlit generates the HTTP server and WebSocket widget transport internally from streamlit_app.py without declared route handlers in project code |

### Of the graph

| what | class |
| --- | --- |
| altair, numpy, pandas and pydeck are imported directly in streamlit_app.py (lines 20-23) without being declared in requirements.txt | dependency_outside_manifest |
| Streamlit serves the single-page web UI over its internal HTTP and WebSocket server without explicit HTTP route declarations in project code | framework_routes |
| PyDeck/deck.gl fetches Mapbox styles and map tiles in the browser from mapbox://styles/mapbox/light-v9 (streamlit_app.py:59); exact HTTP endpoints and any token lookup reside in the library | address_in_library |
| histdata(df, hr) at streamlit_app.py:97 indexes the module-level global data using a mask computed on parameter df, assuming df and data are identical | note |
| if ?pickup_hour= is given a non-integer value, int(st.query_params['pickup_hour']) at streamlit_app.py:117 raises ValueError because only KeyError is caught at line 120 | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| . | no automated tests exist for the Python application | the repository contains only streamlit_app.py, requirements.txt, the dataset archive, demo image, documentation and CODEOWNERS, with no test files or test runner | no_tests |
| . | no UI or browser tests exist for Ridesharing dashboard | no Playwright, Selenium, Cypress or Streamlit AppTest suite is present in the repository | no_ui_tests |
| . | listening port of streamlit run | neither README.md:11 nor any configuration file names a port; Streamlit uses its built-in default (8501) unless overridden | port_not_declared |
| . | the application has no authentication or login flow | streamlit_app.py exposes the NYC Uber pickups dashboard directly to any visitor without credentials | no_login |
| . | Mapbox token configuration for the PyDeck basemap style | streamlit_app.py:59 passes map_style='mapbox://styles/mapbox/light-v9' without reading MAPBOX_API_KEY or declaring a Streamlit config file; token handling depends on PyDeck/Streamlit defaults or runtime environment | not_established |
| . | required Python runtime version | no pyproject.toml, runtime.txt, .python-version, Dockerfile or CI workflow declares a Python version; only streamlit==1.40.0 is pinned in requirements.txt:1 | not_established |
| . | Streamlit Community Cloud hosting configuration | README.md:1 and streamlit_app.py:114 link to share.streamlit.io/streamlit/demo-uber-nyc-pickups/main, which is configured outside this repository | outside_repository |
