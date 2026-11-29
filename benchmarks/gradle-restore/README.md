# Il ripristino di Gradle e le connessioni che il proxy tiene

`gradle dependencies`, il ripristino di Daodan, dava `restore_failed` su Petclinic in tre corse su tre, mentre la build compilava e
l'app partiva (`T3.B.37`). Qui la causa, dimostrata, e la misura della correzione.

## Parametri

| Parametro | Valore |
|---|---|
| Motore | Docker 29.10.0 in una VM Sandbox di Modal (4 CPU, 16 GiB), come `benchmarks/project-model/modal_engine.py` |
| Progetto | `real-stack-spring-petclinic`, clonato al commit di `source.json`; Gradle 9.5.1, quello del wrapper |
| Container | `container.run_in_container` con la testa dei test JVM (`indexers.jvm.script`, `jvm.builders`), dietro il proxy di Daodan, a cache vuota |
| `--mode report` | la riga del ripristino con `--info` al posto di `-q`, e le risposte HTTP che dice |
| `--mode why` | `why.gradle`: il motivo di Gradle per ogni dipendenza non risolta (`UnresolvedDependencyResult.failure`), con il conto di ciò che ha guardato |
| `--mode both` | `dependencies` e `why.gradle` nella stessa invocazione: Gradle risolve una configurazione una volta, quindi il motivo è quello dei `FAILED` del rapporto |
| `--pids N` | il `--pids-limit` del proxy, la sola variabile che cambia |
| `--mode load --pids ...` | `load.py`: quante connessioni tiene il proxy, ognuna verso un host senza risposta (`DAODAN_ASK`), quindi senza traffico verso l'esterno |
| Proxy | `container.PROXY_SCRIPT` con in più, solo qui, chi chiude ogni tunnel, i thread, le connessioni senza thread (`driver.SAYING`) |
| Comando | `modal run benchmarks/gradle-restore/modal_restore.py --mode both`, risultato in `results/` |

## La causa

1. I `FAILED` sono identici in ogni corsa a freddo e zero in una seconda corsa identica: dipendono dalla cache vuota.
2. Il motivo di Gradle è uno: un GET a `repo.maven.apache.org` riceve «Connection reset» e Gradle disabilita il repository per
   tutta l'invocazione («Repository MavenRepo is disabled due to earlier error»), quindi ogni modulo dopo è `FAILED`.
3. Il reset è del proxy di Daodan. Ha un thread per connessione e `--pids-limit 64`: al picco ha 64 thread, e chiude senza
   leggere le connessioni oltre (36-68 per corsa). Tutti i tunnel aperti li chiude il client: nessuno il server, nessun errore.
4. Con `--mode why` da solo i `FAILED` sono zero: risolve in un altro ordine e non apre tante connessioni insieme. Per questo una
   prima lettura («non è la rete») era sbagliata.

## Risultati misurati

29 novembre 2026.

| `--pids-limit` | Thread al picco | Connessioni chiuse | `FAILED` | Corsa |
|---|---|---|---|---|
| 64 | 64 | 36 | 457 | `ap-ho09F9I6a6fpnJ8I6dA1I6` |
| 128 | 78 | 0 | 0 | `results/...-both-128.json` |
| 256 (il prodotto, `container.PROXY_PIDS`) | 82 | 0 | 0 | `ap-0je3N7SO3iLTkgkNKkFR8o` |
| 512 | 77 | 0 | 0 | `results/...-both-512.json` |

| Limite | Connessioni chieste | Tenute | Memoria del proxy (limite 128 MB) |
|---|---|---|---|
| 64 | 104 | 63 | 17 MB |
| 128 | 168 | 127 | 20 MB |
| 256 | 296 | 255 | 28 MB |
| 480 | 520 | 479 | 40 MB |

Corsa `ap-nKNcGsjbQGrxubvLikOdC9`. **[deciso, su delega]** 256: oltre tre volte il picco misurato, e due descrittori a tunnel stanno
sotto i 1023 che `select` (in `relay`) accetta. Le connessioni chiuse oltre il limite sono la lacuna `proxy_connections_full`, con
il loro numero: prima il proxy le chiudeva senza dirlo.

## Non misurato

- Una build che apre più di 255 connessioni insieme (un host con molti più core): resta la lacuna.
- Quante misure passate (pre-mappa, indici e test JVM) hanno avuto connessioni chiuse: il proxy non lo diceva. Il riferimento della
  pre-mappa (`results/daodan_premap_corpus.json`) è di prima della correzione.
- Kiri e Podman: il limite è lo stesso argomento del motore.
