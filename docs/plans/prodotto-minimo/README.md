# Piano verso il prodotto minimo

[Roadmap](../../roadmap.md) · [Piano di refactoring](../refactoring.md) · [Backlog differito](../../backlog.md)

**Stato · Proposto il 20 dicembre 2026**, su `develop` al commit `4bb14d02`. Il piano ordina 110 attività in
dodici wave: 60 portano al prodotto minimo sulle tecnologie che Daodan supporta già (W0–W5), 50 vengono dopo
(W6–W11). La prossima attività da lanciare a mano è D03.2a, che hai scelto tu; il ciclo, senza altre indicazioni, parte da W0 e W1 (primo lotto D18.1, D28.1, D01.1) ed esegue D03.2a, che è in W2, solo se la nomini in `solo`.

| File | Che cosa contiene |
| --- | --- |
| [piano.md](piano.md) | Sequenza da 1 a 110, wave con il loro cancello, attività per area, una scheda per attività con contesto, dipendenze, prompt e criteri, le decisioni aperte del proprietario |
| [stato-2026-12-20.md](stato-2026-12-20.md) | Stato per modulo e cifre controllate la mattina del 20 dicembre, prima del piano |
| [ethel/ethel-load.json](ethel/ethel-load.json) | Le stesse attività come 140 voci da caricare in Ethel, con etichette, passi, allegati e note |
| [ethel/LEGGIMI.md](ethel/LEGGIMI.md) | Come si carica il file in Ethel e che cosa diventa ogni campo |
| [fonti/rapporto-deep-review-daodan.md](fonti/rapporto-deep-review-daodan.md) | Rapporto della deep review del 13 dicembre: rilievi F1–F18, interventi I0–I12 e decisioni D1–D23, che il piano cita come DR-D |
| [ciclo/README.md](ciclo/README.md) | Il ciclo di lavoro a più agenti che esegue il piano: registro delle attività, script del giro, un contratto per ruolo, come si lancia |

## Che cosa non è qui

- `matrix.json`, l'audit statico di D03.1, e lo script che lo produce. Il piano chiede di portarli su `develop`
  come benchmark che si riesegue, con l'attività che chiude D03.1.
- Il foglio `Daodan-Jira.xlsx`. Ogni scheda del piano riporta in fondo la sua scheda originale.

## Limiti

- È una proposta: l'ordine delle wave, le 22 decisioni aperte e le cinque domande di D04.8 sono del proprietario.
- Le 23 attività aggiunte il 20 dicembre (sicurezza, esploratori UI e intake degli strumenti, metagrafo e mappa del
  flusso, guida finale, analisi white-hat) hanno lavoro e criteri proposti, senza una specifica. D04.7 e D04.8 sono proposte nate dalla misura del
  passo 4 in `benchmarks/module-discovery/`.
- Dei prompt è stato eseguito solo quello di D03.1. Le durate delle wave sono stime.
- Nessuna voce è ancora caricata in Ethel.
- Il ciclo di lavoro è provato con agenti finti e con un giro a secco: nessun giro vero ha ancora eseguito
  un'attività.
