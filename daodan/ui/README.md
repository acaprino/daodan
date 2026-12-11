# `daodan.ui`

Modulo autonomo per il riconoscimento delle interfacce utente e del relativo comando di avvio a partire dalla lista prodotta da `stack-analyser` e dal pacchetto di contesto pre-Step-7 (`ContextPacket`). Non importa nulla da `daodan.core`.

## Contratto

- **Ingresso (`detect(stack, *, context=None, root=None, model=None)`)**: accetta `stack.json` (`found`), il payload grezzo di `stack-analyser` (`evidence` / `childs`), una sequenza di voci tecnologiche oppure un `ContextPacket` (`daodan/ui-context/v1`: `stack`, `modules`, `edges`, `paths`, `files`).
- **Uscita (`Detection`, schema `daodan/ui/v1`)**:
  - `state`: `"stub"` senza `model`, o quando il modello fallisce (lacuna `ui_model_error`) e non dà nessun target valido; `"ran"` altrimenti;
  - `stack`: la lista normalizzata di `StackEntry` ricevuta;
  - `targets`: tupla di `UITarget` (`name` opzionale, `technology`, `kind` in `app`/`docs`/`workbench`, `surface`, `root`, `command` opzionale `StartCommand(argv, cwd, port)`);
  - `gaps`: tupla di `Gap` (`kind`, `detail`, `remedy`).

## Stato attuale (black-box stub)

In attesa dell'addestramento del modello LLM piccolo dedicato, `detect` senza `model` esplicito opera come black-box stub deterministico: restituisce `state="stub"`, `targets=()` e la lacuna esplicita `ui_model_unavailable`.

## Comandi

```bash
daodan ui check
daodan ui detect stack.json
```
