# Le pagine dei passi dell'Analisi

Stato: **approvata dal proprietario, 29 novembre 2026**, con i mockup; si realizza a fette sul branch `pagine-passi`.
Mockup navigabile, sul computer del proprietario: `.marionette/mockup-steps/` (`avvia.cmd`, `galleria.html`, `dati.md`, prove in `prove/`).

## Perché

Ogni passo sta in una colonna di 768 px (`viewer/app/step.tsx`, `Column width="page"`) con i risultati dietro righe chiuse, e le richieste arrivano come finestre sopra la pagina, che la persona può non vedere.

## Che cosa si vuole

1. Ogni passo resta una pagina e usa tutto lo spazio.
2. Un numero c'è solo se dice che cosa fare. Niente grafici decorativi, niente riquadri di conteggi.
3. Permessi, richieste e notifiche stanno in un drawer loro, e la persona se ne accorge anche con Daodan dietro.
4. Parole naturali, un nome solo per ogni cosa («modulo», mai «unità»).
5. Il grafo ha il massimo spazio e si naviga senza altro intorno: nessun avviso, colonna o riga glielo toglie (proprietario, 29 novembre 2026).

Fuori: le finestre Motore e Mappa, e i filtri e i dettagli della vista Grafo; nuovi calcoli nella pipeline; la traduzione dei testi che il server scrive in inglese.

## Struttura comune

- `Panel` del passo: numero e nome, che cosa fa, stato, «Attività», «Rianalizza». Il percorso resta a sinistra, il piede resta com'è (Indietro, Continua).
- **Esito:** nelle pagine con un elenco o un grafo è una riga accanto al titolo; intero, con la sola cosa da fare, è nel drawer di «Attività», che dice quanti avvisi ci sono (`advice.ts`). Nelle pagine senza elenco (7 e 8) resta una `Note`.
- **Filtri** (`ItemList` con i conteggi) all'inizio di uno `SplitPane`; la tabella (`DataTable fill`) prende il resto. Una riga premuta apre i suoi dettagli nell'`Inspector`, chiuso finché non serve.
- Sotto 1000 px la pagina scorre intera; sotto 620 px gli strumenti della testata sono un menu.
- **Grafo** (passo 9 e vista Grafo): il disegno va da bordo a bordo, la legenda è nel piede della finestra, i dettagli si aprono solo a un nodo premuto. «Grafo a tutta finestra» toglie percorso, stato e barra delle azioni; Esc li rimette. «Elenco dei collegamenti» mette al posto del disegno la tabella delle relazioni, con gli stessi filtri e la prova di ognuna. A 1440×850 il disegno del passo 9 passa dal 28% al 64% della finestra, all'87% a tutta finestra.

## Le pagine

| Passo | Esito e azione | Contenuto |
|---|---|---|
| 1 Repository | — | Modulo, progetto attivo, permessi in quattro riquadri |
| 2 Elenco dei file | Quanti esclusi → «Mostra gli esclusi» | Filtri per esito, motivo e linguaggio; tabella dei file |
| 3 Lettura del codice | File da cui non è uscito nulla → «Controllali» | Filtri per esito e modulo; tabella, prima i punti ciechi |
| 4 Tecnologie | Quante con la versione | Griglia per categoria con logo grande, o elenco (scelta conservata); filtri; stesso nome, una scheda |
| 5 Moduli | Versioni installate non note | Albero dei moduli che filtra le dipendenze |
| 6 Punti di ingresso | Moduli senza ingressi | Filtri per modulo e metodo; da una rotta al suo percorso |
| 7 Chiamate | Quante collegate → «Riprova a collegarle» | Le non collegate con il motivo; linguaggi analizzati e non supportati |
| 8 Esecuzione | — | Un riquadro per modulo con i comandi; «Esegui i selezionati» |
| 9 Grafo finale | Collegamenti incerti e informazioni mancanti → «Vedi che cosa manca» | Grafo da bordo a bordo; Percorsi e Che cosa manca da un selettore nella testata |

«Informazioni mancanti» è il nome a schermo delle lacune; nel codice, nei dati e nei documenti restano lacune.

## Richieste e notifiche

- Pulsante con la parola («8 richieste») fra gli strumenti della barra (`AppWindow tools`) e comando della palette. Drawer: l'`Inspector`, non modale.
- **Firewall:** una scheda per gruppo (`egress`), con host, porta, indirizzo risolto, rete locale, file che lo dichiara e le quattro risposte di oggi. Un host bloccato lascia solo una notifica.
- **Altre richieste:** comandi proposti, conflitti e risposte di rete di un file ricevuto.
- Il drawer si apre da solo quando arriva una richiesta, senza prendere il fuoco; chiuso dalla persona, non si riapre per la stessa. Sotto 1000 px, dove coprirebbe la pagina, lo dicono un avviso e il pulsante.
- I moduli (comando, rinomina, apri e salva) sono `Dialog drawer`. Resta al centro solo la conferma di ciò che non si annulla (regola di Sigrid).
- Un avviso con «Annulla» e un errore restano avvisi della shell.

Cambia la spec, da riscrivere nello stesso lavoro: `architettura.md`, «notifica e popup» diventa «notifica e richiesta nel drawer».

## Chi cambia

| Dove | Che cosa | Perché |
|---|---|---|
| Daodan `viewer/` | Le pagine; pulsante e drawer delle richieste | Bastano le regioni `tools` e `inspector` di Imago: nessuna parte della cornice è ridisegnata |
| Daodan server | I campi della tabella sotto | Oggi non arrivano alla pagina |
| Sigrid | `Logo size="lg"` (44 px) | Oggi 16 e 20 px |
| Imago | Avvisi conservati nel drawer; notifica sul desktop | L'avviso è della shell, e il lato nativo è solo `imago-shell` |

Corregge quanto detto al proprietario: la campanella e il drawer delle richieste **non** chiedono Imago; lo chiedono gli avvisi nel drawer e la notifica sul desktop, che valgono per tutta la suite.
Sigrid 6.16.1 basta per tutte le pagine (la barra dei filtri si compone con `SearchField`, `Select` e `ToggleGroup`); l'aggiornamento serve solo per il logo grande, e vuole Sigrid con la correzione di acaprino/sigrid#93: il foglio di stile di 6.21.9 ferma la build di Vite.

### Campi del server

| Pagina | Campo |
|---|---|
| 2 | File esclusi con il motivo |
| 2 | Linguaggio, righe ed esito di ogni file |
| 3 | Per file letto: quante funzioni e classi, e se non ha dato nulla |
| 5 | File per modulo |
| 6 | Gli ingressi appena il passo è concluso, con metodo, percorso e modulo |
| 7 | Le chiamate non collegate, con file e motivo |

`/api/app/premap` dà i file e gli esclusi, `/api/app/entries` gli ingressi, `/api/app/unlinked` le chiamate non collegate (le prime 500, con quante sono); i file per modulo li conta la pagina.

Ognuno si legge da ciò che la corsa ha già scritto. Dove il campo manca, la pagina mostra il resto: nessuna fetta aspetta un'altra.

## Notifica sul desktop: da decidere con una prova

Prima di scegliere si prova nella finestra vera, su Windows: (a) `tauri-plugin-notification`, la soluzione ufficiale; (b) le notifiche web di WebView2. Regola: si prende (a) se mostra l'avviso e la pressione riporta alla finestra sulle richieste; altrimenti (b) con la stessa condizione; se nessuna delle due la soddisfa, la voce resta una lacuna con la causa. Solo con la finestra non in primo piano, e spegnibile.

Da provare in acaprino/imago#23: di (a) si usa la libreria (`tauri-winrt-notification`), non il plugin, che sostituisce `window.Notification` in ogni pagina con chiamate che una pagina servita da Daodan non ha il permesso di fare. Un programma scompattato e non installato scrive il proprio nome nel registro dell'utente, dove Windows lo cerca.

## Fette

1. **Pagine senza campi nuovi:** struttura comune, passi 1, 4, 5, 8, 9 e parole. Verifica: Viewer verde, foto a 390, 620 e 1440 px.
2. **Drawer delle richieste e moduli in drawer.** Verifica: `browser.mjs` (apertura da sola, fuoco fermo, quattro risposte, host bloccato), comandi della palette invariati.
3. **Campi del server e passi 2, 3, 6, 7.** Verifica: test mirati su Modal, poi Viewer.
4. **Sigrid `Logo lg`**, poi l'aggiornamento della dipendenza in una corsa sua: da 6.16.1 le finestre sono passate ad Ark UI.
5. **Imago:** avvisi conservati e notifica sul desktop (acaprino/imago#23), dopo la prova. Imago 1.5.0 vuole Sigrid 6.17 o successivo: viene dopo la fetta 4.

Ogni fetta è un commit con la sua corsa CI verde. La CI fallisce una volta per fetta finché non si riportano le pagine costruite (`built-assets`).

## Aperto

- «Vai ai percorsi» dal passo 6 apre l'elenco dei percorsi, non quello della rotta: gli ingressi del passo e le schede dei percorsi non hanno una chiave comune.
- I percorsi del passo 9 restano l'elenco a pagine di prima, non la lista accanto al percorso del mockup.
- Il passo 1 non dice quanti file sono esclusi: lo dice il 2, dove si può controllarli.

## Rischi

- `viewer/` cambia spesso su `develop`: si riallinea prima di ogni fetta.
- Il drawer aperto sul telefono e un lettore di schermo non sono stati provati nel mockup: si provano nella fetta 2.
- L'elenco delle chiamate non collegate (passo 7) è d'esempio nel mockup: se la corsa non conserva il motivo, la pagina dice solo quali.
