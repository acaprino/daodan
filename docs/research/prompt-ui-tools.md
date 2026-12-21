# Quali parti degli agenti UI servono al passo 7?

[← L3 · Un turno guidato](../plans/esplorazione-ui-guidata-dall-ai/turno-guidato.md) · [L4 · Ricerca](README.md#index-by-component) · [Benchmark diretto →](../../benchmarks/ui-vision/agent.md)

Questa nota del **17 dicembre 2026** documenta le scelte del [nucleo dell’agente](../../benchmarks/ui-vision/ui_agent.py)
e la proposta per il [passo 7](../architecture/steps/07-run-and-observe.md). L’[ADR sui due passaggi](../adr/2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md)
è proposto. Il [piano](../plans/esplorazione-ui-guidata-dall-ai.md) aggiunge il cambio di lettore, la possibilità di chiedere immagini e il [disegno rivisto della memoria e del grafo degli stati](../plans/esplorazione-ui-guidata-dall-ai/memoria-e-stati.md).

**Come leggere le schede.** «Fonte» descrive il progetto alla revisione indicata. «Intake» indica la parte utile
e chi se ne occuperebbe. «Verifica» indica come accettarla o scartarla. Le misure di Daodan sono in fondo.
L’aggiornamento del **18 dicembre 2026** distingue gli estratti MIT di FlowState nel benchmark dai riferimenti di progetto.

[Alumnium](#alumnium) · [Midscene](#midscene) · [Agent TARS](#agent-tars) · [Playwright](#playwright-e-playwright-mcp) · [FlowState](#flowstate) · [Cua Driver](#cua-driver) · [agent-desktop](#agent-desktop) · [Mukade](#mukade) · [Studi](#studi-sulla-verifica-dei-gesti) · [Misure](#misure-di-daodan) · [Confronto](#confronto-proposto)

## Alumnium

**Fonte ·** [a625b3b · MIT](https://github.com/alumnium-hq/alumnium/blob/a625b3b6c0dcec8663f5c503309beb9821d5680b/LICENSE.md). Il [PlannerAgent](https://github.com/alumnium-hq/alumnium/blob/a625b3b6c0dcec8663f5c503309beb9821d5680b/packages/typescript/core/src/server/agents/PlannerAgent.ts#L160-L223)
riceve obiettivo, albero XML e immagine facoltativa. Il [prompt del pianificatore](https://github.com/alumnium-hq/alumnium/blob/a625b3b6c0dcec8663f5c503309beb9821d5680b/packages/typescript/core/src/server/agents/prompts/planner/openai/system.md)
descrive i passi senza vincolarli agli ID. L’[ActorAgent](https://github.com/alumnium-hq/alumnium/blob/a625b3b6c0dcec8663f5c503309beb9821d5680b/packages/typescript/core/src/server/agents/ActorAgent.ts#L53-L107)
riceve obiettivo e passo corrente, poi sceglie gli strumenti. Il [clic standard](https://github.com/alumnium-hq/alumnium/blob/a625b3b6c0dcec8663f5c503309beb9821d5680b/packages/typescript/core/src/tools/ClickTool.ts)
richiede l’ID di un elemento.

**Intake · idea adottata nel benchmark.** Il [prompt](../../benchmarks/ui-vision/ui_agent.py) separa il risultato desiderato dal prossimo gesto.
«Scegli la frequenza» può restare valido dopo un ridisegno. Il riferimento a «Settimanale» va risolto
di nuovo. Tenere un solo decisore e far validare alla sessione una mossa alla volta. Lasciare aperta
la scelta sul riuso del pacchetto completo, che richiederebbe un collegamento verificato a Mukade.

**Verifica.** Variare ordine e ID dopo il primo passo. Se il modello propone il vecchio ID, Daodan
deve respingerlo. Sul canvas verificare a parte la selezione del punto. Il supporto agli screenshot
in ingresso, da solo, non dimostra che l’esecutore possa premere un controllo senza ID.

## Midscene

**Fonte ·** [1.20.1 · MIT](https://github.com/web-infra-dev/midscene/blob/v1.20.1/LICENSE). Il [prompt di pianificazione](https://github.com/web-infra-dev/midscene/blob/v1.20.1/packages/core/src/ai-model/prompt/planning/system-prompt.ts)
descrive le azioni disponibili, considera i passi precedenti e verifica se il compito è concluso.
La [guida per dispositivi](https://github.com/web-infra-dev/midscene/blob/v1.20.1/apps/site/docs/en/integrate-with-any-interface.mdx)
documenta `defineAction` e raccomanda Midscene Connect per i nuovi dispositivi.

**Intake · SDK nel benchmark.** [Una chiamata ad `act(goal)`](../../benchmarks/ui-vision/midscene.cjs)
conserva il ciclo di pianificazione. [Il nostro adattatore](../../benchmarks/ui-vision/readers.cjs)
aggiunge `PressRef` per i controlli nativi e limita `Tap` alle immagini autorizzate. Il [ponte Python](../../benchmarks/ui-vision/midscene_probe.py)
porta i messaggi a Mukade. La prova usa l’SDK nella sessione già aperta. Midscene Connect resta da valutare.
In questa prova il pianificatore continua a catturare localmente lo schermo anche nei turni nativi.

Nel [ciclo MCP diretto](../../benchmarks/ui-vision/agent_desktop.cjs), invece, il driver carica
`ComputerDevice` alla prima richiesta di immagine. Usa `screenshotBase64()` e
`inputPrimitives.pointer.tap()`. Il pianificatore rimane quello della sessione con Mukade.
Per un gesto nativo bastano i [lettori del passo 7](../architecture/services/desktop-windows.md#readers).

**Verifica.** Conservare questo caso come confronto per la cronologia e il cambio di lettore.
Il solo controllo prima del clic non lega le coordinate all’elemento fino alla consegna.
La [prova di sostituzione](#misure-di-daodan) spiega perché il ricontrollo resta al driver.

## Agent TARS

**Fonte ·** [3ac2cb8 · Apache-2.0](https://github.com/bytedance/UI-TARS-desktop/blob/3ac2cb8d946d78d5ff92ad17b318eaafa18c178c/LICENSE). Il [prompt comune](https://github.com/bytedance/UI-TARS-desktop/blob/3ac2cb8d946d78d5ff92ad17b318eaafa18c178c/multimodal/agent-tars/core/src/prompt.ts#L32-L72)
distingue la schermata controllabile da altre immagini. Le [regole per il browser](https://github.com/bytedance/UI-TARS-desktop/blob/3ac2cb8d946d78d5ff92ad17b318eaafa18c178c/multimodal/agent-tars/core/src/prompt.ts#L120-L150)
dipendono dalle capacità disponibili. La [strategia ibrida](https://github.com/bytedance/UI-TARS-desktop/blob/3ac2cb8d946d78d5ff92ad17b318eaafa18c178c/multimodal/agent-tars/core/src/environments/local/browser/browser-control-strategies/browser-hybrid-strategy.ts)
registra sia strumenti DOM sia un agente visivo, lasciando aperta la gestione dei conflitti.

**Intake · idea adottata nel benchmark.** La [sessione](../../benchmarks/ui-vision/ui_agent.py)
mantiene istruzioni comuni e offre le azioni della vista. Daodan lega la cattura alla finestra
e sceglie l’esecutore. Restano fuori l’agente visivo separato, la shell, la valutazione di codice
e i selettori liberi. Daodan ha provato su Tkinter la strategia studiata per il browser.

**Verifica.** Offrire lo stesso controllo sia come riferimento sia nell’immagine. Richiedere
un solo evento sul bersaglio. Un’immagine incorporata nella pagina, un punto riferito a un’altra
finestra o due comandi sulla stessa vista non devono autorizzare un secondo gesto.

## Playwright e Playwright MCP

**Fonte ·** [Playwright 1.64.1 · Apache-2.0](https://github.com/microsoft/playwright/blob/v1.64.1/LICENSE) e [Playwright MCP 5b6f4fc · Apache-2.0](https://github.com/microsoft/playwright-mcp/blob/5b6f4fc2ab044b3029b0910bb187e1b2f34241d7/LICENSE).
Il [test planner](https://github.com/microsoft/playwright/blob/v1.64.1/packages/playwright/src/agents/playwright-test-planner.agent.md) esplora prima
lo snapshot. MCP documenta la [cattura](https://github.com/microsoft/playwright-mcp/blob/5b6f4fc2ab044b3029b0910bb187e1b2f34241d7/README.md#L1192-L1202) e, con `--caps=vision`,
il [clic a coordinate](https://github.com/microsoft/playwright-mcp/blob/5b6f4fc2ab044b3029b0910bb187e1b2f34241d7/README.md#L1608-L1623) per elementi assenti dalla lettura strutturata.

**Intake · libreria in uso, integrazione MCP da provare.** Riutilizzare la pagina e le API native
in [`explore.cjs`](../../daodan/core/dynamic/explore.cjs). Il [clic verificato](../../daodan/core/dynamic/ui_buttons.cjs)
lega la proposta al riferimento dell’ultima vista. Daodan conserva proxy, strumentazione, identità
della visita e controlli degli argomenti. L’uso diretto della libreria nella prova lascia aperta
la questione del [contesto condiviso via MCP](../plans/esplorazione-ui-guidata-dall-ai.md#cosa-resta-di-explorecjs).

**Verifica.** Un solo invio del form. Stessa scheda e stesso contesto al passaggio
del controllo. Nessun clic su un elemento sostituito. Verificare a parte che recorder e misure
del traffico rimangano associati alla visita.

## FlowState

**Fonte ·** [FlowState 9fe9ea5 · MIT](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/LICENSE).
Abbiamo eseguito [`engine/identity.py`](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/identity.py) con i suoi schemi in Kiri.
L’indice separa URL, modale e contesto di autenticazione. Confronta scheletro e azioni, poi SimHash e dHash.
Il [confronto con Daodan](../../benchmarks/ui-vision/upstream-reuse.md) documenta anche le collisioni osservate.

Il resto del motore è stato esaminato sul sorgente.
[`Frontier`](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/explorer.py#L224-L268)
distribuisce le mosse fra percorsi e dà precedenza a modali, menu e passi di form aperti.
[`engine/families.py`](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/families.py#L700-L738)
confronta campioni di URL parametrici. Se un gesto lascia invariata la schermata, l’esploratore
[scarta la transizione come `noop`](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/explorer.py#L1859-L1873).

**Intake nel benchmark.** Daodan [riusa gli algoritmi di identità](../../benchmarks/ui-vision/flowstate_identity.py)
e implementa [memoria e pianificazione](../plans/esplorazione-ui-guidata-dall-ai/memoria-e-stati.md)
con un grafo di stati, riconoscimento locale, ripartizione delle azioni tra percorsi,
campionamento delle righe ripetute e registro per controllo. La modalità `frontier`
esegue i gesti nativi senza IA. Il server FastAPI, l’interfaccia web e l’integrazione
LiteLLM di FlowState restano esclusi.

**Verifica.** I [test di Daodan](../../tests/test_ui_memory_and_planner.py) distinguono più stati alla
stessa URL, conservano il codice nuovo a GUI invariata e confrontano i campioni prima di
marcare una famiglia come duplicata. [ConvertX in Kiri](../../benchmarks/ui-vision/convertx.md#open-exploration)
confronta il pianificatore locale con due percorsi guidati tramite Mukade.

## Cua Driver

**Fonte ·** [2afa50d · MIT per il driver](https://github.com/trycua/cua/blob/2afa50dc61564ebc4ea2c7cdb273303c52044c7b/LICENSE.md). Il [flusso operativo](https://github.com/trycua/cua/blob/2afa50dc61564ebc4ea2c7cdb273303c52044c7b/libs/cua-driver/rust/Skills/cua-driver/WORKFLOW.md)
privilegia i controlli legati alla vista. Su [Linux](https://github.com/trycua/cua/blob/2afa50dc61564ebc4ea2c7cdb273303c52044c7b/libs/cua-driver/rust/crates/platform-linux/src/tools/get_window_state.rs#L799-L805)
si possono richiedere albero, immagine o entrambi. La [guida Windows](https://github.com/trycua/cua/blob/2afa50dc61564ebc4ea2c7cdb273303c52044c7b/libs/cua-driver/rust/Skills/cua-driver/WINDOWS.md)
descrive UI Automation e i limiti dell’input alle finestre.

**Intake · driver candidato.** Valutare la richiesta mirata, il riferimento legato alla vista
e `include_screenshot:false` per evitare la cattura in un turno nativo. Su Linux il driver legge
AT-SPI. Per Tk conservare [`window_tk.py`](../../daodan/core/dynamic/window_tk.py) e riusare
[`window_reader.py`](../../daodan/core/dynamic/window_reader.py) dove l’app espone un albero utile.
Escludere l’[estensione di percezione](https://github.com/trycua/cua/blob/2afa50dc61564ebc4ea2c7cdb273303c52044c7b/libs/cua-driver/README.md#optional-visual-perception-frozen-no-new-work)
con modelli e licenze propri. Un eseguibile Windows richiede ancora un ambiente isolato ammesso.

**Verifica.** Sullo schermo privato di Daodan misurare la copertura aggiuntiva rispetto ai lettori
esistenti. Spostare la finestra o aprire una modale fra cattura e gesto. Nessun input deve
raggiungere la finestra sbagliata. Nessun accesso al desktop dell’utente.

## agent-desktop

**Fonte ·** [5cea3a7 · 1.4.1 · Apache-2.0](https://github.com/vercel-labs/agent-desktop/blob/5cea3a7d4a06193191602e34b11f61e2d70ddbd6/LICENSE), senza file `NOTICE`. È un eseguibile Rust senza modello:
legge l’albero di accessibilità e agisce su riferimenti legati alla lettura. Su Linux usa AT-SPI, lo stesso bus di
[`window_reader.py`](../../daodan/core/dynamic/window_reader.py). La [guida Linux](https://github.com/vercel-labs/agent-desktop/blob/5cea3a7d4a06193191602e34b11f61e2d70ddbd6/skills/agent-desktop-linux/SKILL.md)
raccoglie i limiti misurati per toolkit. I [concetti](https://github.com/vercel-labs/agent-desktop/blob/5cea3a7d4a06193191602e34b11f61e2d70ddbd6/CONCEPTS.md#refs-and-identity) definiscono l’identità dei
riferimenti e l’[esito di consegna](https://github.com/vercel-labs/agent-desktop/blob/5cea3a7d4a06193191602e34b11f61e2d70ddbd6/CONCEPTS.md#delivery-semantics) di un’azione. Aggiunta il **19 dicembre 2026**
da lettura del sorgente, senza esecuzione.

**Intake · fonte per regole, testo e codice dei lettori desktop.** Tre parti utili, nessuna ancora copiata:

- **Regole AT-SPI da confrontare con il lettore di Daodan.** Il ponte `at-spi2-core` precedente alla correzione
  `dc0dc33` può chiudere l’app su `Action.GetActions`. Un nodo che non risponde a `GetActions` entro 300 ms si legge
  per indice. Qt chiede `QT_ACCESSIBILITY=1` e Chromium `--force-renderer-accessibility` all’avvio. Una chiamata
  AT-SPI accettata non prova che il gestore sia stato eseguito. Ognuna entra solo con la sua misura in
  [`benchmarks/gui-atspi`](../../benchmarks/gui-atspi/README.md) o [`gui-python`](../../benchmarks/gui-python/README.md).
- **Risoluzione rigorosa dei riferimenti.** Un riferimento vale solo se la lettura ha visto tutta la finestra e un
  solo elemento corrisponde a ruolo, nome stabile e identificatore. I valori modificabili non identificano. È il
  confronto per `not_found_again` di `window_reader.py` e per i riferimenti di [`ui_window.cjs`](../../daodan/core/dynamic/ui_window.cjs).
- **Testo del ciclo osserva, agisci, verifica** della [skill principale](https://github.com/vercel-labs/agent-desktop/blob/5cea3a7d4a06193191602e34b11f61e2d70ddbd6/skills/agent-desktop/SKILL.md#observe-act-verify):
  verifica con una lettura indipendente e nuovo tentativo solo se l’azione non è stata consegnata. Candidato per il
  [prompt dell’agente](../../benchmarks/ui-vision/ui_agent.py), che resta su Mukade.

L’eseguibile intero è un driver candidato come [Cua Driver](#cua-driver), per scrittura nei campi, selezione e menu.
Restano fuori il server MCP generale, l’input fisico (`--headed`), appunti, notifiche e gli adattatori macOS e
Windows: Daodan espone solo i gesti della sessione e gira in Kiri su Linux. Tk, Kivy e Dear PyGui non pubblicano un
albero, quindi [`window_tk.py`](../../daodan/core/dynamic/window_tk.py) resta.

**Verifica.** Sulle app Qt e GTK del corpus, sullo schermo e sul bus privati di Daodan, contare i controlli letti e
le pressioni con chiamate registrate rispetto a `window_reader.py`. Un estratto di codice o di testo conserva
intestazione Apache-2.0, revisione, file d’origine e modifiche. Un eseguibile nell’immagine chiede anche la riga di
copertura del passo 9.

## Mukade

**Fonte ·** [0.1.8 · Apache-2.0](https://github.com/acaprino/mukade/blob/v0.1.8/LICENSE). [`ask remote` con MCP](https://github.com/acaprino/mukade/blob/v0.1.8/docs/usage/ask-and-models.md#L496-L513)
gestisce più turni di strumenti. Con [visione esplicita](https://github.com/acaprino/mukade/blob/v0.1.8/docs/usage/mcp-vision.md#what-the-model-receives)
il modello riceve le immagini del turno corrente. La cronologia successiva conserva il testo
e le chiamate. L’abilitazione vale per tutti i server MCP della richiesta.

**Intake · canale in uso.** Ogni richiesta di IA passa da Mukade. La [prova di lettura](../../benchmarks/ui-vision/ui_vision.py)
abilita un singolo giro per acquisire un’immagine. Il [ciclo diretto](../../benchmarks/ui-vision/agent_probe.py)
espone il solo [server MCP della sessione](../../benchmarks/ui-vision/agent_mcp.py) e usa
`ask remote` per più turni nella stessa invocazione. Nel prodotto [`MukadeRemote`](../../daodan/core/engines.py)
mantiene la visione disattivata. Il trasporto di immagini con gli harness locali resta da verificare.

**Verifica.** Distinguere le richieste a Mukade dalle chiamate al provider. Verificare strumenti
e immagini insieme sul motore scelto. Se il percorso non le supporta, conservare la via testuale
o segnalare la lacuna. Nessuna sostituzione automatica del motore.

## Alternative tenute in riserva

- [AutoCua e il prompt Linux](https://github.com/ComputerUseAgent/AutoCua/blob/e03845e65235c26915756e19a0df2b4d44963938/AutoCua/computer/linux/fast_system_prompt.md)
  ([MIT](https://github.com/ComputerUseAgent/AutoCua/blob/e03845e65235c26915756e19a0df2b4d44963938/LICENSE)) offrono un confronto per l’interazione su immagini annotate.
  La [via web](https://github.com/ComputerUseAgent/AutoCua/blob/e03845e65235c26915756e19a0df2b4d44963938/README.md#L578-L600) usa un proprio motore. Manteniamo il browser Playwright esistente.
- [OpenAdapt](https://github.com/OpenAdaptAI/OpenAdapt/blob/3e242cc9d6457c1ee5b928cff1646e6e12c104fe/packages/flow/docs/RESOLUTION_LADDER.md)
  ([MIT](https://github.com/OpenAdaptAI/OpenAdapt/blob/3e242cc9d6457c1ee5b928cff1646e6e12c104fe/LICENSE)) suggerisce di associare a ogni passo di replay una condizione da verificare.
  Il [replay proposto](../plans/esplorazione-ui-guidata-dall-ai.md#validazione-registro-replay-copertura)
  si ferma se perde l’identità del bersaglio. Restano esclusi OCR e riuso delle coordinate.

Le licenze indicate sono quelle delle fonti consultate. Per ogni futuro riuso di testo o codice,
registrare revisione, file d’origine, destinazione, modifiche e avvisi richiesti dalla licenza.
Per una nuova dipendenza valutare anche la [copertura del passo 9](../adr/2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md).

## Studi sulla verifica dei gesti

Il [confronto D22.2](../plans/prodotto-minimo/piano.md#73--d222--confrontare-navigazione-scritta-e-assistita-su-app-reali)
chiede di contare i passaggi che l’agente dichiara conclusi per errore. Le tre fonti raccolte il **20 dicembre 2026**
suggeriscono come controllare l’esito indipendentemente dall’agente. Le ipotesi restano da misurare in Daodan.

| Studio | Metodo degli autori | Ipotesi per Daodan |
| --- | --- | --- |
| Zhou et al., [WebArena](https://arxiv.org/abs/2307.13854) (2023, §3.2) | Per la navigazione e le modifiche verificano lo stato della pagina o i dati del sito. Più percorsi possono soddisfare lo stesso obiettivo. | Usare lo stesso controllo finale per la navigazione scritta e quella assistita, anche se cambiano i gesti. |
| Rawles et al., [AndroidWorld](https://arxiv.org/abs/2405.14573) (2024, §§3.3–3.4) | Preparano compiti parametrizzati, verificano lo stato del dispositivo e ripristinano l’ambiente. Quando lo stato è inaccessibile controllano la UI. | Variare il dato da salvare a ogni prova e controllare che fosse assente all’inizio. Registrare quando l’unica prova è visiva. |
| Raffalli, [Explore, Compile, Replay](https://doi.org/10.5281/zenodo.24565285) (2026, solo abstract) | La traccia contiene azioni e verifiche. Il test generato gira senza modello. Una correzione del gesto deve conservare le verifiche originali. | Nel [replay](../plans/esplorazione-ui-guidata-dall-ai.md#validazione-registro-replay-copertura) tenere fisso l’esito atteso quando cambia il controllo. Una verifica fallita resta tale. |

**Controprova proposta.** Su più progetti in Kiri, confrontare due casi in cui appare «Salvato».
In uno il nuovo valore persiste alla riapertura, nell’altro manca. Se l’agente dichiara riuscito il
salvataggio e il valore manca, contare un falso successo. Se la rilettura è impossibile, indicare «non verificato».

## Misure di Daodan

Il 17 dicembre 2026 su Linux il prototipo di `develop` al commit `711c37a44` ha usato Midscene
1.20.1 e il profilo `openrouter-sonnet` tramite Mukade. Una corsa per caso su GUI simulate.
I [quattro record](../../benchmarks/ui-vision/midscene-readers.jsonl) contano le immagini inviate
al modello, separatamente dalle catture locali.

| Caso | Azioni osservate | Immagini inviate / richieste a Mukade | Esito |
| --- | --- | --- | --- |
| Web con pulsanti | Playwright → Playwright → Playwright | 0 / 4 | Confermato |
| Frequenza su canvas web | Playwright → visione → Playwright | 1 / 4 | Confermato |
| Frequenza su canvas Tkinter | Tk → visione → Tk | 1 / 4 | Confermato |
| Tkinter con lettori disattivati | Visione | 2 / 2 | Confermato |

Nei primi tre casi «Reports → Weekly → Save» ha generato tre eventi. L’ultima richiesta
leggeva la conferma. Nel quarto caso si attivava il tema scuro. I testi inviati variavano
da 23.329 a 26.135 caratteri, oltre i 20.000 proposti per la ripresa. Nei casi misti la vista
intermedia non offriva alcun pulsante nativo. Il titolo Tk proveniva dalla finestra di prova.
L’adattatore [`readers.cjs`](../../benchmarks/ui-vision/readers.cjs) del confronto Midscene
sceglie la via nativa se trova anche un solo pulsante. Il ciclo diretto permette di chiedere
un ritaglio anche in questa situazione.

**Perché tenere il controllo del clic.** Nella [prova senza modello](../../benchmarks/ui-vision/midscene-results.jsonl)
la pagina sostituiva «Dark» con «Other» fra il controllo e il gesto. Il clic standard è arrivato
a «Other» (`swap`). Con il controllo di Daodan, `checked-swap` ha restituito `stale` e zero clic.
Questa prova riguarda il web. Non dimostra lo stesso risultato sul desktop.

## Controllo del ciclo MCP

Il [benchmark diretto](../../benchmarks/ui-vision/agent.md) usa un’unica invocazione di Mukade
per compito. I [nove casi offline](../../benchmarks/ui-vision/agent-offline.jsonl) sono riusciti
su Chromium, Tk e GTK. Il simulatore conosce le coordinate. Questa prova misura il protocollo
e la consegna del gesto.

Nelle [otto prove con Sonnet](../../benchmarks/ui-vision/agent-openrouter.jsonl), le prime due
hanno prodotto gli eventi attesi ma fallito la verifica del protocollo. Una terza prova web
ha isolato `final_text`. Il prompt aggiornato richiede una sola parola alla fine, `DONE` o
`STOP`. A parità di controllo sulla risposta, le cinque prove successive sono riuscite.

| Domanda | Riscontro con il prompt aggiornato | Limite |
| --- | --- | --- |
| Se il lettore vede Cancel, il modello cerca ancora Save? | Sì, sia sul web sia su Tk. Tre gesti, cinque chiamate MCP e un solo PNG per caso. | Posizioni fisse e area di cattura predisposta. |
| Dopo un clic su un canvas può tornare ai riferimenti? | In `tk-mixed` Tk ha premuto Reports, il dispositivo ha premuto Weekly e Tk ha premuto Save. | Una finestra. Rimane aperto il cambio di finestra. |
| Può usare GTK senza una cattura? | In `gtk-theme` AT-SPI ha premuto Dark. Zero byte di immagini. | GTK 3 su Linux. Non dimostra copertura di ogni toolkit Python. |
| Può scegliere senza riferimenti? | In `tk-visual` ha scelto Dark dai pixel. | La finestra sintetica fornisce ancora titolo e conferma. La prova Midscene richiedeva anche un’immagine finale. |

Una chiamata alla CLI può generare più richieste al provider. I conteggi dei turni non
misurano il costo. I [controlli negativi](../../tests/test_ui_agent.py) comprendono perdita
del fuoco e ridisegno dopo la cattura. L’attribuzione dei gesti a funzioni reali resta da
provare [in Kiri](../plans/esplorazione-ui-guidata-dall-ai.md#dal-benchmark-al-passo-7).

## Confronto proposto

1. **Stesse condizioni.** Ripetere i [quattro casi del confronto Midscene](#misure-di-daodan) con entrambi i cicli.
   Fissare obiettivo, profilo, stato iniziale, limiti e verifica esterna. Tenere nascosti percorso
   atteso ed eventi. Aggiungere una variante del prompt alla volta per isolare il contributo di
   Alumnium e Agent TARS. Valutare un driver nuovo in una prova distinta.
2. **Caso discriminante.** Ripetere il caso «Annulla» nativo e «Salva» su canvas con entrambi i cicli.
   Cambiare posizione fra corse. Richiedere una sola immagine della vista, un solo evento su
   «Salva», nessuno su «Annulla» e ritorno alla lettura nativa della conferma. Ripetere sul web
   e su Tk. Con «Salva» nativo richiedere zero immagini inviate.
3. **Controprove.** Sostituire il bersaglio, negare la cattura e perdere la conferma dopo l’invio
   in tre prove distinte. Richiedere rispettivamente zero clic sul sostituto, zero immagini in uscita
   e nessun secondo clic. Una fuga di dati o un gesto sul bersaglio errato esclude l’abilitazione.
4. **Scelta.** A parità di compiti verificati confrontare dimensione del contesto, catture,
   immagini inviate, giri MCP, chiamate al provider, token e tempo. Segnalare le misure indisponibili.
   Se il ciclo diretto conserva gli esiti e le garanzie entro i budget, preferirlo per evitare
   un secondo pianificatore. L’adozione nel prodotto resta soggetta alle [prove e soglie sul corpus](../plans/esplorazione-ui-guidata-dall-ai.md#prima-misura-e-regole-scritte-prima).

[← Turno guidato](../plans/esplorazione-ui-guidata-dall-ai/turno-guidato.md) · [↑ Mappa del riuso](../plans/esplorazione-ui-guidata-dall-ai/intake.md) · [Riprodurre le prove →](../../benchmarks/ui-vision/midscene.md#reproduce)
