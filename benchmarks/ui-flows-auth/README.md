# UI edges and access barriers: the measure before the code

The gate of [`docs/specs/proposed/access-and-credentials.md`](../../docs/specs/proposed/access-and-credentials.md): a
kind of UI edge or an access recogniser enters the product only for a need measured on several real projects, with
the rule written before the measure
([Model UI navigation as `attiva` edges between existing species](../../docs/adr/2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md),
[Recognise access barriers only from protocol signals, official parsers and servers' structured logs](../../docs/adr/2026-12-09-recognize-access-barriers-from-protocol-signals-and-structured-logs.md),
[Pass access barriers the project's way first, then with test credentials kept in the system keyring](../../docs/adr/2026-11-29-pass-access-barriers-the-projects-way-first-then-with-test-credentials-in-the-keyring.md)).

## Question

1. **UI edges.** On real web projects, how many presses of the exploration lead to another screen (`navigated`), how
   many to a handler placed on a declaration of the snapshot (`handler_id`), how many to both and how many to
   neither?
2. **Access.** How many screens stay behind a login, and do the gaps Daodan emits name the right cause?

## Component

| Part | Code |
| --- | --- |
| The exploration that presses controls | `daodan/core/dynamic/explore.cjs` (`LIMITS`; the gaps `login_not_passed`, `calls_unmapped`) |
| The login wall of a page | `daodan/core/dynamic/login_wall.cjs` |
| The handler of a press placed on the snapshot | `daodan/core/dynamic/app.py` |
| The `attiva` (triggers) relation between two screens | `daodan/core/visual.py` (`build_envelope`) |
| The run | `daodan/core/pipeline/__init__.py` (`run`), on Daodan's Kiri (`container.find_engine`, `kiri_linux.start`) |

## Method

### Corpus

Projects of `examples/`, at the commit of their `source.json`. `CASES` in `modal_measure.py` holds the list.

**UI edges** (ten projects, of which four must be explored):

| Project | Why |
| --- | --- |
| `astro-paper` | Astro: a site of pages and links, no login |
| `solid-hackernews` | SolidJS single-page app with a client-side router and a remote API |
| `spring-petclinic` | Java: pages and forms rendered by the server, the contrast with single-page apps |
| `healthchecks` | Django with JavaScript dialogs and a login |
| `sveltekit-realworld` | SvelteKit with a login by registration |
| `qwik-city-movies` | Qwik City: server pages resumed in the browser, remote API (TMDb) |
| `convertx` | Bun and Elysia: HTML from the server, login by registration |
| `flower` | Python and Tornado: pages from the server, optional `basic` access |
| `saaskit-deno` | Deno Fresh: islands, access through GitHub OAuth |
| `streamlit-llm-examples` | Streamlit: one page redrawn by the server, where a press does not navigate |

**Access** (four projects, one for each case of the proposal):

| Case | Project | Expected cause |
| --- | --- | --- |
| A Playwright setup project signs in | `full-stack-fastapi` (app `frontend`) | `login_not_passed` |
| An auth service or database in Compose | `umami` | `secret_not_given` (`DATABASE_URL`, `APP_SECRET`) |
| A remote identity provider | `auth0-go` | `secret_not_given` (`AUTH0_DOMAIN`, `AUTH0_CLIENT_ID`, `AUTH0_CLIENT_SECRET`, `AUTH0_CALLBACK_URL`) |
| No sign-in test | `sveltekit-realworld` | `login_not_passed` |

- `sveltekit-realworld` runs at `ce36ca4f4c`, not at the commit of its `source.json`: there `pnpm-lock.yaml` has a
  duplicate key and the install fails.
- `secret_not_given` belongs to the proposal's vocabulary: the product does not emit it, so the measure reports it as
  `missing`.
- No webview app is in the corpus: the measure covers the surface `web` only.

### What is counted

Each project runs in a Modal VM Sandbox of its own (4 CPU, 16 GiB, at most two hours), as root, through the product's
path: the pinned commit fetched, then the eight steps with `run_commands="preselected"`. No code of a project runs
outside Daodan's container. The counts come from `observed-controls.json` and the events of `run_and_observe`:

- **`apps`**: the counts of each explored app. The project's own counts are those of the app `CASES` names (`app`) or,
  without one, of the app with the most presses.
- **`arrivals`** in each new app row counts the [views read after password forms](arrival.md) (`observed`),
  views with login signals (`with_login`), recorded controls (`controls`) and excess controls (`omitted`).
  These counts are separate from screens, presses and the decision rules below.
- **`presses`**: controls pressed (`state: pressed`, revealed ones included): `pressed`, `navigated`, `handler_id`,
  `both`, `neither`.
- **`screens`**: pages reached as themselves (not redirected, not outside the app) and, of those, the ones that show
  a login; `login_pages` lists them, to read false positives by hand.
- **`map`**: the screens of the envelope, the `attiva` relations between two screens, the pairs they join and the
  `triggers` relations.
- **`gaps`**: those of `run_and_observe`; `expected` and `missing` compare their kinds with the expected cause.
- **`asked`**: the network questions. Each public host Kiri asks for is allowed once, for that project's analysis,
  and the answer is recorded; the benchmark preapproves no host.

### Rerun

The measure runs from GitHub, by hand, through [`modal.yml`](../../.github/workflows/modal.yml):

```sh
gh workflow run modal.yml -f run=measure                       # every project of CASES
gh workflow run modal.yml -f run=measure -f only=astro-paper,umami
gh run download <run id> -n ui-flows-auth-measure              # the run's measure.json
```

The workflow runs `modal run benchmarks/ui-flows-auth/modal_measure.py --only "$ONLY"` and uploads
`benchmarks/ui-flows-auth/measure.json` as the artifact `ui-flows-auth-measure`, also when the run fails. The script
starts from the committed [`measure.json`](measure.json), replaces the rows of the projects it ran, writes the file
after each project and recomputes `decision`; a run with `only` therefore keeps the other rows. The downloaded file
replaces the committed one. The same command runs from a machine with a Modal token; `--parallel` (default 4) sets
the VMs at once, and each run costs one VM per project.

The counts are tested without Modal: `python -m pytest benchmarks/ui-flows-auth/test_measure.py -q`.

## Decision rule

The numbers are constants of `modal_measure.py` (`MIN_PRESSES`, `UI_EXPLORED`, `UI_SHARE`, `UI_PROJECTS`,
`LOGIN_SHARE`, `ACCESS_PROJECTS`) and change together with this section. A project is **explored** with at least 10
presses.

**UI edges**

1. The measure counts only if at least 4 UI projects are explored in the same file.
2. The edge `schermata --attiva--> schermata` (screen to screen) enters if, in at least 3 explored projects and at
   least half of the explored ones, at least 10% of the presses have `navigated`.
3. The edge `schermata --attiva--> simbolo` (screen to symbol) enters if, in at least 3 explored projects and at least
   half of the explored ones, at least 10% of the presses have `handler_id`. A kind that does not pass stays a gap
   with its cause; the other enters alone.

**Access**

4. Session reuse enters if, in at least 2 of the 4 access projects, at least a third of the pages reached show a
   login.
5. A new gap kind enters only if it is the expected and missing cause in at least 2 access projects. The run lists
   candidates only (`causes_missed`): a project counts when the gap that stopped its app, read by hand, is that cause
   and not a failed restore or build.
6. Once session reuse and the credentials request exist, on the same run: the screens without a login are more than
   before in `full-stack-fastapi`, and the credential requests are 0 where a Playwright setup or Compose gives the
   access and at most 1 per project elsewhere.

## Result

File: [`measure.json`](measure.json), engine `daodan-kiri@0.3.2+pasta@2026.05.26-r0` on every row. The file records
one commit and one date for all its rows (`8c57f8a`, 2026-12-11) and no run id. Its rows come from two runs of
`modal.yml`:

| Rows | Run | Date | Daodan |
| --- | --- | --- | --- |
| The ten UI projects | `48730594377` | 2026-12-11 | `8c57f8a` |
| `full-stack-fastapi`, `umami`, `auth0-go` | `48665202675` | 2026-12-10 | `14fdbcd` |

### UI edges

| Project | Presses | `navigated` | `handler_id` | Neither | Pages | With login | What stops it |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `healthchecks` | 300 | 248 (83%) | 0 | 52 | 24 | 1 | |
| `saaskit-deno` | 42 | 25 (60%) | 0 | 17 | 7 | 0 | |
| `qwik-city-movies` | 18 | 7 (39%) | 0 | 11 | 5 | 0 | the pages that ask TMDb show «Unauthorized» (`page_without_controls`) |
| `flower` | 45 | 12 (27%) | 0 | 33 | 4 | 0 | |
| `convertx` | 1 | 1 | 0 | 0 | 1 | 1 | `login_not_passed`: the rest of the app is behind the login |
| `astro-paper` | 0 | | | | 1 | 0 | `explore_page_failed`: `ERR_CONNECTION_REFUSED` on `:4321` |
| `solid-hackernews` | 0 | | | | 0 | | `app_not_started`: a RollupError on the configuration |
| `spring-petclinic` | 0 | | | | 0 | | `port_not_declared`: no local address in 90 s |
| `sveltekit-realworld` | 0 | | | | 0 | | `not_ready`: `[500] GET /` after 90 s |
| `streamlit-llm-examples` | 0 | | | | 0 | | `no_start_command` |

- **Rule 1: the measure counts.** Four UI projects are explored, on four stacks (Django, Deno Fresh, Qwik, Tornado).
- **Rule 2: `schermata --attiva--> schermata` enters.** All four explored projects pass 10% (27% to 83%).
- **Rule 3: `schermata --attiva--> simbolo` does not enter.** No press has a `handler_id`. The four explored projects
  carry `calls_unmapped`, which stays the gap with that cause.

### Access

| Project | Presses | Pages | Expected and missing | What stops it |
| --- | ---: | ---: | --- | --- |
| `full-stack-fastapi` | 0 | 0 | `login_not_passed` | `start_runner_not_supported`: no exact bun version stated |
| `umami` | 0 | 0 | `secret_not_given` | `memory_limit_reached` (4 GB) in the build |
| `auth0-go` | 0 | 0 | `secret_not_given` | `app_not_started`: `.env` is missing |
| `sveltekit-realworld` | 0 | 0 | `login_not_passed` | `not_ready` |

- **Rule 4: session reuse does not enter.** No access project reached a page (`behind_login` is empty).
- **Rule 5: no new gap kind enters.** `causes_missed` lists `secret_not_given` for `auth0-go` and `umami`, but read by
  hand only `auth0-go` stops on a missing secret; `umami` stops in its build.
- **Rule 6: not applicable.** Session reuse and the credentials request are not in the product.

## Limits

- The access rows and the UI rows come from different commits of Daodan; the access projects were not measured again
  with the UI ones.
- No access project started its app, so the access rules are decided on no screen.
- The rows of `measure.json` carry no `map` counts, so the number of `attiva` relations in the envelope is not
  recorded.
- Screens reached after a login, gaps with the proposal's new causes and credential requests cannot be measured
  until the product has them.
- False positives of the login wall on controls that are not a login have no reference data: they are read by hand
  in `login_pages`.
- Six UI projects of ten are not explored, each for a start or load failure; the measure says nothing about their
  stacks.
