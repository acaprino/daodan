# Requests (`requests`)

Written by `python tests/references/case_pages.py` from the references in `examples/requests/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/psf/requests |
| commit | 3c7baaa05ab4aa49cc819ce3a819d260de19c157 |
| licence | Apache-2.0 |
| why | Python HTTP library with public convenience functions, reusable sessions, a urllib3 transport adapter and pytest-based workflow coverage. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 9 |
| flows | 2 |
| flow steps | 7 |
| modules | 1 |
| entry points | 3 |
| routes joined to callers | 0 |
| external calls | 2 |
| stores | 0 |
| declared commands | 6 |
| proposed commands | 0 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Requests | altro |  |  | HTTP client library for Python with sessions, adapters, and test workflows. | . | `[{"at": "src/requests/api.py:71", "has": "return session.request("}]` |  |  |  |  |
| Python application | attore | external |  | Calls the installed Python library. |  | `[{"at": "docs/user/quickstart.rst:66", "has": "requests.get('https://httpbin.org/get'"}]` |  |  |  |  |
| Requests API | funzionalità |  | Requests | Exports convenience functions that create a temporary session. | src/requests/api.py, src/requests/__init__.py | `[{"at": "src/requests/api.py:71", "has": "return session.request("}]` |  |  |  |  |
| Requests session | funzionalità |  | Requests | Prepares request data and dispatches to a mounted adapter. | src/requests/sessions.py, src/requests/models.py | `[{"at": "src/requests/sessions.py:635", "has": "self.prepare_request(req)"}]` |  |  |  |  |
| HTTP adapter | funzionalità |  | Requests | Invokes the transport and wraps its result as a Requests response. | src/requests/adapters.py | `[{"at": "src/requests/adapters.py:748", "has": "self.build_response(request, resp)"}]` |  |  |  |  |
| urllib3 transport | servizio o API | external |  | Supplies pooled HTTP connections in the same process. |  | `[{"at": "src/requests/adapters.py:696", "has": "conn.urlopen("}]` | provider | HTTP client transport | Python library call |  |
| Caller-selected HTTP server | servizio o API | external |  | Receives the request at the URL selected by the caller. |  | `[{"at": "docs/user/quickstart.rst:66", "has": "requests.get('https://httpbin.org/get'"}]` | provider | HTTP endpoint | HTTP or HTTPS |  |
| Github Actions | servizio o API | external |  | Runs the test workflow on repository events. |  | `[{"at": ".github/workflows/run-tests.yml:39", "has": "make ci"}]` | provider | continuous integration | repository events | github.actions |
| Test workflow | altro |  | Requests | Defines the Python and OS test matrix and pytest JUnit command. | .github/workflows/run-tests.yml, Makefile, tests | `[{"at": ".github/workflows/run-tests.yml:39", "has": "make ci"}]` |  |  |  |  |

## 4. Flows

### Fetch an HTTP resource

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Python application, Requests API, Requests session, HTTP adapter, urllib3 transport, Caller-selected HTTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Python application | Calls requests.get with a URL and optional query parameters. |

**Effects**

| node | what |
| --- | --- |
| Python application | Receives a Requests Response object. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Python application | Requests API | URL and query parameters | chiama | src/requests/api.py:87 | return request("get" |
| 2 | Requests API | Requests session | HTTP method and request arguments | chiama | src/requests/api.py:71 | return session.request( |
| 3 | Requests session | HTTP adapter | Prepared request | chiama | src/requests/sessions.py:784 | adapter.send(request |
| 4 | HTTP adapter | urllib3 transport | HTTP request parameters | chiama | src/requests/adapters.py:696 | conn.urlopen( |
| 5 | urllib3 transport | Caller-selected HTTP server | Outbound HTTP request to the selected host | trasferisce | src/requests/adapters.py:696 | conn.urlopen( |
| 6 | HTTP adapter | Python application | Requests response returned through session and public API | trasferisce | src/requests/adapters.py:748 | self.build_response(request, resp) |

### Run the Python test matrix

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Github Actions, Test workflow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Github Actions | The test workflow starts on a repository event. |

**Effects**

| node | what |
| --- | --- |
| Test workflow | Pytest writes a JUnit report. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Test workflow | Make CI target | attiva | .github/workflows/run-tests.yml:39 | make ci |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| name | path | manifest |
| --- | --- | --- |
| requests | . | pyproject.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| requests | module | library |  | no | . | setuptools | pyproject.toml |  | python | `[{"tool": "python", "version": ">=3.10", "declared_in": "pyproject.toml:17"}]` | Python, setuptools, urllib3, pytest | Python HTTP library: request functions, sessions with cookies and authentication, and a urllib3 transport adapter. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| urllib3 transport | servizio o API | pyproject.toml:21 |  |
| Caller-selected HTTP server | servizio o API | docs/user/quickstart.rst:66 |  |
| Github Actions | servizio o API | .github/workflows/run-tests.yml:39 | github.actions |

## 9. Entry points

### library

| module | symbol | at |
| --- | --- | --- |
| requests | src/requests/api.py::get | src/requests/api.py:74 |
| requests | src/requests/api.py::request | src/requests/api.py:24 |

### test

| module | symbol | at |
| --- | --- | --- |
| requests | tests/test_adapters.py::test_request_url_handles_leading_path_separators | tests/test_adapters.py:4 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | what | caller | at |
| --- | --- | --- | --- | --- |
| Python library call | urllib3 transport | Dispatches the prepared request through urllib3. | src/requests/adapters.py:634 | src/requests/adapters.py:696 |
| HTTP client | Caller-selected HTTP server | Sends an outbound request to the URL provided by the caller. | src/requests/adapters.py:696 | src/requests/adapters.py:696 |

## 12. Stores

None.

## 13. Configuration

| what | at |
| --- | --- |
| Setuptools PEP 517 build backend. | pyproject.toml:3 |
| Pytest options and test discovery. | pyproject.toml:111 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | note | runner | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | requests | . | python, -m, pip, install, -r, requirements-dev.txt | project | dichiarato | Makefile:3 | python -m pip install -r requirements-dev.txt | Installs editable Requests with SOCKS extras and the Make-based test dependencies. | not measured | Run with Python 3.10 or later in an environment for the checkout. |  |  |
| prepares | requests | . | make | ci | dichiarato | .github/workflows/run-tests.yml:36 | make | Installs development requirements through the default Make target. | not measured | The workflow sets PYO3_USE_ABI3_FORWARD_COMPATIBILITY for Python 3.15-dev. |  |  |
| tests | requests | . | python, -m, pytest, tests | project | dichiarato | Makefile:5 | python -m pytest tests | Runs the local unit and HTTP fixture tests. | not measured | Install requirements-dev.txt first. | pytest | integration |
| tests | requests | . | make, ci | ci | dichiarato | .github/workflows/run-tests.yml:39 | make ci | Runs the test suite and writes report.xml. | not measured | Make CI calls python -m pytest tests --junitxml=report.xml. The workflow tests supported CPython variants and PyPy across its declared OS matrix. | pytest | integration |
| prepares | requests | . | python, -m, pip, install, build==1.4.0 | ci | dichiarato | .github/workflows/publish.yml:36 | python -m pip install build==1.4.0 | Installs the CI package build frontend. | not measured |  |  |  |
| builds | requests | . | python, -m, build | ci | dichiarato | .github/workflows/publish.yml:41 | python -m build | Builds the source distribution and wheel in dist. | not measured | CI sets SOURCE_DATE_EPOCH from the Git commit timestamp. |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

None.

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Representative ordinary HTTP GET | Requests also supports other methods and session options. The library does not own the server to which the caller sends requests. |

### Of the graph

| what | why |
| --- | --- |
| Representative ordinary HTTP GET | Requests also supports other methods and session options. The library does not own the server to which the caller sends requests. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| requests | No declared UV workflow or lockfile at this revision. | Declared setup and tests use pip and Make. The distribution workflow uses python -m build. | other_kind |
