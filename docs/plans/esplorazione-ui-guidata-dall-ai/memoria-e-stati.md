# Memoria dell’agente UI, grafo degli stati e frontiera di esplorazione

[← L2 · Scelte per progetto](intake.md#l2--scelte-per-progetto) · [L0 · Piano UI](../esplorazione-ui-guidata-dall-ai.md) · [Sessione attuale nel benchmark](../../architecture/services/ui-agent/sessione.md#che-cosa-ricorda-la-sessione) · [L4 · Fonti →](../../research/prompt-ui-tools.md#flowstate)

Per riconoscere una schermata, il benchmark usa [codice adattato](../../../benchmarks/ui-vision/flowstate_identity.py)
da [FlowState (`AnujanKopu/wsm-browser-agent`, `9fe9ea5`, MIT)](../../research/prompt-ui-tools.md#flowstate).
La sessione conserva il grafo in memoria e può esplorare i controlli nativi senza chiamare un modello.

## Cosa funziona nel benchmark

| Idea ripresa da FlowState | Implementazione di Daodan | Prova |
| --- | --- | --- |
| Riconoscere la schermata | [`ui_memory.py`](../../../benchmarks/ui-vision/ui_memory.py) confronta struttura, controlli, testo e ritaglio quando disponibile. | Menu, modale e selezione alla stessa URL. |
| Ricordare i percorsi | `SessionMemory` registra nodi, transizioni e singoli esiti. | Un clic può raggiungere nuove funzioni anche a GUI invariata. |
| Scegliere cosa esplorare | [`ui_planner.py`](../../../benchmarks/ui-vision/ui_planner.py) ordina le azioni e trova i percorsi di ritorno autorizzati. | Un secondo comando che raggiunge codice già osservato perde priorità nel [test Python](../../../tests/test_ui_memory_and_planner.py). |
| Campionare righe ripetute | `FamilyTracker` propone due estremi e un terzo esempio se divergono. | Senza prova di codice sufficiente registra `presumed_duplicate`. |
| Navigare senza modello | [`Session.explore`](../../../benchmarks/ui-vision/ui_agent.py) esegue il primo riferimento consigliato e rivaluta la schermata dopo ogni gesto. | [Due prove su ConvertX](../../../benchmarks/ui-vision/convertx.md#open-exploration) hanno raggiunto tre percorsi, quattro stati e quattro funzioni del browser. |
| Passare al modello solo dove serve | `Session.explore(advisor)` presta la sessione al modello per una schermata e la riprende alla prima scelta deterministica. | [Test della sessione ibrida](../../../tests/test_ui_hybrid.py) e [ConvertX in Kiri](../../../benchmarks/ui-vision/convertx.md#one-session-two-authors). |

Le prove `frontier` usano il pianificatore locale. Le prove `native` e `fallback` affidano tutta la scelta
al modello tramite Mukade, che riceve fino a tre riferimenti consigliati. La prova `hybrid` le unisce
in una sola sessione (sotto). L’attivazione nel passo 7 ordinario resta da realizzare.

## Una sessione, due autori

Il pianificatore guida. Quando non ha un riferimento da consigliare, chiede al modello **una volta per
schermata** e gli presta la sessione: `visual_gap` se il lettore offre un ritaglio, `abort_only` se restano
solo controlli che annullano o tornano indietro. Il prestito (`lease`) condivide memoria, cronologia,
orologio e il budget di 40 gesti per app. Dura al massimo `TURNS` chiamate del modello.

| Il prestito finisce quando | Cosa riceve il modello | Cosa fa la sessione |
| --- | --- | --- |
| Una vista offre di nuovo un riferimento consigliato (`handed_back`) | Una vista di chiusura, senza pulsanti né azioni | Il pianificatore riprende dal riferimento consigliato. |
| Due gesti del modello senza novità (`no_progress`) | La stessa vista di chiusura | La schermata non viene più offerta al modello. |
| Le chiamate del prestito sono finite (`lease_budget`) | La stessa vista di chiusura | Come sopra. |
| Il modello chiede qualcosa che la sessione rifiuta (`stale`, `denied`) | Lo stato del rifiuto | Nessun invio al driver. La sessione continua. |
| Il modello risponde da solo (`returned`) | Nulla | Se nulla è cambiato, la sessione si ferma `blocked`. |

Una chiamata arrivata dopo la restituzione non preme nulla (`late_calls`) e invalida il conteggio dei giri
di quel prestito. Ogni gesto registra il suo autore (`by`), così la verifica distingue un punto premuto
dal modello da un riferimento scelto dal pianificatore.

## Come si chiude il registro

`exhausted` dice solo che dalla vista corrente non resta nulla da premere. Alla fine ogni controllo mai
premuto riceve una causa:

| Causa | Quando |
| --- | --- |
| `known_route` (`presumed_duplicate`) | Un link verso una rotta già visitata da un’altra schermata. Non premuto e non misurato. |
| `unreachable` | Lo stato del controllo non era raggiungibile con un ritorno verificato quando la sessione si è fermata. |
| `budget` | La sessione si è fermata per il budget di gesti o di tempo. Lo stato `budget` è distinto da `exhausted`. |
| `blocked`, `no_progress`, `unknown` | La causa con cui si è fermata la sessione. |
| `family_diverged` | Fratelli di una famiglia rimasti fuori dal tetto di campioni. |

`closure` riassume il registro: `complete` solo quando la sessione è `exhausted` e nessun controllo resta in
sospeso; altrimenti la prima causa tra `budget`, `no_progress` e `unreachable`, poi `partial` se resta un controllo
in sospeso per un’altra causa. Una sessione ferma senza nulla in sospeso nel registro chiude con la sua causa
(`blocked` quando l’unica azione rimasta era visiva e il modello non ha risposto): il registro vuoto non prova
l’esaurimento, perché i controlli visibili solo nel ritaglio non entrano nel registro finché nessuno li legge.

## Ciclo previsto per il passo 7

Il nucleo della memoria vive in Python sull’host dentro la sessione del passo 7, indipendente dalla superficie
(web con Playwright o WebKit, desktop Python con Tk, AT-SPI o cattura visiva, e in prospettiva Windows UI Automation),
dal trasporto MCP e dal motore LLM. Il codice del progetto e i driver restano confinati in Kiri.

```mermaid
flowchart TD
    A["Daodan avvia la GUI in Kiri"] --> B["L’adattatore osserva la vista"]
    B --> C["Grafo degli stati<br/>(identità locale a zero token)"]
    C --> D["Memoria delle azioni e famiglie ripetitive"]
    D --> E["Priorità della Frontier<br/>(equità percorsi GUI + codice statico scoperto)"]
    E -->|Candidato deterministico chiaro| G["L’adattatore esegue tra due marche del recorder"]
    E -->|Lacuna semantica o visiva e AI attiva| F["Mukade / modello configurato decide"]
    F --> G
    G --> H["Daodan verifica sull’host<br/>novità della GUI e novità del codice (_join_control_calls)"]
    H --> I["Aggiornamento di nodi, archi, famiglie e registro esiti"]
    I -->|Frontiera aperta e budget residuo| B
    I -->|Frontiera chiusa o limite| J["observed-controls.json, archi osservati e lacune"]
```

## 1 · Grafo degli stati della GUI

Una schermata o uno stesso indirizzo URL può attraversare più stati funzionali:

```text
Home
 ├── Menu aperto
 │    ├── Impostazioni
 │    └── Profilo
 ├── Finestra di dialogo
 └── History
      ├── Nessuna selezione
      └── Elementi selezionati
```

- **Nodo (`StateNode`).** Rappresenta uno stato osservabile distinto della GUI: `state_id`, superficie e
  contenitore (`location` normalizzata sul web oppure finestra/dialogo attivo sul desktop), contesto locale
  (`page`/`window`, `modal`, `menu`, `form_step`), chiave d’identità e mappa dei controlli rilevati in quello stato.
- **Arco (`ActionEdge`).** Rappresenta un gesto eseguito `from_state → to_state` (incluso `from_state == to_state`):
  autore (`script`, `replay`, `model`), verbo, identità del controllo o ritaglio verificato, variazione visibile
  della GUI **e funzioni del progetto eseguite nell’intervallo**. Come già stabilito in [`app.py`](../../../daodan/core/dynamic/app.py),
  il driver in Kiri riporta solo i siti grezzi tra le due marche (`handler`, `calls`, `server_sites`, `requests`, `navigated`);
  solo l’host risolve `handler_id`, le dichiarazioni eseguite e `joined` sul manifesto dell’analisi.
- **Impatto minimo sui contratti esistenti.** Nella mappa visiva restano invariate le specie esistenti e gli archi
  [`attiva` osservati](../../adr/2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md) tra
  schermate; gli stati interni raffinano la memoria della sessione e l’attribuzione dei controlli senza aggiungere
  nuove specie alla mappa.

## 2 · Riconoscimento locale degli stati già visitati

Come `IdentityIndex` di FlowState, la sessione restringe il confronto a un gruppo di candidati.
La chiave è la coppia **contenitore e tipo di vista**. Ogni gruppo punta agli stessi nodi del grafo,
così un ritaglio arrivato dopo la prima lettura aggiorna anche le ricerche successive.
Il [confronto in Kiri](../../../benchmarks/ui-vision/upstream-reuse.md) spiega gli adattamenti.

| Segnale | Utilità per Daodan | Ruolo nell’identità dello stato |
| --- | --- | --- |
| Struttura della GUI (albero accessibile, gerarchia widget, flag modale/dialogo) | **Alta** | Impronta strutturale primaria: una vista e la sua modale aperta non coincidono mai. |
| Controlli disponibili (ruolo, nome, tipo/destinazione senza indice posizionale dei fratelli) | **Alta** | Firma delle azioni (`action_signature`): comandi che compaiono o spariscono distinguono lo stato. |
| Stato dei controlli (`checked`, `expanded`, `selected`, `disabled`) | **Alta** | Separa stati sulla stessa struttura (per esempio `Nessuna selezione` ed `Elementi selezionati`). |
| Somiglianza del testo visibile (SimHash a 64 bit su testo normalizzato senza orari o contatori) | **Media** | Ripiego fuzzy a parità di firma dei controlli, per assorbire rumore testuale dinamico senza moltiplicare i nodi. |
| Somiglianza degli screenshot (dHash a 64 bit sul ritaglio locale) | **Alta per GUI senza lettori nativi** | Segnale strutturale primario quando l’albero nativo è vuoto o parziale (canvas, Dear PyGui, controlli disegnati) e secondo vincolo del ripiego fuzzy. |
| Percorso web o titolo della finestra | **Alta** | Il percorso perde query e frammento. I segmenti numerici, UUID o esadecimali lunghi diventano `:id`. |

**Con controlli nativi**, firma e stato dei controlli devono coincidere. Una corrispondenza esatta
richiede anche struttura e SimHash uguali e, se entrambe le letture hanno un ritaglio, lo stesso dHash.
Per la somiglianza bastano distanze entro 6 bit sul testo e 8 bit sui ritagli disponibili in entrambe.
La sessione cerca sempre un’identità esatta prima di accettare la prima somiglianza.

**Su un canvas senza controlli**, con due immagini prevale il dHash. Se coincide anche il SimHash
la corrispondenza è esatta, altrimenti vale la soglia visiva. Se manca un’immagine, solo la stessa
struttura con lo stesso SimHash conferma lo stato. Il controllo prima del clic richiede comunque
un ritaglio identico e un riferimento valido.

## 3 · Doppia novità: dove Daodan va oltre FlowState

Quando un’azione riconduce allo stesso stato (`to_state == from_state`), FlowState
[scarta la transizione come `noop`](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/explorer.py#L1859-L1873).
Per Daodan scartarla cancellerebbe prove reali del passo 7 (un clic di ricalcolo, validazione, esportazione silenziosa o
aggiornamento in memoria che lascia invariata la GUI ma esegue nuove funzioni del progetto).

La sessione misura quindi **separatamente** a ogni gesto:

- **`gui_novelty`:** nuovo `state_id`, nuova coppia `(from_state, to_state)` o nuovi controlli/stati rivelati;
- **`code_novelty`:** nuove dichiarazioni (`handler_id`, funzioni in `calls` risolte sul grafo) o nuovi archi `joined`
  registrati nell’intervallo del gesto rispetto a quanto già osservato nella corsa, al netto dell’attività di fondo misurata a riposo.

| `gui_novelty` | `code_novelty` | Regola della sessione |
| --- | --- | --- |
| Sì | Sì | Registra nodo/arco e prove di codice; esito controllo `explored`; azzera `stalled`. |
| Sì | No o recorder assente | Registra nodo/arco UI (con lacuna di attribuzione se manca il recorder); esito `explored`; azzera `stalled`. |
| **No (`to_state == from_state`)** | **Sì (`> 0` nuove funzioni o archi)** | **Conserva l’auto-anello nel grafo con `handler_id` e `joined`**; esito `explored` con indicatore `gui_unchanged: true`; **azzera `stalled`**. |
| No (`to_state == from_state`) | No (`0`) | Nessun nuovo arco utile; esito controllo `no_visible_change`; incrementa `stalled` su quel ramo. |

`no_progress` scatta solo quando mosse consecutive non producono **né** novità della GUI **né** novità del codice.

## 4 · Pianificazione dell’esplorazione (`Frontier` guidata anche dal codice)

Ispirata a [`Frontier`](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/explorer.py#L224-L268)
di FlowState, la coda delle azioni aperte distribuisce il budget tra percorsi distinti (`journey_key`: per esempio
`History`, `Account`, `Impostazioni`, `Filtri`) invece di restare bloccata su un unico sottoalbero.

L’ordinamento deterministico di ciascun candidato `(state_id, control)` usa quattro chiavi in ordine lessicografico,
calcolate localmente a zero token:

1. **Chiusura di stati locali aperti:** azioni interne a una modale, dialogo, menu aperto o passo intermedio di form
   nello stato corrente precedono i cambi di sezione, così da non perdere stati effimeri costosi da riaprire.
2. **Copertura del codice ancora inesplorato:** priorità più alta ai controlli collegati nei grafi statici dei passi 5–6
   (`entry_points`, rotte `target` o gestori associati, visitati tramite gli algoritmi condivisi di
   [`graph_algorithms.py`](../../../daodan/core/graph_algorithms.py)) a funzioni del progetto che non possiedono ancora
   osservazioni dinamiche al passo 7.
3. **Equità tra percorsi (`journey_pops`):** a parità di classe, precede il percorso radice che ha consumato meno azioni.
4. **Distanza e reversibilità:** i controlli già disponibili nello stato corrente precedono quelli che richiedono di
   ripercorrere archi noti; i controlli di annullamento, ritorno o disconnessione restano in coda.

**Passaggio a Mukade previsto nel disegno.** Finché la `Frontier` contiene controlli nativi non ambigui, la sessione può eseguirli
direttamente con le stesse verifiche della singola azione. Mukade e il modello configurato vengono chiamati solo
quando il candidato prioritario richiede compilazione semantica di campi, scioglimento di un’ambiguità sulla schermata
o lettura/clic su un ritaglio visivo privo di riferimenti nativi, ricevendo un riassunto compatto dello stato corrente,
degli esiti già registrati in quello stato e dei candidati ad alta priorità entro il budget di 20.000 caratteri.

## 5 · Raggruppamento degli elementi ripetitivi (`families`)

In una tabella o griglia con centinaia di righe aventi lo stesso controllo (per esempio 1.000 documenti con pulsante
«Dettagli» o link `/documents/:id`), premere ogni riga spreca budget e token, ma fermarsi al primo clic può perdere
diramazioni reali del codice.

Adattando [`engine/families.py`](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/families.py),
i controlli fratelli con stesso contenitore, ruolo, forma strutturale senza indice posizionale e (sul web) pattern di
destinazione formano una **famiglia candidata**:

1. **Campionamento minimo (`k = 2`).** La sessione esegue due campioni non adiacenti della famiglia.
2. **Collasso a doppia prova (GUI + codice).** I fratelli restanti vengono marcati `duplicate` senza premerli **solo se**
   i campioni verificano entrambe le condizioni:
   - conducono a stati della GUI strutturalmente equivalenti (stessa impronta strutturale e stessa firma dei controlli);
   - eseguono lo **stesso profilo di codice** (`handler_id` e insieme di dichiarazioni/archi `joined`, quando un recorder è attivo).
3. **Divergenza tra campioni.** Se il secondo campione raggiunge uno stato strutturalmente diverso **oppure** attiva nuove
   funzioni del progetto (per esempio riga «Bozza» contro riga «Pubblicato»), la sessione estrae un terzo campione (`k_max = 3`),
   conserva tutti gli archi distinti e raggruppa solo i fratelli che condividono un attributo discriminante osservato; oltre
   il tetto per famiglia i restanti fratelli rimangono `pending` con la causa. Senza recorder attivo il collasso usa la sola
   equivalenza strutturale della GUI e annota il limite di osservabilità.

## 6 · Registro completo di ciò che resta esplorato o inesplorato

Ogni controllo rilevato in ciascuno stato riceve un esito finale esplicito, così che il passo 7 e il passo 8 documentino
sia le prove raccolte sia i confini dell’analisi:

| Esito | Significato | Quando si assegna | Raccordo con Daodan |
| --- | --- | --- | --- |
| `explored` | Esplorato | Azione eseguita con `gui_novelty`, `code_novelty` o entrambe. | Produce un arco nel grafo e, con prove o navigazione, entra in `observed-controls.json`. |
| `pending` | Da esplorare | Rimasto nella `Frontier` all’esaurimento di azioni, turni o tempo. | Misura esplicitamente la superficie residua (`explore_cap`), distinta dall’assenza di controlli. |
| `blocked` | Bloccato | Fermato da login, permesso mancante, host non approvato, vincolo di form o sicurezza. | Registra la causa verificata (`login_not_passed`, `awaiting_input`, azione rischiosa esclusa). |
| `duplicate` | Duplicato | Fratello non premuto perché coperto da una famiglia verificata sui campioni. | Conserva il riferimento alla famiglia e ai campioni senza consumare budget o token. |
| `presumed_duplicate` | Duplicato presunto | Risultati strutturalmente uguali con prove di codice assenti o vuote. | Il registro distingue la presunzione dalla conferma. |
| `no_visible_change` | Nessun cambiamento visibile | Azione eseguita con `to_state == from_state` e `code_novelty == 0`. | Impedisce ripetizioni inutili nello stesso stato (se `code_novelty > 0`, l’esito resta `explored` con `gui_unchanged: true`). |
| `failed` | Fallito | Errore di consegna del driver, riferimento `stale` o controllo scomparso al ricontrollo. | Nessuna promozione a prova; errore conservato nella diagnostica della sessione. |

## Decisioni del benchmark e limiti

1. **Somiglianza.** Le soglie sperimentali sono 6 bit per SimHash e 8 per dHash. Il dHash confronta le
   medie di 9 × 8 celle del ritaglio, non 72 pixel isolati: due ritagli diversi fra i pixel campionati
   venivano fusi. La calibrazione su finestre reali prive di controlli accessibili rimane aperta.
2. **Ritorno.** Ogni passaggio richiede permesso esplicito, ancora valido, e una destinazione coerente
   nelle osservazioni precedenti. Se il percorso cambia, la sessione si ferma. Il driver di ConvertX non
   dichiara alcun link ripetibile: nessun ritorno, quindi le schermate lasciate restano `unreachable`.
3. **Intervalli di codice.** Ogni gesto ha un intervallo `absent` (con la causa: `no_recorder`, `invalid`,
   `unresolved`), `empty` (`no_calls` o `idle_only`) o `verified`. Un intervallo mancante non vale zero.
   Nel browser la guida misura l’attività di fondo di ogni pagina alla prima pressione su quella pagina.
   Quando il recorder dell’app risponde alle due marche, il gesto porta anche i siti del server: senza
   indice restano unità `server:file:riga`, separate dalle posizioni del browser. Su ConvertX aprire History
   non esegue funzioni del browser ma dieci siti del server. L’attività di fondo del server non è ancora sottratta.
4. **Codice statico.** I punti di ingresso del passo 6 (`entry_points.bound`) legano una rotta GET alla sua
   funzione con lo stesso confronto `link_types.REST` del passo 7. Un link verso quella rotta eredita il
   codice raggiungibile non ancora osservato. Anche il gestore risolto per un controllo già premuto ordina
   lo stesso controllo su un’altra schermata. Il simbolo `file::nome` coincide con il grafo statico solo
   per le funzioni di primo livello.
5. **Limiti noti dell’identità.** SimHash ignora i numeri isolati. «Passo 1» e «Passo 2» con gli stessi controlli
   possono fondersi. Una famiglia richiede la stessa struttura di destinazione, nomi compresi: pagine di
   entità con nomi diversi restano `family_diverged`, mai duplicati presunti. Lasciati così finché un
   secondo progetto non li misura.
6. **Persistenza.** Grafo, famiglie e `Frontier` vivono nella sessione. I formati del passo 7 restano invariati.

[← L2 · Scelte per progetto](intake.md#l2--scelte-per-progetto) · [↑ Piano UI](../esplorazione-ui-guidata-dall-ai.md) · **[Segui un turno con immagine →](turno-guidato.md)**
