# Call every model through Mukade CLI and discover harnesses with Vago CLI

- **Status:** Accepted
- **Date:** 2026-12-09

## Context

Daodan asks a language model in several places: the App (free questions, link rules, the system map), the delegated
tasks `commands` and `runnable`, and the optional UI detection of the module step. Each place had grown its own adapter: an
OpenAI-compatible HTTP client, adapters for the Claude Code and Codex command lines, `Command` and `McpTool` engines,
and direct `/v1/chat/completions` requests in `daodan/ui/llama.py`. Every change of a vendor's CLI or API was code in
Daodan, and finding local harness installations (system, portable, bundled) was Daodan's own logic. The suite has two
command-line tools for this: Vago lists local harness installations; Mukade lists models and runs a prompt against a
local harness or an HTTP API, with tool isolation and a JSON Schema.

## Decision

- **One discovery point, one execution point.** Vago CLI discovers local harnesses (`vago list --json`,
  `vago.installations/1`), read-only: Daodan never calls `install`, `clean`, `reset` or `uninstall`. Mukade CLI lists
  models (`mukade models --json`, `mukade.models/1`) and runs every outgoing model call (`mukade ask --json`,
  `mukade.ask/1`).
- **One contract**, `daodan/core/engines.py`: `MukadeRemote` for HTTP APIs (OpenAI Chat and Responses, Anthropic,
  Ollama, vLLM, `llama-server`), `MukadeHarness` for the local harnesses of `MUKADE_HARNESSES`, plus
  `discover_harnesses`, `list_models`, `configured` and `probe`. Daodan holds no adapter per vendor, no HTTP chat
  client and no LLM SDK (`pyproject.toml`).
- **Each call**: the prompt, already masked by the secret check, on stdin, with `--json`, `--timeout` and, where the harness
  supports it, `--ephemeral`. A local harness runs with `--cwd` in a folder of Daodan's own outside the project (a
  temporary one for a delegated task). A call without tools adds `--no-tools`; a delegated task's JSON Schema goes as
  `--schema` to an HTTP API and in the instruction for a local harness (`DECODES`). The App gives the engine Daodan's
  MCP server, allowed only the task's tools (`_allowed`, enforced server-side with `--allow-tools`); for an HTTP API
  through `--mcp`. An API key reaches only the child's environment, named by `--key-env`.
- **Binaries** resolve only from an absolute override (`DAODAN_VAGO`, `DAODAN_MUKADE`), the bundled tools folder
  (`DAODAN_TOOLS_DIR`, or `<runtime>/../tools` in an isolated bundle) or absolute `PATH` entries
  (`engines.tool_executable`), never from the working folder. A missing binary is an explicit error, with no fallback.
- **The answer arrives at the end of the turn**; nothing is streamed.
- **The Windows desktop zip** carries only `vago.exe`, `mukade.exe` and `mukade-chat.exe` of the Mukade release
  `engines.MUKADE_VERSION` names (never `vago-ui.exe` or `mukade-ui.exe`), with their licences and `PROVENANCE.json` (tag,
  version, asset, SHA-256), checked at build time (`.github/scripts/bundle-tools.mjs`). The wheel carries none.
- **Default off.** With no engine configured, nothing is sent to any model: `engines.setting` yields no engine and a
  delegated task's record is `stub`.

## Alternatives considered

- Daodan's own adapter per vendor and an HTTP Chat Completions client: removed; every vendor change was Daodan's
  code.
- An LLM SDK as a dependency: rejected for the same reason.
- Streaming answers (`--stream`) in the first version: deferred to the backlog.

## Consequences

- What a harness or a provider supports (tools, schema decoding, effort) is Mukade's; Daodan follows Mukade's releases
  (the bundle check requires `mukade ask remote` with `--base-url`, `--mcp`, `--schema`, `--system-file`, `--vision`
  and `--max-vision-bytes`).
- Model endpoints are outside the container's egress proxy; what a local harness or an external MCP host forwards is
  outside Daodan's control.
- The local EmbeddingGemma encoder (not a text model) and the calls an assistant makes into Daodan's MCP server stay
  outside Vago and Mukade.
- Until Mukade verifies `--mcp` for local harnesses, `MukadeHarness` passes Claude Code's and Codex's own MCP and
  sandbox flags after `--`; the other harnesses refuse a task with Daodan's MCP tools.
- The standalone `daodan.ui` imports nothing from `daodan.core`, so `daodan/ui/remote_model.py` keeps its own copy of
  the binary resolution (`_mukade_executable`) and checks a `llama-server`'s `/health` over HTTP; its inference goes
  through Mukade.

## Evidence

- [AI touchpoints](../architecture/services/ai-touchpoints.md), «Contract» and «Engine adapters»
- [`tests/test_codebase_map_host_programs.py`](../../tests/test_codebase_map_host_programs.py),
  [`tests/test_boxes.py`](../../tests/test_boxes.py),
  [`tests/test_daodan_desktop.py`](../../tests/test_daodan_desktop.py)

## Related

- [Leave no project file out for its name; mask secrets with Daodan's engine, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
- [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
- [Let a UI model speak only for the interfaces it names, and keep detection a stub until a person configures one](2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)
