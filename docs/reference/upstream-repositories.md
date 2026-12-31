# Cosa riusiamo in Daodan

[← Indice](../README.md#tools-and-catalogs) · [Confronto fra prodotti](../comparison.md) · [Registro delle tecnologie](service-registry.md)

`using` usiamo lo strumento · `intake` abbiamo adattato codice, regole o istruzioni · `idea` abbiamo ripreso il metodo · `studio` lo abbiamo solo valutato.

| Area | Repository | Classe | Cosa ne facciamo |
| --- | --- | --- | --- |
| Stack | [Specfy / Stack Analyser](https://github.com/specfy/stack-analyser) | `intake` | Da questo progetto deriva [Stack Analyzer](../../stack-analyzer). Abbiamo aggiunto regole e riferimenti ai file che identificano ogni tecnologia. |
| Stack | [OSV-SCALIBR](https://github.com/google/osv-scalibr) | `using` | I suoi 25 lettori di lockfile, compilati in WebAssembly dentro Mercury, danno la versione esatta dei pacchetti nei formati che Mercury non legge da sé e dicono, dove il lockfile lo scrive, se serve alla produzione, allo sviluppo o a una parte opzionale. Vedi la [decisione](../adr/2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md) e [come si aggiorna](../upstream-gaps.md#updating-the-lockfile-readers-from-osv-scalibr). |
| Stack | [Yarn](https://github.com/yarnpkg/berry/tree/master/packages/yarnpkg-parsers) | `using` | Il suo lettore ufficiale legge in `yarn.lock` le versioni dei pacchetti e da dove vengono, dentro Mercury. |
| Stack | [GitHub / Awesome Copilot](https://github.com/github/awesome-copilot/tree/b90a917abab5938d6769ccc57ac4d4ef5dfc1172/skills/acquire-codebase-knowledge) | `intake` | La [revisione dello stack](../../daodan/core/delegated_tasks/README.md#the-stack_review-task) considera separatamente ogni workspace e i manifesti ambigui. Con un motore configurato usa di default questa guida e le due successive. Vedi le [licenze](../../daodan/core/delegated_tasks/NOTICE.txt). |
| Stack | [Agents Inc / Skills](https://github.com/agents-inc/skills/tree/845a1f2833eedc494bb82e3172710c06cab547a1/src/skills/meta-config-stack-detect) | `intake` | Richiedere due riscontri indipendenti e distinguere un pacchetto nel lockfile da una dipendenza dichiarata. |
| Stack | [FullStack Pilot](https://github.com/AgenticPawan/FullStack-Pilot/tree/55801da1034a4a69e72b2baaabb4a608fbb59ec9/plugins/pilot-core/skills/stack-detection) | `intake` | Citare le posizioni che motivano ogni giudizio e rispondere `unclear` quando le prove sono insufficienti. |
| Segreti | [Secretlint](https://github.com/secretlint/secretlint) | `intake` | Abbiamo tradotto le regole TypeScript per il motore di Daodan. |
| Segreti | [Betterleaks](https://github.com/betterleaks/betterleaks) | `intake` | Importiamo le regole TOML e i componenti selezionati. |
| Segreti | [Gitleaks](https://github.com/gitleaks/gitleaks) | `intake` | Confrontiamo le regole con Betterleaks e uniamo i duplicati. |
| Segreti | [Kingfisher](https://github.com/mongodb/kingfisher) | `intake` | Importiamo le regole YAML native e quelle di Veles. |
| Segreti | [OSV-SCALIBR](https://github.com/google/osv-scalibr) | `intake` | Usiamo i rilevatori Veles tramite Kingfisher. |
| Segreti | [Titus](https://github.com/praetorian-inc/titus) | `intake` | Adattiamo le regole del modulo Go al nostro motore. |
| Segreti | [Nosey Parker](https://github.com/praetorian-inc/noseyparker) | `intake` | Usiamo parte delle sue regole tramite Titus. |
| Segreti | [TruffleHog](https://github.com/trufflesecurity/trufflehog) | `using` | Solo nei benchmark, come confronto indipendente con la verifica delle credenziali disattivata. |
| GUI | [Playwright](https://github.com/microsoft/playwright) | `using` | Legge le pagine e aziona i controlli del browser. |
| GUI | [FlowState](https://github.com/AnujanKopu/wsm-browser-agent) | `intake` | Nel benchmark distinguiamo schermate diverse alla stessa URL e campioniamo controlli ripetuti. |
| GUI | [Midscene](https://github.com/web-infra-dev/midscene) | `using` | Nel benchmark cattura lo schermo e fa clic nella stessa sessione. |
| GUI | [Alumnium](https://github.com/alumnium-hq/alumnium) | `idea` | Separiamo l’obiettivo da raggiungere dal prossimo gesto. |
| GUI | [Agent TARS](https://github.com/bytedance/UI-TARS-desktop) | `idea` | Alterniamo controlli nativi e schermate durante l’esplorazione. |
| GUI | [Cua Driver](https://github.com/trycua/cua) | `studio` | Associare ogni controllo alla finestra e alla schermata da cui proviene. |
| GUI | [Playwright MCP](https://github.com/microsoft/playwright-mcp) | `studio` | Dare al modello accesso alla scheda già aperta. |
| GUI | [AutoCua](https://github.com/ComputerUseAgent/AutoCua) | `studio` | Guidare i clic con immagini annotate. |
| GUI | [OpenAdapt](https://github.com/OpenAdaptAI/OpenAdapt) | `studio` | Verificare l’esito di una sequenza di azioni ripetuta. |
| Avvio | [9kkd / run-this-repo](https://github.com/9kkd/run-this-repo) | `intake` | L’IA verifica comandi, servizi, variabili e porte del piano già calcolato da Daodan. |
| Avvio | [Jia-ben00 / repo-runner](https://github.com/Jia-ben00/repo-runner) | `intake` | L’IA controlla versioni e dipendenze, poi individua la fase fallita dal rapporto di Kiri. |
| Avvio | [Superpowers](https://github.com/obra/superpowers) | `idea` | Cerchiamo la causa dell’errore e chiediamo una prova della correzione. |
| Avvio | [Sentry Skills](https://github.com/getsentry/skills) | `idea` | Da `iterate-pr` abbiamo ripreso il ciclo di lettura degli esiti e correzione mirata. |
| Avvio | [tomii1k / run-this-repo](https://github.com/tomii1k/run-this-repo) | `studio` | Valutata come alternativa alla skill di 9kkd. |
| Avvio | [Repo Onboarding Skill](https://github.com/guanyuxxxx/repo-onboarding-skill) | `studio` | Valutata per orientarsi nei file di un progetto sconosciuto. |
| Esecuzione | [Kiri](https://github.com/libracoder/kiri) | `using` | Unico esecutore dei progetti. Isola installazione, build, test e avvio nei container. |
| Sicurezza web | [OWASP ZAP](https://github.com/zaproxy/zaproxy) | `using` | Nei benchmark in Kiri analizza il traffico web in modalità passiva. Cattura live disattivata. |
| Sicurezza web | [ZAP Extensions](https://github.com/zaproxy/zap-extensions) | `using` | Fornisce le regole sui cookie e sulle intestazioni HTTP per le prove con ZAP. |
| Review | [Cloudflare / security-audit-skill](https://github.com/cloudflare/security-audit-skill/tree/ff8913ca900023b4b50b7d0db54fb9c321d7d29f/skills/security-audit) | `intake` | Dalle sue classi di attacco derivano i ruoli autonomi della review e le classi per meccanismo di `trust-boundaries.md`, riscritti nella forma di Daodan. Due letture: il commit `c1c8a8c` il 28 novembre 2026 (otto ruoli) e `ff8913c` il 19 dicembre 2026 (tre lenti, due ruoli, le classi nuove). Dal suo audit a sei fasi (`HUNTING.md`, `VALIDATION-AND-REPORTING.md`) due regole del verificatore: un esito incerto nomina il fatto che lo deciderebbe, e la gravità segue la conseguenza mostrata. Non ripresi: il resto del metodo, segnali, baseline, modello di minaccia e la tabella dei default dei framework. |
| Review | [Trail of Bits / skills](https://github.com/trailofbits/skills/tree/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5) | `idea` | Ripresi i concetti di `sharp-edges`, `insecure-defaults`, `differential-review`, `agentic-actions-auditor` e `variant-analysis`: sono nelle lenti `secure-default` e `control-parity`, in `agent-harness` e nel critico di completezza. Da `vulnerability-triage-brocards` (che dichiara come origine «Brocards for vulnerability triage» di William Woodruff) due motivi di confutazione nel verificatore: l'autorità che già concede la conseguenza e il comportamento che una specifica richiede; le altre cinque regole erano già coperte o non si applicano a una review. Da `dimensional-analysis` la classe «unità e scala» (`logic-types.md` 4.8) e il controllo di `local-correctness-auditor`; gli altri suoi casi erano già in ruoli esistenti. Valutati senza riprese `fp-check`, `supply-chain-risk-auditor` e `rust-review`. Licenza CC BY-SA 4.0: nessun testo ripreso. |
| Review | [Anthropic / claude-code-security-review](https://github.com/anthropics/claude-code-security-review/tree/0c6a49f1fa56a1d472575da86a94dbc1edb78eda) | `idea` | Ripresi quattro precedenti su ciò che non è un finding, fra gli anti-pattern di `trust-boundaries.md`. Non riprese la soglia di confidenza e le esclusioni fisse: Daodan ha un proprietario per ciascuna. |

[Regole per i segreti](../../daodan/secrets/README.md#intake) · [Esplorazione GUI](../plans/esplorazione-ui-guidata-dall-ai/intake.md) · [Skill di avvio](startup-skills.md) · [Licenze delle skill](../../daodan/core/delegated_tasks/NOTICE.txt) · [Kiri](../../daodan/core/container.py) · [Prove con ZAP](../../benchmarks/zap-proxy/README.md) · [Classi di sicurezza della review](../research/review-security-classes.md)
