# `daodan.formats`

Modulo autonomo per l'anagrafica dei formati, il catalogo statico di base estratto da GitHub Linguist e la disambiguazione sul contenuto delle estensioni condivise. Non importa nulla da `daodan.core`.

## Struttura

- `data/file-formats.json` (`register.py`): l'anagrafica curata da Daodan — i linguaggi letti con simboli (`languages`), i file registrati senza simboli (`documents`, `presentation`, `stack_sources`, `manifests`, `makefiles`) e le cartelle escluse (`dependency_directories`, `build_folders`, `read_dot_directories`). I pattern dei file di segreti e configurazioni d'ambiente vivono in `daodan.secrets`.
- `data/linguist-catalog.json` (`catalog.py`): nucleo statico estratto dai soli file YAML (`languages.yml`, `vendor.yml`, `documentation.yml`) del gem `github-linguist` fissato per versione e SHA-256. Nessun codice, grammatica o euristica di Linguist viene installato o eseguito; fornisce nomi/tipi per i file `unread` e le espressioni di percorso `vendor`/`documentation`.
- `data/language-rules.toml` e `rules/` (`detection.py`): disambiguazione sul contenuto per le estensioni condivise prima del ripiego sull'estensione:
  - schede letterali in `data/language-rules.toml` (`ts.xml-document`, `sql.oracle-words`), ognuna con `why`, `source` e campioni `yes`/`no`;
  - classi in `rules/` (`sql_rowtype.py` per `%TYPE`/`%ROWTYPE`, `header.py` con l'albero sintattico C/C++ e direttive Objective-C per `.h`).

## Manutenzione e aggiornamento

1. **Aggiungere o modificare un formato**: modifica `data/file-formats.json`, poi rigenera il catalogo e verifica:
   ```bash
   daodan formats build
   daodan formats check
   ```
   (`daodan formats` usa le grammatiche verificate per SHA-256 di Daodan e controlla anche l'allineamento con `SUPPORTED_LANGUAGES`; in isolamento senza `daodan.core` si può invocare `python -m daodan.formats check` se `tree-sitter-c` e `tree-sitter-cpp` sono installati o `header.PARSER` è legato).
2. **Aggiungere una regola sul contenuto**: aggiungi una scheda `[[rule]]` in `data/language-rules.toml` (o una classe in `rules/` registrata in `rules/__init__.py`) con campioni `yes` e `no`, poi lancia `daodan formats check`.
3. **Aggiornare la versione base di Linguist**: aggiorna `VERSION` e `SHA256` in `catalog.py` e lancia `daodan formats build [--gem FILE]`.
