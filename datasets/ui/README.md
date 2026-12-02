# Dataset `daodan.ui` (v2)

Dataset JSONL bilanciato di addestramento e valutazione per il modello LLM piccolo dietro `daodan.ui`, composto da:
- i progetti reali di `examples/` con `.daodan` pronto (`.daodan` in sola lettura + `commands.json` + `source.json`);
- i repository reali verificati in `curated.json` (negativi puri, librerie UI senza app, TUI, UI Python, webview e desktop nativi).

## Struttura

- `build.py`: generatore deterministico e validatore (`--check`). Legge solo i fatti pre-Step-7 (`modules` senza `start`/`test`, `edges`, `stack`, `paths` allineati a `daodan.core.ui_context`), scarica in `.cache/` (fuori da Git) i soli manifesti, orchestratori, config UI e blocchi comando dei README ai commit fissati (garantendo JSON integro per `package.json`/`composer.json` e `.pbxproj` compatti), ricava i bersagli UI canonici con comandi di avvio shell-safe validati da `daodan.ui.validate_command` (senza segnaposto né porte non grounded) e verifica schema, anti-leakage, grounding e validità.
- `curated.json`: 96 repository pubblici verificati con commit fissato e alberi file reali per bilanciare negativi puri e falsi amici (`CustomTkinter`, `pywebview`, `ratatui`, `bubbletea`, `ink`, `fyne`, `iced`, `zustand`, `tailwind-merge`, `rich`, `gum`, `ora`, `indicatif`, `tqdm`), `windows` (WinUI 3, WPF, WinForms, Avalonia, Flutter), `workbench` (Storybook, Ladle, GraphiQL, React Email), `tui`, `desktop`, `webview`, `ios`/`android` e framework UI Python (`streamlit`, `reflex`, `gradio`, `nicegui`, `customtkinter`, `pyside6`, `wxpython`, `textual`).
- `all.jsonl`, `train.jsonl`, `val.jsonl`, `test.jsonl`: esempi completi (1 riga per progetto, schema `daodan/ui-dataset/v1`, split stratificato per organizzazione GitHub senza cross-split leakage).
- `report.json`: riepilogo metriche di copertura, grounding, validità comandi e budget token.

## Uso

```bash
python datasets/ui/build.py
python datasets/ui/build.py --check
```
