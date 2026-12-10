# Ambiente Kiri per un modulo

Daodan prepara e verifica ogni modulo scelto in **Analisi → Esecuzione**. I comandi e i file del progetto vengono eseguiti nella copia di Kiri. Il registro **Attività** mostra il piano del modulo e le fasi man mano che procedono.

## Contratto

1. Il piano parte dalla directory del comando di avvio selezionato. Mostra tecnologie, fonti dei requisiti di toolchain, gestore delle dipendenze, servizi e test. I comandi di CI, i file del progetto e le scelte confermate alimentano lo stesso piano.
2. Kiri prepara i runtime e ripristina le dipendenze. I comandi Node ereditano le dichiarazioni dalla directory applicabile più vicina. Una dichiarazione Corepack ha precedenza su una versione installabile in `engines.pnpm` e sul formato noto del lockfile. Il JDK effettivo è scelto per build e usato anche per i suoi test e per l’avvio.
3. La build dichiarata e le verifiche di funzionamento precedono l’avvio. Il runner registra un esito per ogni comando di test attribuito al modulo, anche quando un altro test fallisce. Un requisito obbligatorio indisponibile o un test irrisolto o fallito interrompe l’avvio del modulo.
4. Il runner avvia il comando dichiarato e aspetta la disponibilità. Per un avvio web selezionato, il processo deve restare attivo e rispondere due volte sullo stesso indirizzo, a distanza di almeno un secondo, con stato HTTP inferiore a 500. In assenza di porta o URL dichiarati, Kiri può verificare l’unica porta TCP locale in ascolto appartenente al gruppo di processi che ha avviato. Un servizio già in ascolto sulla porta dichiarata produce un esito distinto. L’esplorazione usa il processo avviato e il runner lo arresta al termine.
5. Attività mostra preparazione, installazione, test, avvio ed esito. Gli eventi conservano directory del modulo, fonti e versioni rilevate. I file `prepare.log`, `node-restore.log`, `verify-*.log`, `build-*.log` e `app-*.log` conservano i dettagli pertinenti alla corsa.

## Controllo durante la preparazione

Esecuzione mostra la fase corrente dal vivo. Quando un download richiede accesso a un host, la richiesta di rete esistente mostra l’operazione in attesa. La persona può consentire o negare l’accesso e Kiri prosegue con quella decisione.

Cambiare una toolchain, un servizio o un comando richiede un nuovo piano prima dei test. La nuova preparazione deve usare i volumi compatibili con le nuove scelte e ripetere le verifiche che dipendono da esse.

## Strumenti con una preparazione nel runner

| Ecosistema | Strumenti |
| --- | --- |
| JavaScript e TypeScript | Node.js, npm, pnpm, Yarn, Bun. Il runner rispetta il linker scelto dal progetto, compreso Yarn Plug’n’Play. |
| JVM | JDK, Gradle, Maven, Ant, sbt e Clojure CLI. Gradle e Maven hanno la selezione del JDK per build. |
| Python | Python, uv, pip, Poetry e tox. |
| Go, Rust e .NET | Go Modules, Cargo e .NET SDK. |
| Build native | CMake, Meson, Autotools, Bazel e Zig. CMake può ripristinare librerie con Conan o vcpkg quando dichiarati. |
| Comandi e servizi | Make, mise, Just, Task, immagini Dockerfile tramite BuildKit e servizi Compose o di CI. |

## Verifica

- I test del runner coprono due versioni di Node e di pnpm nello stesso repository, la selezione del JDK, l’ordine dei comandi e la propagazione degli esiti al registro.
- La prova Kiri su Modal verifica che ogni modulo usi le proprie versioni e che il server risponda solo dopo il completamento dei test. La prova HTTP distingue un server disponibile da uno che risponde 503.
- Il completamento sul corpus richiede corse registrate su più progetti di `examples/`, inclusi un progetto Node/pnpm e uno Java. Per ogni progetto si registrano commit, requisiti, versioni effettive, test, esito di avvio e causa di eventuali lacune.

Un intervallo di Node o Bun viene verificato sul runtime disponibile. Se quest’ultimo è incompatibile, serve una versione installabile dichiarata. Un avvio da immagine con test nativi richiesti rimane sospeso finché Kiri può eseguire quei test nell’immagine prima di avviare il servizio.

Le preparazioni verificate di Go, Cargo, .NET e Python registrano un ripristino fallito nella directory dell’ambiente interessato. Per i moduli Python gestiti con pip, uv sceglie l’interprete nella directory di ripristino leggendo i requisiti del progetto. Il registro conserva la versione effettiva usata per l’avvio.

Un avvio proposto dal box `commands` può completare la porta o la superficie di un comando nativo conservandone i prerequisiti di build. La selezione di un test proposto si applica al comando e alla directory confermati.
