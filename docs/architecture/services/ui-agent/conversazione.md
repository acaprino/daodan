# 5 · La conversazione con la persona

[← Agente UI](README.md) · [Sessione](sessione.md) · [Piano UI, «Blocchi, login e input della persona»](../../../plans/esplorazione-ui-guidata-dall-ai.md#blocchi-login-e-input-della-persona)

**L’esplorazione è dinamica, quindi parla con la persona mentre va.** Nell’App la conversazione è una chat:
compaiono i passi, le schermate viste e le richieste dei dati che servono per proseguire. La persona risponde lì,
o scrive un’indicazione.

## Chi fa cosa

| Parte | File | Responsabilità |
| --- | --- | --- |
| Canale | [`ui_dialogue.py`](../../../../daodan/core/dynamic/ui_dialogue.py) | Conserva la conversazione di un progetto e fa aspettare una richiesta fino alla risposta. |
| App | [`app.py`](../../../../daodan/core/app.py) · `/api/app/dialogue` | Legge la conversazione (GET) e porta la risposta o le parole della persona (POST). Lo stato dell’App dice quante richieste aspettano. |
| Chat | [`exploration-screen.tsx`](../../../../viewer/app/exploration-screen.tsx) e [`dialogue.ts`](../../../../viewer/app/dialogue.ts) | La vista «Esplorazione» dell’App: il componente `Chat` di Sigrid a tutta larghezza, con accanto la schermata corrente in grande (le precedenti si sfogliano). I passi tra due richieste sono un solo turno; un segreto si scrive in un campo che lo nasconde, sotto il campo della chat. Dove le due colonne non entrano, le schermate stanno nel filo. Le richieste in attesa sono anche nel cassetto «Richieste», che porta qui. |

## Contratto per la sessione

La sessione che esplora chiama il canale con il nome del progetto che usa `egress`.

| Chiamata | Effetto |
| --- | --- |
| `begin(project)` · `end(project)` | Apre una conversazione nuova. Alla fine le richieste aperte scadono. |
| `say(project, text)` | Un aggiornamento: che cosa fa o ha trovato. |
| `show(project, png, caption)` | La schermata corrente, PNG fino a 1 MiB, con la didascalia. |
| `ask(project, need, stop=, seconds=)` | Chiede un dato e aspetta. `need` è `input`, `choice` (2–12 opzioni) o `secret`. |
| `told(project, after)` | Che cosa ha scritto la persona dopo il messaggio `after`. |

`ask` restituisce `answered` con il valore, oppure `declined`, `expired`, `stopped` o `unanswerable`.
Dove nessuno risponde (MCP, riga di comando) torna subito `unanswerable` e resta la lacuna.

## Regole

- **Decide la sessione, mai il modello.** Il modello può proporre `ui_need`. La sessione apre la richiesta e al
  modello dice solo `available`, `asked`, `declined` o `not_passable`. Il testo della persona è un’indicazione:
  ogni mossa passa comunque dal controllo della singola azione.
- **Un segreto non resta nella conversazione.** Il valore sta nel file condiviso finché la sessione lo legge, poi
  viene tolto. La conversazione conserva solo che è stato dato. Nell’App si scrive in un campo che lo nasconde.
- **Una risposta vale per la sua esplorazione.** Ogni richiesta porta il gettone della conversazione. La risposta
  a una richiesta chiusa o di un’esplorazione precedente è rifiutata.
- **L’attesa ha un tetto.** Dieci minuti per richiesta (`WAIT`), poi `expired`.

## Stato

| Stato | Cosa |
| --- | --- |
| **Nel prodotto** | Canale, rotte dell’App e chat. Il giro completo (l’esplorazione chiede e aspetta, le rotte mostrano e rispondono, l’esplorazione riceve) è provato in [`test_app_dialogue.py`](../../../../tests/test_app_dialogue.py). |
| **Nel benchmark** | La [sessione](../../../../benchmarks/ui-vision/ui_agent.py) con `dialogue=` dice ogni gesto e la fine, mostra i ritagli e offre al modello `ui_need` (`input` o `choice`, al massimo tre per sessione). Ciò che la persona scrive nel campo libero arriva al modello una volta, nella vista successiva (`person`), come indicazione. La vista resta valida e l’attesa non consuma l’orologio della sessione. Chi la avvia usa `with ui_dialogue.conversation(project) as talk`. |
| **Da collegare** | Nessuna sonda del benchmark passa ancora `dialogue=`. Il passo 7 ordinario usa il giro scritto e non chiede nulla. |
| **Lacune** | `ui_need` non chiede segreti: il modello leggerebbe la risposta e manca un verbo che scriva in un campo (`ui_fill`). Caricamento di un file, pausa del giro scritto al muro di login (`login_not_passed`), valori di prova nel keyring. Il campo riservato di `Inquiry` manca in Sigrid: il segreto ha un riquadro proprio sotto il campo della chat. |

[← Risultati e diagnosi](verifica.md) · [↑ Agente UI](README.md) · **[Quando un gesto è autorizzato →](gesto-autorizzato.md)**
