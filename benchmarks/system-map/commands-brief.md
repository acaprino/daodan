# Brief: the commands of one real case

You write `commands.json` of a real case (`benchmarks/project-model/fixtures/real-CASE/`), beside its `graph.json` and
`system.json`: what a person runs to test, start, build, prepare or debug each module and each interface of the
project, and, where the project declares nothing, what that command should be. Daodan's own output (`find_modules`,
the plan's `alternatives`) will be scored against it, and it is training data: a wrong label is worse than a gap.

The hard rules of [`reference-brief.md`](reference-brief.md) hold: read only, never run the project, no secrets, no
artifacts of Daodan, no delegation. The one program you may run is the checker:
`python real_references.py CASE CHECKOUT`.

```json
{"schema": "daodan/real-commands-expected/v1", "case": "CASE", "commit": "…", "made": "2026-11-29",
 "commands": [], "environment": [], "logins": [], "gaps": []}
```

`case` is the folder's name without `real-`, as in `graph.json`.

## A command

Field names are Daodan's (`daodan/core/commands.py`, `daodan/core/dynamic/__init__.py`). Every sentence you write is
in English, whatever the language of the project; `grade` keeps Daodan's two words.

| Field | Meaning |
| --- | --- |
| `kind` | `tests`, `starts`, `builds` (Daodan's `KINDS`), or two extensions of this reference: `prepares` (what must run before a start or the tests: installing the dependencies, migrations, seeding, code generation) and `debug` |
| `unit` | the module it belongs to: its `name` in `graph.json`, or its `root` where the module has no name; `null` only with `"whole_system": true` |
| `targets` | for `prepares`: the modules it prepares, where they are not only its own `unit` (a root script that generates a client from one module into another) |
| `whole_system` | `true` on a command that starts or tests the whole system together (compose, a root script) |
| `interface` | only for an interface: the name of its node in `system.json` |
| `root` | the folder it runs in, from the project's root (`.` the root) |
| `argv` | the command's words, a list, exactly as the source writes them (a variable stays a variable: `$PORT`); only a secret written in the command is replaced, by `$` and the name of what it sets (`$POSTGRES_PASSWORD`), with a gap `secret_in_source` and a `has` that does not hold it |
| `shell` | `true` where the words make sense only in a shell (`&&`, `$@`, `${{ }}`) |
| `env` | assignments written in front of the command (`{"FASTAPI_ENV": "development"}`), never a secret |
| `runner` | for `tests`: the runner that starts (`pytest`, `vitest`, `playwright`, `go test`, `cargo test`, …) |
| `scope` | for `tests`: `unit`, `integration` or `ui` (a browser or a device drives the interface) |
| `interactive` | `true` where it waits for a person (a test runner's own window) |
| `source` | `ci`, `project`, `convention` or `proposal` (below) |
| `grade` | `dichiarato` for `ci`, `project`, `convention`; `proposto` for `proposal` |
| `declared_in`, `has` | `path:line` of the line that declares it and an exact, short, distinctive piece of that line; required unless `source` is `proposal` |
| `also_in` | the other `path:line` that write the same words with the same source (a second workflow, a second script); a command with other flags is another entry |
| `inside` | the script that holds it, where the command is a line of a script that another entry calls: the call is an entry, and so is each line that does the work (`alembic upgrade head`) |
| `from_docs` | `true` where only documentation writes the command; `configured_in` (`path:line`) where a configuration it uses exists |
| `port`, `port_in` | for `starts`: the port it listens on and the `path:line` that says it (the command, or the proxy, the test configuration or the compose file that names it); a tool's default that no file of the project names is `null`, with a gap `port_not_declared`. On `tests` of an interface: the port of the page under test |
| `ports` | where one start publishes several: `[{"service", "port", "port_in"}]` |
| `surface` | for `starts`, `debug` and `ui` tests of an interface: one of `registry_build.SURFACES` (`web`, `webview`, `desktop`, `android`, `windows`); omit where the target is outside that list (CLI/TUI, iOS/macOS) |
| `launcher` | for a debug configuration that has no command words (`argv` `[]`): `{"tool", "type", "request", …}` as the configuration writes them |
| `needs` | what must be there first, each a list of `{"name", "at"}` (`at` the `path:line` that says so): `services`, `env` (names of variables, never a value), `commands`, `files`, `tools` |
| `before` | the preliminary steps, in order: `[{"root", "argv", "declared_in"}]` (the steps a CI job runs before, or the steps a proposal needs) |
| `rests_on`, `why` | only for a `proposal`: the `path:line` of each fact it comes from (the entry file, the port, the dependency that gives the runner), and one sentence |
| `what` | one short English sentence: what it does |
| `note` | what a reader must know and no other field says |
| `in_daodan` | always `"not measured"`: only a run in Daodan's container can say whether it works |

`source`, the first that holds:

- `ci`: a step of a CI workflow of the project runs it (`before` its earlier steps, `needs.services` its service
  containers, `needs.tools` what its `uses` steps install).
- `project`: a file of the project declares it: a script of `package.json`, a Makefile or Justfile target, a task
  runner's file, a `pytest`/`vitest`/`playwright` configuration (for the runner's own command), a Dockerfile `RUN` (for a `prepares` or a `builds`), `CMD`
  or `ENTRYPOINT`, a compose `command`, a `Procfile`, a debug configuration (`.vscode/launch.json`, a script with
  `--inspect`, `debugpy`, `dlv`). Documentation is a hint: cite it only when no file of code or configuration
  declares the command, with `from_docs`.
- `convention`: nothing declares it, and the build tool has its own command for the manifest that is there
  (`go test ./...`, `cargo test`, `mvn test`); `declared_in` is the manifest. A `tests` convention needs test files:
  cite one in `evidence`.
- `proposal`: nothing in the project gives it. Never present a proposal as declared. Where several steps are needed,
  `before` holds them and `argv` is the last.

When CI and the project declare the same command, write one entry per source: Daodan ranks them. A wrapper (a root
script that forwards to a member) is an entry of the unit that declares it.

## Coverage

For every module of `graph.json` and for every interface of `system.json`:

- `tests`: every runner the module has, declared; with test files and no declared command, the convention; with no
  tests, a gap `no_tests` and no proposal (a command cannot be proposed for tests that do not exist). A module
  with only interface tests also gets `no_unit_tests`.
- `starts`: how it is started for local use, declared or proposed. A module that is not started (a library,
  generated code, a virtual root) gets a gap `not_started`. An interface that more than one module serves (a dev
  server, and the back end in production) has one entry per way.
- `builds`, `prepares`: the declared ones.
- `debug`: the declared ones; where there is none and the module is started, a proposal only where attaching is the
  documented convention of its runtime (`node --inspect`, `debugpy`, `dlv`, JDWP), resting on its `starts` entry;
  otherwise a gap `no_debug`.
- For an interface: its `starts` (with `surface`, `port`) and its `ui` tests, or a gap `no_ui_tests`.
- The whole system: where a file starts everything together, an entry with `whole_system`; where none does, one
  proposal whose `before` are the starts of the parts, in the order the parts need each other.

## Environment variables and credentials

`environment` lists every variable the project reads when it is tested, started, built, prepared or released: one
entry per name, whoever reads it. It is what a person must set before anything runs, and what Daodan must ask for.

| Field | Meaning |
| --- | --- |
| `name` | the variable's name |
| `secret` | `true` where it holds a credential: a password, a key, a token, an address with a password in it |
| `units` | the modules that read it (as `unit` of a command); `[]` where only a compose or deployment file reads it |
| `used_for` | what needs it, among `tests`, `starts`, `builds`, `prepares`, `debug`, `release` |
| `read_in` | `path:line` (or a list of `path:line` when read in several places) where the code or the configuration reads it (the settings class, `os.environ`, `process.env`, a compose `environment`) |
| `required` | `true` where what `used_for` names does not run without it; `false` where the code has a default or goes on without it |
| `feature` | where the program runs without it and one feature is off: that feature, in a few English words («outgoing e-mail») |
| `default_in` | `path:line` of the default, where the code or a configuration writes one; `null` otherwise |
| `set_in` | who gives it a value: `[{"where", "at", "how"}]`, `where` one of `ci`, `compose`, `dockerfile`, `deployment` (a Helm chart, a Kubernetes or another orchestrator's manifest), `template` (an `.env.example`), `env file` (a committed file of values that is not a template: `at` is its path alone, and it stays unopened), `script`, `docs`; `how` one of `literal` (the value is written there), `secret` (a secret of the CI or of a vault), `variable` (a variable of the CI that is not a secret), `reference` (taken from another variable), `empty` (a template names it and gives no value) |
| `what` | one short English sentence: what it is for |

Never a value of a secret, wherever it is written: `default_in` and `set_in` point at the line. A file of secrets
is never opened. Of a tracked file of values that is not a template (a committed `.env`) you take the names of
its variables and nothing else, with the one command that prints no value,
`grep -oE '^[A-Za-z_][A-Za-z0-9_]* *=' FILE` (a space may stand before `=`): each name gets a `set_in` with `where` `env file` and `how` `literal`, and a gap
`environment_file` names the file and says its values were not read. A command
names the variables it needs in `needs.env`, by `name`: each is an entry of `environment`.

## Logins

`logins` lists every way a person or a client signs in to a part of the system, and the account a local run or a
test can use: without it an interface cannot be explored past its first screen.

| Field | Meaning |
| --- | --- |
| `interface`, `unit` | the interface that asks for it (a node of `system.json`, `null` for an API alone) and the module that checks it (`null` where an external service checks it: then `external` names its node) |
| `method` | `form` (a form with credentials), `external provider` (OAuth, OIDC, SAML), `token`, `basic`, `api key`, `certificate` |
| `at`, `has` | the `path:line` where the login is offered (the page, the route), and a piece of that line; `checked_at` the line that verifies it |
| `account` | the account a local run can use: `{"from", "env", "at"}`; `from` one of `seed` (the project creates it at start or with a `prepares` command), `fixture` (the tests create it), `registration` (a person registers), `external` (an account of a third party), `none`; `env` the variables that carry its name and password; `at` the `path:line` that creates it; `user` its name where a file writes it (a name is not a secret, a password is); `documented_in` the `path:line` where the documentation gives the account |
| `external` | the external node of `system.json` that gives or checks the identity (always for `external provider`) |
| `needed_for` | what cannot run without it: commands (`"tests of frontend"`) and flows of `system.json`, by name |
| `what` | one short English sentence |

One entry per way and account: the same form with a seeded administrator and with an account the tests create is
two entries. Never a password, wherever it is written. Where an interface asks for a login and no account can be had without a
person or a third party, a gap `no_test_account` says so; where a start or a test needs a real account of an
external service (a payment processor's keys), a gap `external_account_required`.

Everything you could not establish, and every declared command that is none of the five kinds (lint, format,
release), goes in `gaps`: `{"class", "unit", "what", "why"}`. The classes are a closed list, so that the register can count them:

| Class | When |
| --- | --- |
| `no_tests`, `no_unit_tests`, `no_ui_tests` | the module has no tests, only interface tests, or the interface has none |
| `not_started` | the module is not started (a library, generated code, a virtual root) |
| `no_debug` | no debug command, declared or proposable |
| `no_start_outside_containers` | the parts start only together in containers (host names written in code, no variable changes them) |
| `other_kind` | declared commands of the module that are none of the five kinds (lint, format, release): one gap per module, naming them |
| `port_not_declared` | no file of the project names the port |
| `environment_file` | a tracked file of values: its names were read, its values were not |
| `secret_in_source` | a credential written in the code or in a configuration instead of coming from a variable: the line, never the value |
| `no_login` | the system has no login at all (`logins` is empty) |
| `no_test_account`, `external_account_required` | as «Logins» says |
| `outside_repository` | a command, a workflow or a value lives outside the checkout (a reusable workflow, a configuration repository) |
| `not_established` | everything else you could not establish: `what` says what, `why` says why |

No command is guessed: every word of `argv` is in the cited line, or is the build tool's documented convention, or
is in a `proposal` with what it rests on.
