# NormCap desktop app (`normcap`)

Written by `python tests/references/case_pages.py` from the references in `examples/normcap/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/dynobo/normcap |
| commit | acaccb7604d548a56d80a91209647026ec1a9165 |
| licence | GPL-3.0-or-later |
| why | Native Python and Qt OCR application. The selected desktop region goes through a platform capture backend and local recognition before the result is copied or printed. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 9 |
| flows | 4 |
| flow steps | 7 |
| modules | 1 |
| entry points | 3 |
| routes joined to callers | 0 |
| external calls | 2 |
| stores | 0 |
| declared commands | 9 |
| proposed commands | 1 |
| environment variables | 1 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | role | mode | family |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NormCap desktop app | applicazione |  |  | Runs the Qt application and tray lifecycle. | `[{"at": "normcap/app.py:47", "has": "_init_normcap().exec()"}]` | normcap/gui, normcap/app.py |  |  |  |
| Desktop user | attore | external |  | Selects an area of the desktop and uses the resulting text. | `[{"at": "normcap/gui/window.py:350", "has": "on_region_selected.emit"}]` |  |  |  |  |
| Screen selection overlay | schermata |  | NormCap desktop app | Qt overlay emits a rectangle with its screen index. | `[{"at": "normcap/gui/window.py:350", "has": "on_region_selected.emit"}]` | normcap/gui/window.py |  |  |  |
| Screen capture adapters | funzionalità |  | NormCap desktop app | Dispatches screenshots to the explicitly selected or compatible backend. | `[{"at": "normcap/gui/application.py:425", "has": "screens = screenshot.capture()"}]` | normcap/screenshot |  |  |  |
| Text and code detector | funzionalità |  | NormCap desktop app | Looks for codes and optionally performs text OCR. | `[{"at": "normcap/detection/detector.py:36", "has": "ocr.recognize.get_text_from_image"}]` | normcap/detection |  |  |  |
| Tesseract OCR | servizio o API | external |  | Local Tesseract executable called via subprocess. | `[{"at": "normcap/detection/ocr/tesseract.py:66", "has": "subprocess.run("}]` |  | local OCR process | subprocess | provider |
| System clipboard | servizio o API | external |  | Desktop clipboard supplied by the operating system. | `[{"at": "normcap/clipboard/handlers/qtclipboard.py:25", "has": "cb.setText(text)"}]` |  | desktop clipboard | platform-specific adapters | provider |
| Developer | attore | external |  | Prepares the checkout, starts the app or builds a native bundle. | `[{"at": "README.md:170", "has": "uv sync"}]` |  |  |  |  |
| Packaging workflow | funzionalità |  | NormCap desktop app | Compiles translations and invokes the package builder. | `[{"at": "pyproject.toml:130", "has": "python bundle/build.py"}]` | bundle |  |  |  |

## 4. Flows

### Start the source checkout

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Developer, NormCap desktop app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Developer | Starts the app using the documented uv command. |

**Effects**

| node | what |
| --- | --- |
| NormCap desktop app | Runs the Qt event loop. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | NormCap desktop app | Start the module through uv | attiva | README.md:176 | uv run python -m normcap |

### Capture desktop and select a region

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Desktop user, Screen capture adapters, Screen selection overlay |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop user | Starts a capture session and selects a rectangle. |

**Effects**

| node | what |
| --- | --- |
| Screen selection overlay | Emits the selected capture coordinates. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Screen capture adapters | Use the platform screenshot backend | attiva | normcap/gui/application.py:425 | screens = screenshot.capture() |
| 2 | Screen capture adapters | Screen selection overlay | Build the overlay with that screen's capture | scrive | normcap/gui/application.py:215 | screen=self.display_screens[index] |

### Recognize the selection and copy text

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Screen selection overlay, Text and code detector, Tesseract OCR, System clipboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Screen selection overlay | Finishes selection of a region from the captured screen. |

**Effects**

| node | what |
| --- | --- |
| System clipboard | Places recognized content on the system clipboard outside CLI mode. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Screen selection overlay | Text and code detector | Detect codes and text in the cropped screenshot | chiama | normcap/gui/application.py:347 | results = detector.detect( |
| 2 | Text and code detector | Tesseract OCR | Run local OCR when codes did not resolve the region | chiama | normcap/detection/ocr/tesseract.py:66 | proc = subprocess.run( |
| 3 | Text and code detector | System clipboard | Copy the aggregated recognition result | scrive | normcap/gui/application.py:361 | self._copy_to_clipboard(text=result_text) |

### Build a native bundle

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | Developer, Packaging workflow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | Invokes the declared local packaging task. |

**Effects**

| node | what |
| --- | --- |
| Packaging workflow | Builds a native package after compiling translations. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Packaging workflow | Invoke the packaging task | attiva | pyproject.toml:130 | python bundle/build.py |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identitÃ  | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-project | . | pyproject.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| normcap | module | app | desktop | yes | . | uv | pyproject.toml | uv.lock | python | PySide6, Tesseract, ZXing-C++, uv, Poethepoet, Briefcase | Qt for Python (PySide6) OCR tool that captures a screen region, recognizes its text or codes locally and copies the result. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | used_by |
| --- | --- | --- |
| Tesseract OCR | servizio o API | normcap/detection/ocr/tesseract.py:66 |
| System clipboard | servizio o API | normcap/clipboard/handlers/qtclipboard.py:25 |

## 9. Entry points

### main

| name | module | at | symbol |
| --- | --- | --- | --- |
| Python module | normcap | normcap/__main__.py:6 | normcap/app.py::run |
| Installed normcap console script | normcap | pyproject.toml:51 |  |

### test

| name | module | at |
| --- | --- | --- |
| Version smoke test | normcap | tests/test_app.py:10 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | what | caller | at |
| --- | --- | --- | --- | --- |
| subprocess | Tesseract OCR | Perform local OCR with the selected language models. | normcap/detection/ocr/tesseract.py:66 | normcap/detection/ocr/tesseract.py:66 |
| desktop clipboard | System clipboard | Publish recognized text through the Qt clipboard handler. | normcap/clipboard/handlers/qtclipboard.py:25 | normcap/clipboard/handlers/qtclipboard.py:25 |

## 12. Stores

None.

## 13. Configuration

| name | at |
| --- | --- |
| Tessdata path override | normcap/system/info.py:203 |
| Recognition toggles | normcap/gui/application.py:341 |
| Input and output options | normcap/argparser.py:96 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | surface | interactive | before | note | runner | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | normcap |  | . | uv, sync | project | dichiarato | README.md:170 | uv sync | Creates and synchronizes the Python project environment. | not measured | yes |  |  |  |  |  |  |
| starts | normcap | NormCap desktop app | . | uv, run, python, -m, normcap | project | dichiarato | README.md:176 | uv run python -m normcap | Starts the Qt capture application from the checkout. | not measured | yes | desktop | yes | `[{"root": ".", "argv": ["uv", "sync"], "declared_in": "README.md:170"}]` | The documented development setup requires Tesseract 5 and language data. |  |  |
| prepares | normcap |  | . | pip, install, normcap | project | dichiarato | README.md:89 | pip install normcap | Installs the published Python package into the selected Python environment. | not measured | yes |  |  |  |  |  |  |
| starts | normcap | NormCap desktop app | . | normcap | project | dichiarato | README.md:152 | normcap | Starts the desktop app from the installed console script documented for Windows. | not measured | yes | desktop | yes | `[{"root": ".", "argv": ["pip", "install", "normcap"], "declared_in": "README.md:149"}]` |  |  |  |
| tests | normcap |  | . | uv, run, poe, cicd-check | ci | dichiarato | .github/workflows/cicd.yaml:111 | uv run poe cicd-check | Runs the CI formatting, checks, security tasks and pytest suite. | not measured |  |  |  | `[{"root": ".", "argv": ["uv", "sync"], "declared_in": ".github/actions/setup-python-uv/action.yaml:19"}]` | CI installs Tesseract and language data before executing the suite. | pytest | integration |
| builds | normcap |  | . | uv, run, poe, bundle | ci | dichiarato | .github/workflows/cicd.yaml:318 | uv run poe bundle | Compiles translations and builds a native package. | not measured |  |  |  | `[{"root": ".", "argv": ["uv", "sync"], "declared_in": "README.md:170"}]` | The tagged release job builds native bundles on macOS, Windows and Ubuntu. |  |  |
| builds | normcap |  | . | uv, build | ci | dichiarato | .github/workflows/cicd.yaml:141 | uv build | Builds the Python package distributions with the Hatchling backend. | not measured |  |  |  |  |  |  |  |
| builds | normcap |  | . | uv, run, poe, bundle-dev | ci | dichiarato | .github/workflows/cicd.yaml:210 | uv run poe bundle-dev | Compiles translations and builds the development Briefcase package. | not measured |  |  |  |  |  |  |  |
| tests | normcap |  | . | uv, run, poe, quick-test | project | dichiarato | pyproject.toml:113 | quick-test = [ { cmd = "pytest -m 'not gui'" } | Runs the declared quick-test task with GUI-marked tests excluded. | not measured |  |  |  | `[{"root": ".", "argv": ["uv", "sync"], "declared_in": "README.md:170"}]` |  | pytest | unit |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | in_daodan | surface | interactive | before | rests_on |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | normcap | NormCap desktop app | . | uv, run, python, -m, normcap, --verbosity, debug | proposal | proposto | Starts the capture UI with more detailed application logging. | The documented source launcher uses the CLI parser, which defines the verbosity option. | not measured | desktop | yes | `[{"root": ".", "argv": ["uv", "sync"], "declared_in": "README.md:170"}]` | README.md:176, normcap/argparser.py:78, normcap/argparser.py:81 |

## 16. Environment variables and credentials

| name | what | units | secret | required | read_in | default_in | used_for | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TESSDATA_PREFIX | Overrides the local Tesseract language data directory if it is available. | normcap | no | no | normcap/system/info.py:203 |  | starts, tests | `[{"where": "docs", "how": "literal", "at": "README.md:131"}, {"where": "ci", "how": "reference", "at": ".github/workflows/cicd.yaml:101"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Capture and clipboard behavior depend on the desktop session. | Screen-capture and clipboard handlers are chosen per platform. Screen-recording permissions and language data are external prerequisites. |

### Of the graph

| what | why |
| --- | --- |
| Capture and clipboard behavior depend on the desktop session. | Screen-capture and clipboard handlers are chosen per platform. Screen-recording permissions and language data are external prerequisites. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| normcap | Native desktop session and screen recording permissions | Backend selection depends on the platform and permissions. | outside_repository |
| normcap | Account setup | Capture and recognition occur locally without an account workflow. | no_login |
