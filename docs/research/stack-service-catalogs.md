# Cataloghi pubblici di servizi e progetti esterni

**Verifica delle fonti:** 12 novembre 2026. **Natura del documento:** ricognizione mirata per il registro dei servizi, non esaustiva. I numeri sono contati alla fonte, salvo dove è scritto il contrario.

**Stato al 9 dicembre 2026:** l'uso proposto è nel prodotto. `registry_build.py` genera `service-registry.json` dal catalogo del fork `acaprino/stack-analyzer-daodan`, dal CNCF Landscape e da Simple Icons; il passo è descritto in [03 · Stack recognition](../architecture/steps/03-recognize-stack.md). Il resto della nota è la ricognizione com'era il 12 novembre.

## In breve

Nessun catalogo dà da solo ciò che serve al registro: nome, tipo, sito, marchio e i segni da cui riconoscere un servizio nel codice. Uno dà i segni, uno i marchi, due allargano la copertura. Insieme superano il migliaio di voci.

## Cataloghi

| Catalogo | Cosa contiene | Quante voci | Licenza | Cosa manca |
| --- | --- | --- | --- | --- |
| [specfy/stack-analyser](https://github.com/specfy/stack-analyser) | Regole che riconoscono una tecnologia dal codice: nome, tipo, pacchetti per ecosistema, prefissi delle variabili di configurazione | 798 regole in `src/rules`, divise per tipo: database 95, hosting 45, CI 33, SaaS 33, cloud 31, AI 30 e altri | MIT | Sito e marchio. La copertura fra ecosistemi è disuguale: la regola di Stripe elenca npm, PHP, Ruby e Go, non Python |
| [Simple Icons](https://github.com/simple-icons/simple-icons) 16.37.0 | Marchi: nome, disegno, colore | 3.470 | CC0-1.0; i marchi restano dei loro titolari | Tipo, sito, segni nel codice |
| [CNCF Landscape](https://github.com/cncf/landscape) | Prodotti e progetti di cloud e infrastruttura: nome, categoria, sito, logo | 2.447 voci in 15 categorie e 80 sottocategorie | Dati CC BY 4.0, repository Apache-2.0 | Segni nel codice |
| [APIs.guru OpenAPI Directory](https://github.com/APIs-guru/openapi-directory) | API pubbliche raggruppate per fornitore | 2.529 API di 677 fornitori | CC0-1.0 per il repository secondo un indice terzo; ogni definizione ha la sua licenza; chiede un link di attribuzione | Tipo, segni nel codice |
| [enthec/webappanalyzer](https://github.com/enthec/webappanalyzer) | Tecnologie con categoria e sito, riconosciute da un sito in esecuzione; continua Wappalyzer | Non contate | GPL-3.0 | Riconosce siti, non codice; la licenza non permette di copiarne i dati in un plugin con altra licenza |

Cercati e non confermati: i cataloghi di integrazioni di Pipedream, Nango e Airbyte.

## Esempio di regola di stack-analyser

```ts
register({
  tech: 'stripe', name: 'Stripe', type: 'payment',
  dotenv: ['STRIPE_'],
  dependencies: [{ type: 'npm', name: 'stripe' }, { type: 'ruby', name: 'stripe' }, { type: 'golang', name: 'github.com/stripe/stripe-go' }],
});
```

## Prova di stack-analyser su un caso reale

Versione 1.27.6 (pubblicata il 18 gennaio 2026, 12 dipendenze), eseguita il 12 novembre 2026 in un container Modal sull'archivio di un progetto privato (1.812 file, tre cartelle): 1,6 secondi, nessun modello. Legge manifest e configurazione, non esegue il progetto.

- **Riconosce 25 tecnologie:** Docker, Firebase, Hugging Face, Resend, React, React Router, Tauri, Tailwind, Vite, Radix UI, shadcn, Zod, Phosphor Icons, Playwright, ESLint, più linguaggi e gestori di pacchetti (Python, TypeScript, JavaScript, Rust, Kotlin, npm, Cargo).
- **Non riconosce**, pur dichiarati nei manifest: Stripe, MongoDB (Motor e PyMongo), FastAPI, Pydantic, Google Gen AI, Secret Manager di Google Cloud, Prometheus, Zustand, il modulo degli acquisti su Google Play. Dal lato Python riconosce 2 pacchetti su 22.
- **Non può vedere** ciò che sta solo nella configurazione fuori dall'archivio: Cloud Run e Pub/Sub.

Conclusione: utile come fonte in più, forte su npm, insufficiente da sola.

## Altre fonti programmatiche valutate

Criterio: una fonte entra se è pubblica, ha una licenza adatta e nel benchmark riconosce qualcosa che le altre non vedono.

| Fonte | Cosa aggiungerebbe | Esito |
| --- | --- | --- |
| Lettori di configurazione scritti da noi: docker-compose, Dockerfile, manifest di Kubernetes, hosting, CI, `catalog-info.yaml` di [Backstage](https://backstage.io/docs/features/software-catalog/descriptor-format) | Il livello infrastruttura e l'architettura che il progetto dichiara già | Da aggiungere: nessuno strumento esterno, nessun modello |
| tech-stack-analyzer, riscrittura in Go di stack-analyser (MIT secondo [pkg.go.dev](https://pkg.go.dev/github.com/petrarca/tech-stack-analyzer)) | Provato su un progetto privato nella versione 0.7.1: 7,5 secondi, 29 tecnologie; in più rispetto a stack-analyser FastAPI, Pydantic e Android; nemmeno lui riconosce Stripe, MongoDB e Google Gen AI | Non adottabile oggi: il 12 novembre 2026 il repository su GitHub risponde 404, resta solo la copia nella cache del proxy di Go |
| [InfraMap](https://github.com/cycloidio/inframap) (MIT) | Il grafo delle risorse da Terraform | Solo per progetti con Terraform; copertura migliore su AWS, manutenzione non chiara. Dopo |
| [cdxgen](https://cyclonedx.github.io/cdxgen) (Apache-2.0), comandi `evinse` e `saasbom` | Servizi esterni ed endpoint chiamati dal codice | Richiede Java 21 e tempi lunghi con il flusso dei dati. Non ora |
| [Syft](https://github.com/anchore/syft) (Apache-2.0) | Inventario dei pacchetti di molti ecosistemi | Daodan legge già i manifest: non aggiunge riconoscimenti. Utile più avanti per la review delle dipendenze |

## Uso proposto

- Base: le regole di stack-analyser, che hanno già tipo e segni. Lo strumento stesso gira come fonte in più nel passo statico: costa pochi secondi e nessun token.
- Marchi: Simple Icons, agganciati per nome.
- Allargamento: le voci del CNCF Landscape per l'infrastruttura.
- Il modello propone solo ciò che manca: sito, tipo dove assente, pacchetti degli ecosistemi non coperti. Resta ciò che la macchina verifica.
- Da rispettare: la nota di licenza MIT e l'attribuzione CC BY 4.0.

## Fonti

- [specfy/stack-analyser](https://github.com/specfy/stack-analyser), README e albero `src/rules` letti il 12 novembre 2026
- [@specfy/stack-analyser su npm](https://www.npmjs.com/package/@specfy/stack-analyser)
- [simple-icons 16.37.0 su jsDelivr](https://cdn.jsdelivr.net/npm/simple-icons@16.37.0/package.json), `data/simple-icons.json`
- [cncf/landscape](https://github.com/cncf/landscape), `landscape.yml`
- [APIs.guru, metriche](https://api.apis.guru/v2/metrics.json) e [README del repository](https://github.com/APIs-guru/openapi-directory/blob/main/README.md)
- [enthec/webappanalyzer](https://github.com/enthec/webappanalyzer)
