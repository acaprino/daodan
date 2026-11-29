# Rune Icons Brands come catalogo di tecnologie e marchi

**Stato:** approvata dal proprietario il 29 novembre 2026, con le decisioni sotto, e fatta: le parti 1, 2 e 3 sono nel codice, Daodan fissa il rilascio `1.27.6-daodan.8` del fork e il giro sul corpus non perde nessun nome atteso. Tocca due repository: il fork [`acaprino/stack-analyzer-daodan`](https://github.com/acaprino/stack-analyzer-daodan) e Daodan.

## Decisioni del proprietario

Prese il 29 novembre 2026, dopo la prima stesura.

1. **Tutti i marchi di Rune, qualunque licenza:** «tanto poi ce li ridisegniamo noi», come i pittogrammi dei servizi cloud. Le scelte sulle licenze della prima stesura cadono.
2. **Non tutte le tecnologie:** «una 20, 25, 50 tra le più importanti, o che le usano tutte». Il fork prende le più usate (2.1), comprese le librerie che usano tutti.

## Perché

Il proprietario, 29 novembre 2026: usare Rune Icons Brands «come catalogo di tecnologie e loghi da inserire in Daodan per quelli che non ci sono già, integrando informazioni, siti web» nel catalogo delle tecnologie supportate, e aggiornare di conseguenza il fork e Daodan.

[Rune Icons Brands](https://www.runeicons.com/brands) è il pacchetto npm `runeicons-brands` (un solo rilascio, 0.1.0, dell'11 ottobre 2026): 1.125 marchi in SVG, ognuno con `slug`, `name`, `group`, `site`, `guidelines`, `license`, `tier` e `tone`. Non dice da dove viene il file né chi ne è l'autore. La sua `NOTICE.md`: la licenza Apache 2.0 del pacchetto copre solo il codice; ogni marchio resta del proprietario, con la licenza scritta in `license`.

Dalla [spec del 21 novembre](2026-11-21-stack-dal-fork.md) il registro è anagrafica (nome, categoria, tipo, sito, marchio) e riconosce solo il fork: una voce senza regola del fork è `support: none` e nessun progetto la mostra. Rune quindi serve a due cose diverse:

- **alle voci che il registro ha**, per il sito e il marchio che mancano: è lavoro di Daodan;
- **alle tecnologie che il registro non ha**, come elenco di candidati: una diventa supportata solo con una regola del fork, poi con il rilascio fissato in Daodan.

## Misure

29 novembre 2026, sul registro di `develop` (`226d7fc`, rilascio `1.27.6-daodan.6`: 2.584 voci, 730 senza sito, 1.811 senza marchio), con l'unione per nome di Daodan (`mark_index`, `simple_icon`) e `clean_svg`.

- **Voci unite a un marchio di Rune:** 456.
- **Siti mancanti che Rune dà:** 204.
- **Marchi mancanti che Rune dà, puliti:** 77. Sono 54 con licenza MIT, Apache o BSD; 16 «brand-use» o marchio con la pagina delle linee guida del proprietario; 7 marchio senza linee guida. Dei primi 70, 40 sono voci `full`, 16 `partial`, 14 `none`. Restano fuori 7 marchi bianchi (`tone: dark`, invisibili sulla tessera bianca) e 3 che `clean_svg` rifiuta.
- **Marchi di Rune senza voce:** 669. Per gruppo: strumenti per sviluppatori 122, IA 121, framework e librerie 97, design 72, sistemi, browser e grandi aziende 60, collaborazione 41, linguaggi 28, piattaforme 27, media 22, cripto 21, sicurezza 20, database 19, pagamenti 12, CMS 7. È un massimo: comprende voci che il registro ha con un altro nome.
- **Parte 1, fatta** (`registry_build.py marks`, stesso giorno, rifatta dopo la review): 204 siti in più, 186 da Rune e 18 curati nelle aggiunte al posto dei siti di Rune che erano il file del logo o una sua pagina; 81 marchi in più (da 773 a 854 file), 234 voci con `rune-brands` in `from`; `scale` (scale.sh) e `vite-plus` rifiutano con `rune: false` il marchio dello stesso nome; 5 file di Rune rifiutati da `clean_svg` (`kyverno`, `memcached`, `openvino`, `traefik`, `xgboost`). I 60 marchi bianchi entrano nella tessera scura. `tile` rifà identiche le 668 tessere spedite con un marchio su 24 unità, e ora ridisegna ogni marchio di Simple Icons dal file fissato invece di conservare la tessera che trova: 17 file cambiano, uguali alla vista, fra cui 5 spediti senza tessera (`cmake`, `dotnet`, `gtk`, `mix`, `wails`). Le tessere di Rune ritagliano il marchio al suo riquadro: `crossplane` disegna oltre.
- **Parte 2, sul ramo del fork** (`daodan-rune-brands`, stesso giorno): 139 candidati, 27 tecnologie nuove (`faker`, `lodash`, `dotenv`, `momentjs`, `jquery`, `redux`, `tsnode`, `grunt`, `protractor`, `seaborn`, `chai`, `networkx`, `axios`, `styled-components`, `mypy`, `gulp`, `pre-commit`, `chartjs`, `commitlint`, `capistrano`, `xstate`, `xgboost`, `fastlane`, `react-hook-form`, `commitizen`, `onnx`, `pino`) e 21 marchi i cui pacchetti si aggiungono alla regola che hanno (Firebase, Font Awesome, D3, Docker, AWS e altri); i motivi in `benchmarks/rune-brands.json` del fork.
- **Parte 3, fatta** (stesso giorno): il rilascio `1.27.6-daodan.8` (sha256 `f0927489…e286`) è fissato in `stack_analyser.py`, `tests/modal_pytest.py` e `benchmarks/project-model/modal_stack.py`; `registry_build.py build` dal suo catalogo dà 2.644 voci, 60 nuove (le 27 di Rune e i 33 framework del `.7`), nessuna persa, 12 che ora hanno una regola; `commitizen` e `pre-commit` hanno la categoria `tool` nelle aggiunte; fastlane e Capistrano sono strumenti (`builder`, `iac`).
- **Il corpus** (stesso giorno, su Modal, `benchmarks/project-model/README.md`, «Il passaggio al rilascio `.8`»): 184 fixture confrontabili, nessun nome atteso perso; framework per nome da 586 a 609 su 645, servizi fermi a 261; 68 coppie di id nuovi vengono dal catalogo di Rune (`dotenv` 12, `axios` 10, `chartjs` 6, `mypy` 6 e altri).
- **L'unione per nome sbaglia in due modi.** Manca voci scritte altrimenti (`nuxt` contro `nuxtjs` «Nuxt.js», `tailwindcss` contro `tailwind`, `amazon-web-services` contro `aws`) e ne unisce di diverse (`vite-plus` «Vite+» con `vite`). L'unione per dominio del sito è stata provata e scartata: dà `nvidia` a `cumulus`, `android-studio` ad `android`, `dell` a `dell-emc`.

## Obiettivi

- Ogni voce del registro che Rune conosce ha il suo sito e il suo marchio.
- Le tecnologie di Rune che il fork non riconosce, fra i pacchetti più usati degli ecosistemi, sono decise: diventano una regola, oppure restano fuori con il motivo.
- Nessun nome atteso del corpus va perso con il rilascio nuovo del fork.

## Fuori scopo

- Gli host delle API: il sito di Rune è la pagina del marchio, non un indirizzo che il codice chiama. Gli host restano del fork.
- I marchi delle voci che hanno già quello di Simple Icons o uno ufficiale.
- Le icone d'interfaccia di Rune: Sigrid ha un solo set.

## Disegno

### 1. In Daodan: Rune come fonte dell'anagrafica

1. **Fonte fissata.** `runeicons-brands` 0.1.0, scaricato con `_tarball` come Simple Icons: nessuno script del pacchetto gira. `SOURCES` prende `rune-brands`, `versions` del registro la sua versione.
2. **Unione.** Per nome, con le funzioni di Simple Icons. Quando i nomi differiscono, un record delle aggiunte nomina il marchio con `rune` (lo slug), come fanno già `simple_icon` e `cncf`; `rune: false` rifiuta un'unione sbagliata.
3. **Sito.** Rune lo dà solo a una voce che non ne ha: le aggiunte e il CNCF vengono prima.
4. **Marchio.** Dopo Simple Icons e i marchi ufficiali, solo a una voce che non ne ha: il file di Rune pulito da `clean_svg`, nella tessera di Daodan, scura se `tone` è `dark`.
5. **Tessera.** Le tessere spedite si facevano fuori dal codice e `apply_marks` le conservava. `tile` in `registry_build.py` fa la tessera di ogni marchio, con la regola delle tessere spedite (scura quando il colore del marchio ha meno di 3:1 sul bianco), e ogni marchio di Simple Icons si ridisegna dal file fissato: una tessera trovata in `marks/` può essere di un'altra fonte. Le tessere di Rune e dei proprietari ritagliano il marchio al suo riquadro.
6. **Provenienza.** Una sezione di `REGISTRY-NOTICES.md` per Rune Icons Brands 0.1.0, con la sua `NOTICE.md`: il marchio di una voce viene da Rune quando `from` ha `rune-brands`, non ha `simple-icons` e le aggiunte non ne danno uno; la sua licenza è quella che il pacchetto fissato scrive per lo slug.
7. **Documento di supporto.** `support_table.py build` riscrive `docs/plugins/codebase-map-supporto.md`.

### 2. Nel fork: le tecnologie nuove

1. **La regola, scritta nel fork prima della misura**, accanto a «Ecosystem coverage» in `benchmarks/README.md`, di cui riusa le liste e la soglia:
   1. *Lista:* i pacchetti dei nove ecosistemi fino all'1% dei repository dipendenti del pacchetto più usato dell'ecosistema, come li prende `ecosystem-coverage.mjs fetch`, con la homepage e il repository di ognuno.
   2. *Marchio di un pacchetto:* il marchio di Rune il cui slug o nome, ridotto a lettere e cifre minuscole, è il nome del pacchetto, il suo scope npm o l'ultimo segmento del suo percorso; oppure il cui sito ha lo stesso host della homepage del pacchetto, se quell'host non ospita codice (non è l'host di un repository nelle liste).
   3. *Candidato:* un marchio con almeno un pacchetto che il riconoscitore del rilascio `1.27.6-daodan.7` non riconosce.
   4. *Ordine e scelta:* per la quota migliore dei suoi pacchetti (repository dipendenti sul pacchetto più usato dell'ecosistema). Si decidono a mano: tenuto se il pacchetto è la tecnologia del marchio e rientra in un tipo del fork; un linguaggio è di go-enry. Le librerie che usano tutti restano (Decisione 2). L'emendamento del 29 novembre, scritto prima delle decisioni, le estende dai primi 50 a tutti i 139 candidati, perché i primi 50 davano 15 tecnologie nuove; e un marchio che ha già una regola le dà i pacchetti del suo SDK che le mancavano.
   5. *Decisioni:* ognuna, tenuta o esclusa con il motivo, in `benchmarks/rune-brands.json` del fork, con un `check` come quello di `ecosystem-frameworks.json`.
2. **Regole.** Un file per tecnologia nella cartella del suo tipo, con `types/techs.ts`, l'indice della cartella, le istantanee e i casi di `packageIdentities.test.ts`. L'ID è quello del registro di Daodan quando il registro ha la tecnologia, altrimenti lo slug di Rune.
3. **Prima e dopo.** `stack-corpus.py` e `replay-declarations.mjs` sul corpus di Daodan: i nomi guadagnati e quelli persi.
4. **Rilascio** `1.27.6-daodan.8` con `daodan-release.yaml`.

### 3. In Daodan, dopo il rilascio

1. **Il rilascio fissato.** `.8` in `daodan/core/stack_analyser.py` (`VERSION`, `URL`, `SHA256`), in `tests/modal_pytest.py` e in `benchmarks/project-model/modal_stack_fork.py`. Porta anche il `.7`, che aggiunge 33 framework.
2. **Il registro.** `registry_build.py build`: le regole nuove danno le voci (ID, nome, tipo), Rune il sito e il marchio. Un tipo nuovo senza riga in `CATEGORY_OF_TYPE` ferma la costruzione, come oggi.
3. **Il corpus.** Su Modal, con la scansione completa: nessun nome atteso perso.

## Ordine

1. Daodan, parte 1: siti e marchi delle voci che esistono. Non dipende dal fork.
2. Fork, parte 2: la regola, la misura e le decisioni, poi le regole e il rilascio.
3. Daodan, parte 3.

## Verifica

- **Test di Daodan** (`tests/test_codebase_map_service_registry.py`): la lettura dei marchi dall'albero sintattico; l'unione per nome e con `rune`; `rune: false` che rifiuta; il sito dato solo dove manca; l'ordine dei marchi (Simple Icons, ufficiale, Rune); la tessera scura per `tone: dark`; `tile` che rifà le tessere spedite; `check` pulito sul registro ricostruito.
- **Nel fork:** il `check` delle decisioni e la suite, nel workflow.
- **Sul corpus:** nessun nome atteso perso con il `.8`.

## Rischi

| Rischio | Che cosa si fa |
| --- | --- |
| Rune dichiara la licenza ma non l'autore: per MIT, Apache e BSD la nota di copyright non si può riportare | Decisione 1: i marchi si ridisegnano; la nota dice da dove viene ogni file |
| Rune è giovane: un solo rilascio | Versione fissata; il riconoscimento non dipende da Rune |
| L'unione per nome sbaglia | `rune` e `rune: false` nelle aggiunte, a partire dai casi delle Misure |
| Le linee guida di un marchio vietano di alterarlo | La tessera sta intorno al marchio e non lo cambia, come oggi per Simple Icons e i marchi ufficiali |
| Questa sessione non può scrivere nel fork | Il proprietario installa l'app GitHub di Claude sul fork, oppure porta lui i commit |

## Scelte di chi scrive

1. **Daodan parte prima del fork**, perché siti e marchi non dipendono dal rilascio.
2. **La quota sul pacchetto più usato dell'ecosistema** ordina i candidati di ecosistemi diversi, come la soglia del fork: un conteggio assoluto premierebbe npm, che conta le dipendenze dei lockfile.
