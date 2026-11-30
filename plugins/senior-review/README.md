# senior-review

**Responsabilità:** comprendere l'oggetto da rivedere, scegliere solo i reviewer pertinenti leggendo i loro mandati, trovare difetti con prove nel codice e sottoporli a una contro-review avversariale con spesa controllata.

L'unica dipendenza di prodotto è **Codebase Map**. Le micro skill e i controlli restano di proprietà di `senior-review`; il catalogo (`catalog.toml`), i ruoli e i contratti vivono nell'applicazione Daodan (`daodan/review/` e `daodan/core/`).

Il risultato distingue sempre difetti dimostrati (`verified`), dubbi (`contested`), non verificati per budget o rigor (`unverified`) e lacune di copertura.

## Prerequisito

Prima di avviare una review, **Codebase Map deve aver già completato la mappatura dell'intero progetto**. Le fasi della review interrogano gli indici di quel run esistente; nessuna fase analizza il progetto da zero al suo posto.

---

## Tutorial: come funziona una review in 5 passi

```text
1. Perimetro e rigor      →  cosa rivedere (file, diff, PR, richiesta a parole) e quanto a fondo
2. Selezione revisori     →  sceglie solo i ruoli pertinenti dal catalogo (e divide in gruppi se base content)
3. Ricerca cieca          →  tutti i job partono insieme su isolated-worker, senza vedersi tra loro
4. Contro-review + freno  →  unisce i duplicati, poi 1 contro-revisore fresco per bug entro il budget dinamico (25%)
5. Critico e report       →  1 critico segnala cosa è rimasto scoperto; esce report.md (e REPORT.html se richiesto)
```

### Passo 1 — Capire cosa rivedere (Phase 0)

Puoi passare un file, una cartella, un diff git (`main...HEAD`), una PR (`#123`), un documento/spec o una richiesta a parole (es. *«rivedi il flusso di pagamento»*).

Per una richiesta a parole, la Phase 0 traduce la frase in file concreti in quattro mosse: trova i candidati sullo strumento più economico della mappa, conferma ogni file con la riga di codice che lo collega alla richiesta, si ferma quando le prove bastano (o a ~6 query e 10 letture) e risponde `resolved`, `partial` o `clarify` (sospendendo solo la parte ambigua).

In parallelo, il modello sceglie il **rigor** leggendo la richiesta (`standard` se non dice nulla); `daodan review_roster compute` alza automaticamente il rigor a `deep` se tocca percorsi sensibili (auth, pagamenti, manifest di deploy) e non lo abbassa mai.

### Passo 2 — Scegliere i revisori (Phase 1)

Il coordinatore legge la mappa e i mandati nel [catalogo dei reviewer](../../docs/plugins/senior-review-catalogo.md) per selezionare solo le competenze utili all'oggetto (es. niente revisore Tauri o Stripe se il progetto non li usa). `daodan composition bind` trasforma la scelta in job pronti:
- **Zero lavoro doppio tra gruppi:** se due composizioni nel roster condividono uno stesso specialista foglia (es. `secret-exposure` o `algorithmic-cost`), `bind` lo assegna una sola volta al gruppo più mirato (dando priorità ai revisori a pieno perimetro rispetto a quelli di singolo stack).
- **Filtro automatico degli stack assenti:** i revisori di stack (`typescript`, `react`, `python`, `tauri`, `stripe`) marcano `not-applicable` ogni file senza segni del loro stack (YAML, Markdown, Terraform, altri linguaggi): se restano 0 file pertinenti, non parte nessun job.
- Su **diff/PR**: ogni revisore scelto riceve il perimetro del diff.
- Su **contenuto intero (`content`)**: divide i file in gruppi sotto un budget in byte, e alla fine `daodan composition account` conta esattamente quali celle `(file, revisore)` sono state concluse e quali sono rimaste aperte.

### Passo 3 — Ricerca cieca in parallelo (Phase 2–3)

Tutti i job partono insieme in **una sola ondata** su `senior-review:isolated-worker` (un agente snello con **4 strumenti in sola lettura sul codice**: `Read`, `Write`, `Glob`, `Grep` — niente `Bash`, così ogni lettura è tracciabile e non può eseguire codice né scrivere file temporanei in `/tmp`). Ogni worker lavora **alla cieca** rispetto agli altri job e alle conclusioni della mappa: non può copiare o confermare per eco ciò che ha detto un altro.

Ogni difetto emesso è un'ipotesi falsificabile che deve dichiarare:
- `file:line`, evidenza nel codice e direzione di fix;
- `premise` (la proposizione minima che, se falsa, fa cadere il bug) e la sua provenienza (`independent`, `shared-context` o `mixed`);
- `trigger` (input, stato o sequenza concreta che scatena il problema) e controprove già cercate;
- `severity`, `confidence` (0–100) ed `evidence_class` (`reproduced`, `tool-reported`, `measured` o `derived`).

Prima di passare oltre, una barriera raccoglie ogni job (`delivered` o `failed`): il silenzio non conta mai come «nessun bug».

### Passo 4 — Consolidamento e contro-review avversariale (Phase 4 & 4b)

1. **Deduplica (anche tra file diversi) e soglia minima:** unisce i duplicati con stessa causa e stesso trigger — **anche su file diversi** (es. lo stesso bug ripetuto in più microservizi o manifest, elencando tutti i `file:line` su un solo finding, così la verifica gira una volta sola) — distingue una vera corroborazione indipendente da un eco su contesto condiviso e sopprime i finding sotto il **50%** di confidenza. Se i finding grezzi sono troppi per un solo passaggio, li partiziona per classe di difetto/specialista (mai solo per file) o esegue una seconda passata incrociata.
2. **Contro-review avversariale (1 solo verificatore per bug):** per ciascun bug selezionato parte **un solo** `isolated-worker` fresco, che non ha visto chi ha trovato il bug. Apre il file **una volta sola** ed esegue tre controlli in un unico passaggio:
   - **Premessa e raggiungibilità:** controlla che la riga citata esista, che la premessa regga lungo chiamanti e percorsi alternativi e che il bug sia davvero raggiungibile (con un grant su container Daodan può anche riprodurlo).
   - **Confutazione falsi allarmi:** prova attivamente a smontare il bug cercando prove `file:line` di lettura errata, convenzione di framework, scelta intenzionale/demo documentata o codice preesistente escluso dalla policy del diff.
   - **Calibrazione severità (solo se `REAL`):** assegna `Critical`, `High`, `Medium` o `Low` sull'impatto reale (un numero solo `derived`, non misurato, non basta da solo per `Critical`).

**Regola di sicurezza (`file:line` obbligatorio):** il contro-revisore **non può mai eliminare un bug a sensazione**. Può scartarlo (`FALSE_POSITIVE` o `PREMISE_REFUTED`) solo citando una prova concreta `file:line`; se è incerto o non trova una prova nel codice, il bug sopravvive come `contested`.

| Esito del contro-revisore | Requisito | Effetto sul report |
|---|---|---|
| `REAL` | Citazione e percorso confermati | Resta come `verified`, con la severità calibrata dal verificatore |
| `FALSE_POSITIVE` | Prova `file:line` (misread, convenzione, design/demo voluto) | Scartato (`filtered`, contato nel riepilogo) |
| `PREMISE_REFUTED` | Controesempio `file:line` che falsifica la premessa | Scartato (`filtered: premise-refuted`, contato nel riepilogo) |
| `UNCERTAIN` (o scarto senza `file:line`) | Nessuna prova conclusiva | Resta come `contested` con la severità originale |

### Passo 5 — Critico di completezza e report finale (Phase 4c & 5)

In modalità `deep`, un singolo **critico di completezza** isolato guarda ciò che *manca* (dimensioni non eseguite, ipotesi aperte, chiusure basate solo su numeri stimati) senza rifare la review da capo. Infine viene scritto il report (`report.md`, più `REPORT.html` opzionale con `daodan review_html render`), e `daodan review_experience record` registra nel ledger di progetto solo gli esiti verificati per i `changeset`.

---

## Freno ai costi dinamico (Cost Guard)

La verifica avversariale non usa un limite fisso a `N` bug: si scala in automatico alla dimensione della review così da proteggere la spesa senza tagliare i bug gravi.

1. **I `Low` non consumano mai verifica automatica:** restano visibili nel report come `unverified (cost-guard)` (in `deep`) o `unverified (rigor)` (in `quick`/`standard`). Entrano in verifica solo se chiedi esplicitamente `--rigorous`.
2. **Budget dinamico = 25% della spesa di ricerca (minimo 10 chiamate):**
   - Se l'host espone i token dei worker, la verifica ha a disposizione il **25% dei token spesi in discovery**, con un pavimento minimo di **10 chiamate** così anche una PR piccolissima verifica tutti i suoi bug seri.
   - Se l'host non espone i token, il ripiego è `max(10, numero di job di discovery)` chiamate.
3. **Priorità a ondate (`Critical` → `High` → `Medium`):** dentro ogni gravità passano prima i bug con **confidenza più alta** (corroborazione e severità discorde sciolgono i pareggi).
   - **Ondata 1 (`Critical` e `High`):** hanno sempre precedenza assoluta, senza tetto fisso. Se sono talmente tanti da sforare il budget del 25%:
     - in **sessione interattiva** la review **si ferma e chiede conferma** (*«restano N bug Critical/High oltre il budget del 25%: continuo o li lascio `unverified (cost-guard)`?»*);
     - in **esecuzione non interattiva** si ferma alla soglia e marca i restanti `unverified (cost-guard)`.
   - **Ondata 2+ (`Medium`, solo in `deep`):** gira a piccoli lotti usando **solo il budget rimasto** dopo `Critical` e `High`. Appena raggiunge il 25% si ferma; gli altri restano comunque nel report come `unverified (cost-guard)`.

### Rigor e flag in sintesi

| Rigor / Flag | Cosa entra in verifica (confidenza ≥ 50%) | Critico | Freno ai costi |
|---|---|---|---|
| `quick` | Solo `Critical` | No | 25% discovery (floor 10), pausa su overflow |
| `standard` *(default)* | `Critical` e `High` | No | 25% discovery (floor 10), pausa su overflow |
| `deep` | `Critical`, `High`, poi `Medium` finché c'è budget (`Low` esclusi) | Sì | 25% discovery (floor 10), pausa su overflow `Critical`/`High` |
| `--rigorous` | **Tutti** i finding ≥ 50%, inclusi i `Low` | Come da rigor | Disattivato (scelta esplicita dell'utente) |
| `--fast` | Come da rigor | Salta critico/follow-up opzionali | Attivo |

### Tre esempi concreti

- **PR piccola (5 bug: 1 `High`, 3 `Medium`, 1 `Low`):** il `Low` non si verifica; i 4 `High`+`Medium` stanno sotto il pavimento minimo di 10 chiamate → tutti e 4 verificati in 1 sola ondata.
- **Repo grande (400 bug: 15 `High`, 140 `Medium`, 245 `Low`):** i 245 `Low` costano **$0** di verifica; Ondata 1 verifica tutti e 15 gli `High`; Ondata 2 verifica i `Medium` più forti finché la spesa raggiunge il 25% della discovery, poi stop pulito.
- **Caso estremo (100 bug `Critical`/`High`):** nessun taglio silenzioso a 25 — la verifica parte dai più certi e, appena tocca il 25% della discovery, si ferma e ti chiede se vuoi proseguire sugli altri o lasciarli `unverified (cost-guard)`.

---

## Review leggera (`light`)

La forma `light` (`skills/review-method/references/light.md`) usa un solo reviewer (`code-auditor` per il codice, `premise-auditor` per piani/spec/doc) in un unico job in cui `bind` piega gli specialisti richiesti. Dividere i membri in più job sulla `light` è stato provato e ritirato: su un caso privato costava dal 48% al 62% di token in più senza trovare più difetti (limite noto: un job composto può mancare un difetto che il ruolo da solo trova, J2: 0/7 vs 2/2).

La verifica segue lo stesso verificatore singolo e lo stesso freno dinamico: di norma `critical-high` (`Critical` e `High`), oppure `critical` in rigor `quick`.

I fatti appresi (`daodan review_experience brief` / `record`) arrivano solo ai job di discovery e valgono per la stessa base `changeset`. Protocollo: [learned-facts.md](skills/review-consolidation/references/learned-facts.md).

---

## Esecuzione: aiutante leggero, ondate e blocchi meccanici

**Regola.** Discovery job, contro-revisore avversariale e critico girano tutti su `senior-review:isolated-worker` (`roles/isolated-worker.md`), l'unico agente registrato dal plugin, con **quattro strumenti** (`Read`, `Write`, `Glob`, `Grep` — senza `Bash`). I worker leggono più file in parallelo con `Read` nello stesso turno, così la copertura per file resta verificabile al 100% senza loop shell né troncamenti con `head`. Le rare azioni che richiedono shell o container (`git`, riproduzioni in container Daodan, fix) restano al coordinatore. I ruoli del catalogo (`senior-review:<nome>`) sono file di `daodan/review/roles/` caricati dal worker isolato, non agenti separati.

**Blocchi meccanici (`PreToolUse` + Secretlint).** Il plugin registra [hooks/hooks.json](hooks/hooks.json) → `daodan review_guard --hook` per sia `team-review` sia `code-review`: all'avvio `daodan review_guard write` percorre il perimetro del progetto con le regole di Daodan (`file-formats.json` + `*.env`) e scansiona i file di testo con **Secretlint** (`daodan/core/secret_mask.py`), popolando in automatico `forbidden_paths` senza dover elencare a mano i file sensibili (es. `jwt-secret.yaml` o `ledgermonolith.env`). Durante la review attiva (o per qualsiasi chiamata di `isolated-worker`), l'hook blocca **prima che lo strumento apra il file**:
- ogni `Read`/`Write`/`Edit` su file vietati da `file-formats.json`, `*.env`, percorsi `--forbid` o file segnalati da Secretlint (i file non verificati all'avvio o modificati vengono controllati al volo con Secretlint, fail-closed se Secretlint non risponde);
- ogni `Grep` fuori dal perimetro della review, con scansione Secretlint in gap, o su una cartella che contiene file vietati senza `glob` di esclusione (es. `!**/jwt-secret.yaml`) o filtro su un'altra estensione/sottocartella;
- ogni `Write`/`Edit` fuori dalla cartella di output consentita (`.team-review/`) o verso lo stesso `guard.json`.

Fuori da una review attiva l'hook esce subito senza bloccare nulla; in chiusura (`daodan review_guard close`) si disattiva prima dell'eventuale ciclo di fix.

**Perché.** Il costo di una review dipende soprattutto dal contesto iniziale che ogni aiutante rilegge a ogni turno e dal numero di turni del coordinatore:

```text
Prima (1 worker per turno, 4 giudici/bug)     Ora (ondate, 1 contro-revisore/bug)

coordinatore                                  coordinatore
 ├─ chiama job-01, attende                     ├─ Ondata discovery: tutti i job insieme
 ├─ chiama job-02, attende                     ├─ Ondata 1 verifica: Critical + High (1 worker/bug)
 ├─ chiama Lens 0, poi L1+L2, poi L3…          ├─ Ondata 2+ verifica: Medium entro il 25% budget
 └─ decine di turni × 4 giudici/bug            └─ Critico finale (solo in deep)

aiutante generico: ~128.000 token iniziali    isolated-worker: ~20.000 token iniziali
```

**Misura storica del passaggio ad aiutante leggero e ondate** (2026-11-08, Sonnet 5.5, fixture `app/` in [`benchmarks/whole-source-coverage`](../../benchmarks/whole-source-coverage/README.md), prima della semplificazione da 4 lenti a 1 verificatore): contesto iniziale sceso da 128.300 a 20.400 token, costo sceso da 13,42 a 6,49 USD (−52%) e tempo da 2.817 a 909 s (−68%) con gli stessi difetti trovati.

**Nessun ripiego.** L'aiutante generico dell'host non sostituisce `isolated-worker`: se manca, la review dichiara non disponibili job, verifica e critico e resta incompleta.

---

## Stato e catalogo

Versione **1.1.4**. Dipendenze richieste: l'applicazione Daodan installata (`uv tool install git+https://github.com/acaprino/daodan`) e `codebase-map`. Ingresso: `/senior-review:review-method`.

- Catalogo e ruoli: `daodan/review/catalog.toml` e `daodan/review/roles/*.md` (`daodan composition catalog` scrive `CATALOG.json`; `bind` lega i job e allega `token_estimate` — fascia `low–high` solo in token divisi in `input`, `cache_creation`, `cache_read` e `output` per discovery, tetto verifica al 25% e coordinatore, senza prezzi di modello; `estimate` stampa la stima da un piano; `account` conta la copertura per file). Guida completa con esempi reali: [senior-review-catalogo.md](../../docs/plugins/senior-review-catalogo.md).
- Testi operativi:
  - Preparazione e `Request to files`: [`skills/review-preparation/references/team-review.md`](skills/review-preparation/references/team-review.md)
  - Verifica avversariale e freno dinamico: [`skills/review-quality-gates/references/verification-panel.md`](skills/review-quality-gates/references/verification-panel.md)
  - Prompt del contro-revisore e del critico: [`skills/review-quality-gates/references/panel-and-critic-prompts.md`](skills/review-quality-gates/references/panel-and-critic-prompts.md)
  - Consolidamento e report: [`skills/review-consolidation/references/team-review.md`](skills/review-consolidation/references/team-review.md) e [`code-review.md`](skills/review-consolidation/references/code-review.md)
- Benchmark Phase 0 (`benchmarks/scope-resolution/`): 9 casi, file indispensabili sempre trovati su Haiku e Opus (esito coincidente 7/9 Haiku, 9/9 Opus). Benchmark whole-source (`benchmarks/whole-source-coverage/`): registra anche la run su Bank of Anthos da cui è nata la semplificazione a 1 verificatore + freno dinamico al 25%.

## Non indirizzato

Temi che la review non giudica perché richiedono esecuzione, infrastruttura esterna al repository o processo organizzativo. Dove indicato, un auditor verifica i presupposti nel codice; il tema in sé resta fuori perimetro.

| Tema | Perché fuori perimetro | Presupposti statici |
|---|---|---|
| Latenza, throughput, P99/tail latency | misura runtime | `algorithmic-cost`, `responsiveness`, `sql-efficiency` |
| Comportamento del garbage collector | misura runtime | `resource-lifecycle` |
| Chaos engineering, esecuzione dei test | richiedono esecuzione; gli esiti disponibili arrivano dal pacchetto strumenti | `testing-auditor` esamina staticamente test e fixture |
| Cold start reali, limiti serverless | vincoli di piattaforma | `chicken-egg-detector`, `responsiveness` |
| WAF, protezione DDoS | controlli perimetrali esterni | `capacity-quota` (backpressure applicativo) |
| Autoscaling, scaling orizzontale/verticale, multi-region | policy di piattaforma | `capacity-quota`, `recovery` |
| Load balancer, reverse proxy, API gateway, DNS, CDN | infrastruttura esterna; se la configurazione è nel repository la giudicano `environment-binding`, `asset-delivery`, `http-framing` e `deployment-boundary` | `environment-binding`, `asset-delivery`, `http-framing`, `deployment-boundary` |
| Build caching | pipeline di build, fuori dal sorgente applicativo | `build-release` (chi scrive una cache che un job più fidato esegue, non la sua efficacia) |
| SLO, SLI, error budget | definizione di processo | `observability` (i segnali esistono e raggiungono il destinatario) |
| On-call, production incident, postmortem | processo organizzativo; un documento di postmortem è rivedibile (`premise-auditor`, Mode 3) | — |
| Rotazione o revoca di chiavi trapelate | rimedio operativo | `secret-exposure` (rileva l'esposizione) |

[Backlog (non normativo)](../../docs/backlog.md)
