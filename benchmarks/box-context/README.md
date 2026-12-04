# Contesto per le black box: che cosa mandare al modello

Misura come Daodan costruisce il contesto di una black box (`daodan/core/boxes`) senza saturare il modello: un prompt
unico come oggi, oppure un giro a indice in cui il modello sceglie che cosa leggere e Daodan gli dà solo quello, un'unità
per volta. Poi misura come dividere un grafo troppo grande per una chiamata. Vale per il box `commands` e per i
flussi, che hanno lo stesso problema.

## Casi

Tredici progetti del corpus, uno ogni nove in ordine alfabetico (`cases.CASES`), scelti prima di ogni misura: `actual`,
`biff`, `czkawka`, `fiber-go-template`, `healthchecks`, `javapoet`, `linkding`, `mealie`, `otel-demo`, `python-semver`,
`simplenote-electron`, `tududi`, `zls`. Ognuno è preso al commit di `examples/<caso>/source.json` e letto da Daodan
fino al grafo statico senza container (`snapshot.read_project`, pipeline fino a `find_entry_points` con `fast_scan`,
`modules.ensure_graph`). Nessun comando del progetto gira.

```sh
python -I benchmarks/box-context/cases.py <lavoro>                                   # clona e analizza
python -I benchmarks/box-context/measure_context.py <lavoro> --piece 6000 --out benchmarks/box-context/results/context-6000.json
python -I benchmarks/box-context/split_graph.py <lavoro> --group 60 --out benchmarks/box-context/results/split-60.json
python -I benchmarks/box-context/ask.py <lavoro> --way single --model sonnet --out benchmarks/box-context/results/ask-single-sonnet.json
python -I benchmarks/box-context/ask.py <lavoro> --way index --piece 6000 --model sonnet --out benchmarks/box-context/results/ask-index-6000-sonnet.json
python benchmarks/box-context/report.py                                              # le tabelle di questo file
```

La dimensione di una chiamata è un parametro: `--piece` (6.000, 24.000 e 60.000 caratteri, circa 1.500, 6.000 e 15.000
token: metà di una finestra da 30.000 token resta a istruzione e risposta) e `--group` (60, 240 e 600 file). Le corse ai
tagli più grandi e quelle con il modello sono in corso al momento di questo commit: le tabelle sotto sono del taglio
da 6.000 e dei casi finiti.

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

### Risultati (4 dicembre 2026, `results/context-6000.json`)

| Caso | Comandi con riga | In file fuori dallo snapshot | Prompt unico: coperti in caratteri | Tutte le prove a pezzi: coperti in caratteri | Solo i pezzi che servono |
| --- | --- | --- | --- | --- | --- |
| `actual` | 151 | 11 | 55 in 26.496 | 137 in 3.181.440 (907 chiamate) | 116.300 (34 chiamate) + indice 29.580 |
| `biff` | 36 | 32 | 1 in 19.999 | 4 in 328.765 (92 chiamate) | 15.647 (4 chiamate) + indice 3.840 |
| `czkawka` | 54 | 28 | 5 in 20.000 | 26 in 551.409 (147 chiamate) | 46.866 (14 chiamate) + indice 4.500 |
| `fiber-go-template` | 24 | 0 | 22 in 7.404 | 24 in 33.898 (19 chiamate) | 3.277 (2 chiamate) + indice 960 |
| `healthchecks` | 36 | 0 | 9 in 9.424 | 36 in 1.240.367 (257 chiamate) | 32.407 (11 chiamate) + indice 4.140 |
| `javapoet` | 4 | 0 | 2 in 7.196 | 4 in 68.768 (19 chiamate) | 1.954 (2 chiamate) + indice 600 |
| `linkding` | 66 | 10 | 38 in 15.241 | 56 in 494.177 (128 chiamate) | 24.171 (16 chiamate) + indice 3.120 |
| `mealie` | 65 | 7 | 13 in 21.240 | 58 in 6.688.301 (1.494 chiamate) | 41.204 (14 chiamate) + indice 20.340 |
| `otel-demo` | 140 | 4 | 2 in 28.349 | 136 in 3.733.024 (913 chiamate) | 111.706 (43 chiamate) + indice 16.380 |
| `python-semver` | 24 | 0 | 4 in 6.092 | 23 in 154.274 (73 chiamate) | 20.155 (10 chiamate) + indice 4.080 |
| `simplenote-electron` | 40 | 10 | 23 in 14.315 | 30 in 843.952 (189 chiamate) | 14.248 (6 chiamate) + indice 2.160 |
| `tududi` | 49 | 0 | 22 in 16.956 | 49 in 6.627.182 (1.329 chiamate) | 22.877 (8 chiamate) + indice 11.520 |
| `zls` | 14 | 9 | 1 in 4.393 | 5 in 30.511 (16 chiamate) | 9.758 (4 chiamate) + indice 900 |
| **Totale** | 703 | 111 | 197 | 588 |  |

- Il prompt unico contiene il testo di 197 comandi su 703 (28%); tutte le prove a pezzi 588 (84%), con ogni chiamata
  entro 6.000 caratteri: la regola passa. Il costo di leggerle tutte non è sostenibile (fino a 6,7 milioni di
  caratteri): serve la scelta dall'indice, che nel caso ideale costa quanto la colonna «Solo i pezzi che servono».
- 111 comandi (16%) stanno in file che lo snapshot non contiene: 95 in file del progetto che l'inventario non elenca
  (`justfile`, `build.zig`, script senza estensione in `bin/`, `*.Dockerfile`, `.devcontainer/devcontainer.json`,
  sorgenti Clojure) e 16 in file esclusi come `vendored` (`deps.edn`). Nessun contesto li recupera.
- 4 comandi stanno in file di codice, che questa misura non conta tra le prove.

## 2. Che cosa il modello trova (`ask.py`)

| Parametro | Valore |
| --- | --- |
| Motore | `claude -p --model <modello> --tools=`, il motore `command` dei box |
| `single` | il box di oggi, una chiamata |
| `index` | per ogni unità: una chiamata `pick` sull'indice dei suoi file (percorso e dimensione), poi chiamate `read` sui file scelti, a pezzi di 6.000 caratteri con i numeri di riga, al più 24.000 caratteri per unità |
| Trovato | l'uscita dopo i controlli del box contiene le parole (`argv`) del comando dell'etichetta; `strict` anche la cartella |

**Regola di decisione (scritta prima della misura).** Il giro a indice entra nel contratto dei box se trova più comandi
del prompt unico su almeno due terzi dei casi. Il costo si riporta com'è: caratteri di istruzione (con lo schema, che
un motore che decodifica non legge) e di contesto.

### Risultati (`results/ask-<modo>-<modello>.json`)

Corsa in corso al momento di questo commit: la tabella riporta i casi finiti.

| Caso | Modello | Prompt unico: trovati | Costo: istruzione + contesto | Indice: trovati | Costo: istruzione + contesto |
| --- | --- | --- | --- | --- | --- |
| `actual` | sonnet | 1 / 151 (19 dati, 29 scarti) | 1 chiamate, 4.888 + 26.496 | non misurato | non misurato |
| `biff` | sonnet | 0 / 36 (0 dati, 4 scarti) | 1 chiamate, 4.888 + 19.999 | non misurato | non misurato |
| `czkawka` | sonnet | 0 / 54 (0 dati, 5 scarti) | 1 chiamate, 4.888 + 20.000 | non misurato | non misurato |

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

### Risultati (4 dicembre 2026, `results/split-60.json`)

| Caso | File | Import | Cartelle | Comunità |
| --- | --- | --- | --- | --- |
| `actual` | 2.923 | 6.230 | 210 gruppi, 70% tagliati, chiamata fino a 209 righe | 161 gruppi, 60% tagliati, chiamata fino a 189 righe |
| `biff` | 69 | 0 | 18 gruppi, 0% tagliati, chiamata fino a 12 righe | 2 gruppi, 0% tagliati, chiamata fino a 60 righe |
| `czkawka` | 527 | 875 | 54 gruppi, 59% tagliati, chiamata fino a 77 righe | 21 gruppi, 22% tagliati, chiamata fino a 60 righe |
| `fiber-go-template` | 51 | 0 | 1 gruppi, 0% tagliati, chiamata fino a 51 righe | 1 gruppi, 0% tagliati, chiamata fino a 51 righe |
| `healthchecks` | 1.083 | 949 | 65 gruppi, 82% tagliati, chiamata fino a 122 righe | 37 gruppi, 56% tagliati, chiamata fino a 107 righe |
| `javapoet` | 49 | 18 | 1 gruppi, 0% tagliati, chiamata fino a 49 righe | 3 gruppi, 0% tagliati, chiamata fino a 29 righe |
| `linkding` | 393 | 467 | 20 gruppi, 56% tagliati, chiamata fino a 74 righe | 15 gruppi, 25% tagliati, chiamata fino a 71 righe |
| `mealie` | 1.649 | 3.476 | 156 gruppi, 74% tagliati, chiamata fino a 135 righe | 91 gruppi, 53% tagliati, chiamata fino a 124 righe |
| `otel-demo` | 508 | 292 | 49 gruppi, 48% tagliati, chiamata fino a 70 righe | 24 gruppi, 21% tagliati, chiamata fino a 60 righe |
| `python-semver` | 103 | 41 | 6 gruppi, 71% tagliati, chiamata fino a 54 righe | 3 gruppi, 0% tagliati, chiamata fino a 60 righe |
| `simplenote-electron` | 361 | 693 | 45 gruppi, 68% tagliati, chiamata fino a 77 righe | 21 gruppi, 40% tagliati, chiamata fino a 61 righe |
| `tududi` | 1.900 | 4.653 | 152 gruppi, 78% tagliati, chiamata fino a 194 righe | 97 gruppi, 55% tagliati, chiamata fino a 164 righe |
| `zls` | 15 | 0 | 1 gruppi, 0% tagliati, chiamata fino a 15 righe | 1 gruppi, 0% tagliati, chiamata fino a 15 righe |

- Dieci casi hanno import: le comunità ne tagliano meno delle cartelle in nove, pari in uno (`javapoet`). La
  regola passa.
- Nei progetti grandi più di metà degli import attraversa comunque due gruppi (60% su `actual`), e con tre file
  per ogni gruppo vicino una chiamata arriva a 189 righe, oltre le 60 del gruppo: i vicini vanno limitati per
  rango, non mostrati tutti.
- `biff`, `fiber-go-template` e `zls` non hanno import nello snapshot (Clojure, Go, Zig): il grafo dei file non
  copre tutti i linguaggi, e lì la divisione è solo per percorso.
