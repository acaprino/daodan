# `daodan.ui`

Modulo autonomo per il riconoscimento delle interfacce utente e del relativo comando di avvio a partire dalla lista prodotta da `stack-analyser`. Non importa nulla da `daodan.core`.

## Contratto

- **Ingresso (`detect(stack, *, root=None, model=None)`)**: accetta il record `stack.json` (`found`), il payload grezzo di `stack-analyser` (`evidence` / `childs`) oppure una sequenza di voci tecnologiche, normalizzandoli in tuple immutabili `StackEntry` (`id` e `signs`).
- **Uscita (`Detection`, schema `daodan/ui/v1`)**:
  - `state`: `"stub"` finché il modello non è collegato, `"ran"` quando un `model` risponde;
  - `stack`: la lista normalizzata di `StackEntry` ricevuta;
  - `targets`: tupla di `UITarget` (`technology`, `kind`, `surface`, `root`, `command` opzionale `StartCommand(argv, cwd, port)`);
  - `gaps`: tupla di `Gap` (`kind`, `detail`, `remedy`).

## Stato attuale (black-box stub)

In attesa dell'addestramento del modello LLM piccolo dedicato, `detect` senza `model` esplicito opera come black-box stub deterministico: restituisce `state="stub"`, `targets=()` e la lacuna esplicita `ui_model_unavailable`.

## Comandi

```bash
daodan ui check
daodan ui detect stack.json
```
