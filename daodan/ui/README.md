# `daodan.ui`

Says which user interfaces a project has, the kind and surface of each, and the command that starts it. It reads the
technologies `stack-analyser` recognised and, optionally, a context packet of modules and trimmed manifest snippets,
and asks a model. Without a model it answers a stub with a declared gap
([ADR](../../docs/adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)).

## Contract

`detect(stack, *, context=None, root=None, model=None) -> Detection`

- **Input** `stack`: the `found` list of `stack.json`, a raw `stack-analyser` component tree, a sequence of technology
  entries, or a `ContextPacket` (schema `daodan/ui-context/v1`: `stack`, `modules`, `edges`, `paths`, `files`). A
  packet may also be passed as `context`. `model` is any callable of the `Model` protocol returning
  `(targets, gaps)`.
- **Output** `Detection.to_dict()`:

  | Field | Value |
  | --- | --- |
  | `schema` | `daodan/ui/v1` |
  | `state` | `ran`, or `stub` |
  | `stack` | the normalised entries: `id` and `signs` (`sign`, `value`, optional `path` and `line`) |
  | `targets` | each `technology`, `kind` (`app`, `docs`, `workbench`), `surface` (`web`, `webview`, `desktop`, `tui`, `android`, `ios`, `windows`), `root`, `command` (`null`, or `argv`, `cwd` and optional `port`) and optional `name` |
  | `gaps` | each `kind`, `detail` and optional `remedy` |

- **States**: `stub` when no `model` is given (no targets, gap `ui_model_unavailable`), and when the model reported
  `ui_model_error` and no target is left. `ran` otherwise.
- **Command check** (`validate.check_command`): every start command a model gives is checked before it is returned. A
  shell wrapper, a shell operator, a control character, an absolute host executable, a `..` segment or a forbidden
  executable rejects it; with a packet, so do a working folder, a `package.json` script or a local file the project
  does not show. A command that cannot be built (a folder outside the project, no words, a port out of range) is
  rejected too. A rejected command becomes `null` on its target, with the gap `ui_command_rejected`.
- **What it does not name**: a target speaks for its own `root` alone. A folder without one is a folder the answer says
  nothing about, never one with no interface.

  **Example.** The model says that the shop is a web app and starts from `/app`, the folder of its Dockerfile. The shop
  stays in `targets` with `command: null`, and `ui_command_rejected` says that the folder is not in the project.
- **Gap kinds**: `ui_model_unavailable`, `ui_model_error`, `ui_model_malformed`, `ui_command_rejected`; `server.py`
  names `ui_runtime_error` for its caller.

## Commands

```sh
daodan ui check
daodan ui detect <stack-or-context.json | -> [--root DIR] [--model-url URL] [--llama-bin FILE --gguf FILE]
python -m daodan.ui check | detect ...
```

`check` prints `ok (stub: small UI model not wired)` and exits 0, or prints the problems on standard error and exits 1.
`detect` prints the `daodan/ui/v1` record and exits 0; an unreadable input, an input over 32 MiB, or `--llama-bin`
without `--gguf` (and the reverse) exits 2 with the cause on standard error.

## Models

- `RemoteModel` (`remote_model.py`) asks an OpenAI-compatible server (`llama-server`, Ollama) through the Mukade command
  (`mukade ask remote --json --schema`, protocol `openai-chat`, in an empty working folder); only `/health` is plain
  HTTP. The endpoint must be loopback (`127.0.0.1`, `localhost`, `::1`) unless `allow_remote=True`, and carries no
  credentials, query or fragment. `RemoteModel.from_env()` reads `DAODAN_UI_MODEL_URL` (unset: no model),
  `DAODAN_UI_MODEL_NAME` (default `daodan-ui`) and `DAODAN_UI_MODEL_API_KEY`. `detect --model-url` takes the URL from
  the command line. A call that times out ends Mukade's process tree; on Windows with `taskkill`, started by its
  absolute path from an absolute `PATH` entry, never by its bare name (without one, the process is killed directly).
- The prompt holds the project's own text, so it reaches a model only through `mask`, the secret check the caller
  gives `RemoteModel`, `ManagedLlamaServer` and `main` (`RemoteModel.prompt`): each file of the packet under its own
  path (`mask(text, path)`, since a rule scoped to a path reads a text only so), then the whole prompt
  (`masked_prompt`). `daodan ui` gives Daodan's
  (`daodan.core.llm_orchestrator.mask_prompt`), which this package cannot import. Without one (`python -m
  daodan.ui`), or when it fails, nothing is sent and the model's answer is the gap `ui_model_error`.
- `ManagedLlamaServer` (`server.py`) starts a prebuilt `llama-server` on `127.0.0.1` and an ephemeral port for the
  length of a `with` block, without a shell and outside the project (`detect --llama-bin --gguf`). The module names
  `DAODAN_UI_LLAMA_BIN`, `DAODAN_UI_LLAMA_URL`, `DAODAN_UI_LLAMA_SHA256`, `DAODAN_UI_GGUF_PATH`, `DAODAN_UI_GGUF_URL`
  and `DAODAN_UI_GGUF_SHA256`; `daodan.core.ui_runtime` reads them to find or fetch the binary and the model file, and
  refuses a download without its SHA-256.

## What it never does

It imports nothing from `daodan.core` and uses the standard library only. It runs no command it proposes and no file
of the project. In the pipeline the packet is built and the record cached as `ui.json` by `daodan.core.ui_context`,
not here; see [AI touchpoints](../../docs/architecture/services/ai-touchpoints.md).

## Tests

`tests/test_ui_module.py` holds the contract: no import of `daodan.core`, the stub, the accepted inputs, the command
check, the loopback rule, the secret check of the prompt, verified downloads and the managed server.
`tests/test_ui_pipeline_and_runner.py` covers the packet and `ui.json` in the pipeline.

## Limits

No model ships with Daodan: a person configures one. The packet's prompt is cut to `PROMPT_MAX_CHARS` (20,000)
characters.
