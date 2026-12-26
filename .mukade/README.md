# Portable Mukade config for Daodan tests, trials and benchmarks

Committed source of the Mukade profiles (`endpoints.json`): the named endpoints for the internal LiteLLM gateway (`https://llm.janura.com/v1/`). It is not itself a `MUKADE_DATA_DIR`: Mukade refuses one inside a git repository, so `tests/llm_gateway.py` stages `endpoints.json` into an external `MUKADE_DATA_DIR` outside the repository. No API key and no executable are committed here: everything but `endpoints.json`, this README and `.gitignore`, the on-demand binary (`bin/`) included, is ignored by `.mukade/.gitignore`.

The Janura gateway is up Monday to Friday, 08:30 to 19:00 Italian time. Outside that window it refuses connections: run live tests, trials and benchmarks inside it, and check when a failed run started before calling it a network or setup fault.

Daodan itself stays **default-off** for external users: nothing in `daodan/` hardcodes this folder or gateway.

## Profiles (`endpoints.json`)

| Profile | Use | Model | `max_output` | Key env |
|---|---|---|---|---|
| `janura` | General dev runs, manual trials | `janura-chat` | 16384 | `JANURA_LLM_API_KEY` |
| `janura-fast` | Live smoke tests (`pytest -m live_llm`) | `janura-chat` | 4096 | `JANURA_LLM_API_KEY` |
| `janura-bench` | Benchmarks (`box-context`, blind runs) | `janura-chat` | 16384 | `JANURA_LLM_API_KEY` |
| `openrouter-qwen-9b` | Pilot P, small | `qwen/qwen3.5-9b` | 16384 | `OPENROUTER_API_KEY` |
| `openrouter-qwen-27b` | Pilot P, large | `qwen/qwen3.5-27b` | 16384 | `OPENROUTER_API_KEY` |
| `openrouter-qwen4-35b` | Stack review benchmark | `qwen/qwen4-35b-a3b` | 16384 | `OPENROUTER_API_KEY` |
| `openrouter-mistral-5-nano` | Review recall trials at low cost | `mistralai/mistral-5-nano` | 16384 | `OPENROUTER_API_KEY` |
| `openrouter-sonnet` | Vision fallback | `anthropic/claude-sonnet-5.5` | 16384 | `OPENROUTER_API_KEY` |

`janura-chat` is an alias of the gateway: the model behind it changes without a change here. Documents say "the Janura model" and never the served model's name ([AGENTS.md](../AGENTS.md)).

Change `model` in `janura-fast` or `janura-bench` when separate models are added to the gateway.

## Usage

1. Export the key in your shell (never commit it):
   ```powershell
   $env:JANURA_LLM_API_KEY = "<virtual-key>"
   ```
2. Download the verified `mukade` CLI on demand into `.mukade/bin/` (Windows):
   ```powershell
   python tests/llm_gateway.py setup
   ```
3. Check models or send a quick prompt through Mukade:
   ```powershell
   python tests/llm_gateway.py models
   python tests/llm_gateway.py ask "Reply with OK"
   ```
4. Run the live tests:
   ```powershell
   $env:DAODAN_LIVE_LLM = "1"
   python -B -m pytest tests/test_llm_gateway.py -q
   ```
   No Mukade release has a program for Linux: the run there waits for its [conversion](../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal).
5. Use with Daodan boxes or UI detection (Mukade requires `MUKADE_DATA_DIR` outside any git repository; `tests/llm_gateway.py` stages `.mukade/endpoints.json` into `%TEMP%\daodan-mukade-data` automatically):
   ```powershell
   $env:MUKADE_DATA_DIR = Join-Path $env:TEMP daodan-mukade-data
   New-Item -ItemType Directory -Force $env:MUKADE_DATA_DIR | Out-Null
   Copy-Item .mukade\endpoints.json (Join-Path $env:MUKADE_DATA_DIR endpoints.json)
   $env:DAODAN_MUKADE = (Resolve-Path .mukade\bin\mukade.exe).Path
   $env:DAODAN_TASK = '{"engine":"remote","endpoint":"janura-bench"}'
   $env:DAODAN_UI_ENGINE = '{"engine":"remote","endpoint":"janura-fast"}'
   ```
