# Planner cards

[← Service registry](service-registry.md) · [L4 · Tools and catalogs](../README.md#tools-and-catalogs)

A planner card is a short text on how one technology is built, tested or started. The experimental planner
gives a module the cards of its technologies as `GUIDANCE` lines (`module_commands._skills`). Cards are on by
default, with the startup skills and the method (the owner's rule, 2026-12-18: all the planner's guidance is on by
default; `skills=off`, `repository` or `method` leaves them out). None is measured yet: the
[benchmark's rule](../../benchmarks/module-runtime/README.md#operational-context-and-skills) measures each one and
removes a card that fails it, and the [plan](../plans/avvio-guidato-dal-modello.md) holds the state of that work.

## What a card is

- **Where it lives.** In `PLANNING` of the technology's expert in `daodan/core/preparation/`, with the official
  pages it comes from in the comment above it.
- **Entry conditions.** The technology has an expert, so Kiri can prepare what the card talks about. Its key is a
  Stack Analyzer technology ID or, for an expert Stack Analyzer does not recognize, the program its commands start
  with: the planner matches both against the module. No card uses a program today, and one that does needs a Stack
  Analyzer rule for the program first, so that its entry links it (`test_every_planner_card_is_linked_from_its_entry`).
- **Content.** Only what no project file states: the order of steps, a default port or address, what a command
  needs before it works, a typical failure with its cause. Never a fact Daodan already reads with the official
  tool, a version condition, or a flag the project does not show.
- **Source.** Every fact is stated by a cited official page that was read on the check date.
- **Size.** With its prefix a card fits one sixth of the guidance budget, so six fit in a module.
- **Version differences.** A difference between releases is a `VERSION_RULES` row of the expert, under the
  root rule for experts. A card keeps to what holds for every release in use.

`tests/test_planner_context.py` checks the key, the uniqueness and the size.

The [service registry](service-registry.md#fields-daodans-code-decides) links each card: the technology's entry
holds `card`, the file of the expert whose `PLANNING` has it, from `daodan/core/` (`preparation/node.py`). Every card
has an entry: since `1.27.6-daodan.19` Stack Analyzer also recognizes the seven programs that key a card (`make`,
`meson`, `bazel`, `just`, `task`, `tox`, `mise`). `tests/test_codebase_map_service_registry.py` checks that the
links match the cards.

## Maintaining the cards

Use the local `planner-cards` agent in Codex or Claude. Its [shared brief](../../.claude/agents/planner-cards.md)
covers a manual review too.

- **When.** When a tool a card names publishes a major or minor release, when Daodan changes that tool's pin,
  and in any case once a month with the other registers.
- **Revision.** A card starts at 1. The number rises by one whenever its text changes. A recheck that confirms
  the text changes only the release and the date.
- **Release.** Daodan's pin where the expert has one, otherwise the tool's newest release on the check date.
- **Measurements.** A benchmark result belongs to the revision it ran with. After a revision the card is
  unmeasured again.

## Register

| Card | Expert | Revision | Official pages | Release at check | Checked |
|---|---|---:|---|---|---|
| `ant` | `ant.py` | 1 | [1](https://ant.apache.org/manual/running.html) | 1.10.18, pin | 2026-12-18 |
| `clojure` | `clojure.py` | 1 | [1](https://clojure.org/reference/clojure_cli) | 1.12.8.1686, pin | 2026-12-18 |
| `cmake` | `cmake.py` | 1 | [1](https://cmake.org/cmake/help/latest/manual/ctest.1.html) · [2](https://cmake.org/cmake/help/latest/module/CTest.html) | 3.28.3, pin | 2026-12-18 |
| `dotnet` | `dotnet.py` | 1 | [1](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-run) | 10.0.404, pin | 2026-12-18 |
| `aspnetcore` | `dotnet.py` | 1 | [1](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/servers/kestrel/endpoints) | 10.0, with the SDK pin | 2026-12-18 |
| `golang` | `go.py` | 1 | [1](https://pkg.go.dev/cmd/go#hdr-Compile_packages_and_dependencies) | 1.27.3, pin | 2026-12-18 |
| `maven` | `jvm.py` | 1 | [1](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html) · [2](https://maven.apache.org/surefire/maven-failsafe-plugin/) | 3.10.0, pin | 2026-12-18 |
| `gradle` | `jvm.py` | 1 | [1](https://docs.gradle.org/current/userguide/gradle_wrapper.html) · [2](https://docs.gradle.org/current/userguide/application_plugin.html) | 9.9.1, pin | 2026-12-18 |
| `spring-boot` | `jvm.py` | 1 | [1](https://docs.spring.io/spring-boot/maven-plugin/run.html) | 4.2.1 | 2026-12-18 |
| `quarkus` | `jvm.py` | 1 | [1](https://quarkus.io/guides/maven-tooling) · [2](https://quarkus.io/guides/dev-services) | 4.0.2 | 2026-12-18 |
| `playwright` | `node.py` | 1 | [1](https://playwright.dev/docs/test-webserver) · [2](https://playwright.dev/docs/ci) | 1.66.1 | not rechecked |
| `pnpm` | `node.py` | 1 | [1](https://pnpm.io/cli/run) · [2](https://pnpm.io/settings) | 12.30.1 | not rechecked |
| `angular` | `node.py` | 1 | [1](https://angular.dev/guide/testing) · [2](https://angular.dev/cli/test) | 22.3.2 (CLI) | not rechecked |
| `npm` | `node.py` | 1 | [1](https://docs.npmjs.com/cli/commands/npm-ci) | 12.2.3 | 2026-12-18 |
| `yarn` | `node.py` | 1 | [1](https://yarnpkg.com/cli/install) | 4.19.0 | 2026-12-18 |
| `bunsh` | `node.py` | 1 | [1](https://bun.sh/docs/cli/install) · [2](https://bun.sh/docs/cli/test) | 1.4.5 | 2026-12-18 |
| `nextjs` | `node.py` | 1 | [1](https://nextjs.org/docs/app/api-reference/cli/next) · [2](https://nextjs.org/docs/app/api-reference/config/next-config-js/output) | 16.5.3 | 2026-12-18 |
| `nuxtjs` | `node.py` | 1 | [1](https://nuxt.com/docs/api/commands/dev) · [2](https://nuxt.com/docs/getting-started/deployment) | 4.7.1 | 2026-12-18 |
| `sveltekit` | `node.py` | 1 | [1](https://svelte.dev/docs/kit/adapter-node) | 3.5.3 | 2026-12-18 |
| `astro` | `node.py` | 1 | [1](https://docs.astro.build/en/reference/cli-reference/) | 7.5.2 | 2026-12-18 |
| `nestjs` | `node.py` | 1 | [1](https://docs.nestjs.com/cli/scripts) | 12.0.15 (CLI) | 2026-12-18 |
| `electron` | `node.py` | 1 | [1](https://www.electronjs.org/docs/latest/tutorial/testing-on-headless-ci) · [2](https://www.electronjs.org/docs/latest/tutorial/sandbox) | 45.8.2 | 2026-12-18 |
| `vite` | `node.py` | 1 | [1](https://vite.dev/config/server-options) · [2](https://vite.dev/guide/cli) | 8.4.4 | 2026-12-18 |
| `vitest` | `node.py` | 1 | [1](https://vitest.dev/guide/cli) | 5.1.2 | 2026-12-18 |
| `jest` | `node.py` | 1 | [1](https://jestjs.io/docs/cli) | 30.5.2 | 2026-12-18 |
| `cypressci` | `node.py` | 1 | [1](https://docs.cypress.io/app/continuous-integration/overview) | 16.6.0 | 2026-12-18 |
| `turborepo` | `node.py` | 1 | [1](https://turborepo.dev/docs/reference/run) · [2](https://turborepo.dev/docs/reference/configuration) | 2.11.17 | 2026-12-18 |
| `nxjs` | `node.py` | 1 | [1](https://nx.dev/docs/reference/nx-commands) | 24.1.1 | 2026-12-18 |
| `storybook` | `node.py` | 1 | [1](https://storybook.js.org/docs/api/cli-options) | 11.0.7 | 2026-12-18 |
| `uv` | `python.py` | 1 | [1](https://docs.astral.sh/uv/concepts/projects/sync/) | 0.11.28, pin | not rechecked |
| `pytest` | `python.py` | 1 | [1](https://docs.pytest.org/en/stable/reference/exit-codes.html) | 9.2.0 | not rechecked |
| `django` | `python.py` | 1 | [1](https://docs.djangoproject.com/en/stable/topics/testing/overview/) | 6.1.4 | not rechecked |
| `pip` | `python.py` | 1 | [1](https://pip.pypa.io/en/stable/cli/pip_install/) | 26.3.1 | 2026-12-18 |
| `poetry` | `python.py` | 1 | [1](https://python-poetry.org/docs/cli/#install) | 2.5.0, pin | 2026-12-18 |
| `flask` | `python.py` | 1 | [1](https://flask.palletsprojects.com/en/stable/cli/) | 3.1.3 | 2026-12-18 |
| `fastapi` | `python.py` | 1 | [1](https://fastapi.tiangolo.com/fastapi-cli/) | 0.168.3 | 2026-12-18 |
| `streamlit` | `python.py` | 1 | [1](https://docs.streamlit.io/develop/api-reference/configuration/config.toml) | 1.68.0 | 2026-12-18 |
| `gunicorn` | `python.py` | 1 | [1](https://gunicorn.org/reference/settings/) | 27.0.1 | 2026-12-18 |
| `celery` | `python.py` | 1 | [1](https://docs.celeryq.dev/en/stable/userguide/workers.html) | 5.7.0 | 2026-12-18 |
| `alembic` | `python.py` | 1 | [1](https://alembic.sqlalchemy.org/en/latest/tutorial.html) | 1.20.1 | 2026-12-18 |
| `gradio` | `python.py` | 1 | [1](https://www.gradio.app/docs/gradio/blocks#launch) | 6.34.0 | 2026-12-18 |
| `cargo` | `rust.py` | 1 | [1](https://doc.rust-lang.org/cargo/commands/cargo-run.html) | 1.99.1, pin | not rechecked |
| `tauri` | `rust.py` | 1 | [1](https://tauri.app/start/prerequisites/) · [2](https://tauri.app/reference/config/) | 2.13.1 (CLI) | 2026-12-18 |
| `sbt` | `sbt.py` | 1 | [1](https://www.scala-sbt.org/1.x/docs/Running.html) · [2](https://www.scala-sbt.org/1.x/docs/Multi-Project.html) | 1.13.1, pin | 2026-12-18 |
| `zig` | `zig.py` | 1 | [1](https://ziglang.org/learn/build-system/) | 0.16.0, pin | 2026-12-18 |
| `make` | `make.py` | 1 | [1](https://www.gnu.org/software/make/manual/make.html) | 4.4.1, manual of the release | 2026-12-18 |
| `meson` | `meson.py` | 1 | [1](https://mesonbuild.com/Running-Meson.html) · [2](https://mesonbuild.com/Unit-tests.html) | 1.12.1, pin | 2026-12-18 |
| `bazel` | `bazel.py` | 2 | [1](https://bazel.build/run/build) · [2](https://bazel.build/docs/user-manual) · [3](https://bazel.build/external/overview) | 9.3.1, pin (docs at the 9.3.1 tag) | 2026-12-18 |
| `just` | `just.py` | 2 | [1](https://github.com/casey/just/blob/1.59.0/README.md) | 1.59.0, pin | 2026-12-18 |
| `task` | `task.py` | 1 | [1](https://taskfile.dev/docs/reference/cli) · [2](https://taskfile.dev/docs/getting-started) | 3.55.0, pin | 2026-12-18 |
| `tox` | `tox.py` | 1 | [1](https://tox.wiki/en/latest/reference/cli.html) · [2](https://tox.wiki/en/latest/reference/config.html) | 4.67.21, pin | 2026-12-18 |
| `mise` | `mise.py` | 1 | [1](https://mise.jdx.dev/tasks/) · [2](https://mise.jdx.dev/tasks/running-tasks.html) · [3](https://mise.jdx.dev/tasks/task-configuration.html) | 2026.11.8, pin | 2026-12-18 |
| `pyside` | `display.py` | 2 | [1](https://doc.qt.io/qt-6/linux-requirements.html) · [2](https://doc.qt.io/qt-6/qguiapplication.html) · [3](https://doc.qt.io/qt-6/qtest-overview.html) | Qt 6.12 documentation | 2026-12-18 |
| `pyqt` | `display.py` | 2 | [1](https://doc.qt.io/qt-6/linux-requirements.html) · [2](https://doc.qt.io/qt-6/qguiapplication.html) · [3](https://doc.qt.io/qt-6/qtest-overview.html) | Qt 6.12 documentation | 2026-12-18 |
| `tkinter` | `display.py` | 2 | [1](https://docs.python.org/3/library/tkinter.html) · [2](https://docs.python.org/3/using/configure.html) | Python 3.15.3 documentation | 2026-12-18 |
| `android` | `jvm.py` | 2 | [1](https://developer.android.com/studio/test/command-line) · [2](https://developer.android.com/training/testing/instrumented-tests) · [3](https://developer.android.com/build/building-cmdline) · [4](https://developer.android.com/tools/sdkmanager) | current documentation | 2026-12-18 |

The seven cards marked «not rechecked» predate the register. Their release is the newest on 18 December 2026,
recorded for the next check, and their text has not been compared with it.

Revision 2 of six cards comes from a second reading on 18 December 2026, sentence by sentence against the
pages. A sentence no page stated was rewritten or given the page that states it.

- `bazel`: `//...` covers the rule targets of the main repository, without those tagged `manual`. The module
  page now backs `MODULE.bazel`.
- `just`: the `[default]` recipe and `default-list` come first. The dotenv settings belong to the justfile, not to a
  recipe. The README is read at the pinned tag.
- `pyside` and `pyqt`: no longer say that every Qt window needs a display; `offscreen` is cited from Qt Test.
- `tkinter`: the X server, the build with Tcl/Tk and the end of `mainloop()` as the pages say them.
- `android`: the pages for instrumented tests and the debug APK are cited.

`mise` keeps its text at revision 1 and cites the page that defines a task's `dir`, `env` and `tools`.

## Retired

None.

## Left out

| Technology | Why |
|---|---|
| Ruby and Rails, PHP and Laravel, Elixir and Phoenix, Dart and Flutter, Swift, Deno | Stack Analyzer recognizes them. Daodan has no expert that prepares them. |
| Autotools | The expert already generates and runs `configure`. |
| Other desktop toolkits (wxPython, Kivy, GTK, JavaFX) | The display expert prepares them. No card is written yet. |
| Micronaut | Its documentation could not be read on 18 December 2026. |

Ready sources: the planner already adapts two published startup skills, which guide every technology at once
([sources](../../daodan/core/delegated_tasks/NOTICE.txt), [what Daodan reuses](upstream-repositories.md)). A card
adds only what is specific to one technology. No published skill was found that states that per technology
from official documentation. That search, on 18 December 2026, read search results without opening repositories.
