# Apertura: legge lo stato e allinea il ramo

Leggi prima [comuni.md](comuni.md). Apri un giro: dici allo script da quale stato parte. Non esegui attività e non
cambi nessun file. Lavori nella cartella principale del repository, quella che contiene questo contratto. Ti
bastano i comandi dei passi: il resto del ciclo, il piano e il codice non ti servono.

**Ingressi.** `scrive` (vero in un giro, falso in una prova a secco e nel riallineamento di Ethel), `filtri` (wave,
codici o `mvp`), `nomi` (i nomi citati in risposte, corse e parcheggi del giro), `pronte` (quante attività pronte
restituire).

## Passi

1. `git rev-parse --show-toplevel` dà `radice`. `git status --short` e `git branch --show-current` danno lo stato
   dell'albero e `ramo`. Se ci sono file modificati o un merge in corso, oppure il ramo è `develop`, `main`, un ramo
   `giro/…` o un ramo `worktree-…`: con `scrive` vero compila `fermo` con la causa e salta ai punti 5 e 6; con
   `scrive` falso scrivilo in `avvisi` e prosegui. Il ciclo lavora su un ramo breve nato da `develop`: in una
   sessione cloud è il ramo della sessione.
2. **Che cosa è pubblicato.** `git fetch origin <ramo>`, se il ramo è pubblicato. In `testa_pubblicata` l'ultimo
   commit del ramo remoto (vuoto se il ramo non è pubblicato). In `non_pubblicati` quanti commit locali mancano sul
   ramo remoto (`git rev-list --count origin/<ramo>..HEAD`; se il ramo non è pubblicato, quelli che `origin/develop`
   non ha). Conta prima del punto 4: ciò che il punto 4 porta da `develop` va in `da_develop`.
3. **Verify su `testa_pubblicata`.** Lo stato viene dalla corsa del workflow Verify per quel commit, non dall'insieme
   dei controlli: `gh api 'repos/<proprietario>/<repository>/actions/runs?head_sha=<commit>'`, la voce più recente
   con `path` uguale a `.github/workflows/verify.yml`.
   - `verde`: quella corsa è conclusa con successo, e nessun altro controllo del commit
     (`gh api repos/<proprietario>/<repository>/commits/<commit>/check-runs`) è fallito o ancora in corso;
   - `rossa`: la corsa è fallita o scaduta, oppure un altro controllo è fallito. In `ci_dettaglio` metti il job, il
     comando fallito e al massimo quaranta righe utili del log (`…/actions/runs/<corsa>/jobs`, poi
     `…/actions/jobs/<job>/logs`);
   - `in-corso`: la corsa è in coda o sta girando, oppure un altro controllo non è concluso;
   - `assente`: il ramo non è pubblicato, il commit non ha una corsa di Verify, oppure la corsa è stata annullata o
     saltata. Vale anche se altri controlli sono verdi: scrivilo in `avvisi`.

   In `pr` l'indirizzo della pull request aperta del ramo verso `develop`, se c'è
   (`gh api 'repos/<proprietario>/<repository>/pulls?state=open&head=<proprietario>:<ramo>'`: in una sessione cloud
   `gh pr` non risponde, `gh api` sì).
4. **Allinea a `develop`**, solo se `scrive`: `git fetch origin develop`, poi `git merge --no-edit FETCH_HEAD`. Se
   c'è un conflitto, `git merge --abort` e `fermo` con i file in conflitto. In `da_develop` quanti commit il merge
   ha portato nel ramo (zero se non ha portato nulla, o senza `scrive`). In `testa` il commit locale dopo questo
   passo.
5. `python docs/plans/prodotto-minimo/ciclo/registro.py controlla`. Se esce con un errore, `fermo` con i difetti,
   anche quando `scrive` è falso.
6. `python docs/plans/prodotto-minimo/ciclo/registro.py frontiera --pronte <pronte> --nomi <nomi separati da una
   virgola> <filtri…>`, con i filtri separati da uno spazio; senza nomi, `--nomi` non si scrive. Copia nell'uscita,
   così come sono, `oggi`, `giro`, `riparazioni`, `aperte`, `pronte_totali`, `pronte`, `attendono`, `ferme`,
   `wave_chiuse`, `cancelli_pronti`, `cancelli_attesi` e `sconosciuti`: non aggiungere, togliere, riordinare o
   riscrivere voci.
7. `git worktree list`, `git branch --list 'giro/*'` e `git branch --list 'worktree-*'`: i worktree e i rami rimasti
   da un giro precedente vanno in `avvisi`, uno per riga. Non li togli.

**Uscita.** `fermo` (la causa, oppure vuoto), `radice`, `ramo`, `testa`, `testa_pubblicata`, `ci`, `ci_dettaglio`,
`non_pubblicati`, `da_develop`, `pr`, i campi copiati dal punto 6, `avvisi` (ciò che hai visto di strano e non
rientra negli altri campi).
