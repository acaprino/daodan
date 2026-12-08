# Pyfa (`pyfa`)

Written by `python tests/references/case_pages.py` from the references in `examples/pyfa/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/pyfa-org/Pyfa |
| commit | dd627f7988f7469086be9d2c3f8c841a1e6f61b3 |
| licence | GPL-3.0-or-later |
| why | Cross-platform wxPython ship fitting simulator for EVE Online with local SQLite game and user data, fit comparison and import, and optional ESI integration. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 21 |
| flows | 8 |
| flow steps | 30 |
| modules | 1 |
| entry points | 5 |
| routes joined to callers | 0 |
| external calls | 3 |
| stores | 3 |
| declared commands | 15 |
| proposed commands | 1 |
| environment variables | 7 |
| of which secret | 1 |
| logins | 1 |

## 3. System nodes

| name | type | position | inside | what | proof | members | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pyfa | applicazione |  |  | Desktop fitting simulator for EVE Online. | `[{"at": "pyproject.toml:5", "has": "a ship fitting tool for EVE Online"}]` | . |  |  |  |  |
| Fitting editor user | attore | external |  | Creates and compares game fittings, with optional character and fit import from an existing EVE account. | `[{"at": "service/fit.py:185", "has": "def newFit("}]` |  |  |  |  |  |
| Desktop fitting editor | applicazione |  | Pyfa | wxPython desktop app opens the fitting frame and stays in the GUI message loop. | `[{"at": "pyfa.py:176", "has": "pyfa.MainLoop()"}]` | pyfa.py, gui/app.py, gui/mainFrame.py, gui/builtinViews/fittingView.py |  |  |  |  |
| Fitting statistics panel | schermata |  | Desktop fitting editor | Displays refreshed fitting statistics for the active fit, including resources, capacitor and other configured views. | `[{"at": "gui/statsPane.py:80", "has": "view.refreshPanel(fit)"}]` | gui/statsPane.py, gui/builtinStatsViews |  |  |  |  |
| Fitting service | funzionalità |  | Pyfa | Creates and loads saved fits, tracks selected characters and options, and requests recalculation after updates. | `[{"at": "service/fit.py:185", "has": "def newFit("}]` | service/fit.py |  |  |  |  |
| EOS fitting calculator | funzionalità |  | Pyfa | EOS applies fitting effects and game attributes to the configured virtual hull, modules and other inputs. | `[{"at": "eos/saveddata/fit.py:993", "has": "def calculateModifiedAttributes("}]` | eos/saveddata/fit.py, eos/modifiedAttributeDict.py, eos/effects.py |  |  |  |  |
| Capacitor simulation | funzionalità |  | EOS fitting calculator | Runs the capacitor simulation using the configured fit and drain schedule. | `[{"at": "eos/saveddata/fit.py:1538", "has": "sim = capSim.CapSimulator()"}]` | eos/capSim.py |  |  |  |  |
| Fit comparison graphs | schermata |  | Desktop fitting editor | Plots fitting characteristics, including the time series returned by the capacitor model. | `[{"at": "graphs/data/fitCapacitor/getter.py:33", "has": "src.item.getCapSimData(startingCap=capAmountT0)"}]` | graphs |  |  |  |  |
| Fitting import and export | funzionalità |  | Pyfa | Detects and converts supported fitting formats, including EFT text and XML. | `[{"at": "service/port/port.py:214", "has": "def importAuto("}]` | service/port |  |  |  |  |
| SQLite game data | database |  | Pyfa | Generated SQLite data contains ships, attributes, fitting effects and other game reference information. | `[{"at": "db_update.py:38", "has": "DB_PATH = os.path.join(ROOT_DIR, 'eve.db')"}]` | eos/db/gamedata |  |  |  |  |
| Saved fittings and characters | database |  | Pyfa | Separate user SQLite store holds local fittings and characters. | `[{"at": "config.py:185", "has": "saveDB = os.path.join(savePath, \"saveddata.db\")"}]` | eos/db/saveddata |  |  |  |  |
| Bundled reference dataset | filesystem |  | Pyfa | Versioned game reference JSON is shipped in the source checkout. | `[{"at": "db_update.py:39", "has": "JSON_DIR = os.path.join(ROOT_DIR, 'staticdata')"}]` | staticdata |  |  |  |  |
| Game data builder | funzionalità |  | Pyfa | Builds or refreshes the local game reference database from bundled source JSON. | `[{"at": "db_update.py:98", "has": "eos.db.gamedata_meta.create_all("}]` | db_update.py |  |  |  |  |
| Pytest suite | funzionalità |  | Pyfa | Repository instructions describe running pytest against checked-in tests. | `[{"at": "CONTRIBUTING.md:87", "has": "uv run --with pytest python -m pytest"}]` | tests |  |  |  |  |
| Platform artifacts | funzionalità |  | Pyfa | Build workflow packages Ubuntu AppImage, Windows binaries/installer and both macOS architectures. | `[{"at": ".github/workflows/build.yml:122", "has": "python -m PyInstaller"}]` | pyfa.spec, dist_assets |  |  |  |  |
| Github Actions | servizio o API | external |  | Builds release artifacts via platform jobs and records the generated release version. | `[{"at": ".github/workflows/build.yml:1", "has": "name: Build"}]` |  | github.actions | provider | Platform packaging | GitHub Actions workflow |
| Translation preparation | funzionalità |  | Pyfa | Compiles translations and optionally records Crowdin completion data at packaging time. | `[{"at": "scripts/compile_lang.py:14", "has": "msgfmt.main()"}]` | scripts/compile_lang.py, scripts/dump_crowdin_progress.py |  |  |  |  |
| Crowdin | servizio o API | external |  | Optional localization status source checked by the packaging workflow. | `[{"at": "scripts/dump_crowdin_progress.py:46", "has": "session.get("}]` |  | crowdin | provider | Localization progress reporting | HTTPS API when the CI credential reference resolves |
| EVE account connection | schermata |  | Desktop fitting editor | Opens the EVE account login and provides optional character and fitting import. | `[{"at": "gui/ssoLogin.py:25", "has": "EVE Single Sign-On"}]` | gui/ssoLogin.py, gui/esiFittings.py, service/esi.py, service/esiAccess.py |  |  |  |  |
| EVE Single Sign-On | servizio o API | external |  | EVE provides browser sign-in for optional character-specific features. | `[{"at": "gui/ssoLogin.py:69", "has": "webbrowser.open(uri)"}]` |  |  | provider | Account authorization | Browser-based single sign-on |
| EVE Online ESI | servizio o API | external |  | Official game API serves skills and fitting lists for authorized characters. | `[{"at": "service/esiAccess.py:325", "has": "EsiEndpoints.CHAR_SKILLS"}]` |  |  | provider | Authorized EVE character data | HTTPS API |

## 4. Flows

### Build or refresh the reference database

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, dati |
| nodes | Fitting editor user, Game data builder, Bundled reference dataset, SQLite game data, Desktop fitting editor |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Fitting editor user | Generate the reference store or open the app with stale game data. |

**Effects**

| node | what |
| --- | --- |
| SQLite game data | The SQLite database contains the schema and source data used by EOS. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fitting editor user | Game data builder | Build the bundled game database | attiva | db_update.py:995 | update_db() |
| 2 | Bundled reference dataset | Game data builder | Read game and fitting effect source data | legge | db_update.py:105 | rawData = json.load(f) |
| 3 | Game data builder | SQLite game data | Commit generated SQLite reference tables | scrive | db_update.py:987 | eos.db.gamedata_session.commit() |
| 4 | SQLite game data | Desktop fitting editor | Open the game database from Python startup | legge | pyfa.py:129 | import eos.db |

### Create, calculate and display a local fit

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Fitting editor user, Desktop fitting editor, Fitting service, SQLite game data, Saved fittings and characters, EOS fitting calculator, Fitting statistics panel |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Fitting editor user | Create a fit or change the active fitting. |

**Effects**

| node | what |
| --- | --- |
| Fitting statistics panel | Shows the calculated resources and other selected fit metrics. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fitting editor user | Desktop fitting editor | Open the fitting editor | attiva | pyfa.py:155 | MainFrame(options.title) |
| 2 | Desktop fitting editor | Fitting service | Load the active fit for the stats pane | chiama | gui/statsPane.py:78 | sFit.getFit(activeFitID) |
| 3 | SQLite game data | Fitting service | Load the chosen ship data | legge | service/fit.py:188 | eos.db.getItem(shipID) |
| 4 | Fitting service | Saved fittings and characters | Persist the new fitting | scrive | service/fit.py:199 | eos.db.save(fit) |
| 5 | Fitting service | EOS fitting calculator | Calculate modified attributes after fitting changes | chiama | service/fit.py:540 | fit.calculateModifiedAttributes() |
| 6 | Fitting service | Fitting statistics panel | Refresh active-fit statistics from the calculated model | trasferisce | gui/statsPane.py:80 | view.refreshPanel(fit) |

### Compare capacitor behavior over time

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Desktop fitting editor, Fit comparison graphs, EOS fitting calculator, Capacitor simulation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop fitting editor | Open graphs for the selected fit. |

**Effects**

| node | what |
| --- | --- |
| Fit comparison graphs | Plots capacitor behavior for the selected configuration. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop fitting editor | Fit comparison graphs | Open the fitting graph window | attiva | gui/mainFrame.py:444 | graphs.GraphFrame.openOne(self) |
| 2 | Fit comparison graphs | EOS fitting calculator | Request simulation data for the source fit | chiama | graphs/data/fitCapacitor/getter.py:33 | src.item.getCapSimData( |
| 3 | EOS fitting calculator | Capacitor simulation | Run the capacitor simulator using current attributes and drains | chiama | eos/saveddata/fit.py:1548 | sim.run() |
| 4 | Capacitor simulation | Fit comparison graphs | Use the simulated time series for plotting | trasferisce | graphs/data/fitCapacitor/getter.py:33 | src.item.getCapSimData( |

### Import a local fitting

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Fitting editor user, Fitting import and export, EOS fitting calculator, Saved fittings and characters, Fitting service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Fitting editor user | Import a supported fitting format. |

**Effects**

| node | what |
| --- | --- |
| Saved fittings and characters | The imported ship fitting is available in the local library. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fitting editor user | Fitting import and export | Import a fitting from a file or buffer | attiva | service/port/port.py:116 | def importFitFromFiles( |
| 2 | Fitting import and export | EOS fitting calculator | Convert an EFT text fitting into the local model | trasferisce | service/port/port.py:242 | cls.importEft(lines) |
| 3 | Fitting import and export | Saved fittings and characters | Save imported fit data locally | scrive | service/port/port.py:171 | db.save(fit) |
| 4 | Saved fittings and characters | Fitting service | Retrieve the saved fitting for later editing | legge | eos/db/saveddata/queries.py:213 | saveddata_session.query(Fit) |

### Authorize optional EVE account access

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Fitting editor user, EVE account connection, EVE Single Sign-On |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Fitting editor user | Choose account authorization for optional EVE imports. |

**Effects**

| node | what |
| --- | --- |
| EVE account connection | The character connection is available after successful external sign-in. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fitting editor user | EVE account connection | Open the account sign-in dialog | attiva | gui/ssoLogin.py:13 | class SsoLogin(wx.Dialog) |
| 2 | EVE account connection | EVE Single Sign-On | Open the EVE login in the browser | chiama | gui/ssoLogin.py:69 | webbrowser.open(uri) |

### Fetch EVE skills and game fittings

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, dati |
| nodes | EVE account connection, EVE Online ESI, Fitting service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | EVE account connection | Fetch fittings or character skills using a connected EVE account. |

**Effects**

| node | what |
| --- | --- |
| EVE account connection | The selected data can be used in the local fitting editor. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | EVE account connection | EVE Online ESI | Read fittings associated with an authorized character | chiama | service/esiAccess.py:331 | EsiEndpoints.CHAR_FITTINGS |
| 2 | EVE Online ESI | EVE account connection | Populate the remote fitting list | trasferisce | gui/esiFittings.py:127 | self.fitTree.populateSkillTree(self.fittings) |
| 3 | EVE account connection | EVE Online ESI | Read the authorized character skills | chiama | service/esiAccess.py:325 | EsiEndpoints.CHAR_SKILLS |
| 4 | EVE Online ESI | Fitting service | Apply the retrieved character skill levels to the local character model | trasferisce | service/character.py:519 | char.addSkill(Skill( |

### Prepare and package desktop releases

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Translation preparation, Crowdin, Game data builder, Platform artifacts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Trigger the build workflow for the platform packages. |

**Effects**

| node | what |
| --- | --- |
| Platform artifacts | Produces the configured platform release artifacts. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Translation preparation | Compile translations before packaging | attiva | .github/workflows/build.yml:61 | python -B scripts/compile_lang.py |
| 2 | Translation preparation | Crowdin | Read optional translation progress metadata | chiama | scripts/dump_crowdin_progress.py:46 | session.get( |
| 3 | Github Actions | Game data builder | Generate game data for the release bundle | attiva | .github/workflows/build.yml:63 | python -B db_update.py |
| 4 | Github Actions | Platform artifacts | Build platform packaging artifacts | attiva | .github/workflows/build.yml:122 | python -m PyInstaller |

### Run the documented local test suite

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Fitting editor user, Pytest suite, EOS fitting calculator |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Fitting editor user | Run the documented pytest entry point in a prepared environment. |

**Effects**

| node | what |
| --- | --- |
| Pytest suite | Collects unit and fixture-based checks. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fitting editor user | Pytest suite | Invoke the optional pytest runner | attiva | CONTRIBUTING.md:87 | uv run --with pytest python -m pytest |
| 2 | Pytest suite | EOS fitting calculator | Exercise modified attributes on fixture-based fitting tests | usa | tests/test_modules/test_eos/test_saveddata/test_fit_2.py:14 | test_calculateModifiedAttributes( |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-project | . | pyproject.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pyfa | module | app | desktop | yes | . | uv | pyproject.toml | uv.lock | python | python, uv, wxpython, sqlalchemy, sqlite, matplotlib, pyinstaller, pytest | Pyfa, a cross-platform wxPython ship fitting simulator for EVE Online with local SQLite game and user data. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | used_by | registry |
| --- | --- | --- | --- |
| EVE Online ESI | servizio o API | service/esiAccess.py:325, service/esiAccess.py:331 |  |
| EVE Single Sign-On | servizio o API | gui/ssoLogin.py:69 |  |
| Crowdin | servizio o API | scripts/dump_crowdin_progress.py:46 | crowdin |
| Github Actions | servizio o API | .github/workflows/build.yml:1 | github.actions |

## 9. Entry points

### main

| name | module | at |
| --- | --- | --- |
| Desktop fitting editor | pyfa | pyfa.py:176 |
| Game data builder | pyfa | db_update.py:994 |
| Translation compiler | pyfa | scripts/compile_lang.py:14 |

### test

| module | at |
| --- | --- |
| pyfa | tests/test_modules/test_eos/test_utils/test_stats.py:18 |
| pyfa | tests/test_modules/test_eos/test_saveddata/test_fit_2.py:14 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | caller | operation |
| --- | --- | --- | --- |
| HTTP GET | EVE Online ESI | service/esiAccess.py:325 | Fetch skills for the authorized character |
| HTTP GET | EVE Online ESI | service/esiAccess.py:331 | Fetch fittings for the authorized character |
| HTTP GET | Crowdin | scripts/dump_crowdin_progress.py:46 | Fetch translation completion metadata when configured |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| SQLite game data | SQLite | db_update.py:38 | eos/db/__init__.py:56, service/fit.py:188 | db_update.py:987 |
| Saved fittings and characters | SQLite | config.py:185 | eos/db/saveddata/queries.py:213 | service/fit.py:199, service/port/port.py:171 |
| Bundled reference dataset | versioned JSON | db_update.py:39 | db_update.py:104 |  |

## 13. Configuration

| name | at |
| --- | --- |
| Python version selection | .python-version:1 |
| Alternative wxPython groups | pyproject.toml:51 |
| Release version file | version.yml:1 |
| Default saved data path | config.py:116 |
| Application debug logging flag | pyfa.py:71 |
| AppImage packaging recipe | dist_assets/linux/AppImageBuilder.yml:1 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | needs | before | also_in | surface | runner | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | pyfa |  | . | uv, sync | project | dichiarato | CONTRIBUTING.md:21 | uv sync | Prepare the project environment from uv.lock using the default dev and wx-source groups. Linux source builds require wxWidgets build dependencies. | not measured | yes | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}]}` |  |  |  |  |  |
| prepares | pyfa |  | . | uv, sync, --no-default-groups, --group, dev, --group, wx-binary | project | dichiarato | CONTRIBUTING.md:36 | uv sync --no-default-groups --group dev --group wx-binary | Use the documented binary wxPython dependency alternative with the dev group. Its Linux wheel is built for Ubuntu 22.04. | not measured | yes | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}]}` |  |  |  |  |  |
| prepares | pyfa |  | . | uv, run, python, scripts/compile_lang.py | project | dichiarato | CONTRIBUTING.md:41 | uv run python scripts/compile_lang.py | Compile language catalogue files for the desktop UI. | not measured | yes | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}]}` | `[{"argv": ["uv", "sync"], "root": ".", "declared_in": "CONTRIBUTING.md:21"}]` | .github/workflows/build.yml:61, .github/workflows/build.yml:113, .github/workflows/build.yml:182 |  |  |  |
| prepares | pyfa |  | . | uv, run, python, db_update.py | project | dichiarato | CONTRIBUTING.md:42 | uv run python db_update.py | Generate eve.db from bundled static game data. This is separate from the per-user saved fittings database. | not measured | yes | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}]}` | `[{"argv": ["uv", "sync"], "root": ".", "declared_in": "CONTRIBUTING.md:21"}]` | .github/workflows/build.yml:63, .github/workflows/build.yml:115, .github/workflows/build.yml:184 |  |  |  |
| starts | pyfa | Desktop fitting editor | . | uv, run, python, pyfa.py | project | dichiarato | CONTRIBUTING.md:47 | uv run python pyfa.py | Open the desktop fitting editor from the development checkout. | not measured | yes | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}], "devices": [{"name": "Interactive desktop session with wxPython", "at": "gui/app.py:10"}]}` | `[{"argv": ["uv", "sync"], "root": ".", "declared_in": "CONTRIBUTING.md:21"}, {"argv": ["uv", "run", "python", "scripts/compile_lang.py"], "root": ".", "declared_in": "CONTRIBUTING.md:41"}, {"argv": ["uv", "run", "python", "db_update.py"], "root": ".", "declared_in": "CONTRIBUTING.md:42"}]` |  | desktop |  |  |
| tests | pyfa |  | . | uv, run, --with, pytest, python, -m, pytest | project | dichiarato | CONTRIBUTING.md:87 | uv run --with pytest python -m pytest | Run the checkout’s documented pytest suite with pytest supplied for this run. | not measured | yes | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}]}` |  |  |  | pytest | unit |
| prepares | pyfa |  | . | uv, sync, --frozen, --no-default-groups, --group, wx-binary | ci | dichiarato | .github/workflows/build.yml:55 | uv sync --frozen --no-default-groups --group wx-binary | Prepare the Ubuntu AppImage job with the pinned Ubuntu 22.04 wxPython wheel. | not measured |  | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}]}` |  |  |  |  |  |
| prepares | pyfa |  | . | uv, sync, --frozen, --no-default-groups, --group, packaging, --group, wx-binary, --python, ${{ steps.python.outputs.python-path }} | ci | dichiarato | .github/workflows/build.yml:107 | --group packaging --group wx-binary --python | Prepare packaging and binary wxPython for the Windows x64 Python interpreter chosen by the workflow. | not measured |  | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}]}` |  |  |  |  |  |
| prepares | pyfa |  | . | uv, sync, --frozen, --no-default-groups, --group, packaging, --group, wx-binary, --python-platform, ${{ matrix.platform }} | ci | dichiarato | .github/workflows/build.yml:178 | --group packaging --group wx-binary --python-platform | Prepare packaging and binary wxPython using the job matrix platform to select macOS wheels. | not measured |  | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}]}` |  |  |  |  |  |
| prepares | pyfa |  | . | uv, run, --no-sync, python, -B, scripts/dump_crowdin_progress.py | ci | dichiarato | .github/workflows/build.yml:62 | uv run --no-sync python -B scripts/dump_crowdin_progress.py | Attempt to fetch translation progress summaries. The script skips the fetch when the CI credential reference is absent. | not measured |  | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}]}` | `[{"argv": ["uv", "sync", "--frozen", "--no-default-groups", "--group", "wx-binary"], "root": ".", "declared_in": ".github/workflows/build.yml:55"}]` | .github/workflows/build.yml:114, .github/workflows/build.yml:183 |  |  |  |
| prepares | pyfa |  | . | uv, export, --frozen, --no-default-groups, --group, wx-binary, --no-hashes, --format, requirements-txt, -o, requirements-appimage.txt | ci | dichiarato | .github/workflows/build.yml:60 | --format requirements-txt -o requirements-appimage.txt | Export the pinned Linux wheel group for installation within the AppImage preparation recipe. | not measured |  | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}]}` | `[{"argv": ["uv", "sync", "--frozen", "--no-default-groups", "--group", "wx-binary"], "root": ".", "declared_in": ".github/workflows/build.yml:55"}]` |  |  |  |  |
| builds | pyfa |  | . | ./appimage-builder-x86_64.AppImage, --recipe, dist_assets/linux/AppImageBuilder.yml | ci | dichiarato | .github/workflows/build.yml:74 | --recipe dist_assets/linux/AppImageBuilder.yml | Build the Linux x86-64 AppImage from the prepared AppDir using the configured Ubuntu recipe. | not measured |  | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}, {"name": "AppImage Builder and prepared AppDir", "at": ".github/workflows/build.yml:69"}], "env": [{"name": "APPIMAGE_EXTRACT_AND_RUN", "at": ".github/workflows/build.yml:30"}, {"name": "PYFA_VERSION", "at": ".github/workflows/build.yml:65"}]}` | `[{"argv": ["uv", "sync", "--frozen", "--no-default-groups", "--group", "wx-binary"], "root": ".", "declared_in": ".github/workflows/build.yml:55"}, {"argv": ["uv", "run", "--no-sync", "python", "-B", "db_update.py"], "root": ".", "declared_in": ".github/workflows/build.yml:63"}]` |  |  |  |  |
| builds | pyfa |  | . | uv, run, --no-sync, python, -m, PyInstaller, --clean, -y, pyfa.spec | ci | dichiarato | .github/workflows/build.yml:122 | python -m PyInstaller --clean -y pyfa.spec | Build the Windows desktop executable directory used by the installer and portable zip. | not measured |  | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}, {"name": "PyInstaller packaging group", "at": "pyproject.toml:36"}]}` | `[{"argv": ["uv", "sync", "--frozen", "--no-default-groups", "--group", "packaging", "--group", "wx-binary", "--python", "${{ steps.python.outputs.python-path }}"], "root": ".", "declared_in": ".github/workflows/build.yml:107"}, {"argv": ["uv", "run", "--no-sync", "python", "db_update.py"], "root": ".", "declared_in": ".github/workflows/build.yml:115"}]` |  |  |  |  |
| builds | pyfa |  | . | ISCC.exe, dist_assets/win/pyfa-setup.iss, /dMyAppVersion=$appVersion, /dMyAppDir=$env:GITHUB_WORKSPACE\dist\pyfa, /dMyOutputDir=$env:GITHUB_WORKSPACE, /dMyOutputFile=pyfa-$env:PYFA_VERSION-win | ci | dichiarato | .github/workflows/build.yml:126 | Inno Setup 6\ISCC.exe | Package the prepared Windows PyInstaller output into the checked-in Inno Setup installer recipe. | not measured |  | `{"tools": [{"name": "Inno Setup 6", "at": ".github/workflows/build.yml:126"}], "env": [{"name": "PYFA_VERSION", "at": ".github/workflows/build.yml:117"}]}` | `[{"argv": ["uv", "run", "--no-sync", "python", "-m", "PyInstaller", "--clean", "-y", "pyfa.spec"], "root": ".", "declared_in": ".github/workflows/build.yml:122"}]` |  |  |  |  |
| builds | pyfa |  | . | uv, run, --no-sync, python, -m, PyInstaller, -y, --clean, dist_assets/mac/pyfa.spec | ci | dichiarato | .github/workflows/build.yml:190 | python -m PyInstaller -y --clean dist_assets/mac/pyfa.spec | Build a native Pyfa application bundle for each macOS architecture in the CI matrix. | not measured |  | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}, {"name": "PyInstaller packaging group", "at": "pyproject.toml:36"}], "env": [{"name": "MACOSX_DEPLOYMENT_TARGET", "at": ".github/workflows/build.yml:160"}]}` | `[{"argv": ["uv", "sync", "--frozen", "--no-default-groups", "--group", "packaging", "--group", "wx-binary", "--python-platform", "${{ matrix.platform }}"], "root": ".", "declared_in": ".github/workflows/build.yml:178"}, {"argv": ["uv", "run", "--no-sync", "python", "db_update.py"], "root": ".", "declared_in": ".github/workflows/build.yml:184"}]` |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | in_daodan | rests_on | before | needs | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | pyfa | Desktop fitting editor | . | uv, run, python, pyfa.py, --debug | proposal | proposto | Open the desktop app with its CLI debug logging enabled. | Combine the documented source launch with the declared debug-log flag. | not measured | CONTRIBUTING.md:47, pyfa.py:71, pyfa.py:118 | `[{"argv": ["uv", "sync"], "root": ".", "declared_in": "CONTRIBUTING.md:21"}, {"argv": ["uv", "run", "python", "scripts/compile_lang.py"], "root": ".", "declared_in": "CONTRIBUTING.md:41"}, {"argv": ["uv", "run", "python", "db_update.py"], "root": ".", "declared_in": "CONTRIBUTING.md:42"}]` | `{"tools": [{"name": "uv", "at": ".github/workflows/build.yml:48"}, {"name": "Supported Python >=3.12, with 3.14 selected by default", "at": "pyproject.toml:8"}], "devices": [{"name": "Interactive desktop session with wxPython", "at": "gui/app.py:10"}]}` | desktop |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CROWDIN_API_KEY | CI secret reference for optional translation progress lookup. The script exits successfully when it is absent. | yes | no | scripts/dump_crowdin_progress.py:11 |  | pyfa | prepares, builds | `[{"where": "ci", "how": "secret", "at": ".github/workflows/build.yml:19"}]` |
| CROWDIN_PROJECT_ID | Optional translation-project ID override. The metadata script can find its configured project when unset. | no | no | scripts/dump_crowdin_progress.py:53 | scripts/dump_crowdin_progress.py:55 | pyfa | prepares | `[{"where": "ci", "how": "variable", "at": ".github/workflows/build.yml:20"}]` |
| PYFA_VERSION | Packaged release version derived by dump_version.py and supplied to the platform artifact names. | no | no | dist_assets/linux/AppImageBuilder.yml:10, .github/workflows/build.yml:130, .github/workflows/build.yml:227 |  | pyfa | builds, release | `[{"where": "ci", "how": "reference", "at": ".github/workflows/build.yml:65"}, {"where": "ci", "how": "reference", "at": ".github/workflows/build.yml:117"}, {"where": "ci", "how": "reference", "at": ".github/workflows/build.yml:186"}]` |
| APPIMAGE_TOOL | The Linux job names the downloaded AppImage Builder binary before executing it. | no | no | .github/workflows/build.yml:69, .github/workflows/build.yml:74 |  | pyfa | builds | `[{"where": "ci", "how": "literal", "at": ".github/workflows/build.yml:28"}]` |
| APPIMAGE_EXTRACT_AND_RUN | The Linux job extracts and runs AppImage tools without depending on FUSE at launch. | no | no | .github/workflows/build.yml:30 |  | pyfa | builds | `[{"where": "ci", "how": "literal", "at": ".github/workflows/build.yml:30"}]` |
| MACOSX_DEPLOYMENT_TARGET | The macOS job targets version 12.0 and checks that bundled binaries do not require a newer system. | no | no | .github/workflows/build.yml:214 |  | pyfa | builds | `[{"where": "ci", "how": "literal", "at": ".github/workflows/build.yml:160"}]` |
| UV_PYTHON_PREFERENCE | The macOS packaging job chooses uv-managed interpreter distributions. | no | no | .github/workflows/build.yml:163, .github/workflows/build.yml:178 |  | pyfa | prepares, builds | `[{"where": "ci", "how": "literal", "at": ".github/workflows/build.yml:163"}]` |

## 17. Logins

| unit | interface | method | has | what | account | at |
| --- | --- | --- | --- | --- | --- | --- |
| pyfa | EVE account connection | external provider | EVE Single Sign-On | Connect an existing EVE account for optional character or fitting import. | `{"from": "external"}` | gui/ssoLogin.py:25 |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Legacy fit test fixture setup | Some existing tests name DB and sample fitting fixtures, but the pinned tree does not declare those fixture definitions. |

### Of the graph

| what | why |
| --- | --- |
| No public application server routes | Pyfa is a desktop program. The optional EVE sign-in dialog may use a local browser callback; fitting is performed in the local process. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| pyfa | Complete legacy fixture-backed test run | The documented command is available, but legacy tests request fixtures such as DB and RifterFit that have no matching definition in the pinned checkout. | not_established |
| pyfa | EVE account provisioning | An existing account is optional for ESI imports. Core local fit creation and simulation use the local data. | outside_repository |
