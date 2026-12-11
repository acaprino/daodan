# Grafo UI e accessi: la misura prima del codice (Fase A)

Cancello della Fase A di [`docs/specs/2026-11-29-accessi-e-credenziali.md`](../../docs/specs/2026-11-29-accessi-e-credenziali.md)
(«Rollout, impatto DDL e cancello anti-overfitting»). Per «Niente overfitting» di `AGENTS.md` gli archi `attiva`
(Fase D) e i rilevatori degli accessi (Fasi B e C) entrano solo per un'esigenza misurata su più progetti reali, con la
regola scritta prima della misura.

**Domande.**
1. Grafo UI: su progetti web reali, quante pressioni di `explore.cjs` danno una schermata di arrivo (`navigated`),
   quante un gestore collocato nello snapshot (`handler_id`), quante entrambi e quante nessuno dei due?
2. Accessi: quante schermate restano dietro un login, e le lacune che Daodan emette oggi nominano la causa giusta?

## Corpus (scelto prima della misura)

Progetti di `examples/`, al commit di `source.json` salvo dove detto. Ognuno gira con il percorso del prodotto: nessun
codice di un progetto gira fuori dal container di Daodan.

**Grafo UI** (la spec chiede almeno 4 app web/webview; ne servono 4 esplorate, su 10 dall'11 dicembre):

| Progetto | Perché | Verificato su |
| --- | --- | --- |
| `astro-paper` | Astro, sito di pagine e link, nessun login | `commands.json`: `astro dev` (`package.json:9`), superficie `web`, `logins` vuoto |
| `solid-hackernews` | SPA SolidJS con router lato client, API remota (Hacker News) | `commands.json`: avvio di `package.json:8`, `logins` vuoto |
| `spring-petclinic` | Java, pagine e form generati dal server: il contrasto con le SPA, dove una pressione può navigare senza un gestore del progetto | `commands.json`: `./mvnw spring-boot:run` (`README.md:28`) senza servizi, `logins` vuoto |
| `healthchecks` | Django con dialoghi JavaScript e un login | `commands.json`: `./manage.py runserver` (`README.md:132`); login a `templates/accounts/login.html:73` |
| `sveltekit-realworld` | SvelteKit; già esplorato una volta (sotto) | `benchmarks/project-model/README.md`: 3 pagine, 16 pressioni |
| `qwik-city-movies` | Qwik City, pagine dal server riprese nel browser, API remota (TMDb) | `commands.json`: `pnpm dev` (`package.json:16`), `logins` vuoto |
| `convertx` | Bun ed Elysia, HTML dal server, login per registrazione | `commands.json`: `bun run dev`; login a `src/pages/user.tsx:361` |
| `flower` | Python e Tornado, pagine dal server, accesso `basic` facoltativo | `commands.json`: `celery flower` (`Dockerfile:36`), serve Redis |
| `saaskit-deno` | Deno Fresh, isole, accesso con GitHub OAuth | `commands.json`: `deno task start` (`deno.json:17`) |
| `streamlit-llm-examples` | Streamlit: una pagina che si ridisegna dal server, il caso in cui una pressione non naviga | `commands.json`: `streamlit run Chatbot.py` (`README.md:49`) |

Gli ultimi cinque sono aggiunti l'11 dicembre 2026, prima della quinta misura, su richiesta del proprietario: dopo
quattro misure un solo progetto dei primi cinque era esplorato nella stessa corsa. Sono le app web del catalogo con
tutti i moduli pronti nella misura dell'avvio ([`module-runtime`](../module-runtime/README.md), run `48646612761` a
`e03a851`) in meno di un'ora; scelte per l'avvio, non per ciò che danno le pressioni, che nessuno ha ancora contato.
Restano fuori `microbin` e `nx-examples` (pronti, ma oltre 100 minuti), `chi` (esempi di API) e `pywebview-lib` (finestra).

**Accessi** (la spec chiede 4 progetti, uno per caso):

| Caso della spec | Progetto | Verificato su | Causa attesa (vocabolario della spec) |
| --- | --- | --- | --- |
| Setup Playwright | `full-stack-fastapi` | `frontend/playwright.config.ts:37` (progetto `setup`), `:43` (`storageState`), `:45` (`dependencies: ['setup']`), letto su GitHub al commit fissato | `login_not_passed` (form di `frontend/src/routes/login.tsx:35`) |
| Servizio auth/DB in Compose | `umami` | `docker-compose.yml` al commit fissato: `db` `postgres:15-alpine` con `POSTGRES_PASSWORD`, `umami` con `DATABASE_URL` e `APP_SECRET: ${APP_SECRET:?...}`; l'avvio `next dev` chiede `DATABASE_URL` e `APP_SECRET` (`commands.json`) | `secret_not_given` (`DATABASE_URL`, `APP_SECRET`) |
| IdP remoto | `auth0-go` | `01-Login/main.go:15-21` (esce senza `.env`), `01-Login/platform/authenticator/auth.go:20-23` (`oidc.NewProvider` su `https://$AUTH0_DOMAIN/` all'avvio) | `secret_not_given` (`AUTH0_DOMAIN`, `AUTH0_CLIENT_ID`, `AUTH0_CLIENT_SECRET`, `AUTH0_CALLBACK_URL`) |
| Senza test di login | `sveltekit-realworld` | `commands.json`: un solo login, `registration` (`src/routes/login/+page.svelte:23`, verificato dall'API RealWorld), nessun `fixture` | `login_not_passed` (form) |

- `sveltekit-realworld` gira al commit `ce36ca4f4c`, non a quello di `source.json` (`df79670804`): lì `pnpm-lock.yaml`
  ha una chiave duplicata e l'installazione fallisce (`restore_failed`, misurato in `benchmarks/project-model/README.md`).
- L'esplorazione già misurata di `sveltekit-realworld` girava su Docker, non sul Kiri di Daodan: nessun progetto di
  questo corpus è stato ancora esplorato sul Kiri.
- **Punti aperti.** Nessuna app webview del corpus è verificata: l'unica provata (`actual`, Electron) resta
  `build_failed`, quindi il grafo UI è solo `web`. Che `healthchecks` (senza `migrate` prima dell'avvio),
  `solid-hackernews` (avvio composto con `&`) e `auth0-go` (Go con `.env` mancante) partano o meno, e quale avvio sceglie
  la preselezione di `full-stack-fastapi` e `umami`, lo dice solo la corsa: un progetto che non parte conta come non
  esplorato, con la sua lacuna.

## Parametri

Per progetto, da `observed-controls.json` e dagli eventi di `run_and_observe` (`modal_measure.py`):

- **Per app** (`apps`): i conteggi di ogni app esplorata; quelli del progetto (`presses`, `screens`) sono dell'app che
  `CASES` nomina (`app`, scelta prima della misura) o, senza, di quella con più pressioni, così un avvio dichiarato due volte o un'app di contorno (un'anteprima di email) non si sommano.
- **Pressioni** (`presses`): premute (`state: pressed`, comprese quelle rivelate), con `navigated`, con `handler_id`,
  con entrambi, con nessuno dei due (`neither`). `handler_id` c'è solo quando `dynamic/app.py` colloca il gestore preso
  da `explore.cjs` (`handler`) su una dichiarazione dello snapshot.
- **Schermate raggiunte prima** (`screens`): pagine raggiunte come se stesse (non `redirected`, non `left_the_app`) e,
  fra queste, quelle che mostrano un login (`login` di `login_wall.cjs`); `login_pages` le elenca, per leggere a mano i
  falsi positivi.
- **Mappa** (`map`, dall'11 dicembre): le schermate dell'involucro (`visual.build_envelope`), gli archi `attiva` fra
  due schermate, le coppie di schermate che uniscono e gli archi `triggers`; `names` elenca le schermate, per leggere a
  mano quante sono la stessa rotta con un parametro diverso.
- **Lacune**: quelle di `run_and_observe`, con tipo e dettaglio; `expected` e `missing` confrontano i tipi con la causa
  attesa della tabella.
- **Richieste alla persona**: oggi solo le domande di rete (`asked`), risposte come dice `AGENTS.md` («Approvazioni di rete
  nei test Kiri»): ogni host che Kiri chiede è permesso una volta, per l'analisi di quel progetto, e la decisione è
  registrata; il benchmark non preapprova nessun host. Fino alla terza misura rifiutava ciò che chiedeva l'app fuori da
  due elenchi suoi, quindi un'API remota restava fuori portata: quelle righe non si confrontano con le nuove.
- **Fissati**: `run_commands="preselected"`, `LIMITS` di `explore.cjs` invariati, una VM Sandbox di Modal per progetto
  (4 CPU, 16 GiB, al più due ore), motore `container.find_engine()` (il Kiri di Daodan come root).

## Che cosa non si misura oggi

- **Schermate raggiunte dopo**: misurabili solo dopo la Fase C (raccolta e riuso della sessione, elementi 12-14).
- **Lacune con la causa nuova** (`secret_not_given`, `db_auth_failed`, `api_auth_required`, `service_auth_failed`,
  `session_not_harvested`, `login_rejected`): il codice di oggi non le emette, quindi la corsa di oggi dà la linea di
  base (`missing`); la causa giusta è misurabile solo dopo la Fase B.
- **Richieste di credenziali alla persona**: misurabili solo dopo la Fase E (finestra delle credenziali, elementi 24-28).
- **Falsi positivi sui controlli non di login**: nessun dato di riferimento per pagina; si leggono in `login_pages`.

## Regola di decisione

### Proposta, da confermare dal proprietario prima della corsa

Gli stessi numeri sono costanti di `modal_measure.py`: si cambiano insieme. Un progetto è **esplorato** se ha almeno
10 pressioni (sotto, l'esplorazione non dice nulla sugli archi).

**Grafo UI (Fase D).**
1. La misura vale se almeno 4 dei progetti UI sono esplorati. *Perché:* è il minimo della spec; sotto si dichiara la
   lacuna e la Fase D non parte.
2. L'arco `schermata --attiva--> schermata` entra se in almeno 3 progetti esplorati, e in almeno metà di quelli
   esplorati (dall'11 dicembre: con dieci progetti, tre soli sarebbero una minoranza), almeno il 10% delle pressioni ha
   `navigated`. *Perché:* tre stack diversi escludono il caso di un solo progetto; sotto una pressione su dieci l'arco
   aggiunge poco alle rotte che Daodan già conosce.
3. L'arco `schermata --attiva--> simbolo` entra se in almeno 3 progetti esplorati, e in almeno metà di quelli
   esplorati, almeno il 10% delle pressioni ha `handler_id`. *Perché:* stesso motivo; un tipo d'arco che non passa resta una lacuna con la causa, l'altro entra da
   solo.

**Accessi (Fasi B, C, E).**
4. Il riuso della sessione (Fase C) entra se in almeno 2 dei 4 progetti d'accesso almeno un terzo delle pagine
   raggiunte mostra un login. *Perché:* raccogliere una sessione costa una corsa di setup, e ripaga solo dove il login
   nasconde una parte grande dell'app in più di un progetto.
5. Un tipo di lacuna nuovo (Fase B) entra solo se è la causa attesa e mancante in almeno 2 progetti d'accesso; gli altri
   restano lacune con la causa. La corsa elenca solo i candidati (`causes_missed`): un progetto conta quando la lacuna
   che ha fermato la sua app, letta a mano, è quella causa, e non un ripristino o una build falliti (prima misura:
   `umami` contava senza motivo). *Perché:* «più progetti» di `AGENTS.md`; con il corpus di sopra la regola prevede solo
   `secret_not_given`, e nessun rilevatore DB o API, finché un'altra misura non li chiede.
6. Dopo le Fasi C ed E, sulla stessa corsa: le schermate senza login dopo sono più di quelle prima in
   `full-stack-fastapi`, e le richieste di credenziali sono 0 dove il setup Playwright o Compose dà l'accesso
   (`full-stack-fastapi`, `umami` se parte con Compose) e al più 1 per progetto altrove. *Perché:* è la metrica 4 della
   spec, con una soglia.

## Comando

```sh
modal run benchmarks/ui-flows-auth/modal_measure.py
modal run benchmarks/ui-flows-auth/modal_measure.py --only astro-paper,umami --parallel 2
```

Da una sessione cloud serve `pip install 'modal[api-proxy-support]'`. Il risultato va in
[`measure.json`](measure.json), accanto a questo file: una riga per progetto (scritta appena finisce) e `decision`,
la regola applicata. I conteggi si provano senza Modal con `python -m pytest benchmarks/ui-flows-auth/test_measure.py -q`.
Ogni corsa costa una VM per progetto.

## Risultati

**Prima misura** (9 dicembre 2026, `daodan-kiri@0.3.2`; [`measure.json`](measure.json) unisce tre corse: i sei
progetti a `b201bd7`, `astro-paper` a `a0748d8`, `full-stack-fastapi` a `31b764f`).

| Progetto | Pressioni | `navigated` | `handler_id` | Entrambi | Nessuno | Pagine | Con login | Perché non parte |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `healthchecks` | 300 | 248 | 0 | 0 | 52 | 24 | 1 | |
| `full-stack-fastapi` (`frontend`) | 107 | 4 | 21 | 4 | 86 | 3 | 1 | il backend no: `image_build_failed` |
| `astro-paper` | 0 | | | | | 0 | | `app_not_started`: telemetria di Astro |
| `solid-hackernews` | 0 | | | | | 0 | | `restore_failed`: `pnpm-lock.yaml` versione 6.0 |
| `spring-petclinic` | 0 | | | | | 0 | | `port_not_declared`: `gradle :bootRun` non stampa un indirizzo in 90 s |
| `sveltekit-realworld` | 0 | | | | | 0 | | `app_not_started` in `vite`; `.npmrc` non entra nella copia (`file_withheld`) |
| `umami` | 0 | | | | | 0 | | `restore_failed` (`ERR_PNPM_UNSUPPORTED_ENGINE`), `build_failed` (`EACCES` su `src/generated`) |
| `auth0-go` | 0 | | | | | 0 | | `app_not_started`: `.env` mancante |

**Verdetto della regola: la misura non vale.** Un solo progetto UI su 5 è esplorato (ne servono 4): né gli archi
`attiva` né il riuso della sessione sono decisi, e la Fase D non parte.

- Sei progetti su otto non arrivano all'esplorazione, per sei cause diverse di avvio: il collo di bottiglia misurato è
  far partire l'app, prima del grafo UI.
- I due esplorati sono opposti: `healthchecks` (pagine dal server) naviga nell'83% delle pressioni e non colloca nessun
  gestore; `full-stack-fastapi` (SPA) naviga nel 4% e ne colloca il 20%.
- `causes_enter` nomina `secret_not_given`, ma solo `auth0-go` manca davvero di un segreto (`.env`); `umami` non parte
  per il ripristino e la build. La regola 5 conta una causa attesa come mancante anche quando l'app non è mai partita:
  va corretta prima della prossima corsa.


**Seconda misura** (9 dicembre 2026, tre progetti a `cd3e0a0`, `daodan-kiri@0.3.2`; le altre righe di
[`measure.json`](measure.json) restano quelle della prima).

La prima corsa di controllo (Modal, run `48425966265` di `modal.yml`, a `01bbdb5`) ha letto i log interi: `umami`,
`sveltekit-realworld` e `astro-paper` fallivano tutti per `EACCES`. Il clone Node dà la copia e `HOME` a `65532`, e
l'esecuzione girava come root senza `DAC_OVERRIDE` quando la preparazione era di root. *Regola, scritta prima:* il fix
resta se almeno 2 dei 3 superano l'errore di scrittura. **Esito: 3 su 3** (run `48427783811`).

| Progetto | Prima | Dopo | Che cosa lo ferma ora |
| --- | --- | --- | --- |
| `sveltekit-realworld` | `EACCES` su `/work/vite.config.js.timestamp-*.mjs` | esplorato: 16 pressioni, 10 `navigated`, 3 pagine, 2 con login | niente; l'API remota è rifiutata dalla politica della misura |
| `astro-paper` | `EACCES` su `/daodan/state/home/.config/astro` | parte (`http://localhost:4321/`), 0 pressioni | il segnale d'intervallo del registratore (`SIGUSR2`) chiude `astro dev`: `explore_page_failed`, `call_tree_not_recorded` |
| `umami` | `EACCES` su `/work/src/generated` e su `packages/mcp/tsup.config.bundled_*.mjs` | prisma e tsup scrivono; la build non finisce | `ERR_PNPM_UNSUPPORTED_ENGINE`: il progetto vuole pnpm 12.3.4, corepack ne dà 12.28.0 |

- I progetti UI esplorati sono 2 su 5 (`healthchecks`, `sveltekit-realworld`): la misura non vale ancora.
- `.npmrc` escluso dalla copia (`file_withheld`) non impediva l'avvio di `sveltekit-realworld`.
- La corsa stampa nel suo log, riga `EVIDENCE`, la fine del log di ogni avvio e build e i flag di ogni fase.

**Terza misura** (10 dicembre 2026, `solid-hackernews` a `cd59197`, run `48496538301`; le altre righe restano).
Con il pnpm scelto dal formato del lockfile ([`pnpm-version`](../pnpm-version/README.md)) il progetto si ripristina,
parte ed è esplorato: 17 pressioni, 15 `navigated`, 15 pagine. I progetti UI esplorati sono 3 su 5, ma qui le pagine
sono quasi tutte file di `public/`, non schermate (causa non verificata): la misura non vale ancora.

**Quarta misura** (10 dicembre 2026, gli otto progetti a `14fdbcd`, run `48665202675`; [`measure.json`](measure.json)
è ora questa corsa intera). Prima corsa con ogni host permesso una volta.

| Progetto | Pressioni | `navigated` | `handler_id` | Pagine | Che cosa lo ferma |
| --- | --- | --- | --- | --- | --- |
| `healthchecks` | 300 | 248 | 0 | 24 | |
| `astro-paper` | 0 | | | 1 | `explore_page_failed`: `ERR_CONNECTION_REFUSED` su `:4321`; `call_tree_not_recorded` |
| `solid-hackernews` | 0 | | | 0 | `app_not_started`: RollupError, la configurazione letta come modulo ES |
| `spring-petclinic` | 0 | | | 0 | `explore_failed`: `TypeError: toolchains() takes 1 positional argument but 2 were given` (`preparation/base.py:386` chiama `preparation/jvm.py:509` con due argomenti) |
| `sveltekit-realworld` | 0 | | | 0 | `not_ready`: `[500] GET /`, `fetch failed`, dopo 90 s |
| `full-stack-fastapi` | 0 | | | 0 | `start_runner_not_supported`: nessuna versione esatta di bun dichiarata |
| `umami` | 0 | | | 0 | `memory_limit_reached` (4 GB) nella build; `pnpm: command not found` nel passo di CI |
| `auth0-go` | 0 | | | 0 | `app_not_started`: `.env` mancante |

**Verdetto: la misura non vale**, 1 progetto UI esplorato su 5. Rispetto alla seconda e terza misura
`sveltekit-realworld`, `solid-hackernews` e `full-stack-fastapi` non sono più esplorati: `develop` è a metà del
rifacimento della preparazione dell'avvio (`daodan/core/preparation/`), e questa corsa ne misura lo stato, non il grafo UI.
Su corse diverse tre progetti UI hanno superato il 10% di `navigated` (`healthchecks` 83%, `sveltekit-realworld` 62%,
`solid-hackernews` 88%); mai quattro esplorati nella stessa corsa, come la regola 1 chiede.

**Quinta misura** (11 dicembre 2026, i dieci progetti UI a `8c57f8a`, run `48730594377`; in [`measure.json`](measure.json)
le righe dei tre progetti d'accesso restano della quarta).

| Progetto | Pressioni | `navigated` | `handler_id` | Nessuno | Pagine | Con login | Che cosa lo ferma |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `healthchecks` | 300 | 248 (83%) | 0 | 52 | 24 | 1 | |
| `saaskit-deno` | 42 | 25 (60%) | 0 | 17 | 7 | 0 | |
| `qwik-city-movies` | 18 | 7 (39%) | 0 | 11 | 5 | 0 | le pagine che chiedono TMDb mostrano «Unauthorized» |
| `flower` | 45 | 12 (27%) | 0 | 33 | 4 | 0 | |
| `convertx` | 1 | 1 | 0 | 0 | 1 | 1 | il login: tutto il resto è dietro (`login_not_passed`) |
| `astro-paper` | 0 | | | | 1 | | `explore_page_failed`, come nella quarta |
| `solid-hackernews` | 0 | | | | 0 | | `app_not_started`: RollupError |
| `spring-petclinic` | 0 | | | | 0 | | `port_not_declared`: nessun indirizzo in 90 s |
| `sveltekit-realworld` | 0 | | | | 0 | | `not_ready`: `[500] GET /` |
| `streamlit-llm-examples` | 0 | | | | 0 | | `no_start_command`: la pipeline non trova l'avvio che il catalogo aveva |

**Verdetto: la misura vale** (4 progetti UI esplorati, di quattro stack: Django, Deno Fresh, Qwik, Tornado).

- **L'arco `schermata --attiva--> schermata` entra**: 4 esplorati su 4 superano il 10% (dal 27% all'83%).
- **L'arco `schermata --attiva--> simbolo` non entra**: nessun progetto UI ha una pressione con `handler_id`. Tutti e
  quattro hanno `calls_unmapped` (script senza source map): resta una lacuna con questa causa.
- Accessi: non decisi da questa corsa, che non ha rimisurato i progetti d'accesso. `convertx` è il caso più netto di
  app chiusa dal login: una pagina, una pressione.

**Prova del runner** (9 dicembre 2026, due progetti, `daodan-kiri@0.3.2`; non entra nella regola):

| Progetto | Pressioni | `navigated` | `handler_id` | Entrambi | Nessuno | Pagine | Con login |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `astro-paper` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `full-stack-fastapi` | 569 | 157 | 21 | 4 | 395 | 31 | 2 |

- `astro-paper` non è partito (`app_not_started`: `pnpm run dev` esce con codice 1 nella telemetria di Astro).
- `full-stack-fastapi` contava tre app sommate (`.`, `frontend`, `packages/react-email`) ed è partito senza backend,
  perché la politica rifiutava `ghcr.io` e `registry-1.docker.io`: da qui `apps` e `IMAGE_HOSTS`.
- Seconda prova, per app: `frontend` 107 pressioni, 4 `navigated`, 21 `handler_id`; `.` è la stessa app avviata dalla
  radice, con 0 `handler_id`; `packages/react-email` (anteprima delle email) 355 pressioni e 147 `navigated`: i 157
  `navigated` della prima riga erano quasi tutti suoi. Il backend non si è costruito: mancava
  `production.cloudfront.docker.com` fra gli host delle immagini.
- Terza prova, con l'app nominata e gli host delle immagini: stessi conteggi per `frontend` (107, 4, 21). Il backend
  non parte ancora, e non per la rete: `image_build_failed` a `backend/Dockerfile:58` («/bun.lock: not found»). Finché
  non si costruisce, il login di questo progetto non si può passare e le sue schermate restano 3.
- Aperto: una parte delle pressioni è sul pannello «TanStack Router Devtools», uno strumento di sviluppo e non l'app.
