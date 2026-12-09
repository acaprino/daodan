# Le sorgenti di rotte scritte e spente, contro Noir, nelle condizioni del passo dinamico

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

Su Modal, con il motore di Daodan (Kiri) in una VM: un gruppo per corsa, perché una corsa dura al più 55 minuti.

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

## Risultati

Non ancora misurati. Questa sessione non ha le credenziali di Modal.
