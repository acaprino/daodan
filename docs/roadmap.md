# Roadmap di Daodan

[← Indice](README.md#find-a-topic) · [Tecnologie supportate](technology-support.md) · [Interfacce e dispositivi](technology-support.md#interfaces-and-devices) · [Lavoro aperto](technology-support.md#open-work)

**Quali dipendenze Daodan riconosce, esegue e verifica?** La [matrice di copertura](plans/copertura-dipendenze.md)
elenca anche i gestori senza supporto, con lo stato per fase e le prove che mancano.

**Che cosa manca al prodotto minimo, e in che ordine?** Il [piano attivo](plans/prodotto-minimo/README.md)
segue 114 attività: le 63 del prodotto minimo (**tutte e 63 completate**, inclusa la [corsa di misura della candidata D28.6](../benchmarks/minimum-product/README.md#d286--single-candidate-measurement-at-fa44b825f-24-december-2026), il [rilancio mirato `DR-D28` del 25 dicembre](../benchmarks/minimum-product/README.md#dr-d28-targeted-recheck-at-b01b7dc80-25-december-2026) che ha chiuso tutti i rilievi `R-0017`–`R-0023` e il rilascio **D28.5** di [v0.1.0](https://github.com/acaprino/daodan/releases/tag/v0.1.0) con [corsa di release `51794072977`](https://github.com/acaprino/daodan/actions/runs/51794072977) verde e zip Windows verificato all'avvio il 26 dicembre) e le 51 successive (6 completate in W7, 1 parcheggiata in W10 e 44 restanti in W6–W11). Il [registro](plans/prodotto-minimo/ciclo/registro.json)
riporta le prove raccolte, le dipendenze e le decisioni.
Il [collaudo della 0.0.7](../benchmarks/minimum-product/w0.md) chiude W0 per il commit del 21 dicembre e si ripete sulla release del prodotto minimo con il driver automatico della finestra Windows ripristinato in `release.yml` (DR-D30).
I cancelli di W0, W1, W2, W3 ([D07.9](../benchmarks/minimum-product/pilot.md#d079--classification-of-the-21-pilot-targets-and-candidate-run-profile)), W4 e W5 sono tutti **passati** (W2–W4 al giro 121 `b01b7dc80`, W5 al giro 123 dopo la verifica dello zip `v0.1.0`): `5/5` progetti del pilota completati senza timeout (`3/15` suite passate e `1/6` avvio verificato `ready`, `lldap` `170/5` Callgrind (dal 26 dicembre i 5 falliti, tutti timeout dovuti a Callgrind, [passano nel rilancio a velocità normale](../benchmarks/recording-time/README.md#result); il totale registrato resta `170/5`), `paperless-ngx` `3.996` pytest su Python `3.14.6`), `45/45` mappe dei moduli (`319/329` unità, `588/786` legami), `9/10` chiamate dirette, `8/20` osservate, `13/20` unione W4 con `0/20` false certezze, e `2/2` flussi web guidati con controlli negativi.
La [revisione del 24 dicembre](plans/prodotto-minimo/piano.md#15-revisione-del-24-dicembre-2026) descrive la strada che resta, le sette [decisioni](plans/prodotto-minimo/piano.md#2-decisioni-tue) DR-D24–DR-D30 (tutte decise il 24 dicembre) e la corsa unica di candidatura [D28.6](plans/prodotto-minimo/piano.md#59a--d286--misurare-la-candidata-al-rilascio).

**[IA nei nove passi](#ia-nei-nove-passi) · [Esplorazione dinamica](#esplorazione-dinamica).**
In W7 sono chiuse sei attività su dieci. L’IA può già proporre come avviare un’app.
Per farle scegliere cosa fare dentro l’app servono D22.2 e D22.3 in W7 e D22.4 in W9.

Per gli altri filoni lo stato si legge nella tabella qui sotto: ogni riga rimanda alla specifica, al piano e
alla decisione del filone, che non ripetono lo stato. Ciò che è differito o ritirato sta nel
[backlog](backlog.md). La [documentazione tecnica](architecture/README.md) descrive i passi in uso.

Codice, build, test e interfacce del progetto analizzato girano esclusivamente nel
[container di Daodan](overview/safety-model.md#in-the-container). Le superfici che Daodan non esegue ancora
(Android, Windows nativo) sono descritte nel [backlog](backlog.md#4-superfici-differite-ex-ondata-11).

## IA nei nove passi

Stato su `develop` al 27 dicembre 2026. La tabella riguarda un’analisi completa con un profilo configurato.
Senza motore configurato Daodan prosegue con gli strumenti. Il [catalogo tecnico](architecture/services/ai-touchpoints.md#inventory)
descrive ogni chiamata, i dati forniti e i controlli sulla risposta.

La [proposta v0.6 di una sola corsa in avanti](specs/proposed/ia-revisione-cumulativa.md) segue
il principio *grafo completo, contesto essenziale, risposta verificabile*: lascia i passi 1–5 ai soli
strumenti (incluso l’incrocio tra dichiarazioni del 4 e indice del 5), sposta le classificazioni statiche
una volta sola a fine passo 6, proietta sottografi minimi nei passi 6–8 (Tarjan + BFS, slicing a 1 hop,
Budgeted Maximum Coverage e layout a U) e rimanda le misurazioni a valle. Ciò che l’esecuzione del passo 7
chiude lo scrivono gli strumenti: la [misura del 27 dicembre](../benchmarks/run-review/README.md#result)
non ha trovato un caso per riesaminarle dopo. Del [piano](plans/ia-revisione-cumulativa.md) sono già in codice
il turno comune Mukade, il contratto UI per omissione, la protezione sulle esclusioni incoerenti di `runnable`,
le chiavi di riuso su `ui.json` e `flow-rules.json` (con regole del modello disattivate a IA spenta) e la
[linea di zero nel container su 252 dei 254 casi](../benchmarks/step4-baseline/README.md). Il resto è proposto. La
[misura della sintesi al passo 8](../benchmarks/map-synthesis/README.md#result) promuove le schede, boccia la mappa del sistema
e non trova archi dovuti alle regole dei collegamenti. Il confronto con
[due passate](specs/proposed/ia-due-passate.md) misurerà anche gli avvii che si potrebbero recuperare
soltanto con una seconda esecuzione.

**Quando conviene chiedere all’IA?** I passi 1, 2, 3, 5 e 9 restano
[deterministici](adr/2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md).
Per gli altri, il [protocollo di scambio tramite Mukade](architecture/services/ai-task-protocol.md)
descrive chi prepara la domanda, quali prove può chiedere il modello e chi controlla la risposta.
Prima di aggiungere una chiamata, verifichiamo se le prove inviate permettono di correggere un errore noto.
Poi confrontiamo risultati verificati, regressioni, tempi e costi con i soli strumenti.

**Esempio.** Nel negozio Cedar l’IA riconosce il pannello ordini al passo 4 e propone il comando per avviarlo al 7.
Se il pannello si apre solo dopo la scelta di un negozio, l’esploratore può ancora fermarsi lì.
Per dimostrare uno sblocco serve osservare il passaggio alla schermata successiva e il codice che ha eseguito.

| Passo | Cosa fa oggi l’IA | Risultato verificato o prova che manca |
| --- | --- | --- |
| 1 · Elenco dei file | Nessuna chiamata. Gli strumenti delimitano i file da acquisire. | Se un file manca, si verifica il perimetro di acquisizione. |
| 2 · Lettura del codice | Nessuna chiamata. Daodan conserva testo e riferimenti al sorgente. | Le parti illeggibili restano lacune esplicite. |
| 3 · Riconoscimento dello stack | Nessuna chiamata. Gli strumenti riconoscono tecnologie e dichiarazioni. | La revisione IA si fa solo su richiesta. |
| 4 · Moduli e interfacce | Classifica i moduli, valuta quali si possono avviare, dice quale modulo avvia ogni servizio di Compose e cerca interfacce. L’esame dei riferimenti a servizi e la revisione dello stack si fanno solo su richiesta. | [Misure e prove mancanti per le funzioni IA](#come-misurare-il-passo-4). |
| 5 · Collegamento delle chiamate | Nessuna chiamata al modello. Gli indicizzatori risolvono le destinazioni. | Il passo 7 può osservare una chiamata rimasta incerta. |
| 6 · Punti di ingresso | Classifica gli ingressi ambigui e propone regole che Daodan controlla. | Manca il conteggio degli ingressi corretti aggiunti e dei falsi positivi rispetto agli strumenti. |
| 7 · Avvio, test e correzioni | Propone comandi e correzioni dopo un errore in Kiri. La persona sceglie quali eseguire. | [Tre confronti su cinque progetti](../benchmarks/minimum-product/pilot.md#d193-on-23-december-2026) hanno dato zero obiettivi recuperati e zero persi. In 10 visite assistite su 15 è rimasto il piano di base. |
| 7 · Esplorazione dell’app | Nell’analisi ordinaria i gesti seguono uno script. Il modello può scegliere il prossimo gesto solo in prove dedicate. | [D22.2](plans/prodotto-minimo/piano.md#73--d222--confrontare-navigazione-scritta-e-assistita-su-app-reali) deve mostrare quali funzioni in più si raggiungono sulle app reali. |
| 8 · Grafo, mappa e schede | Propone collegamenti, ricostruisce flussi e scrive schede con riferimenti al codice. | [D20.4](../benchmarks/blind-discovery/README.md#decision-rule) misura i collegamenti e le mappe. Il confronto dei riferimenti con sé stessi valida il conteggio. Le quattro mappe IA e la misura della qualità delle schede restano da fare. |
| 9 · Dipendenze | Nessuna chiamata al modello. Si usano le dipendenze documentate e gli avvisi del catalogo. | Le ipotesi dell’IA sullo stack restano separate dai pacchetti verificati. |

### Come misurare il passo 4

Il passo 1 elenca i file. Il [passo 4](architecture/steps/04-find-modules.md) li attribuisce ai moduli
del progetto, tra cui librerie, servizi e applicazioni. Ricostruisce anche i legami dichiarati tra moduli.
Nella [misura della 0.1.0](../benchmarks/minimum-product/README.md#d285--release-010-scorecard-25-december-2026)
su 15 progetti, Daodan ha trovato 319 delle 329 unità attese e ne ha segnalate altre 80 fuori dal
riferimento. Ha attribuito 21.534 file su 21.825 al modulo atteso e ritrovato 588 legami su 786.
Questi dati misurano la struttura. Per isolare il contributo dell’IA servono confronti specifici.

**Esempio.** Cedar contiene un negozio web, un pannello di amministrazione e un’API. Il passo 4 cerca
le due interfacce e propone come avviarle. Se il modello indica solo il negozio, il passo 7 avvia
ed esplora anche il pannello, [come senza modello](adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md). Se il modello risponde senza
indicare alcuna interfaccia valida (`ran`), il passo 7 [segnala `ui_no_targets`](../tests/test_ui_pipeline_and_runner.py)
e mantiene gli avvii previsti.

| Funzione IA | Cosa sappiamo | Prova che manca |
| --- | --- | --- |
| Interfacce (`daodan.ui`) | Nella [misura del 27 dicembre](../benchmarks/step4-value/README.md#result), su 40 progetti e tre ripetizioni, porta le interfacce giuste da 5 a 33, 32 e 33. Ne perde una. | Provare una variante sul solo caso che sbaglia, gli esempi di una libreria chiamati interfacce. Contare per piattaforma. Verificare quanti comandi aprono l’interfaccia attesa al passo 7. Ripetere con i dati del container. |
| Ruolo e avviabilità (`runnable`) | Nella stessa misura la selezione tiene 19, 22 e 21 dei 22 moduli che si avviano e toglie 28, 28 e 30 dei 35 che non si avviano. Il tipo del modulo è giusto nell'87–89% delle risposte con i dati del container ([misura](../benchmarks/step4-value/README.md#in-the-container)), nel 75–79% senza. | Nessuno per il tipo: la richiesta resta com'è. |
| Servizi di Compose (`compose_services`) | Il passo 4 chiede quale modulo avvia ogni servizio, o se è un prodotto di altri, e la mappa lo mostra con una relazione dal modulo al servizio. Il 28 dicembre 2026, su 40 progetti mai visti, il modello Janura è giusto su 172, 171 e 168 servizi di 183, la migliore delle due regole senza modello su 162 ([misura](../benchmarks/service-modules/README.md)). | Provarla in una corsa vera nel container, dove i dati dei servizi vengono da Compose. |
| Tecnologie per modulo (`stack_review`) | Su 254 progetti gli strumenti lasciano fuori 638 tecnologie e nessuna domanda inviata ne nomina una. Nei [dati storici](../benchmarks/stack-review/README.md#which-errors-reach-the-model) 1 errore su 132 era arrivato al modello. Il difetto è nella domanda. Dal 27 dicembre l’analisi non lo chiama, si chiede a mano. | Confrontare le domande di oggi con domande costruite dalle tecnologie mancanti, con le prove dell’incrocio fra pacchetti dichiarati e indice. L’incrocio corregge 6 errori su 18 in un progetto, con un indice parziale: servono indici completi. |
| Riferimenti a servizi (`hosts`) | La risposta arriva solo allo strumento MCP dello stack e alla riga di comando: mappa e App non la mostrano. La richiesta porta sei campi senza codice. Dal 27 dicembre l’analisi non lo chiama, si chiede a mano. | Confrontare tre richieste: i sei campi, la chiamata con le righe che dichiarano i nomi usati, e la stessa con i valori dei file di configurazione. Mostrare la risposta a chi usa Daodan. Vedi il [piano su indirizzi e connessioni](plans/indirizzi-e-connessioni.md). |

**Principio del proprietario, 27 dicembre 2026.** Le integrazioni IA restano. Si misura che cosa dare al modello e come porre la richiesta: ogni prova confronta varianti di contesto e di domanda e sceglie la migliore, mai se tenere o togliere una funzione. L’[elenco degli esperimenti](plans/ia-revisione-cumulativa.md#4-esperimenti-sulla-richiesta-e-chiusura) è nel piano.

**Confronto proposto.** Fissare prima le soglie per ogni funzione e i risultati attesi dai sorgenti.
Sugli stessi progetti e revisioni, usare i soli strumenti, poi una funzione IA alla volta e infine il
profilo completo. Ripetere le prove e riportare per funzione guadagni, perdite, risposte mancanti, tempo,
token e costo. Tenere separati i risultati del passo 4 e le conferme in esecuzione del 7.

## Esplorazione dinamica

**La priorità proposta è D22.2 in W7.** Può procedere indipendentemente da D20.4, che riguarda il passo 8.

| Wave | Stato | Cosa permette di concludere |
| --- | --- | --- |
| W3 · Esecuzione e W4 · Dal gesto all’effetto | Chiuse per il prodotto minimo | Nel [pilota del 24 dicembre](../benchmarks/minimum-product/pilot.md#complete-21-target-table) sono riusciti 3 obiettivi di test su 15 e 1 avvio verificato su 6. Due percorsi web guidati hanno collegato il gesto all’effetto. Resta da dimostrare che l’IA scopra un percorso nuovo. |
| [W7 · Valutazione della guida](plans/prodotto-minimo/piano.md#w7--funzioni-con-il-modello) | D22.1 chiusa, D22.2 in corso, D22.3 da decidere | Confrontare script, pianificatore locale e pianificatore con IA. Registrare dove si blocca il pianificatore, se interpella il modello, quale gesto riesce e quali funzioni si guadagnano o si perdono, con tempi e costi. Decidere per piattaforma. |
| [W9 · Esploratori UI](plans/prodotto-minimo/piano.md#w9--esploratori-ui-completi-e-intake-degli-strumenti) | 0 attività chiuse su 9 | Completare i lettori e portare nel passo 7 la sola guida approvata da D22.3, disattivata per impostazione iniziale (D22.4). |

Il [confronto su tre app](../benchmarks/ui-vision/generalization.md) del 18 dicembre ha registrato **zero interventi
del modello**. Su Healthchecks e CTk Theme Builder i due pianificatori hanno premuto gli stessi controlli.
Su TAP ADQL Sandbox mancava un lettore utilizzabile. In una [prova visiva separata](../benchmarks/ui-vision/window-sequence.md)
su quest’ultima app due clic del modello hanno raggiunto una nuova funzione Python. Manca il confronto alla pari.

La [regola di D22.2](../benchmarks/ui-vision/generalization.md) richiede codice aggiuntivo verificato su almeno due app
rispetto al pianificatore locale, senza perdite di copertura o sicurezza. Per le nuove prove vanno prima verificati
[Kiri su Ubuntu e l’accesso a Janura da GitHub Actions](backlog.md#8-prove-che-aspettano-la-conversione-da-modal).

## Stato generale dei filoni

| Filone | Stato | Riferimento |
| --- | --- | --- |
| Compatibilità delle versioni per operazione | Registro manuale in uso. Fatti l'[inventario](../benchmarks/tool-coverage/version-support.md) (1.209 voci da esaminare su 2.714) e la prima misura: Next.js da 14 a 16. Da fare la consultazione nell'App, gli altri gruppi di tecnologie e il rilevamento automatico delle novità | [Registro](upstream-gaps.md#version-support) · [Decisione](adr/2026-12-26-record-version-support-by-operation.md) · [Specifica](specs/proposed/compatibilita-versioni.md) · [Piano](plans/compatibilita-versioni.md) |
| Inventario, gestori, strumenti di build, osservatori e avvisi di sicurezza | Copertura diversa per fase. Il passo 9 confronta npm, PyPI e crates.io e mostra anche i componenti esclusi dal confronto. Estensione analizzata e pianificata in nove fasi; ogni tecnologia nuova valuta la sua copertura di sicurezza come criterio di completamento ([regola](../AGENTS.md)) | [Stato, lacune e priorità](plans/copertura-dipendenze.md), [analisi del motore SCA](plans/analisi-motore-sca.md) |
| Mappa statica, moduli e stack per modulo | In uso | [Pipeline in nove passi](specs/pipeline-contract.md) |
| IA in una sola corsa in avanti | Proposta (v0.6). Passi 1–5 solo strumenti, classificazioni statiche una sola volta a fine passo 6, sottografi essenziali (Tarjan + BFS, slicing a 1 hop, Budgeted Maximum Coverage, layout a U) ai passi 6–8, fatti dell’esecuzione scritti dagli strumenti, misurazione a valle | [Specifica](specs/proposed/ia-revisione-cumulativa.md) · [Piano](plans/ia-revisione-cumulativa.md) · [Decisione](adr/2026-12-27-call-models-on-complete-evidence-with-minimal-verifiable-context.md) |
| Indicizzatori per linguaggio nel container e passo dinamico sui test (`tests`) | In uso | [Passo 5](architecture/steps/05-link-calls.md) · [Passo 7](architecture/steps/07-run-and-observe.md) |
| Flussi, mappa del sistema e grafo dei moduli dai flussi | In uso. Il passo 8 fornisce al modello i dati della scansione e li aggiorna dopo la verifica delle regole. Resta da misurare l’effetto sui flussi verificati | [Passo 8](architecture/steps/08-assemble-graph.md) · [W7, contesto e prove](plans/prodotto-minimo/piano.md#69--d203--confrontare-la-mappa-generata-con-due-riferimenti-indipendenti) |
| Revisione dei 238 progetti di riferimento dai sorgenti originali | Revisione statica conclusa sui 238 casi, con controllo incrociato, terzo passaggio e verifiche L1–L4. Le schede documentano le lacune residue | [Esiti per progetto](plans/revisione-corpus.md) |
| Guida del progetto e decisioni di review | Proposta. Guida navigabile da grafo, flussi e schede, spiegazione Mxplain per singolo finding e cronologia delle scelte | [Specifica](specs/proposed/guida-e-review.md) · [Piano](plans/guida-e-review.md) |
| Ricetta di avvio: stato di ogni avvio prima dell'esecuzione, confrontato con l'esito | PR 1A, prima misura, PR 1B, stato nell’App, fase 4 (Kubernetes) e file mancanti dall’App fatti. Da confermare la fase 3, Dockerfile e Compose | [Piano](plans/ricetta-avvio.md) · [Specifica](specs/module-preparation-and-start.md#the-start-recipe) |
| Registro dell'esecuzione: albero delle chiamate, frontiere, conto di sistema e corsa HTTP | Proposto | [Passo 7](architecture/steps/07-run-and-observe.md) |
| Esplorazione guidata delle UI nel passo 7 | Sperimentale. Su web e Tk, con un modello simulato, il registratore in Kiri ha collegato tre pressioni alle tre funzioni Python attese. Nell’analisi ordinaria il passo 7 segue uno script. | [Prova in Kiri](../benchmarks/ui-vision/step7.md#results) · [Prove con modelli reali](research/prompt-ui-tools.md#controllo-del-ciclo-mcp) · [Integrazione](plans/esplorazione-ui-guidata-dall-ai.md#dal-benchmark-al-passo-7) |
| Mappa del flusso UI/UX, una lente del grafo globale: schermate osservate come nodi propri, stati come nodi solo se superano la misura di D29.2, azioni come frecce con la loro prova, collegati a codice, servizi e dati | Pianificata in W10, dopo il prodotto minimo. Serve a capire il flusso, non a progettarlo: si guarda soltanto e mostra la foto di ogni schermata. Antidraw e FigCraft sono riferimenti per l'esperienza d'uso. La vista resta nell'App con i componenti di Sigrid | [Modello, D29.1](plans/prodotto-minimo/piano.md#99--d291--definire-il-modello-della-mappa-del-flusso-applicativo) · [Tela e valutazione di Antidraw, D29.3](plans/prodotto-minimo/piano.md#104--d293--aprire-la-mappa-del-flusso-in-una-tela-nellapp) |
| Riconoscimento di interfacce e comandi di build, test e avvio | Il registro associa le tecnologie ai tipi di interfaccia. Il passo 4 raccoglie i comandi dichiarati. Con un profilo IA configurato il modello pianifica i comandi nel passo 7. W3 verifica la base. Nel pilota il piano del modello non ha recuperato né perso obiettivi in tre coppie di corse; W7 decide se resta nel profilo. | [Catalogo UI](reference/stack-catalog.md#interfaces) · [Passo 4](architecture/steps/04-find-modules.md) · [Piano dell'avvio guidato dal modello](plans/avvio-guidato-dal-modello.md) · [Criterio per W3 e W7](plans/prodotto-minimo/piano.md#scoperta-dei-comandi-e-verifica-degli-esiti) · [Strumenti candidati per comandi e CI](plans/strumenti-comandi-e-ci.md) |
| Esecuzione dinamica delle interfacce `web` e `webview` | In uso con Playwright per Chromium ed Electron e con WebKitGTK per Tauri. | [Superfici attive del passo 7](architecture/steps/07-run-and-observe.md#active-surfaces) |
| ZAP come proxy passivo in Kiri nella VM Linux | Nessuna superficie offre ancora la scelta di acquisire: Daodan legge le evidenze salvate. Verificati recupero della VM su casi sintetici, copie dei file previsti, query mascherate in errori e log, file del driver malformati, puntatori delle evidenze, conteggio degli scambi per visita e consegna al solo revisore del gestore. Il percorso isolato è collegato nel launcher per ogni app web, immagine o processo: in Kiri su Modal Flask ed Express, con e senza un servizio, arrivano a copertura completa con le funzioni lato server intatte, il canary non trova nulla e quattro guasti indotti non danno mai un'analisi pulita. Restano aperti la scelta nell'App e in MCP, le autorizzazioni dei servizi, i percorsi sensibili e il testo libero nei rapporti e il confronto sul campione di Z0 | [Specifica](specs/proposed/zap-passive-scan.md), [piano di implementazione](plans/zap-passive-scan.md) |
| Analisi white-hat: attacchi controllati all'app avviata in Kiri | Da fare dopo il prodotto minimo, nella wave W8. Prima di scrivere codice proprio si valutano due strumenti con agenti LLM, Decepticon e ARTEX. La nota propone di provare prima Decepticon. Nessuno dei due è stato provato | [Attività D30.1](plans/prodotto-minimo/piano.md#86--d301--definire-perimetro-e-regole-dingaggio-dellanalisi-white-hat) · [Confronto fra i due](research/review-whitehat-tools.md#confronto) |
| Accessi e credenziali per ogni adattatore | In uso nell'App: la conversazione chiede le variabili che mancano a un avvio e l'utente e la password di un login web, e una cassaforte con password li conserva. Il login è provato su pagine di prova in un browser vero, non ancora su un progetto in Kiri. Proposti, fuori dal piano attivo: prima la via del progetto (sessione dai test Playwright, ambiente della CI) e le lacune degli altri strati, come `secret_not_given` | [Decisione](adr/2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md) · [Specifica](specs/proposed/access-and-credentials.md) |
| Indirizzi e connessioni: dove il codice si collega a un servizio | Proposto. Prerequisito di Kiri verificato il 15 dicembre: due progetti si autenticano leggendo il file autorizzato. Il prossimo lavoro è la misura I0 | [Decisione](adr/2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md) · [Piano](plans/indirizzi-e-connessioni.md) · [Misure](../benchmarks/service-hosts/README.md) |
| Indagine dei percorsi incerti con un LLM | L'estrattore `flows.investigate` è nel codice e `codebase_map_trace` lo restituisce con `uncertain=true`. Nessun benchmark ha misurato che cosa ne fa un LLM | [Specifica](specs/proposed/uncertain-paths.md) |
| Revisione dello stack con l'IA nel passo 4 | Fuori dall’analisi dal 27 dicembre 2026, si chiede con `daodan delegate`. Rientra con la richiesta nuova, quando è misurata: oggi nessuna delle sue domande riguarda le tecnologie che mancano | [Specifica](specs/proposed/stack-review.md) · [Misura](../benchmarks/stack-review/README.md#result) |
| Review per proprietà | Proposta. Si costruisce solo se le cause del benchmark lo chiedono | [Specifica](specs/proposed/review-by-property.md) · [Misura](../benchmarks/review-recall/README.md) |
| Avanzamento dei passi lunghi | Nel codice su tre livelli, sempre il più fine che c'è: il passo lavora o è fermo, quanto ha fatto finora, quanto ha fatto sul totale con la percentuale. Il primo viene dalle misure del container e vale per ogni strumento. Gli altri due vengono dallo strumento, per ora da [quelli che hanno un lettore](specs/proposed/avanzamento-degli-strumenti.md). Visti su Windows il 26 dicembre, in un container vero e nell'App durante l'analisi di sei progetti | [Come va un passo lungo](architecture/services/container-and-egress.md#how-a-long-step-goes) · [Specifica](specs/proposed/avanzamento-degli-strumenti.md) |
| Stream dal vivo dell'esplorazione nell'App | Proposta del 18 dicembre, da approvare. Nessun codice scritto | [Specifica](specs/proposed/stream-live-esplorazione.md) |
| Desktop Linux, Android e Windows nativo | Priorità del proprietario dal 27 dicembre 2026: completare la scoperta e l'avvio delle GUI. Desktop Linux attivo sugli avvii compatibili. Daodan riconosce la finestra anche dei programmi Rust, C e C++, .NET, Go, Gradle e Maven, e di ogni programma che una voce di menu `.desktop` del progetto avvia. In un container vero si sono aperte tutte le 13 finestre di prova. Un progetto C o C++ che chiede Qt o GTK li riceve da Ubuntu: di 48 programmi con una finestra presi a caso dal suo archivio se ne configurano 36, prima 1. Restano fuori quelli che cercano una libreria per nome o una scelta tra più pacchetti. Dove la configurazione passa ma lascia fuori un programma del menu, come la finestra Qt di Transmission, Daodan ne cerca il toolkit. Un programma con una finestra fatto con Meson o CMake ora viene installato prima dell'avvio, dove cerca impostazioni e dati, e i programmi GNOME in Python o JavaScript, che esistono solo da installati, hanno un avvio, provato in Kiri su due programmi. Sui progetti veri la [misura](../benchmarks/window-starts/README.md#real-projects-from-the-source-to-the-window) è fatta: 13 su 17 aprono la loro finestra, da Alacritty a Transmission, e gli altri si fermano per un limite scritto. Go e Cargo nominano prima della build le librerie di sistema che il programma chiede, e Daodan le installa: così Supersonic si apre. Halloy ha le sue librerie, ma la sua build supera i 15 minuti, come Krokiet ([backlog](backlog.md)). DevToys e ILSpy hanno una causa che vale per altri progetti ([backlog](backlog.md)). Il prossimo lavoro è Flutter su Linux, che nel corpus riguarda un progetto. Swing conta ancora come server web: nessun progetto del corpus ne avvia una finestra. Le pressioni sulle finestre che non sono Python vengono dopo: senza un registratore delle chiamate non aggiungono collegamenti alla mappa. I programmi .NET solo per Windows non si avviano: Daodan li nomina, uno per cartella, e dice perché. Se ne riparla a Linux finito, come deciso dal proprietario il 27 dicembre 2026. Android resta differito. | [Finestre](adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md) · [Pacchetti di sistema](adr/2026-12-27-install-the-ubuntu-packages-the-configure-of-a-c-or-cpp-project-lacks.md) · [Installazione prima dell'avvio](adr/2026-12-27-install-a-program-with-a-window-before-it-starts.md) · [Librerie di una build](adr/2026-12-27-ask-go-and-cargo-which-system-libraries-a-program-with-a-window-is-compiled-with.md) · [Lettori desktop](architecture/services/desktop-windows.md#readers) · [Piattaforme future](plans/esplorazione-ui-guidata-dall-ai.md#il-ponte-su-ogni-piattaforma) · [Superfici differite](backlog.md#4-superfici-differite-ex-ondata-11) |
| Mappa del sistema a fine di ogni analisi, con il giro del modello sui resti | In uso: l'App, a fine passaggio, trova i legami e chiede la mappa al modello (`app._follow`); il plugin manda `system-mapper` a fine analisi | [Dove entra un modello](architecture/services/ai-touchpoints.md) |
