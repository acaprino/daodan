# FastAPI Forge (`fastapi-forge`)

Written by `python tests/references/case_pages.py` from the references in `examples/fastapi-forge/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/mslaursen/fastapi-forge |
| commit | 2052c6e1f6de18444fc6e97e9ca46f3431444732 |
| licence | MIT |
| why | Python FastAPI project generator combining a NiceGUI visual web UI and Click CLI with Cookiecutter templates, PostgreSQL schema introspection, YAML import/export, and uv package management. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 36 |
| flows | 12 |
| flow steps | 75 |
| modules | 1 |
| entry points | 61 |
| routes joined to callers | 0 |
| external calls | 13 |
| stores | 9 |
| declared commands | 20 |
| proposed commands | 3 |
| environment variables | 10 |
| of which secret | 4 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FastAPI Forge | altro |  |  |  | Python tool that generates containerized FastAPI projects from a NiceGUI visual designer, YAML specifications, or existing PostgreSQL schemas. | . | `[{"at": "pyproject.toml:6", "has": "name = \"fastapi-forge\""}, {"at": "README.md:1", "has": "# FastAPI-Forge"}]` |  |  |  |  |  |  |
| CLI | applicazione |  | FastAPI Forge | Developer workstation | Click command-line interface (fastapi-forge start) that checks uv availability, loads optional YAML/example/Postgres inputs, and launches either the visual designer or headless generation. | fastapi_forge/__main__.py, fastapi_forge/logger.py | `[{"at": "pyproject.toml:30", "has": "fastapi-forge = \"fastapi_forge.__main__:main\""}, {"at": "fastapi_forge/__main__.py:92", "has": "def start("}]` |  |  |  |  |  |  |
| Visual designer | applicazione |  | FastAPI Forge | Browser | NiceGUI single-page web application served on an open localhost port in 8777..8999 for designing models, enums, relationships, and optional service integrations. | fastapi_forge/frontend | `[{"at": "fastapi_forge/frontend/main.py:41", "has": "ui.run("}, {"at": "fastapi_forge/frontend/main.py:44", "has": "native.find_open_port(8777, 8999)"}]` |  |  |  |  |  |  |
| Project generator | funzionalità |  | FastAPI Forge |  | Core schema model, YAML and PostgreSQL loaders, YAML exporter, Jinja2 artifact renderers, Cookiecutter template runner, and post-generation hook. | fastapi_forge/__init__.py, fastapi_forge/core, fastapi_forge/project_io, fastapi_forge/render, fastapi_forge/template, fastapi_forge/schemas.py, fastapi_forge/enums.py, fastapi_forge/type_info_registry.py, fastapi_forge/constants.py, fastapi_forge/utils, fastapi_forge/example-projects | `[{"at": "fastapi_forge/core/build.py:59", "has": "async def build_fastapi_project("}, {"at": "fastapi_forge/schemas.py:406", "has": "class ProjectSpec"}]` |  |  |  |  |  |  |
| Local Postgres sample | database |  | FastAPI Forge | Postgres | Optional local Docker Compose PostgreSQL database seeded by init.sql with seven e-commerce tables for testing database schema introspection. | docker-compose.yaml, init.sql | `[{"at": "docker-compose.yaml:3", "has": "image: postgres:17.4-bookworm"}, {"at": "init.sql:6", "has": "CREATE TABLE users"}]` |  |  |  |  |  |  |
| Unit test suite | altro |  | FastAPI Forge |  | Pytest unit tests covering Pydantic schemas, Jinja2 test rendering, string utilities, and the field/enum type registries. | tests | `[{"at": "tests/test_schemas.py:21", "has": "def test_primary_key_defaults_to_unique"}, {"at": "tests/test_render.py:23", "has": "def test_render_post_test"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | FastAPI Forge |  | GitHub Actions workflows for linting, unit tests, generated-project CLI tests, and PyPI releases, together with Makefile recipes and uv/setuptools packaging. | .github, Makefile, pyproject.toml, uv.lock | `[{"at": ".github/workflows/check.yaml:1", "has": "name: Lint & Test"}, {"at": "Makefile:26", "has": "test:"}]` |  |  |  |  |  |  |
| FastAPI Forge designer | schermata |  | Visual designer | Browser | Main NiceGUI page shell with the top header bar (GitHub link, title, dark mode toggle), toast notifications, and the three designer panels. | fastapi_forge/frontend/main.py, fastapi_forge/frontend/components/header.py, fastapi_forge/frontend/notifications.py | `[{"at": "fastapi_forge/frontend/main.py:43", "has": "title=\"FastAPI Forge\""}, {"at": "fastapi_forge/frontend/components/header.py:22", "has": "ui.label(text=\"FastAPI Forge\")"}]` | GET / |  |  |  |  |  |
| Models and enums navigation | schermata |  | Visual designer | Browser | Left drawer with Models/Enums tabs, item creation, selection, inline rename, deletion, and the Export button for writing YAML. | fastapi_forge/frontend/panels/left_panel.py, fastapi_forge/frontend/components/item_create.py, fastapi_forge/frontend/components/item_row.py | `[{"at": "fastapi_forge/frontend/panels/left_panel.py:26", "has": "{\"models\": \"Models\", \"enums\": \"Enums\"}"}, {"at": "fastapi_forge/frontend/panels/left_panel.py:47", "has": "\"Export\""}]` |  |  |  |  |  |  |
| Model editor | schermata |  | Visual designer | Browser | Central card for editing a selected model's fields, relationships, auth-model flag, quick-add timestamps/PK, artifact generation switches, and SQLAlchemy code preview. | fastapi_forge/frontend/panels/item_editor_panel.py, fastapi_forge/frontend/panels/model_editor_panel.py, fastapi_forge/frontend/modals/field_modal.py, fastapi_forge/frontend/modals/relation_modal.py, fastapi_forge/frontend/constants.py, fastapi_forge/frontend/validation.py | `[{"at": "fastapi_forge/frontend/panels/model_editor_panel.py:33", "has": "class ModelEditorPanel"}, {"at": "fastapi_forge/frontend/modals/field_modal.py:240", "has": "class AddFieldModal"}]` |  |  |  |  |  |  |
| Enum editor | schermata |  | Visual designer | Browser | Central card for adding, updating, deleting, and previewing Python StrEnum values of a selected custom enum. | fastapi_forge/frontend/panels/enum_editor_panel.py, fastapi_forge/frontend/modals/enum_modal.py | `[{"at": "fastapi_forge/frontend/panels/enum_editor_panel.py:20", "has": "class EnumEditorPanel"}, {"at": "fastapi_forge/frontend/modals/enum_modal.py:48", "has": "class AddEnumValueModal"}]` |  |  |  |  |  |  |
| Project configuration panel | schermata |  | Visual designer | Browser | Right drawer for project name, PostgreSQL connection-string upload menu, service integration checkboxes, auth-model setup dialog, overwrite confirmation, and Generate button. | fastapi_forge/frontend/panels/project_config_panel.py | `[{"at": "fastapi_forge/frontend/panels/project_config_panel.py:30", "has": "class ProjectConfigPanel"}, {"at": "fastapi_forge/frontend/panels/project_config_panel.py:236", "has": "\"Generate\""}]` |  |  |  |  |  |  |
| Designer session state | entità |  | Visual designer |  | Process-global in-memory ProjectState singleton holding active models, custom enums, feature toggles, selections, and NiceGUI refresh callbacks. | fastapi_forge/frontend/state.py, store:memory/ProjectState | `[{"at": "fastapi_forge/frontend/state.py:25", "has": "class ProjectState"}, {"at": "fastapi_forge/frontend/state.py:289", "has": "state: ProjectState = ProjectState()"}]` |  |  |  |  |  |  |
| Project specification schema | entità |  | Project generator |  | Validated Pydantic domain models (ProjectSpec, Model, ModelField, ModelRelationship, CustomEnum) and field/enum type-info registries. | fastapi_forge/schemas.py, fastapi_forge/enums.py, fastapi_forge/type_info_registry.py, fastapi_forge/constants.py, fastapi_forge/utils | `[{"at": "fastapi_forge/schemas.py:406", "has": "class ProjectSpec"}, {"at": "fastapi_forge/type_info_registry.py:99", "has": "registry = TypeInfoRegistry()"}]` |  |  |  |  |  |  |
| YAML loader | funzionalità |  | Project generator |  | Loads a YAML project configuration file (user file or bundled example) and parses it into a validated ProjectSpec. | fastapi_forge/project_io/loader/yaml_loader.py, fastapi_forge/project_io/loader/protocols.py, fastapi_forge/project_io/loader/__init__.py, fastapi_forge/project_io/__init__.py | `[{"at": "fastapi_forge/project_io/loader/yaml_loader.py:11", "has": "class YamlProjectLoader"}, {"at": "fastapi_forge/project_io/loader/yaml_loader.py:22", "has": "yaml.safe_load(stream)[\"project\"]"}]` |  |  |  |  |  |  |
| YAML exporter | funzionalità |  | Project generator |  | Dumps the active ProjectSpec without computed fields to <project_name>.yaml in the current working directory via AsyncIOWriter. | fastapi_forge/project_io/exporter, fastapi_forge/project_io/io | `[{"at": "fastapi_forge/project_io/exporter/yaml_exporter.py:11", "has": "class YamlProjectExporter"}, {"at": "fastapi_forge/project_io/io/writer.py:10", "has": "class AsyncIOWriter"}]` |  |  |  |  |  |  |
| PostgreSQL schema loader | funzionalità |  | Project generator |  | Connects to PostgreSQL via psycopg2, queries pg_catalog and information_schema for tables, columns, keys, foreign keys, and custom enums, and builds a ProjectSpec. | fastapi_forge/project_io/database, fastapi_forge/project_io/loader/database_loader.py | `[{"at": "fastapi_forge/project_io/database/postgres_inspector.py:9", "has": "class PostgresInspector"}, {"at": "fastapi_forge/project_io/loader/database_loader.py:21", "has": "class DatabaseProjectLoader"}]` |  |  |  |  |  |  |
| Artifact renderer and builder | funzionalità |  | Project generator |  | Renders SQLAlchemy models, Pydantic DTOs, DAOs, FastAPI routers, custom enums, and CRUD endpoint pytest files via Jinja2 and writes them asynchronously. | fastapi_forge/render, fastapi_forge/project_io/artifact_builder | `[{"at": "fastapi_forge/project_io/artifact_builder/fastapi_builder.py:28", "has": "class FastAPIArtifactBuilder"}, {"at": "fastapi_forge/render/engines/jinja2_engine.py:11", "has": "class Jinja2Engine"}]` |  |  |  |  |  |  |
| Build director and Cookiecutter runner | funzionalità |  | Project generator |  | Validates project name, orchestrates artifact rendering, maps ProjectSpec into Cookiecutter context, and renders the project template scaffold. | fastapi_forge/core, fastapi_forge/template/cookiecutter.json, fastapi_forge/template/local_extensions.py | `[{"at": "fastapi_forge/core/build.py:20", "has": "class ProjectBuildDirector"}, {"at": "fastapi_forge/core/cookiecutter_adapter/adapters.py:18", "has": "cookiecutter("}]` |  |  |  |  |  |  |
| Post-generation hook | funzionalità |  | Project generator |  | Cookiecutter hook run inside the generated project to remove disabled feature files based on forge-config.yaml and run uv lock, cp .env.example .env, and make lint. | fastapi_forge/template/hooks/post_gen_project.py | `[{"at": "fastapi_forge/template/hooks/post_gen_project.py:116", "has": "cleanup()"}, {"at": "fastapi_forge/template/hooks/post_gen_project.py:13", "has": "run_command([\"uv\", \"lock\"])"}]` |  |  |  |  |  |  |
| Cookiecutter project template | filesystem |  | Project generator |  | Bundled Cookiecutter scaffold copied and rendered into generated FastAPI projects (FastAPI app, Docker Compose, Alembic, Redis, RabbitMQ, Taskiq, Prometheus, Logfire, JWT auth, tests). | fastapi_forge/template/{{cookiecutter.project_name}} | `[{"at": "fastapi_forge/core/build.py:51", "has": "parent.parent / \"template\""}, {"at": "fastapi_forge/template/{{cookiecutter.project_name}}/forge-config.yaml:4", "has": "paths:"}]` |  |  |  |  |  |  |
| Bundled example project | filesystem |  | Project generator |  | Prebuilt game_zone YAML specification shipped inside the package for --use-example and CI end-to-end testing. | fastapi_forge/example-projects/game_zone.yaml | `[{"at": "fastapi_forge/example-projects/game_zone.yaml:2", "has": "project_name: game_zone"}, {"at": "fastapi_forge/__main__.py:127", "has": "game_zone.yaml"}]` |  |  |  |  |  |  |
| YAML project file | filesystem |  | Project generator |  | User YAML project file on disk read via --from-yaml or exported to <cwd>/<project_name>.yaml from the designer. | fastapi_forge/project_io/loader/yaml_loader.py, fastapi_forge/project_io/exporter/yaml_exporter.py | `[{"at": "fastapi_forge/project_io/loader/yaml_loader.py:21", "has": "with self.project_path.open() as stream:"}, {"at": "fastapi_forge/project_io/exporter/yaml_exporter.py:21", "has": "f\"{project_spec.project_name}.yaml\""}]` |  |  |  |  |  |  |
| Generated FastAPI project directory | filesystem |  | Project generator |  | Generated FastAPI project directory written at <cwd>/<project_name>/ containing rendered artifacts, Cookiecutter scaffold, .env, and uv.lock. | fastapi_forge/project_io/io/writer.py, fastapi_forge/core/cookiecutter_adapter/adapters.py | `[{"at": "fastapi_forge/project_io/artifact_builder/fastapi_builder.py:40", "has": "self.project_dir = self.base_path / self.project_name"}, {"at": "fastapi_forge/core/build.py:45", "has": "output_dir=Path.cwd().resolve()"}]` |  |  |  |  |  |  |
| Lint and test workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow triggered on push that syncs dependencies with uv and runs ruff, mypy, and pytest on tests/. | .github/workflows/check.yaml | `[{"at": ".github/workflows/check.yaml:1", "has": "name: Lint & Test"}, {"at": ".github/workflows/check.yaml:23", "has": "uv run pytest tests -s -v"}]` |  |  |  |  |  |  |
| CLI generation test workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow triggered on push that starts a Postgres 17.4 service container, generates the game_zone project via CLI, and runs its generated pytest suite. | .github/workflows/cli_test.yaml | `[{"at": ".github/workflows/cli_test.yaml:1", "has": "name: Test CLI Generated Project"}, {"at": ".github/workflows/cli_test.yaml:33", "has": "uv run -m fastapi_forge start --use-example --no-ui --yes"}]` |  |  |  |  |  |  |
| PyPI release workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow triggered when a GitHub Release is published that builds distributions and uploads them to PyPI with twine. | .github/workflows/release.yaml | `[{"at": ".github/workflows/release.yaml:1", "has": "name: Release"}, {"at": ".github/workflows/release.yaml:34", "has": "python -m twine upload dist/*"}]` |  |  |  |  |  |  |
| Developer | attore | external |  |  | Person who runs the CLI, designs a FastAPI project in the browser, exports/imports YAML, connects a Postgres database, or maintains the repository. |  | `[{"at": "fastapi_forge/__main__.py:27", "has": "click.confirm("}, {"at": "README.md:76", "has": "fastapi-forge start"}]` |  | fastapi_forge/__main__.py:27, fastapi_forge/frontend/panels/project_config_panel.py:236 |  |  |  |  |
| Browser | dispositivo | external |  |  | Local web browser displaying the NiceGUI visual designer on localhost. |  | `[{"at": "fastapi_forge/frontend/main.py:41", "has": "ui.run("}, {"at": "README.md:79", "has": "A web browser will open automatically"}]` |  | fastapi_forge/frontend/main.py:41, README.md:79 |  |  |  |  |
| Developer workstation | dispositivo | external |  |  | Local terminal and OS environment running the Click CLI, NiceGUI process, and post-generation subprocesses (uv, cp, make). |  | `[{"at": "fastapi_forge/__main__.py:47", "has": "def main("}, {"at": "fastapi_forge/template/hooks/post_gen_project.py:9", "has": "subprocess.run(command, check=True)"}]` |  | fastapi_forge/__main__.py:47, fastapi_forge/template/hooks/post_gen_project.py:9 |  |  |  |  |
| Postgres | database | external |  |  | External PostgreSQL server whose public schema is introspected via --conn-string or the designer Upload menu, or run in Docker for testing. |  | `[{"at": "fastapi_forge/project_io/database/postgres_inspector.py:13", "has": "psycopg2.connect(connection_string)"}, {"at": "docker-compose.yaml:3", "has": "image: postgres:17.4-bookworm"}]` |  | fastapi_forge/project_io/database/postgres_inspector.py:13, docker-compose.yaml:3, .github/workflows/cli_test.yaml:10 | postgresql | piattaforma di integrazione | source PostgreSQL database for schema introspection and test database for generated projects | psycopg2 SQL queries over a user-provided connection string, and Docker service containers |
| unpkg | servizio o API | external |  |  | unpkg.com CDN delivering eva-icons@1.1.3/style/eva-icons.css to the designer browser page. |  | `[{"at": "fastapi_forge/frontend/main.py:24", "has": "https://unpkg.com/eva-icons@1.1.3/style/eva-icons.css"}]` |  | fastapi_forge/frontend/main.py:24 |  | provider | CDN serving the Eva Icons stylesheet for the web UI | CSS stylesheet link injected into the NiceGUI HTML head |
| GitHub | servizio o API | external |  |  | Repository page at github.com/mslaursen/fastapi-forge opened from the header icon and triggering CI/release workflows. |  | `[{"at": "fastapi_forge/frontend/components/header.py:16", "has": "https://github.com/mslaursen/fastapi-forge"}, {"at": "pyproject.toml:25", "has": "https://github.com/mslaursen/fastapi-forge.git"}]` |  | fastapi_forge/frontend/components/header.py:16, pyproject.toml:25 | github | piattaforma di integrazione | project repository linked from the UI header and source of push/release events | browser navigation link and GitHub repository events |
| Github Actions | servizio o API | external |  |  | Executes check.yaml, cli_test.yaml, and release.yaml on ubuntu-latest runners and holds PyPI release secrets. |  | `[{"at": ".github/workflows/check.yaml:7", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/release.yaml:9", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/check.yaml, .github/workflows/cli_test.yaml, .github/workflows/release.yaml | github.actions | provider | runner for lint, unit test, generated-project CLI test, and release workflows | workflow YAML files triggered on push and release published |
| Docker Hub | altro | external |  |  | Default container registry supplying postgres:17.4-bookworm for local schema testing and CI CLI tests. |  | `[{"at": "docker-compose.yaml:3", "has": "image: postgres:17.4-bookworm"}, {"at": ".github/workflows/cli_test.yaml:10", "has": "image: postgres:17.4-bookworm"}]` |  | docker-compose.yaml:3, .github/workflows/cli_test.yaml:10 | docker-hub | provider | container registry providing the postgres:17.4-bookworm image | image pull by Docker Compose and GitHub Actions service containers |
| PyPI | servizio o API | external |  |  | Python Package Index queried by uv sync and post-generation uv lock, and target of twine upload in releases. |  | `[{"at": "uv.lock:8", "has": "https://pypi.org/simple"}, {"at": ".github/workflows/release.yaml:34", "has": "python -m twine upload dist/*"}]` |  | uv.lock:8, fastapi_forge/template/hooks/post_gen_project.py:13, .github/workflows/release.yaml:34 |  | provider | Python package registry for dependency resolution and package publication | uv sync/lock resolution and twine upload during releases |

## 4. Flows

### Visual designer startup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, CLI, Designer session state, FastAPI Forge designer, unpkg |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI | fastapi-forge start (without --no-ui) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Designer session state | initialized from optional ProjectSpec |
| shown value | FastAPI Forge designer | NiceGUI designer opened at http://localhost:<port>/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CLI | fastapi-forge start command and uv confirmation | attiva | fastapi_forge/__main__.py:92 | def start( |
| 2 | CLI | Designer session state | optional preloaded ProjectSpec | scrive | fastapi_forge/frontend/main.py:60 | state.initialize_from_project(project_spec) |
| 3 | CLI | FastAPI Forge designer | NiceGUI server startup on open port 8777..8999 | attiva | fastapi_forge/frontend/main.py:41 | ui.run( |
| 4 | FastAPI Forge designer | unpkg | Eva Icons CSS stylesheet request | chiama | fastapi_forge/frontend/main.py:24 | eva-icons.css |
| 5 | FastAPI Forge designer | Developer | interactive designer interface in browser | trasferisce | fastapi_forge/frontend/main.py:31 | def create_ui_components() |

### Model and enum editing in the visual designer

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Models and enums navigation, Model editor, Enum editor, Designer session state, Project specification schema, Artifact renderer and builder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Models and enums navigation | Add/Select/Edit/Delete controls for models and enums |
| controllo dell'interfaccia | Model editor | Field, Relationship, Quick-Add, Generate switches, and Preview controls |
| controllo dell'interfaccia | Enum editor | Add/Edit/Delete value and Preview controls |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Designer session state | in-memory models and custom enums updated |
| shown value | Model editor | refreshed tables and optional SQLAlchemy model code dialog |
| shown value | Enum editor | refreshed enum values table and optional StrEnum code dialog |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Models and enums navigation | tab switch, add, select, rename, or delete model or enum | attiva | fastapi_forge/frontend/components/item_create.py:35 | on_click=self._add_item |
| 2 | Models and enums navigation | Designer session state | model or enum list and selection update | scrive | fastapi_forge/frontend/state.py:105 | self.models.append |
| 3 | Developer | Model editor | field, relationship, auth-model, or artifact switch edit | attiva | fastapi_forge/frontend/panels/model_editor_panel.py:213 | "Field" |
| 4 | Model editor | Project specification schema | field or relationship validation | chiama | fastapi_forge/frontend/panels/model_editor_panel.py:469 | ModelField( |
| 5 | Model editor | Designer session state | updated model fields, relationships, and metadata | scrive | fastapi_forge/frontend/panels/model_editor_panel.py:484 | state.selected_model.fields.append |
| 6 | Model editor | Artifact renderer and builder | selected model preview render request | chiama | fastapi_forge/frontend/panels/model_editor_panel.py:65 | model_renderer.render( |
| 7 | Developer | Enum editor | enum value addition, update, deletion, or preview | attiva | fastapi_forge/frontend/panels/enum_editor_panel.py:57 | add_value_modal.open() |
| 8 | Enum editor | Project specification schema | CustomEnumValue validation and class_definition preview | chiama | fastapi_forge/frontend/panels/enum_editor_panel.py:130 | CustomEnumValue( |
| 9 | Enum editor | Designer session state | updated custom enum values | scrive | fastapi_forge/frontend/panels/enum_editor_panel.py:135 | state.selected_enum.values.append |

### Project generation from the visual designer

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Project configuration panel, Designer session state, Project specification schema, Build director and Cookiecutter runner, Artifact renderer and builder, Cookiecutter project template, Post-generation hook, Generated FastAPI project directory, PyPI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Project configuration panel | Generate button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated FastAPI project directory | complete FastAPI project written, locked, env-initialized, and linted on disk |
| shown value | Project configuration panel | success or error notification toast |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Project configuration panel | project name, feature toggles, and Generate click | attiva | fastapi_forge/frontend/panels/project_config_panel.py:238 | on_click=self._create_project |
| 2 | Designer session state | Project configuration panel | models, custom enums, and configuration flags | legge | fastapi_forge/frontend/panels/project_config_panel.py:433 | project_spec = state.get_project_spec() |
| 3 | Project configuration panel | Project specification schema | ProjectSpec construction and validation | chiama | fastapi_forge/frontend/state.py:199 | return ProjectSpec( |
| 4 | Project configuration panel | Build director and Cookiecutter runner | validated ProjectSpec | chiama | fastapi_forge/frontend/panels/project_config_panel.py:434 | await build_fastapi_project(project_spec) |
| 5 | Build director and Cookiecutter runner | Artifact renderer and builder | ProjectSpec for model, DTO, DAO, route, enum, and test rendering | chiama | fastapi_forge/core/build.py:38 | await self.builder.build_artifacts() |
| 6 | Artifact renderer and builder | Generated FastAPI project directory | rendered Python models, DTOs, DAOs, routes, enums, and endpoint tests | scrive | fastapi_forge/project_io/artifact_builder/fastapi_builder.py:89 | await self.io_writer.write_file |
| 7 | Cookiecutter project template | Build director and Cookiecutter runner | Cookiecutter scaffold files and cookiecutter.json | legge | fastapi_forge/core/build.py:51 | parent.parent / "template" |
| 8 | Build director and Cookiecutter runner | Generated FastAPI project directory | expanded Cookiecutter project scaffold | scrive | fastapi_forge/core/cookiecutter_adapter/adapters.py:18 | cookiecutter( |
| 9 | Build director and Cookiecutter runner | Post-generation hook | post_gen_project hook invocation | attiva | fastapi_forge/template/hooks/post_gen_project.py:116 | cleanup() |
| 10 | Post-generation hook | Generated FastAPI project directory | feature cleanup, .env copy, uv.lock creation, and ruff/mypy formatting | scrive | fastapi_forge/template/hooks/post_gen_project.py:21 | run_command(["cp", ".env.example", ".env"]) |
| 11 | Post-generation hook | PyPI | uv lock dependency resolution for generated project | chiama | fastapi_forge/template/hooks/post_gen_project.py:13 | run_command(["uv", "lock"]) |

### Headless project generation from CLI

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, CLI, Bundled example project, YAML loader, Build director and Cookiecutter runner, Artifact renderer and builder, Cookiecutter project template, Post-generation hook, Generated FastAPI project directory, PyPI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI | fastapi-forge start --no-ui (--use-example \| --from-yaml \| --conn-string) [--dry-run] |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated FastAPI project directory | generated FastAPI project on disk, or dry-run log messages only |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CLI | fastapi-forge start --no-ui with source option and optional --dry-run | attiva | fastapi_forge/__main__.py:62 | "--no-ui" |
| 2 | CLI | YAML loader | bundled game_zone.yaml path | chiama | fastapi_forge/__main__.py:128 | YamlProjectLoader(project_path=path).load() |
| 3 | Bundled example project | YAML loader | game_zone.yaml specification | legge | fastapi_forge/project_io/loader/yaml_loader.py:22 | yaml.safe_load(stream)["project"] |
| 4 | CLI | Build director and Cookiecutter runner | loaded ProjectSpec and dry_run flag | chiama | fastapi_forge/frontend/main.py:57 | build_fastapi_project(project_spec, dry_run=dry_run) |
| 5 | Build director and Cookiecutter runner | Artifact renderer and builder | ProjectSpec for code generation | chiama | fastapi_forge/core/build.py:38 | await self.builder.build_artifacts() |
| 6 | Artifact renderer and builder | Generated FastAPI project directory | rendered artifacts (skipped in dry-run) | scrive | fastapi_forge/project_io/io/writer.py:13 | async with aiofiles.open(path, "w") as file: |
| 7 | Cookiecutter project template | Build director and Cookiecutter runner | Cookiecutter template files | legge | fastapi_forge/core/build.py:51 | parent.parent / "template" |
| 8 | Build director and Cookiecutter runner | Generated FastAPI project directory | rendered project scaffold | scrive | fastapi_forge/core/cookiecutter_adapter/adapters.py:18 | cookiecutter( |
| 9 | Build director and Cookiecutter runner | Post-generation hook | post-generation hook execution | attiva | fastapi_forge/template/hooks/post_gen_project.py:116 | cleanup() |
| 10 | Post-generation hook | Generated FastAPI project directory | pruned files, .env, uv.lock, and formatted code | scrive | fastapi_forge/template/hooks/post_gen_project.py:17 | run_command(["make", "lint"]) |
| 11 | Post-generation hook | PyPI | uv lock dependency resolution | chiama | fastapi_forge/template/hooks/post_gen_project.py:13 | run_command(["uv", "lock"]) |

### YAML project configuration export

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Developer, Models and enums navigation, Designer session state, Project specification schema, YAML exporter, YAML project file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Models and enums navigation | Export button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | YAML project file | <cwd>/<project_name>.yaml written to disk |
| shown value | Models and enums navigation | positive or error notification toast |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Models and enums navigation | click on Export button | attiva | fastapi_forge/frontend/panels/left_panel.py:48 | on_click=self._export_project |
| 2 | Designer session state | Models and enums navigation | current models, enums, and project settings | legge | fastapi_forge/frontend/panels/left_panel.py:57 | spec = state.get_project_spec() |
| 3 | Models and enums navigation | Project specification schema | ProjectSpec validation | chiama | fastapi_forge/frontend/state.py:199 | return ProjectSpec( |
| 4 | Models and enums navigation | YAML exporter | validated ProjectSpec | chiama | fastapi_forge/frontend/panels/left_panel.py:59 | await exporter.export_project(spec) |
| 5 | YAML exporter | YAML project file | serialized YAML under top-level project key | scrive | fastapi_forge/project_io/exporter/yaml_exporter.py:22 | await self.io_writer.write_file( |

### YAML project configuration import

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Developer, CLI, YAML project file, YAML loader, Project specification schema, Designer session state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI | fastapi-forge start --from-yaml=<path> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Designer session state | models, custom enums, and feature flags populated from YAML |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CLI | fastapi-forge start --from-yaml=<path> | attiva | fastapi_forge/__main__.py:72 | "--from-yaml" |
| 2 | CLI | YAML loader | YAML file path | chiama | fastapi_forge/__main__.py:122 | YamlProjectLoader(project_path=from_yaml).load() |
| 3 | YAML project file | YAML loader | YAML document text | legge | fastapi_forge/project_io/loader/yaml_loader.py:22 | yaml.safe_load(stream)["project"] |
| 4 | YAML loader | Project specification schema | parsed project dictionary | chiama | fastapi_forge/project_io/loader/yaml_loader.py:25 | ProjectSpec(**self._load_project_to_dict()) |
| 5 | CLI | Designer session state | validated ProjectSpec loaded into UI state | scrive | fastapi_forge/frontend/main.py:60 | state.initialize_from_project(project_spec) |

### PostgreSQL schema import

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, dati |
| nodes | Developer, CLI, Project configuration panel, PostgreSQL schema loader, Postgres, Project specification schema, Designer session state |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI | fastapi-forge start --conn-string=postgresql://... |
| controllo dell'interfaccia | Project configuration panel | Upload from database menu button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Designer session state | project configuration, models, relationships, and enums loaded from Postgres schema |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | CLI | fastapi-forge start --conn-string=<postgresql-uri> | attiva | fastapi_forge/__main__.py:87 | "--conn-string" |
| 2 | CLI | PostgreSQL schema loader | PostgreSQL connection string | chiama | fastapi_forge/__main__.py:124 | create_postgres_project_loader(conn_string).load() |
| 3 | Developer | Project configuration panel | connection string in Upload menu and overwrite confirmation | attiva | fastapi_forge/frontend/panels/project_config_panel.py:103 | self._load_from_conn_string( |
| 4 | Project configuration panel | PostgreSQL schema loader | PostgreSQL connection string | chiama | fastapi_forge/frontend/panels/project_config_panel.py:66 | create_postgres_project_loader(conn_string=conn_string) |
| 5 | Postgres | PostgreSQL schema loader | public schema tables, columns, primary/unique/foreign keys, and custom enums | legge | fastapi_forge/project_io/database/postgres_inspector.py:70 | self.cursor.execute( |
| 6 | PostgreSQL schema loader | Project specification schema | mapped tables and enums with use_postgres=True | chiama | fastapi_forge/project_io/loader/database_loader.py:54 | return ProjectSpec( |
| 7 | CLI | Designer session state | introspected ProjectSpec preloaded at startup | scrive | fastapi_forge/frontend/main.py:60 | state.initialize_from_project(project_spec) |
| 8 | Project configuration panel | Designer session state | introspected ProjectSpec replacing current state | scrive | fastapi_forge/frontend/panels/project_config_panel.py:69 | state.initialize_from_project(project_spec) |

### Repository link navigation

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, FastAPI Forge designer, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | FastAPI Forge designer | GitHub icon button in Header |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | GitHub | repository page opened in browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | FastAPI Forge designer | click on GitHub icon button in header | attiva | fastapi_forge/frontend/components/header.py:13 | icon="eva-github" |
| 2 | FastAPI Forge designer | GitHub | browser navigation to mslaursen/fastapi-forge repository | chiama | fastapi_forge/frontend/components/header.py:16 | https://github.com/mslaursen/fastapi-forge |

### Local sample database provisioning

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Repository automation, Docker Hub, Local Postgres sample, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Repository automation | make db / docker compose up |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Postgres | local Postgres container listening on port 5432 with sample tables |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Repository automation | make db (docker compose up) | attiva | Makefile:39 | docker compose up |
| 2 | Repository automation | Docker Hub | pull of postgres:17.4-bookworm image | chiama | docker-compose.yaml:3 | image: postgres:17.4-bookworm |
| 3 | Repository automation | Postgres | Postgres service container started on port 5432 | attiva | docker-compose.yaml:2 | postgres: |
| 4 | Local Postgres sample | Postgres | init.sql DDL mounted at /docker-entrypoint-initdb.d/init.sql | legge | docker-compose.yaml:11 | ./init.sql:/docker-entrypoint-initdb.d/init.sql |

### Continuous integration lint and unit tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Github Actions, Lint and test workflow, PyPI, Unit test suite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Lint and test workflow | push to repository |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Lint and test workflow | CI pass/fail status for ruff, mypy, and pytest |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Github Actions | push event | attiva | .github/workflows/check.yaml:3 | on: [push] |
| 2 | Github Actions | Lint and test workflow | lint job execution on ubuntu-latest | attiva | .github/workflows/check.yaml:7 | runs-on: ubuntu-latest |
| 3 | Lint and test workflow | PyPI | uv sync --all-extras --dev package download | chiama | .github/workflows/check.yaml:17 | uv sync --all-extras --dev |
| 4 | Lint and test workflow | Unit test suite | uv run pytest tests -s -v after ruff and mypy | chiama | .github/workflows/check.yaml:23 | uv run pytest tests -s -v |

### Continuous integration CLI generation test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Github Actions, CLI generation test workflow, Docker Hub, PyPI, CLI, Generated FastAPI project directory, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CLI generation test workflow | push to repository |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CLI generation test workflow | end-to-end pass/fail status for generated game_zone test suite |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Github Actions | push event | attiva | .github/workflows/cli_test.yaml:3 | on: [push] |
| 2 | Github Actions | CLI generation test workflow | test job execution on ubuntu-latest | attiva | .github/workflows/cli_test.yaml:7 | runs-on: ubuntu-latest |
| 3 | CLI generation test workflow | Docker Hub | pull of postgres:17.4-bookworm service container | chiama | .github/workflows/cli_test.yaml:10 | image: postgres:17.4-bookworm |
| 4 | CLI generation test workflow | PyPI | uv sync --all-extras --dev package download | chiama | .github/workflows/cli_test.yaml:31 | uv sync --all-extras --dev |
| 5 | CLI generation test workflow | CLI | headless generation of game_zone example | chiama | .github/workflows/cli_test.yaml:33 | uv run -m fastapi_forge start --use-example --no-ui --yes |
| 6 | CLI | Generated FastAPI project directory | generated ./game_zone FastAPI project | scrive | fastapi_forge/core/build.py:45 | output_dir=Path.cwd().resolve() |
| 7 | Generated FastAPI project directory | CLI generation test workflow | generated pytest suite executed in ./game_zone | legge | .github/workflows/cli_test.yaml:42 | uv run pytest ./tests -v -s |
| 8 | CLI generation test workflow | Postgres | generated project endpoint test queries via GAME_ZONE_PG_* env vars | chiama | .github/workflows/cli_test.yaml:38 | GAME_ZONE_PG_PORT |

### Package release to PyPI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Github Actions, PyPI release workflow, PyPI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | PyPI release workflow | GitHub Release published |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | PyPI | new fastapi-forge wheel and sdist published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Github Actions | release published event | attiva | .github/workflows/release.yaml:5 | types: [published] |
| 2 | Github Actions | PyPI release workflow | deploy job execution | attiva | .github/workflows/release.yaml:9 | runs-on: ubuntu-latest |
| 3 | PyPI release workflow | PyPI | installation of build and twine and upload of dist/* artifacts | scrive | .github/workflows/release.yaml:34 | python -m twine upload dist/* |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-package | . | pyproject.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fastapi-forge | module | app | web | yes | . | uv | pyproject.toml | uv.lock | python, sql, yaml, toml, json, makefile, jinja, mako, dockerfile, ini | `[{"tool": "python", "version": ">=3.12", "declared_in": "pyproject.toml:9"}, {"tool": "python", "version": "py312", "declared_in": "pyproject.toml:34"}, {"tool": "python", "version": "3.12", "declared_in": ".github/workflows/check.yaml:15"}, {"tool": "python", "version": "3.12", "declared_in": ".github/workflows/cli_test.yaml:29"}, {"tool": "python", "version": "3.12", "declared_in": ".github/workflows/release.yaml:20"}]` | python, uv, setuptools, setuptools-scm, click, nicegui, cookiecutter, pydantic, jinja2, pyyaml, aiofiles, psycopg2-binary, inflect, postgresql, pytest, pytest-cov, ruff, mypy, docker, docker-compose, make, github.actions, twine | `{"command": "python -m fastapi_forge start", "declared_in": "Makefile:9", "port": 8777}` | `{"command": "uv run pytest tests -s -v", "declared_in": ".github/workflows/check.yaml:23", "runner": "pytest", "source": "ci"}` | FastAPI project generator with a NiceGUI web designer and a Click command line that render Cookiecutter templates from a project specification. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | pyproject.toml:17, docker-compose.yaml:3, .github/workflows/cli_test.yaml:10 | postgresql | fastapi_forge/project_io/database/postgres_inspector.py::PostgresInspector, fastapi_forge/project_io/database/schema.py::SchemaInspector, fastapi_forge/project_io/loader/database_loader.py::DatabaseProjectLoader |  |
| unpkg | servizio o API | fastapi_forge/frontend/main.py:24 |  | fastapi_forge/frontend/main.py::setup_ui | https://unpkg.com |
|  | servizio o API | fastapi_forge/frontend/components/header.py:16, pyproject.toml:25 | github | fastapi_forge/frontend/components/header.py::Header._build | https://github.com/mslaursen/fastapi-forge |
|  | servizio o API | .github/workflows/check.yaml:7, .github/workflows/cli_test.yaml:7, .github/workflows/release.yaml:9 | github.actions | .github/workflows/check.yaml, .github/workflows/cli_test.yaml, .github/workflows/release.yaml |  |
|  | altro | docker-compose.yaml:3, .github/workflows/cli_test.yaml:10 | docker-hub | docker-compose.yaml, .github/workflows/cli_test.yaml |  |
| PyPI | servizio o API | uv.lock:8, fastapi_forge/template/hooks/post_gen_project.py:13, .github/workflows/release.yaml:34 |  | .github/workflows/check.yaml, .github/workflows/cli_test.yaml, .github/workflows/release.yaml, fastapi_forge/template/hooks/post_gen_project.py::uv_init | https://pypi.org/simple |

## 9. Entry points

### route

| kind | module | method | path | literal | handler | at |
| --- | --- | --- | --- | --- | --- | --- |
| NiceGUI auto-index page serving the visual designer on the first open port in 8777..8999; UI callbacks flow over NiceGUI's internal WebSocket/Socket.IO transport | fastapi-forge | GET | / | ui.run( | fastapi_forge/frontend/main.py::run_ui | fastapi_forge/frontend/main.py:41 |

### page

| module | title | at | rendered_by | route |
| --- | --- | --- | --- | --- |
| fastapi-forge | FastAPI Forge | fastapi_forge/frontend/main.py:43 | fastapi_forge/frontend/main.py::create_ui_components | / |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| GitHub link | fastapi_forge/frontend/components/header.py | fastapi_forge/frontend/components/header.py:12 | navigates browser to https://github.com/mslaursen/fastapi-forge |  |
| Dark mode toggle | fastapi_forge/frontend/components/header.py | fastapi_forge/frontend/components/header.py:26 | toggles NiceGUI dark mode |  |
| Models / Enums toggle | fastapi_forge/frontend/panels/left_panel.py | fastapi_forge/frontend/panels/left_panel.py:25 | switches central editor between ModelEditorPanel and EnumEditorPanel | fastapi_forge/frontend/panels/left_panel.py::NavigationTabs._on_toggle_change |
| Add Model / Add Enum | fastapi_forge/frontend/components/item_create.py | fastapi_forge/frontend/components/item_create.py:35 | adds a model or custom enum to ProjectState | fastapi_forge/frontend/components/item_create.py::_RowCreate._add_item |
| Select model or enum row | fastapi_forge/frontend/components/item_row.py | fastapi_forge/frontend/components/item_row.py:39 | selects model or custom enum in ProjectState |  |
| Edit / Save / Delete model or enum | fastapi_forge/frontend/components/item_row.py | fastapi_forge/frontend/components/item_row.py:82 | renames or removes model or custom enum in ProjectState | fastapi_forge/frontend/components/item_row.py::_ItemRow._save_item |
| Export | fastapi_forge/frontend/panels/left_panel.py | fastapi_forge/frontend/panels/left_panel.py:46 | exports ProjectSpec to <cwd>/<project_name>.yaml | fastapi_forge/frontend/panels/left_panel.py::ExportButton._export_project |
| Preview SQLAlchemy model code | fastapi_forge/frontend/panels/model_editor_panel.py | fastapi_forge/frontend/panels/model_editor_panel.py:134 | renders selected model with Jinja2 ModelRenderer and opens a dialog | fastapi_forge/frontend/panels/model_editor_panel.py::ModelEditorPanel._show_code_preview |
| Authentication model toggle | fastapi_forge/frontend/panels/model_editor_panel.py | fastapi_forge/frontend/panels/model_editor_panel.py:115 | marks or unmarks selected model as JWT auth model and adds/removes email and password fields | fastapi_forge/frontend/panels/model_editor_panel.py::ModelEditorPanel._toggle_auth_model |
| Generate switches (Endpoints, Tests, DAOs, DTOs) | fastapi_forge/frontend/panels/model_editor_panel.py | fastapi_forge/frontend/panels/model_editor_panel.py:146 | updates ModelMetadata generation flags on selected model |  |
| Quick-Add (Primary Key, Created At, Updated At) | fastapi_forge/frontend/panels/model_editor_panel.py | fastapi_forge/frontend/panels/model_editor_panel.py:189 | adds or removes standard id/created_at/updated_at fields | fastapi_forge/frontend/panels/model_editor_panel.py::ModelEditorPanel._toggle_quick_add |
| Add / Edit / Delete Field | fastapi_forge/frontend/panels/model_editor_panel.py | fastapi_forge/frontend/panels/model_editor_panel.py:212 | opens AddFieldModal/UpdateFieldModal or deletes selected field | fastapi_forge/frontend/panels/model_editor_panel.py::ModelEditorPanel._handle_modal_add_field |
| Preview SQLAlchemy field code | fastapi_forge/frontend/modals/field_modal.py | fastapi_forge/frontend/modals/field_modal.py:37 | renders field mapped_column preview with JinjaFilters.generate_field | fastapi_forge/frontend/modals/field_modal.py::BaseFieldModal._show_field_preview |
| Add / Edit / Delete Relationship | fastapi_forge/frontend/panels/model_editor_panel.py | fastapi_forge/frontend/panels/model_editor_panel.py:216 | opens AddRelationModal/UpdateRelationModal or deletes selected relationship | fastapi_forge/frontend/panels/model_editor_panel.py::ModelEditorPanel._handle_modal_add_relation |
| Preview Python enum code | fastapi_forge/frontend/panels/enum_editor_panel.py | fastapi_forge/frontend/panels/enum_editor_panel.py:51 | opens dialog with CustomEnum.class_definition | fastapi_forge/frontend/panels/enum_editor_panel.py::EnumEditorPanel._show_code_preview |
| Add / Edit / Delete Enum Value | fastapi_forge/frontend/panels/enum_editor_panel.py | fastapi_forge/frontend/panels/enum_editor_panel.py:56 | opens AddEnumValueModal/UpdateEnumValueModal or deletes selected enum value | fastapi_forge/frontend/panels/enum_editor_panel.py::EnumEditorPanel._handle_modal_add_value |
| Upload from database | fastapi_forge/frontend/panels/project_config_panel.py | fastapi_forge/frontend/panels/project_config_panel.py:101 | prompts confirmation, inspects Postgres schema via psycopg2, and overwrites ProjectState | fastapi_forge/frontend/panels/project_config_panel.py::ProjectConfigPanel._load_from_conn_string |
| JWT Auth checkbox | fastapi_forge/frontend/panels/project_config_panel.py | fastapi_forge/frontend/panels/project_config_panel.py:151 | toggles use_builtin_auth and optionally creates default auth_user model and UserRole enum | fastapi_forge/frontend/panels/project_config_panel.py::ProjectConfigPanel._handle_builtin_auth_change |
| Service integration checkboxes (Postgres, Alembic, RabbitMQ, Taskiq, Redis, Prometheus, Logfire) | fastapi_forge/frontend/panels/project_config_panel.py | fastapi_forge/frontend/panels/project_config_panel.py:124 | binds feature flags to ProjectState and gates Alembic/JWT on Postgres and Taskiq on Redis+RabbitMQ |  |
| Generate | fastapi_forge/frontend/panels/project_config_panel.py | fastapi_forge/frontend/panels/project_config_panel.py:235 | validates ProjectSpec, confirms overwrite if directory exists, and invokes build_fastapi_project | fastapi_forge/frontend/panels/project_config_panel.py::ProjectConfigPanel._create_project |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| fastapi-forge | fastapi_forge/__main__.py::main | fastapi_forge/__main__.py:47 | console script fastapi-forge (pyproject.toml:30) and python -m fastapi_forge (Makefile:9) |
| fastapi-forge | fastapi_forge/frontend/main.py::init | fastapi_forge/frontend/main.py:67 | direct hot-reload dev entry point when run as python -m fastapi_forge.frontend.main |
| fastapi-forge | fastapi_forge/template/hooks/post_gen_project.py::cleanup | fastapi_forge/template/hooks/post_gen_project.py:115 | Cookiecutter post-generation hook executed inside the generated project directory |

### command

| module | what | symbol | at |
| --- | --- | --- | --- |
| fastapi-forge | fastapi-forge start [--use-example] [--no-ui] [--dry-run] [--from-yaml PATH] [--yes] [--conn-string URI] | fastapi_forge/__main__.py::start | fastapi_forge/__main__.py:92 |
| fastapi-forge | fastapi-forge --version / -v/--verbose | fastapi_forge/__main__.py::main | fastapi_forge/__main__.py:44 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| fastapi-forge | fastapi_forge/template/hooks/post_gen_project.py::cleanup | fastapi_forge/template/hooks/post_gen_project.py:93 | after Cookiecutter copies the template; deletes disabled feature paths listed in forge-config.yaml and empty __init__.py packages |
| fastapi-forge | fastapi_forge/template/hooks/post_gen_project.py::uv_init | fastapi_forge/template/hooks/post_gen_project.py:12 | after cleanup; executes uv lock in the generated project |
| fastapi-forge | fastapi_forge/template/hooks/post_gen_project.py::make_env | fastapi_forge/template/hooks/post_gen_project.py:20 | after uv_init; executes cp .env.example .env in the generated project |
| fastapi-forge | fastapi_forge/template/hooks/post_gen_project.py::lint | fastapi_forge/template/hooks/post_gen_project.py:16 | after make_env; executes make lint in the generated project |
| fastapi-forge | fastapi_forge/template/local_extensions.py::camel_to_snake | fastapi_forge/template/local_extensions.py:6 | Jinja2 filter extension loaded by Cookiecutter via fastapi_forge/template/cookiecutter.json:34 |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| fastapi-forge | tests/test_render.py:23 | tests/test_render.py::test_render_post_test | pytest |
| fastapi-forge | tests/test_schemas.py:21 | tests/test_schemas.py::test_primary_key_defaults_to_unique | pytest |
| fastapi-forge | tests/test_schemas.py:31 | tests/test_schemas.py::test_primary_key_cannot_be_nullable | pytest |
| fastapi-forge | tests/test_schemas.py:55 | tests/test_schemas.py::test_invalid_field_name | pytest |
| fastapi-forge | tests/test_schemas.py:77 | tests/test_schemas.py::test_factory_field_value | pytest |
| fastapi-forge | tests/test_schemas.py:85 | tests/test_schemas.py::test_type_missing_type_enum | pytest |
| fastapi-forge | tests/test_schemas.py:91 | tests/test_schemas.py::test_type_incorrect_type | pytest |
| fastapi-forge | tests/test_schemas.py:115 | tests/test_schemas.py::test_fields | pytest |
| fastapi-forge | tests/test_schemas.py:125 | tests/test_schemas.py::test_field_name_not_endswith_id | pytest |
| fastapi-forge | tests/test_schemas.py:140 | tests/test_schemas.py::test_custom_enum_not_unique_names | pytest |
| fastapi-forge | tests/test_schemas.py:152 | tests/test_schemas.py::test_custom_enum_valid | pytest |
| fastapi-forge | tests/test_schemas.py:177 | tests/test_schemas.py::test_project_spec_non_existing_target_model | pytest |
| fastapi-forge | tests/test_schemas.py:202 | tests/test_schemas.py::test_project_spec_duplicate_model_names | pytest |
| fastapi-forge | tests/test_schemas.py:219 | tests/test_schemas.py::test_project_spec_invalid_enum_reference | pytest |
| fastapi-forge | tests/test_schemas.py:242 | tests/test_schemas.py::test_project_spec_multiple_auth_models | pytest |
| fastapi-forge | tests/test_schemas.py:261 | tests/test_schemas.py::test_project_spec_get_auth_model | pytest |
| fastapi-forge | tests/test_schemas.py:276 | tests/test_schemas.py::test_project_spec_no_auth_model_when_not_using_auth | pytest |
| fastapi-forge | tests/test_schemas.py:290 | tests/test_schemas.py::test_project_spec_taskiq_dependencies | pytest |
| fastapi-forge | tests/test_schemas.py:303 | tests/test_schemas.py::test_project_spec_alembic_requires_postgres | pytest |
| fastapi-forge | tests/test_schemas.py:313 | tests/test_schemas.py::test_project_spec_auth_requires_postgres | pytest |
| fastapi-forge | tests/test_schemas.py:330 | tests/test_schemas.py::test_model_missing_primary_key | pytest |
| fastapi-forge | tests/test_schemas.py:344 | tests/test_schemas.py::test_model_multiple_primary_keys | pytest |
| fastapi-forge | tests/test_string_utils.py:40 | tests/test_string_utils.py::test_camel_to_snake | pytest |
| fastapi-forge | tests/test_type_registry.py:12 | tests/test_type_registry.py::test_registry_operations | pytest |
| fastapi-forge | tests/test_type_registry.py:32 | tests/test_type_registry.py::test_registry_get_not_found | pytest |
| fastapi-forge | tests/test_type_registry.py:39 | tests/test_type_registry.py::test_key_already_registered | pytest |
| fastapi-forge | tests/test_type_registry.py:67 | tests/test_type_registry.py::test_custom_enum_register | pytest |
| fastapi-forge | tests/test_type_registry.py:77 | tests/test_type_registry.py::test_custom_enum_register_w_values | pytest |
| fastapi-forge | tests/test_type_registry.py:91 | tests/test_type_registry.py::test_duplicate_custom_enum | pytest |

## 10. Routes and their callers

None.

## 11. Calls to external services

| method | path | to | what | caller | used_by |
| --- | --- | --- | --- | --- | --- |
|  |  | postgresql | opens psycopg2 TCP connection using the user-supplied postgresql:// connection string | fastapi_forge/project_io/database/postgres_inspector.py:13 | fastapi_forge/__main__.py:124, fastapi_forge/frontend/panels/project_config_panel.py:66 |
|  |  | postgresql | queries pg_catalog.pg_type and pg_enum for custom enum definitions | fastapi_forge/project_io/database/postgres_inspector.py:29 | fastapi_forge/project_io/database/schema.py:28 |
|  |  | postgresql | queries pg_catalog and information_schema.columns for columns using custom enum types | fastapi_forge/project_io/database/postgres_inspector.py:43 | fastapi_forge/project_io/database/schema.py:29 |
|  |  | postgresql | queries information_schema tables, columns, primary keys, unique constraints, and foreign keys | fastapi_forge/project_io/database/postgres_inspector.py:70 | fastapi_forge/project_io/database/schema.py:31 |
| GET | /eva-icons@1.1.3/style/eva-icons.css | unpkg | Eva Icons stylesheet loaded by the browser head | fastapi_forge/frontend/main.py:24 |  |
|  |  | github | navigates the browser to https://github.com/mslaursen/fastapi-forge | fastapi_forge/frontend/components/header.py:15 |  |
|  |  | PyPI | resolves generated project dependencies via uv lock | fastapi_forge/template/hooks/post_gen_project.py:13 |  |
|  |  | docker-hub | pulls postgres:17.4-bookworm for the local sample database | docker-compose.yaml:3 |  |
|  |  | docker-hub | pulls postgres:17.4-bookworm for the CI service container | .github/workflows/cli_test.yaml:10 |  |
|  |  | PyPI | installs locked project dependencies via uv sync --all-extras --dev | .github/workflows/check.yaml:17 |  |
|  |  | PyPI | installs locked project dependencies via uv sync --all-extras --dev | .github/workflows/cli_test.yaml:31 |  |
|  |  | PyPI | installs build and twine packages | .github/workflows/release.yaml:25 |  |
|  |  | PyPI | uploads built distributions via twine upload dist/* | .github/workflows/release.yaml:34 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| memory/ProjectState | in-memory singleton Pydantic state holding active models, custom enums, feature toggles, selections, and NiceGUI refresh callbacks | fastapi_forge/frontend/state.py:289 | entità | fastapi_forge/frontend/main.py::init, fastapi_forge/frontend/state.py::ProjectState.initialize_from_project, fastapi_forge/frontend/state.py::ProjectState.switch_item_editor, fastapi_forge/frontend/state.py::ProjectState.add_model, fastapi_forge/frontend/state.py::ProjectState.delete_model, fastapi_forge/frontend/state.py::ProjectState.update_model_name, fastapi_forge/frontend/state.py::ProjectState.select_model, fastapi_forge/frontend/state.py::ProjectState.add_enum, fastapi_forge/frontend/state.py::ProjectState.delete_enum, fastapi_forge/frontend/state.py::ProjectState.update_enum_name, fastapi_forge/frontend/state.py::ProjectState.select_enum, fastapi_forge/frontend/panels/model_editor_panel.py::ModelEditorPanel._add_field, fastapi_forge/frontend/panels/model_editor_panel.py::ModelEditorPanel._handle_update_field, fastapi_forge/frontend/panels/model_editor_panel.py::ModelEditorPanel._delete, fastapi_forge/frontend/panels/model_editor_panel.py::ModelEditorPanel._handle_modal_add_relation, fastapi_forge/frontend/panels/model_editor_panel.py::ModelEditorPanel._handle_update_relation, fastapi_forge/frontend/panels/model_editor_panel.py::ModelEditorPanel._delete_relation, fastapi_forge/frontend/panels/model_editor_panel.py::ModelEditorPanel._toggle_auth_model, fastapi_forge/frontend/panels/enum_editor_panel.py::EnumEditorPanel._handle_modal_add_value, fastapi_forge/frontend/panels/enum_editor_panel.py::EnumEditorPanel._handle_update_value, fastapi_forge/frontend/panels/enum_editor_panel.py::EnumEditorPanel._handle_delete_enum_value, fastapi_forge/frontend/panels/project_config_panel.py::ProjectConfigPanel._load_from_conn_string, fastapi_forge/frontend/panels/project_config_panel.py::ProjectConfigPanel._handle_builtin_auth_change, fastapi_forge/frontend/panels/project_config_panel.py::ProjectConfigPanel._create_project | fastapi_forge/frontend/state.py::ProjectState.get_project_spec, fastapi_forge/frontend/panels/left_panel.py::ExportButton._export_project, fastapi_forge/frontend/panels/left_panel.py::LeftPanel._render_content, fastapi_forge/frontend/panels/item_editor_panel.py::ItemEditorPanel._display_item_editor_panel, fastapi_forge/frontend/panels/model_editor_panel.py::ModelEditorPanel._show_code_preview, fastapi_forge/frontend/panels/enum_editor_panel.py::EnumEditorPanel._show_code_preview, fastapi_forge/frontend/panels/project_config_panel.py::ProjectConfigPanel._create_project |
| memory/TypeInfoRegistry | in-memory registry mapping FieldDataTypeEnum values to SQLAlchemy, Python, and Faker metadata | fastapi_forge/type_info_registry.py:99 | entità | fastapi_forge/type_info_registry.py::BaseRegistry.register | fastapi_forge/schemas.py::ModelField.type_info |
| memory/EnumTypeInfoRegistry | in-memory registry of dynamic custom enum TypeInfo entries registered on CustomEnum instantiation | fastapi_forge/type_info_registry.py:96 | entità | fastapi_forge/schemas.py::CustomEnum.__init__, fastapi_forge/frontend/state.py::ProjectState.delete_enum, fastapi_forge/frontend/state.py::ProjectState.update_enum_name, fastapi_forge/frontend/panels/project_config_panel.py::ProjectConfigPanel._load_from_conn_string | fastapi_forge/schemas.py::ModelField.type_info |
| memory/RendererRegistry | in-memory class-level registry mapping RendererType enum keys to Jinja2 Renderer subclasses | fastapi_forge/render/registry.py:10 | entità | fastapi_forge/render/registry.py::RendererRegistry.register | fastapi_forge/render/__init__.py::create_jinja_render_manager |
| files/example-projects/game_zone.yaml | bundled YAML project specification loaded by --use-example | fastapi_forge/example-projects/game_zone.yaml:1 | filesystem |  | fastapi_forge/__main__.py::start, fastapi_forge/project_io/loader/yaml_loader.py::YamlProjectLoader._load_project_to_dict |
| files/yaml-config | user YAML project file loaded via --from-yaml or exported to <cwd>/<project_name>.yaml | fastapi_forge/project_io/loader/yaml_loader.py:21, fastapi_forge/project_io/exporter/yaml_exporter.py:21 | filesystem | fastapi_forge/project_io/exporter/yaml_exporter.py::YamlProjectExporter.export_project, fastapi_forge/project_io/io/writer.py::AsyncIOWriter.write_file | fastapi_forge/project_io/loader/yaml_loader.py::YamlProjectLoader._load_project_to_dict |
| files/cookiecutter-template | bundled Cookiecutter project template scaffold and cookiecutter.json | fastapi_forge/template/cookiecutter.json:1, fastapi_forge/core/build.py:51 | filesystem |  | fastapi_forge/core/cookiecutter_adapter/adapters.py::OverwriteCookiecutterAdapter.generate |
| files/generated-project | generated FastAPI project output tree at <cwd>/<project_name>/ including rendered artifacts, scaffold, .env, and uv.lock | fastapi_forge/project_io/artifact_builder/fastapi_builder.py:40, fastapi_forge/core/build.py:45 | filesystem | fastapi_forge/project_io/io/writer.py::AsyncIOWriter.write_file, fastapi_forge/project_io/io/writer.py::AsyncIOWriter.write_directory, fastapi_forge/core/cookiecutter_adapter/adapters.py::OverwriteCookiecutterAdapter.generate, fastapi_forge/template/hooks/post_gen_project.py::cleanup, fastapi_forge/template/hooks/post_gen_project.py::uv_init, fastapi_forge/template/hooks/post_gen_project.py::make_env, fastapi_forge/template/hooks/post_gen_project.py::lint | fastapi_forge/template/hooks/post_gen_project.py::_get_delete_flagged, fastapi_forge/frontend/panels/project_config_panel.py::ProjectConfigPanel._create_project |
| postgres/sample-schema | optional local Docker Compose PostgreSQL database initialized from init.sql (users, products, orders, order_items, reviews, categories, inventory_log) | docker-compose.yaml:2, init.sql:6 | database | docker-compose.yaml | fastapi_forge/project_io/database/postgres_inspector.py::PostgresInspector.fetch_enums, fastapi_forge/project_io/database/postgres_inspector.py::PostgresInspector.fetch_enum_columns, fastapi_forge/project_io/database/postgres_inspector.py::PostgresInspector.fetch_schema_tables |

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
|  | docker-compose.yaml:8, .github/workflows/cli_test.yaml:13 | POSTGRES_USER |  | PostgreSQL container username for local sample DB and CI service |  |
|  | docker-compose.yaml:7, .github/workflows/cli_test.yaml:12 | POSTGRES_PASSWORD |  | PostgreSQL container password set as literal in compose and CI (value not read) |  |
|  | docker-compose.yaml:9, .github/workflows/cli_test.yaml:14 | POSTGRES_DB |  | PostgreSQL container database name |  |
|  | .github/workflows/cli_test.yaml:37 | GAME_ZONE_PG_HOST |  | consumed by the generated game_zone FastAPI project during CI integration tests |  |
|  | .github/workflows/cli_test.yaml:38 | GAME_ZONE_PG_PORT |  | mapped Postgres service container port passed to the generated game_zone test suite |  |
|  | .github/workflows/cli_test.yaml:39 | GAME_ZONE_PG_USER |  | Postgres username passed to the generated game_zone test suite |  |
|  | .github/workflows/cli_test.yaml:40 | GAME_ZONE_PG_PASSWORD |  | Postgres password set as literal in CI for the generated game_zone test suite (value not read) |  |
|  | .github/workflows/cli_test.yaml:41 | GAME_ZONE_PG_DATABASE |  | Postgres database name passed to the generated game_zone test suite |  |
|  | .github/workflows/release.yaml:32 | TWINE_USERNAME |  | GitHub Actions secret used by twine upload during PyPI release |  |
|  | .github/workflows/release.yaml:33 | TWINE_PASSWORD |  | GitHub Actions secret used by twine upload during PyPI release |  |
| literal constant | fastapi_forge/frontend/main.py:44 | UI port range | fastapi_forge/frontend/main.py:41 |  | 8777..8999 |
| Cookiecutter cleanup manifest | fastapi_forge/template/{{cookiecutter.project_name}}/forge-config.yaml:4 | forge-config.yaml | fastapi_forge/template/hooks/post_gen_project.py:44 |  |  |
| Cookiecutter default context | fastapi_forge/template/cookiecutter.json:1 | cookiecutter.json | fastapi_forge/core/cookiecutter_adapter/adapters.py:18 |  |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | also_in | needs | in_daodan | before | port | port_in | runner | scope | configured_in | shell | note | surface | interactive | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | fastapi-forge |  |  | . | uv, sync, --all-extras, --dev | ci | dichiarato | .github/workflows/check.yaml:17 | uv sync --all-extras --dev | Installs fastapi-forge and its locked dependencies into the uv virtual environment. | .github/workflows/cli_test.yaml:31 | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml:1"}, {"name": "uv.lock", "at": "uv.lock:1"}], "tools": [{"name": "uv", "at": ".github/workflows/check.yaml:11"}, {"name": "python", "at": ".github/workflows/check.yaml:13"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | fastapi-forge |  |  | . | uv, run, -m, fastapi_forge, start, --use-example, --no-ui, --yes | ci | dichiarato | .github/workflows/cli_test.yaml:33 | uv run -m fastapi_forge start --use-example --no-ui --yes | Generates the bundled game_zone FastAPI project headlessly in ./game_zone before running its generated test suite. |  | `{"tools": [{"name": "uv", "at": ".github/workflows/cli_test.yaml:25"}, {"name": "python", "at": ".github/workflows/cli_test.yaml:27"}, {"name": "make", "at": "fastapi_forge/template/hooks/post_gen_project.py:17"}, {"name": "cp", "at": "fastapi_forge/template/hooks/post_gen_project.py:21"}], "files": [{"name": "fastapi_forge/example-projects/game_zone.yaml", "at": "fastapi_forge/__main__.py:127"}]}` | not measured | `[{"root": ".", "argv": ["uv", "sync", "--all-extras", "--dev"], "declared_in": ".github/workflows/cli_test.yaml:31"}]` |  |  |  |  |  |  |  |  |  |  |
| prepares | fastapi-forge |  |  | . | python, -m, pip, install, --upgrade, pip | ci | dichiarato | .github/workflows/release.yaml:24 | python -m pip install --upgrade pip | Upgrades pip in the release workflow before installing build tools. |  | `{"tools": [{"name": "python", "at": ".github/workflows/release.yaml:18"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | fastapi-forge |  |  | . | python, -m, pip, install, build, twine | ci | dichiarato | .github/workflows/release.yaml:25 | python -m pip install build twine | Installs Python build and twine tools for packaging and publishing. |  | `{"tools": [{"name": "python", "at": ".github/workflows/release.yaml:18"}]}` | not measured | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "--upgrade", "pip"], "declared_in": ".github/workflows/release.yaml:24"}]` |  |  |  |  |  |  |  |  |  |  |
| prepares | fastapi-forge |  |  | . | make, db | project | dichiarato | Makefile:38 | db: | Starts the optional local sample PostgreSQL container via Docker Compose for schema introspection testing. |  | `{"files": [{"name": "docker-compose.yaml", "at": "docker-compose.yaml:1"}, {"name": "init.sql", "at": "docker-compose.yaml:11"}], "tools": [{"name": "make", "at": "Makefile:38"}, {"name": "docker", "at": "Makefile:39"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | fastapi-forge |  | Makefile | . | docker, compose, up | project | dichiarato | Makefile:39 | docker compose up | The Makefile recipe line that brings up the local sample PostgreSQL container on port 5432. |  | `{"files": [{"name": "docker-compose.yaml", "at": "docker-compose.yaml:1"}, {"name": "init.sql", "at": "docker-compose.yaml:11"}], "env": [{"name": "POSTGRES_USER", "at": "docker-compose.yaml:8"}, {"name": "POSTGRES_PASSWORD", "at": "docker-compose.yaml:7"}, {"name": "POSTGRES_DB", "at": "docker-compose.yaml:9"}], "tools": [{"name": "docker", "at": "Makefile:39"}]}` | not measured |  | 5432 | docker-compose.yaml:13 |  |  |  |  |  |  |  |  |
| tests | fastapi-forge |  |  | . | uv, run, pytest, tests, -s, -v | ci | dichiarato | .github/workflows/check.yaml:23 | uv run pytest tests -s -v | Runs the pytest unit test suite in CI. |  | `{"tools": [{"name": "uv", "at": ".github/workflows/check.yaml:11"}, {"name": "python", "at": ".github/workflows/check.yaml:13"}]}` | not measured | `[{"root": ".", "argv": ["uv", "sync", "--all-extras", "--dev"], "declared_in": ".github/workflows/check.yaml:17"}]` |  |  | pytest | unit | pyproject.toml:119 |  |  |  |  |  |
| tests | fastapi-forge |  |  | . | make, test | project | dichiarato | Makefile:26 | test: | Runs the pytest unit test suite via the Makefile. |  | `{"tools": [{"name": "make", "at": "Makefile:26"}, {"name": "uv", "at": "Makefile:27"}]}` | not measured |  |  |  | pytest | unit | pyproject.toml:119 |  |  |  |  |  |
| tests | fastapi-forge |  | Makefile | . | uv, run, pytest, tests, -s, -v | project | dichiarato | Makefile:27 | uv run pytest tests -s -v | The Makefile recipe line that runs all unit tests under tests/. |  | `{"tools": [{"name": "uv", "at": "Makefile:27"}]}` | not measured |  |  |  | pytest | unit | pyproject.toml:119 |  |  |  |  |  |
| tests | fastapi-forge |  |  | . | make, test-filter | project | dichiarato | Makefile:30 | test-filter: | Runs unit tests matching a pytest -k expression via the Makefile (expects filter=<expr>). |  | `{"tools": [{"name": "make", "at": "Makefile:30"}, {"name": "uv", "at": "Makefile:31"}]}` | not measured |  |  |  | pytest | unit | pyproject.toml:119 |  |  |  |  |  |
| tests | fastapi-forge |  | Makefile | . | uv, run, pytest, tests, -v, -s, -k, $(filter) | project | dichiarato | Makefile:31 | uv run pytest tests -v -s -k $(filter) | Runs unit tests matching the Make filter variable. |  | `{"tools": [{"name": "uv", "at": "Makefile:31"}]}` | not measured |  |  |  | pytest | unit | pyproject.toml:119 | yes |  |  |  |  |
| tests | fastapi-forge |  |  | . | make, test-coverage | project | dichiarato | Makefile:34 | test-coverage: | Runs the pytest unit test suite with coverage reporting via the Makefile. |  | `{"tools": [{"name": "make", "at": "Makefile:34"}, {"name": "uv", "at": "Makefile:35"}]}` | not measured |  |  |  | pytest | unit | pyproject.toml:119 |  |  |  |  |  |
| tests | fastapi-forge |  | Makefile | . | uv, run, pytest, --cov=fastapi_forge, tests/ | project | dichiarato | Makefile:35 | uv run pytest --cov=fastapi_forge tests/ | Runs the unit test suite with pytest-cov coverage reporting. |  | `{"tools": [{"name": "uv", "at": "Makefile:35"}]}` | not measured |  |  |  | pytest | unit | pyproject.toml:119 |  |  |  |  |  |
| tests | fastapi-forge |  |  | game_zone | uv, run, pytest, ./tests, -v, -s | ci | dichiarato | .github/workflows/cli_test.yaml:42 | uv run pytest ./tests -v -s | Runs the generated game_zone project's pytest suite against a Postgres 17.4 service container. |  | `{"services": [{"name": "postgres", "at": ".github/workflows/cli_test.yaml:9"}], "env": [{"name": "GAME_ZONE_PG_HOST", "at": ".github/workflows/cli_test.yaml:37"}, {"name": "GAME_ZONE_PG_PORT", "at": ".github/workflows/cli_test.yaml:38"}, {"name": "GAME_ZONE_PG_USER", "at": ".github/workflows/cli_test.yaml:39"}, {"name": "GAME_ZONE_PG_PASSWORD", "at": ".github/workflows/cli_test.yaml:40"}, {"name": "GAME_ZONE_PG_DATABASE", "at": ".github/workflows/cli_test.yaml:41"}], "tools": [{"name": "uv", "at": ".github/workflows/cli_test.yaml:25"}, {"name": "python", "at": ".github/workflows/cli_test.yaml:27"}]}` | not measured | `[{"root": ".", "argv": ["uv", "sync", "--all-extras", "--dev"], "declared_in": ".github/workflows/cli_test.yaml:31"}, {"root": ".", "argv": ["uv", "run", "-m", "fastapi_forge", "start", "--use-example", "--no-ui", "--yes"], "declared_in": ".github/workflows/cli_test.yaml:33"}]` |  |  | pytest | integration |  |  | Executes with working-directory: ./game_zone (.github/workflows/cli_test.yaml:35) created by the preceding CLI generation step. |  |  |  |
| builds | fastapi-forge |  |  | . | python, -m, build | ci | dichiarato | .github/workflows/release.yaml:28 | python -m build | Builds source and wheel distributions of fastapi-forge into dist/ using setuptools and setuptools-scm. |  | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml:1"}], "tools": [{"name": "python", "at": ".github/workflows/release.yaml:18"}]}` | not measured | `[{"root": ".", "argv": ["python", "-m", "pip", "install", "--upgrade", "pip"], "declared_in": ".github/workflows/release.yaml:24"}, {"root": ".", "argv": ["python", "-m", "pip", "install", "build", "twine"], "declared_in": ".github/workflows/release.yaml:25"}]` |  |  |  |  |  |  |  |  |  |  |
| starts | fastapi-forge | Visual designer |  | . | make, start | project | dichiarato | Makefile:8 | start: | Starts the FastAPI Forge CLI and launches the NiceGUI visual designer in the browser via Makefile. |  | `{"tools": [{"name": "make", "at": "Makefile:8"}, {"name": "python", "at": "Makefile:9"}]}` | not measured |  | 8777 | fastapi_forge/frontend/main.py:44 |  |  |  |  | Prompts for interactive uv confirmation unless --yes is passed; binds the first open port in 8777..8999. | web | yes |  |
| starts | fastapi-forge | Visual designer | Makefile | . | python, -m, fastapi_forge, start | project | dichiarato | Makefile:9 | python -m fastapi_forge start | Starts the FastAPI Forge CLI and opens the NiceGUI visual designer. |  | `{"tools": [{"name": "python", "at": "Makefile:9"}]}` | not measured |  | 8777 | fastapi_forge/frontend/main.py:44 |  |  |  |  | Prompts to confirm uv is installed (fastapi_forge/__main__.py:27) and selects the first open port in 8777..8999. | web | yes |  |
| starts | fastapi-forge | Visual designer |  | . | make, start-example | project | dichiarato | Makefile:12 | start-example: | Starts the NiceGUI visual designer preloaded with the bundled game_zone example project via Makefile. |  | `{"tools": [{"name": "make", "at": "Makefile:12"}, {"name": "python", "at": "Makefile:13"}]}` | not measured |  | 8777 | fastapi_forge/frontend/main.py:44 |  |  |  |  |  | web | yes |  |
| starts | fastapi-forge | Visual designer | Makefile | . | python, -m, fastapi_forge, start, --use-example | project | dichiarato | Makefile:13 | python -m fastapi_forge start --use-example | The Makefile recipe line that opens the NiceGUI designer preloaded with game_zone.yaml. |  | `{"files": [{"name": "fastapi_forge/example-projects/game_zone.yaml", "at": "fastapi_forge/__main__.py:127"}], "tools": [{"name": "python", "at": "Makefile:13"}]}` | not measured |  | 8777 | fastapi_forge/frontend/main.py:44 |  |  |  |  |  | web | yes |  |
| starts | fastapi-forge | Visual designer |  | . | fastapi-forge, start | project | dichiarato | README.md:76 | fastapi-forge start | Starts the NiceGUI visual designer using the installed console script entry point. |  |  | not measured |  | 8777 | fastapi_forge/frontend/main.py:44 |  |  | pyproject.toml:30 |  | Prompts for uv confirmation unless --yes is passed; selects the first open port in 8777..8999. | web | yes | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | port | port_in | surface | before | rests_on | in_daodan | whole_system | note | needs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | fastapi-forge | Visual designer | . | uv, run, python, -m, fastapi_forge.frontend.main | proposal | proposto | Starts the NiceGUI designer directly in hot-reload mode with a sample reload ProjectSpec. | fastapi_forge/frontend/main.py defines a __main__ harness launching NiceGUI with reload=True and a sample ProjectSpec, though no Makefile target or workflow invokes it. | 8777 | fastapi_forge/frontend/main.py:44 | web | `[{"root": ".", "argv": ["uv", "sync", "--all-extras", "--dev"], "declared_in": ".github/workflows/check.yaml:17"}]` | fastapi_forge/frontend/main.py:67, fastapi_forge/frontend/main.py:94, pyproject.toml:13 | not measured |  |  |  |
| starts |  | Visual designer | . | uv, run, python, -m, fastapi_forge, start, --yes | proposal | proposto | Installs dependencies with uv and starts the NiceGUI visual designer without blocking on the CLI confirmation prompt. | No single declared command installs dependencies and launches the web UI non-interactively; running uv sync then uv run python -m fastapi_forge start --yes skips the interactive uv prompt and serves the designer on the first open port in 8777..8999. | 8777 | fastapi_forge/frontend/main.py:44 | web | `[{"root": ".", "argv": ["uv", "sync", "--all-extras", "--dev"], "declared_in": ".github/workflows/check.yaml:17"}]` | Makefile:9, fastapi_forge/__main__.py:82, fastapi_forge/frontend/main.py:44, .github/workflows/check.yaml:17 | not measured | yes | Start make db separately only if testing PostgreSQL schema introspection against the sample database. |  |
| debug | fastapi-forge | Visual designer | . | uv, run, python, -m, debugpy, --listen, 5678, -m, fastapi_forge, start, --yes | proposal | proposto | Starts FastAPI Forge under debugpy listening on port 5678. | No debug configuration is declared; debugpy is the standard Python debugger and runs cleanly with reload=False in fastapi_forge/frontend/main.py:50. | 8777 | fastapi_forge/frontend/main.py:44 | web | `[{"root": ".", "argv": ["uv", "sync", "--all-extras", "--dev"], "declared_in": ".github/workflows/check.yaml:17"}]` | Makefile:9, fastapi_forge/__main__.py:82, fastapi_forge/frontend/main.py:41, pyproject.toml:9 | not measured |  | debugpy is not declared in pyproject.toml and must be installed into the environment. | `{"tools": [{"name": "debugpy", "at": "pyproject.toml:9"}]}` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| POSTGRES_USER | PostgreSQL superuser name for the local sample database and CI test service container. | no |  | prepares, tests | docker-compose.yaml:8, .github/workflows/cli_test.yaml:13 | no |  | `[{"where": "compose", "at": "docker-compose.yaml:8", "how": "literal"}, {"where": "ci", "at": ".github/workflows/cli_test.yaml:13", "how": "literal"}]` |
| POSTGRES_PASSWORD | PostgreSQL password for the local sample database and CI test service container. | yes |  | prepares, tests | docker-compose.yaml:7, .github/workflows/cli_test.yaml:12 | yes |  | `[{"where": "compose", "at": "docker-compose.yaml:7", "how": "literal"}, {"where": "ci", "at": ".github/workflows/cli_test.yaml:12", "how": "literal"}]` |
| POSTGRES_DB | Initial PostgreSQL database name for the local sample database and CI test service container. | no |  | prepares, tests | docker-compose.yaml:9, .github/workflows/cli_test.yaml:14 | no |  | `[{"where": "compose", "at": "docker-compose.yaml:9", "how": "literal"}, {"where": "ci", "at": ".github/workflows/cli_test.yaml:14", "how": "literal"}]` |
| GAME_ZONE_PG_HOST | PostgreSQL hostname passed to the generated game_zone project test suite in CI (defaults to localhost in DBSettings). | no |  | tests | fastapi_forge/template/{{cookiecutter.project_name}}/{{cookiecutter.project_name}}/settings.py:23, .github/workflows/cli_test.yaml:37 | no | fastapi_forge/template/{{cookiecutter.project_name}}/{{cookiecutter.project_name}}/settings.py:23 | `[{"where": "ci", "at": ".github/workflows/cli_test.yaml:37", "how": "literal"}]` |
| GAME_ZONE_PG_PORT | Mapped PostgreSQL port passed to the generated game_zone project test suite in CI (defaults to 5432 in DBSettings). | no |  | tests | fastapi_forge/template/{{cookiecutter.project_name}}/{{cookiecutter.project_name}}/settings.py:24, .github/workflows/cli_test.yaml:38 | no | fastapi_forge/template/{{cookiecutter.project_name}}/{{cookiecutter.project_name}}/settings.py:24 | `[{"where": "ci", "at": ".github/workflows/cli_test.yaml:38", "how": "variable"}]` |
| GAME_ZONE_PG_USER | PostgreSQL username passed to the generated game_zone project test suite in CI (defaults to postgres in DBSettings). | no |  | tests | fastapi_forge/template/{{cookiecutter.project_name}}/{{cookiecutter.project_name}}/settings.py:25, .github/workflows/cli_test.yaml:39 | no | fastapi_forge/template/{{cookiecutter.project_name}}/{{cookiecutter.project_name}}/settings.py:25 | `[{"where": "ci", "at": ".github/workflows/cli_test.yaml:39", "how": "literal"}]` |
| GAME_ZONE_PG_PASSWORD | PostgreSQL password passed to the generated game_zone project test suite in CI (has a literal default in template DBSettings). | yes |  | tests | fastapi_forge/template/{{cookiecutter.project_name}}/{{cookiecutter.project_name}}/settings.py:26, .github/workflows/cli_test.yaml:40 | no | fastapi_forge/template/{{cookiecutter.project_name}}/{{cookiecutter.project_name}}/settings.py:26 | `[{"where": "ci", "at": ".github/workflows/cli_test.yaml:40", "how": "literal"}]` |
| GAME_ZONE_PG_DATABASE | PostgreSQL database name passed to the generated game_zone project test suite in CI (defaults to postgres in DBSettings and test in template pytest-env). | no |  | tests | fastapi_forge/template/{{cookiecutter.project_name}}/{{cookiecutter.project_name}}/settings.py:27, .github/workflows/cli_test.yaml:41 | no | fastapi_forge/template/{{cookiecutter.project_name}}/{{cookiecutter.project_name}}/settings.py:27 | `[{"where": "ci", "at": ".github/workflows/cli_test.yaml:41", "how": "literal"}]` |
| TWINE_USERNAME | PyPI username secret used by twine when publishing releases. | yes |  | release | .github/workflows/release.yaml:32 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:32", "how": "secret"}]` |
| TWINE_PASSWORD | PyPI token or password secret used by twine when publishing releases. | yes |  | release | .github/workflows/release.yaml:33 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yaml:33", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| README.md, LICENSE, and .gitignore at the repository root | documentation and git metadata owned only by the root FastAPI Forge node |
| fastapi_forge/template/{{cookiecutter.project_name}}/ internal routes, models, JWT auth, Redis, RabbitMQ, Taskiq, Prometheus, and Logfire files | Cookiecutter template payload emitted into generated user projects, not runtime services or endpoints of fastapi-forge itself |
| NiceGUI internal HTTP and Socket.IO endpoints (/_nicegui/, /_nicegui_ws/) | registered internally by NiceGUI when ui.run() starts rather than declared in project source |
| Direct frontend reload entry point (fastapi_forge/frontend/main.py:67-94) | standalone development reload harness not wired to any CLI command, Makefile target, or workflow |
| Disabled UI checkboxes for MySQL, Celery, and S3 in Project configuration panel | placeholders marked Coming soon! with set_enabled(False) and no backend generator logic |
| fastapi_forge/project_io/__init__.py helper functions load_from_yaml and load_from_database | exported convenience wrappers with no callers inside the repository |

### Of the graph

| what | class |
| --- | --- |
| fastapi_forge/template/{{cookiecutter.project_name}}/ holds a full FastAPI/SQLAlchemy/Alembic/Redis/RabbitMQ/Taskiq/Prometheus/Logfire/JWT scaffold with its own pyproject.toml, Dockerfile, Makefile, docker-compose.yaml, and .github/workflows/check.yaml: these are Cookiecutter template outputs, not runtime routes, modules, dependencies, or services of fastapi-forge | template_payload |
| NiceGUI mounts the designer on the auto-index route GET / and drives all UI actions over its internal Socket.IO/WebSocket transport rather than explicit HTTP API routes, so top-level routes has no internal HTTP callers | framework_callback |
| fastapi_forge/frontend/main.py:44 picks the first free port in 8777..8999 dynamically via native.find_open_port(8777, 8999) | dynamic_port |
| pydantic, jinja2, pyyaml (imported as yaml), and aiofiles are imported directly in fastapi_forge source code without being listed in pyproject.toml dependencies (only transitively locked in uv.lock) | transitive_import |
| post_gen_project.py:12-21 shells out to uv lock, cp .env.example .env, and make lint inside the generated project directory; cp and make assume a POSIX environment and uv lock requires network access to PyPI | subprocess_call |
| fastapi_forge/project_io/__init__.py::load_from_yaml and load_from_database have no callers inside the repository | no_caller_in_repository |
| Makefile:17 invokes python -m fastapi_forge version, whereas fastapi_forge/__main__.py:44 exposes --version via @click.version_option and defines no version subcommand | note |
| pyproject.toml:120 lists testpaths = ["tests", "integration"], but no integration/ directory exists in the checkout | note |
| init.sql:122 creates an index on categories(parent_category_id), a column absent from CREATE TABLE categories (init.sql:84-94), and docker-compose.yaml:16 runs pg_isready -U postgres while POSTGRES_USER is forge | note |
| PostgreSQL schema introspection and CI end-to-end generation tests require a running PostgreSQL server | needs_live_service |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| fastapi-forge | the NiceGUI visual designer has no browser or UI tests | tests/ only exercises schemas, Jinja2 test rendering, string utils, and type registries, and cli_test.yaml runs with --no-ui | no_ui_tests |
| fastapi-forge | the application has no authentication or login screen | fastapi-forge runs locally without accounts; JWT authentication exists only as an optional template feature for generated projects | no_login |
| fastapi-forge | POSTGRES_PASSWORD is written as a literal in docker-compose.yaml:7 | compose configuration for the local sample database hardcodes a password literal; its value was not read | secret_in_source |
| fastapi-forge | POSTGRES_PASSWORD and GAME_ZONE_PG_PASSWORD are written as literals in .github/workflows/cli_test.yaml:12 and .github/workflows/cli_test.yaml:40 | CI workflow hardcodes test database password literals; their values were not read | secret_in_source |
| fastapi-forge | Template DBSettings.password default in fastapi_forge/template/{{cookiecutter.project_name}}/{{cookiecutter.project_name}}/settings.py:26 is written as a literal | Cookiecutter template settings class hardcodes a default PostgreSQL password for generated projects such as game_zone; its value was not read | secret_in_source |
| fastapi-forge | Makefile declares help (Makefile:4), version (Makefile:16, invoking python -m fastapi_forge version), and lint (Makefile:20: uv run ruff format, uv run ruff check . --fix --unsafe-fixes, uv run mypy fastapi_forge); check.yaml:19,21 run uv run ruff check . and uv run mypy fastapi_forge; release.yaml:34 runs python -m twine upload dist/* | help, version check, formatting, linting, static type checking, and release upload are outside the five command kinds | other_kind |
| fastapi-forge | exact runtime port of the NiceGUI visual designer | fastapi_forge/frontend/main.py:44 calls native.find_open_port(8777, 8999), which uses 8777 when free or falls back to the next open port up to 8999 | not_established |
| fastapi-forge | Makefile:17 target version runs python -m fastapi_forge version | fastapi_forge/__main__.py:44 registers --version via @click.version_option and defines no version subcommand | not_established |
| fastapi-forge | post-generation hook execution requirements on non-POSIX hosts or offline environments | fastapi_forge/template/hooks/post_gen_project.py shells out to uv lock (PyPI network access), cp .env.example .env (POSIX cp), and make lint inside every generated project | not_established |
| fastapi-forge | missing integration test directory configured in pyproject.toml:120 | [tool.pytest] sets testpaths = ["tests", "integration"], but only tests/ exists in the repository | not_established |
