# Dataset `daodan.ui` (v2)

Dataset JSONL bilanciato di addestramento e valutazione per il modello LLM piccolo dietro `daodan.ui`, composto da:
- i progetti reali di `examples/` con `.daodan` pronto (`.daodan` in sola lettura + `commands.json` + `source.json`);
- i repository reali verificati in `curated.json` (negativi puri, librerie UI senza app, TUI, UI Python, webview e desktop nativi).

## Struttura

- `build.py`: generatore deterministico e validatore (`--check`). Legge solo i fatti pre-Step-7 (`modules` senza `start`/`test`, `edges`, `stack`, `paths` allineati a `daodan.core.ui_context`), scarica in `.cache/` (fuori da Git) i soli manifesti, orchestratori, config UI e blocchi comando dei README ai commit fissati, ricava i bersagli UI canonici con comandi di avvio shell-safe validati da `daodan.ui.validate_command` e verifica schema, anti-leakage, grounding e validità.
- `curated.json`: 41 repository pubblici verificati con commit fissato per bilanciare negativi puri, falsi amici (`CustomTkinter`, `pywebview`, `zustand`, `tailwind-merge`, `rich`, `gum`), `tui`, `desktop`, `webview` e framework UI Python (`streamlit`, `reflex`, `gradio`, `nicegui`, `customtkinter`, `pyside6`, `wxpython`, `textual`).
- `all.jsonl`, `train.jsonl`, `val.jsonl`, `test.jsonl`: esempi completi (1 riga per progetto, schema `daodan/ui-dataset/v1`, split stratificato rigorosamente per progetto).
- `report.json`: riepilogo metriche di copertura, grounding, validità comandi e budget token.

## Uso

```bash
python datasets/ui/build.py
python datasets/ui/build.py --check
```
