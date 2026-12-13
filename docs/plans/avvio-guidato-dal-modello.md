# Piano: ambiente e avvio dei moduli pianificati dal modello, corretti dal rapporto di Kiri

**Stato al 13 dicembre 2026** · Proposta. Nessuna riga di codice finché il proprietario non approva questo piano.
L'[ADR](../adr/2026-12-13-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md)
motiva la scelta. I percorsi sono relativi a `daodan/core/`.

**La direzione.** Il codice statico raccoglie le evidenze senza scartare. Il modello costruisce il piano di ambiente e
avvio di ogni modulo. La persona approva il testo esatto. Kiri esegue e riporta gli errori, voce per voce. Il modello
corregge il piano, entro un bilancio.

**Perché oggi non succede.** Il compito `commands` esiste già e riceve parte del pre-map. È spento per default.
`merged` ignora lo stato che il modello risponde, salvo saltare un'installazione confermata: una correzione arriva
all'App solo come un'altra proposta accanto all'originale, e la differenza fra convalidare, correggere e aggiungere non
ha lettori (`delegated_tasks/commands.py:640-678`, `752-807`). Il compito gira una volta, prima di eseguire qualsiasi
cosa, e nessun esito di Kiri torna mai a lui (`pipeline/__init__.py:285-301`). Il lavoro vero lo fanno regole scritte
a mano sulla forma dei workflow.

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
([ADR del 13 dicembre](../adr/2026-12-13-run-project-commands-for-observation-only-when-the-person-asks.md)): la
«corsa predefinita» della revisione oggi è il Sì dell'App (`dynamic.all_commands`) o `preselected` da MCP e riga di
comando. I difetti restano gli stessi. C02.1 e C05.9 ora colpiscono anche il Sì dell'App, non solo MCP.

## 2. Che cosa resta del piano di correzione

| Classe | Rilievi | Perché |
|---|---|---|
| **Prerequisito**: serve con e senza modello | C02.1, C01.1, C01.3, C10.2, C09.1, C09.2, C06.1 | Il ciclo di correzione ha bisogno di un fallimento per voce, di evidenze non scartate e di un esito vero. Un «superato» con zero test farebbe credere al modello che il piano funzioni |
| **Assorbito dalla riprogettazione** | C03.1-C03.4, C05.1-C05.14, C08.1-C08.9 | Il legame passo CI → suite, i riconoscitori delle grafie apt e i verbi senza lettori diventano lavoro del modello sul testo intero. Il codice si toglie solo dopo la misura della fase F5 |
| **Indipendente** | C10.1, C10.3-C10.11, C11.x, C12.x | Avvio, osservazione e riuso degli esiti. Seguono il piano della revisione. C12 riceve la revisione del piano nella chiave del riuso |

## 3. Fasi

Le stime valgono per chi conosce il codice: codice e test, non l'attesa di CI e Modal. Nulla si compila su questa
macchina; le prove con Kiri o con un modello reale girano su Modal con il gateway di test (`janura-bench`).

| Fase | Dipende da | Stima | Risultato verificabile |
|---|---|---|---|
| F0 · Prerequisiti e rapporto per voce | Nessuna | 3 giorni | Le riproduzioni dei rilievi «prerequisito» passano invertite; il rapporto per voce ha un test sul motore finto |
| M · Regola di decisione | Nessuna | Mezza giornata | Commit con X, Y e la clausola di rimozione, prima di ogni corsa |
| F1 · Evidenze per modulo | F0 | 2 giorni | Un test elenca i campi dei record dei passi 3-6 e trova per ciascuno una voce o una lacuna |
| F2 · Il modello pianifica | F1, M | 3 giorni | Un piano per modulo, con citazioni controllate, su una fixture di `benchmarks/module-runtime` |
| F3 · La persona approva il piano | F2 | 2 giorni | Un test del viewer: ogni voce mostra testo, evidenza e host; l'approvazione è l'impronta della revisione |
| F4 · Correzione | F0, F3 | 2-3 giorni | Un piano sbagliato a mano viene corretto su Modal; un test del viewer copre la conferma dopo tre giri |
| F5 · Misura e decisione | F4 | 1-2 giorni più Modal | Corpus con piano di base, modello senza e con correzione, modello piccolo e grande |

### F0 · Prerequisiti e rapporto per voce

- [ ] C02.1: APT non fatale. `container.py:2373` scrive il marcatore senza `exit 71`; cadono il forzamento a 2455-2457
      e il ritorno anticipato a 2460-2463. Il fallimento torna `ci_step_failed` per il solo passo. Si capovolge
      `tests/test_ci_prerequisites.py:246-248`.
- [ ] C01.1 e C01.3: i lettori riferiscono, non scartano. `_applies` esce da `_services`, `_steps`, `_ci_tests`,
      `_ci_builds`; resta solo `daodanUbuntu is False` come esclusione. `_gitlab_guarded` esce da `_gitlab_tests` e
      `_gitlab`. Un'installazione sotto una condizione non risolta diventa un'offerta opzionale con la causa. Nessuna
      causa nuova in `workflow_linux.mjs`: il modello legge il testo del job.
- [ ] C10.2: uscita 0 senza test eseguiti non è un successo, in `python._outcome` (437-449) e in
      `module_runtime.results`; il 5 di pytest ha uno stato suo in `results` (oggi «failed») e vale anche per le corse
      con `script`. Si riusa la lacuna `no_tests` che l'osservatore ha già.
- [ ] C09.1: il cancello di test non eredita i rifiuti di `python._python` (un parametro di `plan`).
- [ ] C09.2, il minimo: le cartelle bin per utente in `preparation.PATH`; un `GITHUB_ENV`, `GITHUB_PATH` o
      `GITHUB_OUTPUT` non vuoto dà `ci_step_incomplete`. Nulla si ripete a mano: il runner ufficiale (`actions/runner`)
      non gira in Kiri, ed è scritto accanto.
- [ ] C06.1: l'identità di contenuto (percorso, posto, digest del testo), scritta una volta e riusata da F1 e F3.
      L'indice esce dall'hash di `system_packages.option`, `_same` confronta l'argv dei passi CI, un id salvato che
      non è più offerto dà una lacuna.
- [ ] Rapporto per voce: stato, codice d'uscita, tipo di lacuna; le voci dopo una voce fallita dello stesso modulo
      sono `not_run` con quella voce come causa. Serve anche al piano di base.
- [ ] Le riproduzioni di questi rilievi entrano nel repository invertite, come test di regressione.

### M · La regola di decisione, scritta prima

- [ ] In `benchmarks/module-runtime/README.md`, «Decision rule», con i numeri X e Y scritti prima: ognuno dei due
      modelli, da solo, porta i moduli con un avvio pronto o una suite che verifica ad almeno il piano di base più X;
      nessun progetto perde un modulo pronto o una suite che il piano di base aveva; caratteri inviati e minuti di Kiri
      restano al più Y volte il piano di base. La correzione si promuove a parte (modello con correzione contro modello
      senza). Il modello piccolo basta se resta entro 10 punti dal grande. Un commit che precede ogni corsa.
- [ ] L'insieme proposto dalla revisione: normcap, healthchecks, mealie, paperless-ngx, spotify-player, codex-monitor,
      supersonic, tiny-rdm, pdfsam, docuseal, lldap, halloy, alacritty, czkawka, radicale, whisper-webui.

### F1 · Evidenze per modulo

- [ ] Si parte dal testo per modulo di `module_commands` v6 (`delegated_tasks/module_commands.py`, `prepared`) e lo si
      estende con ogni job e passo CI, il suo verdetto `daodanUbuntu` e il testo del job. Nessun lettore nuovo.
- [ ] L'evidenza si calcola a richiesta da ciò che i passi 3-6 possiedono; non ha un record suo. Il suo digest entra
      nella chiave del record del pianificatore.
- [ ] Il testo del progetto, README compreso, entra mascherato da Secretlint, fail-closed, come dato.
- [ ] Entro il bilancio il testo tiene i suoi tre livelli. Ciò che non entra si elenca per identità e il modello può
      chiedere di leggerlo; una voce tagliata è una lacuna che la nomina. Oggi ciò che non entra si scarta in silenzio
      (`commands.py:165`, `437`, `488-490`: `found` a 40 voci per tipo, al più 20 righe per unità per chiamata, un
      file più lungo del bilancio non si legge).
- [ ] Le toolchain entrano nel testo solo se la regola M ne misura un guadagno: il 4 dicembre erano state escluse per
      mancanza di guadagno.

### F2 · Il modello pianifica

- [ ] `module_commands` diventa il compito `commands` della pipeline e sostituisce quello per unità; i file di nessun
      modulo vanno all'unità di sistema `""`. `runnable` resta l'unico giudice di che cosa parte: il pianificatore
      pianifica i moduli che `runnable.units` tiene.
- [ ] Per ogni modulo il modello risponde un piano ordinato in uno schema chiuso: toolchain (mise), pacchetti di
      sistema per nome, restore per specialista, passo CI per identità di contenuto, comando con cartella e argv, nomi di
      variabili, servizi, test e avvii.
- [ ] Ogni voce del modello è `proposto`, che citi (`declared_in`, `has`) o poggi (`rests_on`, `why`). Ciò che il
      modello mette da parte resta nella risposta con il motivo.
- [ ] `check` tiene la forma: schema, citazioni, vocabolario, sintassi dei nomi apt (`system_packages._package_name`).
      Un nome che non esiste lo rifiuta APT in Kiri, per quella voce sola (dopo C02.1). Un indice dei nomi Ubuntu, come
      `system-libraries.tsv`, si aggiunge solo se F5 mostra rifiuti APT frequenti. I verbi senza lettori escono dal
      prompt (chiude C05.1, C05.3, C05.4).
- [ ] Senza motore, `dynamic` produce il piano di base nello stesso schema (la preselezione di oggi). App e Kiri
      leggono una forma sola. Ogni revisione del modello nomina la revisione di base da cui parte.
- [ ] Il compito resta dietro la sua impostazione finché F5 non lo promuove.

### F3 · La persona approva il piano

- [ ] L'App mostra ogni voce con il testo esatto che Kiri eseguirà, l'evidenza che cita o su cui poggia e gli host che
      può chiedere (chiude C05.2, C06.2). Solo componenti di Sigrid nella shell di Imago.
- [ ] L'approvazione è una riga `command_choice` la cui impronta copre le voci ordinate della revisione, verificata sul
      computer della persona (`commands.choose`, `commands.chosen`, `egress.approved`). Revisioni e rapporti stanno nel
      record del pianificatore. La versione del formato `.daodan` sale una volta.
- [ ] `preselected` (MCP, riga di comando) esegue solo il piano di base.

### F4 · Correzione

- [ ] La coda del log va al modello solo dopo `container.masker` e poi Secretlint, fail-closed, con un tetto di
      caratteri. La coda di una fase che non è tornata (timeout, interruzione) non si manda: la voce porta `log_withheld`.
- [ ] Il pianificatore riceve la revisione e il rapporto e risponde una revisione nuova.
- [ ] Regola del proprietario (13 dicembre): tre tentativi automatici, poi la persona conferma e altri tre, e così via
      finché il modulo funziona o la persona si ferma. Nessun'altra fine.
- [ ] Gira da sola solo una revisione dentro il perimetro chiuso: versione di una toolchain fra quelle di mise, nome di
      un pacchetto apt, restore di uno specialista esistente (il suo comando, mai uno scritto dal modello), una voce già
      nell'evidenza o già approvata. Un comando costruito o nuovo aspetta la persona, a qualsiasi giro.
- [ ] Dopo il terzo giro l'App mostra l'ultimo rapporto e la revisione successiva: «Altri 3 tentativi» o «Termina».
      Il blocco finisce prima, e chiede, quando la stessa voce fallisce due volte allo stesso modo (stesso tipo di
      lacuna, codice d'uscita e digest della coda). Ogni blocco riporta chiamate al modello e minuti di Kiri.
- [ ] Una voce che finisce con `host_denied` o `approval_required` non si corregge, e il modello non vede l'host. Una
      connessione che l'App tiene aperta è un'attesa, non un fallimento.
- [ ] Senza chi conferma (MCP, riga di comando, passaggio staccato) gira il primo blocco dentro il perimetro, poi la
      revisione aspetta con `plan_revision_unapproved` e l'App la offre alla prossima apertura. Il benchmark conferma i
      blocchi solo con un flag esplicito, registrato `by: flag`. Tutti i giri di un modulo sono una sola analisi per gli
      host.
- [ ] Si riesegue solo il modulo corretto. La chiave del riuso porta il digest dell'input e del rapporto (C12).

### F5 · Misura e decisione

- [ ] La corsa del corpus su Modal: piano di base, modello senza correzione, modello con correzione; modello piccolo e
      grande con `janura-bench`. Le richieste di rete si approvano una volta per analisi.
- [ ] Se la regola passa: con un motore configurato l'App offre per default il piano del modello; le regole di legame
      di `premap/renovate.py` si riducono a ciò che serve al piano di base. Se non passa: il compito resta spento e la
      parte che non paga si toglie.
- [ ] L'ADR diventa `Accepted` e assorbe, cancellandoli, gli ADR che nomina nelle sue conseguenze; la riga «Command
      discovery» di `docs/architecture/services/ai-touchpoints.md` si aggiorna.

## 4. Decisioni del proprietario

- **Correzioni (13 dicembre).** Dentro il perimetro chiuso, blocchi di tre tentativi automatici; dopo ogni blocco la
  persona conferma altri tre o termina, finché il modulo funziona. Vedi F4.

Ancora aperta:

1. **Il piano di base senza modello** resta la preselezione di oggi, con le correzioni di F0. Dopo la misura si decide
   se ridurre le regole di legame anche per chi non ha un modello.

## 5. Rischi

- **Istruzioni iniettate nel testo del progetto.** Possono orientare un piano. Arrivano solo a Kiri, dietro il proxy e
  le approvazioni degli host, dopo che la persona ha letto il testo esatto. Il modello non vede mai un host rifiutato,
  così non può cercare un giro intorno.
- **Segreti nei log.** La coda passa due maschere, fail-closed; quella di una fase interrotta non parte.
- **Costo.** Ogni giro è una chiamata al modello e un passaggio in Kiri. Ogni blocco di tre ne riporta il costo, e solo la persona ne avvia un altro.
- **Dipendenza dal modello.** Il piano di base resta completo senza motore; il modello aggiunge e corregge, non
  sostituisce in silenzio.
