# Hexapod Robot Simulator (`hexapod-simulator`)

Written by `python tests/references/case_pages.py` from the references in `examples/hexapod-simulator/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/mithi/hexapod-robot-simulator |
| commit | 35d83a83880e633ce13489d14ab1b19048332f51 |
| licence | MIT |
| why | Python Plotly Dash interactive 3D hexapod robot web simulator with client-side SPA routing, hidden-div state passing, forward and inverse kinematics solvers on NumPy, and no database or authentication |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 29 |
| flows | 11 |
| flow steps | 67 |
| modules | 1 |
| entry points | 45 |
| routes joined to callers | 9 |
| external calls | 8 |
| stores | 6 |
| declared commands | 9 |
| proposed commands | 1 |
| environment variables | 1 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hexapod Robot Simulator | altro |  |  |  | Browser-based 3D hexapod robot simulator built with Plotly Dash and NumPy, supporting forward kinematics, inverse kinematics, uniform leg patterns, and custom robot dimensions. | . | `[{"at": "texts.py:1", "has": "Mithi's Hexapod Robot Simulator"}, {"at": "app.py:6", "has": "dash.Dash(__name__"}]` |  |  |  |  |  |  |
| Web simulator | applicazione |  | Hexapod Robot Simulator | Browser | The Plotly Dash web application that renders the four interactive simulator pages, dispatches callbacks, styles the interface, and exposes the WSGI server. | app.py, index.py, settings.py, style_settings.py, texts.py, pages, widgets, assets, external_css, Procfile, requirements.txt | `[{"at": "index.py:56", "has": "app.layout = html.Div("}, {"at": "Procfile:1", "has": "web: gunicorn index:server"}]` |  |  |  |  |  |  |
| Kinematics and plotting engine | funzionalità |  | Hexapod Robot Simulator |  | Pure-Python and NumPy domain library computing 3D hexapod geometry, ground-contact stability, inverse kinematics, and Plotly 3D figure updates. | hexapod | `[{"at": "hexapod/models.py:95", "has": "class VirtualHexapod:"}, {"at": "hexapod/plotter.py:9", "has": "class HexapodPlotter:"}]` |  |  |  |  |  |  |
| Test suite | altro |  | Hexapod Robot Simulator |  | Pytest unit tests and fixture cases validating forward kinematics, inverse kinematics, uniform leg patterns, and production flag defaults. | tests | `[{"at": "tests/test_ik.py:33", "has": "def test_sample_ik():"}, {"at": "tests/test_kinematics.py:16", "has": "def test_sample_kinematics():"}]` |  |  |  |  |  |  |
| CI and code quality automation | altro |  | Hexapod Robot Simulator |  | Travis CI build configuration, local bash checker script, and flake8, pylint, and Code Climate quality settings. | .travis.yml, .codeclimate.yml, .flake8, .pylintrc, checker | `[{"at": ".travis.yml:4", "has": "language: python"}, {"at": "checker:3", "has": "python -m pytest"}]` |  |  |  |  |  |  |
| Dash server and router | servizio o API |  | Web simulator |  | Creates the Dash and Flask WSGI server, configures external stylesheets and secret_key, renders shared navigation, and switches pages on URL pathname changes. | app.py, index.py, settings.py, style_settings.py, texts.py, Procfile | `[{"at": "app.py:8", "has": "server = app.server"}, {"at": "index.py:82", "has": "def display_page(pathname):"}]` | GET /, GET /kinematics, GET /inverse-kinematics, GET /leg-patterns, POST /_dash-update-component |  |  |  |  |  |
| Landing page | schermata |  | Web simulator | Browser | Root page (and fallback for unrecognized URLs) displaying an animated hexapod robot preview image. | pages/page_landing.py | `[{"at": "pages/page_landing.py:4", "has": "img = html.Img(src=URL_IMG_LANDING"}, {"at": "index.py:74", "has": "ROOT_PATH: page_landing.layout"}]` | GET / |  |  |  |  |  |
| Kinematics page | schermata |  | Web simulator | Browser | Forward kinematics screen with 6 robot dimension inputs, 18 individual leg joint controls, stability alert output, and an interactive 3D Plotly graph. | pages/page_kinematics.py, pages/shared.py, pages/helpers.py, widgets/dimensions_ui.py, widgets/section_maker.py, widgets/pose_control | `[{"at": "pages/page_kinematics.py:42", "has": "def update_kinematics_page("}, {"at": "index.py:72", "has": "KINEMATICS_PAGE_PATH: page_kinematics.layout"}]` | GET /kinematics |  |  |  |  |  |
| Inverse Kinematics page | schermata |  | Web simulator | Browser | Inverse kinematics screen with 6 robot dimension inputs, 8 vertical DAQ sliders for stance, translation, and rotation, a computed joint-angles table, and a 3D Plotly graph. | pages/page_inverse.py, pages/shared.py, pages/helpers.py, widgets/dimensions_ui.py, widgets/section_maker.py, widgets/ik_ui.py | `[{"at": "pages/page_inverse.py:38", "has": "def update_inverse_page("}, {"at": "index.py:71", "has": "IK_PAGE_PATH: page_inverse.layout"}]` | GET /inverse-kinematics |  |  |  |  |  |
| Leg Patterns page | schermata |  | Web simulator | Browser | Uniform leg patterns screen with 6 robot dimension inputs, 3 DAQ sliders for shared alpha, beta, and gamma leg angles, alert output, and a 3D Plotly graph. | pages/page_patterns.py, pages/shared.py, pages/helpers.py, widgets/dimensions_ui.py, widgets/section_maker.py, widgets/leg_patterns_ui.py | `[{"at": "pages/page_patterns.py:35", "has": "def update_patterns_page("}, {"at": "index.py:73", "has": "PATTERNS_PAGE_PATH: page_patterns.layout"}]` | GET /leg-patterns |  |  |  |  |  |
| Browser simulation state | entità |  | Web simulator | Browser | Transient client-side DOM state passed between Dash callbacks: hidden JSON divs for dimensions and page parameters plus the Plotly figure and 3D camera relayoutData. | store:dash-dom/hexapod-dimensions-values, store:dash-dom/parameters-kinematics, store:dash-dom/parameters-inverse, store:dash-dom/parameters-pattens, store:dash-graph/figure-and-camera | `[{"at": "pages/shared.py:19", "has": "DIMENSIONS_HIDDEN_SECTION_ID = \"hexapod-dimensions-values\""}, {"at": "pages/shared.py:91", "has": "State(graph_id, \"relayoutData\")"}]` |  |  |  |  |  |  |
| Static favicon asset | filesystem |  | Web simulator |  | Favicon icon file on disk, automatically discovered and served by Dash from the assets folder. | assets/favicon.ico | `[{"at": "app.py:6", "has": "dash.Dash(__name__"}]` | GET /assets/favicon.ico |  |  |  |  |  |
| External stylesheet sources | altro |  | Web simulator |  | Source dark and light CSS theme files tracked in this repository whose published copies are served from GitHub Pages. | external_css/dark.css, external_css/light.css | `[{"at": "external_css/dark.css:6", "has": "fonts.googleapis.com"}, {"at": "external_css/light.css:1", "has": "fonts.googleapis.com"}]` |  |  |  |  |  |  |
| Virtual hexapod model | funzionalità |  | Kinematics and plotting engine |  | 3D kinematic model of the hexagonal body and six 3-DOF legs, validating joint limits and computing forward-kinematics transforms and body twisting. | hexapod/models.py, hexapod/linkage.py, hexapod/points.py, hexapod/const.py, hexapod/templates/pose_template.py | `[{"at": "hexapod/models.py:119", "has": "def update(self, poses, assume_ground_targets=True):"}, {"at": "hexapod/linkage.py:68", "has": "class Linkage:"}]` |  |  |  |  |  |  |
| Ground contact solver | funzionalità |  | Kinematics and plotting engine |  | Determines which legs touch the ground plane, checks COG support-polygon stability, and computes the body normal vector and height. | hexapod/ground_contact_solver | `[{"at": "hexapod/ground_contact_solver/ground_contact_solver.py:37", "has": "def compute_orientation_properties(legs):"}, {"at": "hexapod/ground_contact_solver/ground_contact_solver2.py:48", "has": "def compute_orientation_properties(legs):"}]` |  |  |  |  |  |  |
| Inverse kinematics solver | funzionalità |  | Kinematics and plotting engine |  | Solves all 18 leg joint angles for a target body stance, shift, and rotation, and optionally recomputes and realigns the hexapod against ground contacts. | hexapod/ik_solver/ik_solver2.py, hexapod/ik_solver/ik_solver.py, hexapod/ik_solver/recompute_hexapod.py, hexapod/ik_solver/helpers.py, hexapod/ik_solver/shared.py | `[{"at": "hexapod/ik_solver/ik_solver2.py:55", "has": "def inverse_kinematics_update(hexapod, ik_parameters):"}, {"at": "hexapod/ik_solver/recompute_hexapod.py:15", "has": "def recompute_hexapod(dimensions, ik_parameters, poses):"}]` |  |  |  |  |  |  |
| 3D figure plotter | funzionalità |  | Kinematics and plotting engine |  | Builds and updates the Plotly 3D scene dictionary (body mesh, legs, support polygon, local and global coordinate axes, axis bounds, and camera view). | hexapod/plotter.py, hexapod/templates/figure_template.py | `[{"at": "hexapod/plotter.py:14", "has": "def update(fig, hexapod):"}, {"at": "hexapod/templates/figure_template.py:20", "has": "data = ["}]` |  |  |  |  |  |  |
| Travis CI pipeline | altro |  | CI and code quality automation | TravisCI | CI build specification on Python 3.8.1 installing packages, compiling Python files, running flake8, pylint, and pytest under coverage, and uploading to Codecov. | .travis.yml | `[{"at": ".travis.yml:16", "has": "coverage run -m pytest"}, {"at": ".travis.yml:21", "has": "- codecov"}]` |  |  |  |  |  |  |
| Local checker script | altro |  | CI and code quality automation |  | Local Bash verification script running black, pytest, py_compile, flake8, and pylint with repository linter configs. | checker, .flake8, .pylintrc | `[{"at": "checker:1", "has": "#!/usr/bin/env bash"}, {"at": ".flake8:1", "has": "[flake8]"}]` |  |  |  |  |  |  |
| Code Climate config | altro |  | CI and code quality automation | Code Climate | Maintainability check thresholds and file exclusions read by Code Climate. | .codeclimate.yml | `[{"at": ".codeclimate.yml:1", "has": "version: \"2\""}]` |  |  |  |  |  |  |
| User | attore | external |  |  | Person exploring and controlling the 3D hexapod robot in a web browser. |  | `[{"at": "index.py:44", "has": "Inverse Kinematics"}]` |  | index.py:24, widgets/dimensions_ui.py:11, widgets/ik_ui.py:29 |  |  |  |  |
| Developer | attore | external |  |  | Person running the simulator locally, executing the checker script, or pushing code changes. |  | `[{"at": "README.md:58", "has": "python index.py"}]` |  | README.md:58, checker:1 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser rendering the Dash React/Plotly interface, holding transient DOM state, and fetching external stylesheets, fonts, and the landing GIF. |  | `[{"at": "index.py:59", "has": "dcc.Location(id=\"url\""}, {"at": "pages/shared.py:48", "has": "dcc.Graph("}]` |  | app.py:6, index.py:59, pages/shared.py:48 |  |  |  |  |
| Github Pages | servizio o API | external |  |  | mithi.github.io serving dark.css, light.css, and the landing page animation v2-hexapod-1.gif. |  | `[{"at": "style_settings.py:3", "has": "https://mithi.github.io/hexapod-robot-simulator/dark.css"}, {"at": "texts.py:5", "has": "https://mithi.github.io/robotics-blog/v2-hexapod-1.gif"}]` |  | style_settings.py:3, style_settings.py:4, texts.py:5 | github.pages | provider | static host of theme stylesheets and landing animation | CSS stylesheets and GIF image fetched by the browser |
| Google Fonts | servizio o API | external |  |  | fonts.googleapis.com serving the Libre Franklin typeface imported by both theme stylesheets. |  | `[{"at": "external_css/dark.css:6", "has": "https://fonts.googleapis.com/css2?family=Libre+Franklin"}]` |  | external_css/dark.css:6, external_css/light.css:1 |  | provider | web font host | CSS @import fetched by the browser |
| TravisCI | servizio o API | external |  |  | Continuous integration service executing the Python 3.8.1 build, lint, test, and coverage pipeline. |  | `[{"at": ".travis.yml:6", "has": "\"3.8.1\""}]` |  | .travis.yml:4 | travisci | provider | continuous integration runner | build configuration read on repository pushes |
| Codecov | servizio o API | external |  |  | Coverage tracking service receiving reports uploaded by the codecov CLI from Travis CI. |  | `[{"at": ".travis.yml:21", "has": "- codecov"}]` |  | .travis.yml:10, .travis.yml:21 | codecov | provider | test coverage reporting | CLI upload after CI tests succeed |
| Code Climate | servizio o API | external |  |  | Static maintainability service reading complexity and length thresholds from .codeclimate.yml. |  | `[{"at": ".codeclimate.yml:8", "has": "argument-count:"}]` |  | .codeclimate.yml:1 | codeclimate | provider | automated code maintainability analysis | configuration file read on repository changes |
| PyPI | servizio o API | external |  |  | Package registry from which pip installs requirements.txt dependencies and codecov. |  | `[{"at": ".travis.yml:9", "has": "pip install -r requirements.txt"}]` |  | .travis.yml:9, .travis.yml:10 |  | provider | Python package index | pip package installation during CI and setup |

## 4. Flows

### Page navigation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Dash server and router, Landing page, Kinematics page, Inverse Kinematics page, Leg Patterns page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Dash server and router | dcc.Link items in div_header and div_footer updating dcc.Location(id='url') |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Landing page | rendered in page-content on / or fallback |
| shown value | Kinematics page | rendered in page-content on /kinematics |
| shown value | Inverse Kinematics page | rendered in page-content on /inverse-kinematics |
| shown value | Leg Patterns page | rendered in page-content on /leg-patterns |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Dash server and router | click on a header or footer navigation link changing the URL pathname | attiva | index.py:42 | dcc.Link("● Leg Patterns" |
| 2 | Dash server and router | Landing page | landing layout for / or any unknown path | chiama | index.py:74 | ROOT_PATH: page_landing.layout |
| 3 | Dash server and router | Kinematics page | forward kinematics layout for /kinematics | chiama | index.py:72 | KINEMATICS_PAGE_PATH: page_kinematics.layout |
| 4 | Dash server and router | Inverse Kinematics page | inverse kinematics layout for /inverse-kinematics | chiama | index.py:71 | IK_PAGE_PATH: page_inverse.layout |
| 5 | Dash server and router | Leg Patterns page | leg patterns layout for /leg-patterns | chiama | index.py:73 | PATTERNS_PAGE_PATH: page_patterns.layout |

### Robot dimensions configuration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Kinematics page, Inverse Kinematics page, Leg Patterns page, Browser simulation state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Kinematics page | six numeric dimension inputs (widget-dimension-*) |
| controllo dell'interfaccia | Inverse Kinematics page | six numeric dimension inputs (widget-dimension-*) |
| controllo dell'interfaccia | Leg Patterns page | six numeric dimension inputs (widget-dimension-*) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser simulation state | hexapod-dimensions-values hidden div updated, triggering the active page's graph callback |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Kinematics page | numeric changes to front, side, middle, coxia, femur, or tibia | attiva | widgets/dimensions_ui.py:31 | WIDGET_NAMES = ["front", "side", "middle", "coxia", "femur", "tibia"] |
| 2 | User | Inverse Kinematics page | numeric changes to the six robot dimensions | attiva | pages/shared.py:72 | DIMENSIONS_WIDGETS_SECTION, |
| 3 | User | Leg Patterns page | numeric changes to the six robot dimensions | attiva | pages/shared.py:72 | DIMENSIONS_WIDGETS_SECTION, |
| 4 | Kinematics page | Browser simulation state | serialized robot dimensions JSON in hexapod-dimensions-values | scrive | pages/shared.py:37 | return json.dumps(dimensions) |
| 5 | Inverse Kinematics page | Browser simulation state | serialized robot dimensions JSON in hexapod-dimensions-values | scrive | pages/shared.py:37 | return json.dumps(dimensions) |
| 6 | Leg Patterns page | Browser simulation state | serialized robot dimensions JSON in hexapod-dimensions-values | scrive | pages/shared.py:37 | return json.dumps(dimensions) |

### Forward kinematics simulation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Kinematics page, Browser simulation state, Virtual hexapod model, Ground contact solver, 3D figure plotter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Kinematics page | 18 leg joint inputs (widget-<leg>-<joint>) or dimensions change |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser simulation state | updated parameters-kinematics JSON and graph-kinematics figure |
| shown value | Kinematics page | updated 3D hexapod scene or alert banner |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Kinematics page | changes to any of the 18 leg joint angle controls | attiva | pages/page_kinematics.py:70 | def update_poses( |
| 2 | Kinematics page | Browser simulation state | serialized 6-leg joint poses JSON in parameters-kinematics | scrive | pages/page_kinematics.py:79 | return json.dumps({ |
| 3 | Browser simulation state | Kinematics page | dimensions JSON, poses JSON, previous figure, and 3D camera relayoutData | legge | pages/page_kinematics.py:42 | def update_kinematics_page(dimensions_json, poses_json, relayout_data, figure): |
| 4 | Kinematics page | Virtual hexapod model | dimensions and 18 joint angles with assume_ground_targets=False | chiama | pages/page_kinematics.py:49 | hexapod.update(poses, assume_ground_targets=False) |
| 5 | Virtual hexapod model | Ground contact solver | six updated leg linkages for general ground-contact search | chiama | hexapod/models.py:138 | gc2.compute_orientation_properties(self.legs) |
| 6 | Kinematics page | 3D figure plotter | updated hexapod geometry, figure dictionary, and camera view | chiama | pages/page_kinematics.py:53 | BASE_PLOTTER.update(figure, hexapod) |
| 7 | Kinematics page | Browser simulation state | updated Plotly figure dictionary stored on graph-kinematics | scrive | pages/page_kinematics.py:55 | return figure, "" |
| 8 | Kinematics page | User | rendered 3D hexapod plot or instability/range alert message | trasferisce | pages/page_kinematics.py:51 | return figure, helpers.make_alert_message(alert) |

### Inverse kinematics simulation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Inverse Kinematics page, Browser simulation state, Virtual hexapod model, Inverse kinematics solver, Ground contact solver, 3D figure plotter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Inverse Kinematics page | 8 vertical DAQ sliders (hip_stance, leg_stance, percent_x/y/z, rot_x/y/z) or dimensions change |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser simulation state | updated parameters-inverse JSON and graph-inverse figure |
| shown value | Inverse Kinematics page | updated 3D hexapod scene and computed leg joint angles table or error alert |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Inverse Kinematics page | changes to stance, translation, or rotation DAQ sliders | attiva | pages/page_inverse.py:69 | def update_ik_parameters( |
| 2 | Inverse Kinematics page | Browser simulation state | serialized IK parameters JSON in parameters-inverse | scrive | pages/page_inverse.py:73 | return json.dumps( |
| 3 | Browser simulation state | Inverse Kinematics page | dimensions JSON, IK parameters JSON, previous figure, and 3D camera relayoutData | legge | pages/page_inverse.py:38 | def update_inverse_page(dimensions_json, ik_parameters_json, relayout_data, figure): |
| 4 | Inverse Kinematics page | Virtual hexapod model | robot dimensions to construct initial hexapod | chiama | pages/page_inverse.py:42 | hexapod = VirtualHexapod(dimensions) |
| 5 | Inverse Kinematics page | Inverse kinematics solver | initial hexapod and IK parameters for solving joint angles | chiama | pages/page_inverse.py:45 | poses, hexapod = inverse_kinematics_update(hexapod, ik_parameters) |
| 6 | Inverse Kinematics page | Inverse kinematics solver | dimensions, IK parameters, and solved poses for ground-aligned recomputation when RECOMPUTE_HEXAPOD is true | chiama | pages/page_inverse.py:51 | hexapod = recompute_hexapod(dimensions, ik_parameters, poses) |
| 7 | Inverse kinematics solver | Virtual hexapod model | starting stance, body rotation/translation, and recomputed poses | chiama | hexapod/ik_solver/ik_solver2.py:124 | self.hexapod.update_stance( |
| 8 | Virtual hexapod model | Ground contact solver | six leg linkages for assumed ground-contact stability calculation | chiama | hexapod/models.py:136 | gc.compute_orientation_properties(self.legs) |
| 9 | Inverse Kinematics page | 3D figure plotter | solved hexapod geometry, figure dictionary, and camera view | chiama | pages/page_inverse.py:55 | BASE_PLOTTER.update(figure, hexapod) |
| 10 | Inverse Kinematics page | Browser simulation state | updated Plotly figure dictionary stored on graph-inverse | scrive | pages/page_inverse.py:57 | return figure, helpers.make_poses_message(poses) |
| 11 | Inverse Kinematics page | User | rendered 3D hexapod plot and 18-angle table, or reachability alert | trasferisce | pages/page_inverse.py:57 | helpers.make_poses_message(poses) |

### Uniform leg patterns simulation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Leg Patterns page, Browser simulation state, Virtual hexapod model, Ground contact solver, 3D figure plotter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Leg Patterns page | three DAQ sliders (widget-alpha, widget-beta, widget-gamma) or dimensions change |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Browser simulation state | updated parameters-pattens JSON and graph-patterns figure |
| shown value | Leg Patterns page | updated 3D hexapod scene or alert banner |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Leg Patterns page | changes to shared alpha, beta, or gamma DAQ sliders | attiva | pages/page_patterns.py:60 | def update_poses_alpha_beta_gamma(alpha, beta, gamma): |
| 2 | Leg Patterns page | Browser simulation state | serialized uniform 6-leg pose JSON in parameters-pattens | scrive | pages/page_patterns.py:61 | return json.dumps(helpers.make_pose(alpha, beta, gamma)) |
| 3 | Browser simulation state | Leg Patterns page | dimensions JSON, uniform poses JSON, previous figure, and 3D camera relayoutData | legge | pages/page_patterns.py:35 | def update_patterns_page(dimensions_json, poses_json, relayout_data, figure): |
| 4 | Leg Patterns page | Virtual hexapod model | dimensions and uniform poses with default assumed ground contacts | chiama | pages/page_patterns.py:42 | hexapod.update(poses) |
| 5 | Virtual hexapod model | Ground contact solver | six leg linkages for fast assumed ground-contact orientation | chiama | hexapod/models.py:136 | gc.compute_orientation_properties(self.legs) |
| 6 | Leg Patterns page | 3D figure plotter | updated hexapod geometry, figure dictionary, and camera view | chiama | pages/page_patterns.py:46 | BASE_PLOTTER.update(figure, hexapod) |
| 7 | Leg Patterns page | Browser simulation state | updated Plotly figure dictionary stored on graph-patterns | scrive | pages/page_patterns.py:48 | return figure, "" |
| 8 | Leg Patterns page | User | rendered 3D hexapod plot or instability/range alert message | trasferisce | pages/page_patterns.py:44 | return figure, helpers.make_alert_message(alert) |

### External theme, font, and landing asset loading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | User, Browser, Dash server and router, Static favicon asset, Landing page, Github Pages, Google Fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Dash server and router | GET / initial page load |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Browser | themed Dash interface with Libre Franklin font, favicon, and landing GIF |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Browser | opening of the simulator web URL | attiva | index.py:56 | app.layout = html.Div( |
| 2 | Browser | Dash server and router | HTTP request for Dash HTML shell and static assets | chiama | app.py:6 | external_stylesheets=EXTERNAL_STYLESHEETS |
| 3 | Static favicon asset | Dash server and router | favicon.ico read from assets folder | legge | app.py:6 | dash.Dash(__name__ |
| 4 | Dash server and router | Browser | page shell with external stylesheet link and favicon | trasferisce | style_settings.py:6 | EXTERNAL_STYLESHEETS = [DARK_CSS_PATH] |
| 5 | Dash server and router | Landing page | root page layout rendered inside page-content | chiama | index.py:74 | ROOT_PATH: page_landing.layout |
| 6 | Browser | Github Pages | request for dark.css or light.css theme stylesheet | usa | style_settings.py:3 | DARK_CSS_PATH = "https://mithi.github.io/hexapod-robot-simulator/dark.css" |
| 7 | Browser | Google Fonts | request for Libre Franklin font via CSS @import | usa | external_css/dark.css:6 | fonts.googleapis.com/css2?family=Libre+Franklin |
| 8 | Landing page | Github Pages | request for landing preview animation v2-hexapod-1.gif | usa | pages/page_landing.py:4 | html.Img(src=URL_IMG_LANDING |

### Stylesheet mirror on GitHub Pages

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | dati |
| nodes | External stylesheet sources, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | External stylesheet sources | edits to external_css/dark.css or external_css/light.css |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Github Pages | published CSS URLs loaded by Dash pages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | External stylesheet sources | Github Pages | dark.css and light.css theme stylesheets published externally to mithi.github.io | stessa informazione | style_settings.py:3 | https://mithi.github.io/hexapod-robot-simulator/dark.css |

### Application startup

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Developer, Dash server and router, Virtual hexapod model, 3D figure plotter |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Dash server and router | python index.py or gunicorn index:server |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Dash server and router | Dash/Flask HTTP server initialized with BASE_FIGURE and listening for requests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Dash server and router | python index.py or gunicorn index:server startup | attiva | index.py:93 | app.run_server( |
| 2 | Dash server and router | Virtual hexapod model | module import building BASE_HEXAPOD in neutral pose | chiama | hexapod/const.py:33 | BASE_HEXAPOD = VirtualHexapod(BASE_DIMENSIONS) |
| 3 | Virtual hexapod model | 3D figure plotter | initial neutral hexapod plotted into BASE_FIGURE | chiama | hexapod/const.py:39 | BASE_PLOTTER.update(BASE_FIGURE, HEXAPOD) |

### Continuous integration and coverage upload

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Developer, TravisCI, Travis CI pipeline, PyPI, Web simulator, Kinematics and plotting engine, Test suite, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Travis CI pipeline | push or pull request triggering Travis CI |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Codecov | updated coverage report for the commit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | TravisCI | repository push triggering CI build | attiva | .travis.yml:4 | language: python |
| 2 | TravisCI | Travis CI pipeline | execution of .travis.yml on Python 3.8.1 | chiama | .travis.yml:6 | "3.8.1" |
| 3 | PyPI | Travis CI pipeline | pinned packages from requirements.txt and codecov CLI | legge | .travis.yml:9 | pip install -r requirements.txt |
| 4 | Travis CI pipeline | Web simulator | py_compile, flake8, and pylint checks | chiama | .travis.yml:13 | flake8 ./*/*.py ./*.py ./*/*/*.py |
| 5 | Travis CI pipeline | Kinematics and plotting engine | py_compile, flake8, and pylint checks | chiama | .travis.yml:14 | pylint ./*.py */*.py */*/*.py |
| 6 | Travis CI pipeline | Test suite | coverage run -m pytest execution | chiama | .travis.yml:16 | coverage run -m pytest |
| 7 | Test suite | Kinematics and plotting engine | unit tests of forward kinematics, inverse kinematics, and leg patterns | chiama | tests/test_ik.py:35 | ik_solver2.inverse_kinematics_update |
| 8 | Test suite | Web simulator | deployment settings assertions and pattern pose helper test | chiama | tests/test_misc.py:11 | def test_deploy_minimum(): |
| 9 | Travis CI pipeline | Codecov | test coverage report uploaded on success | trasferisce | .travis.yml:21 | - codecov |

### Local verification check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Local checker script, Web simulator, Kinematics and plotting engine, Test suite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Local checker script | ./checker bash script |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Local checker script | formatted Python files, pytest results, and lint reports |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Local checker script | invocation of ./checker | attiva | checker:1 | #!/usr/bin/env bash |
| 2 | Local checker script | Test suite | python -m pytest execution | chiama | checker:3 | python -m pytest |
| 3 | Local checker script | Web simulator | black formatting, py_compile, flake8, and pylint checks | chiama | checker:2 | black . |
| 4 | Local checker script | Kinematics and plotting engine | black formatting, py_compile, flake8, and pylint checks | chiama | checker:4 | python -m py_compile |

### Automated maintainability check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Developer, Code Climate, Code Climate config, Web simulator, Kinematics and plotting engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Code Climate | repository push analyzed with .codeclimate.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Code Climate | maintainability grade computed for the repository |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Code Climate | repository changes analyzed by Code Climate | attiva | .codeclimate.yml:1 | version: "2" |
| 2 | Code Climate config | Code Climate | complexity thresholds and excluded file patterns | legge | .codeclimate.yml:2 | exclude_patterns: |
| 3 | Web simulator | Code Climate | Python source files checked for complexity and duplication | legge | .codeclimate.yml:14 | file-lines: |
| 4 | Kinematics and plotting engine | Code Climate | Python source files checked (excluding plotter.py and figure_template.py) | legge | .codeclimate.yml:3 | - "hexapod/plotter.py" |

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
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-project | . | requirements.txt |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | web | . | pip | requirements.txt |  | python, css, shell, yaml | `[{"tool": "python", "version": "3.8.1", "declared_in": ".travis.yml:6"}]` | python, dash, dash-core-components, dash-html-components, dash-daq, dash-renderer, dash-table, plotly, flask, flask-compress, werkzeug, jinja2, numpy, gunicorn, pytest, coverage, codecov, flake8, pylint, black, travisci, codeclimate, github-pages, google-fonts, bash, css | `{"command": "python index.py", "declared_in": "README.md:58", "port": 8050}` | `{"command": "python -m pytest", "declared_in": "checker:3", "runner": "pytest", "source": "project"}` | yes | Plotly Dash web app that simulates a hexapod robot in 3D with forward and inverse kinematics and leg pattern controls. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | url | used_by |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | style_settings.py:3, style_settings.py:4, texts.py:5 | github.pages | https://mithi.github.io | app.py:6, pages/page_landing.py:4 |
| Google Fonts | servizio o API | external_css/dark.css:6, external_css/light.css:1 |  | https://fonts.googleapis.com | external_css/dark.css, external_css/light.css |
|  | servizio o API | .travis.yml:4 | travisci |  | .travis.yml |
|  | servizio o API | .travis.yml:10, .travis.yml:21 | codecov |  | .travis.yml |
|  | servizio o API | .codeclimate.yml:1 | codeclimate |  | .codeclimate.yml |
| PyPI | servizio o API | .travis.yml:9, .travis.yml:10 |  |  | .travis.yml |

## 9. Entry points

### route

| kind | module | method | path | declared_in | literal | handler | at |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Dash client-side SPA route (and KeyError fallback at index.py:86) | . | GET | / | texts.py:10 | ROOT_PATH | index.py::display_page | index.py:74 |
| Dash client-side SPA route | . | GET | /kinematics | texts.py:7 | KINEMATICS_PAGE_PATH | index.py::display_page | index.py:72 |
| Dash client-side SPA route | . | GET | /inverse-kinematics | texts.py:8 | IK_PAGE_PATH | index.py::display_page | index.py:71 |
| Dash client-side SPA route | . | GET | /leg-patterns | texts.py:9 | PATTERNS_PAGE_PATH | index.py::display_page | index.py:73 |
| Dash callback RPC endpoint registered internally by dash.Dash; dispatches all 8 @app.callback handlers | . | POST | /_dash-update-component |  | dash.Dash(__name__ |  | app.py:6 |
| Dash static assets endpoint registered internally by dash.Dash; serves assets/favicon.ico | . | GET | /assets/<path:filename> |  | dash.Dash(__name__ |  | app.py:6 |

### page

| module | route | title | at | rendered_by |
| --- | --- | --- | --- | --- |
| . | / | Root | pages/page_landing.py:6 | index.py::display_page |
| . | /kinematics | Kinematics | pages/page_kinematics.py:29 | index.py::display_page |
| . | /inverse-kinematics | Inverse Kinematics | pages/page_inverse.py:25 | index.py::display_page |
| . | /leg-patterns | Leg Patterns | pages/page_patterns.py:22 | index.py::display_page |

### callback

| module | handler | at | inputs | outputs | states |
| --- | --- | --- | --- | --- | --- |
| . | index.py::display_page | index.py:81 | url.pathname | page-content.children |  |
| . | pages/shared.py::update_dimensions | pages/shared.py:27 | widget-dimension-front.value, widget-dimension-side.value, widget-dimension-middle.value, widget-dimension-coxia.value, widget-dimension-femur.value, widget-dimension-tibia.value | hexapod-dimensions-values.children |  |
| . | pages/page_kinematics.py::update_poses | pages/page_kinematics.py:69 | widget-<leg>-<joint>.value (18 inputs) | parameters-kinematics.children |  |
| . | pages/page_kinematics.py::update_kinematics_page | pages/page_kinematics.py:41 | hexapod-dimensions-values.children, parameters-kinematics.children | graph-kinematics.figure, message-kinematics.children | graph-kinematics.relayoutData, graph-kinematics.figure |
| . | pages/page_inverse.py::update_ik_parameters | pages/page_inverse.py:68 | widget-start-hip-stance.value, widget-start-leg-stance.value, widget-percent-x.value, widget-percent-y.value, widget-percent-z.value, widget-rot-x.value, widget-rot-y.value, widget-rot-z.value | parameters-inverse.children |  |
| . | pages/page_inverse.py::update_inverse_page | pages/page_inverse.py:37 | hexapod-dimensions-values.children, parameters-inverse.children | graph-inverse.figure, message-inverse.children | graph-inverse.relayoutData, graph-inverse.figure |
| . | pages/page_patterns.py::update_poses_alpha_beta_gamma | pages/page_patterns.py:59 | widget-alpha.value, widget-beta.value, widget-gamma.value | parameters-pattens.children |  |
| . | pages/page_patterns.py::update_patterns_page | pages/page_patterns.py:34 | hexapod-dimensions-values.children, parameters-pattens.children | graph-patterns.figure, message-patterns.children | graph-patterns.relayoutData, graph-patterns.figure |

### action

| label | in | at | does |
| --- | --- | --- | --- |
| Source Code (header icon) | index.py | index.py:26 | opens external GitHub repository URL in a new tab |
| Buy Mithi coffee (header icon) | index.py | index.py:27 | opens external Ko-fi URL in a new tab |
| Leg Patterns (header dot) | index.py | index.py:28 | GET /leg-patterns via dcc.Location |
| Inverse Kinematics (header dot) | index.py | index.py:29 | GET /inverse-kinematics via dcc.Location |
| Kinematics (header dot) | index.py | index.py:30 | GET /kinematics via dcc.Location |
| Root (header dot) | index.py | index.py:31 | GET / via dcc.Location |
| Source Code (footer) | index.py | index.py:38 | opens external GitHub repository URL in a new tab |
| Buy Mithi coffee (footer) | index.py | index.py:40 | opens external Ko-fi URL in a new tab |
| Leg Patterns (footer) | index.py | index.py:42 | GET /leg-patterns via dcc.Location |
| Inverse Kinematics (footer) | index.py | index.py:44 | GET /inverse-kinematics via dcc.Location |
| Kinematics (footer) | index.py | index.py:46 | GET /kinematics via dcc.Location |
| Root (footer) | index.py | index.py:48 | GET / via dcc.Location |
| Robot dimensions numeric inputs (front, side, middle, coxia, femur, tibia) | widgets/dimensions_ui.py | widgets/dimensions_ui.py:35 | invokes pages/shared.py::update_dimensions via Dash callback |
| 18 leg joint angle controls (6 legs x coxia, femur, tibia) | widgets/pose_control/joint_widget_maker.py | widgets/pose_control/joint_widget_maker.py:40 | invokes pages/page_kinematics.py::update_poses via Dash callback |
| 8 inverse kinematics vertical DAQ sliders | widgets/ik_ui.py | widgets/ik_ui.py:89 | invokes pages/page_inverse.py::update_ik_parameters via Dash callback |
| 3 leg pattern DAQ sliders (alpha, beta, gamma) | widgets/leg_patterns_ui.py | widgets/leg_patterns_ui.py:51 | invokes pages/page_patterns.py::update_poses_alpha_beta_gamma via Dash callback |
| 3D Plotly scene camera drag/pan/zoom | pages/shared.py | pages/shared.py:48 | updates graph relayoutData preserved across redraws by pages/helpers.py::change_camera_view |

### main

| kind | module | at |
| --- | --- | --- |
| local Dash development server entrypoint (app.run_server) | . | index.py:92 |
| WSGI web process entrypoint (gunicorn index:server) | . | Procfile:1 |
| local Bash formatting, testing, and linting script | . | checker:1 |

### test

| module | symbol | at | runner |
| --- | --- | --- | --- |
| . | tests/test_ik.py::test_sample_ik | tests/test_ik.py:33 | pytest |
| . | tests/test_ik.py::test_points_ik2_assume_ground_targets | tests/test_ik.py:41 | pytest |
| . | tests/test_ik.py::test_points_ik2_dont_assume_ground_targets | tests/test_ik.py:46 | pytest |
| . | tests/test_ik.py::test_shared_set_points | tests/test_ik.py:51 | pytest |
| . | tests/test_kinematics.py::test_sample_kinematics | tests/test_kinematics.py:16 | pytest |
| . | tests/test_patterns.py::test_sample_patterns | tests/test_patterns.py:7 | pytest |
| . | tests/test_misc.py::test_deploy_minimum | tests/test_misc.py:11 | pytest |

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
| Dash dcc.Link in header | . | GET | /leg-patterns | index.py:28 | index.py::display_page |
| Dash dcc.Link in header | . | GET | /inverse-kinematics | index.py:29 | index.py::display_page |
| Dash dcc.Link in header | . | GET | /kinematics | index.py:30 | index.py::display_page |
| Dash dcc.Link in header | . | GET | / | index.py:31 | index.py::display_page |
| Dash dcc.Link in footer | . | GET | /leg-patterns | index.py:42 | index.py::display_page |
| Dash dcc.Link in footer | . | GET | /inverse-kinematics | index.py:44 | index.py::display_page |
| Dash dcc.Link in footer | . | GET | /kinematics | index.py:46 | index.py::display_page |
| Dash dcc.Link in footer | . | GET | / | index.py:48 | index.py::display_page |
| fallback return for unrecognized pathnames | . | GET | / | index.py:86 | index.py::display_page |

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
| GET | /hexapod-robot-simulator/dark.css | github.pages | dark (or light when DARKMODE is False) theme CSS stylesheet loaded by the browser | app.py:6 | style_settings.py:3, style_settings.py:4, style_settings.py:6 |
| GET | /robotics-blog/v2-hexapod-1.gif | github.pages | animated hexapod preview GIF loaded by the browser on the landing page | pages/page_landing.py:4 | texts.py:5 |
| GET | /css2?family=Libre+Franklin:wght@300&display=swap | Google Fonts | Libre Franklin font stylesheet imported by dark.css in the browser | external_css/dark.css:6 |  |
| GET | /css2?family=Libre+Franklin:wght@300&display=swap | Google Fonts | Libre Franklin font stylesheet imported by light.css in the browser | external_css/light.css:1 |  |
|  |  | PyPI | installs pinned packages from requirements.txt during Travis CI | .travis.yml:9 |  |
|  |  | PyPI | installs codecov CLI during Travis CI | .travis.yml:10 |  |
|  |  | codecov | uploads pytest coverage report to Codecov after successful Travis CI run | .travis.yml:21 |  |
|  |  | codeclimate | declares maintainability rules and exclusions read by Code Climate | .codeclimate.yml:1 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| dash-dom/hexapod-dimensions-values | hidden Dash html.Div holding JSON of the 6 hexapod dimensions in browser DOM | pages/shared.py:19, pages/shared.py:20 | entità | pages/shared.py::update_dimensions | pages/page_kinematics.py::update_kinematics_page, pages/page_inverse.py::update_inverse_page, pages/page_patterns.py::update_patterns_page |
| dash-dom/parameters-kinematics | hidden Dash html.Div holding JSON of 18 leg joint angles in browser DOM | pages/page_kinematics.py:23 | entità | pages/page_kinematics.py::update_poses | pages/page_kinematics.py::update_kinematics_page |
| dash-dom/parameters-inverse | hidden Dash html.Div holding JSON of 8 inverse kinematics parameters in browser DOM | pages/page_inverse.py:19 | entità | pages/page_inverse.py::update_ik_parameters | pages/page_inverse.py::update_inverse_page |
| dash-dom/parameters-pattens | hidden Dash html.Div (spelled parameters-pattens in source) holding JSON of uniform leg poses in browser DOM | pages/page_patterns.py:16 | entità | pages/page_patterns.py::update_poses_alpha_beta_gamma | pages/page_patterns.py::update_patterns_page |
| dash-graph/figure-and-camera | browser Plotly dcc.Graph figure and 3D camera relayoutData passed as Dash callback State | pages/shared.py:48, pages/shared.py:91 | entità | pages/page_kinematics.py::update_kinematics_page, pages/page_inverse.py::update_inverse_page, pages/page_patterns.py::update_patterns_page | pages/page_kinematics.py::update_kinematics_page, pages/page_inverse.py::update_inverse_page, pages/page_patterns.py::update_patterns_page |
| files/favicon | assets/favicon.ico read from disk and served automatically by Dash | assets/favicon.ico, app.py:6 | filesystem |  | app.py:6 |

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
|  | app.py:9 | secret_key | app.py:9 | environment variable assigned to Flask server.secret_key with a hardcoded fallback default literal (not copied) |  |
| literal constant | settings.py:34 | DEBUG_MODE | index.py:94, hexapod/points.py:96, tests/test_misc.py:12 |  | no |
| literal constant | settings.py:35 | ASSERTION_ENABLED | hexapod/ik_solver/ik_solver2.py:256, hexapod/ik_solver/ik_solver.py:184, hexapod/ik_solver/recompute_hexapod.py:107, hexapod/ik_solver/helpers.py:83, hexapod/ik_solver/helpers.py:101, tests/test_misc.py:13 |  | no |
| literal constant | settings.py:40 | RECOMPUTE_HEXAPOD | pages/page_inverse.py:49, tests/test_misc.py:17 |  | yes |
| literal constant | settings.py:42 | PRINT_IK_LOCAL_LEG | hexapod/ik_solver/helpers.py:151, tests/test_misc.py:14 |  | no |
| literal constant | settings.py:43 | PRINT_IK | hexapod/ik_solver/helpers.py:123, hexapod/ik_solver/recompute_hexapod.py:72, tests/test_misc.py:15 |  | no |
| literal constant | settings.py:44 | PRINT_MODEL_ON_UPDATE | hexapod/models.py:354, tests/test_misc.py:16 |  | no |
| literal constant | settings.py:49 | WHICH_POSE_CONTROL_UI | pages/page_kinematics.py:10, pages/page_kinematics.py:12 | selects generic_daq_slider_ui (1), generic_slider_ui (2), or generic_input_ui (default 0) | 0 |
| literal constant | settings.py:32 | UPDATE_MODE | widgets/ik_ui.py:44, widgets/ik_ui.py:65, widgets/leg_patterns_ui.py:32, widgets/pose_control/joint_widget_maker.py:67 |  | drag |
| literal constant | settings.py:6 | ALPHA_MAX_ANGLE | hexapod/models.py:247, hexapod/ik_solver/ik_solver2.py:242, hexapod/ik_solver/ik_solver.py:169, widgets/leg_patterns_ui.py:50, widgets/pose_control/joint_widget_maker.py:19 |  | 90 |
| literal constant | settings.py:7 | BETA_MAX_ANGLE | hexapod/models.py:248, hexapod/ik_solver/helpers.py:67, widgets/leg_patterns_ui.py:50, widgets/pose_control/joint_widget_maker.py:20 |  | 180 |
| literal constant | settings.py:8 | GAMMA_MAX_ANGLE | hexapod/models.py:249, hexapod/ik_solver/helpers.py:71, widgets/leg_patterns_ui.py:50, widgets/pose_control/joint_widget_maker.py:21 |  | 180 |
| literal constant | settings.py:9 | BODY_MAX_ANGLE | widgets/ik_ui.py:51 |  | 40 |
| literal constant | settings.py:16 | LEG_STANCE_MAX_ANGLE | widgets/ik_ui.py:93 |  | 90 |
| literal constant | settings.py:28 | HIP_STANCE_MAX_ANGLE | widgets/ik_ui.py:90 |  | 45 |
| literal constant | style_settings.py:1 | DARKMODE | style_settings.py:7, style_settings.py:24, style_settings.py:41, style_settings.py:54, style_settings.py:63, style_settings.py:89 |  | yes |
| literal constant | style_settings.py:6, style_settings.py:8 | EXTERNAL_STYLESHEETS | app.py:6 |  |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | shell | before | runner | scope | note | port | surface | from_docs | configured_in | port_in | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | . |  |  | . | pip, install, -r, requirements.txt | ci | dichiarato | .travis.yml:9 | pip install -r requirements.txt | Installs the pinned Python packages from requirements.txt. | `{"files": [{"name": "requirements.txt", "at": ".travis.yml:9"}], "tools": [{"name": "python", "at": ".travis.yml:6"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | pip, install, codecov | ci | dichiarato | .travis.yml:10 | pip install codecov | Installs the codecov uploader CLI for CI coverage reporting. | `{"tools": [{"name": "python", "at": ".travis.yml:6"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | . |  |  | . | python, -m, py_compile, ./*/*.py, ./*.py, ./*/*/*.py | ci | dichiarato | .travis.yml:12 | python -m py_compile ./*/*.py ./*.py ./*/*/*.py | Byte-compiles all Python source files across the repository in CI to catch syntax errors. | `{"tools": [{"name": "python", "at": ".travis.yml:6"}]}` | not measured | yes | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": ".travis.yml:9"}, {"root": ".", "argv": ["pip", "install", "codecov"], "declared_in": ".travis.yml:10"}]` |  |  |  |  |  |  |  |  |  |
| builds | . |  | checker | . | python, -m, py_compile, ./*/*.py, ./*.py, ./*/*/*.py | project | dichiarato | checker:4 | python -m py_compile ./*/*.py ./*.py ./*/*/*.py | Byte-compiles all Python source files as part of the local checker script. |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| tests | . |  |  | . | coverage, run, -m, pytest | ci | dichiarato | .travis.yml:16 | coverage run -m pytest | Runs the pytest unit test suite under coverage tracking in Travis CI. | `{"tools": [{"name": "python", "at": ".travis.yml:6"}, {"name": "coverage", "at": ".travis.yml:16"}, {"name": "pytest", "at": ".travis.yml:16"}]}` | not measured |  | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": ".travis.yml:9"}, {"root": ".", "argv": ["pip", "install", "codecov"], "declared_in": ".travis.yml:10"}, {"root": ".", "argv": ["python", "-m", "py_compile", "./*/*.py", "./*.py", "./*/*/*.py"], "declared_in": ".travis.yml:12"}]` | pytest | unit | Neither pytest nor coverage is listed in requirements.txt; Travis CI Python images or codecov provide them. |  |  |  |  |  |  |
| tests | . |  | checker | . | python, -m, pytest | project | dichiarato | checker:3 | python -m pytest | Runs the pytest unit test suite for kinematics, inverse kinematics, patterns, and settings. | `{"tools": [{"name": "pytest", "at": "checker:3"}], "commands": [{"name": "pip install -r requirements.txt", "at": ".travis.yml:9"}]}` | not measured |  |  | pytest | unit | pytest is not in requirements.txt and must be installed in the environment; .travis.yml:15 has the same command commented out. |  |  |  |  |  |  |
| starts | . | Web simulator |  | . | gunicorn, index:server | project | dichiarato | Procfile:1 | web: gunicorn index:server | Starts the Dash web simulator under Gunicorn using the Flask WSGI server exported by index.py. | `{"commands": [{"name": "pip install -r requirements.txt", "at": ".travis.yml:9"}]}` | not measured |  |  |  |  | Procfile:1 does not pass --bind; Gunicorn defaults to port 8000 or uses the hosting platform's PORT. |  | web |  |  |  |  |
| starts | . | Web simulator |  | . | python, index.py | project | dichiarato | README.md:58 | python index.py | Starts the Dash web simulator locally on http://127.0.0.1:8050/. | `{"commands": [{"name": "pip install -r requirements.txt", "at": ".travis.yml:9"}]}` | not measured |  | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": ".travis.yml:9"}]` |  |  |  | 8050 | web | yes | index.py:92 | README.md:59 |  |
| starts |  | Web simulator |  | . | python, index.py | project | dichiarato | README.md:58 | python index.py | Starts the complete single-process hexapod simulator locally on port 8050 (no external database or worker required). | `{"commands": [{"name": "pip install -r requirements.txt", "at": ".travis.yml:9"}]}` | not measured |  | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": ".travis.yml:9"}]` |  |  |  | 8050 | web | yes | index.py:92 | README.md:59 | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | port_in | surface | before | needs | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | . | Web simulator | . | python, -m, debugpy, --listen, 5678, index.py | proposal | proposto | Starts the Dash web simulator under debugpy listening for a debugger on port 5678. | debugpy is the documented Python debugger attachment; settings.DEBUG_MODE is False by default (settings.py:34), so Dash does not spawn a reloader child process. | 8050 | README.md:59 | web | `[{"root": ".", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": ".travis.yml:9"}]` | `{"tools": [{"name": "debugpy", "at": "index.py:92"}]}` | index.py:92, settings.py:34, README.md:58, README.md:59 | debugpy is not in requirements.txt and must be installed separately. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| secret_key | Flask secret key assigned to server.secret_key; falls back to a hardcoded default literal in app.py when unset. | yes | . | starts, debug | app.py:9 | no | app.py:9 |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| documentation files (README.md, LICENSE, hexapod/ik_solver/README.md, tests/README.md) and .gitignore | documentation and version-control ignore rules, not runtime components |
| hexapod/ik_solver/ik_solver.py | legacy functional inverse kinematics solver imported only by tests/test_ik.py; the web application uses hexapod/ik_solver/ik_solver2.py |
| widgets/pose_control/generic_daq_slider_ui.py and widgets/pose_control/generic_slider_ui.py | alternate kinematics control layouts selected only if settings.WHICH_POSE_CONTROL_UI is changed from its default 0 (generic_input_ui.py) |
| deployment workflow publishing external_css/dark.css and external_css/light.css to GitHub Pages | style_settings.py loads the stylesheets from mithi.github.io/hexapod-robot-simulator/, and no script or workflow in this repository deploys them |
| hosting platform executing Procfile (web: gunicorn index:server) | no file in the repository names the platform that reads Procfile |
| outbound header and footer links to GitHub (URL_REPO) and Ko-fi (URL_KOFI) | static browser anchor links opened by the user in a new tab, not runtime service integrations |

### Of the graph

| what | class |
| --- | --- |
| Dash registers HTTP endpoints (/, /_dash-layout, /_dash-dependencies, /_dash-update-component, /assets/<path>) internally inside dash.Dash; page routes are dispatched client-side through dcc.Location(id='url') and index.py::display_page rather than Flask @app.route decorators | framework_callback |
| all 8 @app.callback handlers are invoked indirectly by the Dash browser runtime over POST /_dash-update-component and chained through hidden DOM divs (hexapod-dimensions-values, parameters-kinematics, parameters-inverse, parameters-pattens) | indirect_call |
| requirements.txt is a flat pip freeze of 30 packages mixing 5 directly imported libraries (dash, dash-core-components, dash-daq, dash-html-components, numpy), 3 CLI tools (gunicorn, flake8, pylint), and 22 transitive or unused packages | direct_and_transitive_together |
| pytest, coverage, codecov, and black are run by .travis.yml and checker without being listed in requirements.txt; only codecov is installed separately in .travis.yml:10 | dependency_outside_manifest |
| hexapod/ik_solver/ik_solver.py is a legacy functional IK solver called only from tests/test_ik.py and not by any Dash page | no_caller_in_repository |
| widgets/pose_control/generic_daq_slider_ui.py and widgets/pose_control/generic_slider_ui.py are dead branches under the default settings.WHICH_POSE_CONTROL_UI = 0 (pages/page_kinematics.py:10-15) | dynamic_dispatch |
| app.py:9 supplies a hardcoded fallback default literal for os.environ.get('secret_key', ...); the fallback value is not copied | secret_in_source |
| external_css/dark.css and external_css/light.css are tracked in the repo while style_settings.py loads their published copies from mithi.github.io; no script or workflow in the repository deploys them to GitHub Pages | note |
| pages/page_patterns.py:16 spells the hidden parameter div id 'parameters-pattens' (missing 'r'), matched consistently by its own callback input and output | note |
| tests/ tests only the kinematics engine, IK solvers, pattern helper, and settings flags; no test exercises Dash callbacks or browser rendering | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| . | the simulator has no login or authentication | no page, callback, or external identity provider checks credentials; all four simulator pages are publicly accessible | no_login |
| . | the Dash web interface has no browser or callback tests | tests/ covers only hexapod kinematics, inverse kinematics, uniform leg patterns, and settings defaults | no_ui_tests |
| . | port of gunicorn index:server in Procfile | Procfile:1 passes no --bind flag; Gunicorn's default port or the hosting platform's PORT decides | port_not_declared |
| . | hardcoded fallback default for secret_key at app.py:9 | os.environ.get supplies a literal fallback when secret_key is unset; its value was not copied | secret_in_source |
| . | black . (checker:2), flake8 ./*/*.py ./*.py ./*/*/*.py (.travis.yml:13, checker:5), pylint ./*.py */*.py */*/*.py ... (.travis.yml:14, checker:6), coverage report -m (.travis.yml:17), codecov (.travis.yml:21), and the combined checker script (checker:1) | code formatting, linting, coverage reporting, and upload steps are none of the five command kinds | other_kind |
| . | which hosting platform executes Procfile | Procfile:1 declares web: gunicorn index:server without naming a platform | not_established |
| . | how pytest, coverage, and black are installed locally | requirements.txt omits pytest, coverage, codecov, and black; .travis.yml installs only codecov beyond requirements.txt | not_established |
| . | publishing external_css/dark.css and external_css/light.css to GitHub Pages | style_settings.py:3-4 loads stylesheets from mithi.github.io/hexapod-robot-simulator/, and no script or workflow in this repository deploys them | outside_repository |
