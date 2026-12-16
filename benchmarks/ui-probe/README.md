# UI exploration pilot

Run on Modal from this branch via `gh workflow run modal.yml --ref ui-probe -f run=ui-probe -f only=rounds`.
Use the existing pinned Mukade image, janura-fast, 900 s, openai-chat, stdio and a strict final schema.
Daodan exposes only a counter. Each call needs the random ticket returned by the previous call.
Pass if both the server journal and Mukade record exactly 40 calls in 40 rounds and the final JSON says done.
If no ticket was accepted, try without the schema as a diagnostic. Reported usage is from Mukade.
A failed inference without usage is missing data. No model output or tickets go into the results.

## ConvertX

Use `-f only=convertx` for one web pilot. The catalog pin runs in Kiri (Modal VM 4 CPU, 16 GiB).
The separate Mukade worker has the model key. Use Daodan's one-analysis approvals and record the answers.
Measure 200 numbered echoes on one Kiri exec -i connection before the actions. R0 requires all in order and
median <= 500 ms. The timer excludes browser work, Modal transport and startup. Stop on a missing echo.

Use a separate DB_PATH per start and a fresh Chromium context. P runs explore.cjs then probes / in a clean
context. D fills the two typed fields and submits once as a positive control. M uses janura-bench from the
first screen. H runs P again then offers the same disposable credentials to the model on the remaining pages.
R restores M by role, name, input type and occurrence, three times from empty databases. Require the same
destination path and error status at each step. For a diagnostic without inference use `-f only=control` (P, D,
one replay of D). App preparation and assets are shared. The Firefox/WebKit paths and ZAP are outside this pilot.

The signal is successful navigation past setup and distinct HTTP 200 GET paths after actions. Inspect the
method, status and destination in the trace. Count distinct browser CDP event locations separately. Bun has
no per-action recorder in app._recorded. HTTP paths and browser frames do not establish step 6 coverage.
40 tool rounds maximum per model, limited to six operations on local test data. Report duration and token usage
when present. No default changes or multi-project inferences from this single pilot.

The extended `control` run skips static indexing and uses no model. P+ repeats P retaining browser
storage in memory between visits, including the final probe of /. Compare the final document and
read-only SQLite user and job counts against P. D and MCP use the same three typed targets from a
fresh setup. The latter uses the bundled MCP client and server with testing capability and an
init-page hook. Record tool response lengths and elapsed ms, raw fixture echoes, reachability of
the refs and generation of locators. A debugger pause alone does not identify a project handler.

### Bun interval check

B0 and B use the pinned standalone `bun run src/index.tsx` command, after the development server has
prepared assets. Only B preloads the benchmark adapter. It exports two private helpers in a staged copy
of Daodan's own Bun test recorder and reuses its loader, Babel plugin and call hooks. The Kiri launcher
retains the same CPU and memory bounds. No new dependency or application changes. The adapter reports
caller sites only, without attempting to resolve callees via the inspector. Use the existing
`app.makeRecorder` signals, take a 400 ms idle interval and bracket each UI action. Require the same
registration effects in B0 and B, answered marks and at least one registration call site absent from idle
and both fills. Report skipped files and failures separately. This trial cannot qualify general Bun support.

Bdev repeats the typed actions on the actual `scripts.dev` start with Bun's preload through
`BUN_OPTIONS`. Check for a ready signal and answered intervals independently of B. A missing recorder
does not count as zero calls. MCP receives the actual headless-shell executable under Daodan's browser
prefix. Its default full Chromium executable is absent from the pinned installation.

For the live pilot, retain three replays on the original dev launch and one additional replay on the
standalone Bun start with the recorder. Compare HTTP sequences and database counts independently of the
path test. Record any difference in the two launches separately. The model never gets the call-site log.

After Bdev passes, repeat MCP with the same dev recorder. Ask for `browser_snapshot` explicitly
after navigation. Check whether it returns all three hook refs and whether the same click activates
the direct arm's number of call sites. Compare DB changes separately. Subsequent live runs use Bdev
for the fourth replay.
