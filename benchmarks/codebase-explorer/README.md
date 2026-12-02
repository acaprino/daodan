# Benchmark: renderer dell'esploratore

Gate del Task 1 di [`docs/plans/2026-11-08-codebase-explorer.md`](../../docs/plans/2026-11-08-codebase-explorer.md): React Flow + ELK contro LikeC4 Model Builder sulla stessa fixture, prima di fissare il renderer. Le due prove sono minime, non prodotti.

## Parametri

| Parametro | Valore |
| --- | --- |
| Fixture | `fixture/visual.json`, scritta a mano nel formato `daodan/visual@1`: due componenti con un file condiviso, una funzionalità inferita, quattro esterni (uno incompleto), gerarchia directory → file → simbolo, una scheda `stale_body`, due flussi con store, i dieci tipi di nodo del modello dei flussi |
| LikeC4 | `@likec4/core` 1.60.0, Model Builder; `likec4-probe/probe.mjs`, 47 righe |
| React Flow + ELK | `@xyflow/react` 12.12.1, `elkjs` 0.12.1; `reactflow-probe/probe.mjs`, 44 righe; l'interfaccia è la preview `.jcode/local/mockups/codebase-explorer/` (fuori da Git) |
| Esecuzione | Node 24.14.1, `npm install` in ciascuna cartella, poi `node probe.mjs` |

## Risultati, 12 novembre 2026

| Requisito | LikeC4 | React Flow + ELK |
| --- | --- | --- |
| Appartenenze multiple senza proprietario unico | No: il genitore viene dal nome qualificato, perse 2 appartenenze su 2 (`shared/money.ts` in `server`, `server/payments.ts` in `payment`); il file condiviso compare una volta | Sì: un'occorrenza per gruppo, il file condiviso compare in `web` e in `server` |
| Stati distinti | Come etichette: `stale_body` leggibile, ma provenienza, stato e freschezza finiscono in un unico insieme di tag | Campi distinti nei dati del nodo: `confirmed`, `incomplete`, `inferred`, `fresh`, `stale_body`, `uncovered` |
| Gerarchia espandibile | Sì, per nome qualificato e viste calcolate | Sì: nodi composti di ELK (`INCLUDE_CHILDREN`); nella preview, ingresso nel componente e ritorno |
| Flussi | Relazioni del modello: un passo verso il file condiviso arriva a una sola delle sue posizioni | Due flussi evidenziati, su 9 e 4 occorrenze |
| Tipi di nodo | Metadati per elemento | Dieci tipi, icona per tipo e marca interno o esterno nei dati del nodo |
| Focus e ripristino dei filtri | Viste statiche del modello | Già nella preview: selezione, viste per funzionalità e cicli, ritorno al sistema |
| Tempo | Modello calcolato in 30 ms | Layout ELK in 227 ms, primo calcolo |

## Verdetto

**React Flow + ELK.** LikeC4 non rappresenta un file in due gruppi senza duplicarlo nel modello, con ogni relazione da duplicare per ogni copia: l'adattamento è più complesso, non più semplice. Con React Flow le occorrenze multiple sono una scelta della proiezione, che Daodan controlla.

## Prestazioni del viewer, prima misura

Passo 2 del Task 7 del piano. Obiettivi da misurare, non promessi: fino a 300 nodi visibili, layout più primo disegno entro 2 s; p95 della selezione entro 100 ms su 20 interazioni. 1.000 nodi è stress diagnostico.

### Parametri

| Parametro | Valore |
| --- | --- |
| Export | sintetici, da `scale.py 100 300 1000`: dell'80% dei nodi visibili ogni componente ha una cartella di quattro file con tre simboli; il 10% sono servizi esterni e il 10% store, con un flusso per store |
| Vista misurata | quella all'apertura: Logica, alla radice |
| Strumento | `measure.js` con lo strumento `browser_run_code_unsafe` di Playwright MCP, sull'indirizzo di `visual.py serve` |
| Browser | Chrome 157.0.8103.51 headless, finestra 1440 × 900 |
| Macchina | Intel Core Ultra 7 155H, 16 core e 22 thread, 31 GB, Windows 11 |
| Versioni | `@xyflow/react` 12.12.1, `elkjs` 0.12.1, React 19.3.1, viewer al commit `156607044` |
| Cosa si misura | layout nel worker, dalla richiesta alla risposta; dal caricamento al grafo disegnato (tutti i nodi nel DOM, poi due frame); 20 selezioni distribuite sui nodi, dal clic al frame dopo l'aggiornamento della scheda; heap JavaScript della pagina dopo una raccolta, senza quello del worker; nodi del DOM |

### Risultati, 12 novembre 2026

Una esecuzione per dimensione.

| Nodi visibili | Archi visibili | Entità e relazioni dell'export | Layout, primo e ripetuto | Grafo disegnato | Selezione p50, p95, massimo | Heap | Nodi del DOM |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 100 | 241 | 1.460 e 1.989 | 1.380 e 1.361 ms | 1.748 ms | 120, 265, 407 ms | 10,1 MB | 5.263 |
| 300 | 721 | 4.380 e 5.946 | 3.969 e 4.948 ms | 4.643 ms | 290, 378, 388 ms | 21,6 MB | 15.403 |
| 1.000 | 2.413 | 14.600 e 19.816 | oltre il budget di 5.000 ms | nessuno: «Impossibile disporre il grafo» | non misurata | non misurato | non misurato |

- **Nessuno dei due obiettivi è raggiunto.** A 300 nodi il grafo arriva in 4,6 s contro 2 s. La selezione supera 100 ms già a 100 nodi.
- Il layout ripetuto sullo stesso grafo costa quanto il primo: il tempo è di ELK, non del caricamento del worker.
- Con la finestra visibile, a 100 nodi: layout 934 e 1.169 ms, grafo disegnato in 1.165 e 1.492 ms, selezione p50 70 e 91 ms, p95 116 e 144 ms (due esecuzioni). Una finestra nascosta o coperta riduce i frame a circa uno al secondo e falsa ogni tempo: per questo `measure.js` apre un browser headless e si rifiuta sotto 30 frame al secondo.
- Cause non verificate con un profilo: a ogni selezione il viewer ricalcola la proiezione e ricrea gli oggetti di tutti i nodi e di tutti gli archi, che React Flow ridisegna.
- Non misurato: un run reale.
- La [mappa del sistema](../../docs/specs/2026-11-18-flussi-e-mappa-del-sistema.md), una proposta, mostra nodi con nome e non simboli: un grafo avrebbe una decina di nodi. Conviene decidere su quella prima di ottimizzare questo viewer per centinaia di nodi.
- Dal porting a Sigrid (novembre 2026) la tela disegna solo i nodi nella vista: `measure.js` legge la pagina nuova e distingue i nodi della vista (`nodes`) da quelli nel DOM (`drawn`). La misura non è ancora rifatta.

## Vista dal servizio

Passo `T2.C.12` di [`docs/plans/refactoring.md`](../../docs/plans/refactoring.md): quanto costa `app_view.view`, la vista che l'App chiede a `/api/app/graph`, con un archivio grande e 300 nodi nel primo grafo. Obiettivo da misurare, non promesso.

### Parametri

| Parametro | Valore |
| --- | --- |
| Involucro | `scale.envelope(334, files=73, wide=432)` (`view_scale.py`): 267 componenti con 73 file di tre simboli, il primo con 432 file (più di un blocco, `BLOCK = 300`), 33 servizi esterni, 34 store con un flusso ciascuno; 80.001 entità, 104.262 relazioni, 38,6 MB di JSON, costruito in 0,5 s |
| Casi | primo grafo; un gruppo aperto (`component:c0001`); il gruppo largo aperto (`component:c0000`: 300 file e «altri 132»); il blocco seguente (`more:component:c0000#1`); filtro `logico` in `hide` e in `highlight` |
| Cosa si misura | tempo di `app_view.view` sull'involucro già in memoria (mediana e massimo di 5 chiamate); peso: byte del JSON che il servizio manda (compatto, non ASCII-escaped); nodi, attenuati, archi |
| Macchina | Modal, 2 core e 4 GB (`modal_view_scale.py`), Python 3.13 |
| Codice | `develop` `5b8edc3` con gli script di questo passo |
| Comando | `modal run benchmarks/codebase-explorer/modal_view_scale.py`; il test del calcolo è `tests/test_benchmark_view_scale.py` |

### Risultati, 28 novembre 2026

Due esecuzioni (`ap-pxLM0Tuqaupm0TPq2f0rNw`, `ap-7JQvqQwXyRFEaOOgiUskyp`); i tempi sono le mediane delle due, il massimo il peggiore.

| Caso | Nodi (attenuati) | Archi | Mediana | Massimo | Peso |
| --- | --- | --- | --- | --- | --- |
| Primo grafo | 300 | 3.643 | 301 e 263 ms | 524 ms | 1,31 MB |
| Gruppo aperto, 73 file | 372 | 3.718 | 304 e 261 ms | 617 ms | 1,35 MB |
| Gruppo largo aperto: 300 file e «altri 132» | 600 | 3.997 | 298 e 256 ms | 477 ms | 1,50 MB |
| Blocco «altri N» aperto | 731 | 4.134 | 293 e 262 ms | 496 ms | 1,57 MB |
| Filtro `logico`, `hide` | 33 | 0 | 299 e 343 ms | 707 ms | 8,5 kB |
| Filtro `logico`, `highlight` | 300 (267) | 3.643 | 306 e 364 ms | 482 ms | 1,32 MB |

- Il tempo non dipende dalla vista: ogni caso costa circa 0,3 s, cioè una passata sulle 80.001 entità e 104.262 relazioni dell'involucro. Aprire, filtrare o chiedere un blocco non aggiunge tempo misurabile.
- Il peso segue gli archi, non i nodi: 3.643 frecce fra 300 nodi fanno 1,3 MB, circa 360 byte per freccia; con `hide` restano 33 nodi e 8,5 kB. Non scomposto per campo (conteggi, punti citati, `relations`).
- Il blocco fa il suo lavoro: il gruppo di 432 file si apre su 300 e «altri 132», e aprire il blocco li dà tutti, senza figli persi (il test).
- Non misurato: il servizio HTTP (`app.App`, la sua cache delle viste), la lettura di `visual.json` dal disco e un run reale.

## Pagina con 80.000 nodi in archivio

Passo `T2.D.11` di [`docs/plans/refactoring.md`](../../docs/plans/refactoring.md): misura separata di preparazione della vista sul server HTTP (`/api/view`), disposizione e frecce nel worker ELK, primo disegno usabile della tela Sigrid (`GraphCanvas`) e latenza di selezione (mediana, p95 e massimo su 20 selezioni), partendo dall'apertura sul posto e a parità di involucro (`80.001` entità, `300` nodi nel primo grafo).

### Parametri

| Parametro | Valore |
| --- | --- |
| Involucro | `scale.envelope(334, files=73, wide=432)` (`tests/fixtures/benchmarks/codebase-explorer/view_scale.py`): `80.001` entità, `104.262` relazioni, `34` flussi, `38,6 MB` JSON (`541`–`609` ms di generazione; primo caricamento JSON in memoria `756`–`862` ms) |
| Server | `visual.make_server` con `visual.export_routes` e `visual.mark_files` sulle pagine committate (`daodan/assets/viewer` al commit `f62a1f31e`) |
| Browser | Chromium Headless `156.0.8078.4` (`playwright-core@1.64.1`), finestra `1440 × 900`, `62 fps` |
| Renderer e versioni | `@acaprino/sigrid` `1.0.0`, `@acaprino/imago` `1.0.0`, `elkjs` `0.12.1`, React `19.3.1` (`viewer/package.json`) |
| Macchina | Modal, `2` core e `4 GB` (`modal_page_scale.py`), Python `3.13.3` |
| Casi | i 7 casi del passo (`primo grafo`, `gruppo aperto` `component:c0001`, `gruppo a blocchi` `component:c0000` 300 file + «altri 132», `blocco «altri N»` `more:component:c0000#1`, `filtro hide` `["logico"]`, `filtro highlight` `["logico"]`, `vista compatta`) più `filtro hide (compatta)` |
| Cosa si misura | vista server (`/api/view` lato server e lato HTTP con peso in byte); disposizione nel worker ELK (budget `5.000 ms` di `viewer/src/layoutClient.ts`); primo disegno usabile (da inizio navigazione o clic su «Apri …» a nodi disegnati e contatore stabile per 2 frame); 20 selezioni distribuite sui nodi visibili fino al titolo aggiornato in `Dettaglio`; heap JS dopo GC CDP e nodi del DOM |
| Comando | `modal run benchmarks/codebase-explorer/modal_page_scale.py --out benchmarks/codebase-explorer/results/page-scale.json` (Driver verificato in `tests/test_benchmark_modal_drivers_parse.py` + `tests/test_benchmark_view_scale.py`: `9 passed` in `ap-qEqK79lRh0Lr8ZYUloTMKK`) |

### Risultati, 2 dicembre 2026

Due esecuzioni sullo stesso driver (`ap-QFkYJDP4cLlU3rXqp3dijm` prima del bump Sigrid e `ap-lqlr4h7SonRCd8tJHABn01` sulle pagine committate `f62a1f31e`, `results/page-scale.json`, `0` errori di pagina in tutti i casi).

| Caso | Nodi (attenuati) / disegnati | Archi | Vista server / HTTP (peso) | Worker ELK | Primo disegno usabile | Selezione p50, p95, max (20) | Heap / DOM |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `primo grafo` | `300` (0) / `0` | `3.643` | `369–605` ms / `955–1.073` ms (`1,36 MB`) | oltre budget `5.000 ms` (`terminated`) | nessun grafo: «Impossibile disporre il grafo» | non misurata | `12,4–12,6 MB` / `5.454` |
| `gruppo aperto` (`component:c0001`) | `372` (0) / `0` | `3.718` | `383–483` ms / `742–798` ms (`1,40 MB`) | oltre budget `5.000 ms` (`terminated`) | nessun grafo: «Impossibile disporre il grafo» | non misurata | `16,5–16,7 MB` / `6.473` |
| `gruppo a blocchi` (`component:c0000`) | `600` (0) / `0` | `3.997` | `387–452` ms / `872–929` ms (`1,55 MB`) | oltre budget `5.000 ms` (`terminated`) | nessun grafo: «Impossibile disporre il grafo» | non misurata | `19,4–19,8 MB` / `9.665` |
| `blocco «altri N»` (`more:component:c0000#1`) | `731` (0) / `0` | `4.134` | `668–981` ms / `1.201–1.417` ms (`1,63 MB`) | oltre budget `5.000 ms` (`terminated`) | nessun grafo: «Impossibile disporre il grafo» | non misurata | `23,8–24,2 MB` / `11.519` |
| `filtro hide` (`logico`) | `33` (0) / `24` | `0` | `347–410` ms / `412–458` ms (`9,4 kB`) | `356–384` ms (`ok`) | `1.292–1.304` ms | `33`, `48–53`, `56–58` ms | `10,5 MB` / `1.633` |
| `filtro highlight` (`logico`) | `300` (`267`) / `0` | `3.643` | `327–406` ms / `795–899` ms (`1,36 MB`) | oltre budget `5.000 ms` (`terminated`) | nessun grafo: «Impossibile disporre il grafo» | non misurata | `12,4–12,6 MB` / `5.454` |
| `vista compatta` | `300` (0) / `0` | `3.643` | `351–366` ms / `816–823` ms (`1,36 MB`) | oltre budget `5.000 ms` (`terminated`) | nessun grafo: «Impossibile disporre il grafo» | non misurata | `12,4–12,6 MB` / `5.454` |
| `filtro hide (compatta)` | `33` (0) / `27` | `0` | `362–372` ms / `399–432` ms (`9,4 kB`) | `374–394` ms (`ok`) | `1.169–1.251` ms | `33–34`, `45–50`, `57–61` ms | `10,4–10,5 MB` / `1.576` |

- **Il collo di bottiglia è ELK su grafi densi, non il servizio né Sigrid:** `/api/view` risponde in `0,33`–`0,98` s sul server su `80.001` entità e la barra laterale resta reattiva (permette di aprire `component:c0001`, `component:c0000` e il blocco `altri 132` anche quando il worker scade).
- **Dove ELK chiude entro il budget (`filtro hide`, `33` nodi, `0` archi), gli obiettivi di pagina sono rispettati:** primo disegno usabile in `1,17`–`1,30` s (entro `2` s), selezione `p50` `33–34` ms, `p95` `45–53` ms e massimo `56–61` ms (sotto `100` ms, contro `290`/`378` ms della misura del 12 novembre), grazie alla virtualizzazione della tela (`24` nodi estesi o `27` compatti nel DOM su `33`), heap `10,4`–`10,5` MB e ~`1.600` nodi DOM.
- **Sui `6` casi densi (`300`–`731` nodi e `3.643`–`4.134` archi), ELK `layered` supera i `5.000 ms` su `2` vCPU** sia in vista estesa sia in vista compatta (`vista compatta` dimezza il box a `144 × 32`, ma il costo di ELK segue il numero di archi e nodi). La pagina termina il worker allo scadere del timeout e mostra lo stato recuperabile `Impossibile disporre il grafo` («Riprova», «Chiudi i gruppi aperti») senza errori JS non gestiti; anche per il blocco «altri 132» l'app resta utilizzabile dalla barra laterale (`731` nodi visibili, nessun blocco perso).
- **Non misurato:** un run reale (qui `3.643` archi densi fra `300` nodi sintetici), e il tempo oltre `5.000 ms` di ELK senza timeout.
