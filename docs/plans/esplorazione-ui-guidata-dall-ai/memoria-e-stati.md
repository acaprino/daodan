# Memoria dell’agente UI, grafo degli stati e frontiera di esplorazione

[← L2 · Scelte per progetto](intake.md#l2--scelte-per-progetto) · [L0 · Piano UI](../esplorazione-ui-guidata-dall-ai.md) · [Sessione attuale nel benchmark](../../architecture/services/ui-agent/sessione.md#che-cosa-ricorda-la-sessione) · [L4 · Fonti →](../../research/prompt-ui-tools.md#flowstate)

Daodan ha implementato nel benchmark le idee del motore deterministico di
[FlowState (`AnujanKopu/wsm-browser-agent`, `9fe9ea5`, MIT)](../../research/prompt-ui-tools.md#flowstate).
La sessione conserva il grafo in memoria e può esplorare i controlli nativi senza chiamare un modello.

## Cosa funziona nel benchmark

| Idea ripresa da FlowState | Implementazione di Daodan | Prova |
| --- | --- | --- |
| Riconoscere la schermata | [`ui_memory.py`](../../../benchmarks/ui-vision/ui_memory.py) confronta struttura, controlli, testo e ritaglio quando disponibile. | Menu, modale e selezione alla stessa URL. |
| Ricordare i percorsi | `SessionMemory` registra nodi, transizioni e singoli esiti. | Un clic può raggiungere nuove funzioni anche a GUI invariata. |
| Scegliere cosa esplorare | [`ui_planner.py`](../../../benchmarks/ui-vision/ui_planner.py) ordina le azioni e trova i percorsi di ritorno autorizzati. | Un secondo comando che raggiunge codice già osservato perde priorità nel [test Python](../../../tests/test_ui_memory_and_planner.py). |
| Campionare righe ripetute | `FamilyTracker` propone due estremi e un terzo esempio se divergono. | Senza prova di codice sufficiente registra `presumed_duplicate`. |
| Navigare senza modello | [`Session.explore_native`](../../../benchmarks/ui-vision/ui_agent.py) esegue il primo riferimento consigliato e rivaluta la schermata dopo ogni gesto. | [Due prove su ConvertX](../../../benchmarks/ui-vision/convertx.md#open-exploration) hanno raggiunto tre percorsi, quattro stati e quattro funzioni del browser. |

Le prove `frontier` usano il pianificatore locale. Le prove `native` e `fallback` affidano la scelta
al modello tramite Mukade, che riceve fino a tre riferimenti consigliati. Il passaggio automatico
tra pianificatore e modello nella stessa sessione e l’attivazione nel passo 7 ordinario restano da realizzare.
Su ConvertX si misurano le funzioni del browser a ogni clic. Manca ancora la mappa dai controlli
ai punti di ingresso statici che permetterebbe di anticipare la copertura di ogni mossa.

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

Ispirato a [`engine/identity.py`](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/identity.py)
di FlowState, il riconoscimento confronta i segnali dal più economico al più flessibile, **interamente in locale e senza consumare token IA**:

| Segnale | Utilità per Daodan | Ruolo nell’identità dello stato |
| --- | --- | --- |
| Struttura della GUI (albero accessibile, gerarchia widget, flag modale/dialogo) | **Alta** | Impronta strutturale primaria: una vista e la sua modale aperta non coincidono mai. |
| Controlli disponibili (ruolo, nome, tipo/destinazione senza indice posizionale dei fratelli) | **Alta** | Firma delle azioni (`action_signature`): comandi che compaiono o spariscono distinguono lo stato. |
| Stato dei controlli (`checked`, `expanded`, `selected`, `disabled`) | **Alta** | Separa stati sulla stessa struttura (per esempio `Nessuna selezione` ed `Elementi selezionati`). |
| Somiglianza del testo visibile (SimHash a 64 bit su testo normalizzato senza orari o contatori) | **Media** | Ripiego fuzzy a parità di firma dei controlli, per assorbire rumore testuale dinamico senza moltiplicare i nodi. |
| Somiglianza degli screenshot (dHash a 64 bit sul ritaglio locale) | **Alta per GUI senza lettori nativi** | Segnale strutturale primario quando l’albero nativo è vuoto o parziale (canvas, Dear PyGui, controlli disegnati) e secondo vincolo del ripiego fuzzy. |
| URL normalizzato (senza parametri di tracking e con segmenti ID canonici) | **Solo web** | Partizione iniziale per il solo adattatore web; assente sulle finestre desktop. |

Due osservazioni nello stesso contenitore e contesto modale coincidono in modo **esatto** quando hanno stessa impronta
strutturale, stessa firma dei controlli e stesso vettore di stato dei controlli; coincidono in modo **fuzzy** quando la
firma e lo stato dei controlli restano uguali e sia SimHash del testo sia dHash dell’immagine rientrano nelle rispettive
distanze di Hamming. Per le viste puramente grafiche senza controlli nativi fa fede la coppia `(finestra, dHash)` verificata
sullo schermo privato.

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

1. **Somiglianza.** Le soglie sperimentali sono 6 bit per SimHash e 8 per dHash. La calibrazione
   su finestre reali prive di controlli accessibili rimane aperta.
2. **Ritorno.** Ogni passaggio richiede permesso esplicito, ancora valido, e una destinazione coerente
   nelle osservazioni precedenti. Se il percorso cambia, la sessione si ferma.
3. **Attività di fondo.** La memoria sottrae i siti misurati a riposo. Nel browser li filtra già
   `explore.cjs`. Un intervallo mancante rimane `unknown`.
4. **Persistenza.** Grafo, famiglie e `Frontier` vivono nella sessione. I formati del passo 7 restano invariati.

[← L2 · Scelte per progetto](intake.md#l2--scelte-per-progetto) · [↑ Piano UI](../esplorazione-ui-guidata-dall-ai.md) · **[Segui un turno con immagine →](turno-guidato.md)**
