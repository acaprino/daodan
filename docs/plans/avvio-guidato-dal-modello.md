# Piano: ambiente e avvio dei moduli pianificati dal modello, corretti dal rapporto di Kiri

**Stato al 20 dicembre 2026** · Il proprietario ha approvato F0, M e F1. Il resto è approvato alle tre invarianti
qui sotto, ora scritte anche nell'ADR.
L'[ADR](../adr/2026-12-23-plan-module-commands-with-the-model-and-resolve-tool-versions-in-preparation.md)
motiva la scelta ed è accettato (17 dicembre 2026, decisione del proprietario). I percorsi sono relativi a
`daodan/core/`.

**La direzione.** Il codice statico raccoglie le evidenze senza scartare. Il modello costruisce il piano di ambiente e
avvio di ogni modulo. La persona approva il testo esatto. Kiri esegue e riporta gli errori, voce per voce. Il modello
corregge il piano, entro un bilancio.

**Perché oggi non succede.** Il compito `commands` esiste già e riceve parte del pre-map. È spento per default.
`merged` ignora lo stato che il modello risponde, salvo saltare un'installazione confermata: una correzione arriva
all'App solo come un'altra proposta accanto all'originale, e la differenza fra convalidare, correggere e aggiungere non
ha lettori (`delegated_tasks/commands.py:640-678`, `752-807`). Il compito gira una volta, prima di eseguire qualsiasi
cosa, e nessun esito di Kiri torna mai a lui (`pipeline/__init__.py:285-301`). Il lavoro vero lo fanno regole scritte
a mano sulla forma dei workflow.

**Tre invarianti (il proprietario, 13 dicembre).** Valgono per ogni fase dopo F1.

1. Il modello non può ampliare da solo le proprie autorizzazioni.
2. Il modello non può ridefinire che cosa significa aver avuto successo.
3. Ogni revisione si confronta con la precedente e con il piano di base.

## 1. La revisione è ancora valida su develop

La revisione indipendente del 13 dicembre è stata fatta su `988a39e5`. Il rapporto e le 146 riproduzioni stanno nei
file del progetto Daodan (`daodan-review/`), fuori dal repository; la fase F0 porta nel repository, invertite, le
riproduzioni dei rilievi che corregge. Gli id (C01.1, C02.1…) sono quelli del rapporto.

Verifica a `ca66dcc4` (105 commit dopo), in due modi indipendenti.

1. **Le 146 riproduzioni rieseguite su Modal** contro develop: 145 passano, cioè il difetto c'è ancora. Una
   (`test_R3_B_6`) fallisce solo perché l'elenco `RETRIED` ora ha due voci in più (`passive_scan_not_started` e
   `passive_scan_not_finished`, dal lavoro su ZAP); le asserzioni sul difetto, prima di quella, passano ancora.
2. **Lettura del codice**: sei revisori, uno per gruppo di rilievi, ciascuno seguito da un verificatore che ha provato a
   confutarlo. Nessun verdetto confutato.

**Esito: i sei P1 e le sette correzioni minime sono tutti ancora validi.** Il codice coinvolto è identico, spostato di
poche righe. Le correzioni della sezione 9 del rapporto valgono come scritte, con i numeri di riga nuovi.

| Rilievo | Gravità | Stato | Dove sta ora |
|---|---|---|---|
| C01.1 Il filtro di piattaforma scarta servizi, test, Compose e build dei job non provati Ubuntu | P1 | Valido | `premap/renovate.py:297-299`, usi a 308, 342, 347, 482, 488, 505, 509; GitLab 850, 948 |
| C02.1 Un nome APT non installabile chiude la preparazione di tutti i passi | P1 | Valido | `container.py:2373` (`exit 71`), `exit_code=71` forzato a 2455-2457, ritorno anticipato a 2460-2463 |
| C03.1 La fusione del pre-map stacca i passi CI dalla loro suite | P1 | Valido | `premap/__init__.py:766` (accanto a `npm_lock.attach`); ripiego `"."` in `dynamic/__init__.py:965, 998` |
| C03.2 Il primo comando di uno strumento di build diventa la suite | P1 | Valido | `premap/renovate.py:461-472`, nessuna guardia su `$` |
| C09.1 Il cancello di test eredita i rifiuti dell'osservatore Python | P1 | Valido | `dynamic/python.py:160, 210-213`; `dynamic/module_runtime.py:129-131, 189` |
| C09.2 Ciò che un passo CI lascia fuori da `/work` si perde in silenzio | P1 | Valido | `preparation/__init__.py:147-151`; `container.py:1739-1741`; nessun `GITHUB_ENV` in `daodan/` |
| C03.4 La suite si riconosce solo col runner come prima parola | P2, correzione minima | Valido | `premap/renovate.py:446-449, 461-472`; `python_tests.runner` e `npm_tests._program` esistono ma `renovate` non li usa |
| C06.1 La scelta salvata nomina posizioni, non contenuti | P2, correzione minima | Valido | `dynamic/__init__.py:320-328`; `preparation/system_packages.py:136` |
| C10.2 Uscita 0 con zero test vale «superati» | P2, correzione minima | Valido | `dynamic/python.py:437-449`; `dynamic/module_runtime.py:245-257` (solo il codice d'uscita) |

Tre dei sei P1 stanno nelle regole di legame del lettore CI (C01.1, C03.1, C03.2). Gli altri tre stanno nell'esecuzione
di Kiri e nel cancello di test, e vanno corretti in ogni caso. Anche la metà LLM è com'era (C05.1, C05.2, C05.3, C05.9)
e le prove della funzione non misurano ancora l'esito (C07.1, C07.4).

**Che cosa è cambiato intorno.** Il passo dinamico ora non esegue nulla per default
([ADR sulle scelte di esecuzione](../adr/2026-12-21-verify-only-selected-suites-before-application-starts.md)): la
«corsa predefinita» della revisione oggi è il Sì dell'App (`dynamic.all_commands`) o `preselected` da MCP e riga di
comando. I difetti restano gli stessi. C02.1 e C05.9 ora colpiscono anche il Sì dell'App, non solo MCP.

## 2. Che cosa resta del piano di correzione

| Classe | Rilievi | Perché |
|---|---|---|
| **Prerequisito**: serve con e senza modello | C02.1, C01.1, C01.3, C10.2, C09.1, C09.2, C06.1 | Il ciclo di correzione ha bisogno di un fallimento per voce, di evidenze non scartate e di un esito vero. Un «superato» con zero test farebbe credere al modello che il piano funzioni |
| **Assorbito dalla riprogettazione** | C03.1-C03.4, C05.1-C05.14, C08.1-C08.9 | Il legame passo CI → suite, i riconoscitori delle grafie apt e i verbi senza lettori diventano lavoro del modello sul testo intero. Il codice si toglie solo dopo la misura della fase F5 |
| **Indipendente** | C10.1, C10.3-C10.11, C11.x, C12.x | Avvio, osservazione e riuso degli esiti. Seguono il piano della revisione. C12 riceve la revisione del piano nella chiave del riuso |

## 3. Fasi

Le stime valgono per chi conosce il codice: codice e test, non l'attesa di CI e delle corse. Nulla si compila su questa
macchina; le prove con Kiri o con un modello reale seguono [Real proofs](../development.md#real-proofs), con il gateway di
test (`janura-bench`). Il pilota e il corpus aspettano la loro [conversione](../backlog.md#8-prove-che-aspettano-la-conversione-da-modal).

| Fase | Dipende da | Stima | Risultato verificabile |
|---|---|---|---|
| F0 · Prerequisiti e rapporto per voce | Nessuna | 4-5 giorni | Le riproduzioni dei rilievi «prerequisito» passano invertite; il rapporto per voce ha un test sul motore finto |
| M · Regola di decisione | Nessuna | Mezza giornata | Commit con le soglie e la clausola di rimozione, prima di ogni corsa |
| F1 · Evidenze per modulo | F0 | 2-3 giorni | Un test elenca i campi dei record dei passi 3-6 e trova per ciascuno una voce o una lacuna |
| F2 · Il modello pianifica | F1, M | 3-4 giorni | Un piano per modulo, con citazioni controllate, su una fixture di `benchmarks/module-runtime` |
| F2.2 · Correzione nel benchmark | F2 | 1 giorno | Il ciclo ha i suoi test sul motore finto; la corsa dà i tre bracci |
| F2.1 · Schede tecnologiche | F2.2, P | Da stimare dopo P | Un quarto braccio con la sua regola di decisione scritta prima |
| P · Prova pilota | F2.2 | 1 giorno più la corsa | Base, modello e modello corretto su cinque repository, prima di investire in F3 e F4 |
| F3 · La persona approva piano, obiettivi e perimetro | P | 3-4 giorni | Un test del viewer: ogni voce mostra testo, evidenza e host; l'approvazione copre piano, obiettivi e perimetro |
| F4 · Correzione | F0, F3 | 3-4 giorni | Un piano sbagliato a mano viene corretto in una prova vera; un test del viewer copre la conferma dopo tre giri |
| F5 · Misura e decisione | F4 | 2 giorni più la corsa | Corpus con piano di base, modello senza e con correzione, modello piccolo e grande, tre ripetizioni |

Totale: 18-24 giorni di sviluppo, attese di CI e delle corse escluse. Persistenza, invalidazione del riuso, autorizzazioni e
ripresa di un'analisi interrotta pesano su F0, F3 e F4.

### F0 · Prerequisiti e rapporto per voce

- [x] C02.1: APT non fatale. `container.py:2373` scrive il marcatore senza `exit 71`; cadono il forzamento a 2455-2457
      e il ritorno anticipato a 2460-2463. Il fallimento torna `ci_step_failed` per il solo passo. Si capovolge
      `tests/test_ci_prerequisites.py:246-248`.
- [x] C01.1 e C01.3: i lettori riferiscono, non scartano. `_applies` esce da `_services`, `_steps`, `_ci_tests`,
      `_ci_builds`; resta solo `daodanUbuntu is False` come esclusione. `_gitlab_guarded` esce da `_gitlab_tests` e
      `_gitlab`. Un'installazione sotto una condizione non risolta diventa un'offerta opzionale con la causa. Nessuna
      causa nuova in `workflow_linux.mjs`: il modello legge il testo del job.
- [x] C10.2: uscita 0 senza test eseguiti non è un successo, in `python._outcome` (437-449) e in
      `module_runtime.results`; il 5 di pytest ha uno stato suo in `results` (oggi «failed») e vale anche per le corse
      con `script`. Si riusa la lacuna `no_tests` che l'osservatore ha già.
- [x] C09.1: il cancello di test non eredita i rifiuti di `python._python` (un parametro di `plan`).
- [x] C09.2, il minimo: le cartelle bin per utente in `preparation.PATH`; un `GITHUB_ENV`, `GITHUB_PATH` o
      `GITHUB_OUTPUT` non vuoto dà `ci_step_incomplete`. Nulla si ripete a mano: il runner ufficiale (`actions/runner`)
      non gira in Kiri, ed è scritto accanto.
- [x] C06.1: l'identità di contenuto (percorso, posto, digest del testo), scritta una volta e riusata da F1 e F3.
      L'indice esce dall'hash di `system_packages.option`, `_same` confronta l'argv dei passi CI, un id salvato che
      non è più offerto dà una lacuna.
- [x] Rapporto per voce: stato, codice d'uscita, tipo di lacuna; le voci dopo una voce fallita dello stesso modulo
      sono `not_run` con quella voce come causa. Serve anche al piano di base.
- [x] Le riproduzioni di questi rilievi entrano nel repository invertite, come test di regressione.

### M · La regola di decisione, scritta prima

- [x] In `benchmarks/module-runtime/README.md`, «Decision rule», un commit che precede ogni corsa. Metriche separate,
      con le soglie iniziali del proprietario, da calibrare prima delle prove e non dopo:

      | Metrica | Soglia |
      |---|---:|
      | Moduli con avvio verificato | +10 punti percentuali sul piano di base |
      | Suite eseguite davvero (almeno un test eseguito) | +10 punti percentuali |
      | Regressioni rispetto al piano di base (un modulo pronto o una suite che si perde) | 0 |
      | Minuti di Kiri | al più 2 volte il piano di base |
      | Guadagno della correzione (con contro senza) | +5 punti percentuali |
      | Caratteri inviati al modello | al più B per modulo e per giro, B scritto qui |

- [x] Il bilancio del modello è assoluto: il piano di base non manda nulla al modello, quindi nessun multiplo del suo
      costo ha senso.
- [x] Ogni configurazione gira tre volte. Una soglia passa sulla mediana delle tre; le regressioni devono essere zero in
      ognuna.
- [x] Ognuno dei due modelli, piccolo e grande, deve passare da solo. Il piccolo basta se resta entro 10 punti dal
      grande.
- [x] Gli obiettivi di ogni modulo (le suite e gli avvii che il piano di base dichiara) si fissano prima della corsa e
      si contano tutti: una suite tolta, saltata o sostituita conta come mancata.
- [x] L'insieme proposto dalla revisione: normcap, healthchecks, mealie, paperless-ngx, spotify-player, codex-monitor,
      supersonic, tiny-rdm, pdfsam, docuseal, lldap, halloy, alacritty, czkawka, radicale, whisper-webui.

### F1 · Evidenze per modulo

- [x] Si parte dal testo per modulo di `module_commands` v6 (`delegated_tasks/module_commands.py`, `prepared`) e lo si
      estende con ogni job e passo CI, il suo verdetto `daodanUbuntu` e il testo del job. Nessun lettore nuovo.
- [x] L'evidenza si calcola a richiesta da ciò che i passi 3-6 possiedono; non ha un record suo. Il suo digest entra
      nella chiave del record del pianificatore.
- [x] Trattare il testo del progetto, README compreso, come dato. Se il controllo dei segreti non può leggerlo,
      trattenerlo. Per i [file di ambiente](../specs/module-preparation-and-start.md#environment-files-in-kiri)
      il modello può citare i nomi delle chiavi private. Solo Daodan risolve i valori autorizzati per Kiri.
- [x] Entro il bilancio il testo tiene i suoi tre livelli. Ciò che non entra si elenca per identità e il modello può
      chiedere di leggerlo; una voce tagliata è una lacuna che la nomina. Oggi ciò che non entra si scarta in silenzio
      (`commands.py:165`, `437`, `488-490`: `found` a 40 voci per tipo, al più 20 righe per unità per chiamata, un
      file più lungo del bilancio non si legge).
- [x] Le toolchain entrano nel testo solo se la regola M ne misura un guadagno: il 4 dicembre erano state escluse per
      mancanza di guadagno.

### F2 · Il modello pianifica

- [x] `module_commands` diventa una variante del compito `commands` della pipeline, scelta dalla sua impostazione, e
      sostituirà quello per unità quando F5 lo promuove; i file di nessun modulo vanno all'unità di sistema `""`.
      `runnable` resta l'unico giudice di che cosa parte: il pianificatore pianifica i moduli che `runnable.units`
      tiene.
- [x] Daodan determina le versioni degli strumenti. L’IA può leggere i dati raccolti per capire un errore.
      La ricerca e la scelta delle versioni restano fuori dal piano e dalle correzioni.
- [x] Per ogni modulo il modello propone un piano ordinato in uno schema chiuso che comprende pacchetti di
      sistema per nome, restore per specialista, passo CI per identità di contenuto, comando con cartella e argv, nomi di
      variabili, servizi, test e avvii.
- [x] Ogni voce del modello è `proposto`, che citi (`declared_in`, `has`) o poggi (`rests_on`, `why`). Ciò che il
      modello mette da parte resta nella risposta con il motivo.
- [x] `check` tiene la forma: schema, citazioni, vocabolario, sintassi dei nomi apt (`system_packages._package_name`).
      Un nome che non esiste lo rifiuta APT in Kiri, per quella voce sola (dopo C02.1). Un indice dei nomi Ubuntu, come
      `system-libraries.tsv`, si aggiunge solo se F5 mostra rifiuti APT frequenti. I verbi senza lettori escono dal
      prompt (chiude C05.1, C05.3, C05.4).
- [x] Senza motore, `dynamic` produce il piano di base nello stesso schema (la preselezione di oggi). App e Kiri
      leggono una forma sola. Ogni revisione del modello nomina la revisione di base da cui parte.
- [x] Il testo di ogni unità dà il piano di base: un fatto di FOUND che il piano tiene porta il segno `base`, le
      altre voci sono righe `base:<i>` di BASE, che una voce del piano nomina per intero; SERVICES dà i nomi dei
      servizi. L'uscita di `check` nomina la revisione di base (`base`).
- [x] Il compito resta dietro la sua impostazione finché F5 non lo promuove.

### F2.2 · Correzione nel benchmark, prima della prova pilota (il proprietario, 18 dicembre)

La prova pilota misura tre bracci: piano di base, piano del modello, piano del modello corretto dal rapporto di Kiri.
Il guadagno atteso del modello sta nella correzione: misurarla per ultima, dopo F3 e F4, rischia di fermare il lavoro
su una prova che non la contiene. Qui il ciclo gira solo nel benchmark, confermato dal flag (`by: flag`); l'App,
l'approvazione di obiettivi e perimetro e il rinnovo dei blocchi restano F3 e F4.

- [x] Il rapporto di un modulo (`module_commands.report`): le voci in ordine (`runner.module_voices`), le sue lacune
      e la coda del log della prima voce fallita, dopo `container.masker` e il controllo dei segreti, fail-closed
      (`log_withheld`). Una corsa con `host_denied` o `approval_required` non si corregge.
- [x] Il giro (`module_commands.revised`, `REVISION`, `joined`): una chiamata per unità, sullo stesso testo con il
      piano tenuto (`SO FAR`) e il rapporto (`REPORT`); `check` tiene la risposta come ogni altra. Il metodo
      dell'istruzione è quello di systematic-debugging (`obra/superpowers`, MIT) e di iterate-pr (`getsentry/skills`,
      Apache 2.0): la causa prima della modifica, una modifica sola, il primo fallimento per primo. Si riusa il
      metodo, non il codice: quelle skill danno al modello una shell, e qui solo Kiri esegue.
- [x] Il blocco (`benchmarks/module-runtime/correction.py`): al più tre giri, si riesegue solo ciò che è fallito, e
      finisce prima quando un modulo fallisce due volte allo stesso modo o il modello risponde gli stessi piani.
- [ ] La corsa dei cinque progetti della prova pilota, con `planner=true` e `correct=3`.

Limiti, da decidere dopo la misura: una correzione non legge altri file (una chiamata sola, dentro B); le suite dei
moduli senza avvio e i test degli stage di un Dockerfile non si correggono; ogni giro risponde di nuovo agli host.

Aperto, proposto il 18 dicembre: una voce `probe` del piano, un comando che Kiri esegue per leggerne l'output
(`cargo run --bin <nome> -- --help`) e che torna al modello dallo stesso canale del rapporto. Chiede un tipo nuovo
nello schema chiuso, l'approvazione della persona come ogni comando e una riga nell'ADR, che esclude il modello con
uno strumento e non una voce eseguita da Kiri.

### F2.1 · Schede tecnologiche, quarto braccio della prova (il proprietario, 18 dicembre)

Il proprietario propone di dare al modello, per ogni tecnologia che Stack Analyzer riconosce nel modulo, ciò che
serve a costruirne build, test, avvio e debug, comprese le differenze fra versioni, caricato a richiesta e dentro il
bilancio. La chiave per scegliere c'è già: la riga UNIT porta tecnologie, librerie con versione e toolchain.

- [x] La [regola di decisione](../../benchmarks/module-runtime/README.md#operational-context-and-skills) è scritta prima delle corse. Le schede sono
      un braccio in più (modello con correzione, con e senza schede), non un prerequisito.
- [ ] Le prime schede si scelgono dai fallimenti che la prova a tre bracci mostra su più progetti, non da un elenco
      deciso prima («Niente overfitting»).
- [ ] Una scheda non insegna a trovare ciò che Daodan legge già con lo strumento ufficiale: quei dati vanno al
      modello come fatti (i binari di un workspace li dà `cargo metadata`). Tiene ciò che nessun file dice: l'ordine
      dei passi, la disponibilità di un servizio, il display virtuale, l'errore tipico con la sua causa.
- [ ] Un solo sistema: la scheda sta accanto all'esperto della tecnologia (`preparation/`), con il suo registro e la
      sua manutenzione. Ogni riga entra come una riga di `VERSION_RULES`: fonte ufficiale, misura su un progetto
      reale, prova nel benchmark. Gli esperti oggi sono codice che prepara, non testo: non c'è nulla da copiare.

Il planner offre cinque modalità: `both`, il default, con le due skill di avvio adattate, il metodo e le schede,
poi `repository` (le sole skill di avvio), `off`, `method` e `technology`. Tutta la guida è accesa per impostazione
predefinita (la regola del proprietario, 18 dicembre 2026). Le schede sono in `PLANNING` negli esperti. Il controllo
statico sui tre progetti Playwright verifica quali file il modello può chiedere. Per adottare una scheda servono
ancora le misure di Kiri previste sopra.

**Le schede, 56 (il proprietario, 18 dicembre).** Il proprietario ha poi chiesto altre tecnologie: 11 schede
per Make, Meson, Bazel, just, Task, tox, mise, Android, PySide, PyQt e tkinter. Make, Meson, Bazel, just, Task, tox
e mise hanno un esperto ma nessun ID di Stack Analyzer: la loro chiave è il programma con cui inizia il comando. Una
seconda lettura delle pagine, frase per frase, ha portato sei di queste schede alla revisione 2 (il
[registro](../reference/planner-cards.md#register) dice che cosa è cambiato). Su richiesta del proprietario l'anagrafica delle
tecnologie (`service-registry.json`) collega le schede: la voce della tecnologia porta `card`, il file
dell'esperto che la tiene. Tutte le 56 schede hanno il collegamento: dalla versione `1.27.6-daodan.19` Stack Analyzer
riconosce anche i sette programmi (make, Meson, Bazel, just, Task, tox e mise), che quindi hanno una voce.

**Le prime 45.** Alle prime sette (Playwright, pnpm, Angular, uv, pytest, Django,
Cargo) il proprietario ha chiesto di aggiungerne una per ogni tecnologia per cui ha senso, fra quelle che Stack
Analyzer riconosce, scritta apposta dalla documentazione ufficiale e solo su come si costruisce, si prova e si avvia.
La richiesta precede i fallimenti della prova a tre bracci: le 38 schede nuove sono candidate, e la regola di
decisione le tiene o le toglie una per una.

| Esperto | Schede nuove |
|---|---|
| `node.py` | npm, Yarn, Bun, Next.js, Nuxt, SvelteKit, Astro, NestJS, Electron, Vite, Vitest, Jest, Cypress, Turborepo, Nx, Storybook |
| `python.py` | pip, Poetry, Flask, FastAPI, Streamlit, Gunicorn, Celery, Alembic, Gradio |
| `jvm.py`, `sbt.py`, `ant.py`, `clojure.py` | Maven, Gradle, Spring Boot, Quarkus, sbt, Ant, Clojure CLI |
| `rust.py`, `go.py`, `dotnet.py`, `cmake.py`, `zig.py` | Tauri, Go, .NET, ASP.NET Core, CMake, Zig |

- Una scheda entra solo se la tecnologia ha un esperto in `preparation/`: senza esperto Kiri non la prepara, e un
  consiglio non avrebbe dove eseguirsi. Per questo restano fuori Ruby e Rails, PHP e Laravel, Elixir e Phoenix, Dart
  e Flutter, Swift e Deno. La chiave è l'ID di Stack Analyzer o, dove manca, il programma con cui inizia il comando.
  Autotools resta fuori perché l'esperto genera e lancia già `configure`, Micronaut perché la sua documentazione non
  era leggibile al momento della scrittura.
- Ogni scheda porta accanto la pagina ufficiale da cui viene e sta in un sesto del bilancio (333 caratteri con il suo
  prefisso), così in un modulo ne entrano almeno sei (`tests/test_planner_context.py`).
- Il [registro](../reference/planner-cards.md) tiene per ogni scheda la revisione, le pagine ufficiali, la versione
  dello strumento e la data dell'ultimo controllo. Lo mantiene l'agente `planner-cards`.
- Dalla v12 il planner adatta due [skill di avvio](../reference/startup-skills.md) valide per ogni tecnologia.
  L’agente `startup-skills` ne segue gli aggiornamenti. Le schede aggiungono le conoscenze specifiche
  della tecnologia. La ricerca preliminare, limitata ai risultati, non ha individuato skill pronte per questo scopo.

### P · Prova pilota, subito dopo F2

La [prima prova](https://github.com/acaprino/daodan/actions/runs/50140705977) su `6a9e575f2` si è chiusa con
44 casi completi su 45. Il 9B ha eguagliato il piano di base con zero proposte accettate. Il 27B ha perso la
suite di normcap alla terza ripetizione. [Risultati e misure](../../benchmarks/module-runtime/README.md#result).
F3 e F4 restano sospese. La revisione di F2 separa i campi di ogni azione e la sua fonte. Un'eventuale ripetizione
usa gli stessi obiettivi e le soglie già fissate in M.

- [ ] Su cinque repository dell'insieme di M, diversi fra loro: normcap (Python, interfaccia desktop), healthchecks
      (Django), paperless-ngx (web con servizi), alacritty (Rust), lldap (Rust con interfaccia web).
- [ ] Tre bracci, eseguiti in Kiri dal benchmark con il flag `by: flag`: piano di base, piano del modello e piano
      corretto (F2.2); obiettivi fissati prima, con le metriche di M, tre ripetizioni, modello piccolo e grande.
- [ ] Si prosegue con F3 e F4 solo se il piano del modello fa almeno quanto il piano di base, senza regressioni. Se
      no, ci si ferma e si rivede F1 o F2 prima di investire nel viewer e nel ciclo. F5 resta la valutazione definitiva.

### F3 · La persona approva piano, obiettivi e perimetro

- [ ] L'App mostra ogni voce con il testo esatto che Kiri eseguirà, l'evidenza che cita o su cui poggia e gli host che
      può chiedere (chiude C05.2, C06.2). Solo componenti di Sigrid nella shell di Imago.
- [ ] Insieme al piano la persona approva, per ogni modulo:
  - **gli obiettivi**: le suite e gli avvii da raggiungere, presi dal piano di base e da ciò che aggiunge il modello;
  - **il perimetro** comprende le modifiche che una correzione può fare da sola. Include
    i pacchetti apt (dall'archivio Ubuntu, per nome), i restore per specialista e cartella, e le
    voci del piano approvato.
- [ ] Essere documentato nel repository non equivale a essere autorizzato: una voce dell'evidenza che la persona non
      ha approvato non è nel perimetro.
- [ ] L'approvazione è una riga `command_choice` la cui impronta copre voci, obiettivi e perimetro, verificata sul
      computer della persona (`commands.choose`, `commands.chosen`, `egress.approved`). Revisioni e rapporti stanno nel
      record del pianificatore. La versione del formato `.daodan` sale una volta.
- [ ] Chi può attivare il modello:

      | Modalità | Piano eseguito | Correzione |
      |---|---|---|
      | App, persona presente | il piano approvato | blocchi di tre dentro il perimetro approvato, poi conferma |
      | Passaggio staccato avviato dall'App dopo l'approvazione | il piano approvato | il primo blocco dentro il perimetro approvato, poi la revisione aspetta |
      | MCP, riga di comando (`preselected`) | solo il piano di base | nessuna: il modello non si attiva |
      | Benchmark | il piano del modello | blocchi confermati solo dal flag esplicito, registrato `by: flag` |
### F4 · Correzione

- [ ] La coda del log va al modello solo dopo `container.masker` e poi il controllo dei segreti, fail-closed, con un tetto di
      caratteri. La coda di una fase che non è tornata (timeout, interruzione) non si manda: la voce porta `log_withheld`.
- [ ] Il pianificatore riceve la revisione e il rapporto e risponde una revisione nuova.
- [ ] Regola del proprietario (13 dicembre): tre tentativi automatici, poi la persona conferma e altri tre, e così via
      finché il modulo funziona o la persona si ferma. Nessun'altra fine.
- [ ] Gira da sola solo una revisione che resta dentro il perimetro approvato in F3 (invariante 1). Tutto il resto
      aspetta la persona, a qualsiasi giro: un comando costruito, un comando nuovo, una voce dell'evidenza non
      approvata, una versione o un pacchetto fuori dall'elenco.
- [ ] Gli obiettivi non cambiano (invariante 2). Il modulo riesce solo quando tutti gli obiettivi approvati sono
      raggiunti. Una revisione che toglie, salta o sostituisce un obiettivo esce dal perimetro e aspetta la persona, e
      nel rapporto quell'obiettivo resta contato come mancato.
- [ ] Ogni revisione porta la differenza con la precedente e con il piano di base, e l'App la mostra (invariante 3).
- [ ] Dopo il terzo giro l'App mostra l'ultimo rapporto e la revisione successiva: «Altri 3 tentativi» o «Termina».
      Il blocco finisce prima, e chiede, quando la stessa voce fallisce due volte allo stesso modo (stesso tipo di
      lacuna, codice d'uscita e digest della coda). Ogni blocco riporta chiamate al modello e minuti di Kiri.
- [ ] Una voce che finisce con `host_denied` o `approval_required` non si corregge, e il modello non vede l'host. Una
      connessione che l'App tiene aperta è un'attesa, non un fallimento.
- [ ] Le modalità sono quelle della tabella di F3. In un passaggio staccato, dopo il primo blocco la revisione aspetta
      con `plan_revision_unapproved` e l'App la offre alla prossima apertura. Tutti i giri di un modulo sono una sola
      analisi per gli host.
- [ ] Si riesegue solo il modulo corretto. La chiave del riuso porta il digest dell'input e del rapporto (C12).

### F5 · Misura e decisione

- [ ] La corsa del corpus: piano di base, modello senza correzione, modello con correzione; modello piccolo e
      grande con `janura-bench`; tre ripetizioni; obiettivi fissati prima. Le richieste di rete si approvano una volta
      per analisi.
- [ ] Se la regola passa: con un motore configurato l'App offre per default il piano del modello; le regole di legame
      di `premap/renovate.py` si riducono a ciò che serve al piano di base. Se non passa: il compito resta spento e la
      parte che non paga si toglie.
- [x] L'ADR diventa `Accepted` (il proprietario, 17 dicembre, prima della misura) e assorbe, cancellandoli, gli ADR
      che il codice in vigore tocca.
- [ ] La riga «Command discovery» di `docs/architecture/services/ai-touchpoints.md` si aggiorna, e le clausole che F3,
      F4 e la promozione sostituiscono escono dagli ADR che le portano, nominati nelle conseguenze dell'ADR.

## 4. Decisioni del proprietario

- **Correzioni (13 dicembre).** Blocchi di tre tentativi automatici; dopo ogni blocco la persona conferma altri tre o
  termina, finché il modulo funziona. Vedi F4.
- **Revisione del piano (13 dicembre).** Approvate F0, M e F1. Il perimetro e gli obiettivi si approvano all'inizio con
  il piano. La regola M ha metriche separate, un bilancio assoluto per il modello e tre ripetizioni. La prova pilota P
  viene prima di F3. Il piano di base resta completo anche in futuro. Il resto è approvato alle tre invarianti.
- **ADR accettato (17 dicembre).** L'ADR è `Accepted` prima della misura e sostituisce quello del 6 dicembre, che
  teneva `module_commands` fuori dalla pipeline. La promozione resta al cancello di F5.

Ancora aperta:

1. **Le regole di legame del piano di base.** Il piano di base resta completo. Dopo la misura si decide se le regole di
   legame scritte a mano si riducono anche per chi non ha un modello.

## 5. Rischi

- **Istruzioni iniettate nel testo del progetto.** Possono orientare un piano. Arrivano solo a Kiri, dietro il proxy e
  le approvazioni degli host, dopo che la persona ha letto il testo esatto. Il modello non vede mai un host rifiutato,
  così non può cercare un giro intorno.
- **Segreti nei log.** La coda passa due maschere, fail-closed; quella di una fase interrotta non parte.
- **Costo.** Ogni giro è una chiamata al modello e un passaggio in Kiri. Ogni blocco di tre ne riporta il costo, e solo la persona ne avvia un altro.
- **Dipendenza dal modello.** Il piano di base resta completo senza motore; il modello aggiunge e corregge, non
  sostituisce in silenzio.
