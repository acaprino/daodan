# Daodan e Kiri su 238 progetti

La matrice misura **238 progetti distinti al commit fissato di ciascun esempio** con Daodan `117b77a4`. Kiri ha portato **117 moduli allo stato `ready` in 51 progetti**. Su 597 comandi di test registrati, 148 sono passati. Un progetto può contenere più moduli, compresi librerie ed esempi senza un'app dichiarata.

## Quale codice è stato provato

| Revisione Daodan | Verifica | Esito |
|---|---|---|
| `3f8fa48f` | Prima matrice, stessi 238 commit degli esempi | 116 moduli pronti in 50 progetti |
| `117b77a4` | Matrice in questo ZIP. Quattro controlli più 234 progetti, fino a quattro lettori Janura, timeout di 300 s per richiesta e un retry sui timeout | 117 moduli pronti in 51 progetti |
| `482325de` | Conservazione delle risposte prima della scadenza, riprova su iced-lib | Il lettore ha restituito 73 chiamate, tutte senza JSON utilizzabile. Nessun comando dal modello e 55 moduli con esito `not_started` |
| `5b84f1ab` | Retry per errori transitori e registrazione della causa, riprova su OpenFGA | Due tentativi in 24,93 s. Il comando di avvio era noto. Il test è uscito con codice 1 e Kiri ha fermato il modulo |
| `02a2e91f` e `6a05dc0a` | Nuovi componenti del preparatore, suite Modal e prove reali Kiri. Il secondo commit corregge l'asserzione su Make | 163 test passati, 4 saltati. Tutte e 4 le prove selezionate nella VM sono passate |
| `e03a851e` | Ultimo develop verificato, comprende `c574a56a` per specialisti, percorsi, argomenti dei comandi e cache | 166 test passati, 4 saltati. Tutte e 4 le prove selezionate nella VM sono passate |

Sul nuovo preparatore Kiri ha verificato due moduli Node con le coppie Node/pnpm `20.19.0/8.15.9` e `22.14.0/9.15.9`. Ha verificato anche ambienti Python 3.11 e 3.12 con pip, l'avvio Java di Spring Petclinic e la segnalazione del mancato avvio di Solid Hacker News. La copertura dei 238 esempi si riferisce alla seconda riga della tabella.

## Scoperta, test e avvii

- La matrice conta 804 comandi di avvio presi in carico. Un test fallito può fermare il modulo prima della creazione del processo. La colonna `pronti` conta solo gli esiti `ready`.
- In 134 progetti Kiri ha preso in carico almeno un avvio senza raggiungere `ready`. In 18 casi il catalogo dichiara un avvio che Daodan non ha rilevato. Le categorie distinte per proposte del modello, verifiche incomplete, blocchi della VM ed esempi senza avvio compaiono in `esito`.
- Fra i progetti con un avvio preso in carico e nessun modulo pronto, 44 riportano un test del modulo fallito, 31 un problema nella preparazione e 28 un errore nel recupero delle dipendenze. Le cause possono coesistere nello stesso progetto.
- La politica di rete ha approvato per la singola analisi 197 host pubblici distinti. I progetti con un'approvazione ancora in attesa sono 0. Il CSV degli host distingue le decisioni, l'isolamento e le connessioni rifiutate dal proxy.

## Cosa è arrivato da Janura

I risultati restituiti dal lettore registrano 1451 risposte JSON utilizzabili su 2353 chiamate logiche in 235 progetti. Sono registrati 539 retry e 1 risposte utilizzabili dopo un retry. Una risposta utilizzabile ha superato il controllo JSON. Citazioni e comandi vengono verificati successivamente.

I rilevamenti interamente falliti sono passati da 156 a 76 sui medesimi 238 commit. Su `117b77a4`, 35 progetti hanno avuto errori HTTP o di trasporto coperti dal retry successivo. I nomi sono in `prove-mirate.json`.

I log della sola corsa da 234 progetti contengono 1544 risposte utilizzabili su 2522 chiamate concluse, con 613 retry. Il confronto per progetto ha identificato quattro differenze. I lettori di iced-lib e yaak hanno emesso rispettivamente 77 e 74 esiti prima di perdere il risultato alla scadenza. Nei log di auto-dark-mode e files-winui ci sono rispettivamente 14 e 11 risposte utilizzabili in più rispetto al risultato restituito. Per queste due differenze la causa resta indeterminata. La matrice conta i dati restituiti una sola volta per progetto e include anche le sette risposte utilizzabili dei quattro controlli.

Con il vecchio limite di iced-lib il client aveva osservato 75 risposte utilizzabili su 77 chiamate, ma il lettore aveva perso il risultato alla scadenza. Nella riprova su `482325de` tutte le 73 chiamate hanno incontrato timeout. I contatori sono stati restituiti. Il recupero di risposte positive alla scadenza è coperto dai test automatici e resta da dimostrare con risposte reali su questo progetto.

Su Alacritty e Atuin abbiamo ripetuto la seconda chiamata mascherata con impostazione predefinita e `low` su `e73ef8ba`. Nessuna delle quattro prove ha restituito un JSON utilizzabile. I tempi sono stati 23,28 s su Alacritty e 25,22 s su Atuin per entrambe le impostazioni. Il confronto non consente di scegliere un'impostazione per ridurre gli errori da limite di output.

## File e fonti

- `kiri-corpus.csv` contiene una riga per esempio con commit, test, moduli pronti, versioni osservate e lacune.
- `kiri-host.csv` contiene le decisioni di rete e le connessioni rifiutate con progetto, porta e fase.
- `kiri-summary.json` contiene i totali della matrice e le cause per progetto. `prove-mirate.json` contiene il confronto a parità di revisioni, la telemetria separata, le versioni osservate e le riprove.
- [Quattro controlli](https://github.com/acaprino/daodan/actions/runs/48576534702) · [234 progetti](https://github.com/acaprino/daodan/actions/runs/48579102463) · [Prima matrice](https://github.com/acaprino/daodan/actions/runs/48599049766/artifacts/16430506033)
- [iced-lib](https://github.com/acaprino/daodan/actions/runs/48621781702/artifacts/16448130213) · [OpenFGA](https://github.com/acaprino/daodan/actions/runs/48620145957/artifacts/16440752877) · [Alacritty e Atuin](https://github.com/acaprino/daodan/actions/runs/48621292022/artifacts/16444025700)
- [Test del nuovo preparatore](https://github.com/acaprino/daodan/actions/runs/48632123342) · [Verify su Linux e Windows](https://github.com/acaprino/daodan/actions/runs/48632122227)
- [Test Modal su e03a851e](https://github.com/acaprino/daodan/actions/runs/48646784664) · [Verify su e03a851e](https://github.com/acaprino/daodan/actions/runs/48641502420)
