# Rune Icons Brands come catalogo di tecnologie e marchi

**Stato:** proposta, prima stesura, 29 novembre 2026. Nessuna modifica proposta è nel codice. Tocca due repository: il fork [`acaprino/stack-analyser`](https://github.com/acaprino/stack-analyser) e Daodan.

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
- **L'unione per nome sbaglia in due modi.** Manca voci scritte altrimenti (`nuxt` contro `nuxtjs` «Nuxt.js», `tailwindcss` contro `tailwind`, `amazon-web-services` contro `aws`) e ne unisce di diverse (`vite-plus` «Vite+» con `vite`). L'unione per dominio del sito è stata provata e scartata: dà `nvidia` a `cumulus`, `android-studio` ad `android`, `dell` a `dell-emc`.

## Obiettivi

- Ogni voce del registro che Rune conosce ha il suo sito e, se la licenza lo permette, il suo marchio.
- Ogni marchio di Rune senza voce è deciso: diventa una regola del fork, con il motivo, oppure resta fuori, con il motivo.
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
4. **Marchio.** Dopo Simple Icons e i marchi ufficiali, solo a una voce che non ne ha: il file di Rune pulito da `clean_svg`, nella tessera di Daodan, se la licenza è fra quelle accettate (Scelta 1) e `tone` è `light`.
5. **Tessera.** Oggi le tessere si fanno fuori dal codice: `apply_marks` le conserva (`_is_tile`) e un marchio nuovo, anche di Simple Icons, entra senza cornice. La funzione che fa la tessera entra in `registry_build.py` e vale per ogni marchio nuovo.
6. **Provenienza.** Una sezione di `REGISTRY-NOTICES.md` per Rune Icons Brands 0.1.0, con la sua `NOTICE.md`: il marchio di una voce viene da Rune quando `from` ha `rune-brands`, non ha `simple-icons` e le aggiunte non ne danno uno; la sua licenza è quella che il pacchetto fissato scrive per lo slug.
7. **Documento di supporto.** `support_table.py build` riscrive `docs/plugins/codebase-map-supporto.md`.

### 2. Nel fork: le tecnologie nuove

1. **La regola, scritta prima della misura**, come «Ecosystem coverage» in `benchmarks/README.md` del fork:
   1. *Candidato:* un marchio di Rune senza voce nel registro, dopo l'unione di 1.2.
   2. *Segno:* un pacchetto pubblicato dal proprietario del marchio in uno degli ecosistemi che il fork legge, con homepage o repository sul dominio del sito che Rune dà o sull'organizzazione del proprietario, come lo registra packages.ecosyste.ms; oppure un file di configurazione o un'immagine che il proprietario documenta.
   3. *Soglia:* almeno 100 repository che dipendono dal pacchetto, secondo packages.ecosyste.ms (Scelta 2). Un file o un'immagine documentati bastano da soli.
   4. *Esclusi:* ciò che la guida delle regole del fork (`.cursor/rules`) esclude, cioè una scelta banale come una libreria di utilità (Scelta 3); un linguaggio, che è di go-enry.
   5. *Decisioni:* ogni candidato, tenuto o escluso con il motivo, in `benchmarks/rune-brands.json` del fork, con un `check` come quello di `ecosystem-frameworks.json`.
2. **Regole.** Un file per tecnologia nella cartella del suo tipo, con `types/techs.ts`, l'indice della cartella, le istantanee e i casi di `packageIdentities.test.ts`. L'ID è lo slug di Rune, nello stile degli ID del fork.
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

- **Test di Daodan** (`tests/test_codebase_map_service_registry.py`): l'unione per nome e con `rune`; `rune: false` che rifiuta; il sito dato solo dove manca; l'ordine dei marchi (Simple Icons, ufficiale, Rune); nessun marchio con una licenza non accettata o con `tone: dark`; la tessera su ogni marchio nuovo; `check` pulito sul registro ricostruito.
- **Nel fork:** il `check` delle decisioni e la suite, nel workflow.
- **Sul corpus:** nessun nome atteso perso con il `.8`.

## Rischi

| Rischio | Che cosa si fa |
| --- | --- |
| Rune dichiara la licenza ma non l'autore: per MIT, Apache e BSD la nota di copyright non si può riportare | Scelta 1; l'alternativa prudente è in Scelta 1 |
| Rune è giovane: un solo rilascio | Versione fissata; il riconoscimento non dipende da Rune |
| L'unione per nome sbaglia | `rune` e `rune: false` nelle aggiunte, a partire dai casi delle Misure |
| Le linee guida di un marchio vietano di alterarlo | La tessera sta intorno al marchio e non lo cambia, come oggi per Simple Icons e i marchi ufficiali |
| Questa sessione non può scrivere nel fork | Il proprietario installa l'app GitHub di Claude su `acaprino/stack-analyser`, oppure porta lui i commit |

## Scelte di chi scrive, da confermare con il proprietario

1. **Licenze dei marchi presi da Rune.** Accettate: `CC0-1.0`; MIT, Apache-2.0, BSD e MPL, con la licenza come Rune la dichiara; «brand-use» e marchio solo con la pagina delle linee guida, che entra nella nota. Escluse: CC-BY e CC-BY-SA, perché chiedono di nominare l'autore e Rune non lo dà; «Fair use»; «Custom» senza linee guida. L'alternativa prudente tiene solo `CC0-1.0` e i marchi con le linee guida: 16 marchi invece di 70.
2. **Soglia di una regola nuova:** 100 repository dipendenti.
3. **Librerie di utilità** (lodash, axios, moment, dotenv): nessuna regola, come dice la guida del fork.
4. **Daodan parte prima del fork**, perché siti e marchi non dipendono dal rilascio.

## Lasciato a chi costruisce

- Dove sta la misura ripetibile delle Misure, nel benchmark del registro o in un comando di `registry_build.py`.
- La forma della funzione che fa la tessera, dai file che esistono.
