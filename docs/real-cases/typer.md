# Typer wrapper command (`typer`)

Written by `python tests/references/case_pages.py` from the references in `examples/typer/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/fastapi/typer |
| commit | 6d6383fca42f7f451cc04c49b7bf828e18245a53 |
| licence | MIT |
| why | Python toolkit for turning callables into typed command-line interfaces. The package console command can load a user's module, and a distinct Zensical workflow serves the project documentation. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 6 |
| flows | 3 |
| flow steps | 5 |
| modules | 1 |
| entry points | 4 |
| routes joined to callers | 0 |
| external calls | 0 |
| stores | 0 |
| declared commands | 6 |
| proposed commands | 2 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | what | proof | members |
| --- | --- | --- | --- | --- | --- |
| CLI developer or user | attore | external | Invokes a generated CLI or opens the documentation locally. | `[{"at": "README.md:107", "has": "typer main.py run Camila"}]` |  |
| Typer wrapper command | applicazione |  | Loads the user-selected module and mounts its generated command. | `[{"at": "typer/cli.py:146", "has": "typer.main.get_command(obj)"}]` | typer/cli.py, typer/__main__.py |
| Typed command compiler | funzionalità |  | Maps Python function signatures to Typer arguments and options. | `[{"at": "typer/main.py:1358", "has": "get_params_from_function(callback)"}]` | typer/main.py |
| Application callback | funzionalità |  | Runs the application callback after resolving and converting parsed parameters. | `[{"at": "typer/main.py:1445", "has": "return callback(**use_params)"}]` | docs_src/first_steps |
| Documentation server | applicazione |  | Builds and serves project documentation through Zensical. | `[{"at": "scripts/docs.py:85", "has": "127.0.0.1:8008"}]` | docs, scripts/docs.py |
| CI test suite | altro |  | Runs pytest to exercise the CLI wrapper and library. | `[{"at": "scripts/test.sh:13", "has": "pytest --cov"}]` | scripts/test.sh, tests |

## 4. Flows

### Run a function as a CLI

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI developer or user, Typer wrapper command, Typed command compiler, Application callback |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI developer or user | Invokes the documented typer file command. |

**Effects**

| node | what |
| --- | --- |
| Application callback | Dispatches to the selected function with parsed values. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI developer or user | Typer wrapper command | Select a file and run the generated command | attiva | README.md:107 | typer main.py run Camila |
| 2 | Typer wrapper command | Typed command compiler | Build the command from the loaded app or function | chiama | typer/cli.py:146 | typer.main.get_command(obj) |
| 3 | Typed command compiler | Application callback | Pass converted parameters to the callable | chiama | typer/main.py:1445 | callback(**use_params) |

### Preview the project documentation

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | CLI developer or user, Documentation server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI developer or user | Invokes the docs helper's live command. |

**Effects**

| node | what |
| --- | --- |
| Documentation server | Serves documentation with live reload on loopback. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI developer or user | Documentation server | Expose local preview through the helper | attiva | scripts/docs.py:85 | 127.0.0.1:8008 |

### Test the command-line interface

| field | value |
| --- | --- |
| area | esercizio |
| types | funzionale |
| nodes | CLI developer or user, CI test suite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI developer or user | Starts the test wrapper in the prepared environment. |

**Effects**

| node | what |
| --- | --- |
| CI test suite | Exercises file loading and help rendering. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI developer or user | CI test suite | Run the test wrapper | attiva | .github/workflows/test.yml:69 | uv run bash scripts/test.sh |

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

| kind | path | manifest |
| --- | --- | --- |
| python-project | . | pyproject.toml |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| typer | cli | . | uv | pyproject.toml | uv.lock | python | Pydantic, Rich, Shellingham, uv, pdm-backend, pytest, Zensical | yes | Typer, a library to build command-line interfaces from Python type hints, with the typer console command that runs a user's module. |

## 7. Edges between modules

None.

## 8. External services and projects

None.

## 9. Entry points

### main

| name | module | at | symbol |
| --- | --- | --- | --- |
| Installed Typer console script | typer | pyproject.toml:52 |  |
| Typer wrapper | typer | typer/cli.py:316 | typer/cli.py::main |

### server

| name | module | at | port | port_in |
| --- | --- | --- | --- | --- |
| Local documentation preview | typer | scripts/docs.py:85 | 8008 | scripts/docs.py:85 |

### test

| module | at | symbol |
| --- | --- | --- |
| typer | tests/test_cli/test_help.py:10 | tests/test_cli/test_help.py::test_script_help |

## 10. Routes and their callers

None.

## 11. Calls to external services

None.

## 12. Stores

None.

## 13. Configuration

| name | at |
| --- | --- |
| Docs live-reload endpoint | scripts/docs.py:85 |
| Test terminal width | scripts/test.sh:7 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | note | before | runner |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | typer | . | uv, add, typer | project | dichiarato | README.md:51 | uv add typer | Adds the published library to a consumer app. | not measured | yes | Run in the consumer project root. |  |  |
| prepares | typer | . | uv, sync, --no-dev, --group, tests | ci | dichiarato | .github/workflows/test.yml:65 | uv sync --no-dev --group tests | Prepares the pinned test dependencies. | not measured |  |  |  |  |
| prepares | typer | . | uv, sync, --locked, --no-dev, --group, docs | ci | dichiarato | .github/workflows/build-docs.yml:67 | uv sync --locked --no-dev --group docs | Prepares the locked Zensical documentation environment. | not measured |  |  |  |  |
| builds | typer | . | uv, run, ./scripts/docs.py, build | ci | dichiarato | .github/workflows/build-docs.yml:69 | uv run ./scripts/docs.py build | Builds the Zensical documentation site. | not measured |  |  | `[{"root": ".", "argv": ["uv", "sync", "--locked", "--no-dev", "--group", "docs"], "declared_in": ".github/workflows/build-docs.yml:67"}]` |  |
| tests | typer | . | uv, run, bash, scripts/test.sh | ci | dichiarato | .github/workflows/test.yml:69 | uv run bash scripts/test.sh | Runs the test suite with pytest, coverage, and xdist. | not measured |  |  | `[{"root": ".", "argv": ["uv", "sync", "--no-dev", "--group", "tests"], "declared_in": ".github/workflows/test.yml:65"}]` | pytest |
| builds | typer | . | uv, build | ci | dichiarato | .github/workflows/publish.yml:35 | uv build | Builds wheel and source distribution with the PDM backend. | not measured |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | in_daodan | note | rests_on | before | surface | port | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | typer |  | . | uv, run, typer, docs_src/first_steps/tutorial002.py, run, Camila | proposal | proposto | Runs the checked-in tutorial function with Camila as its typed argument. | The installed wrapper accepts a file path and creates its generated run command. | not measured | Run from the checkout root. The README main.py command is for a consumer-created file. | README.md:107, docs_src/first_steps/tutorial002.py:4, typer/cli.py:146 |  |  |  |  |
| starts | typer | Documentation server | . | uv, run, ./scripts/docs.py, live | proposal | proposto | Serves the project documentation locally with live reload. | The same checked-in helper is invoked for CI builds and declares live as a CLI subcommand. | not measured |  | .github/workflows/build-docs.yml:69, scripts/docs.py:74, scripts/docs.py:85 | `[{"root": ".", "argv": ["uv", "sync", "--locked", "--no-dev", "--group", "docs"], "declared_in": ".github/workflows/build-docs.yml:67"}]` | web | 8008 | scripts/docs.py:85 |

## 16. Environment variables and credentials

None.

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Repository root does not supply the README main.py. | The README provides code to put into a consumer script. Checked-in tutorial examples live in docs_src. |

### Of the graph

| what | why |
| --- | --- |
| Repository root does not supply the README main.py. | The README provides code to put into a consumer script. Checked-in tutorial examples live in docs_src. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Docs site as a runtime dependency of Typer commands | Typer commands run locally. The documentation preview uses a separate dependency group. | not_started |
| typer | CI verifies tutorial snippets before running pytest. | The command in .github/workflows/test.yml:67 runs grep checks from scripts/test-files.sh. The actual pytest suite is declared separately at line 69. | other_kind |
