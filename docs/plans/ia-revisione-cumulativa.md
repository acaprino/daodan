# Migliorare le quattro richieste IA del passo 4

[Roadmap](../roadmap.md#ia-nei-nove-passi) · [Misure](../../benchmarks/step4-value/README.md) · [Linea di zero](../../benchmarks/step4-baseline/README.md) · [Specifica proposta](../specs/proposed/ia-revisione-cumulativa.md)

**Obiettivo del 28 dicembre 2026.** Riconoscere interfacce, moduli eseguibili, tecnologie per modulo e servizi
contattati. Per ogni richiesta misurare quali fatti verificabili aggiunge rispetto agli strumenti, quali perde,
con quale stabilità e a quale costo. Le quattro integrazioni restano. Cambiano le prove offerte e la domanda.

**Esempio.** Il negozio dichiara una libreria di pagamenti. Solo i test la importano.
Daodan deve distinguere la presenza del pacchetto dal suo uso in produzione. Per attribuire
una chiamata al servizio pagamenti serve anche il legame tra la funzione e la destinazione.

## Che cosa è già fatto in `develop`

| Richiesta | Evidenza | Cosa resta |
| --- | --- | --- |
| `daodan.ui` | [Con i dati del container](../../benchmarks/step4-value/README.md#in-the-container) le interfacce corrette passano da 8 a 33–35 su 40. | Confrontare una variante sugli esempi di libreria, contando interfacce vere e spurie. |
| `runnable` | Con gli stessi dati il tipo è corretto nell’87–89% dei casi appaiati. | Conservare la selezione. Una classificazione incoerente lascia il modulo nel piano. |
| `stack_review` | La [prima misura con gli indici](../../benchmarks/step4-value/resoconto-stack-2026-12-27.md) raggiunge 24 omissioni etichettate. | [Confrontare uso indicizzato e sorgente](#4-esperimenti-sulla-richiesta-e-chiusura). |
| `hosts` | Aggiungendo il valore della chiave selezionata a mano, host e tipo corretti passano da [0 a 7 casi su 7](../../benchmarks/service-hosts/README.md#what-does-the-configuration-value-add) nelle tre ripetizioni. | Scegliere le prove dal grafo e verificare le rotte interne. |

`hosts` e `stack_review` si chiedono con `daodan delegate`. Il rientro automatico dipende dalla misura
delle nuove richieste. [Compose](../../benchmarks/service-modules/README.md) ha già una domanda
separata sul modulo avviato da ogni servizio. Il [riesame dopo l’esecuzione](../../benchmarks/run-review/README.md)
è stato scartato.

## 4. Esperimenti sulla richiesta e chiusura

1. **Tecnologie.** Usare le [tre catture B/D](../../benchmarks/step4-value/README.md#does-the-source-of-a-use-show-the-role)
   di Healthchecks, NormCap e Alacritty. Confrontare tre volte su Janura il riferimento indicizzato
   (B) con la selezione che mostra anche il sorgente (D) e con la regola senza modello.
   Riportare sia tutte le domande sia quelle comuni. Separare l’indice parziale di NormCap.
   Per il confronto a prove fisse seguire la [specifica della richiesta](../specs/proposed/stack-review-indice.md).
2. **Indirizzi.** A domanda invariata confrontare le prove scelte automaticamente con quelle annotate.
   Distinguere la destinazione sbagliata, la prova mancante e la funzione sbagliata. Includere una rotta
   esposta dal progetto. I casi limite e la regola sono nel [piano I0](indirizzi-e-connessioni.md#i0--misurare-prima-di-implementare-la-scansione).
3. **Decisione.** Per ogni variante applicare la regola fissata prima della misura. Registrare revisione,
   data di Janura, risposte valide, guadagno netto, precisione, copertura, falsi, dispersione tra le prove,
   turni, token e latenza. Una risposta interrotta è una prova incompleta. A parità di qualità scegliere
   il costo minore. Integrare solo la variante verificata con test positivi, negativi ed esempio.
4. **Conferma.** Sulla stessa revisione confrontare strumenti soli, ciascuna richiesta separata e profilo
   completo. La [linea di zero](../../benchmarks/step4-baseline/README.md#result) distingue i 252 casi in
   Kiri dai due disponibili solo in modalità rapida. Le [prove reali](../development.md#real-proofs)
   partono su richiesta del proprietario.

## Incrementi in ordine di priorità

La [proposta di architettura](../adr/2026-12-27-call-models-on-complete-evidence-with-minimal-verifiable-context.md)
resta aperta. Gli incrementi seguenti descrivono possibili modifiche future. Le misure del passo 4
possono proseguire sull’architettura attuale.

### 1. Grafo completo e fatti dell’esecuzione

**Esempio.** Il browser trova una pagina vuota e nessun controllo. Prima di riclassificarla,
verificare che spariscano i tre falsi positivi di Robot Shop e restino le interfacce reali.

- Collegare dichiarazione e uso nello stesso modulo quando l’indice lo prova. Con indice assente o parziale
  l’assenza di riferimenti non dimostra l’assenza della tecnologia. Lasciare intatto `technologies.json` per il passo 9.
- Mostrare l’avvio osservato insieme alla classificazione. Escludere tentativi falliti, avvii di un’altra
  revisione e pagine di documentazione di un’altra radice.

### 2. Chiamate statiche al punto giusto (fine Passo 6)

La [specifica v0.6](../specs/proposed/ia-revisione-cumulativa.md) propone di usare gli indici e gli ingressi
a fine passo 6. Prima di spostare le chiamate, verificare che la classificazione avvenga una sola volta,
che il passo 7 riusi le risposte fresche e che la scoperta senza indice e la scansione rapida funzionino ancora.
Lo spostamento richiede una decisione sulla [collocazione attuale](../adr/2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md).

### 3. Contesto essenziale e algoritmi nei Passi 6–8

**Analisi funzionale rinviata.** Dopo il consolidamento dei passi 1–8 riprendere insieme
i [moduli semantici](../../benchmarks/semantic-modules/README.md) e le nuove prove sulla
[sintesi della mappa](../../benchmarks/map-synthesis/README.md). Ricontare la copertura dei moduli
e verificare i casi segnalati sul disegno della mappa prima di adottare una variante.
Il [passo 8 attuale](../architecture/steps/08-assemble-graph.md) continua ad assemblare il grafo.

Le ipotesi su selezione del contesto, percorsi fino alle scritture, raggruppamento dei flussi e ordine
delle schede restano nella [specifica, §4.1](../specs/proposed/ia-revisione-cumulativa.md#41-i-quattro-algoritmi-di-selezione-e-organizzazione-del-contesto).
Per il passo 7 resta da misurare il riuso delle ricette `ready` con revisione in caso di fallimento reale.

## Decisioni aperte del proprietario

- Durata del riuso dei risultati con un endpoint remoto privo di revisione stabile.
- Rilancio automatico dell’App in `App._follow` e collocazione delle richieste dopo le misure.

## Che cosa guardare in review

I selettori devono conservare fatti, lacune e contraddizioni. Le credenziali restano fuori dalle impronte
e dai messaggi. A IA spenta le risposte precedenti non decidono collegamenti o avvii.
Restano valide le regole fornite esplicitamente dalla persona.
