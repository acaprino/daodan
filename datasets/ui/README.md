# Dataset `daodan.ui` (v4)

Dataset JSONL bilanciato di addestramento e valutazione per il modello LLM piccolo dietro `daodan.ui`, composto da:
- i progetti reali di `examples/` con `.daodan` pronto (`.daodan` in sola lettura + `commands.json` + `source.json`);
- i repository reali verificati in `curated.json` (negativi puri, librerie UI senza app, TUI, UI Python, webview e desktop nativi).

## Struttura

- `build.py`: generatore deterministico e lint/validatore (`--check`). Legge solo i fatti pre-Step-7 (`modules` senza `start`/`test`, `edges`, `stack`, `paths` allineati a `daodan.core.ui_context` tramite `daodan.ui.packet`), scarica in `.cache/` (fuori da Git) i manifesti, orchestratori, config UI e blocchi comando dei README ai commit fissati dentro il tetto effettivo di **20.000 caratteri** (`2.400` char per file, `modules`/`edges`/`paths` limitati nei monorepo), ricava target canonici con `name` a vocabolario chiuso, `technology` da `STACK`/`MODULES`, zero chiavi duplicate, comandi radicati nel prompt e validati da `daodan.ui.validate_command` (oppure `command: null` + gap `no_start_command`).
- `curated.json`: 93 repository pubblici verificati con commit fissato e alberi file reali per bilanciare negativi puri, falsi amici e superfici meno frequenti.
- `test.jsonl`: split di test **congelato** (27 progetti); `build.py` lo mantiene invariato byte per byte (salvo `--rebuild-test`) ed esclude automaticamente le org presenti in `test.jsonl` da `train`/`val`.
- `all.jsonl`, `train.jsonl`, `val.jsonl`, `test.jsonl`: 1 riga per progetto (UTF-8 senza BOM, LF, schema `daodan/ui-dataset/v1`, split stratificato per organizzazione GitHub senza cross-split leakage).
- `report.json`: riepilogo metriche di copertura, grounding nel prompt 20k, validità comandi, integrità `test_sha256` e contatori lint su `train`/`val`.

## Uso

```bash
python datasets/ui/build.py
python datasets/ui/build.py --check
```
