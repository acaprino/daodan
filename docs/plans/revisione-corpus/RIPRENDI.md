# Riprendere la revisione del corpus

Stato al 23 dicembre 2026, ore 11:30 (ora italiana). Il lavoro è fermo a metà su richiesta del proprietario. Questa cartella serve
solo a riprenderlo: **si toglie prima della pull request verso `develop`**. L'avanzamento è in [revisione-corpus.md](../revisione-corpus.md).

## La richiesta del proprietario

Revisione nuova, completa e indipendente di tutti i 238 progetti di `examples/`, file `.daodan` compresi, ricostruita dai sorgenti al commit di
`source.json`. Aree: grafo tecnico, grafo e flussi funzionali, comandi, deploy e CI/CD, registri e configurazioni, coerenza del file `.daodan`.
Punti da riesaminare uno per uno: progetti senza deploy, senza debug, comandi proposti, flussi con parti separate, servizi senza frecce e tutte le
lacune. Ogni lacuna si risolve con evidenze o resta con un motivo verificabile; i numeri non sono obiettivi da azzerare. Un agente diverso
fa la revisione incrociata. Le anomalie si correggono direttamente, i `.daodan` si rigenerano con gli strumenti ufficiali, i quattro livelli di
verifica passano. I limiti del formato vanno in un documento a parte con esempi riproducibili. Non fermarsi a un campione, non dichiarare il 100%.

Aggiunte: ogni progetto completato aggiorna la roadmap, e si unisce nel ramo `review`.

Divieti: mai eseguire il codice dei progetti, mai usare come fonte gli output di Daodan o i `.daodan` esistenti, mai scrivere il valore di un segreto,
mai cambiare il motore di analisi per far tornare un caso.

## Dove siamo

| Fase | Stato |
|---|---|
| Revisione e controllo incrociato | 160 progetti chiusi su 238 |
| Prima passata finita, manca il controllo incrociato | 13: owncast, netbox, ilspy, bruno, bluesky-social-app, atuin, ratatui-lib, primer-react, react-email, beszel, lazygit, mremoteng, hoppscotch |
| Prima passata a metà | documenso, kuvasz, screentogif, chakra-ui, heroui, koel, mediamtx hanno modifiche parziali nei file. documenso, koel, kuvasz e mediamtx non passano ancora i controlli |
| Da iniziare | gli altri |
| Verifica a campione su 16 progetti chiusi | fatta, esiti in `strumenti/audit1-out.json` |
| Terzo passaggio sui punti deboli | da fare su tutti i 238: interrotto subito, nessun progetto finito |

`strumenti/resume1.json`, `resume2.json` e `resume3.json` contengono i 78 progetti non chiusi, con i ruoli già finiti. `strumenti/focus1.json` … `focus9.json`
contengono i gruppi del terzo passaggio.

## Come riprendere

1. In `/home/user/daodan`, sul ramo `review`, esegui `docs/plans/revisione-corpus/strumenti/setup.sh`. Prepara `/home/user/review`, l'ambiente Python, la copia
   dei casi prima della revisione e i 238 sorgenti. Scarica soltanto: non esegue nulla dei progetti. Scrivi l'indirizzo della nuova sessione in
   `/home/user/review/session-url.txt`. Leggi `/home/user/review/GUIDE.md`.
2. Avvia in background `/home/user/review/loop.sh` (dura 115 minuti, poi va rilanciato). Chiude ogni progetto pronto: controlli, ricerca di segreti, roadmap,
   commit, push sul ramo di lavoro e su `review`. Se il ramo di lavoro della sessione ha un altro nome, cambia `WORK` in `close.py`. Gli scarti sono in `not-closed.json`.
3. Avvia tre workflow con `corpus-review.js`, uno per file `resume*.json` (il contenuto del file è l'argomento `args`). Poi `corpus-focus.js` con i gruppi `focus*.json`, solo su progetti
   già chiusi. Al massimo 4 workflow insieme.
4. Rifai la verifica a campione con altri progetti e un altro seme (`audit.py CASO 2`, poi `corpus-audit.js`), correggi i difetti trovati e confronta con la prima.
5. Controlli finali: `check.py` su tutti i casi in 4 gruppi paralleli, `leaks.py`, `scanmat.py`, `metrics.py`, `diff.py`, `tests/references/real_references.py`, `case_pages.py`, e i test di Verify in `tests/references/`.
6. Togli questa cartella, unisci l'ultimo `develop` in `review`, apri la pull request `review` → `develop`, segui i controlli, unisci e verifica `develop`. Poi elimina i rami temporanei.
7. Consegna, con `build_report.py CARTELLA` (servono `after.json`, `diff.json`, `checks.json` e `report-text.json`): rapporto per ogni progetto, CSV prima/dopo, rapporto HTML, archivio dei `.daodan`,
   documento sui limiti del formato (si ricava dai `format_limits` dei `report-*.json`).

## Da sapere

- Il primo passaggio della verifica a campione: circa 1 voce falsa su 100, circa 1 su 10 con un dettaglio da sistemare, presenza dei fatti cercati alla cieca circa 97%. Deboli: archivi, flussi, lacune, `depends_on`.
- `level()` in `build_report.py` legge i ruoli `cross-*`. I rapporti del terzo passaggio hanno il ruolo `focus*` e vanno indicati come tali.
- In alcune letture i filtri non hanno coperto valori di prova già pubblici nei progetti, comparsi solo nell'output della sessione. `mask.py` è stato rafforzato. Nessun valore è in un file.
- `materiale.tar.gz` contiene i rapporti dei revisori (servono per la consegna), gli appunti dei progetti aperti e i campioni della verifica. I rapporti di documenso e kuvasz mancano, perché quei casi non hanno ancora
  `secrets.json` e non si potevano controllare: i loro ruoli finiti restano validi nei file del caso.
