# Portable Mukade config for Daodan tests, trials and benchmarks

Committed Mukade `MUKADE_DATA_DIR` containing the named endpoints for the internal LiteLLM gateway (`https://llm.janura.com/v1/`). No API key and no executable are committed here: runtime files (`cache/`, `tmp/`, `registry/`, `intent-prompts/`) and the on-demand binary (`bin/`) are ignored by `.mukade/.gitignore`.

Daodan itself stays **default-off** for external users: nothing in `daodan/` hardcodes this folder or gateway.

## Profiles (`endpoints.json`)

| Profile | Use | Model | `max_output` | Key env |
|---|---|---|---|---|
| `janura` | General dev runs, manual trials | `janura-qwen` | 16384 | `DAODAN_API_KEY` |
| `janura-fast` | Live smoke tests (`pytest -m live_llm`) | `janura-qwen` | 4096 | `DAODAN_API_KEY` |
| `janura-bench` | Benchmarks (`box-context`, blind runs) | `janura-qwen` | 16384 | `DAODAN_API_KEY` |

Change `model` in `janura-fast` or `janura-bench` when separate models are added to the gateway.

## Usage

1. Export the key in your shell (never commit it):
   ```powershell
   $env:DAODAN_API_KEY = "<virtual-key>"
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
4. Run live tests on Modal (uses Modal secret `daodan-llm` with `DAODAN_API_KEY`):
   ```powershell
   python tests/modal_pytest.py --live-llm tests/test_llm_gateway.py -q
   ```
5. Use with Daodan boxes or UI detection (Mukade requires `MUKADE_DATA_DIR` outside any git repository; `tests/llm_gateway.py` stages `.mukade/endpoints.json` into `%TEMP%\daodan-mukade-data` automatically):
   ```powershell
   $env:MUKADE_DATA_DIR = Join-Path $env:TEMP daodan-mukade-data
   New-Item -ItemType Directory -Force $env:MUKADE_DATA_DIR | Out-Null
   Copy-Item .mukade\endpoints.json (Join-Path $env:MUKADE_DATA_DIR endpoints.json)
   $env:DAODAN_MUKADE = (Resolve-Path .mukade\bin\mukade.exe).Path
   $env:DAODAN_TASK = '{"engine":"remote","endpoint":"janura-bench"}'
   $env:DAODAN_UI_ENGINE = '{"engine":"remote","endpoint":"janura-fast"}'
   ```
