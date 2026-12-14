## Appendice B. Programmi esterni e librerie native

Questa appendice tratta il software che non arriva da un gestore di pacchetti di linguaggio: programmi esterni,
librerie native statiche e dinamiche, runtime, server e copie incorporate. Il modello è uno solo e basato sulle
prove (r6 §5, con le correzioni di r6-verify). I nomi dei prodotti servono solo a metterlo alla prova: non esiste
codice, tabella o ramo per un prodotto. Il passo 9 resta consumatore. Ogni prova nasce nel passo che la possiede
(`AGENTS.md:27-49`).

### B.1 Che cosa esiste oggi nel codice

| Dove | Che cosa produce | Passo | Limite per la sicurezza |
|---|---|---|---|
| `daodan/core/preparation/system_packages.py:173-177` | nomi APT dai comandi letterali di CI e Dockerfile (grammatica Bash), riga `{"ecosystem":"apt","name":…}` | 3-4 (lettura), Kiri (installazione) | nessuna versione e nessuna distribuzione. La versione installata dipende dall'immagine di Kiri, non dal runner o dalla produzione del progetto |
| `daodan/core/preparation/libraries.py:16-22,140-160` | `ldd` in Kiri sugli oggetti condivisi del progetto e degli ambienti. Le librerie mancanti diventano pacchetti Ubuntu tramite `data/system-libraries.tsv` e `apt-get` | Kiri | prova solo «mancante → installata». Non registra un fatto con pacchetto e versione, e non elenca le librerie già presenti |
| `daodan/core/indexers/clang.py:1087-1128` (`PACKAGE_MAP`), `daodan/core/indexers/clang_run.py:198-218` | per ogni cartella di include di sistema, il pacchetto dpkg o apk che possiede più file, come `nome@versione` dentro i simboli SCIP | 6 | `_clean` sostituisce ogni carattere fuori da `[A-Za-z0-9_.-]`: `1:2.3-1ubuntu1~22.04` diventa `1_2.3-1ubuntu1_22.04` e perde epoca e tilde. Nome binario (`libssl-dev`), non sorgente. Gestore `.`. Descrive l'immagine dove gira l'indice (spesso Kiri). Arrivo end-to-end nell'inventario: **non accertato** (catena letta, non eseguita) |
| `daodan/core/docker_build.py:466` (`sourced`), `:114` (`pinned`) | sorgenti apk e apt dell'immagine base; digest risolto per la build | Kiri (build) | nessun inventario dei pacchetti dell'immagine, nessun `os-release`, digest non registrato come identità |
| `daodan/core/premap/profiles.py:93-169` | immagini dei carichi resi da `helm template`, Kustomize e Skaffold | 4 | il passo 9 non legge `profiles` (`daodan/security/inventory.py:141`) |
| facet `toolchains` | toolchain richieste | 4 | versione installata da mise non registrata. Cicli endoflife solo per `node` e `python` a tre parti (`daodan/security/scan.py:149-160`) |

Il registro ha `apt` (alias `apt-get`) e, come namespace separati, `deb`, `dpkg`, `apk`, `rpm`, `dnf`, `yum`, `zypper`,
`homebrew`, `winget`, `chocolatey`, `scoop`, tutti senza PURL e senza feed (`daodan/core/ecosystems.py:46-48`). La
stessa libreria vista da `apt-get install libssl3` e dal database dpkg diventerebbe due componenti, e il namespace non
porta distribuzione e release. `daodan/core/versions.py:28-37` conosce solo PEP 440 e SemVer: dpkg, RPM EVR, apk,
pacman e Homebrew sollevano `unsupported version ecosystem`.

Infrastruttura di Daodan, da non attribuire mai al progetto: l'immagine di preparazione `buildpack-deps:noble@sha256:890e8b5c…`
(`daodan/core/preparation/__init__.py:146`), che contiene già `libssl-dev`, `libpng-dev`, `libjpeg-dev`,
`libmagickwand-dev`, `libsqlite3-dev`, `libpq-dev`, `libcurl4-openssl-dev` (Dockerfile ufficiale `master`, verificato il
2026-12-13; che il digest fissato coincida con `master` è **non accertato**); `git` installato da Kiri
(`IMAGE_NEEDS = ("git",)`, `daodan/core/preparation/__init__.py:218`); il proxy `python:3.13-alpine`; BuildKit; gli
strumenti scaricati con hash (mise, Renovate 44.239.1, Helm 4.3.2, Bear, scip-clang). Oggi una prova raccolta in Kiri
(clang, `ldd`) non porta il segno dell'ambiente da cui viene.

### B.2 Entità: componente, prova, menzione

```
Component = { identity: PURL (tipo, namespace o vendor, nome, versione, qualificatori distro/arch/epoch),
              origin: registro, repository_url o vcs_url (D5),
              source_package?: PURL del pacchetto sorgente (deb, rpm, apk),
              scheme: schema di versione in daodan/core/versions.py,
              environment, location? }
Evidence  = { kind, owner_step, environment, scope, confidence, observed_at,
              provenance: {file | digest | command | record},
              tool: {name, version, sha256} }
Mention   = { name, site, owner_step, reason }        # nessuna versione, nessuna identità tipizzata
```

- Un **componente** nasce solo da una prova che porta identità e versione dallo **stesso strumento**: il database dei
  pacchetti, un lock, un SBOM con PURL, la nota ELF di pacchetto, il gestore di toolchain.
- Una prova che dà solo un nome (una stringa in un comando, il nome di un servizio, il nome di un file, un `ffmpeg` in
  una chiamata di processo) produce una **menzione**. La menzione resta visibile in un elenco a parte del rapporto, con
  il sito e il passo che l'ha vista. Non entra nel confronto, non conta come `checked` e non rende `ready` nessuno
  stato. È la forma minima per non perdere l'informazione senza trasformarla in un'identità che non ha.
- `component_id` = sha256 del PURL canonico con i qualificatori d'origine, più l'ambiente, più la posizione per le copie
  installate (D5, §C.13).

### B.3 Le sei distinzioni e la menzione

Il modello d1 §9.2 aveva perso `external-service` e la menzione (critic §1, req. §4). Si ripristinano. Le prime quattro
relazioni coincidono con i `kind` di evidenza di d1 (`declared`/`toolchain_requested`, `installed`, `referenced` e
`observed`, `distributed`). Le ultime due sono valori di `scope`. Non serve un terzo campo.

| Relazione | Significato | Esempio | Campo | Conta come dipendenza del progetto? |
|---|---|---|---|---|
| richiesto dal progetto (`required`) | il progetto lo chiede: manifesto, `apt-get install` in CI, `FROM` | `apt-get install ffmpeg` in un workflow | `kind: declared` | sì, come richiesta (`declared_only` finché manca una release) |
| installato nell'ambiente (`installed`) | presente nell'ambiente del progetto: immagine per digest, ambiente ripristinato | `libavcodec60 7:6.1.1-3ubuntu5` nell'immagine distribuita | `kind: installed` | sì |
| effettivamente usato (`used`) | caricato o eseguito durante l'osservazione (passo 7) o incluso in compilazione (passo 6) | `libssl.so.3` mappato dal processo, header OpenSSL inclusi | `kind: observed` / `referenced` | sì, con priorità più alta. Non fornisce mai la versione da confrontare (D6) |
| incluso negli artefatti distribuiti (`distributed`) | dentro l'artefatto consegnato: stadio finale dell'immagine, wheel con `.libs`, bundle Electron | `Pillow.libs/libjpeg-*.so` in una wheel | `kind: distributed` | sì, priorità massima |
| solo infrastruttura di Daodan (`daodan-infrastructure`) | appartiene a Kiri, al proxy o agli strumenti di Daodan | `libmagickwand-dev` di `buildpack-deps:noble` | `scope: daodan-infrastructure` | **no**: sezione «ambiente di analisi» |
| servizio esterno con versione sconosciuta (`external-service`) | servizio raggiunto ma non posseduto: database gestito, API | URL di un PostgreSQL gestito | `scope: external-service` | no. Stato `version_unavailable` |
| menzione | solo un nome, senza identità né versione | stringa `ffmpeg` in un `subprocess.run` | elenco `mentions` | no. Visibile, mai confrontata |

`environment` ∈ `project-restored:<root>` (ambiente ripristinato del progetto, con `location` per le copie installate),
`project-image:<digest>`, `kiri:<digest>`, `sbom:<file>`. `host` è vietato per il codice del progetto (regola
invalicabile). Una prova raccolta in Kiri senza un'immagine del progetto descrive Kiri. Il progetto la «richiede» solo se
una sua richiesta l'ha fatta installare (`system_packages`) o se il passo 7 la vede usata dal codice del progetto.
Priorità: ambiente e ambito P1 (LAC-23, prerequisito di ogni inventario di sistema); il resto del modello P2 (LAC-25).

### B.4 Tipi di prova: strumento, passo proprietario, provenienza, confidenza

`quality` segue d1 §9.2: `high` (gestore o lock con origine consentita), `medium` (risoluzione, indice, collegamento
risolto), `low` (classificatore, sondaggio, SBOM non legato alla revisione).

| Prova | Strumento ufficiale | Identità | Versione della distribuzione | Passo proprietario | Confidenza | Rischi |
|---|---|---|---|---|---|---|
| Proprietà del gestore su un file | `dpkg-query -S`, `rpm -qf`, `apk info --who-owns`; integrità con `dpkg --verify`, `rpm -V` | sì (pacchetto binario) | sì, con `-W`/`-q` | Kiri (preparazione, `docker_build`); passo 6 per gli header | `high`; certa se l'hash del file coincide | file sostituiti dopo l'installazione. `-S` non vede alternative né file creati dagli script (man dpkg-query, verificato il 2026-12-13) |
| Metadati del database pacchetti | `/var/lib/dpkg/status` letto con `dpkg-query -W -f '${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\t${Architecture}'`; rpmdb (sqlite da RPM 4.16, percorso **non accertato**); `/lib/apk/db/installed` (`o:` = origine, wiki Apk_spec) | sì, con il pacchetto sorgente | sì | Kiri, `docker_build` | `high` | database assente (distroless); file installati a mano fuori dal gestore |
| Collegamento ELF (`DT_NEEDED`, soname) | `objdump -p`, `readelf`. `ldd` solo nel container: «you should never employ ldd on an untrusted executable» (man7 `ldd(1)`, verificato il 2026-12-13) | no da sola: soname → file → proprietà | tramite la proprietà | Kiri (`daodan/core/preparation/libraries.py` usa già `ldd` in Kiri) | `medium`, `high` se il file risolto è posseduto | collegamento statico invisibile; `RPATH` verso copie incorporate |
| Caricamento a runtime | `/proc/<pid>/maps`, `LD_DEBUG` | no da sola: percorso → proprietà | tramite la proprietà | passo 7 | `high` per `used` | solo i percorsi eseguiti; processi brevi. Un osservatore che registri le librerie native caricate **non è stato trovato** nel codice |
| Nota ELF di pacchetto | `.note.package` (owner `FDO`, tipo `0xcafe1a7e`, JSON con `type`, `os`, `osVersion`, `name`, `version`, `osCpe`, `appCpe`), letta con `systemd-analyze inspect-elf` (specifica UAPI, verificato il 2026-12-13) | sì, dichiarata dal distributore | sì | Kiri o passo 7 | `high` se presente | poche distribuzioni la scrivono; CPE solo come identità dichiarata |
| Metadati incorporati dal build | `go version -m` (BuildInfo), `cargo auditable` (lettore RustSec non verificato) | sì, moduli e crate incorporati | — | Kiri | `high` per i moduli Go | solo binari costruiti con quelle opzioni |
| Stringhe incorporate e classificatori binari | Syft binary cataloger (Apache-2.0, 81 classi in `classifiers.go`: `openssl-binary`, `ffmpeg-binary`, `ffmpeg-library`, `nginx-binary`, `httpd-binary`, `postgresql-binary`, `mysql-binary`, `redis-binary`, `nodejs-binary`, `python-binary`, `chrome-binary`, `curl-binary`, `qt-qtbase-lib`…); estrattori OSV-SCALIBR (`os/dpkg`, `os/rpm`, `os/apk`, `os/pacman`, `os/nix`, `os/homebrew`, `sbom/spdx`, `sbom/cdx`…) | sì, `pkg:generic/<prodotto>@<versione a monte>` più CPE | **no** | passo 7 o Kiri, strumento eseguito nel container | `low`; ignorata per l'identità se il file è posseduto da un pacchetto | versione a monte su un binario con backport → FP; stringhe di librerie incorporate confuse con il programma. L'enricher SCALIBR `os/ubuntu/binarytosource` interroga l'API di OSV.dev: è rete, non una mappa offline (r6-verify 6) |
| Sondaggio `--version` | il programma stesso | per il nome scelto da chi chiama | no | solo Kiri o passo 7, mai sull'host | `low`-`medium` | **esegue codice**: richiede il test della regola invalicabile; shim (mise, pyenv, snap) rispondono per un altro binario; output senza grammatica |
| Strato dell'immagine | Kiri/BuildKit, `os-release` (freedesktop) | identità dell'immagine (digest OCI) | distribuzione e release | `docker_build`, Kiri | `high` | l'immagine di produzione può differire |
| SBOM | `cyclonedx-python-lib` 11.14.0, `spdx-tools` 0.8.5 (legge 2.x, scrive soltanto 3.0) | sì, PURL e CPE dichiarati | se dichiarata | passi 3-4 (importazione come produttore) | quella dichiarata; `low` se l'SBOM non è legato alla revisione | SBOM vecchi o generati altrove |
| Gestore di toolchain | mise (`mise ls --json`, nel container) | sì (`pkg:generic/node`, `python`) | no | Kiri | `high` per la toolchain installata da Daodan | non prova il runtime di produzione |
| Identificativi endoflife.date | API v1 `products/<p>`, campo `identifiers` (purl, cpe, repology), MIT, «Beta» | mappa prodotto ↔ PURL (211 prodotti con PURL su 490) | — | catalogo (il passo 9 legge soltanto) | solo per i cicli, mai per gli avvisi | cicli a monte applicati a pacchetti di distribuzione. Debian ha solo identificativi CPE (r2-verify #24) |
| CPE | dizionario NVD | identifica un prodotto, non un pacchetto | — | — | **mai** base di un verdetto certo | abbinamento approssimato vendor/prodotto (vulnix: «coarse heuristic») |

Ogni prova porta `provenance` (file, digest, comando o record d'origine), `tool` con nome, versione e hash,
`observed_at` e `environment`. Una prova senza ambiente vale `environment_unknown` e non può essere `checked`.

### B.5 Regole di combinazione

1. **Precedenza dell'identità di distribuzione.** Se un file è posseduto da un pacchetto della distribuzione, l'identità
   è quel pacchetto e gli avvisi sono quelli della distribuzione. Un classificatore che legge «OpenSSL 3.0.13» sullo
   stesso file aggiunge solo un'evidenza `upstream_version`, mai un secondo componente confrontato con avvisi a monte.
2. **Componente a monte solo senza proprietario.** Binario scaricato, copia incorporata o build da sorgente: identità
   `pkg:generic/` o `pkg:github/` con `checksum` e `download_url` quando noti. Si confronta solo con fonti dello stesso
   namespace (OSV `GIT` per un commit noto, ecosistemi di linguaggio). Senza fonte: `unsupported_ecosystem` con la causa.
3. **Nessuna associazione certa per nome.** `ffmpeg` (npm), `ffmpeg` (deb), `ffmpeg-python` (PyPI) e un binario
   chiamato `ffmpeg` sono quattro oggetti diversi. L'unico ponte ammesso è una prova: proprietà del file, dipendenza
   dichiarata dal gestore, mappa ufficiale binario → sorgente (`source:Package` di dpkg).
4. **Avvisi solo nello stesso namespace e nella stessa release.** `pkg:deb/ubuntu/…?distro=…` si confronta con
   `Ubuntu:24.04:LTS` sulla versione del pacchetto Ubuntu, con il comparatore dpkg. `Ubuntu:Pro:*` vale solo se le
   sorgenti APT dell'immagine provano ESM (`docker_build.sourced`).
5. **CPE mai per un verdetto certo.** Una fonte NVD, se mai introdotta, produce solo `possible`, come oggi gli
   `unresolved` (`_uncertain`, `daodan/security/scan.py:62-84`).
6. **Confidenza.** `checked` richiede identità da gestore di pacchetti o da lock. Da classificatore o sondaggio: al più
   `uncertain`.
7. **L'uso non dà versioni (D6).** Una prova `used` (SCIP, passo 7) alza la priorità di presentazione di un componente
   già identificato. Non crea la release da confrontare.
8. **Più prove, un componente.** Le prove dello stesso oggetto (stessa identità, origine, ambiente e posizione) si
   uniscono. La qualità è quella della prova d'identità più forte. Due versioni diverse per lo stesso file da due
   strumenti restano entrambe visibili; il verdetto usa quella con precedenza (1).
9. **Ambiente.** I componenti `kiri:*` vanno nella sezione «ambiente di analisi» e non contano nel progetto.

### B.6 Perché vince l'identità di distribuzione: backport misurati

Dati letti dal bucket OSV il 2026-12-13 (r6 §5.4, riga Ubuntu corretta da r6-verify 3).

| CVE | Pacchetto | Release | Corretto in (distribuzione) | Versione a monte nella distribuzione | Esito del confronto a monte |
|---|---|---|---|---|---|
| CVE-2024-6387 | openssh | Debian 12 | `1:9.2p1-2+deb12u3` (`DEBIAN-CVE-2024-6387`) | 9.2p1 | FP permanente: a monte sono colpite 8.5p1–9.7p1 (Qualys) |
| CVE-2024-6387 | openssh | Ubuntu 22.04 | `1:8.9p1-3ubuntu0.10` (`UBUNTU-CVE-2024-6387`) | 8.9p1 | FP permanente: 8.9p1 è colpita anche a monte e resta < 9.8p1 dopo la correzione Ubuntu |
| CVE-2023-38545 | curl | Debian 12 | `7.88.1-10+deb12u4` (`DEBIAN-CVE-2023-38545`) | 7.88.1 | FP: a monte la correzione è in 8.4.0 |

Lo stesso errore nasce applicando i cicli endoflife.date (a monte) a un pacchetto come `pkg:deb/ubuntu/python3.12`. Il
filtro di `daodan/security/sources.py:74-75`, che oggi accetta solo `pkg:generic/`, `npm`, `pypi` e `cargo`, lo evita.

### B.7 Chi possiede ogni prova

| Fatto | Passo proprietario | Stato | Vincoli per il produttore (D11) |
|---|---|---|---|
| Richieste di sistema (APT, apk, dnf in CI e Dockerfile) | 3-4 (lettori Bash e BuildKit) | APT sì, gli altri no | — |
| Pacchetti installati da Kiri dopo il ripristino, con `requested_on` (runner o immagine nota) | preparazione Kiri | manca (r6 P2-D) | memoria (`container.shape`) e chiusura per memoria resa visibile |
| Immagine del progetto per digest, `os-release`, database pacchetti | `docker_build`, Kiri | manca (P1) | `dpkg-query`, `rpm -qa`, `apk` eseguiti solo nell'immagine; riga `VERSION_RULES` dove la versione dello strumento cambia il formato |
| Header di sistema inclusi in compilazione | 6 (clang) | presente ma con perdite (r6 P1-B, P1) | fatto strutturato con versione intera, sorgente e ambiente accanto alla mappa SCIP |
| Librerie caricate, programmi eseguiti | 7 | non trovato | solo nel container |
| Binari senza gestore | Kiri o 7, con Syft o OSV-SCALIBR a versione e hash fissati | manca (P3) | regola invalicabile (test con un segno), `upstream-gaps.md` per i difetti dello strumento |
| SBOM del repository | 3-4 | manca (LAC-14, P3) | — |
| Cicli e avvisi | catalogo (`daodan security update`/`sync`) | presente per npm, PyPI, crates e cicli | — |
| Confronto | 9 | presente; va esteso solo con registro, schemi e fonti | — |

### B.8 Esempi messi alla prova del modello

La colonna «Identità» è l'esito delle regole B.5 applicate alle prove. Nessuna riga richiede codice proprio: i dati
specifici del prodotto sono dati ufficiali esterni (database dei pacchetti, record OSV, identificativi endoflife.date,
definizioni dei classificatori dello strumento). I nomi sorgente si leggono da `source:Package`, mai dedotti.

| Esempio | Prove tipiche | Insidia | Identità che il modello produce | Relazione tipica |
|---|---|---|---|---|
| FFmpeg | richiesta APT, `libavcodec*.so` in `DT_NEEDED` o nelle maps, classificatori `ffmpeg-binary`/`ffmpeg-library`, copie in wheel (`opencv-python`, `imageio-ffmpeg`), npm `ffmpeg-static` | il sorgente deb `ffmpeg` ha molti binari (`libavcodec60`…); copie incorporate senza gestore | deb sorgente se il file è posseduto; altrimenti figlio `pkg:generic/ffmpeg` con checksum, `uncertain` | required, installed, distributed |
| ImageMagick | `libmagickwand-dev` in Kiri, `convert`/`magick` | già in `buildpack-deps:noble` | `daodan-infrastructure`, salvo richiesta o uso del progetto | infrastruttura |
| OpenSSL | `libssl3`/`libssl3t64`, header `libssl-dev`, statico in Go e Rust (`openssl-src`), incorporato in Node | runtime che portano la propria copia; schema legacy `1.0.2u` | file posseduto: deb sorgente; copia nel runtime Node: componente del runtime, non OpenSSL | installed, used |
| OpenSSH | `openssh-client` nell'immagine | backport (B.6) | deb sorgente `openssh` | installed |
| Git | `git` installato da Kiri (`daodan/core/preparation/__init__.py:218`) | lo usa la pre-mappa di Daodan | `daodan-infrastructure`; del progetto solo se nell'immagine distribuita | infrastruttura |
| curl | `libcurl4` collegata, binario nell'immagine, classificatore `curl-binary` | backport; libcurl incorporata in altri binari | deb sorgente `curl` | installed |
| wget | binario nell'immagine o richiesta APT | backport | deb del pacchetto proprietario | required, installed |
| Chromium | browser scaricato da Playwright o Puppeteer, incorporato da Electron, classificatore `chrome-binary` | non è un pacchetto della distribuzione; versione = build dello strumento | componente del pacchetto npm/PyPI che lo porta, con figlio `pkg:generic/chromium` e checksum, `uncertain` | distributed |
| JRE/JDK | toolchain mise o SDKMAN, immagine `eclipse-temurin`, pacchetto `openjdk-21-jre` | `java -version` risponde per lo shim | toolchain da Kiri (prova mise) distinta dal runtime dell'immagine | required, installed |
| Node.js | toolchain mise in Kiri, immagine `node:20`, pacchetto deb | cicli a monte contro supporto della distribuzione | `pkg:generic/node` per i binari ufficiali; deb con i cicli della distribuzione | required, installed |
| Runtime Python | toolchain mise, immagine `python:3.12`, pacchetto `python3.12` | come Node; moduli `_ssl` e `_sqlite3` collegati al sistema o incorporati | `pkg:generic/python` o deb `python3.12` (`pkg:deb/ubuntu/python3.12` esiste in endoflife.date) | required, installed |
| PostgreSQL | immagine di servizio in Compose o CI, client `libpq5` | il client non identifica il server; servizio gestito | server: immagine per digest; client: deb; gestito: `external-service` | installed, external-service |
| MySQL | immagine di servizio, client di sistema, classificatore `mysql-binary` | come PostgreSQL | come PostgreSQL | installed, external-service |
| Redis | immagine di servizio, classificatore `redis-binary` | nome del servizio ≠ versione | immagine per digest o deb | installed, external-service |
| Nginx | immagine `nginx:1.27`, pacchetto, classificatore `nginx-binary` | tag mobile; cicli a monte | immagine per digest o deb | installed |
| Apache httpd | immagine `httpd`, pacchetto, classificatore `httpd-binary` | come Nginx | immagine per digest o deb | installed |
| SQLite | `libsqlite3-0`, `_sqlite3` di Python, amalgama in `better-sqlite3` | incorporata ovunque | copia incorporata: componente del pacchetto che la porta; file posseduto: deb | installed, distributed |
| zlib | quasi ovunque, spesso statica | collegamento statico invisibile in `DT_NEEDED` | solo prova di gestore o SBOM del fornitore; altrimenti lacuna dichiarata | installed |
| Qt | wheel PySide6/PyQt con `Qt/lib`, pacchetti `libqt6*`, classificatore `qt-qtbase-lib` | versione della wheel ≠ versione Qt | wheel: identità PyPI; Qt incorporata: figlio con `upstream_version` | distributed |
| OpenCV | `opencv-python` (incorpora FFmpeg, libpng…), `libopencv-*` | doppia copia | componente PyPI con figli `distributed` senza avvisi a monte certi | distributed |
| libpng | `Pillow.libs/*.so` (auditwheel), pacchetto deb | nomi di file con hash nella wheel | figlio della wheel; deb se posseduto | distributed, installed |
| libjpeg | come libpng; nelle distribuzioni spesso libjpeg-turbo | il nome del pacchetto non coincide con il prodotto | figlio della wheel; deb del sorgente letto da `source:Package` | distributed, installed |
| glibc | `libc6` dell'immagine | Kiri è glibc 2.39 (noble), la produzione può differire | deb sorgente `glibc` nell'immagine del progetto; in Kiri `daodan-infrastructure` | installed |

### B.9 Che cosa cambia nel passo 9

1. Registro: namespace per formato (`deb`, `rpm`, `apk`, `alpm`, `brew`, `oci`) con alias (`apt`, `dpkg`, `dnf`, `yum`,
   `zypper`, `pacman`, `docker`), release obbligatoria e PURL (r6 P2-C).
2. `daodan/core/versions.py`: schemi `deb`, `rpm`, `apk` dietro la stessa interfaccia, misurati contro `dpkg
   --compare-versions`, `rpmvercmp` e `apk version -t` nel container (univers è una reimplementazione; per Alpine usa
   l'algoritmo di Gentoo: r6-verify 9).
3. `daodan/security/sources.py`: prefissi per ecosistema, filtro per prefisso di release, chiave `(release, sorgente)`.
4. Inventario: legge i fatti nuovi (pacchetti installati, immagine per digest, profili), porta `scope` ed `environment`,
   esclude i riferimenti con gestore `.` o vuoto.
5. Rapporto: sezione «ambiente di analisi», elenco delle menzioni, `checked` solo con identità da gestore.
6. App, CLI e MCP: filtro per relazione e ambiente con i componenti Sigrid esistenti.

### B.10 Non accertato

Arrivo end-to-end dei riferimenti scip-clang con gestore `.`; esistenza di un osservatore del passo 7 per le librerie
native; percorso del rpmdb sqlite e derivazione offline dello stream Red Hat; conformità di univers ai comparatori
ufficiali; contenuto del digest fissato di `buildpack-deps:noble`; lettore ufficiale RustSec per `cargo auditable`.

---

## Appendice C. Identità dei componenti e standard

Lo scopo è separare tre usi dell'identità che oggi coincidono: la **chiave di confronto** con gli avvisi (ecosistema,
release, nome normalizzato, origine), la **chiave di scambio** (PURL, per SBOM, VEX, endoflife.date e rapporto) e le
**identità dichiarate** da una fonte (CPE, SWID, hash). Fatti del codice: il registro ha cinque campi e solo npm, pypi e
crates hanno `osv` e `purl` (`daodan/core/ecosystems.py:12-26`); la normalizzazione dei nomi è solo PEP 503 per PyPI
(`:64-65`); il dominio di un componente è `(ecosistema, chiave, richiesto?, release_key)` (`daodan/security/inventory.py:210`),
senza namespace, qualificatori, origine, hash o identità alternative.

### C.1 Sintesi degli standard

| Standard | Stato (verificato il 2026-12-13 dove non detto) | Ruolo per Daodan |
|---|---|---|
| PURL | ECMA-427 2ª edizione, dicembre 2026; in iter ISO come DIS 27056 | chiave di scambio; mai chiave di confronto con OSV |
| VERS | stato normativo **non accertato** | forma di stampa ed esportazione degli intervalli |
| CPE 2.3 | NISTIR 7695–7698; arricchimento NVD ridotto dal 2026-04-15 | solo identità dichiarata; abbinamento al più `possible` |
| SWID | ISO/IEC 19770-2:2015 (pagina ISO 403, dato da risultati di ricerca) | non adottato finché un produttore non lo fornisce |
| SPDX | 3.0 corrente su spdx.dev; ISO/IEC 5962:2021 = SPDX 2.2.1 | importazione da produttore; esportazione facoltativa |
| CycloneDX | ECMA-424 2ª edizione, dicembre 2025 = CycloneDX 1.7 | formato di esportazione principale, con VEX |
| CSAF | 2.0 = ISO/IEC 20153:2025; 2.1 Committee Specification 01 del 2026-11-09, non ancora OASIS Standard | importazione dei VEX dei fornitori |
| OpenVEX | 0.2.0 | importazione |
| CISA VEX | Minimum Requirements, aprile 2023, requisiti 1.0.0 | regole minime per importare ed esportare VEX |
| OSV | schema 1.9.3 (pagina del 2026-11-30) | formato del catalogo e chiave di confronto `(ecosystem, name)` |
| Digest OCI, nota ELF | image-spec `descriptor.md`; specifica UAPI `.note.package` | identità di immagini e binari |

### C.2 PURL (ECMA-427)

- **Stato.** La pagina Ecma riporta «ECMA-427 Package-URL (PURL) specification 2nd edition, December 2026», con la 1ª
  edizione (dicembre 2025) in archivio e «ISO/IEC number DIS 27056». Il riferimento da fissare è la 2ª edizione. Lo
  schema CVE Record Format 5.2.0 definisce `packageURL` senza versione («MUST NOT include a version»).
- **Sintassi** (§5): `scheme:type/namespace/name@version?qualifiers#subpath`. `type` minuscolo; `version` «plain and
  opaque string», percent-encoded; chiavi dei qualificatori minuscole e uniche; un valore vuoto equivale all'assenza.
- **Qualificatori.** L'Annex B è informativo e B.3 si intitola «Recommended qualifiers»: `checksum`, `download_url`,
  `file_name`, `repository_url`, `vcs_url`, `vers`. `distro` non è definito: compare solo negli esempi
  (`pkg:deb/debian/curl@7.50.3-1?arch=i386&distro=jessie`) e nelle note dei tipi. Le definizioni JSON danno `arch` a
  `deb` e `apk`, `epoch` e `arch` a `rpm`. OSV usa comunque `distro` (`distro=bookworm`). Daodan lo usa come scelta
  dichiarata e conserva la release anche come campo proprio, che serve per il suffisso OSV.
- **Tipi.** L'indice ufficiale ha 43 tipi: `alpm apk bazel bitbucket bitnami brew cargo chrome-extension cocoapods
  composer conan conda cpan cran deb docker gem generic git github golang hackage hex huggingface julia luarocks maven
  mlflow npm nuget oci opam otp pub pypi qpkg rpm swid swift vcpkg virtual vscode-extension yocto`. Correzioni rispetto
  a d1 (D7): esistono `opam`, `luarocks`, `vcpkg` (qualificatori `port_version`, `repository_revision`, `triplet`,
  `vcs_url`), `bazel`, `otp`, `brew`. **Non** esistono `helm`, `bioconductor`, `githubactions`, `jsr`, `winget`,
  `chocolatey`, `scoop`, `terraform`, `nix`, `gitlab` (quest'ultimo gestito da `packageurl-python` ma assente
  dall'indice). endoflife.date usa comunque `pkg:scoop`, `pkg:chocolatey` e `pkg:winget`: Daodan non deve generarli né
  prenderli per buoni senza dichiararlo.
- **Normalizzazione** (definizioni `types/<tipo>-definition.json`):

| Tipo | namespace | name | Note |
|---|---|---|---|
| npm | scope facoltativo, `@` sempre codificato | case-sensitive | nomi storici con maiuscole «grandfathered in» |
| pypi | vietato | minuscolo; sequenze di `-` `_` `.` → `-` (PEP 503) | test ufficiale `My.PyPI_.--._Package` → `my-pypi-package` |
| cargo | vietato | case-sensitive | — |
| maven | `groupId`, obbligatorio | `artifactId` | qualificatori `classifier`, `type` |
| golang | obbligatorio | — | `case_sensitive: true` e insieme «shall be lowercased»: definizione incoerente |
| nuget | vietato | `case_sensitive: true` ma «case-preserving, but case-insensitive»; `native_name` errato | incoerente |
| gem | vietato | — | `platform` |
| composer | vendor, minuscolo | minuscolo | — |
| pub | vietato | minuscolo; caratteri non `[a-z0-9]` → `_` | — |
| hex | organizzazione, minuscolo | minuscolo | — |
| swift | host e owner, obbligatorio | case-sensitive | — |
| conan | facoltativo | — | `user`, `channel`, `rrev`, `prev`; senza opzioni di build «the purl is ambiguous» |
| vcpkg | vietato | — | `port_version`, `repository_revision`, `triplet`, `vcs_url` |
| deb | vendor, minuscolo | minuscolo | `arch=source` = pacchetto sorgente |
| rpm | vendor, minuscolo | case-sensitive | versione = `version-release`; `epoch` qualificatore |
| apk, alpm | obbligatorio, minuscolo | minuscolo | `arch` |
| oci | **vietato** | ultimo frammento del repository, minuscolo | versione = digest; `repository_url`, `tag` (storico), `arch` |
| julia | vietato | case-sensitive | `uuid` |
| generic | facoltativo | obbligatorio | «When possible another or a new purl type should be used» |

- **Conseguenze.** OSV abbina per `(ecosystem, name)` e `affected[].package.purl` è facoltativo e senza versione: il
  PURL non decide un riscontro. Oggi il PURL per endoflife.date è costruito per concatenazione
  (`f"pkg:{…purl}/{quote(name)}"`, `daodan/security/scan.py:117`), corretto per i tre tipi attuali ma non per Maven,
  Go, Swift o i pacchetti di sistema: serve una sola funzione `ecosystems.purl()` nel registro, con la serializzazione
  di `packageurl-python` 0.17.6 (MIT) limitata alla codifica (le sue discrepanze sono in §C.15).

### C.3 VERS

- Sintassi `vers:<schema>/<vincolo>|<vincolo>…`, comparatori `= != < <= > >= *`. Forma canonica obbligatoria: «A VERS
  string shall already be in canonical form. Non-canonical (unnormalized) forms are invalid and tools shall report an
  error» (pagina «Core Specification» su packageurl.org, licenza MIT).
- **Stato non accertato.** VERS non è uno standard Ecma pubblicato. Il repository di lavoro si chiama
  `Ecma-TC54/ECMA-xxx-VERS` e i link `ECMA-4XX` sono segnaposto. La pagina https://ecma-tc54.github.io/ECMA-428/multipage/vers.html
  (verificato il 2026-12-13 dalla critica) è il testo di lavoro di TC54 della specifica **CLE (Common Lifecycle
  Enumeration)** e contiene «Annex A (normative) Version Range (VERS) specification (inlined)». Correzione di c2 §6:
  VERS non è «di purl». La pagina Ecma pubblica ECMA-428 come «Common Lifecycle Enumeration (CLE) specification»,
  «1st edition, December 2025» (verificato il 2026-12-13), senza nominare VERS: che l'edizione pubblicata contenga
  l'allegato VERS è **non accertato**; la pagina degli schemi VERS risponde 404, quindi l'elenco
  ufficiale degli schemi è **non accertato**.
- **Uso.** Solo forma testuale degli intervalli nel rapporto e nell'esportazione (`versionRange` di CycloneDX). Il
  confronto resta in `daodan/core/versions.py` e `daodan/security/matching.py`. CLE (`endOfLife`, `endOfSupport`) è
  un formato di ciclo di vita, pubblicato, da confrontare con endoflife.date; feed CLE pubblici: non accertati.

### C.4 CPE 2.3

- Pila NISTIR 7695 (Naming), 7696 (Name Matching), 7697 (Dictionary), 7698 (Applicability Language); i PDF esistono,
  i titoli dei singoli PDF sono **non accertati**.
- Dal 15 aprile 2026 NIST arricchisce in via prioritaria solo i CVE in KEV, il software usato dal governo federale e il
  «critical software» (EO 14028). Gli altri sono «Lowest Priority - not scheduled for immediate enrichment», gli
  arretrati anteriori al 1° marzo 2026 «Not Scheduled» (pagina NIST, verificato il 2026-12-13). Molti CVE nuovi non
  avranno più configurazioni CPE.
- Insidie: vendor e prodotto scelti dal curatore del dizionario, non dal registro; intervalli NVD senza ordinamento
  dichiarato per ecosistema; voci deprecate; stessa CPE per binario a monte e pacchetto con backport. Grype disattiva
  l'abbinamento CPE per gli ecosistemi coperti da GitHub e lo tiene solo per `stock`.
- **Posizione.** CPE non è mai un'identità derivata da Daodan. Entra solo come identità dichiarata da una fonte (nota
  ELF `osCpe`/`appCpe`, prodotto di un CSAF del fornitore, SBOM importato). Per i cicli delle distribuzioni
  (endoflife.date dà solo CPE per Debian) può servire come chiave di lookup dei cicli, mai degli avvisi (r2 P2-1).

### C.5 SWID

ISO/IEC 19770-2:2015 (edizione 2, confermata nel 2021; pagina ISO non leggibile direttamente). Esistono il tipo PURL
`swid` e il campo `component.swid` di CycloneDX. Nessuna fonte di avvisi indicizza per SWID: si adotta solo quando un
produttore (per esempio un futuro lettore WinGet o MSI) lo fornisce.

### C.6 SPDX

ISO/IEC 5962:2021 è «SPDX® Specification V2.2.1» (edizione 1, 2021-08-24, IEC webstore). spdx.dev indica la 3.0 come
corrente. ISO elenca un DIS 5962 per SPDX 3.0 (dato da risultati di ricerca: iso.org risponde 403, **non accertato**).
Lo stato della 3.1-RC1 è **non accertato**. SPDX 3.0 ha un profilo Security con le relazioni
`VexAffectedVulnAssessmentRelationship`, `VexNotAffected…`, `VexFixed…`, `VexUnderInvestigation…`. `spdx-tools` 0.8.5
(Apache-2.0) convalida 2.2 e 2.3 e per la 3.0 «only supports writing, not reading». Un SBOM SPDX del progetto è un fatto
di un produttore (passi 3-4), mai letto dal passo 9.

### C.7 CycloneDX (ECMA-424)

- ECMA-424 2ª edizione (dicembre 2025): «This Standard defines the CycloneDX v1.7». CycloneDX 1.7 uscito il 2025-10-21.
- Identità di un componente nello schema 1.7: `purl`, `cpe`, `swid`, `omniborId`, `swhid`, `hashes` (14 algoritmi, da
  MD5 a Streebog-512, compreso BLAKE3), `versionRange`. Evidenza d'identità con `confidence` e tecniche
  `source-code-analysis`, `binary-analysis`, `manifest-analysis`, `ast-fingerprint`, `hash-comparison`,
  `instrumentation`, `dynamic-analysis`, `filename`, `attestation`, `other`. `patch.type` ha `backport`.
- Corrispondenza con le evidenze di Daodan: `declared`, `locked`, `resolved` → `manifest-analysis`; `installed` →
  `manifest-analysis` sul database dell'installatore; `referenced` (passo 6) → `source-code-analysis`; `observed`
  (passo 7) → `instrumentation`/`dynamic-analysis`; classificatori binari → `binary-analysis`; immagini per digest →
  `hash-comparison`; SBOM importato → `attestation`.
- VEX: `analysis.state` ∈ `resolved`, `resolved_with_pedigree`, `exploitable`, `in_triage`, `false_positive`,
  `not_affected`; nove `justification`. **Decisione D2:** l'esportazione di Daodan scrive `in_triage` per default.
  `not_affected` solo da una decisione esplicita registrata dalla persona (funzione futura), mai dedotta. KEV significa
  «sfruttata nel mondo», non «sfruttabile in questo prodotto»: non diventa `exploitable`.
- Libreria: `cyclonedx-python-lib` 11.14.0 (Apache-2.0), con `SchemaVersion.V1_7`; dipende da `packageurl-python`,
  `py-serializable`, `sortedcontainers`, `license-expression`.

### C.8 VEX

| Formato | Stato | Stati | Note per Daodan |
|---|---|---|---|
| CSAF 2.0, profilo VEX | OASIS Standard 2022; ISO/IEC 20153:2025 | `known_affected`, `known_not_affected`, `fixed`, `under_investigation` (product status) | formato dei fornitori (Red Hat, SUSE, MSRC). Firme OpenPGP a monte verificate per SUSE, Siemens e Red Hat (r2-verify A1); firma per documento MSRC **non accertata** |
| CSAF 2.1 | Committee Specification 01, 2026-11-09; non OASIS Standard | — | seguire, non adottare |
| OpenVEX 0.2.0 | specifica del progetto | `not_affected`, `affected`, `fixed`, `under_investigation`; cinque giustificazioni | prodotti per `@id` (anche PURL), `identifiers` (`purl`, `cpe22`, `cpe23`), `hashes` |
| CycloneDX VEX | ECMA-424 | vedi §C.7 | formato d'esportazione |
| CISA Minimum Requirements (v1.0.0) | aprile 2023 | uno `status` per `vul_id` per statement | `doc_id`, `doc_version`, `author` (gli strumenti in `tooling`), tempi RFC 3339. «VEX does not specify, assume, or imply any default status». §2.7.1.1.1: per `not_affected`, senza `justification` serve un `impact_statement` (accertato sul testo) |

Posizione: Daodan non è l'autore del prodotto analizzato e non emette `not_affected` come affermazione del fornitore.
Un VEX del fornitore è un fatto importato da un produttore, con autore e tempi, mostrato accanto al riscontro e mai
usato come filtro silenzioso. Una prova di non raggiungibilità (simboli Go in `ecosystem_specific.imports` contro i
riferimenti SCIP) resta evidenza di priorità, non verdetto (D6, LAC-31).

### C.9 Schema OSV

- **Relazioni.** `aliases` «symmetric and transitive» (stessa vulnerabilità): unica relazione che fonde. `upstream`
  «transitive but not symmetric»: per Debian, Ubuntu e Alpine collega al CVE, quindi a KEV ed EPSS; va letto solo per
  l'arricchimento (r3 P1-3). `related` «symmetric but not transitive»: mai fondere. Oggi `daodan/security/sources.py:52-56`
  conserva `id`, `aliases`, `modified`, `versions`, `ranges` e ignora `upstream` e `related`; il raggruppamento usa le
  componenti fortemente connesse del grafo degli alias (`daodan/security/matching.py:87-108`).
- **Intervalli.** `SEMVER`, `ECOSYSTEM`, `GIT`; eventi `introduced` (`"0"`), `fixed`, `last_affected`, `limit`. Un
  intervallo ha `last_affected` o `fixed`, non entrambi. Oggi `GIT` è scartato (`daodan/security/sources.py:56`): per
  OTP gli avvisi EEF sono solo intervalli `GIT` su `github.com/erlang/otp`, quindi oggi non sarebbero mai letti. Go
  porta `ecosystem_specific.custom_ranges` in 662 record (pseudo-versioni) e GHSA può usare
  `last_known_affected_version_range` «in addition to or in place of» gli eventi: nessuno dei due ha un campo nel
  modello v2 (critic §4.3).
- **Pacchetto.** `ecosystem` e `name` obbligatori; `purl` facoltativo e senza versione. Maven: `groupId:artifactId`. Go:
  module path, `stdlib`, `toolchain`. Debian: «the `name` is the name of the source package», suffisso `:<RELEASE>`
  facoltativo. Ubuntu: lo schema dice che la stringa «has» un suffisso `:<RELEASE>` e che `:LTS` è obbligatorio per le
  LTS. Alpine: `:v<RELEASE-NUMBER>` obbligatorio («must»). Red Hat: nome RPM binario o sorgente.
- **Enum contro archivi.** L'enum dello schema ha 55 ecosistemi. `ecosystems.txt` del bucket aveva 49 righe nella
  lettura di r3-verify (45 ecosistemi dello schema più `GIT`, `GSD`, `UVI`, `[EMPTY]`); r5-verify ne ha contate 51 nello
  stesso giorno. Il numero cambia: il registro deve leggerlo dall'updater, non da una costante. Mancano gli archivi di
  Bioconductor, ConanCenter, FreeBSD, Homebrew, Kubernetes, Liberica JDK, Liberica NIK, Photon OS, Raspberry Pi OS, vcpkg.
- **Severità.** `severity[].type` ∈ `CVSS_V2`, `CVSS_V3`, `CVSS_V4`, `Ubuntu`. Oggi si legge solo
  `database_specific.severity` di GHSA (`daodan/security/sources.py:51`), un campo «intended for internal use only».
- **Ecosistema confrontato per uguaglianza esatta** (`daodan/security/sources.py:49`): con `Debian:12` darebbe zero
  record. Va sostituito da prefisso più regola di suffisso `none | optional | required` (r3 P1-2, r6 P1-D).

### C.10 Identificatori di vulnerabilità

- **CVE**: `CVE-<anno>-<4–19 cifre>`. **GHSA**: `GHSA-xxxx-xxxx-xxxx` con alfabeto `23456789cfghjmpqrvwx`; GitHub
  distingue avvisi reviewed, unreviewed (Dependabot non li usa) e malware. **MAL**: OpenSSF Malicious Packages.
  **GO**: `GO-<anno>-<numero>`, dati CC-BY-4.0 (README di golang/vulndb).
- **Prefissi ammessi dallo schema OSV** (espressione ufficiale, da usare per validare invece di un elenco scritto a
  mano): `ASB-A PUB-A ALPINE ALSA ALBA ALEA AZL BELL BIT BREW CGA CLEANSTART CLSA CURL CVE DEBIAN DHI DRUPAL DSA DLA ELA
  DTSA ECHO EEF FreeBSD GCVE GHSA GO GRADLE GSD HSEC JLSEC KUBE LBSEC LSN MAL MINI MGASA OESA OSEC OSV openSUSE-SU PHSA
  PSF PYSEC RHBA RHEA RHLW RHSA RLSA RXSA RPI RSEC ROOT RUSTSEC SUSE-[SRFO]U UBUNTU USN V8 VCPKG`, più `x_`.
- **Prefissi misurati per archivio** (`modified_id.csv`, 2026-12-13): PyPI MAL 12.180, PYSEC 8.029, GHSA 7.057, OSV 12;
  Go GHSA 5.227, **GO 4.979**, MAL 21; Packagist GHSA 6.711, **DRUPAL 925**; Hex **EEF 387**, GHSA 123; Hackage HSEC 42;
  CRAN RSEC 14; Julia JLSEC 2.810; opam OSEC 36; Debian DEBIAN 68.223, DSA 6.778, DLA 5.177, DTSA 207; Red Hat RHSA
  26.198, RHBA 374, RHEA 100. Oggi `ADVISORIES = {"GHSA","MAL","PYSEC","RUSTSEC"}` vale per tutti
  (`daodan/security/sources.py:27`): abilitare Go scarterebbe i record `GO-` e direbbe «checked». I prefissi vanno nel
  registro, per ecosistema (r3 P1-1).
- **Primario di un gruppo**: il primo `CVE-`, poi `GHSA-` (`daodan/security/matching.py:87-108`). È deterministico e
  resta.

### C.11 Hash, digest OCI e identità binarie

- **OCI**: `digest ::= algorithm ":" encoded`; algoritmi registrati `sha256`, `sha512`, `blake3`, esadecimale minuscolo;
  «MUST implement SHA-256». Il PURL `oci` mette il digest nella versione e vieta il namespace (il repository va in
  `repository_url`). Oggi `_display` accetta solo `@sha256:` (`daodan/security/inventory.py:162-169`): P3, nessun
  verdetto sbagliato perché le immagini non hanno avvisi.
- **Hash di file**: `checksum` del PURL e `hashes` di CycloneDX per i binari senza gestore (B.5 regola 2).
- **Nota ELF** `.note.package` e PE/COFF `.pkgnote`, letti con `systemd-analyze inspect-elf` (§B.4).
- **Debian**: binario → sorgente con `dpkg-query -f '${source:Package} ${source:Version}' -W`, il campo che OSV Debian
  richiede (r3 P1-4: senza, un inventario per binario non trova gli avvisi del sorgente).

### C.12 Mappatura registro → PURL → OSV → schema di versione

Fonti: indice dei tipi PURL e `ecosystems.txt` letti il 2026-12-13; comparatori dall'Appendice A. «Archivio» = file nel
bucket OSV.

| Registro Daodan | Tipo PURL | Ecosistema OSV (archivio) | Prefissi | Schema / comparatore ufficiale | Oggi |
|---|---|---|---|---|---|
| `npm` | `npm` | npm (sì) | MAL, GHSA | node-semver (porta Python già usata) | abilitato |
| `pypi` | `pypi` | PyPI (sì) | MAL, PYSEC, GHSA, OSV | PEP 440 (`packaging`) | abilitato |
| `crates` | `cargo` | crates.io (sì) | GHSA, RUSTSEC, MAL | SemVer (crate `semver`) | abilitato; origine non registrata (D3, P1) |
| `maven` | `maven` (ns = groupId) | Maven (sì, `g:a`) | GHSA, MAL | `ComparableVersion` | non abilitato |
| `go` | `golang` (definizione incoerente) | Go (sì) | GHSA, GO, MAL | `golang.org/x/mod/semver` | non abilitato |
| `nuget` | `nuget` | NuGet (sì) | GHSA, MAL | `NuGet.Versioning` (quattro segmenti) | non abilitato |
| `rubygems` | `gem` | RubyGems (sì) | MAL, GHSA | `Gem::Version` | non abilitato |
| `composer` | `composer` | Packagist (sì; Drupal come `Packagist:https://packages.drupal.org/8`) | GHSA, DRUPAL, MAL | `composer/semver` | non abilitato |
| `pub` | `pub` | Pub (sì) | GHSA | `pub_semver` | non abilitato |
| `swiftpm` | `swift` (host/owner) | SwiftURL (sì) | GHSA | SemVer di SwiftPM | non abilitato |
| `hex` | `hex` | Hex (sì) | EEF, GHSA | `Version` di Elixir | non abilitato |
| — (OTP) | `otp` | nessuno: EEF solo come `GIT` su `erlang/otp` | EEF | — | non nel registro |
| `hackage` | `hackage` | Hackage, GHC (sì) | HSEC | Cabal `Version` | non abilitato |
| `julia` | `julia` (`uuid`) | Julia (sì) | JLSEC | `VersionNumber` | non abilitato |
| `opam` | `opam` | opam (sì) | OSEC | `OpamVersionCompare` | non abilitato |
| `cran` | `cran` | CRAN (sì); Bioconductor solo nell'enum, nessun tipo PURL | RSEC | `package_version` | non abilitato |
| — (JSR) | nessun tipo | nessun ecosistema | — | — | difetto d'identità: `deno` → npm (`daodan/core/premap/renovate.py:1109`), P1; copertura P2 (D4) |
| — (conda) | `conda` | nessuno | — | — | `no_feed` |
| — (CocoaPods) | `cocoapods` | nessuno; assente anche da GHSA | — | — | `no_feed` |
| — (CPAN) | `cpan` | nessuno; CPANSA-DB (Artistic-2.0) non in formato OSV | — | — | `no_feed` con fonte disponibile |
| — (LuaRocks) | `luarocks` | nessuno | — | — | `no_feed` |
| `conan` | `conan` | ConanCenter solo nell'enum, nessun archivio | — | Conan 2 `Version` | `no_feed` |
| `vcpkg` | `vcpkg` (`port_version`, `triplet`…) | vcpkg solo nell'enum, nessun archivio | — | regole vcpkg | `no_feed` |
| `bazel` | `bazel` | nessuno | — | — | `no_feed` |
| `deb` (alias `apt`, `dpkg`) | `deb` (vendor = distribuzione) | Debian, Ubuntu (sì, con release) | DEBIAN, DSA, DLA, DTSA / UBUNTU, USN | `dpkg --compare-versions` | non abilitato; serve il nome sorgente |
| `apk` | `apk` | Alpine (sì, `:vX.Y`) | ALPINE | `apk version -t` | non abilitato |
| `rpm` (alias `dnf`, `yum`, `zypper`) | `rpm` (`epoch`) | Red Hat, AlmaLinux, Rocky Linux, SUSE, openSUSE, Mageia, openEuler (sì) | RHSA, RHBA, RHEA, ALSA, RLSA, SUSE-SU… | `rpmvercmp` | non abilitato |
| `alpm` (alias `pacman`) | `alpm` | nessuno; tracker Arch senza licenza | — | `vercmp(8)` | `no_feed` |
| `brew` (alias `homebrew`) | `brew` | Homebrew solo nell'enum; database `Homebrew/advisory-database` CC0, 18.023 record per lo più `matched` | BREW | `PkgVersion` | `no_feed` |
| `oci` (alias `docker`) | `oci` (namespace vietato) | nessuno | — | digest | contenitore di componenti |
| `github-actions` | nessun `githubactions`: per l'esportazione `pkg:github` o `pkg:generic` | GitHub Actions (sì), chiave dal nome OSV `owner/repo`; 74 voci `affected` su 65 record senza PURL | GHSA | tag SemVer; SHA senza tag → `floating_tag` | non abilitato |
| `helm`, `terraform`, `nix`, `winget`, `chocolatey`, `scoop` | nessun tipo | nessuno | — | — | `no_purl_type`, `no_feed` |
| `toolchain` | `generic` (canale a monte); deb o immagine per gli altri canali | Go `stdlib`/`toolchain`; altri runtime **non accertati** | — | per strumento | solo cicli endoflife per node e python |

### C.13 Un solo modello d'identità per tutti i moduli di Daodan (D5)

| Campo | Contenuto | Chi lo scrive |
|---|---|---|
| `ecosystem` | chiave del registro, da `ecosystems.canonical(manager)` | registro |
| `namespace`, `name` | come il tipo PURL li definisce | produttore |
| `name_key` | nome per il confronto con la funzione ufficiale del registro (PEP 503 per PyPI; casefold per NuGet solo nel lookup; path Go mai abbassati; nomi RPM con il loro caso) | registro (`daodan/core/ecosystems.py:64-65`) |
| `version` e ruolo | la release e il suo ruolo (Appendice A.4) | produttore |
| `origin` | registro, `repository_url` o `vcs_url`: Cargo `source`, indice PyPI, `resolved` npm, remote Conan, URL SwiftPM, UUID Julia | produttore |
| `qualifiers` | `distro`, `arch`, `epoch`, `uuid`, `checksum`, `download_url` | produttore |
| `source_package` | PURL del pacchetto sorgente (deb, rpm, apk) | produttore di sistema |
| `digest` | digest OCI o checksum del file | produttore |
| `environment`, `location` | ambiente (§B.3) e posizione della copia installata | produttore |

- `component_id` = sha256 del PURL canonico con i qualificatori d'origine, più `environment`, più `location` dove
  serve. Una crate git e una crate di crates.io con lo stesso `nome@versione` restano due componenti; due installazioni
  npm in posizioni diverse restano due componenti. Sostituisce gli id per indice di oggi (`viewer/app/security.ts:91`).
- Lo stesso modello serve a: inventario e confronto (passo 9), rapporto v2, App e MCP, `bom-ref` dell'esportazione
  CycloneDX, coordinate del controllo preventivo (`name`, `version`, `origin`), chiavi del catalogo
  `(ecosistema, release, name_key)`. Il PURL si calcola in un solo punto (`ecosystems.purl()`); i produttori danno i
  campi grezzi.
- La chiave di oggi per RPM: `service_registry.package_key` abbassa ogni nome non PyPI
  (`daodan/core/service_registry.py:199-203`), mentre il passo 9 usa `ecosystems.key`, che conserva il caso: quando entra
  `rpm` vale solo il secondo (r6 P3-B).

### C.14 Casi difficili dell'identità

| Caso | Esempio | Regola |
|---|---|---|
| Alias di avvisi | CVE, GHSA e PYSEC della stessa vulnerabilità | si fondono solo per `aliases`; `upstream` serve all'arricchimento; `related` mai |
| Normalizzazione dei nomi | `My.PyPI_.--._Package`; npm con maiuscole storiche | solo la funzione ufficiale del registro; nessuna normalizzazione inventata |
| Rinomina nel registro | pacchetto ripubblicato con un nome nuovo | due identità. Il ponte è un avviso che elenca entrambi i nomi o un metadato ufficiale del registro, mai la somiglianza |
| Fork | fork pubblicato con un altro nome; fork da git con lo stesso nome | nome diverso: componente diverso. Stesso nome da git: l'origine distingue (`git_source`); per Cargo P1 (D3) |
| Distribuzioni | `openssl` a monte e `libssl3` Debian | identità di distribuzione con `distro` e `source_package`; la versione a monte è solo evidenza (B.5 regola 1) |
| Patch | backport `+deb12u3`; `[patch]` di Cargo; copie locali modificate | backport: versione della distribuzione e comparatore della distribuzione. `[patch]` e copie modificate cambiano l'origine: `path_source` o `git_source`, mai confronto con il registro pubblico |
| Revisioni | revisione Debian, release RPM, `rrev`/`prev` di Conan, `port_version` di vcpkg, post-release PEP 440 | parte della versione o qualificatore, secondo il tipo; mai scartata |
| Origini diverse | stesso nome su un registro privato (dependency confusion), mirror, path | origine fuori dall'elenco consentito: `private_registry`, `path_source`; il mirror vale solo se il registro lo dichiara equivalente |
| Omonimi | `ffmpeg` npm, deb e PyPI; `Debian:12` e `Debian:13`; groupId Maven diversi | ecosistema, namespace e release fanno parte dell'identità |
| Identità osservate sbagliate | package Java come nome Maven (`daodan/core/dynamic/jvm.py:143-144`); assembly .NET come package id (`daodan/core/dynamic/dotnet.py:97-100`); builtin JS con manager `node` | `observed_identity_unresolved` salvo coincidenza con un componente già identificato. Python ricava la distribuzione con `importlib.metadata` (`daodan/core/dynamic/python_record.py:293-308`); il modulo di primo livello è solo il ripiego senza versione (c3-verify P1-07, P2) |
| Versioni da SCIP | versione d'assembly NuGet `2.0.0.0`, stdlib Go, `maven/g/a`, `@HEAD`, `@None` | mai versione da confrontare (D6); adattatore simbolo → coordinata nel passo 6 (LAC-21, P1) |

### C.15 Discrepanze a monte da registrare in `docs/upstream-gaps.md`

Una riga per ciascuna, con la data dell'ultimo controllo (2026-12-13), la proposta a monte e la condizione di rimozione
(regola del proprietario del 2026-12-10).

| Strumento o standard | Difetto | Effetto per Daodan | Che cosa fa Daodan | Azione a monte | Si toglie quando |
|---|---|---|---|---|---|
| purl-spec `golang` | `case_sensitive: true` e insieme «shall be lowercased»; definizione anteriore ai moduli | identità Go sbagliate se si abbassano i path | non abbassa i path Go | issue a monte | la definizione è coerente |
| purl-spec `nuget` | `native_name: "version"` per il nome; «case-preserving, but case-insensitive» con `case_sensitive: true` | normalizzazione ambigua | casefold solo per il lookup | issue a monte | la definizione è corretta |
| purl-spec `deb`, `rpm` | `distro` negli esempi e nelle note, non definito come qualificatore | serializzazione della release non normata | `distro` come scelta dichiarata, release anche come campo | issue a monte | `distro` è definito o sostituito |
| `packageurl-python` 0.17.6 | npm abbassato; PyPI solo `_`→`-` (non PEP 503); `ptype in ("cpan")` è un controllo di sottostringa | identità npm storiche e PyPI con punti sbagliate | uso limitato alla codifica, oppure fork `acaprino/packageurl-python` con PR | PR dal fork | un rilascio corregge i tre punti |
| Schema OSV contro bucket | enum con ConanCenter, vcpkg, Homebrew, Bioconductor e altri senza archivio | abilitazione «vuota» che direbbe «checked» | il registro abilita solo ciò che `ecosystems.txt` elenca | segnalazione a OSV | enum e archivi coincidono |
| OSV GitHub Actions | 74 voci `affected` su 65 record senza PURL; nessun tipo PURL `githubactions` | chiave solo dal nome `owner/repo` | chiave dal nome OSV; esportazione con `pkg:github` | segnalazione a OSV o purl-spec | le voci portano un PURL valido |
| endoflife.date | identificativi `pkg:scoop`, `pkg:chocolatey`, `pkg:winget` fuori dall'indice; Debian solo CPE; API «Beta» | identità non standard; cicli Debian non indicizzabili per PURL | li ignora; cicli solo per tipi registrati | issue a monte | tipi registrati o identificativi rimossi |
| Alpine secdb | chiave `"0"` in `secfixes` (32 pacchetti in `v3.22/main.json`) senza semantica ufficiale accertata | lettura come «corretto nella versione 0» sarebbe sbagliata | la tratta come «non applicabile» dichiarato, o la scarta con conteggio | domanda ad Alpine | semantica documentata |
| Homebrew `advisories.json` | API privata di Homebrew/brew, formato senza garanzia | rottura senza preavviso | fonte stabile: il repository `Homebrew/advisory-database` | — | — (vincolo permanente) |
| Debian `DEBIAN-CVE`, `DLA` | licenza CC-BY 4.0 dichiarata per i DSA convertiti, non per questi record | ridistribuzione nel catalogo firmato incerta | classe di licenza prudente | domanda a Debian | dichiarazione esplicita |
| VERS | pagina degli schemi 404; nessuno standard pubblicato | elenco degli schemi non verificabile | VERS solo come forma di stampa | — | pubblicazione dello standard |

---

## Appendice D. Verifica dell'integrazione nella pipeline

Corrispondenza della numerazione: la richiesta della persona chiama «sezione 7» la verifica della pipeline; in questo
documento il §7 è l'analisi FP/FN e la verifica della pipeline è questa appendice. Le priorità sono quelle corrette da
c3-verify: P1-01, P1-02, P1-06 e P1-07 scendono a P2; P2-05 e P2-07 scendono a P3. MCP non espone `security.json`: lo
strumento `security` ricalcola con `scan.snapshot` (`daodan/core/mcp_service.py:786-793`); `:330` è solo un elenco di
percorsi da validare.

### D.1 Ciclo di vita di una dipendenza attraverso i nove passi

| Passo | Proprietario (codice) | Fatto sulle dipendenze | Persistenza e legame | Che cosa arriva al passo 9 oggi | Che cosa manca |
|---|---|---|---|---|---|
| 1 `list_files` | `file_inventory.write` | quali manifesti e lock esistono | snapshot SQLite, `inventory_digest` | solo il legame | — |
| 2 `read_code` | `snapshot.read_project` | testo con hash | snapshot SQLite | nulla direttamente | — |
| 3 `recognize_stack` | `stack_recognition.ensure` (fork di stack-analyser) | dichiarazioni con sito | record dello stack; freschezza `stack_recognition.fresh` (`daodan/core/stack_recognition.py:527`) | dichiarazioni (`declared`) | — |
| 3-4 Renovate | `daodan/core/premap/renovate.py` (Renovate 44.239.1) | dichiarazioni per manager, toolchain | `premap.json` | `declared` per 26 manager mappati (`:1104-1110`) | manager non mappati scartati senza lacuna (`:1113-1124`, P1); `lockedVersion` scartato, solo `currentValue` (LAC-30); `deno` → npm (`:1109`, P1 d'identità) |
| 4a `find_modules`, lettori | `premap/*` con `run(context)` | `packages`, `node_declarations[].locked`, `toolchains`, `system_packages` | `premap.json`, `binding` e `inputs_digest` (`daodan/core/premap/__init__.py:526-560,811-830`) | `declared`, `locked` npm, `toolchain` | versioni effettive di toolchain e APT |
| 4b modelli nel container | `premap/*` con `commands`/`read`, `container_runner` | `package_graphs` (cargo, poetry, uv-pip, bazel, conan e vcpkg via cmake), `node_installations`, dist-tag npm | `premap.json`; con un runner le `node_installations` oltre 900 s rendono stantio tutto il pre-map (`:911-913`, `npm_installed.py:14`) | `resolved`, `installed` npm | `uv.lock` letto e scartato (`daodan/core/premap/uv.py:74-112`, P1); un solo `kind` per lock, risoluzione al momento e installato (vcpkg) (P2). La finestra di 900 s è del produttore, non della sicurezza: P3 lato produttore (D9) |
| 4b′ Kiri, prima del ripristino | `daodan/core/preparation/node.py:766-776` → `daodan/security/preflight.py:9-41` | rifiuto preventivo MAL o impossibilità di verificare | lacune nel `premap.json` | `malicious_dependency_refused`, `dependency_check_unavailable` | solo radici con manager npm (`node.py:770`), solo MAL; lettura del lock dentro `daodan/security/` (`preflight.py:16`); nessuna traccia senza catalogo (`:14-15`); feed `stale` trattato come fresco (`:21`) |
| Kiri, preparazione e ripristino (per 4b, 6, 7) | `system_packages`, `libraries`, mise, ripristini | installazioni nel container | nessun record delle versioni installate | nulla | pacchetti di sistema e toolchain installati (r6 P2-D, LAC-13) |
| 4c `find_modules`, proiezione | `technologies.derive` (`daodan/core/technologies.py:238-386`) | `libraries`, `resolved_libraries`, `installed_libraries` per modulo | `technologies.json`, `inputs_digest` = pre-map + stack (`:428-442`) | lettura diretta e cancello di freschezza (`daodan/security/scan.py:230-231`) | le dipendenze senza modulo sono riproiettate da `inventory._remaining` con funzioni private (`daodan/security/inventory.py:29-70`, P2) |
| 5 `find_entry_points` | `entry_points.ensure` | nessuno | — | — | — |
| 6 `link_calls` | `engine_pass.run_pass`, indicizzatori | riferimenti esterni (manager, pacchetto, versione) con sito, resolver e confidenza; distribuzioni Python installate | `engine-edges.sqlite`, `binding.languages` | `referenced`; `installed` PyPI (`daodan/core/engine_pass.py:300-303`) | ripristini Go, .NET, JVM, Rust senza selezioni registrate (P1-08, P1); versione SCIP inaffidabile (LAC-21, P1); mappa clang con perdite |
| 7 `run_and_observe` | `dynamic.run`, osservatori | archi osservati con `external` (`daodan/core/dynamic/__init__.py:538-541`) | stesso store | entrano come `referenced` con `source` = engine (`engine_pass.py:299`) | provenienza «osservato» persa; identità JVM, .NET e JS sbagliate (P2); l'uso non dà versioni (D6) |
| 8 `assemble_graph` | `AssembleGraph.run` | nessuno | journal, `engine-report.json` | — | — |
| 9 `check_dependencies` | `scan.run` (`daodan/core/pipeline/__init__.py:465-478`) | verdetto, componenti, lacune | `security.json` con `inputs_digest` e `premap_digest` (`daodan/security/scan.py:169`) | — | nessun lettore confronta i digest; un `security.json` vecchio resta se il passo non gira (P3) |

Come legge il passo 9: `scan.snapshot` (`daodan/security/scan.py:217-234`) richiede `premap.binding_matches` e
`technologies.state == "fresh"`, altrimenti `unavailable`; `engine_pass.indexed_dependencies` (`daodan/core/engine_pass.py:276-306`)
restituisce `(None, [], False)` senza store (nessuna lacuna) e `(None, [], True)` con uno store legato a un'altra
revisione (`installed_evidence_unavailable`); l'inventario unisce `referenced`, `installed` npm, `resolved`, `declared`
(soppresse se coperte), `_remaining`, `toolchain`, `locked` npm e `installed` PyPI (`daodan/security/inventory.py:73-155`).

### D.2 Isolamento dei guasti

| Guasto | Comportamento (codice) | Effetto sul passo 9 | P |
|---|---|---|---|
| `recognize_stack` solleva | `WITHOUT` presente: log e si prosegue | gira, ma uno stack non fresco rende `technologies.state` non fresco → `unavailable` | P2 |
| `find_modules` → `StepFailed` (grafo dei moduli non fresco, `pipeline/__init__.py:116-118`) | `break` (`:615`) | **non gira**; il rimedio `daodan security scan` esiste | P2 |
| `find_modules` → eccezione inattesa | `WITHOUT` è `None` → `raise` (`:618-624`) | **non gira** | P2 |
| `technologies.ensure` solleva | intercettato, il passo 4 prosegue (`:123-128`) | gira e risponde `unavailable: stale dependency evidence` (`scan.py:230-231`), anche con un pre-map valido | P2 |
| `find_entry_points` fallisce | si prosegue | gira | — |
| un analizzatore del passo 6 fallisce o finisce la memoria | gestito per stadio (`engine_pass.py:537-616`) | gira; quel linguaggio non è `fresh` → `installed_evidence_unavailable` | — |
| `link_calls` → `StepFailed` o eccezione inattesa | `break` o `raise` | **non gira** | P2 |
| `run_and_observe` fallisce | si prosegue | gira | — |
| `assemble_graph` → `StepFailed` | `continue` se il passo 9 è scelto (`:613-614`) | gira | — |
| `assemble_graph` → eccezione inattesa | `_run_steps(context, (CheckDependencies,))`, poi `raise` (`:621-624`) | gira | — |
| modalità solo scoperta | passi 6-8 rimossi (`:570-571`) | gira (3-5 e 9) | — |

L'ADR «nine steps» documenta l'eccezione limitata al passo 8 («also runs after an assembly failure», riga 35) e dice che
un `StepFailed` ferma il lavoro che ne dipende (righe 30-31). Il comportamento non contraddice l'ADR (c3-verify P1-01).
Il guadagno di una condizione generale (`if CheckDependencies in chosen`) si limita a un'eccezione inattesa nel passo 6:
il passo 9 direbbe `unavailable` con la causa invece di tacere.

### D.3 Requisiti della persona, uno per uno

| # | Requisito | Stato oggi | Prova | Lacuna | Correzione (passo proprietario) | P |
|---|---|---|---|---|---|---|
| 1 | Ogni fase contribuisce le prove che possiede | **parziale** | passi 3-4 sì; passo 6 solo Python installato (`engine_pass.py:300-303`) e riferimenti; passo 7 senza provenienza distinta (`engine_pass.py:299`) | ripristini di Go (`indexers/go.py:7`), JVM (`indexers/jvm.py:161-177`), .NET, Rust non registrati; Kiri non registra pacchetti di sistema e toolchain installati | campo generico `resolved_packages: {root: [{ecosystem, name, version, direct?}]}` nell'esito dell'indicizzatore (passo 6), oppure `go list -m -json all` in `premap/go.py` (passo 4); `observed` come `kind` proprio con `resolver` e `confidence`; nuovi produttori con riga `VERSION_RULES`, voce sulla memoria e test della regola invalicabile (D11) | P1 (P1-08, LAC-20, LAC-29) |
| 2 | Kiri fa controlli preventivi prima di eseguire le dipendenze | **solo manager npm, solo MAL** | `daodan/core/preparation/node.py:770`; `daodan/security/preflight.py:9-41`. Perimetro scelto dall'ADR «nine steps», righe 71-75 | nessun controllo per pnpm, Yarn, Bun, PyPI (sdist con `uv sync` o `uv pip compile`), crates (`build.rs`, proc-macro al passo 6); lettura del lock in `daodan/security/`; nessuna traccia senza catalogo; feed `stale` non segnalato | **D1:** funzione pura `security.refuse(ecosystem, coordinates, edition)` con lo stesso matcher centrale (ogni forma di intervallo OSV). Blocca una radice solo se una release che la **preparazione** ha già estratto (esatta, bloccata o selezionata, con origine pubblica verificata) combacia con un record MAL del catalogo locale. Record MAL presente e feed `stale`: blocco più lacuna `feed_stale`. Nessun riscontro con feed `stale` o `missing`, o catalogo assente: si procede con una lacuna esplicita (`catalog_missing`, `feed_missing`, `feed_stale`, `uncomparable_record`), mai «verificato». Le vulnerabilità ordinarie non bloccano. La lettura del lock passa alla preparazione Node, che passa le coordinate; gli altri produttori chiamano `refuse` quando hanno coordinate esatte (pnpm/Yarn/Bun dopo LAC-07, PyPI dopo il grafo di `uv.lock`, crates dopo l'origine Cargo) | P1 estensione (LAC-28); lacuna senza catalogo P2 (c3-verify P1-06) |
| 3 | Il controllo finale usa tutte le informazioni | **parziale** | `uv.py:74-112`; `renovate.py:1113-1124`; Renovate tiene solo `currentValue` (nessun `lockedVersion` in `daodan/`) | si perdono `uv.lock`, `lockedVersion`, manager non mappati, versioni di toolchain e APT installate, ripristini del passo 6 | `package_graphs` da pylock con `basis: lock` (passo 4; la specifica ha `[[packages.dependencies]]`, che uv 0.11.28 lo compili è **non accertato**); misura di `lockedVersion` (passo 3); ramo per manager non mappato | P1 |
| 4 | Funziona senza esecuzione dinamica | **sì** | `pipeline/__init__.py:570-571`; `run_and_observe` ha `WITHOUT` | in solo scoperta mancano installati e riferimenti senza che il rapporto lo dica | riepilogo dei livelli di prova raccolti (`evidence_not_collected`, c3 P2-08) | P2 |
| 5 | Il guasto di un analizzatore non blocca le altre dipendenze | **parziale** | D.2 | il passo 9 non gira dopo un guasto dei passi 4 o 6; un `technologies.json` non fresco spegne tutto | condizione generale nel runner con un test per ramo; legare il passo 9 al digest dei soli fatti sulle dipendenze e ricadere sul pre-map con `module_projection_unavailable` | P2 (c3-verify P1-01, P1-02) |
| 6 | Una nuova edizione del catalogo si applica senza rifare l'analisi | **sì, con riserve** | `daodan security scan`, `--watch` (`daodan/security/cli.py:12-25,66-72`), App, MCP | dipende da `technologies.state`, che invecchia con il registro dello stack o con `MATCHER_VERSION` (`technologies.py:42,95`); `security.json` non viene riscritto da un ricontrollo | inventario neutro persistito (`daodan/dependencies/v1` o proiezione in `technologies.json`, LAC-27); il ricontrollo confronta quei componenti con l'edizione nuova. I `components` già scritti in `security.json` v1 bastano al benchmark B2 di fase 2 (D10) | P2 |
| 7 | Le dipendenze non coperte restano visibili | **parziale** | `unsupported_ecosystem` per sito (`scan.py:100-109`) | manager Renovate non mappati e transitivi di `uv.lock` spariscono senza lacuna | pacchetto con `ecosystem` = nome del manager (che `ecosystems.canonical` conserva, `ecosystems.py:52-55`) o lacuna `manager_not_mapped`; tabella dei manager spostata nel registro come dato | P1 (c3 P1-03 confermato) |
| 8 | Un controllo incompleto non è mai rassicurante | **quasi** | `state = partial` per ogni lacuna (`scan.py:165-171`) | (a) le dipendenze scartate senza lacuna possono lasciare `ready`; (b) il preventivo senza catalogo non lascia traccia e un feed `stale` non è segnalato; (c) `partial` è quasi la norma per toolchain e immagini e perde valore di segnale; (d) un `security.json` vecchio resta leggibile da chi apre il file | (a) requisito 7; (b) D1; (c) conteggi separati in `coverage` per ciò che è fuori dai feed (proposta di UX: `docs/architecture/services/security.md:187-200` documenta la scelta); (d) marcare `stale` se `premap_digest` non coincide | P1 (a), P2 (b, c), P3 (d) |
| 9 | Provenienza e qualità esplicite | **parziale** | `kind` per sito (`inventory.py`); grafi tutti `resolved` (`inventory.py:45-47,127-129`) | osservato e indicizzato confusi; lock e «risolto adesso» uguali per PyPI; installato vcpkg come `resolved`; nessun `producer: tool@version`; nessun riepilogo per livello; `setdefault` tiene il primo sito per identità e nasconde la seconda provenienza | campi `basis` e `producer` scritti dalla sorgente proprietaria (`premap.join` conosce già `sources`); `environment`, `scope`, `quality` (§B.3-B.4) | P2 |

### D.4 Conformità alla regola «Evoluzione coordinata»

| Punto della regola | Stato | Prova | Azione |
|---|---|---|---|
| Il passo 9 non scansiona il repository e non legge manifesti o lockfile | conforme per `scan.py` | `scan.snapshot` legge solo `premap.json`, `technologies.json` e lo store degli archi | — |
| idem, per tutto `daodan/security/` | **non conforme nella lettera** | `daodan/security/preflight.py:16` (`json.loads` del lock), estrazione con `npm_lock.locked(..., public_only=True)` (`:19`) | spostare la lettura nella preparazione Node (D1) (P2) |
| Un fatto mancante si aggiunge al passo proprietario | conforme nei dati, non nell'attribuzione | `inventory._remaining` consuma fatti puri ma ricopia la proiezione dei moduli | `technologies.derive` emette `unowned_dependencies`; `_remaining` si elimina (P2) |
| Confronto solo con `daodan/core/versions.py` | conforme nel passo 9 (`daodan/security/matching.py:7`, `inventory.py:22-25`, `scan.py:53,143`; `preflight` tramite `scan.match_package`) | **12 comparatori indipendenti** altrove (c2 §3.2): `premap/tox.py:99-115`, `dynamic/python.py:120-125` e `:463`, `premap/renovate.py:195-216`, `versions.py:103-127` (secondo parser di tag immagine), `preparation/node.py:419-468`, `stack_recognition.py:170-173`, `premap/uv_pip.py:61`, `indexers/clang_run.py:198-199`; eccezioni da dichiarare: `container.py:1564-1568`, `indexers/go.py:322`, `indexers/java.py:106-107` | una task che li porti nel motore o li dichiari come eccezioni con il motivo (P1 per la regola, P2 per l'effetto sui verdetti) |
| Scheda di copertura in otto punti come criterio di completamento | regola scritta (`AGENTS.md:27-49`), ADR accettato | nessuna scheda compilata per le tecnologie esistenti | compilare la scheda per ogni ecosistema nel piano di copertura; la sezione di `AGENTS.md` resta com'è (D12) |
| Supporto mancante come lacuna esplicita e task | parziale | manager Renovate scartati in silenzio | requisito 7 |

### D.5 Ordine delle correzioni

1. Ramo per i manager Renovate non mappati e grafo di `uv.lock` (passi 3-4): rendono visibili le dipendenze oggi
   perse, senza toccare il passo 9. P1.
2. Controllo preventivo secondo D1, con lacuna esplicita senza catalogo e lettura del lock nella preparazione. P1/P2.
3. `resolved_packages` generico dal passo 6 e adattatore SCIP → coordinata. P1.
4. `basis`, `producer`, `environment`, `scope` nelle prove; `observed` distinto. P1 per l'ambiente, P2 il resto.
5. Indipendenza del passo 9 dal record delle tecnologie e dai guasti dei passi 4 e 6; inventario neutro persistito. P2.
6. Riepilogo dei livelli di prova e conteggi separati in `coverage`. P2.
7. Comparatori fuori dal motore. P1 per la regola.

### D.6 Non accertato

Lettura del layout pnpm con Arborist; formato del nome del pacchetto nei simboli scip-java e manager di scip-dotnet;
che `cargo metadata` non esegua `build.rs`; che ogni `restore_failed` dell'indicizzatore Python renda il linguaggio
`partial`; quali manager Renovate valorizzino `lockedVersion` nella versione 44.239.1 in modalità locale; presenza di
`project.assets.json` nel container dell'indicizzatore .NET; che uv 0.11.28 compili `[[packages.dependencies]]` in
`pylock.toml`.
