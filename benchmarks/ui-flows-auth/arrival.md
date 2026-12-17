# Reading the page reached by a form submission

## Question

Which controls does the browser already show after submitting a password form, before the next clean visit?

## Component

[The explorer](../../daodan/core/dynamic/explore.cjs) already has the active Playwright page, the
accessibility tree and the [login reader](../../daodan/core/dynamic/login_wall.cjs). Read that page
once the click interval has closed. Keep this observation with the press that produced it.

## Method

The [browser tests](../../tests/test_ui_arrival.py) run the explorer with a local test server. One
case models the redirect and labels from the [ConvertX pilot](https://github.com/acaprino/daodan/blob/83a6de54d6ab402e4a69d9fbeee0ba401101a94c/benchmarks/ui-probe/results/control.jsonl).
The first visit redirects to setup. A submission creates one user and redirects to the original URL.
Every authenticated GET there creates a job. Another case replaces the form in place. The server counts
submissions and visits independently of the driver. The tests also exercise a fresh destination, a
rejected submission, an external redirect and a normal form.

## Decision rule

Read the resulting controls without repeating the submission, visiting the destination again or
pressing a newly observed control. Distinguish the arrival from the initial view even at the same
URL. Require exactly one user and one job in the redirect case. A rejected login must remain visible.
An external page must yield no observation. Keep the existing behaviour for ordinary forms.
The disappearance of a password field alone provides no proof of authentication.

## Result

The same three synthetic cases ran on Linux with Playwright Core 1.64.1 and Chromium headless
shell 1248. Each pair shows the counts at `f58a17d48` and after the change, in that order.
The server counts every GET of the result, including visits as a guest.

| Case | Submissions | Result GETs | Users | Jobs | Requests from the new controls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Redirect back to the original page | 1 → 1 | 1 → 1 | 1 → 1 | 1 → 1 | 0 → 0 |
| Form replaced at the same URL | 4 → 1 | 4 → 1 | 4 → 1 | 4 → 1 | 5 → 0 |
| Redirect to a new URL | 1 → 1 | 3 → 1 | 1 → 1 | 1 → 1 | 0 → 0 |

The original explorer missed the controls on the return to the original page. On the new URL
it pressed a guest control. The updated explorer recorded History, Account and Logout in all
three cases. Only the original submit button was pressed. The rejected submission kept its
login signal. The external redirect produced no arrival. An ordinary form kept its clean visit.

For an explicitly requested local run, set `DAODAN_PLAYWRIGHT` to the installed `playwright-core`
directory and `PLAYWRIGHT_BROWSERS_PATH` to the matching browser cache. From the repository root run

```sh
python -B -m pytest --noconftest -p no:cacheprovider tests/test_ui_arrival.py benchmarks/ui-flows-auth/test_measure.py -q
```

## Limits

These simulations exercise the real browser driver on synthetic pages. A separate Kiri run is
required to measure coverage on real apps. No cookies are copied between visits. The historical
project measurements in [measure.json](measure.json) are unchanged.
