# Cosa riusiamo in Daodan

`using` usiamo lo strumento · `intake` abbiamo adattato codice, regole o istruzioni · `idea` abbiamo ripreso il metodo · `studio` lo abbiamo solo valutato.

| Area | Repository | Classe | Cosa ne facciamo |
| --- | --- | --- | --- |
| Stack | [Specfy / Stack Analyser](https://github.com/specfy/stack-analyser) | `intake` | Da questo progetto deriva [Stack Analyzer](../../stack-analyzer). Abbiamo aggiunto regole e riferimenti ai file che identificano ogni tecnologia. |
| Stack | [GitHub / Awesome Copilot](https://github.com/github/awesome-copilot/tree/main/skills/acquire-codebase-knowledge) | `studio` | Per la [revisione dello stack](../specs/proposed/stack-review.md) valutiamo come separare i moduli e chiarire i manifesti ambigui. |
| Stack | [Agents Inc / Skills](https://github.com/agents-inc/skills/tree/main/src/skills/meta-config-stack-detect) | `studio` | Valutiamo come cercare due riscontri indipendenti per una tecnologia mancante. |
| Stack | [FullStack Pilot](https://github.com/AgenticPawan/FullStack-Pilot/tree/master/plugins/pilot-core/skills/stack-detection) | `studio` | Valutiamo come citare i file a sostegno di ogni proposta e lasciare espliciti i dubbi. |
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

[Regole per i segreti](../../daodan/secrets/README.md#intake) · [Esplorazione GUI](../plans/esplorazione-ui-guidata-dall-ai/intake.md) · [Skill di avvio](startup-skills.md) · [Licenze delle skill](../../daodan/core/delegated_tasks/NOTICE.txt) · [Kiri](../../daodan/core/container.py) · [Prove con ZAP](../../benchmarks/zap-proxy/README.md)
