# Piano verso il prodotto minimo

[Roadmap](../../roadmap.md) · [Schede delle attività](piano.md) · [Registro](ciclo/registro.json) · [Backlog](../../backlog.md)

**Il prodotto minimo è uscito con [v0.1.0](https://github.com/acaprino/daodan/releases/tag/v0.1.0).**
Le 63 attività principali di W0–W5 sono chiuse. La [corsa di rilascio](https://github.com/acaprino/daodan/actions/runs/51794072977)
del 25 dicembre 2026 ha pubblicato i pacchetti. Il 26 dicembre la verifica dello zip Windows
ha chiuso D28.5 e W5.

## Dove riprendere

Per il lavoro in corso segui la [roadmap](../../roadmap.md). Per una scheda del piano consulta
[stato, prove e dipendenze](ciclo/registro.json) prima di applicare le istruzioni scritte a dicembre.
Le [prove reali](../../development.md#real-proofs) partono su richiesta in GitHub Actions.
I comandi storici per Modal restano [sospesi](../../backlog.md#8-prove-che-aspettano-la-conversione-da-modal).

Il piano conta **114 attività principali** e sette sottoattività di D03.2. Delle 51 attività successive
al rilascio, al giro 124 del 27 dicembre sei erano chiuse in W7, una sospesa in W10 e 44 restavano da completare.

| Area | Punto di ripresa |
| --- | --- |
| W6 · Review | D17.1 attende la valutazione della prova indipendente dopo la [PR 138](https://github.com/acaprino/daodan/pull/138). D17.2 deve produrre i rapporti per D17.3. |
| [W7 · Modello](piano.md#w7--funzioni-con-il-modello) | D20.4 distingue i flussi con e senza salvataggio. D21.2 misura gli errori che arrivano al modello. D22.2 separa i gesti fermati da quelli senza ricevuta. D22.3 dipende dal confronto di D22.2. |
| [W10 · Mappa del flusso](piano.md#w10--metagrafo-e-mappa-del-flusso) | Il 25 dicembre il proprietario ha scelto una vista di sola lettura con una foto per schermata. D29.4 è sospesa. Il 2 gennaio 2027 ha chiesto a D31.1 una scala di livelli che parte da un'introduzione per chi non legge codice. |

Aggiorna la scheda e il registro a ogni avanzamento, anche fuori dal [ciclo di lavoro](ciclo/README.md).
Conserva data, prove, eventuale pull request e lavoro residuo. Il proprietario sceglie l’ordine delle fasi.
Le durate sono stime.

## Prove del rilascio

**Esempio.** Il server del negozio può restituire una pagina HTTP e fermarsi prima che il browser
riesca a usarla. Il [rapporto degli avvii](../../../benchmarks/minimum-product/pilot.md#the-recovered-start)
distingue la risposta del server da un avvio verificato. La chiusura di W3 riguarda gli esiti
e le cause documentate secondo DR-D24.

| Domanda | Dove leggere la misura |
| --- | --- |
| Qual era la base? | [Collaudo W0](../../../benchmarks/minimum-product/w0.md) · [Soglie e misure W1](../../../benchmarks/minimum-product/README.md#decision-rule) |
| Che cosa riconoscono gli strumenti? | [Copertura dello stack](../../../benchmarks/stack-coverage/) · [Moduli tecnici](../../../benchmarks/module-discovery/w2/README.md) · [Chiamate e ingressi](../../../benchmarks/minimum-product/w2.md) |
| Quali obiettivi hanno raggiunto i cinque progetti? | [21 obiettivi del pilota](../../../benchmarks/minimum-product/pilot.md#d079--classification-of-the-21-pilot-targets-and-candidate-run-profile) · [Prove separate](../../../benchmarks/module-runtime/README.md) · [Tre confronti con Janura](../../../benchmarks/minimum-product/pilot.md#d193-on-23-december-2026) |
| Quali flussi sono stati verificati? | [Venti chiamate](../../../benchmarks/minimum-product/w4-calls.md) · [Flussi web](../../../benchmarks/minimum-product/web-flows.md) · [Confronto con due mappe di riferimento](../../../benchmarks/blind-discovery/README.md#two-references-on-one-day) |
| Come è stata chiusa la candidata? | [Valori nei canali protetti](../../../benchmarks/minimum-product/README.md#d164--values-given-in-the-conversation-across-the-protected-channels) · [D28.6](../../../benchmarks/minimum-product/README.md#d286--single-candidate-measurement-at-fa44b825f-24-december-2026) · [Verifiche mirate DR-D28](../../../benchmarks/minimum-product/README.md#dr-d28-targeted-recheck-at-b01b7dc80-25-december-2026) |

## Fonti e decisioni

La base del 20 dicembre è `4bb14d02`. Le schede includono le voci originali del foglio
`Daodan-Jira.xlsx`. [Ethel](ethel/LEGGIMI.md) conserva il carico iniziale di 140 voci.
Il ciclo ordinario lo lascia disattivato.

La [deep review del 13 dicembre](fonti/rapporto-deep-review-daodan.md) ha prodotto DR-D1–DR-D23.
La [revisione del 24 dicembre](piano.md#15-revisione-del-24-dicembre-2026) ha aggiunto DR-D24–DR-D30
e quattro attività. Le [30 decisioni](piano.md#2-decisioni-tue) risultavano tutte prese il 25 dicembre.
La [review di W10](fonti/review-w10-2026-12-24.md) riguarda le otto schede del metagrafo e della mappa del flusso.

La [cronologia fino al giro 124](https://github.com/acaprino/daodan/blob/12803650b0a097b3841eb80aa9b782b3c1fca66b/docs/plans/prodotto-minimo/README.md)
documenta anche i risultati intermedi, superati dalle misure successive.
