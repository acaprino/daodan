# Analisi del motore SCA di Daodan

Stato del codice al **13 dicembre 2026** (commit `ca66dcc4` di `develop`) · [Matrice della copertura](copertura-dipendenze.md) ·
[Controllo delle dipendenze](../architecture/services/security.md) ·
[ADR «evolve»](../adr/2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md)

Questa analisi valuta il controllo di sicurezza delle dipendenze (passo 9, `daodan/security/`) e progetta la sua
estensione a tutti gli ecosistemi, ai programmi esterni e alle librerie native, sia dentro Daodan sia come servizio
autonomo. È solo analisi e progettazione: nessun codice applicativo cambia. Le parti stanno nella cartella
[`analisi-motore-sca/`](analisi-motore-sca/), una per gruppo di sezioni.

Dal 31 dicembre 2026 Renovate non si installa né si lancia. Dove una parte cita `premap/renovate.py` vale il
[piano di unificazione](unificazione-stack-analyzer.md).

Modal non si usa più dal 26 dicembre 2026. Dove una parte dice «su Modal» valgono i
[livelli L1 e L3](analisi-motore-sca/12-test-superfici-adr.md#121-livelli-dove-girano-e-quanto-costano).

## In breve

- **Nessun P0 nel codice di oggi.** Integrità del catalogo, firma Ed25519, sincronizzazione atomica, WAL e bucket di
  copertura reggono alle verifiche. Tre difetti diventano P0 nel momento in cui si abilita un feed senza correggerli
  (prefissi fissi, ecosistema confrontato per stringa esatta, feed abilitabile senza schema di versione): la roadmap
  li mette in testa come cancelli.
- **27 P1, 51 P2, 26 P3** nel registro dei problemi (§6). Tra i P1: gli avvisi informativi RustSec contati come
  vulnerabilità; un record OSV malformato che ferma il feed di un intero ecosistema; un manifesto con una fonte nuova
  che interrompe i client vecchi; archivi Ubuntu oltre i limiti di trasferimento; l'origine di crate e pacchetti
  PyPI assente dall'identità; gli import JSR trattati come npm; i riferimenti SCIP usati come versioni; dodici
  confronti di versione fuori da `daodan/core/versions.py`; la lettura del lockfile npm dentro
  `daodan/security/preflight.py`.
- **Il passo 9 è già quasi un consumatore puro.** Due eccezioni vanno spostate nei passi proprietari: la lettura del
  lock npm del controllo preventivo (alla preparazione Node) e la proiezione dell'inventario oggi scritta in
  `daodan/security/inventory.py` (al nucleo).
- **Oggi si confrontano npm, PyPI e crates.io.** L'estensione parte dalla correttezza di questi tre, poi registro,
  catalogo v2 e adattatori di versione, poi Go, Maven/Gradle, NuGet, RubyGems, Composer e i pacchetti Debian/Ubuntu
  dell'immagine del progetto. Ogni ecosistema si abilita solo quando il passo proprietario registra release
  confrontabili.
- **Servizio autonomo:** distribuisce l'edizione firmata del catalogo e non riceve inventari dei clienti. Il confronto
  avviene sempre sul computer di chi analizza (decisione della persona del 2026-12-14, §8.15).

## La regola del proprietario

Il passo 9 consuma l'inventario prodotto dai passi precedenti e il catalogo locale. Non legge il repository, non
installa, non risolve versioni e non esegue strumenti. Le versioni si confrontano solo con `daodan/core/versions.py`.
Ogni tecnologia nuova valuta la sua copertura di sicurezza come criterio di completamento. Il testo vincolante è in
[`AGENTS.md`](../../AGENTS.md) («Evoluzione coordinata del controllo delle dipendenze») e
[nell'ADR](../adr/2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md). Tutta la
progettazione la rispetta.

## Parti del documento

| Sezione | File |
|---|---|
| 1. Stato attuale verificato sul codice · 2. Inventario dei moduli | [01-stato-e-moduli.md](analisi-motore-sca/01-stato-e-moduli.md) |
| 3. Matrice di copertura per ecosistema | [03-matrice-ecosistemi.md](analisi-motore-sca/03-matrice-ecosistemi.md) |
| 4. Matrice delle fonti e delle licenze | [04-fonti-e-licenze.md](analisi-motore-sca/04-fonti-e-licenze.md) |
| 5. Lacune funzionali e architetturali · 6. Problemi (registro `PRB-01`…`PRB-104`) | [05-lacune-e-problemi.md](analisi-motore-sca/05-lacune-e-problemi.md) |
| 7. Falsi positivi e negativi · Appendice A. Confronto delle versioni | [07-falsi-esiti-e-versioni.md](analisi-motore-sca/07-falsi-esiti-e-versioni.md) |
| 8. Proposta architetturale e servizio autonomo | [08-architettura-e-servizio.md](analisi-motore-sca/08-architettura-e-servizio.md) |
| 9. Modello dati condiviso · 10. Diagrammi | [09-modello-dati-e-diagrammi.md](analisi-motore-sca/09-modello-dati-e-diagrammi.md) |
| 11. Strategie di integrazione per ecosistema | [11-strategie-per-ecosistema.md](analisi-motore-sca/11-strategie-per-ecosistema.md) |
| 12. Test e benchmark · 13. GUI, CLI e MCP · 14. ADR | [12-test-superfici-adr.md](analisi-motore-sca/12-test-superfici-adr.md) |
| 15. Roadmap · 16. Task (`T-01`…`T-93`) · Appendice E. Elementi non accertati | [15-roadmap-e-task.md](analisi-motore-sca/15-roadmap-e-task.md) |
| Appendice B. Programmi esterni e librerie native · C. Identità e standard · D. Verifica della pipeline | [appendici-b-c-d.md](analisi-motore-sca/appendici-b-c-d.md) |

### Dove sta ogni punto della richiesta

| Punto della richiesta | Dove |
|---|---|
| Review dell'architettura esistente | §1, §2, §6 |
| Version matching, nove nozioni di versione | Appendice A, §9.4 |
| Estensione agli ecosistemi | §3, §11 |
| Programmi esterni e librerie native | Appendice B |
| Fonti di security intelligence | §4 |
| Identità e correlazione dei componenti | Appendice C, §9.1 |
| Integrazione nella pipeline | Appendice D, §8.3, §8.4 |
| Servizio autonomo | §8.8–§8.15 |
| GUI e user experience | §13 |
| Risultati attesi 1–16 | sezioni con lo stesso numero |

## Metodo e provenienza

Il codice è stato letto in sola lettura, senza compilare né eseguire test. Le fonti esterne sono state lette sulle
pagine ufficiali il 2026-12-13. Ogni affermazione non verificata porta «non accertato» (elenco completo
nell'Appendice E). Il lavoro è passato da dieci rapporti, ognuno controllato da una verifica avversaria
indipendente, poi da due progetti, da una critica di completezza e da una revisione di coerenza fra le sezioni.
Quando una verifica ha smentito un rapporto, vale la verifica. Le righe «Fonti» delle sezioni citano i rapporti con
queste etichette:

| Etichetta | Contenuto |
|---|---|
| c1 | nucleo di `daodan/security/` e registro degli ecosistemi |
| c2 | motore delle versioni e confronti nel resto di Daodan |
| c3 | produttori dell'evidenza e integrazione nella pipeline |
| c4 | superfici: App, CLI, MCP |
| r1 | fonti degli avvisi per i linguaggi |
| r2 | fonti delle distribuzioni, dei vendor e di arricchimento |
| r3 | standard d'identità e strumenti riusabili |
| r4, r5, r6 | fattibilità per ecosistema: linguaggi principali; nativi, mobile e altri; sistemi, immagini, infrastruttura |
| d1, d2 | progetto dell'architettura; piano di consegna |
| critica | critica di completezza; `-verify` indica la verifica di un rapporto |

I rapporti stanno nei file del progetto Daodan, non nel repository.

## Decisioni editoriali

Le sezioni applicano queste scelte, che sciolgono le contraddizioni trovate fra i rapporti.

| | Decisione |
|---|---|
| D1 | Il controllo preventivo in Kiri blocca una radice solo quando una release già estratta dalla preparazione (esatta, con origine pubblica verificata) corrisponde a un record MAL del catalogo locale, con il matcher centrale. Un record MAL vale anche con il feed vecchio (blocco più lacuna). Senza corrispondenza e con feed vecchio o assente si procede con una lacuna esplicita, mai come «verificato». Le vulnerabilità ordinarie non bloccano mai. La lettura del lock passa alla preparazione Node |
| D2 | Esportazione CycloneDX/VEX: `analysis.state = "in_triage"` per default; `not_affected` solo da una decisione registrata dalla persona |
| D3 | Origine Cargo (crate da git o da registri alternativi confrontate per nome con crates.io): P1 |
| D4 | Hex, Pub, SwiftURL, Julia, Hackage/GHC, CRAN, opam: feed P2, ciascuno legato al suo produttore. Identità JSR P1, copertura JSR P2 |
| D5 | L'identità del componente comprende l'origine (registro, repository o `vcs_url`) e, per le copie installate, ambiente e posizione |
| D6 | La versione «usata» (SCIP, dinamico) non è mai la versione da confrontare: serve a presentazione e priorità |
| D7 | Numeri e identificativi corretti dalle verifiche: informativi RustSec 272/244/7, 26 manager Renovate, tre famiglie di versioni, dodici confronti indipendenti, tipi PURL secondo l'indice ufficiale |
| D8 | Il servizio autonomo distribuisce solo il catalogo firmato e non riceve inventari né SBOM dei clienti: il confronto avviene sul computer di chi analizza. Deciso dalla persona il 2026-12-14 |
| D9 | La finestra di freschezza npm di 900 s è del produttore (passo 4), non del passo 9 |
| D10 | Il benchmark di parità con osv-scanner (B2) gira già nella fase 2 sull'export dei `components` del rapporto v1, senza la risoluzione transitiva di deps.dev |
| D11 | I produttori nuovi seguono «Regole per versione degli esperti», dimensionamento della memoria e regola invalicabile, ciascuno con il suo test |
| D12 | Il testo della sezione di `AGENTS.md` è quello del proprietario: il documento lo applica e non lo riscrive |
