# `daodan.secrets`

Modulo autonomo e **unico punto in Daodan** per identificare file di segreti e file di configurazione d'ambiente (`.env`, `.env.*`, `.env-*`, `.env_*`, `.flaskenv`, `.flaskenv.*`, `*.env`, chiavi, certificati, credenziali, `.envrc*`, `*.tfvars*`, state). Non importa nulla da `daodan.core` e non cammina l'albero del progetto: riceve nomi o percorsi già raccolti da `file_inventory`, `tree_scope`, `container`, `stack_recognition`, `review_guard` e `daodan.ui`.

## Struttura

- `data/secret-files.json`: anagrafica unica (`schema: "daodan/secret-files/v1"`) dei pattern di file d'ambiente, parole degli esempi pubblicati (`example`, `sample`, `template`, `dist`), file di segreti/credenziali (`secret_files`), percorsi sensibili (`secret_paths`: `.aws/credentials`, `.kube/config`, `.docker/config.json`, `.gem/credentials`) e nomi sospetti (`*secret*`, `*credential*`).
- `__init__.py`:
  - riusa il catalogo Linguist `Dotenv` da `daodan.formats` per costruire `ENV_PATTERNS` (`.env`, `.env.*`, `.env-*`, `.env_*`, `.flaskenv`, `.flaskenv.*`, `*.env`);
  - espone `classify(name, path=None, *, content_scanner=None) -> Classification` (`env_secret`, `env_example`, `secret_file`, `secret_content`, `suspect_name`, `none`);
  - verifica localmente l'entropia sui soli nomi sospetti regolari (mai FIFO o file già vietati dal nome) e accetta un `content_scanner` opzionale (es. Secretlint 14.0.1 via `daodan.core.secret_mask`);
  - espone `filter_env_paths`, `classify_paths` e `find_env_shell` (comando POSIX `find` per il container).

## Comandi

```bash
daodan secrets check
daodan secrets classify .env .env.example service.env server.pem
```
