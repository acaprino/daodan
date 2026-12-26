# Piano per la compatibilità delle versioni

[Specifica](../specs/proposed/compatibilita-versioni.md) · [Stato del filone](../roadmap.md#stato-generale-dei-filoni) · [Registro](../upstream-gaps.md#version-support) · [Misura iniziale](../../benchmarks/tool-coverage/version-support.md)

**Esempio.** Il negozio vuole sapere se Daodan trova le sue pagine con Next.js 14. Il primo
risultato utile è una riga che dice come è stata provata quella versione, quali pagine sono state
trovate e che cosa manca. La stessa prova deve accorgersi se un aggiornamento perde una pagina.

| Incremento | Dipende da | Risultato da consegnare |
| --- | --- | --- |
| 1. Inventario | Registri e prove esistenti | Perimetro riproducibile, operazioni e lacune del primo gruppo |
| 2. Next.js | 1 per lo stack web | Confronto tra versioni, router e sorgenti delle rotte |
| 3. Consultazione | 2 | Risposta motivata per modulo nell'App, anche senza IA |
| 4. Estensione | Metodo misurato in 2 | Registro esteso per gruppi, anche prima dell'App |
| 5. Manutenzione automatica | 1 e prove di 2 | Elenco delle novità da valutare senza ripetere tutte le prove |

## 1. Inventario e lacune

- [x] Contare le categorie esplicite a [`c4cf550d3`](../../benchmarks/tool-coverage/version-support.md#result).
  I 639 ID comprendono 213 framework, 226 librerie e 200 strumenti. Dei 439 framework e librerie,
  10 hanno un lettore dedicato e 429 hanno copertura parziale nel catalogo.
- [ ] Riconciliare gli ID con [le fonti registrate](../../benchmarks/tool-coverage/catalog.py),
  la [preparazione](../../daodan/core/preparation/__init__.py), le [schede di build](../reference/build-tools/README.md),
  gli [strumenti interni](../reference/languages.md#tools), gli osservatori e i programmi di avvio.
  Esaminare anche SDK e client tra i servizi e le voci prive di categoria. Contare a parte le
  integrazioni aggiuntive, ricondurre gli alias allo stesso componente e motivare le esclusioni.
- [ ] Per ogni ID indicare le operazioni applicabili, la fonte della versione e la prova esistente
  o mancante. Per una libreria riconosciuta solo nell'inventario verificare identità e versione,
  lasciando esplicita l'assenza di prove di esecuzione. Riusare il registro e i dati dei benchmark.
- [ ] Per ogni operazione del primo gruppo fissare prima delle prove i risultati attesi e i negativi.
  Annotare versione minima dichiarata dal produttore, patch sui due lati di ogni cambio di comportamento,
  versioni dei progetti e ultima stabile alla data della misura. Registrare i numeri esatti e la fonte.

**Criterio di uscita.** Ogni voce del gruppo ha una destinazione motivata. Ogni caso da misurare
identifica la combinazione, l'operazione, il responsabile dell'integrazione e il criterio di riuscita.
Un caso singolo basta per indagare una regola generale.

## 2. Prima misura con Next.js

Ripartire dal [risultato W2](../../benchmarks/minimum-product/results/native-entries.jsonl) sul commit
`bdd081320` di Next Subscriptions. Usare [le rotte di riferimento](../../examples/next-subscriptions/graph.json)
per valutare i risultati. La misura osservata resta **0/3** per quel tentativo. La matrice seguente
definisce prove da fare.

| Caso | Che cosa dimostrare |
| --- | --- |
| `14.2.3` del progetto e [fixture `14.2.15`](../../tests/fixtures/benchmarks/project-model/fixtures/js-nextjs/package.json) | Registrare la versione effettiva. Provare una fonte del compilatore in assenza di `typegen` su due progetti diversi. |
| `15.4.10` e `15.5.0` | Ripetere lo stesso caso sulle [due interfacce](../upstream-gaps.md#nextjs). Misurare separatamente disponibilità del comando, produzione del file e lettura dei percorsi. |
| `16.4.6` | Conservare i [casi App Router e Pages Router](../../tests/test_codebase_map_premap_nextjs.py) e confrontarli con l'esecuzione vera. Tenere distinte pagine, API e layout. |
| Ultima stabile e patch ai confini | Risolvere le versioni alla data della prova e aggiungere i casi mancanti. La soglia `16.5.0` per i processi di build appartiene a [un'altra operazione](../upstream-gaps.md#nextjs). |

- [ ] Salvare per ogni caso la versione di Node.js, del gestore, di Next.js e del compilatore se
  rilevante, la cartella, il router, il comando, il risultato e la revisione di Daodan. Conservare
  gli artefatti minimi riproducibili, privi di segreti.
- [ ] Valutare prima l'interfaccia ufficiale. Per le versioni prive del comando esaminare in Kiri
  gli artefatti prodotti da una build riuscita dello stesso modulo alla stessa revisione. Verificare che cosa
  attestano `pages-manifest.json` e `app-paths-manifest.json` per ciascun router, anche con
  `distDir` personalizzata. Documentare la provenienza e la stabilità del formato prima di adottarlo.
- [ ] Misurare a parte percorso pubblico, file sorgente e funzione associata. Un percorso verso
  un file compilato da solo non prova il legame al sorgente. Verificare percorsi dinamici, gruppi
  di rotte e due moduli con versioni diverse. Segnalare i dati mancanti senza dedurli dai nomi dei file.
- [ ] Provare build fallita, file assente, troncato o di una corsa precedente, percorso ambiguo e
  modulo vicino sano. Scartare i dati inattendibili, mantenere le altre fonti e spiegare la lacuna.
- [ ] Confrontare prima e dopo sugli stessi riferimenti. Aggiornare [il passo 6](../architecture/steps/06-find-entry-points.md#route-sources)
  e il registro con le sole operazioni dimostrate, compresi gli insuccessi.

**Criterio per chiudere la lacuna.** Su Next Subscriptions trovare `/`, `/account` e `/signin`
una volta ciascuna con prova del percorso. Valutare separatamente i collegamenti ai sorgenti.
Sul [negozio di controllo](../../tests/fixtures/benchmarks/system-map/real-paths/next-shop/package.json)
conservare tre pagine e una rotta API, senza contare il layout. Nessun falso percorso sui negativi.
Se si recupera solo una parte, conservare la misura e la lacuna residua. Un successo non estende
il risultato a tutta la serie 14.

## 3. Consultazione per modulo

- [ ] Partire dai risultati strutturati conservati con le prove. Se servono dati aggiuntivi,
  aggiungerli al passo che li produce. Definire un'unica fonte per ogni fatto riusato dall'App
  e dal registro, evitando di interpretare il Markdown o mantenere due elenchi indipendenti.
- [ ] Applicare i [cinque stati](../specs/proposed/compatibilita-versioni.md#come-decidere-lo-stato)
  nel nucleo con [il confronto comune](../../daodan/core/versions.py). Provare confini inclusi ed
  esclusi, eccezione di patch, prerelease, schema ignoto, prove discordanti e lockfile diverso dal binario.
- [ ] Presentare versione, provenienza, limite e prova nella vista del modulo con i componenti di
  Sigrid. Provare due cartelle con coppie Node.js e pnpm diverse, una coppia mai provata e una
  scansione salvata prima che esistesse il dato.

| Caso di accettazione basato sulle [prove Next.js](../upstream-gaps.md#nextjs) | Stato atteso per la sola operazione indicata |
| --- | --- |
| Leggere i percorsi App Router dal validatore salvato di `16.4.6` ed escludere il layout | Supportato |
| Ricavare file e percorsi dai due blocchi Pages Router di `16.4.6` che riportano solo i file | Parziale |
| Usare il comando `next typegen` della CLI stabile `14.2.3` | Non supportato |
| Confermare la scoperta delle pagine su `15.5.0` conoscendo solo la presenza del comando | Non verificato |
| Simulare una modifica al lettore che invalida la prova App Router senza averla ancora ripetuta | Da riverificare |

**Criterio di uscita.** I cinque casi danno il risultato atteso anche senza rete e senza IA.
Una prova di un altro modulo o di un'altra operazione non promuove una combinazione ignota.
Aprire una scansione precedente conserva esiti e contesto storici.

## 4. Estensione per gruppi

| Ordine | Tecnologie iniziali | Distinzioni da provare |
| --- | --- | --- |
| 1 | Node.js, npm, pnpm, Yarn, Bun, TypeScript, Next.js | Runtime e gestore per cartella, lockfile, compilatore e router |
| 2 | Python, pip, uv, Poetry, pytest | Interprete, strumento realmente invocato, wheel disponibile, raccolta ed esecuzione dei test |
| 3 | Rust, Cargo, Go, .NET | Lettore dei metadati, toolchain effettiva, SDK e runtime, esito con e senza osservatore |
| 4 | Java, JDK, Gradle, Maven, Kotlin | JDK del processo, target di compilazione, wrapper e plugin |
| 5 | C, C++, CMake, Meson, Bazel | Compilatore, generatore, sistema, architettura e revisioni dei pacchetti nativi |
| 6 | Altri framework, librerie, servizi con SDK e strumenti censiti | Prima i lettori dedicati rimasti, poi rilevamento, integrazioni interne e voci senza prova |

Per ogni gruppo, ripetere la selezione del punto 1. Misurare solo le combinazioni che una
dipendenza, una regola ufficiale o un caso osservato rendono rilevanti. Segnare le altre come
non verificate. Chi estende una tecnologia esamina anche [la copertura degli avvisi](copertura-dipendenze.md).

**Criterio di uscita per gruppo.** Ogni ID è esaminato o escluso con un motivo. Riportare gli ID
esaminati sul totale del gruppo e, separatamente, le combinazioni per stato sul totale dei casi pianificati.
Ogni esito favorevole rimanda alla prova e ai limiti applicabili. Per ogni lacuna o regressione aperta
indicare la prossima misura e chi la segue.

## 5. Manutenzione automatica

- [ ] Applicare fin da subito la [revisione manuale](../upstream-gaps.md#maintaining-version-support).
  Per ogni variazione conservare data, fonte ufficiale, operazioni coinvolte, decisione e prova da ripetere.
- [ ] Provare prima su Next.js e Node.js il confronto periodico dei soli metadati ufficiali.
  Distinguere pubblicazione, ritiro, prerelease e cambio di requisito. Individuare separatamente le
  modifiche locali a lettori, opzioni, immagini e versioni incluse in Daodan.
- [ ] Simulare una fonte indisponibile, un nuovo rilascio, due letture uguali e una regressione
  circoscritta. Presentare al responsabile solo le differenze da valutare e le verifiche in sospeso.
  Estendere il confronto alle altre fonti dopo aver misurato falsi allarmi e novità perse.

**Criterio di uscita.** Ogni variazione prevista compare una volta, nessuna va persa e un errore
di rete lascia intatto lo storico. Il confronto non modifica versioni o stati di supporto e non avvia
prove reali. Il responsabile aggiorna il registro dopo aver valutato la prova.

## Dove eseguire le prove

Seguire il [playbook di analisi](../architecture/analysis-playbook.md) e quello [degli strumenti](../reference/tool-playbook.md).
Le prove vere partono a mano su [GitHub Actions](../development.md#real-proofs) su richiesta del
proprietario per quella prova. Il progetto e le sue configurazioni eseguibili girano solo in Kiri,
con la normale politica di rete. Una prova bloccata conserva la causa. Si ripete il solo caso interessato.
