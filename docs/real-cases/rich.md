# Rich (`rich`)

Written by `python tests/references/case_pages.py` from the references in `examples/rich/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/Textualize/rich |
| commit | 3a109ccdffe5b2d0e30684a304fbd388e99ce57b |
| licence | MIT |
| why | Flat-layout pure-Python terminal rendering library built with uv_build (module-root ""), with a python -m rich demo, generated Unicode width and emoji tables, a large pytest suite run by an OS and Python matrix in CI, Sphinx docs on Read the Docs, asv benchmarks and runnable examples, proving that a library with nothing to start is still mapped with its parts, demos and devops flows. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 43 |
| flows | 24 |
| flow steps | 86 |
| modules | 1 |
| entry points | 144 |
| routes joined to callers | 0 |
| external calls | 14 |
| stores | 4 |
| declared commands | 23 |
| proposed commands | 2 |
| environment variables | 23 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Rich | altro |  |  |  | Python library that renders styled text, tables, progress displays, syntax, markdown, tracebacks and logs to terminals and Jupyter, with its demos, examples, tests, documentation, benchmarks and repository automation. | rich, tests, docs, examples, tools, benchmarks, .github, pyproject.toml, uv.lock | `[{"at": "pyproject.toml:2", "has": "name = \"rich\""}, {"at": "pyproject.toml:4", "has": "Render rich text"}]` |  |  |  |  |  |
| Rich library | funzionalità |  | Rich |  | The importable package rich, built by uv_build from the project root (module-root ""), that programs import to write rich output. | rich | `[{"at": "pyproject.toml:53", "has": "module-root = \"\""}, {"at": "rich/__init__.py:53", "has": "def print("}]` |  |  |  |  |  |
| Demo CLI | applicazione |  | Rich | Terminal | The runnable demos of the package: python -m rich prints a test card, python -m rich.diagnose prints a report of the console and its environment. | rich/__main__.py, rich/diagnose.py | `[{"at": "rich/__main__.py:209", "has": "if __name__ == \"__main__\":"}, {"at": "README.md:57", "has": "python -m rich"}, {"at": "rich/diagnose.py:10", "has": "def report()"}]` |  |  |  |  |  |
| Examples | applicazione |  | Rich | Terminal | Thirty-six standalone scripts that demonstrate Rich features, run one at a time with python example.py. | examples | `[{"at": "examples/README.md:3", "has": "python example.py"}]` |  |  |  |  |  |
| Test suite | altro |  | Rich |  | The pytest suite of 63 test modules over the package, with coverage settings. | tests, .coveragerc | `[{"at": "pyproject.toml:71", "has": "testpaths = [\"tests\"]"}, {"at": ".coveragerc:1", "has": "[run]"}]` |  |  |  |  |  |
| Documentation | altro |  | Rich | Read The Docs | Sphinx sources of the user guide and API reference, built on Read the Docs, plus the README and contributing guide. | docs, .readthedocs.yml, README.md, CONTRIBUTING.md | `[{"at": ".readthedocs.yml:9", "has": "configuration: docs/source/conf.py"}, {"at": "docs/source/conf.py:41", "has": "sphinx.ext.autodoc"}]` |  |  |  |  |  |
| Benchmarks | altro |  | Rich |  | Airspeed Velocity (asv) benchmark suites over text, rendering, pretty printing, syntax and tables, with the list of tags to benchmark. | benchmarks/benchmarks.py, benchmarks/snippets.py, benchmarks/__init__.py, benchmarks/README.md, asv.conf.json, asvhashfile | `[{"at": "benchmarks/benchmarks.py:14", "has": "class TextSuite"}, {"at": "asv.conf.json:3", "has": "\"project\": \"rich\""}]` |  |  |  |  |  |
| Benchmark results | filesystem |  | Benchmarks |  | The asv result files of past benchmark runs, committed per machine and commit. | benchmarks/results | `[{"at": "asv.conf.json:22", "has": "\"results_dir\": \"./benchmarks/results\""}]` |  |  |  |  |  |
| Development tools | altro |  | Rich |  | Maintainer scripts that regenerate the Unicode width tables and the emoji table, and profile or stress pretty printing. | tools | `[{"at": "tools/README.md:3", "has": "scripts used in the development of Rich"}, {"at": "tools/make_width_tables.py:11", "has": "list_versions()"}]` |  |  |  |  |  |
| Packaging | altro |  | Rich |  | Project manifest, lockfile, Makefile targets, tox environments, pre-commit hooks and the pinned Python version. | pyproject.toml, uv.lock, Makefile, make.bat, tox.ini, .python-version, .pre-commit-config.yaml | `[{"at": "pyproject.toml:50", "has": "build-backend = \"uv_build\""}, {"at": "Makefile:2", "has": "uv run pytest"}]` |  |  |  |  |  |
| Repository automation | altro |  | Rich |  | GitHub workflows, Dependabot settings, issue templates and the FAQ sources that the issue workflows read. | .github, faq.yml, questions, .faq | `[{"at": ".github/workflows/pythonpackage.yml:1", "has": "name: Test Rich module"}, {"at": "faq.yml:5", "has": "questions_path: \"./questions\""}]` |  |  |  |  |  |
| Console | servizio o API |  | Rich library |  | The Console class and its core: options, segments, styles, colors, themes, control codes, measurement, the pager and the global console behind rich.print. | rich/console.py, rich/__init__.py, rich/segment.py, rich/style.py, rich/color.py, rich/color_triplet.py, rich/control.py, rich/theme.py, rich/themes.py, rich/default_styles.py, rich/measure.py, rich/protocol.py, rich/abc.py, rich/pager.py, rich/region.py, rich/palette.py, rich/_palettes.py, rich/_null_file.py, rich/_fileno.py, rich/errors.py, rich/_pick.py, rich/_loop.py, rich/_ratio.py, rich/_stack.py, rich/_wrap.py, rich/filesize.py, rich/py.typed | `[{"at": "rich/console.py:575", "has": "class Console:"}, {"at": "rich/console.py:1646", "has": "def print("}]` |  |  |  |  |  |
| Text and markup | funzionalità |  | Rich library |  | Styled Text, the console markup language, highlighters, emoji codes and the ANSI decoder. | rich/text.py, rich/markup.py, rich/highlighter.py, rich/emoji.py, rich/_emoji_codes.py, rich/_emoji_replace.py, rich/ansi.py, rich/containers.py | `[{"at": "rich/text.py:106", "has": "class Text("}, {"at": "rich/markup.py:106", "has": "def render("}]` |  |  |  |  |  |
| Renderables | funzionalità |  | Rich library |  | Layout renderables: tables, panels, trees, columns, layouts, padding, alignment, rules, boxes, bars, markdown, syntax and JSON. | rich/table.py, rich/panel.py, rich/tree.py, rich/columns.py, rich/layout.py, rich/padding.py, rich/align.py, rich/rule.py, rich/box.py, rich/bar.py, rich/constrain.py, rich/styled.py, rich/markdown.py, rich/syntax.py, rich/json.py | `[{"at": "rich/table.py:143", "has": "class Table("}, {"at": "rich/table.py:465", "has": "def __rich_console__("}]` |  |  |  |  |  |
| Live display and progress | funzionalità |  | Rich library |  | Live updating displays, progress bars and tracking, spinners, status and full-screen output, refreshed by a background thread. | rich/live.py, rich/live_render.py, rich/progress.py, rich/progress_bar.py, rich/spinner.py, rich/_spinners.py, rich/status.py, rich/screen.py, rich/file_proxy.py, rich/_timer.py | `[{"at": "rich/live.py:22", "has": "class _RefreshThread(Thread):"}, {"at": "rich/progress.py:97", "has": "def track("}]` |  |  |  |  |  |
| Pretty printing and inspect | funzionalità |  | Rich library |  | Pretty printing of Python objects, the REPL display hook, rich repr support, inspect and the IPython extension. | rich/pretty.py, rich/repr.py, rich/_inspect.py, rich/scope.py, rich/_extension.py | `[{"at": "rich/pretty.py:155", "has": "def install("}, {"at": "rich/_extension.py:4", "has": "def load_ipython_extension"}]` |  |  |  |  |  |
| Tracebacks | funzionalità |  | Rich library |  | Rendering of exception tracebacks with highlighted source and locals, installable as the exception hook. | rich/traceback.py | `[{"at": "rich/traceback.py:72", "has": "def install("}, {"at": "rich/traceback.py:205", "has": "sys.excepthook = excepthook"}]` |  |  |  |  |  |
| Logging handler | funzionalità |  | Rich library |  | RichHandler, a logging handler that renders log records with time, level, path and highlighted message. | rich/logging.py, rich/_log_render.py | `[{"at": "rich/logging.py:24", "has": "class RichHandler(Handler):"}]` |  |  |  |  |  |
| Prompts | funzionalità |  | Rich library |  | Prompt, IntPrompt, FloatPrompt and Confirm, which ask the user for validated input. | rich/prompt.py | `[{"at": "rich/prompt.py:30", "has": "class PromptBase"}, {"at": "rich/prompt.py:209", "has": "console.input("}]` |  |  |  |  |  |
| Export | funzionalità |  | Rich library |  | HTML and SVG templates and terminal color themes used to export recorded console output. | rich/_export_format.py, rich/terminal_theme.py | `[{"at": "rich/_export_format.py:20", "has": "CONSOLE_SVG_FORMAT"}, {"at": "rich/terminal_theme.py:7", "has": "class TerminalTheme"}]` |  |  |  |  |  |
| Jupyter integration | funzionalità |  | Rich library |  | Rendering of console output as HTML for Jupyter and IPython display. | rich/jupyter.py | `[{"at": "rich/jupyter.py:84", "has": "def display("}, {"at": "rich/jupyter.py:91", "has": "ipython_display("}]` |  |  |  |  |  |
| Windows console support | funzionalità |  | Rich library |  | Detection of Windows console features and the legacy renderer that styles text through the Win32 console API. | rich/_windows.py, rich/_win32_console.py, rich/_windows_renderer.py | `[{"at": "rich/_windows_renderer.py:7", "has": "def legacy_windows_render"}, {"at": "rich/_win32_console.py:331", "has": "class LegacyWindowsTerm"}]` |  |  |  |  |  |
| Cell width tables | funzionalità |  | Rich library |  | Terminal cell width of characters, with generated tables per Unicode version chosen by UNICODE_VERSION. | rich/cells.py, rich/_unicode_data | `[{"at": "rich/cells.py:98", "has": "def cell_len("}, {"at": "rich/_unicode_data/__init__.py:61", "has": "UNICODE_VERSION"}]` |  |  |  |  |  |
| Test workflow | altro |  | Repository automation | Github Actions | Pull request workflow: on Windows, Ubuntu and macOS with Python 3.10 to 3.15 it syncs the lockfile, checks formatting and types, runs pytest with coverage and uploads it. | .github/workflows/pythonpackage.yml | `[{"at": ".github/workflows/pythonpackage.yml:3", "has": "on: [pull_request]"}, {"at": ".github/workflows/pythonpackage.yml:32", "has": "uv run pytest tests"}]` |  |  |  |  |  |
| Spelling workflow | altro |  | Repository automation | Github Actions | Workflow that runs codespell on every push and pull request. | .github/workflows/codespell.yml | `[{"at": ".github/workflows/codespell.yml:9", "has": "codespell --ignore-words-list"}]` |  |  |  |  |  |
| CodeQL workflow | lavoro a orario |  | Repository automation | Github Actions | CodeQL analysis of the Python code on pushes and pull requests to master and every Friday. | .github/workflows/codeql.yml | `[{"at": ".github/workflows/codeql.yml:10", "has": "cron: '38 19 * * 5'"}]` |  |  |  |  |  |
| Issue reply workflows | altro |  | Repository automation | Github Actions | Workflows that comment on issues: an FAQ suggestion when an issue is opened, a thank-you note when it is closed. | .github/workflows/newissue.yml, .github/workflows/comment.yml | `[{"at": ".github/workflows/newissue.yml:19", "has": "faqtory suggest"}, {"at": ".github/workflows/comment.yml:11", "has": "Did I solve your problem?"}]` |  |  |  |  |  |
| README notification workflow | altro |  | Repository automation | Github Actions | Workflow that posts a comment to a GitHub discussion when README.md changes on master. | .github/workflows/readmechanged.yml | `[{"at": ".github/workflows/readmechanged.yml:1", "has": "name: README.md Changed"}]` |  |  |  |  |  |
| FAQ | altro |  | Repository automation |  | Question files and FAQtory templates from which FAQ.md and the issue suggestions are made. | faq.yml, questions, .faq, FAQ.md | `[{"at": "faq.yml:5", "has": "questions_path: \"./questions\""}, {"at": "faq.yml:7", "has": "templates_path: \".faq\""}]` |  |  |  |  |  |
| Dependency update settings | altro |  | Repository automation |  | Dependabot settings: daily updates of pip and GitHub Actions dependencies. | .github/dependabot.yml | `[{"at": ".github/dependabot.yml:8", "has": "package-ecosystem: \"pip\""}]` |  |  |  |  |  |
| Exported files | filesystem | external |  |  | HTML, SVG or text files written by Console.save_html, save_svg and save_text from recorded output. |  | `[{"at": "rich/console.py:2630", "has": "with open(path, \"w\", encoding=\"utf-8\")"}]` | rich/console.py:2343, rich/console.py:2630 |  |  |  |  |
| Program source files | filesystem | external |  |  | Source files of the running program, read through linecache to show the code of each traceback frame. |  | `[{"at": "rich/traceback.py:823", "has": "linecache.getlines(frame.filename)"}]` | rich/traceback.py:823 |  |  |  |  |
| Developer | attore | external |  |  | A programmer whose Python program imports rich to print, log, prompt, show progress or install tracebacks. |  | `[{"at": "README.md:65", "has": "from rich import print"}]` | README.md:65, rich/__init__.py:53 |  |  |  |  |
| Maintainer | attore | external |  |  | A contributor of Rich who syncs the environment, runs tests and benchmarks, regenerates tables and opens pull requests. |  | `[{"at": "CONTRIBUTING.md:26", "has": "uv sync"}]` | CONTRIBUTING.md:26, benchmarks/README.md:15 |  |  |  |  |
| Terminal | dispositivo | external |  |  | The terminal or console where standard output and error are shown and from which input is read. |  | `[{"at": "rich/console.py:753", "has": "sys.stderr if self.stderr else sys.stdout"}]` | rich/console.py:753, rich/console.py:799 |  |  |  |  |
| Jupyter notebook | altro | external |  |  | A Jupyter or IPython front end that shows rendered output as HTML. |  | `[{"at": "rich/jupyter.py:89", "has": "from IPython.display import display"}]` | rich/jupyter.py:89, rich/live.py:256, pyproject.toml:29 | jupyter | piattaforma di integrazione | notebook front end that shows the rendered output | IPython display of HTML and text bundles, and ipywidgets Output for live displays |
| Github Actions | servizio o API | external |  |  | Runs the test, spelling, CodeQL, issue and README workflows. |  | `[{"at": ".github/workflows/pythonpackage.yml:11", "has": "os: [windows-latest, ubuntu-latest, macos-latest]"}]` | .github/workflows/pythonpackage.yml:1, .github/workflows/codeql.yml:1 | github.actions | provider | CI and workflow runner | workflow files triggered by pull requests, pushes, issues and a schedule |
| Codecov | servizio o API | external |  |  | Receives the coverage report of the test workflow. |  | `[{"at": ".github/workflows/pythonpackage.yml:34", "has": "codecov/codecov-action@v4"}]` | .github/workflows/pythonpackage.yml:34 | codecov | provider | coverage reporting | upload of coverage.xml by the codecov action |
| GitHub CodeQL | servizio o API | external |  |  | Analyzes the Python code for vulnerabilities. |  | `[{"at": ".github/workflows/codeql.yml:63", "has": "github/codeql-action/analyze@v3"}]` | .github/workflows/codeql.yml:36, .github/workflows/codeql.yml:63 | github.codeql | provider | static security analysis | codeql-action init, autobuild and analyze steps |
| Dependabot | servizio o API | external |  |  | Opens daily dependency update pull requests for pip and GitHub Actions. |  | `[{"at": ".github/dependabot.yml:11", "has": "interval: \"daily\""}]` | .github/dependabot.yml:8, .github/dependabot.yml:12 | dependabot | provider | dependency update bot | settings file read by GitHub Dependabot |
| Read The Docs | servizio o API | external |  |  | Builds the Sphinx documentation in all formats and hosts it. |  | `[{"at": ".readthedocs.yml:12", "has": "formats: all"}]` | .readthedocs.yml:5, pyproject.toml:33 | readthedocs | provider | documentation build and hosting | build configuration file read on each repository change |
| GitHub | servizio o API | external |  |  | Hosts the repository, its issues and discussions; the workflows comment on issues and discussions. |  | `[{"at": ".github/workflows/readmechanged.yml:24", "has": "gh api graphql"}]` | .github/workflows/comment.yml:12, .github/workflows/readmechanged.yml:24 | github | provider | repository, issue and discussion host | issue events, issue comments through an action, GraphQL discussion comments |
| PyPI | servizio o API | external |  |  | Python package index from which uv, pip and Read the Docs download the locked and tool packages. |  | `[{"at": "uv.lock:13", "has": "https://pypi.org/simple"}]` | uv.lock:13, .github/workflows/codespell.yml:8, .github/workflows/newissue.yml:15 |  | provider | package index for dependencies and tools | HTTPS downloads by uv sync and pip install |

## 4. Flows

### Styled printing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Console, Text and markup, Cell width tables, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Console | console.print() or rich.print() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Terminal | styled, highlighted text in the terminal |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Console | objects and markup strings to print | chiama | rich/console.py:1646 | def print( |
| 2 | Console | Text and markup | markup string to parse into styled text | chiama | rich/console.py:1436 | render_markup( |
| 3 | Text and markup | Cell width tables | plain text to measure in terminal cells | chiama | rich/text.py:215 | cell_len(self.plain) |
| 4 | Text and markup | Console | styled segments of the text | trasferisce | rich/text.py:677 | def __rich_console__( |
| 5 | Console | Terminal | ANSI-styled text | scrive | rich/console.py:2118 | self.file.write(text) |

### Renderable output

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Renderables, Console, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Renderables | a renderable built by the program and passed to console.print() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Terminal | the laid-out table, panel or tree |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Renderables | rows, columns and content of a table, panel, tree or other renderable | chiama | rich/table.py:143 | class Table( |
| 2 | Console | Renderables | console options with the available width | chiama | rich/console.py:1313 | renderable.__rich_console__(self, _options) |
| 3 | Renderables | Console | segments laid out to the width | trasferisce | rich/table.py:465 | def __rich_console__( |
| 4 | Console | Terminal | ANSI-styled text | scrive | rich/console.py:2118 | self.file.write(text) |

### Live progress display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Live display and progress, Console, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Live display and progress | track(), Progress, Live or console.status() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Terminal | progress bars or live content redrawn in place |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Live display and progress | iterable or tasks to track | chiama | rich/progress.py:97 | def track( |
| 2 | Live display and progress | Console | registration of the live display | chiama | rich/live.py:122 | self.console.set_live(self) |
| 3 | Live display and progress | Console | refreshed render with cursor control, from the refresh thread | chiama | rich/live.py:271 | self.console.print(Control()) |
| 4 | Console | Terminal | ANSI-styled text | scrive | rich/console.py:2118 | self.file.write(text) |

### Exception traceback

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Tracebacks, Program source files, Console, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Tracebacks | traceback.install(), then an uncaught exception reaches sys.excepthook |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Terminal | formatted traceback on standard error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Tracebacks | installation of the exception hook | chiama | rich/traceback.py:72 | def install( |
| 2 | Program source files | Tracebacks | source lines around each frame | legge | rich/traceback.py:823 | linecache.getlines(frame.filename) |
| 3 | Tracebacks | Console | rendered traceback with highlighted code and locals | chiama | rich/traceback.py:152 | traceback_console.print(exception_traceback) |
| 4 | Console | Terminal | ANSI-styled text | scrive | rich/console.py:2118 | self.file.write(text) |

### Log record rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Logging handler, Console, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Logging handler | logging call on a logger whose handler is RichHandler |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Terminal | formatted log line |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Logging handler | log records through the logging module | chiama | rich/logging.py:138 | def emit( |
| 2 | Logging handler | Console | rendered log line with time, level and path | chiama | rich/logging.py:186 | self.console.print(log_renderable) |
| 3 | Console | Terminal | ANSI-styled text | scrive | rich/console.py:2118 | self.file.write(text) |

### Pretty REPL output

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Pretty printing and inspect, Console, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Pretty printing and inspect | pretty.install(), then a REPL expression value reaches sys.displayhook |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Terminal | pretty-printed, highlighted value |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Pretty printing and inspect | installation of the display hook | chiama | rich/pretty.py:155 | def install( |
| 2 | Pretty printing and inspect | Console | pretty-printed value of a REPL expression | chiama | rich/pretty.py:189 | console.print( |
| 3 | Console | Terminal | ANSI-styled text | scrive | rich/console.py:2118 | self.file.write(text) |

### Prompted input

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Prompts, Console, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Prompts | Prompt.ask(), IntPrompt.ask() or Confirm.ask() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Developer | the validated answer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Prompts | question, choices and default | chiama | rich/prompt.py:110 | def ask( |
| 2 | Prompts | Console | styled prompt to show | chiama | rich/prompt.py:209 | console.input( |
| 3 | Console | Terminal | styled prompt | scrive | rich/console.py:2118 | self.file.write(text) |
| 4 | Terminal | Console | line typed by the user | legge | rich/console.py:2183 | result = input() |
| 5 | Prompts | Developer | validated answer | trasferisce | rich/prompt.py:225 | def process_response( |

### Console export

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Console, Export, Exported files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Console | Console(record=True) then save_svg(), save_html() or save_text() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Exported files | file written with the recorded output |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Console | request to save recorded output | chiama | rich/console.py:2595 | def save_svg( |
| 2 | Export | Console | HTML and SVG templates and terminal theme | legge | rich/console.py:32 | from ._export_format import CONSOLE_HTML_FORMAT, CONSOLE_SVG_FORMAT |
| 3 | Console | Exported files | exported SVG, HTML or text | scrive | rich/console.py:2631 | write_file.write(svg) |

### Jupyter display

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Developer, Console, Jupyter integration, Jupyter notebook |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Console | console.print() in a Jupyter kernel (is_jupyter) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Jupyter notebook | rendered HTML output in the cell |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Console | objects to print inside a notebook | chiama | rich/console.py:1646 | def print( |
| 2 | Console | Jupyter integration | buffered segments | chiama | rich/console.py:2065 | display(self._buffer |
| 3 | Jupyter integration | Jupyter notebook | HTML and text bundle | trasferisce | rich/jupyter.py:91 | ipython_display( |

### Terminal capability detection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Terminal, Console, Windows console support |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Console | Console() constructed, or the global console first used |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Console | color system, size and terminal mode chosen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal | Console | TERM, COLORTERM, NO_COLOR, FORCE_COLOR, COLUMNS, LINES and whether the stream is a tty | legge | rich/console.py:799 | COLORTERM |
| 2 | Console | Windows console support | probe of the Windows console features | chiama | rich/console.py:792 | get_windows_console_features() |
| 3 | Terminal | Windows console support | console mode of the standard output handle | legge | rich/_windows.py:48 | GetConsoleMode(handle) |
| 4 | Windows console support | Console | virtual terminal and truecolor support | trasferisce | rich/_windows.py:53 | vt = bool( |

### Legacy Windows console output

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico, hardware |
| nodes | Console, Windows console support, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Console | console.print() on a Windows console without virtual terminal processing |

**Effects**

| kind | node | what |
| --- | --- | --- |
| comando a un dispositivo | Terminal | styled text drawn through the Win32 console API |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Console | Windows console support | buffered segments | chiama | rich/console.py:2085 | legacy_windows_render(buffer, LegacyWindowsTerm(self.file)) |
| 2 | Windows console support | Terminal | text and Win32 console attributes | scrive | rich/_win32_console.py:396 | def write_text( |

### Demo test card

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Demo CLI, Renderables, Console, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Demo CLI | python -m rich |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Terminal | feature test card and sponsorship panel |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Demo CLI | python -m rich | attiva | rich/__main__.py:209 | if __name__ == "__main__": |
| 2 | Demo CLI | Renderables | test card with tables, syntax, markdown and pretty data | chiama | rich/__main__.py:216 | make_test_card() |
| 3 | Demo CLI | Console | test card and render timings | chiama | rich/__main__.py:230 | c.print(test_card) |
| 4 | Console | Terminal | ANSI-styled text | scrive | rich/console.py:2118 | self.file.write(text) |

### Environment diagnosis

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Demo CLI, Terminal, Pretty printing and inspect, Console |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Demo CLI | python -m rich.diagnose |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Terminal | report of the console, its features and environment |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Demo CLI | python -m rich.diagnose | attiva | rich/diagnose.py:38 | if __name__ == "__main__": |
| 2 | Terminal | Demo CLI | terminal-related environment variables | legge | rich/diagnose.py:32 | os.getenv(name) |
| 3 | Demo CLI | Pretty printing and inspect | console and Windows features to inspect | chiama | rich/diagnose.py:13 | inspect(console) |
| 4 | Demo CLI | Console | report panels | chiama | rich/diagnose.py:33 | console.print(Panel.fit( |
| 5 | Console | Terminal | ANSI-styled text | scrive | rich/console.py:2118 | self.file.write(text) |

### Example run

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Examples, Renderables, Console, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Examples | python examples/table.py, or another example script |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Terminal | the demonstrated feature |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Examples | python example.py | attiva | examples/README.md:3 | python example.py |
| 2 | Examples | Renderables | table of films | chiama | examples/table.py:8 | Table(title="Star Wars Movies") |
| 3 | Examples | Console | table to print centred | chiama | examples/table.py:20 | console.print(table |
| 4 | Console | Terminal | ANSI-styled text | scrive | rich/console.py:2118 | self.file.write(text) |

### Pull request checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Test workflow, Packaging, PyPI, Rich library, Test suite, Codecov |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | pull request opened or updated |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Codecov | coverage report |
| valore restituito | Test workflow | pass or fail of format, type and test checks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Test workflow | pull request event on the OS and Python matrix | attiva | .github/workflows/pythonpackage.yml:3 | on: [pull_request] |
| 2 | Packaging | Test workflow | locked dependency set | legge | .github/workflows/pythonpackage.yml:26 | uv sync --locked |
| 3 | Test workflow | PyPI | download of the locked packages | usa | .github/workflows/pythonpackage.yml:26 | uv sync --locked |
| 4 | Test workflow | Packaging | format check and type check through the Makefile | chiama | .github/workflows/pythonpackage.yml:28 | make format-check |
| 5 | Rich library | Packaging | package sources checked by mypy | legge | Makefile:10 | uv run mypy -p rich --no-incremental |
| 6 | Test workflow | Test suite | pytest run with coverage | attiva | .github/workflows/pythonpackage.yml:32 | uv run pytest tests |
| 7 | Test suite | Rich library | calls under test | chiama | tests/test_console.py:11 | from rich import errors |
| 8 | Test workflow | Codecov | coverage.xml | trasferisce | .github/workflows/pythonpackage.yml:34 | codecov/codecov-action@v4 |

### Spelling check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Spelling workflow, PyPI, Rich library |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore restituito | Spelling workflow | spelling errors found, or none |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Spelling workflow | push or pull request event | attiva | .github/workflows/codespell.yml:2 | on: [pull_request, push] |
| 2 | Spelling workflow | PyPI | codespell download | usa | .github/workflows/codespell.yml:8 | pip install codespell |
| 3 | Rich library | Spelling workflow | source text to check | legge | .github/workflows/codespell.yml:9 | codespell --ignore-words-list |

### Code scanning

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Github Actions, CodeQL workflow, GitHub CodeQL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | CodeQL workflow | every Friday at 19:38 UTC |
| evento del repository | Github Actions | push or pull request to master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | GitHub CodeQL | code scanning alerts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CodeQL workflow | push, pull request or Friday schedule | attiva | .github/workflows/codeql.yml:10 | cron: '38 19 * * 5' |
| 2 | CodeQL workflow | GitHub CodeQL | Python code to analyze | chiama | .github/workflows/codeql.yml:63 | github/codeql-action/analyze@v3 |

### FAQ suggestion on new issues

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | GitHub, Issue reply workflows, PyPI, FAQ |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | GitHub | issue opened |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub | comment with matching FAQ entries |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Issue reply workflows | issue opened event with its title | attiva | .github/workflows/newissue.yml:4 | types: [opened] |
| 2 | Issue reply workflows | PyPI | FAQtory download | usa | .github/workflows/newissue.yml:15 | pip install FAQtory |
| 3 | FAQ | Issue reply workflows | FAQ questions matched to the title | legge | .github/workflows/newissue.yml:19 | faqtory suggest |
| 4 | Issue reply workflows | GitHub | suggestion comment on the issue | scrive | .github/workflows/newissue.yml:26 | create-or-update-comment |

### Thank-you comment on closed issues

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | GitHub, Issue reply workflows |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | GitHub | issue closed |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub | comment on the closed issue |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Issue reply workflows | issue closed event | attiva | .github/workflows/comment.yml:4 | types: [closed] |
| 2 | Issue reply workflows | GitHub | thank-you and sponsorship comment | scrive | .github/workflows/comment.yml:12 | create-or-update-comment |

### README change announcement

| field | value |
| --- | --- |
| area | comunicazioni |
| types | operativo |
| nodes | GitHub, README notification workflow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to master changing README.md |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | GitHub | comment added to the translators' discussion |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | README notification workflow | push to master that changes README.md | attiva | .github/workflows/readmechanged.yml:8 | 'README.md' |
| 2 | README notification workflow | GitHub | discussion comment naming the commit | scrive | .github/workflows/readmechanged.yml:24 | addDiscussionComment |

### Dependency updates

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, devops |
| nodes | Dependency update settings, Dependabot, Packaging |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | daily |

**Effects**

| kind | node | what |
| --- | --- | --- |
| evento emesso | Dependabot | dependency update pull requests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependency update settings | Dependabot | ecosystems, directory and daily schedule | legge | .github/dependabot.yml:8 | package-ecosystem: "pip" |
| 2 | Packaging | Dependabot | pip manifest and lockfile at the root | legge | .github/dependabot.yml:9 | directory: "/" |

### Documentation build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Read The Docs, Documentation, PyPI, Packaging, Rich library |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Read The Docs | change of the repository |

**Effects**

| kind | node | what |
| --- | --- | --- |
| valore mostrato | Read The Docs | published documentation site |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Read The Docs | Documentation | build of the Sphinx configuration | attiva | .readthedocs.yml:9 | configuration: docs/source/conf.py |
| 2 | Documentation | PyPI | docs requirements and the package installed with pip | usa | .readthedocs.yml:21 | requirements: docs/requirements.txt |
| 3 | Packaging | Documentation | installed package version | legge | docs/source/conf.py:32 | Distribution.from_name("rich").version |
| 4 | Rich library | Documentation | docstrings of the modules | legge | docs/source/reference/console.rst:4 | automodule:: rich.console |
| 5 | Documentation | Read The Docs | HTML, PDF and ePub documentation | trasferisce | .readthedocs.yml:12 | formats: all |

### Benchmark runs

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Benchmarks, Rich library, Benchmark results |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Benchmarks | asv run |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Benchmark results | new result files |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Benchmarks | asv run against master or the tags of asvhashfile | attiva | benchmarks/README.md:15 | asv run |
| 2 | Benchmarks | Rich library | timed rendering calls | chiama | benchmarks/benchmarks.py:5 | from rich.console import Console |
| 3 | Benchmarks | Benchmark results | timings per commit and machine | scrive | asv.conf.json:22 | "results_dir": "./benchmarks/results" |

### Unicode width table generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Development tools, Cell width tables |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Development tools | python make_width_tables.py |

**Effects**

| kind | node | what |
| --- | --- | --- |
| cambio di stato | Cell width tables | regenerated rich/_unicode_data modules |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Development tools | python make_width_tables.py from tools/ | attiva | tools/make_width_tables.py:14 | ../rich/_unicode_data/_versions.py |
| 2 | Development tools | Cell width tables | one width table per Unicode version and the list of versions | scrive | tools/make_width_tables.py:51 | file_out.write(table_file) |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-package | . | pyproject.toml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rich | . | uv | pyproject.toml | uv.lock | python, makefile, batch, restructuredtext, markdown | `[{"tool": "python", "version": ">=3.10", "declared_in": "pyproject.toml:9"}, {"tool": "python", "version": "3.15", "declared_in": ".python-version:1"}, {"tool": "python", "version": "3.10, 3.11, 3.12, 3.13, 3.14, 3.15", "declared_in": ".github/workflows/pythonpackage.yml:12"}, {"tool": "python", "version": "py310, py311, py312, py313, py314, py315", "declared_in": "tox.ini:6"}, {"tool": "python", "version": "3.12", "declared_in": ".readthedocs.yml:17"}, {"tool": "python", "version": "3.10", "declared_in": "asv.conf.json:29"}, {"tool": "python", "version": "3.11", "declared_in": ".pre-commit-config.yaml:46"}, {"tool": "tox", "version": "4.0.0", "declared_in": "tox.ini:2"}]` | python, uv, uv_build, markdown-it-py, pygments, ipywidgets, ipython, pytest, pytest-cov, coverage, mypy, black, isort, pycln, pre-commit, tox, attrs, typing-extensions, sphinx, sphinx-rtd-theme, sphinx-copybutton, restructuredtext, asv, codespell, faqtory, wcwidth, emoji, ctypes, make, github-actions, codecov, codeql, dependabot, readthedocs | `{"command": "uv run pytest tests -v --cov=./rich --cov-report=xml:./coverage.xml --cov-report term-missing", "declared_in": ".github/workflows/pythonpackage.yml:32", "runner": "pytest", "source": "ci"}` |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | .github/workflows/pythonpackage.yml:3, .github/workflows/codeql.yml:3, .github/workflows/codespell.yml:2, .github/workflows/newissue.yml:2, .github/workflows/comment.yml:2, .github/workflows/readmechanged.yml:3 | github.actions | .github/workflows/pythonpackage.yml, .github/workflows/codeql.yml, .github/workflows/codespell.yml, .github/workflows/newissue.yml, .github/workflows/comment.yml, .github/workflows/readmechanged.yml |  |
|  | servizio o API | .github/workflows/pythonpackage.yml:34 | codecov | .github/workflows/pythonpackage.yml:34 |  |
|  | servizio o API | .github/workflows/codeql.yml:36, .github/workflows/codeql.yml:63 | github.codeql | .github/workflows/codeql.yml |  |
|  | servizio o API | .github/dependabot.yml:8, .github/dependabot.yml:12 | dependabot | .github/dependabot.yml |  |
|  | servizio o API | .readthedocs.yml:5, pyproject.toml:33 | readthedocs | .readthedocs.yml, docs/source/conf.py | https://rich.readthedocs.io/en/latest/ |
|  | servizio o API | pyproject.toml:34, .github/workflows/comment.yml:12, .github/workflows/readmechanged.yml:24 | github | .github/workflows/newissue.yml:26, .github/workflows/comment.yml:12, .github/workflows/readmechanged.yml:24 | https://github.com/Textualize/rich |
|  | altro | pyproject.toml:29, rich/jupyter.py:89 | jupyter | rich/jupyter.py:89, rich/live.py:255, rich/pretty.py:212, rich/traceback.py:199, rich/_extension.py:4 |  |
| PyPI | servizio o API | uv.lock:13 |  | .github/workflows/pythonpackage.yml:26, .github/workflows/codespell.yml:8, .github/workflows/newissue.yml:15, .readthedocs.yml:21 | https://pypi.org/simple |
| Python documentation | servizio o API | docs/source/conf.py:71 |  | docs/source/conf.py:71 | http://docs.python.org/3 |
| cdnjs | servizio o API | docs/source/conf.py:76 |  | docs/source/conf.py:76 | https://cdnjs.cloudflare.com |

## 9. Entry points

### route

None.

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| rich | rich/__main__.py::make_test_card | rich/__main__.py:209 | python -m rich (README.md:57): prints the feature test card |
| rich | rich/diagnose.py::report | rich/diagnose.py:38 | python -m rich.diagnose (.github/ISSUE_TEMPLATE/bug_report.md:42): prints the console and environment report |
| rich |  | rich/spinner.py:117 | python -m rich.spinner (README.md:306): shows every spinner |
| rich |  | rich/tree.py:204 | python -m rich.tree (README.md:323): shows a tree demo |

### example

| module | at | how |
| --- | --- | --- |
| rich | examples/attrs.py | python attrs.py from examples/ (examples/README.md:3) |
| rich | examples/bars.py | python bars.py from examples/ (examples/README.md:3) |
| rich | examples/columns.py | python columns.py from examples/ (examples/README.md:3) |
| rich | examples/cp_progress.py | python cp_progress.py from examples/ (examples/README.md:3) |
| rich | examples/downloader.py | python downloader.py from examples/ (examples/README.md:3) |
| rich | examples/dynamic_progress.py | python dynamic_progress.py from examples/ (examples/README.md:3) |
| rich | examples/exception.py | python exception.py from examples/ (examples/README.md:3) |
| rich | examples/export.py | python export.py from examples/ (examples/README.md:3) |
| rich | examples/file_progress.py | python file_progress.py from examples/ (examples/README.md:3) |
| rich | examples/fullscreen.py | python fullscreen.py from examples/ (examples/README.md:3) |
| rich | examples/group.py | python group.py from examples/ (examples/README.md:3) |
| rich | examples/group2.py | python group2.py from examples/ (examples/README.md:3) |
| rich | examples/highlighter.py | python highlighter.py from examples/ (examples/README.md:3) |
| rich | examples/jobs.py | python jobs.py from examples/ (examples/README.md:3) |
| rich | examples/justify.py | python justify.py from examples/ (examples/README.md:3) |
| rich | examples/justify2.py | python justify2.py from examples/ (examples/README.md:3) |
| rich | examples/layout.py | python layout.py from examples/ (examples/README.md:3) |
| rich | examples/link.py | python link.py from examples/ (examples/README.md:3) |
| rich | examples/listdir.py | python listdir.py from examples/ (examples/README.md:3) |
| rich | examples/live_progress.py | python live_progress.py from examples/ (examples/README.md:3) |
| rich | examples/log.py | python log.py from examples/ (examples/README.md:3) |
| rich | examples/overflow.py | python overflow.py from examples/ (examples/README.md:3) |
| rich | examples/padding.py | python padding.py from examples/ (examples/README.md:3) |
| rich | examples/print_calendar.py | python print_calendar.py from examples/ (examples/README.md:3) |
| rich | examples/rainbow.py | python rainbow.py from examples/ (examples/README.md:3) |
| rich | examples/recursive_error.py | python recursive_error.py from examples/ (examples/README.md:3) |
| rich | examples/repr.py | python repr.py from examples/ (examples/README.md:3) |
| rich | examples/save_table_svg.py | python save_table_svg.py from examples/ (examples/README.md:3) |
| rich | examples/screen.py | python screen.py from examples/ (examples/README.md:3) |
| rich | examples/spinners.py | python spinners.py from examples/ (examples/README.md:3) |
| rich | examples/status.py | python status.py from examples/ (examples/README.md:3) |
| rich | examples/suppress.py | python suppress.py from examples/ (examples/README.md:3) |
| rich | examples/table.py | python table.py from examples/ (examples/README.md:3) |
| rich | examples/table_movie.py | python table_movie.py from examples/ (examples/README.md:3) |
| rich | examples/top_lite_simulator.py | python top_lite_simulator.py from examples/ (examples/README.md:3) |
| rich | examples/tree.py | python tree.py from examples/ (examples/README.md:3) |

### library_api

| module | what | symbol | at |
| --- | --- | --- | --- |
| rich | print with markup and pretty printing on the global console | rich/__init__.py::print | rich/__init__.py:53 |
| rich | pretty print JSON | rich/__init__.py::print_json | rich/__init__.py:77 |
| rich | report on any Python object | rich/__init__.py::inspect | rich/__init__.py:120 |
| rich | the global console | rich/__init__.py::get_console | rich/__init__.py:23 |
| rich | replace the global console settings | rich/__init__.py::reconfigure | rich/__init__.py:39 |
| rich | console: print, log, rule, status, input, pager, screen, capture, export and save | rich/console.py::Console | rich/console.py:575 |
| rich | styled text | rich/text.py::Text | rich/text.py:106 |
| rich | tables | rich/table.py::Table | rich/table.py:143 |
| rich | bordered panels | rich/panel.py::Panel | rich/panel.py:17 |
| rich | trees | rich/tree.py::Tree | rich/tree.py:14 |
| rich | markdown rendering | rich/markdown.py::Markdown | rich/markdown.py:513 |
| rich | syntax highlighting | rich/syntax.py::Syntax | rich/syntax.py:230 |
| rich | progress over an iterable | rich/progress.py::track | rich/progress.py:97 |
| rich | progress while reading a file | rich/progress.py::wrap_file | rich/progress.py:299 |
| rich | progress display with tasks and columns | rich/progress.py::Progress | rich/progress.py:1054 |
| rich | live updating display | rich/live.py::Live | rich/live.py:41 |
| rich | install the traceback exception hook | rich/traceback.py::install | rich/traceback.py:72 |
| rich | install the pretty REPL display hook | rich/pretty.py::install | rich/pretty.py:155 |
| rich | pretty print an object | rich/pretty.py::pprint | rich/pretty.py:902 |
| rich | logging handler | rich/logging.py::RichHandler | rich/logging.py:24 |
| rich | text prompt | rich/prompt.py::Prompt | rich/prompt.py:300 |
| rich | integer prompt | rich/prompt.py::IntPrompt | rich/prompt.py:312 |
| rich | yes or no prompt | rich/prompt.py::Confirm | rich/prompt.py:336 |
| rich | IPython extension loaded with %load_ext rich | rich/_extension.py::load_ipython_extension | rich/_extension.py:4 |

### scheduled

| module | what | at | cron | every |
| --- | --- | --- | --- | --- |
| rich | CodeQL analysis of the Python code | .github/workflows/codeql.yml:10 | 38 19 * * 5 |  |
| rich | Dependabot updates of pip and GitHub Actions dependencies | .github/dependabot.yml:11 |  | daily |

### event

| module | what | at |
| --- | --- | --- |
| rich | pull request: format check, type check, tests with coverage on the OS and Python matrix | .github/workflows/pythonpackage.yml:3 |
| rich | push or pull request: codespell | .github/workflows/codespell.yml:2 |
| rich | push or pull request to master: CodeQL | .github/workflows/codeql.yml:4 |
| rich | issue opened: FAQ suggestion comment | .github/workflows/newissue.yml:4 |
| rich | issue closed: thank-you comment | .github/workflows/comment.yml:4 |
| rich | push to master changing README.md: discussion comment | .github/workflows/readmechanged.yml:4 |

### benchmark

| module | at | symbol | runner |
| --- | --- | --- | --- |
| rich | benchmarks/benchmarks.py:14 | benchmarks/benchmarks.py::TextSuite | asv |
| rich | benchmarks/benchmarks.py:64 | benchmarks/benchmarks.py::TextHotCacheSuite | asv |
| rich | benchmarks/benchmarks.py:75 | benchmarks/benchmarks.py::SyntaxWrappingSuite | asv |
| rich | benchmarks/benchmarks.py:97 | benchmarks/benchmarks.py::TableSuite | asv |
| rich | benchmarks/benchmarks.py:129 | benchmarks/benchmarks.py::PrettySuite | asv |
| rich | benchmarks/benchmarks.py:148 | benchmarks/benchmarks.py::StyleSuite | asv |
| rich | benchmarks/benchmarks.py:169 | benchmarks/benchmarks.py::ColorSuite | asv |
| rich | benchmarks/benchmarks.py:186 | benchmarks/benchmarks.py::ColorSuiteCached | asv |
| rich | benchmarks/benchmarks.py:207 | benchmarks/benchmarks.py::SegmentSuite | asv |

### test

| module | at | symbol | runner | tests_in_file |
| --- | --- | --- | --- | --- |
| rich | tests/test_align.py:10 | tests/test_align.py::test_bad_align_legal | pytest | 16 |
| rich | tests/test_ansi.py:9 | tests/test_ansi.py::test_decode | pytest | 5 |
| rich | tests/test_bar.py:9 | tests/test_bar.py::test_init | pytest | 7 |
| rich | tests/test_block_bar.py:13 | tests/test_block_bar.py::test_repr | pytest | 4 |
| rich | tests/test_box.py:19 | tests/test_box.py::test_str | pytest | 8 |
| rich | tests/test_card.py:29 | tests/test_card.py::test_card_render | pytest | 1 |
| rich | tests/test_cells.py:29 | tests/test_cells.py::test_get_character_cell_size | pytest | 15 |
| rich | tests/test_color.py:16 | tests/test_color.py::test_str | pytest | 17 |
| rich | tests/test_color_triplet.py:4 | tests/test_color_triplet.py::test_hex | pytest | 3 |
| rich | tests/test_columns.py:66 | tests/test_columns.py::test_render | pytest | 1 |
| rich | tests/test_columns_align.py:34 | tests/test_columns_align.py::test_align | pytest | 1 |
| rich | tests/test_console.py:36 | tests/test_console.py::test_dumb_terminal | pytest | 97 |
| rich | tests/test_constrain.py:6 | tests/test_constrain.py::test_width_of_none | pytest | 1 |
| rich | tests/test_containers.py:7 | tests/test_containers.py::test_renderables_measure | pytest | 4 |
| rich | tests/test_control.py:5 | tests/test_control.py::test_control | pytest | 7 |
| rich | tests/test_emoji.py:8 | tests/test_emoji.py::test_no_emoji | pytest | 6 |
| rich | tests/test_file_proxy.py:10 | tests/test_file_proxy.py::test_empty_bytes | pytest | 4 |
| rich | tests/test_filesize.py:4 | tests/test_filesize.py::test_traditional | pytest | 2 |
| rich | tests/test_getfileno.py:4 | tests/test_getfileno.py::test_get_fileno | pytest | 3 |
| rich | tests/test_highlighter.py:16 | tests/test_highlighter.py::test_wrong_type | pytest | 7 |
| rich | tests/test_inspect.py:102 | tests/test_inspect.py::test_render | pytest | 19 |
| rich | tests/test_json.py:5 | tests/test_json.py::test_print_json_data_with_default | pytest | 1 |
| rich | tests/test_jupyter.py:4 | tests/test_jupyter.py::test_jupyter | pytest | 3 |
| rich | tests/test_layout.py:10 | tests/test_layout.py::test_no_layout | pytest | 6 |
| rich | tests/test_live.py:23 | tests/test_live.py::test_live_state | pytest | 11 |
| rich | tests/test_live_render.py:13 | tests/test_live_render.py::test_renderable | pytest | 4 |
| rich | tests/test_log.py:38 | tests/test_log.py::test_log | pytest | 3 |
| rich | tests/test_logging.py:34 | tests/test_logging.py::test_exception | pytest | 4 |
| rich | tests/test_markdown.py:99 | tests/test_markdown.py::test_markdown_render | pytest | 8 |
| rich | tests/test_markdown_no_hyperlinks.py:92 | tests/test_markdown_no_hyperlinks.py::test_markdown_render | pytest | 1 |
| rich | tests/test_markup.py:9 | tests/test_markup.py::test_re_no_match | pytest | 21 |
| rich | tests/test_measure.py:9 | tests/test_measure.py::test_span | pytest | 4 |
| rich | tests/test_null_file.py:4 | tests/test_null_file.py::test_null_file | pytest | 1 |
| rich | tests/test_padding.py:9 | tests/test_padding.py::test_repr | pytest | 5 |
| rich | tests/test_palette.py:5 | tests/test_palette.py::test_rich_cast | pytest | 1 |
| rich | tests/test_panel.py:41 | tests/test_panel.py::test_render_panel | pytest | 7 |
| rich | tests/test_pick.py:4 | tests/test_pick.py::test_pick_bool | pytest | 1 |
| rich | tests/test_pretty.py:51 | tests/test_pretty.py::test_install | pytest | 52 |
| rich | tests/test_progress.py:54 | tests/test_progress.py::test_bar_columns | pytest | 35 |
| rich | tests/test_prompt.py:7 | tests/test_prompt.py::test_prompt_str | pytest | 8 |
| rich | tests/test_protocol.py:14 | tests/test_protocol.py::test_rich_cast | pytest | 6 |
| rich | tests/test_ratio.py:25 | tests/test_ratio.py::test_ratio_reduce | pytest | 2 |
| rich | tests/test_repr.py:90 | tests/test_repr.py::test_rich_repr | pytest | 8 |
| rich | tests/test_rich_print.py:8 | tests/test_rich_print.py::test_get_console | pytest | 7 |
| rich | tests/test_rule.py:10 | tests/test_rule.py::test_rule | pytest | 11 |
| rich | tests/test_rule_in_table.py:13 | tests/test_rule_in_table.py::test_rule_in_unexpanded_table | pytest | 3 |
| rich | tests/test_screen.py:5 | tests/test_screen.py::test_screen | pytest | 1 |
| rich | tests/test_segment.py:10 | tests/test_segment.py::test_repr | pytest | 31 |
| rich | tests/test_spinner.py:10 | tests/test_spinner.py::test_spinner_create | pytest | 5 |
| rich | tests/test_stack.py:4 | tests/test_stack.py::test_stack | pytest | 1 |
| rich | tests/test_status.py:8 | tests/test_status.py::test_status | pytest | 2 |
| rich | tests/test_style.py:8 | tests/test_style.py::test_str | pytest | 27 |
| rich | tests/test_styled.py:8 | tests/test_styled.py::test_styled | pytest | 1 |
| rich | tests/test_syntax.py:43 | tests/test_syntax.py::test_blank_lines | pytest | 25 |
| rich | tests/test_table.py:89 | tests/test_table.py::test_render_table | pytest | 13 |
| rich | tests/test_text.py:12 | tests/test_text.py::test_span | pytest | 91 |
| rich | tests/test_theme.py:11 | tests/test_theme.py::test_inherit | pytest | 5 |
| rich | tests/test_tools.py:5 | tests/test_tools.py::test_loop_first | pytest | 4 |
| rich | tests/test_traceback.py:12 | tests/test_traceback.py::test_handler | pytest | 22 |
| rich | tests/test_tree.py:10 | tests/test_tree.py::test_render_single_node | pytest | 9 |
| rich | tests/test_unicode_data.py:8 | tests/test_unicode_data.py::test_load | pytest | 4 |
| rich | tests/test_win32_console.py:30 | tests/test_win32_console.py::test_windows_coordinates_to_ctype | pytest | 27 |
| rich | tests/test_windows_renderer.py:23 | tests/test_windows_renderer.py::test_text_only | pytest | 12 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| PyPI | uv sync --locked downloads the locked packages | .github/workflows/pythonpackage.yml:26 |
| codecov | codecov action uploads coverage.xml | .github/workflows/pythonpackage.yml:34 |
| github.codeql | CodeQL init, autobuild and analyze of the Python code | .github/workflows/codeql.yml:36 |
| PyPI | pip install codespell | .github/workflows/codespell.yml:8 |
| PyPI | pip install FAQtory | .github/workflows/newissue.yml:15 |
| github | comment with FAQ suggestions on the opened issue | .github/workflows/newissue.yml:26 |
| github | thank-you comment on the closed issue | .github/workflows/comment.yml:12 |
| github | gh api graphql addDiscussionComment | .github/workflows/readmechanged.yml:24 |
| PyPI | Read the Docs installs docs/requirements.txt and the package with pip | .readthedocs.yml:21 |
| jupyter | IPython display of the rendered HTML and text | rich/jupyter.py:91 |
| jupyter | ipywidgets Output displayed for a live display in a notebook | rich/live.py:264 |
| randomuser.me | the columns example fetches 30 random users | examples/columns.py:25 |
| www.textualize.io | the file progress example reads a web page | examples/file_progress.py:7 |
| any URL given on the command line | the downloader example downloads files | examples/downloader.py:50 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| file/exported output | files at paths chosen by the caller |  | filesystem | rich/console.py::save_text, rich/console.py::save_html, rich/console.py::save_svg |  |
| file/program source | source files of the running program, read through linecache |  | filesystem |  | rich/traceback.py:823 |
| file/unicode width tables | generated Python modules, one per Unicode version | rich/_unicode_data/_versions.py:1 | filesystem | tools/make_width_tables.py:20, tools/make_width_tables.py:51 | rich/_unicode_data/__init__.py:84 |
| file/benchmark results | asv result JSON per machine and commit | asv.conf.json:22 | filesystem | asv.conf.json:22 |  |

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
| environment variable | rich/console.py:679 | COLUMNS | rich/console.py:679 | console width when no width is given |  |
| environment variable | rich/console.py:683 | LINES | rich/console.py:683 | console height when no height is given |  |
| environment variable | rich/console.py:654 | JUPYTER_COLUMNS | rich/console.py:654 | width inside Jupyter |  |
| environment variable | rich/console.py:660 | JUPYTER_LINES | rich/console.py:660 | height inside Jupyter |  |
| environment variable | rich/console.py:722 | NO_COLOR | rich/console.py:722 | disables color when set to a non-empty value |  |
| environment variable | rich/console.py:725 | TTY_INTERACTIVE | rich/console.py:725 | forces interactive mode on or off |  |
| environment variable | rich/console.py:799 | COLORTERM | rich/console.py:799 | truecolor or 24bit selects the truecolor system |  |
| environment variable | rich/console.py:802 | TERM | rich/console.py:802 | selects the color system; dumb or unknown disable terminal features |  |
| environment variable | rich/console.py:949 | TTY_COMPATIBLE | rich/console.py:949 | forces terminal mode on or off |  |
| environment variable | rich/console.py:958 | FORCE_COLOR | rich/console.py:958 | forces terminal mode when set |  |
| environment variable | rich/console.py:509 | DATABRICKS_RUNTIME_VERSION | rich/console.py:509 | treats a Databricks notebook as Jupyter |  |
| environment variable | rich/_unicode_data/__init__.py:61 | UNICODE_VERSION | rich/_unicode_data/__init__.py:61 | Unicode version of the cell width table, latest by default |  |
| environment variable set by the Makefile | Makefile:2, Makefile:4 | TERM | rich/console.py:802 |  | unknown |
| environment variable set by tox | tox.ini:25 | PYTHONDONTWRITEBYTECODE |  |  | 1 |
| environment variable set by tox | tox.ini:26 | PYTHONUNBUFFERED |  |  | 1 |
| pytest configuration | pyproject.toml:70, tests/pytest.ini:1 | pytest |  | pytest tests takes tests/pytest.ini as its configuration file, so pyproject.toml [tool.pytest.ini_options] applies only to a bare pytest from the root |  |
| coverage configuration | .coveragerc:1 | coverage |  |  |  |
| type checker configuration | pyproject.toml:58 | mypy | Makefile:10 |  |  |
| build configuration | pyproject.toml:52 | uv build backend |  | module-root = "": the package is rich/ at the root |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | from_docs | configured_in | runner | scope | before | note | env | evidence | shell | port |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | rich |  |  | . | uv, sync, --locked | ci | dichiarato | .github/workflows/pythonpackage.yml:26 | uv sync --locked | Installs the project and its dev dependency group exactly as uv.lock pins them. | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml:37"}, {"name": "uv.lock", "at": "uv.lock:1"}], "tools": [{"name": "uv", "at": ".github/workflows/pythonpackage.yml:21"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | rich |  | tox.ini | . | uv, sync, --locked | project | dichiarato | tox.ini:38 | uv sync --locked | Installs the locked environment inside the tox lint env before the format and type checks. | `{"tools": [{"name": "uv", "at": "tox.ini:33"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |
| prepares | rich |  |  | . | uv, sync | project | dichiarato | CONTRIBUTING.md:26 | uv sync | Creates .venv with the Python of .python-version and installs Rich with its dev dependencies. | `{"files": [{"name": ".python-version", "at": ".python-version:1"}, {"name": "uv.lock", "at": "uv.lock:1"}], "tools": [{"name": "uv", "at": "CONTRIBUTING.md:13"}]}` | not measured | yes | pyproject.toml:37 |  |  |  |  |  |  |  |  |
| prepares | rich |  |  | docs | uv, pip, install, -r, requirements.txt | project | dichiarato | CONTRIBUTING.md:106 | uv pip install -r requirements.txt | Installs the pinned Sphinx packages needed to build the documentation. |  | not measured | yes | docs/requirements.txt:2 |  |  |  |  |  |  |  |  |
| tests | rich |  |  | . | uv, run, pytest, tests, -v, --cov=./rich, --cov-report=xml:./coverage.xml, --cov-report, term-missing | ci | dichiarato | .github/workflows/pythonpackage.yml:32 | uv run pytest tests -v --cov=./rich | Runs the pytest suite with coverage on Windows, Ubuntu and macOS for Python 3.10 to 3.15 and writes coverage.xml. | `{"files": [{"name": ".coveragerc", "at": ".coveragerc:1"}], "tools": [{"name": "uv", "at": ".github/workflows/pythonpackage.yml:21"}]}` | not measured |  | tests/pytest.ini:1 | pytest | unit | `[{"root": ".", "argv": ["uv", "sync", "--locked"], "declared_in": ".github/workflows/pythonpackage.yml:26"}, {"root": ".", "argv": ["make", "format-check"], "declared_in": ".github/workflows/pythonpackage.yml:28"}, {"root": ".", "argv": ["make", "typecheck"], "declared_in": ".github/workflows/pythonpackage.yml:30"}]` | Given the path tests, pytest takes tests/pytest.ini as its configuration and tests/ as rootdir; the matrix excludes Python 3.13 on Windows (.github/workflows/pythonpackage.yml:14). |  |  |  |  |
| tests | rich |  |  | . | make, test | project | dichiarato | Makefile:1 | test: | Runs the test target of the Makefile. | `{"tools": [{"name": "make", "at": "CONTRIBUTING.md:58"}]}` | not measured |  |  | pytest | unit |  |  |  |  |  |  |
| tests | rich |  | Makefile | . | uv, run, pytest, --cov-report, term-missing, --cov=rich, tests/, -vv | project | dichiarato | Makefile:2 | TERM=unknown uv run pytest --cov-report term-missing --cov=rich tests/ -vv | Runs the pytest suite with a terminal coverage report, with TERM set to unknown. | `{"env": [{"name": "TERM", "at": "Makefile:2"}]}` | not measured |  | tests/pytest.ini:1 | pytest | unit |  | CONTRIBUTING.md:64 documents the same words without TERM=unknown. | `{"TERM": "unknown"}` |  |  |  |
| tests | rich |  |  | . | make, test-no-cov | project | dichiarato | Makefile:3 | test-no-cov: | Runs the test-no-cov target of the Makefile. |  | not measured |  |  | pytest | unit |  |  |  |  |  |  |
| tests | rich |  | Makefile | . | uv, run, pytest, tests/, -vv | project | dichiarato | Makefile:4 | TERM=unknown uv run pytest tests/ -vv | Runs the pytest suite without coverage, with TERM set to unknown. | `{"env": [{"name": "TERM", "at": "Makefile:4"}]}` | not measured |  | tests/pytest.ini:1 | pytest | unit |  |  | `{"TERM": "unknown"}` |  |  |  |
| tests | rich |  |  | . | tox | project | dichiarato | tox.ini:3 | envlist = | Runs the tox environments lint, docs and py310 to py315. | `{"tools": [{"name": "tox", "at": "tox.ini:2"}]}` | not measured |  |  | pytest | unit |  | Besides the test environments it runs lint (format and type checks) and docs (a Sphinx build); each py3xx environment needs that interpreter. |  |  |  |  |
| tests | rich |  | tox.ini | . | pytest, --cov-report, term-missing, --cov=rich, tests/, {posargs} | project | dichiarato | tox.ini:28 | pytest --cov-report term-missing --cov=rich tests/ {posargs} | Runs the pytest suite with coverage inside each tox test environment. | `{"env": [{"name": "TERM", "at": "tox.ini:23"}, {"name": "PYTHONDONTWRITEBYTECODE", "at": "tox.ini:25"}, {"name": "PYTHONUNBUFFERED", "at": "tox.ini:26"}]}` | not measured |  | tests/pytest.ini:1 | pytest | unit |  |  |  |  |  |  |
| tests | rich |  |  | . | pytest | project | dichiarato | pyproject.toml:70 | [tool.pytest.ini_options] | Runs pytest from the root, collecting testpaths = tests from pyproject.toml. |  | not measured |  |  | pytest | unit |  |  |  | tests/test_console.py:36 |  |  |
| builds | rich |  |  | . | uv, build | convention | dichiarato | pyproject.toml:50 | build-backend = "uv_build" | Builds the sdist and wheel of rich with the uv_build backend. | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml:52"}]}` | not measured |  |  |  |  |  | No workflow or script of the repository builds or publishes the package. |  |  |  |  |
| builds | rich |  |  | . | make, docs | project | dichiarato | Makefile:14 | docs: | Builds the HTML documentation through the docs target of the root Makefile. |  | not measured |  |  |  |  |  |  |  |  |  |  |
| builds | rich |  | Makefile | . | cd, docs;, make, html | project | dichiarato | Makefile:15 | cd docs; make html | Changes to docs/ and runs the html target of the Sphinx Makefile. |  | not measured |  | docs/source/conf.py:40 |  |  |  |  |  |  | yes |  |
| builds | rich |  | docs/Makefile | docs | $(SPHINXBUILD), -M, $@, "$(SOURCEDIR)", "$(BUILDDIR)", $(SPHINXOPTS), $(O) | project | dichiarato | docs/Makefile:20 | $(SPHINXBUILD) -M $@ | Runs sphinx-build in make mode for the requested target (html, latexpdf, ...) from docs/source into docs/build. | `{"env": [{"name": "SPHINXBUILD", "at": "docs/Makefile:7"}, {"name": "SPHINXOPTS", "at": "docs/Makefile:6"}, {"name": "O", "at": "docs/Makefile:20"}]}` | not measured |  | docs/source/conf.py:40 |  |  |  | docs/Makefile:6-9 define SPHINXOPTS, SPHINXBUILD (default sphinx-build), SOURCEDIR = source and BUILDDIR = build. |  |  | yes |  |
| builds | rich |  | docs/make.bat | docs | %SPHINXBUILD%, -M, %1, %SOURCEDIR%, %BUILDDIR%, %SPHINXOPTS%, %O% | project | dichiarato | docs/make.bat:28 | %SPHINXBUILD% -M %1 %SOURCEDIR% %BUILDDIR% %SPHINXOPTS% %O% | Windows batch equivalent of the Sphinx Makefile. | `{"env": [{"name": "SPHINXBUILD", "at": "docs/make.bat:7"}, {"name": "SPHINXOPTS", "at": "docs/make.bat:28"}, {"name": "O", "at": "docs/make.bat:28"}]}` | not measured |  | docs/source/conf.py:40 |  |  |  |  |  |  | yes |  |
| builds | rich |  | tox.ini | docs | sphinx-build, -M, html, source, build | project | dichiarato | tox.ini:50 | sphinx-build -M html source build | Builds the HTML documentation inside the tox docs environment. | `{"files": [{"name": "docs/requirements.txt", "at": "tox.ini:48"}]}` | not measured |  | docs/source/conf.py:40 |  |  |  |  |  |  |  |  |
| starts | rich | Demo CLI |  | . | python, -m, rich | project | dichiarato | README.md:57 | python -m rich | Prints the feature test card of Rich with its render timings. |  | not measured | yes | rich/__main__.py:209 |  |  |  | A one-shot demo in the terminal; it listens on no port. docs/source/introduction.rst:38 documents the same command. |  |  |  |  |
| starts | rich | Demo CLI |  | . | python, -m, rich.diagnose | project | dichiarato | .github/ISSUE_TEMPLATE/bug_report.md:42 | python -m rich.diagnose | Prints a report of the console, the Windows console features and the terminal environment variables. |  | not measured | yes | rich/diagnose.py:38 |  |  |  | One-shot report asked for in bug reports; it listens on no port. |  |  |  |  |
| starts | rich |  |  | . | python, -m, rich.spinner | project | dichiarato | README.md:306 | python -m rich.spinner | Shows every spinner animation of Rich. |  | not measured | yes | rich/spinner.py:117 |  |  |  |  |  |  |  |  |
| starts | rich |  |  | . | python, -m, rich.tree | project | dichiarato | README.md:323 | python -m rich.tree | Shows a demonstration tree. |  | not measured | yes | rich/tree.py:204 |  |  |  |  |  |  |  |  |
| starts | rich | Examples |  | examples | python, justify.py | project | dichiarato | examples/README.md:3 | python justify.py | Runs one example script, here justify.py; every script of examples/ runs the same way. |  | not measured | yes | examples/justify.py:1 |  |  |  | Rich must be installed first (examples/README.md:3); columns.py, file_progress.py and downloader.py need the network, attrs.py needs attrs. |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | needs | note | in_daodan | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | rich |  | tools | python, make_width_tables.py | proposal | proposto | Regenerates the Unicode cell width tables of rich/_unicode_data from the installed wcwidth package. | The script is the only writer of rich/_unicode_data and no file says how to run it; it writes to ../rich/_unicode_data, so it runs from tools/, and it imports wcwidth and calls black. | tools/make_width_tables.py:4, tools/make_width_tables.py:14, tools/make_width_tables.py:22 | `{"tools": [{"name": "wcwidth", "at": "tools/make_width_tables.py:4"}, {"name": "black", "at": "tools/make_width_tables.py:22"}]}` | wcwidth is declared by no manifest; the script imports rich.cells, so Rich must be importable. | not measured |  |
| debug | rich | Demo CLI | . | python, -m, pdb, -m, rich | proposal | proposto | Runs the demo test card under the Python debugger. | No debug configuration is declared; pdb is the debugger of the Python standard library and runs a module with -m, so it needs nothing beyond the start command. | README.md:57, rich/__main__.py:209 |  |  | not measured | yes |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TERM | Terminal type: chooses the color system, and dumb or unknown turn terminal features off. | no | rich | tests, starts | rich/console.py:802, rich/console.py:980 | no |  | `[{"where": "script", "at": "Makefile:2", "how": "literal"}, {"where": "script", "at": "Makefile:4", "how": "literal"}, {"where": "script", "at": "tox.ini:23", "how": "reference"}]` |  |
| COLORTERM | truecolor or 24bit selects 24-bit color. | no | rich | tests, starts | rich/console.py:799 | no |  |  |  |
| NO_COLOR | A non-empty value turns color off. | no | rich | tests, starts | rich/console.py:722 | no |  |  | color output can be turned off |
| FORCE_COLOR | A non-empty value forces terminal mode on and an empty value forces it off, even when the output is not a tty. | no | rich | tests, starts | rich/console.py:958 | no |  |  |  |
| TTY_COMPATIBLE | 1 or 0 forces terminal mode on or off. | no | rich | tests, starts | rich/console.py:949 | no |  |  |  |
| TTY_INTERACTIVE | 1 or 0 forces interactive mode on or off. | no | rich | tests, starts | rich/console.py:725 | no |  |  |  |
| COLUMNS | Console width when none is given. | no | rich | tests, starts | rich/console.py:679, rich/console.py:1024 | no |  |  |  |
| LINES | Console height when none is given. | no | rich | tests, starts | rich/console.py:683, rich/console.py:1027 | no |  |  |  |
| JUPYTER_COLUMNS | Console width inside Jupyter. | no | rich | tests, starts | rich/console.py:654 | no |  |  |  |
| JUPYTER_LINES | Console height inside Jupyter. | no | rich | tests, starts | rich/console.py:660 | no |  |  |  |
| DATABRICKS_RUNTIME_VERSION | When set, the console behaves as inside Jupyter (Databricks notebooks). | no | rich | tests, starts | rich/console.py:509 | no |  |  |  |
| UNICODE_VERSION | Unicode version of the cell width table; latest when unset or invalid. | no | rich | tests, starts | rich/_unicode_data/__init__.py:61 | no | rich/_unicode_data/__init__.py:61 |  |  |
| CLICOLOR | Shown by the diagnose report; Rich does not otherwise read it. | no | rich | starts | rich/diagnose.py:32 | no |  |  |  |
| JPY_PARENT_PID | Shown by the diagnose report. | no | rich | starts | rich/diagnose.py:32 | no |  |  |  |
| TERM_PROGRAM | Shown by the diagnose report. | no | rich | starts | rich/diagnose.py:32 | no |  |  |  |
| VSCODE_VERBOSE_LOGGING | Shown by the diagnose report. | no | rich | starts | rich/diagnose.py:32 | no |  |  |  |
| PYTHONDONTWRITEBYTECODE | Stops Python writing bytecode files in the tox test environments. | no | rich | tests | tox.ini:25 | no |  | `[{"where": "script", "at": "tox.ini:25", "how": "literal"}]` |  |
| PYTHONUNBUFFERED | Unbuffered output in the tox test environments. | no | rich | tests | tox.ini:26 | no |  | `[{"where": "script", "at": "tox.ini:26", "how": "literal"}]` |  |
| SPHINXBUILD | Path of sphinx-build used by the documentation build. | no | rich | builds | docs/Makefile:7, docs/make.bat:7 | no | docs/Makefile:7 |  |  |
| SPHINXOPTS | Extra options for sphinx-build. | no | rich | builds | docs/Makefile:6, docs/make.bat:28 | no | docs/Makefile:6 |  |  |
| O | Shortcut for extra sphinx-build options, passed after SPHINXOPTS (docs/Makefile:18). | no | rich | builds | docs/Makefile:20, docs/make.bat:28 | no |  |  |  |
| OS | Named in env_vars of the coverage upload to tag the report; the workflow does not set it. | no | rich | tests | .github/workflows/pythonpackage.yml:40 | no |  |  |  |
| PYTHON | Named in env_vars of the coverage upload to tag the report; the workflow does not set it. | no | rich | tests | .github/workflows/pythonpackage.yml:40 | no |  |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The emoji table generation (tools/make_emoji.py) is not a flow. | tools/make_emoji.py:11 writes _emoji_codes.py in the current working directory, not into rich/; how the file reaches rich/_emoji_codes.py and was reformatted is not written in the repository. |
| The network calls of three examples are not nodes: examples/columns.py:25 (randomuser.me), examples/file_progress.py:7 (textualize.io) and examples/downloader.py:50 (any URL given on the command line). | Demonstration scripts only; the library itself makes no network call. |
| Paged output (Console.pager, rich/pager.py) is not a flow. | rich/pager.py:21 hands the text to pydoc.pager, which chooses an external pager program outside the repository. |
| The 44 other module demos (if __name__ == "__main__" blocks in rich/*.py, such as python -m rich.spinner and python -m rich.tree, README.md:306 and README.md:323) are not nodes of their own. | Each is a short manual demonstration inside a library module; they are part of the modules that hold them. |
| Publishing of the benchmark dashboard (asv publish, then copy to the rich-benchmarks repository) and of releases to PyPI. | benchmarks/README.md:25-29 describes a manual copy to another repository, and no workflow or script of this repository uploads the package; both happen outside the checkout. |
| The asv build command (asv.conf.json:14-15) cannot work at this commit. | It runs pip install poetry and python setup.py build, but there is no setup.py; the project is built by uv_build. |
| The root make.bat cannot work at this commit. | It is a Sphinx batch file with SOURCEDIR=source (make.bat:10), and there is no source/ folder at the root; docs/make.bat is the working one. |
| The IPython extension (%load_ext rich, rich/_extension.py:4) and the IPython traceback path (rich/traceback.py:199) are not separate flows. | They install the same display and exception hooks as the Pretty REPL output and Exception traceback flows, inside an IPython kernel. |

### Of the graph

| what | class |
| --- | --- |
| tests are listed one entry per file (63 files, 721 test functions counted by their def lines in tests_in_file), not one per test; parametrized cases are not expanded | not_enumerated |
| 42 more modules of rich/ end with an if __name__ == "__main__" demo (46 in all, four listed under main); they are manual demonstrations, not entry points of the product | not_enumerated |
| rich/_unicode_data/__init__.py:84 imports the width table module by a name built from the Unicode version (import_module), so no static import reaches rich/_unicode_data/unicode*.py | dynamic_import |
| rich/_unicode_data/unicode*.py and _versions.py are generated by tools/make_width_tables.py from wcwidth; rich/_emoji_codes.py by tools/make_emoji.py from emoji, written to the working directory (tools/make_emoji.py:11) | generated_code |
| tools/make_width_tables.py:4 imports wcwidth and tools/make_emoji.py:2 imports emoji; neither is declared by pyproject.toml | dependency_outside_manifest |
| the root make.bat sets SOURCEDIR=source (make.bat:10) and there is no source/ folder; asv.conf.json:15 runs python setup.py build and there is no setup.py | missing_file |
| rich/_windows.py, rich/_win32_console.py and rich/_windows_renderer.py call the Win32 console API through ctypes and run only on Windows | platform_code |
| no HTTP routes: rich is a library; its outputs are the terminal, Jupyter and files the caller names | note |
| the secret passed as token to the codecov action (.github/workflows/pythonpackage.yml:36) was masked and not read | not_read |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| rich | the rich library is not started | rich is imported by Python programs; only its demos (python -m rich and module demos) and the example scripts run, as one-shot programs. | not_started |
|  | nothing starts the whole system together | Rich is one library with demos and examples; there is no set of parts that run together. | not_started |
| rich | the Demo CLI interface has no test that drives it from a terminal | tests/test_card.py:29 renders make_test_card in process and tests/test_console.py:1006 pipes python -m rich into head inside the unit suite; nothing drives the demo as a person sees it. | no_ui_tests |
| rich | the Examples interface has no tests | no test imports or runs a script of examples/. | no_ui_tests |
| rich | no debug command for the example scripts | no debug configuration is declared; each script can be run under python -m pdb like the Demo CLI proposal, but the reference proposes it once. | no_debug |
| rich | format, lint, type check, spelling, security scan, benchmark and issue commands | make format-check (Makefile:6), make format (Makefile:8), make typecheck (Makefile:10), make typecheck-report (Makefile:12), tox lint env (tox.ini:41-42), pre-commit hooks (.pre-commit-config.yaml), codespell (.github/workflows/codespell.yml:9), CodeQL (.github/workflows/codeql.yml:36), faqtory suggest (.github/workflows/newissue.yml:19), gh api graphql (.github/workflows/readmechanged.yml:24), asv run, asv publish and asv preview (benchmarks/README.md:15-26) are none of the five kinds. | other_kind |
| rich | the root make.bat cannot build anything at this commit | it is a Sphinx batch file with SOURCEDIR=source (make.bat:10) and there is no source/ folder at the root; docs/make.bat is the working copy. | not_established |
| rich | the asv build command cannot run at this commit | asv.conf.json:14-15 runs pip install poetry and python setup.py build, and there is no setup.py; the project builds with uv_build. | not_established |
| rich | the Read the Docs build has no command words | .readthedocs.yml:8-9 names only the Sphinx configuration and .readthedocs.yml:19-24 the installs; Read the Docs chooses the sphinx-build call. | not_established |
| rich | the name of the secret given to the codecov action | the line .github/workflows/pythonpackage.yml:36 holds a secret reference and was masked, not read. | not_established |
| rich | the system has no login | Rich is a library and its demos and examples run without any account. | no_login |
