# Roadmap di Daodan

[← Indice](README.md#find-a-topic) · [Stato dei filoni](#stato-generale-dei-filoni) · [Tecnologie supportate](technology-support.md) · [Backlog](backlog.md)

**Priorità del 28 dicembre 2026 · Migliorare le quattro richieste IA del passo 4.**
Abbiamo misurato come il modello riconosce le interfacce e quali moduli si possono avviare.
Restano da completare il confronto sulle tecnologie di ogni modulo (`stack_review`) e quello
sui servizi a cui si collega (`hosts`). Le [prove del passo 4](#come-misurare-il-passo-4)
distinguono ciò che trovano gli strumenti da ciò che aggiunge il modello.

**Rinviati insieme** i [moduli semantici](../benchmarks/semantic-modules/README.md)
e le nuove prove sulla [sintesi IA del passo 8](../benchmarks/map-synthesis/README.md).
Li riprenderemo dopo aver consolidato i passi 1–8. Il [passo 8 attuale](architecture/steps/08-assemble-graph.md)
continua ad assemblare il grafo e, nelle analisi complete con un profilo IA, a produrre la mappa e le schede.

## IA nei nove passi

**Esempio.** Cedar dichiara una libreria che può servire sia al negozio sia ai test. L’indice mostra quale
file la usa. Per capire se il negozio contatta un servizio esterno servono anche la chiamata e la
configurazione che ne determina la destinazione.

I [passi 1–3, 5 e 9](adr/2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)
usano solo strumenti. Senza profilo IA Daodan prosegue con gli strumenti anche negli altri passi.
Il [catalogo delle chiamate](architecture/services/ai-touchpoints.md#inventory) descrive i dati
inviati e il [protocollo](architecture/services/ai-task-protocol.md) specifica i controlli sulle risposte.

| Passo | Cosa fa il modello oggi | Cosa resta da verificare |
| --- | --- | --- |
| [4 · Moduli e interfacce](architecture/steps/04-find-modules.md) | Riconosce interfacce, classifica i moduli e indica quale modulo avvia ogni servizio Compose. `stack_review` e `hosts` si chiedono a parte. | [Confronti sulle quattro richieste](#come-misurare-il-passo-4). Per [Compose](../benchmarks/service-modules/README.md) resta la prova sui dati del container. |
| [6 · Punti di ingresso](architecture/steps/06-find-entry-points.md) | Classifica gli ingressi ambigui e propone regole che Daodan controlla. | Contare gli ingressi corretti aggiunti e i falsi positivi. |
| [7 · Avvio e osservazione](architecture/steps/07-run-and-observe.md) | Propone comandi e correzioni. La persona sceglie quali eseguire in Kiri. | Nei [confronti del pilota](../benchmarks/minimum-product/pilot.md#d193-on-23-december-2026) nessun obiettivo guadagnato o perso. La [scelta del prossimo gesto](#esplorazione-dinamica) si prova a parte. |
| [8 · Grafo e schede](architecture/steps/08-assemble-graph.md) | Propone regole di collegamento, ricostruisce flussi e scrive schede con riferimenti al codice. | La [prima misura](../benchmarks/map-synthesis/README.md#result) distingue schede, mappa e collegamenti. Resta la [valutazione su riferimenti indipendenti](../benchmarks/blind-discovery/README.md#decision-rule). |

### Come misurare il passo 4

**Esempio.** Cedar contiene un negozio web, un pannello di amministrazione e un’API. Se il modello
riconosce solo il negozio, il [piano conserva il pannello](adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md).
Riconoscere il pannello e riuscire ad aprirlo sono due risultati distinti. Il secondo si verifica al passo 7.

La [decisione sulle quattro integrazioni](adr/2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)
le mantiene tutte. Per ciascuna si confrontano dati e formulazioni a parità di progetto e revisione.
Rispetto ai [soli strumenti](../benchmarks/step4-baseline/README.md) contiamo risultati recuperati e persi,
falsi positivi, risposte mancanti, stabilità tra ripetizioni, tempi e token. Registriamo il costo quando è disponibile.

| Richiesta | Stato e prossima prova |
| --- | --- |
| **Tecnologie per modulo** · `stack_review` | Le domande originali non citavano nessuna delle 638 tecnologie mancanti. [Confrontare B e D](../benchmarks/step4-value/README.md#does-the-source-of-a-use-show-the-role) su Healthchecks, NormCap e Alacritty. B collega dichiarazioni e riferimenti indicizzati. D mostra anche il codice che usa il pacchetto. Confrontare i ruoli individuati anche con la regola senza modello, distinguendo le domande comuni. |
| **Destinazioni delle chiamate** · `hosts` | Con le configurazioni scelte a mano, Janura ha riconosciuto destinazione e uso in [7 casi su 7 per tre volte](../benchmarks/service-hosts/README.md#what-does-the-configuration-value-add) il 27 dicembre 2026. Resta da verificare se il grafo trova da solo la configurazione giusta per ciascun chiamante e distingue le [rotte interne](plans/indirizzi-e-connessioni.md). |
| **Interfacce** · `daodan.ui` | [Misurata sui dati del container](../benchmarks/step4-value/README.md#in-the-container) il 27 dicembre 2026. Su 40 interfacce gli strumenti ne trovano 8, con Janura diventano 34, 33 e 35. In due prove il modello scambia 35 esempi di una libreria per interfacce. |
| **Ruolo e avviabilità** · `runnable` | Nella stessa misura il modello classifica bene l’87–89% dei 226 moduli e conserva nel piano 49 dei 51 avviabili in tutte e tre le prove. La richiesta sul tipo resta invariata. |

Il [piano degli esperimenti](plans/ia-revisione-cumulativa.md) raccoglie i criteri di scelta.
La proposta di [spostare le classificazioni statiche a fine passo 6](specs/proposed/ia-revisione-cumulativa.md)
e l’alternativa [in due passate](specs/proposed/ia-due-passate.md) restano da valutare.

## Esplorazione dinamica

**Esempio.** Un pannello si apre solo dopo la scelta del negozio. Per attribuire un guadagno alla guida IA
occorre osservare il passaggio alla schermata successiva e il codice che il percorso scritto non aveva raggiunto.

Nell’analisi ordinaria il passo 7 segue uno script. Nel [confronto su tre app](../benchmarks/ui-vision/generalization.md)
il pianificatore non ha interpellato il modello. In una [prova visiva separata](../benchmarks/ui-vision/window-sequence.md)
due clic hanno raggiunto una nuova funzione Python. Manca il confronto alla pari.

1. **D22.2** confronta script, pianificatore locale e guida IA. Servono funzioni aggiuntive verificate su almeno due app
   senza perdite di copertura o sicurezza. Le [prove da trasferire su GitHub Actions](backlog.md#8-prove-che-aspettano-la-conversione-da-modal) restano in attesa.
2. **D22.3** decide per piattaforma quale guida adottare, in base ai [risultati di W7](plans/prodotto-minimo/piano.md#w7--funzioni-con-il-modello).
3. **D22.4** integra nel passo 7 la sola guida approvata, inizialmente disattivata ([W9](plans/prodotto-minimo/piano.md#w9--esploratori-ui-completi-e-intake-degli-strumenti)).

## Stato generale dei filoni

Il [prodotto minimo](plans/prodotto-minimo/README.md) è stato rilasciato con la [v0.1.0](https://github.com/acaprino/daodan/releases/tag/v0.1.0).
Le [prove della release](../benchmarks/minimum-product/README.md#d285--release-010-scorecard-25-december-2026)
e il [registro](plans/prodotto-minimo/ciclo/registro.json) conservano esiti, limiti e decisioni per attività.

### Analisi e copertura

| Filone | Stato e riferimento |
| --- | --- |
| Moduli, stack e connessioni | [Mappa tecnica in uso](specs/pipeline-contract.md). Per le integrazioni IA vedi [passo 4](#come-misurare-il-passo-4), [tecnologie per modulo](specs/proposed/stack-review-indice.md) e [indirizzi e connessioni](plans/indirizzi-e-connessioni.md). |
| Compatibilità delle versioni | [Registro manuale](upstream-gaps.md#version-support) e prima misura su Next.js 14–16. Restano consultazione nell’App, altre tecnologie e aggiornamenti automatici ([piano](plans/compatibilita-versioni.md)). |
| Dipendenze e avvisi | Il passo 9 confronta npm, PyPI e crates.io e mostra anche gli esclusi. La [matrice di copertura](plans/copertura-dipendenze.md) distingue le lacune per fase. |
| Progetti di riferimento | [Revisione statica](plans/revisione-corpus.md) conclusa sui 238 casi presenti il 23 dicembre 2026. Le schede conservano le lacune per progetto. |
| Percorsi incerti | `codebase_map_trace` con `uncertain=true` offre il sottografo al modello. [Uso da misurare](specs/proposed/uncertain-paths.md). |

### Preparazione e avvio

| Filone | Stato e riferimento |
| --- | --- |
| Comandi e ricetta di avvio | Il passo 4 raccoglie le dichiarazioni, il 7 pianifica l’esecuzione. Resta da confermare la fase Dockerfile e Compose della [ricetta](plans/ricetta-avvio.md). Vedi [comandi e CI](plans/strumenti-comandi-e-ci.md). |
| Accessi e credenziali | L’App chiede le variabili mancanti e le credenziali web. Login provato in browser su pagine di prova. Resta la prova su un progetto in Kiri ([specifica](specs/proposed/access-and-credentials.md)). |
| Avanzamento | La pagina usa il conteggio più preciso che lo strumento comunica. Restano [lettori e fasi senza conteggio](specs/proposed/avanzamento-degli-strumenti.md). |
| Interfacce web e desktop | [Web e webview](architecture/steps/07-run-and-observe.md#active-surfaces) in uso. Su Linux si sono aperte [13 finestre su 17](../benchmarks/window-starts/README.md#real-projects-from-the-source-to-the-window). Restano Flutter, i limiti dei [lettori desktop](architecture/services/desktop-windows.md#readers) e le [piattaforme differite](backlog.md#4-superfici-differite-ex-ondata-11). |
| Osservazione | Proposti il registro dettagliato delle chiamate e [lo stream nell’App](specs/proposed/stream-live-esplorazione.md). Per i gesti vedi [esplorazione dinamica](#esplorazione-dinamica). |

### Mappa e revisione

| Filone | Stato e riferimento |
| --- | --- |
| Mappa delle schermate | [Pianificata in W10](plans/prodotto-minimo/piano.md#99--d291--definire-il-modello-della-mappa-del-flusso-applicativo). Mostrerà schermate, azioni osservate e legami con codice, servizi e dati. |
| Guida e decisioni di review | [Proposte](specs/proposed/guida-e-review.md). La [review per proprietà](specs/proposed/review-by-property.md) dipende dalle cause emerse nel [benchmark](../benchmarks/review-recall/README.md). |
| Acquisizione passiva con ZAP | Daodan legge le prove salvate. Restano scelta esplicita nell’App e in MCP, autorizzazioni e protezione dei rapporti ([piano](plans/zap-passive-scan.md)). |
| Analisi white-hat | [Perimetro da decidere in W8](plans/prodotto-minimo/piano.md#86--d301--definire-perimetro-e-regole-dingaggio-dellanalisi-white-hat). |
