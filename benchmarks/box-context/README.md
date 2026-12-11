# Contesto per le black box: che cosa mandare al modello

Misura come Daodan costruisce il contesto di una black box (`daodan/core/delegated_tasks`) senza saturare il modello. Le misure
1 e 2 hanno confrontato il prompt unico di allora con un giro a indice, in cui il modello sceglie che cosa leggere e
Daodan gli dà solo quello, un'unità per volta: il giro a indice è poi entrato nel nucleo, e la misura 4 è sulla
scatola `commands` com'è oggi. La misura 3 divide un grafo troppo grande per una chiamata. Vale per il box `commands`
e per i flussi, che hanno lo stesso problema.

## Casi

Tredici progetti del corpus, uno ogni nove dei 109 di allora in ordine alfabetico (`cases.CASES`, ora fissati per
nome), scelti prima di ogni misura: `actual`,
`biff`, `czkawka`, `fiber-go-template`, `healthchecks`, `javapoet`, `linkding`, `mealie`, `otel-demo`, `python-semver`,
`simplenote-electron`, `tududi`, `zls`. Ognuno è preso al commit di `examples/<caso>/source.json` e letto da Daodan
fino al grafo statico senza container (`snapshot.read_project`, pipeline fino a `find_entry_points` con `fast_scan`,
`modules.ensure_graph`). Nessun comando del progetto gira.

```sh
python -I benchmarks/box-context/cases.py <lavoro>                                   # clona e analizza
python benchmarks/box-context/measure_context.py <lavoro> --out benchmarks/box-context/results/evidence.json
python -I benchmarks/box-context/split_graph.py <lavoro> --group 60 --out benchmarks/box-context/results/split-60.json
python benchmarks/box-context/ask.py <lavoro> --model sonnet --out benchmarks/box-context/results/ask-box-sonnet.json
python benchmarks/box-context/ask.py <lavoro> --model sonnet --variant toolchains --out benchmarks/box-context/results/ask-box-toolchains-sonnet.json
python benchmarks/box-context/report.py                                              # le tabelle di questo file
```

`results/context-*.json`, `results/ask-single-*.json` e `results/ask-index-*.json` sono le misure 1 e 2, fatte al commit
`3ea7b4f` con gli script di allora (`--piece`, `--way`): il prompt unico non è più nel nucleo e non si rieseguono da
qui. La dimensione di una chiamata era un parametro (6.000, 24.000 e 60.000 caratteri, circa 1.500, 6.000 e 15.000
token: metà di una finestra da 30.000 token resta a istruzione e risposta); `--group` (60, 240 e 600 file) lo è ancora.

`<lavoro>` è una cartella fuori dal repository. `split_graph.py` chiede `networkx`, che resta del benchmark. `ask.py`
usa di default l'endpoint Mukade portabile `janura-bench` (`.mukade/endpoints.json`, chiave in `DAODAN_API_KEY`; oppure
`--engine claude_code --model sonnet`) e Secretlint (`secret_mask`): senza mascheramento non parte nulla.

## Limiti della misura

- Senza container la pre-mappa non lancia `make`, Renovate e gli altri strumenti: `DECLARED` è quasi vuoto e gli
  ingressi di Noir mancano. Ciò che Daodan sa già senza modello qui non si misura: serve la corsa su Modal.
- Il grafo di `split_graph.py` è quello dei file con i loro import (`sem_edges`), non quello delle chiamate di
  `link_calls`, che chiede gli analizzatori nel container.
- Le etichette non sono esaustive sui comandi di rilascio e di convenzione: un comando in più non è per forza sbagliato.

## 1. Che cosa il contesto lascia trovare (`measure_context.py`, nessun modello)

Un comando dell'etichetta che il progetto scrive cita la sua riga (`declared_in`) e il testo di quella riga (`has`).
Un contesto lo copre quando contiene quel testo: è il tetto di ciò che un modello può trovarci.

| Parametro | Valore |
| --- | --- |
| `PIECE` | 6.000 caratteri per chiamata |
| `HEADER` | 400 caratteri di intestazione dell'unità |
| Prove | i file che nessun analizzatore di codice legge (`language` nullo): manifest, CI, documenti, configurazione |

**Regola di decisione (scritta prima della misura).** Il contesto per unità passa se copre almeno quanti comandi copre
il prompt unico, con la chiamata più grande entro 6.000 caratteri. `needed` dice quanto costerebbe a un modello che
sceglie dall'indice senza errori.

### Risultati (4 dicembre 2026, `results/context-<taglio>.json`)

| Caso | Comandi con riga | In file fuori dallo snapshot | Prompt unico: coperti in caratteri | Pezzi da 6.000: coperti; chiamate | Pezzi da 24.000: coperti; chiamate | Pezzi da 60.000: coperti; chiamate |
| --- | --- | --- | --- | --- | --- | --- |
| `actual` | 151 | 11 | 55 in 26.496 | 137; tutte 907 chiamate; servono 34 (116.300) | 137; tutte 547 chiamate; servono 33 (150.532) | 137; tutte 510 chiamate; servono 33 (150.532) |
| `biff` | 36 | 32 | 1 in 19.999 | 4; tutte 92 chiamate; servono 4 (15.647) | 4; tutte 65 chiamate; servono 4 (18.001) | 4; tutte 64 chiamate; servono 4 (18.001) |
| `czkawka` | 54 | 28 | 5 in 20.000 | 26; tutte 147 chiamate; servono 14 (46.866) | 26; tutte 86 chiamate; servono 12 (46.575) | 26; tutte 77 chiamate; servono 12 (46.575) |
| `fiber-go-template` | 24 | 0 | 22 in 7.404 | 24; tutte 19 chiamate; servono 2 (3.277) | 24; tutte 16 chiamate; servono 2 (3.277) | 24; tutte 16 chiamate; servono 2 (3.277) |
| `healthchecks` | 36 | 0 | 9 in 9.424 | 36; tutte 257 chiamate; servono 11 (32.407) | 36; tutte 109 chiamate; servono 9 (42.723) | 36; tutte 81 chiamate; servono 9 (44.495) |
| `javapoet` | 4 | 0 | 2 in 7.196 | 4; tutte 19 chiamate; servono 2 (1.954) | 4; tutte 11 chiamate; servono 2 (1.954) | 4; tutte 10 chiamate; servono 2 (1.954) |
| `linkding` | 66 | 10 | 38 in 15.241 | 56; tutte 128 chiamate; servono 16 (24.171) | 56; tutte 67 chiamate; servono 16 (24.171) | 56; tutte 57 chiamate; servono 16 (24.171) |
| `mealie` | 65 | 7 | 13 in 21.240 | 58; tutte 1.494 chiamate; servono 14 (41.204) | 58; tutte 571 chiamate; servono 12 (40.406) | 58; tutte 387 chiamate; servono 12 (40.406) |
| `otel-demo` | 140 | 4 | 2 in 28.349 | 136; tutte 913 chiamate; servono 43 (111.706) | 136; tutte 413 chiamate; servono 38 (115.495) | 136; tutte 320 chiamate; servono 38 (115.495) |
| `python-semver` | 24 | 0 | 4 in 6.092 | 23; tutte 73 chiamate; servono 10 (20.155) | 23; tutte 68 chiamate; servono 10 (20.155) | 23; tutte 68 chiamate; servono 10 (20.155) |
| `simplenote-electron` | 40 | 10 | 23 in 14.315 | 30; tutte 189 chiamate; servono 6 (14.248) | 30; tutte 71 chiamate; servono 5 (13.849) | 30; tutte 49 chiamate; servono 5 (13.849) |
| `tududi` | 49 | 0 | 22 in 16.956 | 49; tutte 1.329 chiamate; servono 8 (22.877) | 49; tutte 422 chiamate; servono 8 (25.741) | 49; tutte 257 chiamate; servono 8 (25.741) |
| `zls` | 14 | 9 | 1 in 4.393 | 5; tutte 16 chiamate; servono 4 (9.758) | 5; tutte 15 chiamate; servono 4 (9.758) | 5; tutte 15 chiamate; servono 4 (9.758) |
| **Totale** | 703 | 111 | 197 | 588 | 588 | 588 |

- Il prompt unico contiene il testo di 197 comandi su 703 (28%); tutte le prove a pezzi 588 (84%), a ogni taglio: la
  regola passa. La dimensione del pezzo non cambia che cosa si può trovare, solo quante chiamate servono.
- Leggere tutte le prove non è sostenibile (fino a 1.494 chiamate per progetto a 6.000 caratteri, 387 a 60.000): serve
  la scelta dall'indice, che nel caso ideale legge solo i pezzi della colonna «servono».
- 111 comandi (16%) stanno in file che lo snapshot non contiene: 95 in file del progetto che l'inventario non elenca
  (`justfile`, `build.zig`, script senza estensione in `bin/`, `*.Dockerfile`, `.devcontainer/devcontainer.json`,
  sorgenti Clojure) e 16 in file esclusi come `vendored` (`deps.edn`). Nessun contesto li recupera.
- 4 comandi stanno in file di codice, che questa misura non conta tra le prove.

## 2. Che cosa il modello trova (`ask.py`)

| Parametro | Valore |
| --- | --- |
| Motore | `claude -p --model <modello> --tools=`, il motore `command` dei box |
| `single` | il box di oggi, una chiamata |
| `index` | per ogni unità: una chiamata `pick` sull'indice dei suoi file (percorso e dimensione), poi chiamate `read` sui file scelti con i numeri di riga, tanti file per chiamata quanti ne stanno in `--piece`, al più `--read` caratteri per unità (24.000, oppure `--piece` se è più grande) |
| Trovato per riga | un comando dell'uscita, dopo i controlli del box, cita lo stesso file entro 3 righe dalla riga dell'etichetta |
| Trovato a parole | l'uscita contiene le stesse parole (`argv`) dell'etichetta: più severo, perché l'etichetta riporta il corpo di uno script dove la risposta può riportare il comando che lo invoca |

**Regola di decisione (scritta prima della misura).** Il giro a indice entra nel contratto dei box se trova più comandi
del prompt unico su almeno due terzi dei casi. Il costo si riporta com'è: caratteri di istruzione (con lo schema, che
un motore che decodifica non legge) e di contesto.

### Risultati (4 dicembre 2026, Sonnet, `results/ask-<modo>-<modello>.json`)

| Caso | Prompt unico: trovati per riga; costo in caratteri | Indice, 6.000: trovati per riga; costo in caratteri | Indice, 24.000: trovati per riga; costo in caratteri | Indice, 60.000: trovati per riga; costo in caratteri |
| --- | --- | --- | --- | --- |
| `actual` | 0 / 151 (1 a parole); 1 chiamate, 31.384 | 109 / 151 (16 a parole); 66 chiamate, 497.573 | 101 / 151 (11 a parole); 36 chiamate, 328.801 | 113 / 151 (25 a parole); 36 chiamate, 403.127 |
| `biff` | 0 / 36 (0 a parole); 1 chiamate, 24.887 | 1 / 36 (1 a parole); 8 chiamate, 67.084 | 2 / 36 (3 a parole); 3 chiamate, 41.087 | 2 / 36 (3 a parole); 3 chiamate, 82.772 |
| `czkawka` | 0 / 54 (0 a parole); 1 chiamate, 24.888 | 18 / 54 (22 a parole); 55 chiamate, 401.332 | 13 / 54 (20 a parole); 31 chiamate, 269.651 | 17 / 54 (27 a parole); 29 chiamate, 303.816 |
| `fiber-go-template` | 17 / 24 (7 a parole); 1 chiamate, 12.292 | 19 / 24 (9 a parole); 4 chiamate, 31.250 | 17 / 24 (8 a parole); 2 chiamate, 19.932 | 17 / 24 (7 a parole); 2 chiamate, 19.932 |
| `healthchecks` | 0 / 36 (0 a parole); 1 chiamate, 14.312 | 19 / 36 (16 a parole); 6 chiamate, 54.346 | 16 / 36 (14 a parole); 2 chiamate, 32.309 | 15 / 36 (17 a parole); 2 chiamate, 68.196 |
| `javapoet` | 0 / 4 (0 a parole); 1 chiamate, 12.084 | 4 / 4 (4 a parole); 3 chiamate, 21.940 | 4 / 4 (4 a parole); 2 chiamate, 16.239 | 4 / 4 (4 a parole); 2 chiamate, 56.050 |
| `linkding` | 17 / 66 (15 a parole); 1 chiamate, 20.129 | 48 / 66 (39 a parole); 17 chiamate, 149.845 | 33 / 66 (17 a parole); 6 chiamate, 81.096 | 42 / 66 (22 a parole); 4 chiamate, 88.274 |
| `mealie` | 0 / 65 (2 a parole); 1 chiamate, 26.128 | 0 / 65 (13 a parole); 13 chiamate, 103.509 | 21 / 65 (14 a parole); 5 chiamate, 67.750 | 23 / 65 (17 a parole); 5 chiamate, 107.479 |
| `otel-demo` | 0 / 140 (1 a parole); 1 chiamate, 33.237 | 58 / 140 (58 a parole); 59 chiamate, 402.702 | 60 / 140 (59 a parole); 40 chiamate, 292.141 | 53 / 140 (53 a parole); 39 chiamate, 333.814 |
| `python-semver` | 2 / 24 (0 a parole); 1 chiamate, 10.980 | 14 / 24 (13 a parole); 8 chiamate, 69.473 | 9 / 24 (6 a parole); 3 chiamate, 42.257 | 9 / 24 (7 a parole); 2 chiamate, 62.479 |
| `simplenote-electron` | 2 / 40 (6 a parole); 1 chiamate, 19.203 | 26 / 40 (22 a parole); 10 chiamate, 86.845 | 23 / 40 (16 a parole); 5 chiamate, 53.048 | 20 / 40 (14 a parole); 4 chiamate, 73.811 |
| `tududi` | 3 / 49 (7 a parole); 1 chiamate, 21.844 | 4 / 49 (22 a parole); 9 chiamate, 86.487 | 37 / 49 (22 a parole); 3 chiamate, 49.777 | 39 / 49 (29 a parole); 3 chiamate, 90.896 |
| `zls` | 0 / 14 (0 a parole); 1 chiamate, 9.281 | 5 / 14 (7 a parole); 5 chiamate, 38.635 | 5 / 14 (7 a parole); 2 chiamate, 22.987 | 5 / 14 (8 a parole); 2 chiamate, 22.987 |
| **Totale** | 41 / 703 (39 a parole); 13 chiamate, 260.649 (13 casi) | 325 / 703 (242 a parole); 263 chiamate, 2.011.021 (13 casi) | 341 / 703 (201 a parole); 140 chiamate, 1.317.075 (13 casi) | 359 / 703 (233 a parole); 133 chiamate, 1.713.633 (13 casi) |

- **La regola passa.** Per riga, il giro a indice trova più comandi del prompt unico in 12 casi su 13 a ogni taglio
  (pari in `mealie` a 6.000 e in `fiber-go-template` a 24.000 e 60.000). In totale: 41 su 703 con il prompt unico,
  325, 341 e 359 con l'indice.
- **Perché il prompt unico perde.** Il suo pacchetto riscrive i manifest in forma compatta e non porta numeri di riga:
  il modello cita testo che nel file non c'è così, e il controllo del box lo scarta.
- **Costo.** L'indice costa da 5 a 8 volte i caratteri del prompt unico. A 6.000 caratteri metà del costo è
  l'istruzione ripetuta con lo schema (1.036.397 caratteri su 2.011.021); a 24.000 scende a un terzo (444.416 su
  1.317.075), con metà delle chiamate. Un motore che decodifica sullo schema non la legge.
- **Dove l'indice perde, a 24.000.** Dei 362 comandi non trovati: 111 in file fuori dallo snapshot, 154 in file che
  l'uscita non cita mai (non scelti, o letti senza darne nulla: 35 sono `Dockerfile`), 97 in file citati ma senza
  quella riga.
- **Limiti.** Una sola corsa per taglio: le differenze tra i tre tagli (325, 341, 359) stanno dentro la variazione
  della scelta del modello da una corsa all'altra, e non dicono che un taglio è migliore. Opus non è stato provato.

## 3. Come dividere un grafo grande (`split_graph.py`, nessun modello)

| Parametro | Valore |
| --- | --- |
| `GROUP` | 60 file per gruppo: una riga per file, 100 caratteri per riga |
| `NEAR` | 3 file di confine, i più alti per rango (`sem_rank`), per ogni gruppo vicino |
| `folders` | le cartelle più profonde che stanno in un gruppo |
| `communities` | i cicli come un nodo solo (`graph_algorithms.strongly_connected_components`), poi le comunità di Louvain (`networkx`, `louvain_communities`, seme 0), ridivise finché stanno in un gruppo |

**Regola di decisione.** Le comunità entrano al posto delle cartelle se tagliano meno import (`crossing`) su almeno due
terzi dei casi che ne hanno; altrimenti restano le cartelle, che non chiedono dipendenze. La regola è scritta dopo aver
visto due casi su tredici (`czkawka`, `mealie`), provati per mettere a punto lo script.

### Risultati (4 dicembre 2026, `results/split-<gruppo>.json`)

| Caso | File | Import | Gruppi da 60: tagliati cartelle / comunità; comunità | Gruppi da 240: tagliati cartelle / comunità; comunità | Gruppi da 600: tagliati cartelle / comunità; comunità |
| --- | --- | --- | --- | --- | --- |
| `actual` | 2.923 | 6.230 | 70% / 59%; 156 gruppi, fino a 181 righe | 64% / 51%; 79 gruppi, fino a 241 righe | 60% / 25%; 60 gruppi, fino a 600 righe |
| `biff` | 69 | 0 | 0% / 0%; 2 gruppi, fino a 60 righe | 0% / 0%; 1 gruppi, fino a 69 righe | 0% / 0%; 1 gruppi, fino a 69 righe |
| `czkawka` | 527 | 875 | 59% / 22%; 22 gruppi, fino a 60 righe | 0% / 0%; 9 gruppi, fino a 234 righe | 0% / 0%; 9 gruppi, fino a 234 righe |
| `fiber-go-template` | 51 | 0 | 0% / 0%; 1 gruppi, fino a 51 righe | 0% / 0%; 1 gruppi, fino a 51 righe | 0% / 0%; 1 gruppi, fino a 51 righe |
| `healthchecks` | 1.083 | 949 | 82% / 55%; 36 gruppi, fino a 105 righe | 71% / 21%; 12 gruppi, fino a 240 righe | 70% / 0%; 5 gruppi, fino a 600 righe |
| `javapoet` | 49 | 18 | 0% / 0%; 3 gruppi, fino a 29 righe | 0% / 0%; 3 gruppi, fino a 29 righe | 0% / 0%; 3 gruppi, fino a 29 righe |
| `linkding` | 393 | 467 | 56% / 27%; 14 gruppi, fino a 75 righe | 53% / 0%; 7 gruppi, fino a 169 righe | 0% / 0%; 7 gruppi, fino a 169 righe |
| `mealie` | 1.649 | 3.476 | 74% / 54%; 95 gruppi, fino a 126 righe | 59% / 31%; 52 gruppi, fino a 240 righe | 47% / 31%; 51 gruppi, fino a 600 righe |
| `otel-demo` | 508 | 292 | 48% / 21%; 25 gruppi, fino a 60 righe | 0% / 0%; 14 gruppi, fino a 240 righe | 0% / 0%; 13 gruppi, fino a 341 righe |
| `python-semver` | 103 | 41 | 71% / 0%; 3 gruppi, fino a 60 righe | 0% / 0%; 2 gruppi, fino a 72 righe | 0% / 0%; 2 gruppi, fino a 72 righe |
| `simplenote-electron` | 361 | 693 | 68% / 42%; 22 gruppi, fino a 58 righe | 68% / 22%; 15 gruppi, fino a 101 righe | 0% / 0%; 4 gruppi, fino a 299 righe |
| `tududi` | 1.900 | 4.653 | 78% / 55%; 107 gruppi, fino a 162 righe | 76% / 36%; 32 gruppi, fino a 240 righe | 61% / 36%; 31 gruppi, fino a 465 righe |
| `zls` | 15 | 0 | 0% / 0%; 1 gruppi, fino a 15 righe | 0% / 0%; 1 gruppi, fino a 15 righe | 0% / 0%; 1 gruppi, fino a 15 righe |

- Dieci casi hanno import. A gruppi da 60 le comunità ne tagliano meno delle cartelle in nove, pari in uno
  (`javapoet`): la regola passa.
- Con gruppi grandi la divisione migliora molto: a 600 file le comunità non tagliano nessun import in sette casi su
  dieci, e il peggiore è `tududi` al 36%. Le cartelle allo stesso taglio restano tra il 47% e il 70% su `actual`,
  `healthchecks`, `mealie` e `tududi`.
- A gruppi da 60, con tre file per ogni gruppo vicino, una chiamata arriva a 181 righe: i vicini vanno limitati, non
  mostrati tutti (la misura 4 dice come sceglierli).
- `biff`, `fiber-go-template` e `zls` non hanno import nello snapshot (Clojure, Go, Zig): il grafo dei file non
  copre tutti i linguaggi, e lì la divisione è solo per percorso.
- I numeri sono quelli della misura 4: i cicli vengono da `graph_algorithms` e sono numerati in ordine di percorso.
  Con la numerazione di `networkx` (commit `3ea7b4f`) gli import tagliati cambiavano fino a tre punti
  (`simplenote-electron` a 240: dal 26% al 22%) in otto casi a 60, quattro a 240 e due a 600: il risultato di
  Louvain con un seme dipende dall'ordine dei nodi.

## 4. La scatola del nucleo e le varianti (`ask.py`, `measure_context.py`, `split_graph.py`)

Il giro a indice è ora la scatola `commands` del nucleo (`daodan/core/delegated_tasks/commands.py`, versione 2): chiamate da
24.000 caratteri, al più 24.000 caratteri di file per unità, quattro unità insieme. Rispetto alla misura 2 cambiano
tre cose, tutte insieme perché sono la scatola com'è: l'indice contiene anche i file di testo che Git traccia e lo
snapshot non registra; l'ultima chiamata di un'unità può proporre un comando dove il progetto non ne scrive; le
risposte passano dal contratto delle scatole. Gli stessi tredici casi, lo stesso punteggio, Sonnet.

Regole di decisione, scritte prima della misura con il modello:

- **La scatola resta così** se i comandi trovati per riga non scendono sotto 324 (i 341 del giro a indice da 24.000
  meno il 5%, lo scarto visto tra i tre tagli della misura 2, una corsa ciascuno: 325, 341, 359; nessuna corsa è
  stata ripetuta) e i caratteri mandati non superano di più del 25% i 1.317.075 di quella corsa. Sotto 324, le
  proposte o l'indice più lungo tolgono più di quanto danno, e si guarda quale dei due prima di tenerla.
- **Variante `toolchains`** (`--variant toolchains`): ogni modulo dell'ingresso porta le sue toolchain (strumento e
  versione, dal grafo) e dove gira un comando (il container Linux di Daodan, gli strumenti sul PATH). Entra
  nell'ingresso della scatola se i comandi trovati per riga non scendono di più del 5% rispetto alla base e cresce la
  quota delle proposte tenute la cui prima parola è uno strumento che l'unità dichiara; altrimenti resta fuori.
- **Cicli con `graph_algorithms.strongly_connected_components`** al posto di `networkx.condensation` in
  `split_graph.py`: entra se i gruppi sono gli stessi (gli stessi numeri in `results/split-*.json`).
- **Vicini scelti con il PageRank personalizzato** (`graph_algorithms.pagerank` con `weights` sui file del gruppo):
  per ogni gruppo, i tre file che stanno per ogni gruppo vicino si scelgono con il rango che Daodan ha già
  (`sem_rank`), con il PageRank che riparte dai file del gruppo, oppure con il conto degli import tagliati che
  toccano il file (il tetto: nessuna scelta di tre file ne copre di più). Si misura la quota degli import tagliati il
  cui altro capo è tra i file mostrati. Il PageRank personalizzato sostituisce il rango globale se copre di più nella
  maggioranza dei casi che hanno import tagliati.
- **`reachable`** non si misura qui: le prove di questa scatola sono file che nessun analizzatore legge, e non hanno
  archi di import da seguire. Serve al perimetro di un flusso, sul grafo delle chiamate, che chiede il container.

Regola aggiunta dopo la corsa di base e la corsa a 72.000 caratteri di lettura per unità, prima di misurarla:

- **Variante `every`** (un'opzione di `ask.py` finché è stata una variante): l'istruzione dice che ogni target, script, passo di CI e riga di comando di
  un documento è un comando a sé. Entra nell'istruzione della scatola se, a 72.000 caratteri di lettura, i comandi
  trovati per riga superano 383 (i 365 di quella corsa più il 5%) e scendono quelli con il file citato ma non la riga.

### Risultati (4 dicembre 2026, Sonnet, una corsa per riga)

Senza modello (`results/evidence.json`): quanti comandi delle etichette stanno in un file dell'indice che ne contiene
il testo.

| Caso | Comandi con riga | Nell'indice, con il testo | di cui fuori dallo snapshot | In file di codice | File nell'indice | Caratteri dell'indice |
| --- | --- | --- | --- | --- | --- | --- |
| `actual` | 151 | 148 | 11 | 3 | 1.009 | 54.532 |
| `biff` | 36 | 36 | 32 | 0 | 361 | 17.537 |
| `czkawka` | 54 | 54 | 28 | 0 | 282 | 10.962 |
| `fiber-go-template` | 24 | 24 | 0 | 0 | 22 | 488 |
| `healthchecks` | 36 | 36 | 0 | 0 | 112 | 4.271 |
| `javapoet` | 4 | 4 | 0 | 0 | 11 | 232 |
| `linkding` | 66 | 66 | 10 | 0 | 75 | 2.369 |
| `mealie` | 65 | 65 | 7 | 0 | 387 | 18.101 |
| `otel-demo` | 140 | 140 | 4 | 0 | 354 | 13.687 |
| `python-semver` | 24 | 23 | 0 | 1 | 77 | 2.498 |
| `simplenote-electron` | 40 | 40 | 10 | 0 | 58 | 1.577 |
| `tududi` | 49 | 49 | 0 | 0 | 200 | 7.301 |
| `zls` | 14 | 14 | 9 | 0 | 114 | 3.544 |
| **Totale** | 703 | 699 | 111 | 4 | 3.062 | 137.099 |

Con il modello, i totali dei tredici casi (`results/ask-box-*.json`):

| Corsa | Casi | Trovati per riga | A parole | Chiamate | Caratteri mandati | Caratteri ricevuti | Proposte tenute (prima parola tra le toolchain) | Comandi scartati dal controllo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Passo 1: 24.000 | 13 | 311 / 703 | 215 | 142 | 1.427.937 | 477.932 | 18 (14) | 61 |
| Passo 2: 72.000 | 13 | 365 / 703 | 264 | 177 | 2.302.944 | 691.987 | 25 (16) | 61 |
| Passo 3: 72.000, ogni target | 13 | 468 / 703 | 372 | 175 | 2.282.552 | 1.143.825 | 19 (15) | 235 |
| Scatola, 24.000 | 13 | 381 / 703 | 270 | 143 | 1.450.630 | 741.977 | 26 (20) | 161 |
| Scatola, 72.000 | 13 | 468 / 703 | 352 | 177 | 2.348.920 | 1.060.458 | 26 (16) | 146 |
| Scatola con le toolchain | 13 | 374 / 703 | 292 | 141 | 1.445.523 | 692.626 | 19 (14) | 156 |

Per caso, i comandi trovati per riga:

| Caso | Comandi con riga | Passo 1: 24.000 | Passo 2: 72.000 | Passo 3: 72.000, ogni target | Scatola, 24.000 | Scatola, 72.000 | Scatola con le toolchain |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `actual` | 151 | 86 | 94 | 105 | 92 | 101 | 96 |
| `biff` | 36 | 4 | 13 | 5 | 5 | 11 | 6 |
| `czkawka` | 54 | 15 | 25 | 32 | 18 | 32 | 7 |
| `fiber-go-template` | 24 | 17 | 18 | 20 | 17 | 20 | 21 |
| `healthchecks` | 36 | 16 | 23 | 14 | 25 | 27 | 19 |
| `javapoet` | 4 | 2 | 2 | 2 | 4 | 4 | 4 |
| `linkding` | 66 | 27 | 37 | 57 | 48 | 63 | 44 |
| `mealie` | 65 | 12 | 21 | 50 | 26 | 42 | 25 |
| `otel-demo` | 140 | 65 | 61 | 78 | 59 | 65 | 68 |
| `python-semver` | 24 | 13 | 11 | 20 | 16 | 16 | 15 |
| `simplenote-electron` | 40 | 10 | 15 | 35 | 26 | 36 | 20 |
| `tududi` | 49 | 39 | 34 | 37 | 38 | 38 | 42 |
| `zls` | 14 | 5 | 11 | 13 | 7 | 13 | 7 |

- **Le prove fuori dallo snapshot chiudono il buco**: 699 comandi su 703 stanno in un file dell'indice (prima 588),
  111 dei quali in file che lo snapshot non registra (`justfile`, `build.zig`, script senza estensione,
  `*.Dockerfile`, `.devcontainer/`, `.vscode/`, `.buildkite/`, sorgenti Clojure). Lo snapshot registra solo le
  estensioni che conosce e non entra nelle cartelle con il punto: l'indice li prende dai file che Git traccia. I 4
  che restano sono in file di codice.
- **Passo 1, la scatola com'era alla prima stesura: sotto la regola** (311 contro 324). Il tetto di 24.000 caratteri
  di file per unità era lo stesso di prima, con più file a contenderselo: 246 comandi avevano il file mai citato. I
  primi tre casi avevano già mostrato due difetti, corretti prima di questa corsa: il controllo scartava i test senza
  `runner` (il passo dinamico ripiega già sulla prima parola), e l'istruzione non diceva quale riga cita un comando di
  convenzione.
- **Passo 2, 72.000 caratteri di file per unità**: 365 trovati, il file mai citato scende a 160; restano 178 comandi
  con il file citato ma non la riga. Il modello leggeva un `Makefile` o un `mise.toml` e ne dava una parte dei target.
- **Passo 3, variante `every`: passa la sua regola** (468 contro 383; i comandi con il file citato ma non la riga
  scendono da 178 a 101) allo stesso costo in ingresso: la frase è entrata nell'istruzione. La risposta però si allunga (da 692.000 a 1.144.000 caratteri ricevuti).
- **Il controllo scartava citazioni giuste**: 194 dei 235 comandi scartati al passo 3 citavano il file nel modo della
  pre-mappa (`package.json#scripts.dev`) o con gli spazi diversi dalla riga. Ora un posto senza riga si controlla
  sul file intero, a spazi compressi. Restano scartati i comandi con una cartella che è del container e non del
  progetto (`/app`), e quelli con un'unità che è un servizio di Compose e non un modulo.
- **La scatola di oggi a 24.000 caratteri soddisfa la regola**: 381 trovati per riga (soglia 324) con 1.450.630
  caratteri mandati (+10% sui 1.317.075 di riferimento, tetto +25%). Il valore nel codice resta questo (`READ`).
- **A 72.000 ne trova 468** (+87, +23%) con 2.348.920 caratteri mandati (+62%) e 177 chiamate contro 143: fuori dal
  tetto di costo della regola. È una scelta tra copertura e token, non una misura da vincere: `READ` è una costante.
  Guadagnano di più `linkding` 48 → 63 e `mealie` 26 → 42 (due unità ciascuno), e `czkawka` 18 → 32 (14 unità).
- **Variante `toolchains`: non passa**, resta fuori dall'ingresso. I trovati per riga non scendono oltre il 5% (374
  contro 381), ma la quota delle proposte la cui prima parola è uno strumento dichiarato non cresce (14 su 19 contro
  20 su 26). Le proposte sono poche (26 su tredici progetti): la misura non distingue.
- **Che cosa manca ancora** a 24.000: 244 comandi con il file mai citato e 78 con il file citato ma non la riga. A
  72.000: 124 e 111. Qui una citazione `file#parte` conta come file citato; contato così, il giro a indice da 24.000
  della misura 2 ne ha 257 e 105 (265 e 97 nella misura 2, che non la contava).

Sul grafo (`results/split-*.json`), per ogni caso con import tagliati, la quota degli import tagliati il cui altro
capo è tra i tre file mostrati per ogni gruppo vicino:

| Caso | Gruppi da 60: rango / PageRank personalizzato / tetto | Gruppi da 240: rango / PageRank personalizzato / tetto | Gruppi da 600: rango / PageRank personalizzato / tetto |
| --- | --- | --- | --- |
| `actual` | 71% / 72% / 72% | 58% / 60% / 61% | 36% / 42% / 43% |
| `biff` | nessun import tagliato | nessun import tagliato | nessun import tagliato |
| `czkawka` | 60% / 68% / 70% | nessun import tagliato | nessun import tagliato |
| `fiber-go-template` | nessun import tagliato | nessun import tagliato | nessun import tagliato |
| `healthchecks` | 65% / 66% / 67% | 52% / 59% / 61% | nessun import tagliato |
| `javapoet` | nessun import tagliato | nessun import tagliato | nessun import tagliato |
| `linkding` | 60% / 64% / 68% | nessun import tagliato | nessun import tagliato |
| `mealie` | 66% / 70% / 71% | 29% / 36% / 40% | 29% / 36% / 40% |
| `otel-demo` | 83% / 88% / 88% | nessun import tagliato | nessun import tagliato |
| `python-semver` | nessun import tagliato | nessun import tagliato | nessun import tagliato |
| `simplenote-electron` | 75% / 77% / 78% | 56% / 66% / 66% | nessun import tagliato |
| `tududi` | 80% / 82% / 82% | 47% / 51% / 53% | 47% / 51% / 53% |
| `zls` | nessun import tagliato | nessun import tagliato | nessun import tagliato |

- **Cicli con `graph_algorithms.strongly_connected_components`**: sono gli stessi di `networkx` in tutti i casi e a
  ogni taglio (`cycles_same`). La regola chiedeva gli stessi gruppi, e alla lettera non passa: i gruppi di Louvain
  cambiano fino a tre punti con la sola numerazione dei nodi (vedi la misura 3). I cicli restano quelli di Daodan,
  numerati in ordine di percorso perché il risultato non dipenda da chi li trova.
- **Vicini con il PageRank personalizzato: passa**. Copre più import tagliati del rango globale in tutti i casi che
  ne hanno, a ogni taglio (8 su 8 a 60, 5 su 5 a 240, 3 su 3 a 600), e sta in media a uno o due punti dal tetto (fino a
  quattro: `linkding` a 60, `mealie` a 240 e 600). In media 73% contro 70% a 60, 55% contro 49% a 240, 43% contro
  37% a 600.

## 5. Gli avvii e i test che servono al passo dinamico

Le misure 2 e 4 contano quanti comandi del riferimento del corpus la scatola ritrova, ma il riferimento è un
inventario (`actual`: 154 comandi; la scatola a 24.000 ne dà 221 per 17 moduli): il punteggio premia chi ne trova di
più, e la regola `every` è entrata così. Lo scopo è un altro, deciso dal proprietario il 5 dicembre 2026: la scatola
serve al passo dinamico (`run_and_observe`), che dei suoi comandi usa solo avvii e test e ne legge `kind`, `root`,
`argv`, `runner`, `port` e `surface` (`commands.merged`); una build la esegue solo prima di un avvio che la chiede
(`needs_build`, `dynamic/app.py`), e `profile`, `env`, `before` e `needs` non li legge.

- **I moduli di interesse** sono quelli che si avviano e si osservano: un servizio, un backend, un'API,
  un'interfaccia (web, webview, desktop, Android, iOS, terminale), un motore, un worker, una riga di comando. Una
  libreria, un plugin di uno strumento, la documentazione non lo sono (definizione confermata dal proprietario il 5
  dicembre 2026).
- **I due step** (direzione del 5 dicembre 2026, dopo la lettura di un collega: prende il posto dei tre step scritti
  lo stesso giorno), ognuno un modulo a sé con il suo record: il programma prima, poi il modello sul contesto già
  preparato.
  1. **Quali moduli.** Il codice raccoglie ciò che sa con certezza di ogni modulo del grafo (cartella, manifest,
     tecnologie, ingressi, avvii della pre-mappa) e non decide nulla. Il modello giudica ogni modulo, in una
     chiamata per progetto: se si avvia (`runnable`), di che tipo è (`type`) e, se riesce, una riga che lo
     descrive; nel dubbio dice che si avvia. Senza motore, o dove il modello non risponde, il modulo passa e restano
     i comandi della pre-mappa. Il registro dei moduli tiene i dati del grafo e quelli del modello.
  2. **I comandi.** Per ogni modulo passato il codice raccoglie ciò che i build tool e le toolchain dichiarano con
     certezza (la pre-mappa: build, test e avvii, senza eseguire nulla). Il modello conferma quei comandi, li
     corregge, e per ciò che manca cerca in script, codice e documentazione: lo stesso modulo può avere un test
     dichiarato e un avvio da ricostruire. Del modulo il codice raccoglie anche il grafo, con gli algoritmi che
     Daodan ha già (`graph_algorithms` e le tabelle dello snapshot: `sem_edges`, `sem_rank`): i suoi ingressi e ciò
     che ognuno raggiunge (visita del grafo), i file che nessun altro file del modulo importa, l'ordine di lettura
     dei suoi file (PageRank sugli archi di import), i moduli da cui dipende e che dipendono da lui. Il modello
     legge quel grafo per dire se un comando c'è, o per costruirlo. Quanto del grafo entra in una chiamata si
     misura prima, senza modello: i caratteri per modulo sui tredici casi. Ogni comando porta la sua
     fonte; uno proposto dal modello non gira finché la persona non lo conferma. Una build entra perché un avvio la
     chiede. I comandi scritti nelle cartelle sopra il modulo, fino alla radice, sono suoi candidati; un comando si
     scrive una volta, con i moduli che avvia.

  Un terzo step, per la sola ricerca dei comandi non dichiarati, si valuta se la misura mostra che quella ricerca
  ha costi o errori che chiedono un flusso a parte.
- **I dati di un modulo** sono quelli che Daodan ha già, mai un elenco di nomi: il modello li legge nello step 1.
  1. un avvio della pre-mappa nella sua cartella (`starts`, per `root`): uno script `dev` o `start` di npm, un
     binario Cargo, un pacchetto `main` di Go, un servizio Compose, un'immagine di un Dockerfile, un avvio di .NET,
     Gradle, Maven, Angular o Python;
  2. un ingresso che è un processo tra i suoi file (`flow_entries`, per `shape`: `cargo.bin`, `project.scripts`,
     `project.gui-scripts`, `compose.services`). I trigger della CI (`github.on.*`) sono ingressi ma non processi, e
     il `kind` non li distingue: `comando` è di `workflow_dispatch` e di `project.scripts`;
  3. una tecnologia con una superficie nel registro (`dynamic.app.surfaces`: 32 voci, per desktop, android, webview,
     tui e windows). Nessuna voce dichiara `web`, che è solo il ripiego di `app.surface`: un'interfaccia web non si
     riconosce da qui;
  4. una tecnologia di categoria `framework` nel registro (`technologies`): i framework di server (Express, FastAPI,
     axum) e di interfaccia (React, Vue, Angular). La dichiarano anche una libreria di componenti (React) e un sito
     di documentazione che parte come un'app web (Docusaurus).

  I comandi che avviano più moduli stanno spesso nella radice (`actual`: `start:server-dev` e `start:desktop` nel
  `package.json` della radice, che la pre-mappa non legge perché prende solo `dev` e `start`): li legge lo step 2,
  dalle cartelle sopra ogni modulo. Il tipo `schermata` del registro non è tra i dati: tiene 57 librerie (antd,
  bootstrap, chartjs).

  Lo step 1 decide solo per quali moduli lo step 2 cerca i comandi. I test che la pre-mappa trova, anche di una
  libreria, il passo dinamico li esegue come prima; quelli di una libreria che la pre-mappa non trova non li chiede
  nessuno.

  Soluzione pronta valutata: Alizer (`benchmarks/alizer`, 5 dicembre 2026). Non si presta: il suo componente è una
  cartella con un manifest, anche una libreria, quindi non dice quali moduli si avviano; e la sua uscita non è
  ripetibile (la porta scelta tra più servizi Compose cambia da una corsa all'altra).
- **Un bisogno** è un avvio per superficie di un modulo di interesse (uno che il passo dinamico possa esplorare, con
  la porta o un indirizzo `localhost` che il programma stampa), e un test per modulo di interesse. Un comando può
  avviare più moduli (`actual`: `yarn start:server-dev` avvia web e sync-server) e li copre tutti: comandi e moduli
  sono distinti, e un modulo è coperto se uno dei suoi avvii è trovato. Un avvio che chiede una build la porta con
  sé. Dove un avvio non si può dare (Android senza SDK, iOS fuori da macOS) il bisogno è una lacuna con la causa.
- **La pre-mappa prima.** Ciò che la pre-mappa trova con lo strumento ufficiale di ogni build tool (`premap`: script
  npm, `[project.scripts]`, `cargo metadata`, `go list`, MSBuild, Gradle, Maven, Compose, BuildKit, la CI) è già
  preselezionato dal passo dinamico. La scatola chiede al modello, per ogni modulo di interesse, di confermare quei
  comandi, di correggerli o di aggiungere quelli che mancano (`confirmed`, `corrected`, `added`). Il contesto di ogni
  chiamata è quello del modulo: il suo manifest, i suoi ingressi, ciò che la pre-mappa ha trovato e i suoi file,
  senza il pacchetto di `daodan/ui`.
- **Le etichette** stanno in `needed/<caso>.json`, una voce per bisogno (`units`, `kind`, `surface`, `root`, `argv`,
  `port`, `declared_in`, e `build` o `prepare` dove l'avvio ne chiede uno) o per lacuna (`units`, `kind`, `why`, `at`). Si
  scrivono leggendo il progetto al commit di `source.json`, senza eseguire nulla; ogni voce cita il file e la riga, e
  un secondo lettore prova a smentirla prima che entri. Una riga di comando del prodotto si avvia come ogni altro
  modulo (la regola del proprietario, 5 dicembre 2026): il suo avvio atteso è il comando che la fa rispondere e
  uscire (`--version`, `--help`), con la build che chiede, e i suoi test sono attesi. Due modi ugualmente diretti
  di fare la stessa cosa sono due voci, e chi conta li prende come alternative.
  `build` è il comando del progetto senza il quale l'avvio non parte da un checkout con le dipendenze installate:
  una build o una generazione di codice. Installare le dipendenze non lo è. `prepare` è un'altra cosa e si conta a
  parte: il comando, scritto dal progetto, che prepara ciò che l'avvio o il test trova già pronto (`make init` di
  linkding, che crea la cartella del database; il database di tududi, con Compose). Dove il progetto lo dice solo a
  parole (il file `.env` di fiber-go-template) non c'è un comando da attendere. Un modulo ha un avvio per
  interfaccia: i suoi altri processi (un worker, uno scheduler) non sono bisogni a parte, perché la misura è per
  modulo.
- **Il punteggio.** Le regole, scritte prima del primo numero (5 dicembre 2026):
  - *Alternative.* I bisogni con lo stesso modulo, lo stesso tipo e la stessa superficie sono un gruppo: il gruppo è
    coperto quando lo è uno dei suoi bisogni. Non si contano mai i bisogni uno per uno.
  - *Coprire.* Un comando copre un bisogno se ha lo stesso tipo e la stessa cartella (`root`) e, in più, le stesse
    parole oppure cita la riga del bisogno. In un `package.json` la riga è esatta per chiunque la citi,
    perché gli script vicini sono comandi diversi. Negli altri file la riga del lettore è esatta e quella del
  modello può distare fino a `NEAR` righe. Un'etichetta con `exact_argv` richiede gli argomenti dell'invocazione,
  per esempio quando un servizio di Compose chiede sia il file base sia il file aggiuntivo.
  - *Modulo e superficie.* La pre-mappa può coprire tutti i moduli del bisogno. Una risposta che nomina solo
    alcuni dei moduli copre quelli che nomina. Un comando senza superficie vale per qualsiasi superficie.
  - *Riga di comando.* Le parole di un avvio senza superficie si confrontano senza l'ultima `--version` o `--help`
    (e il `--` che la precede): sono l'argomento che l'etichetta aggiunge per farla rispondere e uscire.
  - *Che cosa si conta.* La **completezza**: i moduli con almeno un avvio coperto sui moduli che un avvio nomina (la
    misura principale), e a parte le superfici coperte, i moduli con il test coperto, gli avvii trovati che chiedono
    una `build` e quelli che la portano, e lo stesso per il `prepare`. Un avvio che chiede una build copre il suo
    bisogno solo con quella build; il `prepare` non decide la copertura. La **pulizia**: gli avvii dati che non
    coprono un bisogno e non stanno nella cartella di un modulo di interesse, sugli avvii dati; i test dati in più non contano
    contro (il test di una libreria non è atteso, e nemmeno sbagliato). Il **costo**: chiamate, caratteri mandati e
    ricevuti. La pre-mappa e la scatola si contano insieme e ciascuna per sé.
- **I modelli.** Ogni corsa si fa con Sonnet e con Haiku, sui tredici casi: la scatola deve funzionare con un
  modello piccolo.

Criterio di successo e confronto di riferimento, scritti prima di misurare i tredici progetti:

- **La verità** è delle etichette: un modulo è di interesse se `needed/<caso>.json` lo nomina in `units` di un
  bisogno o di una lacuna. Chi etichetta decide con la definizione, leggendo il progetto, mai con i dati dello step
  1: altrimenti la misura conferma se stessa.
- **La misura principale** è la copertura degli avvii: sui moduli che un bisogno di avvio nomina, la quota per cui
  Daodan dà un avvio valido. Valido vuol dire che copre il bisogno con la regola del punteggio, nella stessa
  cartella (`root`) e con la build che il bisogno porta, dove ne porta una; nulla si esegue per dirlo. Un avvio
  nella radice copre tutti i moduli del suo bisogno. Un modulo che ha solo una lacuna di avvio (`actual`: l'app
  Android senza SDK) sta fuori dal denominatore e si conta a parte: lì la risposta giusta è la lacuna.
- **Test e build** si misurano a parte, dove le etichette li prevedono: i moduli con il loro test coperto, e gli
  avvii che chiedono una build con la build giusta.
- **Tre corse**, sugli stessi tredici casi:
  - *A, il riferimento*: tutti i moduli e i soli comandi della pre-mappa, senza modello. Non costa nulla.
  - *B*: tutti i moduli e lo step 2.
  - *C*: i moduli che lo step 1 lascia passare e lo step 2.

  B contro A dice che cosa aggiunge lo step 2. C contro B dice che cosa fa la selezione: confrontare C con A
  mescolerebbe la selezione con i comandi del modello.
- **La selezione** (step 1) si misura anche da sola: i moduli di interesse etichettati che lascia passare, con il
  90% come soglia sul totale, e i moduli irrilevanti che passa a valle (quelli che nessuna etichetta nomina).
  Come confermato il 5 dicembre 2026, C deve ridurre almeno del 25% i moduli irrilevanti sul totale rispetto a B
  e conservare almeno la stessa copertura degli avvii in ogni progetto.
- **Per progetto.** Ogni misura si riporta in una tabella, una riga per caso, così un monorepo grande pesa il
  giusto; l'insieme dei tredici sta nell'ultima riga.
- **Dove si misura.** Senza container la pre-mappa non lancia `cargo metadata`, `go list`, Gradle, Maven e MSBuild:
  lì la corsa A vale meno del vero e il modello dello step 1 giudica con meno dati. I casi toccati si contano dallo
  stato delle sorgenti della pre-mappa (`sources[].state` `not_run`) e si dicono accanto alla tabella; la corsa A
  che decide è quella con il container. Gli script npm e i servizi Compose si leggono dai file anche senza
  container.

Regole di decisione per la scatola, scritte prima della misura con il modello:

- **La base** è la corsa separata con la scatola com'è (versione 4: solo avvii e test, ogni unità che ha file), misurata
  con questo punteggio, con Sonnet e con Haiku.
- **La scatola nuova** (versione 5, `module_commands.py`) tratta tutti i moduli in B e quelli passati dallo step 1
  in C. Lega build e prepare al comando e conserva i moduli e le superfici di un comando condiviso.
  Sostituisce la base se, con ciascuno dei due modelli, la completezza non scende di più del 5% (lo scarto
  visto nella misura 2) e la pulizia sale di almeno 10 punti, oppure se la completezza sale di più del 5% e la
  pulizia non scende; a parità, vince chi riceve meno caratteri.
- **Haiku basta** se con la scatola nuova la sua completezza è entro 10 punti da quella di Sonnet e la sua pulizia
  non è più bassa di 10 punti; altrimenti si guarda dove sbaglia (moduli, superfici, porte) prima di cambiare il
  contesto.

### Corsa A: i soli comandi della pre-mappa (5 dicembre 2026, `score.py`, `results/score-premap.json`)

Provvisoria: calcolata senza container. L'ultima colonna dice, caso per caso, gli strumenti che la pre-mappa non ha
potuto lanciare (`sources[].state` `not_run`; Renovate e BuildKit, non lanciati in nessun caso, non sono ripetuti):
dove c'è `make`, `cargo`, `go`, `gradle`, `maven`, `dotnet` o `uv`, i comandi che quello strumento dichiara mancano
alla corsa, e il numero vale meno del vero. Nessun modello, nessun comando dei progetti eseguito.
`python benchmarks/box-context/score.py <work>` la ricalcola, `--check` controlla le etichette sui progetti,
`--self-check` prova le regole del punteggio.

| Caso | Moduli con l'avvio coperto | Superfici coperte | Moduli con il test coperto | Avvii dati | Avvii fuori posto | Test dati | Strumenti non lanciati |
| --- | --- | --- | --- | --- | --- | --- | --- |
| actual | 2 / 5 | 2 / 7 | 5 / 5 | 5 | 1 | 15 | compose, tsc, npm, gradle |
| biff | 0 / 1 | 0 / 1 | 0 / 1 | 0 | 0 | 0 | nessuno |
| czkawka | 0 / 4 | 0 / 4 | 0 / 4 | 0 | 0 | 0 | cargo, gradle |
| fiber-go-template | 0 / 1 | 0 / 1 | 0 / 1 | 0 | 0 | 0 | go, make |
| healthchecks | 0 / 1 | 0 / 1 | 0 / 1 | 0 | 0 | 0 | compose |
| javapoet | 0 / 0 | 0 / 0 | 0 / 0 | 0 | 0 | 0 | maven |
| linkding | 0 / 1 | 0 / 1 | 0 / 1 | 3 | 2 | 1 | compose, uv, npm, make |
| mealie | 1 / 2 | 1 / 2 | 1 / 2 | 3 | 0 | 2 | compose, uv, tsc, npm |
| otel-demo | 1 / 14 | 1 / 14 | 0 / 14 | 4 | 0 | 2 | compose, go, cargo, tsc, npm, cmake, make, gradle, dotnet |
| python-semver | 0 / 1 | 0 / 1 | 0 / 1 | 0 | 0 | 0 | make |
| simplenote-electron | 1 / 1 | 2 / 2 | 1 / 1 | 4 | 1 | 1 | compose, tsc, npm, make |
| tududi | 1 / 1 | 1 / 1 | 1 / 1 | 1 | 0 | 2 | compose, profiles, tsc, npm |
| zls | 0 / 1 | 0 / 1 | 0 / 1 | 0 | 0 | 0 | nessuno |
| **tutti** | 6 / 33 | 7 / 36 | 8 / 33 | 20 | 4 | 23 |  |

- La pre-mappa copre l'avvio di 6 moduli su 33 e il test di
  8 su 33. Sette casi non hanno nessun comando; in cinque di questi
  (`czkawka`, `fiber-go-template`, `healthchecks`, `javapoet`, `python-semver`) uno strumento non è stato lanciato:
  lì la causa può essere il container che manca, e la corsa che decide è quella con il container.
- I test coperti sono un minimo fuori da npm: un test della pre-mappa ha il runner e il posto ma non le parole, e
  il posto si porta a una riga solo in un manifest JSON. Il `pytest` che la pre-mappa dà per `linkding` e `mealie`
  (`pytest.ini`, `pyproject.toml`) non può coprire l'etichetta, che cita il `Makefile` e `mise.toml`.
- Dove c'è un `package.json` copre lo script che ha il nome dell'avvio (`start`, `dev`): di `actual` trova il client
  web ma non il sync server, la finestra Electron e la riga di comando, che partono da script con un altro nome.
- La build attesa di `simplenote-electron` (`npm run build` prima di `npm start`) e il database di `tududi` non
  arrivano: la pre-mappa non lega una build o una preparazione a un avvio.
- I moduli con solo una lacuna di avvio sono 3 (le app mobili di `actual` e di `otel-demo`).

### Grafo per modulo e corse B/C

`python benchmarks/box-context/measure_module_graph.py <work> --out benchmarks/box-context/results/module-graph.json`
misura il testo del grafo sui tredici snapshot già salvati. Sono 67 moduli, mediana 989 caratteri, massimo 106.514.
Il grafo completo supera 6.000 caratteri in 16 moduli e 24.000 in 7. La v5 limita il grafo di un prompt a 6.000
caratteri, con gli ingressi e le dipendenze tra moduli all'inizio, poi i file ordinati per PageRank e le
destinazioni raggiungibili. I dati completi si leggono nello snapshot.

Su richiesta esplicita, `python benchmarks/box-context/ask.py <work> --needed-run <base|B|C|G> --model <sonnet|haiku>`
salva una cartella `<work>/needed-<corsa>-<modello>`. Legge gli snapshot già preparati. Per ogni cartella,
`python benchmarks/box-context/score.py <work> --answers <cartella> --out <punteggio.json>` misura copertura e
costi senza chiamare il modello. Per verificare la selezione in C, aggiungere `--against <punteggio-B.json>` dello
stesso modello. La box v4 resta quella della pipeline fino all'esito della misura.

### Risultati con i modelli (5 dicembre 2026)

Le corse usano gli stessi tredici snapshot della A provvisoria. Le fonti della pre-mappa che richiedono il
container restano `not_run` come nella tabella della A. I conteggi misurano la pre-mappa unita alle risposte
della box. I file `results/score-needed-*` riportano anche i risultati per progetto, i prerequisiti e i costi
in caratteri. I tentativi interrotti per esaurimento del disco sono stati ripresi e i costi riportati
appartengono ai record usati per il punteggio.

| Modello | Corsa | Moduli con start | Moduli con test | Pulizia degli start | Chiamate | Casi parziali |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Sonnet | [base (v4)](results/score-needed-base-sonnet.json) | 13 / 33 | 20 / 33 | 68,9% | 116 | 0 |
| Sonnet | [B](results/score-needed-B-sonnet.json) | 14 / 33 | 21 / 33 | 60,9% | 212 | 0 |
| Sonnet | [C](results/score-needed-C-sonnet.json) | 14 / 33 | 19 / 33 | 66,2% | 173 | 0 |
| Haiku | [base (v4)](results/score-needed-base-haiku.json) | 13 / 33 | 20 / 33 | 76,1% | 111 | 3 |
| Haiku | [B](results/score-needed-B-haiku.json) | 12 / 33 | 20 / 33 | 71,8% | 206 | 3 |
| Haiku | [C](results/score-needed-C-haiku.json) | 11 / 33 | 17 / 33 | 72,3% | 158 | 2 |

Con Sonnet, C conserva 34 moduli rilevanti su 36 e riduce gli irrilevanti da 31 a 16 (−48,4%). Gli avvii
coperti restano 14 su 33, ma Mealie scende da 2 a 1 e Python SemVer da 1 a 0. In Mealie i moduli passati sono
gli stessi di B e la box perde lo start del backend. In Python SemVer lo step 1 esclude il modulo con la CLI.
I guadagni in OpenTelemetry Demo e ZLS compensano le due perdite nel totale. La selezione fallisce la soglia
per progetto.

Con Haiku, C conserva 33 rilevanti su 36 e riduce gli irrilevanti da 31 a 16. Perde uno start in Python SemVer
e uno in ZLS e ne guadagna uno in Linkding. In C le risposte fuori schema rendono parziali Actual e OpenTelemetry
Demo. I risultati osservati di Haiku C sono entro 10 punti da Sonnet C per copertura e pulizia. I casi parziali
impediscono di concludere il confronto tra modelli.

La selezione riduce le chiamate da B a C del 18,4% con Sonnet e del 23,3% con Haiku. C perde pulizia rispetto
alla base con entrambi i modelli. La v4 resta in uso nella pipeline.

### Perché un bisogno manca (5 dicembre 2026, `reach.py`, `results/reach.json`, `results/needed-B-sonnet-2/`)

`python benchmarks/box-context/reach.py <work> --out results/reach.json` dice, senza modello, che cosa la v5 può
mostrare di ogni gruppo di bisogni che la pre-mappa lascia scoperto: sono 54 sui tredici casi, e 7 sono persi prima
del modello, perché l'unico file che li dichiara supera `READ` (24.000 caratteri) e un file più lungo del budget non
si legge affatto: `justfile` di czkawka (34.059, i test dei quattro moduli), `build.zig` di zls (34.732, avvio e
test), `README.md` di healthchecks (25.319, l'avvio).

Una corsa B nuova con Sonnet su cinque casi (otel-demo, czkawka, mealie, biff, python-semver; 118 chiamate), con le
chiamate tenute (`ask.py` salva per ognuna il modulo, i file mostrati e la risposta: `calls`), dà la prima causa che
perde ognuno dei 33 gruppi non coperti; ogni diagnosi è stata riletta da un secondo lettore sulle risposte grezze.

| Causa | Gruppi | Dove |
| --- | ---: | --- |
| Il file scelto non si legge: i file scelti prima hanno speso il budget (`_read_unit` legge in ordine di scelta) | 10 | otel-demo 9 (`Makefile`), mealie 1 (`mise.toml`) |
| Il file è letto e il comando non è dato al modulo (`make start` è di tutti i servizi) | 5 | otel-demo |
| Il comando è dato dalla cartella del modulo, il bisogno è nella radice | 4 | czkawka 3, otel-demo 1 |
| Il comando è dato come proposta in una chiamata non ultima, e `asked` lo toglie senza dirlo | 3 | otel-demo 2, biff 1 |
| La risposta è malformata | 3 | otel-demo |
| L'etichetta o la regola della stessa cartella è più stretta della risposta (`cargo run --bin cedinia` da `cedinia/`) | 3 | czkawka |
| Il file offerto non è scelto | 2 | otel-demo 1, biff 1 |
| Parole diverse | 2 | czkawka 1, mealie 1 |
| Il modulo dice di non avere test, e ne ha | 1 | czkawka |

Altro che la corsa mostra:

- Le 9 risposte malformate sono del modello, non del parser: 8 sono chiamate a strumenti scritte come testo (`Read`,
  `Grep`, `Bash`), 7 nell'ultima chiamata del modulo, che mostra solo i file avanzati: il modello prova a rileggere
  quelli visti prima. Una è una superficie fuori dallo schema. La corsa del 5 dicembre non ne aveva.
- `check` tiene un comando per modulo, tipo e superficie: una proposta dell'ultima chiamata prende il posto di un
  comando dichiarato trovato prima (sei moduli di otel-demo, biff).
- Un test della pre-mappa non porta `argv` (`_found` copia i campi che ci sono): un test confermato non passa la
  verifica (mealie, tre scarti).
- In otel-demo `make start` senza `make build` non copre nulla: leggere il `Makefile` non basta.
- python-semver: lo step 1 lo dice `library` in tre corse su tre. Lo stack nomina `setuptools` e non `python`,
  `build-tools.json` instrada le fonti Python solo da `python`, `poetry`, `pip` e `uv`, e `[project.scripts]` non
  viene letto. Sui 37 casi del corpus con un manifest di build Python in un modulo (letti con `cases.py`, senza
  container), `python-build` non è scelto in 6 (czkawka, python-semver, atuin, elia, frogmouth, rich) e in 2 di questi
  il `pyproject.toml` dichiara `[project.scripts]` (python-semver, elia): l'avvio si perde. Gli script di
  `[tool.poetry.scripts]` e di `setup.py` non sono contati.

**Regola per verificare la correzione.** Ripetere la pre-mappa sui sei commit appena elencati con il fork fissato.
Il lettore `python-build` deve essere selezionato in tutti e sei. Per `python-semver` ed `elia` lo stack deve
riconoscere Python da un file del perimetro e la pre-mappa deve restituire, rispettivamente, gli avvii
`pysemver` ed `elia` con il riferimento a `[project.scripts]`.

Si riesegue con `modal run tests/modal_pytest.py --command "python benchmarks/box-context/measure_python_starts.py /tmp/projects"`.
Per scegliere i casi, aggiungere i loro nomi dopo `/tmp/projects`. Prima della correzione, sia per `python-semver`
sia per `elia`, mancavano la prova di Python, il lettore e l'avvio nell'input del classificatore.
[Corsa prima della correzione](https://modal.com/apps/alfio-caprino/main/ap-iDMv9dHTseicqG5kRFfIbS).

Dopo la correzione Python ha una prova su file in **6 casi su 6**. Il lettore risulta selezionato in tutti:
`ran` per python-semver, elia, frogmouth e rich; `not_needed` per czkawka e atuin, dove i manifest non
producono fatti per questo lettore. L'input del classificatore contiene `pysemver` per il modulo `semver`
ed `elia` per `elia_chat`. La pre-mappa ne indica la provenienza in `pyproject.toml#project.scripts.pysemver`
e `pyproject.toml#project.scripts.elia`. [Corsa sui sei progetti](https://modal.com/apps/alfio-caprino/main/ap-k9yxEVZBnyd7HGnP9YMW7r).

### Direzione: il sottografo del modulo al posto dei file interi (il proprietario, 5 dicembre 2026)

Il modello legge un sottografo del modulo, ricco e capillare dove serve, con le metainformazioni (stack, librerie,
build tool, toolchain, ambiente), e il testo solo attorno a una riga che il sottografo indica. Daodan ha già i dati e
gli algoritmi; oggi la v5 ne manda solo i percorsi dei file.

- **Che cosa c'è e non si manda** (inventario sui tredici snapshot): le dichiarazioni con riga (`sem_declarations`),
  le firme (`symbols`), gli archi di chiamata (`sem_references`), le esportazioni, i servizi Compose, le toolchain e
  le tecnologie (`premap.json`, `technologies.json`). `GRAPH` è tagliato a 6.000 caratteri in 15 moduli su 65, e
  solo 9 moduli hanno un ingresso.
- **Che cosa manca**: i nodi di comando. Nessuna fonte elenca i target di make fuori dal container, le ricette di
  just, gli step di `build.zig`, tutti gli script npm (la pre-mappa prende `dev`, `start`, `test`, `build`), i
  compiti di mise, gli alias di `deps.edn`. Le grammatiche tree-sitter del pacchetto fissato ci sono per make, just,
  zig, toml, yaml, json, dockerfile, markdown e clojure. zls non ha grafo del codice: i suoi 90 file Zig non sono
  nello snapshot.
- **Che cosa recupererebbe**: dei 54 gruppi, 45 hanno il comando in un compito dichiarato, 8 solo nel modello dello
  strumento (`cargo metadata`, `go list`, Gradle: nel container), 1 solo nella documentazione (healthchecks). Dei 33
  persi dalla corsa B, circa 14 tornano con il solo nodo; gli altri chiedono un arco (quale comando della radice
  avvia quale modulo, quale build chiede un avvio) o una correzione fuori dal grafo.

Regole scritte prima di toccare la scatola (il proprietario, 5 dicembre 2026):

- **Da dove viene un nodo di comando**, al meglio possibile: prima il comando del build tool nel container
  (`make -pn`, `just --dump`, `cargo metadata`); dove il container non c'è o lo strumento non ha una fonte, la lettura
  statica del file con la sua grammatica tree-sitter o il suo parser (`json`, `tomllib`), senza eseguire nulla. Il
  nodo porta la provenienza (`tool` o `static`); uno statico dà nome, riga e parole come sono scritte e non risolve
  variabili, parametri e inclusioni. Dove non c'è nessuno dei due, il bisogno resta una lacuna con la causa.
- **Che cosa si legge per primo**: lo stack, i build tool e le toolchain del modulo sono noti prima di chiedere
  (`stack.json`, `technologies.json`, il grafo dei moduli), e dicono quali sono i file principali di ogni strumento
  (il `Makefile` di make, il `justfile` di just, il `package.json` di npm, il `pyproject.toml` di Python, il file
  Compose). Quei file hanno la precedenza: i loro nodi di comando entrano nel sottografo prima di ogni altro file,
  del modulo e delle cartelle sopra, e non li sceglie il modello.
- **Quali formati entrano** (niente overfitting): un formato riceve una lettura solo se i comandi di riferimento
  del corpus lo citano in più di un progetto. Su 238 casi: `package.json` 107, Compose 70, `Makefile` 59,
  `pyproject.toml` 27, Taskfile 6, `mise.toml` 5, `justfile` 3, `tox.ini` 3. `deps.edn` e `build.zig` sono in un
  caso solo: restano lacune (biff, zls).
- **Quando la scatola a sottografo sostituisce la v4**: la stessa regola della v5 (con Sonnet e con Haiku, la
  completezza non scende di più del 5% e la pulizia sale di almeno 10 punti, oppure la completezza sale di più del 5%
  e la pulizia non scende), e in più i caratteri mandati non superano quelli della v4. Il testo ripetuto identico
  fra i moduli di un progetto (i README della radice, in testa a ogni testo: un prefisso che un motore con cache
  paga una volta) si conta a parte: il confronto con la v4 è sui caratteri non ripetuti, e quelli ripetuti si
  riportano accanto (`repeated` in `measure_module_graph.py` e nel costo di `ask.py`: la somma dei prefissi meno
  uno per progetto; con la v6 anche il testo del modulo che una seconda chiamata rimanda uguale, mentre le righe
  sotto `READ` e `SO FAR` sono non ripetute). Si misura sui tredici casi senza container e poi su Modal con il container; i nodi di comando
  si misurano prima da soli, senza modello, con `reach.py`: quanti dei 54 gruppi hanno il loro comando in un nodo.

Regola di decisione dei nodi, scritta prima della misura: passano se almeno 40 dei 54 gruppi hanno il comando in un
nodo (`in_node`), ognuno di quelli è nel testo del suo modulo con le sue righe (`shown: full`), ogni build che
serve è mostrata, il testo più lungo non supera 12.000 caratteri e la somma non supera 500.000. (Le due soglie sui
caratteri valgono per il testo senza prosa misurato qui sotto; con i tre livelli della v6 le sostituisce la regola
di dimensione scritta in «Tre livelli».)

Misura (5 dicembre 2026, senza modello e senza container):
`python benchmarks/box-context/reach.py <work> --out benchmarks/box-context/results/reach-nodes.json` e
`python benchmarks/box-context/measure_module_graph.py <work> --out benchmarks/box-context/results/module-text.json`.

| Misura | Risultato |
| --- | --- |
| Nodi statici letti | 522 |
| Gruppi con il comando in un nodo | 40 / 54 |
| Di questi, mostrati con le righe / solo per nome | 40 / 0 |
| Build necessarie mostrate | 13 / 13 |
| Testo per modulo (67) | mediana 7.073, p90 9.918, massimo 11.073, somma 462.237 caratteri |

I 14 gruppi senza nodo: `deps.edn` 2 e `build.zig` 2 (lacune decise), 8 convenzioni di strumento e manifest (cargo,
go, gradle, dotnet, un `bin` di `package.json`) che arrivano dalla pre-mappa nel container, 2 di `healthchecks`
(README e CI). `results/reach.json` e `results/module-graph.json` sono le misure della v5.

### La scatola v6: una chiamata per modulo, la risposta nomina un nodo (5 dicembre 2026)

`daodan/core/delegated_tasks/module_commands.py`, versione 6; la v4 resta quella della pipeline fino alla corsa con i modelli.

- **Una chiamata per modulo**, sul testo che Daodan costruisce (`prepared`, `module_graph.text`): nessuna scelta di
  file, nessun pezzo, nessun `LAST`. Una seconda solo se la risposta chiede di leggere (sotto).
- **La risposta nomina un nodo** (`node`: `<file>:<nome>` o un id di `FOUND`) e le parole che il nodo lascia aperte
  (`args`). Cartella, parole e posto li mette `check` dal nodo, qualunque cosa il modello scriva; un nodo che non è
  del modulo cade con la sua lacuna. Senza nodo resta la riga citata o la proposta, come nella v5.
- **Lo stato non è del modello**: `premap_id` è quello della risposta o il fatto del nodo; nessuno è `added`, la
  stessa invocazione `confirmed`, un'altra `corrected`. Un test della pre-mappa senza `argv` ha le parole del suo
  `runner` e dei suoi `args`.
- **Per modulo, tipo e interfaccia resta il comando meglio fondato**: nodo, poi riga citata, poi proposta; a pari
  grado il primo.

Misura senza modello: `check` sulle risposte fisse della specifica, sugli snapshot veri (`tests/test_module_commands.py`
porta gli stessi casi su un progetto di prova).

| Risposta | Comando che resta |
| --- | --- |
| otel-demo `payment`: `Makefile:start`, `premap_id` `starts:2`, build `Makefile:build` | `make start` da `.`, `Makefile:313`, `corrected`; build `make build`, `Makefile:177` |
| otel-demo `payment`: `Makefile:nope` | nessuno: `box_commands_dropped` |
| otel-demo `payment`: una proposta successiva per la stessa interfaccia | nessuno: resta `make start` |
| czkawka `krokiet`: `justfile:run` con `args` `["krokiet"]` | `just run krokiet` da `.`, `justfile:42`, `added` |
| czkawka `krokiet`: `justfile:test` | `just test` da `.`, `justfile:333`, `added` |

#### Tre livelli, prosa a richiesta, riga di `runnable` (il proprietario, 5 dicembre 2026, dopo la specifica)

Daodan raccoglie, il modello giudica e completa. Queste regole prevalgono sulla specifica dove differiscono.

1. **Tre livelli.** Sorgenti: mai interi, la mappa del grafo (`SKELETON`, ingressi, archi). File dei build tool: il
   grafo dei nodi di comando; i nodi dei file del modulo hanno tutte le righe, intere, fuori da `NODE_CHARS` ed entro
   il limite della chiamata (oltre, il nodo resta un nome sotto `also:`, con la lacuna, e si può chiedere); quelli
   delle cartelle sopra tengono il taglio. Prosa e ambiente: interi. Ogni modulo riceve i `README*` della radice,
   di ogni cartella sopra e della sua, con le righe numerate (`percorso:riga`, citabile con `node` null); quelli
   della radice sono in testa e identici per tutti i moduli del progetto: li limita solo il limite della chiamata,
   mai lo spazio che resta al singolo modulo. Un comando citato da un file di prosa passa solo se le righe citate
   scrivono le sue parole (`argv`), oltre a `has`. Poi i file d'ambiente di esempio (`env_files.example`:
   `.env.example`, `.env.sample`...) interi. Scelta aperta del proprietario: un `.env` vero è solo nominato
   (`ENV:`), senza i nomi delle variabili che la regola chiede, perché Daodan lo apre solo nel container e gli
   snapshot senza container non li hanno (lacuna `box_evidence_partial` con i file). I modelli d'ambiente con
   un altro nome (`template.env`, `example.env`, `TEMPLATE.config.env`: mealie, simplenote-electron, biff) li
   riconosce dal 6 dicembre `env_files.py` («File d'ambiente», sotto).
2. **Altra prosa a richiesta.** Gli altri file di prosa di quelle cartelle sono un elenco (`PROSE:`, percorso e
   dimensione): quali contano lo decide il modello, non un elenco di nomi. La risposta ha `read`
   (`{path, from, to}`): un file di `PROSE`, un file di comandi (le righe di un nodo tagliato o solo nominato), o un
   sorgente di `SKELETON` (200 righe per file a chiamata; una riga già data non si ridà). Se e solo se `read` dà qualcosa, il modulo ha una seconda
   chiamata: lo stesso testo, le righe chieste sotto `READ` e i comandi della prima come `SO FAR`; la seconda
   risposta sostituisce la prima, e una terza non c'è. Una richiesta fuori dall'elenco cade con la lacuna
   `box_read_dropped`.
3. **Nessun tetto per file sui README.** Vale solo il limite della chiamata (`CALL_CHARS`, 60.000 caratteri): ciò che
   non entra resta fuori con la lacuna che lo nomina, e si può ancora chiedere.
4. **Riga di `runnable`.** Ogni modulo mostra i nomi dei nodi di comando dei suoi file (`commands`, al massimo 20):
   una libreria con una riga di comando dichiarata non è giudicata dal solo stack (python-semver: `library` 3 corse
   su 3). `runnable` è alla versione 4.

Che cosa è prosa lo dice il catalogo di Linguist che Daodan già porta (`formats.detection`: tipo `prose`, cioè
Markdown, reStructuredText, AsciiDoc, testo), più un `README` senza estensione. Lo snapshot non lo sa: a questi
file non dà una lingua.

Misura (senza modello, stessi comandi di sopra; rifatta il 6 dicembre 2026 dopo «File d'ambiente», che aggiunge 837
caratteri al testo del 5 dicembre, quello delle corse con i modelli):

| Misura | Risultato |
| --- | --- |
| Gruppi con il comando in un nodo, mostrati con le righe | 40 / 54, 40 |
| Degli altri 14, con il comando in un README dato intero (`in_prose`) | 3 (healthchecks 2, otel-demo `shipping`) |
| Build necessarie mostrate | 13 / 13 |
| Testo delle prime chiamate (67) | 1.318.414 caratteri: 556.705 ripetuti, 761.709 non ripetuti |
| Di cui README, ambiente ed elenco `PROSE` | 808.527 |
| Testo per modulo | mediana 22.048, p90 28.787, massimo 45.805; nessuno oltre 60.000, nessun file lasciato fuori |

| Caso | Moduli | Testo | Ripetuto | README, ambiente, elenco | Chiamata più lunga |
| --- | --- | --- | --- | --- | --- |
| actual | 17 | 201.541 | 75.456 | 106.598 | 21.185 |
| biff | 1 | 6.076 | 0 | 5.965 | 6.076 |
| czkawka | 15 | 396.591 | 223.370 | 263.656 | 44.955 |
| fiber-go-template | 1 | 10.306 | 0 | 5.916 | 10.306 |
| healthchecks | 1 | 30.918 | 0 | 28.329 | 30.918 |
| javapoet | 1 | 35.864 | 0 | 33.731 | 35.864 |
| linkding | 2 | 25.001 | 5.128 | 17.818 | 12.674 |
| mealie | 3 | 38.900 | 13.158 | 20.696 | 14.366 |
| otel-demo | 20 | 494.821 | 232.921 | 277.733 | 45.805 |
| python-semver | 1 | 6.546 | 0 | 4.143 | 6.546 |
| simplenote-electron | 3 | 29.699 | 6.672 | 10.392 | 10.850 |
| tududi | 1 | 39.196 | 0 | 30.756 | 39.196 |
| zls | 1 | 2.955 | 0 | 2.794 | 2.955 |

Regola di dimensione, scritta prima della corsa con i modelli (sostituisce le soglie 12.000 e 500.000, che valevano
per il testo senza prosa): nessuna chiamata supera `CALL_CHARS`; i caratteri mandati non ripetuti (istruzione e
schema di ogni chiamata, testo delle prime chiamate meno i prefissi ripetuti, righe `READ` e `SO FAR` delle
seconde) non superano quelli mandati dalla v4 con lo stesso modello; i ripetuti (i prefissi e il testo che una
seconda chiamata rimanda) si riportano accanto e non entrano nel confronto. `ask.py` li conta così (`repeated`).

L'istruzione è 3.119 caratteri e, come la legge il motore (`boxes.instruction`), con lo schema 6.190: le 67 prime
chiamate mandano 1.733.144 caratteri, 1.176.439 senza i ripetuti (la v4 1.287.085 con Sonnet, 1.183.790 con Haiku).
Il margine su Haiku è 7.351 caratteri: ogni seconda chiamata ne consuma 6.190 più le righe che chiede, quindi con
Haiku la regola regge una seconda chiamata e non due; si vede nella corsa. La corsa con i
modelli è `ask.py <work> --needed-run G --model <modello>` (tutti i moduli, come B), solo su richiesta.

### Risultati della v6 con i modelli (5 dicembre 2026, `results/score-needed-G-*.json`, `results/needed-G-*/`)

`ask.py <work> --needed-run G --model <sonnet|haiku>` sui tredici casi, tutti i moduli, senza container; la base è
la v4 della tabella sopra.

| Modello | Corsa | Moduli con start | Moduli con test | Pulizia degli start | Chiamate | Caratteri non ripetuti | Ripetuti |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sonnet | base (v4) | 13 / 33 | 20 / 33 | 68,9% | 116 | 1.287.085 | – |
| Sonnet | G (v6) | 14 / 33 | 23 / 33 | 50,9% | 69 | 1.190.580 | 565.736 |
| Haiku | base (v4) | 13 / 33 | 20 / 33 | 76,1% | 111 | 1.183.790 | – |
| Haiku | G (v6) | 14 / 33 | 22 / 33 | 51,8% | 73 | 1.258.766 | 664.929 |

Con la regola scritta la v6 non sostituisce la v4: la completezza sale di un modulo (meno del 5%) e la pulizia
scende; con Haiku i caratteri non ripetuti superano quelli della v4. Nessuna risposta malformata con Sonnet, un caso
parziale con Haiku (czkawka); le chiamate scendono del 40%.

Che cosa cambia per caso: healthchecks passa da 0 a 1 avvio (il README intero), czkawka da 0 a 1 avvio e da 0 a 3-4
moduli con il test, mealie scende da 2 a 1 avvio e biff perde il test. otel-demo resta a 4 su 14 e porta la pulizia
giù (10 avvii in più contro 2): la v6 dà a ogni servizio `docker compose up <servizio>` dalla radice con
`docker compose build <servizio>`, mentre l'etichetta attende `make start` con `make build`, e un avvio nella radice
che non copre un bisogno conta come fuori posto. Questi sono i risultati con le etichette originali.

### Avvii per servizio in otel-demo (6 dicembre 2026)

Ogni servizio di interesse con una build nel modello Compose può coprire il proprio avvio con la coppia
`docker compose build <servizio>` e `docker compose up <servizio>`, dalla radice. Il Dockerfile del servizio
collega il comando al suo modulo. Per `accounting` e `fraud-detection` entrambe le invocazioni portano
`-f compose.yaml -f compose.full.yaml`: il secondo file aggiunge i servizi e il primo definisce parte delle
loro dipendenze. I test già dichiarati per servizio restano accanto al modulo che verificano, compresi quelli
di `cart` nella soluzione .NET. [Compose](https://github.com/open-telemetry/opentelemetry-demo/blob/b825c7c257268081dcfeff52d0f053fce1ef2561/compose.yaml) · [File aggiuntivo](https://github.com/open-telemetry/opentelemetry-demo/blob/b825c7c257268081dcfeff52d0f053fce1ef2561/compose.full.yaml#L4-L8)

Su Modal, `cases.py /tmp/otel-module-scores otel-demo` prepara la pre-mappa con `DAODAN_CONTAINER=off`.
`score.py --check /tmp/otel-module-scores otel-demo` verifica le 31 etichette e le 3 lacune. Per ciascun modello,
`score.py --answers benchmarks/box-context/results/needed-G-<modello> /tmp/otel-module-scores otel-demo`
ricalcola le risposte salvate. [Risultati](results/score-otel-service-commands.json) · [Corsa Modal](https://modal.com/apps/alfio-caprino/main/ap-AccbzNFpxJYKwtJn1GCACM)

| Modello | Avvii di otel-demo | Avvii fuori posto in otel-demo | Avvii sui 13 casi | Pulizia sui 13 casi |
| --- | ---: | ---: | ---: | ---: |
| Sonnet | 4 → 8 / 14 | 10 → 3 | 14 → 18 / 33 | 50,9% → 63,2% |
| Haiku | 4 → 6 / 14 | 9 → 4 | 14 → 16 / 33 | 51,8% → 60,7% |

Il totale sostituisce la sola riga di `otel-demo` nelle corse v6 già archiviate. Per `cart`, Sonnet dà sia l'avvio
sia la build mirata. Haiku dà l'avvio e lascia la build da trovare. I punteggi dei test restano quelli delle corse
originali. Il ricalcolo misura le proposte statiche, con l'esecuzione dei servizi ancora da verificare. Della v4 sono
archiviati i punteggi, quindi il confronto con le stesse etichette richiede le risposte grezze della v4.

### Corsa 7 con gli strumenti nativi

La scatola è la v6 del commit `93cb962c2`. La misura usa i tredici checkout fissati in `cases.CASES` e le stesse
etichette, compresi gli avvii per servizio di otel-demo. Il controllo e la corsa nativa usano lo stesso percorso della
pipeline fino a `find_entry_points`. Il controllo imposta `DAODAN_CONTAINER=off`. La corsa nativa lascia attivi gli
strumenti nella pre-mappa. Entrambe lasciano spenti avvii, esecuzione dei test e chiamate al modello.

Il punteggio della pre-mappa misura avvii, test, build e proposte fuori posto. La misura del contesto dice quali
bisogni ancora scoperti hanno un nodo citabile e quali build richieste sono mostrate. I risultati registrano gli
strumenti saltati e i problemi delle etichette. Un cambio di nome del modulo diventa un problema visibile nel
confronto e richiede una verifica sul checkout.

Prima di pagare una nuova corsa G, confrontare i due risultati. Si passa a Sonnet se la corsa nativa aggiunge un
avvio o un test corretto, oppure rende citabile un nuovo comando o una build richiesta per un bisogno scoperto.
La misura con il modello riusa la pre-mappa nativa e il punteggio v6. Haiku serve a confermare il risultato se il
primo giro mostra un miglioramento. Le regole di promozione della scatola restano quelle del confronto v4/v6.

```sh
modal run tests/modal_engine_pytest.py --command "python benchmarks/box-context/native.py /tmp/corsa7-native --out benchmarks/box-context/results/run7-native.json" --fetch benchmarks/box-context/results/run7-native.json
modal run tests/modal_engine_pytest.py --command "python benchmarks/box-context/native.py /tmp/corsa7-control --control --out benchmarks/box-context/results/run7-control.json" --fetch benchmarks/box-context/results/run7-control.json
```

**Risultato della corsa 7**. Entrambe le prove hanno completato 13 progetti senza problemi nelle etichette.

| Misura | Controllo | Strumenti nativi |
|---|---:|---:|
| Moduli con avvio coperto dalla pre-mappa | 7 / 33 | 7 / 33 |
| Moduli con test coperto dalla pre-mappa | 8 / 33 | 8 / 33 |
| Bisogni ancora scoperti mostrati in un nodo | 39 / 53 | 39 / 53 |
| Nodi disponibili nella scatola | 522 | 547 |
| Avvii fuori posto sul totale riportato | 4 / 21 | 39 / 71 |

Nessun nuovo comando o build richiesta diventa citabile per i bisogni scoperti. Il criterio per passare a Sonnet
quindi non scatta. Il totale nativo include 36 piani immagine privi di `argv`, di cui 29 in otel-demo. Il punteggio
conta anche questi record fra gli avvii. Il prossimo confronto deve riconoscere la build e l'avvio Compose del
singolo servizio prima di attribuire un effetto sulla pulizia ai comandi proposti.
[Controllo](results/run7-control.json) · [Corsa nativa](results/run7-native.json) · [Dettaglio dei piani immagine](results/run7-native-starts.json) · [Modal, controllo](https://modal.com/apps/alfio-caprino/main/ap-1nJ9mNEMnxk5c65vhWF01P) · [Modal, corsa nativa](https://modal.com/apps/alfio-caprino/main/ap-WIQV2tXBzJouuy9bETKxJV)

Per `cart`, l'input della scatola contiene il nodo `docker compose up cart`. L'etichetta richiede anche il comando
`docker compose build cart`, che l'input non mostra come nodo. Il punteggio lascia quindi scoperta questa via.

#### Ripetizione con le build Compose per servizio

Prima della misura, la prova richiede che il comando di build venga dal modello di Compose e BuildKit. La riga
`build:` del servizio dà la fonte quando è disponibile. Il Dockerfile risolto lega i due comandi allo stesso
modulo e la cartella di invocazione resta quella di Compose. Le etichette restano quelle della corsa 7.
Si verificano `cart` di otel-demo e `web` di awesome-compose/Flask, poi si ripete la misura dei 13 casi.
Per la via `docker compose up cart`, `build_in_node` deve risultare vero.

```sh
modal run tests/modal_engine_pytest.py --command "python benchmarks/box-context/native.py /tmp/corsa7-compose --jobs 3 --out benchmarks/box-context/results/run7-native-compose.json" --fetch benchmarks/box-context/results/run7-native-compose.json
```

Su Modal sono passati 140 test, con uno saltato. La scatola cita entrambi i comandi Compose di `cart` e di `web`
di awesome-compose/Flask. I comandi di `checkout` non sono citabili per `cart`. Daodan ha costruito l'immagine
di `web` con BuildKit e ne ha verificato la porta 8000 nel container. Per `cart` la prova riguarda l'assegnazione
e la citazione dei comandi. [Evidenza delle due prove](results/compose-build-nodes-real.json) · [Test su Modal](https://modal.com/apps/alfio-caprino/main/ap-JBeJKrVYDMdfo1up4tFN7d)

La ripetizione ha misurato gli stessi 13 commit, con zero problemi nelle etichette.

| Misura | Prima | Con build Compose per servizio |
|---|---:|---:|
| Moduli con avvio coperto dalla pre-mappa | 7 / 33 | 7 / 33 |
| Moduli con test coperto dalla pre-mappa | 8 / 33 | 8 / 33 |
| Bisogni ancora scoperti mostrati in un nodo | 39 / 53 | 39 / 53 |
| Nodi disponibili nella scatola | 547 | 566 |
| Alternative con build richiesta citabile | 24 | 35 |

Le 11 alternative aggiunte sono tutte di otel-demo. Le corrispondenze per singoli comandi e build citabili salgono
da 93 a 104 e includono tutte le 93 precedenti. Per `cart`, `docker compose up cart`
ha ora `build_in_node: true` con il nodo `compose.yaml:build:cart`. La misura arriva all'input della v6 e
soddisfa il criterio per provare Sonnet. Questa ripetizione ha usato zero chiamate al modello.
[Risultati completi](results/run7-native-compose.json) · [Corsa su Modal](https://modal.com/apps/alfio-caprino/main/ap-zqUP26Mkzrhhz9va1yBOsw)

#### Avvio reale di Cart su Modal

La prova usa il commit `b825c7c257268081dcfeff52d0f053fce1ef2561` di OpenTelemetry Demo. BuildKit costruisce
lo stadio finale del Dockerfile originale. Daodan avvia Cart con Valkey e Flagd. Il client gRPC incluso
nell'immagine interroga `oteldemo.CartService` sulla porta 7070 da un secondo container del pod. L'esito
richiede `status: SERVING`, codice di uscita 0 e le due dipendenze pronte.

Il piano automatico è ancora bloccato. Compose rifiuta i segnaposto che la pre-mappa usa per proteggere i
valori del `.env` nei campi porta. Il fallback BuildKit riconosce il Dockerfile, ma non contiene il cablaggio di
runtime. La prova passa quel cablaggio al container di Daodan usando le immagini pubblicate di Valkey e Flagd
e il `.env` tracciato. La verifica riguarda l'RPC di salute e lascia fuori l'esportazione della telemetria.
[Risultati](results/otel-cart-grpc.json) · [Prova su Modal, 1 test in 63 s](https://modal.com/apps/alfio-caprino/main/ap-NhHaSZ2VsOEP3GMNatOoBy) · [Dockerfile di Cart](https://github.com/open-telemetry/opentelemetry-demo/blob/b825c7c257268081dcfeff52d0f053fce1ef2561/src/cart/src/Dockerfile)

```sh
modal run tests/modal_engine_pytest.py --smoke BUILD_TOOLS --args "tests/test_real_native_task_tools.py::test_real_otel_cart_builds_and_answers_grpc -q --tb=short" --report benchmarks/box-context/results/otel-cart-grpc.json
```

### Nodi di comando dagli strumenti nel container

La prova vale se il record conserva il nome e la cartella da cui invocare il comando, attribuisce gli include
al file che li dichiara e lascia intatto il checkout. Entrambe le scatole devono leggere la stessa pre-mappa.

| Strumento | Prova |
| --- | --- |
| GNU Make | Il database già raccolto espone un target calcolato e un prerequisito dopo `\|`. L'espansione che crea un file lascia il segno solo nella copia. |
| Just | Il dump JSON espone una ricetta importata e la ricetta qualificata di un sottomodulo. Il dump appiattisce gli import, quindi la riga d'origine può mancare. |
| Mise | La lista JSON espone i task con il file e i nomi delle loro dipendenze. |
| Task | La lista JSON espone un task incluso con il suo nome qualificato e conserva la riga del file incluso. |

`modal run tests/modal_engine_pytest.py --smoke PREMAP --args "tests/test_native_command_nodes.py -q"`
riesegue la prova col motore di Daodan, con una configurazione alla radice e una annidata. Il test copre anche
un include cambiato dopo lo snapshot, le analisi prive del record nativo e la resa del suo identificativo
nella scatola dei comandi. I testi delle ricette provengono dalle dichiarazioni originali, prima delle espansioni.

### File d'ambiente: trovarli e riconoscerli (6 dicembre 2026, `measure_env_files.py`, `results/env-files.json`)

Il proprietario: i file d'ambiente vanno letti tutti, e serve un meccanismo che li riconosca; Daodan ha già in casa
ciò che serve. `daodan/core/env_files.py` li trova tra i file che Git traccia e li riconosce dal nome, senza aprirne
nessuno: è un file d'ambiente quello che Linguist chiama `Dotenv` (il catalogo del riconoscitore, `daodan/formats`:
`.env`, i nomi che elenca, ogni `*.env`) o che il registro vieta come `.env.*` (che tiene anche i nomi che Linguist
non elenca, `.env.docker`). È un esempio pubblicato un nome `.env.*` la cui ultima parte è `example`, `sample`,
`template` o `dist` (regola invariata), o un nome `*.env` con una di quelle parole prima del suffisso.

Una sola regola per tutto Daodan (il proprietario, 6 dicembre 2026: «un modulo ad hoc»; l'importante è che i valori
non li veda il modello). Prima le regole erano quattro e non vedevano gli stessi file: il container (`.env`,
`.env.*`), il passo dinamico (gli esempi `.env.*`), `review_guard` (anche `*.env`) e la scatola. Un `*.env` vero
(`netbox.env`, `docker-compose.env` di paperless-ngx) entrava nel container come un file qualunque: nessun
segnaposto, nessuna maschera, quindi i suoi valori potevano finire nei log che il modello legge. Ora
`env_files.PATTERNS` (`.env`, `.env.*`, `*.env`) è l'unico elenco: lo usano l'host (`recognised`, `example`), la
copia del container (`container.carried`), la shell che mette i segnaposto (`find_files` in `container.named`), il
lettore dei valori (`container.RESOLVE`), il passo dinamico e `review_guard`. Il codice del progetto nel container
riceve i valori dove serve per avviare, costruire e testare (`container.filled`), come già per `.env`.

Regola di decisione, scritta prima della misura: un segno riceve codice solo se trova, in più di un progetto, file
che gli altri segni non trovano.

`python benchmarks/box-context/measure_env_files.py <work> <work-python> --out results/env-files.json`, sui tredici
casi e sui 33 progetti Python del corpus (46):

| Misura | Risultato |
| --- | --- |
| Progetti con file d'ambiente tracciati | 19 / 46 |
| File trovati | 41: 30 dal nome del registro, 11 solo da Linguist (`*.env`, 7 progetti) |
| Esempi | 20, di cui 4 da una parola di un nome `*.env` (biff, mealie, simplenote-electron) |
| File dichiarati da `env_file:` di Compose o da `--env-file`, già trovati dal nome | 4 |
| Dichiarati, tracciati e non riconosciuti dal nome | 0 |
| Dichiarati che il progetto non porta | 6, in 5 progetti (healthchecks, linkding, tududi, paperless-ngx, polar) |
| Altri file che il contenuto direbbe d'ambiente (`shaped`) | 13: 3 lo sono, 10 no |

- La dichiarazione non è un segno per riconoscere: non trova nessun file tracciato in più. Dice però che un avvio
  chiede un file che il progetto non porta (`.env` accanto a `.env.sample`): `env_file` entra tra le righe del nodo
  di un servizio Compose (`command_nodes.COMPOSE_KEYS`), accanto all'esempio dato intero.
- Un riconoscimento dal contenuto non entra. `shaped` conta i file tracciati, non riconosciuti dal nome, che la
  grammatica della shell legge come sole assegnazioni di variabili (ciò che un file d'ambiente è per la shell che lo
  carica): sono 13. Tre sono file d'ambiente, ognuno di un tipo e in un progetto diverso (`.flaskenv` di ctfd,
  `paperless.conf.example`, `.buildkite/shared-pipeline-vars` di simplenote-electron); dieci no (sei
  `*-wrapper.properties` di Gradle e Maven, tre file di requisiti di pip, `.codex_sdk`). Il contenuto da solo
  sbaglierebbe dieci volte su tredici, e i tre veri non hanno un segno in comune.
- Lacune, ognuna in un solo progetto e quindi senza codice: `.flaskenv` (ctfd), `dev/secrets.env.template` (polar),
  gli esempi con la parola dentro una parte del nome (`sample_base.env`, posting: trattati da veri, solo nominati).
- Resta la scelta aperta: un file vero è nominato (`ENV:`) e non aperto; nomi e valori li dà il container.
- Valutato python-dotenv: legge le variabili di un file, quindi lo apre; qui serve solo dire quali file lo sono.
- Sul testo della v6: 837 caratteri in più (mealie 662 per `frontend/template.env`, 175 per le righe `env_file` di
  healthchecks, linkding e tududi); `reach.py` non cambia (40 gruppi su 54 in un nodo).

#### Che cosa dà Compose stesso (6 dicembre 2026, su Modal, `compose_env.py`, `results/compose-env.json`)

Vale solo dove c'è Compose: 7 dei 19 progetti con file d'ambiente ne dichiarano uno a Compose o con `--env-file`;
negli altri 12 lo carica la libreria o il framework dell'app, per convenzione, e nessuno strumento unico lo dice.

`docker-compose -f <file> config --format json` (5.6.1, senza motore) sui 13 file Compose dei cinque progetti che
nominano un `env_file`:

| Esito | File |
| --- | --- |
| Risponde così com'è | 7: sei di paperless-ngx (file tracciato), `docker-compose.dev.yml` di tududi (`required: false`) |
| Rifiuta: il file d'ambiente non c'è | 4: healthchecks, linkding, polar, `docker-compose.portainer.yml` di paperless-ngx |
| Rifiuta: una variabile obbligatoria senza valore | 2, di tududi (`DB_PASSWORD`) |
| Dei 4, con un solo esempio accanto: risponde dopo averlo copiato al nome mancante | 3 su 3 (healthchecks, linkding, polar) |

- Compose non restituisce il legame col file: nel modello `env_file` è vuoto per ogni servizio e le variabili del
  file stanno in `environment` (85 nomi per `web` di healthchecks, 20 per linkding, 75-77 per polar). Il legame
  scritto resta quello che legge il parser (la riga `env_file` del nodo).
- Un file d'ambiente che manca ferma Compose stesso: senza copiare l'esempio non c'è né il modello né l'avvio. La
  copia `esempio → nome mancante` è quindi un passo di preparazione vero, provato su tre progetti.
- tududi non risponde nemmeno con l'esempio: `DB_PASSWORD` va scelto da chi avvia, e solo il file Compose lo dice.

### Fase A: tutti i bisogni dei tredici casi (6 dicembre 2026)

Obiettivo: 33 / 33 moduli con l'avvio (con la build che chiede) e 33 / 33 con il test, con Sonnet e con Haiku,
sugli snapshot della pre-mappa nativa, con pulizia e caratteri non ripetuti entro le regole v4 → v6 e nessun
problema nelle etichette. Si parte da 18 / 33 avvii e 23 / 33 test (Sonnet, v6, con gli avvii per servizio di
otel-demo). Ogni cambio è un meccanismo per una classe di progetti, senza nomi dei casi.

1. **Punteggio e superficie.** Per un avvio senza superficie `same` toglie `--help` o `--version` (e il `--`
   prima) dalle parole di entrambe le parti: sono due modi di far rispondere e uscire lo stesso comando. L'istruzione
   v6 dice che un backend o un'API senza interfaccia propria ha `surface` null anche quando la pagina di un altro
   modulo lo chiama.
2. **Compose a più file.** Un file Compose accanto al primario della sua cartella (che non è il suo override) si
   legge con `docker compose config` due volte: da solo e dopo il primario. Se Compose lo accetta da solo è un file a
   sé e il nodo lo nomina da solo; altrimenti è uno strato e i nodi dei servizi che aggiunge portano
   `-f <primario> -f <secondario>`, mentre un servizio che solo modifica resta del primario (`compose._layer`).
   L'helper di BuildKit legge lo stesso insieme di file (`--compose <file>...`) e dà la build di quei servizi con le
   stesse parole. Che un file sia uno strato lo dice Compose, non il nome: `docker-compose.dev.yml` di tududi e
   `docker/docker-compose.dev.yml` di mealie sono file a sé, `compose.full.yaml` di otel-demo non regge da solo.
   Il lettore statico resta file per file.
3. **File di build senza nodi.** `MANIFESTS:` elenca, con percorso e dimensione, i file dell'unità che sono un
   manifest di un modulo del grafo o un file di build per nome (il registro dei formati: `deps.edn`, `build.zig`,
   `Dockerfile`...) e da cui non viene nessun nodo mostrato. Si chiedono con `read`, come `PROSE`; fuori elenco
   `box_read_dropped`.
4. **Monorepo e test di workspace.**
   - Una parola di un nodo che è il nome di un altro nodo dello stesso file, o un modello `*` che lo prende, è un arco
     (`npm-run-all --parallel 'start:*'`); il valore di un'opzione `--nome=valore` può nominare il modulo
     (`--scope=@pacchetto`); un nodo che in due passi esegue un nodo che nomina il modulo porta `*` anche lui, con le
     sue righe (ricerca in ampiezza sugli archi rovesciati). Valutato: nessuno strumento ufficiale dà il grafo degli
     script npm; le parole di un comando non hanno grammatica.
   - .NET: un progetto con un `PackageReference` a `Microsoft.NET.Test.Sdk` (valutato da MSBuild) dà `dotnet test`
     nella cartella più vicina, alla sua o sopra, che ha un solo file di soluzione, citato come luogo; senza, nella
     sua. Valutato `IsTestProject`: lo imposta il pacchetto, che una valutazione senza restore non importa.
   - Cargo: ogni workspace dà `cargo test` dalla sua radice, con `--workspace` se ha più membri.
   - L'istruzione v6: un test di una cartella sopra che esercita tutto il progetto è il test di un modulo senza un
     test proprio. `runnable` v5: un modulo con un ingresso (un binario, uno script di console, un servizio) si avvia.
   - L'istruzione v6 scende a 3.151 caratteri (3.231 al commit `896dc07`), così il testo nuovo non pesa sui
     caratteri non ripetuti.

Regole di decisione, scritte prima di ogni misura:

- **Passo 1**: ricalcolo delle risposte G salvate, nessun modello. `zls` passa a 1 / 1 avvio, 1 / 1 build e
  1 / 1 test; nessun caso perde un avvio, un test o una build.
- **Passo 2**: corsa nativa su Modal (`native.py`). Per `Accounting` e `fraud-detection` `in_node` e `build_in_node`
  sono veri, i problemi delle etichette sono 0 e nessun bisogno mostrato in un nodo smette di esserlo.
- **Passi 3 e 4**: entrano se, con Sonnet sulla G nativa, nessun caso perde avvii o test rispetto alla G di partenza
  ricalcolata con il passo 1, e i caratteri non ripetuti restano entro quelli della v4 dello stesso modello. Haiku
  conferma con le regole «Haiku basta» sopra.
- **Selezione C**: le soglie di sopra, contro la B dello stesso modello: almeno il 25% di irrilevanti in meno, il 90%
  dei rilevanti, nessun progetto con meno avvii.
- **Etichette**: alternative trovate, applicate con l'approvazione del proprietario (6 dicembre 2026). In
  `needed/czkawka.json`, voce `czkawka_cli`, oltre a `czkawka_cli/Cargo.toml:1`: `cargo run --bin czkawka_cli --
  --version` a `justfile:43`, come gli altri tre binari, e `cargo run --release --bin czkawka_cli -- --version` a
  `czkawka_cli/README.md:23`, come `czkawka_gui` dal suo README.

Stato: Verify verde su `ff1c493`. I test Python nuovi girano su Modal dopo le correzioni (sotto).

#### Risultati (6 dicembre 2026)

- **Passo 1** (ricalcolo, `zls` sugli snapshot statici): Sonnet 1 / 1 avvio, 1 / 1 build, 1 / 1 test; Haiku 0 / 1
  avvio (dà `zig build -Doptimize=ReleaseSafe` da `README.md:21`, alternativa candidata, non applicata). Regge con
  Sonnet.
- **Passo 2** (`native.py` su Modal, `results/phaseA-native.json`): `Accounting` e `fraud-detection` hanno
  `in_node` e `build_in_node` veri (`make start`, `make build`), 0 problemi delle etichette, nessun bisogno perso
  rispetto alla corsa 7 e 11 build per servizio in più in otel-demo. Regge, ma lo strato Compose non dà nulla:
  in otel-demo ogni `docker compose config` fallisce (`invalid proto: ${PAYMENT_PORT}`, la porta è il segnaposto che
  il container mette al posto di un valore di `.env`); il primario ha il ripiego `--services --no-interpolate`, i
  file secondari no, quindi `docker compose -f compose.yaml -f compose.full.yaml up accounting` resta senza nodo.
- **Passi 3 e 4** (G sugli snapshot nativi, `results/score-phaseA-G-*.json`, `results/needed-phaseA-G-*/`; la
  partenza è la G salvata ricalcolata con il passo 1 sugli stessi snapshot):

| Modello | Corsa | Avvii | Superfici | Test | Build | Pulizia | Chiamate | Non ripetuti | Ripetuti |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sonnet | partenza | 17 / 33 | 18 / 36 | 23 / 33 | 7 / 11 | 64,9% | 69 | 1.190.580 | 565.736 |
| Sonnet | Fase A | 20 / 33 | 21 / 36 | 27 / 33 | 9 / 10 | 51,4% | 108 | 1.683.385 | 964.832 |
| Haiku | partenza | 15 / 33 | 16 / 36 | 22 / 33 | 4 / 9 | 64,0% | 73 | 1.258.766 | 664.929 |
| Haiku | Fase A | 19 / 33 | 20 / 36 | 25 / 33 | 6 / 7 | 53,0% | 111 | 1.644.837 | 1.046.914 |

  Con la regola scritta i passi 3 e 4 non entrano. Con Sonnet perdono un avvio `czkawka` (1 → 0), `fiber-go-template`
  (1 → 0, nessun avvio dato) e `zls` (1 → 0: `zig build run`; lo snapshot nativo di zls non ha nodi, `zig build`
  non scarica le dipendenze, 403); con Haiku `czkawka` perde 3 test. I caratteri non ripetuti superano la v4 con
  entrambi i modelli (1.287.085 e 1.183.790). Il grosso viene da `biff`: lo snapshot nativo ne fa 19 unità (una per
  `libs/*`), la partenza una, e le chiamate passano da 2 a 36; senza biff Sonnet manda 1.308.033 caratteri non
  ripetuti, Haiku 1.273.148, ancora sopra. Il confronto non è pulito: le risposte di partenza sono state date su
  snapshot statici con un altro grafo. Haiku risponde 6 volte con lo schema al posto della risposta (4 in biff, 2 in czkawka).
- **Selezione C** (Sonnet, `runnable` v5, `results/score-phaseA-C-sonnet.json`, `results/needed-phaseA-C-sonnet/`):
  il confronto è con la G nativa di Sonnet, che come la B dà tutti i moduli (le risposte B salvate sono di snapshot
  con un altro grafo); `score.py --against` vuole una corsa B, quindi riceve la G con `mode` B.

| Corsa | Avvii | Superfici | Test | Build | Pulizia | Chiamate | Non ripetuti | Ripetuti |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| G (Fase A) | 20 / 33 | 21 / 36 | 27 / 33 | 9 / 10 | 51,4% | 108 | 1.683.385 | 964.832 |
| C (Fase A) | 20 / 33 | 21 / 36 | 28 / 33 | 9 / 10 | 69,6% | 71 | 1.080.110 | 514.926 |

  I moduli irrilevanti passati scendono da 50 a 17 (−66%), i rilevanti restano 35 su 36 (uno di actual), le
  chiamate di selezione sono 13 e i caratteri non ripetuti, selezione compresa, scendono sotto la v4 (1.287.085);
  la pulizia supera quella della v4 (68,9%). Il controllo fallisce per una sola condizione: otel-demo perde un
  avvio (11 → 10) senza perdere moduli rilevanti, quindi per la risposta del modello e non per la selezione.
  czkawka perde un test (3 → 2).
- **Selezione C con Haiku** (`results/score-phaseA-C-haiku.json`, `results/needed-phaseA-C-haiku/`), contro la G
  nativa di Haiku allo stesso modo:

| Corsa | Avvii | Superfici | Test | Build | Pulizia | Chiamate | Non ripetuti | Ripetuti |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| G (Fase A) | 19 / 33 | 20 / 36 | 25 / 33 | 6 / 7 | 53,0% | 111 | 1.644.837 | 1.046.914 |
| C (Fase A) | 15 / 33 | 16 / 36 | 25 / 33 | 6 / 7 | 64,9% | 109 | 1.438.168 | 892.477 |

  Il controllo fallisce: avvii persi in czkawka (2 → 0), fiber-go-template, healthchecks e otel-demo (8 → 7), due
  casi parziali (healthchecks e simplenote-electron, una voce malformata). Gli irrilevanti scendono da 50 a 36
  (−28%), i rilevanti restano 35 su 36, ma Haiku tiene tutte le librerie di biff (37 chiamate) e i caratteri non
  ripetuti restano sopra la v4 (1.183.790). In fiber-go-template, con entrambi i modelli, l'avvio giusto
  (`make docker.run`) cade con tutto il comando perché il suo `prepare` non regge la verifica (`cp .env.example .env`
  citato da `README.md:20`, che non lo scrive, o da `.env.example:1`, che non è un luogo del progetto).

Decisione del proprietario: i passi 3 e 4 restano in `develop`; nella pipeline il default resta la v4 finché la
promozione non è pulita.

#### Tre correzioni dopo la misura (6 dicembre 2026)

1. **`prepare` non vincola.** Un `prepare` che non regge la verifica cade da solo, con il suo gap
   (`box_commands_dropped`, «the … command stays without it»), e l'avvio o il test resta; un `build` che non regge
   fa ancora cadere l'avvio (`module_commands._settled`). Sulle risposte salvate cade per il solo `prepare` un
   comando per corsa: fiber-go-template nella G e nella C di Sonnet e nella C di Haiku, simplenote-electron nella
   G di Haiku. Il rigioco esatto non si fa: una risposta salvata non dice la sua unità.
2. **Compose dopo `0abf645`.** Il container lascia in chiaro i valori che le maschere non nascondono (una porta,
   un booleano, un valore vuoto), quindi `config` può leggere `ports:` di otel-demo. Si verifica con `native.py` su
   otel-demo prima di scrivere codice su Compose.
3. **`runnable` v6.** In biff ognuna delle 19 unità ha solo il comando `-M:run`, senza ingressi, avvii o
   superfici: Haiku le dà tutte avviabili («In doubt, true»), Sonnet ne passa 3 guardando le cartelle. L'istruzione
   dice ora che i soli nomi di comandi (script, alias, task) non fanno partire un modulo, perché li dichiara anche
   una libreria.

Regole di decisione, scritte prima della misura (C con Sonnet e con Haiku sugli snapshot nativi, otel-demo
sostituito se il punto 2 lo cambia):

- la correzione 1 entra se fiber-go-template torna a 1 / 1 avvio con Sonnet e nessun caso perde un avvio o un test
  per un `prepare` mancante;
- la correzione 3 entra se, con ciascun modello, il controllo della selezione regge contro la G nativa dello stesso
  modello (almeno il 25% di irrilevanti in meno, il 90% dei rilevanti) e con Haiku i caratteri non ripetuti
  scendono entro la v4 (1.183.790);
- il punto 2 è chiuso se `compose.full.yaml` dà i nodi di `accounting` e `fraud-detection` con
  `-f compose.yaml -f compose.full.yaml`; altrimenti si legge il nuovo errore prima di scrivere codice.

Punto 2, misurato (`native.py` su otel-demo, `results/phaseA-native-otel.json`): chiuso senza codice nuovo.
`docker compose -f compose.yaml -f compose.full.yaml up accounting` e `... up fraud-detection` sono nodi, con
`build_in_node` vero; nessun bisogno perso, 0 problemi delle etichette. Resta `compose.agent.yaml`, che Compose
rifiuta da solo e sopra il primario (`chatbot` dipende da `opamp-server`, che non dichiara): nessuna etichetta lo
chiede. Lo snapshot nuovo di otel-demo sostituisce il vecchio nelle corse che seguono.

#### C con le correzioni (6 dicembre 2026, `results/score-phaseA-C2-*.json`, `results/needed-phaseA-C2-*/`)

`ask.py /tmp/phase-a-native --needed-run C --model <haiku|sonnet>` con `runnable` v6, il `prepare` che cade da
solo e lo snapshot di otel-demo dopo `0abf645`. Il controllo della selezione è contro la G nativa dello stesso
modello, ricalcolata sullo stesso snapshot.

| Modello | Corsa | Avvii | Superfici | Test | Build | Pulizia | Chiamate | Non ripetuti | Ripetuti | Selezione |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Sonnet | base (v4) | 13 / 33 | – | 20 / 33 | – | 68,9% | 116 | 1.287.085 | – | – |
| Sonnet | C con le correzioni | 23 / 33 | 24 / 36 | 26 / 33 | 13 / 14 | 70,7% | 67 | 1.023.421 | 464.478 | regge: 34 / 36 rilevanti, irrilevanti 50 → 16 |
| Haiku | base (v4) | 13 / 33 | – | 20 / 33 | – | 76,1% | 111 | 1.183.790 | – | – |
| Haiku | C con le correzioni | 15 / 33 | 16 / 36 | 23 / 33 | 3 / 4 | 61,2% | 55 | 819.107 | 334.622 | non regge: 30 / 36 rilevanti |

- **Correzione 1** entra: fiber-go-template torna a 1 / 1 avvio con entrambi i modelli, nessun caso perde per un
  `prepare`.
- **Correzione 3** non entra con la regola scritta: con Sonnet la selezione regge, con Haiku no. La riga toglie le
  librerie di biff (Haiku da 37 a 1 chiamata, i caratteri entro la v4) ma Haiku scarta anche moduli che partono:
  zls, currency, checkout, product-catalog e la radice di otel-demo (da 8 a 4 avvii), che hanno solo comandi e
  nessun ingresso nel loro testo.
- **Promozione contro la v4** (completezza = moduli con un avvio coperto): con Sonnet la completezza sale da 39,4% a
  69,7% e la pulizia da 68,9% a 70,7%, con meno caratteri: regge. Con Haiku sale da 39,4% a 45,5% ma la pulizia
  scende da 76,1% a 61,2%: non regge, e la regola chiede entrambi i modelli. Haiku non basta: 24 punti sotto
  Sonnet. La v4 resta il default.
- Il confronto con la v4 resta approssimato: la v4 è misurata sugli snapshot statici e con le etichette di allora.

Scoperti con Sonnet (10 avvii, 7 test), tutti senza un comando dato, nessuno per una build mancante:

- actual: `@actual-app/cli` (`node dist/cli.js --version` con la build), `@actual-app/sync-server`
  (`yarn start:server-dev`), `desktop-electron` (`yarn start:desktop`);
- biff: l'avvio e il test della radice (`clj -M:demo`, `clojure -M:run test`);
- czkawka: gli avvii di `cedinia`, `czkawka_cli`, `czkawka_gui`, `krokiet` e i test di `czkawka_cli` e `krokiet`
  (`just test`, `cargo test --workspace` da `justfile:333-334`);
- otel-demo: l'avvio di `cart @src/cart/src` (`make start` con la build) e i test di `currency`,
  `fraud-detection`, `frontend`, `payment` (`make run-telemetry-tests`, `make run-frontend-tests`);
- zls: l'avvio (`zig-out/bin/zls` con `zig build`), senza nodi perché `zig build` non scarica le dipendenze (403).

#### Workspace Cargo e alternative approvate (6 dicembre 2026, `results/score-phaseA-C2w-*.json`)

Cause dei 7 avvii mancanti di czkawka e actual con Sonnet, lette sulle risposte salvate senza modelli:

- **Cartella del workspace** (krokiet, czkawka_gui, czkawka_cli): la risposta dà `cargo run --bin <nome>` dalla radice
  del workspace, l'etichetta dalla cartella del membro. Cargo risolve il workspace da ognuna delle sue cartelle, e
  `--bin`, `-p` o `--package` scelgono il binario: è lo stesso comando.
- **Script scelto**: `desktop-electron` dà `yarn start:desktop-electron` con la superficie `desktop`, l'etichetta
  chiede `webview`. La scatola manda `surfaces: ["webview"]` sia nella riga di `runnable` sia in `UNIT`: è un errore
  del modello. `@actual-app/sync-server` dà il suo `yarn start`.
- **Più superfici**: `cedinia` dà l'avvio Android, l'etichetta quello desktop.
- **Riga di comando**: `@actual-app/cli` dà `node packages/cli/dist/cli.js` dalla radice senza citazione.

Regole, scritte prima del ricalcolo:

- **Workspace Cargo** (`score.py`, `same`): due cartelle dello stesso workspace Cargo che la pre-mappa dichiara (i
  fatti `workspace` con `tool: cargo`, radice e membri da `cargo metadata`) contano come la stessa cartella solo per
  `cargo run` con `--bin`, `-p` o `--package`. `cargo test` e `cargo run` senza bersaglio restano legati alla
  cartella. Entra se czkawka guadagna gli avvii senza che un altro caso ne perda: il ricalcolo usa le risposte
  salvate, nessun modello.
- **sync-server**: `yarn start` da `packages/sync-server` (`package.json:77`: `yarn build && node build/app.js`) è
  un avvio diretto, ma la superficie web serve `@actual-app/web/build` (`webRoot` di `load-config.js`): l'alternativa
  chiede la build `yarn build:browser` (`package.json:40`). La risposta di Sonnet porta solo `yarn run build`: resta
  scoperta.

Ricalcolo delle risposte C2 salvate con le due regole (nessun modello):

| Modello | Avvii | Superfici | Test | Build | Pulizia |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sonnet | 26 / 33 (+3, czkawka 0 → 3) | 27 / 36 | 26 / 33 | 13 / 15 | 70,7% |
| Haiku | 17 / 33 (+2, czkawka 1 → 3) | 18 / 36 | 23 / 33 | 3 / 5 | 61,2% |

Nessun altro caso cambia. Con Sonnet la completezza sale al 78,8%; con Haiku al 51,5%, con la pulizia ancora sotto la
v4: la promozione resta non retta per Haiku, e la v4 resta il default.

Scoperti con Sonnet dopo il ricalcolo (7 avvii, 7 test): actual (cli, sync-server, desktop-electron), biff (avvio e
test della radice), czkawka (l'avvio di `cedinia`, i test di `czkawka_cli` e `krokiet`), otel-demo (l'avvio di
`cart` e i test di quattro servizi), zls (l'avvio).

I test Python di `module_commands`, `runnable`, nodi nativi, profili e .NET della pre-mappa e `cargo_resolution`
girano su Modal (`modal run tests/modal_pytest.py --command "sh -c 'python -m pytest <i sei file> -q; python
benchmarks/box-context/score.py --self-check'"`): 47 passati, 6 saltati, le regole del punteggio reggono.

#### `runnable` v7: i tipi delle unità di supporto (7 dicembre 2026, da misurare)

La regola del proprietario del 7 dicembre 2026 separa le unità del grafo in moduli attivi (codice con un ruolo nei
flussi) e unità di supporto, che non si avviano mai. La v7 aggiunge a `type` i tipi di supporto (`SUPPORT`:
`workspace`, `config`, `tooling`, `test`, `benchmark`, `example`, `docs`) e toglie `docs` dai tipi attivi: sono le
parole dei riferimenti del corpus (`tests/references/real_references.py`). La riga su `runnable` del prompt resta
quella della v5; cambia solo la riga su `type`. Il numero 6 è già stato usato dalla prova ritirata.

Regola, scritta prima della misura (C con Sonnet e con Haiku sugli snapshot nativi, come la correzione 3): la v7 entra
se, con ciascun modello, la selezione regge contro la v5 dello stesso modello, cioè almeno il 90% dei rilevanti e
nessun rilevante in meno della v5. L'accordo dei tipi con i riferimenti del corpus si riporta, ma non decide. Se non
regge, si torna alla v5 e i tipi di supporto restano solo nei riferimenti.

Come si misura (8 dicembre 2026, scritto prima della corsa). Gli snapshot nativi non si possono rifare: dopo la
decisione «solo Kiri» `tests/modal_engine_pytest.py` si ferma prima di avviare una sandbox. Si misura sui record
statici dei tredici casi (`cases.analysed`, senza container). `selection.py given` li prepara su Modal e tiene
l'input della scatola (`results/runnable-given-static.json`), così la v5 (`develop`) e la v7 rispondono sulle stesse
righe. `selection.py ask` chiede due corse per versione e modello. `selection.py gate` somma le due corse e applica la
regola sopra.

Risultati (8 dicembre 2026, `results/selection-v5-*.json`, `results/selection-v7-*.json`, `results/selection-gate-*.json`;
72 unità rilevanti e 98 irrilevanti sulle due corse). Prima della misura `tests/test_box_runnable.py` passa su Modal
(10 su 10).

| Modello | Versione | Rilevanti tenuti | Irrilevanti passati | Tipi uguali ai riferimenti | Regola |
| --- | --- | ---: | ---: | ---: | --- |
| Sonnet | v5 | 68 / 72 | 38 / 98 | 52 / 92 | – |
| Sonnet | v7 | 68 / 72 | 29 / 98 | 75 / 92 | regge |
| Haiku | v5 | 68 / 72 | 44 / 98 | 51 / 92 | – |
| Haiku | v7 | 67 / 72 | 29 / 98 | 75 / 92 | non regge: un rilevante in meno |

- **La v7 non entra.** Con Haiku perde un'unità rilevante: `project`, la radice di biff (`clj -M:run`), nella prima
  corsa. Nella seconda corsa la tiene. Il 90% regge con entrambi i modelli; cade la condizione «nessuno in meno».
  `runnable` resta alla v5 in `develop`.
- La v7 fa passare meno irrilevanti (da 38 e 44 a 29) e dice il tipo giusto più spesso (da 51-52 a 75 su 92).
- La prima corsa v5 con Sonnet aveva due chiamate fallite su otel-demo, con le quattro corse in parallelo. La
  chiamata, rifatta da sola, risponde. La corsa v5 con Sonnet è stata rifatta per intero, da sola: è quella riportata.

#### `runnable` v8: la definizione di `workspace` (8 dicembre 2026, un solo tentativo)

La v8 cambia solo la definizione di `workspace` nella riga su `type`: vale solo per una radice o un contenitore degli
altri senza codice e senza avvii propri; una radice che ha codice proprio o avvia qualcosa di proprio prende il tipo
di ciò che fa. È la regola generale dei riferimenti del corpus, per ogni monorepo con una radice mista.

Regola, scritta prima della misura e uguale a quella della v7: con ciascun modello la v8, su due corse sommate, tiene
almeno il 90% dei rilevanti e nessuno in meno della v5, con tutte le chiamate che rispondono. Si confronta con le
risposte v5 già salvate (`results/selection-v5-*.json`, stesso `results/runnable-given-static.json`). Il tentativo è
uno solo: se la v8 non regge, `runnable` resta alla v5 e non si prova una v9.

Risultati (8 dicembre 2026, `results/selection-v8-*.json`, `results/selection-gate-v8-*.json`; le due corse una dopo
l'altra, tutte le chiamate con risposta):

| Modello | Versione | Rilevanti tenuti | Irrilevanti passati | Tipi uguali ai riferimenti | Regola |
| --- | --- | ---: | ---: | ---: | --- |
| Sonnet | v5 | 68 / 72 | 38 / 98 | 52 / 92 | – |
| Sonnet | v8 | 68 / 72 | 36 / 98 | 74 / 91 | regge |
| Haiku | v5 | 68 / 72 | 44 / 98 | 51 / 92 | – |
| Haiku | v8 | 68 / 72 | 45 / 98 | 69 / 92 | regge |

- **La v8 entra**: nessun rilevante perso con nessuno dei due modelli.
- Il calo degli irrilevanti della v7 (29) non c'è più: con la v8 restano quelli della v5 (36 e 45). Il guadagno che
  resta è il tipo: da 51-52 a 69-74 sui circa 92 confrontabili.

#### `runnable` v9: tassonomia ortogonale canonica (`category`, `kind`, `surfaces`, `runnable`) (9 dicembre 2026)

La v9 sostituisce `type` con lo schema ortogonale canonico di `daodan/core/module_taxonomy.py` (`category`: `module`/`support`, `kind`: `MODULE_KINDS` / `SUPPORT_KINDS`, `surfaces`: subset di `SURFACES` solo per `module`/`app`, `runnable`: bool, `description`) allineato alla tassonomia canonica in `docs/architecture/steps/04-find-modules.md` (`git show 87d4fce41:docs/specs/2026-12-08-moduli-e-protocollo-daodan.md`).

Regola, scritta prima della misura (identica a v7/v8): sullo stesso input statico salvato (`results/runnable-given-static.json`, 13 casi, 2 corse sequenziali per modello, tutte le chiamate con risposta), con ciascun modello (Sonnet e Haiku) la v9 tiene almeno il 90% dei rilevanti (`>= 65/72`) e nessuno in meno di v5 e v8 (`>= 68/72`). L'accordo esatto di `(category, kind, surfaces)` con i riferimenti aggiornati in `examples/<case>/graph.json` e gli irrilevanti passati si riportano ma non decidono il cancello.

Risultati (9 dicembre 2026, `results/selection-v9-*.json`, `results/selection-gate-v9-*.json`; 2 corse sequenziali per modello, 52/52 chiamate con risposta):

| Modello | Versione | Rilevanti tenuti | Irrilevanti passati | Tipi/schema uguali ai riferimenti | Regola |
| --- | --- | ---: | ---: | ---: | --- |
| Sonnet | v5 | 68 / 72 | 38 / 98 | 52 / 92 (`type`) | – |
| Sonnet | v8 | 68 / 72 | 36 / 98 | 74 / 91 (`type`) | regge |
| Sonnet | v9 | 65 / 72 | 10 / 98 | 76 / 103 `(cat, kind, surfaces)` | non regge: -3 rilevanti |
| Haiku | v5 | 68 / 72 | 44 / 98 | 51 / 92 (`type`) | – |
| Haiku | v8 | 68 / 72 | 45 / 98 | 69 / 92 (`type`) | regge |
| Haiku | v9 | 66 / 72 | 15 / 98 | 76 / 104 `(cat, kind, surfaces)` | non regge: -2 rilevanti |

- **La v9 non passa il cancello «nessun rilevante in meno»** (pur superando il 90% su entrambi i modelli: 90,3% Sonnet, 91,7% Haiku), ma abbatte i falsi positivi sugli irrilevanti di ~3× (Sonnet 36→10, Haiku 45→15).
- **Causa principale (4/4 corse):** `python-semver` (`semver`), tenuto 4/4 in v8 e scartato 4/4 in v9. La clausola del prompt v9 `library (..., including libraries with auxiliary bin/CLI scripts)` + `runnable: false for library` induce entrambi i modelli a scartarlo, mentre la ground truth (`needed/python-semver.json`: `pysemver --version`, `python3 -m semver --version`) e il riferimento (`examples/python-semver/graph.json`: `kind="cli"`, `runnable=true`) lo vogliono avviabile (regola del 5 dicembre 2026).
- **Causa secondaria (1/4 corse):** `czkawka` (`cedinia @cedinia`) scartato nel solo giro 0 di Sonnet (tenuto nel giro 1 di Sonnet e in entrambi i giri di Haiku).
- **Scelta aperta per il proprietario:** chiarire in una v10 la distinzione tra libreria con CLI utente (`cli` / `runnable: true`) vs script interno ausiliario (`library` / `runnable: false`), oppure adeguare la ground truth di `python-semver`.

#### `runnable` v10: CLI utente del prodotto vs script interni ausiliari e `app` da descrizione (9 dicembre 2026)

La v10 corregge due ambiguità del prompt v9 emerse sulla tassonomia del corpus (`examples/*/graph.json`) e sulla regola del 5 dicembre 2026: (1) distingue un pacchetto che espone una CLI utente del prodotto (`cli`, `runnable: true`, anche se importabile come libreria) da una libreria con soli script interni/di migrazione (`library`, `runnable: false`); (2) chiarisce che `app` deduce le superfici UI anche da manifest e descrizione quando il campo statico `surfaces` in ingresso è vuoto.

Regola, scritta prima della misura (identica a v7/v8/v9): sullo stesso input statico salvato (`results/runnable-given-static.json`, 13 casi, 2 corse sequenziali per modello, tutte le chiamate con risposta), con ciascun modello (Sonnet e Haiku) la v10 tiene almeno il 90% dei rilevanti (`>= 65/72`) e nessuno in meno di v5 e v8 (`>= 68/72`). L'accordo esatto di `(category, kind, surfaces)` con i riferimenti aggiornati in `examples/<case>/graph.json` e gli irrilevanti passati si riportano ma non decidono il cancello.

Risultati (9 dicembre 2026, `results/selection-v10-*.json`, `results/selection-gate-v10-*.json`; 2 corse sequenziali per modello, 52/52 chiamate con risposta):

| Modello | Versione | Rilevanti tenuti | Irrilevanti passati | Tipi/schema uguali ai riferimenti | Regola |
| --- | --- | ---: | ---: | ---: | --- |
| Sonnet | v8 | 68 / 72 | 36 / 98 | 74 / 91 (`type`) | regge |
| Sonnet | v9 | 65 / 72 | 10 / 98 | 76 / 103 `(cat, kind, surfaces)` | non regge: -3 rilevanti |
| Sonnet | v10 | 68 / 72 | 5 / 98 | 81 / 104 `(cat, kind, surfaces)` | **regge** |
| Haiku | v8 | 68 / 72 | 45 / 98 | 69 / 92 (`type`) | regge |
| Haiku | v9 | 66 / 72 | 15 / 98 | 76 / 104 `(cat, kind, surfaces)` | non regge: -2 rilevanti |
| Haiku | v10 | 67 / 72 | 16 / 98 | 76 / 104 `(cat, kind, surfaces)` | non regge: -1 rilevante |

- **Sonnet v10 passa il cancello pieno:** `68/72` rilevanti (`python-semver` 2/2 e `czkawka` `cedinia` 2/2 recuperati), falsi positivi dimezzati rispetto a v9 e ridotti di ~7× rispetto a v8 (`36 → 10 → 5` su 98), accordo schema esatto salito a `81/104` (77,9%).
- **Haiku v10 recupera `python-semver` (2/2) ma perde 1 singolo giro di `zls`** (tenuto nel giro 0, scartato nel giro 1 → `67/72`), portando il cancello Haiku a `false` per 1 unità. La riga statica di `zls` ha `files: 0`, `says: null`, `entries: []`, `starts: []`, `commands: []` (senza container `build.zig` non gira); la frase `in entries/starts` aggiunta in v10 su `cli` e la clausola `runnable: true iff category is "module" and kind is ...` (che su `category/kind: null` contraddice `In doubt ... true`) inducono Haiku a scartare `zls` in 1 giro su 2.

#### `runnable` v11: `cli` senza vincolo `in entries/starts` e `runnable: true` su `null`/indecidibile (9 dicembre 2026, ultimo tentativo)

La v11 rimuove due restrizioni generali del prompt v10 che colpiscono qualsiasi pacchetto compilato o con metadati statici vuoti: (1) toglie `in entries/starts` dalla definizione di `cli`; (2) sostituisce `true iff ...` con la regola coerente con `module_taxonomy.validate_module_classification` (`runnable: true` per `module` `app`/`service`/`worker`/`cli`, `false` per `library`/`plugin`/`support`, `true` quando `category` o `kind` è `null` o in dubbio).

Regola, scritta prima della misura (identica a v7–v10, ultimo tentativo su questi 13 casi): sullo stesso input statico salvato (`results/runnable-given-static.json`, 13 casi, 2 corse sequenziali per modello, tutte le chiamate con risposta), con ciascun modello (Sonnet e Haiku) la v11 tiene almeno il 90% dei rilevanti (`>= 65/72`) e nessuno in meno di v5 e v8 (`>= 68/72`). Se la v11 passa entra su `develop`; se non passa si chiude l'iterazione e si decide tra v10 e v11 sui dati misurati.

Risultati (9 dicembre 2026, `results/selection-v11-*.json`, `results/selection-gate-v11-*.json`; 2 corse sequenziali per modello, 52/52 chiamate con risposta):

| Modello | Versione | Rilevanti tenuti | Irrilevanti passati | Tipi/schema uguali ai riferimenti | Regola |
| --- | --- | ---: | ---: | ---: | --- |
| Sonnet | v10 | 68 / 72 | 5 / 98 | 81 / 104 `(cat, kind, surfaces)` | **regge** |
| Sonnet | v11 | 68 / 72 | 8 / 98 | 81 / 104 `(cat, kind, surfaces)` | regge |
| Haiku | v10 | 67 / 72 | 16 / 98 | 76 / 104 `(cat, kind, surfaces)` | non regge: -1 rilevante |
| Haiku | v11 | 66 / 72 | 15 / 98 | 75 / 104 `(cat, kind, surfaces)` | non regge: -2 rilevanti |

- **Esito e chiusura iterazione:** la v11 peggiora la v10 su entrambi i modelli (Sonnet `5 → 8` irrilevanti; Haiku `67 → 66` rilevanti con `zls` scartato `2/2`, `76 → 75` schema esatto). Il comportamento di Haiku su `zls` deriva dalla riga statica vuota senza container (`files: 0`, `languages: []`, `says: null`, `entries: []`, `starts: []`), che fa scattare la regola `support/workspace` invece del prompt `cli`/`null`.
- **Decisione:** su `develop` entra **`runnable` v10** (migliore sia di v9 sia di v11 su entrambi i modelli; Sonnet pieno `68/72` con `5/98` irrilevanti e `81/104` schema esatto; nessun ulteriore prompt tuning su questi 13 casi statici).

### Decisioni sulla ground truth di Actual

Fonti al commit fissato in [`examples/actual/source.json`](../../examples/actual/source.json).

| Modulo | Decisione ed evidenza |
| --- | --- |
| `plugins-service` | Fuori dai moduli di interesse di questo commit. `start:service-plugins` richiama `watch`, che esegue `vite build --watch`. Il client copia l'artefatto durante la build e la configurazione PWA specifica per il worker è commentata. [Script della radice](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/package.json#L32-L34) · [Script del worker](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/packages/plugins-service/package.json#L7-L12) · [Build del client](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/packages/desktop-client/vite.config.mts#L299-L303) · [Configurazione PWA](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/packages/desktop-client/vite.config.mts#L379-L401) |
| `@actual-app/cli` | Dentro come CLI del prodotto, con `dist/cli.js` dichiarato come binario e `yarn test` atteso da `packages/cli`. L'avvio è atteso (la regola del proprietario, 5 dicembre 2026: una riga di comando si avvia): `node dist/cli.js --version` da `packages/cli`, con la build `yarn build:cli` dalla radice. Che l'esplorazione oggi copra solo web e webview è un limite di Daodan, non della ground truth. [Manifest](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/packages/cli/package.json#L11-L32) · [Opzione versione](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/packages/cli/src/index.ts#L19-L25) · [Script di build](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/package.json#L45) · [Superfici esplorate](../../daodan/core/dynamic/app.py#L87) |
| `@actual-app/ci-actions` | Fuori dai moduli di interesse. Anche quando invocati dalla radice, gli script eseguono operazioni di manutenzione del repository, come generare il feed o convalidare le note di rilascio. Il test dichiarato resta disponibile alla pre-mappa. [Script del feed](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/package.json#L51) · [Azione di rilascio](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/.github/actions/release-notes/check/action.yml#L10-L17) · [Manifest](https://github.com/actualbudget/actual/blob/9f046e7d638b0e775d678af3c15380fa43a2f3d3/packages/ci-actions/package.json#L2-L9) |

### Decisioni sulla ground truth degli altri casi

Ogni file di `needed/` viene da due letture del progetto al commit di `source.json`, senza eseguire nulla: un primo
lettore scrive le voci con file e riga, un secondo prova a smentirle. Dove la definizione non bastava, la scelta è
questa (5 dicembre 2026).

| Caso | Decisione |
| --- | --- |
| `biff` | Una raccolta di librerie con due app demo che un comando scritto nei README avvia e tiene accese (`clj -M:demo`): le demo sono gli avvii attesi. Il runner della radice (`clojure -M:run`) è l'elenco dei compiti di manutenzione del repository: resta solo il suo compito `test`. |
| `czkawka` | `just run <nome>` prende il nome da chi lo scrive: conta solo dove un file scrive il comando intero (`just run krokiet`). `czkawka_gui` è deprecato ma si compila ancora: resta. Le app Gradle di `cedinia` impacchettano la libreria già compilata: l'avvio Android è una lacuna di `cedinia`. |
| `fiber-go-template` | Tre avvii alternativi: `make run`, `go run .` e `make docker.run`, l'unico che il README documenta. Tutti chiedono un file `.env` che non è nel checkout; i test chiedono un PostgreSQL. |
| `healthchecks`, `linkding`, `tududi` | Il modulo ha un avvio per la sua interfaccia web; gli altri suoi processi (`sendalerts`, `smtpd`, il worker Huey, il server MCP) non sono bisogni a parte. `manage.py` è lo script del framework, non una riga di comando del prodotto. |
| `javapoet` | Libreria pura: nessun bisogno e nessuna lacuna. I suoi test (`mvn clean verify`) non sono attesi, perché il modulo non è di interesse. |
| `linkding` | L'avvio chiede prima `make init`: il database e la coda sono file in `data/`, che il checkout non ha. Il bundle JavaScript mancante peggiora la pagina ma non ferma l'avvio: non è una build attesa. |
| `mealie` | `uv run python mealie/app.py` scritto a mano gira come produzione (`/app/data`): vale solo `mise run py`. Lo script `mealie` avvia il server di produzione e non prende argomenti: non è una riga di comando. |
| `otel-demo` | Gli avvii dello stack sono `make start` e `make start-minimal`, entrambi con `make build` per osservare il sorgente del commit (`Makefile:177`, `CONTRIBUTING.md:303`). Ogni avvio è in due voci per distinguere le superfici delle app web dai servizi. Le coppie mirate di build e avvio Compose si aggiungono alle alternative locali documentate. La suite di telemetria è il test dei sette servizi senza uno proprio. `react-native-app` richiede un simulatore o un dispositivo. |
| `python-semver` | Una libreria che dichiara lo script `pysemver`: è una riga di comando del prodotto, quindi di interesse. |
| `simplenote-electron` | Un modulo con due interfacce (la finestra Electron e la pagina web), che `npm run dev` avvia insieme. `vip` è il guscio del ramo di deploy: nessun file lo avvia in sviluppo e dalla sua cartella non ha pagine da servire. |
| `zls` | Un language server su stdio: valgono il binario da solo e con `--version`, tutti e due dopo `zig build`. |

## Limiti di questa misura e che cosa provare dopo

- Le misure sono della versione 2 della scatola, che divideva le unità per nome soltanto: due moduli con lo stesso
  nome in cartelle diverse erano un'unità sola. La versione 3 li divide per nome e cartella (`cedinia @cedinia` e
  `cedinia @cedinia/android`); cambiano le unità di czkawka, mealie, otel-demo e simplenote-electron, che vanno
  rimisurati (linkding cambia solo il nome della sua unità: i suoi due moduli stanno nella stessa cartella).
- Una corsa per riga, nessuna ripetuta: lo scarto stimato è circa il 5%, preso dai tre tagli della misura 2, e la
  variante `every` è stata scelta sugli stessi tredici casi su cui è misurata. Va rifatta su casi non visti (il corpus
  ne ha 238).
- Solo Sonnet. Con un modello piccolo conta di più la lunghezza della risposta, che la frase `every` aumenta.
- Le proposte non si possono giudicare qui: dire se un comando proposto parte chiede il container.
- Metà dei caratteri mandati è l'istruzione con lo schema, ripetuta a ogni chiamata (un motore che decodifica sullo
  schema non lo legge). Un'unità piccola costa due chiamate per leggere poche righe: mettere più unità piccole in una
  chiamata, e saltare la scelta quando tutto ciò che l'unità ha sta in una chiamata, sono i due risparmi da misurare.
- Un'unità sola che tiene tutto il progetto (`biff`, `mealie`) resta il caso peggiore: va divisa in gruppi di file
  prima di chiedere, per cartelle dove non ci sono import, e ogni gruppo con la sua scelta.
- Il PageRank personalizzato e le comunità servono al contesto dei flussi, sul grafo delle chiamate: va misurato su
  Modal, dove gli analizzatori girano e la pre-mappa lancia i suoi strumenti.
