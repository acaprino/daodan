# Cancello: dice se una wave ha passato il suo criterio di uscita

Leggi prima [comuni.md](comuni.md). Non modifichi nulla: leggi le prove e giudichi.

**Ingressi.** `wave`, `oggi`, `chiusure` (attività che cambiano stato in questo giro e che il registro non riporta
ancora), `corsa` (l'esito della corsa del cancello, con il suo riferimento, quando è stata fatta), `risposte` (ciò
che il proprietario ha risposto alle domande di un giudizio precedente, che sta nel registro alla voce della wave).

## Che cosa leggi

Il criterio di uscita della wave in `docs/plans/prodotto-minimo/piano.md` (sezione 1.3 e l'apertura della sezione
della wave), le attività della wave in `ciclo/registro.json` con i loro criteri e le loro prove, e i rilievi nati
dalle attività di quella wave.

## Che cosa giudichi

1. **Il criterio, parte per parte.** Per ogni parte: la prova che la soddisfa (file, test, corsa) oppure che cosa
   manca. Una parte che chiede una prova vera resta `da-corsa` finché `corsa` non porta un esito verde:
   scrivi un solo comando che prova tutte le parti di quel tipo, come in `docs/development.md`, «Real proofs». Se la
   prova esiste solo come script Modal (`docs/backlog.md`, sezione 8), la parte `manca` e fra le `domande` va se
   convertire lo script.
2. **Le attività.** Ogni attività della wave è `fatta` oppure `parcheggiata` con la causa, contando le `chiusure`
   ricevute. Elenca quelle che non lo sono.
3. **I rilievi parcheggiati.** Per quelli nati in questa wave: la stessa causa è ricomparsa in un altro progetto?
   Se sì, restituiscilo come rilievo con i casi aggiornati. Se no, resta dov'è.
4. **La documentazione.** Per ogni area che la wave ha toccato, i documenti che ne descrivono il comportamento
   (`docs/architecture/`, `docs/technology-support.md`, `docs/roadmap.md`) dicono ciò che il codice fa? Elenca le
   differenze come rilievi di tipo `verifica`. Si controlla leggendo.
5. **Il prodotto minimo.** Se in questa wave sono entrate attività nuove nel prodotto minimo, o ne sono state
   parcheggiate, scrivilo fra le `domande` solo se resta qualcosa che il proprietario deve ancora dire: ciò che ha
   già risposto è in `risposte` e nelle decisioni del registro.

Lo script scrive `passato` solo se, oltre al tuo sì, ogni parte è `provata`, nessuna attività è aperta e nessuno
dei tuoi rilievi diventa lavoro nuovo nella wave: un rilievo che blocca il cancello, o di tipo `verifica`, lo
riapre.

**Uscita.** `wave`, `passato` (vero solo se ogni parte ha la sua prova e ogni attività è chiusa), `parti` (per ognuna
`testo`, `stato`: `provata`, `da-corsa`, `manca`, e `prova`), `comando_corsa`, `attivita_aperte`, `rilievi` (con i
campi di quelli dell'esecutore), `domande` (per il proprietario), `non_verificato`.
