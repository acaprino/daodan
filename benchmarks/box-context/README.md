# Contesto per le black box: che cosa mandare al modello

Misura come Daodan costruisce il contesto di una black box (`daodan/core/boxes`) senza saturare il modello. Le misure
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
chiede `claude` sulla riga di comando e Secretlint (`secret_mask`): senza mascheramento non parte nulla.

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
| `communities` | i cicli come un nodo solo (`networkx.condensation`), poi le comunità di Louvain (`louvain_communities`, seme 0), ridivise finché stanno in un gruppo |

**Regola di decisione.** Le comunità entrano al posto delle cartelle se tagliano meno import (`crossing`) su almeno due
terzi dei casi che ne hanno; altrimenti restano le cartelle, che non chiedono dipendenze. La regola è scritta dopo aver
visto due casi su tredici (`czkawka`, `mealie`), provati per mettere a punto lo script.

### Risultati (4 dicembre 2026, `results/split-<gruppo>.json`)

| Caso | File | Import | Gruppi da 60: tagliati cartelle / comunità; comunità | Gruppi da 240: tagliati cartelle / comunità; comunità | Gruppi da 600: tagliati cartelle / comunità; comunità |
| --- | --- | --- | --- | --- | --- |
| `actual` | 2.923 | 6.230 | 70% / 60%; 161 gruppi, fino a 189 righe | 64% / 50%; 74 gruppi, fino a 241 righe | 60% / 26%; 55 gruppi, fino a 600 righe |
| `biff` | 69 | 0 | 0% / 0%; 2 gruppi, fino a 60 righe | 0% / 0%; 1 gruppi, fino a 69 righe | 0% / 0%; 1 gruppi, fino a 69 righe |
| `czkawka` | 527 | 875 | 59% / 22%; 21 gruppi, fino a 60 righe | 0% / 0%; 9 gruppi, fino a 234 righe | 0% / 0%; 9 gruppi, fino a 234 righe |
| `fiber-go-template` | 51 | 0 | 0% / 0%; 1 gruppi, fino a 51 righe | 0% / 0%; 1 gruppi, fino a 51 righe | 0% / 0%; 1 gruppi, fino a 51 righe |
| `healthchecks` | 1.083 | 949 | 82% / 56%; 37 gruppi, fino a 107 righe | 71% / 23%; 14 gruppi, fino a 240 righe | 70% / 0%; 5 gruppi, fino a 600 righe |
| `javapoet` | 49 | 18 | 0% / 0%; 3 gruppi, fino a 29 righe | 0% / 0%; 3 gruppi, fino a 29 righe | 0% / 0%; 3 gruppi, fino a 29 righe |
| `linkding` | 393 | 467 | 56% / 25%; 15 gruppi, fino a 71 righe | 53% / 0%; 7 gruppi, fino a 169 righe | 0% / 0%; 7 gruppi, fino a 169 righe |
| `mealie` | 1.649 | 3.476 | 74% / 53%; 91 gruppi, fino a 124 righe | 59% / 30%; 51 gruppi, fino a 240 righe | 47% / 30%; 50 gruppi, fino a 600 righe |
| `otel-demo` | 508 | 292 | 48% / 21%; 24 gruppi, fino a 60 righe | 0% / 0%; 14 gruppi, fino a 240 righe | 0% / 0%; 13 gruppi, fino a 341 righe |
| `python-semver` | 103 | 41 | 71% / 0%; 3 gruppi, fino a 60 righe | 0% / 0%; 2 gruppi, fino a 72 righe | 0% / 0%; 2 gruppi, fino a 72 righe |
| `simplenote-electron` | 361 | 693 | 68% / 40%; 21 gruppi, fino a 61 righe | 68% / 26%; 14 gruppi, fino a 93 righe | 0% / 0%; 4 gruppi, fino a 299 righe |
| `tududi` | 1.900 | 4.653 | 78% / 55%; 97 gruppi, fino a 164 righe | 76% / 36%; 30 gruppi, fino a 240 righe | 61% / 36%; 29 gruppi, fino a 465 righe |
| `zls` | 15 | 0 | 0% / 0%; 1 gruppi, fino a 15 righe | 0% / 0%; 1 gruppi, fino a 15 righe | 0% / 0%; 1 gruppi, fino a 15 righe |

- Dieci casi hanno import. A gruppi da 60 le comunità ne tagliano meno delle cartelle in nove, pari in uno
  (`javapoet`): la regola passa.
- Con gruppi grandi la divisione migliora molto: a 600 file le comunità non tagliano nessun import in sette casi su
  dieci, e il peggiore è `tududi` al 36%. Le cartelle allo stesso taglio restano tra il 47% e il 70% su `actual`,
  `healthchecks`, `mealie` e `tududi`.
- A gruppi da 60, con tre file per ogni gruppo vicino, una chiamata arriva a 189 righe: i vicini vanno limitati per
  rango, non mostrati tutti.
- `biff`, `fiber-go-template` e `zls` non hanno import nello snapshot (Clojure, Go, Zig): il grafo dei file non
  copre tutti i linguaggi, e lì la divisione è solo per percorso.

## 4. La scatola del nucleo e le varianti (`ask.py`, `measure_context.py`, `split_graph.py`)

Il giro a indice è ora la scatola `commands` del nucleo (`daodan/core/boxes/commands.py`, versione 2): chiamate da
24.000 caratteri, al più 24.000 caratteri di file per unità, quattro unità insieme. Rispetto alla misura 2 cambiano
tre cose, tutte insieme perché sono la scatola com'è: l'indice contiene anche i file di testo che Git traccia e lo
snapshot non registra; l'ultima chiamata di un'unità può proporre un comando dove il progetto non ne scrive; le
risposte passano dal contratto delle scatole. Gli stessi tredici casi, lo stesso punteggio, Sonnet.

Regole di decisione, scritte prima della misura con il modello:

- **La scatola resta così** se i comandi trovati per riga non scendono sotto 324 (i 341 del giro a indice da 24.000
  meno il 5%, lo scarto visto tra corse dello stesso modo: 325, 341, 359) e i caratteri mandati non superano di più
  del 25% i 1.317.075 di quella corsa. Sotto 324, le proposte o l'indice più lungo tolgono più di quanto danno, e si
  guarda quale dei due prima di tenerla.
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

- **Variante `every`** (`--variant every`): l'istruzione dice che ogni target, script, passo di CI e riga di comando di
  un documento è un comando a sé. Entra nell'istruzione della scatola se, a 72.000 caratteri di lettura, i comandi
  trovati per riga superano 383 (i 365 di quella corsa più il 5%) e scendono quelli con il file citato ma non la riga.

### Risultati

In corso: questa sezione riceve le tabelle quando le corse finiscono.
