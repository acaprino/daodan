# Alizer per i moduli di interesse

Valutiamo se la rilevazione dei componenti di Alizer trova le cartelle che si avviano e si osservano. La base di confronto è il grafo statico di Daodan. Il candidato a quattro segnali è descritto nella [sezione 5 di box-context](../box-context/README.md#5-gli-avvii-e-i-test-che-servono-al-passo-dinamico-da-misurare).

## Regola di decisione

- Se un cancello (a–e) fallisce, Alizer non si presta: si scrive quale e perché, e la misura si ferma lì.
- Il giudizio sui moduli non si dà a occhio. Le uscite grezze restano nel repository e si valutano con le etichette
  needed/ quando ci saranno, con la stessa soglia della regola a mano: almeno il 90% dei moduli di interesse
  etichettati riconosciuti sui tredici casi; i componenti in più si contano come costo.
- Fino ad allora valgono solo i tre controlli su actual e i conteggi del passo 5.

## Parametri

| Parametro | Valore |
| --- | --- |
| Alizer | `v1.10.0`, ultimo rilascio con un binario Linux, asset ufficiale `alizer-v1.10.0-linux-amd64`. |
| Cancelli | a) nessuna esecuzione del codice del progetto, controllata prima nel sorgente, b) `component` e `analyze` con rete disabilitata, c) licenza adatta e attività negli ultimi 12 mesi, d) binario Linux ufficiale, e) JSON identico in due esecuzioni con gli stessi argomenti e input. |
| Prova dei cancelli b/e | Prima del corpus, fixture con un pacchetto npm, sorgenti di pari peso e più servizi Compose associati alla stessa cartella. Stesso percorso nel container per ogni corsa. Si confrontano i byte di stdout senza normalizzarli. Si conservano due uscite per comando, scegliendo la prima coppia diversa se compare entro 32 corse. |
| Corsa sul corpus | `alizer component /project` con la strategia porte predefinita, rete disabilitata. Una corsa cronometrata per caso, con stdout grezzo in `results/<caso>.json`. |
| Daodan | Commit di `examples/<caso>/source.json`, clone e grafo statico ottenuti con [cases.py](../box-context/cases.py), senza container per il grafo. |

`cases.CASES` fissa i tredici casi. `actual`, `biff`, `czkawka`, `fiber-go-template`, `healthchecks`, `javapoet`, `linkding`, `mealie`, `otel-demo`, `python-semver`, `simplenote-electron`, `tududi`, `zls`.

Per ogni caso si confrontano cartelle relative alla radice, deduplicate. Si riportano moduli Daodan, componenti Alizer, intersezione e differenze. Per «solo Daodan» si legge la fonte al commit fissato e si indica se la cartella contiene qualcosa che si avvia oppure una libreria o altro contenuto escluso. Per le porte si confrontano gli insiemi per progetto: porte di Alizer e porte numeriche (`port` e voci di `ports`) negli avvii di `examples/<caso>/commands.json`. Si riportano intersezione, mancanti ed extra. Il controllo dedicato ad Actual verifica anche l'associazione porta–cartella.

1. In Actual devono comparire `packages/sync-server`, `packages/desktop-client` (web), `packages/desktop-electron` e `packages/mobile-client`.
2. In Actual devono essere assenti `api`, `crdt`, `vite-plugin-peggy`, `eslint-plugin` e `ci-actions`.
3. Il server di sincronizzazione deve avere la porta 5006 e il client web la 3001.

## Scheda dei fatti

Verifica del 5 dicembre 2026. Il binario proviene da `v1.10.0` (22 giugno 2026), commit `119553af77cbaba35b6d9236186fad2b583ee6cd`. La release successiva è `1.11.0` (19 ottobre 2026). [Release v1.10.0](https://github.com/devfile/alizer/releases/tag/v1.10.0) · [Release 1.11.0](https://github.com/devfile/alizer/releases/tag/1.11.0)

| Cancello | Esito | Evidenza |
| --- | --- | --- |
| a. Lettura statica | Sì | La CLI registra i tre sottocomandi. `component` e `analyze` percorrono i file locali, leggono i manifest e applicano analizzatori di testo. I Dockerfile sono letti con il parser di BuildKit. Non trovato alcun avvio di codice o comando del progetto in questi percorsi, né nel percorso di selezione di un devfile. Il file segnale della fixture è rimasto assente. [CLI](https://github.com/devfile/alizer/blob/v1.10.0/pkg/cli/cli.go) · [Lettura locale e parser Dockerfile](https://github.com/devfile/alizer/blob/v1.10.0/pkg/utils/detector.go) · [Selezione devfile](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/devfile_recognizer.go) |
| b. Offline | Sì | Entrambi i comandi hanno restituito JSON nel container Daodan con `--network=none`. [Rilevazione componenti](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/component_recognizer.go) · [Rilevazione linguaggi](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/language_recognizer.go) |
| c. Licenza e attività | Sì | Licenza di repository Apache-2.0, adatta alla valutazione del binario ufficiale. Alcuni file conservano un'intestazione EPL-2.0. Ultima release il 19 ottobre 2026, ultimo commit su `main` il 4 dicembre 2026 (`7bac474`). [LICENSE](https://github.com/devfile/alizer/blob/v1.10.0/LICENSE) · [Esempio di intestazione](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/language_recognizer.go#L1-L9) · [Release](https://github.com/devfile/alizer/releases/tag/1.11.0) · [Commit](https://github.com/devfile/alizer/commit/7bac4749104bb4000f4c1f8e61ace660bdca6ab3) |
| d. Binario Linux | Sì | Ufficiale per Linux amd64, arm64, ppc64le e s390x in `v1.10.0`. Allegati binari in `1.11.0`: non trovati. SHA-256 dell'asset amd64 verificato. [Asset v1.10.0](https://api.github.com/repos/devfile/alizer/releases/tags/v1.10.0) · [Asset 1.11.0](https://api.github.com/repos/devfile/alizer/releases/latest) |
| e. JSON ripetibile | **No** | Entrambi producono JSON. `component` ha restituito 5001 alla prima corsa e 5002 alla sesta con input e argomenti identici. Compose sceglie il primo servizio corrispondente durante l'iterazione di una mappa Go. `analyze` ha invertito Python e JavaScript tra le prime due corse perché l'ordinamento stabile per peso conserva l'ordine della mappa a parità di peso. [Serializzazione](https://github.com/devfile/alizer/blob/v1.10.0/pkg/utils/cliUtils.go#L30-L40) · [Selezione servizio Compose](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/enricher/enricher.go#L184-L250) · [Pesi dei linguaggi](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/language_recognizer.go#L97-L120) |

**f. Che cosa conta come componente.** La CLI cerca nelle cartelle i manifest `pom.xml` e `build.gradle` (Java), `go.mod` (Go), `package.json` (JS/TS, condiviso con PHP), `composer.json` (PHP), `requirements.txt` e `pyproject.toml` (Python), file `.*proj` e `appsettings.json` (C#, F#, VB.NET). Sono candidati anche Dockerfile e Containerfile, con un percorso di rilevazione di riserva. `Cargo.toml` è configurato per Rust, ma manca l'enricher richiesto per validarlo in questa versione. Per le cartelle senza manifest vale il linguaggio prevalente, se abilitato come componente e privo di file di configurazione obbligatorio per la rilevazione. La presenza di un avvio non è un requisito. La fixture npm senza comando `start` compare con il nome del pacchetto. [Manifest e linguaggi](https://github.com/devfile/alizer/blob/v1.10.0/pkg/utils/langfiles/resources/languages-customization.yml) · [Regola componente](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/component_recognizer.go) · [Enricher disponibili](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/enricher/enricher.go#L85-L110) · [Uscita della fixture](gates/component-first.json)

**g. Porte.** Il comportamento predefinito è Dockerfile → Compose → sorgente, fermandosi alla prima strategia con porte (i componenti rilevati solo da un Dockerfile applicano solo la strategia Dockerfile). Il parser Dockerfile legge `EXPOSE` numerici nel primo Dockerfile/Containerfile trovato nella cartella o un livello sotto. Compose cerca `compose` o `docker-compose` con estensione YAML e prende `ports` lato container (`target`) ed `expose` dal primo servizio con `build` testuale compatibile. Le regole di sorgente e configurazione coprono Go standard, Beego, Echo, fasthttp, Gin, Fiber, Gorilla Mux, Angular, Express, Next.js, Nuxt, React, Svelte, Vue, Micronaut, Open Liberty, Quarkus, Spring Boot, Vert.x, JBoss EAP, WildFly, Django, Flask e Laravel. L'enricher .NET qui usa Docker e Compose. [Documentazione porte](https://github.com/devfile/alizer/blob/v1.10.0/docs/public/port_detection.md) · [Parser ed estrazione Dockerfile](https://github.com/devfile/alizer/blob/v1.10.0/pkg/utils/detector.go#L380-L445) · [Compose](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/enricher/enricher.go#L141-L250) · [Flask](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/enricher/framework/python/flask_detector.go#L81-L109) · [.NET](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/enricher/dotnet_enricher.go#L43-L69)

**h. Devfile.** `alizer devfile` interroga via HTTP `/v2index`, sul registro pubblico per impostazione predefinita. Confronta i metadati con linguaggi, framework e strumenti rilevati e restituisce nome, linguaggio, tipo, tag e versioni. Per leggere le righe di comando serve il YAML del devfile. Al 5 dicembre l'indice segnala, nelle versioni predefinite, 26 stack con `run` (Java, Node.js, Go, Python, .NET, Laravel, fra gli altri), 14 con `debug` (Go, Node.js, Flask, Django e dieci stack Java), 5 con `test` (Node.js, Open Liberty e WebSphere Liberty, entrambi in versione Maven e Gradle). Il YAML Node.js ha tutti e tre i gruppi, Open Liberty li dichiara per Maven e Go dichiara avvio e debug. Si tratta di comandi del template del registro. [Richiesta e selezione](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/devfile_recognizer.go#L131-L170) · [Download dell'indice](https://github.com/devfile/alizer/blob/v1.10.0/pkg/apis/recognizer/devfile_recognizer.go#L233-L262) · [Indice ufficiale](https://registry.devfile.io/v2index) · [YAML Node.js](https://registry.devfile.io/devfiles/nodejs) · [YAML Open Liberty](https://registry.devfile.io/devfiles/java-openliberty) · [YAML Go](https://registry.devfile.io/devfiles/go)

## Risultato e riproduzione

**Alizer non supera il cancello e.** Il risultato di `component` cambia valore, quindi riordinare gli array del JSON lascerebbe la differenza tra le porte. Il confronto sui tredici casi, i tempi per caso e i tre controlli su Actual restano senza misura. La prova dei cancelli ha impiegato 9,91 s per sei corse di `component` e 0,59 s per due corse di `analyze`, inclusi avvio del container e caricamento della fixture, esclusi il pull dell'immagine e l'avvio del motore.

| Comando | Prima corsa | Prima corsa diversa |
| --- | --- | --- |
| `alizer component /tmp/project` | [5001](gates/component-first.json) | [5002, corsa 6](gates/component-repeat.json) |
| `alizer analyze /tmp/project` | [Python, JavaScript](gates/analyze-first.json) | [JavaScript, Python, corsa 2](gates/analyze-repeat.json) |

Scarica l'[asset Linux amd64](https://github.com/devfile/alizer/releases/download/v1.10.0/alizer-v1.10.0-linux-amd64). Dal checkout di Daodan, con Python dell'ambiente del repository, passa il file e una nuova directory di uscita.

```sh
python -B benchmarks/alizer/check_gates.py <binario-linux-amd64> <nuova-directory>
```

Lo script controlla l'hash del binario, prepara l'immagine Debian Bookworm Slim fissata per digest, poi disabilita la rete in ogni corsa. Confronta stdout grezzo e restituisce 1 al cambio di uscita. Su questo sistema Alpine non ha caricato il binario (`not found`). Le corse su Debian sono riuscite. Le opzioni sono state verificate con `alizer --help` e con l'help dei sottocomandi sullo stesso binario.
