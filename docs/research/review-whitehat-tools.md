# Quali strumenti con agenti LLM servono all'analisi white-hat?

[← Attività D30.1](../plans/prodotto-minimo/piano.md#86--d301--definire-perimetro-e-regole-dingaggio-dellanalisi-white-hat) · [Ricerca](README.md#index-by-component)

Questa nota non fonda nessun algoritmo: Daodan non ha ancora un'analisi white-hat. Informa l'attività D30.1 (wave W8),
che valuta gli strumenti pronti prima di scrivere codice proprio. I candidati sono
[Decepticon](https://github.com/BitterSecurity/Decepticon) e ARTEX.

Qui c'è solo ARTEX, letto dalle fonti il **24 dicembre 2026** e mai eseguito. Di Decepticon è stata letta solo la
pagina del progetto: prima di scegliere va studiato allo stesso modo.

## Che cosa dicono le fonti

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
- Dalla 0.7.2 il proxy di rete della scansione non apre mai il loopback, né le proprie reti Docker, né gli indirizzi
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

## Che cosa ne deduce Daodan

Proposte e domande aperte per D30.1, da confermare:

1. **Versione.** BaaRai/ARTEX dalla 0.7.2 in poi, costruito dal suo codice a un commit fissato. Mai un'immagine trovata
   in rete. Il fork è fermo a prima della 0.7.1 e sembra non avere il container separato (dedotto dal Compose, non dal
   codice).
2. **Isolamento.** Almeno quello che la [specifica di ZAP](../specs/proposed/zap-passive-scan.md#proposal) chiede: VM di
   analisi, reti separate, nessun socket del motore. L'app deve stare su una rete che il proxy di ARTEX accetta. Il
   socket è il primo ostacolo, perché chi ha quello di Kiri comanda tutti i container del motore. Tre vie da valutare,
   ciascuna con il suo limite:
   - un motore separato solo per ARTEX, ma oggi Daodan ammette
     [solo il suo Kiri](../adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md);
   - Kubernetes, ma Daodan non avvia cluster e lì ARTEX non registra il traffico dei comandi;
   - la separazione spenta, ma i comandi degli agenti girano accanto alla chiave del modello.
3. **Segreti.** Nessun segreto del progetto arriva ad ARTEX.
4. **Modello.** In Daodan [ogni chiamata passa da Mukade](../adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md),
   ARTEX invece chiama il modello da sé. D30.1 sceglie fra un'eccezione, un ponte verso Mukade e la rinuncia.
5. **Sorgente del progetto.** Da decidere se darlo ad ARTEX. Aiuterebbe a trovare il punto del codice che D30.3 chiede,
   ma arriverebbe anche al modello che ARTEX usa.
6. **Licenza.** Daodan è MIT. ARTEX resta un programma separato e il suo codice non entra in Daodan. Va deciso chi lo
   installa.
7. **Esito.** `verified` non basta a D30.3, che vuole i passi, la risposta osservata e la prova ripetuta nel container.

## Che cosa fa il prodotto

Nulla. Nessun codice di Daodan usa ARTEX o Decepticon.

## Non verificato

- Se ARTEX funziona in Kiri.
- Se la 0.7.2 resiste a un'app ostile: NebuSec ha provato la 0.3.15.
- Se i rilievi si scaricano in JSON: l'[architettura](https://github.com/BaaRai/ARTEX/blob/main/docs/ARCHITECTURE.md)
  nomina Markdown, CSV e JSON, il changelog parla di esportazioni CSV e ZIP.
- Se Defender blocca ARTEX quando gira nella VM di Kiri.
- Se ZAP, che Daodan usa già in modalità passiva nei benchmark, coprirebbe una parte del lavoro con la sua scansione
  attiva.
