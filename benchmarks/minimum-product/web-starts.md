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
