# Le sorgenti di rotte scritte e spente, contro Noir, nelle condizioni del passo dinamico

**Stato (9 dicembre 2026):** dopo questa misura sono state tolte le sorgenti di Flask, FastAPI e Django, come dice la regola sotto, e
poi, per decisione del proprietario, anche il lettore di Express e Hono, che la stessa misura dà fuori. Il testo resta quello della
misura; i dati sono in `results/`. Gli script non sono più qui, perché misurano codice che non c'è: la misura si riesegue dal commit
`c2b1c175` (tutte e cinque le sezioni, con `measure.py`, `apps.py`, `counts.py` e `test_counts.py`).

## Domanda

Daodan ha cinque lettori di rotte scritti, provati e non eseguiti dal passo `find_entry_points`: le sorgenti di Flask, FastAPI e Django
(`daodan/core/entry_points/{flask,fastapi,django}_app.py`, con lo script che gira nel container) e il lettore degli alberi di Express e Hono
(`entry_points/express.py`, sull'host). Per i loro framework le rotte arrivano solo da Noir 1.5.0.

Le misure che li hanno spenti (24-28 novembre 2026, README cancellati con `831bf18b`, leggibili con
`git show 831bf18b^:benchmarks/<nome>-routes/README.md`) chiudevano con due motivi:

1. **Le sorgenti Python non caricano l'applicazione nelle condizioni del passo 5.** Redash chiedeva un segreto, un Redis e il modulo
   dell'applicazione; shhh `FLASK_ENV`; il template FastAPI rifiutava i `.env` con i segnaposto; fastapi-users non aveva il punto d'ingresso.
2. **Dove caricano, Noir dà quasi le stesse rotte.** Flask +4 su 447, FastAPI 23 su 23 identiche, Django 0 funzioni su 132 su
   `healthchecks`; il lettore di Express legava 776 rotte contro 842, e la regola chiedeva almeno quanto Noir in ogni applicazione.

Il primo motivo non vale più per il passo dinamico. Dal 30 novembre 2026 (`a9ca53d6`) un comando di avvio riceve i valori veri dei `.env`
scelti (`dotenv_env`), i valori scritti dalla persona (`secret_env`), i servizi di Compose e della CI accanto (`container.beside`) e i
passi della CI. Il risolutore delle variabili non esegue niente: legge la pre-mappa, i file tracciati e i valori che la persona ha
scritto, e la pre-mappa è già un ingresso di `find_entry_points`. Le variabili possono quindi arrivare anche al passo 5; i servizi e i
passi della CI sono esecuzioni e restano del passo dinamico. Questa misura rifà tutte le prove nelle tre condizioni e decide con una regola
scritta prima della corsa.

Il secondo motivo cambia lettura. Le regole del 28 novembre trattavano ogni lettore come sostituto di Noir: «almeno quanto Noir in ogni
applicazione». Da `T1.C.4` l'unione è `entry_points.one_entry`: una rotta di Noir e una del lettore con lo stesso schema nello stesso file
sono un ingresso solo. Un lettore entra quindi come complemento, e la domanda giusta è che cosa aggiunge senza sbagliare.

## Condizioni

| Condizione | Che cosa ha il container | Dove si applica |
| --- | --- | --- |
| `static` | quello che `find_entry_points` gli darebbe oggi (`container_runner.runner`): i `.env` tracciati con i segnaposto `./daodan-dotenv-...`, nessun servizio, nessun valore della persona | sorgenti Python |
| `resolved` | lo stesso runner con le sole variabili del posto `starts` che dà il risolutore (`dynamic.variables_of` e `resolve_env`, attraverso `dynamic.runner.beside`): valori della CI e dei `.env` d'esempio, valori veri dei `.env` tracciati, valori della persona (`apps.py`, `values`, tenuti con `commands.set_env_values` come li tiene l'App). Nessun servizio, nessun passo della CI | sorgenti Python |
| `dynamic` | le stesse variabili, più i servizi di Compose e della CI e i passi della CI, dentro `container.beside`, come il passo dinamico li dà ai comandi di avvio | sorgenti Python |
| `tree` | il lettore sugli alberi dello snapshot, sull'host, senza container | Express, Hono |

Noir gira com'è nel passo (`pipeline.run` fino a `find_entry_points`, comandi del container accesi). Le righe di ciascuno sono legate dal
legatore di Daodan (`binder.bind`) su `flows.Facts` propri e confrontate da `counts.compare`. Una rotta è (metodo, schema del percorso,
funzione); la funzione è la dichiarazione, non il nome.

## Applicazioni

Le stesse delle misure precedenti, agli stessi commit (`apps.py`), più le fixture dei test delle sorgenti Python come controllo.

| Framework | Applicazioni vere | Controllo |
| --- | --- | --- |
| Flask | `ctfd`, `redash`, `microblog-api`, `shhh` | `flask-fixture` |
| FastAPI | `fastapi-template`, `fastapi-users` | `fastapi-fixture` |
| Django | `healthchecks`, `defectdojo`, `bakerydemo` | `django-fixture` |
| Express | `node-express-boilerplate`, `anything-llm`, `juice-shop`, `tududi` | |
| Hono | `documenso`, `ramen-api`, `hono-open-api-starter` | |

I valori della persona (`values`) sono solo quelli che l'applicazione documenta per avviarsi, con un valore di prova: per `redash`
`FLASK_APP` e `REDASH_COOKIE_SECRET`, per `shhh` `FLASK_ENV`. Il resto viene dalla pre-mappa del progetto.

## Regola di decisione (scritta il 9 dicembre 2026, prima della corsa)

**Sorgenti Python**, per ogni framework, sulle sue applicazioni vere. Una condizione passa se valgono tutti e tre i punti sotto. Se
passa `resolved`, la sorgente si collega come complemento di Noir (`FRAMEWORK_SOURCES`) nel passo 5, con le variabili del risolutore. Se
passa solo `dynamic`, si collega nel passo dinamico, `run_and_observe`, che ha anche i servizi. Altrimenti resta fuori:

1. la sorgente dà righe in almeno metà delle applicazioni vere del framework;
2. le rotte che lega a una funzione che Noir non lega con quel metodo (`only_source`), sommate, sono almeno il 5% delle rotte che Noir lega;
3. il campione di `only_source` (20, seme 24, `counts.sample`), letto a mano sul sorgente, ha 0 legami sbagliati. Un legame è sbagliato se
   la funzione non è quella che la rotta esegue per ultima: il gestore, non un decoratore, un middleware o chi registra.

**Lettore di Express e Hono**, per ciascuna delle due sezioni, sulle sue applicazioni. Si collega come complemento in `entry_points.bound`
(`TREE_SOURCES`, già in `one_entry`) solo se tutte e tre valgono:

1. il campione di `only_source` (20, seme 24) ha 0 legami sbagliati, con la stessa definizione;
2. nel campione di `other_path` (stessa funzione e metodo, percorso diverso; 20, seme 24) il percorso del lettore è quello che
   l'applicazione serve in almeno 18 su 20, letto a mano sui prefissi del sorgente;
3. `only_source` più `other_path`, sommate, sono almeno il 5% delle rotte che Noir lega.

Una sorgente che non passa resta fuori, con la causa scritta qui. Se nessuna delle tre sorgenti Python passa i punti 1 e 2, il loro codice
si toglie, come propone `docs/backlog.md` («Codice morto in `daodan/core/entry_points/`»).

I numeri della condizione `static` dicono quanto pesano le variabili e i servizi; non entrano nella regola. Il campione si legge nella
condizione che decide (`--condition`).

## Parametri misurati

Per applicazione (`report.json`): per ogni condizione (`static`, `resolved`, `dynamic` o `tree`) `loaded`, i secondi, che cosa il container ha avuto (`given`: servizi, nomi delle
variabili, `.env` esportati, nomi dei valori della persona, passi della CI), gli stati e le lacune della sorgente, e `compare`:

| Campo | Che cosa conta |
| --- | --- |
| `source_bound`, `noir_bound` | rotte legate a una funzione del progetto da ciascuno |
| `same_route_and_function` | stesso metodo, schema e funzione |
| `same_function_other_path` | stessa funzione e metodo, percorso diverso |
| `only_source`, `only_noir` | funzioni legate con quel metodo da uno solo |
| `source_gaps` | lacune della sorgente per causa |

`measure.py` stampa a fine corsa, per framework e condizione, i numeri dei punti 1 e 2 (`counts.verdict`). I campioni si leggono con
`measure.py <work> --sample report.json --condition <condizione>`, sulla stessa macchina della corsa.

## Comandi

Su Modal, con il motore di Daodan (Kiri) in una VM: un gruppo per corsa, perché una corsa dura al più 55 minuti. I comandi
valgono al commit `c2b1c175`, dove gli script e il codice misurato ci sono ancora.

```
modal run tests/modal_engine_pytest.py --command "python benchmarks/route-sources/measure.py /tmp/routes ctfd redash microblog-api shhh flask-fixture --out benchmarks/route-sources/results/flask.json" --fetch benchmarks/route-sources/results/flask.json
modal run tests/modal_engine_pytest.py --command "python benchmarks/route-sources/measure.py /tmp/routes fastapi-template fastapi-users fastapi-fixture --out benchmarks/route-sources/results/fastapi.json" --fetch benchmarks/route-sources/results/fastapi.json
modal run tests/modal_engine_pytest.py --command "python benchmarks/route-sources/measure.py /tmp/routes healthchecks defectdojo bakerydemo django-fixture --out benchmarks/route-sources/results/django.json" --fetch benchmarks/route-sources/results/django.json
modal run tests/modal_engine_pytest.py --command "python benchmarks/route-sources/measure.py /tmp/routes node-express-boilerplate anything-llm juice-shop tududi --out benchmarks/route-sources/results/express.json" --fetch benchmarks/route-sources/results/express.json
modal run tests/modal_engine_pytest.py --command "python benchmarks/route-sources/measure.py /tmp/routes documenso ramen-api hono-open-api-starter --out benchmarks/route-sources/results/hono.json" --fetch benchmarks/route-sources/results/hono.json
modal run tests/modal_pytest.py --args "benchmarks/route-sources/test_counts.py -q"
```

## Limiti dichiarati prima della misura

- Gli script delle sorgenti Python caricano l'applicazione con il caricatore del framework (`ScriptInfo.load_app`, il caricatore di
  `fastapi-cli`, `manage.py shell -c`), non con l'`argv` del comando di avvio. Un modulo dell'applicazione scritto solo nell'`argv`
  (`uvicorn app.app:app` di fastapi-users) non lo raggiungono: resta una lacuna con la causa, non una regola nuova.
- I servizi partono come per i test (`dynamic.services`); il caricamento non chiede che il servizio risponda a una richiesta.
- Nel passo 5 i valori della persona ci sono solo se li ha già scritti, nell'App o in un'analisi precedente: alla prima analisi di un
  progetto `resolved` vale senza di loro. Per le applicazioni senza `values`, tutte tranne `redash` e `shhh`, le due cose coincidono.
- La corsa gira su Kiri in una VM Linux di Modal, non sul Docker di un utente.

## Risultati (Modal, 9 dicembre 2026, Kiri 0.3.2 in VM, Noir 1.5.0)

Corse: Flask `ap-iOlt4iUD6OQJ4zZuRJmlx7` (prima corsa) e la seconda corsa dei cinque gruppi, dopo le due correzioni sotto; dati interi in
`results/<framework>.json`. Le scelte della persona (`chosen`) e il metodo assente di Django nel confronto sono entrati dopo la prima
corsa, che dava `resolved` uguale a `static` e 0 rotte in comune su `healthchecks`: i numeri qui sono della seconda.

### Sorgenti Python

Rotte legate a una funzione del progetto; «solo sorgente» sono quelle che Noir non lega con quel metodo. La condizione è la migliore per
l'applicazione.

| Applicazione | `static` | `resolved` | `dynamic` | Sorgente | Noir | Stesse | Solo sorgente | Perché non carica |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| `ctfd` | carica | carica | carica | 98 | 249 | 94 | 4 | |
| `redash` | no | no | no | 0 | 160 | | | `uv.lock` indietro rispetto a `pyproject.toml` e `--locked`: nessun ambiente, `No module named 'flask'` |
| `microblog-api` | no | no | no | 0 | 28 | | | `.flaskenv` è un file di segreti dall'8 dicembre (`c2178fb6`): `FLASK_APP` arriva come segnaposto, `NoAppException` |
| `shhh` | no | carica | no | 4 | 6 | 4 | 0 | `static`: `FLASK_ENV` non c'è; `dynamic`: la preparazione con i 5 passi della CI non risponde («the flask setup failed: no answer») |
| `fastapi-template` | no | no | no | 0 | 23 | | | `FASTAPI_ENV` resta un segnaposto: il `.env` tracciato offre alla scelta solo le 6 variabili che Compose nomina |
| `fastapi-users` | no | no | no | 0 | 1 | | | `No module named 'fastapi_cli'` (`fastapi` senza `[standard]`) |
| `healthchecks` | carica | carica | carica | 177 | 255 | 177 | 0 | |
| `defectdojo` | no | no | no | 0 | 572 | | | `psycopg-c` non si costruisce nel ripristino: nessun ambiente |
| `bakerydemo` | no | no | no | 0 | 1 | | | Django è dichiarato dietro un `-r`: la sorgente non parte (`not_needed`) |
| `flask-fixture` | carica | carica | carica | 30 | 31 | 27 | 3 | |
| `fastapi-fixture` | carica | carica | carica | 32 | 27 | 24 | 7 | |
| `django-fixture` | carica | carica | carica | 34 | 32 | 23 | 2 | |

| Framework | Carica (punto 1) | Solo sorgente su Noir (punto 2) | Esito |
| --- | --- | --- | --- |
| Flask | 2 su 4 in `resolved` | 4 su 443 (0,9 %) | **fuori**: punto 2 |
| FastAPI | 0 su 2 | 0 | **fuori**: punti 1 e 2 |
| Django | 1 su 3 | 0 su 828 | **fuori**: punti 1 e 2 |

Il campione del punto 3 non serve: nessun framework passa i punti 1 e 2. Le fixture, scritte per rompere un lettore statico, sono le sole
dove le sorgenti aggiungono qualcosa (2-7 rotte).

**Esito della regola: nessuna delle tre sorgenti Python passa i punti 1 e 2, quindi il loro codice si toglie** (`docs/backlog.md`,
«Codice morto in `daodan/core/entry_points/`»). Le variabili e i servizi cambiano poco: `resolved` fa caricare solo `shhh`, che aggiunge 0
rotte; `dynamic` non fa caricare nessuna applicazione in più. Quello che ferma le sorgenti è il ripristino dell'ambiente (`redash`,
`defectdojo`), il modo in cui il progetto dichiara le dipendenze (`bakerydemo`, `fastapi-users`) e i file d'ambiente che non arrivano
(`microblog-api`, `fastapi-template`).

**Tolto il 9 dicembre 2026**, dopo `c2b1c175`: i sette moduli di `daodan/core/entry_points/` (`flask_app.py`, `flask_routes.py`,
`fastapi_app.py`, `fastapi_routes.py`, `python_script.py`, `django_app.py`, `django_routes.py`), i loro test e le loro fixture, e ciò
che serviva solo a loro (`container_runner.TOOLS["flask"]` con il ripristino Python del runner, `preparation.python_restores`).

### Lettore di Express e Hono

| Applicazione | Lettore | Noir | Stesse | Stessa funzione, percorso diverso | Solo lettore | Solo Noir |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `node-express-boilerplate` | 0 | 13 | 0 | 0 | 0 | 13 |
| `anything-llm` | 336 | 354 | 22 | 312 | 2 | 8 |
| `juice-shop` | 90 | 106 | 14 | 0 | 76 | 92 |
| `tududi` | 350 | 369 | 309 | 3 | 38 | 28 |
| `documenso` (Hono) | 35 | 84 | 8 | 27 | 0 | 49 |
| `ramen-api` (Hono) | 12 | 19 | 12 | 0 | 0 | 1 |
| `hono-open-api-starter` (Hono) | 0 | 0 | 0 | 0 | 0 | 0 |

Campioni letti a mano sui sorgenti ai commit fissati (seme 24):

- **Express, solo lettore (20):** 19 legami giusti, 1 sbagliato: `juice-shop` `POST /api/Addresss` (`server.ts:480`) è legato alla
  funzione che `security.appendUserId()` restituisce, un middleware che chiama `next()`; la rotta la serve il REST generato da finale.
  Gli altri sono la funzione che una fabbrica restituisce (`placeOrder()`, `retrieveBasket()`, ...), gestori scritti sul posto nei test
  di `tududi` e in un esempio di `anything-llm`, `handleOptions` di CalDAV.
- **Express, percorso diverso (20):** 20 su 20 di `anything-llm`; il percorso del lettore è quello servito. I gestori sono registrati su
  `apiRouter`, montato con `app.use("/api", apiRouter)` (`server/index.js:98`): il lettore compone `/api`, Noir lo perde (312 rotte).
- **Hono, solo lettore:** nessuna rotta.
- **Hono, percorso diverso (20):** 0 su 20; il lettore dà il percorso del solo sotto-router (`POST /forgot-password`), mentre
  l'applicazione lo serve sotto `<basePath>/api/auth/email-password/` (`packages/auth/server/index.ts:42`,
  `apps/remix/server/router.ts:123`). Il prefisso base viene da `NEXT_PUBLIC_BASE_PATH`.

| Sezione | Punto 1 (0 sbagliati) | Punto 2 (≥ 18 su 20) | Punto 3 (≥ 5 %) | Esito |
| --- | --- | --- | --- | --- |
| Express | 1 sbagliato su 20 | 20 su 20 | (116 + 315) su 842, 51 % | **fuori**: punto 1 |
| Hono | nessuna rotta | 0 su 20 | 27 su 103, 26 % | **fuori**: punto 2 |

La regola lascia il lettore fuori dal passo e non ne decide la rimozione. **Tolto il 9 dicembre 2026 per decisione del proprietario**,
dopo `378b25e0`: `entry_points/express.py` con i suoi test e fixture, `TREE_SOURCES`, la forma «span» del legatore (`binder.py`), che
solo lui usava, e le sezioni `express` e `hono` di `entry-queries.json`. Con lui va via l'unico lettore che componeva il prefisso `/api`
di `anything-llm`.

### Trovato a parte

- **La fixture di FastAPI era rotta dal 30 novembre:** `bb68716f` aveva riscritto `from app import` in `from daodan.core.app import` nei
  file del progetto analizzato (`tests/fixtures/benchmarks/fastapi-routes/fixture/app/`). Corretto in `d7e26497`, poi tolta con la sorgente.
- **`.flaskenv` è un file di segreti** (`c2178fb6`, `daodan/secrets/data/secret-files.json`): Flask lo documenta come il file pubblico
  delle variabili del comando `flask`, da tenere nel repository. Con il segnaposto, `FLASK_APP` non arriva a nessun comando del progetto.
- **Il risolutore offre il valore di un `.env` tracciato solo per le variabili che Compose o un Dockerfile nominano**
  (`dynamic.variables_of`, punto 4): `FASTAPI_ENV` del `.env` del template non si può mai scegliere.
- **Noir perde i prefissi di montaggio:** 312 rotte di `anything-llm` senza `/api`. Non misurato qui se questo impedisce di legare la rotta
  alla chiamata del client che usa il percorso vero. Riga nel registro: `docs/research/indexer-upstream-gaps.md`, «Noir».
