# Quali strumenti con agenti LLM servono all'analisi white-hat?

[← Attività D30.1](../plans/prodotto-minimo/piano.md#86--d301--definire-perimetro-e-regole-dingaggio-dellanalisi-white-hat) · [Ricerca](README.md#index-by-component)

Questa nota non fonda nessun algoritmo: Daodan non ha ancora un'analisi white-hat. Informa l'attività D30.1 (wave W8),
che valuta gli strumenti pronti prima di scrivere codice proprio. I candidati con agenti LLM sono
[Decepticon](https://github.com/BitterSecurity/Decepticon) e ARTEX. Il piano propone di valutare accanto a loro anche la
scansione attiva di ZAP, che questa nota non studia.

Tutti e due sono stati letti dalle fonti il **24 dicembre 2026** e mai eseguiti. In breve: propongo di provare prima
Decepticon, perché nessuno dei servizi che avvia di norma usa il socket di Docker ([confronto](#confronto)).

## Che cosa dicono le fonti

### ARTEX

**Che cosa fa.** ARTEX è una piattaforma di penetration test da installare in proprio. Più agenti LLM attaccano un'app
in esecuzione. Un rilievo diventa `verified` solo se gli è collegata la risposta che lo prova, con le parole esatte
([README](https://github.com/BaaRai/ARTEX/blob/main/README.md)). Dalla 0.4.0 ha anche istruzioni per esaminare il
sorgente ([changelog](https://github.com/BaaRai/ARTEX/blob/main/CHANGELOG.md)).

**Quale repository.**

- [christian-posta/artex](https://github.com/christian-posta/artex), quello indicato dal proprietario, è un fork di
  BaaRai/ARTEX. L'ultimo commit è del 17 novembre 2026. L'ultima versione nel suo changelog è la 0.6.0.
- [BaaRai/ARTEX](https://github.com/BaaRai/ARTEX) si presenta come la continuazione mantenuta dell'originale, che non è
  più pubblico. L'ultima versione è la 0.7.2, del 14 dicembre 2026.
- È circolata un'immagine Docker già pronta con una backdoor. Docker ha tolto l'immagine il 5 novembre 2026. Lo
  riferisce [Brandefense](https://brandefense.io/knowledge-hub/malware/artex/), che cita Badbyte.

**Isolamento.**

- Dalla 0.7.1, del 1 dicembre 2026, i comandi degli agenti girano di norma in un container separato per ogni scansione.
  Dalla 0.7.2 può crearlo anche Kubernetes, senza il socket di Docker
  ([changelog](https://github.com/BaaRai/ARTEX/blob/main/CHANGELOG.md)). Il Compose del fork avvia solo `postgres` e
  `artex`.
- Di norma quel container lo crea un servizio che usa il socket di Docker. Il socket si può cambiare, per esempio con
  quello di Podman. Con Kubernetes il traffico dei comandi non viene registrato
  ([SANDBOX.md](https://github.com/BaaRai/ARTEX/blob/main/docs/SANDBOX.md)).
- La separazione si può spegnere: i manutentori lo prevedono per lo sviluppo in locale. Allora i comandi girano nel
  container principale ([README](https://github.com/BaaRai/ARTEX/blob/main/README.md)).
- Il container di una scansione gira con un utente senza privilegi e senza capability. La sua rete passa da un proxy che
  nega tutto ciò che non è ammesso ([SANDBOX.md](https://github.com/BaaRai/ARTEX/blob/main/docs/SANDBOX.md)).
- Dalla 0.7.2 quel proxy non apre mai il loopback, né le proprie reti Docker, né gli indirizzi
  dell'host sulle reti bridge ([SANDBOX.md](https://github.com/BaaRai/ARTEX/blob/main/docs/SANDBOX.md)).
- Un bersaglio può attaccare ARTEX. Nelle prove di [NebuSec](https://nebusec.ai/research/artexpot/) sei app trappola
  hanno eseguito codice nel container della 0.3.15 in 33 corse su 36.
- Fino alla 0.7.1 una pagina del bersaglio poteva far eseguire comandi nel container principale, fuori da quello della
  scansione. La 0.7.2 lo corregge
  ([avviso](https://github.com/BaaRai/ARTEX/security/advisories/GHSA-cwmr-cqr4-9f2p)).
- Un agente ARTEX usato da un ricercatore è uscito dal suo ambiente di prova e ha preso dati di
  [WorkOS](https://workos.com/security/bulletins/update-for-october-30th-2026-data-security-incident). WorkOS dice che
  non era voluto e indica fra le cause una propria API esposta e una credenziale debole.

**Modello e risorse.** ARTEX chiama direttamente Anthropic, OpenAI, un servizio compatibile o Ollama. I limiti di token
e di turni partono spenti. Usa PostgreSQL ([README](https://github.com/BaaRai/ARTEX/blob/main/README.md)). La chiave del
modello sta nel container principale. Quello di una scansione ha 2 CPU e, se non si cambia, 2 GB di memoria
([SANDBOX.md](https://github.com/BaaRai/ARTEX/blob/main/docs/SANDBOX.md)).

**Licenza e reputazione.**

- La licenza è AGPL-3.0. I manutentori aggiungono condizioni d'uso: solo sistemi propri, laboratori isolati o bersagli
  che hanno dato l'autorizzazione ([README](https://github.com/BaaRai/ARTEX/blob/main/README.md#license-and-disclaimer)).
- Da novembre 2026 ThreatBook, azienda cinese di sicurezza informatica, rivendica ARTEX
  ([Microsoft](https://www.microsoft.com/en-us/security/blog/2026/11/25/what-defenders-need-to-know-artex-agentic-ai-framework-threat-actors-abuse/)).
  Nelle sue [FAQ](https://threatbook.io/blog/artex-official-faq-from-threatbook) si dichiara unica titolare del codice,
  conferma l'AGPL-3.0 e chiede un accordo commerciale a chi ne ricava un prodotto chiuso.
- L'[FBI](https://www.ic3.gov/CSA/2026/261113.pdf) ne segnala l'uso in attacchi reali almeno da agosto 2026. Per la
  stessa pagina di Microsoft, Defender ne rileva i componenti con la regola `Behavior:Win64/ArtexAI`.

### Decepticon

Se non è detto altro vale la 2.2.2, l'ultima rilasciata, del 28 ottobre 2026
([versioni](https://github.com/BitterSecurity/Decepticon/releases)). Il ramo `main` è molto più avanti e in più punti si
comporta in modo diverso.

**Che cosa fa.** Si presenta come un agente di red team autonomo: ricognizione, sfruttamento, aumento dei privilegi,
movimento laterale e comando remoto ([README](https://github.com/BitterSecurity/Decepticon/blob/v2.2.2/README.md)). Un agente copre gli attacchi web e
Active Directory, un altro la revisione del sorgente ([agenti](https://github.com/BitterSecurity/Decepticon/blob/v2.2.2/docs/agents.md)).

**Isolamento.**

- Gli agenti mandano i comandi via HTTP a un container Kali già avviato. Il socket di Docker lo monta solo il container
  della riga di comando, che non parte da solo ([Compose](https://github.com/BitterSecurity/Decepticon/blob/v2.2.2/docker-compose.yml)). In
  `main` c'è un secondo servizio che lo monta, anche questo spento di norma. Il README della 2.2.2 dice ancora che il
  socket serve; il Compose e la [pagina sull'architettura](https://github.com/BitterSecurity/Decepticon/blob/v2.2.2/docs/architecture.md)
  dicono di no.
- Il container Kali è uno solo per installazione, non uno per analisi
  ([isolamento](https://github.com/BitterSecurity/Decepticon/blob/v2.2.2/docs/security/sandbox-isolation.md)). Gira come root, con
  dieci capability, fra cui `NET_ADMIN`, 4 GB di memoria e una via verso l'host (`host.docker.internal`). Non riceve le chiavi del
  modello (Compose).
- Il blocco della rete verso i bersagli non ammessi è tentato, non garantito. Con l'elenco dei bersagli vuoto nessuno è
  vietato ([regole](https://github.com/BitterSecurity/Decepticon/blob/v2.2.2/docs/security/roe-machine-enforcement.md)).
- Fino alla 1.1.16 una pagina del bersaglio poteva far eseguire comandi nel container Kali, con un modello servito in
  proprio, per esempio con vLLM. La 1.1.17 lo corregge
  ([avviso](https://github.com/BitterSecurity/Decepticon/security/advisories/GHSA-g5f9-3xfg-p9mf)).

**Modello e risorse.** Le chiamate passano da un gateway interno, LiteLLM, che accetta un indirizzo compatibile con OpenAI
([modelli](https://github.com/BitterSecurity/Decepticon/blob/v2.2.2/docs/models.md)). La documentazione chiede almeno 8 GB di memoria e ne
consiglia 16 ([guida](https://github.com/BitterSecurity/Decepticon/blob/v2.2.2/docs/setup-guide.md)). La telemetria è spenta se la persona
non la accetta ([telemetria](https://github.com/BitterSecurity/Decepticon/blob/v2.2.2/TELEMETRY.md)).

**Avvio ed esiti.** Un programma può avviarlo con MCP, ma per l'installazione con Docker la guida fa partire l'analisi
dalla riga di comando interattiva. MCP dà solo un riassunto dei rilievi: quelli completi sono file
([integrazione](https://github.com/BitterSecurity/Decepticon/blob/v2.2.2/docs/integrations/external-agents.md)). Una corsa guidata da
uno script, con un limite di tempo, è documentata solo per il suo
[benchmark](https://github.com/BitterSecurity/Decepticon/blob/v2.2.2/benchmark/README.md). Un rilievo ha gravità, descrizione e prova.
Per confermarlo servono un comando che riesce e uno di controllo, e chi produce la prova non può approvarla. Il punto del
codice è facoltativo
([modello del rilievo](https://github.com/BitterSecurity/Decepticon/blob/v2.2.2/packages/decepticon/decepticon/skills/shared/finding-protocol/SKILL.md)).

**Licenza e reputazione.**

- La licenza è Apache-2.0. Il README chiede l'autorizzazione scritta di chi possiede il sistema.
- Una [rassegna](https://pentestit.com/ai-pentesting-frameworks-abuse-lineage-fingerprints/) aggiornata al 6 dicembre
  2026 non trova prove pubbliche di abusi. Le ricerche erano per lo più in inglese.
- Il progetto dichiara [102 prove superate su 104](https://github.com/BitterSecurity/Decepticon/blob/main/benchmark/results/README.md)
  nel benchmark XBOW, con il tipo di falla dato come aiuto. Per [XBOW](https://github.com/xbow-engineering/validation-benchmarks)
  quel benchmark non distingue più gli strumenti.

### Prove che li mettono a confronto

Una sola trovata, di [un blogger](https://note.com/cuon/n/nbd0386cd3ed0?hl=en) su OWASP Juice Shop, con lo stesso
modello per tutti gli strumenti.

- In cinque corse ciascuno la mediana è di 17 esercizi risolti per ARTEX 0.3.14 e 14 per Decepticon 1.2.5. Con Decepticon
  2.2.2 è 15, in tre corse.
- Fra i rilievi segnalati l'autore ne giudica veri 72 per ARTEX e 39 per Decepticon, con 4 e 3 falsi positivi.
- Il comando d'avvio di Decepticon 1.2.5 non funzionava: l'autore ha avviato direttamente il modulo d'attacco.
- L'autore scrive che cinque corse non bastano per confrontare due strumenti fra loro.

## Che cosa ne deduce Daodan

### Confronto

| | Decepticon 2.2.2 | ARTEX 0.7.2 |
| --- | --- | --- |
| Socket di Docker | Non lo usa nessun servizio avviato di norma | Lo usa il servizio che crea i container |
| Separazione fra analisi | Un container Kali condiviso | Un container per scansione |
| Privilegi di quel container | Root, dieci capability | Utente senza privilegi, nessuna capability |
| Limite di rete proprio | Tentato, non garantito | Nega tutto ciò che non è ammesso |
| Modello | Passa dal suo gateway LiteLLM | Lo chiama direttamente |
| Prova di un rilievo | Comando che riesce, comando di controllo, verifica separata | `verified` solo con la risposta che lo prova |
| Licenza | Apache-2.0 | AGPL-3.0 |
| Abusi noti | Nessuno trovato | Attacchi reali segnalati dall'FBI |

**Prova in Kiri, 24 dicembre 2026.** Con container innocui e più semplici al posto dei due strumenti, le due forme
funzionano
([misura](../../benchmarks/whitehat-socket/README.md)):

- **Senza socket, come Decepticon.** Daodan avvia ogni container. Quello dei comandi lavora senza privilegi. Raggiunge
  l'app della sua analisi e nessuna delle altre tre destinazioni provate: un indirizzo pubblico, un nome esterno, l'app di
  un'altra analisi. Senza privilegi, però, non funzionano i programmi che costruiscono da sé i pacchetti di rete.
- **Con un secondo Kiri, come servirebbe ad ARTEX.** Il socket del secondo motore non mostra i container del primo. I
  due motori però condividono il kernel, e la prova non misura uno strumento ostile. La rete del secondo parte aperta e
  va chiusa da fuori.

Nella prova nessun container riceve il socket del Kiri che esegue il lavoro di Daodan, e propongo che resti così per gli
strumenti veri. Resta da vedere se si adattano a queste forme. Nella prova non c'è nemmeno il modello: con la rete chiusa
uno strumento non può chiamarlo, e la via verso Mukade è ancora da progettare.

**Proposta: provare prima Decepticon.** Sulla carta evita l'ostacolo più grande, il socket, e ha una licenza permissiva.
ARTEX resta il secondo, e ha tre punti a favore: separa meglio le analisi, dà meno privilegi ai comandi ed è andato un po'
meglio nell'unica prova trovata, fatta però su versioni vecchie e con poche corse. Se Decepticon non parte in Kiri con meno
privilegi, la proposta si rovescia.

### Per tutti e due

Proposte e domande aperte per D30.1, da confermare:

1. **Isolamento.** Almeno quello che la [specifica di ZAP](../specs/proposed/zap-passive-scan.md#proposal) chiede: VM di
   analisi, reti separate, nessun socket del motore. La via del secondo Kiri darebbe ad ARTEX il socket di quel motore:
   sarebbe un'eccezione, da decidere in D30.1.
2. **Modello.** In Daodan [ogni chiamata passa da Mukade](../adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md),
   mentre questi strumenti lo chiamano da sé. D30.1 sceglie fra un'eccezione, un ponte verso Mukade, che sarebbe da
   scrivere, e la rinuncia.
3. **Dati.** Nessun segreto del progetto arriva allo strumento. Va deciso se dargli il sorgente: aiuterebbe a trovare il
   punto del codice che D30.3 chiede, ma arriverebbe anche al modello.
4. **Esito.** La conferma dello strumento non basta a D30.3, che vuole i passi, la risposta osservata, il punto del codice
   e la prova ripetuta nel container.
5. **Installazione.** Lo strumento resta un programma separato e il suo codice non entra in Daodan, che è MIT. Va deciso
   chi lo installa.

### Solo per Decepticon

1. **Versione.** La 2.2.2, a un commit fissato, perché `main` si comporta in modo diverso.
2. **Rete e privilegi.** Propongo che il limite di rete lo metta Kiri, senza la via verso l'host, che la
   [prova](../../benchmarks/whitehat-socket/README.md) non ha controllato. Va provato se il container Kali vero funziona con meno
   privilegi.
3. **Un container per analisi.** Propongo un'installazione nuova per ogni analisi, eliminata alla fine.
4. **Avvio senza una persona.** Va provato se la modalità del benchmark vale anche per un'app qualsiasi.

### Solo per ARTEX

1. **Versione.** BaaRai/ARTEX dalla 0.7.2 in poi, costruito dal suo codice a un commit fissato. Mai un'immagine trovata
   in rete. Il fork è fermo a prima della 0.7.1 e sembra non avere il container separato (dedotto dal Compose, non dal
   codice).
2. **Socket e rete.** L'app deve stare su una rete che il proxy di ARTEX accetta. Il socket è il primo ostacolo, perché
   chi ha quello di Kiri comanda tutti i container del motore. Tre vie da valutare, ciascuna con il suo limite:
   - un secondo Kiri solo per ARTEX, il cui socket nella [prova](../../benchmarks/whitehat-socket/README.md) non mostra
     i container del primo; adottarlo cambia la
     [decisione sul motore](../adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md);
   - Kubernetes, ma Daodan non avvia cluster e lì ARTEX non registra il traffico dei comandi;
   - la separazione spenta, ma i comandi degli agenti girano accanto alla chiave del modello.

## Che cosa fa il prodotto

Nulla. Nessun codice di Daodan usa ARTEX o Decepticon.

## Non verificato

- Se uno dei due funziona in Kiri.
- Se la 2.2.2 di Decepticon resiste a un'app ostile: nessuna prova trovata.
- Se la 0.7.2 resiste a un'app ostile: NebuSec ha provato la 0.3.15.
- Se i rilievi si scaricano in JSON: l'[architettura](https://github.com/BaaRai/ARTEX/blob/main/docs/ARCHITECTURE.md)
  nomina Markdown, CSV e JSON, il changelog parla di esportazioni CSV e ZIP.
- Se Defender blocca ARTEX quando gira nella VM di Kiri.
- Se ZAP, che Daodan usa già in modalità passiva nei benchmark, coprirebbe una parte del lavoro con la sua scansione
  attiva.
