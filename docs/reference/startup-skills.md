# Skill di avvio dei repository

[Agenti locali](../development.md#local-agents) · [Repository a monte](upstream-repositories.md) · [Fonti e licenze](../../daodan/core/delegated_tasks/NOTICE.txt)

Daodan costruisce prima il piano dai dati del progetto. Quando è attivo il pianificatore
`module_commands`, l’IA verifica le operazioni, propone correzioni e colma le lacune.
Daodan controlla le proposte. Solo Kiri esegue il progetto e verifica l’avvio.

## Cosa abbiamo adattato

Le istruzioni sono testo locale in [module_commands.py](../../daodan/core/delegated_tasks/module_commands.py).
Il pianificatore non carica file `SKILL.md` dal progetto o dalla rete.

| Fonte e file | Dove e come li usiamo | Cosa lasciamo fuori e perché |
| --- | --- | --- |
| 9kkd/run-this-repo · `SKILL.md`, `references/stacks.md` | `STARTUP["run-this-repo"]` confronta il piano con manifesti, README e CI. Controlla cartella, comandi, servizi, migrazioni, nomi delle variabili e porte. | Nessun avvio automatico dei servizi elencati. Il modulo potrebbe già avviarli o non usarli. |
| Jia-ben00/repo-runner · `SKILL.md`, `references/stack-recipes.md` | `STARTUP["repo-runner"]` verifica versioni, gestore, lockfile dello spazio di lavoro e wrapper. Tiene separati installazione e build. | Esclusi cambio di registro, riscrittura dei lockfile e script esterni. Altererebbero gli input o aggirerebbero i controlli di Daodan. |
| Jia-ben00/repo-runner · `references/troubleshooting.md` | `TROUBLESHOOTING` entra solo nella correzione del benchmark. L’IA usa il rapporto di Kiri per distinguere installazione, build, test e avvio. | Nessun tentativo alla cieca. La correzione deve avere riscontro nel rapporto. |

Il default è `skills=both`: tutta la guida è accesa (la regola del proprietario, 18 dicembre 2026). Il messaggio
di sistema include entrambe le voci di `STARTUP`, e il testo di ogni modulo riceve il metodo e le sue schede.
Con `skills=repository` restano le sole voci di `STARTUP`.
Con `skills=off` restano gli stessi dati del progetto e lo stesso piano di base.
Le [schede tecnologiche](planner-cards.md) sono scritte da Daodan e hanno una manutenzione separata.

## Registro delle verifiche

Quando esce una release o prima di cambiare un adattamento, chiedi una verifica a
[startup-skills](../../.claude/agents/startup-skills.md). L’agente interviene su richiesta.

[NOTICE.txt](../../daodan/core/delegated_tasks/NOTICE.txt) identifica le revisioni **adottate**, i file
e le licenze. Qui registriamo le revisioni **esaminate**. Per ogni nuova decisione aggiungi data,
commit verificato, file interessati, scelta e motivo. Se rinvii una modifica, indica quando riesaminarla.
Se manca una fonte, segnala il problema e conserva l’ultima verifica riuscita.

| Data | Fonte e commit esaminato | Esito |
| --- | --- | --- |
| 2026-12-18 | [9kkd/run-this-repo · 30a2929](https://github.com/9kkd/run-this-repo/tree/30a2929f1d47976dfe3ad5db6a87e26b2d7b8dc1) | `main` coincide con la revisione adottata. Confermati i due file e la licenza MIT. |
| 2026-12-18 | [Jia-ben00/repo-runner · 2b7ee40](https://github.com/Jia-ben00/repo-runner/tree/2b7ee40274ae0e25522ebf08e719887e522be568) | `main` coincide con la revisione adottata. Confermati i tre file e la licenza MIT. |

## Come misurare una modifica

[I test del contesto](../../tests/test_planner_context.py) verificano che il piano e i dati restino
uguali tra i due casi e che la diagnosi compaia solo in correzione. Per misurare il successo degli
avvii serve il [confronto del benchmark](../../benchmarks/module-runtime/README.md#operational-context-and-skills)
tra `off` e `repository`, a parità di progetti, modello e limiti. Un aggiornamento delle fonti da solo
non dimostra un miglioramento.
