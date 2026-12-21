# Piano verso il prodotto minimo

[Roadmap](../../roadmap.md) · [Piano di refactoring](../refactoring.md) · [Backlog differito](../../backlog.md)

**Riprendi da [ciclo/registro.json](ciclo/registro.json).** Il registro tiene traccia dell’avanzamento delle
110 attività, delle 7 sotto-attività e delle 23 decisioni. Per ogni avanzamento, anche fuori dal ciclo, aggiorna
la voce con stato, data, prove, eventuale PR e ciò che manca. Riporta l’esito nella scheda del piano.
Le dipendenze in `dopo` e `decisioni` determinano che cosa può partire.

**20 dicembre 2026 · `develop` a `86f28abe0`.** D03.2a è in corso. Per riprenderla subito usa `solo: ["D03.2a"]`.
D04.2 ([#137](https://github.com/acaprino/daodan/pull/137)) e D17.1 ([#138](https://github.com/acaprino/daodan/pull/138))
sono in revisione. Dopo D17.1 tocca a D17.2 produrre i rapporti necessari a D17.3 e D17.4.

**W0 e W1 · 21 dicembre 2026.** La pre-release resta in attesa su indicazione del proprietario.
Nella [PR #140 di W1](https://github.com/acaprino/daodan/pull/140) sono pronte 11 consegne su 12, compresi i [rilievi della revisione](../../../benchmarks/minimum-product/findings.md).
D09.1 attende Verify su `develop`. La CI della PR ha riprodotto i tre falsi positivi sulle fonti private.
L’inventario e la lettura corrispondono alle attese. Mancano tre eventi di Linkding.
La [scheda W1](../../../benchmarks/minimum-product/README.md) riporta i risultati e il comando per le
20 chiamate e gli 8 ingressi che richiedono Kiri. La corsa a pagamento resta da autorizzare. I progressi di D03.2a sono nel ramo della [PR #139](https://github.com/acaprino/daodan/pull/139).

Il piano parte da `4bb14d02`. Le prime 60 attività portano al prodotto minimo sulle tecnologie già supportate
(W0–W5), le altre 50 vengono dopo (W6–W11).

| File | Che cosa contiene |
| --- | --- |
| [piano.md](piano.md) | Sequenza da 1 a 110, wave con il loro cancello, attività per area, una scheda per attività con contesto, dipendenze, prompt e criteri, le decisioni aperte del proprietario |
| [stato-2026-12-20.md](stato-2026-12-20.md) | Stato per modulo e cifre controllate la mattina del 20 dicembre, prima del piano |
| [ciclo/registro.json](ciclo/registro.json) | Stato corrente, dipendenze, criteri, prove, decisioni e storia dei giri |
| [ethel/](ethel/) | Archivio del carico iniziale delle 140 voci. Il ciclo ordinario lascia Ethel disattivato |
| [fonti/rapporto-deep-review-daodan.md](fonti/rapporto-deep-review-daodan.md) | Rapporto della deep review del 13 dicembre: rilievi F1–F18, interventi I0–I12 e decisioni D1–D23, che il piano cita come DR-D |
| [ciclo/README.md](ciclo/README.md) | Il ciclo di lavoro a più agenti che esegue il piano: registro delle attività, script del giro, un contratto per ruolo, come si lancia |

## Che cosa non è qui

- L’audit statico di D03.1, la matrice e lo script per rigenerarla sono in [benchmarks/stack-coverage](../../../benchmarks/stack-coverage/).
- Il foglio `Daodan-Jira.xlsx`. Ogni scheda del piano riporta in fondo la sua scheda originale.

## Limiti

- È una proposta: l'ordine delle wave, le 22 decisioni aperte e le cinque domande di D04.8 sono del proprietario.
- Le 23 attività aggiunte il 20 dicembre (sicurezza, esploratori UI e intake degli strumenti, metagrafo e mappa del
  flusso, guida finale, analisi white-hat) hanno lavoro e criteri proposti, senza una specifica. D04.7 e D04.8 sono proposte nate dalla misura del
  passo 4 in `benchmarks/module-discovery/`.
- Le durate delle wave sono stime.
- Il ciclo di lavoro è provato con agenti finti e con un giro a secco: nessun giro vero ha ancora eseguito
  un'attività.
