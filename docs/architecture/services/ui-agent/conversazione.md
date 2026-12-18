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
| Chat | [`dialogue-drawer.tsx`](../../../../viewer/app/dialogue-drawer.tsx) e [`dialogue.ts`](../../../../viewer/app/dialogue.ts) | Il componente `Chat` di Sigrid nel cassetto delle richieste, che si apre da solo quando l’esplorazione chiede. |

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
| **Nel prodotto** | Canale, rotte dell’App e chat. |
| **Da collegare** | La [sessione del benchmark](../../../../benchmarks/ui-vision/ui_agent.py) non chiama ancora il canale: verbo `ui_need`, aggiornamenti e ritagli. Il passo 7 ordinario usa il giro scritto e non chiede nulla. |
| **Lacune** | Caricamento di un file, pausa del giro scritto al muro di login (`login_not_passed`), valori di prova nel keyring. Il campo riservato di `Inquiry` manca in Sigrid: il segreto ha un riquadro proprio sopra la chat. |

[← Risultati e diagnosi](verifica.md) · [↑ Agente UI](README.md)
