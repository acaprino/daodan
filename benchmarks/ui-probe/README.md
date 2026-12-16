# UI exploration pilot

ConvertX `6c4e3eca96b831efae1932bcd77bc9914e514bd4` on Daodan `f7b47f572`, 16 December 2026.

**The current explorer created an account on all three control runs.** A fresh visit then reached
`/login`. Restoring the session for the same visit showed History and Account. A Bun preload measured
server calls on submit, including on the project's real dev command. Model exploration remains unmeasured.

## Measurements

The [standard run on develop](https://github.com/acaprino/daodan/actions/runs/49864759525)
took 626.6 s inside the sandbox. One press, one navigation, zero mapped browser handlers, one login
form at `/setup`. The [ConvertX row](results/standard.json) includes `login_not_passed`,
`calls_unmapped` and an unavailable Bun command during a CI preparation step. The dev server ran.

The [last control run](https://github.com/acaprino/daodan/actions/runs/49869844174)
at `a78bcec2b` produced [these events](results/control.jsonl). Each arm starts with an empty SQLite
database and fresh Chromium context. Times include app and browser starts and exclude shared preparation.

| Arm | Observed outcome | Seconds |
| --- | --- | ---: |
| P | Create account navigated to /, one user and one job. Revisiting / with a fresh context landed at /login. | 7.90 |
| P+ | Same press. Revisiting / with storage restored showed History and Account, one user and two jobs. | 7.83 |
| D | Direct Playwright, POST /register 302, GET / 200, one user and one job | 3.66 |
| Replay of D | All three paths, errors, HTTP sequences and database counts identical | 3.65 |
| B0 | Standalone Bun, same registration and database outcome as D | 3.66 |
| B | Same as B0 with preload, 0 idle sites, 0 for each fill, 33 for the click | 4.25 |
| Bdev | Same as B on bun run dev, no missing files reported | 4.29 |

[Three runs](results/replications.jsonl) reproduced the session difference, the three-action replay
of D and the standalone Bun counts. Bdev ran twice, with matching counts. The Kiri relay returned
600 of 600 ordered echoes. The three medians were 0.115, 0.177 and 0.111 ms. The last p95 was
0.295 ms and maximum 3.78 ms. R0 passes on this Linux setup. This measures the transport alone.

### Why the login gap persists

[The explorer](../../daodan/core/dynamic/explore.cjs) fills typed fields with fixtures (lines 149–173).
It opens a fresh context per visit (259) and puts / in its visited set before the initial redirect
(529–548). When registration lands on /, the queue receives that URL again (623) and skips it (534).
P+ retains storage in memory and probes / explicitly after exploration. The work queue stays unchanged.
Preserving the session alone leaves the URL deduplication in place.

Prefer inspecting the page reached by the press in the same flow. A second authenticated GET /
created a second job, consistent with the [route implementation](https://github.com/C4illin/ConvertX/blob/6c4e3eca96b831efae1932bcd77bc9914e514bd4/src/pages/root.tsx#L109-L116).
Compare against this programmatic control before attributing extra coverage to a model.

### Bun and Playwright MCP

[app._recorded](../../daodan/core/dynamic/app.py#L624-L631) skips Bun for web intervals.
The [Bun test recorder](../../daodan/core/dynamic/javascript_record_bun.cjs#L246-L250) flushes
through `bun:test` afterAll. The adapter exports two private helpers in a staged copy of Daodan's
recorder, reuses its loader, Babel plugin and call hooks, and responds to `app.makeRecorder` marks.
B0 and B run `bun run src/index.tsx` without and with preload. Bdev uses `BUN_OPTIONS` on the dev
command. Require equal registration effects, answered marks and at least one registration site
absent from the 400 ms idle interval and both fills. Missing marks are gaps.

The 33 distinct caller sites during submission include the redirect. Examples from
[the registration code](https://github.com/C4illin/ConvertX/blob/6c4e3eca96b831efae1932bcd77bc9914e514bd4/src/pages/user.tsx#L283-L337)
include hashing (301), insertion (303), signing (314), cookie setup (326) and redirect (334).
The adapter does not resolve callees. Step 6 handler coverage remains unknown.

The [first MCP attempt](https://github.com/acaprino/daodan/actions/runs/49867287390) failed on
navigation with the full-browser path. The [headless-shell retry](https://github.com/acaprino/daodan/actions/runs/49868691247)
succeeded with the pinned executable. In the last run the bundled Playwright 1.64.1 CLI, SDK and
`--init-page` hook completed 7/7 calls. Navigation returned none of the three inline refs.
An explicit `browser_snapshot` returned all three (10 ms). All three `browser_generate_locator`
calls succeeded with `--caps testing`. Filling recorded zero sites, clicking recorded 33. SQLite
held one user and one job. A CDP pause occurred. The direct driver identified no project browser
listener on the form. Literal fixture values were absent from these seven responses. Files,
encodings, error responses and other tools still require separate checks.

### Model availability

- [Janura fast](https://github.com/acaprino/daodan/actions/runs/49871022709) and
  [retry](https://github.com/acaprino/daodan/actions/runs/49871415912) accepted zero counter calls.
  The retry timed out with schema (13.38 s), without schema (11.77 s) and without tools or schema
  (10.22 s). [Mukade records](results/rounds.jsonl) show no usage. The old jobs exited successfully
  even when the measurement failed. The revised counter exits with an error on schema failure.
- [Janura bench](https://github.com/acaprino/daodan/actions/runs/49871026923) stopped after
  the pre-map when Modal disabled the workspace. No static checklist or model trace was emitted.
- [OpenRouter Sonnet](https://github.com/acaprino/daodan/actions/runs/49872455644) was selected
  explicitly for the counter. Modal rejected startup at its workspace spend limit before inference.

The 40-round test is inconclusive. There is no comparison of M and H, no model replay, no measured
model cost and no basis to change defaults or evaluate corpus-level thresholds.

## Reproduce

Run these manual jobs separately when Modal has capacity. Each launch incurs infrastructure cost.

```sh
gh workflow run modal.yml --ref develop -f run=measure -f only=convertx
gh workflow run modal.yml --ref ui-probe -f run=ui-probe -f only=control
gh workflow run modal.yml --ref ui-probe -f run=ui-probe -f only=shared
gh workflow run modal.yml --ref ui-probe -f run=ui-probe -f only=rounds
gh workflow run modal.yml --ref ui-probe -f run=ui-probe -f only=convertx
```

The standard command follows develop. The original run is pinned above. For the explicitly approved
paid fallback, append `-f endpoint=openrouter-sonnet` to rounds or convertx and keep the results separate.
Run the counter before the live pilot. Neither control nor shared requests inference.

- **Transport.** The project runs in Kiri on a Modal VM with 4 CPUs and 16 GiB. Record per-analysis
  network decisions. A single `exec -i` attaches to a Unix socket in the container. R0 requires 200
  ordered echoes without loss and median at most 500 ms. The timer excludes startup, browser work
  and Modal transport. This leg uses JSON lines. Full MCP traffic over the socket remains unmeasured.
- **Control.** Skip indexing. Run P, P+, D, a replay of D, MCP via stdio, B0, B and Bdev.
  Replay uses role, name, input type and occurrence from a fresh snapshot at each step.
- **Rounds.** Mukade 0.1.6 uses janura-fast by default over openai-chat with a 900 s limit.
  Each call to the sole Daodan MCP counter tool needs the previous random ticket. Require exactly
  40 accepted calls, 40 tool calls, 40 rounds and a final JSON done flag. If zero calls succeed,
  retry without schema for diagnosis. The Janura probe also checks inference without tools.
- **ConvertX.** The separate Mukade worker uses janura-bench by default. Run P and D, then M from
  setup, three clean replays of M, H after a fresh P, and one replay under Bdev if M produced steps.
  Supply up to 40 masked static candidates. The six actions use direct Playwright via the Daodan
  gateway, capped at 40 rounds per ask. Compare destinations and errors at every step, HTTP sequences
  and database counts separately. Record distinct 200 GET paths, browser locations, time and usage.
  The model has no access to the recorder log. These signals cannot establish handler coverage.

### Shared browser test prepared after the controls, pending execution

`shared` pairs Bdev with a new database and the same dev command. The relay opens a page before
the first tool call. Playwright's `tools.createConnection` receives its context with `isolated: false`.
The pinned implementation throws on a request for another context through SimpleBrowser.
The relay requests explicit structured snapshots and supplies the JSON option internally.
It adds the password to the existing in-memory secrets map after the first snapshot. The CLI dotenv
loader reads a file during configuration. The in-process lookup reads the map during each fill.

Require one context request, the same page, both field values verified locally, no literal fixture
in the five responses, a form before registration and none after, one user and one job. Require
answered marks, zero fill sites and the direct arm's positive click count. Record CDP pauses and
app script counts as diagnostics only. ZAP and source-level browser attribution remain open.
For a shared session, register response listeners once per context and cache listeners per page.
Compare the final exchange digests against ZAP before declaring parity.
