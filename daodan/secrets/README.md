# `daodan.secrets`

Modulo autonomo e **unico punto in Daodan** che dice se un nome è un file d'ambiente (`.env`, `.env.*`, `.env-*`, `.env_*`, `.flaskenv`, `.flaskenv.*`, `*.env`) e se è un esempio pubblicato. Non importa nulla da `daodan.core`, non apre file e non cammina l'albero del progetto.

Nessun file è escluso o trattato a parte per il suo nome (regola del proprietario, 10 dicembre 2026: ciò che è nel progetto è nel progetto): un segreto in un testo lo oscura Secretlint (`daodan.core.secret_mask`) dove il testo parte per un modello. Il nome di un file d'ambiente serve solo al container: i valori dei `.env` della copia diventano segnaposto prima che parta il codice del progetto (`container.dotenv_values`, `named`).

## Struttura

- `data/secret-files.json`: l'anagrafica (`schema: "daodan/secret-files/v1"`) dei pattern di file d'ambiente e delle parole degli esempi pubblicati (`example`, `sample`, `template`, `dist`).
- `__init__.py`:
  - riusa il catalogo Linguist `Dotenv` da `daodan.formats` per costruire `ENV_PATTERNS`;
  - espone `classify(name) -> Classification` (`env_secret`, `env_example`, `none`), `is_env_file`, `is_env_example`;
  - espone `filter_env_paths` e `find_env_shell` (comando POSIX `find` per il container).

## Comandi

```bash
daodan secrets check
daodan secrets classify .env .env.example service.env server.pem
```
