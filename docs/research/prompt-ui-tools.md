# Quali parti degli agenti UI servono al passo 7?

[← L3 · Un turno guidato](../plans/esplorazione-ui-guidata-dall-ai/turno-guidato.md) · [L4 · Ricerca](README.md#index-by-component) · [Benchmark →](../../benchmarks/ui-vision/midscene.md)

Questa nota del **17 dicembre 2026** informa la proposta per la [sessione UI](../../daodan/core/dynamic/ui_session.py)
del [passo 7](../architecture/steps/07-run-and-observe.md). L’[ADR sui due passaggi](../adr/2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md)
è proposto. Il [piano](../plans/esplorazione-ui-guidata-dall-ai.md) aggiunge il cambio di lettore e la possibilità di chiedere immagini.

**Come leggere le schede.** «Fonte» descrive il progetto alla revisione indicata. «Intake» indica la parte utile
e chi se ne occuperebbe. «Verifica» indica come accettarla o scartarla. Le misure di Daodan sono in fondo.
Questa nota introduce solo documentazione. Nessun prompt o sorgente di terzi è stato copiato nel prodotto.

[Alumnium](#alumnium) · [Midscene](#midscene) · [Agent TARS](#agent-tars) · [Playwright](#playwright-e-playwright-mcp) · [Cua Driver](#cua-driver) · [Mukade](#mukade) · [Misure](#misure-di-daodan) · [Confronto](#confronto-proposto)

## Alumnium

**Fonte ·** [a625b3b · MIT](https://github.com/alumnium-hq/alumnium/blob/a625b3b6c0dcec8663f5c503309beb9821d5680b/LICENSE.md). Il [PlannerAgent](https://github.com/alumnium-hq/alumnium/blob/a625b3b6c0dcec8663f5c503309beb9821d5680b/packages/typescript/core/src/server/agents/PlannerAgent.ts#L160-L223)
riceve obiettivo, albero XML e immagine facoltativa. Il [prompt del pianificatore](https://github.com/alumnium-hq/alumnium/blob/a625b3b6c0dcec8663f5c503309beb9821d5680b/packages/typescript/core/src/server/agents/prompts/planner/openai/system.md)
descrive i passi senza vincolarli agli ID. L’[ActorAgent](https://github.com/alumnium-hq/alumnium/blob/a625b3b6c0dcec8663f5c503309beb9821d5680b/packages/typescript/core/src/server/agents/ActorAgent.ts#L53-L107)
riceve obiettivo e passo corrente, poi sceglie gli strumenti. Il [clic standard](https://github.com/alumnium-hq/alumnium/blob/a625b3b6c0dcec8663f5c503309beb9821d5680b/packages/typescript/core/src/tools/ClickTool.ts)
richiede l’ID di un elemento.

**Intake · idea da provare.** Separare nel prompt il risultato desiderato dal prossimo gesto.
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
Anche senza inviare pixel, l’SDK continua a catturare localmente lo schermo.

**Verifica.** Conservare questo caso come confronto per la cronologia e il cambio di lettore.
Il solo controllo prima del clic non lega le coordinate all’elemento fino alla consegna.
La [prova di sostituzione](#misure-di-daodan) spiega perché il ricontrollo resta al driver.

## Agent TARS

**Fonte ·** [3ac2cb8 · Apache-2.0](https://github.com/bytedance/UI-TARS-desktop/blob/3ac2cb8d946d78d5ff92ad17b318eaafa18c178c/LICENSE). Il [prompt comune](https://github.com/bytedance/UI-TARS-desktop/blob/3ac2cb8d946d78d5ff92ad17b318eaafa18c178c/multimodal/agent-tars/core/src/prompt.ts#L32-L72)
distingue la schermata controllabile da altre immagini. Le [regole per il browser](https://github.com/bytedance/UI-TARS-desktop/blob/3ac2cb8d946d78d5ff92ad17b318eaafa18c178c/multimodal/agent-tars/core/src/prompt.ts#L120-L150)
dipendono dalle capacità disponibili. La [strategia ibrida](https://github.com/bytedance/UI-TARS-desktop/blob/3ac2cb8d946d78d5ff92ad17b318eaafa18c178c/multimodal/agent-tars/core/src/environments/local/browser/browser-control-strategies/browser-hybrid-strategy.ts)
registra sia strumenti DOM sia un agente visivo, lasciando aperta la gestione dei conflitti.

**Intake · idea da provare.** Mantenere istruzioni comuni e aggiungere soltanto le capacità
della vista. Daodan lega la cattura alla finestra e sceglie l’esecutore. Restano fuori l’agente
visivo separato, la shell, la valutazione di codice e i selettori liberi. L’estensione a Tk è una
proposta di Daodan. La strategia studiata opera sul browser.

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

## Mukade

**Fonte ·** [0.1.8 · Apache-2.0](https://github.com/acaprino/mukade/blob/v0.1.8/LICENSE). [`ask remote` con MCP](https://github.com/acaprino/mukade/blob/v0.1.8/docs/usage/ask-and-models.md#L496-L513)
gestisce più turni di strumenti. Con [visione esplicita](https://github.com/acaprino/mukade/blob/v0.1.8/docs/usage/mcp-vision.md#what-the-model-receives)
il modello riceve le immagini del turno corrente. La cronologia successiva conserva il testo
e le chiamate. L’abilitazione vale per tutti i server MCP della richiesta.

**Intake · canale in uso, ciclo diretto da confrontare.** Ogni richiesta di AI passa da Mukade
con l’harness locale o l’API selezionata in Daodan. Per il confronto diretto esporre soltanto il
fronte MCP della sessione UI. Il [benchmark visivo](../../benchmarks/ui-vision/ui_vision.py) abilita
un singolo giro per acquisire un’immagine. [`MukadeRemote`](../../daodan/core/engines.py) nel prodotto
non abilita la visione. La sessione conserva permessi, prove e budget fra richieste.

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
Oggi [`readers.cjs`](../../benchmarks/ui-vision/readers.cjs) sceglie la via nativa se trova
anche un solo pulsante. Occorre provare la richiesta di immagine quando manca il controllo
utile e misurare i gestori raggiunti su progetti reali.

**Perché tenere il controllo del clic.** Nella [prova senza modello](../../benchmarks/ui-vision/midscene-results.jsonl)
la pagina sostituiva «Dark» con «Other» fra il controllo e il gesto. Il clic standard è arrivato
a «Other» (`swap`). Con il controllo di Daodan, `checked-swap` ha restituito `stale` e zero clic.
Questa prova riguarda il web. Non dimostra lo stesso risultato sul desktop.

## Controllo del ciclo MCP

Nel [benchmark web](../../benchmarks/ui-vision/agent.md) Mukade ha completato quattro sessioni,
ciascuna con una sola invocazione della CLI. Nelle due prove native sono bastati i riferimenti.
Nelle altre due il simulatore ha chiesto un’immagine, anche quando il lettore vedeva «Annulla».
Il simulatore conosceva le coordinate. I [risultati](../../benchmarks/ui-vision/agent-offline.jsonl)
misurano il protocollo e la consegna del gesto. Resta da confrontare il ciclo diretto con Midscene a parità di modello.

## Confronto proposto

1. **Stesse condizioni.** Ripetere i quattro casi con Midscene e con il ciclo diretto di Mukade.
   Fissare obiettivo, profilo, stato iniziale, limiti e verifica esterna. Tenere nascosti percorso
   atteso ed eventi. Aggiungere una variante del prompt alla volta per isolare il contributo di
   Alumnium e Agent TARS. Valutare un driver nuovo in una prova distinta.
2. **Caso discriminante.** Sulla stessa vista mostrare «Annulla» nativo e «Salva» su canvas.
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
