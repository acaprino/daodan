# Daodan's window on a real project, on Windows

## Question

Does the version built for Windows analyse a real project to its end in its own window, does the page say how far the
step at work is, and do «Avvia» and «Spegni» turn Daodan's Linux machine on and off?

## Component

| Part | Code |
| --- | --- |
| The window | `apps/desktop`, as the portable zip of a release |
| The page and its server | `viewer/app`, `daodan/core/app.py` |
| The Linux machine | `daodan/core/machine.py`, `daodan/core/container.py` (Kiri in WSL 2) |
| How far a tool is | `daodan/core/tool_progress.py` ([contract](../../docs/architecture/analysis-playbook.md#report-the-progress-of-a-tool)) |
| The proof | [`analysis.mjs`](analysis.mjs), started by [`windows-app.yml`](../../.github/workflows/windows-app.yml) |

## Method

- **Machine.** A hosted `windows-2025` of GitHub Actions, with WSL 2 and a Debian that stands for the person's own
  distribution. Nothing is built: `Daodan.exe` comes from the zip of the release named in `version`.
- **Driver.** Playwright drives the window's own WebView2
  ([how](https://playwright.dev/docs/webview2)) through the debugging port that
  [Microsoft's policy](https://learn.microsoft.com/en-us/microsoft-edge/webview2/how-to/debug-visual-studio-code) opens
  for one program.
- **As a person.** It turns the machine on by hand, checks the repository, answers «Consenti» once to each host that
  asks, keeps the step at work on the screen and writes down what its bar says, with a photo of each kind of count.
  After the analysis it turns the machine on and off again.
- **One thing a person does otherwise.** The page asks for an AI profile before it starts an analysis. That machine has
  none, so the driver sends the page's own request without one: no model takes part.
- **Rerun.** Only when the owner asks ([Real proofs](../../docs/development.md#real-proofs)):

  ```sh
  gh workflow run windows-app.yml --ref develop -f version=<release> \
      -f url=https://github.com/square/javapoet -f branch=master -f percentage=false
  ```

  `<release>` is the tag of one of the [releases](https://github.com/acaprino/daodan/releases). `percentage=false` is for a project whose tools give no total. `stop=run_and_observe` presses «Spegni» in that step,
  then «Rianalizza». The run keeps the photos and the logs for 14 days.

**Example.** JavaPoet's tests are JUnit 4, which gives no total. The bar says «71 test finora» and grows to «343 test
finora». A percentage there would be invented, so the run would fail.

## Decision rule

A project passes when its analysis ends in time, at least one count is seen, and a percentage is seen if and only if
its tools give a total. The machine must be off by itself after the analysis, and follow «Avvia» and «Spegni» after
it. With `stop`, the machine must be off within a minute, the page must say «Analisi fermata», and the analysis started
again must reach its end. A step left partial by the project itself does not fail the run: it is written in the result.

## Result

26 December 2026, WSL 3.0.5.0 with kernel 6.18.58.1. All seven pass. The time is that of the whole run up to the end of
the analysis.

| Project | What the bar said | Time | Version and run |
| --- | --- | ---: | --- |
| Alacritty `407c3980a89f` | packages to 153 of 154 (99%), tests so far to 263 | 1,015 s | `dev-c6f248b`, [51931954785](https://github.com/acaprino/daodan/actions/runs/51931954785/job/160562752832) |
| chi `7a71d40988a6` | packages, 1 of 2 (50%) | 570 s | `dev-c6f248b`, [51931954785](https://github.com/acaprino/daodan/actions/runs/51931954785/job/160562752858) |
| Klaxon `1173bdc568a6` | tasks to 26 of 34 and to 30 of 31 (96%) | 775 s | `dev-c6f248b`, [51931954785](https://github.com/acaprino/daodan/actions/runs/51931954785/job/160562752886) |
| NormCap `acaccb7604d5` | tests to 406 of 414 (98%). Partial: `docopt` has no wheel | 676 s | `dev-c6f248b`, [51933760359](https://github.com/acaprino/daodan/actions/runs/51933760359/job/160568492196) |
| CleanArchitecture `871e44bb1733` (ardalis) | tests 0 of 6, 0 of 30 and 0 of 12. Partial: `NU1903` in the project | 830 s | `dev-e4cb1bc`, [51936559504](https://github.com/acaprino/daodan/actions/runs/51936559504) |
| JavaPoet `b9017a9503b7` | tests so far to 343, with no total | 448 s | `dev-5f05448`, [51943986496](https://github.com/acaprino/daodan/actions/runs/51943986496) |
| chi `7a71d40988a6`, with `stop=run_and_observe` | off in 0.9 s, «Analisi fermata», then to the end: packages, 1 of 2 (50%) | 612 s | `dev-5f05448`, [51943988208](https://github.com/acaprino/daodan/actions/runs/51943988208) |

These runs showed four defects no test had caught, all fixed as of `5f0544878`: the page did not know the state an analysis
has after «Spegni»; the step it had stopped read as an error; with JUnit 4 and Surefire from 3.6.1 the total was that of
one class; `dotnet` asked for the host of its telemetry.

## Limits

- One run for each project on a hosted machine: the times are indicative.
- The window is driven through its page. Its title bar, the system's dialogs and an update of the app are not tried.
- No model takes part, so what an AI profile adds is not seen here.
- Windows Server 2025 stands for a person's Windows 10 or 11.
