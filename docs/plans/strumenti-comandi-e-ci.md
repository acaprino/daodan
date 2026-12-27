# Roadmap futura degli strumenti per i comandi di build, test, avvio e CI

[Roadmap generale](../roadmap.md) · [Tecnologie supportate](../technology-support.md) · [Task runner](../reference/build-tools/families/task-runners.md) · [Playbook degli strumenti](../reference/tool-playbook.md)

**Proposta del 26 dicembre 2026, fuori dalle wave attive.** Prima rendere visibili le pipeline ignorate,
poi seguire gli script fino ai comandi di build, test e avvio. Le **79 voci** comprendono le 72 del
catalogo iniziale e [sette approfondimenti](#9-sette-approfondimenti). I numeri identificano le voci
anche quando cambia la priorità. La base di riferimento è
[Daodan a `915a17a3c`](https://github.com/acaprino/daodan/tree/915a17a3c027564ae9bcd7519a0b4577f323c640),
che già legge dichiarazioni di Make, Just, Task, mise, Poe the Poet, GitHub Actions, GitLab CI e SourceHut Builds.

**Esempio.** Il negozio esegue `pytest` in un `Jenkinsfile`. Oggi il file manca dall’inventario dello snapshot
e Daodan non segnala che la pipeline resta da leggere. Con il primo lotto la persona vedrebbe il percorso e
l’avviso `ci_not_read`. Per ricavare il comando servirebbe ancora leggere la pipeline.

## Dieci lotti prioritari

I primi cinque lotti riguardano i file che sfuggono all’inventario e i comandi nascosti dietro un nome.
I successivi richiedono di verificare anche profili, sessioni o ambienti. I riferimenti in tabella
documentano cosa dichiarano i progetti. Il guadagno per Daodan resta da misurare.

| Ordine | Priorità | Ambito e voci | Prima verifica |
| ---: | --- | --- | --- |
| 1 | Altissima | [Visibilità delle CI](#1-sistemi-cicd) · 1–18 | Includere `Jenkinsfile` nello snapshot e segnalare le otto CI senza avviso. Controllare anche le pipeline già lette. |
| 2 | Altissima | [Hatch, PDM, Taskipy, Pipenv](#2-task-runner-e-script-python) · 19–22 | Seguire `pdm run test` fino a pytest in [PDM](../../examples/pdm/commands.json). Conservare le condizioni della matrice Hatch di [Locust](../../examples/locust/commands.json). |
| 3 | Altissima | [Wireit, npm-run-all, Concurrently](#5-nodejs-e-monorepo) · 44–46 | Ricostruire l’ordine di `run-s` in [Blueprint](../../examples/blueprint/commands.json) e distinguere il server Vite dal processo che controlla le modifiche a OpenAPI in [Bootzooka](../../examples/bootzooka/commands.json). |
| 4 | Altissima | [Composer Scripts](#8-php-ruby-net-cc-e-build-poliglotte) · 64 | Collegare `composer test` a PHPUnit in [BookStack](../../examples/bookstack/commands.json). Tenere separati i comandi post-installazione. |
| 5 | Altissima | [Procfile](#3-processi-e-configurazioni-di-avvio) · 27 | Identificare il servizio `web` di [Bakerydemo](../../examples/bakerydemo/commands.json) e distinguere il server degli asset in [DocuSeal](../../examples/docuseal/commands.json). |
| 6 | Alta | [cargo-nextest](#4-rust-go-markdown-e-toml) · 36 | Conservare il profilo `ci`, il workspace e i target scelti da [Halloy](../../examples/halloy/commands.json). |
| 7 | Alta | [Nox](#2-task-runner-e-script-python) · 23 | Verificare in Kiri una sessione di test e una di lint. La sola presenza nell’elenco delle sessioni non identifica una suite. |
| 8 | Alta | [Rake](#8-php-ruby-net-cc-e-build-poliglotte) · 65 | Distinguere compilazione degli asset, preparazione del database e test. [DocuSeal](../../examples/docuseal/commands.json) dichiara le prime due. |
| 9 | Alta | [Forgejo e Gitea Actions](#1-sistemi-cicd) · 2–3 | Provare il lettore Actions in Kiri. Verificare matrice PHP e servizio MySQL di [BookStack](../../examples/bookstack/commands.json) e ripetere su un workflow Gitea. |
| 10 | Alta | [Dev Containers](#6-ambienti-di-sviluppo-e-build-in-container) · 51 | Separare `composer install` da `symfony server:start` in [Symfony Demo](../../examples/symfony-demo/commands.json). Verificare le porte a parte. |

**Priorità media.** Valutare i [supervisori](#3-processi-e-configurazioni-di-avvio) (28–30),
i lettori offline di Travis CI, Cloud Build, Buildkite e Tekton (4–7) e gli [hook](#7-git-hook-e-controlli-in-ci)
(58–63) quando fanno emergere servizi, prerequisiti o suite sfuggiti ai lettori attuali.

**Differiti.** Per Jenkins dichiarativo (1) misurare prima il costo del convertitore e la stabilità
dell’API. Per Earthly, Dagger, Pants, Buck2 e Please Build (55–56, 71–72) individuare un obiettivo
che giustifichi la ricostruzione del grafo di build. Le altre voci restano disponibili senza un ordine assegnato.

## Come decidere dopo la prova

**Esempio.** Nel negozio sia `composer test` sia la CI chiamano PHPUnit. Se eseguono la stessa suite
con gli stessi parametri e lo stesso ambiente, si conservano entrambe le fonti e si conta una sola suite.
Se la CI richiede MySQL, la prova deve mostrare anche se il servizio è disponibile.

Prima di ogni lotto fissare i casi positivi e negativi, la revisione dei progetti e l’esito atteso.
Confrontare le due revisioni di Daodan a parità di configurazione, senza IA. Se disponibile, ripetere
il confronto con IA e registrare separatamente i risultati.
La frequenza nel [corpus](../reference/reference-corpus.md) aiuta a scegliere l’ordine. Anche un solo
caso può rivelare una regola documentata e riutilizzabile.

| Misura | Che cosa registrare per progetto |
| --- | --- |
| Scoperta | Comandi aggiunti e persi, con file, posizione, argomenti e cartella. Per il lotto 1 contare i percorsi inventariati e gli avvisi corretti. |
| Esecuzione | Build iniziate e riuscite, suite partite e superate, avvii tentati e arrivati a `ready`. Annotare la causa di ogni blocco. |
| Errori | Falsi positivi, segnalazioni duplicate, condizioni scambiate per certezze e risultati prima validi che si perdono. |
| Manutenzione | Tempo e spazio aggiunti in Kiri, dipendenze, API interne e lavoro necessario a ogni aggiornamento. |

Proporre l’integrazione se recupera l’obiettivo previsto, i controlli negativi passano e le prove
conservano gli esiti già verificati. Se il costo resta incerto o si perde un esito, documentare la causa
prima di promuovere il lotto. Per la sola visibilità vale la [prova del primo lotto](#1-sistemi-cicd).

## Criteri di completamento

- Rispettare le [quattro fonti dei comandi](../adr/2026-12-18-take-programmatic-commands-from-four-sources.md).
  Provare prima lo strumento ufficiale offline. Dove serve una lettura statica, usare la grammatica o il contratto
  documentato e indicare il limite dello strumento. Ogni esecuzione del progetto resta in [Kiri](../overview/safety-model.md#in-the-container).
- Allineare il rilevamento in Stack Analyzer, il [registro dei servizi](../../daodan/data/service-registry.json)
  e il [catalogo](../reference/stack-catalog.md). Distinguere il riconoscimento di una tecnologia dall’estrazione
  di un comando e dalla sua esecuzione.
- Fissare prima della prova i casi positivi e negativi. Conservare un test o un benchmark rieseguibile,
  indicare i comandi recuperati o persi e aggiornare il [registro per operazione e versione](../upstream-gaps.md#version-support).
  In assenza di prova l’esito resta «non verificato».
- Valutare la [copertura del passo 9](copertura-dipendenze.md) per le dipendenze identificate, la loro provenienza,
  le versioni e le fonti di avvisi. Il passo 9 usa l’inventario già prodotto.

## 1. Sistemi CI/CD

[Il lettore CI](../../daodan/core/premap/renovate.py) riconosce i workflow in `.github/workflows/`,
`.forgejo/workflows/` e `.gitea/workflows/`, `.gitlab-ci.yml` e i manifesti SourceHut `.build.yml` e `.builds/*.{yml,yaml}`. Per le altre CI, `_other_ci`
confronta i percorsi con i [pattern di Renovate](../../daodan/data/ci-managers.json), anche in alcune cartelle
nascoste fuori dallo snapshot. L’avviso invita a controllare comandi e servizi a mano.

**Esempio.** Se il negozio traccia `Jenkinsfile` in Git, l’[indice dei file per il modello](../../daodan/core/delegated_tasks/commands.py)
può includerlo come testo anche se manca dal [registro dei formati](../../daodan/formats/data/file-formats.json).
Senza quell’elenco Git viene meno questa possibilità. In entrambi i casi il gestore Jenkins di Renovate cerca
`plugins.txt`, `plugins.yml` e `plugins.yaml`, quindi il nome `Jenkinsfile` non produce l’avviso.

Le 18 voci della tabella raggruppano **21 servizi**. Per i percorsi indicati, 13 servizi hanno un
pattern per `ci_not_read`. Gli **otto senza avviso** sono Jenkins, Tekton, AppVeyor, AWS CodeBuild,
Cirrus CI, Semaphore, Concourse e TeamCity. La ricognizione iniziale su 26 file riferiva nove CI
segnalate. Per confrontare quel risultato con i pattern disponibili occorre conservare e ripetere
la prova sugli stessi file.

**Prova di accettazione del primo lotto.** Verificare separatamente inventario e avviso, con e senza elenco
Git. Ogni pipeline riconosciuta e non letta deve avere un solo `ci_not_read` con il percorso. Una pipeline
già letta e un file estraneo non devono riceverlo. Rispettare le esclusioni del progetto. Dove i pattern
[estratti da Renovate](../../benchmarks/minimum-product/ci_managers.py) mancano, documentare la fonte
del rilevamento e rivedere la [decisione sulle CI](../adr/2026-12-21-preserve-ci-alternatives-and-report-unread-configuration.md)
prima di estenderla.

**Stato del Lotto 1 (visibilità e `ci_not_read`).** Con `Jenkinsfile` in `manifests`, `.groovy` in `documents`, le
cartelle nascoste CI in `read_dot_directories` ([`file-formats.json`](../../daodan/formats/data/file-formats.json)),
`.teamcity/` registrato a livello di file (`language` `None`), l’inclusione di `renovate.unread_ci_file` negli indici
[`evidence`](../../daodan/core/delegated_tasks/commands.py) e [`module_commands`](../../daodan/core/delegated_tasks/module_commands.py)
e la tabella dichiarativa `CI_PIPELINE_PATTERNS` in [`renovate.py`](../../daodan/core/premap/renovate.py)
(`ci-prerequisites-v13`), tutti i 21 servizi delle voci 1–18 entrano nello snapshot e nelle evidenze per il modello con
e senza Git ed emettono un solo `ci_not_read` per file non letto, senza falsi positivi sulle tre CI già lette né su
`plugins.txt`, `action.yml`, `project.toml`, Compose, Kubernetes o Helm ([matrice di test](../../tests/test_findings_ci.py)). Il riconoscimento in Stack Analyzer resta
invariato e l’estrazione programmatica dei comandi dalle pipeline non lette resta aperta per i lotti successivi
(la colonna *Stato attuale per questi file* nella tabella seguente fotografa la base `915a17a3c` prima del Lotto 1).
Dopo il Lotto 9 i servizi della matrice sono 19: Forgejo e Gitea Actions sono passate tra le CI lette.

**Stato del Lotto 9 (Forgejo Actions e Gitea Actions, voci 2 e 3).** Il lettore dei workflow di GitHub legge anche i
file YAML nella radice di `.forgejo/workflows/` e `.gitea/workflows/` (`WORKFLOW_FOLDERS` in
[`renovate.py`](../../daodan/core/premap/renovate.py)): servizi, versioni degli strumenti, Compose, build, suite,
pacchetti APT e verdetto di ogni job.

**Esempio.** Il negozio ha `.forgejo/workflows/test.yml` con `runs-on: docker`, una matrice `php: ['8.3', '8.4']` e il
passo `php${{ matrix.php }} ./vendor/bin/phpunit`. Daodan elenca la suite PHPUnit, perché ogni riga della matrice
lancia la stessa, e non dà più `ci_not_read` su quel file. L’etichetta `docker` non dice quale sistema c’è sotto: i
passi del job restano da controllare a mano, con la causa scritta accanto.

- **Quale cartella vale.** Forgejo usa la prima che esiste tra `.forgejo`, `.gitea` e `.github`. Gitea usa la prima tra
  `.gitea` e `.github`. Il repository non dice su quale server gira, quindi Daodan legge tutte e tre.
- **Che cosa resta non letto.** Le sottocartelle (`.forgejo/workflows/nightly/ci.yml`), che entrambi i server eseguono,
  e le cartelle dentro un modulo danno un `ci_not_read`.
- **Etichette del runner.** `ubuntu-latest` e `ubuntu-24.04` valgono come Ubuntu. Chi amministra il server può
  associarle a un’altra immagine e il repository non lo mostra. `docker`, `self-hosted` e un’etichetta con `:` restano
  senza verdetto. `windows-*` e `macos-*` sono esclusi.
- **Prove.** [`tests/test_forgejo_gitea_actions.py`](../../tests/test_forgejo_gitea_actions.py) usa il comando vero del
  container, la libreria YAML e il valutatore di GitHub. L’esecuzione in Kiri e su un runner Forgejo o Gitea resta non
  verificata.

### Come recuperare i comandi

**Esempio.** Nel negozio, `pipeline { … }` può contenere l’immagine Docker e un passo `sh`. Con
`if (env.BRANCH_NAME == 'main')` il comando resta leggibile ma il ramo attivo dipende dall’ambiente.
Se il file contiene solo `@Library('shop-lib') _` e `standardPipeline(app: 'shop')`, i comandi della
libreria esterna mancano dal repository.

- **Script** indica un candidato all’estrazione offline, senza account e senza eseguire il progetto.
  La ricognizione riporta prove preliminari per Travis CI, Google Cloud Build, Buildkite e Tekton.
  Per Jenkins riporta solo esempi sintetici, circa 100 MB aggiuntivi nel container e l’uso di un’API interna del plugin.
- **Modello** indica la via da seguire quando manca un estrattore ufficiale offline dei passi o la pipeline
  è un programma. Il testo resta consultabile dalla persona e dal modello, con le condizioni irrisolte
  esplicite. Per CircleCI la risoluzione remota comporterebbe l’invio del file al servizio.
- **Dato esterno** indica una lacuna da dichiarare quando la configurazione vive altrove, comprese librerie
  condivise, credenziali e macchine definite solo sul server CI.

| # | Servizio | File o percorso | Stato attuale per questi file | Via da valutare |
| ---: | --- | --- | --- | --- |
| 1 | Jenkins | `Jenkinsfile`, `.jenkins/` | [Regola di stack](../../stack-analyzer/src/rules/ci/jenkins.ts) presente. `Jenkinsfile` fuori dallo snapshot e senza avviso | Script per il dichiarativo, modello per Groovy imperativo, dato esterno per librerie remote |
| 2 | Forgejo Actions | `.forgejo/workflows/*.{yml,yaml}` | `ci_not_read` tramite `github-actions`. Manca una regola Forgejo | Script con il lettore Actions |
| 3 | Gitea Actions | `.gitea/workflows/*.{yml,yaml}` | `ci_not_read` tramite `github-actions`. La [regola Gitea](../../stack-analyzer/src/rules/tool/gitea.ts) rileva l’SDK Go | Script con il lettore Actions |
| 4 | Travis CI | `.travis.yml`, `.travis.yaml` | `travisci` nello stack e `ci_not_read` | Script |
| 5 | Google Cloud Build | `cloudbuild.yaml`, `cloudbuild.yml` | `ci_not_read`. La regola `gcp.cloudbuild` usa dipendenze e risorse Terraform | Script |
| 6 | Buildkite | `.buildkite/pipeline.yml`, `buildkite.yml` | `ci_not_read`. Stack Analyzer cerca [passi con comandi](../../stack-analyzer/src/rules/spec/hosts/configSignals.ts) in `.buildkite/pipeline.{yml,yaml}` | Script |
| 7 | Tekton | `.tekton/*.yaml` | Catalogo a `none` e nessun avviso. Il gestore `tekton` ha zero pattern | Script |
| 8 | CircleCI | `.circleci/config.yml` | `circleci` nello stack e `ci_not_read` | Modello |
| 9 | Azure Pipelines | `azure-pipelines.yml`, `.azuredevops/*.yml` | `ci_not_read`. La regola `azure.ci` cerca `azure-pipelines.{yml,yaml}` | Modello |
| 10 | Bitbucket Pipelines | `bitbucket-pipelines.yml` | Regola di stack e `ci_not_read` | Modello |
| 11 | AppVeyor | `appveyor.yml`, `.appveyor.yml` | Nessun avviso. La regola di stack cerca `.appveyor.{yml,yaml}` | Modello |
| 12 | AWS CodeBuild | `buildspec.yml` | Nessun avviso. La [regola dello stack](../../stack-analyzer/src/rules/ci/aws.codebuild.ts) usa SDK, Terraform e GitHub Actions | Modello |
| 13 | Woodpecker CI | `.woodpecker.yml`, `.woodpecker/*.yml` | `woodpecker-ci` a `none` e `ci_not_read` | Modello. La validazione del file da sola non estrae i passi |
| 14 | Drone CI | `.drone.yml` | `droneci` nello stack e `ci_not_read` | Modello |
| 15 | Crow CI | `.crow.yml`, `.crow/*.yml` | `ci_not_read`, senza regola di stack dedicata | Modello |
| 16 | Cirrus CI | `.cirrus.yml`, `.cirrus.yaml` | `cirrusci` nello stack, nessun avviso | Modello |
| 17 | Bitrise / Vela CI | `bitrise.yml` / `.vela.yml` | `ci_not_read`, senza regole di stack dedicate | Modello |
| 18 | Semaphore / Concourse / TeamCity | `.semaphore/semaphore.yml`, `concourse-ci/`, `.teamcity/` | Nessun avviso. `semaphore` a `none`, regole per `concourseci` e `teamcity` | Modello per i file locali, dato esterno per le sole impostazioni sul server |

## 2. Task runner e script Python

**Esempio.** Nel negozio la CI invoca `pdm run ci`. Il [lettore Python](../../daodan/core/premap/python_tests.py)
riconosce `pytest` quando trova `pdm run pytest`, ma non risolve il nome `ci` nello script corrispondente.
Il risultato atteso è poter risalire alla suite e alle variabili d’ambiente dallo script, come per
[Poe the Poet](../../daodan/core/premap/poe.py).

**Stato del Lotto 2 (lettura statica ed espansione CI di Hatch, PDM, Taskipy e Pipenv, voci 19–22).** Con
[`python_scripts.py`](../../daodan/core/premap/python_scripts.py) integrato in
[`command_nodes.py`](../../daodan/core/premap/command_nodes.py),
[`python_tests.py`](../../daodan/core/premap/python_tests.py) (`daodan/premap/v9`) e
[`renovate.py`](../../daodan/core/premap/renovate.py) (`ci-prerequisites-v14`), Daodan legge con `tomllib` e la
grammatica `toml` di tree-sitter (zero espressioni regolari) i nodi comando statici e srotola nei workflow CI le
invocazioni di **Hatch** (`[tool.hatch.envs.*.scripts]` e `hatch.toml`, ereditarietà `template`/`default`, `detached`,
`env-vars`, `matrix`, selettori `+py=...`, prefisso `-` e `hatch run` / `hatch env run` / `hatch test`), **PDM**
(`[tool.pdm.scripts]`: `cmd`, `shell`, `composite`, `pre_*`/`post_*`, `--skip`, `_` condiviso, `env`, `working_dir`,
lacuna statica per `env_file` e guardia non-shell su `{call}`), **Taskipy** (`[tool.taskipy.*]` con `variables`
ricorsive, `settings`, `pre_*`/`post_*` e isolamento da Go Task `Taskfile.*`) e **Pipenv** (`Pipfile` `[scripts]`),
mantenendo condizionali le espressioni di matrice CI irrisolte (`${{ matrix.env }}` in `locust`) e terminando sui
riferimenti ciclici ([test positivi e negativi](../../tests/test_python_script_runners.py)). Stack Analyzer
(`1.27.6-daodan.28`), [`service-registry.json`](../../daodan/data/service-registry.json),
[`stack-catalog.md`](../reference/stack-catalog.md), [`stack-review.json`](../../benchmarks/secret-detection/stack-review.json),
[`ecosystems.py`](../../daodan/core/ecosystems.py), [`copertura-dipendenze.md`](copertura-dipendenze.md) e il
[registro delle versioni](../upstream-gaps.md#toolchains-and-build-tools) sono allineati; l’esecuzione viva in Kiri dei
quattro strumenti e le voci 23–26 (Nox, Invoke, Doit, Pixi) restano aperte per i lotti successivi (la tabella seguente
conserva la fotografia iniziale del piano).

| # | Strumento | Dove cercare | Che cosa manca |
| ---: | --- | --- | --- |
| 19 | Hatch | `pyproject.toml`, `[tool.hatch.envs.*.scripts]`, `hatch.toml` | Daodan legge le dipendenze. Restano gli script e le matrici di ambiente per `hatch run test` e `hatch test`. |
| 20 | PDM | `pyproject.toml`, `[tool.pdm.scripts]` | Daodan legge le dipendenze. Restano `cmd`, `shell`, `call` e le sequenze `composite` di `pdm run`. |
| 21 | Taskipy | `pyproject.toml`, `[tool.taskipy.tasks]` | Collegare `task <nome>` ai comandi e ai relativi `pre_<nome>` e `post_<nome>`. |
| 22 | Pipenv | `Pipfile`, `[scripts]` | Il gestore è riconosciuto. Restano gli script richiamati da `pipenv run <nome>`. |
| 23 | Nox | `noxfile.py` | Elencare le sessioni di test e verifica. Provare `nox --list-sessions --json` in Kiri. |
| 24 | Invoke (pyinvoke) | `tasks.py`, `invoke.yaml` | Individuare i task con `@task`. Provare `invoke --list --list-format=json` in Kiri. |
| 25 | Doit (pydoit) | `dodo.py`, `pyproject.toml`, `[tool.doit]` | Ricostruire le dipendenze fra task. Provare `doit list` in Kiri. |
| 26 | Pixi | `pixi.toml`, `[tasks]`, `pyproject.toml`, `[tool.pixi.tasks]` | Associare i task agli ambienti Conda, PyPI e Rust. |

## 3. Processi e configurazioni di avvio

**Esempio.** Il `Procfile` del negozio dichiara `web: gunicorn shop:app` e `css: npm run watch`.
Un [file tracciato da Git](../../tests/test_findings_reuse.py) può già arrivare al modello.
Il lettore proposto mostrerebbe separatamente il comando del server e quello che aggiorna i fogli di stile.

**Stato del Lotto 5 (`Procfile` e `Procfile.dev`).** Con `Procfile` e `Procfile.dev` registrati in `manifests`
([`file-formats.json`](../../daodan/formats/data/file-formats.json), escludendo il falso avviso `no_analyzer` per la voce
Linguist `"Procfile"`), il lettore statico [`procfile.py`](../../daodan/core/premap/procfile.py) (`procfile@daodan/premap/v2`)
e [`command_nodes.py`](../../daodan/core/premap/command_nodes.py) distinguono `web:` (unico processo promosso in `starts`
con `mode` `start` o `dev`, porta letterale estratta dall'AST Bash e `port: None` quando la porta arriva da `$PORT`) da
`release:` e dai processi ausiliari o watcher degli asset (`worker:`, `webpack:`, `js:`, `css:`, mantenuti come nodi
comando distinti con riga esatta, vedi [`test_procfile.py`](../../tests/test_procfile.py) sui casi Bakerydemo, DocuSeal e Linkding).
In Stack Analyzer e nel registro servizi l'ID `foreman` resta assegnato a The Foreman, mentre gli avviatori Procfile sono
tracciati separatamente (`foreman-procfile`, `honcho`, `overmind`).

| # | Strumento | Dove cercare | Che cosa manca |
| ---: | --- | --- | --- |
| 27 | Procfile (Foreman, Honcho, Overmind) | `Procfile`, `Procfile.dev` | Distinguere `web:`, `worker:`, `js:` e `css:`. L’ID `foreman` del registro indica [un altro progetto](https://theforeman.org/). |
| 28 | Process Compose | `process-compose.yaml`, `process-compose.yml` | Leggere comandi, dipendenze, porte e `readiness_probe` dei processi locali. |
| 29 | s6-overlay (s6-rc) | `s6-rc.d/*/run`, `services.d/*/run` | Risalire agli script di avvio dei servizi nel container. |
| 30 | Supervisord | `supervisord.conf`, `supervisor/*.conf` | Collegare `command`, `directory` ed `environment` a ciascun `[program:<nome>]`. |
| 31 | PM2 | `ecosystem.config.js`, `.cjs`, `.json` | Ricostruire i processi Node.js da `script`, `args`, `cwd` ed `env`. |
| 32 | mprocs | `mprocs.yaml`, `mprocs.json` | Elencare i comandi che `procs` avvia insieme in sviluppo. |
| 33 | Air (Go) | `.air.toml`, `.air.conf` | Separare il comando di compilazione `cmd` da `bin` o `full_bin`. |
| 34 | Nodemon | `nodemon.json`, `nodemonConfig` in `package.json` | Ricostruire `exec`, argomenti e ambiente di avvio. |
| 35 | VS Code Tasks e Launch | `.vscode/tasks.json`, `.vscode/launch.json` | Il modello può consultare il testo. Manca la lettura strutturata di task, `program`, `args`, `cwd` ed `env`. |

## 4. Rust, Go, Markdown e TOML

**Esempio.** Il negozio definisce un profilo `ci` in `.config/nextest.toml`. Il profilo da solo non dice
quali test siano partiti. Un lettore potrebbe collegarlo a `cargo nextest run --profile ci` se il workflow
dichiara quel comando.

**Stato del Lotto 6 (cargo-nextest, voce 36).** Daodan riconosce `cargo-nextest` nello stack da
`.config/nextest.toml` e ne legge i profili ([`nextest.py`](../../daodan/core/premap/nextest.py)). Un `cargo nextest run`
di GitHub Actions, GitLab CI o SourceHut è una suite con le parole del progetto, il profilo e il file che lo contiene
([`renovate.py`](../../daodan/core/premap/renovate.py), `ci-prerequisites-v15`). Pacchetti APT, passi, servizi e variabili
del suo job restano legati a lei. Il file da solo, `archive`, `list`, `show-config`, `self` e `run --no-run` non sono
suite. Kiri non installa nextest: al passo 7 [`rust.py`](../../daodan/core/dynamic/rust.py) esegue gli stessi test con
`cargo test` sotto Callgrind ([decisione](../adr/2026-12-27-observe-nextest-suites-with-cargo-test-under-callgrind.md)) e una lacuna dice che cosa cambia. Le
[prove](../../tests/test_cargo_nextest.py) usano i passi di Halloy e Neovide e le forme di Atuin, LLDAP e ratatui. Il passo
di Halloy che installa i pacchetti ne legge una parte da `.github/linux-deps.txt` con `$(cat …)`: Daodan non ne installa
nessuno, e la lacuna nomina quelli scritti nel passo (`git`, `mold`, `clang`), non quelli del file. Un'altra dice che ai
test manca `RUSTFLAGS`, che viene dalla matrice. Restano aperti le suite di GitUI dietro `make test`, le pipeline
Buildkite di Atuin, `cargo llvm-cov nextest` e gli alias di Cargo. Il 27 dicembre 2026 due suite di
nextest sono girate in Kiri: [quella di un negozio inventato](https://github.com/acaprino/daodan/actions/runs/52087441568), 5 test su 5, e
[quella di Neovide](https://github.com/acaprino/daodan/actions/runs/52087443932), 234 su 237. Gli altri tre avviano `nvim`, che installa
un'azione del job che Daodan non esegue. La tabella seguente
conserva la fotografia iniziale del piano.

| # | Strumento | Dove cercare | Che cosa manca |
| ---: | --- | --- | --- |
| 36 | cargo-nextest | `.config/nextest.toml`, `cargo nextest run` | Associare runner e profili alle suite Cargo. |
| 37 | cargo-make | `Makefile.toml` | Collegare i task di `cargo make` alle loro dipendenze e ai flussi CI. |
| 38 | cargo-xtask | `.cargo/config.toml`, `[alias]`, crate `xtask` | Seguire l’alias fino al programma di build, generazione del codice o test. |
| 39 | Bacon | `bacon.toml` | Leggere `command = [...]` in `[jobs.*]`. |
| 40 | Mask | `maskfile.md` | Leggere titoli e blocchi di codice con la grammatica dello strumento. |
| 41 | xc | `README.md`, sezione `## Tasks` | Provare `xc -list` per identificare i task che lo strumento riconosce. |
| 42 | Mage | `magefile.go`, `magefiles/*.go` | Elencare i target Go con `mage -l` in Kiri. |
| 43 | GoReleaser | `.goreleaser.yaml`, `.goreleaser.yml` | Leggere `before.hooks` e i punti d’ingresso `builds[*].main`. |

Per Mask e xc occorre verificare che sia lo strumento a dichiarare il task. Le istruzioni generiche
di un README restano materiale per il modello, secondo la [decisione sulle fonti](../adr/2026-12-18-take-programmatic-commands-from-four-sources.md).

## 5. Node.js e monorepo

**Esempio.** Nel negozio, `"test": "wireit"` rimanda a `wireit.test.command`, che contiene `vitest run`.
Il [lettore npm](../../daodan/core/premap/npm_tests.py) vede lo script `test`. Per mostrare anche
la suite Vitest e le sue dipendenze occorre seguire il rimando a Wireit.

**Stato del Lotto 3 (`Wireit`, `npm-run-all` / `npm-run-all2`, `Concurrently`).** Il modulo statico
[`npm_wrappers.py`](../../daodan/core/premap/npm_wrappers.py), collegato a [`command_nodes.py`](../../daodan/core/premap/command_nodes.py),
[`npm_tests.py`](../../daodan/core/premap/npm_tests.py) (`v10`), [`npm_start.py`](../../daodan/core/premap/npm_start.py) (`v9`) e
[`renovate.py`](../../daodan/core/premap/renovate.py), risolve `wireit.<script>.command`, `dependencies` (locali, con prefisso `:` e
tra pacchetti) e `service`, espande in ordine `run-s`, `run-p` e `npm-run-all` con globbing per segmento `:` e argomenti
inoltrati, ed espande `concurrently` (abbreviazioni `<pm>:<pattern>` con esclusioni `(!...)` e comandi shell paralleli),
distinguendo il server applicativo dai watcher/checker secondari ([`test_npm_script_wrappers.py`](../../tests/test_npm_script_wrappers.py)
sui casi Blueprint e Bootzooka) e allineando Stack Analyzer (`wireit`, `npm-run-all`, `concurrently`). L'esecuzione diretta in Kiri resta da misurare per versione.

| # | Strumento | Dove cercare | Che cosa manca |
| ---: | --- | --- | --- |
| 44 | Wireit | `package.json`, `wireit` | Risolvere `wireit.<script>.command` e `dependencies`. |
| 45 | npm-run-all / npm-run-all2 | `package.json`, `run-s`, `run-p` | Espandere famiglie come `test:*` e `dev:*` rispettando l’esecuzione in serie o in parallelo. |
| 46 | Concurrently | `package.json`, `concurrently` | Individuare i comandi paralleli, inclusi `npm:server` e `npm:client`. |
| 47 | Moon (moonrepo) | `.moon/workspace.yml`, `moon.yml` | Correlare task e toolchain dei monorepo JS, Rust, Go e Python. Valutare `moon query tasks`. |
| 48 | Lage | `lage.config.js`, `lage` in `package.json` | Ricostruire le pipeline di build, test e lint dei workspace npm, pnpm e Yarn. |
| 49 | Gulp | `gulpfile.js`, `.mjs`, `.ts` | Già riconosciuto nello stack. Provare `gulp --tasks-json` in Kiri per ricavare il grafo dei task. |
| 50 | Grunt | `Gruntfile.js`, `Gruntfile.cjs` | Già riconosciuto nello stack. Collegare i task a `grunt.initConfig` e `registerTask`. |

## 6. Ambienti di sviluppo e build in container

**Esempio.** Il Dev Container del negozio installa i pacchetti con `postCreateCommand` e avvia il server con
`postStartCommand`. La mappa mostra i due comandi con la loro riga e propone come avvio solo il server.
Con `"forwardPorts": [8000]` l'avvio ha la porta 8000. Con `[8000, 5432]` resta senza porta, perché il file
non dice quale delle due sia del server.

**Stato del Lotto 10 (`devcontainer.json`).** Il lettore statico
[`devcontainer.py`](../../daodan/core/premap/devcontainer.py) (`devcontainer@daodan/premap/v1`) e
[`command_nodes.py`](../../daodan/core/premap/command_nodes.py) leggono come JSONC i tre percorsi della specifica
(`.devcontainer/devcontainer.json`, `.devcontainer/<profilo>/devcontainer.json`, `.devcontainer.json`), ora nello
snapshot con e senza Git. Ogni comando del ciclo di vita è un nodo con la sua riga. `initializeCommand` appartiene
alla macchina di chi sviluppa e non è mai un avvio, come i tre comandi di creazione. `postStartCommand` e
`postAttachCommand` danno un avvio solo quando il programma serve l'applicazione. Le porte dichiarate non creano
avvii ([`test_devcontainers.py`](../../tests/test_devcontainers.py), con il file di Symfony Demo). Stack Analyzer
riconosce `devcontainers`. Restano nodi i server avviati da uno script di shell, da `make` o da `node <file>`. La prova in Kiri è da fare e
la copertura delle `features` è nel [piano delle dipendenze](copertura-dipendenze.md#programmi-esterni-sistema-e-immagini).

| # | Strumento | Dove cercare | Che cosa manca |
| ---: | --- | --- | --- |
| 51 | Dev Containers | `.devcontainer/devcontainer.json` | Provare in Kiri un avvio letto dal file. Unire i metadati di immagini e `features` e seguire gli script del progetto. |
| 52 | Devbox | `devbox.json` | Leggere pacchetti Nix, `init_hook` e `shell.scripts` per `devbox run`. |
| 53 | Devenv | `devenv.nix`, `devenv.yaml` | Individuare pacchetti, servizi locali, `processes` e `scripts`. |
| 54 | Flox | `.flox/env/manifest.toml` | Collegare `[install]`, `[vars]`, `[hook]` e `[services]`. |
| 55 | Earthly | `Earthfile` | Ricostruire i target containerizzati come `+build` e `+test` e le relazioni fra target. |
| 56 | Dagger | `dagger.json` | Individuare moduli e funzioni CI in Go, Python o TypeScript. |
| 57 | Tilt | `Tiltfile` | Il catalogo riporta `tilt` a `none`. Restano build, `local_resource`, `serve_cmd` e inoltri di porte Kubernetes e Docker. |

## 7. Git hook e controlli in CI

**Esempio.** Nel workflow del negozio compare solo `pre-commit run --all-files`. Un hook `repo: local`
dichiara `entry: pytest`. Seguendo quella voce si potrebbe mostrare quale controllo il workflow richiede
e da quale file proviene.

| # | Strumento | Dove cercare | Che cosa manca |
| ---: | --- | --- | --- |
| 58 | pre-commit / prek | `.pre-commit-config.yaml` | Daodan riconosce la dipendenza `pre-commit`. Restano prek, gli hook standard e i campi `entry` e `language` di quelli locali. |
| 59 | Lefthook | `lefthook.yml`, `.lefthook.yml` | Leggere `commands`, `scripts`, `run` e `root` per gruppo. |
| 60 | hk | `hk.pkl` | Individuare hook e controlli dell’ecosistema mise. |
| 61 | Overcommit | `.overcommit.yml` | Collegare hook e suite di verifica di progetti Ruby e Rails. |
| 62 | Trunk Check | `.trunk/trunk.yaml` | Ricavare runtime, linter e `actions` personalizzate. |
| 63 | GrumPHP | `grumphp.yml`, `grumphp.yml.dist` | Distinguere i task PHP, fra cui PHPUnit, Pest, PHPStan e Psalm. |

## 8. PHP, Ruby, .NET, C/C++ e build poliglotte

**Esempio.** Nel negozio `composer test` richiama PHPUnit tramite `scripts` in `composer.json`.
Daodan legge le dipendenze Composer. Il lettore proposto mostrerebbe il comando della suite e terrebbe
distinti gli script eseguiti durante l’installazione.

**Stato del Lotto 4 (`Composer Scripts`).** Il lettore statico [`composer_scripts.py`](../../daodan/core/premap/composer_scripts.py)
(`composer-scripts@daodan/premap/v1`), collegato a [`command_nodes.py`](../../daodan/core/premap/command_nodes.py),
[`renovate.py`](../../daodan/core/premap/renovate.py) (`composer-scripts-ci-v2`) e [`dynamic/__init__.py`](../../daodan/core/dynamic/__init__.py),
risolve gli script utente di `composer.json` (`@php`, `@composer`, `@putenv`, catene `@<script>`), collega `composer test` /
`composer run[-script]` e `./vendor/bin/phpunit` / `php artisan test` / `vendor/bin/pest` alle suite PHPUnit e Pest (inclusi
prerequisiti APT e servizi CI come MySQL in BookStack), estrae gli avvii `dev`/`serve`/`start` ignorando
`Composer\Config::disableProcessTimeout` e i callback statici PHP (`Vendor\Class::method`), e mantiene separati tutti i
26 hook del ciclo di installazione Composer e le mappe plugin come `auto-scripts` ([`test_composer_scripts.py`](../../tests/test_composer_scripts.py)).
Nel passo 7 `phpunit` e `pest` emettono `runner_not_observed` senza essere dirottati sugli osservatori Node/Python nei
progetti poliglotti.

| # | Strumento | Dove cercare | Che cosa manca |
| ---: | --- | --- | --- |
| 64 | Composer Scripts | `composer.json`, `scripts` | Risolvere `composer test`, `composer dev` e gli script post-installazione. |
| 65 | Rake | `Rakefile` | [Stack Analyzer lo associa a Ruby](../../stack-analyzer/src/rules/spec/ruby/index.ts). Per i task documentati provare `bundle exec rake -T` in Kiri. |
| 66 | Cake (C# Make) | `build.cake`, `cake.config` | Individuare build e test .NET di `dotnet cake`. |
| 67 | NUKE | `.nuke/`, `build/_build.csproj` | Ricostruire i target C# di build e test. |
| 68 | Xmake | `xmake.lua` | Individuare target C/C++, test e generazione di `compile_commands.json`. |
| 69 | SCons | `SConstruct`, `SConscript` | Individuare build C/C++ definite in Python e supporto a `compilation_db`. |
| 70 | Waf / Premake5 | `wscript` / `premake5.lua` | Identificare configurazioni e target generati per C/C++. |
| 71 | Pants (pantsbuild) | `pants.toml`, `BUILD` | Collegare target di build, test e pacchettizzazione per monorepo Python, Go e JVM. |
| 72 | Buck2 / Please Build | `.buckconfig`, `BUCK` / `.plzconfig` | Ricavare il grafo dei target di build e test per più linguaggi. |

## 9. Sette approfondimenti

**Esempio.** Nel negozio `deno task ok` esegue prima i controlli di formato, poi `deno task test`.
Daodan riconosce già il workspace. La prova deve mostrare se riesce a collegare il passo CI alla
suite mantenendo l’ordine dei controlli, come nel [riferimento SaaSKit](../../examples/saaskit-deno/commands.json).

Per Deno e Bake ci sono già casi da cui partire. Per gli altri cinque approfondimenti isolare
prima un comando o un prerequisito che sfugge al supporto esistente.

| # | Ambito | Copertura di partenza | Verifica proposta |
| ---: | --- | --- | --- |
| 73 | Deno Tasks | [Unità e workspace](../../daodan/core/build_units.py) da `deno.json` e `deno.jsonc`, con lettura degli alias di importazione | Seguire `tasks` e i richiami fra task. Conservare argomenti e dipendenze, segnalare eventuali cicli. |
| 74 | Bun Shell | [Bun](../reference/build-tools/bun.md) copre già `bun run <script>` e `bun test` | Verificare se il lettore riconosce lo stesso script quando `bun run` usa l’opzione `--shell=bun`. Tenere separati i comandi generati nel codice JavaScript. |
| 75 | Script uv e PEP 723 | [uv](../reference/build-tools/uv.md) gestisce i progetti. Il [lettore Python](../../daodan/core/premap/command_nodes.py) individua programmi con `__main__` | Per `uv run --script` associare `requires-python` e `dependencies` del blocco `# /// script` al solo script, senza attribuirli all’intero progetto. |
| 76 | Bazelisk e target Bazel | [Bazel](../reference/build-tools/bazel.md) produce già nodi `build`, `run` e `test`. L’[indicizzatore C/C++](../../daodan/core/indexers/clang.py) considera la versione dichiarata | Confrontare i target selezionati dalla CI con quelli di `bazel query` e verificare la versione effettiva rispetto a `.bazelversion`. |
| 77 | Docker Bake | [BuildKit e Buildx](../../daodan/core/premap/dockerfile.py) leggono Dockerfile e build indicate da Compose o CI | Provare `docker buildx bake --print` in Kiri su [Vaultwarden](../../examples/vaultwarden/commands.json). Distinguere il gruppo predefinito da un target esplicito di `docker-bake.hcl` senza pubblicare immagini. |
| 78 | systemd e altri gestori di servizi | Per un binario [Cargo](../adr/2026-12-24-start-a-cargo-binary-with-the-subcommand-its-systemd-service-gives.md) già dichiarato, Daodan usa il sottocomando di `ExecStart` se tutti i servizi pertinenti concordano | Valutare lo stesso principio per altri eseguibili. Escludere `oneshot`, valori sensibili e comandi discordanti. Un’unità da sola non autorizza un avvio. |
| 79 | Ansible e Molecule | [Stack Analyzer](../../stack-analyzer/src/rules/iac/ansible.ts) riconosce Ansible da dipendenze, immagini e azioni CI | Collegare `molecule test` a `molecule/<scenario>/molecule.yml` e ai prerequisiti dei playbook locali. Segnalare ciò che dipende da host o inventari esterni. |
