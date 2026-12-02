# python-semver (`python-semver`)

Written by `python tests/references/case_pages.py` from the references in `examples/python-semver/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/python-semver/python-semver.git |
| commit | b6e83e3e40d3a7570386e8d694ae8011477a55c1 |
| licence | BSD-3-Clause |
| why | Pure-Python src-layout library with a console CLI (pysemver), dynamic version attribute, optional CPython native backend, PEP 735 dependency groups with uv.lock, pytest/doctest and tox matrix, Sphinx/Read the Docs documentation, and symlinks from tests into docs. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 33 |
| flows | 13 |
| flow steps | 65 |
| modules | 1 |
| entry points | 224 |
| routes joined to callers | 0 |
| external calls | 14 |
| stores | 0 |
| declared commands | 24 |
| proposed commands | 1 |
| environment variables | 6 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| python-semver | altro |  |  |  | Pure-Python Semantic Versioning 2.0.0 library (semver) and pysemver command-line tool, with optional CPython native parsing backend, pytest/doctest suite, Sphinx documentation, and CI/release automation. | src, tests, docs, changelog.d, .github, pyproject.toml, uv.lock, tox.ini, .readthedocs.yaml | `[{"at": "pyproject.toml:18", "has": "name = \"semver\""}, {"at": "README.rst:6", "has": "semantic versioning"}]` |  |  |  |  |  |
| Semver library | funzionalità |  | python-semver |  | The installable Python package semver providing immutable SemVer 2.0.0 version parsing, comparison, matching, compatibility checks, bumping, legacy v2 wrappers, and package metadata. | src/semver/__init__.py, src/semver/version.py, src/semver/_deprecated.py, src/semver/_types.py, src/semver/__about__.py, src/semver/py.typed | `[{"at": "src/semver/__init__.py:4", "has": "A Python module for semantic versioning"}, {"at": "pyproject.toml:111", "has": "package-dir = {\"\" = \"src\"}"}]` |  |  |  |  |  |
| pysemver CLI | applicazione |  | python-semver | Command-line shell | Command-line interface exposed as the pysemver console script and python3 -m semver, offering bump, check, compare, nextver, and --version subcommands over argv, stdout, stderr, and exit codes. | src/semver/cli.py, src/semver/__main__.py | `[{"at": "pyproject.toml:62", "has": "pysemver = \"semver.cli:main\""}, {"at": "src/semver/cli.py:155", "has": "def main("}, {"at": "src/semver/__main__.py:20", "has": "def main("}]` |  |  |  |  |  |
| Test suite | altro |  | python-semver |  | Pytest suite covering library unit behavior, CLI parsing and handlers, deprecation warnings, docstrings, optional native backend fallback, and Sphinx/docstring doctests with branch coverage. | tests, .pytest.ini, .coveragerc | `[{"at": ".pytest.ini:3", "has": "testpaths = tests docs"}, {"at": ".coveragerc:4", "has": "source = semver"}]` |  |  |  |  |  |
| Documentation | altro |  | python-semver |  | Sphinx HTML and manpage documentation, user and migration guides with doctests, runnable example modules, and Read the Docs build configuration. | docs, .readthedocs.yaml, README.rst, CHANGELOG.rst, CONTRIBUTING.rst | `[{"at": "docs/conf.py:80", "has": "project = \"python-semver\""}, {"at": ".readthedocs.yaml:25", "has": "configuration: docs/conf.py"}]` |  |  |  |  |  |
| Packaging and release | altro |  | python-semver |  | Setuptools build metadata, uv lockfile, tox task environments, ruff/mypy/pycodestyle configuration, Towncrier changelog fragments, and release checklist. | pyproject.toml, uv.lock, tox.ini, setup.cfg, MANIFEST.in, Makefile, .ruff.toml, changelog.d, release-procedure.md | `[{"at": "pyproject.toml:13", "has": "build-backend = \"setuptools.build_meta\""}, {"at": "tox.ini:1", "has": "[tox]"}]` |  |  |  |  |  |
| Repository automation | altro |  | python-semver |  | GitHub Actions workflows for testing/linting and CodeQL scanning, Dependabot configuration, and GitHub issue templates. | .github | `[{"at": ".github/workflows/python-testing.yml:2", "has": "name: Python"}, {"at": ".github/workflows/codeql-analysis.yml:12", "has": "name: \"CodeQL\""}]` |  |  |  |  |  |
| Version API | servizio o API |  | Semver library |  | Immutable Version (and VersionInfo alias) class implementing SemVer 2.0.0 parsing (with optional CPython fast-semver-rs-backend acceleration and pure-Python fallback), validation, ordering, expression matching, compatibility checks, bumping, next_version, replacement, and finalization. | src/semver/version.py, src/semver/_types.py | `[{"at": "src/semver/version.py:78", "has": "class Version:"}, {"at": "src/semver/version.py:33", "has": "fast_semver_rs_backend"}]` |  |  |  |  |  |
| Deprecated compatibility API | servizio o API |  | Semver library |  | Top-level legacy semver 2.x functions and CLI re-exports wrapped with @deprecated to emit DeprecationWarning or PendingDeprecationWarning and forward calls to Version and semver.cli. | src/semver/_deprecated.py, src/semver/__init__.py | `[{"at": "src/semver/_deprecated.py:18", "has": "def deprecated("}, {"at": "src/semver/__init__.py:7", "has": "from ._deprecated import ("}]` |  |  |  |  |  |
| Package metadata | altro |  | Semver library |  | Single source of __version__, SEMVER_SPEC_VERSION, author/maintainer metadata, and PEP 561 py.typed marker read by setuptools, Sphinx, and pysemver --version. | src/semver/__about__.py, src/semver/py.typed | `[{"at": "src/semver/__about__.py:19", "has": "__version__ = \"3.1.1\""}, {"at": "src/semver/__about__.py:37", "has": "SEMVER_SPEC_VERSION = \"2.0.0\""}]` |  |  |  |  |  |
| Sphinx documentation build | altro |  | Documentation | Read The Docs | Sphinx build pipeline and Alabaster theme customization generating HTML docs and the pysemver manpage, extracting version metadata from src/semver/__about__.py and API docs via autodoc. | docs/conf.py, docs/Makefile, docs/make.bat, docs/requirements.txt, .readthedocs.yaml, docs/_templates, docs/_static | `[{"at": "docs/conf.py:55", "has": "extensions = ["}, {"at": "docs/Makefile:26", "has": "$(SPHINXBUILD) -M $@"}]` |  |  |  |  |  |
| Documentation sources and examples | altro |  | Documentation |  | ReStructuredText user, migration, CLI, API, and contributor guides (21 docs/ files collected as pytest doctests, plus README.rst), runnable example modules (coerce.py, semverwithvprefix.py), and local fallback intersphinx inventories. | docs/index.rst, docs/api.rst, docs/pysemver.rst, docs/build-semver.rst, docs/install.rst, docs/readme.rst, docs/changelog.rst, docs/changelog-semver3-devel.rst, docs/version-policy.rst, docs/usage, docs/advanced, docs/contribute, docs/migration, docs/inventories, README.rst, CHANGELOG.rst, CONTRIBUTING.rst | `[{"at": "docs/index.rst:1", "has": "Semver \|version\| -- Semantic Versioning"}, {"at": "docs/api.rst:88", "has": ".. autoclass:: semver.version.Version"}]` |  |  |  |  |  |
| Package build and distribution | altro |  | Packaging and release |  | Setuptools build definition, dynamic version hook, optional native extra, PEP 735 dependency groups, uv lockfile, sdist manifest, legacy Makefile, and TestPyPI/PyPI release procedure. | pyproject.toml, uv.lock, MANIFEST.in, Makefile, release-procedure.md | `[{"at": "pyproject.toml:123", "has": "semver.__about__.__version__"}, {"at": "release-procedure.md:107", "has": "uvx tox r -e prepare-dist"}]` |  |  |  |  |  |
| Tox task runner | altro |  | Packaging and release |  | Tox environments for Python 3.10-3.15 pytest runs, ruff linting, mypy type checking, docformatter checks, Sphinx HTML/manpage builds, distribution packaging/verification, and Towncrier changelog generation. | tox.ini, setup.cfg, .ruff.toml | `[{"at": "tox.ini:21", "has": "commands = pytest {posargs:}"}, {"at": ".ruff.toml:22", "has": "select = ["}]` |  |  |  |  |  |
| Changelog fragments | altro |  | Packaging and release |  | Towncrier newsfragment directory and Jinja2 template compiled into CHANGELOG.rst during releases. | changelog.d | `[{"at": "pyproject.toml:159", "has": "directory = \"changelog.d/\""}, {"at": "changelog.d/_template.rst:1", "has": "{% for section, _ in sections.items() %}"}]` |  |  |  |  |  |
| Python testing workflow | altro |  | Repository automation | Github Actions | CI workflow gating runs on changed Python/TOML/setup.cfg/workflow files, running ruff checks on Python 3.10, and running tox pytest suites across Python 3.10-3.15 on Ubuntu and macOS. | .github/workflows/python-testing.yml | `[{"at": ".github/workflows/python-testing.yml:96", "has": "uv run tox run -e checks"}, {"at": ".github/workflows/python-testing.yml:130", "has": "uv run tox run -e"}]` |  |  |  |  |  |
| CodeQL analysis | lavoro a orario |  | Repository automation | Github Actions | Scheduled Friday security analysis and branch/PR workflow running GitHub CodeQL on Python source code. | .github/workflows/codeql-analysis.yml | `[{"at": ".github/workflows/codeql-analysis.yml:21", "has": "cron: '50 16 * * 5'"}, {"at": ".github/workflows/codeql-analysis.yml:67", "has": "github/codeql-action/analyze@v4"}]` |  |  |  |  |  |
| Dependency update settings | altro |  | Repository automation |  | Dependabot schedule checking pip dependencies at the repository root every Friday with up to five open pull requests. | .github/dependabot.yml | `[{"at": ".github/dependabot.yml:8", "has": "package-ecosystem: \"pip\""}]` |  |  |  |  |  |
| Library user | attore | external |  |  | A developer or Python application importing semver to parse, validate, compare, match, or manipulate semantic versions. |  | `[{"at": "README.rst:25", "has": ">>> import semver"}]` | README.rst:25, src/semver/__init__.py:4 |  |  |  |  |
| CLI user | attore | external |  |  | A developer or shell script invoking pysemver or python3 -m semver. |  | `[{"at": "docs/pysemver.rst:17", "has": "pysemver <COMMAND> <OPTION>..."}]` | docs/pysemver.rst:17, src/semver/cli.py:2 |  |  |  |  |
| Maintainer | attore | external |  |  | A contributor or release manager pushing changes, running tests, building documentation, compiling the changelog, and publishing releases. |  | `[{"at": "release-procedure.md:1", "has": "# Release Procedure"}]` | release-procedure.md:1, CONTRIBUTING.rst:6 |  |  |  |  |
| Command-line shell | dispositivo | external |  |  | Terminal or shell environment that executes pysemver or python3 -m semver and consumes stdout, stderr, and exit codes. |  | `[{"at": "docs/pysemver.rst:24", "has": "accessible for shell"}]` | pyproject.toml:62, docs/pysemver.rst:24, src/semver/__main__.py:5 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser displaying the rendered Sphinx HTML documentation hosted on Read the Docs. |  | `[{"at": "docs/_static/css/custom.css:6", "has": "@import url("}]` | docs/_templates/layout.html:4, docs/_static/css/custom.css:6 |  |  |  |  |
| Github Actions | servizio o API | external |  |  | Executes the Python lint/test matrix on Ubuntu and macOS runners and the CodeQL security scan. |  | `[{"at": ".github/workflows/python-testing.yml:113", "has": "os: [\"ubuntu-latest\", \"macos-latest\"]"}]` | .github/workflows/python-testing.yml:2, .github/workflows/codeql-analysis.yml:12 | github.actions | provider | CI and scheduled workflow runner | workflow YAML files triggered by pushes, pull requests, and cron schedule |
| GitHub CodeQL | servizio o API | external |  |  | Analyzes Python code for security vulnerabilities and reports alerts in GitHub Security. |  | `[{"at": ".github/workflows/codeql-analysis.yml:42", "has": "github/codeql-action/init@v4"}]` | .github/workflows/codeql-analysis.yml:42, .github/workflows/codeql-analysis.yml:67 | github.codeql | provider | static security scanner | GitHub Actions codeql-action init, autobuild, and analyze steps |
| Dependabot | servizio o API | external |  |  | Checks Python pip dependencies every Friday and opens update pull requests. |  | `[{"at": ".github/dependabot.yml:11", "has": "interval: \"weekly\""}]` | .github/dependabot.yml:8 | dependabot | provider | automated dependency update bot | settings file read weekly by GitHub Dependabot |
| Read The Docs | servizio o API | external |  |  | Builds and serves python-semver Sphinx documentation and supplies READTHEDOCS_CANONICAL_URL. |  | `[{"at": ".readthedocs.yaml:10", "has": "os: ubuntu-22.04"}, {"at": "docs/conf.py:218", "has": "READTHEDOCS_CANONICAL_URL"}]` | .readthedocs.yaml:6, docs/conf.py:218 | readthedocs | provider | documentation build and hosting platform | YAML build specification exporting docs dependencies and running Sphinx |
| PyPI | servizio o API | external |  |  | Hosts locked development/test/docs/native packages downloaded by uv and pip, and receives published semver wheels and source tarballs. |  | `[{"at": "uv.lock:14", "has": "https://pypi.org/simple"}, {"at": "release-procedure.md:126", "has": "twine upload --verbose --repository semver dist/*"}]` | uv.lock:14, release-procedure.md:126, docs/contribute/release-procedure.rst:123 |  | provider | Python package index for dependency downloads and release publication | HTTPS package resolution by uv/pip and release upload via twine |
| TestPyPI | servizio o API | external |  |  | Receives release candidate sdist and wheel uploads for verification prior to PyPI publication. |  | `[{"at": "release-procedure.md:111", "has": "twine upload --verbose --repository test-semver dist/*"}]` | release-procedure.md:10, release-procedure.md:111, docs/contribute/release-procedure.rst:103 |  | provider | staging Python package index for pre-release checks | HTTPS wheel and sdist upload via twine |
| GitHub | servizio o API | external |  |  | Hosts the python-semver repository, release tags, GitHub Releases, issue/PR links, and the twisted/towncrier git repository installed by tox. |  | `[{"at": "tox.ini:96", "has": "git+https://github.com/twisted/towncrier.git"}, {"at": "release-procedure.md:138", "has": "git push origin x.y.z"}]` | pyproject.toml:49, tox.ini:96, release-procedure.md:138 | github | provider | Git repository host, GitHub Releases platform, and external git dependency source | git push of release tags, GitHub Release creation, and git clone of twisted/towncrier in tox |
| Python documentation | servizio o API | external |  |  | docs.python.org/3 intersphinx mapping resolved when building API documentation. |  | `[{"at": "docs/conf.py:123", "has": "https://docs.python.org/3"}]` | docs/conf.py:123 |  | provider | intersphinx cross-reference inventory for Python 3 | HTTPS objects.inv fetch during Sphinx build with local fallback inventory |
| Pydantic documentation | servizio o API | external |  |  | docs.pydantic.dev/latest/ intersphinx mapping resolved when building advanced Pydantic integration docs. |  | `[{"at": "docs/conf.py:126", "has": "https://docs.pydantic.dev/latest/"}]` | docs/conf.py:126 |  | provider | intersphinx cross-reference inventory for Pydantic | HTTPS objects.inv fetch during Sphinx build with local fallback inventory |
| Google Fonts | servizio o API | external |  |  | Serves Roboto, Roboto Slab, and Roboto Mono fonts imported by docs/_static/css/custom.css. |  | `[{"at": "docs/_static/css/custom.css:6", "has": "fonts.googleapis.com"}]` | docs/_static/css/custom.css:6 |  | provider | web font stylesheet CDN for documentation pages | CSS @import loaded by browsers viewing rendered HTML docs |

## 4. Flows

### CLI version bump

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, pysemver CLI, Version API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | pysemver CLI | pysemver bump <PART> <VERSION> or python3 -m semver bump <PART> <VERSION> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | pysemver CLI | bumped version printed to stdout with exit 0, or stderr error with exit 2 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | pysemver CLI | bump subcommand with target part (major, minor, patch, prerelease, or build) and version string | attiva | src/semver/cli.py:106 | add_parser("bump" |
| 2 | pysemver CLI | Version API | version string parsed into a Version instance and bumped via the mapped method | chiama | src/semver/cli.py:43 | Version.parse(args.version) |
| 3 | Version API | pysemver CLI | new bumped Version object formatted as a string, or ValueError on invalid input | trasferisce | src/semver/cli.py:46 | return str(func()) |
| 4 | pysemver CLI | CLI user | bumped version string on stdout (exit code 0) or error message on stderr (exit code 2) | trasferisce | src/semver/cli.py:169 | print(result) |

### CLI version validation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, pysemver CLI, Version API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | pysemver CLI | pysemver check <VERSION> or python3 -m semver check <VERSION> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | pysemver CLI | exit code 0 if valid, or stderr error and exit code 2 if invalid |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | pysemver CLI | check subcommand with version string | attiva | src/semver/cli.py:122 | "check" |
| 2 | pysemver CLI | Version API | version string validated against the SemVer 2.0.0 grammar | chiama | src/semver/cli.py:57 | Version.is_valid(args.version) |
| 3 | Version API | pysemver CLI | boolean validity outcome | trasferisce | src/semver/version.py:834 | return True |
| 4 | pysemver CLI | CLI user | empty stdout with exit code 0 when valid, or error message on stderr with exit code 2 | trasferisce | src/semver/cli.py:59 | Invalid version |

### CLI version comparison

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, pysemver CLI, Version API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | pysemver CLI | pysemver compare <VERSION1> <VERSION2> or python3 -m semver compare <VERSION1> <VERSION2> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | pysemver CLI | -1, 0, or 1 printed to stdout with exit 0, or stderr error with exit 2 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | pysemver CLI | compare subcommand with two version strings | attiva | src/semver/cli.py:100 | add_parser("compare" |
| 2 | pysemver CLI | Version API | first version parsed and compared against the second version | chiama | src/semver/cli.py:70 | Version.parse(args.version1) |
| 3 | Version API | pysemver CLI | ordering integer (-1, 0, or 1), or ValueError on invalid version | trasferisce | src/semver/cli.py:71 | ver1.compare(args.version2) |
| 4 | pysemver CLI | CLI user | comparison result on stdout (exit code 0) or error message on stderr (exit code 2) | trasferisce | src/semver/cli.py:169 | print(result) |

### CLI next version calculation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, pysemver CLI, Version API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | pysemver CLI | pysemver nextver <VERSION> <PART> or python3 -m semver nextver <VERSION> <PART> |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | pysemver CLI | next version printed to stdout with exit 0, or stderr error with exit 2 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | pysemver CLI | nextver subcommand with version string and target part | attiva | src/semver/cli.py:129 | "nextver" |
| 2 | pysemver CLI | Version API | parsed version and requested part passed to next_version | chiama | src/semver/cli.py:83 | version.next_version(args.part) |
| 3 | Version API | pysemver CLI | next monotonic Version formatted as a string, or ValueError on invalid version or part | trasferisce | src/semver/version.py:556 | getattr(version, "bump_" + part)() |
| 4 | pysemver CLI | CLI user | next version string on stdout (exit code 0) or error message on stderr (exit code 2) | trasferisce | src/semver/cli.py:169 | print(result) |

### CLI version display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CLI user, pysemver CLI, Package metadata |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | pysemver CLI | pysemver --version or python3 -m semver --version |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | pysemver CLI | package name and version printed to stdout with exit 0 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI user | pysemver CLI | --version option | attiva | src/semver/cli.py:95 | "--version" |
| 2 | Package metadata | pysemver CLI | package __version__ string | legge | src/semver/cli.py:18 | from .__about__ import __version__ |
| 3 | pysemver CLI | CLI user | program name and version string on stdout | trasferisce | src/semver/cli.py:95 | "%(prog)s " + __version__ |

### Library version parsing, comparison, and manipulation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Library user, Version API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Version API | Python calls to semver.Version (or VersionInfo) methods |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Version API | parsed, compared, matched, bumped, replaced, or finalized Version result |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Library user | Version API | version strings, bytes, numeric parts, match expressions, or comparison operands | chiama | src/semver/version.py:736 | def parse( |
| 2 | Version API | Library user | immutable Version instances, tuples/dicts, comparison integers, match/compatibility booleans, or ValueError/TypeError | trasferisce | src/semver/version.py:788 | return cls(**matched_version_parts) |

### Deprecated module-level API call

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Library user, Deprecated compatibility API, Version API, pysemver CLI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Deprecated compatibility API | calls to deprecated top-level functions re-exported in semver.__init__ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Deprecated compatibility API | warning emitted and legacy result returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Library user | Deprecated compatibility API | legacy semver 2.x top-level function or CLI wrapper invocation | chiama | src/semver/__init__.py:7 | from ._deprecated import ( |
| 2 | Deprecated compatibility API | Library user | DeprecationWarning or PendingDeprecationWarning emitted at caller frame, plus return value | trasferisce | src/semver/_deprecated.py:71 | warnings.warn_explicit( |
| 3 | Deprecated compatibility API | Version API | forwarded Version parse, compare, match, bump, replace, or finalize call | chiama | src/semver/_deprecated.py:113 | Version.parse(ver1).compare(ver2) |
| 4 | Deprecated compatibility API | pysemver CLI | forwarded CLI helper call (cmd_*, createparser, process, main) | chiama | src/semver/_deprecated.py:399 | cmd_bump = deprecated(cli.cmd_bump |
| 5 | Version API | Deprecated compatibility API | computed version string, dict, int, or bool | trasferisce | src/semver/_deprecated.py:142 | Version.parse(version).to_dict() |
| 6 | pysemver CLI | Deprecated compatibility API | CLI parser, subcommand output, or exit code | trasferisce | src/semver/_deprecated.py:411 | main = deprecated(cli.main |

### Continuous integration test and lint run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Python testing workflow, PyPI, Tox task runner, Test suite, Semver library, pysemver CLI, Documentation sources and examples |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Python testing workflow | push or pull_request to master or main changing pyproject.toml, setup.cfg, *.py, or .github/workflows/*.yml |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Python testing workflow | pass or fail status of lint checks and 12 OS/Python test matrix jobs |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | push or pull request on master/main modifying Python, TOML, setup.cfg, or workflow files | attiva | .github/workflows/python-testing.yml:7 | branches: [ "master", "main" ] |
| 2 | Github Actions | Python testing workflow | check-files gate, Python 3.10 checks job, and 12-job Python 3.10-3.15 Ubuntu/macOS test matrix | attiva | .github/workflows/python-testing.yml:106 | python-version: ["3.10", |
| 3 | Python testing workflow | PyPI | locked development, test, optional native extra, and tox packages downloaded via uv | usa | .github/workflows/python-testing.yml:92 | uv sync --all-extras --group gh-action |
| 4 | Python testing workflow | Tox task runner | tox checks (ruff) and per-Python-version test runs | attiva | .github/workflows/python-testing.yml:130 | uv run tox run -e |
| 5 | Tox task runner | Test suite | pytest invocation with coverage and doctests | attiva | tox.ini:21 | commands = pytest {posargs:} |
| 6 | Test suite | Semver library | unit, optional native backend, deprecation, and docstring checks | chiama | tests/test_semver.py:3 | from semver import Version |
| 7 | Test suite | pysemver CLI | CLI argument parser, subcommand, main, and __main__ tests | chiama | tests/test_pysemver-cli.py:13 | main, |
| 8 | Documentation sources and examples | Test suite | 21 ReStructuredText doctest files and symlinked example modules (coerce.py, semverwithvprefix.py) | legge | .pytest.ini:3 | testpaths = tests docs |

### CodeQL security scan

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Github Actions, CodeQL analysis, GitHub CodeQL, Semver library, pysemver CLI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | CodeQL analysis | 16:50 UTC every Friday |
| evento del repository | CodeQL analysis | push to maint/v2 or release/*, or pull request to master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub CodeQL | CodeQL security scanning results uploaded to GitHub |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | CodeQL analysis | weekly Friday 16:50 UTC cron schedule, push to maint/v2 or release/*, or pull request to master | attiva | .github/workflows/codeql-analysis.yml:21 | cron: '50 16 * * 5' |
| 2 | Semver library | CodeQL analysis | library Python source files scanned by CodeQL | legge | .github/workflows/codeql-analysis.yml:31 | language: [ 'python' ] |
| 3 | pysemver CLI | CodeQL analysis | CLI Python source files scanned by CodeQL | legge | .github/workflows/codeql-analysis.yml:31 | language: [ 'python' ] |
| 4 | CodeQL analysis | GitHub CodeQL | CodeQL Python database initialization, autobuild, and analysis upload | usa | .github/workflows/codeql-analysis.yml:67 | github/codeql-action/analyze@v4 |

### Weekly Python dependency updates

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Dependabot, Dependency update settings, Package build and distribution, PyPI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | weekly on Friday |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | Dependabot | up to 5 open pull requests proposing pip dependency updates |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependency update settings | Dependabot | weekly Friday pip ecosystem schedule, labels, and PR limit | legge | .github/dependabot.yml:8 | package-ecosystem: "pip" |
| 2 | Package build and distribution | Dependabot | dependency manifests and constraints in / | legge | .github/dependabot.yml:9 | directory: "/" |
| 3 | PyPI | Dependabot | latest available package versions | legge | .github/dependabot.yml:11 | interval: "weekly" |

### Documentation build and hosting

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Read The Docs, Sphinx documentation build, Package build and distribution, Package metadata, Semver library, pysemver CLI, Documentation sources and examples, PyPI, Python documentation, Pydantic documentation, Google Fonts, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Sphinx documentation build | Read the Docs build triggered on repository changes, or local tox -e docs / make -C docs html |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Read The Docs | updated HTML documentation published at python-semver.readthedocs.io |
| shown value | Browser | rendered Sphinx HTML documentation pages styled with Google Fonts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Read The Docs | repository update triggering documentation build | attiva | .readthedocs.yaml:6 | version: 2 |
| 2 | Read The Docs | Sphinx documentation build | pre_install/post_install/pre_build jobs and Sphinx HTML build with READTHEDOCS_CANONICAL_URL | attiva | .readthedocs.yaml:21 | make -C docs html |
| 3 | Package build and distribution | Sphinx documentation build | docs dependency group exported via uv export --only-group docs | legge | .readthedocs.yaml:17 | uv export --only-group docs |
| 4 | Sphinx documentation build | PyPI | uv and Sphinx documentation packages installed with pip | usa | .readthedocs.yaml:16 | pip install uv |
| 5 | Package metadata | Sphinx documentation build | __version__ extracted from src/semver/__about__.py | legge | docs/conf.py:89 | find_version(SRC_DIR / "semver/__about__.py") |
| 6 | Semver library | Sphinx documentation build | docstrings and type annotations extracted via sphinx.ext.autodoc | legge | docs/api.rst:84 | .. automodule:: semver.version |
| 7 | pysemver CLI | Sphinx documentation build | CLI module docstrings extracted via sphinx.ext.autodoc | legge | docs/api.rst:59 | .. automodule:: semver.cli |
| 8 | Documentation sources and examples | Sphinx documentation build | ReStructuredText pages, API stubs, README/CHANGELOG includes, and fallback intersphinx inventories | legge | docs/conf.py:77 | master_doc = "index" |
| 9 | Python documentation | Sphinx documentation build | Python 3 intersphinx object inventory | legge | docs/conf.py:123 | https://docs.python.org/3 |
| 10 | Pydantic documentation | Sphinx documentation build | Pydantic intersphinx object inventory | legge | docs/conf.py:126 | https://docs.pydantic.dev/latest/ |
| 11 | Sphinx documentation build | Read The Docs | rendered HTML documentation site | trasferisce | .readthedocs.yaml:25 | configuration: docs/conf.py |
| 12 | Read The Docs | Browser | hosted HTML documentation pages and custom.css | trasferisce | docs/conf.py:205 | html_css_files = ["css/custom.css"] |
| 13 | Browser | Google Fonts | Roboto, Roboto Slab, and Roboto Mono CSS font import | usa | docs/_static/css/custom.css:6 | fonts.googleapis.com |

### Changelog compilation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Tox task runner, Changelog fragments, Documentation sources and examples, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Tox task runner | uvx tox r -e changelog or uvx tox r -e changelog -- build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Documentation sources and examples | CHANGELOG.rst updated and consumed newsfragments removed from changelog.d/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Tox task runner | tox changelog draft or build command | attiva | release-procedure.md:81 | uvx tox r -e changelog -- build |
| 2 | Tox task runner | GitHub | towncrier installed from twisted/towncrier.git | usa | tox.ini:96 | git+https://github.com/twisted/towncrier.git |
| 3 | Changelog fragments | Tox task runner | ReStructuredText newsfragments and _template.rst from changelog.d/ | legge | pyproject.toml:159 | directory = "changelog.d/" |
| 4 | Tox task runner | Documentation sources and examples | compiled release notes prepended to CHANGELOG.rst | scrive | pyproject.toml:158 | filename = "CHANGELOG.rst" |

### Package build and release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Tox task runner, Package build and distribution, Package metadata, TestPyPI, PyPI, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Tox task runner | uvx tox r -e prepare-dist (or uv build), followed by twine upload and git tag push |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | TestPyPI | staging wheel and sdist uploaded for verification |
| state change | PyPI | release wheel and sdist published |
| state change | GitHub | annotated release tag pushed and GitHub Release created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Tox task runner | prepare-dist command to build and validate distributions | attiva | release-procedure.md:107 | uvx tox r -e prepare-dist |
| 2 | Package metadata | Package build and distribution | dynamic package version semver.__about__.__version__ | legge | pyproject.toml:123 | semver.__about__.__version__ |
| 3 | Tox task runner | Package build and distribution | pyproject-build and twine check dist/* | attiva | tox.ini:87 | pyproject-build |
| 4 | Package build and distribution | TestPyPI | staging source tarball and wheel uploaded with twine | trasferisce | release-procedure.md:111 | twine upload --verbose --repository test-semver dist/* |
| 5 | Package build and distribution | PyPI | verified source tarball and wheel published with twine | trasferisce | release-procedure.md:126 | twine upload --verbose --repository semver dist/* |
| 6 | Maintainer | GitHub | annotated release git tag and GitHub Release notes | trasferisce | release-procedure.md:138 | git push origin x.y.z |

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
| python-package | . | pyproject.toml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | cli | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| semver | . | uv | pyproject.toml | uv.lock | python, makefile, batch, markup, css | `[{"tool": "python", "version": ">=3.10", "declared_in": "pyproject.toml:17"}, {"tool": "python", "version": "3.10", "declared_in": ".github/workflows/python-testing.yml:88"}, {"tool": "python", "version": "3.10, 3.11, 3.12, 3.13, 3.14, 3.15", "declared_in": ".github/workflows/python-testing.yml:106"}, {"tool": "python", "version": "3.10, 3.11, 3.12, 3.13, 3.14, 3.15", "declared_in": "tox.ini:4"}, {"tool": "python", "version": "3.11", "declared_in": ".readthedocs.yaml:12"}]` | python, argparse, setuptools, setuptools-scm, uv, fast-semver-rs-backend, pytest, pytest-cov, coverage, tox, tox-gh-actions, ruff, mypy, pyright, docformatter, pycodestyle, black, sphinx, sphinx-argparse, sphinx-autodoc-typehints, alabaster, jinja, towncrier, twine, build, packaging, restructuredtext, make, github-actions, codeql, dependabot, readthedocs | `{"command": "pysemver", "symbol": "src/semver/cli.py::main", "declared_in": "pyproject.toml:62"}` | `{"command": "uv run tox run -e ${{ matrix.python-version }}", "declared_in": ".github/workflows/python-testing.yml:130", "runner": "pytest", "source": "ci"}` |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | servizio o API | .github/workflows/python-testing.yml:2, .github/workflows/codeql-analysis.yml:12 | github.actions | .github/workflows/python-testing.yml, .github/workflows/codeql-analysis.yml |  |
|  | servizio o API | .github/workflows/codeql-analysis.yml:42, .github/workflows/codeql-analysis.yml:67 | github.codeql | .github/workflows/codeql-analysis.yml |  |
|  | servizio o API | .github/dependabot.yml:8 | dependabot | .github/dependabot.yml |  |
|  | servizio o API | .readthedocs.yaml:6, docs/conf.py:218 | readthedocs | .readthedocs.yaml, docs/conf.py |  |
|  | servizio o API | pyproject.toml:49, tox.ini:96, release-procedure.md:138 | github | tox.ini:96, docs/conf.py:114, release-procedure.md:138 | https://github.com/python-semver/python-semver |
| PyPI | servizio o API | uv.lock:14, release-procedure.md:126, docs/contribute/release-procedure.rst:123 |  | .github/workflows/python-testing.yml:92, .github/workflows/python-testing.yml:126, .readthedocs.yaml:16, release-procedure.md:126 | https://pypi.org |
| TestPyPI | servizio o API | release-procedure.md:10, release-procedure.md:111, docs/contribute/release-procedure.rst:103 |  | release-procedure.md:111, docs/contribute/release-procedure.rst:103 | https://test.pypi.org |
| Python documentation | servizio o API | docs/conf.py:123 |  | docs/conf.py:123 | https://docs.python.org/3 |
| Pydantic documentation | servizio o API | docs/conf.py:126 |  | docs/conf.py:126 | https://docs.pydantic.dev/latest/ |
| Google Fonts | servizio o API | docs/_static/css/custom.css:6 |  | docs/_static/css/custom.css:6 | https://fonts.googleapis.com |

## 9. Entry points

### route

None.

### main

| module | declared_in | symbol | at | how |
| --- | --- | --- | --- | --- |
| semver | pyproject.toml:62 | src/semver/cli.py::main | src/semver/cli.py:155 | console script pysemver = semver.cli:main |
| semver |  | src/semver/__main__.py::main | src/semver/__main__.py:20 | python3 -m semver or direct wheel invocation (src/semver/__main__.py:28) |

### command

| module | what | symbol | at | handler |
| --- | --- | --- | --- | --- |
| semver | pysemver compare <VERSION1> <VERSION2> | src/semver/cli.py::cmd_compare | src/semver/cli.py:100 | src/semver/cli.py::cmd_compare |
| semver | pysemver bump major <VERSION> | src/semver/cli.py::cmd_bump | src/semver/cli.py:112 | src/semver/cli.py::cmd_bump |
| semver | pysemver bump minor <VERSION> | src/semver/cli.py::cmd_bump | src/semver/cli.py:113 | src/semver/cli.py::cmd_bump |
| semver | pysemver bump patch <VERSION> | src/semver/cli.py::cmd_bump | src/semver/cli.py:114 | src/semver/cli.py::cmd_bump |
| semver | pysemver bump prerelease <VERSION> | src/semver/cli.py::cmd_bump | src/semver/cli.py:115 | src/semver/cli.py::cmd_bump |
| semver | pysemver bump build <VERSION> | src/semver/cli.py::cmd_bump | src/semver/cli.py:116 | src/semver/cli.py::cmd_bump |
| semver | pysemver check <VERSION> | src/semver/cli.py::cmd_check | src/semver/cli.py:121 | src/semver/cli.py::cmd_check |
| semver | pysemver nextver <VERSION> <PART> | src/semver/cli.py::cmd_nextver | src/semver/cli.py:128 | src/semver/cli.py::cmd_nextver |

### library_api

| module | what | symbol | at | exported_in |
| --- | --- | --- | --- | --- |
| semver | Immutable SemVer 2.0.0 class (parse, is_valid, compare, match, is_compatible, bump_*, next_version, replace, finalize_version, to_tuple, to_dict) | src/semver/version.py::Version | src/semver/version.py:78 | src/semver/__init__.py:30 |
| semver | Compatibility alias for Version | src/semver/version.py::VersionInfo | src/semver/version.py:878 | src/semver/__init__.py:30 |
| semver | Pending-deprecated top-level compare(ver1, ver2) | src/semver/_deprecated.py::compare | src/semver/_deprecated.py:91 |  |
| semver | Deprecated top-level parse(version) returning dict | src/semver/_deprecated.py::parse | src/semver/_deprecated.py:117 |  |
| semver | Deprecated top-level parse_version_info(version) | src/semver/_deprecated.py::parse_version_info | src/semver/_deprecated.py:146 |  |
| semver | Deprecated top-level match(version, match_expr) | src/semver/_deprecated.py::match | src/semver/_deprecated.py:174 |  |
| semver | Deprecated top-level max_ver(ver1, ver2) | src/semver/_deprecated.py::max_ver | src/semver/_deprecated.py:202 |  |
| semver | Deprecated top-level min_ver(ver1, ver2) | src/semver/_deprecated.py::min_ver | src/semver/_deprecated.py:221 |  |
| semver | Deprecated top-level format_version(...) | src/semver/_deprecated.py::format_version | src/semver/_deprecated.py:240 |  |
| semver | Deprecated top-level bump_major(version) | src/semver/_deprecated.py::bump_major | src/semver/_deprecated.py:262 |  |
| semver | Deprecated top-level bump_minor(version) | src/semver/_deprecated.py::bump_minor | src/semver/_deprecated.py:280 |  |
| semver | Deprecated top-level bump_patch(version) | src/semver/_deprecated.py::bump_patch | src/semver/_deprecated.py:298 |  |
| semver | Deprecated top-level bump_prerelease(version, token='rc') | src/semver/_deprecated.py::bump_prerelease | src/semver/_deprecated.py:316 |  |
| semver | Deprecated top-level bump_build(version, token='build') | src/semver/_deprecated.py::bump_build | src/semver/_deprecated.py:335 |  |
| semver | Deprecated top-level finalize_version(version) | src/semver/_deprecated.py::finalize_version | src/semver/_deprecated.py:354 |  |
| semver | Deprecated top-level replace(version, **parts) | src/semver/_deprecated.py::replace | src/semver/_deprecated.py:376 |  |
| semver | Deprecated top-level re-export of semver.cli.cmd_bump | src/semver/_deprecated.py::cmd_bump | src/semver/_deprecated.py:399 |  |
| semver | Deprecated top-level re-export of semver.cli.cmd_check | src/semver/_deprecated.py::cmd_check | src/semver/_deprecated.py:400 |  |
| semver | Deprecated top-level re-export of semver.cli.cmd_compare | src/semver/_deprecated.py::cmd_compare | src/semver/_deprecated.py:401 |  |
| semver | Deprecated top-level re-export of semver.cli.cmd_nextver | src/semver/_deprecated.py::cmd_nextver | src/semver/_deprecated.py:404 |  |
| semver | Deprecated top-level re-export of semver.cli.createparser | src/semver/_deprecated.py::createparser | src/semver/_deprecated.py:407 |  |
| semver | Deprecated top-level re-export of semver.cli.process | src/semver/_deprecated.py::process | src/semver/_deprecated.py:410 |  |
| semver | Deprecated top-level re-export of semver.cli.main | src/semver/_deprecated.py::main | src/semver/_deprecated.py:411 |  |
| semver | Package version string read dynamically by setuptools, Sphinx, and pysemver --version | src/semver/__about__.py::__version__ | src/semver/__about__.py:19 |  |
| semver | Implemented Semantic Versioning specification version (2.0.0) | src/semver/__about__.py::SEMVER_SPEC_VERSION | src/semver/__about__.py:37 |  |

### scheduled

| module | what | at | cron | every |
| --- | --- | --- | --- | --- |
| semver | CodeQL Python security scan workflow | .github/workflows/codeql-analysis.yml:21 | 50 16 * * 5 |  |
| semver | Dependabot weekly pip dependency updates | .github/dependabot.yml:10 |  | weekly on friday |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| semver | tests/test_bump.py:15 | tests/test_bump.py::test_should_bump_major | pytest |
| semver | tests/test_bump.py:19 | tests/test_bump.py::test_should_bump_minor | pytest |
| semver | tests/test_bump.py:23 | tests/test_bump.py::test_should_bump_patch | pytest |
| semver | tests/test_bump.py:27 | tests/test_bump.py::test_should_versioninfo_bump_major_and_minor | pytest |
| semver | tests/test_bump.py:33 | tests/test_bump.py::test_should_versioninfo_bump_minor_and_patch | pytest |
| semver | tests/test_bump.py:40 | tests/test_bump.py::test_should_versioninfo_bump_patch_and_prerelease | pytest |
| semver | tests/test_bump.py:47 | tests/test_bump.py::test_should_versioninfo_bump_patch_and_prerelease_with_token | pytest |
| semver | tests/test_bump.py:54 | tests/test_bump.py::test_should_versioninfo_bump_prerelease_and_build | pytest |
| semver | tests/test_bump.py:61 | tests/test_bump.py::test_should_versioninfo_bump_prerelease_and_build_with_token | pytest |
| semver | tests/test_bump.py:68 | tests/test_bump.py::test_should_versioninfo_bump_multiple | pytest |
| semver | tests/test_bump.py:78 | tests/test_bump.py::test_should_versioninfo_bump_prerelease_with_empty_str | pytest |
| semver | tests/test_bump.py:85 | tests/test_bump.py::test_should_versioninfo_bump_prerelease_with_none | pytest |
| semver | tests/test_bump.py:92 | tests/test_bump.py::test_should_versioninfo_bump_prerelease_nonnumeric | pytest |
| semver | tests/test_bump.py:99 | tests/test_bump.py::test_should_versioninfo_bump_prerelease_nonnumeric_nine | pytest |
| semver | tests/test_bump.py:106 | tests/test_bump.py::test_should_versioninfo_bump_prerelease_bump_patch | pytest |
| semver | tests/test_bump.py:113 | tests/test_bump.py::test_should_versioninfo_bump_patch_and_prerelease_bump_patch | pytest |
| semver | tests/test_bump.py:120 | tests/test_bump.py::test_should_versioninfo_bump_build_with_empty_str | pytest |
| semver | tests/test_bump.py:127 | tests/test_bump.py::test_should_versioninfo_bump_build_with_none | pytest |
| semver | tests/test_bump.py:134 | tests/test_bump.py::test_should_ignore_extensions_for_bump | pytest |
| semver | tests/test_bump.py:147 | tests/test_bump.py::test_should_bump_prerelease | pytest |
| semver | tests/test_bump.py:152 | tests/test_bump.py::test_should_ignore_build_on_prerelease_bump | pytest |
| semver | tests/test_bump.py:166 | tests/test_bump.py::test_next_version_matches_literal_prerelease_token_family | pytest |
| semver | tests/test_bump.py:180 | tests/test_bump.py::test_next_version_rejects_invalid_prerelease_token | pytest |
| semver | tests/test_bump.py:186 | tests/test_bump.py::test_next_version_preserves_empty_token_semantics | pytest |
| semver | tests/test_bump.py:199 | tests/test_bump.py::test_next_version_ignores_token_for_main_parts | pytest |
| semver | tests/test_bump.py:212 | tests/test_bump.py::test_should_bump_build | pytest |
| semver | tests/test_bump.py:225 | tests/test_bump.py::test_should_bump_numeric_only_prerelease | pytest |
| semver | tests/test_bump_build_digitless.py:24 | tests/test_bump_build_digitless.py::test_bump_build_digitless_metadata_should_append_0 | pytest |
| semver | tests/test_bump_build_digitless.py:34 | tests/test_bump_build_digitless.py::test_bump_build_digitless_metadata_should_return_new_version | pytest |
| semver | tests/test_bump_build_digitless.py:43 | tests/test_bump_build_digitless.py::test_bump_build_digitless_multi_identifier_should_append_0 | pytest |
| semver | tests/test_bump_build_digitless.py:49 | tests/test_bump_build_digitless.py::test_bump_build_numeric_ending_unchanged | pytest |
| semver | tests/test_bump_build_digitless.py:57 | tests/test_bump_build_digitless.py::test_bump_build_token_ignored_for_existing_digitless_build | pytest |
| semver | tests/test_bump_build_digitless.py:68 | tests/test_bump_build_digitless.py::test_bump_build_digitless_bump_is_repeatable | pytest |
| semver | tests/test_bump_build_digitless.py:74 | tests/test_bump_build_digitless.py::test_bump_build_no_build_uses_token_unchanged | pytest |
| semver | tests/test_bump_token_validation.py:26 | tests/test_bump_token_validation.py::test_bump_build_rejects_invalid_token | pytest |
| semver | tests/test_bump_token_validation.py:43 | tests/test_bump_token_validation.py::test_bump_prerelease_rejects_invalid_token | pytest |
| semver | tests/test_bump_token_validation.py:50 | tests/test_bump_token_validation.py::test_bump_prerelease_rejects_numeric_leading_zero_segment | pytest |
| semver | tests/test_bump_token_validation.py:66 | tests/test_bump_token_validation.py::test_bump_build_still_accepts_valid_tokens | pytest |
| semver | tests/test_bump_token_validation.py:80 | tests/test_bump_token_validation.py::test_bump_prerelease_still_accepts_valid_tokens | pytest |
| semver | tests/test_bump_token_validation.py:93 | tests/test_bump_token_validation.py::test_bump_methods_still_accept_empty_and_none | pytest |
| semver | tests/test_compare.py:7 | tests/test_compare.py::test_should_compare_long_numeric_prerelease | pytest |
| semver | tests/test_compare.py:29 | tests/test_compare.py::test_should_order_long_numeric_prereleases | pytest |
| semver | tests/test_compare.py:37 | tests/test_compare.py::test_should_ignore_build_and_preserve_release_order_with_long_prerelease | pytest |
| semver | tests/test_compare.py:60 | tests/test_compare.py::test_should_preserve_constructor_prerelease_comparison | pytest |
| semver | tests/test_compare.py:70 | tests/test_compare.py::test_should_reject_noncanonical_prerelease_when_parsing | pytest |
| semver | tests/test_compare.py:78 | tests/test_compare.py::test_should_preserve_eager_invalid_unicode_digit_error | pytest |
| semver | tests/test_compare.py:83 | tests/test_compare.py::test_should_compare_core_before_invalid_prerelease | pytest |
| semver | tests/test_compare.py:100 | tests/test_compare.py::test_should_get_less | pytest |
| semver | tests/test_compare.py:117 | tests/test_compare.py::test_should_get_greater | pytest |
| semver | tests/test_compare.py:124 | tests/test_compare.py::test_should_raise_value_error_for_invalid_value | pytest |
| semver | tests/test_compare.py:129 | tests/test_compare.py::test_should_follow_specification_comparison | pytest |
| semver | tests/test_compare.py:157 | tests/test_compare.py::test_should_compare_rc_builds | pytest |
| semver | tests/test_compare.py:164 | tests/test_compare.py::test_should_compare_release_candidate_with_release | pytest |
| semver | tests/test_compare.py:177 | tests/test_compare.py::test_should_say_equal_versions_are_equal | pytest |
| semver | tests/test_compare.py:185 | tests/test_compare.py::test_should_compare_versions_with_build_and_release | pytest |
| semver | tests/test_compare.py:198 | tests/test_compare.py::test_should_ignore_builds_on_compare | pytest |
| semver | tests/test_compare.py:202 | tests/test_compare.py::test_should_get_more_rc1 | pytest |
| semver | tests/test_compare.py:206 | tests/test_compare.py::test_should_compare_prerelease_with_numbers_and_letters | pytest |
| semver | tests/test_compare.py:213 | tests/test_compare.py::test_should_compare_version_info_objects | pytest |
| semver | tests/test_compare.py:243 | tests/test_compare.py::test_should_compare_version_dictionaries | pytest |
| semver | tests/test_compare.py:282 | tests/test_compare.py::test_should_compare_version_tuples | pytest |
| semver | tests/test_compare.py:311 | tests/test_compare.py::test_should_compare_version_list | pytest |
| semver | tests/test_compare.py:340 | tests/test_compare.py::test_should_compare_version_string | pytest |
| semver | tests/test_compare.py:360 | tests/test_compare.py::test_should_not_allow_to_compare_invalid_versionstring | pytest |
| semver | tests/test_compare.py:368 | tests/test_compare.py::test_should_not_allow_to_compare_version_with_int | pytest |
| semver | tests/test_compare.py:378 | tests/test_compare.py::test_should_compare_prerelease_and_build_with_numbers | pytest |
| semver | tests/test_compare.py:386 | tests/test_compare.py::test_direct_compare_with_collections | pytest |
| semver | tests/test_compare.py:407 | tests/test_compare.py::test_direct_compare_with_invalid_type | pytest |
| semver | tests/test_compare_invalid_operands.py:31 | tests/test_compare_invalid_operands.py::test_equality_with_malformed_collection_is_false | pytest |
| semver | tests/test_compare_invalid_operands.py:45 | tests/test_compare_invalid_operands.py::test_ordering_with_malformed_collection_raises_clean_typeerror | pytest |
| semver | tests/test_compare_invalid_operands.py:57 | tests/test_compare_invalid_operands.py::test_valid_collection_operands_still_compare | pytest |
| semver | tests/test_deprecated_functions.py:59 | tests/test_deprecated_functions.py::test_should_raise_deprecation_warnings | pytest |
| semver | tests/test_deprecated_functions.py:69 | tests/test_deprecated_functions.py::test_deprecated_deco_without_argument | pytest |
| semver | tests/test_deprecated_functions.py:78 | tests/test_deprecated_functions.py::test_deprecated_message_uses_the_remove_text | pytest |
| semver | tests/test_deprecated_functions.py:90 | tests/test_deprecated_functions.py::test_deprecated_message_names_the_function_when_no_replacement_given | pytest |
| semver | tests/test_docstrings.py:35 | tests/test_docstrings.py::test_fordocstrings | pytest |
| semver | tests/test_format.py:17 | tests/test_format.py::test_should_finalize_version | pytest |
| semver | tests/test_format.py:21 | tests/test_format.py::test_should_correctly_format_version | pytest |
| semver | tests/test_format.py:29 | tests/test_format.py::test_parse_method_for_version_info | pytest |
| semver | tests/test_format.py:64 | tests/test_format.py::test_repr | pytest |
| semver | tests/test_immutable.py:4 | tests/test_immutable.py::test_immutable_major | pytest |
| semver | tests/test_immutable.py:9 | tests/test_immutable.py::test_immutable_minor | pytest |
| semver | tests/test_immutable.py:14 | tests/test_immutable.py::test_immutable_patch | pytest |
| semver | tests/test_immutable.py:19 | tests/test_immutable.py::test_immutable_prerelease | pytest |
| semver | tests/test_immutable.py:24 | tests/test_immutable.py::test_immutable_build | pytest |
| semver | tests/test_immutable.py:29 | tests/test_immutable.py::test_immutable_unknown_attribute | pytest |
| semver | tests/test_index.py:26 | tests/test_index.py::test_version_info_should_be_accessed_with_index | pytest |
| semver | tests/test_index.py:54 | tests/test_index.py::test_version_info_should_be_accessed_with_slice_object | pytest |
| semver | tests/test_index.py:76 | tests/test_index.py::test_version_info_should_throw_index_error | pytest |
| semver | tests/test_index.py:92 | tests/test_index.py::test_version_info_should_throw_index_error_when_negative_index | pytest |
| semver | tests/test_index.py:106 | tests/test_index.py::test_version_accepts_index_protocol | pytest |
| semver | tests/test_index.py:115 | tests/test_index.py::test_invalid_version_index_type | pytest |
| semver | tests/test_issue484.py:19 | tests/test_issue484.py::test_token_switch_preserves_version_order | pytest |
| semver | tests/test_issue484.py:27 | tests/test_issue484.py::test_issue_484_rc3_to_rc4 | pytest |
| semver | tests/test_issue484.py:33 | tests/test_issue484.py::test_issue_484_rc9_to_rc10 | pytest |
| semver | tests/test_issue484.py:41 | tests/test_issue484.py::test_issue_484_dot_style_unchanged | pytest |
| semver | tests/test_issue484.py:47 | tests/test_issue484.py::test_issue_484_different_token | pytest |
| semver | tests/test_issue484.py:53 | tests/test_issue484.py::test_issue_484_custom_token | pytest |
| semver | tests/test_issue484.py:59 | tests/test_issue484.py::test_issue_484_old_style_drops_build | pytest |
| semver | tests/test_match.py:6 | tests/test_match.py::test_should_match_simple | pytest |
| semver | tests/test_match.py:10 | tests/test_match.py::test_should_no_match_simple | pytest |
| semver | tests/test_match.py:22 | tests/test_match.py::test_should_match_not_equal | pytest |
| semver | tests/test_match.py:34 | tests/test_match.py::test_should_match_equal_by_default | pytest |
| semver | tests/test_match.py:49 | tests/test_match.py::test_should_not_raise_value_error_for_expected_match_expression | pytest |
| semver | tests/test_match.py:58 | tests/test_match.py::test_should_raise_value_error_for_unexpected_match_expression | pytest |
| semver | tests/test_match.py:64 | tests/test_match.py::test_should_raise_value_error_for_invalid_match_expression | pytest |
| semver | tests/test_match.py:80 | tests/test_match.py::test_should_match_inclusive_operators_at_the_boundary | pytest |
| semver | tests/test_max-min.py:6 | tests/test_max-min.py::test_should_get_max | pytest |
| semver | tests/test_max-min.py:10 | tests/test_max-min.py::test_should_get_max_same | pytest |
| semver | tests/test_max-min.py:14 | tests/test_max-min.py::test_should_get_min | pytest |
| semver | tests/test_max-min.py:18 | tests/test_max-min.py::test_should_get_min_same | pytest |
| semver | tests/test_max-min.py:42 | tests/test_max-min.py::test_prerelease_order | pytest |
| semver | tests/test_next_version_legacy_order.py:25 | tests/test_next_version_legacy_order.py::test_next_legacy_counter_preserves_order | pytest |
| semver | tests/test_next_version_legacy_order.py:35 | tests/test_next_version_legacy_order.py::test_repeated_legacy_bumps_preserve_order_and_subclass | pytest |
| semver | tests/test_optional_native_backend.py:14 | tests/test_optional_native_backend.py::test_optional_backend_is_available_without_changing_public_objects | pytest |
| semver | tests/test_optional_native_backend.py:24 | tests/test_optional_native_backend.py::test_optional_backend_is_not_used_for_python_only_optional_parts | pytest |
| semver | tests/test_parsing.py:51 | tests/test_parsing.py::test_should_parse_version | pytest |
| semver | tests/test_parsing.py:101 | tests/test_parsing.py::test_should_parse_version_with_optional_minor_and_patch | pytest |
| semver | tests/test_parsing.py:106 | tests/test_parsing.py::test_parse_version_info_str_hash | pytest |
| semver | tests/test_parsing.py:141 | tests/test_parsing.py::test_should_parse_zero_prerelease | pytest |
| semver | tests/test_parsing.py:147 | tests/test_parsing.py::test_should_raise_value_error_for_zero_prefixed_versions | pytest |
| semver | tests/test_parsing.py:152 | tests/test_parsing.py::test_equal_versions_have_equal_hashes | pytest |
| semver | tests/test_parsing.py:166 | tests/test_parsing.py::test_parse_method_for_version_info | pytest |
| semver | tests/test_parsing.py:172 | tests/test_parsing.py::test_next_version_with_invalid_parts | pytest |
| semver | tests/test_parsing.py:214 | tests/test_parsing.py::test_next_version_with_versioninfo | pytest |
| semver | tests/test_pysemver-cli.py:40 | tests/test_pysemver-cli.py::test_should_parse_cli_arguments | pytest |
| semver | tests/test_pysemver-cli.py:102 | tests/test_pysemver-cli.py::test_should_process_parsed_cli_arguments | pytest |
| semver | tests/test_pysemver-cli.py:108 | tests/test_pysemver-cli.py::test_should_process_print | pytest |
| semver | tests/test_pysemver-cli.py:115 | tests/test_pysemver-cli.py::test_should_process_raise_error | pytest |
| semver | tests/test_pysemver-cli.py:122 | tests/test_pysemver-cli.py::test_should_raise_systemexit_when_called_with_empty_arguments | pytest |
| semver | tests/test_pysemver-cli.py:127 | tests/test_pysemver-cli.py::test_should_raise_systemexit_when_bump_iscalled_with_empty_arguments | pytest |
| semver | tests/test_pysemver-cli.py:132 | tests/test_pysemver-cli.py::test_should_process_check_iscalled_with_valid_version | pytest |
| semver | tests/test_pysemver-cli.py:140 | tests/test_pysemver-cli.py::test_main_file_should_call_cli_main | pytest |
| semver | tests/test_pysemver-cli.py:154 | tests/test_pysemver-cli.py::test_should_return_documented_error_code_for_invalid_version | pytest |
| semver | tests/test_replace.py:25 | tests/test_replace.py::test_replace_method_replaces_requested_parts | pytest |
| semver | tests/test_replace.py:29 | tests/test_replace.py::test_replace_raises_TypeError_for_invalid_keyword_arg | pytest |
| semver | tests/test_replace.py:44 | tests/test_replace.py::test_should_return_versioninfo_with_replaced_parts | pytest |
| semver | tests/test_replace.py:48 | tests/test_replace.py::test_replace_raises_ValueError_for_non_numeric_values | pytest |
| semver | tests/test_replace.py:55 | tests/test_replace.py::test_replace_preserves_constructor_type_error | pytest |
| semver | tests/test_semver.py:11 | tests/test_semver.py::test_should_private_increment_string | pytest |
| semver | tests/test_semver.py:24 | tests/test_semver.py::test_should_not_allow_negative_numbers | pytest |
| semver | tests/test_semver.py:29 | tests/test_semver.py::test_should_versioninfo_to_dict | pytest |
| semver | tests/test_semver.py:35 | tests/test_semver.py::test_should_versioninfo_to_tuple | pytest |
| semver | tests/test_semver.py:41 | tests/test_semver.py::test_version_info_should_be_iterable | pytest |
| semver | tests/test_semver.py:51 | tests/test_semver.py::test_should_be_able_to_use_strings_as_major_minor_patch | pytest |
| semver | tests/test_semver.py:61 | tests/test_semver.py::test_using_non_numeric_string_as_major_minor_patch_throws | pytest |
| semver | tests/test_semver.py:70 | tests/test_semver.py::test_should_be_able_to_use_integers_as_prerelease_build | pytest |
| semver | tests/test_semver.py:77 | tests/test_semver.py::test_should_versioninfo_isvalid | pytest |
| semver | tests/test_semver.py:91 | tests/test_semver.py::test_is_valid_bytes | pytest |
| semver | tests/test_semver.py:95 | tests/test_semver.py::test_versioninfo_compare_should_raise_when_passed_invalid_value | pytest |
| semver | tests/test_semver.py:110 | tests/test_semver.py::test_should_succeed_compatible_match | pytest |
| semver | tests/test_semver.py:128 | tests/test_semver.py::test_should_fail_compatible_match | pytest |
| semver | tests/test_semver.py:142 | tests/test_semver.py::test_should_fail_with_incompatible_type_for_compatible_match | pytest |
| semver | tests/test_semver.py:148 | tests/test_semver.py::test_should_succeed_with_compatible_subclass_for_is_compatible | pytest |
| semver | tests/test_semver.py:162 | tests/test_semver.py::test_should_ignore_build_metadata_in_is_compatible | pytest |
| semver | tests/test_strict_parsing.py:20 | tests/test_strict_parsing.py::test_parse_rejects_non_semver_characters | pytest |
| semver | tests/test_strict_parsing.py:26 | tests/test_strict_parsing.py::test_optional_parse_rejects_non_semver_characters | pytest |
| semver | tests/test_strict_parsing.py:32 | tests/test_strict_parsing.py::test_is_valid_rejects_non_semver_characters | pytest |
| semver | tests/test_subclass.py:5 | tests/test_subclass.py::test_subclass_from_versioninfo | pytest |
| semver | tests/test_subclass.py:23 | tests/test_subclass.py::test_replace_from_subclass | pytest |
| semver | tests/test_subclass.py:57 | tests/test_subclass.py::test_compare_with_subclass | pytest |
| semver | tests/test_typeerror-274.py:5 | tests/test_typeerror-274.py::test_should_work_with_string_and_bytes | pytest |
| semver | tests/test_typeerror-274.py:12 | tests/test_typeerror-274.py::test_should_not_work_with_invalid_args | pytest |

### doctest

| kind | module | at | runner | examples |
| --- | --- | --- | --- | --- |
| ReStructuredText doctests (--doctest-glob='*.rst'; outside default testpaths = tests docs) | semver | README.rst:25 | pytest | 13 |
| module docstring doctests (--doctest-modules; outside default testpaths = tests docs) | semver | src/semver/_deprecated.py:106 | pytest | 28 |
| module docstring doctests (--doctest-modules; outside default testpaths = tests docs) | semver | src/semver/version.py:267 | pytest | 31 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/advanced/convert-pypi-to-semver.rst:67 | pytest | 26 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/advanced/create-subclasses-from-version.rst:28 | pytest | 6 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/advanced/deal-with-invalid-versions.rst:33 | pytest | 2 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/contribute/doc-semver.rst:50 | pytest | 1 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/migration/replace-deprecated-functions.rst:38 | pytest | 24 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/access-parts-of-a-version.rst:15 | pytest | 9 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/access-parts-through-index.rst:21 | pytest | 8 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/check-compatible-semver-version.rst:30 | pytest | 25 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/check-valid-semver-version.rst:13 | pytest | 2 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/compare-versions-through-expression.rst:27 | pytest | 4 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/compare-versions.rst:14 | pytest | 20 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/convert-version-into-different-types.rst:18 | pytest | 5 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/create-a-version.rst:30 | pytest | 14 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/determine-version-equality.rst:12 | pytest | 10 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/get-min-and-max-of-multiple-versions.rst:20 | pytest | 6 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/increase-parts-of-a-version_prereleases.rst:16 | pytest | 8 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/parse-version-string.rst:7 | pytest | 2 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/raise-parts-of-a-version.rst:34 | pytest | 13 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/replace-parts-of-a-version.rst:9 | pytest | 4 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/semver-version.rst:6 | pytest | 1 |
| ReStructuredText doctests (--doctest-glob='*.rst') | semver | docs/usage/semver_org-version.rst:9 | pytest | 1 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| PyPI | uv sync downloads locked packages and optional native extra for the CI checks job | .github/workflows/python-testing.yml:92 |
| PyPI | uv sync and uv pip install download locked packages, optional native extra, tox, and tox-gh-actions for CI tests | .github/workflows/python-testing.yml:126 |
| github.actions | uses astral-sh/setup-uv and actions/checkout on Ubuntu and macOS runners | .github/workflows/python-testing.yml:82 |
| github.codeql | initializes, autobuilds, and uploads Python CodeQL security analysis | .github/workflows/codeql-analysis.yml:67 |
| dependabot | weekly Friday check of pip dependencies in / against PyPI | .github/dependabot.yml:8 |
| PyPI | pip install uv and pip install -r requirements-docs.txt during Read the Docs build | .readthedocs.yaml:16 |
| readthedocs | builds and publishes Sphinx documentation from docs/conf.py | .readthedocs.yaml:25 |
| Python documentation | Sphinx intersphinx fetches Python 3 objects.inv (falling back to docs/inventories/python-objects.inv) | docs/conf.py:123 |
| Pydantic documentation | Sphinx intersphinx fetches Pydantic objects.inv (falling back to docs/inventories/pydantic.inv) | docs/conf.py:126 |
| Google Fonts | CSS @import loads Roboto, Roboto Slab, and Roboto Mono fonts in browsers viewing rendered docs | docs/_static/css/custom.css:6 |
| github | tox changelog environment installs towncrier from git+https://github.com/twisted/towncrier.git | tox.ini:96 |
| TestPyPI | twine upload publishes built sdist and wheel to TestPyPI for staging verification | release-procedure.md:111 |
| PyPI | twine upload publishes verified sdist and wheel to PyPI | release-procedure.md:126 |
| github | maintainer pushes annotated release tag to GitHub and publishes GitHub Release | release-procedure.md:138 |

## 12. Stores

None.

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
| environment variable | docs/conf.py:218 | READTHEDOCS_CANONICAL_URL | docs/conf.py:218, docs/conf.py:219 | sets Sphinx html_baseurl on Read the Docs |  |
| environment variable set by tox | tox.ini:28 | PIP_DISABLE_PIP_VERSION_CHECK |  |  | 1 |
| environment variable exported by docs/Makefile | docs/Makefile:15 | PYTHONPATH | docs/Makefile:15 | prepends ../src so Sphinx autodoc imports semver from source |  |
| Makefile and batch override variable | docs/Makefile:6, docs/make.bat:7 | SPHINXBUILD | docs/Makefile:19, docs/Makefile:26, docs/make.bat:7, docs/make.bat:16, docs/make.bat:29, docs/make.bat:33 |  | sphinx-build / python -msphinx |
| Makefile and batch override variable | docs/Makefile:5, docs/make.bat:29 | SPHINXOPTS | docs/Makefile:19, docs/Makefile:26, docs/make.bat:29, docs/make.bat:33 |  |  |
| Makefile shortcut variable for Sphinx options | docs/Makefile:19 | O | docs/Makefile:19, docs/Makefile:26 |  |  |
| console script entry point | pyproject.toml:62 | project.scripts.pysemver |  |  | semver.cli:main |
| dynamic version attribute | pyproject.toml:123 | tool.setuptools.dynamic.version | src/semver/__about__.py:19 |  | semver.__about__.__version__ |
| optional CPython native backend extra | pyproject.toml:57 | project.optional-dependencies.native | src/semver/version.py:33 |  | fast-semver-rs-backend>=0.1.1; platform_python_implementation == 'CPython' |
| Twine upload credentials file outside repository | release-procedure.md:16, docs/contribute/release-procedure.rst:105 | ~/.pypirc |  |  |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | needs | in_daodan | before | shell | note | runner | scope | configured_in | from_docs | also_in | port |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | semver |  |  | . | uv, python, install, 3.10 | ci | dichiarato | .github/workflows/python-testing.yml:88 | uv python install 3.10 | Installs Python 3.10 for the CI checks job. | `{"tools": [{"name": "uv", "at": ".github/workflows/python-testing.yml:82"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | semver |  |  | . | uv, sync, --all-extras, --group, gh-action | ci | dichiarato | .github/workflows/python-testing.yml:92 | uv sync --all-extras --group gh-action | Installs the project, optional native extra, and gh-action dependency group from uv.lock. | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml:104"}, {"name": "uv.lock", "at": "uv.lock:1"}], "tools": [{"name": "uv", "at": ".github/workflows/python-testing.yml:82"}]}` | not measured | `[{"root": ".", "argv": ["uv", "python", "install", "3.10"], "declared_in": ".github/workflows/python-testing.yml:88"}]` |  |  |  |  |  |  |  |  |
| prepares | semver |  |  | . | uv, python, install, ${{ matrix.python-version }} | ci | dichiarato | .github/workflows/python-testing.yml:122 | uv python install ${{ matrix.python-version }} | Installs the matrix Python interpreter (3.10 through 3.15) for the CI tests job. | `{"tools": [{"name": "uv", "at": ".github/workflows/python-testing.yml:119"}]}` | not measured |  | yes |  |  |  |  |  |  |  |
| prepares | semver |  |  | . | uv, sync, --all-extras, --dev | ci | dichiarato | .github/workflows/python-testing.yml:126 | uv sync --all-extras --dev | Syncs the project and optional native extra (passing --dev) for CI testing. | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml:56"}, {"name": "uv.lock", "at": "uv.lock:1"}], "tools": [{"name": "uv", "at": ".github/workflows/python-testing.yml:119"}]}` | not measured | `[{"root": ".", "argv": ["uv", "python", "install", "${{ matrix.python-version }}"], "declared_in": ".github/workflows/python-testing.yml:122"}]` |  | pyproject.toml defines a devel group (pyproject.toml:95) rather than a dev group, so --dev selects no declared dependency group and the next step installs tox and tox-gh-actions explicitly. |  |  |  |  |  |  |
| prepares | semver |  |  | . | uv, pip, install, tox, tox-gh-actions | ci | dichiarato | .github/workflows/python-testing.yml:127 | uv pip install tox tox-gh-actions | Installs tox and tox-gh-actions into the CI test environment. | `{"tools": [{"name": "uv", "at": ".github/workflows/python-testing.yml:119"}]}` | not measured | `[{"root": ".", "argv": ["uv", "python", "install", "${{ matrix.python-version }}"], "declared_in": ".github/workflows/python-testing.yml:122"}, {"root": ".", "argv": ["uv", "sync", "--all-extras", "--dev"], "declared_in": ".github/workflows/python-testing.yml:126"}]` |  |  |  |  |  |  |  |  |
| tests | semver |  |  | . | uv, run, tox, run, -e, ${{ matrix.python-version }} | ci | dichiarato | .github/workflows/python-testing.yml:130 | uv run tox run -e ${{ matrix.python-version }} | Runs the tox pytest suite (unit tests, CLI tests, and doctests with coverage) for each matrix Python version. | `{"files": [{"name": "tox.ini", "at": "tox.ini:1"}, {"name": ".pytest.ini", "at": ".pytest.ini:1"}], "tools": [{"name": "uv", "at": ".github/workflows/python-testing.yml:119"}]}` | not measured | `[{"root": ".", "argv": ["uv", "python", "install", "${{ matrix.python-version }}"], "declared_in": ".github/workflows/python-testing.yml:122"}, {"root": ".", "argv": ["uv", "sync", "--all-extras", "--dev"], "declared_in": ".github/workflows/python-testing.yml:126"}, {"root": ".", "argv": ["uv", "pip", "install", "tox", "tox-gh-actions"], "declared_in": ".github/workflows/python-testing.yml:127"}]` | yes |  | pytest | unit | tox.ini:21 |  |  |  |
| prepares | semver |  |  | . | pip, install, uv | ci | dichiarato | .readthedocs.yaml:16 | pip install uv | Installs uv on the Read the Docs build container. | `{"tools": [{"name": "python", "at": ".readthedocs.yaml:12"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | semver |  |  | . | uv, export, --only-group, docs, --no-hashes, --no-color, >, requirements-docs.txt | ci | dichiarato | .readthedocs.yaml:17 | uv export --only-group docs --no-hashes --no-color > requirements-docs.txt | Exports the locked docs dependency group from uv.lock to requirements-docs.txt for Read the Docs. | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml:89"}, {"name": "uv.lock", "at": "uv.lock:1"}], "commands": [{"name": "pip install uv", "at": ".readthedocs.yaml:16"}]}` | not measured | `[{"root": ".", "argv": ["pip", "install", "uv"], "declared_in": ".readthedocs.yaml:16"}]` | yes |  |  |  |  |  |  |  |
| prepares | semver |  |  | . | pip, install, -r, requirements-docs.txt | ci | dichiarato | .readthedocs.yaml:19 | pip install -r requirements-docs.txt | Installs Sphinx and documentation extensions exported for Read the Docs. |  | not measured | `[{"root": ".", "argv": ["pip", "install", "uv"], "declared_in": ".readthedocs.yaml:16"}, {"root": ".", "argv": ["uv", "export", "--only-group", "docs", "--no-hashes", "--no-color", ">", "requirements-docs.txt"], "declared_in": ".readthedocs.yaml:17"}]` |  |  |  |  |  |  |  |  |
| builds | semver |  |  | . | make, -C, docs, html | ci | dichiarato | .readthedocs.yaml:21 | make -C docs html | Builds the Sphinx HTML documentation in the Read the Docs pre_build step. | `{"env": [{"name": "READTHEDOCS_CANONICAL_URL", "at": "docs/conf.py:218"}], "files": [{"name": "docs/Makefile", "at": "docs/Makefile:1"}, {"name": "docs/conf.py", "at": ".readthedocs.yaml:25"}], "tools": [{"name": "make", "at": ".readthedocs.yaml:21"}]}` | not measured | `[{"root": ".", "argv": ["pip", "install", "uv"], "declared_in": ".readthedocs.yaml:16"}, {"root": ".", "argv": ["uv", "export", "--only-group", "docs", "--no-hashes", "--no-color", ">", "requirements-docs.txt"], "declared_in": ".readthedocs.yaml:17"}, {"root": ".", "argv": ["pip", "install", "-r", "requirements-docs.txt"], "declared_in": ".readthedocs.yaml:19"}]` |  |  |  |  | docs/conf.py:1 |  |  |  |
| prepares | semver |  |  | . | uv, sync, --group, devel | project | dichiarato | release-procedure.md:38 | uv sync --group devel | Syncs the local virtual environment with all development dependency groups. | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml:95"}, {"name": "uv.lock", "at": "uv.lock:1"}], "tools": [{"name": "uv", "at": "release-procedure.md:34"}]}` | not measured |  |  |  |  |  | pyproject.toml:95 | yes |  |  |
| tests | semver |  | tox.ini | . | pytest, {posargs:} | project | dichiarato | tox.ini:21 | commands = pytest {posargs:} | Runs pytest inside tox across tests/ and docs/ (including doctests and branch coverage). | `{"files": [{"name": ".pytest.ini", "at": ".pytest.ini:1"}, {"name": ".coveragerc", "at": ".coveragerc:1"}]}` | not measured |  |  |  | pytest | unit | .pytest.ini:1 |  |  |  |
| tests | semver |  |  | . | pytest | project | dichiarato | .pytest.ini:1 | [pytest] | Runs the pytest suite, CLI tests, and doctests directly with the options in .pytest.ini. | `{"files": [{"name": ".pytest.ini", "at": ".pytest.ini:1"}, {"name": ".coveragerc", "at": ".coveragerc:1"}]}` | not measured |  |  |  | pytest | unit |  |  |  |  |
| tests | semver |  |  | . | tox | project | dichiarato | tox.ini:2 | envlist = | Runs the default tox environments (checks and py310 through py315, skipping missing interpreters). | `{"files": [{"name": "tox.ini", "at": "tox.ini:1"}]}` | not measured |  |  |  | pytest | unit |  |  | docs/contribute/run-test-suite.rst:17 |  |
| builds | semver |  | tox.ini | . | pyproject-build | project | dichiarato | tox.ini:87 | pyproject-build | Builds source distribution and wheel artifacts into dist/ using PEP 517 build inside tox prepare-dist. | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml:8"}, {"name": "MANIFEST.in", "at": "MANIFEST.in:1"}]}` | not measured |  |  |  |  |  | pyproject.toml:8 |  |  |  |
| builds | semver |  |  | . | uvx, tox, r, -e, prepare-dist | project | dichiarato | release-procedure.md:107 | uvx tox r -e prepare-dist | Runs the prepare-dist tox environment to build sdist and wheel and validate them with twine check. | `{"files": [{"name": "tox.ini", "at": "tox.ini:79"}, {"name": "pyproject.toml", "at": "pyproject.toml:8"}]}` | not measured |  |  | docs/contribute/release-procedure.rst:97 also documents invoking this as tox -e prepare-dist. |  |  | tox.ini:79 | yes |  |  |
| builds | semver |  |  | . | uv, build | project | dichiarato | docs/build-semver.rst:31 | uv build | Builds source tarball and wheel into dist/ using uv. | `{"files": [{"name": "pyproject.toml", "at": "pyproject.toml:8"}], "tools": [{"name": "uv", "at": "docs/build-semver.rst:16"}]}` | not measured |  |  |  |  |  | pyproject.toml:8 | yes |  |  |
| builds | semver |  | tox.ini | . | uvx, make, -C, docs, html | project | dichiarato | tox.ini:66 | uvx make -C docs html | Builds the Sphinx HTML documentation inside the tox docs environment. | `{"files": [{"name": "docs/requirements.txt", "at": "tox.ini:59"}, {"name": "docs/Makefile", "at": "docs/Makefile:1"}]}` | not measured |  |  | Invoked via tox -e docs (docs/contribute/doc-semver.rst:18) or uvx tox r -e docs (release-procedure.md:85). Invokes make via uvx and installs pinned Sphinx packages from docs/requirements.txt (older than pyproject.toml's docs group). |  |  | docs/conf.py:1 |  |  |  |
| builds | semver |  | tox.ini | . | make, -C, docs, man | project | dichiarato | tox.ini:76 | make -C docs man | Builds the pysemver Unix manpage with Sphinx inside the tox man environment. | `{"files": [{"name": "docs/Makefile", "at": "docs/Makefile:1"}, {"name": "docs/pysemver.rst", "at": "docs/conf.py:264"}]}` | not measured |  |  |  |  |  | docs/conf.py:266 |  |  |  |
| builds | semver |  | docs/Makefile | docs | $(SPHINXBUILD), -M, $@, "$(SOURCEDIR)", "$(BUILDDIR)", $(SPHINXOPTS), $(O) | project | dichiarato | docs/Makefile:26 | $(SPHINXBUILD) -M $@ | Dispatches Sphinx build targets (such as html or man) from docs/Makefile with ../src on PYTHONPATH. | `{"env": [{"name": "PYTHONPATH", "at": "docs/Makefile:15"}, {"name": "SPHINXBUILD", "at": "docs/Makefile:6"}, {"name": "SPHINXOPTS", "at": "docs/Makefile:5"}, {"name": "O", "at": "docs/Makefile:26"}]}` | not measured |  | yes |  |  |  | docs/conf.py:1 |  |  |  |
| builds | semver |  | docs/make.bat | docs | %SPHINXBUILD%, -M, %1, %SOURCEDIR%, %BUILDDIR%, %SPHINXOPTS% | project | dichiarato | docs/make.bat:29 | %SPHINXBUILD% -M %1 %SOURCEDIR% %BUILDDIR% %SPHINXOPTS% | Windows batch wrapper dispatching Sphinx documentation build targets. | `{"env": [{"name": "SPHINXBUILD", "at": "docs/make.bat:7"}, {"name": "SPHINXOPTS", "at": "docs/make.bat:29"}]}` | not measured |  | yes |  |  |  | docs/conf.py:1 |  |  |  |
| builds | semver |  | Makefile | . | python, setup.py, sdist, bdist_wheel, --universal | project | dichiarato | Makefile:2 | python setup.py sdist bdist_wheel --universal | Legacy Makefile sdist target attempting to build a source distribution and universal wheel. |  | not measured |  |  | Broken/obsolete: setup.py does not exist in the repository (replaced by pyproject.toml). |  |  |  |  |  |  |
| starts | semver | pysemver CLI |  | . | pysemver | project | dichiarato | pyproject.toml:62 | pysemver = "semver.cli:main" | Invokes the installed pysemver console script (one-shot CLI with subcommands bump, check, compare, nextver, and --version). |  | not measured |  |  | One-shot CLI tool that reads argv, prints to stdout/stderr, and exits; listens on no network port and requires a subcommand or flag. |  |  |  |  |  |  |
| starts | semver | pysemver CLI |  | . | python3, -m, semver | project | dichiarato | src/semver/__main__.py:5 | python3 -m semver | Invokes the pysemver CLI through the semver package __main__ module. |  | not measured |  |  | One-shot CLI invocation without a network port; also supports running an unpacked or zipped wheel directly (src/semver/__main__.py:9). |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | semver | pysemver CLI | . | python3, -m, debugpy, --listen, 5678, --wait-for-client, -m, semver | proposal | proposto | Launches the pysemver CLI under debugpy waiting for a debugger connection on port 5678. | No debug configuration is declared in the repository; debugpy is Python's documented attach convention, using --wait-for-client so the one-shot CLI pauses for a debugger before exiting. | src/semver/__main__.py:5, src/semver/cli.py:155, pyproject.toml:62 | debugpy is not declared in pyproject.toml and must be installed separately; append a subcommand such as check 1.2.3 after semver. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| READTHEDOCS_CANONICAL_URL | Canonical site URL supplied by Read the Docs to populate Sphinx html_baseurl. | no | semver | builds | docs/conf.py:218, docs/conf.py:219 | no | canonical base URL in rendered Sphinx HTML |  |  |
| PIP_DISABLE_PIP_VERSION_CHECK | Disables pip version-check warnings inside tox virtual environments. | no | semver | tests, prepares | tox.ini:28 | no |  |  | `[{"where": "script", "at": "tox.ini:28", "how": "literal"}]` |
| PYTHONPATH | Prepended with ../src by docs/Makefile so Sphinx autodoc imports semver from source. | no | semver | builds | docs/Makefile:15 | no |  | docs/Makefile:15 | `[{"where": "script", "at": "docs/Makefile:15", "how": "reference"}]` |
| SPHINXBUILD | Executable or Python invocation used by docs/Makefile and docs/make.bat to run Sphinx. | no | semver | builds | docs/Makefile:19, docs/Makefile:26, docs/make.bat:7, docs/make.bat:16, docs/make.bat:29, docs/make.bat:33 | no |  | docs/Makefile:6, docs/make.bat:8 | `[{"where": "script", "at": "docs/Makefile:6", "how": "literal"}, {"where": "script", "at": "docs/make.bat:8", "how": "literal"}]` |
| SPHINXOPTS | Optional extra flags forwarded to sphinx-build. | no | semver | builds | docs/Makefile:19, docs/Makefile:26, docs/make.bat:29, docs/make.bat:33 | no |  | docs/Makefile:5 | `[{"where": "script", "at": "docs/Makefile:5", "how": "empty"}]` |
| O | Optional Make shortcut variable forwarded as extra options to sphinx-build in docs/Makefile. | no | semver | builds | docs/Makefile:19, docs/Makefile:26 | no |  |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Optional native Rust backend fast-semver-rs-backend is not a node. | It is an optional CPython package dependency (pyproject.toml:57, src/semver/version.py:33) outside the repository; Version.parse falls back to pure Python when it is absent, when optional_minor_and_patch=True, or on ValueError. |
| No runtime network integrations, databases, queues, or runtime filesystem stores exist. | The semver library and pysemver CLI run purely in memory over Python inputs or argv/stdout/stderr; external services appear only in CI, documentation hosting, and package release workflows under esercizio. |
| Root Makefile sdist target (Makefile:2) is broken. | It invokes python setup.py sdist bdist_wheel --universal, but setup.py does not exist in the repository (replaced by pyproject.toml, as docs/build-semver.rst:14 notes). |
| Release checklists mention .git/workflows/pythonpackage.yml (release-procedure.md:51, docs/contribute/release-procedure.rst:35). | That workflow file does not exist in the checkout; active CI runs from .github/workflows/python-testing.yml. |
| Badge and sidebar hosts in README.rst and docs/conf.py (img.shields.io, badges.gitter.im, isitmaintained.com, libraries.io) are not modeled as external service nodes. | They are static documentation badges and navigation links rather than programmatic calls of the library or build pipeline. |
| Root metadata and repository files (LICENSE.txt, CITATION.cff, CONTRIBUTORS, SUPPORT.md, .editorconfig, .gitignore) and .github/ISSUE_TEMPLATE/ have no dedicated functional nodes. | They are licensing, citation, support, editor, and GitHub issue-form metadata; .github/ISSUE_TEMPLATE/ is covered under Repository automation. |
| tests/coerce.py and tests/semverwithvprefix.py are symlinks into docs/advanced/. | Documentation example code is reused as pytest doctest fixtures via tests/conftest.py:7-8 rather than shipped as part of the semver package. |

### Of the graph

| what | class |
| --- | --- |
| src layout (pyproject.toml:111, pyproject.toml:119) and pytest pythonpath = src tests (.pytest.ini:4): imports of semver resolve under src/ and doctest helpers under tests/ rather than repository root | custom_source_roots |
| dynamic package version: setuptools reads attr semver.__about__.__version__ (pyproject.toml:123) and docs/conf.py:89 parses src/semver/__about__.py via regex; [tool.setuptools_scm] is configured (pyproject.toml:127) while setuptools-scm is commented out in build-system.requires (pyproject.toml:11) yet listed in tox.ini:26 | dynamic_metadata |
| optional native Rust parser fast-semver-rs-backend (pyproject.toml:57, CPython marker) is imported lazily inside try/except ImportError (src/semver/version.py:32-35) and bypassed when absent, when optional_minor_and_patch=True, or on ValueError | optional_dependency |
| dynamic dispatch in CLI and version bumping: src/semver/cli.py:152 calls args.func(args) registered via set_defaults, src/semver/cli.py:45 calls getattr(ver, maptable[...]), and src/semver/version.py:556 calls getattr(version, 'bump_' + part)() | dynamic_dispatch |
| tests/coerce.py and tests/semverwithvprefix.py are git symlinks (mode 120000) to ../docs/advanced/coerce.py and ../docs/advanced/semverwithvprefix.py, injected into pytest doctest_namespace by tests/conftest.py:16-17 | symlinks |
| tests/conftest.py:9 imports packaging.version for doctests, but packaging is not directly declared in pyproject.toml (present only transitively via pytest/tox/build in uv.lock) | dependency_outside_manifest |
| documentation dependency versions disagree: docs/requirements.txt (used by tox.ini:59) pins sphinx==7.0.1, sphinx-argparse==0.4.0, and sphinx-autodoc-typehints==1.24.0, whereas pyproject.toml:89-94 (exported by .readthedocs.yaml:17) declares sphinx<=8.1.3, sphinx-argparse<=0.5.2, and sphinx-autodoc-typehints==3.0.1 | version_disagree |
| stale and missing tooling files: Makefile:2 runs python setup.py sdist bdist_wheel --universal though setup.py does not exist; [tool.black] (pyproject.toml:140) targets py37-py311 while requires-python is >=3.10 and black is undeclared; setup.cfg:7 configures undeclared pycodestyle; release-procedure.md:51 and docs/contribute/release-procedure.rst:35 reference nonexistent .git/workflows/pythonpackage.yml | stale_config |
| no HTTP routes and no runtime stores exist: semver is a pure in-memory Python library and pysemver is a one-shot CLI over argv, stdout, stderr, and exit codes (build-time artifacts are written to CHANGELOG.rst, docs/_build/, and dist/) | note |
| tests/test_pysemver-cli.py imports the deprecated top-level CLI re-exports from semver (src/semver/__init__.py) rather than semver.cli directly, relying on .pytest.ini:6 to ignore DeprecationWarning | indirect_call |
| tox.ini:96 installs towncrier from git+https://github.com/twisted/towncrier.git whereas pyproject.toml:87 pins towncrier==25.8.0 in the changelog dependency group | version_disagree |
| .pytest.ini:3 sets testpaths = tests docs while .pytest.ini:14-15 enables --doctest-glob='*.rst' and --doctest-modules, so doctests in src/semver/version.py, src/semver/_deprecated.py, and root README.rst are not collected by a bare pytest run unless those paths are passed explicitly | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| semver | the semver Python library is not started as a standalone process or service | semver is imported by Python callers; only its pysemver console script / python3 -m semver CLI runs as a one-shot command, and neither listens on a network port | not_started |
| semver | pysemver CLI has no end-to-end subprocess tests invoking the installed console script | tests/test_pysemver-cli.py tests createparser, cmd_*, main, and __main__.main in-process under pytest rather than spawning the pysemver binary in a shell | no_ui_tests |
| semver | no declared debug configuration for semver or pysemver CLI, and no standalone process to debug for the library | no IDE launch config or debug script is declared; only pysemver CLI has a proposed debugpy command (and debugpy is not a declared dependency) | no_debug |
|  | the system has no authentication or login flow | semver is an offline Semantic Versioning library and CLI with no user accounts or credentials | no_login |
| semver | uploading packages to TestPyPI and PyPI via twine upload (release-procedure.md:111, release-procedure.md:126) | requires maintainer API tokens stored in ~/.pypirc outside the repository (release-procedure.md:8-16) | external_account_required |
| semver | lint, type-check, docstring-check, packaging check, changelog, README preview, and release upload commands: uv run tox run -e checks (.github/workflows/python-testing.yml:96), ruff check (tox.ini:53), mypy {posargs:src} (tox.ini:36), docformatter --check --diff {posargs:src} (tox.ini:44), twine check dist/* (tox.ini:88), towncrier {posargs:build --draft} (tox.ini:98), uvx tox r -e changelog / build (release-procedure.md:75, release-procedure.md:81), uvx restview -b README.rst (release-procedure.md:92), restview --long-description (docs/contribute/release-procedure.rst:78), twine upload to TestPyPI/PyPI (release-procedure.md:111, release-procedure.md:126, docs/contribute/release-procedure.rst:103, docs/contribute/release-procedure.rst:123) | linting, static analysis, metadata validation, changelog generation, documentation preview, and release upload are outside the five command kinds | other_kind |
| semver | whether Makefile:2 (python setup.py sdist bdist_wheel --universal) or tox.ini:66 (uvx make -C docs html) succeeds | setup.py does not exist in the repository, and uvx executes Python tools rather than a system make binary; tox.ini:59 also pins older Sphinx packages in docs/requirements.txt than pyproject.toml:89-94 | not_established |
| semver | how tests/conftest.py:9 obtains packaging.version in minimal pytest environments | packaging is imported by tests/conftest.py for doctests but is not declared directly in pyproject.toml's test group (present only transitively via pytest/tox/build in uv.lock) | not_established |
