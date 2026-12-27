# Tecnologie dei moduli · Resoconto del 27 dicembre 2026

[Specifica proposta](../../docs/specs/proposed/stack-review-indice.md) · [Protocollo e comandi](README.md#which-technology-questions-does-the-evidence-support) · [Acquisizione in Kiri su Windows](https://github.com/acaprino/daodan/actions/runs/52172473658)

**Partire dal collegamento fra dichiarazione e uso del pacchetto.** Nei due progetti con
indice completo, questo incrocio ha individuato da solo 24 omissioni verificate che le
domande attuali lasciavano fuori. Rimangono da stabilire il ruolo del pacchetto e la
sua identità nel registro delle tecnologie.

**Esempio.** In Healthchecks, `requirements-dev.txt:4` dichiara `minio`.
L’indice Python lo collega a `hc/api/management/commands/pruneobjects.py`.
Il nome del manifesto suggerisce sviluppo. Per stabilire il ruolo serve sapere da dove
si avvia quel comando. Il riferimento statico da solo non prova un contatto con un servizio.

## 1. Quali omissioni arrivano alla domanda?

Il [conteggio sui dati salvati](https://github.com/acaprino/daodan/actions/runs/52172473658/job/161330589709)
abbina 577 moduli di 254 progetti alle mappe di riferimento. Delle 3.595 associazioni
fra modulo e tecnologia del registro, ne mancano 638 in 148 progetti. I nomi candidati
sono stati generati prima di consultare le risposte attese.

| Da dove arrivano i candidati | Domande di omissione | Delle 638 omissioni, quante sono raggiungibili? |
|---|---:|---:|
| Domande attuali sui moduli abbinati | 461 | 0 |
| Tecnologie riconosciute nel progetto e assenti dal modulo | 18.210 | 200 |
| Semplici menzioni nel progetto | 438 | 7 |
| Unione senza duplicati | 18.648 | 207 |

Le ultime tre righe sono simulazioni senza invio al modello. Anche chiedendo tutto,
**431 omissioni resterebbero fuori**. Le altre 18.441 ipotesi dell’unione non sono
confermate dal riferimento. Un candidato senza conferma non è automaticamente falso.
Tra le 461 domande attuali, 460 non nominano un ID del registro.

## 2. Cosa aggiunge l’indice?

Il secondo campione ha [etichette proprie](../stack-review/cases.json) anche per pacchetti
senza ID. I risultati di questa sezione **non si sottraggono alle 638 omissioni**.
Le revisioni dei sei progetti sono quelle del corpus. La raccolta usa Daodan `fe8f5dfcc`,
senza modello fino al passo 5.

- **A** usa le domande attuali di `stack_review`.
- **B** mantiene testo, schema e budget. Per un candidato non assegnato con una sola
  fonte aggiunge il primo riferimento indicizzato in un altro file dello stesso modulo,
  in ordine di percorso. Esclude gli alias ambigui e ripete la selezione delle domande.

| Progetto | Indice | Domande A | Domande B | Aggiunte | Uscite dalla selezione |
|---|---|---:|---:|---:|---:|
| Alacritty | Completo | 12 | 46 | 34 | 0 |
| Healthchecks | Completo | 11 | 22 | 11 | 0 |
| NormCap | Parziale | 13 | 19 | 6 | 0 |
| Paperless-ngx | Parziale | 24 | 33 | 9 | 0 |
| Actual | Parziale | 72 | 150 | 79 | 1 |
| Atuin | Parziale | 132 | 248 | 118 | 2 |
| **Totale** | **2 completi su 6** | **264** | **518** | **257** | **3** |

Le 257 nuove domande riguardano pacchetti identificati da ecosistema e nome. Nessuna
porta già l’ID di registro. Dal confronto per modulo, candidato e tipo di domanda
risultano tre esclusioni per limiti di spazio, `github-actions:actions/upload-artifact`
su Actual e `crates:toml` e `crates:url` su Atuin.
L’indice di Actual ha una lacuna su Java. Negli altri tre progetti con indice parziale
la copertura Python è incompleta. Le prove positive restano utili per la diagnosi.

Sui due indici completi, 24 delle 45 proposte aggiuntive risolvono un’omissione etichettata.
Le altre 21 non hanno etichetta. Nessuna aggiunta falsa sui controlli disponibili.
Per 23 delle 24 correzioni anche il riferimento valutato indica solo un componente.
Per una il riferimento associa il pacchetto a una tecnologia. Questa corrispondenza
è nota al valutatore e non basta ad attribuire al modello la scoperta di un ID.

## 3. Che cosa aggiunge Janura?

Tre coppie previste per progetto, solo sui moduli per i quali cambia la richiesta.
I numeri indicano correzioni sostenute dalle etichette, per ripetizione completata.
La colonna dell’incrocio misura che cosa si ottiene prendendo direttamente le nuove
proposte di omissione, senza IA. Non assegna un ruolo.

| Progetto | Errori etichettati | Solo incrocio | Janura A | Janura B | Contestazioni errate di B |
|---|---:|---:|---|---|---|
| [Alacritty](https://github.com/acaprino/daodan/actions/runs/52173340156) | 29 | 16 | 0, 0, 0 | 16, 16, 15 | 1, 0, 1 |
| [Healthchecks](https://github.com/acaprino/daodan/actions/runs/52175125816) | 31 | 8 | 0 | 8 | 0 |
| [NormCap, parziale](https://github.com/acaprino/daodan/actions/runs/52175073414) | 13 | 6 | 0, 0 | 6, 6 | 0, 0 |
| [Paperless-ngx, parziale](https://github.com/acaprino/daodan/actions/runs/52175993971) | 21 | 0 verificabili | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |

**Alacritty** è l’unico confronto con indice completo e tre ripetizioni, con impostazioni
predefinite, revisione `a5ae22a23`. Ogni variante ha interrogato il modello su quattro
moduli per ripetizione. B ha classificato correttamente
il ruolo in 20/21, 16/18 e 14/17 risposte valutabili. In due ripetizioni ha anche
contestato un’assegnazione corretta. Non supera la regola di assenza di nuovi falsi.

**Healthchecks e NormCap** hanno dato risposte utilizzabili a ragionamento ridotto
(`low`, revisione `b92556a1f`) dopo i [tentativi iniziali](README.md#which-technology-questions-does-the-evidence-support).
Su Healthchecks, B ha dato 5 ruoli corretti su 9 valutabili. Nella seconda coppia è
scaduto il tempo di 300 secondi. Su NormCap, B ha dato 7/16 e 9/12 ruoli corretti.
Nella terza coppia il modello ha esaurito il limite di uscita prima di rispondere.
Questi confronti incompleti non soddisfano la regola delle tre ripetizioni.

**Paperless-ngx** ha completato tre coppie con `low`. Tutti e nove i candidati nuovi
sono privi di etichetta. Lo zero indica l’assenza di recuperi verificabili.
Per Actual e Atuin la misura si ferma alle domande, senza ulteriori corse sul modello.

| Progetto | Token d’ingresso A → B | Secondi A → B |
|---|---:|---:|
| Alacritty | 3.179 → 7.395 | 254 → 470 |
| Healthchecks | 1.866 → 3.079 | 144 → 254 |
| NormCap | 1.687 → 2.443 | 95 → 157 |
| Paperless-ngx | 1.971 → 3.061 | 133 → 146 |

Valori per ripetizione, mediana delle sole coppie completate. I tempi includono tutte le
chiamate sui moduli cambiati. Le corse si sono sovrapposte, quindi i tempi sono indicativi.
Il gateway non ha fornito un costo fatturato.

## 4. Decisione di progetto

1. **Costruire prima le prove.** Far risalire ogni domanda a un modulo, una dichiarazione
   e un file d’uso. Non estendere a tutti i moduli i nomi trovati nel repository.
2. **Separare pacchetto, tecnologia e ruolo.** Mantenere visibile un pacchetto senza
   identificazione certa. Per il ruolo, aggiungere al contesto il collegamento al comando,
   al test o al punto d’ingresso. Chiedere al modello di citare le prove e ammettere
   una risposta indeterminata.
3. **Misurare l’apporto specifico del modello.** Confrontare anche il solo incrocio.
   Verificare le attribuzioni sbagliate e i ruoli su casi comparabili. Il benchmark
   mostra il vantaggio di porre domande pertinenti. Non dimostra ancora un guadagno
   dell’IA rispetto al solo incrocio sulle omissioni né una formula ottimale per il ruolo.

La revisione automatica resta disattivata nel prodotto. I cambiamenti riguardano
il benchmark e la [specifica proposta](../../docs/specs/proposed/stack-review-indice.md).
