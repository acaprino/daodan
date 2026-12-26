# Quali versioni supporta Daodan per ogni operazione

[Stato del filone](../../roadmap.md#stato-generale-dei-filoni) · [Piano e prove](../../plans/compatibilita-versioni.md) · [Registro attuale](../../upstream-gaps.md#version-support)

**Esempio.** Il negozio usa Next.js `16.5.3` con Yarn 4, che non crea `node_modules`. Daodan riconosce
il framework, ma lì non riesce a caricarlo per elencare le pagine. La persona deve poter distinguere
«pagine rimaste da verificare» da «il sito non ha pagine».

## Oggi

Il [registro per operazione](../../upstream-gaps.md#version-support) raccoglie a mano
le prove disponibili. Il [catalogo](../../reference/service-registry.md) segnala quali tecnologie Daodan
riconosce e quali hanno un lettore. La [preparazione](../module-preparation-and-start.md) sceglie
gli strumenti del modulo. I [punteggi](../../technology-support.md) contano capacità diverse.
Nessuno di questi dati da solo certifica la compatibilità di una versione.

Per Next.js il [passo 6](../../architecture/steps/06-find-entry-points.md) scrive già, per ogni cartella, la versione
dichiarata, quella del lockfile, quella installata e quella che ha elencato le pagine (`tool_versions` in
`entry-points.json`). L'App non le mostra ancora. Per le altre tecnologie il dato manca.

Le versioni di Next.js provate, dalla 14 alla 16, sono nel [registro](../../upstream-gaps.md#nextjs). Le tre pagine
perse di Next Subscriptions si trovano. Per Node.js, npm, pnpm, Yarn, Bun e TypeScript i
[casi da misurare](../../../benchmarks/tool-coverage/version-cases.json) sono scritti, e solo una parte ha una prova.

## Proposta

Per ogni modulo la persona può chiedere **quale operazione è stata verificata, con quali versioni,
su quale revisione di Daodan e con quale limite**. La risposta distingue la copertura conosciuta
dall'esito della scansione aperta. Si applica anche a librerie, compilatori, runtime, gestori di
pacchetti, sistemi di build, strumenti interni, indicizzatori e registratori.

### Che cosa identifica una prova

**Esempio.** Il negozio ha due cartelle. Una usa Node.js `20.19.0` con pnpm `8.15.9`, l'altra
Node.js `22.14.0` con pnpm `9.15.9`. Le [due prove](../../../benchmarks/module-runtime/README.md#the-ci-shell-in-the-module-environment)
lasciano aperto il caso di Node.js `20.19.0` con pnpm `9.15.9`.

| Dato | Regola |
| --- | --- |
| Identità e ruolo | Riusa l'ID del catalogo o del componente, l'ecosistema e, dove serve, il nome del pacchetto. Distingui la libreria del progetto dal compilatore incluso in Daodan. |
| Operazione | Separa riconoscimento, lettura di un formato, ripristino, build, scoperta delle rotte, avvio, test, osservazione e confronto con gli avvisi. Specifica il risultato atteso, per esempio il percorso o il legame col sorgente. |
| Versioni | Conserva con la fonte il vincolo dichiarato, la risoluzione nel lockfile, la versione installata e quella effettivamente usata dal comando. Un valore mancante resta ignoto. |
| Condizioni | Indica le sole variabili che cambiano l'esito, per esempio router, JDK che esegue Gradle, plugin, sistema o architettura. Rilevale nello stesso ambiente e modulo della prova. |
| Riscontro | Collega revisione di Daodan, progetto o fixture e revisione, comando o artefatto, atteso, ottenuto, limiti, data della misura e dell'ultima revisione. Conserva il caso negativo insieme al positivo quando si dichiara supporto. |

Un [test del lettore](../../upstream-gaps.md#version-support) può dimostrare la lettura di un artefatto
salvato. Per dimostrare che Daodan lo produce e lo legge serve una prova dell'intera operazione in Kiri.
Una fonte ufficiale può stabilire una soglia o l'assenza di un comando. Ogni prova vale per il proprio ambito.

### Come decidere lo stato

**Esempio.** Un'app Next.js serve tutto sotto `/negozio` (`basePath`). Daodan ne elenca le pagine con il file giusto
e senza quel prefisso, e lo dice con una lacuna ([test](../../../tests/test_codebase_map_premap_nextjs.py)).
La persona vede il limite sugli indirizzi e conserva le pagine trovate.

| Stato proposto | Quando si applica | Che cosa mostrare |
| --- | --- | --- |
| **Supportato** | La prova ripetibile soddisfa tutti i criteri dell'operazione nelle condizioni indicate e il controllo negativo esclude il falso positivo. | Risultato, ambito e prova. |
| **Parziale** | Una parte definita del risultato è affidabile e si può identificare ciò che manca. | Parte ottenuta, parte mancante e causa se nota. |
| **Non supportato** | Un contratto ufficiale esclude il meccanismo o un limite riprodotto e attribuito all'integrazione impedisce l'operazione. | Limite preciso ed eventuale altra via verificata. |
| **Non verificato** | Manca una prova applicabile, una versione essenziale o una condizione necessaria. | Dato o prova da acquisire. |
| **Da riverificare** | Una modifica pertinente rende dubbia una prova precedente oppure prove applicabili si contraddicono. | Ultima prova, motivo e caso da ripetere. |

Prima individua l'operazione e il suo ambito. Per un'esecuzione usa il programma effettivamente
eseguito. Se diverge dal lockfile, segnala la differenza e lascia senza conferma l'esecuzione della
versione bloccata. Confronta le versioni con [il motore comune](../../../daodan/core/versions.py)
e il suo schema per ecosistema e ruolo. Uno schema sconosciuto o dati insufficienti danno «Non verificato».

Applica solo prove che coprono tutte le condizioni richieste. Una deroga documentata per una patch
restringe l'intervallo generale. Se restano risultati incompatibili, mostra «Da riverificare» con
entrambe le prove. Tieni separate le prerelease. Per estendere il risultato a un intervallo servono
confini documentati, inclusioni ed esclusioni esplicite e prove ai bordi e a ogni cambio interno.
Fino ad allora elenca solo le versioni provate. Una dichiarazione come `^14.2.3` resta un vincolo
del progetto. Da sola non autorizza a riportare tutte le versioni ammesse come supportate.

Il registro manuale usa oggi «Unverified» anche quando una misura non è più attuale.
Nel passaggio ai cinque stati assegna «Da riverificare» se puoi indicare la prova precedente e
che cosa la mette in dubbio. Per confermarla occorre ripetere la misura interessata.

### Come si legge nell'App

**Esempio.** Il negozio ha Next.js `16.5.3` e Yarn 4 senza `node_modules`. Nel dettaglio delle pagine la persona
leggerebbe «Versione installata sconosciuta. Con Plug'n'Play Daodan non può caricare Next.js e non elenca
le pagine. Elenco incompleto». Può aprire la prova per quella cartella.

Mostra insieme modulo, operazione, versione con origine, stato e motivo. Nel dettaglio rendi accessibili
le condizioni, la revisione di Daodan e la prova. I percorsi attesi nel benchmark sono noti al
valutatore. In una scansione ordinaria il totale resta sconosciuto in assenza di un elenco completo.
Un'altra fonte del [passo 6](../../architecture/steps/06-find-entry-points.md#route-sources) può
segnalare pagine anche quando un comando manca.

**Esempio.** Il registratore rallenta un test del negozio, che fallisce con `operation timed out`. Daodan lo
rilancia da solo a velocità normale e il test passa. La persona vede che è passato in quella modalità e che
mancano le chiamate dopo la scadenza. Il solo timeout, senza la seconda esecuzione, lascia aperta la causa.

Conserva [esito del processo e copertura dell'osservazione](../../adr/2026-12-22-separate-process-outcomes-from-observation-coverage.md)
separati. Per Rust e CTest [il rilancio di un singolo test](../../adr/2026-12-26-run-a-test-that-timed-out-under-callgrind-once-at-normal-speed.md)
c'è dal 26 dicembre 2026. Vale solo se lo strumento stesso dice che il tempo è scaduto. Il
[caso LLDAP](../../upstream-gaps.md#toolchains-and-build-tools) ne documenta l'esito. Gli altri registratori non
rilanciano nulla: nessuna misura mostra che ne abbiano bisogno.

### Come mantenere il registro

**Esempio.** Esce una patch del framework del negozio. La versione già provata mantiene la sua prova.
La nuova patch resta da verificare se nessuna prova la copre. Se cambia il lettore di Daodan, si
riesaminano anche le vecchie versioni interessate da quel cambiamento.

Segui la [cadenza del registro](../../upstream-gaps.md#maintaining-version-support). La proposta aggiunge
il confronto automatico dei metadati ufficiali con le versioni già esaminate. Produce una lista di
differenze per chi mantiene l'integrazione. Ripetendo il confronto sugli stessi dati la lista resta
identica. Una fonte irraggiungibile lascia visibili l'ultima lettura riuscita e il controllo in sospeso.

Chi mantiene l'integrazione valuta il cambiamento, indica le operazioni interessate e collega le prove
prima di aggiornare lo stato. Conserva la storia per revisione. Il confronto non avvia build, non
aggiorna i pin e non rinnova la data delle prove. Il registro rimane descrittivo. Daodan continua a
[scegliere le versioni](../../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)
secondo il progetto. L'IA può spiegare i fatti raccolti.
