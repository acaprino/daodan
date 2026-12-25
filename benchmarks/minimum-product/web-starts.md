# D11.1 · First web page

Use the six outstanding sites from the ten UI rows in the
[original study](../ui-flows-auth/README.md#ui-edges). The three access
controls were a separate experiment. Add both W4 references.
Keep the exact old SvelteKit revision, even when the example advances.

Count the target page only if it loads and the browser can observe controls.
A login page supplies no authenticated evidence. A server socket, a
documentation site or a database does not demonstrate the intended flow.
Separate application requirements, environment limitations and missing
evidence in Daodan. Keep a failure at its last measured boundary.

```sh
python -I -B benchmarks/minimum-product/web_starts.py --catalogue runs/web-pins
KIRI_CATALOGUE=runs/web-pins KIRI_VERIFY=0 KIRI_EXPLORE=1 KIRI_PLANNER=0 KIRI_AUTO_APPROVE=1 KIRI_CORPUS_LLM=0 KIRI_CORRECT=0 KIRI_SKILLS=off modal run benchmarks/module-runtime/modal_corpus.py --parallel 3 --only astro-paper,convertx,solid-hackernews,spring-petclinic,sveltekit-realworld,streamlit-llm-examples,robot-shop,linkding --out runs/web.json
python -I -B benchmarks/minimum-product/web_starts.py --report runs/web.json
```

## First comparison

[Eight public receipts](results/web-starts.jsonl) · [Modal run](https://modal.com/apps/alfio-caprino/main/ap-VratX0gz6LoSzW0xQ6HGRc)
at 6c1c14d1f. The projects took 5,798.9 VM seconds in total, excluding image builds.
No credentials or live models were used.

| Target | Command and port | Last observation and attribution |
| --- | --- | --- |
| Astro Paper | pnpm dev, 4321 | The listener answered. The page failed to load and the app log ends with SIGUSR2. The interval recorder could terminate an unregistered server. The log alone cannot identify the sender. |
| ConvertX | Bun dev, 3000 | Two pages, five controls and one press. The application requires login. A CI step separately could not find Bun. |
| Solid Hacker News | pnpm start, unknown | Daodan's execution marker shows exit 124 after 1,050 seconds. No driver receipt survived. The earlier Rollup failure is unconfirmed on this run. |
| Spring Petclinic | Gradle bootRun, unknown | The process was live at the 90-second limit. This version did not check for an unannounced socket without HTTP verification. No evidence of service yet. |
| Streamlit examples | None | Daodan found no start command. Preparation never began. This says nothing about service availability. |
| SvelteKit RealWorld | pnpm dev, 5173 | Three pages, 21 controls and 16 presses. Login and refused HTTP dependencies limit coverage. |
| Robot Shop | Compose web service | Shipping was unavailable. Two services collided on port 8080. Backend listeners did not reach the storefront. |
| Linkding | npm dev, no port | The selected root script was an esbuild watcher. It exited cleanly when stdin closed. The 16 pages on 4321 belong to documentation. Daodan did not start the bookmark service. |

## Regression checks

Use [launch outcomes](../../tests/test_findings_outcomes.py), [process ownership](../../tests/test_codebase_map_dynamic_app.py)
and [browser navigation](../../tests/test_codebase_map_dynamic_explore.py). A TCP probe may
use one owned listener, never another server's. HTTP error pages retain their
response, and a failed page marks the launch partial. Verify that a server without
an interval recorder survives a marker and that registered Python and Node
recorders can still supply call evidence.

The [initial checks](https://modal.com/apps/alfio-caprino/main/ap-IR0YigSAFwYJSmSu9rzDdP)
passed 592 tests with 27 skips. [All 60 exploration checks](https://modal.com/apps/alfio-caprino/main/ap-kpaM4lRErQv3CkxAZqzkS6)
passed including the 500 response. After restricting signals to registered
recorders and retaining the driver exit code, [709 tests](https://modal.com/apps/alfio-caprino/main/ap-mIWpwdjLiHgXTL3FFbqSzY)
passed with 27 skips. The [six focused browser checks](https://modal.com/apps/alfio-caprino/main/ap-f9JlHnI3pf5IA7AxhvTYT6)
also passed, including local and separated recorder channels.

## Repeating the eight starts

[Public results](results/web-confirm.jsonl) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-lc6ygRSrlsOfRxU6r4PX61)
on `3035be9ec`, 5,691.3 VM seconds excluding builds. Same eight revisions,
same counting rule and profile, including SvelteKit at `ce36ca4f4`.
No credentials or model. **Two of the six original targets** reached
controls again. Neither W4 action is proved.

| Target | Result of the repeated attempt |
| --- | --- |
| Astro Paper | The server listened on 4321, then the page failed. The log again ends with `User defined signal 2`. Restricting signals to registered PIDs alone did not resolve the failure. |
| ConvertX | The login boundary remained. Two pages, five controls and one press on 3000. |
| Solid Hacker News | The driver exceeded its 1,050-second budget (exit 124) without a report. No cause inside the application can be inferred from that timeout. |
| Spring Petclinic | The Gradle process was alive at the 90-second cutoff. No listener was confirmed. |
| Streamlit examples | No start found. Preparation and the application were never attempted. |
| SvelteKit RealWorld | Three pages, 21 controls, 16 presses on 5173. The environment still refused HTTP dependencies. |
| Robot Shop | The engine could not resolve the shipping base `docker.io/library/openjdk:8-jdk`. Web reported shipping unavailable. Three sibling starts also failed binding 8080. No storefront. |
| Linkding | At the root esbuild stopped on closed stdin. Two CI steps could not run `uv`. The 14 pages and 319 presses on 4321 belong to the documentation. The bookmark action was never reached. |

### Recorder control

A stale registration can survive replacement of a process image by
`exec`. [Before the guard](https://modal.com/apps/alfio-caprino/main/ap-aMpT268JUzP5b1UDrxhXUL)
a sleeping process with a leftover ready file was killed by the marker.
Require a live session member, registration and a caught signal at the time of
inspection. Skip an unverifiable process and keep the missing interval visible.
There is still a race between inspecting the handler and delivering a signal.

For the next comparison, repeat Astro Paper and SvelteKit with the same profile
and revisions. Count success only with a loaded page and controls. Record a
recurring signal even if a port is open. The control demonstrates the failure
mode independently of the identity of the sender on either real project.

[Nine focused checks](https://modal.com/apps/alfio-caprino/main/ap-qBL7cjVh0ZwWmHRlPPBt6z)
passed with the guard. They cover absent, stale and unresponsive recorders,
live Node and Python interval calls, and the separated marker channel.

### Paired control at `35da92dc2`

[Two receipts](results/web-signal.jsonl) · [Modal](https://modal.com/apps/alfio-caprino/main/ap-NuG9dmUt9I9kUQ31GqhxxX)

Astro Paper returned HTTP 200 on the first page. The browser saw 230 controls
across six pages, pressed 134, skipped 90 and failed six. The run reached its
exploration budget, with three scripts lacking source maps. No SIGUSR2 exit
appears in the application log. SvelteKit repeated three pages, 21 controls
and 16 presses. Using the most recent attempt per site gives **three of
six** original targets with controls, with an explanation at the last
measurable boundary for each remaining target. This is a targeted
follow-up on two sites.

The Cloud client disconnected while the original VMs were running.
SvelteKit had already been saved. For Astro Paper the VM reported
exit 0 and the source revision matched. The projection uses the VM's
`app-0.json`, `explore-0.json` and `premap.json` directly. Its 907 seconds
are the app's duration. The aggregate report and full VM timing were
unavailable, so no total was imputed. The first-page status and log
check come from the same VM. The control cannot identify who sent
the previous signal.

## D11.3 · What a press can establish

[Four real Kiri checks](https://modal.com/apps/alfio-caprino/main/ap-tgbN5E8vSRZIlhV8MN2mgb)
exercised Chromium, Tauri and Electron. A request receiving 409 stays
with the original press when it reveals a second control. A local Electron
page needs no request. Separate presses can receive 200 and 404 from the
same server. The report excludes the tested private values.

[Browser and graph checks](https://modal.com/apps/alfio-caprino/main/ap-yGFoLiuWd8KT95xcgqM3TV)
passed 296 tests with 11 skips. They include same-path requests answered
out of order, a failed request, a native form POST returning 422 and a
burst of 13 requests (10 retained, 3 omitted). The graph keeps one
example for an observed route. The control record retains the bounded
sequence. See the [attribution rule](../../docs/adr/2026-12-22-bind-web-responses-to-browser-requests-within-one-press.md).

These exercises validate collection on controlled applications. Neither
the storefront nor the bookmark service reached the target action during
the eight-project run. No cart addition, saved bookmark or persistent change
is established by these checks.

### Guided visits on 22 December

The [separate Kiri trials](web-flows.md) reached the two target gestures.
Both used the same press journal as the browser pilot. The scripted starts
and signed-in test user do not change launch discovery or the earlier score.
